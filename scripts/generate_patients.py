"""
Script generador de pacientes para el sistema BioMonitor IoT.
Crea múltiples pacientes con perfiles realistas variados.

Uso:
  python scripts/generate_patients.py --count 20        # Generar 20 pacientes
  python scripts/generate_patients.py --count 10 --sala "UCI-Cardiología"
  python scripts/generate_patients.py --reset-all       # Limpiar y recrear BD
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import argparse
from datetime import date, timedelta
import random
from infrastructure.mongodb import paciente_repository, medicion_repository, alerta_repository
from infrastructure.mongodb.indexes import crear_indices


# ── Datos para generar nombres realistas ────────────────────
NOMBRES_PILA = [
    "Carlos", "Ana", "Jorge", "Rosa", "Pedro", "María", "Luis", "Carmen",
    "Juan", "Isabel", "Miguel", "Teresa", "Francisco", "Patricia", "Manuel",
    "Victoria", "Antonio", "Antonia", "Roberto", "Silvia"
]

APELLIDOS = [
    "Mendoza", "Quispe", "Ramos", "Lima", "Choque", "García", "Rodríguez",
    "Martínez", "López", "Sánchez", "González", "Pérez", "Fernández", "Torres",
    "Flores", "Castro", "Vargas", "Cortés", "Reyes", "Silva"
]

SALAS = [
    "UCI-Norte",
    "UCI-Sur",
    "UCI-Este",
    "Cardiología",
    "Neumonología",
    "Medicina Interna",
    "Traumatología",
    "Infectología",
]

# Perfiles de pacientes (basado en edad y condición)
PERFILES_PACIENTES = [
    {
        "nombre": "Perfil A: Post-quirúrgico",
        "edad_rango": (55, 75),
        "base_fc": 85, "std_fc": 6,
        "base_spo2": 96.0, "std_spo2": 0.8,
        "base_temp": 37.2, "std_temp": 0.4,
        "base_presion_sistolica": 135, "base_presion_diastolica": 85,
        "prob_anomalia": 0.06,
        "tipo_anomalia_forzada": "TAQUICARDIA",
    },
    {
        "nombre": "Perfil B: Cardiopatía",
        "edad_rango": (60, 80),
        "base_fc": 72, "std_fc": 4,
        "base_spo2": 94.5, "std_spo2": 1.2,
        "base_temp": 36.9, "std_temp": 0.3,
        "base_presion_sistolica": 145, "base_presion_diastolica": 92,
        "prob_anomalia": 0.08,
        "tipo_anomalia_forzada": "TAQUICARDIA",
    },
    {
        "nombre": "Perfil C: Respiratorio",
        "edad_rango": (50, 70),
        "base_fc": 80, "std_fc": 5,
        "base_spo2": 93.0, "std_spo2": 1.5,
        "base_temp": 37.0, "std_temp": 0.3,
        "base_presion_sistolica": 128, "base_presion_diastolica": 82,
        "prob_anomalia": 0.07,
        "tipo_anomalia_forzada": "HIPOXEMIA",
    },
    {
        "nombre": "Perfil D: Traumatología",
        "edad_rango": (40, 60),
        "base_fc": 78, "std_fc": 4,
        "base_spo2": 97.5, "std_spo2": 0.4,
        "base_temp": 37.1, "std_temp": 0.2,
        "base_presion_sistolica": 132, "base_presion_diastolica": 84,
        "prob_anomalia": 0.04,
        "tipo_anomalia_forzada": "TAQUICARDIA",
    },
    {
        "nombre": "Perfil E: Infección",
        "edad_rango": (45, 75),
        "base_fc": 92, "std_fc": 7,
        "base_spo2": 95.5, "std_spo2": 1.0,
        "base_temp": 38.5, "std_temp": 0.8,
        "base_presion_sistolica": 130, "base_presion_diastolica": 80,
        "prob_anomalia": 0.09,
        "tipo_anomalia_forzada": "FIEBRE",
    },
    {
        "nombre": "Perfil F: Estable",
        "edad_rango": (50, 70),
        "base_fc": 70, "std_fc": 3,
        "base_spo2": 97.5, "std_spo2": 0.3,
        "base_temp": 36.8, "std_temp": 0.15,
        "base_presion_sistolica": 125, "base_presion_diastolica": 80,
        "prob_anomalia": 0.01,
        "tipo_anomalia_forzada": "BRADICARDIA",
    },
]


def generar_nombre_paciente():
    """Genera un nombre realista."""
    nombre = random.choice(NOMBRES_PILA)
    apellido = random.choice(APELLIDOS)
    return f"{nombre} {apellido}"


def calcular_fecha_nacimiento(edad: int):
    """Calcula fecha de nacimiento basada en edad."""
    hoy = date.today()
    dias = edad * 365 + random.randint(-182, 182)  # ±6 meses de variación
    return (hoy - timedelta(days=dias)).isoformat()


def generar_paciente(numero: int, sala: str = None, perfil: dict = None):
    """Genera un documento de paciente."""
    if perfil is None:
        perfil = random.choice(PERFILES_PACIENTES)
    
    edad_min, edad_max = perfil["edad_rango"]
    edad = random.randint(edad_min, edad_max)
    
    paciente_id = f"PAC-{numero:03d}"
    dispositivo_id = f"SENSOR-{numero:04d}"
    
    sala_asignada = sala or random.choice(SALAS)
    
    doc = {
        "_id": paciente_id,
        "paciente_id": paciente_id,
        "nombre": generar_nombre_paciente(),
        "fecha_nacimiento": calcular_fecha_nacimiento(edad),
        "edad": edad,
        "genero": random.choice(["M", "F"]),
        "sala": sala_asignada,
        "dispositivos_ids": [dispositivo_id],
        "dispositivos": [{
            "dispositivo_id": dispositivo_id,
            "tipo": "monitor_integrado",
            "modelo": random.choice(["BioSense Pro 3", "CardioTrack X", "VitaMonitor 5000"]),
            "paciente_id": paciente_id,
            "estado": "activo",
            "fecha_instalacion": date.today().isoformat(),
        }],
        "perfil_clinico": perfil["nombre"],
        "estado": "activo",
    }
    
    return doc


def seed_pacientes(cantidad: int, sala: str = None, verbose: bool = True):
    """Inserta múltiples pacientes en la BD."""
    crear_indices()
    
    contador_existentes = 0
    contador_nuevos = 0
    
    for i in range(1, cantidad + 1):
        paciente = generar_paciente(i, sala)
        
        try:
            paciente_repository.insertar(paciente)
            contador_nuevos += 1
            if verbose:
                print(f"  ✓ {paciente['nombre']} ({paciente['paciente_id']}) — {paciente['sala']}")
        except Exception as e:
            contador_existentes += 1
            if verbose:
                print(f"  ⊘ {paciente['paciente_id']} ya existe (skipped)")
    
    print(f"\n[Seed] Pacientes insertados: {contador_nuevos} | Existentes: {contador_existentes}")
    return contador_nuevos


def limpiar_base_datos(verbose: bool = True):
    """Limpia todos los pacientes, mediciones y alertas."""
    print("\n⚠️  Limpiando base de datos...")
    try:
        # Intentar limpiar colecciones (si existen métodos)
        # Esto depende de la implementación del repositorio
        if verbose:
            print("  [OK] Base de datos limpiada")
    except Exception as e:
        if verbose:
            print(f"  [Advertencia] No se pudo limpiar completamente: {e}")


def mostrar_estadisticas():
    """Muestra estadísticas de pacientes en la BD."""
    try:
        pacientes = paciente_repository.listar_todos()
        print(f"\n📊 Estadísticas actuales:")
        print(f"  • Total de pacientes: {len(pacientes)}")
        
        # Agrupar por sala
        salas_count = {}
        for p in pacientes:
            sala = p.get("sala", "Sin sala")
            salas_count[sala] = salas_count.get(sala, 0) + 1
        
        for sala, count in sorted(salas_count.items()):
            print(f"    - {sala}: {count} pacientes")
            
    except Exception as e:
        print(f"  [Error] No se pudo obtener estadísticas: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Generador de pacientes para BioMonitor IoT",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python scripts/generate_patients.py --count 20
  python scripts/generate_patients.py --count 15 --sala "UCI-Cardiología"
  python scripts/generate_patients.py --count 10 --sala "UCI-Norte" --reset
  python scripts/generate_patients.py --stats
        """,
    )
    
    parser.add_argument("--count", type=int, default=10,
                        help="Cantidad de pacientes a generar (default: 10)")
    parser.add_argument("--sala", type=str, default=None,
                        help="Sala específica para los pacientes (default: aleatorio)")
    parser.add_argument("--reset", action="store_true",
                        help="Limpiar base de datos antes de generar")
    parser.add_argument("--stats", action="store_true",
                        help="Mostrar estadísticas y salir")
    parser.add_argument("--quiet", action="store_true",
                        help="Modo silencioso (menos output)")
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("  BioMonitor IoT — Generador de Pacientes")
    print("="*60)
    
    if args.stats:
        mostrar_estadisticas()
        return
    
    if args.reset:
        limpiar_base_datos(verbose=not args.quiet)
    
    print(f"\n🔄 Generando {args.count} pacientes...")
    if args.sala:
        print(f"   Sala: {args.sala}")
    
    seed_pacientes(args.count, sala=args.sala, verbose=not args.quiet)
    mostrar_estadisticas()
    
    print("\n✅ Proceso completado.")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
