"""Keeps yt-dlp up to date without having to publish a new version of the program.

Sites like YouTube or TikTok change often and yt-dlp publishes fixes almost every week.
The copy bundled in the .exe does not change, so at startup we check GitHub and, if there
is a newer yt-dlp, we save it (about 3 MB) in %LOCALAPPDATA%\\UniversalDownloader\\yt-dlp.
That copy is then used instead of the bundled one.

If anything fails (no internet, GitHub does not answer, the file is damaged or does not
load), the bundled copy is used, so it can never work worse than without this module.
Sends nothing about the user or their downloads.
"""

import hashlib
import importlib
import json
import os
import re
import sys
import threading
import urllib.request
import zipfile

API = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
ASSET = "yt-dlp"  # release asset: pure Python zip, it can be imported directly
CHECKSUMS = "SHA2-256SUMS"
PREFIX = "yt-dlp-"  # saved as yt-dlp-<version>.zip; never overwritten while in use
KEEP = 2  # downloaded versions to keep (the current one and the previous one)
MAX_WAIT = 30  # seconds the first download waits for the check to finish


def default_folder():
    base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "UniversalDownloader", "yt-dlp")


def as_numbers(version):
    """'2026.12.12' or '2026.12.12.123456' -> (2026, 12, 12, ...). None if it is not a version."""
    if not version or not re.fullmatch(r"\d+(\.\d+)+", version.strip()):
        return None
    return tuple(int(p) for p in version.strip().split("."))


def bundled_version():
    """Version of the yt-dlp bundled in the .exe (or installed with pip), without importing it."""
    try:
        from importlib.metadata import version

        return version("yt-dlp")
    except Exception:  # noqa: BLE001
        return None


class Engine:
    """Decides which yt-dlp is used and updates it in the background."""

    def __init__(self, folder=None):
        self.folder = folder or default_folder()
        self.version = None  # version in use, once loaded
        self._checked = threading.Event()
        self._module = None
        self._lock = threading.Lock()

    # --- update (background thread) ---
    def skip_check(self):
        """Do not look for updates this time: use what there already is."""
        self._checked.set()

    def check_in_background(self):
        threading.Thread(target=self._check, daemon=True).start()

    def _check(self):
        try:
            self.update()
        except Exception:  # noqa: BLE001
            pass  # it must never get in the way of using the program
        finally:
            self._checked.set()

    def update(self):
        """Download the latest yt-dlp if it is newer than any we have. Returns its version or None."""
        with urllib.request.urlopen(_request(API), timeout=8) as response:
            job = json.load(response)
        latest = job["tag_name"]
        if not as_numbers(latest) or as_numbers(latest) <= self._best_available():
            return None
        links = {a["name"]: a["browser_download_url"] for a in job["assets"]}
        checksums = _fetch(links[CHECKSUMS], 8).decode("utf-8", "replace")
        expected = _checksum_of(checksums, ASSET)
        content = _fetch(links[ASSET], 60)
        if not expected or hashlib.sha256(content).hexdigest() != expected:
            return None  # damaged or tampered download: ignore it
        os.makedirs(self.folder, exist_ok=True)
        destination = self._path(latest)
        temp_path = destination + ".downloading"
        with open(temp_path, "wb") as f:
            f.write(content)
        if not _is_yt_dlp(temp_path):
            os.remove(temp_path)
            return None
        os.replace(temp_path, destination)
        self._clean_up()
        return latest

    # --- loading ---
    def load(self, on_wait=None):
        """Import and return the yt_dlp module: the newest one available that loads.

        The first time, it waits a little for the startup check, so that a yt-dlp
        downloaded just now is already used.
        """
        with self._lock:
            if self._module is None:
                if not self._checked.is_set():
                    if on_wait:
                        on_wait()
                    self._checked.wait(MAX_WAIT)
                self._module = self._import()
            return self._module

    def _import(self):
        bundled = bundled_version()
        for version, path in self._downloaded():
            if as_numbers(version) <= (as_numbers(bundled) or (0,)):
                break  # the bundled copy is just as new or newer
            sys.path.insert(0, path)
            try:
                importlib.invalidate_caches()
                import yt_dlp  # noqa: F401
                import yt_dlp.utils  # noqa: F401

                self.version = version
                return yt_dlp
            except Exception:  # noqa: BLE001
                # For example, it needs something the .exe does not include. Try the next one.
                sys.path.remove(path)
                _forget_yt_dlp()
        import yt_dlp
        import yt_dlp.utils  # noqa: F401

        self.version = bundled or getattr(getattr(yt_dlp, "version", None), "__version__", None)
        return yt_dlp

    # --- files ---
    def _path(self, version):
        return os.path.join(self.folder, f"{PREFIX}{version}.zip")

    def _downloaded(self):
        """[(version, path)] of the downloaded copies, newest first."""
        try:
            names = os.listdir(self.folder)
        except OSError:
            return []
        found = []
        for name in names:
            if name.startswith(PREFIX) and name.endswith(".zip"):
                version = name[len(PREFIX) : -len(".zip")]
                if as_numbers(version):
                    found.append((version, os.path.join(self.folder, name)))
        return sorted(found, key=lambda v: as_numbers(v[0]), reverse=True)

    def _best_available(self):
        versions = [as_numbers(v) for v, _ in self._downloaded()]
        versions.append(as_numbers(bundled_version()) or (0,))
        return max(versions)

    def _clean_up(self):
        for _, path in self._downloaded()[KEEP:]:
            try:
                os.remove(path)
            except OSError:
                pass  # maybe another open window is using it; it will be deleted later


def _request(url):
    return urllib.request.Request(url, headers={"User-Agent": "UniversalDownloader"})


def _fetch(url, timeout):
    with urllib.request.urlopen(_request(url), timeout=timeout) as response:
        return response.read()


def _checksum_of(checksums, name):
    for line in checksums.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].lstrip("*") == name:
            return parts[0].lower()
    return None


def _is_yt_dlp(path):
    try:
        with zipfile.ZipFile(path) as z:
            return "yt_dlp/__init__.py" in z.namelist()
    except (OSError, zipfile.BadZipFile):
        return False


def _forget_yt_dlp():
    for name in list(sys.modules):
        if name.split(".")[0] in ("yt_dlp", "yt_dlp_ejs"):
            del sys.modules[name]
