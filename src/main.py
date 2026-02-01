#!/usr/bin/env python3
"""
Medical Telegram Warehouse - Main Entry Point
"""
import sys
import os

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def main():
    print("=" * 50)
    print("MEDICAL TELEGRAM WAREHOUSE")
    print("=" * 50)
    
    # Check if .env exists
    if not os.path.exists(".env"):
        print("\n??  WARNING: .env file not found!")
        print("Please copy .env.example to .env and add your credentials")
        print("Then run: python src/bot.py")
        return
    
    # Try to import and run the bot
    try:
        from src.bot import main as bot_main
        bot_main()
    except ImportError as e:
        print(f"\n? Import error: {e}")
        print("Make sure all dependencies are installed:")
        print("pip install -r requirements.txt")
    except Exception as e:
        print(f"\n? Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
