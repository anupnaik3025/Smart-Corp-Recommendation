from flask import Blueprint, jsonify, request
from backend.validators import validate_contact
from database.db import save_contact_message

contact_bp = Blueprint("contact", __name__, url_prefix="/api/contact")


@contact_bp.post("/")
@contact_bp.post("")
def submit_contact():
    payload = request.get_json(silent=True)
    cleaned, errors = validate_contact(payload)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    msg_id = save_contact_message(
        name=cleaned["name"],
        email=cleaned["email"],
        subject=cleaned["subject"],
        message=cleaned["message"],
    )
    return (
        jsonify(
            {
                "message": "Your message has been received. Thank you for contacting Smart Crop Advisor.",
                "reference_id": msg_id,
            }
        ),
        201,
    )
