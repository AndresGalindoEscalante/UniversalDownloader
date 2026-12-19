"""Program errors, with messages meant to be shown to the user."""

from .idiomas import t


class ErrorDescarga(Exception):
    """The download failed. The error text can be shown as is."""


class DescargaCancelada(ErrorDescarga):
    """The user pressed Cancel. Not an error to show in a dialog."""


class SesionNoDisponible(ErrorDescarga):
    """The site requires a login and Firefox has no valid session for it."""



def pide_sesion(mensaje):
    """True if the site requires being logged in (Reddit, private videos, etc.).

    YouTube's anti-bot notice is excluded: no account is needed there, and using one
    could lead YouTube to restrict it.
    """
    return "--cookies" in mensaje and "not a bot" not in mensaje


def traducir(mensaje):
    """Turn a yt-dlp error into an understandable message."""
    if "DRM" in mensaje:
        return t("drm")
    if "Unsupported URL" in mensaje:
        return t("no_compatible")
    if "not a bot" in mensaje:
        return t("youtube_limitado")
    return mensaje.replace("ERROR: ", "")
