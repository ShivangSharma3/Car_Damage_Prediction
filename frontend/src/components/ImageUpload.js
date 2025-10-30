import React, { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import './ImageUpload.css';

const ImageUpload = ({ onUpload, loading }) => {
  const [preview, setPreview] = useState(null);

  const onDrop = useCallback((acceptedFiles) => {
    const file = acceptedFiles[0];
    if (file) {
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(file);

      // Upload file
      onUpload(file);
    }
  }, [onUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png']
    },
    multiple: false,
    disabled: loading
  });

  return (
    <div className="image-upload-container">
      <div 
        {...getRootProps()} 
        className={`dropzone ${isDragActive ? 'active' : ''} ${loading ? 'disabled' : ''}`}
      >
        <input {...getInputProps()} />
        
        <div className="upload-icon">📸</div>
        
        {isDragActive ? (
          <p className="upload-text">Drop the image here...</p>
        ) : (
          <>
            <p className="upload-text">
              Drag & drop a car image here
            </p>
            <p className="upload-subtext">or</p>
            <button className="upload-button" disabled={loading}>
              Browse Files
            </button>
            <p className="upload-hint">
              Supported formats: JPG, JPEG, PNG
            </p>
          </>
        )}
      </div>

      <div className="features">
        <div className="feature-item">
          <span className="feature-icon">🔍</span>
          <h3>Instant Detection</h3>
          <p>AI analyzes damage in seconds</p>
        </div>
        <div className="feature-item">
          <span className="feature-icon">💰</span>
          <h3>Cost Estimation</h3>
          <p>Get repair & replacement costs</p>
        </div>
        <div className="feature-item">
          <span className="feature-icon">📊</span>
          <h3>Detailed Analysis</h3>
          <p>Severity assessment & recommendations</p>
        </div>
      </div>
    </div>
  );
};

export default ImageUpload;
