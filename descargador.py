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

try:
    import yt_dlp  # noqa: F401
except ImportError:
    print("Falta yt-dlp. Instálalo con:  python -m pip install -U yt-dlp")
    sys.exit(1)

from app.descargador import Descargador
from app.herramientas import Herramientas
from app.ventana import Ventana


def main():
    Ventana(Descargador(Herramientas())).mainloop()


if __name__ == "__main__":
    main()
