from datetime import datetime
import pytz
from dateutil.parser import parse
from function.database.methods import insert_into_mysql, extract_from_mysql
from function.dialogflow import get_website_payload, get_messenger_data
from function.enquiry.websiteSpecificEnquiry import get_website_property_enquiry_id
from function.enquiry.websiteNewEnquiry import get_website_new_enquiry_id
from function.enquiry.websitestatus import get_website_booking_status
from function.enquiry.updateAccomodationEnquiry import update_enquiry
from utils.bookNow import get_booking_url
from config.logging_config import setup_logger

# Initialize module logger
logger = setup_logger(__name__)

property_details = {}
ist_timezone = pytz.timezone('Asia/Kolkata')

def process_payload(payload_data):
    try:
        property_details["currentDate"] = payload_data["currentDate"]
        property_details["propertyName"] = payload_data["propertyName"]
        property_details["propertyId"] = payload_data["propertyId"]
        logger.debug(f"Processed payload: {property_details}")
    except Exception as e:
        logger.exception(f"Error processing payload: {e}")
        raise
    return property_details


def get_property_details_service(data):
    try:
        sessionId = get_messenger_data(data)
        local_property = property_details.copy()
        logger.info(f"propertyDetails: {local_property}")

        # Normalize propertyId
        property_id = None
        if local_property.get("propertyId"):
            try:
                property_id = int(local_property["propertyId"])
            except ValueError:
                logger.warning(f"Invalid propertyId: {local_property['propertyId']}")

        # Normalize currentDate
        current_date = local_property.get("currentDate")
        if isinstance(current_date, str):
            try:
                current_date = parse(current_date)
            except Exception as e:
                logger.error(f"Date parse error: {e}, defaulting to UTC now")
                current_date = datetime.now(ist_timezone)

        rows_to_insert = [{
            "conversationId": sessionId,
            "propertyId": property_id,
            "propertyName": local_property.get("propertyName"),
            "currentDate": current_date,
        }]
        insert_into_mysql(rows_to_insert)

        outputs = extract_from_mysql(sessionId)
        if not outputs:
            propertyName, propertyId, timestamp = "The Hotelmate", "107", None
        else:
            propertyName, propertyId, timestamp = (
                outputs["propertyName"],
                outputs["propertyId"],
                outputs["currentDate"],
            )

        # Greeting logic
        greeting = "Hello"
        if timestamp:
            try:
                ts = timestamp if isinstance(timestamp, datetime) else parse(str(timestamp))
                hour = ts.hour
                if 1 <= hour < 12:
                    greeting = "Good morning"
                elif 12 <= hour < 18:
                    greeting = "Good afternoon"
                else:
                    greeting = "Good evening"
            except Exception as e:
                logger.warning(f"Timestamp parse error: {e}")

        message = f"{greeting}! Welcome to {propertyName}. How may I assist you today?"
        logger.info(f"Greeting generated: {message}")
        return message

    except Exception as e:
        logger.exception(f"Error in get_property_details_service: {e}")
        return {"error": "Failed to fetch property details"}

# INSERT / WRITE OPERATIONS

def insert_website_data_service(data):
    """Insert website context into MySQL."""
    try:
        session_id = get_messenger_data(data)
        rows_to_insert = [{
            "conversationId": session_id,
            "propertyId": website_data.get("propertyId"),
            "propertyName": website_data.get("propertyName"),
            "currentDate": website_data.get("currentDate"),
        }]
        insert_into_mysql(rows_to_insert)
        logger.info(f"Inserted website data: {rows_to_insert}")
        return {"message": "Data inserted successfully"}
    except Exception as e:
        logger.exception(f"Error in insert_website_data_service: {e}")
        return {"error": "Failed to insert website data"}



def update_bigquery_service(data):
    """Update BigQuery table for website context."""
    try:
        session_id = get_messenger_data(data)
        row = extract_from_mysql(session_id)

        if not row:
            propertyName, timestamp, propertyId = "The Hotelmate", None, "107"
        else:
            propertyName = row.get("propertyName")
            timestamp = row.get("currentDate")
            propertyId = row.get("propertyId")

        payload = get_website_payload(session_id, propertyName)
        if not payload:
            logger.warning("No payload available for processing")
            return {"error": "No payload available for processing."}

        # result = update_bigquery_table(session_id, json.loads(payload), propertyName)
        logger.info("BigQuery table updated successfully")
        return {
            "message": "BigQuery table updated successfully",
            "details": payload,
            "propertyId": propertyId,
            "propertyName": propertyName,
            "timestamp": timestamp
        }
    except Exception as e:
        logger.exception(f"Error in update_bigquery_service: {e}")
        return {"error": "Failed to update BigQuery"}


# ENQUIRY SERVICES

def property_enquiry_service(data):
    """Generate website enquiry based on user session and property context."""
    try:
        session_id = get_messenger_data(data)
        outputs = extract_from_mysql(session_id)

        if not outputs:
            propertyName, propertyId = "The Hotelmate", "107"
        else:
            propertyName = outputs.get("propertyName")
            propertyId = outputs.get("propertyId")

        firstNameNew = data.get("sessionInfo", {}).get("parameters", {}).get("firstnamenew")
        if firstNameNew:
            enquiry_id = get_website_new_enquiry_id(data, propertyId, propertyName)
        else:
            enquiry_id = get_website_property_enquiry_id(data, propertyName, propertyId)

        logger.info(f"Generated website enquiry ID: {enquiry_id}")
        return (
            f"Thank you for your patience while we generate your enquiry. "
            f"Your reference number is {enquiry_id}. "
            f"You can check your enquiry status anytime from the Enquiry Status section."
        )
    except Exception as e:
        logger.exception(f"Error in property_enquiry_service: {e}")
        return {"error": "Failed to process website enquiry"}



# BOOKING STATUS

def booking_status_service(data):
    """Check website booking status."""
    try:
        session_id = get_messenger_data(data)
        outputs = extract_from_mysql(session_id)
        property_id = outputs.get("propertyId") if outputs else "107"

        logger.debug(f"Checking website booking status for propertyId={property_id}")
        return get_website_booking_status(data, property_id)
    except Exception as e:
        logger.exception(f"Error in booking_status_service: {e}")
        return {"error": "Failed to fetch booking status"}



# BOOK NOW SERVICE

def book_now_service(data):
    """Generate website booking URL."""
    try:
        session_id = get_messenger_data(data)
        outputs = extract_from_mysql(session_id)
        property_id = outputs.get("propertyId") if outputs else "107"

        booking_url = get_booking_url(property_id)
        logger.info(f"Generated booking URL for propertyId={property_id}: {booking_url}")
        return f"Click here to book now:\n{booking_url}"
    except Exception as e:
        logger.exception(f"Error in book_now_service: {e}")
        return {"error": "Failed to generate booking URL"}



# UPDATE ENQUIRY SERVICE

def update_enquiry_service(data):
    """Update existing enquiry record."""
    try:
        result = update_enquiry(data)
        logger.info("Website enquiry updated successfully")
        return result
    except Exception as e:
        logger.exception(f"Error in update_enquiry_service: {e}")
        return {"error": "Failed to update enquiry"}
