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
        
        self._load_model()
        self._load_cost_mapping()
    
    def _load_model(self):
        """Load the trained model and class names."""
        print(f"Loading model from {self.model_path}...")
        self.model = keras.models.load_model(self.model_path)
        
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
        
        # Resize to model input size
        img = cv2.resize(img, (224, 224))
        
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
    
    def _estimate_cost(self, damage_class: str, confidence: float) -> Dict:
        """
        Estimate repair/replacement cost based on prediction.
        
        Args:
            damage_class: Predicted damage class
            confidence: Prediction confidence
            
        Returns:
            Dictionary with cost estimation details
        """
        if "undamaged" in damage_class.lower() or "no" in damage_class.lower():
            return {
                "is_damaged": False,
                "severity": "none",
                "recommendation": "No repair needed",
                "repair_cost": 0,
                "replacement_cost": 0,
                "estimated_cost": 0
            }
        
        # Determine damage severity based on confidence
        thresholds = self.cost_mapping.get("damage_thresholds", {
            "minor": 0.3, "moderate": 0.6, "severe": 0.9
        })
        
        if confidence < thresholds["minor"]:
            severity = "minor"
            multiplier = 0.5
        elif confidence < thresholds["moderate"]:
            severity = "moderate"
            multiplier = 1.0
        else:
            severity = "severe"
            multiplier = 1.5
        
        # Get average costs for common car parts
        parts = self.cost_mapping.get("car_parts", {})
        if parts:
            avg_repair = np.mean([p["repair_cost"] for p in parts.values()])
            avg_replacement = np.mean([p["replacement_cost"] for p in parts.values()])
        else:
            avg_repair = 300
            avg_replacement = 800
        
        repair_cost = int(avg_repair * multiplier)
        replacement_cost = int(avg_replacement * multiplier)
        
        # Decide recommendation
        if severity == "minor" or severity == "moderate":
            recommendation = "Repair recommended"
            estimated_cost = repair_cost
        else:
            recommendation = "Replacement recommended"
            estimated_cost = replacement_cost
        
        return {
            "is_damaged": True,
            "severity": severity,
            "recommendation": recommendation,
            "repair_cost": repair_cost,
            "replacement_cost": replacement_cost,
            "estimated_cost": estimated_cost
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
            print(f"  Severity: {cost['severity'].capitalize()}")
            print(f"  Recommendation: {cost['recommendation']}")
            print(f"  Repair Cost: ₹{cost['repair_cost']:,}")
            print(f"  Replacement Cost: ₹{cost['replacement_cost']:,}")
            print(f"  Estimated Cost: ₹{cost['estimated_cost']:,}")
    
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
                print(f"  Estimated Cost: ₹{cost['estimated_cost']:,}")
        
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
