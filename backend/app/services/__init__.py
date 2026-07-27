from app.services.device_service import device_service
from app.services.telemetry_service import telemetry_service
from app.services.prediction_service import prediction_service
from app.services.maintenance_service import maintenance_service
from app.services.alert_service import alert_service
from app.services.dashboard_service import dashboard_service

__all__ = [
    "device_service",
    "telemetry_service",
    "prediction_service",
    "maintenance_service",
    "alert_service",
    "dashboard_service"
]
