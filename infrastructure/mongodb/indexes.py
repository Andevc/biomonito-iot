"""
Crea índices en MongoDB al arrancar la aplicación.
- TTL de 24h en mediciones (purga automática)
- Índice compuesto para consultas frecuentes del dashboard
"""
from pymongo import ASCENDING, DESCENDING
from infrastructure.mongodb.connection import get_db


def crear_indices() -> None:
    db = get_db()

    # Mediciones: TTL 24 horas + índices de consulta
    db.mediciones.create_index(
        [("timestamp", ASCENDING)],
        expireAfterSeconds=86400,
        name="ttl_mediciones_24h"
    )
    db.mediciones.create_index(
        [("paciente_id", ASCENDING), ("timestamp", DESCENDING)],
        name="idx_paciente_timestamp"
    )
    db.mediciones.create_index(
        [("es_anomala", ASCENDING), ("timestamp", DESCENDING)],
        name="idx_anomalas_timestamp"
    )

    # Alertas: índice por estado y sala para el dashboard
    db.alertas.create_index(
        [("estado", ASCENDING), ("timestamp", DESCENDING)],
        name="idx_alertas_estado"
    )
    db.alertas.create_index(
        [("paciente_id", ASCENDING), ("estado", ASCENDING)],
        name="idx_alertas_paciente"
    )

    print("[MongoDB] Índices creados correctamente.")
