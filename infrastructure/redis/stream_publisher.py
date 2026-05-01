"""
Publica eventos MedicionRegistrada en el Redis Stream.
El consumer group los procesa de forma asíncrona.
"""
from infrastructure.redis.connection import get_redis
from config.settings import settings


def publicar_medicion(datos: dict) -> str:
    """
    Publica en biomonitor:stream.
    Redis Streams requiere valores string en el dict.
    Retorna el stream ID asignado por Redis.
    """
    r = get_redis()
    payload = {k: str(v) for k, v in datos.items()}
    stream_id = r.xadd(settings.STREAM_KEY, payload, maxlen=5000, approximate=True)
    return stream_id


def crear_consumer_group() -> None:
    """Crea el consumer group si no existe. Llamar al arrancar."""
    r = get_redis()
    try:
        r.xgroup_create(
            settings.STREAM_KEY,
            settings.STREAM_GROUP,
            id="0",
            mkstream=True,
        )
        print(f"[Redis] Consumer group '{settings.STREAM_GROUP}' creado.")
    except Exception as e:
        if "BUSYGROUP" in str(e):
            pass  # Ya existe, está bien
        else:
            raise
