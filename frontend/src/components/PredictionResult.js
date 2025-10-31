import React, { useRef, useEffect } from 'react';
import './PredictionResult.css';

const PredictionResult = ({ result, imageUrl, onReset }) => {
  const { prediction, damage_analysis, cost_estimation } = result;
  const canvasRef = useRef(null);
  const imgRef = useRef(null);

  const isDamaged = damage_analysis.is_damaged;
  const confidence = prediction.confidence.toFixed(2);
  const severityColors = {
    'Minor': '#4CAF50',
    'Moderate': '#FF9800',
    'Severe': '#F44336',
    'None': '#2196F3'
  };

  // Draw bounding boxes on canvas
  useEffect(() => {
    if (canvasRef.current && imgRef.current && damage_analysis.bounding_boxes) {
      const canvas = canvasRef.current;
      const img = imgRef.current;
      
      // Wait for image to load
      const drawBoxes = () => {
        canvas.width = img.naturalWidth;
        canvas.height = img.naturalHeight;
        
        const ctx = canvas.getContext('2d');
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        // Draw each bounding box
        damage_analysis.bounding_boxes.forEach((box, index) => {
          const [x1, y1, x2, y2] = box.bbox;
          const width = x2 - x1;
          const height = y2 - y1;
          
          // Box color based on confidence
          const hue = box.confidence * 1.2; // Red (0) to Green (120)
          ctx.strokeStyle = `hsl(${hue}, 100%, 50%)`;
          ctx.lineWidth = 3;
          ctx.strokeRect(x1, y1, width, height);
          
          // Label background
          const label = `${box.part_name} (${box.confidence.toFixed(1)}%)`;
          ctx.font = 'bold 16px Arial';
          const textWidth = ctx.measureText(label).width;
          
          ctx.fillStyle = ctx.strokeStyle;
          ctx.fillRect(x1, y1 - 25, textWidth + 10, 25);
          
          // Label text
          ctx.fillStyle = 'white';
          ctx.fillText(label, x1 + 5, y1 - 7);
        });
      };
      
      if (img.complete) {
        drawBoxes();
      } else {
        img.onload = drawBoxes;
      }
    }
  }, [imageUrl, damage_analysis.bounding_boxes]);

  const formatCurrency = (amount) => {
    return `₹${amount.toLocaleString('en-IN')}`;
  };

  const getSeverityColor = (severity) => {
    return severityColors[severity] || '#9E9E9E';
  };

  return (
    <div className="prediction-result">
      <div className="result-header">
        <h2>Analysis Results</h2>
        <button onClick={onReset} className="new-analysis-button">
          ↻ New Analysis
        </button>
      </div>

      <div className="result-content">
        {/* Image Preview with Bounding Boxes */}
        <div className="image-section">
          <div className="image-container" style={{ position: 'relative', display: 'inline-block' }}>
            <img 
              ref={imgRef}
              src={imageUrl} 
              alt="Uploaded car" 
              className="uploaded-image"
              style={{ display: 'block', maxWidth: '100%' }}
            />
            <canvas
              ref={canvasRef}
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: '100%',
                pointerEvents: 'none'
              }}
            />
          </div>
          <div className={`prediction-badge ${isDamaged ? 'damaged' : 'no-damage'}`}>
            {isDamaged ? '⚠️ Damage Detected' : '✓ No Damage'}
          </div>
        </div>

        {/* Prediction Details */}
        <div className="details-section">
          <div className="prediction-info">
            <h3>Detection Results</h3>
            <div className="info-grid">
              <div className="info-item">
                <span className="info-label">Status:</span>
                <span className={`info-value ${isDamaged ? 'damaged-text' : 'safe-text'}`}>
                  {prediction.class_name}
                </span>
              </div>
              <div className="info-item">
                <span className="info-label">Confidence:</span>
                <span className="info-value confidence">{confidence}%</span>
              </div>
              <div className="confidence-bar">
                <div 
                  className="confidence-fill" 
                  style={{ width: `${confidence}%` }}
                ></div>
              </div>
            </div>
          </div>

          {isDamaged && (
            <>
              {/* Damage Analysis */}
              <div className="damage-info">
                <h3>Damage Analysis</h3>
                <div className="info-grid">
                  <div className="info-item">
                    <span className="info-label">Severity:</span>
                    <span 
                      className="severity-badge"
                      style={{ 
                        backgroundColor: getSeverityColor(damage_analysis.severity),
                        color: 'white',
                        padding: '4px 12px',
                        borderRadius: '12px',
                        fontWeight: 'bold'
                      }}
                    >
                      {damage_analysis.severity}
                    </span>
                  </div>
                  {damage_analysis.damaged_parts && damage_analysis.damaged_parts.length > 0 && (
                    <div className="info-item full-width">
                      <span className="info-label">Damaged Parts ({damage_analysis.parts_count}):</span>
                      <span className="info-value">
                        {damage_analysis.damaged_parts.map(part => 
                          part.charAt(0).toUpperCase() + part.slice(1)
                        ).join(', ')}
                      </span>
                    </div>
                  )}
                  <div className="info-item full-width">
                    <span className="info-label">Recommendation:</span>
                    <span className="info-value">{damage_analysis.recommendation}</span>
                  </div>
                </div>
              </div>

              {/* Parts Breakdown */}
              {cost_estimation.parts_breakdown && cost_estimation.parts_breakdown.length > 0 && (
                <div className="parts-breakdown">
                  <h3>💰 Parts Cost Breakdown</h3>
                  <div className="parts-list">
                    {cost_estimation.parts_breakdown.map((part, index) => (
                      <div key={index} className="part-item-detailed">
                        <div className="part-header">
                          <strong>{part.part.charAt(0).toUpperCase() + part.part.slice(1)}</strong>
                          <span 
                            className="severity-badge-small"
                            style={{ 
                              backgroundColor: getSeverityColor(part.severity),
                              color: 'white',
                              padding: '2px 8px',
                              borderRadius: '8px',
                              fontSize: '0.85em',
                              marginLeft: '8px'
                            }}
                          >
                            {part.severity}
                          </span>
                        </div>
                        <div className="part-costs">
                          <div className="part-cost-item">
                            <span>Base Cost:</span>
                            <span>{formatCurrency(part.base_cost)}</span>
                          </div>
                          <div className="part-cost-item">
                            <span>Multiplier:</span>
                            <span>{part.multiplier}x</span>
                          </div>
                          <div className="part-cost-item">
                            <span>Final Cost:</span>
                            <strong>{formatCurrency(part.final_cost)}</strong>
                          </div>
                        </div>
                        <div className="part-meta">
                          <span className="part-confidence">
                            Confidence: {(part.confidence * 100).toFixed(1)}%
                          </span>
                          <span className="part-type">
                            Type: {part.cost_type}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Cost Estimation */}
              <div className="cost-info">
                <h3>💵 Total Cost Estimation</h3>
                <div className="cost-summary-grid">
                  <div className="cost-summary-item">
                    <div className="cost-label">Parts Total</div>
                    <div className="cost-value-small">
                      {formatCurrency(cost_estimation.total_parts_cost)}
                    </div>
                  </div>
                  <div className="cost-summary-item">
                    <div className="cost-label">
                      Labor Cost ({cost_estimation.labor_hours}h @ ₹300/hr)
                    </div>
                    <div className="cost-value-small">
                      {formatCurrency(cost_estimation.labor_cost)}
                    </div>
                  </div>
                </div>
                
                <div className="estimated-cost grand-total">
                  <div className="estimated-label">💰 GRAND TOTAL</div>
                  <div className="estimated-value grand">
                    {formatCurrency(cost_estimation.grand_total)}
                  </div>
                  <div className="cost-note">
                    * Includes parts ({formatCurrency(cost_estimation.total_parts_cost)}) + Labor ({formatCurrency(cost_estimation.labor_cost)})
                  </div>
                  <div className="cost-note">
                    * AI-detected using YOLOv8 • Based on Swift/WagonR pricing (GST extra)
                  </div>
                </div>
              </div>
            </>
          )}

          {!isDamaged && (
            <div className="no-damage-message">
              <div className="success-icon">✓</div>
              <h3>Great News!</h3>
              <p>No visible damage detected on this vehicle.</p>
              <p className="confidence-note">Model is {confidence}% confident in this assessment.</p>
            </div>
          )}
        </div>
      </div>

      <div className="action-buttons">
        <button onClick={onReset} className="primary-button">
          Upload Another Image
        </button>
      </div>
    </div>
  );
};

export default PredictionResult;
