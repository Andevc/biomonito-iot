"""
Umbrales clínicos normales para adultos en UCI.
Fuente: estándares clínicos generales (adaptados para demo).
"""

UMBRALES = {
    "ritmo_cardiaco": {
        "min": 50,
        "max": 120,
        "unidad": "lpm",
        "descripcion": "Frecuencia cardíaca"
    },
    "spo2": {
        "min": 90.0,
        "max": 100.0,
        "unidad": "%",
        "descripcion": "Saturación de oxígeno en sangre"
    },
    "temperatura": {
        "min": 36.0,
        "max": 38.5,
        "unidad": "°C",
        "descripcion": "Temperatura corporal"
    }
}

TIPOS_ANOMALIA = {
    "TAQUICARDIA":  "FC superior al umbral máximo (>120 lpm)",
    "BRADICARDIA":  "FC inferior al umbral mínimo (<50 lpm)",
    "HIPOXEMIA":    "SpO2 inferior al umbral mínimo (<90%)",
    "FIEBRE":       "Temperatura superior al umbral máximo (>38.5°C)",
    "HIPOTERMIA":   "Temperatura inferior al umbral mínimo (<36°C)",
}
