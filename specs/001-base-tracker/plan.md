# Plan Técnico - Spec 001: Núcleo de DevTracker y Modo Gamificado

## 1. Arquitectura de Componentes
- **Backend**: FastAPI (`main.py`) exponiendo endpoints REST para registrar sesiones, consultar racha, obtener estadísticas y servir los retos gamificados.
- **Base de Datos**: SQLite (`devtracker.db`) gestionado mediante SQLAlchemy o ejecuciones SQL puras (`database.py`).
  - Tabla `sessions`: `id`, `date` (YYYY-MM-DD), `topic` (TEXT), `minutes` (INTEGER), `mode` ('free' | 'gamified').
- **Motor de Retos / Gamificación**: `challenges.json` o `questions_db.py` conteniendo un banco de retos de sintaxis y fundamentos de Python (estructuras de control, tipos de datos, funciones, excepciones).
- **Lógica de Negocio (`logic.py`)**:
  - `calculate_streak(sessions, current_date)`: evalúa días consecutivos únicos con al menos 1 sesión (sea `free` o `gamified`).
- **Notificador (`notifications.py`)**:
  - Script independiente en segundo plano usando `win10toast` / `plyer` / alertas locales.
  - Revisa la hora local a las 18:00 y a las 21:30. Si no hay registros en la fecha actual, lanza la notificación correspondiente.
- **Frontend / UI**: `templates/index.html` servido con Jinja2 y JavaScript ligero (`static/app.js`) para conmutar entre la vista de **Estudio Libre** y la vista de **Reto Gamificado Duolingo**.

## 2. Decisiones de Diseño y Almacenamiento
- Manejo estricto de fechas en formato ISO local (`YYYY-MM-DD`) sin desfases de UTC.
- Las sesiones en modo gamificado otorgan un valor por defecto (ejemplo: 15 minutos de estudio equivalentes por lección completada).