import requests
import os
from helper import read_config
from datetime import datetime, timezone
from function.dateValidation import parse_date_updated
import pytz
import json
import logging
from utils.gstFetch import fetch_gst_details

from config.logging_config import setup_logger
logger = setup_logger(__name__)

# Create a session for API calls
r = requests.Session()

# Function to split and modify the name based on the number of parts
def modify_name(full_name):
    name_parts = full_name.split()

    if len(name_parts) == 1:
        first_name = name_parts[0]
        second_name = ""
    elif len(name_parts) == 2:
        first_name = name_parts[0]
        second_name = name_parts[1]
    elif len(name_parts) >= 4:
        first_name = " ".join(name_parts[:2])
        second_name = " ".join(name_parts[2:])
    else:
        first_name = " ".join(name_parts[:2])
        second_name = name_parts[2]

    return first_name, second_name

# Function to handle the email enquiry process
def new_email_enquiry(data, propertyName, propertyId):
    try:
        # Load the configuration based on the environment variable
        env_var = os.environ.get('ENV_VAR', 'TEST')
        print(f"env var: {env_var}")
        config = read_config()

        if env_var == 'TEST':
            AccommodationEnquiryApi = config['TestApi']['AccommodationEnquiryApi']
            PropertyApi = config['TestApi']['PropertyApi'].replace('{propertyId}', str(propertyId))
            RoomsApi = config['TestApi']['RoomsApi'].replace('{propertyId}', str(propertyId))
            RoomPlanApi = config['TestApi']['RoomPlanApi'].replace('{propertyId}', str(propertyId))
            EmailEnquiryApi = config['TestApi']['EmailEnquiryApi']

        elif env_var == 'PRODUCTION':
            AccommodationEnquiryApi = config['ProductionApi']['AccommodationEnquiryApi']
            PropertyApi = config['ProductionApi']['PropertyApi'].replace('{propertyId}', str(propertyId))
            RoomsApi = config['ProductionApi']['RoomsApi'].replace('{propertyId}', str(propertyId))
            RoomPlanApi = config['ProductionApi']['RoomPlanApi'].replace('{propertyId}', str(propertyId))
            EmailEnquiryApi = config['ProductionApi']['EmailEnquiryApi']
            print(f"Email Api: {EmailEnquiryApi}")
        else:
            raise ValueError("Invalid ENV_VAR value. Must be 'TEST' or 'PRODUCTION'.")

        fullName = data.get('sessionInfo', {}).get('parameters', {}).get('firstnamenew')
        firstName, lastName = modify_name(fullName)

        email = data.get('sessionInfo', {}).get('parameters', {}).get('emailnew')

        max = data.get('sessionInfo', {}).get('parameters', {}).get('budgetnew')
        phone = data.get('sessionInfo', {}).get('parameters', {}).get('phonenumbernew')
        location = data.get('sessionInfo', {}).get('parameters', {}).get('locationnew')

        checkin_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkindatenew')

        # specialNotes = data.get('sessionInfo', {}).get('parameters', {}).get('amenitiesnew')[0]
        checkout_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkoutdatenew')
        specialNotes = data.get('sessionInfo', {}).get('parameters', {}).get('amenities')[0]
        checkin_str = parse_date_updated(checkin_date)
        checkout_str = parse_date_updated(checkout_date)

        utc_now = datetime.now(timezone.utc)

        # Convert UTC time to IST (Indian Standard Time)
        ist_timezone = pytz.timezone('Asia/Kolkata')
        ist_now = utc_now.astimezone(ist_timezone)

        # Format the IST time into 12-hour format with milliseconds and AM/PM
        ist_time_str = ist_now.strftime('%Y-%m-%dT%I:%M:%S.%f %p')[:-3] + 'Z'

        noOfPerson = int(data.get('sessionInfo', {}).get('parameters', {}).get('numofguestsnew'))
        noofChild = int(data.get('sessionInfo', {}).get('parameters', {}).get('numofchildtsnew'))

        accommodationType = data.get('sessionInfo', {}).get('parameters', {}).get('roomtypenew')

        utc_now = datetime.now(timezone.utc)

        # Convert UTC time to IST (Indian Standard Time)
        ist_timezone = pytz.timezone('Asia/Kolkata')
        ist_now = utc_now.astimezone(ist_timezone)

        ist_time_str = ist_now.strftime('%Y-%m-%dT%I:%M:%S.%f %p')[:-3] + 'Z'

        # API call to fetch property details
        try:
            property_response = r.get(url=PropertyApi)
            property_response.raise_for_status()  # Raise an exception for bad responses
            property_data = property_response.json()
            taxDetails = fetch_gst_details(property_data)
            property_email = property_data.get('email')
            currency = property_data.get('localCurrency')
            location = property_data.get('address', {}).get('city')
            country = property_data.get('address', {}).get('country')
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching property data: {e}")
            return

        # API call to fetch room details
        try:
            room_response = r.get(url=RoomsApi)
            room_response.raise_for_status()
            room_data = room_response.json()
            room_price = room_data[0]['roomOnlyPrice']
            room_id = room_data[0]['id']
            roomName = room_data[0]['name']
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching room data: {e}")
            return

        # API call to fetch room plan details
        try:
            plan_response = r.get(RoomPlanApi.replace('{room_id}', str(room_id)))
            plan_response.raise_for_status()
            room_plan = plan_response.json()
            roomRatePlanName = room_plan[0]['name']
            planCode = room_plan[0]['code']
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching room plan data: {e}")
            return

        # Create the payload for the email enquiry
        payload = {
            "country": country,
            "location": location,
            "alternativeLocation": location,
            "min": max,
            "max": max,
            "firstName": firstName,
            "lastName": lastName,
            "email": "",
            "phone": "",
            "checkOutDate": checkout_str,
            "checkInDate": checkin_str,
            "noOfPerson": noOfPerson,
            "noOfExtraPerson": 0,
            "roomId": room_id,
            "payableAmount": room_price,
            "roomName": roomName,
            "extraPersonCharge": 0,
            "noOfExtraChild": 0,
            "externalSite": "Website",
            "source": "The Hotel Mate",
            "beforeTaxAmount": 1000,
            "mobile": phone,
            "roomType": accommodationType,
            "roomRatePlanName": roomRatePlanName,
            "createdDate": ist_time_str,
            "noOfRooms": 1,
            "noOfChildren": noofChild,
            "accommodationType": "Accommodation",
            "accountManager": "",
            "status": "Enquiry",
            "specialNotes": specialNotes,
            "propertyId": propertyId,
            "currency": currency,
            "taxDetails": [taxDetails],
            "planCode": planCode,
            "bookingPropertyId": propertyId,
            "propertyName": propertyName,
            "fromName": fullName,
            "toName": "Reservation- The Hotel Mate",
            "fromEmail": "reservation@thehotelmate.co",
            "toEmail": property_email,
            "bccEmail": "samaya.muduli@credencesoft.co.nz",
            "bccName": "samaya.muduli@credencesoft.co.nz",
            "bccEmailTo": "info@bookonepms.com",
            "dietaryRequirement": "",
            "foodOptions": "",
            "organisationId": 1,
            "roomPrice": room_price
        }

        # Log the payload for debugging
        # json_payload = json.dumps(payload, indent=4)
        # logger.info(f'Payload: {json_payload}')

        # Send the email enquiry
        try:
            response = r.post(url=EmailEnquiryApi, json=payload)
            response.raise_for_status()  # Check if the request was successful
            data = response.content
            logger.info(f"Mail Sent Successfully: {data}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Error sending email enquiry: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
