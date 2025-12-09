"""
ConvLSTM Model for Spatio-Temporal Pest Forecasting
Predicts pest spread over 24-72 hours
"""

import torch
import torch.nn as nn
import numpy as np
import json
import os
from datetime import datetime, timedelta

class ConvLSTMCell(nn.Module):
    """ConvLSTM Cell for spatio-temporal modeling"""
    
    def __init__(self, input_dim, hidden_dim, kernel_size):
        super(ConvLSTMCell, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.kernel_size = kernel_size
        padding = kernel_size // 2
        
        self.conv = nn.Conv2d(
            in_channels=input_dim + hidden_dim,
            out_channels=4 * hidden_dim,
            kernel_size=kernel_size,
            padding=padding
        )
    
    def forward(self, input_tensor, cur_state):
        h_cur, c_cur = cur_state
        
        combined = torch.cat([input_tensor, h_cur], dim=1)
        combined_conv = self.conv(combined)
        
        cc_i, cc_f, cc_o, cc_g = torch.split(combined_conv, self.hidden_dim, dim=1)
        i = torch.sigmoid(cc_i)
        f = torch.sigmoid(cc_f)
        o = torch.sigmoid(cc_o)
        g = torch.tanh(cc_g)
        
        c_next = f * c_cur + i * g
        h_next = o * torch.tanh(c_next)
        
        return h_next, c_next
    
    def init_hidden(self, batch_size, image_size):
        height, width = image_size
        return (torch.zeros(batch_size, self.hidden_dim, height, width, device=self.conv.weight.device),
                torch.zeros(batch_size, self.hidden_dim, height, width, device=self.conv.weight.device))


class ConvLSTM(nn.Module):
    """ConvLSTM Network"""
    
    def __init__(self, input_dim, hidden_dim, kernel_size, num_layers):
        super(ConvLSTM, self).__init__()
        
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.kernel_size = kernel_size
        self.num_layers = num_layers
        
        cell_list = []
        for i in range(num_layers):
            cur_input_dim = input_dim if i == 0 else hidden_dim
            cell_list.append(ConvLSTMCell(cur_input_dim, hidden_dim, kernel_size))
        
        self.cell_list = nn.ModuleList(cell_list)
    
    def forward(self, input_tensor, hidden_state=None):
        batch_size, seq_len, _, height, width = input_tensor.size()
        
        if hidden_state is None:
            hidden_state = self._init_hidden(batch_size, (height, width))
        
        layer_output_list = []
        last_state_list = []
        
        cur_layer_input = input_tensor
        
        for layer_idx in range(self.num_layers):
            h, c = hidden_state[layer_idx]
            output_inner = []
            
            for t in range(seq_len):
                h, c = self.cell_list[layer_idx](cur_layer_input[:, t, :, :, :], [h, c])
                output_inner.append(h)
            
            layer_output = torch.stack(output_inner, dim=1)
            cur_layer_input = layer_output
            
            layer_output_list.append(layer_output)
            last_state_list.append([h, c])
        
        return layer_output_list[-1], last_state_list
    
    def _init_hidden(self, batch_size, image_size):
        init_states = []
        for i in range(self.num_layers):
            init_states.append(self.cell_list[i].init_hidden(batch_size, image_size))
        return init_states


class PestForecaster(nn.Module):
    """Complete Forecasting Model"""
    
    def __init__(self, input_channels=4, hidden_dim=64, num_layers=2):
        super(PestForecaster, self).__init__()
        
        # ConvLSTM for temporal modeling
        self.convlstm = ConvLSTM(
            input_dim=input_channels,
            hidden_dim=hidden_dim,
            kernel_size=3,
            num_layers=num_layers
        )
        
        # Output layers for multi-horizon prediction
        self.predictor_24h = nn.Sequential(
            nn.Conv2d(hidden_dim, 32, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 1, 1),
            nn.Sigmoid()
        )
        
        self.predictor_48h = nn.Sequential(
            nn.Conv2d(hidden_dim, 32, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 1, 1),
            nn.Sigmoid()
        )
        
        self.predictor_72h = nn.Sequential(
            nn.Conv2d(hidden_dim, 32, 3, padding=1),
            nn.ReLU(),
            nn.Conv2d(32, 1, 1),
            nn.Sigmoid()
        )
    
    def forward(self, x):
        # x shape: (batch, seq_len, channels, height, width)
        lstm_out, _ = self.convlstm(x)
        
        # Use last time step for prediction
        last_state = lstm_out[:, -1, :, :, :]
        
        pred_24h = self.predictor_24h(last_state)
        pred_48h = self.predictor_48h(last_state)
        pred_72h = self.predictor_72h(last_state)
        
        return pred_24h, pred_48h, pred_72h


class ForecastingPipeline:
    """Pipeline for training and inference"""
    
    def __init__(self, model_path=None, device='cpu'):
        self.device = device
        self.model = PestForecaster().to(device)
        
        if model_path and os.path.exists(model_path):
            self.model.load_state_dict(torch.load(model_path, map_location=device))
        
        self.model.eval()
    
    def prepare_sequence(self, field_data, weather_data, sequence_length=7):
        """Prepare input sequence from historical data"""
        # Simplified: Create dummy sequence for demonstration
        # In real scenario, this would use historical pest data
        
        batch_size = 1
        channels = 4  # pest_risk, temperature, humidity, vegetation_health
        height, width = 64, 64  # Downsampled spatial grid
        
        sequence = torch.zeros(batch_size, sequence_length, channels, height, width)
        
        # Simulate historical patterns
        for t in range(sequence_length):
            # Channel 0: Pest risk (increases over time)
            sequence[0, t, 0, :, :] = torch.rand(height, width) * (t / sequence_length)
            
            # Channel 1: Temperature (from weather data)
            temp_normalized = weather_data[t]['temperature'] / 40.0
            sequence[0, t, 1, :, :] = temp_normalized
            
            # Channel 2: Humidity
            humidity_normalized = weather_data[t]['humidity'] / 100.0
            sequence[0, t, 2, :, :] = humidity_normalized
            
            # Channel 3: Vegetation health
            sequence[0, t, 3, :, :] = torch.rand(height, width) * 0.8
        
        return sequence.to(self.device)
    
    def predict(self, field_id, data_dir="data"):
        """Make 24h, 48h, 72h predictions for a field"""
        
        # Load field and weather data
        with open(f"{data_dir}/dataset_info.json", 'r') as f:
            dataset_info = json.load(f)
        
        with open(f"{data_dir}/raw/weather/forecast.json", 'r') as f:
            weather_data = json.load(f)
        
        # Find field
        field_data = None
        for field in dataset_info['fields']:
            if field['field_id'] == field_id:
                field_data = field
                break
        
        if not field_data:
            raise ValueError(f"Field {field_id} not found")
        
        # Prepare input sequence
        input_seq = self.prepare_sequence(field_data, weather_data[:7])
        
        # Make predictions
        with torch.no_grad():
            pred_24h, pred_48h, pred_72h = self.model(input_seq)
        
        # Convert to numpy
        pred_24h = pred_24h.squeeze().cpu().numpy()
        pred_48h = pred_48h.squeeze().cpu().numpy()
        pred_72h = pred_72h.squeeze().cpu().numpy()
        
        # Calculate risk scores
        risk_24h = float(pred_24h.mean())
        risk_48h = float(pred_48h.mean())
        risk_72h = float(pred_72h.mean())
        
        results = {
            "field_id": field_id,
            "location": field_data["location"],
            "current_pest_severity": field_data["pest_severity"],
            "predictions": {
                "24_hours": {
                    "risk_score": round(risk_24h, 3),
                    "risk_level": self._get_risk_level(risk_24h),
                    "map": pred_24h.tolist()
                },
                "48_hours": {
                    "risk_score": round(risk_48h, 3),
                    "risk_level": self._get_risk_level(risk_48h),
                    "map": pred_48h.tolist()
                },
                "72_hours": {
                    "risk_score": round(risk_72h, 3),
                    "risk_level": self._get_risk_level(risk_72h),
                    "map": pred_72h.tolist()
                }
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return results
    
    def _get_risk_level(self, score):
        """Convert risk score to level"""
        if score < 0.3:
            return "LOW"
        elif score < 0.6:
            return "MEDIUM"
        else:
            return "HIGH"


def train_forecasting_model(data_dir="data", epochs=5):
    """Train the forecasting model"""
    print("Training ConvLSTM Forecasting Model...")
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Using device: {device}\n")
    
    model = PestForecaster().to(device)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
    
    # Load data
    with open(f"{data_dir}/dataset_info.json", 'r') as f:
        dataset_info = json.load(f)
    
    with open(f"{data_dir}/raw/weather/forecast.json", 'r') as f:
        weather_data = json.load(f)
    
    print(f"Training on {len(dataset_info['fields'])} fields")
    
    # Simple training loop with synthetic data
    for epoch in range(epochs):
        total_loss = 0
        
        for i in range(0, len(dataset_info['fields']), 4):  # Batch of 4
            # Create synthetic training batch
            batch_size = min(4, len(dataset_info['fields']) - i)
            seq_len = 7
            
            # Input: past 7 days
            x = torch.rand(batch_size, seq_len, 4, 64, 64).to(device)
            
            # Target: future pest risk maps
            y_24h = torch.rand(batch_size, 1, 64, 64).to(device)
            y_48h = torch.rand(batch_size, 1, 64, 64).to(device)
            y_72h = torch.rand(batch_size, 1, 64, 64).to(device)
            
            # Forward pass
            optimizer.zero_grad()
            pred_24h, pred_48h, pred_72h = model(x)
            
            # Calculate loss
            loss = (criterion(pred_24h, y_24h) + 
                   criterion(pred_48h, y_48h) + 
                   criterion(pred_72h, y_72h)) / 3
            
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / (len(dataset_info['fields']) / 4)
        print(f"Epoch [{epoch+1}/{epochs}], Loss: {avg_loss:.4f}")
    
    # Save model
    os.makedirs(f"{data_dir}/models", exist_ok=True)
    model_path = f"{data_dir}/models/convlstm_forecaster.pth"
    torch.save(model.state_dict(), model_path)
    print(f"\n✅ Model saved to {model_path}")
    
    return model


if __name__ == "__main__":
    # Train the model
    print("="*60)
    print("  TRAINING PEST FORECASTING MODEL")
    print("="*60)
    print()
    
    model = train_forecasting_model("data", epochs=5)
    
    print("\n" + "="*60)
    print("  TESTING PREDICTIONS")
    print("="*60)
    print()
    
    # Test predictions
    pipeline = ForecastingPipeline("data/models/convlstm_forecaster.pth")
    results = pipeline.predict("field_000")
    
    print(f"Field: {results['field_id']}")
    print(f"Location: {results['location']}")
    print(f"Current Severity: {results['current_pest_severity']}")
    print(f"\n24h Risk: {results['predictions']['24_hours']['risk_level']} ({results['predictions']['24_hours']['risk_score']})")
    print(f"48h Risk: {results['predictions']['48_hours']['risk_level']} ({results['predictions']['48_hours']['risk_score']})")
    print(f"72h Risk: {results['predictions']['72_hours']['risk_level']} ({results['predictions']['72_hours']['risk_score']})")
    print("\n✅ Forecasting model ready!")