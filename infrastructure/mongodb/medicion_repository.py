from datetime import datetime, timedelta
from domain.entities.medicion import Medicion
from infrastructure.mongodb.connection import get_db


def insertar(medicion: Medicion) -> None:
    db = get_db()
    db.mediciones.insert_one(medicion.to_dict())


def ultimas_por_paciente(paciente_id: str, n: int = 60) -> list[dict]:
    db = get_db()
    cursor = (
        db.mediciones
        .find({"paciente_id": paciente_id}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(n)
    )
    return list(cursor)


def resumen_por_paciente(paciente_id: str, ventana_segundos: int = 60) -> dict:
    """Pipeline de agregación: promedio de signos en la ventana de tiempo."""
    db = get_db()
    desde = datetime.utcnow() - timedelta(seconds=ventana_segundos)
    pipeline = [
        {"$match": {
            "paciente_id": paciente_id,
            "timestamp": {"$gte": desde.isoformat()}
        }},
        {"$group": {
            "_id": "$paciente_id",
            "avg_fc":    {"$avg": "$signos.ritmo_cardiaco"},
            "avg_spo2":  {"$avg": "$signos.spo2"},
            "avg_temp":  {"$avg": "$signos.temperatura"},
            "total":     {"$sum": 1},
            "anomalas":  {"$sum": {"$cond": ["$es_anomala", 1, 0]}},
        }},
    ]
    result = list(db.mediciones.aggregate(pipeline))
    if not result:
        return {}
    r = result[0]
    return {
        "paciente_id": paciente_id,
        "avg_fc":   round(r.get("avg_fc", 0), 1),
        "avg_spo2": round(r.get("avg_spo2", 0), 1),
        "avg_temp": round(r.get("avg_temp", 0), 1),
        "total":    r.get("total", 0),
        "anomalas": r.get("anomalas", 0),
    }


def conteo_total() -> int:
    return get_db().mediciones.count_documents({})


def serie_tiempo_paciente(paciente_id: str, ultimos_n: int = 60) -> dict:
    """Retorna listas paralelas de timestamps y valores para Chart.js."""
    registros = ultimas_por_paciente(paciente_id, ultimos_n)
    registros.reverse()
    return {
        "labels":    [r["timestamp"][-8:] for r in registros],  # HH:MM:SS
        "fc":        [r["signos"]["ritmo_cardiaco"] for r in registros],
        "spo2":      [r["signos"]["spo2"] for r in registros],
        "temp":      [r["signos"]["temperatura"] for r in registros],
        "presion_sistolica": [r["signos"].get("presion_sistolica", 120) for r in registros],
        "presion_diastolica": [r["signos"].get("presion_diastolica", 80) for r in registros],
        "anomalas":  [r["es_anomala"] for r in registros],
    }
