"""
Test and verify Day 1 setup
Run this after training completes
"""

import os
import json

def test_day1_complete():
    """Verify Day 1 is complete"""
    
    print("="*60)
    print("  DAY 1 VERIFICATION")
    print("="*60)
    print()
    
    checks = {
        "Data Generation": False,
        "Drone Images": False,
        "Satellite Images": False,
        "Weather Data": False,
        "Dataset Info": False,
        "Trained Model": False
    }
    
    # Check 1: Dataset info
    if os.path.exists("data/dataset_info.json"):
        checks["Dataset Info"] = True
        with open("data/dataset_info.json", 'r') as f:
            data = json.load(f)
            print(f"✅ Dataset Info: {data['total_fields']} fields")
    else:
        print("❌ Dataset Info: Missing")
    
    # Check 2: Drone images
    drone_count = len([f for f in os.listdir("data/raw/drone") if f.endswith('.png')])
    if drone_count >= 50:
        checks["Drone Images"] = True
        print(f"✅ Drone Images: {drone_count} files")
    else:
        print(f"❌ Drone Images: Only {drone_count} files")
    
    # Check 3: Satellite images
    sat_count = len([f for f in os.listdir("data/raw/satellite") if f.endswith('.png')])
    if sat_count >= 50:
        checks["Satellite Images"] = True
        print(f"✅ Satellite Images: {sat_count} files")
    else:
        print(f"❌ Satellite Images: Only {sat_count} files")
    
    # Check 4: Weather data
    if os.path.exists("data/raw/weather/forecast.json"):
        checks["Weather Data"] = True
        with open("data/raw/weather/forecast.json", 'r') as f:
            weather = json.load(f)
            print(f"✅ Weather Data: {len(weather)} days")
    else:
        print("❌ Weather Data: Missing")
    
    # Check 5: Trained model
    if os.path.exists("data/models/unet_pest_detector.pth"):
        checks["Trained Model"] = True
        size_mb = os.path.getsize("data/models/unet_pest_detector.pth") / (1024*1024)
        print(f"✅ Trained Model: {size_mb:.1f} MB")
    else:
        print("❌ Trained Model: Missing")
    
    print()
    print("="*60)
    
    # Summary
    completed = sum(checks.values())
    total = len(checks)
    
    if completed == total:
        print("🎉 DAY 1 COMPLETE!")
        print(f"   All {total}/{total} checks passed")
        print()
        print("Next Steps:")
        print("  1. Run: python backend/ml/forecasting_model.py (Day 2)")
        print("  2. Build API backend (Day 3)")
        print("  3. Create dashboard (Day 4)")
    else:
        print(f"⚠️  Progress: {completed}/{total} checks passed")
        print()
        print("Missing items:")
        for check, passed in checks.items():
            if not passed:
                print(f"  - {check}")
    
    print("="*60)
    print()
    
    return completed == total


def test_pest_detection():
    """Test the pest detection model"""
    print("Testing Pest Detection Model...")
    print()
    
    try:
        from backend.ml.cv_model import PestDetector
        
        detector = PestDetector("data/models/unet_pest_detector.pth")
        
        # Test on first field
        results = detector.detect_pests("data/raw/drone/field_000.png")
        
        print("Sample Detection Results:")
        print(f"  Pest Area: {results['pest_area_ratio']*100:.1f}%")
        print(f"  Hotspots Found: {results['num_hotspots']}")
        print(f"  Overall Severity: {results['overall_severity']:.3f}")
        print()
        print("✅ Pest detection working!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    # Run verification
    day1_complete = test_day1_complete()
    
    if day1_complete:
        print("\n" + "="*60)
        test_pest_detection()
        print("="*60)