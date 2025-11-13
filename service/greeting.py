import datetime
from dateutil.parser import parse
from function.dialogflow import get_messenger_data
from function.database.methods import extract_from_mysql

def fetch_property_details(session_id, logger):
    """Fetch property details from BigQuery, with safe defaults."""
    try:
        outputs = extract_from_mysql(session_id)

        if outputs.total_rows == 0:
            return {
                'propertyName': 'The Hotelmate',
                'currentDate': None,
                'propertyId': '107'
            }

        row = list(outputs)[0]
        logger.info(f"Fetched data from BigQuery: {row}")
        return {
            'propertyName': row.propertyName,
            'currentDate': row.currentDate,
            'propertyId': row.propertyId
        }

    except Exception as e:
        logger.error(f"Error fetching property details: {e}")
        raise


def determine_end_greeting(timestamp):
    """Generate farewell greeting based on time of day."""
    if not timestamp:
        return "Good bye👋😊"

    ts = timestamp if isinstance(timestamp, datetime.datetime) else parse(str(timestamp))
    hour = ts.hour

    if 5 <= hour < 12:
        return "Have a Great day🌞🌈"
    elif 12 <= hour < 18:
        return "Have a great day🌞🌈"
    elif 18 <= hour < 20:
        return "Good bye👋😊"
    else:
        return "Good night👋😊"


def determine_assistance_greeting(timestamp):
    """Generate assistance greeting based on time of day."""
    if not timestamp:
        return "Hello"

    ts = timestamp if isinstance(timestamp, datetime.datetime) else parse(str(timestamp))
    hour = ts.hour

    if 1 <= hour < 12:
        return "Good morning"
    elif 12 <= hour < 18:
        return "Good afternoon"
    else:
        return "Good evening"


def build_response(message):
    """Wrap message in Dialogflow response format."""
    return {
        'fulfillmentResponse': {
            'messages': [
                {'text': {'text': [message]}}
            ]
        }
    }


def get_end_greeting_response(data, logger):
    """Service for end greeting endpoint."""
    session_id = get_messenger_data(data)
    property_details = fetch_property_details(session_id, logger)
    greeting = determine_end_greeting(property_details.get('currentDate'))
    return f"{greeting}! Thank you for visiting."


def get_assistance_greeting_response(data, logger):
    """Service for assistance greeting endpoint."""
    session_id = get_messenger_data(data)
    property_details = fetch_property_details(session_id, logger)
    greeting = determine_assistance_greeting(property_details.get('currentDate'))
    return f"{greeting}! Best way to contact you?"
