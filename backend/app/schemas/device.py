from datetime import date, datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class DeviceBase(BaseModel):
    device_name: str
    device_type: str
    location: str
    installation_date: date
    status: Optional[str] = "ACTIVE"

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    device_name: Optional[str] = None
    device_type: Optional[str] = None
    location: Optional[str] = None
    installation_date: Optional[date] = None
    status: Optional[str] = None

class DeviceResponse(DeviceBase):
    device_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
