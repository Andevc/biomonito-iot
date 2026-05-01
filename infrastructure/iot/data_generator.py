"""
Genera datos biométricos sintéticos realistas.
- Valores normales: distribución gaussiana alrededor del perfil base
- Picos anómalos: valores fuera de umbral para demostrar detección
"""
import random
import math
from datetime import datetime


def _gaussiana(media: float, std: float) -> float:
    return random.gauss(media, std)


def _pico_taquicardia() -> int:
    return random.randint(122, 160)

def _pico_bradicardia() -> int:
    return random.randint(30, 49)

def _pico_hipoxemia() -> float:
    return round(random.uniform(82.0, 89.9), 1)

def _pico_fiebre() -> float:
    return round(random.uniform(38.6, 40.2), 1)

def _pico_hipotermia() -> float:
    return round(random.uniform(34.0, 35.9), 1)

def _generar_presion(base_sistolica: int, base_diastolica: int, std: float = 3) -> tuple:
    """Genera presión sistólica y diastólica realistas."""
    sistolica = max(60, min(200, int(_gaussiana(base_sistolica, std))))
    diastolica = max(40, min(130, int(_gaussiana(base_diastolica, std))))
    return sistolica, diastolica


GENERADORES_ANOMALIA = {
    "TAQUICARDIA": lambda p: (_pico_taquicardia(), p["base_spo2"], p["base_temp"]),
    "BRADICARDIA": lambda p: (_pico_bradicardia(), p["base_spo2"], p["base_temp"]),
    "HIPOXEMIA":   lambda p: (p["base_fc"],         _pico_hipoxemia(), p["base_temp"]),
    "FIEBRE":      lambda p: (p["base_fc"],         p["base_spo2"],    _pico_fiebre()),
    "HIPOTERMIA":  lambda p: (p["base_fc"],         p["base_spo2"],    _pico_hipotermia()),
}


def generar_lectura(perfil: dict) -> dict:
    """
    Genera una lectura biométrica para un perfil de paciente.
    Con probabilidad prob_anomalia lanza un pico del tipo configurado.
    """
    es_anomalia = random.random() < perfil["prob_anomalia"]

    if es_anomalia:
        tipo = perfil["tipo_anomalia_forzada"]
        fc, spo2, temp = GENERADORES_ANOMALIA[tipo](perfil)
        fc = int(fc)
    else:
        fc   = max(30, int(_gaussiana(perfil["base_fc"],   perfil["std_fc"])))
        spo2 = min(100.0, round(_gaussiana(perfil["base_spo2"], perfil["std_spo2"]), 1))
        temp = round(_gaussiana(perfil["base_temp"], perfil["std_temp"]), 1)

    sistolica, diastolica = _generar_presion(
        perfil.get("base_presion_sistolica", 120),
        perfil.get("base_presion_diastolica", 80)
    )

    return {
        "paciente_id":   perfil["paciente_id"],
        "dispositivo_id": perfil["dispositivo_id"],
        "sala":          perfil["sala"],
        "timestamp":     datetime.utcnow().isoformat(),
        "ritmo_cardiaco": fc,
        "spo2":          spo2,
        "temperatura":   temp,
        "presion_sistolica": sistolica,
        "presion_diastolica": diastolica,
    }
