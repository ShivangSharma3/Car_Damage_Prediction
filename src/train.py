"""
Model Training Script
Trains the car damage detection model
"""

import os
import numpy as np
import json
from pathlib import Path
import matplotlib.pyplot as plt
from datetime import datetime
import tensorflow as tf

from model import CarDamageModel, create_callbacks
from preprocessor import ImagePreprocessor


def load_preprocessed_data(data_dir: str = "data/processed"):
    """
    Load preprocessed data from disk.
    
    Args:
        data_dir: Directory containing preprocessed data
        
    Returns:
        Tuple of (X_train, X_test, y_train, y_test, class_names)
    """
    data_path = Path(data_dir)
    
    print(f"Loading preprocessed data from {data_dir}...")
    
    X_train = np.load(data_path / "X_train.npy")
    X_test = np.load(data_path / "X_test.npy")
    y_train = np.load(data_path / "y_train.npy")
    y_test = np.load(data_path / "y_test.npy")
    
    with open(data_path / "class_names.json", "r") as f:
        class_names = json.load(f)
    
    print(f"✓ Data loaded successfully")
    print(f"  Training samples: {len(X_train)}")
    print(f"  Testing samples: {len(X_test)}")
    print(f"  Classes: {class_names}")
    
    return X_train, X_test, y_train, y_test, class_names


def plot_training_history(history, output_dir: str = "models"):
    """
    Plot training history (accuracy and loss).
    
    Args:
        history: Training history object
        output_dir: Directory to save plots
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Plot accuracy
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(history.history['accuracy'], label='Training Accuracy')
    plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
    plt.title('Model Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend()
    plt.grid(True)
    
    # Plot loss
    plt.subplot(1, 2, 2)
    plt.plot(history.history['loss'], label='Training Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.title('Model Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig(output_path / 'training_history.png', dpi=300, bbox_inches='tight')
    print(f"✓ Training history plot saved to {output_path / 'training_history.png'}")
    
    # Save history as JSON
    history_dict = {
        'accuracy': [float(x) for x in history.history['accuracy']],
        'val_accuracy': [float(x) for x in history.history['val_accuracy']],
        'loss': [float(x) for x in history.history['loss']],
        'val_loss': [float(x) for x in history.history['val_loss']]
    }
    
    with open(output_path / 'training_history.json', 'w') as f:
        json.dump(history_dict, f, indent=4)
    
    print(f"✓ Training history saved to {output_path / 'training_history.json'}")


def train_model(architecture: str = "mobilenet",
                epochs: int = 50,
                batch_size: int = 32,
                learning_rate: float = 0.001,
                use_augmentation: bool = True,
                fine_tune: bool = False,
                unfreeze_layers: int = 40,
                img_size: tuple = (224, 224)):
    """
    Train the car damage detection model.
    
    Args:
        architecture: Model architecture ('mobilenet', 'resnet', or 'custom')
        epochs: Number of training epochs
        batch_size: Batch size for training
        learning_rate: Learning rate for optimizer
        use_augmentation: Whether to use data augmentation
        fine_tune: Whether to unfreeze layers for fine-tuning
        unfreeze_layers: Number of layers to unfreeze from the end
        img_size: Input image size (height, width)
    """
    print("=" * 60)
    print("Car Damage Detection Model Training")
    print("=" * 60)
    
    # Load data
    X_train, X_test, y_train, y_test, class_names = load_preprocessed_data()
    
    num_classes = len(class_names)
    
    # Create model
    print(f"\nBuilding {architecture} model...")
    print(f"Fine-tuning enabled: {fine_tune}")
    if fine_tune:
        print(f"Unfreezing last {unfreeze_layers} layers")
    
    car_model = CarDamageModel(
        img_size=img_size,
        num_classes=num_classes,
        use_pretrained=True,
        fine_tune=fine_tune,
        unfreeze_layers=unfreeze_layers
    )
    
    model = car_model.build_model(architecture=architecture)
    car_model.compile_model(learning_rate=learning_rate)
    
    # Print model summary
    print("\nModel Architecture:")
    car_model.get_model_summary()
    
    # Print trainable parameters
    trainable_count = sum([tf.size(w).numpy() for w in model.trainable_weights])
    non_trainable_count = sum([tf.size(w).numpy() for w in model.non_trainable_weights])
    print(f"\nTrainable parameters: {trainable_count:,}")
    print(f"Non-trainable parameters: {non_trainable_count:,}")
    
    # Create callbacks
    callbacks = create_callbacks(model_dir="models")
    
    # Train model
    print(f"\nTraining model for {epochs} epochs...")
    print(f"Batch size: {batch_size}")
    print(f"Learning rate: {learning_rate}")
    print(f"Data augmentation: {use_augmentation}")
    
    if use_augmentation:
        # Use data augmentation with config
        preprocessor = ImagePreprocessor()
        
        # Load augmentation config from model config
        config_path = Path("config/model_config.json")
        if config_path.exists():
            with open(config_path, 'r') as f:
                model_config = json.load(f)
                aug_config = model_config.get('data_augmentation', {})
        else:
            aug_config = {}
        
        datagen = preprocessor.create_data_augmentation(config=aug_config)
        datagen.fit(X_train)
        
        history = model.fit(
            datagen.flow(X_train, y_train, batch_size=batch_size),
            epochs=epochs,
            validation_data=(X_test, y_test),
            callbacks=callbacks,
            verbose=1
        )
    else:
        # Train without augmentation
        history = model.fit(
            X_train, y_train,
            batch_size=batch_size,
            epochs=epochs,
            validation_data=(X_test, y_test),
            callbacks=callbacks,
            verbose=1
        )
    
    # Save final model
    model_path = "models/trained_model.h5"
    car_model.save_model(model_path)
    
    # Plot and save training history
    plot_training_history(history)
    
    # Evaluate final model
    print("\nEvaluating model on test set...")
    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
    
    print(f"\nFinal Test Results:")
    print(f"  Test Loss: {test_loss:.4f}")
    print(f"  Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    
    # Save training configuration
    config = {
        'architecture': architecture,
        'epochs': epochs,
        'batch_size': batch_size,
        'learning_rate': learning_rate,
        'use_augmentation': use_augmentation,
        'test_accuracy': float(test_accuracy),
        'test_loss': float(test_loss),
        'num_classes': num_classes,
        'class_names': class_names,
        'training_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    with open("models/training_config.json", "w") as f:
        json.dump(config, f, indent=4)
    
    print("\n✓ Training complete!")
    print(f"\nModel saved to: {model_path}")
    print("\nNext steps:")
    print("  1. Run src/evaluate.py for detailed evaluation")
    print("  2. Run src/predict.py to make predictions on new images")


def main():
    """Main function."""
    # Load configuration if exists
    config_path = Path("config/model_config.json")
    
    if config_path.exists():
        with open(config_path, "r") as f:
            config = json.load(f)
        print("Using configuration from config/model_config.json")
    else:
        config = {
            "architecture": "mobilenet",
            "epochs": 50,
            "batch_size": 32,
            "learning_rate": 0.001,
            "use_augmentation": True,
            "fine_tune": False,
            "unfreeze_layers": 40
        }
        print("Using default configuration")
    
    # Train model
    train_model(
        architecture=config["architecture"],
        epochs=config["epochs"],
        batch_size=config["batch_size"],
        learning_rate=config["learning_rate"],
        use_augmentation=config["use_augmentation"],
        fine_tune=config.get("fine_tune", False),
        unfreeze_layers=config.get("unfreeze_layers", 40),
        img_size=tuple(config.get("img_size", [224, 224]))
    )


if __name__ == "__main__":
    main()
