"""Downloads videos with yt-dlp. Knows nothing about the window."""

import glob
import os

from .errores import (
    DescargaCancelada,
    ErrorDescarga,
    SesionNoDisponible,
    pide_sesion,
    traducir,
)
from .idiomas import t


class Descargador:
    def __init__(self, herramientas, motor):
        self.herramientas = herramientas
        self.motor = motor  # decides which yt-dlp is used (the bundled one or a newer one)

    def descargar(self, url, carpeta, formato, al_progresar, cancelar=None):
        """Download the video and return its title.

        al_progresar(percentage, text) is called as it advances, from the same thread
        that runs the download. Raises ErrorDescarga if anything fails.
        cancelar is an optional threading.Event: when it is set, the download stops at the
        next progress step, the partial files are deleted and DescargaCancelada is raised.
        """
        try:
            yt_dlp = self.motor.cargar(lambda: al_progresar(0, t("preparando")))
        except Exception as e:  # noqa: BLE001
            raise ErrorDescarga(t("error_yt_dlp", error=e)) from e
        parciales = set()  # files this download started writing
        opts = self._opciones(carpeta, formato, al_progresar, cancelar, parciales)
        try:
            self._comprobar(cancelar)
            os.makedirs(carpeta, exist_ok=True)
            try:
                info = self._bajar(yt_dlp, url, opts)
            except yt_dlp.utils.DownloadError as e:
                if not pide_sesion(str(e)):
                    raise
                al_progresar(0, t("pide_sesion"))
                info = self._bajar_con_sesion(yt_dlp, url, opts)
        except DescargaCancelada:
            _borrar_parciales(parciales)
            raise
        except ErrorDescarga:
            raise
        except yt_dlp.utils.DownloadError as e:
            raise ErrorDescarga(traducir(str(e))) from e
        except Exception as e:  # noqa: BLE001
            raise ErrorDescarga(t("error_inesperado", error=e)) from e
        return info.get("title", t("video")) if info else t("video")

    def _opciones(self, carpeta, formato, al_progresar, cancelar, parciales):
        def progreso(d):
            self._comprobar(cancelar)
            if d["status"] == "downloading":
                parciales.update(n for n in (d.get("filename"), d.get("tmpfilename")) if n)
            self._progreso(d, al_progresar)

        return {
            "outtmpl": os.path.join(carpeta, "%(title).150B [%(id)s].%(ext)s"),
            "progress_hooks": [progreso],
            # Also checked before each step after downloading (joining video and audio, MP3...).
            "postprocessor_hooks": [lambda _d: self._comprobar(cancelar)],
            "noplaylist": True,
            "quiet": True,
            "noprogress": True,
            "no_warnings": True,
            "windowsfilenames": True,
            **self.herramientas.opciones(),
            **formato.opciones(self.herramientas.tiene_ffmpeg),
        }

    @staticmethod
    def _bajar(yt_dlp, url, opts):
        with yt_dlp.YoutubeDL(opts) as ydl:
            return ydl.extract_info(url, download=True)

    @staticmethod
    def _bajar_con_sesion(yt_dlp, url, opts):
        # yt-dlp sends each site only its own cookies.
        with yt_dlp.YoutubeDL({**opts, "cookiesfrombrowser": ("firefox",)}) as ydl:
            try:
                ydl.cookiejar  # forces the Firefox cookies to be read
            except Exception as e:  # noqa: BLE001
                raise SesionNoDisponible(t("sin_firefox")) from e
            try:
                return ydl.extract_info(url, download=True)
            except yt_dlp.utils.DownloadError as e:
                if pide_sesion(str(e)):
                    raise SesionNoDisponible(t("sin_sesion")) from e
                raise

    @staticmethod
    def _comprobar(cancelar):
        if cancelar is not None and cancelar.is_set():
            raise DescargaCancelada(t("cancelada"))

    @staticmethod
    def _progreso(d, al_progresar):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            hecho = d.get("downloaded_bytes", 0)
            pct = hecho * 100 / total if total else 0
            vel = d.get("_speed_str", "").strip()
            eta = d.get("_eta_str", "").strip()
            al_progresar(pct, t("descargando", pct=f"{pct:.1f}", velocidad=vel, tiempo=eta))
        elif d["status"] == "finished":
            al_progresar(100, t("procesando"))


def _borrar_parciales(nombres):
    """Delete what a cancelled download left behind: .part files, fragments and pieces.

    Only files that this download was writing are touched, never one that already existed.
    """
    for nombre in nombres:
        candidatos = [nombre, nombre + ".part", nombre + ".ytdl"]
        candidatos += glob.glob(glob.escape(nombre) + "*-Frag*")
        for ruta in candidatos:
            try:
                os.remove(ruta)
            except OSError:
                pass  # already gone, or still locked; nothing else to do
