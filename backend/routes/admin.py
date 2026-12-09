from flask import Blueprint, jsonify
from backend.auth_utils import admin_required
from database.db import get_admin_statistics

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/stats")
@admin_required
def admin_stats():
    stats = get_admin_statistics()
    return jsonify(stats), 200
