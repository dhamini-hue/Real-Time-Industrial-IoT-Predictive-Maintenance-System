import os
import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any
from app.core.logging import logger

class InferenceEngine:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = None
        self._load_artifacts()

    def _load_artifacts(self):
        """Locate and load pre-trained XGBoost model and scaler artifacts."""
        possible_dirs = [
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "ml_pipeline", "artifacts")),
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ml_models")),
            os.path.abspath("ml_models"),
            os.path.abspath("../ml_pipeline/artifacts")
        ]

        model_file = None
        preprocessor_file = None

        for candidate in possible_dirs:
            m_path = os.path.join(candidate, "model.joblib")
            p_path = os.path.join(candidate, "preprocessor.joblib")
            if os.path.exists(m_path) and os.path.exists(p_path):
                model_file = m_path
                preprocessor_file = p_path
                break

        if model_file and preprocessor_file:
            try:
                self.model = joblib.load(model_file)
                bundle = joblib.load(preprocessor_file)
                self.scaler = bundle["scaler"]
                self.feature_names = bundle["feature_names"]
                logger.info(f"Successfully loaded ML model & preprocessor from {model_file}")
            except Exception as e:
                logger.error(f"Failed loading ML artifacts from {model_file}: {e}")
        else:
            logger.warning("ML artifacts (model.joblib / preprocessor.joblib) not found. Heuristic fallback enabled until model is trained.")

    def predict(self, sensor_data: Dict[str, float]) -> Dict[str, Any]:
        """Perform ML model inference on raw sensor telemetry data."""
        if self.model is None or self.scaler is None:
            self._load_artifacts()

        temp = sensor_data.get("Temperature", sensor_data.get("temperature", 70.0))
        press = sensor_data.get("Pressure", sensor_data.get("pressure", 4.0))
        vib = sensor_data.get("Vibration", sensor_data.get("vibration", 1.0))
        rpm = sensor_data.get("Rotational Speed", sensor_data.get("rotational_speed", 2500.0))
        torque = sensor_data.get("Torque", sensor_data.get("torque", 150.0))
        curr = sensor_data.get("Current", sensor_data.get("current", 45.0))
        volt = sensor_data.get("Voltage", sensor_data.get("voltage", 400.0))
        humid = sensor_data.get("Humidity", sensor_data.get("humidity", 45.0))
        oil = sensor_data.get("Oil Level", sensor_data.get("oil_level", 85.0))
        power = sensor_data.get("Power Consumption", sensor_data.get("power_consumption", 20.0))

        if self.model is not None and self.scaler is not None:
            df = pd.DataFrame([{
                'Temperature': temp,
                'Pressure': press,
                'Vibration': vib,
                'Rotational Speed': rpm,
                'Torque': torque,
                'Current': curr,
                'Voltage': volt,
                'Humidity': humid,
                'Oil Level': oil,
                'Power Consumption': power
            }])

            # Domain feature engineering
            df['Mechanical_Power_Index'] = (df['Torque'] * df['Rotational Speed']) / 9550.0
            df['Thermal_Stress_Index'] = df['Temperature'] / (df['Oil Level'] + 1.0)
            df['Electrical_Efficiency_Index'] = (df['Voltage'] * df['Current']) / (df['Power Consumption'] * 1000.0 + 1.0)
            df['Vibration_Pressure_Ratio'] = df['Vibration'] / (df['Pressure'] + 0.1)

            X_input = df[self.feature_names]
            X_scaled = self.scaler.transform(X_input)

            pred_class = int(self.model.predict(X_scaled)[0])
            fail_prob = float(self.model.predict_proba(X_scaled)[0][1])
        else:
            # Fallback heuristic calculation
            fail_score = 0.0
            if temp > 100: fail_score += 0.35
            if vib > 4.5: fail_score += 0.35
            if press > 7.0: fail_score += 0.20
            if oil < 40: fail_score += 0.10
            
            fail_prob = min(fail_score, 0.99)
            pred_class = 1 if fail_prob >= 0.50 else 0

        # Assess risk level & recommendation
        if fail_prob < 0.25:
            risk_level = "LOW"
            action = "System functioning normally. Continue standard routine inspection."
            failure_type = "NO_FAILURE"
        elif fail_prob < 0.55:
            risk_level = "MEDIUM"
            action = "Subtle operational drift detected. Schedule lubricant and filter check."
            failure_type = "BEARING_WEAR" if vib > 3.0 else "THERMAL_DRIFT"
        elif fail_prob < 0.80:
            risk_level = "HIGH"
            action = "High probability of failure. Schedule maintenance work order within 24 hours."
            failure_type = "OVERHEATING" if temp > 95 else "BEARING_FAILURE"
        else:
            risk_level = "CRITICAL"
            action = "CRITICAL HAZARD: Immediate machine shutdown recommended to prevent catastrophic failure."
            failure_type = "SYSTEM_SEIZURE"

        confidence = float(max(fail_prob, 1.0 - fail_prob))

        return {
            "machine_status": "FAILURE" if pred_class == 1 else "NORMAL",
            "failure_probability": round(fail_prob, 4),
            "confidence_score": round(confidence, 4),
            "risk_level": risk_level,
            "predicted_failure_type": failure_type,
            "recommended_action": action
        }

inference_engine = InferenceEngine()
