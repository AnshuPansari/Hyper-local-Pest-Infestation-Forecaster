import React, { useRef, useEffect } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

// Component to handle map zoom
function ZoomToField({ selectedField }) {
  const map = useMap();
  
  useEffect(() => {
    if (selectedField) {
      // Animate zoom to selected field
      map.flyTo(
        [selectedField.location.lat, selectedField.location.lon],
        12,
        { duration: 1.5 }
      );
    }
  }, [selectedField, map]);
  
  return null;
}

function MapView({ fields, selectedField, onFieldClick, timeHorizon }) {
  const center = [20.0, 79.0]; // Central India

  const getRiskColor = (severity) => {
    if (severity < 0.3) return '#4CAF50'; // Low - Green
    if (severity < 0.6) return '#FF9800'; // Medium - Orange
    return '#f44336'; // High - Red
  };

  const getRiskLevel = (severity) => {
    if (severity < 0.3) return 'LOW';
    if (severity < 0.6) return 'MEDIUM';
    return 'HIGH';
  };

  // Adjust marker size based on time horizon (simulating spread)
  const getMarkerRadius = (field) => {
    const baseRadius = field.has_pest ? 12 : 8;
    const multiplier = timeHorizon === '24h' ? 1 : timeHorizon === '48h' ? 1.2 : 1.4;
    return baseRadius * multiplier;
  };

  return (
    <MapContainer
      center={center}
      zoom={7}
      style={{ height: '100%', width: '100%' }}
      zoomControl={true}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; OpenStreetMap contributors'
      />
      
      <ZoomToField selectedField={selectedField} />
      
      {fields.map((field) => {
        const isSelected = selectedField && selectedField.field_id === field.field_id;
        
        return (
          <CircleMarker
            key={field.field_id}
            center={[field.location.lat, field.location.lon]}
            radius={getMarkerRadius(field)}
            fillColor={getRiskColor(field.pest_severity)}
            color={isSelected ? '#FFD700' : '#fff'}
            weight={isSelected ? 4 : 2}
            opacity={1}
            fillOpacity={isSelected ? 1 : 0.8}
            eventHandlers={{
              click: () => onFieldClick(field)
            }}
            className="field-marker"
          >
            <Popup>
              <div style={{ color: '#000', minWidth: '150px' }}>
                <strong style={{ fontSize: '1.1rem' }}>{field.field_id}</strong><br />
                <div style={{ margin: '8px 0' }}>
                  <span style={{ 
                    background: getRiskColor(field.pest_severity),
                    color: 'white',
                    padding: '3px 10px',
                    borderRadius: '12px',
                    fontSize: '0.85rem',
                    fontWeight: 'bold'
                  }}>
                    {getRiskLevel(field.pest_severity)}
                  </span>
                </div>
                <span><strong>Severity:</strong> {(field.pest_severity * 100).toFixed(1)}%</span><br />
                <span><strong>Location:</strong> {field.location.lat.toFixed(3)}, {field.location.lon.toFixed(3)}</span><br />
                <button 
                  onClick={() => onFieldClick(field)}
                  style={{
                    marginTop: '8px',
                    padding: '5px 15px',
                    background: '#2196F3',
                    color: 'white',
                    border: 'none',
                    borderRadius: '5px',
                    cursor: 'pointer',
                    fontSize: '0.9rem'
                  }}
                >
                  View Details
                </button>
              </div>
            </Popup>
          </CircleMarker>
        );
      })}
    </MapContainer>
  );
}

export default MapView;