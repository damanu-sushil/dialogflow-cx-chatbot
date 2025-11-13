from flask import Flask
from config.db_config import init_app, db
from models.property import PropertyDetails
from flask_cors import CORS
from routes.chatbot import blp as chatbot
from routes.website import blp as website
from config.logging_config import setup_logger
import logging
from flask_smorest import Api
import os
from dotenv import load_dotenv

# Load env
load_dotenv(override=True)

# Set Google credentials
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "./keys/service_key.json")
os.environ["ENV_VAR"] = os.getenv("ENV_VAR", "PRODUCTION")

# Initialize global logging
logger = setup_logger(__name__)


app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
CORS(app)

# Database setup
init_app(app)
with app.app_context():
    db.create_all()
    logger.info("Database tables created successfully")

app.config["API_TITLE"] = "Chatbot API"
app.config["API_VERSION"] = "1.0.0"
app.config["OPENAPI_VERSION"] = "3.0.3"
app.config["OPENAPI_URL_PREFIX"] = "/"
app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui/index.html"
app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
app.config["OPENAPI_REDOC_PATH"] = "/redoc"
app.config["OPENAPI_REDOC_URL"] = "https://cdn.jsdelivr.net/npm/redoc/bundles/redoc.standalone.js"

api = Api(app)

@app.route("/")
def home():
    logger.info("Home route accessed")
    return {"message": "Welcome to the hotelmate chatbot"}


api.register_blueprint(website, url_prefix="/api/website")
api.register_blueprint(chatbot, url_prefix="/api/chatbot")

# Make Flask's internal logger use the same format/handlers
app.logger.handlers = logging.getLogger().handlers
app.logger.setLevel(logging.INFO)

if __name__ == "__main__":
    logger.info("Starting ChatbotApplication ...")
    app.run(debug=True)
    
