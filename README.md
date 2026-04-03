# ✦ AutoCleanPro — AI-Driven Cleaning Management System

> **Research Project R24-091** | B.Sc. (Hons) Information Technology | SLIIT | 2024  
> **Team:** Seneviratne H.M.T.V · Dissanayake D.M.S.S · Nadeera A.A.D.P · **Rajitha P.A.S (IT21038600)**

---

## 🧠 Overview

AutoCleanPro is a comprehensive AI-driven cleaning management platform that integrates four intelligent components to optimize cleaning service operations:

| Component | Technology | Purpose |
|---|---|---|
| **Cost Prediction** | ANN + LSTM + GRU | Predict cleaning costs from site details |
| **Object Detection** | YOLOv5 + OpenCV | Identify special objects needing care |
| **Time Estimation** | LSTM + GRU + Blueprint Analysis | Estimate cleaning duration |
| **Workload Balancing** | Genetic Algorithm + PSO | Assign tasks to employees optimally |

---

## 🗂️ Project Structure

```
autocleanpro/
│
├── backend/                        # Flask API
│   ├── app.py                      # Main entry point
│   ├── requirements.txt            # Python dependencies
│   │
│   ├── models/
│   │   ├── cost_model.py           # ANN + LSTM/GRU cost prediction
│   │   ├── detection_model.py      # YOLOv5 object detection
│   │   ├── time_model.py           # LSTM/GRU time estimation + OpenCV
│   │   └── workload_model.py       # GA + PSO workload balancer
│   │
│   ├── routes/
│   │   ├── cost_prediction.py      # POST /api/cost/predict
│   │   ├── object_detection.py     # POST /api/detection/analyze
│   │   ├── time_estimation.py      # POST /api/time/predict
│   │   └── workload_balancing.py   # POST /api/workload/assign
│   │
│   └── data/
│       ├── cleaning_costs.csv      # Training data for cost model
│       └── cleaning_times.csv      # Training data for time model
│
└── frontend/                       # React + Vite
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.jsx
        ├── App.jsx                 # Main app with sidebar navigation
        ├── App.css                 # Dark industrial theme
        └── pages/
            ├── Dashboard.jsx       # Overview + module cards
            ├── CostPredictor.jsx   # Cost prediction UI
            ├── ObjectDetector.jsx  # Image upload + detection results
            ├── TimeEstimator.jsx   # Time estimation + blueprint upload
            └── WorkloadManager.jsx # Employee assignment dashboard
```

---

## ⚙️ Setup & Installation

### Backend (Flask)

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run server
python app.py
# API running at http://localhost:5000
```

### Frontend (React)

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
# App running at http://localhost:3000
```

---

## 🔌 API Endpoints

### Cost Prediction
```
POST /api/cost/predict
Body: {
  "site_type": "residential",
  "floor_type": "tile",
  "num_rooms": 3,
  "num_bathrooms": 2,
  "num_tables": 2,
  "num_chairs": 6,
  "floor_area_sqm": 80,
  "window_size": 4
}
```

### Object Detection
```
POST /api/detection/analyze
Body: multipart/form-data  →  image: <file>
```

### Time Estimation
```
POST /api/time/predict
Body: { "floor_area_sqm": 80, "num_rooms": 3, ... }

POST /api/time/blueprint
Body: multipart/form-data  →  blueprint: <image file>
```

### Workload Balancing
```
POST /api/workload/assign
Body: {
  "method": "hybrid",
  "employees": [...],
  "jobs": [...]
}
```

---

## 🤖 AI Models

### Cost Prediction — ANN + LSTM/GRU
- **Architecture:** LSTM(64) → GRU(64) → Dense(64) → Dense(n_classes, softmax)
- **Innovation:** Trained on total final costs (not component prices)
- **Tools:** TensorFlow, Keras, StandardScaler, pandas

### Object Detection — YOLOv5
- **Dataset:** Custom annotated via Roboflow (sofas, wooden chairs, cushion chairs, etc.)
- **Algorithm:** YOLOv5s with custom training
- **Fallback:** Pretrained COCO model with label mapping

### Time Estimation — LSTM + GRU + OpenCV
- **Architecture:** LSTM(64) → GRU(64) → Dense(64) → Dense(1, linear)
- **Blueprint Processing:** OpenCV contour detection for floor area extraction
- **OCR:** Keras-OCR for dimension annotation reading

### Workload Balancing — GA + PSO
- **GA:** Population=50, Generations=100, Elitism + Tournament Selection
- **PSO:** 30 particles, 50 iterations, w=0.7, c1=c2=1.5
- **Hybrid:** Both algorithms run; best fitness score wins

---

## 🛠️ Tech Stack

**Backend:** Python · Flask · TensorFlow · PyTorch · OpenCV · YOLOv5 · scikit-learn  
**Frontend:** React.js · Vite · CSS Variables  
**AI/ML:** ANN · LSTM · GRU · YOLOv5 · Genetic Algorithm · PSO · StandardScaler  
**Tools:** Roboflow · Keras-OCR · imutils · pandas · NumPy  

---

## 👨‍💻 Author

**P.A.S. Sudarshan Rajitha** | IT21038600  
📧 sudarshanrajitha2002@gmail.com  
🔗 github.com/sudarshan  
🎓 B.Sc. (Hons) IT — SLIIT  

---

*Supervised by Ms. Jenny Krishara & Ms. Shalini Rupasinghe*
