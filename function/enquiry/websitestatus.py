
import requests
import json
import datetime
import os
import helper

config = helper.read_config()

r = requests.Session()

def by_email(email: str, propertyId) -> str:
    if os.environ['ENV_VAR'] == 'TEST':
        PropertyAccommodationStatusByProperty = config['TestApi']['PropertyAccommodationStatusByProperty'] + f"?propertyId={propertyId}&email={email}"
        print(PropertyAccommodationStatusByProperty)
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
        PropertyAccommodationStatusByProperty = config['ProductionApi']['PropertyAccommodationStatusByProperty'] + f"?propertyId={propertyId}&email={email}"
        print(PropertyAccommodationStatusByProperty)
    try:
        response = r.get(PropertyAccommodationStatusByProperty)
        if response.status_code in [200, 201]:
            enquiry_data = response.json()
            booking = enquiry_data[-1]
            timestamp = booking["createdDate"]
            date = datetime.datetime.fromtimestamp(timestamp / 1000)
            formatted_date = date.strftime("%Y-%m-%d")
            booking_details = f'''
                Recent Booking Details:
                - Enquiry id: {booking['enquiryId']}
                - Name: {booking["fromName"]}
                - Email: {booking["email"]}
                - Number of Persons: {booking["noOfPerson"]}
                - Number of children's: {booking['noOfChildren']}
                - Check-in Date: {booking["checkInDate"]}
                - Check-out Date: {booking["checkOutDate"]}
                - Hotel: {booking['propertyName']}
                - Location: {booking["location"]}
                - Status: {booking["status"]}
                - Created Date: {formatted_date}
            '''
            return booking_details
        else:
            return "No bookings for this Details. Try giving other credentials."
    except Exception as e:
        return "No bookings for this Details. Try giving other credentials."

def by_phonenumber(unique_id: str, propertyId) -> str:
    if os.environ['ENV_VAR'] == 'TEST':
       PropertyAccommodationStatusByProperty = config['TestApi']['PropertyAccommodationStatusByProperty'] + f"?propertyId={propertyId}&phone={unique_id}"
       print(PropertyAccommodationStatusByProperty)
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
        PropertyAccommodationStatusByProperty = config['ProductionApi']['PropertyAccommodationStatusByProperty'] + f"?propertyId={propertyId}&phone={unique_id}"
        print(PropertyAccommodationStatusByProperty)
    try:
        response = r.get(PropertyAccommodationStatusByProperty)
        if response.status_code in [200, 201]:
            enquiry_data = response.json()
            booking = enquiry_data[-1]
            timestamp = booking["createdDate"]
            date = datetime.datetime.fromtimestamp(timestamp / 1000)
            formatted_date = date.strftime("%Y-%m-%d")
            booking_details = f'''
                Recent Booking Details:
                - Enquiry id: {booking['enquiryId']}
                - Name: {booking["fromName"]}
                - Phone: {booking["phone"]}
                - Number of Persons: {booking["noOfPerson"]}
                - Number of children's: {booking['noOfChildren']}
                - Hotel: {booking['propertyName']}
                - Location: {booking["location"]}
                - Check-in Date: {booking["checkInDate"]}
                - Check-out Date: {booking["checkOutDate"]}
                - Status: {booking["status"]}
                - Created Date: {formatted_date}
            '''
            return booking_details
        else:
            return "Sorry! seems no bookings for this Details. Try giving other details."
    except Exception as e:
        return "No bookings for this Details. Try giving other credentials."

def get_website_booking_status(data, propertyId) -> str:
    unique_id = data.get('sessionInfo', {}).get('parameters', {}).get('collectphonenumber')
    email = data.get('sessionInfo', {}).get('parameters', {}).get('email')
    newEmail = data.get('sessionInfo', {}).get('parameters', {}).get('enquirystatusemailnew')
    newPhoneNumber = data.get('sessionInfo', {}).get('parameters', {}).get('enquirystatusphnnew')
    if newEmail:
        return by_email(newEmail, propertyId)
    elif email:
        return by_email(email, propertyId)
    elif newPhoneNumber:
        return by_phonenumber(newPhoneNumber, propertyId)
    else:
        return by_phonenumber(unique_id, propertyId)
