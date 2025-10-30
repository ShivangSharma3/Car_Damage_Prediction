# Quick Start Guide - Car Damage Detection Project

## 🚀 Getting Started in 5 Steps

### Step 1: Install Dependencies
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# venv\Scripts\activate  # On Windows

# Install required packages
pip install -r requirements.txt
```

### Step 2: Setup Kaggle API
```bash
# 1. Go to https://www.kaggle.com/account
# 2. Create New API Token
# 3. Download kaggle.json
# 4. Move to ~/.kaggle/
mkdir -p ~/.kaggle
mv ~/Downloads/kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

### Step 3: Download and Prepare Dataset
```bash
# Download dataset from Kaggle (80/20 split will be applied)
python src/data_loader.py

# Preprocess images
python src/preprocessor.py
```

### Step 4: Train the Model
```bash
# Train the CNN model (80% training, 20% testing)
python src/train.py

# This will:
# - Use 80% of data for training
# - Use 20% of data for testing
# - Save trained model to models/trained_model.h5
# - Generate training plots
```

### Step 5: Make Predictions
```bash
# Evaluate model performance
python src/evaluate.py

# Predict on a single image
python src/predict.py --image path/to/car_image.jpg

# Predict on multiple images
python src/predict.py --dir path/to/images_directory
```

## 📊 Using Jupyter Notebooks

```bash
# Launch Jupyter
jupyter notebook

# Open notebooks in order:
# 1. notebooks/01_data_exploration.ipynb
# 2. notebooks/02_model_training.ipynb
# 3. notebooks/03_cost_prediction.ipynb
```

## 🎯 Project Workflow

```
1. Download Dataset → 2. Preprocess (80/20 Split) → 3. Train Model → 4. Evaluate → 5. Predict & Estimate Costs
```

## 💰 Cost Prediction

The model predicts:
- **Damage Classification**: Damaged vs Undamaged
- **Severity**: Minor, Moderate, or Severe
- **Recommendation**: Repair or Replacement
- **Cost Estimate**: Based on severity and part type

## 📝 Configuration

### Model Settings (`config/model_config.json`)
- Architecture: MobileNet (transfer learning)
- Epochs: 50
- Batch size: 32
- Data augmentation: Enabled

### Cost Settings (`config/cost_mapping.json`)
- Car parts prices
- Repair vs replacement costs
- Severity multipliers

## 🔧 Troubleshooting

### Issue: Kaggle API not working
**Solution**: Ensure kaggle.json is in ~/.kaggle/ with permissions 600

### Issue: Out of memory during training
**Solution**: Reduce batch_size in config/model_config.json

### Issue: No GPU detected
**Solution**: The project works on CPU too, just slower

## 📚 Key Files

- `src/data_loader.py` - Downloads dataset from Kaggle
- `src/preprocessor.py` - Preprocesses images (80/20 split)
- `src/train.py` - Trains the model
- `src/predict.py` - Makes predictions and estimates costs
- `config/cost_mapping.json` - Cost configuration
- `models/trained_model.h5` - Saved model (after training)

## 🎓 Dataset Split

- **Training**: 80% of images (for model training)
- **Testing**: 20% of images (for model evaluation)
- Split is stratified to maintain class balance

## 📧 Need Help?

Check the README.md for detailed documentation or open an issue on GitHub.

---
**Happy Coding! 🚗💥**
