"""
Aggregate Root: Alerta
Gestiona el ciclo de vida completo: generada → notificada → resuelta.
Bounded Context: Gestión de Alertas.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from domain.entities.alerta import Alerta
from domain.value_objects.nivel_severidad import NivelSeveridad


@dataclass
class AlertaAggregate:
    """
    Raíz del agregado de alertas.
    Encapsula las reglas de transición de estado.
    """
    alerta: Alerta
    historial_estados: List[dict] = field(default_factory=list)

    def __post_init__(self):
        self._registrar_estado("generada")

    # --- Transiciones de estado ---

    def notificar(self) -> None:
        if self.alerta.estado != "generada":
            raise ValueError(
                f"Solo se puede notificar una alerta en estado 'generada'. "
                f"Estado actual: {self.alerta.estado}"
            )
        self.alerta.notificar()
        self._registrar_estado("notificada")

    def resolver(self) -> None:
        if self.alerta.estado == "resuelta":
            raise ValueError("La alerta ya fue resuelta.")
        self.alerta.resolver()
        self._registrar_estado("resuelta")

    def esta_activa(self) -> bool:
        return self.alerta.estado in ("generada", "notificada")

    def es_critica(self) -> bool:
        return self.alerta.severidad == NivelSeveridad.CRITICA

    # --- Serialización ---

    def to_dict(self) -> dict:
        return {
            **self.alerta.to_dict(),
            "historial_estados": self.historial_estados,
        }

    # --- Privado ---

    def _registrar_estado(self, estado: str) -> None:
        self.historial_estados.append({
            "estado": estado,
            "timestamp": datetime.utcnow().isoformat(),
        })
