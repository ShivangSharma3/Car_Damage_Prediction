"""
Flask API for Car Damage Detection
Provides REST endpoints for image upload and prediction
"""

import os
import sys
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import numpy as np
from PIL import Image
import io

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from predict import CarDamagePredictor

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'JPEG', 'JPG', 'PNG'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize predictor (load model once at startup)
print("Loading model...")
predictor = CarDamagePredictor()
print("Model loaded successfully!")


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def home():
    """API home endpoint"""
    return jsonify({
        'message': 'Car Damage Detection API',
        'version': '1.0',
        'endpoints': {
            '/api/health': 'Health check',
            '/api/predict': 'POST - Upload image for prediction'
        }
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': predictor.model is not None
    })


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Predict car damage from uploaded image
    
    Expected: multipart/form-data with 'image' field
    Returns: JSON with prediction, confidence, and cost estimation
    """
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({
                'error': 'No image file provided',
                'message': 'Please upload an image file'
            }), 400
        
        file = request.files['image']
        
        # Check if file is selected
        if file.filename == '':
            return jsonify({
                'error': 'No file selected',
                'message': 'Please select an image file'
            }), 400
        
        # Check if file type is allowed
        if not allowed_file(file.filename):
            return jsonify({
                'error': 'Invalid file type',
                'message': f'Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Read image file
        image_bytes = file.read()
        
        # Verify it's a valid image
        try:
            image = Image.open(io.BytesIO(image_bytes))
            image.verify()  # Verify it's actually an image
            
            # Reopen image (verify() closes it)
            image = Image.open(io.BytesIO(image_bytes))
        except Exception as e:
            return jsonify({
                'error': 'Invalid image file',
                'message': 'Could not read the image file'
            }), 400
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save the image
        with open(filepath, 'wb') as f:
            f.write(image_bytes)
        
        # Make prediction
        pred_class, confidence, cost_info = predictor.predict(filepath)
        
        # Clean up - remove uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        # Prepare response
        response = {
            'success': True,
            'prediction': {
                'class': pred_class,
                'class_name': 'Damaged' if pred_class == '00-damage' else 'No Damage',
                'confidence': float(confidence * 100),  # Convert to percentage
            },
            'damage_analysis': {
                'is_damaged': cost_info['is_damaged'],
                'severity': cost_info.get('severity', 'None'),
                'damaged_parts': cost_info.get('damaged_parts', []),
                'parts_count': cost_info.get('parts_count', 0),
                'recommendation': cost_info.get('recommendation', 'No action needed')
            },
            'cost_estimation': {
                'parts_breakdown': cost_info.get('parts_breakdown', []),
                'total_repair_cost': cost_info.get('total_repair_cost', 0),
                'total_replacement_cost': cost_info.get('total_replacement_cost', 0),
                'estimated_total_cost': cost_info.get('estimated_total_cost', 0),
                'labor_cost': cost_info.get('labor_cost', 0),
                'labor_hours': cost_info.get('labor_hours', 0),
                'grand_total': cost_info.get('grand_total', 0),
                'currency': 'INR'
            }
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        print(f"Error during prediction: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            'error': 'Prediction failed',
            'message': str(e)
        }), 500


@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get model information"""
    try:
        # Load training history if available
        history_path = 'models/training_history.json'
        training_info = {}
        
        if os.path.exists(history_path):
            with open(history_path, 'r') as f:
                training_info = json.load(f)
        
        return jsonify({
            'model_name': 'Car Damage Detection CNN',
            'architecture': 'MobileNetV2 (Transfer Learning)',
            'accuracy': training_info.get('test_accuracy', 'N/A'),
            'classes': ['00-damage (Damaged)', '01-whole (No Damage)'],
            'input_size': '224x224x3',
            'training_info': training_info
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': 'Could not load model info',
            'message': str(e)
        }), 500


if __name__ == '__main__':
    import os
    import sys
    
    print("=" * 60)
    print("🚗 Car Damage Detection API Server")
    print("=" * 60)
    print(f"✅ Model loaded and ready!")
    print(f"✅ Server starting on http://localhost:5001")
    print(f"✅ CORS enabled for React frontend")
    print("=" * 60)
    
    # Disable debug mode when running in background (no terminal)
    # Check if stdin is connected to a terminal
    debug_mode = sys.stdin.isatty() if hasattr(sys.stdin, 'isatty') else False
    
    if not debug_mode:
        print("🔒 Running in production mode (debug disabled)")
    
    app.run(debug=debug_mode, host='0.0.0.0', port=5001, use_reloader=False)
