// ============= File 3: frontend/src/components/FieldPanel.js =============
import React from 'react';

function FieldPanel({ field, timeHorizon }) {
  if (!field) {
    return (
      <div className="panel">
        <h2>📍 Field Details</h2>
        <p style={{textAlign: 'center', opacity: 0.7, marginTop: '50px'}}>
          Click on a field marker to view details
        </p>
      </div>
    );
  }

  const getRiskLevel = (severity) => {
    if (severity < 0.3) return 'LOW';
    if (severity < 0.6) return 'MEDIUM';
    return 'HIGH';
  };

  const getRiskClass = (severity) => {
    if (severity < 0.3) return 'risk-low';
    if (severity < 0.6) return 'risk-medium';
    return 'risk-high';
  };

  // Simulate forecast (in real app, fetch from API)
  const forecast = {
    '24h': field.pest_severity * 1.1,
    '48h': field.pest_severity * 1.25,
    '72h': field.pest_severity * 1.4
  };

  return (
    <div className="panel">
      <h2>📍 {field.field_id}</h2>
      
      <div className="field-info">
        <div className="field-info-row">
          <span className="field-info-label">Location:</span>
          <span className="field-info-value">
            {field.location.lat.toFixed(4)}, {field.location.lon.toFixed(4)}
          </span>
        </div>
        
        <div className="field-info-row">
          <span className="field-info-label">Current Status:</span>
          <span className={`risk-indicator ${getRiskClass(field.pest_severity)}`}>
            {getRiskLevel(field.pest_severity)}
          </span>
        </div>
        
        <div className="field-info-row">
          <span className="field-info-label">Severity:</span>
          <span className="field-info-value">{(field.pest_severity * 100).toFixed(1)}%</span>
        </div>
        
        <div className="field-info-row">
          <span className="field-info-label">Pest Detected:</span>
          <span className="field-info-value">{field.has_pest ? '✓ Yes' : '✗ No'}</span>
        </div>
      </div>

      <h3 style={{marginTop: '25px', marginBottom: '15px', fontSize: '1.1rem'}}>
        📈 Forecast
      </h3>
      
      <div className="forecast-grid">
        <div className="forecast-card">
          <h4>24 Hours</h4>
          <div className={`risk-indicator ${getRiskClass(forecast['24h'])}`}>
            {getRiskLevel(forecast['24h'])}
          </div>
          <div className="forecast-risk">{(forecast['24h'] * 100).toFixed(1)}%</div>
        </div>
        
        <div className="forecast-card">
          <h4>48 Hours</h4>
          <div className={`risk-indicator ${getRiskClass(forecast['48h'])}`}>
            {getRiskLevel(forecast['48h'])}
          </div>
          <div className="forecast-risk">{(forecast['48h'] * 100).toFixed(1)}%</div>
        </div>
        
        <div className="forecast-card">
          <h4>72 Hours</h4>
          <div className={`risk-indicator ${getRiskClass(forecast['72h'])}`}>
            {getRiskLevel(forecast['72h'])}
          </div>
          <div className="forecast-risk">{(forecast['72h'] * 100).toFixed(1)}%</div>
        </div>
      </div>

      <div style={{marginTop: '20px', padding: '15px', background: 'rgba(255,255,255,0.1)', borderRadius: '8px'}}>
        <strong>💡 Recommendation:</strong>
        <p style={{marginTop: '8px', fontSize: '0.95rem'}}>
          {field.pest_severity > 0.6 
            ? '⚠️ Immediate intervention recommended. Consider targeted pesticide application.'
            : field.pest_severity > 0.3
            ? '📍 Monitor closely. Prepare for possible intervention in 24-48 hours.'
            : '✅ Field is healthy. Continue routine monitoring.'}
        </p>
      </div>
    </div>
  );
}

export default FieldPanel;

