# DevTracker

Bitácora web local para registrar práctica de fundamentos de Python, completar retos de opción múltiple, consultar minutos semanales y mantener una racha diaria. Usa FastAPI, SQLite y una interfaz HTML/CSS/JavaScript sin build.

## Requisitos

- Python 3.10 o superior.
- Windows para las alertas locales de `notifications.py`; el servidor y las pruebas pueden ejecutarse también en otros sistemas.

## Instalación

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/macOS: source venv/bin/activate
python -m pip install -r requirements.txt
```

## Ejecución

En Windows puedes usar `start.bat`, o ejecutar en cualquier sistema:

```bash
python -m uvicorn main:app --reload
```

Abre `http://127.0.0.1:8000`. La API interactiva está en `http://127.0.0.1:8000/docs`.

Para activar los avisos locales en Windows, ejecuta en otra terminal con el entorno virtual activo:

```bash
python notifications.py
```

El aviso preventivo se programa a las 18:00 y el de urgencia a las 21:30, siempre con la fecha y hora locales.

## Pruebas

```bash
python -m pytest
```

Las pruebas usan bases de datos temporales y no modifican `devtracker.db`. La base de datos real, el entorno virtual y las bitácoras locales están excluidos mediante `.gitignore`.
