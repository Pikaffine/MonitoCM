import os
from dotenv import load_dotenv

load_dotenv()

MKM_APP_TOKEN = os.getenv("MKM_APP_TOKEN", "")
MKM_APP_SECRET = os.getenv("MKM_APP_SECRET", "")
MKM_ACCESS_TOKEN = os.getenv("MKM_ACCESS_TOKEN", "")
MKM_ACCESS_SECRET = os.getenv("MKM_ACCESS_SECRET", "")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", "30"))

MKM_BASE_URL = "https://api.cardmarket.com/ws/v2.0"

# Condition mapping: user-friendly name -> MKM API condition code
CONDITION_MAP = {
    "MT": "MT",
    "Mint": "MT",
    "NM": "NM",
    "Near Mint": "NM",
    "EX": "EX",
    "Excellent": "EX",
    "GD": "GD",
    "Good": "GD",
    "LP": "LP",
    "Light Played": "LP",
    "PL": "PL",
    "Played": "PL",
    "PO": "PO",
    "Poor": "PO",
}

# Condition ranking (lower = better condition)
CONDITION_RANK = {
    "MT": 1,
    "NM": 2,
    "EX": 3,
    "GD": 4,
    "LP": 5,
    "PL": 6,
    "PO": 7,
}

# Language mapping: name -> MKM language ID
LANGUAGE_MAP = {
    "English": 1,
    "French": 2,
    "German": 3,
    "Spanish": 4,
    "Italian": 5,
    "Simplified Chinese": 6,
    "Japanese": 7,
    "Portuguese": 8,
    "Russian": 9,
    "Korean": 10,
    "Traditional Chinese": 11,
    "Dutch": 12,
    "Polish": 13,
    "Czech": 14,
    "Hungarian": 15,
}
