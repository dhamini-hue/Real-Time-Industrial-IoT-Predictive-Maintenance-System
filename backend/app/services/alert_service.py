from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from app.models.alert import Alert
from app.schemas.alert import AlertCreate, AlertUpdate
from app.utils.exceptions import EntityNotFoundException

class AlertService:
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        device_id: Optional[UUID] = None,
        alert_type: Optional[str] = None,
        severity: Optional[str] = None,
        acknowledged: Optional[bool] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> List[Alert]:
        """Fetch alerts with pagination, severity/acknowledged filtering, and sorting."""
        query = db.query(Alert)
        if device_id:
            query = query.filter(Alert.device_id == device_id)
        if alert_type:
            query = query.filter(Alert.alert_type == alert_type)
        if severity:
            query = query.filter(Alert.severity == severity)
        if acknowledged is not None:
            query = query.filter(Alert.acknowledged == acknowledged)

        sort_column = getattr(Alert, sort_by, Alert.created_at)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, alert_id: UUID) -> Alert:
        """Fetch single alert by UUID or raise EntityNotFoundException."""
        alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
        if not alert:
            raise EntityNotFoundException("Alert", str(alert_id))
        return alert

    @staticmethod
    def create(db: Session, obj_in: AlertCreate) -> Alert:
        """Trigger a new anomaly alert."""
        db_obj = Alert(**obj_in.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def update(db: Session, alert_id: UUID, obj_in: AlertUpdate) -> Alert:
        """Update or acknowledge alert record."""
        db_obj = AlertService.get_by_id(db, alert_id)
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def delete(db: Session, alert_id: UUID) -> None:
        """Delete alert record."""
        db_obj = AlertService.get_by_id(db, alert_id)
        db.delete(db_obj)
        db.commit()

alert_service = AlertService()
