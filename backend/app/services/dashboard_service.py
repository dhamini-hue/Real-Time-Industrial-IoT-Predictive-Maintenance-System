from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.device import Device
from app.models.telemetry import Telemetry
from app.models.prediction import Prediction
from app.models.alert import Alert
from app.schemas.dashboard import DashboardSummaryResponse, SystemMetrics
from app.schemas.alert import AlertResponse
from app.schemas.prediction import PredictionResponse

class DashboardService:
    @staticmethod
    def get_summary(db: Session) -> DashboardSummaryResponse:
        total_devices = db.query(func.count(Device.device_id)).scalar() or 0
        active_devices = db.query(func.count(Device.device_id)).filter(Device.status == "ACTIVE").scalar() or 0
        warning_devices = db.query(func.count(Device.device_id)).filter(Device.status == "WARNING").scalar() or 0
        critical_devices = db.query(func.count(Device.device_id)).filter(Device.status == "CRITICAL").scalar() or 0
        maintenance_devices = db.query(func.count(Device.device_id)).filter(Device.status == "MAINTENANCE").scalar() or 0
        inactive_devices = db.query(func.count(Device.device_id)).filter(Device.status == "INACTIVE").scalar() or 0
        
        unacknowledged_alerts = db.query(func.count(Alert.alert_id)).filter(Alert.acknowledged == False).scalar() or 0
        total_telemetry = db.query(func.count(Telemetry.telemetry_id)).scalar() or 0

        recent_alerts_orm = db.query(Alert).filter(Alert.acknowledged == False).order_by(Alert.created_at.desc()).limit(5).all()
        recent_alerts = [AlertResponse.model_validate(a) for a in recent_alerts_orm]

        critical_predictions_orm = db.query(Prediction).filter(Prediction.risk_level.in_(["HIGH", "CRITICAL"])).order_by(Prediction.prediction_time.desc()).limit(5).all()
        critical_predictions = [PredictionResponse.model_validate(p) for p in critical_predictions_orm]

        status_distribution = {
            "ACTIVE": active_devices,
            "WARNING": warning_devices,
            "CRITICAL": critical_devices,
            "MAINTENANCE": maintenance_devices,
            "INACTIVE": inactive_devices
        }

        metrics = SystemMetrics(
            total_devices=total_devices,
            active_devices=active_devices,
            warning_devices=warning_devices,
            critical_devices=critical_devices,
            maintenance_devices=maintenance_devices,
            inactive_devices=inactive_devices,
            unacknowledged_alerts=unacknowledged_alerts,
            total_telemetry_records=total_telemetry
        )

        return DashboardSummaryResponse(
            metrics=metrics,
            recent_alerts=recent_alerts,
            critical_predictions=critical_predictions,
            device_status_distribution=status_distribution
        )

dashboard_service = DashboardService()
