from backend.app import create_app
from backend.crop_knowledge import analyze_nutrient_guidance, get_all_crops, get_crop_profile
from backend.pdf_generator import build_recommendation_pdf
from backend.validators import (
    validate_contact,
    validate_login,
    validate_prediction_inputs,
    validate_registration,
)


def test_prediction_validation_accepts_realistic_values():
    cleaned, errors = validate_prediction_inputs(
        {
            "N": 90,
            "P": 42,
            "K": 43,
            "temperature": 26,
            "humidity": 80,
            "ph": 6.5,
            "rainfall": 180,
        }
    )
    assert errors is None
    assert cleaned["N"] == 90.0
    assert cleaned["ph"] == 6.5


def test_prediction_validation_rejects_out_of_range_and_non_numeric():
    cleaned, errors = validate_prediction_inputs(
        {
            "N": -5,
            "P": 40,
            "K": "invalid",
            "temperature": 75,
            "humidity": 2,
            "ph": 12.5,
            "rainfall": 700,
        }
    )
    assert cleaned is None
    assert "N" in errors
    assert "K" in errors
    assert "temperature" in errors
    assert "humidity" in errors
    assert "ph" in errors
    assert "rainfall" in errors


def test_auth_and_contact_validators():
    reg_clean, reg_err = validate_registration(
        {
            "full_name": "Ananya Rao",
            "email": "ananya@example.com",
            "password": "password123",
            "location": "Mandya",
            "preferred_language": "kn",
        }
    )
    assert reg_err is None
    assert reg_clean["preferred_language"] == "kn"

    _, bad_reg = validate_registration({"full_name": "A", "email": "bad", "password": "123"})
    assert "full_name" in bad_reg
    assert "email" in bad_reg
    assert "password" in bad_reg

    login_clean, login_err = validate_login({"email": "ananya@example.com", "password": "secret"})
    assert login_err is None
    assert login_clean["email"] == "ananya@example.com"

    contact_clean, contact_err = validate_contact(
        {
            "name": "Ravi Kumar",
            "email": "ravi@example.com",
            "subject": "Soil testing question",
            "message": "How should I collect representative soil samples before monsoon?",
        }
    )
    assert contact_err is None
    assert contact_clean["name"] == "Ravi Kumar"


def test_crop_knowledge_and_pdf_generation():
    crops = get_all_crops()
    assert len(crops) == 22
    rice = get_crop_profile("rice")
    assert rice is not None
    assert "growing_season" in rice
    assert "estimated_duration" in rice
    assert "soil_suitability" in rice

    guidance = analyze_nutrient_guidance(20, 15, 25, 5.0)
    assert len(guidance["observations"]) == 4
    assert all(obs["status"] in ("Low", "Acidic") for obs in guidance["observations"])
    assert "local agriculture officer" in guidance["disclaimer"].lower()

    pdf_buf = build_recommendation_pdf(
        {
            "user_name": "Test Farmer",
            "user_email": "farmer@example.com",
            "location": "Mysuru",
            "inputs": {
                "N": 90,
                "P": 42,
                "K": 43,
                "temperature": 26,
                "humidity": 80,
                "ph": 6.5,
                "rainfall": 180,
            },
            "recommended_crop": "rice",
            "confidence_percent": 93.5,
            "top_predictions": [
                {"rank": 1, "crop": "rice", "confidence_percent": 93.5},
                {"rank": 2, "crop": "jute", "confidence_percent": 6.5},
                {"rank": 3, "crop": "pomegranate", "confidence_percent": 0.0},
            ],
            "crop_info": rice,
            "fertilizer_guidance": guidance,
        }
    )
    pdf_bytes = pdf_buf.getvalue()
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1000


def test_flask_blueprints_and_unauthenticated_json_errors():
    app = create_app({"TESTING": True, "SKIP_DB_POOL_INIT": True})
    client = app.test_client()

    root_resp = client.get("/")
    assert root_resp.status_code == 200
    assert root_resp.get_json()["brand"] == "Smart Crop Advisor"

    crops_resp = client.get("/api/crops")
    assert crops_resp.status_code == 200
    assert len(crops_resp.get_json()["crops"]) == 22

    metrics_resp = client.get("/api/model-metrics")
    assert metrics_resp.status_code == 200
    assert metrics_resp.get_json()["accuracy"] >= 0.90

    predict_unauth = client.post("/api/predict", json={"N": 90})
    assert predict_unauth.status_code == 401
    assert "error" in predict_unauth.get_json()

    not_found = client.get("/api/nonexistent-route")
    assert not_found.status_code == 404
    assert "error" in not_found.get_json()

def test_prediction_validation_rejects_missing_fields():
    cleaned, errors = validate_prediction_inputs({
        "N": 90,
        "P": 42,
        "K": 43,
        "temperature": 26,
        "humidity": 80,
        "ph": 6.5,
    })
    assert cleaned is None
    assert "rainfall" in errors


def test_prediction_validation_rejects_empty_values():
    cleaned, errors = validate_prediction_inputs({
        "N": "",
        "P": 42,
        "K": 43,
        "temperature": 26,
        "humidity": 80,
        "ph": 6.5,
        "rainfall": 180,
    })
    assert cleaned is None
    assert "N" in errors


def test_registration_rejects_invalid_language():
    cleaned, errors = validate_registration({
        "full_name": "Ananya Rao",
        "email": "ananya@example.com",
        "password": "password123",
        "preferred_language": "fr",
    })
    assert cleaned is None
    assert "preferred_language" in errors


def test_login_rejects_missing_password():
    cleaned, errors = validate_login({
        "email": "ananya@example.com",
    })
    assert cleaned is None
    assert "password" in errors


def test_contact_rejects_missing_message():
    cleaned, errors = validate_contact({
        "name": "Ravi Kumar",
        "email": "ravi@example.com",
        "subject": "Soil testing",
    })
    assert cleaned is None
    assert "message" in errors
