"""
YOLOv8 Prediction Script for Car Damage Detection
Detects damaged car parts and estimates repair costs
"""

import os
import cv2
import json
import numpy as np
from pathlib import Path
from ultralytics import YOLO
import sys

class YOLOCarDamagePredictor:
    """YOLOv8-based car damage predictor"""
    
    def __init__(self, 
                 model_path='models/car_damage_yolov82/weights/best.pt',
                 cost_mapping_path='config/cost_mapping.json'):
        """
        Initialize predictor
        
        Args:
            model_path: Path to trained YOLOv8 model
        """
        self.model_path = model_path
        self.model = None
        self.cost_mapping = {}
        self.class_names = [
            'bumper', 'door', 'fender', 'grille', 'headlight', 'taillight',
            'mirror', 'hood', 'trunk', 'windshield', 'wheel', 'roof',
            'pillar', 'quarter_panel', 'running_board', 'spoiler'
        ]
        
        self._load_model()
        self._load_cost_mapping()
    
    def _load_model(self):
        """Load trained YOLOv8 model"""
        if not os.path.exists(self.model_path):
            print(f"⚠️  Model not found at {self.model_path}")
            print("Using pre-trained YOLOv8n as fallback...")
            self.model_path = 'yolov8n.pt'
        
        self.model = YOLO(self.model_path)
        print(f"✓ YOLOv8 model loaded from {self.model_path}")
    
    def _load_cost_mapping(self):
        """Load cost mapping from JSON file"""
        cost_path = 'config/cost_mapping.json'
        with open(cost_path, 'r') as f:
            self.cost_mapping = json.load(f)
        print(f"✓ Cost mapping loaded successfully")
    
    def predict(self, image_path, confidence_threshold=0.25):
        """
        Predict damaged car parts and estimate costs
        
        Args:
            image_path: Path to image file
            confidence_threshold: Minimum confidence for detection
            
        Returns:
            Dictionary with predictions and cost estimates
        """
        # Run inference
        results = self.model(image_path, conf=confidence_threshold, verbose=False)[0]
        
        # Parse results
        boxes = results.boxes
        detected_parts = []
        
        if len(boxes) > 0:
            for box in boxes:
                # Get box data
                class_id = int(box.cls[0])
                confidence = float(box.conf[0])
                bbox = box.xyxy[0].tolist()  # [x1, y1, x2, y2]
                
                # Get part name
                part_name = self.class_names[class_id]
                
                detected_parts.append({
                    'part': part_name,
                    'confidence': confidence,
                    'bbox': bbox,
                    'class_id': class_id
                })
        
        # Calculate costs
        cost_estimate = self._calculate_costs(detected_parts)
        
        # Determine damage status
        is_damaged = len(detected_parts) > 0
        
        result = {
            'success': True,
            'is_damaged': is_damaged,
            'detected_parts': detected_parts,
            'parts_count': len(detected_parts),
            'cost_estimation': cost_estimate,
            'image_path': image_path
        }
        
        return result
    
    def _calculate_costs(self, detected_parts):
        """Calculate repair costs for detected parts"""
        
        if not detected_parts:
            return {
                'parts_breakdown': [],
                'subtotal': 0,
                'labor_cost': 0,
                'grand_total': 0,
                'currency': 'INR',
                'severity': 'None',
                'recommendation': 'No damage detected'
            }
        
        parts_breakdown = []
        subtotal = 0
        labor_hours = 0
        
        for part_info in detected_parts:
            part_name = part_info['part']
            confidence = part_info['confidence']
            
            # Get cost from mapping
            if part_name in self.cost_mapping:
                part_data = self.cost_mapping[part_name]
                
                # Determine severity based on confidence
                # Higher confidence = more visible/severe damage
                if confidence > 0.7:
                    severity = 'Severe'
                    cost = part_data['replacement_cost']
                    cost_type = 'replacement'
                    multiplier = 1.5
                elif confidence > 0.4:
                    severity = 'Moderate'
                    cost = part_data['repair_cost']
                    cost_type = 'repair'
                    multiplier = 1.0
                else:
                    severity = 'Minor'
                    cost = part_data['repair_cost']
                    cost_type = 'repair'
                    multiplier = 0.5
                
                final_cost = int(cost * multiplier)
                part_labor = part_data['labor_hours']
                
                parts_breakdown.append({
                    'part': part_name,
                    'severity': severity,
                    'base_cost': cost,
                    'multiplier': multiplier,
                    'final_cost': final_cost,
                    'labor_hours': part_labor,
                    'cost_type': cost_type,
                    'confidence': confidence
                })
                
                subtotal += final_cost
                labor_hours += part_labor
            else:
                # Unknown part, use average cost
                parts_breakdown.append({
                    'part': part_name,
                    'severity': 'Unknown',
                    'base_cost': 1000,
                    'multiplier': 1.0,
                    'final_cost': 1000,
                    'labor_hours': 1,
                    'cost_type': 'estimate',
                    'confidence': confidence
                })
                subtotal += 1000
                labor_hours += 1
        
        # Calculate labor cost
        labor_rate = self.cost_mapping.get('labor_rate_per_hour', 300)
        labor_cost = int(labor_hours * labor_rate)
        grand_total = subtotal + labor_cost
        
        # Overall severity
        avg_confidence = np.mean([p['confidence'] for p in detected_parts])
        if avg_confidence > 0.7 or len(detected_parts) > 3:
            overall_severity = 'Severe'
            recommendation = 'Severe damage - Professional assessment recommended'
        elif avg_confidence > 0.4 or len(detected_parts) > 1:
            overall_severity = 'Moderate'
            recommendation = 'Moderate damage - Repair recommended'
        else:
            overall_severity = 'Minor'
            recommendation = 'Minor damage - Repair easily possible'
        
        return {
            'parts_breakdown': parts_breakdown,
            'subtotal': subtotal,
            'labor_cost': labor_cost,
            'labor_hours': labor_hours,
            'grand_total': grand_total,
            'currency': 'INR',
            'severity': overall_severity,
            'recommendation': recommendation
        }
    
    def visualize(self, image_path, output_path=None):
        """
        Visualize predictions on image
        
        Args:
            image_path: Path to input image
            output_path: Path to save output (optional)
            
        Returns:
            Annotated image
        """
        # Run prediction with visualization
        results = self.model(image_path, conf=0.25)[0]
        
        # Get annotated image
        annotated_img = results.plot()
        
        # Save if output path provided
        if output_path:
            cv2.imwrite(output_path, annotated_img)
            print(f"✓ Annotated image saved to {output_path}")
        
        return annotated_img


