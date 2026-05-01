from presentation import create_app
from config.settings import settings

app = create_app()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=settings.FLASK_DEBUG,
        threaded=True,      # Necesario para SSE concurrente
        use_reloader=False, # Evita doble arranque del consumer
    )
