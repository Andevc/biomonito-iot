"""
Servicio de Dominio: AnalizarSignosVitales
Lógica pura — sin acceso a infraestructura.
Evalúa si los signos vitales están dentro de rangos clínicos.
"""
from domain.value_objects.signos_vitales import SignosVitales
from domain.value_objects.nivel_severidad import NivelSeveridad
from config.umbrales import UMBRALES


def analizar(signos: SignosVitales) -> list[dict]:
    """
    Retorna lista de anomalías encontradas.
    Cada anomalía: {tipo, valor, umbral, severidad}
    Lista vacía = paciente en rango normal.
    """
    anomalias = []

    fc = signos.ritmo_cardiaco
    if fc > UMBRALES["ritmo_cardiaco"]["max"]:
        anomalias.append({
            "tipo": "TAQUICARDIA",
            "valor": fc,
            "umbral": UMBRALES["ritmo_cardiaco"]["max"],
            "severidad": NivelSeveridad.CRITICA if fc > 140 else NivelSeveridad.ALTA,
        })
    elif fc < UMBRALES["ritmo_cardiaco"]["min"]:
        anomalias.append({
            "tipo": "BRADICARDIA",
            "valor": fc,
            "umbral": UMBRALES["ritmo_cardiaco"]["min"],
            "severidad": NivelSeveridad.CRITICA if fc < 40 else NivelSeveridad.ALTA,
        })

    spo2 = signos.spo2
    if spo2 < UMBRALES["spo2"]["min"]:
        anomalias.append({
            "tipo": "HIPOXEMIA",
            "valor": spo2,
            "umbral": UMBRALES["spo2"]["min"],
            "severidad": NivelSeveridad.CRITICA if spo2 < 85 else NivelSeveridad.ALTA,
        })

    temp = signos.temperatura
    if temp > UMBRALES["temperatura"]["max"]:
        anomalias.append({
            "tipo": "FIEBRE",
            "valor": temp,
            "umbral": UMBRALES["temperatura"]["max"],
            "severidad": NivelSeveridad.CRITICA if temp > 39.5 else NivelSeveridad.MEDIA,
        })
    elif temp < UMBRALES["temperatura"]["min"]:
        anomalias.append({
            "tipo": "HIPOTERMIA",
            "valor": temp,
            "umbral": UMBRALES["temperatura"]["min"],
            "severidad": NivelSeveridad.ALTA,
        })

    return anomalias
