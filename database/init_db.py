import os
from pathlib import Path
import mysql.connector
from werkzeug.security import generate_password_hash
from backend.config import Config

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def initialize_database():
    sql_text = SCHEMA_PATH.read_text(encoding="utf-8")
    statements = [stmt.strip() for stmt in sql_text.split(";") if stmt.strip()]

    conn = mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        charset="utf8mb4",
    )
    cursor = conn.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    admin_email = os.getenv("SEED_ADMIN_EMAIL", "").strip().lower()
    admin_password = os.getenv("SEED_ADMIN_PASSWORD", "").strip()
    admin_name = os.getenv("SEED_ADMIN_NAME", "System Administrator").strip()

    if admin_email and admin_password:
        conn = mysql.connector.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset="utf8mb4",
        )
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id FROM users WHERE email = %s LIMIT 1", (admin_email,))
            existing = cursor.fetchone()
            if not existing:
                cursor.execute(
                    "INSERT INTO users (full_name, email, password_hash, role, location, preferred_language) "
                    "VALUES (%s, %s, %s, %s, %s, %s)",
                    (admin_name, admin_email, generate_password_hash(admin_password), "admin", "Headquarters", "en"),
                )
                conn.commit()
                print(f"Seeded admin user: {admin_email}")
        finally:
            cursor.close()
            conn.close()

    print(f"Database '{Config.DB_NAME}' initialized successfully.")


if __name__ == "__main__":
    initialize_database()
