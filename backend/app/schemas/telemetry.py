from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class TelemetryBase(BaseModel):
    temperature: float
    pressure: float
    vibration: float
    rotational_speed: float
    torque: float
    current: float
    voltage: float
    humidity: float
    oil_level: float
    power_consumption: float
    machine_failure: Optional[bool] = False

class TelemetryCreate(TelemetryBase):
    device_id: UUID

class TelemetryUpdate(BaseModel):
    temperature: Optional[float] = None
    pressure: Optional[float] = None
    vibration: Optional[float] = None
    rotational_speed: Optional[float] = None
    torque: Optional[float] = None
    current: Optional[float] = None
    voltage: Optional[float] = None
    humidity: Optional[float] = None
    oil_level: Optional[float] = None
    power_consumption: Optional[float] = None
    machine_failure: Optional[bool] = None

class TelemetryResponse(TelemetryBase):
    telemetry_id: int
    device_id: UUID
    timestamp: datetime
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
