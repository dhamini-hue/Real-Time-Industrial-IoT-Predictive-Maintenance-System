from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.alert import AlertCreate, AlertUpdate, AlertResponse
from app.services.alert_service import alert_service

router = APIRouter(prefix="/alerts", tags=["Alerts"])

@router.get("/", response_model=List[AlertResponse], status_code=status.HTTP_200_OK)
@router.get("/all", response_model=List[AlertResponse], status_code=status.HTTP_200_OK)
def list_alerts(
    skip: int = Query(0, ge=0, description="Pagination skip offset"),
    limit: int = Query(100, ge=1, le=1000, description="Pagination limit size"),
    device_id: Optional[UUID] = Query(None, description="Filter by device UUID"),
    alert_type: Optional[str] = Query(None, description="Filter by alert type"),
    severity: Optional[str] = Query(None, description="Filter by severity (LOW, MEDIUM, HIGH, CRITICAL)"),
    acknowledged: Optional[bool] = Query(None, description="Filter by acknowledgement status"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db)
):
    """Retrieve system anomaly alerts with pagination, filtering, and sorting."""
    return alert_service.get_all(
        db=db, skip=skip, limit=limit, device_id=device_id,
        alert_type=alert_type, severity=severity, acknowledged=acknowledged,
        sort_by=sort_by, sort_order=sort_order
    )

@router.get("/{alert_id}", response_model=AlertResponse, status_code=status.HTTP_200_OK)
def get_alert(alert_id: UUID, db: Session = Depends(get_db)):
    """Retrieve a single alert by UUID."""
    return alert_service.get_by_id(db=db, alert_id=alert_id)

@router.post("/", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
def create_alert(alert_in: AlertCreate, db: Session = Depends(get_db)):
    """Trigger a new anomaly alert."""
    return alert_service.create(db=db, obj_in=alert_in)

@router.put("/{alert_id}", response_model=AlertResponse, status_code=status.HTTP_200_OK)
def update_alert(alert_id: UUID, alert_in: AlertUpdate, db: Session = Depends(get_db)):
    """Acknowledge or update an alert."""
    return alert_service.update(db=db, alert_id=alert_id, obj_in=alert_in)

@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alert(alert_id: UUID, db: Session = Depends(get_db)):
    """Delete an alert record."""
    alert_service.delete(db=db, alert_id=alert_id)
    return None
