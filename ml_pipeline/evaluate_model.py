"""
Industrial IoT Predictive Maintenance - Model Evaluation Script
Loads trained artifacts and computes detailed performance metrics.
"""

import os
import json
import joblib
import pandas as pd
import numpy as np
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix, classification_report
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "artifacts", "model.joblib")
PREPROCESSOR_PATH = os.path.join(BASE_DIR, "artifacts", "preprocessor.joblib")
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "iiot_telemetry_dataset.csv")

def evaluate():
    if not os.path.exists(MODEL_PATH) or not os.path.exists(PREPROCESSOR_PATH):
        raise FileNotFoundError(
            "Trained artifacts not found. Run `python train_model.py` first to generate model.joblib and preprocessor.joblib."
        )

    print(f"[+] Loading Model from {MODEL_PATH}")
    model = joblib.load(MODEL_PATH)

    print(f"[+] Loading Preprocessor from {PREPROCESSOR_PATH}")
    preprocessor = joblib.load(PREPROCESSOR_PATH)
    scaler = preprocessor["scaler"]
    feature_names = preprocessor["feature_names"]

    print(f"[+] Loading Test Data from {DATASET_PATH}")
    df = pd.read_csv(DATASET_PATH)

    # Feature Engineering matching training logic
    df['Mechanical_Power_Index'] = (df['Torque'] * df['Rotational Speed']) / 9550.0
    df['Thermal_Stress_Index'] = df['Temperature'] / (df['Oil Level'] + 1.0)
    df['Electrical_Efficiency_Index'] = (df['Voltage'] * df['Current']) / (df['Power Consumption'] * 1000.0 + 1.0)
    df['Vibration_Pressure_Ratio'] = df['Vibration'] / (df['Pressure'] + 0.1)

    X = df[feature_names]
    y = df['Machine Failure'].astype(int)

    # Scale features
    X_scaled = scaler.transform(X)

    # Make predictions
    y_pred = model.predict(X_scaled)
    y_proba = model.predict_proba(X_scaled)[:, 1]

    # Metrics
    acc = accuracy_score(y, y_pred)
    prec = precision_score(y, y_pred)
    rec = recall_score(y, y_pred)
    f1 = f1_score(y, y_pred)
    auc = roc_auc_score(y, y_proba)
    cm = confusion_matrix(y, y_pred)

    print("\n" + "="*60)
    print("                MODEL EVALUATION REPORT                 ")
    print("="*60)
    print(f"  Accuracy:         {acc:.4f}")
    print(f"  Precision:        {prec:.4f}")
    print(f"  Recall:           {rec:.4f}")
    print(f"  F1-Score:         {f1:.4f}")
    print(f"  ROC-AUC Score:    {auc:.4f}")
    print("="*60)
    print("\n[+] Confusion Matrix:")
    print(f"    TN: {cm[0][0]:<6} | FP: {cm[0][1]}")
    print(f"    FN: {cm[1][0]:<6} | TP: {cm[1][1]}")
    print("\n[+] Detailed Classification Report:")
    print(classification_report(y, y_pred, target_names=["Normal", "Failure"]))
    print("="*60 + "\n")

if __name__ == "__main__":
    evaluate()
