"""
Industrial IoT Predictive Maintenance - Inference & Prediction Engine
Loads model and preprocessor artifacts to perform real-time failure prediction.
"""

import os
import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any, Union

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "artifacts", "model.joblib")
PREPROCESSOR_PATH = os.path.join(BASE_DIR, "artifacts", "preprocessor.joblib")

class Predictor:
    def __init__(self, model_path: str = MODEL_PATH, preprocessor_path: str = PREPROCESSOR_PATH):
        if not os.path.exists(model_path) or not os.path.exists(preprocessor_path):
            raise FileNotFoundError(
                f"Model or Preprocessor artifact missing from '{os.path.dirname(model_path)}'. Please run train_model.py first."
            )

        self.model = joblib.load(model_path)
        preprocessor_bundle = joblib.load(preprocessor_path)
        self.scaler = preprocessor_bundle["scaler"]
        self.feature_names = preprocessor_bundle["feature_names"]

    def _preprocess_input(self, sensor_data: Dict[str, float]) -> pd.DataFrame:
        """Construct feature vector and engineered metrics from raw sensor readings."""
        df = pd.DataFrame([sensor_data])

        # Engineered features matching training pipeline
        df['Mechanical_Power_Index'] = (df['Torque'] * df['Rotational Speed']) / 9550.0
        df['Thermal_Stress_Index'] = df['Temperature'] / (df['Oil Level'] + 1.0)
        df['Electrical_Efficiency_Index'] = (df['Voltage'] * df['Current']) / (df['Power Consumption'] * 1000.0 + 1.0)
        df['Vibration_Pressure_Ratio'] = df['Vibration'] / (df['Pressure'] + 0.1)

        # Ensure feature column order matches training set
        return df[self.feature_names]

    def predict(self, sensor_data: Dict[str, float]) -> Dict[str, Any]:
        """Run ML inference on a single sensor reading snapshot."""
        features_df = self._preprocess_input(sensor_data)
        scaled_features = self.scaler.transform(features_df)

        prediction_class = int(self.model.predict(scaled_features)[0])
        failure_prob = float(self.model.predict_proba(scaled_features)[0][1])

        # Assign risk level based on probability thresholds
        if failure_prob < 0.25:
            risk_level = "LOW"
            action = "Equipment operating normally. Maintain routine inspection schedule."
        elif failure_prob < 0.55:
            risk_level = "MEDIUM"
            action = "Subtle sensor anomalies detected. Inspect thermal & lubrication indicators."
        elif failure_prob < 0.80:
            risk_level = "HIGH"
            action = "High probability of breakdown. Schedule maintenance work order within 24 hours."
        else:
            risk_level = "CRITICAL"
            action = "IMMEDIATE ATTENTION REQUIRED: High risk of failure. Prepare emergency shutdown."

        return {
            "prediction": "FAILURE" if prediction_class == 1 else "NORMAL",
            "machine_failure": prediction_class == 1,
            "failure_probability": round(failure_prob, 4),
            "confidence_score": round(max(failure_prob, 1.0 - failure_prob), 4),
            "risk_level": risk_level,
            "recommended_action": action
        }

if __name__ == "__main__":
    predictor = Predictor()

    print("\n--- Test 1: Normal Operating Telemetry ---")
    sample_normal = {
        'Temperature': 72.0,
        'Pressure': 4.1,
        'Vibration': 1.1,
        'Rotational Speed': 2500,
        'Torque': 145,
        'Current': 44.0,
        'Voltage': 400.0,
        'Humidity': 45.0,
        'Oil Level': 88.0,
        'Power Consumption': 18.5
    }
    result1 = predictor.predict(sample_normal)
    print(result1)

    print("\n--- Test 2: Anomaly / Failure Telemetry ---")
    sample_failure = {
        'Temperature': 118.5,
        'Pressure': 8.9,
        'Vibration': 7.2,
        'Rotational Speed': 3450,
        'Torque': 310,
        'Current': 88.0,
        'Voltage': 340.0,
        'Humidity': 58.0,
        'Oil Level': 32.0,
        'Power Consumption': 42.0
    }
    result2 = predictor.predict(sample_failure)
    print(result2)
