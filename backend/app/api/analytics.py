from typing import List, Dict, Any, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db.session import get_db

from app.schemas.analytics import (
    MetricSummary, DeviceHealthMetric, SensorTrendPoint,
    PredictionStatSummary, FailureDistributionItem,
    MaintenanceScheduleSummary, AlertsSummary, RecentPredictionItem
)
from app.services.analytics_service import analytics_service

router = APIRouter(prefix="/analytics", tags=["Dashboard Analytics"])

@router.get("/dashboard-summary", response_model=MetricSummary, status_code=status.HTTP_200_OK)
def get_dashboard_summary(db: Session = Depends(get_db)):
    """Fetch aggregated high-level plant metrics & fleet health score."""
    return analytics_service.get_dashboard_summary(db=db)

@router.get("/latest-sensor-data", response_model=List[Dict[str, Any]], status_code=status.HTTP_200_OK)
def get_latest_sensor_data(
    device_id: Optional[UUID] = Query(None, description="Optional device UUID filter"),
    db: Session = Depends(get_db)
):
    """Fetch latest sensor readings formatted for real-time telemetry streaming charts."""
    return analytics_service.get_latest_sensor_data(db=db, device_id=device_id)

@router.get("/machine-health-score", response_model=List[DeviceHealthMetric], status_code=status.HTTP_200_OK)
def get_machine_health_scores(db: Session = Depends(get_db)):
    """Fetch health scores (0-100%) and operational status for all equipment."""
    return analytics_service.get_machine_health_scores(db=db)

@router.get("/prediction-stats", response_model=PredictionStatSummary, status_code=status.HTTP_200_OK)
def get_prediction_stats(
    timeframe: str = Query("weekly", regex="^(daily|weekly|monthly|yearly)$", description="Analytics timeframe: daily, weekly, monthly, yearly"),
    db: Session = Depends(get_db)
):
    """Fetch prediction statistics & risk level breakdown for specified timeframe."""
    return analytics_service.get_prediction_stats(db=db, timeframe=timeframe)

@router.get("/failure-distribution", response_model=List[FailureDistributionItem], status_code=status.HTTP_200_OK)
def get_failure_distribution(
    timeframe: str = Query("weekly", regex="^(daily|weekly|monthly|yearly)$", description="Analytics timeframe: daily, weekly, monthly, yearly"),
    db: Session = Depends(get_db)
):
    """Fetch machine failure distribution percentages formatted for pie/donut charts."""
    return analytics_service.get_failure_distribution(db=db, timeframe=timeframe)

@router.get("/sensor-trends", response_model=List[SensorTrendPoint], status_code=status.HTTP_200_OK)
def get_sensor_trends(
    timeframe: str = Query("weekly", regex="^(daily|weekly|monthly|yearly)$", description="Analytics timeframe: daily, weekly, monthly, yearly"),
    device_id: Optional[UUID] = Query(None, description="Optional device UUID filter"),
    db: Session = Depends(get_db)
):
    """Fetch time-series sensor telemetry trends formatted for Recharts Line/Area charts."""
    return analytics_service.get_sensor_trends(db=db, timeframe=timeframe, device_id=device_id)

@router.get("/maintenance-schedule", response_model=MaintenanceScheduleSummary, status_code=status.HTTP_200_OK)
def get_maintenance_schedule_summary(db: Session = Depends(get_db)):
    """Fetch maintenance schedule counts, upcoming work orders, and overdue alerts."""
    return analytics_service.get_maintenance_schedule_summary(db=db)

@router.get("/alerts-summary", response_model=AlertsSummary, status_code=status.HTTP_200_OK)
def get_alerts_summary(
    timeframe: str = Query("weekly", regex="^(daily|weekly|monthly|yearly)$", description="Analytics timeframe: daily, weekly, monthly, yearly"),
    db: Session = Depends(get_db)
):
    """Fetch alerts counts, unacknowledged alerts, and severity distribution."""
    return analytics_service.get_alerts_summary(db=db, timeframe=timeframe)

@router.get("/recent-predictions", response_model=List[RecentPredictionItem], status_code=status.HTTP_200_OK)
def get_recent_predictions(
    limit: int = Query(10, ge=1, le=100, description="Limit size"),
    db: Session = Depends(get_db)
):
    """Fetch most recent ML predictions with failure probability, risk level, and recommendations."""
    return analytics_service.get_recent_predictions(db=db, limit=limit)
