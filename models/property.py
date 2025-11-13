from datetime import datetime
from config.db_config import db

class PropertyDetails(db.Model):
    __tablename__ = "chatbot_property_details"

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    conversation_id = db.Column(db.String(255), nullable=False)
    property_id = db.Column(db.BigInteger, nullable=False)  # now a long
    property_name = db.Column(db.String(255), nullable=False)
    current_date = db.Column(db.DateTime, default=datetime.utcnow)
