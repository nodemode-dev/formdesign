"""Autosave: every few minutes, each open document that has a .fdes file and unsaved changes is written to that file,
and the copy is kept in its version history (kind "auto"), so a lost afternoon is at most a few minutes. A document that
was never saved has no file to write; it is kept in the recovery folder instead (File > Recover Unsaved Documents).

The setting lives in the data folder (autosave.json), so the engine keeps saving whether or not a window is open."""

import json
import threading

from app.core import config

CHOICES = (0, 1, 2, 5, 10, 15)
DEFAULT_MINUTES = 2
_lock = threading.Lock()


def _file():
    return config.DATA_DIR / "autosave.json"


def minutes() -> int:
    try:
        value = int(json.loads(_file().read_text()).get("minutes", DEFAULT_MINUTES))
    except (OSError, ValueError, TypeError, AttributeError):
        return DEFAULT_MINUTES
    return value if value in CHOICES else DEFAULT_MINUTES


def set_minutes(value) -> int:
    try:
        value = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"minutes is one of {', '.join(map(str, CHOICES))} (0 turns autosave off)") from None
    if value not in CHOICES:
        raise ValueError(f"minutes is one of {', '.join(map(str, CHOICES))} (0 turns autosave off)")
    with _lock:
        config.DATA_DIR.mkdir(parents=True, exist_ok=True)
        _file().write_text(json.dumps({"minutes": value}))
    return value
