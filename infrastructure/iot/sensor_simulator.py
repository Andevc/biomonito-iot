"""
Simulador de sensores IoT médicos.
Genera 1 lectura/segundo/paciente y la publica en Redis Stream.
"""
import time
import uuid
import random
from infrastructure.iot.patient_profiles import PERFILES
from infrastructure.iot.data_generator import generar_lectura
from infrastructure.redis.stream_publisher import publicar_medicion, crear_consumer_group
from infrastructure.mongodb.paciente_repository import listar_todos
from config.settings import settings


def iniciar_simulacion() -> None:
    crear_consumer_group()
    hz = settings.SIMULATION_HZ
    intervalo = 1.0 / hz
    # Preferir pacientes reales desde la BD si existen; si no, usar perfiles estáticos
    db_pacientes = listar_todos()
    if db_pacientes:
        perfiles_activos = []
        for p in db_pacientes[:settings.SIMULATION_PATIENTS]:
            dispositivo = None
            if p.get('dispositivos') and len(p.get('dispositivos')) > 0:
                dispositivo = p['dispositivos'][0].get('dispositivo_id')
            else:
                dispositivo = p.get('dispositivos_ids', [None])[0] or f"SENSOR-{p.get('paciente_id', '000') }"

            # Generar un perfil de simulación a partir del documento del paciente.
            perfiles_activos.append({
                'paciente_id': p.get('paciente_id'),
                'nombre': p.get('nombre', ''),
                'sala': p.get('sala', ''),
                'dispositivo_id': dispositivo,
                # Valores base razonables si no están presentes en el documento
                'base_fc': p.get('base_fc', random.randint(65, 90)),
                'std_fc': p.get('std_fc', 5),
                'base_spo2': p.get('base_spo2', round(random.uniform(94.0, 98.0), 1)),
                'std_spo2': p.get('std_spo2', 0.6),
                'base_temp': p.get('base_temp', round(random.uniform(36.5, 37.3), 1)),
                'std_temp': p.get('std_temp', 0.3),
                'base_presion_sistolica': p.get('base_presion_sistolica', random.randint(110, 140)),
                'base_presion_diastolica': p.get('base_presion_diastolica', random.randint(70, 90)),
                'prob_anomalia': p.get('prob_anomalia', 0.03),
                'tipo_anomalia_forzada': p.get('tipo_anomalia_forzada', 'TAQUICARDIA'),
            })
    else:
        perfiles_activos = PERFILES[:settings.SIMULATION_PATIENTS]

    print(f"[Simulador] Iniciando con {len(perfiles_activos)} pacientes a {hz} Hz ...")
    print(f"[Simulador] Ctrl+C para detener.\n")

    try:
        while True:
            inicio = time.time()
            for perfil in perfiles_activos:
                lectura = generar_lectura(perfil)
                lectura["medicion_id"] = str(uuid.uuid4())
                stream_id = publicar_medicion(lectura)
                print(
                    f"  [{lectura['paciente_id']}] "
                    f"FC={lectura['ritmo_cardiaco']} "
                    f"SpO2={lectura['spo2']}% "
                    f"T={lectura['temperatura']}°C  → {stream_id}"
                )
            elapsed = time.time() - inicio
            sleep_time = max(0, intervalo - elapsed)
            time.sleep(sleep_time)
    except KeyboardInterrupt:
        print("\n[Simulador] Detenido.")
