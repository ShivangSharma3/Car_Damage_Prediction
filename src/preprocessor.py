"""
Image Preprocessing Module
Handles image preprocessing, augmentation, and data preparation
"""

import os
import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, List
import json
from sklearn.model_selection import train_test_split
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from PIL import Image


class ImagePreprocessor:
    """Class for preprocessing car damage images."""
    
    def __init__(self, img_size: Tuple[int, int] = (224, 224)):
        """
        Initialize the preprocessor.
        
        Args:
            img_size: Target size for images (height, width)
        """
        self.img_size = img_size
        self.img_height, self.img_width = img_size
        
    def load_and_preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Load and preprocess a single image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Preprocessed image as numpy array
        """
        try:
            # Read image
            img = cv2.imread(str(image_path))
            
            if img is None:
                print(f"Warning: Could not read image {image_path}")
                return None
            
            # Convert BGR to RGB
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Resize
            img = cv2.resize(img, (self.img_width, self.img_height))
            
            # Normalize pixel values to [0, 1]
            img = img.astype(np.float32) / 255.0
            
            return img
            
        except Exception as e:
            print(f"Error processing {image_path}: {e}")
            return None
    
    def load_dataset(self, data_dir: str) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Load all images from the dataset directory.
        
        Args:
            data_dir: Root directory containing image folders
            
        Returns:
            Tuple of (images, labels, class_names)
        """
        data_path = Path(data_dir)
        images = []
        labels = []
        class_names = []
        
        # Get all subdirectories (classes)
        class_dirs = [d for d in data_path.iterdir() if d.is_dir()]
        class_names = [d.name for d in class_dirs]
        
        print(f"Found {len(class_names)} classes: {class_names}")
        
        for class_idx, class_dir in enumerate(class_dirs):
            class_name = class_dir.name
            # Support multiple image formats (case-insensitive)
            image_files = (list(class_dir.glob("*.jpg")) + list(class_dir.glob("*.JPG")) + 
                          list(class_dir.glob("*.jpeg")) + list(class_dir.glob("*.JPEG")) +
                          list(class_dir.glob("*.png")) + list(class_dir.glob("*.PNG")))
            
            print(f"Loading {len(image_files)} images from {class_name}...")
            
            for img_path in image_files:
                img = self.load_and_preprocess_image(str(img_path))
                if img is not None:
                    images.append(img)
                    labels.append(class_idx)
        
        images = np.array(images)
        labels = np.array(labels)
        
        print(f"\nLoaded {len(images)} images total")
        print(f"Image shape: {images.shape}")
        
        return images, labels, class_names
    
    def split_dataset(self, X: np.ndarray, y: np.ndarray, 
                     test_size: float = 0.2, 
                     random_state: int = 42) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Split dataset into training and testing sets.
        
        Args:
            X: Image data
            y: Labels
            test_size: Proportion of data for testing (default: 0.2 = 20%)
            random_state: Random seed for reproducibility
            
        Returns:
            Tuple of (X_train, X_test, y_train, y_test)
        """
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"\nDataset split (train/test: {int((1-test_size)*100)}/{int(test_size*100)}):")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Testing samples: {len(X_test)}")
        
        return X_train, X_test, y_train, y_test
    
    def create_data_augmentation(self, config: dict = None) -> ImageDataGenerator:
        """
        Create data augmentation generator.
        
        Args:
            config: Optional configuration dictionary for augmentation parameters
            
        Returns:
            ImageDataGenerator instance
        """
        if config is None:
            config = {
                'rotation_range': 20,
                'width_shift_range': 0.2,
                'height_shift_range': 0.2,
                'horizontal_flip': True,
                'zoom_range': 0.2,
                'shear_range': 0.2,
                'fill_mode': 'nearest'
            }
        
        datagen = ImageDataGenerator(**config)
        
        return datagen
    
    def save_preprocessed_data(self, X_train: np.ndarray, X_test: np.ndarray,
                               y_train: np.ndarray, y_test: np.ndarray,
                               class_names: List[str],
                               output_dir: str = "data/processed") -> None:
        """
        Save preprocessed data to disk.
        
        Args:
            X_train: Training images
            X_test: Testing images
            y_train: Training labels
            y_test: Testing labels
            class_names: List of class names
            output_dir: Directory to save processed data
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save arrays
        np.save(output_path / "X_train.npy", X_train)
        np.save(output_path / "X_test.npy", X_test)
        np.save(output_path / "y_train.npy", y_train)
        np.save(output_path / "y_test.npy", y_test)
        
        # Save class names
        with open(output_path / "class_names.json", "w") as f:
            json.dump(class_names, f)
        
        print(f"\n✓ Preprocessed data saved to {output_dir}")


def main():
    """Main function to preprocess the dataset."""
    print("=" * 60)
    print("Image Preprocessing")
    print("=" * 60)
    
    # Initialize preprocessor
    preprocessor = ImagePreprocessor(img_size=(224, 224))
    
    # Load dataset from the correct path structure
    # The dataset has: data/raw/data1a/training/00-damage and 01-whole
    data_dir = "data/raw/data1a/training"
    print(f"\nLoading dataset from {data_dir}...")
    
    X, y, class_names = preprocessor.load_dataset(data_dir)
    
    if len(X) == 0:
        print("No images found! Please run data_loader.py first.")
        return
    
    # Split dataset (80% train, 20% test)
    X_train, X_test, y_train, y_test = preprocessor.split_dataset(X, y, test_size=0.2)
    
    # Save preprocessed data
    preprocessor.save_preprocessed_data(
        X_train, X_test, y_train, y_test, class_names
    )
    
    print("\n✓ Preprocessing complete!")
    print("\nNext steps:")
    print("  1. Run src/train.py to train the model")


if __name__ == "__main__":
    main()
