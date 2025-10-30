# 🎨 Car Damage Detection - React Web UI

## Overview
This is a complete full-stack web application for car damage detection with:
- **React Frontend** - Beautiful, responsive UI with drag & drop
- **Flask Backend** - REST API for AI predictions
- **AI Model** - 91.3% accurate damage detection

---

## 🚀 Quick Start

### 1️⃣ Install Dependencies

```bash
# Install Flask backend dependencies
.venv/bin/pip install flask flask-cors werkzeug

# Install React frontend dependencies
cd frontend && npm install && cd ..
```

### 2️⃣ Start the Application

**Option A: Automated (Recommended)**
```bash
# Make scripts executable (first time only)
chmod +x start.sh stop.sh

# Start both servers
./start.sh
```

**Option B: Manual**
```bash
# Terminal 1 - Backend
.venv/bin/python app.py

# Terminal 2 - Frontend
cd frontend && npm start
```

### 3️⃣ Open in Browser

The React app will automatically open at: **http://localhost:3000**

---

## 📱 Application URLs

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | React web interface |
| **Backend** | http://localhost:5001 | Flask API server |
| **API Health** | http://localhost:5001/api/health | Health check |

---

## ✨ Features

### 🖼️ Image Upload
- Drag & drop interface
- Browse files button
- Real-time preview
- Supports JPG, JPEG, PNG

### 🤖 AI Analysis
- Instant damage detection
- 91.3% accuracy
- Confidence percentage
- Severity assessment

### 💰 Cost Estimation
- Repair costs in ₹ (INR)
- Replacement costs
- Parts breakdown
- Budget car pricing (Maruti Swift level)

### 📊 Results Display
- Visual prediction badges
- Confidence bar charts
- Detailed cost breakdown
- Professional UI design

---

## 🎯 How to Use

1. **Open** http://localhost:3000
2. **Upload** a car image (drag & drop or browse)
3. **Wait** for AI analysis (~2-3 seconds)
4. **View** prediction results:
   - Damage status (Damaged/No Damage)
   - Confidence percentage
   - Severity (Minor/Moderate/Severe)
   - Cost estimation (Repair/Replacement)
5. **Upload** another image or reset

---

## 🛑 Stopping the Servers

```bash
# Automated
./stop.sh

# Manual
# Press Ctrl+C in both terminal windows
```

---

## 📸 Screenshots

### Home Page - Upload Interface
- Clean, modern design with drag & drop
- Feature highlights (Detection, Cost, Analysis)
- Animated upload icon

### Results Page
- Split view: Image preview + Details
- Prediction badge (Damaged/No Damage)
- Confidence bar chart
- Severity color coding
- Cost breakdown cards
- Estimated total cost

---

## 🔧 API Endpoints

### `POST /api/predict`
**Upload image for prediction**

```bash
curl -X POST http://localhost:5001/api/predict \
  -F "image=@path/to/car.jpg"
```

**Response:**
```json
{
  "success": true,
  "prediction": {
    "class": "00-damage",
    "class_name": "Damaged",
    "confidence": 97.49
  },
  "damage_analysis": {
    "is_damaged": true,
    "severity": "Severe",
    "recommendation": "Replacement recommended"
  },
  "cost_estimation": {
    "repair_cost": 3365,
    "replacement_cost": 9515,
    "estimated_cost": 9515,
    "currency": "INR"
  }
}
```

### `GET /api/health`
**Check API status**

### `GET /api/model-info`
**Get model details**

---

## 📁 Project Structure

```
Car_damage_project/
├── app.py                           # Flask API backend
├── frontend/
│   ├── public/
│   │   └── index.html              # HTML template
│   ├── src/
│   │   ├── App.js                  # Main app component
│   │   ├── App.css                 # Global styles
│   │   ├── index.js                # React entry point
│   │   └── components/
│   │       ├── ImageUpload.js      # Upload component
│   │       ├── ImageUpload.css     # Upload styles
│   │       ├── PredictionResult.js # Results component
│   │       ├── PredictionResult.css # Results styles
│   │       ├── ModelInfo.js        # Model info component
│   │       └── ModelInfo.css       # Model info styles
│   └── package.json                # npm dependencies
├── start.sh                         # Automated startup
├── stop.sh                          # Stop servers
└── REACT_UI_GUIDE.md               # Detailed guide
```

---

## 🛠️ Troubleshooting

### Backend won't start
```bash
# Install dependencies
.venv/bin/pip install flask flask-cors werkzeug
```

### Frontend won't start
```bash
# Install dependencies
cd frontend && npm install
```

### Port already in use
```bash
# Kill process on port 5001
lsof -ti:5001 | xargs kill

# Kill process on port 3000
lsof -ti:3000 | xargs kill
```

### Model not found
```bash
# Train the model first
.venv/bin/python src/train.py
```

### CORS errors
- Ensure Flask backend is running
- Check that `flask-cors` is installed
- Verify API URL in `frontend/src/App.js`

---

## 🎨 Customization

### Change Theme
Edit `frontend/src/App.css`:
```css
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Change Port
**Backend:** Edit `app.py` line 195
**Frontend:** Edit `frontend/package.json` proxy

### Add Features
- History tracking
- Multi-image upload
- PDF reports
- Database integration
- User authentication

---

## 📊 Performance Metrics

- **Model Accuracy:** 91.30%
- **Prediction Time:** 1-2 seconds
- **Model Load Time:** 2-3 seconds
- **Max Upload Size:** 16MB
- **Supported Formats:** JPG, JPEG, PNG

---

## 🚀 Production Deployment

### Build React App
```bash
cd frontend
npm run build
# Deploy 'build' folder to Netlify/Vercel
```

### Deploy Flask Backend
```bash
# Use Gunicorn for production
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 app:app
```

---

## 📚 Documentation

- **Full Guide:** `REACT_UI_GUIDE.md`
- **API Details:** `HOW_TO_RUN.md`
- **Project Info:** `README.md`

---

## ✅ Pre-flight Checklist

Before starting:
- [ ] Python virtual environment activated
- [ ] Flask dependencies installed
- [ ] Node.js installed (v16+)
- [ ] React dependencies installed
- [ ] Model trained (`models/trained_model.h5` exists)
- [ ] Ports 3000 and 5001 available

---

## 🎉 Success!

Your car damage detection web app is now running!

**Frontend:** http://localhost:3000  
**Backend:** http://localhost:5001

Upload a car image and see the AI in action! 🚗💥

---

## 💡 Tips

- Use high-quality car images for best results
- Ensure good lighting in photos
- Car should be visible in the frame
- Model works best with front/side damage views
- Test with sample images in `data/raw/data1a/training/`

---

**Happy Detecting! 🎊**
