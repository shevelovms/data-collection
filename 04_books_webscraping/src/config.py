from pathlib import Path

# Base settings
BASE_URL = "http://books.toscrape.com/"
DEFAULT_CATEGORY = "mystery_3"  # Example category slug for early lessons

# Politeness & caching
REQUESTS_CACHE_NAME = "requests_cache/books_to_scrape"
REQUESTS_CACHE_EXPIRE_SECS = 60 * 60 * 12  # 12 hours
RATE_LIMIT_SECONDS = 1.0  # be nice

# Headers
HEADERS = {
    "User-Agent": "DataCollectionMentor/1.0 (+learning project; contact: your_email@example.com)"
}

# Paths
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
