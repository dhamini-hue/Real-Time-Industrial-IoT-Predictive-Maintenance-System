from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceResponse
from app.schemas.telemetry import TelemetryCreate, TelemetryUpdate, TelemetryResponse
from app.schemas.prediction import PredictionCreate, PredictionUpdate, PredictionResponse
from app.schemas.maintenance import MaintenanceRecordCreate, MaintenanceRecordUpdate, MaintenanceRecordResponse
from app.schemas.alert import AlertCreate, AlertUpdate, AlertResponse
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.dashboard import DashboardSummaryResponse, SystemMetrics

__all__ = [
    "DeviceCreate", "DeviceUpdate", "DeviceResponse",
    "TelemetryCreate", "TelemetryUpdate", "TelemetryResponse",
    "PredictionCreate", "PredictionUpdate", "PredictionResponse",
    "MaintenanceRecordCreate", "MaintenanceRecordUpdate", "MaintenanceRecordResponse",
    "AlertCreate", "AlertUpdate", "AlertResponse",
    "UserCreate", "UserUpdate", "UserResponse",
    "DashboardSummaryResponse", "SystemMetrics"
]
