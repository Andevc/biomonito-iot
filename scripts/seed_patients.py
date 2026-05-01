"""
Inserta los 5 pacientes de prueba en MongoDB.
Ejecutar una sola vez antes de la demo: python scripts/seed_patients.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from infrastructure.iot.patient_profiles import PERFILES
from infrastructure.mongodb.paciente_repository import insertar
from infrastructure.mongodb.indexes import crear_indices


def seed():
    crear_indices()
    for p in PERFILES:
        doc = {
            "_id": p["paciente_id"],
            "paciente_id": p["paciente_id"],
            "nombre": p["nombre"],
            "fecha_nacimiento": date(1985, 3, 12).isoformat(),
            "genero": "M",
            "sala": p["sala"],
            "dispositivos_ids": [p["dispositivo_id"]],
            "dispositivos": [{
                "dispositivo_id": p["dispositivo_id"],
                "tipo": "monitor_integrado",
                "modelo": "BioSense Pro 3",
                "paciente_id": p["paciente_id"],
                "estado": "activo",
            }],
        }
        insertar(doc)
        print(f"  [OK] {p['nombre']} ({p['paciente_id']}) — {p['sala']}")
    print("\n[Seed] 5 pacientes insertados correctamente.")


if __name__ == "__main__":
    seed()
