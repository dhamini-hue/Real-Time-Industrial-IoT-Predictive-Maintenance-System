from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from app.models.maintenance import MaintenanceRecord
from app.schemas.maintenance import MaintenanceRecordCreate, MaintenanceRecordUpdate
from app.utils.exceptions import EntityNotFoundException

class MaintenanceService:
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        device_id: Optional[UUID] = None,
        maintenance_type: Optional[str] = None,
        engineer_name: Optional[str] = None,
        sort_by: str = "maintenance_date",
        sort_order: str = "desc"
    ) -> List[MaintenanceRecord]:
        """Fetch maintenance logs with pagination, type filtering, and sorting."""
        query = db.query(MaintenanceRecord)
        if device_id:
            query = query.filter(MaintenanceRecord.device_id == device_id)
        if maintenance_type:
            query = query.filter(MaintenanceRecord.maintenance_type == maintenance_type)
        if engineer_name:
            query = query.filter(MaintenanceRecord.engineer_name.ilike(f"%{engineer_name}%"))

        sort_column = getattr(MaintenanceRecord, sort_by, MaintenanceRecord.maintenance_date)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, maintenance_id: UUID) -> MaintenanceRecord:
        """Fetch single maintenance record by UUID or raise EntityNotFoundException."""
        record = db.query(MaintenanceRecord).filter(MaintenanceRecord.maintenance_id == maintenance_id).first()
        if not record:
            raise EntityNotFoundException("MaintenanceRecord", str(maintenance_id))
        return record

    @staticmethod
    def create(db: Session, obj_in: MaintenanceRecordCreate) -> MaintenanceRecord:
        """Create new maintenance record or work order."""
        db_obj = MaintenanceRecord(**obj_in.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def update(db: Session, maintenance_id: UUID, obj_in: MaintenanceRecordUpdate) -> MaintenanceRecord:
        """Update maintenance record details."""
        db_obj = MaintenanceService.get_by_id(db, maintenance_id)
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def delete(db: Session, maintenance_id: UUID) -> None:
        """Delete maintenance record."""
        db_obj = MaintenanceService.get_by_id(db, maintenance_id)
        db.delete(db_obj)
        db.commit()

maintenance_service = MaintenanceService()
