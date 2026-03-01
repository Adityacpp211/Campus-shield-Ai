from pydantic_settings import BaseSettings
from typing import List
import secrets


class Settings(BaseSettings):
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "CampusShield AI"
    VERSION: str = "1.0.0"

    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ALGORITHM: str = "HS256"

    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "campusshield"
    POSTGRES_PASSWORD: str = "secure_password"
    POSTGRES_DB: str = "campusshield_db"
    SQLALCHEMY_DATABASE_URI: str = ""

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    # ML Models
    PHISHING_MODEL_PATH: str = "./models/phishing_classifier.onnx"
    NLP_MODEL_PATH: str = "./models/distilbert_phishing.onnx"

    # External APIs
    VIRUSTOTAL_API_KEY: str = "your_virustotal_key"
    URLSCAN_API_KEY: str = "your_urlscan_key"

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    class Config:
        case_sensitive = True
        env_file = ".env"

    def model_post_init(self, __context):
        if not self.SQLALCHEMY_DATABASE_URI:
            self.SQLALCHEMY_DATABASE_URI = (
                f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
                f"@{self.POSTGRES_SERVER}/{self.POSTGRES_DB}"
            )


settings = Settings()
