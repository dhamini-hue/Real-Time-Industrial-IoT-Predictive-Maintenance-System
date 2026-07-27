from datetime import datetime
from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from app.models.prediction import Prediction
from app.models.device import Device
from app.schemas.prediction import PredictionCreate, PredictionUpdate, PredictRequest, PredictResponse
from app.ml.inference import inference_engine
from app.core.logging import logger
from app.utils.exceptions import EntityNotFoundException

class PredictionService:
    @staticmethod
    def get_all(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        device_id: Optional[UUID] = None,
        risk_level: Optional[str] = None,
        prediction: Optional[str] = None,
        sort_by: str = "prediction_time",
        sort_order: str = "desc"
    ) -> List[Prediction]:
        """Fetch ML predictions with pagination, risk level filtering, and sorting."""
        query = db.query(Prediction)
        if device_id:
            query = query.filter(Prediction.device_id == device_id)
        if risk_level:
            query = query.filter(Prediction.risk_level == risk_level)
        if prediction:
            query = query.filter(Prediction.prediction.ilike(f"%{prediction}%"))

        sort_column = getattr(Prediction, sort_by, Prediction.prediction_time)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(sort_column))
        else:
            query = query.order_by(desc(sort_column))

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_by_id(db: Session, prediction_id: UUID) -> Prediction:
        """Fetch single prediction record by UUID or raise EntityNotFoundException."""
        prediction = db.query(Prediction).filter(Prediction.prediction_id == prediction_id).first()
        if not prediction:
            raise EntityNotFoundException("Prediction", str(prediction_id))
        return prediction

    @staticmethod
    def run_ml_prediction(db: Session, req: PredictRequest) -> PredictResponse:
        """Run ML inference pipeline, log prediction, and persist to PostgreSQL."""
        sensor_data = req.model_dump(by_alias=True)
        
        # 1. Run ML Inference
        res = inference_engine.predict(sensor_data)

        # 2. Log prediction
        logger.info(
            f"ML Prediction Result - Status: {res['machine_status']} | "
            f"Prob: {res['failure_probability']:.4f} | Risk: {res['risk_level']} | "
            f"Type: {res['predicted_failure_type']}"
        )

        # 3. Determine or fallback device_id for PostgreSQL persistence
        target_device_id = req.device_id
        if not target_device_id:
            first_device = db.query(Device).first()
            if first_device:
                target_device_id = first_device.device_id

        prediction_record = None
        if target_device_id:
            prediction_record = Prediction(
                device_id=target_device_id,
                prediction=res['predicted_failure_type'],
                confidence_score=res['confidence_score'],
                risk_level=res['risk_level'],
                recommended_action=res['recommended_action']
            )
            db.add(prediction_record)
            db.commit()
            db.refresh(prediction_record)

        now = datetime.utcnow()
        return PredictResponse(
            prediction_id=prediction_record.prediction_id if prediction_record else None,
            device_id=target_device_id,
            machine_status=res['machine_status'],
            failure_probability=res['failure_probability'],
            confidence_score=res['confidence_score'],
            risk_level=res['risk_level'],
            predicted_failure_type=res['predicted_failure_type'],
            recommended_maintenance_action=res['recommended_action'],
            prediction_timestamp=prediction_record.prediction_time if prediction_record else now
        )

    @staticmethod
    def create(db: Session, obj_in: PredictionCreate) -> Prediction:
        """Log a new ML failure prediction record directly."""
        db_obj = Prediction(**obj_in.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def update(db: Session, prediction_id: UUID, obj_in: PredictionUpdate) -> Prediction:
        """Update an ML prediction record."""
        db_obj = PredictionService.get_by_id(db, prediction_id)
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    @staticmethod
    def delete(db: Session, prediction_id: UUID) -> None:
        """Delete a prediction record."""
        db_obj = PredictionService.get_by_id(db, prediction_id)
        db.delete(db_obj)
        db.commit()

prediction_service = PredictionService()
