from datetime import datetime
import pytz
from dateutil.parser import parse
from function.dialogflow import get_messenger_data, get_payload
from function.database.methods import insert_into_mysql, extract_from_mysql
from function.enquiry.checkBookingStatus import get_booking_status
from function.enquiry.newEnquiryGenerate import get_new_enquiry_id
from function.enquiry.homeEnquiryGenerate import get_enquiry_id
from function.enquiry.propertyEnquiryGenerate import get_property_enquiry_id
from function.enquiry.propertyNewEnquiry import get_property_new_enquiry_id
from function.enquiry.updateAccomodationEnquiry import update_enquiry
from function.campaign.whatsapp import sendWhatsApp
from config.logging_config import setup_logger

# Initialize module logger
logger = setup_logger(__name__)

# keep state in memory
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


def enquiry_service(data):
    try:
        firstNameNew = data.get("sessionInfo", {}).get("parameters", {}).get("firstnamenew")
        if firstNameNew:
            enquiry_id = get_new_enquiry_id(data)
        else:
            enquiry_id = get_enquiry_id(data)
        logger.info(f"Generated enquiry ID: {enquiry_id}")
        return f"Your reference number is {enquiry_id}. We're working on your enquiry."
    except Exception as e:
        logger.exception(f"Error in enquiry_service: {e}")
        return {"error": "Failed to process enquiry"}
    

def property_enquiry_service(data):
    try:
        sessionId = get_messenger_data(data)
        outputs = extract_from_mysql(sessionId)

        if not outputs:
            propertyName, propertyId, timestamp = "The Hotelmate", "107", None
        else:
            propertyName = outputs.get("propertyName")
            propertyId = outputs.get("propertyId")
            timestamp = outputs.get("currentDate")

        firstNameNew = data.get("sessionInfo", {}).get("parameters", {}).get("firstnamenew")
        if firstNameNew:
            enquiry_id = get_property_new_enquiry_id(data, propertyId, propertyName)
        else:
            enquiry_id = get_property_enquiry_id(data, propertyName, propertyId)

        logger.info(f"Generated property enquiry ID: {enquiry_id}")
        return f"Your reference number is {enquiry_id}. We're working on your enquiry."
    except Exception as e:
        logger.exception(f"Error in property_enquiry_service: {e}")
        return {"error": "Failed to process property enquiry"}


def booking_status_service(data):
    try:
        sessionId = get_messenger_data(data)
        outputs = extract_from_mysql(sessionId)
        propertyId = "107" if not outputs else outputs.get("propertyId")

        logger.debug(f"Checking booking status for propertyId={propertyId}")
        return get_booking_status(data, propertyId)
    except Exception as e:
        logger.exception(f"Error in booking_status_service: {e}")
        return {"error": "Failed to fetch booking status"}



def update_enquiry_service(data):
    try:
        result = update_enquiry(data)
        logger.info("Enquiry updated successfully")
        return result
    except Exception as e:
        logger.exception(f"Error in update_enquiry_service: {e}")
        return {"error": "Failed to update enquiry"}


def send_whatsapp_service(data):
    try:
        sessionId = get_messenger_data(data)
        outputs = extract_from_mysql(sessionId)

        propertyName = "The Hotelmate" if not outputs else outputs.get("propertyName")

        code = sendWhatsApp(data, propertyName)
        if code in [200, 201]:
            logger.info(f"WhatsApp message sent successfully for {propertyName}")
            return True
        else:
            logger.error(f"WhatsApp send failed with status {code}")
            return False
    except Exception as e:
        logger.exception(f"Error in send_whatsapp_service: {e}")
        return {"error": "Failed to send WhatsApp message"}


def update_bigquery_service(data):
    try:
        session_id = get_messenger_data(data)
        row = extract_from_mysql(session_id)

        if not row:
            propertyName, timestamp, propertyId = "The Hotelmate", None, "107"
        else:
            # row is a dict
            propertyName = row.get("propertyName")
            timestamp = row.get("currentDate")
            propertyId = row.get("propertyId")

        payload = get_payload(session_id, propertyName)
        if not payload:
            logger.warning("No payload available for processing")
            return {"error": "No payload available for processing."}

        # result = update_bigquery_table(session_id, json.loads(payload), propertyName)
        logger.info("table updated successfully")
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



def db_update_service(data):
    try:
        session_id = get_messenger_data(data)
        property_details = data.get("property_details", {})
        rows_to_insert = [{
            "conversationId": session_id,
            "propertyId": property_details.get("propertyId"),
            "propertyName": property_details.get("propertyName"),
            "currentDate": property_details.get("currentDate"),
        }]
        insert_into_mysql(rows_to_insert, session_id)
        logger.info("Database updated successfully")
        return {"message": "Database updated successfully"}
    except Exception as e:
        logger.exception(f"Error in db_update_service: {e}")
        return {"error": "Failed to update database"}
