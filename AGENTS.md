# AGENTS.md - DevTracker

Bitácora de estudio local y seguimiento de rachas enfocado en fundamentos de Python. Proyecto didáctico diseñado bajo estándares profesionales de desarrollo con IA.

## Stack y estructura
- **Backend**: Python con **FastAPI** y base de datos local **SQLite** (`devtracker.db`).
- **Frontend**: Interfaz web minimalista con HTML, CSS responsive y JavaScript (`templates/index.html` y `static/`), con modos de estudio libre y retos gamificados.
- **Retos**: Banco local de preguntas en `challenges.json`; las respuestas correctas registran sesiones en modo `gamified`.
- **Automatización/Avisos**: Módulo secundario en segundo plano (`notifications.py`) para alertas del sistema en Windows.
- **Estructura de directorios**: 
  - `specs/`: Contiene las especificaciones, planes y tareas bajo Spec-Driven Development (SDD).
  - `docs/`: Documentación del proyecto (incluyendo `constitution.md`).
  - `tests/`: Pruebas unitarias de la lógica.

## Comandos
- Activar entorno virtual (Windows): `venv\Scripts\activate`
- Activar entorno virtual (Linux/Mac): `source venv/bin/activate`
- Instalar dependencias: `python -m pip install -r requirements.txt`
- Ejecutar pruebas: `python -m pytest`
- Levantar el servidor local: `start.bat` o `python -m uvicorn main:app --reload`
- Ejecutar avisos en otra terminal (Windows): `python notifications.py`

## Convenciones
- **Idioma**: Código y nombres técnicos en inglés; interfaz, documentación y mensajes en español.
- **Código limpio**: Funciones puras independientes del framework para la lógica de negocio.
- **Diseño**: Interfaz web minimalista, limpia y adaptada a dispositivos móviles.

## Datos y Fechas (Reglas críticas)
- Base de datos local: SQLite con una tabla de sesiones que registra fecha (`AAAA-MM-DD`), tema, minutos, modo (`free`/`gamified`) y notas en Markdown.
- **Fechas locales**: Trabaja siempre con la fecha local del usuario (evitar conversiones automáticas a UTC que desplacen el día).
- **Racha**: Días consecutivos con al menos una sesión de estudio que terminan hoy. Si hoy no hay sesión pero ayer sí, la racha sigue viva.

## Forma de trabajar
- Seguir estrictamente el flujo de **Spec-Driven Development (SDD)** definido en `docs/constitution.md` y las carpetas `specs/`.
- Hacer solo lo que se pide en la tarea activa; cambios pequeños y enfocados.
- Al terminar una tarea, actualizar la memoria del proyecto en `MEMORY.md`.

## Límites
- **Siempre**: Respetar las reglas de fechas y racha, mantener los textos de la interfaz en español y verificar la lógica con `pytest`.
- **Pregunta antes de**: Crear archivos nuevos no contemplados en el plan, cambiar el esquema de la base de datos o añadir dependencias externas pesadas.
- **Nunca**: Alterar la constitución del proyecto ni implementar código sin una spec activa aprobada.

## Verificación
- Ejecutar `pytest` para validar la lógica pura en `logic.py`.
- Comprobar la integración levantando FastAPI y verificando el funcionamiento del MVP en el navegador.

## Bitácora de seguimiento (DEVLOG.md)
- Cada vez que completes una tarea de `tasks.md`, añade una entrada cronológica al final de `historylog.txt` indicando:
  - Fecha y hora.
  - Tarea completada (ej. T1, T2).
  - Archivos creados o modificados.
  - Resumen breve de los cambios realizados.