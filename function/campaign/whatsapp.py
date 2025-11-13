import re
import requests
import helper
import os
import logging
from config.logging_config import setup_logger
logger = setup_logger(__name__)

r = requests.session()

config = helper.read_config()

property_names = [
    'Bookstar Test',
    'Production Property',
    'Test Villa Property',
    'India Test Propertythm45',
    'Credencesoft BookOne Hotel'
]


def extract_phone_number(s) -> str:
    numbers = re.findall(r'\d+', s)
    combined_number = ''.join(numbers)
    phone_number = combined_number[-10:]
    logger.debug(f"Extracted phone number: {phone_number} from input: {s}")
    return phone_number


def sendWhatsApp(data, propertyName) -> int:
    logger.info(f"Initiating sendWhatsApp for property: {propertyName}")

    try:
        env = os.environ.get('ENV_VAR', 'UNKNOWN')
        logger.info(f"Running environment: {env}")

        if env == 'TEST':
            whatsAppCampaignApi = config['TestApi']['whatsAppCampaignApi']
        elif env == 'PRODUCTION':
            whatsAppCampaignApi = config['ProductionApi']['whatsAppCampaignApi']
        else:
            logger.error("Invalid or missing ENV_VAR environment variable")
            return 500

        # check skip list
        if propertyName in property_names:
            logger.warning(f"Skipping WhatsApp send: {propertyName} is in skip list")
            return 500

        # Get phone numbers
        whatsapp_number = data.get('sessionInfo', {}).get('parameters', {}).get('whatsapp')
        mobileNumber = data.get('sessionInfo', {}).get('parameters', {}).get('bookingassistancephonenumber')
        logger.info(f"WhatsApp number: {whatsapp_number}, Mobile fallback: {mobileNumber}")

        number_to_use = whatsapp_number if whatsapp_number else mobileNumber
        if not number_to_use:
            logger.error("No phone number available in input data")
            return 400

        updated_number = extract_phone_number(number_to_use)
        logger.info(f"Formatted phone number to use: {updated_number}")

        payload = {
            "messaging_product": "whatsapp",
            "recipient-type": "individual",
            "to": "91" + updated_number,
            "type": "template",
            "template": {
                "name": "thehotelmate_chatbot",
                "language": {"code": "en"},
                "components": [
                    {
                        "type": "header",
                        "parameters": [
                            {
                                "type": "image",
                                "image": {
                                    "link": "https://bookonelocal.in/cdn/thehotelmate_chatbot.png"
                                }
                            }
                        ]
                    },
                    {
                        "type": "body",
                        "parameters": [
                            {"type": "text", "text": propertyName}
                        ]
                    }
                ]
            }
        }

        logger.info(f"Sending WhatsApp message to +91{updated_number} for {propertyName}")
        logger.info(f"API: {whatsAppCampaignApi}\nPayload: {payload}")
        response = requests.post(url=whatsAppCampaignApi, json=payload)

        logger.info(f"Response status: {response.status_code}")
        logger.info(f"Response text: {response.text}")

        try:
            response_data = response.json()
            logger.info(f"Response JSON: {response_data}")
        except ValueError:
            logger.warning("Response body is not valid JSON")

        return response.status_code

    except Exception as e:
        logger.exception("Unhandled exception occurred in sendWhatsApp")
        return 500
