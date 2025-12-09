// ============= File 2: frontend/src/components/RiskTimeline.js =============
import React from 'react';

function RiskTimeline({ timeHorizon, setTimeHorizon }) {
  const options = [
    { value: '24h', label: '24 Hours' },
    { value: '48h', label: '48 Hours' },
    { value: '72h', label: '72 Hours' }
  ];

  return (
    <div className="panel">
      <h2>⏱️ Forecast Horizon</h2>
      <div className="timeline-container">
        <p style={{opacity: 0.8, marginBottom: '15px'}}>
          Select prediction timeframe
        </p>
        <div className="timeline-labels">
          {options.map(option => (
            <div
              key={option.value}
              className={`timeline-label ${timeHorizon === option.value ? 'active' : ''}`}
              onClick={() => setTimeHorizon(option.value)}
            >
              {option.label}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default RiskTimeline;

