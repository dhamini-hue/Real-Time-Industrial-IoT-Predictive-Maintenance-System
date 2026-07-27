import uuid
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from sqlalchemy import BigInteger, Numeric, Boolean, DateTime, ForeignKey, Index, func, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base

if TYPE_CHECKING:
    from app.models.device import Device

class Telemetry(Base):
    __tablename__ = "telemetry"

    telemetry_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    device_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("devices.device_id", ondelete="CASCADE"), nullable=False, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    temperature: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    pressure: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    vibration: Mapped[Decimal] = mapped_column(Numeric(6, 3), nullable=False)
    rotational_speed: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    torque: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    current: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    voltage: Mapped[Decimal] = mapped_column(Numeric(6, 2), nullable=False)
    humidity: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    oil_level: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    power_consumption: Mapped[Decimal] = mapped_column(Numeric(8, 2), nullable=False)
    machine_failure: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    device: Mapped["Device"] = relationship("Device", back_populates="telemetry_readings")

    __table_args__ = (
        Index("idx_telemetry_device_timestamp", "device_id", timestamp.desc()),
        CheckConstraint("temperature BETWEEN -50.0 AND 500.0", name="chk_telemetry_temperature"),
        CheckConstraint("pressure >= 0.0", name="chk_telemetry_pressure"),
        CheckConstraint("vibration >= 0.0", name="chk_telemetry_vibration"),
        CheckConstraint("rotational_speed >= 0.0", name="chk_telemetry_rpm"),
        CheckConstraint("torque >= 0.0", name="chk_telemetry_torque"),
        CheckConstraint("current >= 0.0", name="chk_telemetry_current"),
        CheckConstraint("voltage >= 0.0", name="chk_telemetry_voltage"),
        CheckConstraint("humidity BETWEEN 0.0 AND 100.0", name="chk_telemetry_humidity"),
        CheckConstraint("oil_level BETWEEN 0.0 AND 100.0", name="chk_telemetry_oil_level"),
        CheckConstraint("power_consumption >= 0.0", name="chk_telemetry_power"),
    )
