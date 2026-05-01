import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from infrastructure.iot.sensor_simulator import iniciar_simulacion

if __name__ == "__main__":
    try:
        iniciar_simulacion()
    except Exception as e:
        print("[Simulador] Error al iniciar la simulación:")
        traceback.print_exc()
        print("Comprueba que Redis y MongoDB estén en ejecución y que las variables de entorno estén configuradas.")
        sys.exit(1)
