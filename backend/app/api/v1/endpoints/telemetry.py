from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.telemetry import TelemetryCreate, TelemetryResponse

router = APIRouter()

@router.get("/{device_id}", response_model=List[TelemetryResponse])
def get_device_telemetry(device_id: UUID, limit: int = 100, db: Session = Depends(get_db)):
    """Fetch time-series sensor telemetry for specific device."""
    return []

@router.post("/", response_model=TelemetryResponse, status_code=status.HTTP_201_CREATED)
def record_telemetry(telemetry: TelemetryCreate, db: Session = Depends(get_db)):
    """Ingest new sensor reading snapshot."""
    raise HTTPException(status_code=501, detail="Not implemented yet")
