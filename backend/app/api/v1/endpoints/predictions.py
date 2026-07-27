from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.prediction import PredictionCreate, PredictionResponse

router = APIRouter()

@router.get("/{device_id}", response_model=List[PredictionResponse])
def get_device_predictions(device_id: UUID, db: Session = Depends(get_db)):
    """Fetch predictive maintenance history (RUL & anomaly score) for a device."""
    return []

@router.post("/predict/{device_id}", response_model=PredictionResponse)
def trigger_prediction(device_id: UUID, db: Session = Depends(get_db)):
    """Run ML inference pipeline on latest telemetry stream to compute RUL."""
    raise HTTPException(status_code=501, detail="Not implemented yet")
