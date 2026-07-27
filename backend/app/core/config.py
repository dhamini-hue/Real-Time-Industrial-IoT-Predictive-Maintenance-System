import os
from typing import List, Union
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Industrial IoT Predictive Maintenance API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "iiot_super_secret_key_change_in_production"
    LOG_LEVEL: str = "INFO"
    
    POSTGRES_USER: str = "iiot_user"
    POSTGRES_PASSWORD: str = "iiot_password"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: str = "5432"
    POSTGRES_DB: str = "iiot_predictive_maintenance"
    
    DATABASE_URL: str = "postgresql://iiot_user:iiot_password@localhost:5432/iiot_predictive_maintenance"
    
    ALLOWED_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]

    @validator("ALLOWED_ORIGINS", pre=True)
    def parse_allowed_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            return [i.strip() for i in v.split(",") if i.strip()]
        return v

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "ignore"

settings = Settings()
