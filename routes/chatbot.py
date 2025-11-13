from flask import current_app
from flask import request
from flask_smorest import Blueprint, abort
from flask.views import MethodView
from service.chatbot import (
    process_payload,
    get_property_details_service,
    enquiry_service,
    property_enquiry_service,
    booking_status_service,
    update_enquiry_service,
    send_whatsapp_service,
    update_bigquery_service,
    db_update_service,
)
from service.greeting import (
    get_end_greeting_response,
    get_assistance_greeting_response,
    build_response,
)

blp = Blueprint("chatbot", __name__, description="Chatbot API Endpoints")


@blp.route("/receive-payload")
class ReceivePayloadResource(MethodView):
    def post(self):
        """Process chatbot payload"""
        try:
            payload = request.get_json()
            result = process_payload(payload)
            return result
        except Exception as e:
            current_app.logger.error(f"Error in /receive-payload: {e}")
            abort(500, message="Failed to process payload")


@blp.route("/property-details")
class PropertyDetailsResource(MethodView):
    def post(self):
        """Fetch property details"""
        try:
            payload = request.get_json()
            # current_app.logger.info(f"Incoming payload: {payload}")
            result = get_property_details_service(payload)
            return {
                "fulfillmentResponse": {
                    "messages": [
                        {
                            "text": {
                                "text": [result]
                            }
                        }
                    ]
                }
            }
        except Exception as e:
            current_app.logger.error(f"Error in /property-details: {e}")
            abort(500, message="Failed to fetch property details")


@blp.route("/assistanceGreeting")
class AssistanceGreetingResource(MethodView):
    def post(self):
        """Return booking assistance greeting"""
        try:
            payload = request.get_json()
            result = get_assistance_greeting_response(payload, current_app.logger)
            return build_response(result)
        except KeyError as ke:
            current_app.logger.error(f"Missing key in /assistanceGreeting: {ke}")
            abort(400, message=f"Missing key: {ke}")
        except Exception:
            current_app.logger.exception("Unhandled error in assistanceGreeting")
            abort(500, message="Internal server error")


@blp.route("/enquiryId")
class EnquiryIdResource(MethodView):
    def post(self):
        """Get enquiry ID"""
        payload = request.get_json()
        result = enquiry_service(payload)
        return {
            "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
        }


@blp.route("/propertyEnquiryId")
class PropertyEnquiryResource(MethodView):
    def post(self):
        """Get property enquiry details"""
        payload = request.get_json()
        result = property_enquiry_service(payload)
        return {
            "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
        }


@blp.route("/greet")
class GreetResource(MethodView):
    def post(self):
        """Basic greeting"""
        result = "Hello! Welcome how may I help you today?"
        return {
            "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
        }


@blp.route("/enquiryStatus")
class EnquiryStatusResource(MethodView):
    def post(self):
        """Get enquiry status"""
        payload = request.get_json()
        result = booking_status_service(payload)
        return {
            "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
        }


@blp.route("/updateEnquiry")
class UpdateEnquiryResource(MethodView):
    def post(self):
        """Update enquiry"""
        payload = request.get_json()
        result = update_enquiry_service(payload)
        return {
            "fulfillmentResponse": {"messages": [{"text": {"text": [result]}}]}
        }


@blp.route("/whatsAppCampaign")
class WhatsAppCampaignResource(MethodView):
    def post(self):
        """Send WhatsApp campaign message"""
        payload = request.get_json()
        ok = send_whatsapp_service(payload)
        msg = "Details sent to your WhatsApp" if ok else "We will reach out shortly."
        return {
            "fulfillmentResponse": {"messages": [{"text": {"text": [msg]}}]}
        }


@blp.route("/healthCheck")
class HealthCheckResource(MethodView):
    def get(self):
        """Health check endpoint"""
        return "OK"


@blp.route("/updateBigquery")
class UpdateBigQueryResource(MethodView):
    def post(self):
        """Update BigQuery CRM"""
        payload = request.get_json()
        return update_bigquery_service(payload)


@blp.route("/writeBigQuery")
class WriteBigQueryResource(MethodView):
    def post(self):
        """Write data to BigQuery"""
        payload = request.get_json()
        return db_update_service(payload)


@blp.route("/endGreeting")
class EndGreetingResource(MethodView):
    def post(self):
        """Send end greeting"""
        payload = request.get_json()
        result = get_end_greeting_response(payload, current_app.logger)
        return build_response(result)
