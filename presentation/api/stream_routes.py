"""
Server-Sent Events (SSE): Flask escucha Redis Pub/Sub
y hace streaming de datos al browser sin polling.
"""
import json
import time
from flask import Blueprint, Response, stream_with_context
from infrastructure.redis.connection import get_redis

bp = Blueprint("stream", __name__)


def _sse_format(data: dict, event: str = "message") -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def _generar_stream(canales: list[str]):
    r = get_redis()
    pubsub = r.pubsub()
    pubsub.subscribe(*canales)

    # Heartbeat inicial para que el browser confirme conexión
    yield _sse_format({"tipo": "conexion", "mensaje": "SSE conectado"}, "heartbeat")

    ultimo_heartbeat = time.time()

    try:
        while True:
            mensaje = pubsub.get_message(timeout=1.0)
            if mensaje and mensaje["type"] == "message":
                try:
                    datos = json.loads(mensaje["data"])
                    canal = mensaje["channel"]
                    evento = "alerta" if "alerta" in canal.lower() else "medicion"
                    yield _sse_format(datos, evento)
                except (json.JSONDecodeError, KeyError):
                    pass

            # Heartbeat cada 15s para mantener conexión viva
            if time.time() - ultimo_heartbeat > 15:
                yield _sse_format({"tipo": "ping"}, "heartbeat")
                ultimo_heartbeat = time.time()
    except GeneratorExit:
        pubsub.unsubscribe()
        pubsub.close()


@bp.route("/api/stream/live")
def stream_live():
    """SSE: mediciones en vivo de todos los pacientes."""
    canales = ["dashboard:live", "dashboard:alertas"]
    return Response(
        stream_with_context(_generar_stream(canales)),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )


@bp.route("/api/stream/sala/<sala>")
def stream_sala(sala: str):
    """SSE: alertas de una sala específica."""
    canal = f"alertas:{sala}"
    return Response(
        stream_with_context(_generar_stream([canal])),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
