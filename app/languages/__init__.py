"""Interface languages.

Each language is one file in this folder (es.py, en.py...) with its name and a TEXTS
dictionary. To add a language: copy es.py, translate the texts on the right and add the
module to LANGUAGES below. Any text missing from a language is shown in Spanish.

Use t("key") to get a text in the current language, and t("key", name=value) for texts
with {placeholders}.
"""

import locale
import os
import sys

from . import de, en, es, fr, it, pt

LANGUAGES = {m.CODE: m for m in (es, en, pt, fr, de, it)}  # order shown in Options
FALLBACK = "es"  # used when the system language is not available, and for missing texts
AUTOMATIC = ""  # saved setting meaning "use the Windows language"

_current = FALLBACK


def system_language():
    """Two-letter code of the Windows display language ('en', 'pt'...), or None."""
    name = None
    if sys.platform == "win32":
        try:
            import ctypes

            name = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())
        except Exception:  # noqa: BLE001
            name = None
    if not name:
        name = os.environ.get("LANGUAGE") or os.environ.get("LC_ALL") or os.environ.get("LANG")
        if not name:
            try:
                name = locale.getlocale()[0]
            except ValueError:
                name = None
    return name[:2].lower() if name else None


def resolve(code):
    """Language actually used for a saved setting ('' = automatic)."""
    if code in LANGUAGES:
        return code
    system = system_language()
    return system if system in LANGUAGES else FALLBACK


def use(code):
    """Switch the interface language. Returns the code in use."""
    global _current
    _current = resolve(code)
    return _current


def current():
    return _current


def t(key, **values):
    text = LANGUAGES[_current].TEXTS.get(key) or es.TEXTS.get(key, key)
    return text.format(**values) if values else text
