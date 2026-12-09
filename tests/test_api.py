import uuid
import pytest
from backend.app import create_app
from backend.auth_utils import hash_password
from database.db import check_db_health, create_user, get_connection, init_db_pool


@pytest.fixture(scope="module")
def app_client():
    app = create_app({"TESTING": True})
    init_db_pool(app.config)
    assert check_db_health() is True
    with app.test_client() as client:
        yield client


def _cleanup_user_by_email(email):
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM users WHERE email = %s", (email,))
            conn.commit()
        finally:
            cursor.close()


def _cleanup_contact_by_email(email):
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM contact_messages WHERE email = %s", (email,))
            conn.commit()
        finally:
            cursor.close()


def test_full_api_and_mysql_workflow(app_client):
    suffix = uuid.uuid4().hex[:8]
    farmer_email = f"farmer_{suffix}@example.com"
    other_email = f"other_{suffix}@example.com"
    admin_email = f"admin_{suffix}@example.com"
    contact_email = f"contact_{suffix}@example.com"

    try:
        health = app_client.get("/api/health")
        assert health.status_code == 200
        assert health.get_json()["ml_model_loaded"] is True
        assert health.get_json()["database_connected"] is True

        reg_resp = app_client.post(
            "/api/auth/register",
            json={
                "full_name": "Ramesh Gowda",
                "email": farmer_email,
                "password": "Password123",
                "location": "Mandya",
                "preferred_language": "en",
            },
        )
        assert reg_resp.status_code == 201
        reg_data = reg_resp.get_json()
        assert "token" in reg_data
        assert reg_data["user"]["role"] == "farmer"

        dup_resp = app_client.post(
            "/api/auth/register",
            json={
                "full_name": "Ramesh Gowda",
                "email": farmer_email,
                "password": "Password123",
            },
        )
        assert dup_resp.status_code == 409

        bad_login = app_client.post(
            "/api/auth/login",
            json={"email": farmer_email, "password": "WrongPassword"},
        )
        assert bad_login.status_code == 401

        login_resp = app_client.post(
            "/api/auth/login",
            json={"email": farmer_email, "password": "Password123"},
        )
        assert login_resp.status_code == 200
        farmer_token = login_resp.get_json()["token"]
        farmer_headers = {"Authorization": f"Bearer {farmer_token}"}

        me_resp = app_client.get("/api/auth/me", headers=farmer_headers)
        assert me_resp.status_code == 200
        assert me_resp.get_json()["user"]["email"] == farmer_email

        lang_resp = app_client.patch(
            "/api/auth/language",
            headers=farmer_headers,
            json={"preferred_language": "kn"},
        )
        assert lang_resp.status_code == 200
        assert lang_resp.get_json()["user"]["preferred_language"] == "kn"

        bad_pred = app_client.post(
            "/api/predict",
            headers=farmer_headers,
            json={"N": -10, "P": 40, "K": 40, "temperature": 25, "humidity": 80, "ph": 6.5, "rainfall": 180},
        )
        assert bad_pred.status_code == 400
        assert "details" in bad_pred.get_json()

        pred_resp = app_client.post(
            "/api/predict",
            headers=farmer_headers,
            json={
                "N": 90,
                "P": 42,
                "K": 43,
                "temperature": 20.9,
                "humidity": 82,
                "ph": 6.5,
                "rainfall": 202.9,
            },
        )
        assert pred_resp.status_code == 200
        pred_data = pred_resp.get_json()
        rec_id = pred_data["recommendation_id"]
        assert pred_data["prediction"]["recommended_crop"] == "rice"
        assert pred_data["prediction"]["prediction_source"] == "ML prediction"
        assert len(pred_data["prediction"]["top_predictions"]) == 3
        assert pred_data["crop_info"]["crop"] == "rice"
        assert "observations" in pred_data["fertilizer_guidance"]

        hist_resp = app_client.get("/api/history", headers=farmer_headers)
        assert hist_resp.status_code == 200
        hist_data = hist_resp.get_json()
        assert hist_data["total"] >= 1
        assert any(item["id"] == rec_id for item in hist_data["items"])

        detail_resp = app_client.get(f"/api/history/{rec_id}", headers=farmer_headers)
        assert detail_resp.status_code == 200
        assert detail_resp.get_json()["record"]["predicted_crop"] == "rice"

        other_reg = app_client.post(
            "/api/auth/register",
            json={"full_name": "Other Farmer", "email": other_email, "password": "Password123"},
        )
        other_token = other_reg.get_json()["token"]
        forbidden_detail = app_client.get(
            f"/api/history/{rec_id}",
            headers={"Authorization": f"Bearer {other_token}"},
        )
        assert forbidden_detail.status_code == 403

        pdf_resp = app_client.get(f"/api/reports/pdf/{rec_id}", headers=farmer_headers)
        assert pdf_resp.status_code == 200
        assert pdf_resp.content_type == "application/pdf"
        assert pdf_resp.data.startswith(b"%PDF")

        pdf_post = app_client.post(
            "/api/reports/pdf",
            headers=farmer_headers,
            json={
                "N": 90,
                "P": 42,
                "K": 43,
                "temperature": 20.9,
                "humidity": 82,
                "ph": 6.5,
                "rainfall": 202.9,
            },
        )
        assert pdf_post.status_code == 200
        assert pdf_post.data.startswith(b"%PDF")

        crops_resp = app_client.get("/api/crops")
        assert crops_resp.status_code == 200
        assert len(crops_resp.get_json()["crops"]) == 22

        crop_one = app_client.get("/api/crops/rice")
        assert crop_one.status_code == 200
        assert crop_one.get_json()["display_name"] == "Rice"

        crop_missing = app_client.get("/api/crops/unknowncrop")
        assert crop_missing.status_code == 404

        weather_bad = app_client.get("/api/weather")
        assert weather_bad.status_code == 400

        weather_ok = app_client.get("/api/weather?city=Bengaluru")
        assert weather_ok.status_code == 200
        assert len(weather_ok.get_json()["forecast"]) >= 1

        farmer_admin = app_client.get("/api/admin/stats", headers=farmer_headers)
        assert farmer_admin.status_code == 403

        create_user(
            full_name="Admin User",
            email=admin_email,
            password_hash=hash_password("AdminPass123"),
            role="admin",
            location="Bengaluru",
        )
        admin_login = app_client.post(
            "/api/auth/login",
            json={"email": admin_email, "password": "AdminPass123"},
        )
        admin_token = admin_login.get_json()["token"]
        admin_stats = app_client.get(
            "/api/admin/stats",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert admin_stats.status_code == 200
        stats_data = admin_stats.get_json()
        assert stats_data["total_users"] >= 2
        assert stats_data["total_recommendations"] >= 1
        assert len(stats_data["most_recommended_crops"]) >= 1
        assert len(stats_data["recent_activity"]) >= 1

        contact_resp = app_client.post(
            "/api/contact",
            json={
                "name": "Suresh",
                "email": contact_email,
                "subject": "Soil lab support",
                "message": "Where can I test my farm soil sample in Mandya district?",
            },
        )
        assert contact_resp.status_code == 201
        assert contact_resp.get_json()["reference_id"] >= 1

        del_resp = app_client.delete(f"/api/history/{rec_id}", headers=farmer_headers)
        assert del_resp.status_code == 200
        after_del = app_client.get(f"/api/history/{rec_id}", headers=farmer_headers)
        assert after_del.status_code == 404
    finally:
        _cleanup_user_by_email(farmer_email)
        _cleanup_user_by_email(other_email)
        _cleanup_user_by_email(admin_email)
        _cleanup_contact_by_email(contact_email)
