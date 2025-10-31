"""
YOLOv8 Training Script for Car Damage Detection
Trains YOLOv8 to detect damaged car parts
"""

import os
import yaml
from pathlib import Path
from ultralytics import YOLO
import json

def create_yolo_dataset_yaml():
    """Create YOLO dataset configuration file"""
    
    # Define dataset structure
    dataset_config = {
        'path': os.path.abspath('data'),  # Dataset root directory
        'train': 'yolo_dataset/images/train',  # Train images (relative to 'path')
        'val': 'yolo_dataset/images/val',  # Val images (relative to 'path')
        
        # Classes - car parts from cost_mapping.json
        'names': {
            0: 'bumper',
            1: 'door',
            2: 'fender',
            3: 'grille',
            4: 'headlight',
            5: 'taillight',
            6: 'mirror',
            7: 'hood',
            8: 'trunk',
            9: 'windshield',
            10: 'wheel',
            11: 'roof',
            12: 'pillar',
            13: 'quarter_panel',
            14: 'running_board',
            15: 'spoiler'
        }
    }
    
    # Save to yaml file
    yaml_path = 'data/yolo_dataset.yaml'
    with open(yaml_path, 'w') as f:
        yaml.dump(dataset_config, f, default_flow_style=False)
    
    print(f"✓ YOLO dataset config saved to {yaml_path}")
    return yaml_path


