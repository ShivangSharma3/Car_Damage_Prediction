import React, { useState } from 'react';
import axios from 'axios';
import './App.css';
import ImageUpload from './components/ImageUpload';
import PredictionResult from './components/PredictionResult';
import ModelInfo from './components/ModelInfo';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001';

function App() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [selectedImage, setSelectedImage] = useState(null);
  const [showModelInfo, setShowModelInfo] = useState(false);

  const handleImageUpload = async (file) => {
    setLoading(true);
    setError(null);
    setResult(null);

    // Create preview URL
    const imageUrl = URL.createObjectURL(file);
    setSelectedImage(imageUrl);

    try {
      // Create FormData
      const formData = new FormData();
      formData.append('image', file);

      // Send to API
      const response = await axios.post(`${API_URL}/api/predict`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      setResult(response.data);
    } catch (err) {
      console.error('Prediction error:', err);
      setError(
        err.response?.data?.message || 
        err.message || 
        'Failed to analyze image. Please try again.'
      );
      setSelectedImage(null);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
    setSelectedImage(null);
    if (selectedImage) {
      URL.revokeObjectURL(selectedImage);
    }
  };

  return (
    <div className="App">
      <header className="App-header">
        <div className="header-content">
          <div className="logo">
            <span className="logo-icon">🚗</span>
            <h1>Car Damage Detection</h1>
          </div>
          <p className="subtitle">AI-Powered Damage Assessment & Cost Estimation</p>
          <button 
            className="info-button"
            onClick={() => setShowModelInfo(!showModelInfo)}
          >
            {showModelInfo ? '✕ Close Info' : 'ℹ️ Model Info'}
          </button>
        </div>
      </header>

      <main className="App-main">
        {showModelInfo && <ModelInfo apiUrl={API_URL} />}

        <div className="content-container">
          {!result && !loading && (
            <ImageUpload 
              onUpload={handleImageUpload} 
              loading={loading}
            />
          )}

          {loading && (
            <div className="loading-container">
              <div className="spinner"></div>
              <p>Analyzing image...</p>
              <p className="loading-subtext">Our AI is detecting damage and estimating costs</p>
            </div>
          )}

          {error && (
            <div className="error-container">
              <div className="error-icon">⚠️</div>
              <h3>Error</h3>
              <p>{error}</p>
              <button onClick={handleReset} className="retry-button">
                Try Again
              </button>
            </div>
          )}

          {result && selectedImage && (
            <PredictionResult 
              result={result} 
              imageUrl={selectedImage}
              onReset={handleReset}
            />
          )}
        </div>
      </main>

      <footer className="App-footer">
        <p>Powered by TensorFlow & MobileNetV2 | Accuracy: 91.3%</p>
        <p className="footer-note">Budget car pricing (Maruti Swift level)</p>
      </footer>
    </div>
  );
}

export default App;
