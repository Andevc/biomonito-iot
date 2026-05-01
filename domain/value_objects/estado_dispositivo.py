from enum import Enum


class EstadoDispositivo(str, Enum):
    ACTIVO       = "activo"
    INACTIVO     = "inactivo"
    MANTENIMIENTO = "mantenimiento"
