#!/usr/bin/env python3
"""Web dashboard for Medical Warehouse."""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pathlib import Path
import sys

# Add project root
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.database import get_session, Patient, MedicalImage
from src.config import IMAGE_DIR, BASE_DIR

app = FastAPI(title="Medical Warehouse Dashboard")

# Mount static files
static_dir = BASE_DIR / "api" / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Main dashboard page."""
    html = '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Medical Warehouse Dashboard</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .container { max-width: 1200px; margin: 0 auto; }
            .stats { display: flex; gap: 20px; margin-bottom: 30px; }
            .stat-card { 
                background: #f5f5f5; 
                padding: 20px; 
                border-radius: 10px;
                flex: 1;
                text-align: center;
            }
            .stat-number { font-size: 2em; font-weight: bold; color: #2c3e50; }
            .stat-label { color: #7f8c8d; }
            table { width: 100%; border-collapse: collapse; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background-color: #3498db; color: white; }
            .image-preview { max-width: 100px; border-radius: 5px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>?? Medical Warehouse Dashboard</h1>
            
            <div class="stats" id="stats">
                <!-- Stats will be loaded by JavaScript -->
            </div>
            
            <h2>Recent Patients</h2>
            <table id="patients-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Age</th>
                        <th>Gender</th>
                        <th>Registered</th>
                        <th>Images</th>
                    </tr>
                </thead>
                <tbody>
                    <!-- Data will be loaded by JavaScript -->
                </tbody>
            </table>
            
            <h2>Recent Images</h2>
            <table id="images-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Patient</th>
                        <th>Description</th>
                        <th>Type</th>
                        <th>Uploaded</th>
                        <th>Preview</th>
                    </tr>
                </thead>
                <tbody>
                    <!-- Data will be loaded by JavaScript -->
                </tbody>
            </table>
        </div>
        
        <script>
            async function loadData() {
                // Load stats
                const statsRes = await fetch('/api/stats');
                const stats = await statsRes.json();
                
                document.getElementById('stats').innerHTML = 
                    <div class="stat-card">
                        <div class="stat-number">\</div>
                        <div class="stat-label">Patients</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">\</div>
                        <div class="stat-label">Medical Images</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">\</div>
                        <div class="stat-label">New Patients (7 days)</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">\</div>
                        <div class="stat-label">New Images (7 days)</div>
                    </div>
                ;
                
                // Load patients
                const patientsRes = await fetch('/api/patients?limit=10');
                const patients = await patientsRes.json();
                
                let patientsHTML = '';
                patients.forEach(p => {
                    patientsHTML += 
                        <tr>
                            <td>\</td>
                            <td>\</td>
                            <td>\</td>
                            <td>\</td>
                            <td>\</td>
                            <td>\</td>
                        </tr>
                    ;
                });
                document.querySelector('#patients-table tbody').innerHTML = patientsHTML;
                
                // Load images
                const imagesRes = await fetch('/api/images?limit=10');
                const images = await imagesRes.json();
                
                let imagesHTML = '';
                images.forEach(img => {
                    imagesHTML += 
                        <tr>
                            <td>\</td>
                            <td>\</td>
                            <td>\\</td>
                            <td>\</td>
                            <td>\</td>
                            <td><img src="/api/image/\/thumb" class="image-preview"></td>
                        </tr>
                    ;
                });
                document.querySelector('#images-table tbody').innerHTML = imagesHTML;
            }
            
            // Load data on page load
            document.addEventListener('DOMContentLoaded', loadData);
            
            // Refresh every 30 seconds
            setInterval(loadData, 30000);
        </script>
    </body>
    </html>
    '''
    return html

@app.get("/api/stats")
async def get_stats():
    """Get system statistics."""
    session = get_session()
    
    from datetime import datetime, timedelta
    
    total_patients = session.query(Patient).count()
    total_images = session.query(MedicalImage).count()
    
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_patients = session.query(Patient).filter(Patient.created_at >= week_ago).count()
    recent_images = session.query(MedicalImage).filter(MedicalImage.uploaded_at >= week_ago).count()
    
    return {
        "total_patients": total_patients,
        "total_images": total_images,
        "recent_patients": recent_patients,
        "recent_images": recent_images
    }

@app.get("/api/patients")
async def get_patients(limit: int = 20):
    """Get list of patients."""
    session = get_session()
    patients = session.query(Patient).order_by(Patient.created_at.desc()).limit(limit).all()
    
    result = []
    for patient in patients:
        image_count = session.query(MedicalImage).filter_by(patient_id=patient.telegram_user_id).count()
        result.append({
            "id": patient.id,
            "name": patient.name,
            "age": patient.age,
            "gender": patient.gender,
            "telegram_id": patient.telegram_user_id,
            "created_at": patient.created_at.isoformat(),
            "image_count": image_count
        })
    
    return result

@app.get("/api/images")
async def get_images(limit: int = 20):
    """Get list of medical images."""
    session = get_session()
    images = session.query(MedicalImage).order_by(MedicalImage.uploaded_at.desc()).limit(limit).all()
    
    result = []
    for image in images:
        patient = session.query(Patient).filter_by(telegram_user_id=image.patient_id).first()
        result.append({
            "id": image.id,
            "patient_id": image.patient_id,
            "patient_name": patient.name if patient else "Unknown",
            "description": image.description or "",
            "image_type": image.image_type or "Unknown",
            "file_path": image.file_path,
            "uploaded_at": image.uploaded_at.isoformat()
        })
    
    return result

@app.get("/api/image/{image_id}/thumb")
async def get_image_thumbnail(image_id: int):
    """Get thumbnail of medical image."""
    session = get_session()
    image = session.query(MedicalImage).filter_by(id=image_id).first()
    
    if not image:
        raise HTTPException(status_code=404, detail="Image not found")
    
    image_path = Path(image.file_path)
    if not image_path.exists():
        raise HTTPException(status_code=404, detail="Image file not found")
    
    # Check if thumbnail exists
    thumb_path = image_path.parent / f"thumb_{image_path.name}"
    if not thumb_path.exists():
        # Create thumbnail
        from src.utils.image_processor import MedicalImageProcessor
        processor = MedicalImageProcessor(image_path)
        processor.load_image()
        processor.create_thumbnail(size=(200, 200), output_path=thumb_path)
    
    return FileResponse(thumb_path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
