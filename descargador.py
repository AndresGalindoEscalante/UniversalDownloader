"""UniversalDownloader: a video downloader with a graphical interface, based on yt-dlp.

Works with YouTube, TikTok, Instagram, X/Twitter, Facebook, Vimeo, Reddit
and more than 1000 sites. It cannot download DRM-protected content
(Netflix, Disney+, Prime Video, Spotify, etc.).

Usage:  python descargador.py
"""

import os
import sys

# A windowed .exe has no stdout/stderr; send them to the null device so that
# yt-dlp does not fail when it tries to write messages.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

from app.ajustes import Ajustes
from app.descargador import Descargador
from app.herramientas import Herramientas
from app.idiomas import usar
from app.motor import Motor
from app.ventana import Ventana


def main():
    ajustes = Ajustes.cargar()
    usar(ajustes.idioma)  # the saved language, or the Windows one (Spanish if it is not available)
    # yt-dlp is imported on the first download, so that a newer one found at
    # startup can be used already. See app/motor.py.
    motor = Motor()
    if ajustes.actualizar_yt_dlp:
        motor.comprobar_en_segundo_plano()
    else:
        motor.no_comprobar()
    Ventana(Descargador(Herramientas(), motor), ajustes).mainloop()


if __name__ == "__main__":
    main()
