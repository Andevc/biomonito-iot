from enum import Enum


class NivelSeveridad(str, Enum):
    CRITICA = "CRITICA"
    ALTA    = "ALTA"
    MEDIA   = "MEDIA"

    def color_css(self) -> str:
        return {
            "CRITICA": "danger",
            "ALTA":    "warning",
            "MEDIA":   "info",
        }[self.value]
