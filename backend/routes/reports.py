from flask import Blueprint, current_app, g, jsonify, request, send_file
from backend.auth_utils import token_required
from backend.crop_knowledge import analyze_nutrient_guidance, get_crop_profile
from backend.pdf_generator import build_recommendation_pdf
from backend.validators import validate_prediction_inputs
from database.db import get_recommendation_by_id, get_user_by_id
from ml.predict import predict as ml_predict

reports_bp = Blueprint("reports", __name__, url_prefix="/api/reports")


@reports_bp.post("/pdf")
@token_required
def generate_pdf_from_inputs():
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

    crop_info = get_crop_profile(prediction["recommended_crop"])
    guidance = analyze_nutrient_guidance(
        cleaned["N"],
        cleaned["P"],
        cleaned["K"],
        cleaned["ph"],
    )

    pdf_buffer = build_recommendation_pdf(
        {
            "user_name": g.current_user["full_name"],
            "user_email": g.current_user["email"],
            "location": g.current_user.get("location"),
            "inputs": cleaned,
            "recommended_crop": prediction["recommended_crop"],
            "confidence_percent": prediction["confidence_percent"],
            "top_predictions": prediction["top_predictions"],
            "crop_info": crop_info,
            "fertilizer_guidance": guidance,
        }
    )

    filename = f"smart-crop-report-{prediction['recommended_crop']}.pdf"
    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )


@reports_bp.get("/pdf/<int:rec_id>")
@token_required
def generate_pdf_from_history(rec_id):
    record = get_recommendation_by_id(rec_id)
    if not record:
        return jsonify({"error": "Recommendation record not found."}), 404

    if record["user_id"] != g.current_user["id"] and g.current_user["role"] != "admin":
        return jsonify({"error": "Access denied for this recommendation report."}), 403

    owner = get_user_by_id(record["user_id"]) or g.current_user
    inputs = {
        "N": record["N"],
        "P": record["P"],
        "K": record["K"],
        "temperature": record["temperature"],
        "humidity": record["humidity"],
        "ph": record["ph"],
        "rainfall": record["rainfall"],
    }
    crop_info = get_crop_profile(record["predicted_crop"])
    guidance = analyze_nutrient_guidance(
        record["N"],
        record["P"],
        record["K"],
        record["ph"],
    )

    top_predictions = record.get("top_predictions") or [
        {
            "rank": 1,
            "crop": record["predicted_crop"],
            "confidence_percent": record["confidence_percent"],
        }
    ]

    pdf_buffer = build_recommendation_pdf(
        {
            "created_at": record["created_at"],
            "user_name": owner["full_name"],
            "user_email": owner["email"],
            "location": owner.get("location"),
            "inputs": inputs,
            "recommended_crop": record["predicted_crop"],
            "confidence_percent": record["confidence_percent"],
            "top_predictions": top_predictions,
            "crop_info": crop_info,
            "fertilizer_guidance": guidance,
        }
    )

    filename = f"smart-crop-report-{record['id']}-{record['predicted_crop']}.pdf"
    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )
