from collections import defaultdict
from datetime import datetime, timedelta

from flask import Blueprint, render_template, jsonify, request
from application.use_cases.obtener_dashboard import resumen_global, datos_paciente
from infrastructure.mongodb import alerta_repository, paciente_repository
from infrastructure.mongodb import medicion_repository

bp = Blueprint("dashboard", __name__)


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _nivel_riesgo(alertas: list[dict]) -> str:
    orden = {"CRITICA": 3, "ALTA": 2, "MEDIA": 1}
    if not alertas:
        return "estable"
    return max(alertas, key=lambda a: orden.get(a.get("severidad"), 0)).get("severidad", "estable").lower()


def _clasificar_edad(minutos: float) -> str:
    if minutos >= 10:
        return "escalada"
    if minutos >= 5:
        return "pendiente"
    return "reciente"


@bp.route("/")
def index():
    return render_template("dashboard.html")


@bp.route("/pacientes")
def vista_pacientes():
    return render_template("pacientes.html")


@bp.route("/alertas")
def vista_alertas():
    return render_template("alertas.html")


@bp.route("/pacientes/<paciente_id>")
def vista_detalle_paciente(paciente_id: str):
    return render_template("paciente_detalle.html", paciente_id=paciente_id)


@bp.route("/unidades")
def vista_unidades():
    return render_template("unidades.html")


@bp.route("/episodios")
def vista_episodios():
    return render_template("episodios.html")


@bp.route("/notificaciones")
def vista_notificaciones():
    return render_template("notificaciones.html")


# --- API REST ---

@bp.route("/api/dashboard")
def api_dashboard():
    return jsonify(resumen_global())


@bp.route("/api/pacientes")
def api_pacientes():
    pacientes = paciente_repository.listar_todos()
    # Enriquecer con última medición y alertas activas
    alertas_activas = alerta_repository.listar_activas()
    alertas_por_pac = {}
    for a in alertas_activas:
        alertas_por_pac.setdefault(a["paciente_id"], []).append(a)

    for p in pacientes:
        pid = p["paciente_id"]
        p["alertas_activas"] = alertas_por_pac.get(pid, [])
        p["tiene_alerta"] = pid in alertas_por_pac

    return jsonify(pacientes)


@bp.route("/api/pacientes/<paciente_id>/datos")
def api_datos_paciente(paciente_id: str):
    return jsonify(datos_paciente(paciente_id))


@bp.route("/api/pacientes/<paciente_id>/detalle")
def api_detalle_paciente(paciente_id: str):
    paciente = paciente_repository.obtener(paciente_id)
    if not paciente:
        return jsonify({"ok": False, "mensaje": "Paciente no encontrado."}), 404

    resumen = medicion_repository.resumen_por_paciente(paciente_id)
    serie = medicion_repository.serie_tiempo_paciente(paciente_id, ultimos_n=20)
    mediciones = medicion_repository.ultimas_por_paciente(paciente_id, n=12)
    alertas = [a for a in alerta_repository.listar_todas(limite=200) if a["paciente_id"] == paciente_id]

    timeline = []
    for m in mediciones:
        timeline.append({
            "tipo": "medicion",
            "timestamp": m.get("timestamp"),
            "titulo": "Medicion registrada",
            "detalle": f'FC {m["signos"]["ritmo_cardiaco"]} lpm | SpO2 {m["signos"]["spo2"]}% | Temp {m["signos"]["temperatura"]} C',
        })
    for a in alertas:
        timeline.append({
            "tipo": "alerta",
            "timestamp": a.get("timestamp"),
            "titulo": f'ALERTA {a.get("tipo_anomalia", "")}',
            "detalle": f'{a.get("valor_detectado")} vs umbral {a.get("umbral_esperado")} | {a.get("severidad")}',
            "estado": a.get("estado"),
        })
    timeline.sort(key=lambda item: item.get("timestamp", ""), reverse=True)

    alertas_activas = [a for a in alertas if a.get("estado") in ("generada", "notificada")]
    return jsonify({
        "ok": True,
        "paciente": paciente,
        "resumen": resumen,
        "serie": serie,
        "alertas": alertas,
        "alertas_activas": alertas_activas,
        "timeline": timeline[:20],
    })


@bp.route("/api/unidades/overview")
def api_unidades_overview():
    pacientes = paciente_repository.listar_todos()
    alertas_activas = alerta_repository.listar_activas()

    alertas_por_paciente: dict[str, list[dict]] = defaultdict(list)
    for alerta in alertas_activas:
        alertas_por_paciente[alerta["paciente_id"]].append(alerta)

    salas: dict[str, dict] = {}
    for paciente in pacientes:
        sala = paciente.get("sala") or "Sin sala"
        pid = paciente.get("paciente_id")
        activas = alertas_por_paciente.get(pid, [])
        sala_bucket = salas.setdefault(sala, {
            "sala": sala,
            "total": 0,
            "estables": 0,
            "en_vigilancia": 0,
            "criticos": 0,
            "alertas_activas": 0,
            "pacientes": [],
        })
        sala_bucket["total"] += 1
        sala_bucket["alertas_activas"] += len(activas)
        riesgo = _nivel_riesgo(activas)
        if riesgo == "critica":
            sala_bucket["criticos"] += 1
            estado_visual = "Crítico"
        elif riesgo in {"alta", "media"}:
            sala_bucket["en_vigilancia"] += 1
            estado_visual = "Vigilancia"
        else:
            sala_bucket["estables"] += 1
            estado_visual = "Estable"

        sala_bucket["pacientes"].append({
            "paciente_id": pid,
            "nombre": paciente.get("nombre"),
            "riesgo": riesgo,
            "estado_visual": estado_visual,
            "alertas": len(activas),
        })

    salas_ordenadas = sorted(salas.values(), key=lambda s: (s["criticos"], s["alertas_activas"], s["total"]), reverse=True)
    return jsonify({
        "ok": True,
        "salas": salas_ordenadas,
        "total_pacientes": len(pacientes),
        "total_alertas": len(alertas_activas),
    })


@bp.route("/api/episodios")
def api_episodios():
    alertas = alerta_repository.listar_todas(limite=200)
    episodios_por_paciente: dict[str, dict] = {}

    for alerta in alertas:
        pid = alerta["paciente_id"]
        episodio = episodios_por_paciente.setdefault(pid, {
            "paciente_id": pid,
            "sala": alerta.get("sala", "Sin sala"),
            "total_alertas": 0,
            "criticas": 0,
            "abierto": 0,
            "resuelto": 0,
            "primera": alerta.get("timestamp"),
            "ultima": alerta.get("timestamp"),
            "alertas": [],
        })
        episodio["total_alertas"] += 1
        if alerta.get("severidad") == "CRITICA":
            episodio["criticas"] += 1
        if alerta.get("estado") == "resuelta":
            episodio["resuelto"] += 1
        else:
            episodio["abierto"] += 1

        ts = alerta.get("timestamp") or ""
        if ts and ts < episodio["primera"]:
            episodio["primera"] = ts
        if ts and ts > episodio["ultima"]:
            episodio["ultima"] = ts
        episodio["alertas"].append(alerta)

    episodios = sorted(episodios_por_paciente.values(), key=lambda e: (e["criticas"], e["total_alertas"], e["ultima"]), reverse=True)
    for episodio in episodios:
        episodio["alertas"] = episodio["alertas"][:5]

    recientes = [
        {
            "tipo": "alerta",
            "paciente_id": a["paciente_id"],
            "timestamp": a.get("timestamp"),
            "detalle": f'{a.get("tipo_anomalia")} | {a.get("estado")} | {a.get("severidad")} ',
            "sala": a.get("sala"),
        }
        for a in alertas[:30]
    ]

    return jsonify({"ok": True, "episodios": episodios, "eventos_recientes": recientes})


@bp.route("/api/notificaciones")
def api_notificaciones():
    alertas = alerta_repository.listar_activas()
    ahora = datetime.utcnow()
    pendientes = []
    escaladas = []

    for alerta in alertas:
        ts = _parse_iso(alerta.get("timestamp"))
        minutos = round((ahora - ts).total_seconds() / 60, 1) if ts else None
        item = {
            **alerta,
            "minutos_transcurridos": minutos,
            "clasificacion_edad": _clasificar_edad(minutos or 0),
        }
        if alerta.get("estado") == "generada":
            pendientes.append(item)
        if minutos is not None and (minutos >= 10 or (alerta.get("severidad") == "CRITICA" and minutos >= 5)):
            escaladas.append(item)

    return jsonify({
        "ok": True,
        "pendientes": pendientes,
        "escaladas": escaladas,
        "total_pendientes": len(pendientes),
        "total_escaladas": len(escaladas),
    })
