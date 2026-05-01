from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class MedicionRegistrada:
    medicion_id: str
    paciente_id: str
    dispositivo_id: str
    timestamp: datetime
    ritmo_cardiaco: int
    spo2: float
    temperatura: float

    def to_dict(self) -> dict:
        return {
            "evento": "MedicionRegistrada",
            "medicion_id": self.medicion_id,
            "paciente_id": self.paciente_id,
            "dispositivo_id": self.dispositivo_id,
            "timestamp": self.timestamp.isoformat(),
            "ritmo_cardiaco": str(self.ritmo_cardiaco),
            "spo2": str(self.spo2),
            "temperatura": str(self.temperatura),
        }


@dataclass(frozen=True)
class AnomaliaDetectada:
    paciente_id: str
    medicion_id: str
    tipo_anomalia: str
    valor_detectado: float
    umbral: float
    severidad: str
    timestamp: datetime

    def to_dict(self) -> dict:
        return {
            "evento": "AnomaliaDetectada",
            "paciente_id": self.paciente_id,
            "medicion_id": self.medicion_id,
            "tipo_anomalia": self.tipo_anomalia,
            "valor_detectado": str(self.valor_detectado),
            "umbral": str(self.umbral),
            "severidad": self.severidad,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass(frozen=True)
class AlertaGenerada:
    alerta_id: str
    paciente_id: str
    tipo_anomalia: str
    severidad: str
    sala: str
    timestamp: datetime

    def to_dict(self) -> dict:
        return {
            "evento": "AlertaGenerada",
            "alerta_id": self.alerta_id,
            "paciente_id": self.paciente_id,
            "tipo_anomalia": self.tipo_anomalia,
            "severidad": self.severidad,
            "sala": self.sala,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass(frozen=True)
class EstadoPacienteCritico:
    paciente_id: str
    alertas_activas: int
    nivel_riesgo: str           # CRITICO | ALTO
    timestamp: datetime

    def to_dict(self) -> dict:
        return {
            "evento": "EstadoPacienteCritico",
            "paciente_id": self.paciente_id,
            "alertas_activas": str(self.alertas_activas),
            "nivel_riesgo": self.nivel_riesgo,
            "timestamp": self.timestamp.isoformat(),
        }
