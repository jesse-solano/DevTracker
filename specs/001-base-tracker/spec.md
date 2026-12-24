# Spec 001 - Núcleo de DevTracker y Fundamentos de Python
Estado: aprobada

## Contexto y objetivo
Crear una aplicación web local en Python para registrar sesiones de estudio enfocadas en fundamentos de Python, medir la constancia diaria mediante rachas, visualizar estadísticas, ofrecer un modo gamificado de retos de sintaxis y emitir alertas locales.

## Historias de usuario
- HU-1: Como desarrollador junior, quiero registrar cuánto tiempo estudié hoy fundamentos de Python y qué tema repasé, para llevar una bitácora clara.
- HU-2: Como usuario, quiero ver mi racha actual de días consecutivos estudiando y gráficas de progreso, para mantenerme motivado.
- HU-3: Como usuario, quiero recibir recordatorios locales programados (estilo Duolingo) si no he registrado sesión hoy: un aviso preventivo a las 6:00 PM y uno de urgencia a las 9:30 PM si el día está por terminar y la racha corre peligro, para no perder la constancia.
- HU-4: Como usuario, quiero completar lecciones rápidas e interactivas de opción múltiple y retos de sintaxis/fundamentos de Python, para repasar conceptos clave en pocos minutos y proteger mi racha diaria.

## Requisitos funcionales (en EARS)
- RF-1: CUANDO el usuario envíe una sesión con tema de Python y minutos válidos (ya sea por Estudio Libre o Modo Gamificado), EL SISTEMA guardará los datos en almacenamiento local (SQLite/JSON).
- RF-2: SI el usuario completa al menos una sesión en el día local en cualquiera de las modalidades (Estudio Libre o Modo Gamificado), ENTONCES EL SISTEMA incrementará o mantendrá activa la racha de días consecutivos.
- RF-3: MIENTRAS la aplicación esté ejecutándose en segundo plano, EL SISTEMA programará avisos locales según hora del día: aviso preventivo a las 18:00 si no hay sesión registrada, y aviso de urgencia a las 21:30 si el día termina sin actividad y la racha está en riesgo. Usa la fecha local del usuario (evita conversiones a UTC).
- RF-4: EL SISTEMA mostrará un panel web con gráficos sencillos de los minutos estudiados por semana y la opción de iniciar un reto interactivo de sintaxis de Python.

## Fuera de alcance
- Múltiples usuarios o cuentas en la nube (es strictly personal y local).
- Soporte para otros lenguajes de programación en esta primera versión (enfocado en fundamentos de Python).