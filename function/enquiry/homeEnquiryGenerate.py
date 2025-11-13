
from datetime import datetime, timedelta, timezone
import pytz
import requests
import json
import os
from function.dateValidation import parse_date_updated
from helper import read_config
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


def get_enquiry_id(data):
    if os.environ['ENV_VAR'] == 'TEST':
        AccommodationEnquiryApi = config['TestApi']['AccommodationEnquiryApi']
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
        AccommodationEnquiryApi = config['ProductionApi']['AccommodationEnquiryApi']
    
    fullName = data.get('sessionInfo', {}).get('parameters', {}).get('firstname')
    firstName, lastName = modify_name(fullName)
    # lastName = data.get('sessionInfo', {}).get('parameters', {}).get('lastname')
    email = data.get('sessionInfo', {}).get('parameters', {}).get('email')
    newEmail = data.get('sessionInfo', {}).get('parameters', {}).get('emailnew')
    max = data.get('sessionInfo', {}).get('parameters', {}).get('budget')
    phone = data.get('sessionInfo', {}).get('parameters', {}).get('collectphonenumber', '')
    location = data.get('sessionInfo', {}).get('parameters', {}).get('location')
    # fullName = f"{firstName} {lastName}"
    checkin_date = str(data.get('sessionInfo', {}).get('parameters', {}).get('checkindate'))
    
    # specialNotes = data.get('sessionInfo', {}).get('parameters', {}).get('amenities')[0]
    checkout_date = str(data.get('sessionInfo', {}).get('parameters', {}).get('checkoutdate'))

    checkin_str = parse_date_updated(checkin_date)
    checkout_str = parse_date_updated(checkout_date)
                
    utc_now = datetime.now(timezone.utc)
    ist_timezone = pytz.timezone('Asia/Kolkata')
    ist_now = utc_now.astimezone(ist_timezone)
    # ist_time = ist_now.strftime('%Y-%m-%d %H:%M:%S')
    ist_timestamp = ist_now.timestamp()
    ist_timestamp_ms = int(ist_now.timestamp() * 1000)
                
    noOfPerson = int(data.get('sessionInfo', {}).get('parameters', {}).get('numofguests'))

    accommodationType = data.get('sessionInfo', {}).get('parameters', {}).get('roomtype')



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
            return result
    except Exception as e:
        return '''There might be going to slightly delay due to misinformation of some kind'''
        

