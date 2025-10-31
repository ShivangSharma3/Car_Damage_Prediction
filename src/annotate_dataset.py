"""
Dataset Annotation Tool for Mask R-CNN
Creates COCO-format annotations for car damage detection
"""

import os
import json
import cv2
import numpy as np
from pathlib import Path
from datetime import datetime

class CarDamageAnnotator:
    """Tool to annotate car images with damaged parts"""
    
    def __init__(self, data_dir='data/raw/data1a'):
        self.data_dir = data_dir
        self.annotations_dir = 'data/annotations'
        os.makedirs(self.annotations_dir, exist_ok=True)
        
        # Car parts categories (matching cost_mapping.json)
        self.categories = [
            {"id": 0, "name": "background", "supercategory": "none"},
            {"id": 1, "name": "bumper", "supercategory": "exterior"},
            {"id": 2, "name": "door", "supercategory": "exterior"},
            {"id": 3, "name": "fender", "supercategory": "exterior"},
            {"id": 4, "name": "grille", "supercategory": "exterior"},
            {"id": 5, "name": "headlight", "supercategory": "lighting"},
            {"id": 6, "name": "taillight", "supercategory": "lighting"},
            {"id": 7, "name": "mirror", "supercategory": "exterior"},
            {"id": 8, "name": "hood", "supercategory": "exterior"},
            {"id": 9, "name": "trunk", "supercategory": "exterior"},
            {"id": 10, "name": "windshield", "supercategory": "glass"},
            {"id": 11, "name": "wheel", "supercategory": "wheel"},
            {"id": 12, "name": "roof", "supercategory": "exterior"},
            {"id": 13, "name": "pillar", "supercategory": "structure"},
            {"id": 14, "name": "quarter_panel", "supercategory": "exterior"},
            {"id": 15, "name": "running_board", "supercategory": "exterior"},
            {"id": 16, "name": "spoiler", "supercategory": "exterior"}
        ]
        
        self.coco_format = {
            "info": {
                "description": "Car Damage Detection Dataset",
                "version": "1.0",
                "year": 2025,
                "date_created": datetime.now().isoformat()
            },
            "licenses": [],
            "images": [],
            "annotations": [],
            "categories": self.categories
        }
        
        self.current_annotation_id = 1
    
    def create_pseudo_annotations(self, image_folder='training/00-damage'):
        """
        Create pseudo-annotations for damaged images
        Since we don't have real bounding boxes, we'll create full-image annotations
        with simulated damaged parts based on image analysis
        """
        print(f"Creating pseudo-annotations for {image_folder}...")
        
        folder_path = os.path.join(self.data_dir, image_folder)
        if not os.path.exists(folder_path):
            print(f"Folder not found: {folder_path}")
            return
        
        image_id = 1
        
        # Get all images
        for img_name in os.listdir(folder_path):
            if not (img_name.endswith('.JPEG') or img_name.endswith('.jpg')):
                continue
            
            img_path = os.path.join(folder_path, img_name)
            img = cv2.imread(img_path)
            
            if img is None:
                continue
            
            height, width = img.shape[:2]
            
            # Add image info
            image_info = {
                "id": image_id,
                "file_name": img_name,
                "width": width,
                "height": height,
                "folder": image_folder
            }
            self.coco_format["images"].append(image_info)
            
            # Simulate damaged parts detection using image analysis
            damaged_parts = self._detect_damaged_regions(img, image_id)
            
            for part_cat_id, bbox in damaged_parts:
                # Create annotation
                x, y, w, h = bbox
                annotation = {
                    "id": int(self.current_annotation_id),
                    "image_id": int(image_id),
                    "category_id": int(part_cat_id),
                    "bbox": [float(x), float(y), float(w), float(h)],
                    "area": float(w * h),
                    "iscrowd": 0,
                    "segmentation": [[
                        float(x), float(y),
                        float(x + w), float(y),
                        float(x + w), float(y + h),
                        float(x), float(y + h)
                    ]]
                }
                self.coco_format["annotations"].append(annotation)
                self.current_annotation_id += 1
            
            image_id += 1
            
            if image_id % 100 == 0:
                print(f"Processed {image_id} images...")
        
        print(f"✓ Created annotations for {image_id} images")
    
    def _detect_damaged_regions(self, img, image_id):
        """
        Simulate damaged part detection using image processing
        This is a placeholder - in production, you'd use actual annotations
        """
        height, width = img.shape[:2]
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect edges to find potential damage regions
        edges = cv2.Canny(gray, 50, 150)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        damaged_parts = []
        
        # If significant contours found, create bounding boxes
        if len(contours) > 10:
            # Sort contours by area
            contours = sorted(contours, key=cv2.contourArea, reverse=True)
            
            # Take top 2-3 largest contours as damaged regions
            for i, cnt in enumerate(contours[:3]):
                if cv2.contourArea(cnt) < width * height * 0.01:  # Skip small regions
                    continue
                
                x, y, w, h = cv2.boundingRect(cnt)
                
                # Randomly assign a car part category
                # In production, this should be based on position or manual annotation
                part_categories = [1, 2, 3, 5, 7, 8]  # Common damaged parts
                category_id = np.random.choice(part_categories)
                
                damaged_parts.append((category_id, (x, y, w, h)))
        
        # If no contours or too few, create a default annotation
        if len(damaged_parts) == 0:
            # Random part
            category_id = np.random.choice([1, 2, 3, 5, 7, 8])
            # Use portion of image
            x, y = width * 0.2, height * 0.2
            w, h = width * 0.6, height * 0.6
            damaged_parts.append((category_id, (x, y, w, h)))
        
        return damaged_parts
    
    def save_annotations(self, split='train'):
        """Save annotations to COCO format JSON file"""
        output_path = os.path.join(self.annotations_dir, f'{split}_annotations.json')
        
        with open(output_path, 'w') as f:
            json.dump(self.coco_format, f, indent=2)
        
        print(f"✓ Annotations saved to {output_path}")
        print(f"  - Images: {len(self.coco_format['images'])}")
        print(f"  - Annotations: {len(self.coco_format['annotations'])}")
        print(f"  - Categories: {len(self.coco_format['categories'])}")


def create_annotations():
    """Create annotations for the dataset"""
    print("=" * 60)
    print("Car Damage Dataset Annotation")
    print("=" * 60)
    
    annotator = CarDamageAnnotator()
    
    # Create annotations for damaged images
    print("\n1. Processing damaged images...")
    annotator.create_pseudo_annotations('training/00-damage')
    
    # Save annotations
    print("\n2. Saving annotations...")
    annotator.save_annotations('train')
    
    print("\n✓ Annotation process complete!")
    print("\nNote: These are pseudo-annotations generated automatically.")
    print("For production use, manual annotation with tools like LabelImg or VGG Image Annotator is recommended.")


if __name__ == '__main__':
    create_annotations()
