import math
import re

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

PREDICTION_LIMITS = {
    "N": {"min": 0.0, "max": 200.0, "label": "Nitrogen (N)", "unit": "kg/ha"},
    "P": {"min": 0.0, "max": 200.0, "label": "Phosphorus (P)", "unit": "kg/ha"},
    "K": {"min": 0.0, "max": 250.0, "label": "Potassium (K)", "unit": "kg/ha"},
    "temperature": {"min": 0.0, "max": 55.0, "label": "Temperature", "unit": "°C"},
    "humidity": {"min": 5.0, "max": 100.0, "label": "Humidity", "unit": "%"},
    "ph": {"min": 3.0, "max": 10.0, "label": "Soil pH", "unit": "pH"},
    "rainfall": {"min": 0.0, "max": 500.0, "label": "Rainfall", "unit": "mm"},
}


def validate_prediction_inputs(payload):
    if not isinstance(payload, dict):
        return None, {"payload": "Request body must be a valid JSON object."}

    cleaned = {}
    errors = {}

    for field, limits in PREDICTION_LIMITS.items():
        raw_value = payload.get(field)
        if raw_value is None or (isinstance(raw_value, str) and raw_value.strip() == ""):
            errors[field] = f"{limits['label']} is required."
            continue

        if isinstance(raw_value, bool):
            errors[field] = f"{limits['label']} must be a numeric value."
            continue

        try:
            numeric_value = float(raw_value)
        except (TypeError, ValueError):
            errors[field] = f"{limits['label']} must be a valid number."
            continue

        if not math.isfinite(numeric_value):
            errors[field] = f"{limits['label']} must be a finite number."
            continue

        if numeric_value < limits["min"] or numeric_value > limits["max"]:
            errors[field] = (
                f"{limits['label']} must be between {limits['min']} and {limits['max']} {limits['unit']}."
            )
            continue

        cleaned[field] = round(numeric_value, 2)

    if errors:
        return None, errors
    return cleaned, None


def validate_registration(payload):
    if not isinstance(payload, dict):
        return None, {"payload": "Request body must be a valid JSON object."}

    errors = {}
    full_name = str(payload.get("full_name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    password = payload.get("password", "")
    location = str(payload.get("location", "") or "").strip()
    preferred_language = str(payload.get("preferred_language", "en") or "en").strip().lower()

    if len(full_name) < 2 or len(full_name) > 120:
        errors["full_name"] = "Full name must be between 2 and 120 characters."

    if not EMAIL_REGEX.match(email) or len(email) > 160:
        errors["email"] = "Please provide a valid email address."

    if not isinstance(password, str) or len(password) < 6 or len(password) > 128:
        errors["password"] = "Password must be between 6 and 128 characters."

    if len(location) > 120:
        errors["location"] = "Location must not exceed 120 characters."

    if preferred_language not in ("en", "kn"):
        errors["preferred_language"] = "Language must be 'en' or 'kn'."

    if errors:
        return None, errors

    return {
        "full_name": full_name,
        "email": email,
        "password": password,
        "location": location or None,
        "preferred_language": preferred_language,
    }, None


def validate_login(payload):
    if not isinstance(payload, dict):
        return None, {"payload": "Request body must be a valid JSON object."}

    errors = {}
    email = str(payload.get("email", "")).strip().lower()
    password = payload.get("password", "")

    if not EMAIL_REGEX.match(email):
        errors["email"] = "Please provide a valid email address."

    if not isinstance(password, str) or len(password) == 0:
        errors["password"] = "Password is required."

    if errors:
        return None, errors

    return {"email": email, "password": password}, None


def validate_contact(payload):
    if not isinstance(payload, dict):
        return None, {"payload": "Request body must be a valid JSON object."}

    errors = {}
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    subject = str(payload.get("subject", "")).strip()
    message = str(payload.get("message", "")).strip()

    if len(name) < 2 or len(name) > 120:
        errors["name"] = "Name must be between 2 and 120 characters."

    if not EMAIL_REGEX.match(email) or len(email) > 160:
        errors["email"] = "Please provide a valid email address."

    if len(subject) < 3 or len(subject) > 200:
        errors["subject"] = "Subject must be between 3 and 200 characters."

    if len(message) < 10 or len(message) > 2000:
        errors["message"] = "Message must be between 10 and 2000 characters."

    if errors:
        return None, errors

    return {
        "name": name,
        "email": email,
        "subject": subject,
        "message": message,
    }, None
