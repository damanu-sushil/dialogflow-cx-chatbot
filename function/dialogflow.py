import logging
import json
from keys.secret_key import get_bigquery_client, get_token
import requests
from datetime import datetime, timezone,timedelta
import os
from helper import read_config
import helper

r = requests.session()

config = read_config()

from config.logging_config import setup_logger
logger = setup_logger(__name__)

THM_DF_AGENT = os.getenv("THM_DF_AGENT", "e2f46998-246d-4046-aee3-65c992b363ea")
WEBSITE_DF_AGENT = os.getenv("WEBSITE_DF_AGENT", "8bb6c52c-8667-4a24-a789-4cd78b154c96")

def get_messenger_data(data):
    """
    Extract session details from the provided data.
    """
    session_info = data.get('sessionInfo', {}).get('session')
    if session_info:
        session_details = session_info.split("sessions/")[1]
        return session_details
    return None

def extract_utterances(json_data):
    """
    Extract user and agent utterances from the JSON data.
    """
    
    interactions = json_data.get("interactions", [])
    extracted_data = []

    try:
        greeting = interactions[-1]['response']['queryResult']['generativeInfo']['actionTracingInfo']['actions'][0]['agentUtterance']['text']
        property_name = greeting.split('.')[0][34:]
    except (IndexError, KeyError) as e:
        logger.error(f"Error extracting greeting: {e}")
        property_name = None

    for interaction in interactions:
        try:
            user_utterance = interaction['request']['queryInput']['text']['text']
            response_messages = interaction['response']['queryResult']['responseMessages']
            agent_utterances = [msg['text']['text'][0] for msg in response_messages if 'text' in msg and 'text' in msg['text']]

            for agent_utterance in agent_utterances:
                extracted_data.append({
                    "userUtterance": user_utterance,
                    "agentUtterance": agent_utterance
                })
        except KeyError as e:
            logger.error(f"KeyError encountered while processing interactions: {e}")
            continue

    extracted_data.reverse()
    return extracted_data

def get_payload(session_id, propertyName):
    """
    Retrieve payload from the Dialogflow API and prepare it for external API.
    """
    if os.environ['ENV_VAR'] == 'TEST':
        ChatbotUserDataSaveApi = config['TestApi']['ChatbotUserDataSaveApi']
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
        ChatbotUserDataSaveApi = config['ProductionApi']['ChatbotUserDataSaveApi']
        
    access_token = get_token()

    current_timestamp_utc = datetime.now(timezone.utc)
    ist_offset = timedelta(hours=5, minutes=30)
    current_timestamp_ist = current_timestamp_utc + ist_offset
    timestamp_ist = int(current_timestamp_ist.timestamp()) * 1000

    if not session_id:
        logger.error("Invalid session-id")
        return None

    url = f"https://asia-south1-dialogflow.googleapis.com/v3beta1/projects/impactful-name-306810/locations/asia-south1/agents/{THM_DF_AGENT}/conversations/{session_id}"

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    
    complete : bool = False
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        result = extract_utterances(data)

        output_payload = {
            "conversationId": str(session_id),
            "propertyName": propertyName,
            "interactions": result,
            "enquiryTime": timestamp_ist,
            "status": 'in progress',
            "updatedBy": None,
            "complete": complete
        }

        json_payload = json.dumps(output_payload, indent=4)
        response = r.post(url=ChatbotUserDataSaveApi, headers=headers, json=output_payload)

        if response.status_code in [200, 201]:
            logger.info("Conversation added to CRM.")
    
            return json_payload
        else:
            logger.error(f"External API response: {response.status_code}, {response.text}")
            return json_payload
    else:
        logger.error(f"Error from Dialogflow API: {response.status_code}, {response.text}")
        return None

def update_bigquery_table(conversation_id, payload, property_name):
    """
    Update the BigQuery table with the conversation data.
    """
    client = get_bigquery_client()
    dataset_id = 'chatbot_history'
    table_id = 'user_data'
    table_ref = client.dataset(dataset_id).table(table_id)
    table = client.get_table(table_ref)

    current_timestamp_utc = datetime.now(timezone.utc)
    ist_offset = timedelta(hours=5, minutes=30)
    current_timestamp_ist = current_timestamp_utc + ist_offset
    current_time = int(current_timestamp_ist.timestamp())

    new_row = [
        {
            "conversationId": conversation_id,
            "propertyName": property_name,
            "interactions": json.dumps(payload['interactions']),
            "enquiryTime": current_time,
            "status": "In progress",
            "updatedBy": None,
            "complete": False
        }
    ]

    errors = client.insert_rows_json(table, new_row)
    if errors:
        logger.error(f"Error inserting rows: {errors}")
        return f"Error inserting rows: {errors}"
    else:
        return "Successfully inserted row."

def get_website_payload(session_id, propertyName):
    """
    Retrieve payload from the Dialogflow API and prepare it for external API.
    """
    if os.environ['ENV_VAR'] == 'TEST':
        ChatbotUserDataSaveApi = config['TestApi']['ChatbotUserDataSaveApi']
    elif os.environ['ENV_VAR'] == 'PRODUCTION':
        ChatbotUserDataSaveApi = config['ProductionApi']['ChatbotUserDataSaveApi']

    access_token = get_token()

    current_timestamp_utc = datetime.now(timezone.utc)
    ist_offset = timedelta(hours=5, minutes=30)
    current_timestamp_ist = current_timestamp_utc + ist_offset
    timestamp_ist = int(current_timestamp_ist.timestamp()) * 1000

    if not session_id:
        logger.error("Invalid session-id")
        return None

    url = f"https://asia-south1-dialogflow.googleapis.com/v3beta1/projects/impactful-name-306810/locations/asia-south1/agents/{WEBSITE_DF_AGENT}/conversations/{session_id}"

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    complete: bool = False
    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        data = response.json()
        result = extract_utterances(data)

        output_payload = {
            "conversationId": str(session_id),
            "propertyName": propertyName,
            "interactions": result,
            "enquiryTime": timestamp_ist,
            "status": 'in progress',
            "updatedBy": None,
            "complete": complete
        }

        json_payload = json.dumps(output_payload, indent=4)
        response = r.post(url=ChatbotUserDataSaveApi, headers=headers, json=output_payload)

        if response.status_code in [200, 201]:
            logger.info("Conversation added to CRM.")

            return json_payload
        else:
            logger.error(f"External API response: {response.status_code}, {response.text}")
            return json_payload
    else:
        logger.error(f"Error from Dialogflow API: {response.status_code}, {response.text}")
        return None