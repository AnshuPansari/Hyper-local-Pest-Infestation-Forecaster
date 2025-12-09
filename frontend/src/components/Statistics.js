// ============= File 1: frontend/src/components/Statistics.js =============
import React from 'react';

function Statistics({ fields }) {
  const totalFields = fields.length;
  const fieldsWithPests = fields.filter(f => f.has_pest).length;
  const avgSeverity = (fields.reduce((sum, f) => sum + f.pest_severity, 0) / totalFields * 100).toFixed(1);
  const highRiskFields = fields.filter(f => f.pest_severity > 0.6).length;

  return (
    <div className="panel">
      <h2>📊 Statistics</h2>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-label">Total Fields</div>
          <div className="stat-value">{totalFields}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">With Pests</div>
          <div className="stat-value" style={{color: '#FF9800'}}>{fieldsWithPests}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">High Risk</div>
          <div className="stat-value" style={{color: '#f44336'}}>{highRiskFields}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">Avg Severity</div>
          <div className="stat-value">{avgSeverity}%</div>
        </div>
      </div>
    </div>
  );
}

export default Statistics;
