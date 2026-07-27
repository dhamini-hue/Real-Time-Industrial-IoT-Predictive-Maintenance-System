"""
Industrial IoT Predictive Maintenance - Production Model Training Pipeline
Model: XGBoost Classifier
Task: Binary Equipment Machine Failure Prediction
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix, classification_report
)
from xgboost import XGBClassifier

from dataset.generate_dataset import generate_iiot_dataset

# Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "iiot_telemetry_dataset.csv")
ARTIFACTS_DIR = os.path.join(BASE_DIR, "artifacts")
MODEL_PATH = os.path.join(ARTIFACTS_DIR, "model.joblib")
PREPROCESSOR_PATH = os.path.join(ARTIFACTS_DIR, "preprocessor.joblib")
REPORT_PATH = os.path.join(ARTIFACTS_DIR, "evaluation_report.json")

FEATURE_COLUMNS = [
    'Temperature', 'Pressure', 'Vibration', 'Rotational Speed',
    'Torque', 'Current', 'Voltage', 'Humidity', 'Oil Level', 'Power Consumption'
]
TARGET_COLUMN = 'Machine Failure'

def load_or_generate_dataset() -> pd.DataFrame:
    """Load dataset from CSV or generate synthetic sensor data if not present."""
    if os.path.exists(DATASET_PATH):
        print(f"[+] Loading dataset from {DATASET_PATH}")
        return pd.read_csv(DATASET_PATH)
    else:
        print(f"[!] Dataset not found at {DATASET_PATH}. Generating synthetic dataset...")
        os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
        df = generate_iiot_dataset(num_samples=5000)
        df.to_csv(DATASET_PATH, index=False)
        print(f"[+] Saved synthetic dataset to {DATASET_PATH}")
        return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Perform data cleaning: remove duplicates, impute missing values, cap outliers."""
    print("[+] Step 1: Performing Data Cleaning...")
    
    # 1. Remove duplicates
    initial_rows = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    dedup_rows = len(df)
    if initial_rows > dedup_rows:
        print(f"    - Removed {initial_rows - dedup_rows} duplicate rows.")

    # 2. Impute missing values
    num_cols = FEATURE_COLUMNS
    imputer = SimpleImputer(strategy="median")
    df[num_cols] = imputer.fit_transform(df[num_cols])

    # 3. Handle outliers using Winsorization (1st and 99th percentile capping)
    for col in num_cols:
        lower_cap = df[col].quantile(0.001)
        upper_cap = df[col].quantile(0.999)
        df[col] = np.clip(df[col], lower_cap, upper_cap)

    return df

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Perform domain feature engineering for industrial telemetry."""
    print("[+] Step 2: Performing Feature Engineering...")
    df_feat = df.copy()

    # 1. Mechanical Power Index (kW) = (Torque * Speed) / 9550
    df_feat['Mechanical_Power_Index'] = (df_feat['Torque'] * df_feat['Rotational Speed']) / 9550.0

    # 2. Thermal Stress Index = Temperature / (Oil Level + 1)
    df_feat['Thermal_Stress_Index'] = df_feat['Temperature'] / (df_feat['Oil Level'] + 1.0)

    # 3. Electrical Efficiency Index = (Voltage * Current) / (Power Consumption * 1000 + 1)
    df_feat['Electrical_Efficiency_Index'] = (df_feat['Voltage'] * df_feat['Current']) / (df_feat['Power Consumption'] * 1000.0 + 1.0)

    # 4. Vibration to Pressure Ratio
    df_feat['Vibration_Pressure_Ratio'] = df_feat['Vibration'] / (df_feat['Pressure'] + 0.1)

    return df_feat

def train_pipeline() -> Dict[str, Any]:
    """Execute complete end-to-end ML model training pipeline."""
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)

    # 1. Load data
    raw_df = load_or_generate_dataset()

    # 2. Clean data
    cleaned_df = clean_data(raw_df)

    # 3. Feature Engineering
    engineered_df = engineer_features(cleaned_df)

    # 4. Separate Features & Target
    X = engineered_df.drop(columns=[TARGET_COLUMN])
    y = engineered_df[TARGET_COLUMN].astype(int)
    feature_names = list(X.columns)

    # 5. Split Dataset into Train/Test (80/20 stratified split)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # 6. Normalize numerical features using StandardScaler
    print("[+] Step 3: Scaling Numerical Features...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # Calculate class imbalance scale_pos_weight
    neg_count, pos_count = np.bincount(y_train)
    scale_weight = float(neg_count) / float(pos_count) if pos_count > 0 else 1.0

    # 7. Train XGBoost Classifier
    print("[+] Step 4: Training XGBoost Classifier...")
    model = XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_weight,
        random_state=42,
        eval_metric="logloss"
    )
    model.fit(X_train_scaled, y_train)

    # 8. Model Evaluation
    print("[+] Step 5: Evaluating Model Metrics...")
    y_pred = model.predict(X_test_scaled)
    y_proba = model.predict_proba(X_test_scaled)[:, 1]

    acc = float(accuracy_score(y_test, y_pred))
    prec = float(precision_score(y_test, y_pred))
    rec = float(recall_score(y_test, y_pred))
    f1 = float(f1_score(y_test, y_pred))
    auc = float(roc_auc_score(y_test, y_proba))
    cm = confusion_matrix(y_test, y_pred).tolist()

    report = {
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1_score": f1,
        "roc_auc": auc,
        "confusion_matrix": cm,
        "features": feature_names,
        "model_type": "XGBoost Classifier",
        "dataset_samples": len(cleaned_df)
    }

    print("\n" + "="*50)
    print("      EVALUATION METRICS SUMMARY      ")
    print("="*50)
    print(f"  Accuracy:  {acc:.4f}")
    print(f"  Precision: {prec:.4f}")
    print(f"  Recall:    {rec:.4f}")
    print(f"  F1-Score:  {f1:.4f}")
    print(f"  ROC-AUC:   {auc:.4f}")
    print("="*50 + "\n")

    # 9. Save Artifacts
    print(f"[+] Saving model artifact to {MODEL_PATH}")
    joblib.dump(model, MODEL_PATH)

    preprocessor_bundle = {
        "scaler": scaler,
        "feature_names": feature_names
    }
    print(f"[+] Saving preprocessor pipeline to {PREPROCESSOR_PATH}")
    joblib.dump(preprocessor_bundle, PREPROCESSOR_PATH)

    print(f"[+] Exporting evaluation report to {REPORT_PATH}")
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=4)

    return report

if __name__ == "__main__":
    train_pipeline()
