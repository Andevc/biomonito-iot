"""
Servicio de Dominio: GenerarAlerta
Construye la entidad Alerta a partir de una anomalía detectada.
Sin acceso a infraestructura — retorna la entidad lista para persistir.
"""
import uuid
from datetime import datetime
from domain.entities.alerta import Alerta
from domain.entities.medicion import Medicion
from domain.value_objects.nivel_severidad import NivelSeveridad


def generar(
    medicion: Medicion,
    tipo_anomalia: str,
    valor_detectado: float,
    umbral: float,
    severidad: NivelSeveridad,
    sala: str,
) -> Alerta:
    alerta = Alerta(
        alerta_id=str(uuid.uuid4()),
        paciente_id=medicion.paciente_id,
        medicion_id=medicion.medicion_id,
        tipo_anomalia=tipo_anomalia,
        valor_detectado=valor_detectado,
        umbral_esperado=umbral,
        severidad=severidad,
        timestamp=datetime.utcnow(),
        sala=sala,
        estado="generada",
    )
    medicion.marcar_anomala(tipo_anomalia)
    return alerta
