# 🚀 How to Run the Car Damage Detection Project

## ✅ Prerequisites Check
Make sure you have completed the setup:
- ✅ Python installed
- ✅ Virtual environment created (`.venv/`)
- ✅ Dependencies installed
- ✅ Kaggle credentials configured
- ✅ Dataset downloaded
- ✅ Model trained

---

## 🎯 Quick Run Commands

### **1. Predict on a Single Image**

```bash
# For damaged car
.venv/bin/python src/predict.py --image data/raw/data1a/training/00-damage/0001.JPEG

# For whole/undamaged car
.venv/bin/python src/predict.py --image data/raw/data1a/training/01-whole/0001.jpg
```

**Output Example:**
```
============================================================
Prediction Results
============================================================

Predicted Class: 00-damage
Confidence: 97.49%

Cost Estimation:
  Damage Status: Damaged
  Severity: Severe
  Recommendation: Replacement recommended
  Repair Cost: ₹3,365
  Replacement Cost: ₹9,515
  Estimated Cost: ₹9,515
```

---

### **2. Predict on Multiple Images (Batch)**

```bash
# Predict on all images in a folder
.venv/bin/python src/predict.py --dir data/raw/data1a/training/00-damage
```

This will:
- Process all images in the folder
- Show predictions for each image
- Save results to `predictions_results.json`

---

### **3. Evaluate Model Performance**

```bash
.venv/bin/python src/evaluate.py
```

This will:
- Test the model on test set (20% of data)
- Show accuracy, precision, recall, F1-score
- Generate confusion matrix
- Save results to `models/evaluation_results.json`

---

### **4. Run Jupyter Notebooks (Interactive)**

```bash
# Start Jupyter
jupyter notebook

# Or use the full path
.venv/bin/jupyter notebook
```

Then open these notebooks:
1. **01_data_exploration.ipynb** - Explore the dataset
2. **02_model_training.ipynb** - Train the model (if needed)
3. **03_cost_prediction.ipynb** - Test predictions interactively

---

## 📸 How to Test Your Own Car Images

### **Option 1: Command Line**

```bash
# Test your image
.venv/bin/python src/predict.py --image /path/to/your/car_image.jpg
```

### **Option 2: Python Script**

Create a file `test_my_car.py`:

```python
from src.predict import CarDamagePredictor

# Initialize predictor
predictor = CarDamagePredictor()

# Predict on your image
image_path = "path/to/your/car_image.jpg"
pred_class, confidence, cost = predictor.predict(image_path)

# Display results
print(f"Prediction: {pred_class}")
print(f"Confidence: {confidence*100:.2f}%")

if cost['is_damaged']:
    print(f"Severity: {cost['severity']}")
    print(f"Recommendation: {cost['recommendation']}")
    print(f"Repair Cost: ₹{cost['repair_cost']:,}")
    print(f"Replacement Cost: ₹{cost['replacement_cost']:,}")
    print(f"Estimated Cost: ₹{cost['estimated_cost']:,}")
else:
    print("No damage detected!")
```

Run it:
```bash
.venv/bin/python test_my_car.py
```

---

## 🔄 Complete Workflow (If Starting Fresh)

### **Step 1: Setup Environment**
```bash
# Activate virtual environment
source .venv/bin/activate

# Or use full path
# (Already done if you're using .venv/bin/python)
```

### **Step 2: Download Dataset** (Only if not done)
```bash
.venv/bin/python src/data_loader.py
```

### **Step 3: Preprocess Data** (Only if not done)
```bash
.venv/bin/python src/preprocessor.py
```

### **Step 4: Train Model** (Only if not done)
```bash
.venv/bin/python src/train.py
```

### **Step 5: Make Predictions** ✅ (You are here!)
```bash
.venv/bin/python src/predict.py --image path/to/image.jpg
```

---

## 📊 Understanding the Output

### **Prediction Output:**
- **Predicted Class**: `00-damage` (damaged) or `01-whole` (not damaged)
- **Confidence**: How sure the model is (0-100%)
- **Damage Status**: Damaged or Not Damaged
- **Severity**: Minor / Moderate / Severe
- **Recommendation**: Repair or Replacement

### **Cost Estimation:**
- **Repair Cost**: Cost to repair the damage (₹)
- **Replacement Cost**: Cost to replace the part (₹)
- **Estimated Cost**: Final recommended cost (₹)

---

## 🎮 Quick Test Examples

### **Test 1: Check Model is Working**
```bash
.venv/bin/python src/predict.py --image data/raw/data1a/training/00-damage/0001.JPEG
```
Expected: Should detect damage with high confidence

### **Test 2: Check False Positives**
```bash
.venv/bin/python src/predict.py --image data/raw/data1a/training/01-whole/0001.jpg
```
Expected: Should detect as whole/undamaged

### **Test 3: Batch Processing**
```bash
.venv/bin/python src/predict.py --dir data/raw/data1a/training/00-damage
```
Expected: Should process multiple images and save results

---

## 🛠️ Troubleshooting

### **Error: "No module named 'X'"**
```bash
# Reinstall dependencies
.venv/bin/pip install -r requirements.txt
```

### **Error: "Model not found"**
```bash
# Check if model exists
ls -la models/trained_model.h5

# If not, train the model
.venv/bin/python src/train.py
```

### **Error: "Could not read image"**
```bash
# Check image path and format
# Supported: .jpg, .jpeg, .png, .JPEG, .JPG, .PNG
```

### **Using system Python instead of venv**
Always use `.venv/bin/python` prefix or activate venv:
```bash
source .venv/bin/activate
python src/predict.py --image path/to/image.jpg
```

---

## 📱 Project Status

✅ **Model Accuracy**: 91.30%  
✅ **Training Images**: 1,472 (80%)  
✅ **Test Images**: 368 (20%)  
✅ **Cost Database**: 16 car parts  
✅ **Currency**: Indian Rupees (₹)  
✅ **Car Type**: Budget cars (Maruti Swift level)  

---

## 🎓 Common Use Cases

### **1. Insurance Claim Estimation**
```bash
.venv/bin/python src/predict.py --image claim_photo.jpg
```

### **2. Pre-Purchase Car Inspection**
```bash
.venv/bin/python src/predict.py --dir car_photos/
```

### **3. Body Shop Quick Quote**
```bash
.venv/bin/python src/predict.py --image customer_car.jpg
```

### **4. Fleet Management**
```bash
# Check multiple vehicles
.venv/bin/python src/predict.py --dir fleet_inspection/
```

---

## 📞 Need Help?

- 📖 Full Documentation: `README.md`
- ⚡ Quick Start: `QUICKSTART.md`
- 📊 Project Status: `PROJECT_STATUS.md`
- 💻 Interactive: Jupyter notebooks in `notebooks/`

---

## 🎉 You're Ready to Go!

**Most Common Command:**
```bash
.venv/bin/python src/predict.py --image your_car_image.jpg
```

That's it! Your car damage detection system is ready to use! 🚗💥
