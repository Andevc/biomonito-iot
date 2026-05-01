"""
Publica alertas en canales Redis Pub/Sub por sala.
Canal: alertas:{sala}  (ej. alertas:UCI-Norte)
El dashboard Flask escucha con SSE y reenvía al browser.
"""
import json
from infrastructure.redis.connection import get_redis
from domain.entities.alerta import Alerta


def publicar_alerta(alerta: Alerta) -> int:
    """Retorna el número de suscriptores que recibieron el mensaje."""
    r = get_redis()
    canal = f"alertas:{alerta.sala}"
    payload = json.dumps(alerta.to_dict(), ensure_ascii=False)
    suscriptores = r.publish(canal, payload)
    return suscriptores


def publicar_json(canal: str, datos: dict) -> int:
    r = get_redis()
    return r.publish(canal, json.dumps(datos, ensure_ascii=False))
