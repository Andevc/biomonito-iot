from dataclasses import dataclass, field
from typing import List, Optional
from domain.entities.paciente import Paciente
from domain.entities.dispositivo import Dispositivo
from domain.entities.medicion import Medicion
from domain.value_objects.estado_dispositivo import EstadoDispositivo


@dataclass
class PacienteAggregate:
    """
    Aggregate Root: Paciente.
    Toda interacción con Dispositivo y Medicion pasa por aquí.
    Invariante: solo dispositivos activos pueden emitir mediciones.
    """
    paciente: Paciente
    dispositivos: List[Dispositivo] = field(default_factory=list)
    mediciones_recientes: List[Medicion] = field(default_factory=list)
    MAX_MEDICIONES_EN_MEMORIA: int = 60     # ventana de 1 minuto a 1 Hz

    # --- Dispositivos ---
    def agregar_dispositivo(self, dispositivo: Dispositivo) -> None:
        if dispositivo.paciente_id != self.paciente.paciente_id:
            raise ValueError("El dispositivo no pertenece a este paciente.")
        self.dispositivos.append(dispositivo)
        self.paciente.agregar_dispositivo(dispositivo.dispositivo_id)

    def dispositivo_activo(self, dispositivo_id: str) -> Optional[Dispositivo]:
        return next(
            (d for d in self.dispositivos
             if d.dispositivo_id == dispositivo_id
             and d.estado == EstadoDispositivo.ACTIVO),
            None
        )

    # --- Mediciones ---
    def registrar_medicion(self, medicion: Medicion) -> None:
        """Invariante: el dispositivo debe estar activo."""
        if not self.dispositivo_activo(medicion.dispositivo_id):
            raise ValueError(
                f"Dispositivo {medicion.dispositivo_id} no activo para este paciente."
            )
        self.mediciones_recientes.append(medicion)
        if len(self.mediciones_recientes) > self.MAX_MEDICIONES_EN_MEMORIA:
            self.mediciones_recientes.pop(0)

    def ultima_medicion(self) -> Optional[Medicion]:
        return self.mediciones_recientes[-1] if self.mediciones_recientes else None

    # --- Serialización para MongoDB (documento BSON) ---
    def to_mongo_doc(self) -> dict:
        return {
            "_id": self.paciente.paciente_id,
            **self.paciente.to_dict(),
            "dispositivos": [d.to_dict() for d in self.dispositivos],
            "mediciones_recientes": [
                m.to_dict() for m in self.mediciones_recientes[-10:]
            ],
        }
