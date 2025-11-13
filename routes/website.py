from flask import request
from flask_smorest import Blueprint, abort
from flask.views import MethodView

from service.website import (
    get_property_details_service,
    insert_website_data_service,
    property_enquiry_service,
    booking_status_service,
    book_now_service,
    update_bigquery_service,
    update_enquiry_service,
    process_payload
)

from config.logging_config import setup_logger
logger = setup_logger(__name__)

blp = Blueprint("website", __name__, description="Website API Endpoints")


@blp.route("/receivePayload")
class ReceivePayloadResource(MethodView):
    def post(self):
        """Receive payload from website"""
        try:
            payload = request.get_json()
            result = process_payload(payload)
            return {"Payload": result}
        except KeyError as e:
            abort(400, message=f"Missing key: {e}")
        except Exception as e:
            logger.exception("Error in /receivePayload")
            abort(500, message=str(e))


@blp.route("/propertyDetails")
class PropertyDetailsResource(MethodView):
    def post(self):
        """Fetch property details and return greeting"""
        try:
            payload = request.get_json()
            result = get_property_details_service(payload)
            return {
                "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
            }
        except Exception as e:
            logger.exception("Error in /propertyDetails")
            abort(500, message=str(e))



# INSERT INTO MYSQL

@blp.route("/save")
class InsertWebsiteDataResource(MethodView):
    def post(self):
        """Insert website data into MySQL"""
        try:
            payload = request.get_json()
            result = insert_website_data_service(payload)
            return result
        except Exception as e:
            logger.exception("Error in /save")
            abort(500, message=str(e))



# UPDATE BIGQUERY

@blp.route("/update")
class UpdateBigQueryResource(MethodView):
    def post(self):
        """Update BigQuery CRM"""
        try:
            payload = request.get_json()
            result = update_bigquery_service(payload)
            return result
        except Exception as e:
            logger.exception("Error in /update")
            abort(500, message=str(e))



# PROPERTY ENQUIRY

@blp.route("/propertyEnquiryId")
class PropertyEnquiryResource(MethodView):
    def post(self):
        """Fetch or generate website property enquiry"""
        try:
            payload = request.get_json()
            result = property_enquiry_service(payload)
            return {
                "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
            }
        except Exception as e:
            logger.exception("Error in /propertyEnquiryId")
            abort(500, message=str(e))



# BOOKING STATUS

@blp.route("/bookingStatus")
class BookingStatusResource(MethodView):
    def post(self):
        """Check booking status"""
        try:
            payload = request.get_json()
            result = booking_status_service(payload)
            return {
                "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
            }
        except Exception as e:
            logger.exception("Error in /bookingStatus")
            abort(500, message=str(e))



# BOOK NOW

@blp.route("/bookNow")
class BookNowResource(MethodView):
    def post(self):
        """Generate booking link for property"""
        try:
            payload = request.get_json()
            result = book_now_service(payload)
            return {
                "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
            }
        except Exception as e:
            logger.exception("Error in /bookNow")
            abort(500, message=str(e))



# UPDATE ENQUIRY

@blp.route("/updateEnquiry")
class UpdateEnquiryResource(MethodView):
    def post(self):
        """Update existing enquiry"""
        try:
            payload = request.get_json()
            result = update_enquiry_service(payload)
            return {
                "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
            }
        except Exception as e:
            logger.exception("Error in /updateEnquiry")
            abort(500, message=str(e))
