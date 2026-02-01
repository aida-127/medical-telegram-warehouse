#!/usr/bin/env python3
"""Simple bot to test connection."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from telethon import TelegramClient
    from src.config import BOT_TOKEN, API_ID, API_HASH
    print("? All imports successful")
except ImportError as e:
    print(f"? Import error: {e}")
    sys.exit(1)

async def main():
    print("Testing Telegram connection...")
    print(f"Token length: {len(BOT_TOKEN)}")
    print(f"API ID: {API_ID}")
    print(f"API Hash: {API_HASH[:10]}...")
    
    client = TelegramClient('test_session', API_ID, API_HASH)
    
    try:
        await client.start(bot_token=BOT_TOKEN)
        me = await client.get_me()
        print(f"\n? Connection successful!")
        print(f"Bot username: @{me.username}")
        print(f"Bot name: {me.first_name}")
        print(f"Bot ID: {me.id}")
        
        # Send a test message to yourself
        await client.send_message(me.id, "?? Medical bot is online and working!")
        print("? Test message sent")
        
        await client.disconnect()
        print("? Disconnected cleanly")
        
    except Exception as e:
        print(f"\n? Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(main())
