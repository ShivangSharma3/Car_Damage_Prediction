"""
CNN Model Architecture
Defines the neural network model for car damage detection
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2, ResNet50
from typing import Tuple, Optional
import json


class CarDamageModel:
    """CNN model for car damage detection."""
    
    def __init__(self, img_size: Tuple[int, int] = (224, 224), 
                 num_classes: int = 2,
                 use_pretrained: bool = True):
        """
        Initialize the model.
        
        Args:
            img_size: Input image size (height, width)
            num_classes: Number of output classes
            use_pretrained: Whether to use pretrained weights (transfer learning)
        """
        self.img_height, self.img_width = img_size
        self.num_classes = num_classes
        self.use_pretrained = use_pretrained
        self.model = None
        
    def build_model(self, architecture: str = "mobilenet") -> keras.Model:
        """
        Build the CNN model.
        
        Args:
            architecture: Model architecture ('mobilenet', 'resnet', or 'custom')
            
        Returns:
            Compiled Keras model
        """
        if architecture == "mobilenet":
            self.model = self._build_mobilenet()
        elif architecture == "resnet":
            self.model = self._build_resnet()
        else:
            self.model = self._build_custom_cnn()
        
        return self.model
    
    def _build_mobilenet(self) -> keras.Model:
        """
        Build model using MobileNetV2 (transfer learning).
        
        Returns:
            Keras model
        """
        # Load pre-trained MobileNetV2
        base_model = MobileNetV2(
            input_shape=(self.img_height, self.img_width, 3),
            include_top=False,
            weights='imagenet' if self.use_pretrained else None
        )
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Add custom classification head
        inputs = keras.Input(shape=(self.img_height, self.img_width, 3))
        x = base_model(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dropout(0.3)(x)
        x = layers.Dense(512, activation='relu')(x)
        x = layers.Dropout(0.3)(x)
        x = layers.Dense(256, activation='relu')(x)
        outputs = layers.Dense(self.num_classes, activation='softmax')(x)
        
        model = keras.Model(inputs, outputs)
        
        return model
    
    def _build_resnet(self) -> keras.Model:
        """
        Build model using ResNet50 (transfer learning).
        
        Returns:
            Keras model
        """
        # Load pre-trained ResNet50
        base_model = ResNet50(
            input_shape=(self.img_height, self.img_width, 3),
            include_top=False,
            weights='imagenet' if self.use_pretrained else None
        )
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Add custom classification head
        inputs = keras.Input(shape=(self.img_height, self.img_width, 3))
        x = base_model(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dropout(0.3)(x)
        x = layers.Dense(512, activation='relu')(x)
        x = layers.Dropout(0.3)(x)
        outputs = layers.Dense(self.num_classes, activation='softmax')(x)
        
        model = keras.Model(inputs, outputs)
        
        return model
    
    def _build_custom_cnn(self) -> keras.Model:
        """
        Build custom CNN model from scratch.
        
        Returns:
            Keras model
        """
        model = models.Sequential([
            # Input layer
            layers.Input(shape=(self.img_height, self.img_width, 3)),
            
            # Conv Block 1
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Conv Block 2
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Conv Block 3
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Conv Block 4
            layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Dense layers
            layers.Flatten(),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            # Output layer
            layers.Dense(self.num_classes, activation='softmax')
        ])
        
        return model
    
    def compile_model(self, learning_rate: float = 0.001) -> None:
        """
        Compile the model with optimizer and loss function.
        
        Args:
            learning_rate: Learning rate for optimizer
        """
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        print("✓ Model compiled successfully")
    
    def get_model_summary(self) -> None:
        """Print model architecture summary."""
        if self.model is None:
            raise ValueError("Model not built. Call build_model() first.")
        
        self.model.summary()
    
    def save_model(self, filepath: str) -> None:
        """
        Save the trained model.
        
        Args:
            filepath: Path to save the model
        """
        if self.model is None:
            raise ValueError("Model not built.")
        
        self.model.save(filepath)
        print(f"✓ Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """
        Load a trained model.
        
        Args:
            filepath: Path to the saved model
        """
        self.model = keras.models.load_model(filepath)
        print(f"✓ Model loaded from {filepath}")


def create_callbacks(model_dir: str = "models") -> list:
    """
    Create training callbacks.
    
    Args:
        model_dir: Directory to save model checkpoints
        
    Returns:
        List of callbacks
    """
    callbacks = [
        # Save best model
        keras.callbacks.ModelCheckpoint(
            filepath=f"{model_dir}/best_model.h5",
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        ),
        
        # Early stopping
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        
        # Reduce learning rate on plateau
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7,
            verbose=1
        ),
        
        # TensorBoard logging
        keras.callbacks.TensorBoard(
            log_dir=f"{model_dir}/logs",
            histogram_freq=1
        )
    ]
    
    return callbacks


if __name__ == "__main__":
    # Example usage
    print("Building model...")
    
    car_model = CarDamageModel(img_size=(224, 224), num_classes=2)
    model = car_model.build_model(architecture="mobilenet")
    car_model.compile_model(learning_rate=0.001)
    
    print("\nModel Summary:")
    car_model.get_model_summary()
