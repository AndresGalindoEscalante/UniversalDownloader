"""Keeps yt-dlp up to date without having to publish a new version of the program.

Sites like YouTube or TikTok change often and yt-dlp publishes fixes almost every week.
The copy bundled in the .exe does not change, so at startup we check GitHub and, if there
is a newer yt-dlp, we save it (about 3 MB) in %LOCALAPPDATA%\\UniversalDownloader\\yt-dlp.
That copy is then used instead of the bundled one.

If anything fails (no internet, GitHub does not answer, the file is damaged or does not
load), the bundled copy is used, so it can never work worse than without this module.
Sends nothing about the user or their downloads.
"""

import hashlib
import importlib
import json
import os
import re
import sys
import threading
import urllib.request
import zipfile

API = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
ARCHIVO = "yt-dlp"  # release asset: pure Python zip, it can be imported directly
SUMAS = "SHA2-256SUMS"
PREFIJO = "yt-dlp-"  # saved as yt-dlp-<version>.zip; never overwritten while in use
GUARDAR = 2  # downloaded versions to keep (the current one and the previous one)
ESPERA_MAXIMA = 30  # seconds the first download waits for the check to finish


def carpeta_por_defecto():
    base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "UniversalDownloader", "yt-dlp")


def como_numeros(version):
    """'2026.12.12' or '2026.12.12.123456' -> (2026, 12, 12, ...). None if it is not a version."""
    if not version or not re.fullmatch(r"\d+(\.\d+)+", version.strip()):
        return None
    return tuple(int(p) for p in version.strip().split("."))


def version_incluida():
    """Version of the yt-dlp bundled in the .exe (or installed with pip), without importing it."""
    try:
        from importlib.metadata import version

        return version("yt-dlp")
    except Exception:  # noqa: BLE001
        return None


class Motor:
    """Decides which yt-dlp is used and updates it in the background."""

    def __init__(self, carpeta=None):
        self.carpeta = carpeta or carpeta_por_defecto()
        self.version = None  # version in use, once loaded
        self._comprobado = threading.Event()
        self._modulo = None
        self._cerrojo = threading.Lock()

    # --- update (background thread) ---
    def no_comprobar(self):
        """Do not look for updates this time: use what there already is."""
        self._comprobado.set()

    def comprobar_en_segundo_plano(self):
        threading.Thread(target=self._comprobar, daemon=True).start()

    def _comprobar(self):
        try:
            self.actualizar()
        except Exception:  # noqa: BLE001
            pass  # it must never get in the way of using the program
        finally:
            self._comprobado.set()

    def actualizar(self):
        """Download the latest yt-dlp if it is newer than any we have. Returns its version or None."""
        with urllib.request.urlopen(_peticion(API), timeout=8) as respuesta:
            datos = json.load(respuesta)
        ultima = datos["tag_name"]
        if not como_numeros(ultima) or como_numeros(ultima) <= self._mejor_disponible():
            return None
        enlaces = {a["name"]: a["browser_download_url"] for a in datos["assets"]}
        sumas = _bajar(enlaces[SUMAS], 8).decode("utf-8", "replace")
        esperada = _suma_de(sumas, ARCHIVO)
        contenido = _bajar(enlaces[ARCHIVO], 60)
        if not esperada or hashlib.sha256(contenido).hexdigest() != esperada:
            return None  # damaged or tampered download: ignore it
        os.makedirs(self.carpeta, exist_ok=True)
        destino = self._ruta(ultima)
        temporal = destino + ".descargando"
        with open(temporal, "wb") as f:
            f.write(contenido)
        if not _es_yt_dlp(temporal):
            os.remove(temporal)
            return None
        os.replace(temporal, destino)
        self._limpiar()
        return ultima

    # --- loading ---
    def cargar(self, al_esperar=None):
        """Import and return the yt_dlp module: the newest one available that loads.

        The first time, it waits a little for the startup check, so that a yt-dlp
        downloaded just now is already used.
        """
        with self._cerrojo:
            if self._modulo is None:
                if not self._comprobado.is_set():
                    if al_esperar:
                        al_esperar()
                    self._comprobado.wait(ESPERA_MAXIMA)
                self._modulo = self._importar()
            return self._modulo

    def _importar(self):
        incluida = version_incluida()
        for version, ruta in self._descargadas():
            if como_numeros(version) <= (como_numeros(incluida) or (0,)):
                break  # the bundled copy is just as new or newer
            sys.path.insert(0, ruta)
            try:
                importlib.invalidate_caches()
                import yt_dlp  # noqa: F401
                import yt_dlp.utils  # noqa: F401

                self.version = version
                return yt_dlp
            except Exception:  # noqa: BLE001
                # For example, it needs something the .exe does not include. Try the next one.
                sys.path.remove(ruta)
                _olvidar_yt_dlp()
        import yt_dlp
        import yt_dlp.utils  # noqa: F401

        self.version = incluida or getattr(getattr(yt_dlp, "version", None), "__version__", None)
        return yt_dlp

    # --- files ---
    def _ruta(self, version):
        return os.path.join(self.carpeta, f"{PREFIJO}{version}.zip")

    def _descargadas(self):
        """[(version, path)] of the downloaded copies, newest first."""
        try:
            nombres = os.listdir(self.carpeta)
        except OSError:
            return []
        encontradas = []
        for nombre in nombres:
            if nombre.startswith(PREFIJO) and nombre.endswith(".zip"):
                version = nombre[len(PREFIJO) : -len(".zip")]
                if como_numeros(version):
                    encontradas.append((version, os.path.join(self.carpeta, nombre)))
        return sorted(encontradas, key=lambda v: como_numeros(v[0]), reverse=True)

    def _mejor_disponible(self):
        versiones = [como_numeros(v) for v, _ in self._descargadas()]
        versiones.append(como_numeros(version_incluida()) or (0,))
        return max(versiones)

    def _limpiar(self):
        for _, ruta in self._descargadas()[GUARDAR:]:
            try:
                os.remove(ruta)
            except OSError:
                pass  # maybe another open window is using it; it will be deleted later


def _peticion(url):
    return urllib.request.Request(url, headers={"User-Agent": "UniversalDownloader"})


def _bajar(url, espera):
    with urllib.request.urlopen(_peticion(url), timeout=espera) as respuesta:
        return respuesta.read()


def _suma_de(sumas, nombre):
    for linea in sumas.splitlines():
        partes = linea.split()
        if len(partes) == 2 and partes[1].lstrip("*") == nombre:
            return partes[0].lower()
    return None


def _es_yt_dlp(ruta):
    try:
        with zipfile.ZipFile(ruta) as z:
            return "yt_dlp/__init__.py" in z.namelist()
    except (OSError, zipfile.BadZipFile):
        return False


def _olvidar_yt_dlp():
    for nombre in list(sys.modules):
        if nombre.split(".")[0] in ("yt_dlp", "yt_dlp_ejs"):
            del sys.modules[nombre]
