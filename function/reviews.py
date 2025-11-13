import requests
from flask import jsonify

def get_reviews(hotel_name, city, country, GOOGLE_API_KEY ='AIzaSyD76Ocky2MYrAcI-f9H3XbxzsrSB0TsbJI'):
    if not hotel_name or not city or not country:
        return jsonify({'error': 'Missing required parameters'}), 400

    # Step 1: Search for the place using Google Places API
    place_search_url = (
        f"https://maps.googleapis.com/maps/api/place/textsearch/json"
        f"?query={hotel_name}+in+{city}+{country}&key={GOOGLE_API_KEY}"
    )
    
    response = requests.get(place_search_url)
    results = response.json()

    if not results.get('results'):
        return jsonify({'error': 'No places found'}), 404

    place_id = results['results'][0]['place_id']

    # Step 2: Get reviews for the place using the Place ID
    place_details_url = (
        f"https://maps.googleapis.com/maps/api/place/details/json"
        f"?place_id={place_id}&fields=reviews&key={GOOGLE_API_KEY}"
    )
    
    response = requests.get(place_details_url)
    place_details = response.json()

    reviews = place_details.get('result', {}).get('reviews', [])
    
    return reviews