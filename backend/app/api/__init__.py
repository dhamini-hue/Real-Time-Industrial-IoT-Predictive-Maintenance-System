from fastapi import APIRouter
from app.api.devices import router as devices_router
from app.api.telemetry import router as telemetry_router
from app.api.prediction import router as prediction_router
from app.api.maintenance import router as maintenance_router
from app.api.alerts import router as alerts_router
from app.api.dashboard import router as dashboard_router
from app.api.analytics import router as analytics_router

api_router = APIRouter()

api_router.include_router(devices_router)
api_router.include_router(telemetry_router)
api_router.include_router(prediction_router)
api_router.include_router(maintenance_router)
api_router.include_router(alerts_router)
api_router.include_router(dashboard_router)
api_router.include_router(analytics_router)
