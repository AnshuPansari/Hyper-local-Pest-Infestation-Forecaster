"""
FastAPI Main Application
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import json
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.app.config import settings
from backend.app.api.models import *
from backend.ml.cv_model import PestDetector
from backend.ml.forecasting_model import ForecastingPipeline

# Initialize FastAPI
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description=settings.API_DESCRIPTION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model variables
pest_detector = None
forecaster = None

@app.on_event("startup")
async def load_models():
    """Load ML models on startup"""
    global pest_detector, forecaster
    
    try:
        print("Loading models...")
        
        # Get the project root directory (2 levels up from app/)
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(current_dir))
        
        cv_model_path = os.path.join(project_root, "data", "models", "unet_pest_detector.pth")
        forecast_model_path = os.path.join(project_root, "data", "models", "convlstm_forecaster.pth")
        
        print(f"Project root: {project_root}")
        print(f"CV model path: {cv_model_path}")
        print(f"Forecast model path: {forecast_model_path}")
        
        pest_detector = PestDetector(cv_model_path, device=settings.DEVICE)
        forecaster = ForecastingPipeline(forecast_model_path, device=settings.DEVICE)
        
        print("✅ Models loaded successfully!")
    except Exception as e:
        print(f"⚠️ Warning: Could not load models: {e}")
        import traceback
        traceback.print_exc()

# ==================== ENDPOINTS ====================

@app.get("/", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "models_loaded": pest_detector is not None and forecaster is not None,
        "version": settings.API_VERSION
    }

@app.get("/api/fields", response_model=FieldListResponse)
async def get_fields():
    """Get list of all fields"""
    try:
        with open(f"{settings.DATA_DIR}/dataset_info.json", 'r') as f:
            data = json.load(f)
        
        fields = []
        for field in data['fields']:
            fields.append({
                "field_id": field['field_id'],
                "location": field['location'],
                "area_hectares": field['area_hectares']
            })
        
        return {
            "total_fields": len(fields),
            "fields": fields
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/fields/{field_id}")
async def get_field_details(field_id: str):
    """Get detailed information for a specific field"""
    try:
        with open(f"{settings.DATA_DIR}/dataset_info.json", 'r') as f:
            data = json.load(f)
        
        for field in data['fields']:
            if field['field_id'] == field_id:
                return field
        
        raise HTTPException(status_code=404, detail="Field not found")
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Dataset not found")

@app.post("/api/detect/{field_id}")
async def detect_pests(field_id: str):
    """Detect pests in a field image"""
    if pest_detector is None:
        raise HTTPException(status_code=503, detail="Pest detection model not loaded")
    
    try:
        # Get field image path
        image_path = f"{settings.DATA_DIR}/raw/drone/{field_id}.png"
        
        if not os.path.exists(image_path):
            raise HTTPException(status_code=404, detail="Field image not found")
        
        # Run detection
        results = pest_detector.detect_pests(image_path)
        
        return {
            "field_id": field_id,
            "pest_area_ratio": results['pest_area_ratio'],
            "num_hotspots": results['num_hotspots'],
            "overall_severity": results['overall_severity'],
            "hotspots": results['hotspots'],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/forecast/{field_id}")
async def forecast_pests(field_id: str):
    """Forecast pest spread for 24h, 48h, 72h"""
    if forecaster is None:
        raise HTTPException(status_code=503, detail="Forecasting model not loaded")
    
    try:
        # Run forecast
        results = forecaster.predict(field_id, data_dir=settings.DATA_DIR)
        
        # Format response
        predictions = {}
        for horizon in ["24_hours", "48_hours", "72_hours"]:
            pred = results['predictions'][horizon]
            predictions[horizon] = {
                "risk_score": pred['risk_score'],
                "risk_level": pred['risk_level']
            }
        
        return {
            "field_id": results['field_id'],
            "location": results['location'],
            "current_pest_severity": results['current_pest_severity'],
            "predictions": predictions,
            "timestamp": results['timestamp']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    """Upload a new field image for analysis"""
    try:
        print(f"📤 Received file: {file.filename}")
        print(f"Content type: {file.content_type}")
        
        # Read file content
        content = await file.read()
        print(f"File size: {len(content)} bytes")
        
        # Save to uploads folder
        upload_path = os.path.join("data", "uploads", file.filename)
        os.makedirs(os.path.dirname(upload_path), exist_ok=True)
        
        with open(upload_path, "wb") as f:
            f.write(content)
        
        print(f"✅ Saved to: {upload_path}")
        
        # Run detection
        if pest_detector:
            results = pest_detector.detect_pests(upload_path)
            
            # Convert numpy arrays and other non-serializable types
            clean_results = {
                "pest_area_ratio": float(results['pest_area_ratio']),
                "num_hotspots": int(results['num_hotspots']),
                "overall_severity": float(results['overall_severity']),
                "hotspots": [
                    {
                        "center": [int(h["center"][0]), int(h["center"][1])],
                        "area": float(h["area"]),
                        "severity": float(h["severity"])
                    }
                    for h in results['hotspots']
                ]
            }
            
            print(f"✅ Detection complete: {clean_results}")
            
            return {
                "filename": file.filename,
                "uploaded": True,
                "detection_results": clean_results
            }
        else:
            return {
                "filename": file.filename,
                "uploaded": True,
                "message": "Model not loaded"
            }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/risk-map")
async def get_risk_map():
    """Get risk map for all fields"""
    try:
        with open(f"{settings.DATA_DIR}/dataset_info.json", 'r') as f:
            data = json.load(f)
        
        risk_map = []
        for field in data['fields']:
            risk_map.append({
                "field_id": field['field_id'],
                "location": field['location'],
                "pest_severity": field['pest_severity'],
                "has_pest": field['has_pest']
            })
        
        return {
            "total_fields": len(risk_map),
            "fields": risk_map,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)