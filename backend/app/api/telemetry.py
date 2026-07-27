from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.telemetry import TelemetryCreate, TelemetryUpdate, TelemetryResponse
from app.services.telemetry_service import telemetry_service

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])

@router.get("/", response_model=List[TelemetryResponse], status_code=status.HTTP_200_OK)
@router.get("/all", response_model=List[TelemetryResponse], status_code=status.HTTP_200_OK)
def list_telemetry(
    skip: int = Query(0, ge=0, description="Pagination skip offset"),
    limit: int = Query(100, ge=1, le=1000, description="Pagination limit size"),
    device_id: Optional[UUID] = Query(None, description="Filter by device UUID"),
    machine_failure: Optional[bool] = Query(None, description="Filter by failure status"),
    sort_by: str = Query("timestamp", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db)
):
    """Fetch high-frequency sensor readings with pagination, device filtering, and sorting."""
    return telemetry_service.get_all(
        db=db, skip=skip, limit=limit, device_id=device_id,
        machine_failure=machine_failure, sort_by=sort_by, sort_order=sort_order
    )

@router.get("/{telemetry_id}", response_model=TelemetryResponse, status_code=status.HTTP_200_OK)
def get_telemetry(telemetry_id: int, db: Session = Depends(get_db)):
    """Retrieve a single sensor reading snapshot by ID."""
    return telemetry_service.get_by_id(db=db, telemetry_id=telemetry_id)

@router.post("/", response_model=TelemetryResponse, status_code=status.HTTP_201_CREATED)
def record_telemetry(telemetry_in: TelemetryCreate, db: Session = Depends(get_db)):
    """Ingest a new high-frequency IoT sensor telemetry snapshot."""
    return telemetry_service.create(db=db, obj_in=telemetry_in)

@router.put("/{telemetry_id}", response_model=TelemetryResponse, status_code=status.HTTP_200_OK)
def update_telemetry(telemetry_id: int, telemetry_in: TelemetryUpdate, db: Session = Depends(get_db)):
    """Update sensor telemetry record."""
    return telemetry_service.update(db=db, telemetry_id=telemetry_id, obj_in=telemetry_in)

@router.delete("/{telemetry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_telemetry(telemetry_id: int, db: Session = Depends(get_db)):
    """Delete a sensor telemetry record."""
    telemetry_service.delete(db=db, telemetry_id=telemetry_id)
    return None
