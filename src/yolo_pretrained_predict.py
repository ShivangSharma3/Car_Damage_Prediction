"""
YOLOv8 Predictor using Pre-trained COCO Model
Uses standard YOLOv8 trained on COCO dataset to detect vehicles and estimate damage
"""

import os
import json
import cv2
import numpy as np
from ultralytics import YOLO


class YOLOPretrainedPredictor:
    """Damage detection using pre-trained YOLOv8 on COCO dataset"""
    
    def __init__(self, model_path='yolov8n.pt', cost_mapping_path='config/cost_mapping.json'):
        """
        Initialize predictor with pre-trained YOLOv8 model
        
        Args:
            model_path: Path to YOLOv8 weights (uses pre-trained COCO model)
            cost_mapping_path: Path to cost mapping JSON
        """
        print(f"Loading pre-trained YOLOv8 model from {model_path}...")
        self.model = YOLO(model_path)
        
        # Vehicle-related classes from COCO dataset
        self.vehicle_classes = {
            'car': 2,
            'truck': 7,
            'bus': 5,
            'motorcycle': 3
        }
        
        print(f"✓ YOLOv8 model loaded")
        
        # Load cost mapping
        with open(cost_mapping_path, 'r') as f:
            cost_data = json.load(f)
            self.cost_mapping = cost_data.get('car_parts', {})
            self.labor_rate = cost_data.get('labor_cost', {}).get('hourly_rate', 300)
        print(f"✓ Cost mapping loaded")
    
    def predict(self, image_path, confidence_threshold=0.25):
        """
        Detect vehicles and estimate damage based on image analysis
        
        Args:
            image_path: Path to image file
            confidence_threshold: Minimum confidence for detection
            
        Returns:
            Dictionary with predictions and cost estimates
        """
        # Run inference
        results = self.model(image_path, conf=confidence_threshold, verbose=False)[0]
        
        # Load image for analysis
        img = cv2.imread(image_path)
        
        # Check if vehicle is detected
        boxes = results.boxes
        vehicle_detected = False
        vehicle_box = None
        
        for box in boxes:
            class_id = int(box.cls[0])
            if class_id in self.vehicle_classes.values():
                vehicle_detected = True
                vehicle_box = box.xyxy[0].tolist()
                break
        
        # Analyze image for damage indicators
        damage_score = self._analyze_image_for_damage(img, vehicle_box)
        
        # Determine if damaged based on various factors
        is_damaged = damage_score > 0.3
        
        # Estimate damaged parts based on analysis
        detected_parts = []
        if is_damaged:
            detected_parts = self._estimate_damaged_parts(img, damage_score, vehicle_box)
        
        # Calculate costs
        cost_estimate = self._calculate_costs(detected_parts, damage_score)
        
        result = {
            'success': True,
            'is_damaged': bool(is_damaged),
            'damage_score': float(damage_score),
            'vehicle_detected': bool(vehicle_detected),
            'detected_parts': detected_parts,
            'parts_count': int(len(detected_parts)),
            'cost_estimation': cost_estimate,
            'image_path': image_path
        }
        
        return result
    
    def _analyze_image_for_damage(self, img, vehicle_box=None):
        """
        Analyze image for damage indicators using computer vision
        
        Args:
            img: OpenCV image
            vehicle_box: Bounding box of vehicle (if detected)
            
        Returns:
            Damage score (0-1)
        """
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Focus on vehicle area if detected
        if vehicle_box is not None:
            x1, y1, x2, y2 = map(int, vehicle_box)
            gray_roi = gray[y1:y2, x1:x2]
            img_roi = img[y1:y2, x1:x2]
        else:
            gray_roi = gray
            img_roi = img
        
        # 1. Edge detection (damaged areas have irregular edges)
        edges = cv2.Canny(gray_roi, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        # 2. Color variance (damage creates color inconsistencies)
        hsv = cv2.cvtColor(img_roi, cv2.COLOR_BGR2HSV)
        color_std = np.std(hsv[:, :, 0])  # Hue variation
        
        # 3. Brightness irregularities (dents/scratches affect lighting)
        brightness_var = np.var(gray_roi)
        
        # 4. Texture analysis (damaged surfaces have different texture)
        laplacian = cv2.Laplacian(gray_roi, cv2.CV_64F)
        texture_score = np.var(laplacian)
        
        # Normalize scores
        edge_score = min(edge_density * 5, 1.0)
        color_score = min(color_std / 50, 1.0)
        brightness_score = min(brightness_var / 5000, 1.0)
        texture_score_norm = min(texture_score / 1000, 1.0)
        
        # Weighted average
        damage_score = (
            edge_score * 0.3 +
            color_score * 0.25 +
            brightness_score * 0.25 +
            texture_score_norm * 0.2
        )
        
        return damage_score
    
    def _estimate_damaged_parts(self, img, damage_score, vehicle_box=None):
        """
        Estimate which parts might be damaged based on image regions
        
        Args:
            img: OpenCV image
            damage_score: Overall damage score
            vehicle_box: Vehicle bounding box
            
        Returns:
            List of detected parts
        """
        h, w = img.shape[:2]
        
        if vehicle_box is not None:
            x1, y1, x2, y2 = map(int, vehicle_box)
            vh, vw = y2 - y1, x2 - x1
        else:
            x1, y1, x2, y2 = 0, 0, w, h
            vh, vw = h, w
        
        detected_parts = []
        
        # Divide vehicle into regions and analyze each
        regions = {
            'bumper': (x1, y1 + int(vh * 0.7), x2, y2),  # Bottom front
            'hood': (x1, y1, x2, y1 + int(vh * 0.3)),     # Top front
            'door': (x1 + int(vw * 0.3), y1 + int(vh * 0.3), x2 - int(vw * 0.3), y1 + int(vh * 0.7)),  # Middle
            'fender': (x1, y1 + int(vh * 0.3), x1 + int(vw * 0.3), y1 + int(vh * 0.7)),  # Left side
            'headlight': (x1 + int(vw * 0.1), y1 + int(vh * 0.5), x1 + int(vw * 0.3), y1 + int(vh * 0.7)),
            'mirror': (x1, y1 + int(vh * 0.2), x1 + int(vw * 0.15), y1 + int(vh * 0.4)),
        }
        
        for part_name, (rx1, ry1, rx2, ry2) in regions.items():
            # Ensure valid region
            rx1, ry1 = max(0, rx1), max(0, ry1)
            rx2, ry2 = min(w, rx2), min(h, ry2)
            
            if rx2 > rx1 and ry2 > ry1:
                region = img[ry1:ry2, rx1:rx2]
                region_score = self._analyze_image_for_damage(region)
                
                # If region shows damage, add to detected parts
                if region_score > 0.35:
                    confidence = float(min(region_score * 1.2, 0.95))
                    detected_parts.append({
                        'part': part_name,
                        'confidence': confidence,
                        'bbox': [float(rx1), float(ry1), float(rx2), float(ry2)],
                        'class_id': 0
                    })
        
        # If high damage score but no parts detected, add default parts
        if damage_score > 0.5 and len(detected_parts) == 0:
            detected_parts.append({
                'part': 'bumper',
                'confidence': float(damage_score * 0.8),
                'bbox': [float(x1), float(y1 + int(vh * 0.7)), float(x2), float(y2)],
                'class_id': 0
            })
        
        return detected_parts
    
    def _calculate_costs(self, detected_parts, damage_score):
        """Calculate repair costs"""
        
        if not detected_parts:
            return {
                'parts_breakdown': [],
                'subtotal': 0,
                'labor_cost': 0,
                'labor_hours': 0,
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
            
            if part_name in self.cost_mapping:
                part_data = self.cost_mapping[part_name]
                
                # Severity based on confidence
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
                # Estimate labor hours based on severity
                if severity == 'Severe':
                    part_labor = 3
                elif severity == 'Moderate':
                    part_labor = 2
                else:
                    part_labor = 1
                
                parts_breakdown.append({
                    'part': part_name,
                    'severity': severity,
                    'base_cost': int(cost),
                    'multiplier': float(multiplier),
                    'final_cost': int(final_cost),
                    'labor_hours': int(part_labor),
                    'cost_type': cost_type,
                    'confidence': float(confidence)
                })
                
                subtotal += final_cost
                labor_hours += part_labor
        
        # Calculate labor
        labor_rate = self.labor_rate
        labor_cost = int(labor_hours * labor_rate)
        grand_total = subtotal + labor_cost
        
        # Overall severity
        avg_confidence = np.mean([p['confidence'] for p in detected_parts])
        if avg_confidence > 0.7 or len(detected_parts) > 3:
            overall_severity = 'Severe'
            recommendation = 'Severe damage detected - Professional assessment recommended'
        elif avg_confidence > 0.4 or len(detected_parts) > 1:
            overall_severity = 'Moderate'
            recommendation = 'Moderate damage detected - Repair recommended'
        else:
            overall_severity = 'Minor'
            recommendation = 'Minor damage detected - Can be repaired easily'
        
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


# Test script
if __name__ == '__main__':
    print("=" * 60)
    print("Testing Pre-trained YOLOv8 Car Damage Predictor")
    print("=" * 60)
    
    predictor = YOLOPretrainedPredictor()
    
    # Test images
    test_images = [
        'data/raw/data1a/training/00-damage/0001.JPEG',
        'data/raw/data1a/training/00-damage/0107.JPEG',
        'data/raw/data1a/training/01-whole/0071.jpg',
    ]
    
    for img_path in test_images:
        if os.path.exists(img_path):
            print(f"\n{'─' * 60}")
            print(f"Testing: {img_path}")
            print(f"{'─' * 60}")
            
            result = predictor.predict(img_path)
            
            print(f"  Vehicle detected: {result['vehicle_detected']}")
            print(f"  Damage score: {result['damage_score']:.2f}")
            print(f"  Damaged: {result['is_damaged']}")
            print(f"  Parts detected: {result['parts_count']}")
            
            if result['detected_parts']:
                for part in result['detected_parts']:
                    print(f"    - {part['part']}: {part['confidence']*100:.1f}%")
            
            cost = result['cost_estimation']
            print(f"\n  Cost Estimate:")
            print(f"    Severity: {cost['severity']}")
            print(f"    Parts cost: ₹{cost['subtotal']:,}")
            print(f"    Labor cost: ₹{cost['labor_cost']:,}")
            print(f"    Grand total: ₹{cost['grand_total']:,}")
            print(f"    {cost['recommendation']}")
    
    print(f"\n{'=' * 60}")
    print("✓ Testing complete!")
    print("=" * 60)
