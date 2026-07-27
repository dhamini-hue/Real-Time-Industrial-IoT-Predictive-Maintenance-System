from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from app.models.telemetry import Telemetry
from app.schemas.telemetry import TelemetryCreate, TelemetryUpdate
from app.utils.exceptions import EntityNotFoundException

class TelemetryService:
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        device_id: Optional[UUID] = None,
        machine_failure: Optional[bool] = None,
        sort_by: str = "timestamp",
        sort_order: str = "desc"
    ) -> List[Telemetry]:
        """Fetch telemetry streams with pagination, device filtering, and sorting."""
        query = db.query(Telemetry)
        if device_id:
            query = query.filter(Telemetry.device_id == device_id)
        if machine_failure is not None:
            query = query.filter(Telemetry.machine_failure == machine_failure)

        sort_column = getattr(Telemetry, sort_by, Telemetry.timestamp)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, telemetry_id: int) -> Telemetry:
        """Fetch single telemetry reading by ID or raise EntityNotFoundException."""
        telemetry = db.query(Telemetry).filter(Telemetry.telemetry_id == telemetry_id).first()
        if not telemetry:
            raise EntityNotFoundException("Telemetry", str(telemetry_id))
        return telemetry

    @staticmethod
    def create(db: Session, obj_in: TelemetryCreate) -> Telemetry:
        """Ingest new sensor telemetry reading."""
        db_obj = Telemetry(**obj_in.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def update(db: Session, telemetry_id: int, obj_in: TelemetryUpdate) -> Telemetry:
        """Update telemetry reading record."""
        db_obj = TelemetryService.get_by_id(db, telemetry_id)
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def delete(db: Session, telemetry_id: int) -> None:
        """Delete telemetry reading record."""
        db_obj = TelemetryService.get_by_id(db, telemetry_id)
        db.delete(db_obj)
        db.commit()

telemetry_service = TelemetryService()
