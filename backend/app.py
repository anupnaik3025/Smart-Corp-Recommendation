from flask import Flask, jsonify
from flask_cors import CORS
import mysql.connector
from backend.config import Config
from backend.routes import (
    admin_bp,
    auth_bp,
    contact_bp,
    crops_bp,
    recommend_bp,
    reports_bp,
    weather_bp,
)
from database.db import check_db_health, init_db_pool
from ml.predict import load_artifacts


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    )

    if not app.config.get("SKIP_DB_POOL_INIT"):
        try:
            init_db_pool(app.config)
        except mysql.connector.Error:
            pass

    try:
        load_artifacts(
            model_path=app.config["MODEL_PATH"],
            encoder_path=app.config["ENCODER_PATH"],
        )
    except FileNotFoundError:
        pass

    app.register_blueprint(auth_bp)
    app.register_blueprint(recommend_bp)
    app.register_blueprint(crops_bp)
    app.register_blueprint(weather_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(contact_bp)

    @app.get("/")
    def root_info():
        return (
            jsonify(
                {
                    "application": "Smart Crop Recommendation System",
                    "brand": "Smart Crop Advisor",
                    "status": "running",
                    "health_endpoint": "/api/health",
                }
            ),
            200,
        )

    @app.get("/api/health")
    def health_check():
        ml_ready = False
        db_ready = False
        try:
            load_artifacts(
                model_path=app.config["MODEL_PATH"],
                encoder_path=app.config["ENCODER_PATH"],
            )
            ml_ready = True
        except Exception:
            ml_ready = False

        try:
            db_ready = check_db_health()
        except Exception:
            db_ready = False

        status_code = 200 if (ml_ready and db_ready) else 503
        return (
            jsonify(
                {
                    "status": "healthy" if status_code == 200 else "degraded",
                    "ml_model_loaded": ml_ready,
                    "database_connected": db_ready,
                }
            ),
            status_code,
        )

    @app.errorhandler(400)
    def handle_400(err):
        return jsonify({"error": "Bad request."}), 400

    @app.errorhandler(404)
    def handle_404(err):
        return jsonify({"error": "Requested resource was not found."}), 404

    @app.errorhandler(405)
    def handle_405(err):
        return jsonify({"error": "HTTP method not allowed on this endpoint."}), 405

    @app.errorhandler(mysql.connector.Error)
    def handle_mysql_error(err):
        return jsonify({"error": "Database connection or query error occurred."}), 503

    @app.errorhandler(Exception)
    def handle_500(err):
        return jsonify({"error": "An unexpected server error occurred."}), 500

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(
        host="127.0.0.1",
        port=application.config["PORT"],
        debug=application.config["FLASK_DEBUG"],
    )
