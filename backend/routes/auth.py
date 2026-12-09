from flask import Blueprint, g, jsonify, request
from backend.auth_utils import create_access_token, hash_password, token_required, verify_password
from backend.validators import validate_login, validate_registration
from database.db import create_user, get_user_by_email, update_user_language

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True)
    cleaned, errors = validate_registration(payload)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    existing = get_user_by_email(cleaned["email"])
    if existing:
        return jsonify({"error": "An account with this email already exists."}), 409

    password_hash = hash_password(cleaned["password"])
    user = create_user(
        full_name=cleaned["full_name"],
        email=cleaned["email"],
        password_hash=password_hash,
        role="farmer",
        location=cleaned["location"],
        preferred_language=cleaned["preferred_language"],
    )
    token = create_access_token(user)
    return jsonify({"message": "Registration successful.", "token": token, "user": user}), 201


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True)
    cleaned, errors = validate_login(payload)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    user_row = get_user_by_email(cleaned["email"])
    if not user_row or not verify_password(user_row["password_hash"], cleaned["password"]):
        return jsonify({"error": "Invalid email or password."}), 401

    user = {
        "id": int(user_row["id"]),
        "full_name": user_row["full_name"],
        "email": user_row["email"],
        "role": user_row["role"],
        "location": user_row.get("location"),
        "preferred_language": user_row.get("preferred_language", "en"),
        "created_at": (
            user_row["created_at"].isoformat()
            if hasattr(user_row["created_at"], "isoformat")
            else str(user_row["created_at"])
        ),
    }
    token = create_access_token(user)
    return jsonify({"message": "Login successful.", "token": token, "user": user}), 200


@auth_bp.get("/me")
@token_required
def me():
    return jsonify({"user": g.current_user}), 200


@auth_bp.patch("/language")
@token_required
def update_language():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be valid JSON."}), 400

    language = str(payload.get("preferred_language", "")).strip().lower()
    if language not in ("en", "kn"):
        return jsonify({"error": "preferred_language must be 'en' or 'kn'."}), 400

    updated = update_user_language(g.current_user["id"], language)
    return jsonify({"message": "Language preference updated.", "user": updated}), 200
