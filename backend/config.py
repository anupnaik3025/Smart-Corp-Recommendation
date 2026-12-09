import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-change-in-production")
    JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))
    PORT = int(os.getenv("PORT", "5000"))
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1", "yes")

    CORS_ORIGINS = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://127.0.0.1:8000,http://localhost:8000,http://127.0.0.1:5000,http://localhost:5000",
        ).split(",")
        if origin.strip()
    ]

    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_USER = os.getenv("DB_USER", "root")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_NAME = os.getenv("DB_NAME", "smart_crop_advisor")
    DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "5"))

    WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "").strip()
    WEATHER_API_BASE_URL = os.getenv(
        "WEATHER_API_BASE_URL",
        "https://api.openweathermap.org/data/2.5/forecast",
    ).strip()

    MODEL_PATH = str(BASE_DIR / os.getenv("MODEL_PATH", "ml/artifacts/crop_model.joblib"))
    ENCODER_PATH = str(BASE_DIR / os.getenv("ENCODER_PATH", "ml/artifacts/label_encoder.joblib"))
    METRICS_PATH = str(BASE_DIR / os.getenv("METRICS_PATH", "ml/artifacts/metrics.json"))
    FEATURE_STATS_PATH = str(
        BASE_DIR / os.getenv("FEATURE_STATS_PATH", "ml/artifacts/feature_stats.json")
    )
