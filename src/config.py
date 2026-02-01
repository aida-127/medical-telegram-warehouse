import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
IMAGE_DIR = DATA_DIR / "raw" / "images"
LOG_DIR = BASE_DIR / "logs"

# Telegram configuration
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_ID = os.getenv("TELEGRAM_API_ID")
API_HASH = os.getenv("TELEGRAM_API_HASH")

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/medical.db")

# Create necessary directories
for directory in [DATA_DIR, IMAGE_DIR, LOG_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

print(f"? Config loaded. Base directory: {BASE_DIR}")
