import React from 'react';
import './PredictionResult.css';

const PredictionResult = ({ result, imageUrl, onReset }) => {
  const { prediction, damage_analysis, cost_estimation } = result;

  const isDamaged = damage_analysis.is_damaged;
  const confidence = prediction.confidence.toFixed(2);
  const severityColors = {
    'Minor': '#4CAF50',
    'Moderate': '#FF9800',
    'Severe': '#F44336',
    'None': '#2196F3'
  };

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
        {/* Image Preview */}
        <div className="image-section">
          <img src={imageUrl} alt="Uploaded car" className="uploaded-image" />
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
                        </div>
                        <div className="part-costs">
                          <div className="part-cost-item">
                            <span>Repair:</span>
                            <span>{formatCurrency(part.repair_cost)}</span>
                          </div>
                          <div className="part-cost-item">
                            <span>Replace:</span>
                            <span>{formatCurrency(part.replacement_cost)}</span>
                          </div>
                        </div>
                        {part.description && (
                          <div className="part-description">{part.description}</div>
                        )}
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
                    <div className="cost-label">Parts Repair Total</div>
                    <div className="cost-value-small">
                      {formatCurrency(cost_estimation.total_repair_cost)}
                    </div>
                  </div>
                  <div className="cost-summary-item">
                    <div className="cost-label">Parts Replacement Total</div>
                    <div className="cost-value-small">
                      {formatCurrency(cost_estimation.total_replacement_cost)}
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
                    * Includes parts ({formatCurrency(cost_estimation.estimated_total_cost)}) + Labor ({formatCurrency(cost_estimation.labor_cost)})
                  </div>
                  <div className="cost-note">
                    * Based on Swift/WagonR pricing (GST extra)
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
