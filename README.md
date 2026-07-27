# 🚀 Industrial IoT Predictive Maintenance System

An enterprise-ready **Industrial IoT Predictive Maintenance System** that monitors real-time machine telemetry, predicts equipment failures using Machine Learning, estimates Remaining Useful Life (RUL), detects anomalies, and assists maintenance teams with proactive decision-making.

---

## ✨ Features

- 📡 Real-time Industrial IoT telemetry monitoring
- 🤖 Machine failure prediction using XGBoost
- 📈 Remaining Useful Life (RUL) estimation
- ⚠️ Anomaly detection and risk analysis
- 🔔 Smart maintenance alerts
- 📊 Interactive analytics dashboard
- 🗄️ PostgreSQL database integration
- 🐳 Docker-based deployment

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | React 18, Vite, Tailwind CSS, Recharts |
| Backend | FastAPI, Python 3.11, SQLAlchemy |
| Database | PostgreSQL |
| Machine Learning | Scikit-learn, XGBoost, Pandas, NumPy |
| Deployment | Docker, Docker Compose |

---

## 📁 Project Structure

```text
iiot-predictive-maintenance/
├── backend/
├── frontend/
├── database/
├── ml_pipeline/
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🚀 Getting Started

### Using Docker

```bash
git clone https://github.com/dhamini-hue/Real-Time-Industrial-IoT-Predictive-Maintenance-System.git

cd Real-Time-Industrial-IoT-Predictive-Maintenance-System

cp .env.example .env

docker-compose up --build
```

### Local Setup

#### Backend

```bash
cd backend

python -m venv venv

venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

#### Frontend

```bash
cd frontend

npm install

npm run dev
```

---

## 📊 Core Modules

- Device Management
- Real-Time Telemetry
- Machine Failure Prediction
- Remaining Useful Life (RUL)
- Anomaly Detection
- Maintenance Management
- Alert System
- Analytics Dashboard

---

## 🧠 Machine Learning Pipeline

- Data Preprocessing
- Feature Engineering
- Data Scaling
- XGBoost Model Training
- Model Evaluation
- Real-Time Prediction
- Model Inference

---

## 📂 Database Modules

- Devices
- Telemetry
- Predictions
- Maintenance Records
- Alerts
- Users

---

## 📖 API Documentation

After starting the backend:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 📌 Future Enhancements

- MQTT Integration
- WebSocket-based Live Streaming
- Predictive Maintenance Scheduling
- Email & SMS Notifications
- AWS Cloud Deployment
- Role-Based Authentication
- CI/CD with GitHub Actions


GitHub: https://github.com/dhamini-hue
