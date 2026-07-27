from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from app.models.device import Device
from app.schemas.device import DeviceCreate, DeviceUpdate
from app.utils.exceptions import EntityNotFoundException

class DeviceService:
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        device_type: Optional[str] = None,
        location: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> List[Device]:
        """Fetch devices with pagination, multi-field filtering, and sorting."""
        query = db.query(Device)
        if status:
            query = query.filter(Device.status == status)
        if device_type:
            query = query.filter(Device.device_type == device_type)
        if location:
            query = query.filter(Device.location.ilike(f"%{location}%"))
        
        sort_column = getattr(Device, sort_by, Device.created_at)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, device_id: UUID) -> Device:
        """Fetch single device by UUID or raise EntityNotFoundException."""
        device = db.query(Device).filter(Device.device_id == device_id).first()
        if not device:
            raise EntityNotFoundException("Device", str(device_id))
        return device

    @staticmethod
    def create(db: Session, obj_in: DeviceCreate) -> Device:
        """Register a new device entity."""
        db_obj = Device(
            device_name=obj_in.device_name,
            device_type=obj_in.device_type,
            location=obj_in.location,
            installation_date=obj_in.installation_date,
            status=obj_in.status or "ACTIVE"
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def update(db: Session, device_id: UUID, obj_in: DeviceUpdate) -> Device:
        """Update existing device entity."""
        db_obj = DeviceService.get_by_id(db, device_id)
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def delete(db: Session, device_id: UUID) -> None:
        """Delete device entity."""
        db_obj = DeviceService.get_by_id(db, device_id)
        db.delete(db_obj)
        db.commit()

device_service = DeviceService()
