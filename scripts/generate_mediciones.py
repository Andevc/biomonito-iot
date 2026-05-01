"""
Script para generar mediciones de prueba para pacientes.
Crea lecturas históricas realistas para llenar el sistema con datos.

Uso:
  python scripts/generate_mediciones.py --count 100           # 100 mediciones por paciente
  python scripts/generate_mediciones.py --paciente PAC-001    # Solo un paciente
  python scripts/generate_mediciones.py --count 200 --quiet
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import argparse
from datetime import datetime, timedelta
import random
import uuid

from infrastructure.mongodb import paciente_repository, medicion_repository
from infrastructure.iot.data_generator import generar_lectura


def generar_perfil_mediciones(paciente_id: str, dispositivo_id: str, sala: str):
    """Genera un perfil base para mediciones de un paciente."""
    return {
        "paciente_id": paciente_id,
        "dispositivo_id": dispositivo_id,
        "sala": sala,
        "base_fc": random.randint(60, 95),
        "std_fc": random.uniform(2, 8),
        "base_spo2": random.uniform(94.0, 98.0),
        "std_spo2": random.uniform(0.3, 1.2),
        "base_temp": random.uniform(36.5, 37.5),
        "std_temp": random.uniform(0.1, 0.5),
        "base_presion_sistolica": random.randint(115, 140),
        "base_presion_diastolica": random.randint(70, 90),
        "prob_anomalia": random.uniform(0.01, 0.08),
        "tipo_anomalia_forzada": random.choice(["TAQUICARDIA", "BRADICARDIA", "HIPOXEMIA", "FIEBRE"]),
    }


def crear_medicion(perfil: dict, timestamp_override: datetime = None):
    """Crea una medición basada en el perfil."""
    lectura = generar_lectura(perfil)
    
    if timestamp_override is None:
        # Timestamp realista en los últimos 60 segundos
        timestamp = datetime.utcnow() - timedelta(seconds=random.randint(0, 60))
    else:
        timestamp = timestamp_override
    
    doc = {
        "medicion_id": str(uuid.uuid4()),
        "dispositivo_id": lectura["dispositivo_id"],
        "paciente_id": lectura["paciente_id"],
        "timestamp": timestamp.isoformat(),
        "signos": {
            "ritmo_cardiaco": lectura["ritmo_cardiaco"],
            "spo2": lectura["spo2"],
            "temperatura": lectura["temperatura"],
            "presion_sistolica": lectura["presion_sistolica"],
            "presion_diastolica": lectura["presion_diastolica"],
        },
        "es_anomala": random.random() < perfil["prob_anomalia"],
        "tipo_anomalia": perfil["tipo_anomalia_forzada"] if random.random() < perfil["prob_anomalia"] else None,
    }
    
    return doc


def generar_serie_mediciones(paciente_id: str, cantidad: int, verbose: bool = True):
    """Genera una serie de mediciones para un paciente."""
    # Obtener datos del paciente
    paciente = paciente_repository.obtener(paciente_id)
    if not paciente:
        if verbose:
            print(f"  ✗ Paciente {paciente_id} no encontrado")
        return 0
    
    dispositivo_id = paciente["dispositivos_ids"][0]
    sala = paciente["sala"]
    
    # Generar perfil
    perfil = generar_perfil_mediciones(paciente_id, dispositivo_id, sala)
    
    contador = 0
    ahora = datetime.utcnow()
    
    try:
        for i in range(cantidad):
            # Distribuir mediciones en los últimos N segundos (simulando series de tiempo)
            segundos_atras = cantidad - i  # Mediciones más antiguas primero
            timestamp = ahora - timedelta(seconds=segundos_atras)
            
            medicion = crear_medicion(perfil, timestamp_override=timestamp)
            medicion_repository.insertar(medicion)
            contador += 1
            
            if verbose and contador % 50 == 0:
                print(f"    {paciente_id}: {contador}/{cantidad} mediciones")
        
        if verbose:
            print(f"  ✓ {paciente_id}: {contador} mediciones generadas")
        
    except Exception as e:
        if verbose:
            print(f"  ✗ Error generando mediciones para {paciente_id}: {e}")
    
    return contador


def generar_mediciones_todos_pacientes(cantidad: int, verbose: bool = True):
    """Genera mediciones para todos los pacientes."""
    pacientes = paciente_repository.listar_todos()
    
    if not pacientes:
        if verbose:
            print("⚠️  No hay pacientes en la base de datos")
        return 0
    
    total_generadas = 0
    
    if verbose:
        print(f"\n🔄 Generando {cantidad} mediciones por paciente...")
        print(f"   Total de pacientes: {len(pacientes)}\n")
    
    for i, paciente in enumerate(pacientes, 1):
        paciente_id = paciente["paciente_id"]
        generadas = generar_serie_mediciones(paciente_id, cantidad, verbose=verbose)
        total_generadas += generadas
    
    return total_generadas


def main():
    parser = argparse.ArgumentParser(
        description="Generador de mediciones para BioMonitor IoT",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python scripts/generate_mediciones.py --count 100
  python scripts/generate_mediciones.py --count 50 --paciente PAC-001
  python scripts/generate_mediciones.py --count 200 --quiet
        """,
    )
    
    parser.add_argument("--count", type=int, default=60,
                        help="Cantidad de mediciones por paciente (default: 60)")
    parser.add_argument("--paciente", type=str, default=None,
                        help="ID de paciente específico (default: todos)")
    parser.add_argument("--quiet", action="store_true",
                        help="Modo silencioso")
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("  BioMonitor IoT — Generador de Mediciones")
    print("="*60)
    
    if args.paciente:
        total = generar_serie_mediciones(args.paciente, args.count, verbose=not args.quiet)
    else:
        total = generar_mediciones_todos_pacientes(args.count, verbose=not args.quiet)
    
    print(f"\n✅ Total de mediciones generadas: {total}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
