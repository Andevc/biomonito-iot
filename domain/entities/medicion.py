from dataclasses import dataclass
from datetime import datetime
from domain.value_objects.signos_vitales import SignosVitales


@dataclass
class Medicion:
    """
    Entidad — un registro puntual de signos vitales.
    Identidad: medicion_id + dispositivo_id + timestamp.
    """
    medicion_id: str
    dispositivo_id: str
    paciente_id: str
    timestamp: datetime
    signos: SignosVitales
    es_anomala: bool = False
    tipo_anomalia: str | None = None    # TAQUICARDIA | HIPOXEMIA | FIEBRE | ...

    def marcar_anomala(self, tipo: str) -> None:
        self.es_anomala = True
        self.tipo_anomalia = tipo

    def to_dict(self) -> dict:
        return {
            "medicion_id": self.medicion_id,
            "dispositivo_id": self.dispositivo_id,
            "paciente_id": self.paciente_id,
            "timestamp": self.timestamp.isoformat(),
            "signos": self.signos.to_dict(),
            "es_anomala": self.es_anomala,
            "tipo_anomalia": self.tipo_anomalia,
        }
