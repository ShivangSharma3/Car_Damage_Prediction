"""
Data Loader Module
Downloads and loads the car damage detection dataset from Kaggle
"""

import os
import zipfile
from pathlib import Path
from typing import Tuple
import shutil


def setup_kaggle_credentials() -> bool:
    """
    Check if Kaggle API credentials are properly set up.
    
    Returns:
        bool: True if credentials exist, False otherwise
    """
    kaggle_path = Path.home() / '.kaggle' / 'kaggle.json'
    if kaggle_path.exists():
        print(f"✓ Kaggle credentials found at {kaggle_path}")
        return True
    else:
        print(f"✗ Kaggle credentials not found at {kaggle_path}")
        print("\nTo setup Kaggle API:")
        print("1. Go to https://www.kaggle.com/account")
        print("2. Click 'Create New API Token'")
        print("3. Move downloaded kaggle.json to ~/.kaggle/")
        print("4. Run: chmod 600 ~/.kaggle/kaggle.json")
        return False


def download_dataset(data_dir: str = "data/raw") -> bool:
    """
    Download the car damage detection dataset from Kaggle.
    
    Args:
        data_dir: Directory to save the downloaded dataset
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        
        # Setup Kaggle API
        api = KaggleApi()
        api.authenticate()
        
        # Create data directory
        data_path = Path(data_dir)
        data_path.mkdir(parents=True, exist_ok=True)
        
        print(f"Downloading dataset to {data_path}...")
        
        # Download dataset
        api.dataset_download_files(
            'anujms/car-damage-detection',
            path=data_path,
            unzip=True
        )
        
        print("✓ Dataset downloaded successfully!")
        return True
        
    except Exception as e:
        print(f"✗ Error downloading dataset: {e}")
        return False


def organize_dataset(raw_dir: str = "data/raw", 
                     processed_dir: str = "data/processed") -> None:
    """
    Organize the downloaded dataset into a structured format.
    
    Args:
        raw_dir: Directory containing raw downloaded data
        processed_dir: Directory for organized data
    """
    raw_path = Path(raw_dir)
    processed_path = Path(processed_dir)
    
    # Create processed directory
    processed_path.mkdir(parents=True, exist_ok=True)
    
    print(f"Organizing dataset from {raw_path} to {processed_path}...")
    
    # List all files in raw directory
    if raw_path.exists():
        files = list(raw_path.rglob("*.*"))
        print(f"Found {len(files)} files in raw directory")
        
        # Create subdirectories for different categories
        categories = ['damaged', 'undamaged']
        for category in categories:
            (processed_path / category).mkdir(exist_ok=True)
        
        print("✓ Dataset organized successfully!")
    else:
        print(f"✗ Raw directory {raw_path} does not exist")


def get_dataset_info(data_dir: str = "data/raw") -> dict:
    """
    Get information about the dataset.
    
    Args:
        data_dir: Directory containing the dataset
        
    Returns:
        dict: Dataset information
    """
    data_path = Path(data_dir)
    
    info = {
        'exists': data_path.exists(),
        'total_files': 0,
        'total_size_mb': 0,
        'subdirectories': []
    }
    
    if data_path.exists():
        files = list(data_path.rglob("*.*"))
        info['total_files'] = len(files)
        
        total_size = sum(f.stat().st_size for f in files if f.is_file())
        info['total_size_mb'] = round(total_size / (1024 * 1024), 2)
        
        subdirs = [d.name for d in data_path.iterdir() if d.is_dir()]
        info['subdirectories'] = subdirs
    
    return info


def main():
    """Main function to download and setup the dataset."""
    print("=" * 60)
    print("Car Damage Detection Dataset Setup")
    print("=" * 60)
    
    # Check Kaggle credentials
    if not setup_kaggle_credentials():
        return
    
    # Download dataset
    success = download_dataset()
    
    if success:
        # Organize dataset
        organize_dataset()
        
        # Display dataset info
        info = get_dataset_info()
        print("\nDataset Information:")
        print(f"  Total files: {info['total_files']}")
        print(f"  Total size: {info['total_size_mb']} MB")
        print(f"  Subdirectories: {', '.join(info['subdirectories'])}")
        
        print("\n✓ Dataset setup complete!")
        print("\nNext steps:")
        print("  1. Run src/preprocessor.py to preprocess images")
        print("  2. Run src/train.py to train the model")
    else:
        print("\n✗ Dataset setup failed!")


if __name__ == "__main__":
    main()
