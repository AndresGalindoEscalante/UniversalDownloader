"""UniversalDownloader: a video downloader with a graphical interface, based on yt-dlp.

Works with YouTube, TikTok, Instagram, X/Twitter, Facebook, Vimeo, Reddit
and more than 1000 sites. It cannot download DRM-protected content
(Netflix, Disney+, Prime Video, Spotify, etc.).

Usage:  python main.py
"""

import os
import sys

# A windowed .exe has no stdout/stderr; send them to the null device so that
# yt-dlp does not fail when it tries to write messages.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

from app.settings import Settings
from app.downloader import Downloader
from app.tools import Tools
from app.languages import use
from app.engine import Engine
from app.window import MainWindow


def main():
    settings = Settings.load()
    use(settings.language)  # the saved language, or the Windows one (Spanish if it is not available)
    # yt-dlp is imported on the first download, so that a newer one found at
    # startup can be used already. See app/engine.py.
    engine = Engine()
    if settings.update_yt_dlp:
        engine.check_in_background()
    else:
        engine.skip_check()
    MainWindow(Downloader(Tools(), engine), settings).mainloop()


if __name__ == "__main__":
    main()
