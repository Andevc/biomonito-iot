from dataclasses import dataclass


@dataclass(frozen=True)
class SignosVitales:
    """
    Value Object — agrupa las métricas biométricas.
    Inmutable: dos instancias con los mismos valores son iguales.
    """
    ritmo_cardiaco: int      # lpm
    spo2: float              # %
    temperatura: float       # °C
    presion_sistolica: int = 120  # mmHg
    presion_diastolica: int = 80  # mmHg

    def __post_init__(self):
        if not (0 < self.ritmo_cardiaco < 300):
            raise ValueError(f"ritmo_cardiaco inválido: {self.ritmo_cardiaco}")
        if not (0 <= self.spo2 <= 100):
            raise ValueError(f"spo2 inválida: {self.spo2}")
        if not (30 <= self.temperatura <= 45):
            raise ValueError(f"temperatura inválida: {self.temperatura}")
        if not (60 <= self.presion_sistolica <= 200):
            raise ValueError(f"presion_sistolica inválida: {self.presion_sistolica}")
        if not (40 <= self.presion_diastolica <= 130):
            raise ValueError(f"presion_diastolica inválida: {self.presion_diastolica}")

    def to_dict(self) -> dict:
        return {
            "ritmo_cardiaco": self.ritmo_cardiaco,
            "spo2": round(self.spo2, 1),
            "temperatura": round(self.temperatura, 1),
            "presion_sistolica": self.presion_sistolica,
            "presion_diastolica": self.presion_diastolica,
        }
