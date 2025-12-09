import React, { useState } from 'react';

const API_BASE = 'http://localhost:8001';

function ImageUpload() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [preview, setPreview] = useState(null);

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      setSelectedFile(file);
      
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(file);
      
      setResult(null); // Clear previous results
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert('Please select an image first!');
      return;
    }

    setUploading(true);
    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await fetch(`${API_BASE}/api/upload`, {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
        console.log('Upload successful:', data);
      } else {
        throw new Error('Upload failed');
      }
    } catch (error) {
      console.error('Upload error:', error);
      alert('Upload failed. Please try again.');
    } finally {
      setUploading(false);
    }
  };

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

  return (
    <div className="panel" style={{ flex: 1 }}>
      <h2>📤 Upload Field Image</h2>
      
      <div style={{ marginTop: '20px' }}>
        <input
          type="file"
          accept="image/png, image/jpeg, image/jpg"
          onChange={handleFileSelect}
          style={{ display: 'none' }}
          id="file-input"
        />
        
        <label
          htmlFor="file-input"
          style={{
            display: 'block',
            padding: '15px',
            background: 'rgba(255, 255, 255, 0.15)',
            borderRadius: '10px',
            cursor: 'pointer',
            textAlign: 'center',
            border: '2px dashed rgba(255, 255, 255, 0.3)',
            transition: 'all 0.3s'
          }}
          onMouseEnter={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.2)'}
          onMouseLeave={(e) => e.target.style.background = 'rgba(255, 255, 255, 0.15)'}
        >
          📁 Choose Image
        </label>

        {preview && (
          <div style={{ marginTop: '15px' }}>
            <img 
              src={preview} 
              alt="Preview" 
              style={{
                width: '100%',
                maxHeight: '200px',
                objectFit: 'cover',
                borderRadius: '10px',
                border: '2px solid rgba(255, 255, 255, 0.2)'
              }}
            />
            <p style={{ marginTop: '10px', fontSize: '0.9rem', opacity: 0.8 }}>
              {selectedFile.name}
            </p>
          </div>
        )}

        {selectedFile && !result && (
          <button
            onClick={handleUpload}
            disabled={uploading}
            style={{
              width: '100%',
              marginTop: '15px',
              padding: '12px',
              background: uploading ? '#666' : 'linear-gradient(135deg, #4CAF50, #45a049)',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: 'bold',
              cursor: uploading ? 'not-allowed' : 'pointer',
              transition: 'all 0.3s'
            }}
          >
            {uploading ? '⏳ Analyzing...' : '🚀 Analyze Image'}
          </button>
        )}

        {result && result.detection_results && (
          <div style={{ marginTop: '20px' }}>
            <h3 style={{ fontSize: '1.1rem', marginBottom: '15px' }}>
              📊 Detection Results
            </h3>
            
            <div className="field-info">
              <div className="field-info-row">
                <span className="field-info-label">Status:</span>
                <span className={`risk-indicator ${getRiskClass(result.detection_results.overall_severity)}`}>
                  {getRiskLevel(result.detection_results.overall_severity)}
                </span>
              </div>
              
              <div className="field-info-row">
                <span className="field-info-label">Pest Area:</span>
                <span className="field-info-value">
                  {(result.detection_results.pest_area_ratio * 100).toFixed(1)}%
                </span>
              </div>
              
              <div className="field-info-row">
                <span className="field-info-label">Hotspots:</span>
                <span className="field-info-value">
                  {result.detection_results.num_hotspots}
                </span>
              </div>
              
              <div className="field-info-row">
                <span className="field-info-label">Severity:</span>
                <span className="field-info-value">
                  {(result.detection_results.overall_severity * 100).toFixed(1)}%
                </span>
              </div>
            </div>

            <button
              onClick={() => {
                setSelectedFile(null);
                setPreview(null);
                setResult(null);
              }}
              style={{
                width: '100%',
                marginTop: '15px',
                padding: '10px',
                background: 'rgba(255, 255, 255, 0.15)',
                color: 'white',
                border: '1px solid rgba(255, 255, 255, 0.3)',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '0.9rem'
              }}
            >
              🔄 Upload Another
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default ImageUpload;