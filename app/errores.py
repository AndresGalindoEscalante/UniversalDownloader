"""Program errors, with messages meant to be shown to the user."""


class ErrorDescarga(Exception):
    """The download failed. The error text can be shown as is."""


class DescargaCancelada(ErrorDescarga):
    """The user pressed Cancel. Not an error to show in a dialog."""


class SesionNoDisponible(ErrorDescarga):
    """The site requires a login and Firefox has no valid session for it."""


SIN_FIREFOX = (
    "Este sitio pide iniciar sesión y no se pudo leer la de Firefox.\n\n"
    "Instala Firefox, inicia sesión en el sitio y vuelve a pulsar Descargar."
)
SIN_SESION = (
    "Este sitio pide iniciar sesión.\n\n"
    "Abre Firefox, inicia sesión en el sitio y vuelve a pulsar Descargar. "
    "Solo hace falta la primera vez."
)


def pide_sesion(mensaje):
    """True if the site requires being logged in (Reddit, private videos, etc.).

    YouTube's anti-bot notice is excluded: no account is needed there, and using one
    could lead YouTube to restrict it.
    """
    return "--cookies" in mensaje and "not a bot" not in mensaje


def traducir(mensaje):
    """Turn a yt-dlp error into an understandable message."""
    if "DRM" in mensaje:
        return "Este video está protegido con DRM y no se puede descargar."
    if "Unsupported URL" in mensaje:
        return "Esta página no es compatible o no contiene un video."
    if "not a bot" in mensaje:
        return "YouTube ha limitado las descargas por ahora. Espera un rato y vuelve a intentarlo."
    return mensaje.replace("ERROR: ", "")
