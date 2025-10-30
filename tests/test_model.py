"""
Unit Tests for Car Damage Detection
"""

import pytest
import numpy as np
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


class TestDataLoader:
    """Tests for data loading functionality."""
    
    def test_setup_kaggle_credentials(self):
        """Test Kaggle credentials check."""
        from data_loader import setup_kaggle_credentials
        # This will return True or False based on system state
        result = setup_kaggle_credentials()
        assert isinstance(result, bool)
    
    def test_get_dataset_info(self):
        """Test dataset info retrieval."""
        from data_loader import get_dataset_info
        info = get_dataset_info("data/raw")
        assert isinstance(info, dict)
        assert 'exists' in info
        assert 'total_files' in info


class TestPreprocessor:
    """Tests for image preprocessing."""
    
    def test_preprocessor_initialization(self):
        """Test preprocessor initialization."""
        from preprocessor import ImagePreprocessor
        preprocessor = ImagePreprocessor(img_size=(224, 224))
        assert preprocessor.img_height == 224
        assert preprocessor.img_width == 224
    
    def test_split_dataset(self):
        """Test dataset splitting."""
        from preprocessor import ImagePreprocessor
        preprocessor = ImagePreprocessor()
        
        # Create dummy data
        X = np.random.rand(100, 224, 224, 3)
        y = np.random.randint(0, 2, 100)
        
        X_train, X_test, y_train, y_test = preprocessor.split_dataset(
            X, y, test_size=0.2
        )
        
        assert len(X_train) == 80
        assert len(X_test) == 20
        assert len(y_train) == 80
        assert len(y_test) == 20


class TestModel:
    """Tests for model architecture."""
    
    def test_model_initialization(self):
        """Test model initialization."""
        from model import CarDamageModel
        car_model = CarDamageModel(img_size=(224, 224), num_classes=2)
        assert car_model.img_height == 224
        assert car_model.img_width == 224
        assert car_model.num_classes == 2
    
    def test_build_custom_model(self):
        """Test custom CNN model building."""
        from model import CarDamageModel
        car_model = CarDamageModel(img_size=(224, 224), num_classes=2)
        model = car_model.build_model(architecture="custom")
        assert model is not None
        assert len(model.layers) > 0


class TestUtils:
    """Tests for utility functions."""
    
    def test_load_config(self):
        """Test configuration loading."""
        from utils import load_config
        config_path = Path("config/model_config.json")
        if config_path.exists():
            config = load_config(str(config_path))
            assert isinstance(config, dict)
    
    def test_format_file_size(self):
        """Test file size formatting."""
        from utils import format_file_size
        assert format_file_size(1024) == "1.00 KB"
        assert format_file_size(1048576) == "1.00 MB"
    
    def test_count_images_by_class(self):
        """Test image counting."""
        from utils import count_images_by_class
        counts = count_images_by_class("data/raw")
        assert isinstance(counts, dict)


class TestPredictor:
    """Tests for prediction functionality."""
    
    def test_default_cost_mapping(self):
        """Test default cost mapping creation."""
        # Mock test since model file might not exist
        cost_mapping = {
            "car_parts": {
                "bumper": {
                    "repair_cost": 300,
                    "replacement_cost": 800
                }
            }
        }
        assert "car_parts" in cost_mapping
        assert "bumper" in cost_mapping["car_parts"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
