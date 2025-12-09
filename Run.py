"""
Day 1 Quick Start - Run this to set everything up
Save as: run_day1.py
"""

import os
import sys

def setup_project():
    """Create project directory structure"""
    print("🚀 Setting up Pest Forecaster project...\n")
    
    directories = [
        "backend/app/api",
        "backend/ml",
        "backend/utils",
        "data/raw/drone",
        "data/raw/satellite",
        "data/raw/weather",
        "data/processed",
        "data/models",
        "notebooks"
    ]
    
    for dir_path in directories:
        os.makedirs(dir_path, exist_ok=True)
        # Create __init__.py for Python packages
        if "backend" in dir_path:
            init_file = os.path.join(dir_path, "__init__.py")
            open(init_file, 'a').close()
    
    print("✅ Directory structure created")


def create_requirements():
    """Create requirements.txt"""
    requirements = """torch==2.1.0
torchvision==0.16.0
opencv-python==4.8.1.78
numpy==1.24.3
pandas==2.1.0
scikit-learn==1.3.0
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
python-multipart==0.0.6
matplotlib==3.8.0
Pillow==10.1.0
requests==2.31.0
python-dotenv==1.0.0
"""
    
    with open("requirements.txt", "w") as f:
        f.write(requirements)
    
    print("✅ requirements.txt created")


def main():
    print("=" * 60)
    print("  PEST INFESTATION FORECASTER - DAY 1 SETUP")
    print("=" * 60)
    print()
    
    # Step 1: Setup
    setup_project()
    create_requirements()
    
    print("\n" + "=" * 60)
    print("  NEXT STEPS:")
    print("=" * 60)
    print("""
1. Install dependencies:
   pip install -r requirements.txt

2. Generate mock data:
   python -c "from backend.utils.mock_data import MockDataGenerator; MockDataGenerator().generate_dataset()"

3. Train CV model:
   python backend/ml/cv_model.py

4. Tomorrow (Day 2): Build ConvLSTM forecasting model

5. Day 3: API backend
6. Day 4: Frontend dashboard  
7. Day 5: Integration & testing
""")
    
    print("=" * 60)
    print("📝 Current Status: Project structure ready!")
    print("⏱️  Time estimate: ~2-3 hours for today's tasks")
    print("=" * 60)


if __name__ == "__main__":
    main()