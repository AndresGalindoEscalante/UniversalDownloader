"""Locates the external programs yt-dlp needs: ffmpeg and Deno."""

import os
import shutil
import sys


class Herramientas:
    def __init__(self):
        # When built as an .exe (PyInstaller), ffmpeg and deno are bundled inside,
        # in the temporary folder sys._MEIPASS/bin.
        self.carpeta_interna = os.path.join(getattr(sys, "_MEIPASS", ""), "bin")
        self.ffmpeg = self._buscar("ffmpeg")
        self.deno = self._buscar("deno") or self._deno_de_pip()

    @property
    def tiene_ffmpeg(self):
        return self.ffmpeg is not None

    def opciones(self):
        """yt-dlp options that make it use these programs."""
        opts = {}
        if self.deno:
            # YouTube needs a JavaScript engine.
            opts["js_runtimes"] = {"deno": {"path": self.deno}}
        if self.ffmpeg:
            opts["ffmpeg_location"] = self.ffmpeg
        return opts

    def _buscar(self, programa):
        """Look for the copy bundled in the .exe first, then in the PATH."""
        interno = os.path.join(self.carpeta_interna, programa + ".exe")
        if os.path.isfile(interno):
            return interno
        return shutil.which(programa)

    @staticmethod
    def _deno_de_pip():
        try:
            import deno

            return deno.find_deno_bin()
        except Exception:  # noqa: BLE001
            return None
