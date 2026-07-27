from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc, cast, Date

from app.models.device import Device
from app.models.telemetry import Telemetry
from app.models.prediction import Prediction
from app.models.maintenance import MaintenanceRecord
from app.models.alert import Alert

from app.schemas.analytics import (
    MetricSummary, DeviceHealthMetric, SensorTrendPoint,
    PredictionStatSummary, FailureDistributionItem,
    MaintenanceScheduleSummary, AlertsSummary, RecentPredictionItem
)

class AnalyticsService:
    @staticmethod
    def _get_timeframe_cutoff(timeframe: str) -> datetime:
        now = datetime.utcnow()
        tf = timeframe.lower()
        if tf in ["daily", "24h"]:
            return now - timedelta(days=1)
        elif tf in ["weekly", "7d"]:
            return now - timedelta(days=7)
        elif tf in ["monthly", "30d"]:
            return now - timedelta(days=30)
        elif tf in ["yearly", "1y", "365d"]:
            return now - timedelta(days=365)
        else:
            return now - timedelta(days=7) # Default weekly

    @staticmethod
    def get_dashboard_summary(db: Session) -> MetricSummary:
        total_devices = db.query(func.count(Device.device_id)).scalar() or 0
        active_devices = db.query(func.count(Device.device_id)).filter(Device.status == "ACTIVE").scalar() or 0
        warning_devices = db.query(func.count(Device.device_id)).filter(Device.status == "WARNING").scalar() or 0
        critical_devices = db.query(func.count(Device.device_id)).filter(Device.status == "CRITICAL").scalar() or 0
        maintenance_devices = db.query(func.count(Device.device_id)).filter(Device.status == "MAINTENANCE").scalar() or 0

        # Calculate fleet health score
        fleet_health = 100.0
        if total_devices > 0:
            healthy_ratio = (active_devices + 0.5 * warning_devices + 0.3 * maintenance_devices) / float(total_devices)
            fleet_health = round(healthy_ratio * 100.0, 1)

        total_telemetry = db.query(func.count(Telemetry.telemetry_id)).scalar() or 0
        unacknowledged_alerts = db.query(func.count(Alert.alert_id)).filter(Alert.acknowledged == False).scalar() or 0

        return MetricSummary(
            total_devices=total_devices,
            active_devices=active_devices,
            warning_devices=warning_devices,
            critical_devices=critical_devices,
            maintenance_devices=maintenance_devices,
            fleet_health_score=fleet_health,
            total_telemetry_records=total_telemetry,
            unacknowledged_alerts=unacknowledged_alerts
        )

    @staticmethod
    def get_latest_sensor_data(db: Session, device_id: Optional[UUID] = None) -> List[Dict[str, Any]]:
        query = db.query(Telemetry)
        if device_id:
            query = query.filter(Telemetry.device_id == device_id)
        
        latest_records = query.order_by(Telemetry.timestamp.desc()).limit(20).all()

        result = []
        for r in latest_records:
            device = db.query(Device).filter(Device.device_id == r.device_id).first()
            result.append({
                "telemetry_id": r.telemetry_id,
                "device_id": str(r.device_id),
                "device_name": device.device_name if device else "Unknown",
                "timestamp": r.timestamp.isoformat(),
                "temperature": float(r.temperature),
                "pressure": float(r.pressure),
                "vibration": float(r.vibration),
                "rotational_speed": float(r.rotational_speed),
                "torque": float(r.torque),
                "power_consumption": float(r.power_consumption),
                "machine_failure": r.machine_failure
            })
        return result

    @staticmethod
    def get_machine_health_scores(db: Session) -> List[DeviceHealthMetric]:
        devices = db.query(Device).all()
        health_list = []

        for d in devices:
            # Calculate health score based on recent warnings & vibration/temp telemetry
            latest_pred = db.query(Prediction).filter(Prediction.device_id == d.device_id).order_by(Prediction.prediction_time.desc()).first()
            
            score = 95.0
            if d.status == "WARNING":
                score = 72.5
            elif d.status == "CRITICAL":
                score = 34.0
            elif d.status == "MAINTENANCE":
                score = 60.0

            if latest_pred and latest_pred.risk_level == "CRITICAL":
                score = min(score, 25.0)
            elif latest_pred and latest_pred.risk_level == "HIGH":
                score = min(score, 55.0)

            health_list.append(DeviceHealthMetric(
                device_id=d.device_id,
                device_name=d.device_name,
                device_type=d.device_type,
                status=d.status,
                health_score=round(score, 1),
                location=d.location,
                last_updated=d.updated_at
            ))

        return health_list

    @staticmethod
    def get_prediction_stats(db: Session, timeframe: str = "weekly") -> PredictionStatSummary:
        cutoff = AnalyticsService._get_timeframe_cutoff(timeframe)
        query = db.query(Prediction).filter(Prediction.prediction_time >= cutoff)

        total = query.count()
        high_risk = query.filter(Prediction.risk_level == "HIGH").count()
        critical_risk = query.filter(Prediction.risk_level == "CRITICAL").count()

        avg_conf = db.query(func.avg(Prediction.confidence_score)).filter(Prediction.prediction_time >= cutoff).scalar() or 0.0

        risk_levels = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        breakdown = {}
        for r in risk_levels:
            breakdown[r] = query.filter(Prediction.risk_level == r).count()

        return PredictionStatSummary(
            total_predictions=total,
            high_risk_count=high_risk,
            critical_risk_count=critical_risk,
            avg_confidence_score=round(float(avg_conf), 4),
            risk_level_breakdown=breakdown
        )

    @staticmethod
    def get_failure_distribution(db: Session, timeframe: str = "weekly") -> List[FailureDistributionItem]:
        cutoff = AnalyticsService._get_timeframe_cutoff(timeframe)
        results = db.query(
            Prediction.prediction, func.count(Prediction.prediction_id)
        ).filter(
            Prediction.prediction_time >= cutoff
        ).group_by(
            Prediction.prediction
        ).all()

        total = sum(r[1] for r in results) or 1

        items = []
        for pred_type, count in results:
            items.append(FailureDistributionItem(
                failure_type=pred_type,
                count=count,
                percentage=round((count / float(total)) * 100.0, 1)
            ))
        return items

    @staticmethod
    def get_sensor_trends(
        db: Session,
        timeframe: str = "weekly",
        device_id: Optional[UUID] = None
    ) -> List[SensorTrendPoint]:
        cutoff = AnalyticsService._get_timeframe_cutoff(timeframe)
        
        query = db.query(
            cast(Telemetry.timestamp, Date).label("date_group"),
            func.avg(Telemetry.temperature).label("avg_temp"),
            func.avg(Telemetry.pressure).label("avg_press"),
            func.avg(Telemetry.vibration).label("avg_vib"),
            func.avg(Telemetry.rotational_speed).label("avg_rpm"),
            func.avg(Telemetry.power_consumption).label("avg_power")
        ).filter(Telemetry.timestamp >= cutoff)

        if device_id:
            query = query.filter(Telemetry.device_id == device_id)

        rows = query.group_by("date_group").order_by("date_group").all()

        trends = []
        for r in rows:
            trends.append(SensorTrendPoint(
                timestamp=str(r.date_group),
                avg_temperature=round(float(r.avg_temp or 0), 2),
                avg_pressure=round(float(r.avg_press or 0), 2),
                avg_vibration=round(float(r.avg_vib or 0), 3),
                avg_rpm=round(float(r.avg_rpm or 0), 2),
                avg_power=round(float(r.avg_power or 0), 2)
            ))
        return trends

    @staticmethod
    def get_maintenance_schedule_summary(db: Session) -> MaintenanceScheduleSummary:
        records = db.query(MaintenanceRecord).all()
        today = datetime.utcnow().date()

        total = len(records)
        upcoming = sum(1 for r in records if r.next_due_date >= today)
        overdue = sum(1 for r in records if r.next_due_date < today)

        m_types = ["PREVENTIVE", "CORRECTIVE", "PREDICTIVE", "INSPECTION"]
        type_breakdown = {t: sum(1 for r in records if r.maintenance_type == t) for t in m_types}

        return MaintenanceScheduleSummary(
            total_records=total,
            upcoming_count=upcoming,
            overdue_count=overdue,
            type_breakdown=type_breakdown
        )

    @staticmethod
    def get_alerts_summary(db: Session, timeframe: str = "weekly") -> AlertsSummary:
        cutoff = AnalyticsService._get_timeframe_cutoff(timeframe)
        query = db.query(Alert).filter(Alert.created_at >= cutoff)

        total = query.count()
        unack = query.filter(Alert.acknowledged == False).count()

        severities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
        sev_breakdown = {s: query.filter(Alert.severity == s).count() for s in severities}

        types = ["TEMPERATURE_SPIKE", "VIBRATION_ANOMALY", "PRESSURE_DROP", "RUL_WARNING", "SYSTEM_FAULT"]
        type_breakdown = {t: query.filter(Alert.alert_type == t).count() for t in types}

        return AlertsSummary(
            total_alerts=total,
            unacknowledged_alerts=unack,
            severity_breakdown=sev_breakdown,
            alert_type_breakdown=type_breakdown
        )

    @staticmethod
    def get_recent_predictions(db: Session, limit: int = 10) -> List[RecentPredictionItem]:
        predictions = db.query(Prediction).order_by(Prediction.prediction_time.desc()).limit(limit).all()
        
        items = []
        for p in predictions:
            device = db.query(Device).filter(Device.device_id == p.device_id).first()
            items.append(RecentPredictionItem(
                prediction_id=p.prediction_id,
                device_id=p.device_id,
                device_name=device.device_name if device else "Unknown Equipment",
                prediction=p.prediction,
                confidence_score=float(p.confidence_score),
                risk_level=p.risk_level,
                recommended_action=p.recommended_action,
                prediction_time=p.prediction_time
            ))
        return items

analytics_service = AnalyticsService()
