"""
Test API Endpoints
Run this after starting the API server
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    print()

def test_get_fields():
    """Test get all fields"""
    print("Testing get fields...")
    response = requests.get(f"{BASE_URL}/api/fields")
    data = response.json()
    print(f"Total fields: {data['total_fields']}")
    print(f"First field: {data['fields'][0]}")
    print()

def test_field_details():
    """Test get field details"""
    print("Testing field details...")
    response = requests.get(f"{BASE_URL}/api/fields/field_000")
    print(json.dumps(response.json(), indent=2))
    print()

def test_pest_detection():
    """Test pest detection"""
    print("Testing pest detection...")
    response = requests.post(f"{BASE_URL}/api/detect/field_000")
    data = response.json()
    print(f"Field: {data['field_id']}")
    print(f"Pest Area: {data['pest_area_ratio']*100:.1f}%")
    print(f"Hotspots: {data['num_hotspots']}")
    print(f"Severity: {data['overall_severity']:.3f}")
    print()

def test_forecasting():
    """Test pest forecasting"""
    print("Testing pest forecasting...")
    response = requests.post(f"{BASE_URL}/api/forecast/field_000")
    data = response.json()
    print(f"Field: {data['field_id']}")
    print(f"Current Severity: {data['current_pest_severity']}")
    print(f"24h Risk: {data['predictions']['24_hours']['risk_level']} ({data['predictions']['24_hours']['risk_score']:.3f})")
    print(f"48h Risk: {data['predictions']['48_hours']['risk_level']} ({data['predictions']['48_hours']['risk_score']:.3f})")
    print(f"72h Risk: {data['predictions']['72_hours']['risk_level']} ({data['predictions']['72_hours']['risk_score']:.3f})")
    print()

def test_risk_map():
    """Test risk map"""
    print("Testing risk map...")
    response = requests.get(f"{BASE_URL}/api/risk-map")
    data = response.json()
    print(f"Total fields: {data['total_fields']}")
    
    # Count fields with pests
    with_pests = sum(1 for f in data['fields'] if f['has_pest'])
    print(f"Fields with pests: {with_pests}")
    print()

def run_all_tests():
    """Run all API tests"""
    print("="*60)
    print("  API ENDPOINT TESTS")
    print("="*60)
    print()
    
    try:
        test_health_check()
        test_get_fields()
        test_field_details()
        test_pest_detection()
        test_forecasting()
        test_risk_map()
        
        print("="*60)
        print("✅ All tests passed!")
        print("="*60)
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to API")
        print("Make sure the API server is running:")
        print("  cd backend/app && python main.py")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    run_all_tests()