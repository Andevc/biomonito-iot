from dataclasses import dataclass
from datetime import datetime
from domain.value_objects.nivel_severidad import NivelSeveridad


@dataclass
class Alerta:
    """
    Entidad — ciclo de vida: generada → notificada → resuelta.
    """
    alerta_id: str
    paciente_id: str
    medicion_id: str
    tipo_anomalia: str
    valor_detectado: float
    umbral_esperado: float
    severidad: NivelSeveridad
    timestamp: datetime
    sala: str
    estado: str = "generada"            # generada | notificada | resuelta

    def notificar(self) -> None:
        if self.estado == "generada":
            self.estado = "notificada"

    def resolver(self) -> None:
        self.estado = "resuelta"

    def to_dict(self) -> dict:
        return {
            "alerta_id": self.alerta_id,
            "paciente_id": self.paciente_id,
            "medicion_id": self.medicion_id,
            "tipo_anomalia": self.tipo_anomalia,
            "valor_detectado": self.valor_detectado,
            "umbral_esperado": self.umbral_esperado,
            "severidad": self.severidad.value,
            "timestamp": self.timestamp.isoformat(),
            "sala": self.sala,
            "estado": self.estado,
        }
