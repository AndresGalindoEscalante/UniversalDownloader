"""Formats in the drop-down list. To add one, just include it in FORMATOS."""

from dataclasses import dataclass

# Prefers H.264 video and AAC (m4a) audio: what WhatsApp, Instagram, phones and
# almost any player accept. On YouTube it goes up to 1080p.
ORDEN_COMPATIBLE = ("vcodec:h264", "res", "acodec:m4a")


@dataclass(frozen=True)
class Formato:
    nombre: str
    con_ffmpeg: str  # yt-dlp selector when video and audio can be merged
    sin_ffmpeg: str  # selector when a single file must be downloaded
    compatible: bool = False
    solo_audio: bool = False

    def opciones(self, tiene_ffmpeg):
        """yt-dlp options for this format."""
        opts = {"format": self.con_ffmpeg if tiene_ffmpeg else self.sin_ffmpeg}
        if self.compatible:
            opts["format_sort"] = list(ORDEN_COMPATIBLE)
        if tiene_ffmpeg and self.solo_audio:
            opts["postprocessors"] = [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}
            ]
        elif tiene_ffmpeg:
            opts["merge_output_format"] = "mp4"
        return opts


COMPATIBLE = Formato("Video compatible (WhatsApp, móvil)", "bv*+ba/b", "b", compatible=True)
# The best available (usually VP9 or AV1); WhatsApp and some players do not accept it.
MAXIMA = Formato("Video máxima calidad (4K, VP9/AV1)", "bv*+ba/b", "b")
HD_720 = Formato(
    "Video 720p", "bv*[height<=720]+ba/b[height<=720]/b", "b[height<=720]/b", compatible=True
)
AUDIO = Formato("Solo audio", "bestaudio/best", "bestaudio/best", solo_audio=True)

FORMATOS = (COMPATIBLE, MAXIMA, HD_720, AUDIO)
POR_DEFECTO = COMPATIBLE


def por_nombre(nombre):
    return next(f for f in FORMATOS if f.nombre == nombre)
