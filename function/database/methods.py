from datetime import datetime
from dateutil.parser import parse
from config.db_config import db
from models.property import PropertyDetails

def insert_into_mysql(rows_to_insert, session_id: str = None):
    """
    Insert or update PropertyDetails records in the database.
    If session_id exists -> update the row.
    Otherwise -> insert a new row.
    """
    try:
        for row in rows_to_insert:
            # Normalize date
            current_date = row.get("currentDate", datetime.utcnow())
            if isinstance(current_date, str):
                try:
                    current_date = parse(current_date)
                except Exception as e:
                    print(f"Date parse error: {e}")
                    current_date = datetime.utcnow()

            # If session_id provided -> try fetch existing record
            existing_record = None
            if session_id:
                existing_record = PropertyDetails.query.filter_by(conversation_id=session_id).first()

            if existing_record:
                # Update existing row
                existing_record.property_id = int(row["propertyId"]) if row.get("propertyId") else None
                existing_record.property_name = row["propertyName"]
                existing_record.current_date = current_date
            else:
                # Insert new row
                new_record = PropertyDetails(
                    conversation_id=row["conversationId"],
                    property_id=int(row["propertyId"]) if row.get("propertyId") else None,
                    property_name=row["propertyName"],
                    current_date=current_date
                )
                db.session.add(new_record)

        db.session.commit()
        return True
    except Exception as e:
        db.session.rollback()
        print(f"MySQL Insert/Update Error: {e}")
        return False



def extract_from_mysql(sessionId):
    """
    Fetch the latest PropertyDetails record for a given conversationId.
    Returns a dict instead of a list.
    """
    try:
        record = (
            PropertyDetails.query
            .filter_by(conversation_id=sessionId)
            .order_by(PropertyDetails.id.desc())
            .first()
        )

        if record:
            return {
                "propertyId": record.property_id,
                "propertyName": record.property_name,
                "currentDate": record.current_date
            }
        return None
    except Exception as e:
        print(f"MySQL Fetch Error: {e}")
        return None