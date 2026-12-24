"""Secondary background notification module for DevTracker - Duolingo style.

RF-3: MIENTRAS la aplicación esté ejecutándose en segundo plano,
EL SISTEMA programará avisos locales según hora del día:
- Aviso preventivo a las 18:00 si no hay sesión registrada.
- Aviso de urgencia a las 21:30 si el día termina sin actividad y la racha corre peligro.

Depende de:
  - `logic.local_iso_date`  : fecha actual en formato local AAAA-MM-DD.
  - `logic.calculate_streak`: para detectar si la racha corre peligro.
  - `database.list_sessions`: para obtener la lista de sesiones guardadas.
  - `datetime` : para evaluar la hora local del usuario.
"""

from __future__ import annotations

import ctypes
import time
from datetime import datetime

from logic import local_iso_date, calculate_streak
from database import list_sessions

try:
    import winsound
except ImportError:  # Permite importar el módulo fuera de Windows.
    winsound = None


# Configuration for Duolingo-style reminders
PREVENTIVE_HOUR = 18
URGENCY_HOUR = 21
URGENCY_MINUTE = 30

_last_preventive_notification = None
_last_urgency_notification = None


def _show_notification(title: str, message: str, urgency: bool = False) -> None:
    """Show a Windows notification beep and message box.

    Parameters
    ----------
    title: str
        Title of the notification window.
    message: str
        Body message to display.
    urgency: bool
        If True, uses a different sound/visual to indicate urgency.
    """
    # Short beep — different frequency for urgency; optional outside Windows.
    if winsound is not None:
        try:
            frequency = 800 if urgency else 1000
            winsound.Beep(frequency, 400)
        except (OSError, RuntimeError):
            pass

    # Windows MessageBox popup; unavailable on non-Windows platforms.
    try:
        message_box = ctypes.windll.user32.MessageBoxW
    except (AttributeError, OSError):
        return
    try:
        icon = 0x30 if urgency else 0x40  # exclamation / information
        message_box(0, message, title, icon)
    except Exception:
        pass


def _is_preventive_time() -> bool:
    """Check if current local time matches the preventive reminder hour (18:00)."""
    now = datetime.now()
    return now.hour == PREVENTIVE_HOUR and now.minute == 0


def _is_urgency_time() -> bool:
    """Check if current local time matches the urgency reminder (21:30)."""
    now = datetime.now()
    return now.hour == URGENCY_HOUR and now.minute == URGENCY_MINUTE


def _has_today_session() -> bool:
    """Check if there's a session registered for today."""
    today = local_iso_date()
    sessions = list_sessions()
    return any(
        session.get("date") == today for session in sessions if isinstance(session, dict)
    )


def _get_streak_at_risk() -> int:
    """Get current streak to assess if it's at risk.

    Returns the current streak count. A streak is considered at risk
    if today has no session and the previous day also had one.
    """
    today = local_iso_date()
    sessions = list_sessions()
    return calculate_streak(sessions, today)


def check_preventive() -> bool:
    """Check if we're at the preventive reminder time (18:00).

    If it's 6:00 PM and there's no session for today, show a preventive
    notification asking the user to register their session.

    Returns
    -------
    True if it's not time for preventive reminder or session already exists,
    False if notification was shown.
    """
    global _last_preventive_notification

    today = local_iso_date()
    if not _is_preventive_time() or _last_preventive_notification == today:
        return True

    if _has_today_session():
        return True

    title = "DevTracker"
    message = (
        f"Aún no has registrado sesión para hoy ({today}). "
        "¿Te acuerdas de tus fundamentos de Python? Registra un poco de práctica "
        "antes de medianoche para mantener viva tu racha."
    )
    _show_notification(title, message, urgency=False)
    _last_preventive_notification = today
    return False


def check_urgency() -> bool:
    """Check if we're at the urgency reminder time (21:30).

    If it's 9:30 PM and the user hasn't recorded any session today,
    and their streak is at risk (had sessions before today), show an
    urgent notification emphasizing the danger to the streak.

    Returns
    -------
    True if it's not time for urgency reminder or conditions aren't met,
    False if notification was shown.
    """
    global _last_urgency_notification

    today = local_iso_date()
    if not _is_urgency_time() or _last_urgency_notification == today:
        return True

    today_has_session = _has_today_session()

    # Check if streak is at risk (had sessions before today but not today)
    current_streak = _get_streak_at_risk()
    streak_at_risk = current_streak > 0  # Streak exists if there were prior days

    if today_has_session:
        # User recorded today - no urgent notification needed
        return True

    if not streak_at_risk:
        return True

    # Show urgent notification - streak is in danger!
    title = "DevTracker 🔥"
    message = (
        f"¡Cuidado! Llevas {current_streak} día(s) de racha y hoy todavía "
        "no has registrado sesión. A las 23:59 se reinicia el contador. "
        "¡Una sesión de 15 minutos basta para mantenerla viva!"
    )
    _show_notification(title, message, urgency=True)
    _last_urgency_notification = today
    return False


def check_and_notify() -> bool:
    """Run both preventive and urgency checks.

    Convenience function that runs both time-based checks.
    Useful for a one-shot evaluation or initial setup.

    Returns
    -------
    True if no notifications were shown (or conditions not met),
    False if any notification was shown.
    """
    preventive_shown = not check_preventive()
    urgency_shown = not check_urgency()
    return not (preventive_shown or urgency_shown)


def background_monitor(interval: int = 30) -> None:
    """Run a simple loop that checks every ``interval`` seconds.

    This function blocks and is meant to be run in a separate thread
    or as a background process while the FastAPI server is active.

    Parameters
    ----------
    interval: int
        Seconds between each full check cycle (default: every 30 seconds).
    """
    print(f"[notifications] Duolingo-style monitor started (checking every {interval}s).")
    try:
        while True:
            check_and_notify()
            time.sleep(interval)
    except KeyboardInterrupt:
        print("[notifications] Monitor stopped.")


if __name__ == "__main__":
    # Simple CLI test: run one cycle of checks
    print(f"Current local time: {datetime.now().strftime('%H:%M:%S')}")
    print(f"Preventive time (18:00): {_is_preventive_time()}")
    print(f"Urgency time (21:30): {_is_urgency_time()}")

    result = check_and_notify()
    if result:
        print("No notifications shown at this time.")
    else:
        print("Notification(s) shown based on current time and session state.")