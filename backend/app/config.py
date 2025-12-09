"""
API Configuration
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # API Settings
    API_TITLE = "Pest Infestation Forecaster API"
    API_VERSION = "1.0.0"
    API_DESCRIPTION = "API for predicting agricultural pest infestations"
    
    # Server
    HOST = os.getenv("API_HOST", "0.0.0.0")
    PORT = int(os.getenv("API_PORT", 8001))  # Changed to 8001
    
    # Get project root (2 levels up from config.py)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    # Model Paths
    CV_MODEL_PATH = os.path.join(BASE_DIR, "data", "models", "unet_pest_detector.pth")
    FORECAST_MODEL_PATH = os.path.join(BASE_DIR, "data", "models", "convlstm_forecaster.pth")
    
    # Data Paths
    DATA_DIR = os.path.join(BASE_DIR, "data")
    UPLOAD_DIR = os.path.join(BASE_DIR, "data", "uploads")
    
    # Model Settings
    DEVICE = os.getenv("DEVICE", "cpu")
    
    # CORS
    CORS_ORIGINS = ["*"]  # For development only
    
    def __init__(self):
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)

settings = Settings()