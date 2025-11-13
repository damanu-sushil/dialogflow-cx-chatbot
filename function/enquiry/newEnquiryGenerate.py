
from datetime import datetime, timedelta, timezone
import pytz
import requests
import json
import os
from helper import read_config
from function.dateValidation import parse_date_updated
config = read_config()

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


def get_new_enquiry_id(data):
    if os.environ['ENV_VAR'] == 'TEST':
        AccommodationEnquiryApi = config['TestApi']['AccommodationEnquiryApi']
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
        AccommodationEnquiryApi = config['ProductionApi']['AccommodationEnquiryApi']
    
    firstName = data.get('sessionInfo', {}).get('parameters', {}).get('firstnamenew')
    
    email = data.get('sessionInfo', {}).get('parameters', {}).get('emailnew')
    
    max = data.get('sessionInfo', {}).get('parameters', {}).get('budgetnew')
    phone = data.get('sessionInfo', {}).get('parameters', {}).get('phonenumbernew')
    location = data.get('sessionInfo', {}).get('parameters', {}).get('locationnew')
    
    checkin_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkindatenew')
    
    # specialNotes = data.get('sessionInfo', {}).get('parameters', {}).get('amenitiesnew')[0]
    checkout_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkoutdatenew')

    checkin_str = parse_date_updated(checkin_date)
    checkout_str = parse_date_updated(checkout_date)
                
    utc_now = datetime.now(timezone.utc)
    ist_timezone = pytz.timezone('Asia/Kolkata')
    ist_now = utc_now.astimezone(ist_timezone)
    # ist_time = ist_now.strftime('%Y-%m-%d %H:%M:%S')
    ist_timestamp = ist_now.timestamp()
    ist_timestamp_ms = int(ist_now.timestamp() * 1000)
                
    noOfPerson = int(data.get('sessionInfo', {}).get('parameters', {}).get('numofguestsnew'))

    accommodationType = data.get('sessionInfo', {}).get('parameters', {}).get('roomtypenew')



    payload = {
            'cgst': 0,
            'sgst': 0,
            'igst': 0,
            'accountManager': 'Chatbot',
            'firstName': firstName,
            'lastName': '',
            'phone': phone,
            'email': email,
            'checkInDate': checkin_str,
            'checkOutDate': checkout_str,
            'noOfRooms': 1,
            'noOfPerson': noOfPerson,
            'noOfChildren': 0,
            'noOfPets': 0,
            'propertyName': 'Book Star Test',
            'source': 'Chatbot',
            'noOfExtraPerson': 0,
            'extraPersonCharge': 0,
            'createdDate': ist_timestamp_ms,
            'location': location,
            'alternativeLocation': '',
            'dietaryRequirement': '',
            "min": 0,
            "max": max,
            'roomType': '',
            'consultantPerson': '',
            'specialNotes': '',
            'bookingPropertyId': 237,
            'country': 'India',
            'roomRatePlanName': '',
            'roomPrice': 0,
            'totalAmount': 0,
            'taxAmount': 0,
            'advanceAmount': 0,
            'paymentStatus': 'NotPaid',
            'discountAmount': 0,
            'tdsFee': 0,
            'tcsFee': 0,
            'hotelmateCommissionAmount': 0,
            'address': {
                'country': 'India',
                'city': location,
                'locality': '',
                'postcode': '',
                'state': '',
                'streetName': '',
                'streetNumber': '',
                'suburb': ''
            },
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
            'roomId': 1078,
            'paymentReceived': False,
            'updatedDate': ist_timestamp_ms,
            'planCode': '',
            'organisationId': 1,
            'propertyId': 107,
            'policy': '<p>gjhgkgkj</p>'
        }
    
    response = r.post(url=AccommodationEnquiryApi, json=payload)
    try:
        
        if response.status_code in [200, 201]: 
            enquiry_data = response.json() 
            enquiry_id = enquiry_data.get('enquiryId')
                
            return enquiry_id
        else:
            result = f"code: {response.status_code}"
            return '''There might be going to slightly delay due to misinformation of some kind'''
    except Exception as e:
        return '''There might be going to slightly delay due to misinformation of some kind'''
        

