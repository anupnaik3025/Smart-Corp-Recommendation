from backend.routes.admin import admin_bp
from backend.routes.auth import auth_bp
from backend.routes.contact import contact_bp
from backend.routes.crops import crops_bp
from backend.routes.recommend import recommend_bp
from backend.routes.reports import reports_bp
from backend.routes.weather import weather_bp

__all__ = [
    "auth_bp",
    "recommend_bp",
    "crops_bp",
    "weather_bp",
    "reports_bp",
    "admin_bp",
    "contact_bp",
]
