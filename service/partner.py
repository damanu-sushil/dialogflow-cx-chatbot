from google.cloud import bigquery

# Initialize BigQuery client
client = bigquery.Client()

# Define dataset and table
DATASET_ID = 'ota_property'
TABLE_ID = 'instant_booking_properties'


def get_properties_service(project_id, page_number, page_size, logger):
    """Fetch paginated property list from BigQuery."""
    try:
        # Calculate offset
        offset = (page_number - 1) * page_size

        # Query for paginated properties
        query = f"""
            SELECT propertyId, propertyName, url 
            FROM `{project_id}.{DATASET_ID}.{TABLE_ID}`
            LIMIT {page_size} OFFSET {offset}
        """

        query_job = client.query(query)
        results = query_job.result()

        list_of_properties = [
            {
                'propertyId': row['propertyId'],
                'propertyName': row['propertyName'],
                'url': row['url']
            }
            for row in results
        ]

        # Get total row count
        count_query = f"""
            SELECT COUNT(*) as total 
            FROM `{project_id}.{DATASET_ID}.{TABLE_ID}`
        """
        count_job = client.query(count_query)
        total_results = list(count_job.result())[0]['total']

        # Calculate total pages
        total_pages = (total_results + page_size - 1) // page_size

        return {
            'listOfProperty': list_of_properties,
            'pageNumber': page_number,
            'pageSize': page_size,
            'totalElement': total_results,
            'totalPages': total_pages
        }

    except Exception as e:
        logger.error(f"Error fetching properties: {e}")
        raise
