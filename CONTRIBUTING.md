# Contribuyendo a BioMonitor IoT

¡Gracias por tu interés en contribuir a BioMonitor IoT! Este documento proporciona pautas y instrucciones para contribuir.

## Cómo Contribuir

### 1. Fork el Repositorio
Haz un fork del proyecto en tu cuenta de GitHub.

### 2. Crea una Rama
```bash
git checkout -b feature/tu-feature
# o
git checkout -b bugfix/descripcion-bug
```

### 3. Realiza tus Cambios
- Sigue la estructura de carpetas del proyecto (DDD)
- Mantén la coherencia con el código existente
- Agrega comentarios donde sea necesario

### 4. Prueba tu Código
```bash
# Asegúrate que el proyecto sigue funcionando
python run.py
```

### 5. Commit y Push
```bash
git add .
git commit -m "Descripción clara del cambio"
git push origin feature/tu-feature
```

### 6. Abre un Pull Request
Describe los cambios realizados y por qué son necesarios.

## Estándares de Código

- Usa **PEP 8** para estilo de código Python
- Escribe código legible y mantenible
- Incluye docstrings en funciones y clases
- Respeta la arquitectura DDD del proyecto

## Estructura del Proyecto

- **domain/**: Lógica de negocio (entidades, agregados, servicios)
- **application/**: Casos de uso
- **infrastructure/**: Implementación de repositorios y conexiones
- **presentation/**: API REST y plantillas web
- **config/**: Configuración de la aplicación
- **scripts/**: Scripts de utilidad y seed de datos

## Preguntas o Dudas

Si tienes preguntas sobre cómo contribuir, abre un issue describiendo tu duda.

¡Gracias por contribuir! 🚀
