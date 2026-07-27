from datetime import date, datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class MaintenanceRecordBase(BaseModel):
    maintenance_type: str
    engineer_name: str
    remarks: Optional[str] = None
    next_due_date: date

class MaintenanceRecordCreate(MaintenanceRecordBase):
    device_id: UUID
    maintenance_date: Optional[datetime] = None

class MaintenanceRecordUpdate(BaseModel):
    maintenance_type: Optional[str] = None
    engineer_name: Optional[str] = None
    maintenance_date: Optional[datetime] = None
    remarks: Optional[str] = None
    next_due_date: Optional[date] = None

class MaintenanceRecordResponse(MaintenanceRecordBase):
    maintenance_id: UUID
    device_id: UUID
    maintenance_date: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
