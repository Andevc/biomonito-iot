"""
Caso de uso: ObtenerDashboard
Agrega todos los datos necesarios para el dashboard en una sola consulta.
"""
from infrastructure.mongodb import medicion_repository, alerta_repository, paciente_repository
from infrastructure.redis.alert_cache import conteo as conteo_redis


def resumen_global() -> dict:
    pacientes = paciente_repository.listar_todos()
    alertas_activas = alerta_repository.conteo_activas()
    alertas_criticas = alerta_repository.conteo_criticas()
    total_mediciones = medicion_repository.conteo_total()
    alertas_en_cache = conteo_redis()

    return {
        "total_pacientes": len(pacientes),
        "alertas_activas": alertas_activas,
        "alertas_criticas": alertas_criticas,
        "total_mediciones": total_mediciones,
        "alertas_en_cache_redis": alertas_en_cache,
    }


def datos_paciente(paciente_id: str) -> dict:
    serie = medicion_repository.serie_tiempo_paciente(paciente_id, ultimos_n=60)
    resumen = medicion_repository.resumen_por_paciente(paciente_id)
    alertas = alerta_repository.listar_activas()
    alertas_pac = [a for a in alertas if a["paciente_id"] == paciente_id]
    return {
        "serie": serie,
        "resumen": resumen,
        "alertas": alertas_pac,
    }