def convert_coco_to_yolo():
    """Convert COCO annotations to YOLO format"""
    
    print("\n" + "=" * 60)
    print("Converting COCO annotations to YOLO format")
    print("=" * 60)
    
    # Load COCO annotations
    coco_path = 'data/annotations/train_annotations.json'
    if not os.path.exists(coco_path):
        print("⚠️  COCO annotations not found. Creating them first...")
        from annotate_dataset import create_annotations
        create_annotations()
    
    with open(coco_path, 'r') as f:
        coco_data = json.load(f)
    
    # Create YOLO dataset directories
    yolo_base = Path('data/yolo_dataset')
    for split in ['train', 'val']:
        (yolo_base / 'images' / split).mkdir(parents=True, exist_ok=True)
        (yolo_base / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    print(f"\n✓ YOLO dataset directories created")
    print(f"  Images: {len(coco_data['images'])} total")
    print(f"  Annotations: {len(coco_data['annotations'])} total")
    
    # Split data: 80% train, 20% val
    split_idx = int(len(coco_data['images']) * 0.8)
    train_images = coco_data['images'][:split_idx]
    val_images = coco_data['images'][split_idx:]
    
    print(f"  Train: {len(train_images)} images")
    print(f"  Val: {len(val_images)} images")
    
    # Create mapping from image_id to annotations
    img_to_anns = {}
    for ann in coco_data['annotations']:
        img_id = ann['image_id']
        if img_id not in img_to_anns:
            img_to_anns[img_id] = []
        img_to_anns[img_id].append(ann)
    
    # Convert annotations
    converted_count = 0
    for split, images in [('train', train_images), ('val', val_images)]:
        for img_info in images:
            img_id = img_info['id']
            img_name = img_info['file_name']
            img_width = img_info['width']
            img_height = img_info['height']
            folder = img_info.get('folder', 'training/00-damage')
            
            # Source image path
            src_img_path = Path('data/raw/data1a') / folder / img_name
            
            # Destination paths
            dst_img_path = yolo_base / 'images' / split / img_name
            label_path = yolo_base / 'labels' / split / f"{Path(img_name).stem}.txt"
            
            # Copy image (create symlink for efficiency)
            if src_img_path.exists():
                if not dst_img_path.exists():
                    # Copy instead of symlink for compatibility
                    import shutil
                    shutil.copy2(src_img_path, dst_img_path)
            
            # Convert annotations to YOLO format
            yolo_annotations = []
            if img_id in img_to_anns:
                for ann in img_to_anns[img_id]:
                    # YOLO format: class_id center_x center_y width height (normalized)
                    bbox = ann['bbox']  # [x, y, width, height]
                    x, y, w, h = bbox
                    
                    # Convert to YOLO format (center coordinates, normalized)
                    center_x = (x + w / 2) / img_width
                    center_y = (y + h / 2) / img_height
                    norm_width = w / img_width
                    norm_height = h / img_height
                    
                    # Category ID (adjust to 0-indexed, and map to car parts)
                    # COCO categories start from 1, YOLO from 0
                    class_id = ann['category_id'] - 1  # 0-15 for 16 car parts
                    
                    yolo_annotations.append(
                        f"{class_id} {center_x:.6f} {center_y:.6f} {norm_width:.6f} {norm_height:.6f}"
                    )
            
            # Write labels file
            with open(label_path, 'w') as f:
                f.write('\n'.join(yolo_annotations))
            
            converted_count += 1
            if converted_count % 100 == 0:
                print(f"  Converted {converted_count} images...")
    
    print(f"\n✓ Conversion complete: {converted_count} images processed")
    return str(yolo_base)


def train_yolo():
    """Train YOLOv8 model for car parts detection"""
    
    print("\n" + "=" * 60)
    print("YOLOv8 Car Parts Detection Training")
    print("=" * 60)
    
    # Create dataset yaml
    yaml_path = create_yolo_dataset_yaml()
    
    # Convert annotations
    yolo_dataset_path = convert_coco_to_yolo()
    
    # Load configuration
    config_path = 'config/model_config.json'
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    # Update config for YOLO
    config['architecture'] = 'yolov8'
    config['img_size'] = [640, 640]  # Standard YOLO size
    config['num_classes'] = 16  # 16 car parts
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"\n✓ Configuration updated")
    print(f"  Architecture: yolov8")
    print(f"  Image size: 640x640")
    print(f"  Classes: 16 car parts")
    
    # Initialize YOLOv8 model
    # Start with YOLOv8n (nano) - fastest for testing
    # Can upgrade to yolov8s, yolov8m, yolov8l, yolov8x for better accuracy
    print("\n" + "=" * 60)
    print("Loading YOLOv8n (nano) pre-trained model...")
    print("=" * 60)
    
    model = YOLO('yolov8n.pt')  # Load pre-trained YOLOv8 nano model
    
    print("\n✓ Model loaded")
    print(f"  Model: YOLOv8n")
    print(f"  Parameters: ~3.2M")
    print(f"  Speed: ~1.7ms (GPU), ~10ms (CPU)")
    
    # Training parameters
    epochs = config.get('epochs', 50)
    batch_size = config.get('batch_size', 16)
    img_size = config.get('img_size', [640, 640])[0]
    
    print(f"\n" + "=" * 60)
    print("Starting Training")
    print("=" * 60)
    print(f"  Epochs: {epochs}")
    print(f"  Batch size: {batch_size}")
    print(f"  Image size: {img_size}x{img_size}")
    print(f"  Dataset: {yaml_path}")
    
    # Train the model
    results = model.train(
        data=yaml_path,
        epochs=epochs,
        imgsz=img_size,
        batch=batch_size,
        name='car_damage_yolov8',
        project='models',
        patience=10,  # Early stopping patience
        save=True,
        save_period=5,  # Save checkpoint every 5 epochs
        device='cpu',  # Use CPU for compatibility (can change to 'mps' or '0' for GPU)
        workers=4,
        plots=True,  # Generate training plots
        verbose=True
    )
    
    print("\n" + "=" * 60)
    print("Training Complete!")
    print("=" * 60)
    print(f"  Best model saved to: models/car_damage_yolov8/weights/best.pt")
    print(f"  Last model saved to: models/car_damage_yolov8/weights/last.pt")
    print(f"  Results saved to: models/car_damage_yolov8/")
    
    # Validate the model
    print("\n" + "=" * 60)
    print("Validating Model")
    print("=" * 60)
    
    metrics = model.val()
    
    print(f"\n✓ Validation Results:")
    print(f"  mAP50: {metrics.box.map50:.4f}")
    print(f"  mAP50-95: {metrics.box.map:.4f}")
    print(f"  Precision: {metrics.box.mp:.4f}")
    print(f"  Recall: {metrics.box.mr:.4f}")
    
    # Export model info
    model_info = {
        'architecture': 'yolov8n',
        'task': 'car_parts_detection',
        'num_classes': 16,
        'img_size': img_size,
        'epochs_trained': epochs,
        'map50': float(metrics.box.map50),
        'map50_95': float(metrics.box.map),
        'precision': float(metrics.box.mp),
        'recall': float(metrics.box.mr),
        'best_weights': 'models/car_damage_yolov8/weights/best.pt',
        'last_weights': 'models/car_damage_yolov8/weights/last.pt'
    }
    
    with open('models/yolov8_info.json', 'w') as f:
        json.dump(model_info, f, indent=2)
    
    print(f"\n✓ Model info saved to models/yolov8_info.json")
    
    return model, results


if __name__ == '__main__':
    try:
        model, results = train_yolo()
        print("\n" + "=" * 60)
        print("🎉 SUCCESS! YOLOv8 training completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Test the model: python src/yolo_predict.py")
        print("2. Integrate with Flask API")
        print("3. Update frontend to show detected parts")
    except Exception as e:
        print(f"\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