def test_predictor():
    """Test the YOLOv8 predictor"""
    
    print("=" * 60)
    print("Testing YOLOv8 Car Damage Predictor")
    print("=" * 60)
    
    # Initialize predictor
    predictor = YOLOCarDamagePredictor()
    
    # Test on sample images
    test_images = [
        'data/raw/data1a/training/00-damage/0001.JPEG',
        'data/raw/data1a/training/00-damage/0107.JPEG',
        'data/raw/data1a/training/01-whole/0071.jpg'
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n" + "-" * 60)
            print(f"Testing: {img_path}")
            print("-" * 60)
            
            result = predictor.predict(img_path)
            
            print(f"  Damaged: {result['is_damaged']}")
            print(f"  Parts detected: {result['parts_count']}")
            
            if result['detected_parts']:
                for part in result['detected_parts']:
                    print(f"    - {part['part']}: {part['confidence']:.2%}")
            
            cost = result['cost_estimation']
            print(f"\n  Cost Estimate:")
            print(f"    Severity: {cost['severity']}")
            print(f"    Parts cost: ₹{cost['subtotal']:,}")
            print(f"    Labor cost: ₹{cost['labor_cost']:,}")
            print(f"    Grand total: ₹{cost['grand_total']:,}")
            print(f"    {cost['recommendation']}")
            
            # Visualize
            output_path = f"uploads/yolo_test_{Path(img_path).stem}.jpg"
            os.makedirs('uploads', exist_ok=True)
            predictor.visualize(img_path, output_path)
        else:
            print(f"\n⚠️  Image not found: {img_path}")
    
    print("\n" + "=" * 60)
    print("✓ Testing complete!")
    print("=" * 60)


if __name__ == '__main__':
    test_predictor()
