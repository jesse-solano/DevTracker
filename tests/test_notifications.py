"""Portability tests for local notifications without Windows."""

from types import SimpleNamespace

import notifications


def test_notification_falls_back_without_winsound_or_windll(monkeypatch):
    monkeypatch.setattr(notifications, "winsound", None)
    monkeypatch.setattr(notifications, "ctypes", SimpleNamespace())

    notifications._show_notification("DevTracker", "Prueba", urgency=True)


def test_notification_ignores_unavailable_audio_device(monkeypatch):
    def fail_beep(_frequency, _duration):
        raise RuntimeError("No audio device")

    monkeypatch.setattr(
        notifications,
        "winsound",
        SimpleNamespace(Beep=fail_beep),
    )
    monkeypatch.setattr(notifications, "ctypes", SimpleNamespace())

    notifications._show_notification("DevTracker", "Prueba")
