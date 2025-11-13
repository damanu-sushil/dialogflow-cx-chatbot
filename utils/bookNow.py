import requests
import logging

from config.logging_config import setup_logger
logger = setup_logger(__name__)


def get_booking_url(propertyId):
    url = f'https://api.thehotelmate.co/api/thm/findByPropertyId/{propertyId}'
    
    response = requests.get(url)
    if response.status_code in [200, 201]:
        data = response.json()
        
        seo_name = data.get('seoFriendlyName')
        logger.info(f"propertyId: {propertyId}, seo friendly name: {seo_name}")
        landingUrl = f'https://bookone.io/{seo_name}'
        
        return landingUrl
    
    else:
        
        return None

