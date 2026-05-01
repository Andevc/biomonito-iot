# BioMonitor IoT — Sistema de análisis biométrico en tiempo real
**Base de Datos III · INF-262 · UMSA 2026**  
Arquitectura: Domain-Driven Design (DDD) · MongoDB + Redis · Flask

---

## Prerrequisitos
- Python 3.11+
- MongoDB corriendo en `localhost:27017`
- Redis corriendo en `localhost:6379`

## Instalación

```bash
# 1. Clonar o copiar el proyecto
cd biomonitor-iot

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno
cp .env.example .env
# Editar .env si es necesario (valores por defecto funcionan en local)
```

## Arranque (3 terminales)

### Terminal 1 — Seed de pacientes (solo la primera vez)
```bash
python scripts/seed_patients.py
```

### Terminal 2 — Simulador IoT (genera datos a 1 Hz)
```bash
python scripts/start_simulator.py
```

### Terminal 3 — Consumer del stream Redis
```bash
python scripts/start_consumer.py
```

### Terminal 4 — Servidor Flask
```bash
python run.py
```

Abrir navegador en: **http://localhost:5000**

---

## Arquitectura DDD

```
biomonitor-iot/
├── domain/              # Reglas de negocio puras (sin infraestructura)
│   ├── entities/        # Paciente, Dispositivo, Medicion, Alerta
│   ├── value_objects/   # SignosVitales, NivelSeveridad, EstadoDispositivo
│   ├── aggregates/      # PacienteAggregate (Aggregate Root: Paciente)
│   ├── services/        # AnalizarSignosVitales, GenerarAlerta
│   └── events/          # MedicionRegistrada, AnomaliaDetectada, AlertaGenerada
├── infrastructure/      # Implementaciones concretas
│   ├── mongodb/         # Repositorios + índices TTL
│   ├── redis/           # Streams, Pub/Sub, Alert Cache
│   └── iot/             # Simulador de sensores
├── application/         # Casos de uso (orquestación)
│   └── use_cases/       # RegistrarMedicion, ObtenerDashboard
├── presentation/        # Flask API + Templates + Chart.js
│   ├── api/             # Blueprints: dashboard, alertas, SSE stream
│   ├── templates/       # dashboard.html, alertas.html, pacientes.html
│   └── static/js/       # dashboard.js (Chart.js + EventSource SSE)
├── config/              # Settings, umbrales clínicos
└── scripts/             # seed, start_simulator, start_consumer
```

## Flujo de datos

```
Simulador IoT
  → XADD Redis Stream (biomonitor:stream)
    → Consumer group (XREADGROUP)
      → RegistrarMedicion (caso de uso)
        → domain/services/analizar_signos_vitales.py  [lógica pura]
          → MongoDB: insertar Medicion
          → Redis: XADD dashboard:live (SSE al browser)
          [si anomalía]
          → domain/services/generar_alerta.py
            → MongoDB: insertar Alerta          [double-write]
            → Redis: SET alerta:{id} TTL 1h     [double-write]
            → Redis PUBLISH alertas:{sala}      [Pub/Sub → SSE]
              → Browser: Chart.js actualiza gráfica
```

## Umbrales clínicos configurados

| Signo vital | Mínimo | Máximo | Anomalía |
|---|---|---|---|
| Frecuencia cardíaca | 50 lpm | 120 lpm | BRADICARDIA / TAQUICARDIA |
| SpO2 | 90% | 100% | HIPOXEMIA |
| Temperatura | 36°C | 38.5°C | HIPOTERMIA / FIEBRE |
