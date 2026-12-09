from contextlib import contextmanager
import json
from mysql.connector import pooling

_POOL = None


def _cfg_get(config_obj, key, default):
    if isinstance(config_obj, dict):
        return config_obj.get(key, default)
    return getattr(config_obj, key, default)


def init_db_pool(config_obj=None):
    global _POOL
    if config_obj is None:
        from backend.config import Config

        config_obj = Config

    _POOL = pooling.MySQLConnectionPool(
        pool_name="smart_crop_pool",
        pool_size=int(_cfg_get(config_obj, "DB_POOL_SIZE", 5)),
        pool_reset_session=True,
        host=_cfg_get(config_obj, "DB_HOST", "127.0.0.1"),
        port=int(_cfg_get(config_obj, "DB_PORT", 3306)),
        user=_cfg_get(config_obj, "DB_USER", "root"),
        password=_cfg_get(config_obj, "DB_PASSWORD", ""),
        database=_cfg_get(config_obj, "DB_NAME", "smart_crop_advisor"),
        charset="utf8mb4",
    )
    return _POOL


def get_pool():
    if _POOL is None:
        return init_db_pool()
    return _POOL


@contextmanager
def get_connection():
    conn = get_pool().get_connection()
    try:
        yield conn
    finally:
        conn.close()


def _serialize_user(row):
    if not row:
        return None
    created_at = row.get("created_at")
    return {
        "id": int(row["id"]),
        "full_name": row["full_name"],
        "email": row["email"],
        "role": row["role"],
        "location": row.get("location"),
        "preferred_language": row.get("preferred_language", "en"),
        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else str(created_at),
    }


def _serialize_recommendation(row):
    if not row:
        return None
    top_predictions = row.get("top_predictions_json")
    if isinstance(top_predictions, str):
        try:
            top_predictions = json.loads(top_predictions)
        except json.JSONDecodeError:
            top_predictions = []
    elif top_predictions is None:
        top_predictions = []

    created_at = row.get("created_at")
    confidence = float(row["confidence"])
    return {
        "id": int(row["id"]),
        "user_id": int(row["user_id"]),
        "N": float(row["n"]),
        "P": float(row["p"]),
        "K": float(row["k"]),
        "temperature": float(row["temperature"]),
        "humidity": float(row["humidity"]),
        "ph": float(row["ph"]),
        "rainfall": float(row["rainfall"]),
        "predicted_crop": row["predicted_crop"],
        "confidence": confidence,
        "confidence_percent": round(confidence * 100, 2),
        "top_predictions": top_predictions,
        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else str(created_at),
    }


def check_db_health():
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT 1")
            row = cursor.fetchone()
            return bool(row and row[0] == 1)
        finally:
            cursor.close()


def create_user(full_name, email, password_hash, role="farmer", location=None, preferred_language="en"):
    query = (
        "INSERT INTO users (full_name, email, password_hash, role, location, preferred_language) "
        "VALUES (%s, %s, %s, %s, %s, %s)"
    )
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                query,
                (full_name, email, password_hash, role, location, preferred_language),
            )
            conn.commit()
            user_id = cursor.lastrowid
        finally:
            cursor.close()
    return get_user_by_id(user_id)


def get_user_by_email(email):
    query = (
        "SELECT id, full_name, email, password_hash, role, location, preferred_language, created_at "
        "FROM users WHERE email = %s LIMIT 1"
    )
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, (email,))
            return cursor.fetchone()
        finally:
            cursor.close()


def get_user_by_id(user_id):
    query = (
        "SELECT id, full_name, email, role, location, preferred_language, created_at "
        "FROM users WHERE id = %s LIMIT 1"
    )
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, (int(user_id),))
            return _serialize_user(cursor.fetchone())
        finally:
            cursor.close()


def update_user_language(user_id, preferred_language):
    query = "UPDATE users SET preferred_language = %s WHERE id = %s"
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (preferred_language, int(user_id)))
            conn.commit()
        finally:
            cursor.close()
    return get_user_by_id(user_id)


