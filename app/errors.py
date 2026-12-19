"""Program errors, with messages meant to be shown to the user."""

from .languages import t


class DownloadFailed(Exception):
    """The download failed. The error text can be shown as is."""


class DownloadCancelled(DownloadFailed):
    """The user pressed Cancel. Not an error to show in a dialog."""


class LoginUnavailable(DownloadFailed):
    """The site requires a login and Firefox has no valid session for it."""



def needs_login(message):
    """True if the site requires being logged in (Reddit, private videos, etc.).

    YouTube's anti-bot notice is excluded: no account is needed there, and using one
    could lead YouTube to restrict it.
    """
    return "--cookies" in message and "not a bot" not in message


def explain_error(message):
    """Turn a yt-dlp error into an understandable message."""
    if "DRM" in message:
        return t("drm")
    if "Unsupported URL" in message:
        return t("unsupported")
    if "not a bot" in message:
        return t("youtube_limited")
    return message.replace("ERROR: ", "")
