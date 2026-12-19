"""Checks GitHub for a newer release. Sends nothing about the user or their downloads."""

import json
import re
import urllib.request

# Increase it before building a release, and use the same number as the release tag.
VERSION = "1.2.0"

REPOSITORIO = "AndresGalindoEscalante/UniversalDownloader"
API = f"https://api.github.com/repos/{REPOSITORIO}/releases/latest"
PAGINA = f"https://github.com/{REPOSITORIO}/releases/latest"


def como_numeros(version):
    """'1.2.0' or 'v1.2' -> (1, 2, 0). None if it is not a version number."""
    partes = re.fullmatch(r"v?(\d+)\.(\d+)(?:\.(\d+))?", version.strip(), re.IGNORECASE)
    return tuple(int(p or 0) for p in partes.groups()) if partes else None


def buscar_version_nueva():
    """Return the latest version number if it is newer than this one, otherwise None.

    Without internet, or if GitHub does not answer, it simply returns None: this check
    must never get in the way of using the program.
    """
    peticion = urllib.request.Request(API, headers={"User-Agent": "UniversalDownloader"})
    try:
        with urllib.request.urlopen(peticion, timeout=8) as respuesta:
            ultima = como_numeros(json.load(respuesta)["tag_name"])
    except Exception:  # noqa: BLE001
        return None
    if ultima and ultima > como_numeros(VERSION):
        return ".".join(map(str, ultima))
    return None
