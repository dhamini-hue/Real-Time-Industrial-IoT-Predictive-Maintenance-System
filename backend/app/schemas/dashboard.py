from typing import List, Dict, Any
from pydantic import BaseModel
from app.schemas.alert import AlertResponse
from app.schemas.prediction import PredictionResponse

class SystemMetrics(BaseModel):
    total_devices: int
    active_devices: int
    warning_devices: int
    critical_devices: int
    maintenance_devices: int
    inactive_devices: int
    unacknowledged_alerts: int
    total_telemetry_records: int

class DashboardSummaryResponse(BaseModel):
    metrics: SystemMetrics
    recent_alerts: List[AlertResponse]
    critical_predictions: List[PredictionResponse]
    device_status_distribution: Dict[str, int]
