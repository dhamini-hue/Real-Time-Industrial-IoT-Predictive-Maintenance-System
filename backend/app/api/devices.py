from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse
from app.services.device_service import device_service

router = APIRouter(prefix="/devices", tags=["Devices"])

@router.get("/", response_model=List[DeviceResponse], status_code=status.HTTP_200_OK)
@router.get("/all", response_model=List[DeviceResponse], status_code=status.HTTP_200_OK)
def list_devices(
    skip: int = Query(0, ge=0, description="Pagination skip offset"),
    limit: int = Query(100, ge=1, le=1000, description="Pagination limit size"),
    status: Optional[str] = Query(None, description="Filter by operational status"),
    device_type: Optional[str] = Query(None, description="Filter by equipment type"),
    location: Optional[str] = Query(None, description="Filter by plant location"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order: asc or desc"),
    db: Session = Depends(get_db)
):
    """Retrieve all industrial equipment devices with pagination, multi-field filtering, and sorting."""
    return device_service.get_all(
        db=db, skip=skip, limit=limit, status=status, device_type=device_type,
        location=location, sort_by=sort_by, sort_order=sort_order
    )

@router.get("/{device_id}", response_model=DeviceResponse, status_code=status.HTTP_200_OK)
def get_device(device_id: UUID, db: Session = Depends(get_db)):
    """Retrieve a single equipment device by UUID."""
    return device_service.get_by_id(db=db, device_id=device_id)

@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
def create_device(device_in: DeviceCreate, db: Session = Depends(get_db)):
    """Register a new industrial equipment device."""
    return device_service.create(db=db, obj_in=device_in)

@router.put("/{device_id}", response_model=DeviceResponse, status_code=status.HTTP_200_OK)
def update_device(device_id: UUID, device_in: DeviceUpdate, db: Session = Depends(get_db)):
    """Update device properties or operational status."""
    return device_service.update(db=db, device_id=device_id, obj_in=device_in)

@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(device_id: UUID, db: Session = Depends(get_db)):
    """Delete an industrial equipment device record."""
    device_service.delete(db=db, device_id=device_id)
    return None
