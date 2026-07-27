from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.maintenance import MaintenanceRecordCreate, MaintenanceRecordUpdate, MaintenanceRecordResponse
from app.services.maintenance_service import maintenance_service

router = APIRouter(prefix="/maintenance", tags=["Maintenance Records"])

@router.get("/", response_model=List[MaintenanceRecordResponse], status_code=status.HTTP_200_OK)
@router.get("/all", response_model=List[MaintenanceRecordResponse], status_code=status.HTTP_200_OK)
def list_maintenance_records(
    skip: int = Query(0, ge=0, description="Pagination skip offset"),
    limit: int = Query(100, ge=1, le=1000, description="Pagination limit size"),
    device_id: Optional[UUID] = Query(None, description="Filter by device UUID"),
    maintenance_type: Optional[str] = Query(None, description="Filter by type (PREVENTIVE, CORRECTIVE, PREDICTIVE, INSPECTION)"),
    engineer_name: Optional[str] = Query(None, description="Filter by engineer name"),
    sort_by: str = Query("maintenance_date", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db)
):
    """Retrieve maintenance records and work orders with pagination, filtering, and sorting."""
    return maintenance_service.get_all(
        db=db, skip=skip, limit=limit, device_id=device_id,
        maintenance_type=maintenance_type, engineer_name=engineer_name,
        sort_by=sort_by, sort_order=sort_order
    )

@router.get("/{maintenance_id}", response_model=MaintenanceRecordResponse, status_code=status.HTTP_200_OK)
def get_maintenance_record(maintenance_id: UUID, db: Session = Depends(get_db)):
    """Retrieve a single maintenance record by UUID."""
    return maintenance_service.get_by_id(db=db, maintenance_id=maintenance_id)

@router.post("/", response_model=MaintenanceRecordResponse, status_code=status.HTTP_201_CREATED)
def create_maintenance_record(record_in: MaintenanceRecordCreate, db: Session = Depends(get_db)):
    """Create a new maintenance record or work order."""
    return maintenance_service.create(db=db, obj_in=record_in)

@router.put("/{maintenance_id}", response_model=MaintenanceRecordResponse, status_code=status.HTTP_200_OK)
def update_maintenance_record(maintenance_id: UUID, record_in: MaintenanceRecordUpdate, db: Session = Depends(get_db)):
    """Update maintenance record details or status."""
    return maintenance_service.update(db=db, maintenance_id=maintenance_id, obj_in=record_in)

@router.delete("/{maintenance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_maintenance_record(maintenance_id: UUID, db: Session = Depends(get_db)):
    """Delete a maintenance record."""
    maintenance_service.delete(db=db, maintenance_id=maintenance_id)
    return None
