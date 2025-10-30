"""
Model Evaluation Module
Evaluates the trained model and generates performance metrics
"""

import numpy as np
import json
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    accuracy_score,
    precision_recall_fscore_support
)
from tensorflow import keras


def load_test_data(data_dir: str = "data/processed"):
    """
    Load test data.
    
    Args:
        data_dir: Directory containing preprocessed data
        
    Returns:
        Tuple of (X_test, y_test, class_names)
    """
    data_path = Path(data_dir)
    
    X_test = np.load(data_path / "X_test.npy")
    y_test = np.load(data_path / "y_test.npy")
    
    with open(data_path / "class_names.json", "r") as f:
        class_names = json.load(f)
    
    return X_test, y_test, class_names


def plot_confusion_matrix(y_true, y_pred, class_names, output_dir: str = "models"):
    """
    Plot confusion matrix.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        class_names: List of class names
        output_dir: Directory to save plot
    """
    cm = confusion_matrix(y_true, y_pred)
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm, 
        annot=True, 
        fmt='d', 
        cmap='Blues',
        xticklabels=class_names,
        yticklabels=class_names
    )
    plt.title('Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    plt.tight_layout()
    
    output_path = Path(output_dir)
    plt.savefig(output_path / 'confusion_matrix.png', dpi=300, bbox_inches='tight')
    print(f"✓ Confusion matrix saved to {output_path / 'confusion_matrix.png'}")
    plt.close()


def evaluate_model(model_path: str = "models/trained_model.h5"):
    """
    Evaluate the trained model.
    
    Args:
        model_path: Path to the trained model
    """
    print("=" * 60)
    print("Model Evaluation")
    print("=" * 60)
    
    # Load model
    print(f"\nLoading model from {model_path}...")
    model = keras.models.load_model(model_path)
    print("✓ Model loaded successfully")
    
    # Load test data
    print("\nLoading test data...")
    X_test, y_test, class_names = load_test_data()
    print(f"✓ Test data loaded: {len(X_test)} samples")
    
    # Make predictions
    print("\nMaking predictions...")
    y_pred_proba = model.predict(X_test, verbose=0)
    y_pred = np.argmax(y_pred_proba, axis=1)
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_test, y_pred, average='weighted'
    )
    
    # Print results
    print("\n" + "=" * 60)
    print("Evaluation Results")
    print("=" * 60)
    print(f"\nOverall Metrics:")
    print(f"  Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"  Precision: {precision:.4f}")
    print(f"  Recall:    {recall:.4f}")
    print(f"  F1-Score:  {f1:.4f}")
    
    # Per-class metrics
    print(f"\nPer-Class Metrics:")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=class_names))
    
    # Plot confusion matrix
    print("\nGenerating confusion matrix...")
    plot_confusion_matrix(y_test, y_pred, class_names)
    
    # Save evaluation results
    results = {
        'accuracy': float(accuracy),
        'precision': float(precision),
        'recall': float(recall),
        'f1_score': float(f1),
        'num_test_samples': int(len(X_test)),
        'class_names': class_names,
        'classification_report': classification_report(
            y_test, y_pred, target_names=class_names, output_dict=True
        )
    }
    
    output_path = Path("models") / "evaluation_results.json"
    with open(output_path, "w") as f:
        json.dump(results, f, indent=4)
    
    print(f"\n✓ Evaluation results saved to {output_path}")
    
    # Sample predictions
    print("\nSample Predictions (first 10):")
    print("-" * 60)
    for i in range(min(10, len(y_test))):
        true_label = class_names[y_test[i]]
        pred_label = class_names[y_pred[i]]
        confidence = y_pred_proba[i][y_pred[i]] * 100
        status = "✓" if y_test[i] == y_pred[i] else "✗"
        print(f"{status} Sample {i+1}: True={true_label}, Predicted={pred_label}, Confidence={confidence:.2f}%")
    
    print("\n✓ Evaluation complete!")


def main():
    """Main function."""
    evaluate_model()


if __name__ == "__main__":
    main()
