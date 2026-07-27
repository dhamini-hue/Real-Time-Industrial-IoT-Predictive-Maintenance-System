from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class AlertBase(BaseModel):
    alert_type: str
    severity: str
    message: str
    acknowledged: Optional[bool] = False

class AlertCreate(AlertBase):
    device_id: UUID

class AlertUpdate(BaseModel):
    alert_type: Optional[str] = None
    severity: Optional[str] = None
    message: Optional[str] = None
    acknowledged: Optional[bool] = None

class AlertResponse(AlertBase):
    alert_id: UUID
    device_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
