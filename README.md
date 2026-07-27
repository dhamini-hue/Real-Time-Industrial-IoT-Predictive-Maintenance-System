# Industrial IoT Predictive Maintenance System

A full-stack, enterprise-ready Industrial IoT Predictive Maintenance System designed to process real-time telemetry from industrial equipment, estimate Remaining Useful Life (RUL), detect anomalies using machine learning (Scikit-learn + XGBoost), and trigger automated maintenance work orders.

---

## 🏗 Tech Stack

| Component | Technology |
| :--- | :--- |
| **Frontend** | React 18, Vite, Tailwind CSS, Recharts, Lucide Icons |
| **Backend** | FastAPI (Python 3.11), Pydantic v2, SQLAlchemy 2.0 |
| **Database** | PostgreSQL 15 |
| **Machine Learning** | Scikit-learn, XGBoost, Pandas, NumPy, Joblib |
| **Containerization** | Docker, Docker Compose |

---

## 📁 Repository Structure

```
iiot-predictive-maintenance/
├── backend/                  # FastAPI Backend API & ML inference engine
│   ├── app/                  # Application source code
│   │   ├── api/              # V1 REST API endpoints
│   │   ├── core/             # Configuration, security, database connectors
│   │   ├── db/               # ORM base & session definitions
│   │   ├── models/           # SQLAlchemy database entities
│   │   ├── schemas/          # Pydantic data schemas
│   │   ├── services/         # Business logic layer
│   │   └── ml/               # Model loading & inference utilities
│   ├── tests/                # Test suite setup
│   ├── Dockerfile            # Container build specification
│   └── requirements.txt      # Python dependencies
├── frontend/                 # React + Vite industrial UI dashboard
│   ├── src/                  # React components, pages, services, hooks
│   ├── Dockerfile            # Container build specification
│   ├── package.json          # Node dependencies
│   └── tailwind.config.js    # Industrial UI design token theme
├── database/                 # PostgreSQL database schemas
│   └── init.sql              # Database initialization & seed scripts
├── ml_pipeline/              # ML model development & training workflow
│   ├── dataset/              # Raw & processed sensor datasets
│   ├── artifacts/            # Trained model weights (.joblib)
│   ├── train_model.py        # XGBoost model training pipeline
│   └── evaluate_model.py     # Evaluation & metrics report script
├── docker-compose.yml        # Service orchestration file
├── .env.example              # Environment variables template
└── README.md                 # Project documentation
```

---

## 🚀 Quickstart Guide

### Option 1: Docker Compose (Recommended)

1. Clone the repository and navigate into the project directory:
   ```bash
   cd iiot-predictive-maintenance
   ```

2. Copy the environment variable file:
   ```bash
   cp .env.example .env
   ```

3. Spin up all services (PostgreSQL, FastAPI Backend, React Frontend):
   ```bash
   docker-compose up --build -d
   ```

4. Access the applications:
   - **Frontend Dashboard**: `http://localhost:3000`
   - **FastAPI OpenAPI Specs**: `http://localhost:8000/docs`
   - **PostgreSQL Database**: `localhost:5432`

---

### Option 2: Local Development Setup

#### Backend Setup:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup:
```bash
cd frontend
npm install
npm run dev
```

---

## 🧪 Database & Domain Model Summary

- **Devices**: Tracks industrial equipment (CNC machines, Turbines, Pumps, Compressors) with metadata, location, and operational state.
- **Telemetry**: Stores high-frequency sensor readings (Temperature, Vibration, Pressure, RPM, Acoustic Emission).
- **Predictions**: Stores ML model outputs including RUL (Remaining Useful Life), anomaly confidence scores, and failure risk levels.
- **Maintenance Logs**: Manages work orders, maintenance schedules, technician assignments, and repair history.
