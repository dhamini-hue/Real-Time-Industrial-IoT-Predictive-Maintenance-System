import uuid
from datetime import date, datetime
from typing import List, TYPE_CHECKING
from sqlalchemy import String, Date, DateTime, func, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base

if TYPE_CHECKING:
    from app.models.telemetry import Telemetry
    from app.models.prediction import Prediction
    from app.models.maintenance import MaintenanceRecord
    from app.models.alert import Alert

class Device(Base):
    __tablename__ = "devices"

    device_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    device_name: Mapped[str] = mapped_column(String(100), nullable=False)
    device_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    location: Mapped[str] = mapped_column(String(150), nullable=False)
    installation_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVE", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Cascading relationships to child tables
    telemetry_readings: Mapped[List["Telemetry"]] = relationship(
        "Telemetry", back_populates="device", cascade="all, delete-orphan", passive_deletes=True
    )
    predictions: Mapped[List["Prediction"]] = relationship(
        "Prediction", back_populates="device", cascade="all, delete-orphan", passive_deletes=True
    )
    maintenance_records: Mapped[List["MaintenanceRecord"]] = relationship(
        "MaintenanceRecord", back_populates="device", cascade="all, delete-orphan", passive_deletes=True
    )
    alerts: Mapped[List["Alert"]] = relationship(
        "Alert", back_populates="device", cascade="all, delete-orphan", passive_deletes=True
    )

    __table_args__ = (
        CheckConstraint("status IN ('ACTIVE', 'WARNING', 'CRITICAL', 'MAINTENANCE', 'INACTIVE')", name="chk_device_status"),
    )
