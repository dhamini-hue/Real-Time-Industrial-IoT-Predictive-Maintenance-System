from datetime import datetime, date
from typing import List, Dict, Any, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class MetricSummary(BaseModel):
    total_devices: int
    active_devices: int
    warning_devices: int
    critical_devices: int
    maintenance_devices: int
    fleet_health_score: float
    total_telemetry_records: int
    unacknowledged_alerts: int

class DeviceHealthMetric(BaseModel):
    device_id: UUID
    device_name: str
    device_type: str
    status: str
    health_score: float
    location: str
    last_updated: datetime

class SensorTrendPoint(BaseModel):
    timestamp: str
    avg_temperature: float
    avg_pressure: float
    avg_vibration: float
    avg_rpm: float
    avg_power: float

class PredictionStatSummary(BaseModel):
    total_predictions: int
    high_risk_count: int
    critical_risk_count: int
    avg_confidence_score: float
    risk_level_breakdown: Dict[str, int]

class FailureDistributionItem(BaseModel):
    failure_type: str
    count: int
    percentage: float

class MaintenanceScheduleSummary(BaseModel):
    total_records: int
    upcoming_count: int
    overdue_count: int
    type_breakdown: Dict[str, int]

class AlertsSummary(BaseModel):
    total_alerts: int
    unacknowledged_alerts: int
    severity_breakdown: Dict[str, int]
    alert_type_breakdown: Dict[str, int]

class RecentPredictionItem(BaseModel):
    prediction_id: UUID
    device_id: UUID
    device_name: str
    prediction: str
    confidence_score: float
    risk_level: str
    recommended_action: str
    prediction_time: datetime

    model_config = ConfigDict(from_attributes=True)
