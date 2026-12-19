"""Interface languages.

Each language is one file in this folder (es.py, en.py...) with its name and a TEXTOS
dictionary. To add a language: copy es.py, translate the texts on the right and add the
module to IDIOMAS below. Any text missing from a language is shown in Spanish.

Use t("key") to get a text in the current language, and t("key", name=value) for texts
with {placeholders}.
"""

import locale
import os
import sys

from . import de, en, es, fr, it, pt

IDIOMAS = {m.CODIGO: m for m in (es, en, pt, fr, de, it)}  # order shown in Options
RESERVA = "es"  # used when the system language is not available, and for missing texts
AUTOMATICO = ""  # saved setting meaning "use the Windows language"

_actual = RESERVA


def idioma_del_sistema():
    """Two-letter code of the Windows display language ('en', 'pt'...), or None."""
    nombre = None
    if sys.platform == "win32":
        try:
            import ctypes

            nombre = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())
        except Exception:  # noqa: BLE001
            nombre = None
    if not nombre:
        nombre = os.environ.get("LANGUAGE") or os.environ.get("LC_ALL") or os.environ.get("LANG")
        if not nombre:
            try:
                nombre = locale.getlocale()[0]
            except ValueError:
                nombre = None
    return nombre[:2].lower() if nombre else None


def resolver(codigo):
    """Language actually used for a saved setting ('' = automatic)."""
    if codigo in IDIOMAS:
        return codigo
    sistema = idioma_del_sistema()
    return sistema if sistema in IDIOMAS else RESERVA


def usar(codigo):
    """Switch the interface language. Returns the code in use."""
    global _actual
    _actual = resolver(codigo)
    return _actual


def actual():
    return _actual


def t(clave, **valores):
    texto = IDIOMAS[_actual].TEXTOS.get(clave) or es.TEXTOS.get(clave, clave)
    return texto.format(**valores) if valores else texto
