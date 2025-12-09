"""
Mock Data Generator for Pest Forecaster
Generates synthetic satellite/drone imagery and weather data
Save as: backend/utils/mock_data.py
"""

import numpy as np
import cv2
from PIL import Image
import json
import os
from datetime import datetime, timedelta
import random

class MockDataGenerator:
    def __init__(self, output_dir="data"):
        self.output_dir = output_dir
        os.makedirs(f"{output_dir}/raw/drone", exist_ok=True)
        os.makedirs(f"{output_dir}/raw/satellite", exist_ok=True)
        os.makedirs(f"{output_dir}/raw/weather", exist_ok=True)
        
    def generate_field_image(self, size=(512, 512), has_pest=False, 
                            pest_severity=0.3):
        """Generate synthetic field image with optional pest damage"""
        # Create base green field
        img = np.ones((size[0], size[1], 3), dtype=np.uint8)
        img[:, :, 1] = np.random.randint(100, 150, size)  # Green channel
        img[:, :, 0] = np.random.randint(20, 50, size)    # Blue
        img[:, :, 2] = np.random.randint(20, 50, size)    # Red
        
        # Add texture
        noise = np.random.randint(-20, 20, size, dtype=np.int16)
        img = np.clip(img.astype(np.int16) + noise[:, :, np.newaxis], 0, 255).astype(np.uint8)
        
        if has_pest:
            # Add pest damage patches (brownish spots)
            num_spots = int(20 * pest_severity)
            for _ in range(num_spots):
                center_x = random.randint(50, size[0]-50)
                center_y = random.randint(50, size[1]-50)
                radius = random.randint(15, 40)
                
                # Create circular pest damage
                y, x = np.ogrid[:size[0], :size[1]]
                mask = (x - center_x)**2 + (y - center_y)**2 <= radius**2
                
                # Brown/yellow color for damaged areas
                img[mask, 0] = random.randint(20, 40)   # Blue
                img[mask, 1] = random.randint(60, 100)  # Green
                img[mask, 2] = random.randint(100, 150) # Red
        
        return img
    
    def generate_ndvi_image(self, size=(512, 512), health_score=0.8):
        """Generate synthetic NDVI (vegetation health) image"""
        # NDVI ranges from -1 to 1, healthy vegetation is 0.6-0.9
        base_ndvi = health_score + np.random.normal(0, 0.1, size)
        base_ndvi = np.clip(base_ndvi, -1, 1)
        
        # Convert to RGB for visualization (green=healthy, red=stressed)
        img = np.zeros((size[0], size[1], 3), dtype=np.uint8)
        normalized = ((base_ndvi + 1) / 2 * 255).astype(np.uint8)
        img[:, :, 1] = normalized  # Green channel represents health
        img[:, :, 0] = 255 - normalized
        
        return img
    
    def generate_weather_data(self, num_days=7):
        """Generate synthetic weather forecast data"""
        weather_data = []
        base_date = datetime.now()
        
        for i in range(num_days):
            date = base_date + timedelta(days=i)
            weather_data.append({
                "date": date.isoformat(),
                "temperature": round(random.uniform(20, 35), 1),
                "humidity": round(random.uniform(40, 90), 1),
                "precipitation": round(random.uniform(0, 10), 1),
                "wind_speed": round(random.uniform(0, 15), 1),
                "pest_risk_factor": round(random.uniform(0.3, 0.9), 2)
            })
        
        return weather_data
    
    def generate_dataset(self, num_fields=50):
        """Generate complete mock dataset"""
        print("Generating mock dataset...")
        
        dataset_info = {
            "fields": [],
            "total_fields": num_fields,
            "generation_date": datetime.now().isoformat()
        }
        
        for i in range(num_fields):
            field_id = f"field_{i:03d}"
            has_pest = random.random() > 0.6  # 40% have pest issues
            pest_severity = random.uniform(0.2, 0.8) if has_pest else 0
            
            # Generate drone image
            drone_img = self.generate_field_image(
                has_pest=has_pest, 
                pest_severity=pest_severity
            )
            drone_path = f"{self.output_dir}/raw/drone/{field_id}.png"
            cv2.imwrite(drone_path, cv2.cvtColor(drone_img, cv2.COLOR_RGB2BGR))
            
            # Generate NDVI satellite image
            health_score = 0.8 - (pest_severity * 0.3) if has_pest else random.uniform(0.7, 0.9)
            ndvi_img = self.generate_ndvi_image(health_score=health_score)
            ndvi_path = f"{self.output_dir}/raw/satellite/{field_id}_ndvi.png"
            cv2.imwrite(ndvi_path, cv2.cvtColor(ndvi_img, cv2.COLOR_RGB2BGR))
            
            # Store field info
            field_info = {
                "field_id": field_id,
                "location": {
                    "lat": round(random.uniform(18.0, 22.0), 6),  # Around Nagpur region
                    "lon": round(random.uniform(78.0, 80.0), 6)
                },
                "area_hectares": round(random.uniform(2, 20), 2),
                "has_pest": has_pest,
                "pest_severity": round(pest_severity, 2),
                "health_score": round(health_score, 2),
                "drone_image": drone_path,
                "ndvi_image": ndvi_path
            }
            dataset_info["fields"].append(field_info)
            
            if (i + 1) % 10 == 0:
                print(f"Generated {i + 1}/{num_fields} fields...")
        
        # Generate weather data
        weather_data = self.generate_weather_data(num_days=14)
        weather_path = f"{self.output_dir}/raw/weather/forecast.json"
        with open(weather_path, 'w') as f:
            json.dump(weather_data, f, indent=2)
        
        # Save dataset info
        info_path = f"{self.output_dir}/dataset_info.json"
        with open(info_path, 'w') as f:
            json.dump(dataset_info, f, indent=2)
        
        print(f"\n✅ Dataset generated successfully!")
        print(f"   - {num_fields} field images created")
        print(f"   - Weather data: {len(weather_data)} days")
        print(f"   - Dataset info saved to: {info_path}")
        
        return dataset_info

if __name__ == "__main__":
    generator = MockDataGenerator()
    dataset = generator.generate_dataset(num_fields=50)
    print("\nSample field data:")
    print(json.dumps(dataset["fields"][0], indent=2))