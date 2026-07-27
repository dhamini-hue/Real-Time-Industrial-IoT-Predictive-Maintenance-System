import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Industrial IoT Predictive Maintenance API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "iiot_secret_key_default"
    
    DATABASE_URL: str = "postgresql://iiot_user:iiot_password@localhost:5432/iiot_predictive_maintenance"
    
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]
    
    MODEL_ARTIFACTS_DIR: str = os.getenv("MODEL_ARTIFACTS_DIR", "../ml_pipeline/artifacts")

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
