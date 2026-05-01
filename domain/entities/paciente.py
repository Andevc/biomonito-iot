from dataclasses import dataclass, field
from datetime import date
from typing import List


@dataclass
class Paciente:
    """
    Entidad — identidad única por paciente_id.
    Raíz del PacienteAggregate.
    """
    paciente_id: str
    nombre: str
    fecha_nacimiento: date
    genero: str                         # M / F
    sala: str                           # ej. UCI-Norte
    dispositivos_ids: List[str] = field(default_factory=list)

    def agregar_dispositivo(self, dispositivo_id: str) -> None:
        if dispositivo_id not in self.dispositivos_ids:
            self.dispositivos_ids.append(dispositivo_id)

    def to_dict(self) -> dict:
        return {
            "paciente_id": self.paciente_id,
            "nombre": self.nombre,
            "fecha_nacimiento": self.fecha_nacimiento.isoformat(),
            "genero": self.genero,
            "sala": self.sala,
            "dispositivos_ids": self.dispositivos_ids,
        }
