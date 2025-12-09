import React, { useState, useEffect } from 'react';
import './App.css';
import MapView from './components/MapView';
import FieldPanel from './components/FieldPanel';
import RiskTimeline from './components/RiskTimeline';
import Statistics from './components/Statistics';
import ImageUpload from './components/ImageUpload';

const API_BASE = 'http://localhost:8001';

function App() {
  const [fields, setFields] = useState([]);
  const [selectedField, setSelectedField] = useState(null);
  const [timeHorizon, setTimeHorizon] = useState('24h');
  const [loading, setLoading] = useState(true);
  const [usingMockData, setUsingMockData] = useState(false);

  // Load field data on mount
  useEffect(() => {
    loadFields();
  }, []);

  const loadFields = async () => {
    try {
      // Try to fetch from API
      const response = await fetch(`${API_BASE}/api/risk-map`);
      if (response.ok) {
        const data = await response.json();
        setFields(data.fields);
        setUsingMockData(false);
        console.log('✅ Connected to API');
      } else {
        throw new Error('API not available');
      }
    } catch (error) {
      // Fallback to mock data if API not available
      console.log('⚠️ API not available, using mock data');
      setFields(generateMockFields(50));
      setUsingMockData(true);
    }
    setLoading(false);
  };

  const generateMockFields = (count) => {
    const fields = [];
    for (let i = 0; i < count; i++) {
      fields.push({
        field_id: `field_${String(i).padStart(3, '0')}`,
        location: {
          lat: 18.0 + Math.random() * 4,
          lon: 78.0 + Math.random() * 2
        },
        pest_severity: Math.random(),
        has_pest: Math.random() > 0.6
      });
    }
    return fields;
  };

  const handleFieldClick = async (field) => {
    setSelectedField(field);
    
    // Fetch detailed forecast from API if available
    if (!usingMockData) {
      try {
        const response = await fetch(`${API_BASE}/api/forecast/${field.field_id}`, {
          method: 'POST'
        });
        if (response.ok) {
          const forecast = await response.json();
          setSelectedField({...field, forecast: forecast.predictions});
        }
      } catch (error) {
        console.log('Could not fetch forecast');
      }
    }
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <div className="spinner"></div>
        <h2>Loading Pest Forecaster...</h2>
      </div>
    );
  }

  return (
    <div className="App">
      <header className="app-header">
        <h1>🌾 Pest Infestation Forecaster</h1>
        <p>Real-time pest detection and 24-72 hour forecasting</p>
        {usingMockData && (
          <div style={{
            background: 'rgba(255, 152, 0, 0.2)',
            padding: '8px 16px',
            borderRadius: '8px',
            marginTop: '10px',
            fontSize: '0.9rem'
          }}>
            ⚠️ Demo Mode: Using mock data (Start API backend to use real data)
          </div>
        )}
      </header>

      <div className="dashboard-container">
        <div className="left-panel">
          <Statistics fields={fields} />
          <RiskTimeline 
            timeHorizon={timeHorizon}
            setTimeHorizon={setTimeHorizon}
          />
          <ImageUpload />
        </div>

        <div className="map-container">
          <MapView 
            fields={fields}
            selectedField={selectedField}
            onFieldClick={handleFieldClick}
            timeHorizon={timeHorizon}
          />
        </div>

        <div className="right-panel">
          <FieldPanel 
            field={selectedField}
            timeHorizon={timeHorizon}
          />
        </div>
      </div>
    </div>
  );
}

export default App;