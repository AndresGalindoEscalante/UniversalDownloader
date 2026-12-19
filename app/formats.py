"""Formats in the drop-down list. To add one, include it in FORMATS and name it in app/languages."""

from dataclasses import dataclass

from .languages import t

# Prefers H.264 video and AAC (m4a) audio: what phones, TVs, messaging apps
# and almost any player accept. On YouTube it goes up to 1080p.
COMPATIBLE_SORT = ("vcodec:h264", "res", "acodec:m4a")


@dataclass(frozen=True)
class Format:
    key: str  # saved in the settings; the visible name comes from app/languages
    with_ffmpeg: str  # yt-dlp selector when video and audio can be merged
    without_ffmpeg: str  # selector when a single file must be downloaded
    compatible: bool = False
    audio_only: bool = False

    @property
    def name(self):
        """Name in the current language."""
        return t("format_" + self.key)

    def options(self, has_ffmpeg):
        """yt-dlp options for this format."""
        opts = {"format": self.with_ffmpeg if has_ffmpeg else self.without_ffmpeg}
        if self.compatible:
            opts["format_sort"] = list(COMPATIBLE_SORT)
        if has_ffmpeg and self.audio_only:
            opts["postprocessors"] = [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}
            ]
        elif has_ffmpeg:
            opts["merge_output_format"] = "mp4"
        return opts


COMPATIBLE = Format("compatible", "bv*+ba/b", "b", compatible=True)
# The best available (usually VP9 or AV1); some apps and players do not accept it.
BEST = Format("best", "bv*+ba/b", "b")
HD_720 = Format(
    "720p", "bv*[height<=720]+ba/b[height<=720]/b", "b[height<=720]/b", compatible=True
)
AUDIO = Format("audio", "bestaudio/best", "bestaudio/best", audio_only=True)

FORMATS = (COMPATIBLE, BEST, HD_720, AUDIO)
DEFAULT = COMPATIBLE


def by_key(key):
    return next((f for f in FORMATS if f.key == key), DEFAULT)
