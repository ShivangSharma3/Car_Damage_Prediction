# Car Damage Detection and Cost Prediction

## 📋 Project Overview
An AI-powered system that detects car damage from images and predicts repair/replacement costs using deep learning and computer vision techniques.

## 🎯 Features
- **Damage Detection**: Identify damaged car parts from images using CNN
- **Cost Estimation**: Predict repair or replacement costs based on damage severity
- **80/20 Split**: Training and testing data split for robust model evaluation
- **Kaggle Integration**: Automated dataset download using Kaggle API

## 📊 Dataset
This project uses the [Car Damage Detection Dataset](https://www.kaggle.com/datasets/anujms/car-damage-detection) from Kaggle.

Dataset contains:
- Images of damaged car parts
- Multiple damage categories
- Various damage severities

## 🏗️ Project Structure
```
Car_damage_project/
├── .github/
│   └── copilot-instructions.md
├── src/
│   ├── __init__.py
│   ├── data_loader.py          # Dataset download and loading
│   ├── preprocessor.py          # Image preprocessing
│   ├── model.py                 # CNN model architecture
│   ├── train.py                 # Model training script
│   ├── evaluate.py              # Model evaluation
│   ├── predict.py               # Prediction and cost estimation
│   └── utils.py                 # Utility functions
├── data/
│   ├── raw/                     # Original dataset (auto-downloaded)
│   ├── processed/               # Preprocessed images
│   └── .gitkeep
├── models/
│   ├── .gitkeep
│   └── trained_model.h5         # Saved model (generated after training)
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_model_training.ipynb
│   └── 03_cost_prediction.ipynb
├── config/
│   ├── model_config.json        # Model hyperparameters
│   └── cost_mapping.json        # Car parts and cost data
├── tests/
│   ├── __init__.py
│   └── test_model.py
├── .gitignore
├── requirements.txt
├── setup.py
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- Kaggle API credentials (kaggle.json)
- GPU recommended for training (optional)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd Car_damage_project
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Setup Kaggle API**
   - Create a Kaggle account at [kaggle.com](https://www.kaggle.com)
   - Go to Account settings → API → Create New API Token
   - Download `kaggle.json` and place it in `~/.kaggle/` directory
   - Set permissions: `chmod 600 ~/.kaggle/kaggle.json`

### Usage

#### 1. Download Dataset
```bash
python src/data_loader.py
```

#### 2. Train the Model
```bash
python src/train.py
```

#### 3. Evaluate Model Performance
```bash
python src/evaluate.py
```

#### 4. Make Predictions
```bash
python src/predict.py --image path/to/car_image.jpg
```

### Using Jupyter Notebooks

Launch Jupyter Notebook:
```bash
jupyter notebook
```

Navigate to the `notebooks/` directory and open:
1. `01_data_exploration.ipynb` - Explore and visualize the dataset
2. `02_model_training.ipynb` - Interactive model training
3. `03_cost_prediction.ipynb` - Test predictions and cost estimation

## 🧠 Model Architecture
- **Base**: Convolutional Neural Network (CNN)
- **Framework**: TensorFlow/Keras
- **Input**: 224x224 RGB images
- **Output**: Damage classification + cost prediction
- **Training Split**: 80% training, 20% testing

## 💰 Cost Prediction Logic
The system predicts costs based on:
1. **Damage Classification**: Identifies the damaged car part
2. **Severity Assessment**: Determines if repair or replacement is needed
3. **Cost Lookup**: Estimates cost from predefined cost mapping
4. **Final Estimation**: Provides repair cost or replacement cost

Cost categories:
- **Repairable**: Minor damages with estimated repair costs
- **Replacement**: Severe damages requiring part replacement

## 📈 Model Performance
After training, the model performance metrics will be saved in:
- `models/training_history.json`
- Training/validation accuracy and loss graphs

## 🧪 Testing
Run tests:
```bash
pytest tests/
```

Run with coverage:
```bash
pytest --cov=src tests/
```

## 🛠️ Configuration

### Model Configuration (`config/model_config.json`)
Adjust hyperparameters:
- Learning rate
- Batch size
- Number of epochs
- Image dimensions
- Model architecture parameters

### Cost Mapping (`config/cost_mapping.json`)
Define costs for:
- Different car parts
- Repair vs replacement costs
- Damage severity multipliers

## 📝 Development Guidelines
- Follow PEP 8 style guide
- Add docstrings to all functions
- Use type hints
- Write unit tests for new features
- Update documentation

## 🤝 Contributing
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License
This project is licensed under the MIT License.

## 🙏 Acknowledgments
- Dataset: [Anuj MS - Car Damage Detection](https://www.kaggle.com/datasets/anujms/car-damage-detection)
- TensorFlow/Keras documentation
- OpenCV community

## 📧 Contact
For questions or suggestions, please open an issue on GitHub.

---
**Note**: This project is for educational and research purposes. Cost predictions are estimates and should be verified with professional mechanics.
