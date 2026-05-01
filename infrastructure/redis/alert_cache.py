"""
Caché de alertas activas en Redis.
Double-write pattern: MongoDB (persistencia) + Redis (acceso inmediato).
TTL: 1 hora por alerta (se renueva si hay nueva anomalía).
"""
import json
from infrastructure.redis.connection import get_redis
from domain.entities.alerta import Alerta

ALERT_TTL = 3600        # 1 hora en segundos
PREFIX = "alerta:"


def guardar(alerta: Alerta) -> None:
    r = get_redis()
    key = f"{PREFIX}{alerta.alerta_id}"
    r.setex(key, ALERT_TTL, json.dumps(alerta.to_dict(), ensure_ascii=False))


def obtener(alerta_id: str) -> dict | None:
    r = get_redis()
    raw = r.get(f"{PREFIX}{alerta_id}")
    return json.loads(raw) if raw else None


def listar_activas() -> list[dict]:
    r = get_redis()
    keys = r.keys(f"{PREFIX}*")
    if not keys:
        return []
    valores = r.mget(keys)
    return [json.loads(v) for v in valores if v]


def eliminar(alerta_id: str) -> None:
    get_redis().delete(f"{PREFIX}{alerta_id}")


def conteo() -> int:
    return len(get_redis().keys(f"{PREFIX}*"))
