from flask import Blueprint, jsonify, request
from infrastructure.mongodb import alerta_repository
from infrastructure.redis.alert_cache import listar_activas as cache_activas
from application.use_cases.resolver_alerta import ejecutar as resolver, ejecutar_lote

bp = Blueprint("alertas", __name__)


@bp.route("/api/alertas")
def api_alertas():
    estado = request.args.get("estado")
    if estado:
        todas = alerta_repository.listar_todas(limite=200)
        filtradas = [a for a in todas if a["estado"] == estado]
        return jsonify(filtradas)
    return jsonify(alerta_repository.listar_todas())


@bp.route("/api/alertas/activas")
def api_alertas_activas():
    return jsonify(alerta_repository.listar_activas())


@bp.route("/api/alertas/cache")
def api_alertas_cache():
    """Alertas en Redis — acceso sub-milisegundo."""
    return jsonify(cache_activas())


@bp.route("/api/alertas/<alerta_id>/resolver", methods=["PATCH"])
def api_resolver_alerta(alerta_id: str):
    resultado = resolver(alerta_id)
    status = 200 if resultado["ok"] else 404
    return jsonify(resultado), status


@bp.route("/api/alertas/resolver-lote", methods=["PATCH"])
def api_resolver_lote():
    """Resuelve múltiples alertas en una sola petición."""
    body = request.get_json(silent=True) or {}
    ids = body.get("alerta_ids", [])
    if not ids:
        return jsonify({"ok": False, "mensaje": "Se requiere 'alerta_ids'."}), 400
    return jsonify(ejecutar_lote(ids))


@bp.route("/api/alertas/<alerta_id>/notificar", methods=["PATCH"])
def api_notificar_alerta(alerta_id: str):
    ok = alerta_repository.actualizar_estado(alerta_id, "notificada")
    return jsonify({"ok": ok})
