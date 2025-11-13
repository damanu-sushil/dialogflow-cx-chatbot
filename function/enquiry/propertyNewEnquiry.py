
from datetime import datetime, timedelta, timezone
import requests
import os
import pytz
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

def get_property_new_enquiry_id(data,propertyId,propertyName):
    if os.environ['ENV_VAR'] == 'TEST':
            
            AccommodationEnquiryApi = config['TestApi']['AccommodationEnquiryApi']
            PropertyApi = config['TestApi']['PropertyApi'].replace('{propertyId}', str(propertyId))
            RoomsApi = config['TestApi']['RoomsApi'].replace('{propertyId}', str(propertyId))
            RoomPlanApi = config['TestApi']['RoomPlanApi'].replace('{propertyId}', str(propertyId))
            
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
            
            AccommodationEnquiryApi = config['ProductionApi']['AccommodationEnquiryApi']
            PropertyApi = config['ProductionApi']['PropertyApi'].replace('{propertyId}',str(propertyId))
            RoomsApi = config['ProductionApi']['RoomsApi'].replace('{propertyId}', str(propertyId))
            RoomPlanApi = config['ProductionApi']['RoomPlanApi'].replace('{propertyId}', str(propertyId))
    
    fullName = data.get('sessionInfo', {}).get('parameters', {}).get('firstnamenew')
    firstName, LastName = modify_name(fullName)
    email = data.get('sessionInfo', {}).get('parameters', {}).get('emailnew')
    
    max = data.get('sessionInfo', {}).get('parameters', {}).get('budgetnew')
    phone = data.get('sessionInfo', {}).get('parameters', {}).get('phonenumbernew')
    
    checkin_date = data.get('sessionInfo', {}).get('parameters', {}).get('checkindatenew')
    
    specialNotes = data.get('sessionInfo', {}).get('parameters', {}).get('amenitiesnew')[0]
    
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
    noOfChild = int(data.get('sessionInfo', {}).get('parameters', {}).get('numofchildnew'))
    accommodationType = data.get('sessionInfo', {}).get('parameters', {}).get('roomtypenew')

    property_response = r.get(PropertyApi)

    if property_response.status_code in [200,201]:
        print(property_response.status_code)
        property_data = property_response.json()
    
        location = property_data.get('address',{}).get('city')
        address = property_data.get('address')
        

        room_response = r.get(RoomsApi)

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
                

    payload = {
            'cgst': 0,
            'sgst': 0,
            'igst': 0,
            'accountManager': 'Chatbot',
            'firstName': firstName,
            'lastName': LastName,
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
            'fromName': fullName,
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
    try:
        
        if response.status_code in [200, 201]: 
            enquiry_data = response.json() 
            enquiry_id = enquiry_data.get('enquiryId')
                
            return enquiry_id
        else:
            result = f"code: {response.status_code}"
            print(result)
            return '''There might be going to slightly delay due to misinformation of some kind'''
    except Exception as e:
        print("Exception code" ,e)
        return '''There might be going to slightly delay due to misinformation of some kind'''
        

