from flask import Blueprint, current_app, g, jsonify, request
from backend.auth_utils import token_required
from backend.crop_knowledge import analyze_nutrient_guidance, get_crop_profile
from backend.validators import validate_prediction_inputs
from database.db import (
    count_user_recommendations,
    delete_recommendation,
    get_recommendation_by_id,
    get_user_recommendations,
    save_recommendation,
)
from ml.predict import get_feature_stats, get_model_metrics, predict as ml_predict

recommend_bp = Blueprint("recommend", __name__, url_prefix="/api")


@recommend_bp.post("/predict")
@token_required
def predict_crop():
    payload = request.get_json(silent=True)
    cleaned, errors = validate_prediction_inputs(payload)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    prediction = ml_predict(
        n=cleaned["N"],
        p=cleaned["P"],
        k=cleaned["K"],
        temperature=cleaned["temperature"],
        humidity=cleaned["humidity"],
        ph=cleaned["ph"],
        rainfall=cleaned["rainfall"],
        top_k=3,
        model_path=current_app.config["MODEL_PATH"],
        encoder_path=current_app.config["ENCODER_PATH"],
    )

    saved_record = save_recommendation(
        user_id=g.current_user["id"],
        n=cleaned["N"],
        p=cleaned["P"],
        k=cleaned["K"],
        temperature=cleaned["temperature"],
        humidity=cleaned["humidity"],
        ph=cleaned["ph"],
        rainfall=cleaned["rainfall"],
        predicted_crop=prediction["recommended_crop"],
        confidence=prediction["confidence"],
        top_predictions=prediction["top_predictions"],
    )

    crop_info = get_crop_profile(prediction["recommended_crop"])
    fertilizer_guidance = analyze_nutrient_guidance(
        cleaned["N"],
        cleaned["P"],
        cleaned["K"],
        cleaned["ph"],
    )

    return jsonify(
        {
            "recommendation_id": saved_record["id"],
            "created_at": saved_record["created_at"],
            "inputs": cleaned,
            "prediction": prediction,
            "crop_info": crop_info,
            "fertilizer_guidance": fertilizer_guidance,
        }
    ), 200


@recommend_bp.get("/history")
@token_required
def history_list():
    try:
        limit = int(request.args.get("limit", 50))
        offset = int(request.args.get("offset", 0))
    except ValueError:
        return jsonify({"error": "limit and offset must be integers."}), 400

    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    items = get_user_recommendations(g.current_user["id"], limit=limit, offset=offset)
    total = count_user_recommendations(g.current_user["id"])
    return jsonify({"items": items, "total": total, "limit": limit, "offset": offset}), 200


@recommend_bp.get("/history/<int:rec_id>")
@token_required
def history_detail(rec_id):
    record = get_recommendation_by_id(rec_id)
    if not record:
        return jsonify({"error": "Recommendation record not found."}), 404

    if record["user_id"] != g.current_user["id"] and g.current_user["role"] != "admin":
        return jsonify({"error": "Access denied for this recommendation record."}), 403

    crop_info = get_crop_profile(record["predicted_crop"])
    fertilizer_guidance = analyze_nutrient_guidance(
        record["N"],
        record["P"],
        record["K"],
        record["ph"],
    )
    return jsonify(
        {
            "record": record,
            "crop_info": crop_info,
            "fertilizer_guidance": fertilizer_guidance,
        }
    ), 200


@recommend_bp.delete("/history/<int:rec_id>")
@token_required
def history_delete(rec_id):
    deleted = delete_recommendation(rec_id, g.current_user["id"])
    if not deleted:
        return jsonify({"error": "Recommendation record not found."}), 404
    return jsonify({"message": "Recommendation deleted successfully."}), 200


@recommend_bp.get("/model-metrics")
def model_metrics():
    metrics = get_model_metrics(current_app.config["METRICS_PATH"])
    if not metrics:
        return jsonify({"error": "Model metrics file not found."}), 404

    feature_stats = get_feature_stats(current_app.config["FEATURE_STATS_PATH"])
    summary = {
        "model_type": metrics.get("model_type"),
        "n_estimators": metrics.get("n_estimators"),
        "dataset_rows": metrics.get("dataset_rows"),
        "train_rows": metrics.get("train_rows"),
        "test_rows": metrics.get("test_rows"),
        "num_classes": metrics.get("num_classes"),
        "classes": metrics.get("classes"),
        "accuracy": metrics.get("accuracy"),
        "precision_weighted": metrics.get("precision_weighted"),
        "recall_weighted": metrics.get("recall_weighted"),
        "f1_weighted": metrics.get("f1_weighted"),
        "overall_feature_stats": (feature_stats or {}).get("overall", {}),
    }
    return jsonify(summary), 200
