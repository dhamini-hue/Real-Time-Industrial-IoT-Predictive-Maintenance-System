from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field, ConfigDict

class PredictRequest(BaseModel):
    device_id: Optional[UUID] = None
    temperature: float = Field(..., alias="Temperature", description="Temperature in °C")
    pressure: float = Field(..., alias="Pressure", description="Pressure in Bar/PSI")
    vibration: float = Field(..., alias="Vibration", description="Vibration in mm/s RMS")
    rotational_speed: float = Field(..., alias="Rotational Speed", description="Rotational Speed in RPM")
    torque: float = Field(..., alias="Torque", description="Torque in Nm")
    current: float = Field(..., alias="Current", description="Current in Amperes")
    voltage: float = Field(..., alias="Voltage", description="Voltage in Volts")
    humidity: float = Field(..., alias="Humidity", description="Humidity in %")
    oil_level: float = Field(..., alias="Oil Level", description="Oil Level in %")
    power_consumption: float = Field(..., alias="Power Consumption", description="Power Consumption in kW")

    model_config = ConfigDict(populate_by_name=True)

class PredictResponse(BaseModel):
    prediction_id: Optional[UUID] = None
    device_id: Optional[UUID] = None
    machine_status: str
    failure_probability: float
    confidence_score: float
    risk_level: str
    predicted_failure_type: str
    recommended_maintenance_action: str
    prediction_timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

class PredictionBase(BaseModel):
    prediction: str
    confidence_score: float
    risk_level: str
    recommended_action: str

class PredictionCreate(PredictionBase):
    device_id: UUID

class PredictionUpdate(BaseModel):
    prediction: Optional[str] = None
    confidence_score: Optional[float] = None
    risk_level: Optional[str] = None
    recommended_action: Optional[str] = None

class PredictionResponse(PredictionBase):
    prediction_id: UUID
    device_id: UUID
    prediction_time: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