def save_recommendation(
    user_id,
    n,
    p,
    k,
    temperature,
    humidity,
    ph,
    rainfall,
    predicted_crop,
    confidence,
    top_predictions,
):
    query = (
        "INSERT INTO recommendations "
        "(user_id, n, p, k, temperature, humidity, ph, rainfall, predicted_crop, confidence, top_predictions_json) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
    )
    payload_json = json.dumps(top_predictions or [])
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                query,
                (
                    int(user_id),
                    float(n),
                    float(p),
                    float(k),
                    float(temperature),
                    float(humidity),
                    float(ph),
                    float(rainfall),
                    str(predicted_crop),
                    float(confidence),
                    payload_json,
                ),
            )
            conn.commit()
            rec_id = cursor.lastrowid
        finally:
            cursor.close()
    return get_recommendation_by_id(rec_id)


def get_recommendation_by_id(rec_id):
    query = (
        "SELECT id, user_id, n, p, k, temperature, humidity, ph, rainfall, "
        "predicted_crop, confidence, top_predictions_json, created_at "
        "FROM recommendations WHERE id = %s LIMIT 1"
    )
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, (int(rec_id),))
            return _serialize_recommendation(cursor.fetchone())
        finally:
            cursor.close()


def get_user_recommendations(user_id, limit=50, offset=0):
    query = (
        "SELECT id, user_id, n, p, k, temperature, humidity, ph, rainfall, "
        "predicted_crop, confidence, top_predictions_json, created_at "
        "FROM recommendations WHERE user_id = %s "
        "ORDER BY created_at DESC, id DESC LIMIT %s OFFSET %s"
    )
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, (int(user_id), int(limit), int(offset)))
            rows = cursor.fetchall()
            return [_serialize_recommendation(row) for row in rows]
        finally:
            cursor.close()


def count_user_recommendations(user_id):
    query = "SELECT COUNT(*) AS total FROM recommendations WHERE user_id = %s"
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, (int(user_id),))
            row = cursor.fetchone()
            return int(row["total"]) if row else 0
        finally:
            cursor.close()


def delete_recommendation(rec_id, user_id):
    query = "DELETE FROM recommendations WHERE id = %s AND user_id = %s"
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (int(rec_id), int(user_id)))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            cursor.close()


def get_admin_statistics():
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT COUNT(*) AS total_users FROM users")
            total_users = int(cursor.fetchone()["total_users"])

            cursor.execute("SELECT COUNT(*) AS total_recommendations FROM recommendations")
            total_recommendations = int(cursor.fetchone()["total_recommendations"])

            cursor.execute(
                "SELECT predicted_crop AS crop, COUNT(*) AS total, "
                "ROUND(AVG(confidence) * 100, 2) AS avg_confidence_percent "
                "FROM recommendations "
                "GROUP BY predicted_crop "
                "ORDER BY total DESC, crop ASC "
                "LIMIT 10"
            )
            top_crops = [
                {
                    "crop": row["crop"],
                    "count": int(row["total"]),
                    "avg_confidence_percent": float(row["avg_confidence_percent"] or 0),
                }
                for row in cursor.fetchall()
            ]

            cursor.execute(
                "SELECT r.id, r.predicted_crop, r.confidence, r.n, r.p, r.k, "
                "r.temperature, r.humidity, r.ph, r.rainfall, r.created_at, "
                "u.full_name, u.email, u.location "
                "FROM recommendations r "
                "INNER JOIN users u ON r.user_id = u.id "
                "ORDER BY r.created_at DESC, r.id DESC "
                "LIMIT 12"
            )
            recent_activity = []
            for row in cursor.fetchall():
                created_at = row.get("created_at")
                confidence = float(row["confidence"])
                recent_activity.append(
                    {
                        "id": int(row["id"]),
                        "user_name": row["full_name"],
                        "user_email": row["email"],
                        "location": row.get("location"),
                        "predicted_crop": row["predicted_crop"],
                        "confidence": confidence,
                        "confidence_percent": round(confidence * 100, 2),
                        "ph": float(row["ph"]),
                        "rainfall": float(row["rainfall"]),
                        "created_at": created_at.isoformat() if hasattr(created_at, "isoformat") else str(created_at),
                    }
                )

            return {
                "total_users": total_users,
                "total_recommendations": total_recommendations,
                "most_recommended_crops": top_crops,
                "recent_activity": recent_activity,
            }
        finally:
            cursor.close()


def save_contact_message(name, email, subject, message):
    query = (
        "INSERT INTO contact_messages (name, email, subject, message) "
        "VALUES (%s, %s, %s, %s)"
    )
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (name, email, subject, message))
            conn.commit()
            return int(cursor.lastrowid)
        finally:
            cursor.close()
