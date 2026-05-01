"""
Caso de uso: ResolverAlerta
Cambia el estado de una alerta a 'resuelta' en MongoDB y la elimina del caché Redis.
Orquesta: repository → cache → publicar evento de resolución.
"""
from infrastructure.mongodb import alerta_repository
from infrastructure.redis.alert_cache import eliminar as eliminar_cache
from infrastructure.redis.pubsub_publisher import publicar_json
from datetime import datetime


def ejecutar(alerta_id: str) -> dict:
    """
    Retorna dict con resultado de la operación.
    """
    # 1. Actualizar estado en MongoDB
    ok = alerta_repository.actualizar_estado(alerta_id, "resuelta")
    if not ok:
        return {"ok": False, "mensaje": f"Alerta '{alerta_id}' no encontrada en MongoDB."}

    # 2. Eliminar del caché Redis (ya no es alerta activa)
    eliminar_cache(alerta_id)

    # 3. Publicar evento de resolución al dashboard SSE
    publicar_json("dashboard:alertas", {
        "evento": "AlertaResuelta",
        "alerta_id": alerta_id,
        "timestamp": datetime.utcnow().isoformat(),
    })

    return {"ok": True, "mensaje": "Alerta resuelta correctamente."}


def ejecutar_lote(alerta_ids: list[str]) -> dict:
    """Resuelve múltiples alertas de una vez."""
    resultados = {"resueltas": [], "fallidas": []}
    for aid in alerta_ids:
        res = ejecutar(aid)
        if res["ok"]:
            resultados["resueltas"].append(aid)
        else:
            resultados["fallidas"].append(aid)
    return resultados
