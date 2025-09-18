import os
from dotenv import load_dotenv

load_dotenv()

# Search parameters
INDUSTRY = "restaurant"
LOCATIONS = ["New York", "Florida", "London"]
MAX_RESULTS = 2000

# Scraping settings
DELAY_BETWEEN_REQUESTS = 2  # seconds
MAX_RETRIES = 3
TIMEOUT = 30

# Output settings
OUTPUT_FORMAT = "csv"  # or "excel"
OUTPUT_FILENAME = f"google_maps_{INDUSTRY}_{'_'.join(LOCATIONS).lower().replace(' ', '_')}"

# Validation settings
VERIFY_EMAILS = True
VERIFY_PHONES = True
REMOVE_DUPLICATES = True

# Proxy settings (if needed)
USE_PROXY = False
PROXY_LIST = []  # Add your proxies here if needed