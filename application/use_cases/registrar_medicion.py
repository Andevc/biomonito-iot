"""
Caso de uso: RegistrarMedicion
Orquesta: guardar medición → analizar → generar alertas → publicar eventos.
Este es el núcleo del pipeline de tiempo real.
"""
import uuid
from datetime import datetime

from domain.entities.medicion import Medicion
from domain.value_objects.signos_vitales import SignosVitales
from domain.services import analizar_signos_vitales, generar_alerta as svc_alerta
from domain.events.eventos import MedicionRegistrada, AnomaliaDetectada, AlertaGenerada

from infrastructure.mongodb import medicion_repository, alerta_repository
from infrastructure.redis import pubsub_publisher, alert_cache
from infrastructure.redis.pubsub_publisher import publicar_json


def ejecutar(datos: dict) -> None:
    """
    Punto de entrada del consumer. Recibe el dict del Redis Stream.
    Todos los valores vienen como strings desde Redis — se parsean aquí.
    """
    # 1. Reconstruir entidad Medicion desde el stream
    signos = SignosVitales(
        ritmo_cardiaco=int(datos["ritmo_cardiaco"]),
        spo2=float(datos["spo2"]),
        temperatura=float(datos["temperatura"]),
    )
    medicion = Medicion(
        medicion_id=datos.get("medicion_id", str(uuid.uuid4())),
        dispositivo_id=datos["dispositivo_id"],
        paciente_id=datos["paciente_id"],
        timestamp=datetime.fromisoformat(datos["timestamp"]),
        signos=signos,
    )
    sala = datos.get("sala", "UCI-General")

    # 2. Persistir medición en MongoDB
    medicion_repository.insertar(medicion)

    # 3. Publicar evento MedicionRegistrada (para SSE del dashboard)
    evento_medicion = MedicionRegistrada(
        medicion_id=medicion.medicion_id,
        paciente_id=medicion.paciente_id,
        dispositivo_id=medicion.dispositivo_id,
        timestamp=medicion.timestamp,
        ritmo_cardiaco=signos.ritmo_cardiaco,
        spo2=signos.spo2,
        temperatura=signos.temperatura,
    )
    publicar_json("dashboard:live", evento_medicion.to_dict())

    # 4. Analizar signos vitales (servicio de dominio puro)
    anomalias = analizar_signos_vitales.analizar(signos)
    if not anomalias:
        return

    # 5. Para cada anomalía: generar alerta, persistir y publicar
    for anomalia in anomalias:
        # Servicio de dominio: construir entidad Alerta
        alerta = svc_alerta.generar(
            medicion=medicion,
            tipo_anomalia=anomalia["tipo"],
            valor_detectado=anomalia["valor"],
            umbral=anomalia["umbral"],
            severidad=anomalia["severidad"],
            sala=sala,
        )

        # Double-write: MongoDB + Redis cache
        alerta_repository.insertar(alerta)
        alert_cache.guardar(alerta)

        # Publicar en canal de la sala (Pub/Sub) → SSE → browser
        pubsub_publisher.publicar_alerta(alerta)

        # Publicar evento AlertaGenerada en canal global del dashboard
        evento_alerta = AlertaGenerada(
            alerta_id=alerta.alerta_id,
            paciente_id=alerta.paciente_id,
            tipo_anomalia=alerta.tipo_anomalia,
            severidad=alerta.severidad.value,
            sala=sala,
            timestamp=alerta.timestamp,
        )
        publicar_json("dashboard:alertas", evento_alerta.to_dict())

        print(
            f"  [ALERTA {alerta.severidad.value}] "
            f"{alerta.paciente_id} → {alerta.tipo_anomalia} "
            f"({alerta.valor_detectado})"
        )
