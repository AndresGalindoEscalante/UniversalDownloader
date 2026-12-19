"""User preferences, saved between uses in %LOCALAPPDATA%\\UniversalDownloader\\ajustes.json."""

import json
import os
from dataclasses import asdict, dataclass, fields

from .formatos import FORMATOS, NOMBRES_ANTIGUOS, POR_DEFECTO
from .idiomas import AUTOMATICO, IDIOMAS


def carpeta_datos():
    base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "UniversalDownloader")


@dataclass
class Ajustes:
    carpeta: str = os.path.join(os.path.expanduser("~"), "Downloads")
    formato: str = POR_DEFECTO.clave  # Formato.clave (app/formatos.py)
    idioma: str = AUTOMATICO  # language code (app/idiomas), or "" to follow Windows
    actualizar_yt_dlp: bool = True  # download newer yt-dlp versions at startup (app/motor.py)
    avisar_versiones: bool = True  # tell the user about new versions of the program

    @classmethod
    def cargar(cls, ruta=None):
        """Read the saved preferences. Anything missing or damaged gets its default value."""
        ajustes = cls()
        try:
            with open(ruta or _ruta(), encoding="utf-8") as f:
                guardados = json.load(f)
        except (OSError, ValueError):
            return ajustes
        if isinstance(guardados, dict):
            for campo in fields(cls):
                valor = guardados.get(campo.name)
                if isinstance(valor, type(getattr(ajustes, campo.name))):
                    setattr(ajustes, campo.name, valor)
        ajustes.formato = NOMBRES_ANTIGUOS.get(ajustes.formato, ajustes.formato)
        if ajustes.formato not in [f.clave for f in FORMATOS]:
            ajustes.formato = POR_DEFECTO.clave  # a format that no longer exists
        if ajustes.idioma not in IDIOMAS:
            ajustes.idioma = AUTOMATICO
        return ajustes

    def guardar(self, ruta=None):
        """Save the preferences. If it cannot (full disk, no permission), it simply does not."""
        ruta = ruta or _ruta()
        try:
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            temporal = ruta + ".tmp"
            with open(temporal, "w", encoding="utf-8") as f:
                json.dump(asdict(self), f, ensure_ascii=False, indent=2)
            os.replace(temporal, ruta)
        except OSError:
            pass


def _ruta():
    return os.path.join(carpeta_datos(), "ajustes.json")
