"""
Utility Functions
Helper functions for the car damage detection project
"""

import os
import json
import cv2
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
import matplotlib.pyplot as plt


def create_directories(directories: List[str]) -> None:
    """
    Create project directories if they don't exist.
    
    Args:
        directories: List of directory paths to create
    """
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def load_config(config_path: str) -> Dict:
    """
    Load configuration from JSON file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    with open(config_path, 'r') as f:
        config = json.load(f)
    return config


def save_config(config: Dict, config_path: str) -> None:
    """
    Save configuration to JSON file.
    
    Args:
        config: Configuration dictionary
        config_path: Path to save configuration
    """
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=4)
    print(f"✓ Configuration saved to {config_path}")


def visualize_images(images: np.ndarray, labels: np.ndarray, 
                     class_names: List[str], num_images: int = 16,
                     save_path: str = None) -> None:
    """
    Visualize a grid of images with labels.
    
    Args:
        images: Array of images
        labels: Array of labels
        class_names: List of class names
        num_images: Number of images to display
        save_path: Path to save the figure (optional)
    """
    num_images = min(num_images, len(images))
    rows = int(np.sqrt(num_images))
    cols = int(np.ceil(num_images / rows))
    
    fig, axes = plt.subplots(rows, cols, figsize=(cols*3, rows*3))
    axes = axes.flatten() if num_images > 1 else [axes]
    
    for idx in range(num_images):
        axes[idx].imshow(images[idx])
        label = class_names[labels[idx]]
        axes[idx].set_title(f"{label}")
        axes[idx].axis('off')
    
    # Hide extra subplots
    for idx in range(num_images, len(axes)):
        axes[idx].axis('off')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Figure saved to {save_path}")
    else:
        plt.show()
    
    plt.close()


def count_images_by_class(data_dir: str) -> Dict[str, int]:
    """
    Count number of images in each class.
    
    Args:
        data_dir: Directory containing class folders
        
    Returns:
        Dictionary mapping class names to image counts
    """
    data_path = Path(data_dir)
    class_counts = {}
    
    for class_dir in data_path.iterdir():
        if class_dir.is_dir():
            image_files = list(class_dir.glob("*.jpg")) + list(class_dir.glob("*.png"))
            class_counts[class_dir.name] = len(image_files)
    
    return class_counts


def plot_class_distribution(class_counts: Dict[str, int], 
                            save_path: str = None) -> None:
    """
    Plot distribution of images across classes.
    
    Args:
        class_counts: Dictionary mapping class names to counts
        save_path: Path to save the figure (optional)
    """
    classes = list(class_counts.keys())
    counts = list(class_counts.values())
    
    plt.figure(figsize=(10, 6))
    plt.bar(classes, counts, color='skyblue', edgecolor='black')
    plt.xlabel('Class')
    plt.ylabel('Number of Images')
    plt.title('Class Distribution')
    plt.xticks(rotation=45, ha='right')
    
    # Add count labels on bars
    for i, count in enumerate(counts):
        plt.text(i, count, str(count), ha='center', va='bottom')
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Figure saved to {save_path}")
    else:
        plt.show()
    
    plt.close()


def get_image_info(image_path: str) -> Dict:
    """
    Get information about an image file.
    
    Args:
        image_path: Path to the image
        
    Returns:
        Dictionary with image information
    """
    img = cv2.imread(image_path)
    
    if img is None:
        return {"error": "Could not read image"}
    
    height, width, channels = img.shape
    file_size = os.path.getsize(image_path)
    
    return {
        "path": image_path,
        "width": width,
        "height": height,
        "channels": channels,
        "size_bytes": file_size,
        "size_mb": round(file_size / (1024 * 1024), 2)
    }


def check_gpu_availability() -> Dict:
    """
    Check if GPU is available for training.
    
    Returns:
        Dictionary with GPU information
    """
    try:
        import tensorflow as tf
        
        gpus = tf.config.list_physical_devices('GPU')
        
        return {
            "gpu_available": len(gpus) > 0,
            "num_gpus": len(gpus),
            "gpu_names": [gpu.name for gpu in gpus] if gpus else []
        }
    except ImportError:
        return {
            "gpu_available": False,
            "error": "TensorFlow not installed"
        }


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: File size in bytes
        
    Returns:
        Formatted string
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def print_project_info():
    """Print project information and status."""
    print("=" * 60)
    print("Car Damage Detection Project - Status")
    print("=" * 60)
    
    # Check directories
    directories = {
        "Data (Raw)": "data/raw",
        "Data (Processed)": "data/processed",
        "Models": "models",
        "Notebooks": "notebooks",
        "Config": "config",
        "Tests": "tests"
    }
    
    print("\nDirectory Status:")
    for name, path in directories.items():
        exists = "✓" if Path(path).exists() else "✗"
        print(f"  {exists} {name}: {path}")
    
    # Check important files
    files = {
        "Trained Model": "models/trained_model.h5",
        "Training Config": "models/training_config.json",
        "Cost Mapping": "config/cost_mapping.json",
        "Model Config": "config/model_config.json"
    }
    
    print("\nFile Status:")
    for name, path in files.items():
        exists = "✓" if Path(path).exists() else "✗"
        print(f"  {exists} {name}: {path}")
    
    # Check GPU
    gpu_info = check_gpu_availability()
    print("\nGPU Status:")
    if gpu_info["gpu_available"]:
        print(f"  ✓ GPU available: {gpu_info['num_gpus']} device(s)")
    else:
        print(f"  ✗ GPU not available (CPU will be used)")


if __name__ == "__main__":
    print_project_info()
