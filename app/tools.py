"""Locates the external programs yt-dlp needs: ffmpeg and Deno."""

import os
import shutil
import sys


class Tools:
    def __init__(self):
        # When built as an .exe (PyInstaller), ffmpeg and deno are bundled inside,
        # in the temporary folder sys._MEIPASS/bin.
        self.bundled_folder = os.path.join(getattr(sys, "_MEIPASS", ""), "bin")
        self.ffmpeg = self._find("ffmpeg")
        self.deno = self._find("deno") or self._deno_from_pip()

    @property
    def has_ffmpeg(self):
        return self.ffmpeg is not None

    def options(self):
        """yt-dlp options that make it use these programs."""
        opts = {}
        if self.deno:
            # YouTube needs a JavaScript engine.
            opts["js_runtimes"] = {"deno": {"path": self.deno}}
        if self.ffmpeg:
            opts["ffmpeg_location"] = self.ffmpeg
        return opts

    def _find(self, program):
        """Look for the copy bundled in the .exe first, then in the PATH."""
        bundled = os.path.join(self.bundled_folder, program + ".exe")
        if os.path.isfile(bundled):
            return bundled
        return shutil.which(program)

    @staticmethod
    def _deno_from_pip():
        try:
            import deno

            return deno.find_deno_bin()
        except Exception:  # noqa: BLE001
            return None
