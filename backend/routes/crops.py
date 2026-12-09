from flask import Blueprint, current_app, jsonify
from backend.crop_knowledge import AGRICULTURAL_DISCLAIMER, get_all_crops, get_crop_profile
from ml.predict import get_feature_stats

crops_bp = Blueprint("crops", __name__, url_prefix="/api/crops")


@crops_bp.get("/")
@crops_bp.get("")
def list_crops():
    crops = get_all_crops()
    stats = get_feature_stats(current_app.config["FEATURE_STATS_PATH"]) or {}
    by_crop = stats.get("by_crop", {})
    enriched = []
    for item in crops:
        copy_item = dict(item)
        if item["crop"] in by_crop:
            copy_item["dataset_ranges"] = by_crop[item["crop"]]
        enriched.append(copy_item)
    return jsonify({"crops": enriched, "disclaimer": AGRICULTURAL_DISCLAIMER}), 200


@crops_bp.get("/<string:crop_name>")
def crop_detail(crop_name):
    profile = get_crop_profile(crop_name)
    if not profile:
        return jsonify({"error": f"Crop '{crop_name}' not found."}), 404

    stats = get_feature_stats(current_app.config["FEATURE_STATS_PATH"]) or {}
    by_crop = stats.get("by_crop", {})
    result = dict(profile)
    if profile["crop"] in by_crop:
        result["dataset_ranges"] = by_crop[profile["crop"]]
    result["disclaimer"] = AGRICULTURAL_DISCLAIMER
    return jsonify(result), 200
