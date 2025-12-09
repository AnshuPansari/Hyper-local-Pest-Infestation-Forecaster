"""
U-Net Computer Vision Model for Pest Damage Detection
Save as: backend/ml/cv_model.py
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import cv2
from PIL import Image

class UNet(nn.Module):
    """U-Net architecture for pest damage segmentation"""
    
    def __init__(self, in_channels=3, out_channels=1):
        super(UNet, self).__init__()
        
        # Encoder (Contracting Path)
        self.enc1 = self.conv_block(in_channels, 64)
        self.enc2 = self.conv_block(64, 128)
        self.enc3 = self.conv_block(128, 256)
        self.enc4 = self.conv_block(256, 512)
        
        # Bottleneck
        self.bottleneck = self.conv_block(512, 1024)
        
        # Decoder (Expanding Path)
        self.upconv4 = nn.ConvTranspose2d(1024, 512, 2, stride=2)
        self.dec4 = self.conv_block(1024, 512)
        
        self.upconv3 = nn.ConvTranspose2d(512, 256, 2, stride=2)
        self.dec3 = self.conv_block(512, 256)
        
        self.upconv2 = nn.ConvTranspose2d(256, 128, 2, stride=2)
        self.dec2 = self.conv_block(256, 128)
        
        self.upconv1 = nn.ConvTranspose2d(128, 64, 2, stride=2)
        self.dec1 = self.conv_block(128, 64)
        
        # Output layer
        self.out = nn.Conv2d(64, out_channels, 1)
        
        self.pool = nn.MaxPool2d(2, 2)
        
    def conv_block(self, in_ch, out_ch):
        return nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )
    
    def forward(self, x):
        # Encoder
        enc1 = self.enc1(x)
        enc2 = self.enc2(self.pool(enc1))
        enc3 = self.enc3(self.pool(enc2))
        enc4 = self.enc4(self.pool(enc3))
        
        # Bottleneck
        bottleneck = self.bottleneck(self.pool(enc4))
        
        # Decoder with skip connections
        dec4 = self.upconv4(bottleneck)
        dec4 = torch.cat([dec4, enc4], dim=1)
        dec4 = self.dec4(dec4)
        
        dec3 = self.upconv3(dec4)
        dec3 = torch.cat([dec3, enc3], dim=1)
        dec3 = self.dec3(dec3)
        
        dec2 = self.upconv2(dec3)
        dec2 = torch.cat([dec2, enc2], dim=1)
        dec2 = self.dec2(dec2)
        
        dec1 = self.upconv1(dec2)
        dec1 = torch.cat([dec1, enc1], dim=1)
        dec1 = self.dec1(dec1)
        
        return torch.sigmoid(self.out(dec1))


class PestDetector:
    """Wrapper class for pest detection inference"""
    
    def __init__(self, model_path=None, device='cuda' if torch.cuda.is_available() else 'cpu'):
        self.device = device
        self.model = UNet(in_channels=3, out_channels=1).to(device)
        
        if model_path:
            self.model.load_state_dict(torch.load(model_path, map_location=device))
        
        self.model.eval()
    
    def preprocess_image(self, image_path, target_size=(512, 512)):
        """Load and preprocess image"""
        img = cv2.imread(image_path)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, target_size)
        
        # Normalize to [0, 1]
        img = img.astype(np.float32) / 255.0
        
        # Convert to tensor [1, C, H, W]
        img_tensor = torch.from_numpy(img).permute(2, 0, 1).unsqueeze(0)
        return img_tensor.to(self.device)
    
    def detect_pests(self, image_path, threshold=0.5):
        """Detect pest-damaged areas in an image"""
        with torch.no_grad():
            img_tensor = self.preprocess_image(image_path)
            mask = self.model(img_tensor)
            mask = mask.squeeze().cpu().numpy()
            
            # Apply threshold
            binary_mask = (mask > threshold).astype(np.uint8)
            
            # Calculate statistics
            pest_area_ratio = binary_mask.sum() / binary_mask.size
            
            # Find contours for pest hotspots
            contours, _ = cv2.findContours(
                binary_mask * 255, 
                cv2.RETR_EXTERNAL, 
                cv2.CHAIN_APPROX_SIMPLE
            )
            
            hotspots = []
            for contour in contours:
                if cv2.contourArea(contour) > 100:  # Filter small noise
                    M = cv2.moments(contour)
                    if M["m00"] != 0:
                        cx = int(M["m10"] / M["m00"])
                        cy = int(M["m01"] / M["m00"])
                        area = cv2.contourArea(contour)
                        hotspots.append({
                            "center": [cx, cy],
                            "area": float(area),
                            "severity": float(mask[cy, cx])
                        })
            
            return {
                "mask": binary_mask,
                "pest_area_ratio": float(pest_area_ratio),
                "num_hotspots": len(hotspots),
                "hotspots": hotspots,
                "overall_severity": float(mask.mean())
            }
    
    def visualize_detection(self, image_path, output_path=None):
        """Visualize pest detection results"""
        # Load original image
        img = cv2.imread(image_path)
        img = cv2.resize(img, (512, 512))
        
        # Get detection results
        results = self.detect_pests(image_path)
        mask = results["mask"]
        
        # Create overlay
        overlay = img.copy()
        overlay[mask == 1] = [0, 0, 255]  # Red for pest areas
        result_img = cv2.addWeighted(img, 0.7, overlay, 0.3, 0)
        
        # Draw hotspot markers
        for hotspot in results["hotspots"]:
            cx, cy = hotspot["center"]
            cv2.circle(result_img, (cx, cy), 10, (255, 255, 0), 2)
        
        # Add text info
        info_text = f"Pest Area: {results['pest_area_ratio']*100:.1f}%"
        cv2.putText(result_img, info_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        if output_path:
            cv2.imwrite(output_path, result_img)
        
        return result_img, results


# Training function (simplified)
def train_unet(data_dir, epochs=10, batch_size=4, lr=0.001):
    """Train U-Net model on pest detection dataset"""
    from torch.utils.data import Dataset, DataLoader
    import os
    import json
    
    class PestDataset(Dataset):
        def __init__(self, data_dir):
            with open(f"{data_dir}/dataset_info.json", 'r') as f:
                self.data = json.load(f)
            self.fields = self.data["fields"]
        
        def __len__(self):
            return len(self.fields)
        
        def __getitem__(self, idx):
            field = self.fields[idx]
            
            # Load image
            img = cv2.imread(field["drone_image"])
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, (512, 512))
            img = img.astype(np.float32) / 255.0
            
            # Create ground truth mask based on pest severity
            mask = np.zeros((512, 512), dtype=np.float32)
            if field["has_pest"]:
                # Simple mask generation (in real scenario, use labeled masks)
                mask = (img[:, :, 1] < 0.4).astype(np.float32)
            
            img_tensor = torch.from_numpy(img).permute(2, 0, 1)
            mask_tensor = torch.from_numpy(mask).unsqueeze(0)
            
            return img_tensor, mask_tensor
    
    # Setup
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = UNet().to(device)
    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    
    dataset = PestDataset(data_dir)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    print(f"Training on {device}...")
    print(f"Dataset size: {len(dataset)}")
    
    # Training loop
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        
        for batch_idx, (images, masks) in enumerate(dataloader):
            images = images.to(device)
            masks = masks.to(device)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, masks)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch [{epoch+1}/{epochs}], Loss: {avg_loss:.4f}")
    
    # Save model
    os.makedirs("data/models", exist_ok=True)
    model_path = "data/models/unet_pest_detector.pth"
    torch.save(model.state_dict(), model_path)
    print(f"Model saved to {model_path}")
    
    return model


if __name__ == "__main__":
    # Example usage
    print("Training U-Net model...")
    model = train_unet("data", epochs=10)
    
    print("\nTesting pest detection...")
    detector = PestDetector("data/models/unet_pest_detector.pth")
    
    # Test on a sample image
    results = detector.detect_pests("data/raw/drone/field_000.png")
    print(f"Detection results: {results}")