# Tareas - Spec 001: Núcleo de DevTracker y Modo Gamificado

- [x] **T1: Estructura base del proyecto y entorno**
  - Crear directorios raíz (`specs/001-base-tracker/`, `templates/`, `static/`).
  - Configurar el entorno virtual (`venv`) y el archivo `requirements.txt` (FastAPI, Uvicorn, Jinja2).
  - Crear el script de automatización `start.bat`.

- [x] **T2: Capa de base de datos y modelos**
  - Implementar `database.py` para inicializar SQLite (`devtracker.db`).
  - Definir la tabla `sessions` con los campos: `id`, `date`, `topic`, `minutes`, y `mode` ('free' | 'gamified').

- [x] **T3: Lógica de negocio y cálculo de rachas**
  - Implementar funciones puras en `logic.py`: validación de datos y `calculate_streak(sessions, current_date)` que compute días consecutivos únicos contemplando ambas modalidades de estudio.
  - Escribir pruebas unitarias (`pytest`) para validar las rachas y casos límite de fechas locales.

- [x] **T4: Motor de retos de sintaxis y fundamentos (Modo Gamificado)**
  - Hecho cuando: Se creó el archivo `challenges.json` con 8 preguntas de opción múltiple sobre sintaxis y fundamentos de Python. Se implementó `get_random_challenge()` y `check_answer()` en `logic.py`. Se agregaron endpoints `/api/challenge/random` y `/api/challenge/answer` en `main.py` que registran sesión automáticamente al completar un desafío. El modo `gamified` se almacena en la base de datos y distingue de modo `free`. Pruebas: 14/14 pytest tests passing, endpoints funcionando correctamente.

- [x] **T5: Servidor backend con FastAPI**
  - Hecho cuando: `main.py` con todas las rutas necesarias implementadas:
    - `POST /api/sessions`: Registrar sesión libre con validación
    - `GET /api/stats`: Panel estadístico con racha y minutos semanales
    - `GET /api/streak`: Racha actual de días consecutivos
    - `GET /api/challenge/random`: Desafío aleatorio de Python
    - `POST /api/challenge/answer`: Procesar respuesta y registrar sesión automática
    - `GET /api/sessions`: Listar todas las sesiones almacenadas
  - Pruebas: 14/14 pytest tests passing, todos los endpoints respondiendo correctamente.

- [x] **T6: Interfaz web minimalista (UI)**
  - Diseñar `templates/index.html` y los scripts en `static/app.js` para alternar fluidamente entre la vista de **Estudio Libre** y la vista de **Modo Gamificado (Retos Duolingo)**, mostrando gráficos y rachas en tiempo real.

- [x] **T7: Sistema de notificaciones locales**
  - Hecho cuando: `notifications.py` implementado con dos avisos diarios estilo Duolingo: (1) Aviso preventivo a las 18:00 si no hay sesión registrada para hoy, y (2) Aviso de urgencia a las 21:30 si el día está por terminar y la racha corre peligro. Evalúa la fecha local del usuario sin conversiones a UTC. Incluye funciones `check_preventive()`, `check_urgency()` y `check_and_notify()`. Usa only `winsound` y `ctypes` de la stdlib (sin dependencias pesadas). Pruebas: modulo funcional, all 14 pytest tests pass.