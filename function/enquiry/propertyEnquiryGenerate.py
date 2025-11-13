import requests
import os
from helper import read_config
config = read_config()
from datetime import datetime, timezone
from function.dateValidation import parse_date_updated
import requests
import pytz
import json
import  logging
import sys

# ========== Logger Configuration ==========
LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)s | "
    "%(filename)s:%(lineno)d | %(funcName)s() | %(message)s"
)

logging.basicConfig(
    level=logging.INFO,  # Change to INFO in production
    format=LOG_FORMAT,
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        # Uncomment to log to file
        # logging.FileHandler("whatsapp_campaign.log", mode='a', encoding='utf-8')
    ]
)

from config.logging_config import setup_logger
logger = setup_logger(__name__)

r = requests.Session()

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

def get_property_enquiry_id(data,propertyName,propertyId):
    if os.environ['ENV_VAR'] == 'TEST':
        
        AccommodationEnquiryApi = config['TestApi']['AccommodationEnquiryApi']
        
        PropertyApi = config['TestApi']['PropertyApi'].replace('{propertyId}', str(propertyId))
        RoomsApi = config['TestApi']['RoomsApi'].replace('{propertyId}', str(propertyId))
        RoomPlanApi = config['TestApi']['RoomPlanApi'].replace('{propertyId}', str(propertyId))
        
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
        
        AccommodationEnquiryApi = config['ProductionApi']['AccommodationEnquiryApi']
        PropertyApi = config['ProductionApi']['PropertyApi'].replace('{propertyId}', str(propertyId))
        RoomsApi = config['ProductionApi']['RoomsApi'].replace('{propertyId}', str(propertyId))
        RoomPlanApi = config['ProductionApi']['RoomPlanApi'].replace('{propertyId}', str(propertyId))
    
    
    fullName = data.get('sessionInfo', {}).get('parameters', {}).get('firstname')
    firstName, lastName = modify_name(fullName)
    
    logger.info(f"firstname :{firstName} and lastName: {lastName}")
    
    email = data.get('sessionInfo', {}).get('parameters', {}).get('email')
    
    max = data.get('sessionInfo', {}).get('parameters', {}).get('budget')
    phone = data.get('sessionInfo', {}).get('parameters', {}).get('collectphonenumber')
    
    # fullName = f"{firstName} {lastName}"
    checkin_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkindate')

    specialNotes = data.get('sessionInfo', {}).get('parameters', {}).get('amenities')[0]

    checkout_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkoutdate')   
    
    checkin_str = parse_date_updated(checkin_date)
    checkout_str = parse_date_updated(checkout_date)
    
    accommodationType = data.get('sessionInfo', {}).get('parameters', {}).get('roomtype')

    utc_now = datetime.now(timezone.utc)
    ist_timezone = pytz.timezone('Asia/Kolkata')
    ist_now = utc_now.astimezone(ist_timezone)
    # ist_time = ist_now.strftime('%Y-%m-%d %H:%M:%S')
    ist_timestamp = ist_now.timestamp()
    ist_timestamp_ms = int(ist_now.timestamp() * 1000)

    noOfPerson = int(data.get('sessionInfo', {}).get('parameters', {}).get('numofguests'))
    noOfChild = int(data.get('sessionInfo', {}).get('parameters', {}).get('numofchild'))

    property_response = r.get(url=PropertyApi)

    if property_response.status_code in [200,201]:
        property_data = property_response.json()
    
        location = property_data.get('address',{}).get('city')
        address = property_data.get('address')
        

        room_response = r.get(url=RoomsApi)

        if room_response.status_code in [200,201]:
            room_data = room_response.json()
            room_price = room_data[0]['roomOnlyPrice']
            room_id = room_data[0]['id']
            roomName = room_data[0]['name']
            
            plan_response = r.get(RoomPlanApi.replace('{room_id}', str(room_id)))
            if plan_response.status_code in [200, 201]:
                room_plan = plan_response.json()
                roomRatePlanName = room_plan[0]['name']
                planCode = room_plan[0]['code']

            
            
        else:
            print(property_response.status_code)

    payload = {
        'cgst': 0,
        'sgst': 0,
        'igst': 0,
        'accountManager': 'Chatbot',
        'firstName': firstName,
        'lastName': lastName,
        'phone': phone,
        'email': email,
        'checkInDate': checkin_str,
        'checkOutDate': checkout_str,
        'noOfRooms': 1,
        'noOfPerson': noOfPerson,
        'noOfChildren': noOfChild,
        'noOfPets': 0,
        'propertyName': propertyName,
        'source': 'Chatbot',
        'noOfExtraPerson': 0,
        'extraPersonCharge': 0,
        'createdDate': ist_timestamp_ms,
        'location': location,
        'alternativeLocation': '',
        'dietaryRequirement': '',
        "min": 0,
        "max": max,
        'roomType': roomName,
        'consultantPerson': '',
        'specialNotes': specialNotes,
        'bookingPropertyId': propertyId,
        'country': 'India',
        'roomRatePlanName': roomRatePlanName,
        'roomPrice': room_price,
        'totalAmount': 0,
        'taxAmount': 0,
        'advanceAmount': 0,
        'paymentStatus': 'NotPaid',
        'discountAmount': 0,
        'tdsFee': 0,
        'tcsFee': 0,
        'hotelmateCommissionAmount': 0,
        'address': address,
        'fromName': firstName,
        'fromEmail': email,
        'toName': 'Reservation- The Hotel Mate',
        'toEmail': 'reservation@thehotelmate.co',
        'bccEmail': 'samaya.muduli@credencesoft.co.nz',
        'bccName': 'samaya.muduli@credencesoft.co.nz',
        'bccEmailTo': 'info@bookonepms.com',
        'accommodationType': accommodationType,
        'foodOptions': '',
        'status': 'Enquiry',
        'roomId': room_id,
        'paymentReceived': False,
        'updatedDate': '',
        'planCode': planCode,
        'organisationId': 1,
        'propertyId': 107,
        'policy': '<p>gjhgkgkj</p>'
    }
    

    response = r.post(url=AccommodationEnquiryApi, json=payload)
    if response.status_code in [200, 201]:
        enquiry_data = response.json()
        enquiry_id = enquiry_data.get('enquiryId')
        logger.info(f"Enquiry id: {enquiry_id}") 
        return enquiry_id
    else:
        result = f"{response.status_code}"
        logger.error(f"error failed : {result}")
        return result