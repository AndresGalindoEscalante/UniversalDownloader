"""Checks GitHub for a newer release. Sends nothing about the user or their downloads."""

import json
import re
import urllib.request

# Increase it before building a release, and use the same number as the release tag.
VERSION = "1.2.0"

REPOSITORY = "AndresGalindoEscalante/UniversalDownloader"
API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
PAGE = f"https://github.com/{REPOSITORY}/releases/latest"


def as_numbers(version):
    """'1.2.0' or 'v1.2' -> (1, 2, 0). None if it is not a version number."""
    parts = re.fullmatch(r"v?(\d+)\.(\d+)(?:\.(\d+))?", version.strip(), re.IGNORECASE)
    return tuple(int(p or 0) for p in parts.groups()) if parts else None


def find_new_version():
    """Return the latest version number if it is newer than this one, otherwise None.

    Without internet, or if GitHub does not answer, it simply returns None: this check
    must never get in the way of using the program.
    """
    request = urllib.request.Request(API, headers={"User-Agent": "UniversalDownloader"})
    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            latest = as_numbers(json.load(response)["tag_name"])
    except Exception:  # noqa: BLE001
        return None
    if latest and latest > as_numbers(VERSION):
        return ".".join(map(str, latest))
    return None
