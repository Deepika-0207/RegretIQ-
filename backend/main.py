import os
from pathlib import Path
from dotenv import load_dotenv
from hindsight_client import Hindsight

# Load environment variables
BACKEND_DIR = Path(__file__).resolve().parent
load_dotenv(BACKEND_DIR / ".env")

# Get credentials
API_KEY = os.getenv("HINDSIGHT_API_KEY")

BASE_URL = os.getenv(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.ai"
)

BANK_ID = os.getenv("HINDSIGHT_BANK_ID")

# Validate configuration
if not API_KEY:
    raise ValueError("API key is missing")

if not BANK_ID:
    raise ValueError("Bank ID is missing")

# Connect to Hindsight
client = Hindsight(
    base_url=BASE_URL,
    api_key=API_KEY
)