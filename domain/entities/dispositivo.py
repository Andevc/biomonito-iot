from dataclasses import dataclass
from domain.value_objects.estado_dispositivo import EstadoDispositivo


@dataclass
class Dispositivo:
    """
    Entidad secundaria dentro del PacienteAggregate.
    Identidad: dispositivo_id (MAC o UUID del sensor físico).
    """
    dispositivo_id: str
    tipo: str               # pulsioximetro | termometro | monitor_cardiaco
    modelo: str
    paciente_id: str
    estado: EstadoDispositivo = EstadoDispositivo.ACTIVO

    def activar(self) -> None:
        self.estado = EstadoDispositivo.ACTIVO

    def desactivar(self) -> None:
        self.estado = EstadoDispositivo.INACTIVO

    def to_dict(self) -> dict:
        return {
            "dispositivo_id": self.dispositivo_id,
            "tipo": self.tipo,
            "modelo": self.modelo,
            "paciente_id": self.paciente_id,
            "estado": self.estado.value,
        }
