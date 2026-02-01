#!/usr/bin/env python3
"""Admin tools for Medical Warehouse."""

from src.database import get_session, Patient, MedicalImage
from datetime import datetime, timedelta

def admin_stats():
    """Show system statistics."""
    session = get_session()
    
    total_patients = session.query(Patient).count()
    total_images = session.query(MedicalImage).count()
    
    # Recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_patients = session.query(Patient).filter(Patient.created_at >= week_ago).count()
    recent_images = session.query(MedicalImage).filter(MedicalImage.uploaded_at >= week_ago).count()
    
    print("=" * 50)
    print("MEDICAL WAREHOUSE ADMIN DASHBOARD")
    print("=" * 50)
    print(f"?? Total Patients: {total_patients}")
    print(f"??? Total Images: {total_images}")
    print(f"?? New Patients (7 days): {recent_patients}")
    print(f"?? New Images (7 days): {recent_images}")
    print("-" * 50)
    
    # List recent patients
    print("\n?? Recent Patients:")
    recent = session.query(Patient).order_by(Patient.created_at.desc()).limit(5).all()
    for p in recent:
        print(f"  • {p.name} (ID: {p.id}), Registered: {p.created_at.date()}")
    
    # List recent images
    print("\n??? Recent Images:")
    recent_imgs = session.query(MedicalImage).order_by(MedicalImage.uploaded_at.desc()).limit(5).all()
    for img in recent_imgs:
        patient = session.query(Patient).filter_by(telegram_user_id=img.patient_id).first()
        patient_name = patient.name if patient else "Unknown"
        print(f"  • {patient_name}: {img.description[:50]}...")

def list_patients():
    """List all patients."""
    session = get_session()
    patients = session.query(Patient).all()
    
    print(f"\n?? All Patients ({len(patients)}):")
    print("-" * 50)
    
    for patient in patients:
        image_count = session.query(MedicalImage).filter_by(patient_id=patient.telegram_user_id).count()
        print(f"ID: {patient.id}")
        print(f"Name: {patient.name}")
        print(f"Age: {patient.age}, Gender: {patient.gender}")
        print(f"Telegram ID: {patient.telegram_user_id}")
        print(f"Images: {image_count}")
        print(f"Registered: {patient.created_at.date()}")
        print("-" * 30)

def cleanup_orphaned_files():
    """Remove image files not in database."""
    import os
    from pathlib import Path
    from src.config import IMAGE_DIR
    
    session = get_session()
    db_images = session.query(MedicalImage.file_path).all()
    db_paths = {str(path[0]) for path in db_images}
    
    print(f"Checking {IMAGE_DIR}...")
    
    orphaned = []
    for file_path in IMAGE_DIR.glob("**/*"):
        if file_path.is_file() and str(file_path) not in db_paths:
            orphaned.append(file_path)
    
    if orphaned:
        print(f"Found {len(orphaned)} orphaned files:")
        for f in orphaned[:10]:  # Show first 10
            print(f"  • {f.name}")
        
        if len(orphaned) > 10:
            print(f"  ... and {len(orphaned) - 10} more")
        
        response = input(f"\nDelete {len(orphaned)} orphaned files? (y/N): ")
        if response.lower() == 'y':
            for f in orphaned:
                f.unlink()
            print(f"Deleted {len(orphaned)} files")
    else:
        print("No orphaned files found")

if __name__ == "__main__":
    print("Medical Warehouse Admin Tools")
    print("1. Show statistics")
    print("2. List all patients")
    print("3. Cleanup orphaned files")
    
    choice = input("\nSelect option (1-3): ")
    
    if choice == '1':
        admin_stats()
    elif choice == '2':
        list_patients()
    elif choice == '3':
        cleanup_orphaned_files()
    else:
        print("Invalid choice")
