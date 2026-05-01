from domain.entities.alerta import Alerta
from infrastructure.mongodb.connection import get_db


def insertar(alerta: Alerta) -> None:
    db = get_db()
    db.alertas.insert_one(alerta.to_dict())


def listar_activas() -> list[dict]:
    db = get_db()
    return list(
        db.alertas
        .find({"estado": {"$in": ["generada", "notificada"]}}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(50)
    )


def listar_todas(limite: int = 100) -> list[dict]:
    db = get_db()
    return list(
        db.alertas
        .find({}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(limite)
    )


def actualizar_estado(alerta_id: str, nuevo_estado: str) -> bool:
    db = get_db()
    result = db.alertas.update_one(
        {"alerta_id": alerta_id},
        {"$set": {"estado": nuevo_estado}}
    )
    return result.modified_count > 0


def conteo_activas() -> int:
    return get_db().alertas.count_documents(
        {"estado": {"$in": ["generada", "notificada"]}}
    )


def conteo_criticas() -> int:
    return get_db().alertas.count_documents(
        {"estado": {"$in": ["generada", "notificada"]}, "severidad": "CRITICA"}
    )
