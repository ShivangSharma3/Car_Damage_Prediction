# 🚀 React UI Setup Guide

## Car Damage Detection - Web Application

This guide explains how to run the full-stack web application with React frontend and Flask backend.

---

## 📋 Prerequisites

### 1. **Python Requirements**
- Python 3.8+ installed
- Virtual environment created (`.venv/`)
- All Python dependencies installed
- Model trained (`models/trained_model.h5` exists)

### 2. **Node.js Requirements**
- **Node.js 16+** installed ([Download here](https://nodejs.org/))
- **npm** (comes with Node.js)

Check your Node.js installation:
```bash
node --version
npm --version
```

---

## 🛠️ Installation Steps

### Step 1: Install Python Dependencies (Backend)

```bash
# Activate virtual environment
source .venv/bin/activate

# Install Flask and dependencies
.venv/bin/pip install -r requirements.txt
```

This installs:
- `flask>=3.0.0` - Web framework
- `flask-cors>=4.0.0` - CORS support for React
- `werkzeug>=3.0.0` - WSGI utilities

### Step 2: Install React Dependencies (Frontend)

```bash
# Navigate to frontend folder
cd frontend

# Install npm packages
npm install

# Go back to project root
cd ..
```

This installs:
- `react` & `react-dom` - React framework
- `react-dropzone` - Drag & drop file upload
- `axios` - HTTP client for API calls
- `react-scripts` - Create React App tooling

---

## 🚀 Running the Application

### Option 1: Automated Startup (Recommended)

```bash
# Make scripts executable (first time only)
chmod +x start.sh stop.sh

# Start both servers
./start.sh
```

This will:
- ✅ Check all dependencies
- ✅ Start Flask API on `http://localhost:5000`
- ✅ Start React app on `http://localhost:3000`
- ✅ Open React app in your browser automatically

**To stop:**
```bash
./stop.sh
```

---

### Option 2: Manual Startup

#### Terminal 1 - Start Backend (Flask):
```bash
source .venv/bin/activate
python app.py
```

Backend will run on: **http://localhost:5000**

#### Terminal 2 - Start Frontend (React):
```bash
cd frontend
npm start
```

Frontend will run on: **http://localhost:3000**

---

## 🌐 Application URLs

| Service | URL | Description |
|---------|-----|-------------|
| **React UI** | http://localhost:3000 | Main web interface |
| **Flask API** | http://localhost:5000 | Backend API |
| **Health Check** | http://localhost:5000/api/health | API status |
| **Model Info** | http://localhost:5000/api/model-info | Model details |

---

## 🎨 Features

### 1. **Image Upload**
- ✅ Drag & drop interface
- ✅ Browse files button
- ✅ Supports: JPG, JPEG, PNG
- ✅ Real-time preview

### 2. **AI Analysis**
- ✅ Instant damage detection
- ✅ Confidence percentage
- ✅ Severity assessment (Minor/Moderate/Severe)

### 3. **Cost Estimation**
- ✅ Repair cost calculation
- ✅ Replacement cost calculation
- ✅ Recommended action
- ✅ Parts breakdown
- ✅ Indian Rupee (₹) pricing

### 4. **Results Display**
- ✅ Visual prediction badges
- ✅ Confidence bar chart
- ✅ Detailed cost breakdown
- ✅ Professional UI design

---

## 📸 How to Use

1. **Open** http://localhost:3000 in your browser
2. **Upload** a car image (drag & drop or browse)
3. **Wait** for AI analysis (takes 2-3 seconds)
4. **View** prediction results and cost estimation
5. **Upload** another image to analyze more vehicles

---

## 🔧 API Endpoints

### `POST /api/predict`
Upload image for damage detection.

**Request:**
```bash
curl -X POST http://localhost:5000/api/predict \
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
Check if API is running.

### `GET /api/model-info`
Get model architecture and training details.

---

## 🛠️ Troubleshooting

### Problem: Flask not starting
**Solution:**
```bash
.venv/bin/pip install flask flask-cors werkzeug
```

### Problem: React dependencies not installed
**Solution:**
```bash
cd frontend
npm install
cd ..
```

### Problem: "Model not found" error
**Solution:**
```bash
# Train the model first
.venv/bin/python src/train.py
```

### Problem: Port 3000 or 5000 already in use
**Solution:**
```bash
# Find and kill the process
lsof -ti:3000 | xargs kill
lsof -ti:5000 | xargs kill
```

### Problem: CORS errors in browser console
**Solution:** Make sure Flask backend is running with `flask-cors` installed.

### Problem: React app not connecting to API
**Solution:** Check that backend is running on port 5000 and accessible.

---

## 📁 Project Structure

```
Car_damage_project/
├── app.py                      # Flask API backend
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── App.js             # Main app component
│   │   ├── components/
│   │   │   ├── ImageUpload.js        # Upload interface
│   │   │   ├── PredictionResult.js   # Results display
│   │   │   └── ModelInfo.js          # Model details
│   │   └── [CSS files]        # Styling
│   ├── package.json           # npm dependencies
│   └── public/
├── start.sh                    # Automated startup script
├── stop.sh                     # Stop all servers
└── requirements.txt            # Python dependencies (updated)
```

---

## 🎯 What You Can Do

### For Users:
- Upload car damage photos
- Get instant damage assessment
- View repair/replacement costs
- Check confidence scores
- See detailed breakdown

### For Developers:
- Extend API with new endpoints
- Add more damage categories
- Customize UI styling
- Integrate with databases
- Deploy to production

---

## 🚀 Production Deployment

### Frontend (React):
```bash
cd frontend
npm run build
# Deploy 'build' folder to hosting (Netlify, Vercel, etc.)
```

### Backend (Flask):
Use production WSGI server like **Gunicorn**:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## 📊 Performance

- **Model Load Time:** ~2-3 seconds (on startup)
- **Prediction Time:** ~1-2 seconds per image
- **Max Upload Size:** 16MB
- **Supported Formats:** JPG, JPEG, PNG
- **Model Accuracy:** 91.30%

---

## 🎨 Customization

### Change Theme Colors:
Edit `frontend/src/App.css`:
```css
/* Primary gradient */
background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
```

### Change API Port:
Edit `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8000)
```

Edit `frontend/package.json`:
```json
"proxy": "http://localhost:8000"
```

### Add More Features:
- History of predictions
- PDF report generation
- Multi-image batch upload
- User authentication
- Database integration

---

## 🆘 Need Help?

- **Documentation:** See `README.md`, `HOW_TO_RUN.md`
- **Model Training:** See `src/train.py`
- **API Testing:** Use Postman or curl
- **Frontend Issues:** Check browser console (F12)
- **Backend Issues:** Check `backend.log`

---

## ✅ Quick Checklist

Before running the app, ensure:
- [ ] Python virtual environment activated
- [ ] All Python dependencies installed (`pip install -r requirements.txt`)
- [ ] Model trained (`models/trained_model.h5` exists)
- [ ] Node.js installed (v16+)
- [ ] Frontend dependencies installed (`npm install` in frontend/)
- [ ] Ports 3000 and 5000 are available

---

## 🎉 You're All Set!

Run `./start.sh` and open http://localhost:3000 to start detecting car damage! 🚗💥

For automated testing, use:
```bash
# Test backend API
curl http://localhost:5000/api/health

# Test prediction
curl -X POST http://localhost:5000/api/predict \
  -F "image=@data/raw/data1a/training/00-damage/0001.JPEG"
```

Happy detecting! 🎊
