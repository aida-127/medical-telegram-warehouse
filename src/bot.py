import logging
import asyncio
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from telethon import TelegramClient, events
from src.config import BOT_TOKEN, API_ID, API_HASH, IMAGE_DIR
from src.database import MedicalImage, Patient, get_session, init_db

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MedicalBot:
    def __init__(self):
        self.client = TelegramClient('medical_bot_session', API_ID, API_HASH)
        self.setup_handlers()
        
    def setup_handlers(self):
        """Setup event handlers for the bot."""
        
        @self.client.on(events.NewMessage(pattern='/start'))
        async def start_handler(event):
            """Handle /start command."""
            await event.reply(
                "🏥 **Medical Warehouse Bot**\n\n"
                "Welcome! I help doctors and patients manage medical images securely.\n\n"
                "**Commands:**\n"
                "/start - Show this message\n"
                "/register - Register as patient\n"
                "/upload - Upload medical image\n"
                "/myinfo - Show your information\n"
                "/help - Get help\n"
            )
            logger.info(f"User {event.sender_id} started the bot")
            
        @self.client.on(events.NewMessage(pattern='/register'))
        async def register_handler(event):
            """Handle patient registration."""
            await event.reply(
                "👤 **Patient Registration**\n\n"
                "To register, please provide:\n"
                "• Your full name\n"
                "• Age\n"
                "• Gender (M/F/O)\n\n"
                "Example reply:\n"
                "John Smith, 35, M"
            )
            
        @self.client.on(events.NewMessage(pattern='/help'))
        async def help_handler(event):
            """Handle /help command."""
            await event.reply(
                "🆘 **Help Guide**\n\n"
                "**How to use:**\n"
                "1. Register with /register\n"
                "2. Send medical images (X-ray, MRI, etc.)\n"
                "3. Add description in image caption\n\n"
                "**Commands:**\n"
                "/start - Welcome message\n"
                "/register - Register patient\n"
                "/upload - Upload instructions\n"
                "/myinfo - Your details\n\n"
                "**Privacy:** All data is encrypted and secure."
            )
            
        @self.client.on(events.NewMessage(pattern='/upload'))
        async def upload_handler(event):
            """Handle /upload command."""
            await event.reply(
                "📤 **Upload Instructions**\n\n"
                "To upload a medical image:\n"
                "1. Take a clear photo or select file\n"
                "2. Add caption with details:\n"
                "   • Image type (X-ray, MRI, etc.)\n"
                "   • Body part\n"
                "   • Any notes\n\n"
                "Example caption:\n"
                "Chest X-ray, difficulty breathing, 2024-01-15"
            )
            
        @self.client.on(events.NewMessage(pattern='/myinfo'))
        async def myinfo_handler(event):
            """Show user's information."""
            session = get_session()
            patient = session.query(Patient).filter_by(telegram_user_id=str(event.sender_id)).first()
            
            if patient:
                await event.reply(
                    f"📋 **Your Information**\n\n"
                    f"🆔 Patient ID: {patient.id}\n"
                    f"👤 Name: {patient.name}\n"
                    f"🎂 Age: {patient.age}\n"
                    f"⚧️ Gender: {patient.gender}\n"
                    f"📅 Registered: {patient.created_at.date()}\n"
                    f"🆔 Telegram ID: {patient.telegram_user_id}"
                )
            else:
                await event.reply(
                    "❌ You are not registered yet.\n"
                    "Use /register to create your patient profile."
                )
                
        @self.client.on(events.NewMessage)
        async def message_handler(event):
            """Handle all incoming messages."""
            # Check if it's a registration message (not a command)
            if event.message.text and ',' in event.message.text and 'register' not in event.message.text.lower():
                await self.process_registration(event)
            elif event.media:
                await self.handle_media(event)
                
    async def process_registration(self, event):
        """Process patient registration from text message."""
        try:
            text = event.message.text
            parts = [part.strip() for part in text.split(',')]
            
            if len(parts) >= 3:
                name = parts[0]
                age = int(parts[1])
                gender = parts[2].upper()
                
                # Validate gender
                if gender not in ['M', 'F', 'O']:
                    await event.reply("❌ Gender must be M (Male), F (Female), or O (Other)")
                    return
                    
                # Save to database
                session = get_session()
                
                # Check if already registered
                existing = session.query(Patient).filter_by(telegram_user_id=str(event.sender_id)).first()
                if existing:
                    await event.reply("✅ You are already registered!")
                    return
                    
                patient = Patient(
                    telegram_user_id=str(event.sender_id),
                    name=name,
                    age=age,
                    gender=gender
                )
                
                session.add(patient)
                session.commit()
                
                await event.reply(
                    f"✅ **Registration Successful!**\n\n"
                    f"Welcome {name}!\n"
                    f"Patient ID: {patient.id}\n"
                    f"Age: {age}\n"
                    f"Gender: {gender}\n\n"
                    f"You can now upload medical images."
                )
                logger.info(f"Registered patient: {name} (ID: {event.sender_id})")
                
            else:
                await event.reply(
                    "❌ Please use format: Name, Age, Gender\n"
                    "Example: John Smith, 35, M"
                )
                
        except ValueError:
            await event.reply("❌ Age must be a number")
        except Exception as e:
            logger.error(f"Registration error: {e}")
            await event.reply("❌ Registration failed. Please try again.")
                
    async def handle_media(self, event):
        """Handle media messages (images)."""
        try:
            # Check if user is registered
            session = get_session()
            patient = session.query(Patient).filter_by(telegram_user_id=str(event.sender_id)).first()
            
            if not patient:
                await event.reply(
                    "❌ You need to register first!\n"
                    "Send: Your Name, Age, Gender\n"
                    "Example: John Smith, 35, M"
                )
                return
                
            # Download the media
            file_path = await event.download_media(file=IMAGE_DIR)
            logger.info(f"Downloaded image from {event.sender_id}: {file_path}")
            
            # Get description from caption or use default
            description = event.message.text or "Medical image"
            
            # Save to database
            medical_image = MedicalImage(
                telegram_file_id=str(event.message.media.document.id) if hasattr(event.message.media, 'document') else "photo",
                file_path=str(file_path),
                patient_id=str(event.sender_id),
                description=description,
                image_type="Unknown"  # Could parse from description
            )
            
            session.add(medical_image)
            session.commit()
            
            await event.reply(
                f"✅ **Image Saved Successfully!**\n\n"
                f"📁 File: {file_path.name}\n"
                f"📝 Description: {description}\n"
                f"👤 Patient: {patient.name}\n"
                f"🆔 Patient ID: {patient.id}\n"
                f"📅 Saved at: {medical_image.uploaded_at.strftime('%Y-%m-%d %H:%M')}"
            )
            
            logger.info(f"Saved medical image for patient {patient.name}")
            
        except Exception as e:
            logger.error(f"Error handling media: {e}", exc_info=True)
            await event.reply(f"❌ Error saving image: {str(e)}")
            
    async def start(self):
        """Start the bot."""
        await self.client.start(bot_token=BOT_TOKEN)
        
        me = await self.client.get_me()
        logger.info(f"✅ Bot started: @{me.username}")
        logger.info(f"✅ Bot ID: {me.id}")
        logger.info(f"✅ Bot name: {me.first_name}")
        
        print("\n" + "="*50)
        print("MEDICAL WAREHOUSE BOT IS RUNNING!")
        print("="*50)
        print(f"Bot: @{me.username}")
        print(f"Commands: /start, /register, /upload, /help, /myinfo")
        print("Press Ctrl+C to stop")
        print("="*50 + "\n")
        
        # Keep the bot running
        await self.client.run_until_disconnected()

def main():
    """Main function to run the bot."""
    print("Starting Medical Telegram Warehouse Bot...")
    
    # Initialize database
    try:
        init_db()
        print("✅ Database initialized")
    except Exception as e:
        print(f"❌ Database error: {e}")
        return
    
    # Create and start bot
    bot = MedicalBot()
    
    try:
        asyncio.run(bot.start())
    except KeyboardInterrupt:
        print("\n\nBot stopped by user")
    except Exception as e:
        print(f"\n❌ Bot crashed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()