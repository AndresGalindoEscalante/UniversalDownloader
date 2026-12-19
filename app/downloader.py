"""Downloads videos with yt-dlp. Knows nothing about the window."""

import glob
import os

from .errors import (
    DownloadCancelled,
    DownloadFailed,
    LoginUnavailable,
    needs_login,
    explain_error,
)
from .languages import t


class Downloader:
    def __init__(self, tools, engine):
        self.tools = tools
        self.engine = engine  # decides which yt-dlp is used (the bundled one or a newer one)

    def download(self, url, folder, video_format, on_progress, cancel=None):
        """Download the video and return its title.

        al_progresar(percentage, text) is called as it advances, from the same thread
        that runs the download. Raises ErrorDescarga if anything fails.
        cancelar is an optional threading.Event: when it is set, the download stops at the
        next progress step, the partial files are deleted and DescargaCancelada is raised.
        """
        try:
            yt_dlp = self.engine.load(lambda: on_progress(0, t("preparing")))
        except Exception as e:  # noqa: BLE001
            raise DownloadFailed(t("yt_dlp_error", error=e)) from e
        partial_files = set()  # files this download started writing
        opts = self._ydl_options(folder, video_format, on_progress, cancel, partial_files)
        try:
            self._check_cancelled(cancel)
            os.makedirs(folder, exist_ok=True)
            try:
                info = self._download(yt_dlp, url, opts)
            except yt_dlp.utils.DownloadError as e:
                if not needs_login(str(e)):
                    raise
                on_progress(0, t("needs_login"))
                info = self._download_with_login(yt_dlp, url, opts)
        except DownloadCancelled:
            _delete_partial_files(partial_files)
            raise
        except DownloadFailed:
            raise
        except yt_dlp.utils.DownloadError as e:
            raise DownloadFailed(explain_error(str(e))) from e
        except Exception as e:  # noqa: BLE001
            raise DownloadFailed(t("unexpected_error", error=e)) from e
        return info.get("title", t("video")) if info else t("video")

    def _ydl_options(self, folder, video_format, on_progress, cancel, partial_files):
        def progress(d):
            self._check_cancelled(cancel)
            if d["status"] == "downloading":
                partial_files.update(n for n in (d.get("filename"), d.get("tmpfilename")) if n)
            self._report_progress(d, on_progress)

        return {
            "outtmpl": os.path.join(folder, "%(title).150B [%(id)s].%(ext)s"),
            "progress_hooks": [progress],
            # Also checked before each step after downloading (joining video and audio, MP3...).
            "postprocessor_hooks": [lambda _d: self._check_cancelled(cancel)],
            "noplaylist": True,
            "quiet": True,
            "noprogress": True,
            "no_warnings": True,
            "windowsfilenames": True,
            **self.tools.options(),
            **video_format.options(self.tools.has_ffmpeg),
        }

    @staticmethod
    def _download(yt_dlp, url, opts):
        with yt_dlp.YoutubeDL(opts) as ydl:
            return ydl.extract_info(url, download=True)

    @staticmethod
    def _download_with_login(yt_dlp, url, opts):
        # yt-dlp sends each site only its own cookies.
        with yt_dlp.YoutubeDL({**opts, "cookiesfrombrowser": ("firefox",)}) as ydl:
            try:
                ydl.cookiejar  # forces the Firefox cookies to be read
            except Exception as e:  # noqa: BLE001
                raise LoginUnavailable(t("no_firefox")) from e
            try:
                return ydl.extract_info(url, download=True)
            except yt_dlp.utils.DownloadError as e:
                if needs_login(str(e)):
                    raise LoginUnavailable(t("no_login")) from e
                raise

    @staticmethod
    def _check_cancelled(cancel):
        if cancel is not None and cancel.is_set():
            raise DownloadCancelled(t("cancelled"))

    @staticmethod
    def _report_progress(d, on_progress):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            done = d.get("downloaded_bytes", 0)
            pct = done * 100 / total if total else 0
            speed = d.get("_speed_str", "").strip()
            eta = d.get("_eta_str", "").strip()
            on_progress(pct, t("downloading", pct=f"{pct:.1f}", speed=speed, time=eta))
        elif d["status"] == "finished":
            on_progress(100, t("processing"))


def _delete_partial_files(names):
    """Delete what a cancelled download left behind: .part files, fragments and pieces.

    Only files that this download was writing are touched, never one that already existed.
    """
    for name in names:
        candidates = [name, name + ".part", name + ".ytdl"]
        candidates += glob.glob(glob.escape(name) + "*-Frag*")
        for path in candidates:
            try:
                os.remove(path)
            except OSError:
                pass  # already gone, or still locked; nothing else to do
