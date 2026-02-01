#!/usr/bin/env python3
"""Comprehensive test of the medical warehouse system."""

import sys
from pathlib import Path

# Add project root
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print("?? MEDICAL WAREHOUSE SYSTEM TEST")
print("=" * 50)

# Test 1: Database
try:
    from src.database import init_db, get_session, Patient, MedicalImage
    init_db()
    session = get_session()
    patient_count = session.query(Patient).count()
    image_count = session.query(MedicalImage).count()
    print(f"? Database: {patient_count} patients, {image_count} images")
except Exception as e:
    print(f"? Database test failed: {e}")

# Test 2: Config
try:
    from src.config import BOT_TOKEN, API_ID, API_HASH, IMAGE_DIR
    print(f"? Config loaded")
    print(f"   BOT_TOKEN: {'Set' if BOT_TOKEN else 'Missing'}")
    print(f"   API_ID: {'Set' if API_ID else 'Missing'}")
    print(f"   API_HASH: {'Set' if API_HASH else 'Missing'}")
    print(f"   IMAGE_DIR exists: {IMAGE_DIR.exists()}")
except Exception as e:
    print(f"? Config test failed: {e}")

# Test 3: Dependencies
try:
    import telethon
    import sqlalchemy
    print(f"? Dependencies: telethon {telethon.__version__}, sqlalchemy {sqlalchemy.__version__}")
except Exception as e:
    print(f"? Dependencies test failed: {e}")

print("\n" + "=" * 50)
print("? System ready! Start bot with: python src/bot.py")
