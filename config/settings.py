import os
import sys
import logging
from dotenv import load_dotenv

# Load env
load_dotenv()

# Set Google credentials
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "./keys/service_key.json"
os.environ["ENV_VAR"] = os.getenv("ENV_VAR", "PRODUCTION")

# Advanced logging format
LOG_FORMAT = (
    "%(asctime)s | %(levelname)-8s | %(name)s | %(filename)s:%(lineno)d | %(funcName)s | %(message)s"
)

logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger("flask-app")
