import os
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from urllib.parse import quote_plus

# Load environment variables
load_dotenv()

db = SQLAlchemy()

def init_app(app):
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT", 3306)
    schema = os.getenv("DB_SCHEMA")

    encoded_password = quote_plus(password) if password else ""

    uri = f"mysql+mysqlconnector://{user}:{encoded_password}@{host}:{port}/{schema}"

    app.config["SQLALCHEMY_DATABASE_URI"] = uri
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_pre_ping": True,      # checks connection before each use
        "pool_recycle": 280,        # reconnects periodically
        "pool_size": 10,            # adjust for concurrency
        "max_overflow": 20,         # allows burst connections
    }

    db.init_app(app)
