from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.logging import setup_logging, logger
from app.api import api_router
from app.db.session import get_db
from app.schemas.prediction import PredictRequest, PredictResponse
from app.services.prediction_service import prediction_service
from app.utils.exceptions import (
    EntityNotFoundException,
    DuplicateEntityException,
    entity_not_found_handler,
    duplicate_entity_handler,
    global_exception_handler
)

# Initialize application logging configuration
setup_logging()

def create_application() -> FastAPI:
    application = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url=f"{settings.API_V1_STR}/docs",
        redoc_url=f"{settings.API_V1_STR}/redoc",
        description="Production-ready FastAPI backend for Industrial IoT Predictive Maintenance System."
    )

    # Configure CORS middleware
    if settings.ALLOWED_ORIGINS:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=settings.ALLOWED_ORIGINS,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    # Register Exception Handlers
    application.add_exception_handler(EntityNotFoundException, entity_not_found_handler)
    application.add_exception_handler(DuplicateEntityException, duplicate_entity_handler)
    application.add_exception_handler(Exception, global_exception_handler)

    # Register API V1 Routers
    application.include_router(api_router, prefix=settings.API_V1_STR)

    # Alias top-level prediction endpoints
    @application.post("/predict", response_model=PredictResponse, tags=["Predictions & ML Inference"])
    @application.post(f"{settings.API_V1_STR}/predict", response_model=PredictResponse, tags=["Predictions & ML Inference"])
    def predict_endpoint(req: PredictRequest, db: Session = Depends(get_db)):
        """Run ML model inference on sensor telemetry streams and store prediction in PostgreSQL."""
        return prediction_service.run_ml_prediction(db=db, req=req)

    @application.on_event("startup")
    async def startup_event():
        logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION} [{settings.ENVIRONMENT}]")

    @application.get("/health", tags=["Health Check"])
    def health_check():
        return {
            "status": "healthy",
            "environment": settings.ENVIRONMENT,
            "version": settings.VERSION,
            "project": settings.PROJECT_NAME
        }

    return application

app = create_application()
