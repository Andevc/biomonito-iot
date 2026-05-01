from flask import Flask
from flask_cors import CORS
from config.settings import settings
from infrastructure.mongodb.indexes import crear_indices


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = settings.FLASK_SECRET
    CORS(app)

    # Registrar blueprints
    from presentation.api.dashboard_routes import bp as dashboard_bp
    from presentation.api.alertas_routes import bp as alertas_bp
    from presentation.api.stream_routes import bp as stream_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(alertas_bp)
    app.register_blueprint(stream_bp)

    # Crear índices MongoDB al arrancar
    with app.app_context():
        try:
            crear_indices()
        except Exception as e:
            print(f"[Warning] No se pudieron crear índices: {e}")

    return app
