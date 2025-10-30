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

  const accuracy = modelData.accuracy 
    ? (typeof modelData.accuracy === 'number' 
        ? (modelData.accuracy * 100).toFixed(2) 
        : modelData.accuracy)
    : 'N/A';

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
          <span className="detail-label">Accuracy:</span>
          <span className="detail-value highlight">{accuracy}%</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Input Size:</span>
          <span className="detail-value">{modelData.input_size}</span>
        </div>
        <div className="detail-row">
          <span className="detail-label">Classes:</span>
          <span className="detail-value">
            {modelData.classes.map((cls, i) => (
              <span key={i} className="class-badge">{cls}</span>
            ))}
          </span>
        </div>
      </div>
    </div>
  );
};

export default ModelInfo;
