import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './ModelInfo.css';

const ModelInfo = ({ apiUrl }) => {
  const [modelData, setModelData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchModelInfo = async () => {
      try {
        const response = await axios.get(`${apiUrl}/api/model-info`);
        setModelData(response.data);
      } catch (error) {
        console.error('Failed to fetch model info:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchModelInfo();
  }, [apiUrl]);

  if (loading) {
    return <div className="model-info loading">Loading model information...</div>;
  }

  if (!modelData) {
    return null;
  }

  // Format metrics
  const formatMetric = (value) => {
    if (value === 'N/A' || value === undefined) return 'N/A';
    if (typeof value === 'number') return (value * 100).toFixed(2);
    return value;
  };

  return (
    <div className="model-info">
      <h3>🤖 Model Information</h3>
      <div className="model-details">
        <div className="detail-row">
          <span className="detail-label">Model:</span>
          <span className="detail-value">{modelData.model_name}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Architecture:</span>
          <span className="detail-value">{modelData.architecture}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Task:</span>
          <span className="detail-value">{modelData.task || 'Object Detection'}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Parameters:</span>
          <span className="detail-value">{modelData.parameters || 'N/A'}</span>
        </div>
        {modelData.metrics && (
          <>
            <div className="detail-row">
              <span className="detail-label">mAP50:</span>
              <span className="detail-value highlight">{formatMetric(modelData.metrics.mAP50)}%</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Precision:</span>
              <span className="detail-value">{formatMetric(modelData.metrics.precision)}%</span>
            </div>
            <div className="detail-row">
              <span className="detail-label">Recall:</span>
              <span className="detail-value">{formatMetric(modelData.metrics.recall)}%</span>
            </div>
          </>
        )}
        <div className="detail-row">
          <span className="detail-label">Input Size:</span>
          <span className="detail-value">{modelData.input_size}</span>
        </div>
        <div className="detail-row full-width">
          <span className="detail-label">Detectable Parts ({modelData.num_classes || modelData.classes.length}):</span>
          <div className="classes-grid">
            {modelData.classes.map((cls, i) => (
              <span key={i} className="class-badge">{cls}</span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ModelInfo;
