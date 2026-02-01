from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from pathlib import Path  # <-- ADD THIS IMPORT
import os

# Import config
try:
    from src.config import DATABASE_URL, BASE_DIR
except ImportError:
    # Fallback for direct execution
    DATABASE_URL = "sqlite:///data/medical.db"
    BASE_DIR = Path(__file__).parent.parent  # <-- Now Path is defined

Base = declarative_base()

class MedicalImage(Base):
    __tablename__ = "medical_images"
    
    id = Column(Integer, primary_key=True)
    telegram_file_id = Column(String, unique=True)
    file_path = Column(String)
    patient_id = Column(String)
    doctor_id = Column(String)
    image_type = Column(String)  # X-ray, MRI, CT, etc.
    description = Column(Text, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
class Patient(Base):
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True)
    telegram_user_id = Column(String, unique=True)
    name = Column(String)
    age = Column(Integer)
    gender = Column(String)
    medical_history = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

# Database engine
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    """Initialize database, create tables if they don't exist."""
    # Ensure data directory exists
    data_dir = BASE_DIR / "data"
    data_dir.mkdir(exist_ok=True)
    
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
    print(f"Database location: {DATABASE_URL}")
    return engine

def get_session():
    """Get a database session."""
    return SessionLocal()

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database ready!")