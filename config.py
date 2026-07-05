import os
from dotenv import load_dotenv

load_dotenv()  # reads .env file into environment variables

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")

# Free model via OpenRouter - same one Hermes is using
LLM_MODEL = "nvidia/nemotron-3-super-120b-a12b:free"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

POLYMARKET_ACTOR_ID = "scrapemint/polymarket-market-monitor"

# Assets and markets we care about
ASSETS = ["BTC", "ETH"]
PREDICTION_MARKETS = ["polymarket", "kalshi"]

# Kronos model size - "small" is fastest, good for a 5-7 day project
KRONOS_MODEL = "NeoQuasar/Kronos-small"
KRONOS_TOKENIZER = "NeoQuasar/Kronos-Tokenizer-base"
KRONOS_MAX_CONTEXT = 512  # hard limit from Kronos docs - don't feed more bars than this

# Risk management
KELLY_FRACTION = 0.5  # "half-Kelly" - full Kelly is too aggressive for real money, this is standard practice

if not OPENROUTER_API_KEY:
    raise ValueError("Missing OPENROUTER_API_KEY - check your .env file")
if not APIFY_API_TOKEN:
    raise ValueError("Missing APIFY_API_TOKEN - check your .env file")