# MEMORY.md - DevTracker

Memoria viva del proyecto entre sesiones. Máximo ~50 líneas.

## Estado actual
- Aplicación local con FastAPI, SQLite y frontend HTML/CSS/JavaScript sin build.
- Spec `specs/001-base-tracker/` aprobada; tareas T1-T7 implementadas.
- Modos `free` y `gamified` persistidos en la tabla `sessions`.
- Los retos se cargan desde `challenges.json`; solo una respuesta correcta registra una sesión gamificada.
- Rachas y minutos semanales usan fechas locales `AAAA-MM-DD`; la racha combina ambos modos.
- Avisos preventivos (18:00) y de urgencia (21:30) disponibles en `notifications.py` para Windows.
- Limpieza para publicación: `.gitignore` excluye entorno, cachés, bases de datos y bitácoras locales; `README.md` incluye instalación, ejecución y pruebas.
- Verificación actual: **18 pruebas passed** con `venv/Scripts/python.exe -m pytest -q`.

## Decisiones técnicas
- **FastAPI + SQLite**: servidor local ligero con persistencia sin servicios externos.
- **Funciones con `current_date`**: cálculos deterministas y fáciles de probar.
- **Racha viva sin sesión de hoy**: si ayer hubo actividad, se cuenta desde ayer.
- **Respuestas de retos en el servidor**: `/api/challenge/random` no expone la respuesta correcta; `/api/challenge/answer` valida por `challenge_id`.
- **Datos locales fuera de Git**: `devtracker.db`, `historylog.txt`, `venv/` y cachés no forman parte del código publicable.

## Reglas a conservar
- No convertir fechas locales a UTC ni usar `toISOString()` para fechas de estudio.
- `validate_session_data` debe seguir rechazando booleanos como minutos.
- Las sesiones libres siempre usan `mode="free"` y conservan sus notas.
- Código y nombres técnicos en inglés; interfaz y documentación en español.

## Próximos pasos
- Inicializar Git y crear el primer commit cuando el usuario lo confirme.
- Resolver la advertencia deprecada de Starlette sobre `httpx` cuando exista una ruta de migración estable.
