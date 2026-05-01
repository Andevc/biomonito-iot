"""
Consume eventos del Redis Stream y dispara el pipeline de análisis DDD.
Corre en un thread separado (start_consumer.py).
"""
import time
import socket
from infrastructure.redis.connection import get_redis
from infrastructure.redis.stream_publisher import crear_consumer_group
from config.settings import settings

# Importamos el caso de uso de aplicación
from application.use_cases.registrar_medicion import ejecutar as registrar


CONSUMER_NAME = f"consumer-{socket.gethostname()}"


def iniciar_consumer() -> None:
    crear_consumer_group()
    r = get_redis()
    print(f"[Consumer] Escuchando stream '{settings.STREAM_KEY}' ...")

    while True:
        try:
            mensajes = r.xreadgroup(
                groupname=settings.STREAM_GROUP,
                consumername=CONSUMER_NAME,
                streams={settings.STREAM_KEY: ">"},
                count=10,
                block=1000,         # espera 1 segundo si no hay mensajes
            )
            if not mensajes:
                continue

            for _stream_name, entries in mensajes:
                for entry_id, datos in entries:
                    try:
                        registrar(datos)
                        r.xack(settings.STREAM_KEY, settings.STREAM_GROUP, entry_id)
                    except Exception as e:
                        print(f"[Consumer] Error procesando {entry_id}: {e}")

        except KeyboardInterrupt:
            print("[Consumer] Detenido.")
            break
        except Exception as e:
            print(f"[Consumer] Error de conexión: {e}")
            time.sleep(2)
