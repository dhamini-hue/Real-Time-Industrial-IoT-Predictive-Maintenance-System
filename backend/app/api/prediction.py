from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.prediction import (
    PredictionCreate, PredictionUpdate, PredictionResponse,
    PredictRequest, PredictResponse
)
from app.services.prediction_service import prediction_service

router = APIRouter(prefix="/predictions", tags=["Predictions & ML Inference"])

@router.post("/predict", response_model=PredictResponse, status_code=status.HTTP_200_OK)
def predict_machine_failure(req: PredictRequest, db: Session = Depends(get_db)):
    """
    Run real-time ML inference on 10 sensor streams (Temperature, Pressure, Vibration, Speed, Torque, Current, Voltage, Humidity, Oil Level, Power Consumption).
    Logs the inference event and stores prediction results in PostgreSQL database.
    """
    return prediction_service.run_ml_prediction(db=db, req=req)

@router.get("/", response_model=List[PredictionResponse], status_code=status.HTTP_200_OK)
@router.get("/all", response_model=List[PredictionResponse], status_code=status.HTTP_200_OK)
def list_predictions(
    skip: int = Query(0, ge=0, description="Pagination skip offset"),
    limit: int = Query(100, ge=1, le=1000, description="Pagination limit size"),
    device_id: Optional[UUID] = Query(None, description="Filter by device UUID"),
    risk_level: Optional[str] = Query(None, description="Filter by risk level (LOW, MEDIUM, HIGH, CRITICAL)"),
    prediction: Optional[str] = Query(None, description="Filter by prediction classification"),
    sort_by: str = Query("prediction_time", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db)
):
    """Retrieve predictive maintenance ML inference logs with pagination, filtering, and sorting."""
    return prediction_service.get_all(
        db=db, skip=skip, limit=limit, device_id=device_id,
        risk_level=risk_level, prediction=prediction, sort_by=sort_by, sort_order=sort_order
    )

@router.get("/{prediction_id}", response_model=PredictionResponse, status_code=status.HTTP_200_OK)
def get_prediction(prediction_id: UUID, db: Session = Depends(get_db)):
    """Retrieve a single ML prediction record by UUID."""
    return prediction_service.get_by_id(db=db, prediction_id=prediction_id)

@router.post("/", response_model=PredictionResponse, status_code=status.HTTP_201_CREATED)
def create_prediction(prediction_in: PredictionCreate, db: Session = Depends(get_db)):
    """Log a new ML model failure prediction or RUL inference record directly."""
    return prediction_service.create(db=db, obj_in=prediction_in)

@router.put("/{prediction_id}", response_model=PredictionResponse, status_code=status.HTTP_200_OK)
def update_prediction(prediction_id: UUID, prediction_in: PredictionUpdate, db: Session = Depends(get_db)):
    """Update an ML prediction record."""
    return prediction_service.update(db=db, prediction_id=prediction_id, obj_in=prediction_in)

@router.delete("/{prediction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_prediction(prediction_id: UUID, db: Session = Depends(get_db)):
    """Delete a prediction record."""
    prediction_service.delete(db=db, prediction_id=prediction_id)
    return None
