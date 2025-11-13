import requests
import os
r = requests.Session()
from helper import read_config

config = read_config()

def update_enquiry(data):
    specialNotes =  firstNameNew = data.get('sessionInfo', {}).get('parameters', {}).get('notes')
    
    unique_id = data.get('sessionInfo', {}).get('parameters', {}).get('collectphonenumber')
    
    email = data.get('sessionInfo', {}).get('parameters', {}).get('email')
    
    if email:
        if os.environ['ENV_VAR'] == 'TEST':
             
             AccomodationEnquiry = config['TestApi']['AccommodationEnquiryApi']
             AccommodationEnquiryStatusEmailApi = config['TestApi']['AccommodationEnquiryStatusEmailApi'].replace('{email}', email)
        elif os.environ['ENV_VAR'] == 'PRODUCTION':

            AccomodationEnquiry = config['ProductionApi']['AccommodationEnquiryApi']
            AccommodationEnquiryStatusEmailApi = config['ProductionApi']['AccommodationEnquiryStatusEmailApi'].replace('{email}', email)
        try:
            response = r.get(AccommodationEnquiryStatusEmailApi)
            if response.status_code in [200, 201]:
                enquiry_data = response.json()
                booking = enquiry_data[-1]
                notes = booking['specialNotes'] 
                booking['specialNotes'] = f"{notes} & {specialNotes}"
                if booking:
                    update_response = r.post(url=AccomodationEnquiry, json=booking)
                    return "Alright, noted."
                
            else:
                return "Sorry! seems no enquiry associated with this number"
        except Exception as e:
            return "1 No bookings for this Details. Try giving other credentials."
    else:
        if os.environ['ENV_VAR'] == 'TEST':
            AccomodationEnquiry = config['TestApi']['AccommodationEnquiryApi']
        
            AccommodationEnquiryStatusPhoneApi = config['TestApi']['AccommodationEnquiryStatusPhoneApi'].replace('{phone}', unique_id)
            
        elif os.environ['ENV_VAR'] == 'PRODUCTION':
                AccomodationEnquiry = config['ProductionApi']['AccommodationEnquiryApi']
                AccommodationEnquiryStatusPhoneApi = config['ProductionApi']['AccommodationEnquiryStatusPhoneApi'].replace('{phone}', unique_id)
        try:
            response = r.get(url=AccommodationEnquiryStatusPhoneApi)
            if response.status_code in [200, 201]:
                enquiry_data = response.json()
                
                booking = enquiry_data[-1]
                notes = booking['specialNotes']
                booking['specialNotes'] = f"{notes} & {specialNotes}"
                if booking:
                    update_response = r.post(url=AccomodationEnquiry, json=booking)
                    return "Alright, noted."
            else:
                return "Sorry! seems no enquiry associated with this number"
        except Exception as e:
            return "2 No bookings for this Details. Try giving other credentials."