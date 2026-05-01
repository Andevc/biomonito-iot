import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from infrastructure.redis.stream_consumer import iniciar_consumer

if __name__ == "__main__":
    try:
        iniciar_consumer()
    except Exception:
        print("[Consumer] Error al iniciar el consumer:")
        traceback.print_exc()
        print("Comprueba que Redis esté en ejecución y que la configuración de conexión sea correcta.")
        sys.exit(1)
