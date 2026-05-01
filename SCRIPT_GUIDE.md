<!-- GUÍA DE GENERACIÓN DE PACIENTES Y MEDICIONES -->

# 🏥 Generador de Pacientes y Mediciones — BioMonitor IoT

Scripts para generar datos de prueba realistas para el sistema BioMonitor IoT.

## 📋 Requisitos

- Python 3.10+
- MongoDB ejecutándose
- Dependencias del proyecto instaladas

## 🚀 Uso Rápido

### 1. Generar Pacientes

#### Generar 20 pacientes (distribuidos aleatoriamente en salas):
```bash
python scripts/generate_patients.py --count 20
```

#### Generar 15 pacientes en la UCI-Cardiología:
```bash
python scripts/generate_patients.py --count 15 --sala "UCI-Cardiología"
```

#### Ver estadísticas actual de pacientes:
```bash
python scripts/generate_patients.py --stats
```

#### Regenerar base de datos (borrar antiguos y crear 30 nuevos):
```bash
python scripts/generate_patients.py --count 30 --reset
```

---

### 2. Generar Mediciones

#### Generar 100 mediciones históricas por paciente:
```bash
python scripts/generate_mediciones.py --count 100
```

#### Generar 60 mediciones solo para PAC-001:
```bash
python scripts/generate_mediciones.py --count 60 --paciente PAC-001
```

#### Modo silencioso (menos output):
```bash
python scripts/generate_mediciones.py --count 50 --quiet
```

---

## 📊 Flujo Recomendado de Inicialización

### Escenario 1: Sistema Nuevo (Recomendado para Demo)

```bash
# 1. Generar 25 pacientes en diferentes salas
python scripts/generate_patients.py --count 25

# 2. Llenar con datos históricos
python scripts/generate_mediciones.py --count 120

# 3. Iniciar el sistema
python run.py
```

### Escenario 2: Limpiar y Recrear Todo

```bash
# 1. Generar nuevos pacientes (borra los antiguos)
python scripts/generate_patients.py --count 30 --reset

# 2. Generar mediciones iniciales
python scripts/generate_mediciones.py --count 100

# 3. Iniciar simulador para nuevas mediciones en vivo
python scripts/start_simulator.py
```

### Escenario 3: Agregar Pacientes sin Afectar Existentes

```bash
# 1. Agregar 10 pacientes más (sin --reset)
python scripts/generate_patients.py --count 10 --sala "UCI-Sur"

# 2. Generar mediciones para los nuevos
python scripts/generate_mediciones.py --count 80 --paciente PAC-026
```

---

## 🔧 Parámetros Disponibles

### `generate_patients.py`

| Parámetro | Descripción | Ejemplo |
|-----------|-------------|---------|
| `--count` | Cantidad de pacientes a generar | `--count 20` |
| `--sala` | Sala específica (default: aleatorio) | `--sala "UCI-Norte"` |
| `--reset` | Limpiar BD antes de generar | `--reset` |
| `--stats` | Mostrar estadísticas y salir | `--stats` |
| `--quiet` | Modo silencioso | `--quiet` |

### `generate_mediciones.py`

| Parámetro | Descripción | Ejemplo |
|-----------|-------------|---------|
| `--count` | Mediciones por paciente (default: 60) | `--count 200` |
| `--paciente` | ID específico (default: todos) | `--paciente PAC-001` |
| `--quiet` | Modo silencioso | `--quiet` |

---

## 📁 Salas Disponibles

Los pacientes se pueden asignar a estas salas:

- `UCI-Norte`
- `UCI-Sur`
- `UCI-Este`
- `Cardiología`
- `Neumonología`
- `Medicina Interna`
- `Traumatología`
- `Infectología`

---

## 👥 Perfiles de Pacientes

El generador crea 6 perfiles clínicos diferentes:

| Perfil | Edad | FC Base | SpO2 | Temp | Anomalías |
|--------|------|---------|------|------|-----------|
| **A: Post-quirúrgico** | 55-75 | 85 | 96.0% | 37.2°C | Taquicardia (6%) |
| **B: Cardiopatía** | 60-80 | 72 | 94.5% | 36.9°C | Taquicardia (8%) |
| **C: Respiratorio** | 50-70 | 80 | 93.0% | 37.0°C | Hipoxemia (7%) |
| **D: Traumatología** | 40-60 | 78 | 97.5% | 37.1°C | Taquicardia (4%) |
| **E: Infección** | 45-75 | 92 | 95.5% | 38.5°C | Fiebre (9%) |
| **F: Estable** | 50-70 | 70 | 97.5% | 36.8°C | Mínimas (1%) |

---

## 📈 Ejemplo Completo: Crear Sistema Demo

```bash
# Paso 1: Crear 25 pacientes distribuidos
python scripts/generate_patients.py --count 25

# Paso 2: Llenar con 150 mediciones históricas cada uno
python scripts/generate_mediciones.py --count 150

# Paso 3: Ver estadísticas
python scripts/generate_patients.py --stats

# Paso 4: Iniciar el servidor
python run.py

# Paso 5: En otra terminal, iniciar simulador para mediciones en vivo
python scripts/start_simulator.py
```

**Resultado:**
- 25 pacientes en la base de datos
- 3,750 mediciones históricas
- Sistema listo para demostración

---

## 🛠️ Características Generadas

Cada paciente incluye:
- ✅ ID único (PAC-001, PAC-002, etc.)
- ✅ Nombre y apellido realista
- ✅ Fecha de nacimiento (edad realista según perfil)
- ✅ Género aleatorio (M/F)
- ✅ Sala de hospitalización
- ✅ Dispositivo sensor asignado
- ✅ Perfil clínico
- ✅ Estado activo/inactivo

Cada medición incluye:
- ✅ ID único (UUID)
- ✅ Timestamp realista
- ✅ Ritmo cardíaco (FC)
- ✅ Saturación de oxígeno (SpO2)
- ✅ Temperatura corporal
- ✅ Presión sistólica/diastólica
- ✅ Marcador de anomalía
- ✅ Tipo de anomalía (si aplica)

---

## 📝 Notas

- Los scripts son **idempotentes**: puedes ejecutarlos varias veces sin problema
- Sin `--reset`, nuevos pacientes se agregan sin borrar los existentes
- Las mediciones siempre son nuevas (diferentes UUIDs)
- Los timestamps se generan con pequeñas variaciones realistas
- Las anomalías se distribuyen según el perfil clínico

---

## 🐛 Solución de Problemas

### "Paciente ya existe"
Normal si ejecutas el script varias veces. Usa `--reset` para limpiar.

### "No hay pacientes en la base de datos"
Ejecuta `generate_patients.py` primero antes de `generate_mediciones.py`.

### MongoDBError
Asegúrate de que MongoDB esté ejecutándose:
```bash
# Windows
mongod

# Linux/Mac
brew services start mongodb-community
```

---

## 📞 Soporte

Para problemas o sugerencias, revisa los logs o contacta al equipo de desarrollo.
