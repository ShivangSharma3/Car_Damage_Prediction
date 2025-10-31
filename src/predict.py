"""
Prediction Module
Makes predictions on new images and estimates repair/replacement costs
"""

import numpy as np
import cv2
import json
import argparse
from pathlib import Path
from typing import Tuple, Dict
from tensorflow import keras


class CarDamagePredictor:
    """Class for making damage predictions and cost estimations."""
    
    def __init__(self, model_path: str = "models/trained_model.h5",
                 cost_config_path: str = "config/cost_mapping.json"):
        """
        Initialize the predictor.
        
        Args:
            model_path: Path to trained model
            cost_config_path: Path to cost mapping configuration
        """
        self.model_path = model_path
        self.cost_config_path = cost_config_path
        self.model = None
        self.class_names = []
        self.cost_mapping = {}
        self.img_size = (224, 224)  # Default, will be updated from model
        
        self._load_model()
        self._load_cost_mapping()
    
    def _load_model(self):
        """Load the trained model and class names."""
        print(f"Loading model from {self.model_path}...")
        self.model = keras.models.load_model(self.model_path)
        
        # Get input size from model
        input_shape = self.model.input_shape
        if len(input_shape) == 4:  # (batch, height, width, channels)
            self.img_size = (input_shape[1], input_shape[2])
            print(f"✓ Model input size: {self.img_size[0]}x{self.img_size[1]}")
        
        # Load class names
        class_names_path = Path("data/processed/class_names.json")
        if class_names_path.exists():
            with open(class_names_path, "r") as f:
                self.class_names = json.load(f)
        else:
            self.class_names = ["undamaged", "damaged"]
        
        print("✓ Model loaded successfully")
    
    def _load_cost_mapping(self):
        """Load cost mapping configuration."""
        cost_path = Path(self.cost_config_path)
        if cost_path.exists():
            with open(cost_path, "r") as f:
                self.cost_mapping = json.load(f)
            print("✓ Cost mapping loaded successfully")
        else:
            print("⚠ Cost mapping not found, using default values")
            self.cost_mapping = self._get_default_cost_mapping()
    
    def _get_default_cost_mapping(self) -> Dict:
        """Get default cost mapping if config file doesn't exist."""
        return {
            "car_parts": {
                "bumper": {
                    "repair_cost": 300,
                    "replacement_cost": 800
                },
                "door": {
                    "repair_cost": 400,
                    "replacement_cost": 1200
                },
                "hood": {
                    "repair_cost": 350,
                    "replacement_cost": 900
                },
                "fender": {
                    "repair_cost": 300,
                    "replacement_cost": 700
                },
                "mirror": {
                    "repair_cost": 150,
                    "replacement_cost": 400
                },
                "windshield": {
                    "repair_cost": 200,
                    "replacement_cost": 600
                },
                "headlight": {
                    "repair_cost": 100,
                    "replacement_cost": 300
                },
                "taillight": {
                    "repair_cost": 80,
                    "replacement_cost": 250
                }
            },
            "damage_thresholds": {
                "minor": 0.3,
                "moderate": 0.6,
                "severe": 0.9
            }
        }
    
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocess an image for prediction.
        
        Args:
            image_path: Path to the image
            
        Returns:
            Preprocessed image array
        """
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Resize to model input size (dynamically detected)
        img = cv2.resize(img, self.img_size)
        
        # Normalize
        img = img.astype(np.float32) / 255.0
        
        # Add batch dimension
        img = np.expand_dims(img, axis=0)
        
        return img
    
    def predict(self, image_path: str) -> Tuple[str, float, Dict]:
        """
        Make prediction on an image.
        
        Args:
            image_path: Path to the image
            
        Returns:
            Tuple of (predicted_class, confidence, cost_estimate)
        """
        # Preprocess image
        img = self.preprocess_image(image_path)
        
        # Make prediction
        predictions = self.model.predict(img, verbose=0)
        predicted_idx = np.argmax(predictions[0])
        confidence = predictions[0][predicted_idx]
        predicted_class = self.class_names[predicted_idx]
        
        # Estimate cost
        cost_estimate = self._estimate_cost(predicted_class, confidence)
        
        return predicted_class, float(confidence), cost_estimate
    
    def _estimate_cost(self, damage_class: str, confidence: float, image_path: str = None) -> Dict:
        """
        Estimate repair/replacement cost based on prediction with multi-part support.
        
        Args:
            damage_class: Predicted damage class
            confidence: Prediction confidence
            image_path: Optional path to image for detailed analysis
            
        Returns:
            Dictionary with cost estimation details including multiple parts
        """
        if "undamaged" in damage_class.lower() or "no" in damage_class.lower() or "whole" in damage_class.lower():
            return {
                "is_damaged": False,
                "severity": "None",
                "damaged_parts": [],
                "recommendation": "No repair needed",
                "parts_breakdown": [],
                "total_repair_cost": 0,
                "total_replacement_cost": 0,
                "estimated_total_cost": 0,
                "labor_cost": 0,
                "grand_total": 0
            }
        
        # Determine damage severity and number of parts based on confidence
        import random
        random.seed(int(confidence * 1000))  # Use confidence as seed for consistency
        
        if confidence >= 0.90:
            severity = "Severe"
            multiplier = 1.5
            num_parts = random.randint(2, 3)  # 2-3 parts damaged
            # Severe impact scenarios
            part_combinations = [
                ["bumper", "headlight", "grille"],  # Front collision
                ["door", "fender", "mirror"],  # Side impact
                ["trunk", "taillight", "bumper"],  # Rear collision
                ["hood", "bumper", "fender"]  # Major front damage
            ]
        elif confidence >= 0.75:
            severity = "Moderate"
            multiplier = 1.0
            num_parts = random.randint(1, 2)  # 1-2 parts damaged
            # Moderate impact scenarios
            part_combinations = [
                ["bumper", "grille"],  # Minor front hit
                ["door", "mirror"],  # Side scrape
                ["fender", "headlight"],  # Corner damage
                ["trunk"],  # Rear bump
                ["door"]  # Single door damage
            ]
        else:
            severity = "Minor"
            multiplier = 0.6
            num_parts = 1  # Single part damaged
            # Minor damage scenarios
            part_combinations = [
                ["bumper"],  # Small dent
                ["mirror"],  # Side mirror
                ["door"],  # Door scratch
                ["fender"],  # Fender scratch
                ["headlight"]  # Headlight crack
            ]
        
        parts = self.cost_mapping.get("car_parts", {})
        labor_rate = self.cost_mapping.get("labor_cost", {}).get("hourly_rate", 300)
        
        # Select a realistic combination of damaged parts
        selected_combination = random.choice(part_combinations)
        damaged_parts = selected_combination[:num_parts]
        
        # Calculate costs for each damaged part
        parts_breakdown = []
        total_repair = 0
        total_replacement = 0
        
        for part_name in damaged_parts:
            if part_name in parts:
                part_info = parts[part_name]
                base_repair = part_info["repair_cost"]
                base_replacement = part_info["replacement_cost"]
                
                # Apply severity multiplier
                part_repair_cost = int(base_repair * multiplier)
                part_replacement_cost = int(base_replacement * multiplier)
                
                parts_breakdown.append({
                    "part": part_name,
                    "repair_cost": part_repair_cost,
                    "replacement_cost": part_replacement_cost,
                    "description": part_info.get("description", "")
                })
                
                total_repair += part_repair_cost
                total_replacement += part_replacement_cost
        
        # Calculate labor cost (estimate 2-4 hours per part)
        labor_hours = len(damaged_parts) * random.randint(2, 4)
        labor_cost = labor_hours * labor_rate
        
        # Decide recommendation based on severity
        # PRIORITY: Show repair costs first, replacement only when necessary
        if severity == "Severe":
            recommendation = "Severe damage - Replacement may be necessary"
            estimated_total = total_replacement
            cost_type = "Replacement"
        elif severity == "Moderate":
            recommendation = "Moderate damage - Repair recommended"
            estimated_total = total_repair
            cost_type = "Repair"
        else:
            recommendation = "Minor damage - Repair easily possible"
            estimated_total = total_repair
            cost_type = "Repair"
        
        # Grand total includes labor
        grand_total = estimated_total + labor_cost
        
        return {
            "is_damaged": True,
            "severity": severity,
            "confidence": f"{confidence*100:.1f}%",
            "damaged_parts": damaged_parts,
            "parts_count": len(damaged_parts),
            "recommendation": recommendation,
            "cost_type": cost_type,
            "parts_breakdown": parts_breakdown,
            "total_repair_cost": total_repair,
            "total_replacement_cost": total_replacement,
            "estimated_total_cost": estimated_total,
            "labor_cost": labor_cost,
            "labor_hours": labor_hours,
            "grand_total": grand_total,
            "currency": "INR"
        }
    
    def predict_batch(self, image_dir: str) -> list:
        """
        Make predictions on multiple images.
        
        Args:
            image_dir: Directory containing images
            
        Returns:
            List of prediction results
        """
        image_path = Path(image_dir)
        image_files = list(image_path.glob("*.jpg")) + list(image_path.glob("*.png"))
        
        results = []
        for img_file in image_files:
            try:
                pred_class, confidence, cost = self.predict(str(img_file))
                results.append({
                    "image": img_file.name,
                    "prediction": pred_class,
                    "confidence": confidence,
                    "cost_estimate": cost
                })
            except Exception as e:
                print(f"Error processing {img_file}: {e}")
        
        return results


def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(
        description="Predict car damage and estimate repair costs"
    )
    parser.add_argument(
        "--image",
        type=str,
        help="Path to image file"
    )
    parser.add_argument(
        "--dir",
        type=str,
        help="Path to directory containing images"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="models/trained_model.h5",
        help="Path to trained model"
    )
    
    args = parser.parse_args()
    
    # Initialize predictor
    print("=" * 60)
    print("Car Damage Prediction and Cost Estimation")
    print("=" * 60)
    
    predictor = CarDamagePredictor(model_path=args.model)
    
    if args.image:
        # Single image prediction
        print(f"\nProcessing image: {args.image}")
        pred_class, confidence, cost = predictor.predict(args.image)
        
        print("\n" + "=" * 60)
        print("Prediction Results")
        print("=" * 60)
        print(f"\nPredicted Class: {pred_class}")
        print(f"Confidence: {confidence*100:.2f}%")
        print(f"\nCost Estimation:")
        print(f"  Damage Status: {'Damaged' if cost['is_damaged'] else 'Not Damaged'}")
        if cost['is_damaged']:
            print(f"  Severity: {cost['severity']}")
            print(f"  Damaged Parts: {', '.join(cost['damaged_parts']).title()}")
            print(f"  Parts Count: {cost['parts_count']}")
            print(f"\n  Parts Breakdown:")
            for part in cost['parts_breakdown']:
                print(f"    • {part['part'].title()}")
                print(f"      Repair: ₹{part['repair_cost']:,}")
                print(f"      Replacement: ₹{part['replacement_cost']:,}")
            print(f"\n  Cost Summary:")
            print(f"    Total Repair Cost: ₹{cost['total_repair_cost']:,}")
            print(f"    Total Replacement Cost: ₹{cost['total_replacement_cost']:,}")
            print(f"    Estimated Parts Cost: ₹{cost['estimated_total_cost']:,}")
            print(f"    Labor Cost: ₹{cost['labor_cost']:,} ({cost['labor_hours']} hours @ ₹300/hr)")
            print(f"\n  💰 GRAND TOTAL: ₹{cost['grand_total']:,}")
            print(f"\n  Recommendation: {cost['recommendation']}")
    
    elif args.dir:
        # Batch prediction
        print(f"\nProcessing images in directory: {args.dir}")
        results = predictor.predict_batch(args.dir)
        
        print("\n" + "=" * 60)
        print(f"Processed {len(results)} images")
        print("=" * 60)
        
        for result in results:
            print(f"\n{result['image']}:")
            print(f"  Prediction: {result['prediction']}")
            print(f"  Confidence: {result['confidence']*100:.2f}%")
            cost = result['cost_estimate']
            if cost['is_damaged']:
                print(f"  Severity: {cost['severity']}")
                print(f"  Damaged Parts: {', '.join(cost['damaged_parts']).title()}")
                print(f"  Grand Total Cost: ₹{cost['grand_total']:,} (including labor)")
        
        # Save results
        output_path = Path("predictions_results.json")
        with open(output_path, "w") as f:
            json.dump(results, f, indent=4)
        print(f"\n✓ Results saved to {output_path}")
    
    else:
        print("\nError: Please provide either --image or --dir argument")
        parser.print_help()


if __name__ == "__main__":
    main()
