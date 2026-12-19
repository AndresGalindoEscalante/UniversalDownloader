"""User preferences, saved between uses in %LOCALAPPDATA%\\UniversalDownloader\\settings.json."""

import json
import os
from dataclasses import asdict, dataclass, fields

from .formats import DEFAULT, FORMATS
from .languages import AUTOMATIC, LANGUAGES


def data_folder():
    base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    return os.path.join(base, "UniversalDownloader")


@dataclass
class Settings:
    folder: str = os.path.join(os.path.expanduser("~"), "Downloads")
    video_format: str = DEFAULT.key  # Format.key (app/formats.py)
    language: str = AUTOMATIC  # language code (app/languages), or "" to follow Windows
    update_yt_dlp: bool = True  # download newer yt-dlp versions at startup (app/engine.py)
    notify_new_versions: bool = True  # tell the user about new versions of the program

    @classmethod
    def load(cls, path=None):
        """Read the saved preferences. Anything missing or damaged gets its default value."""
        settings = cls()
        try:
            with open(path or _path(), encoding="utf-8") as f:
                saved = json.load(f)
        except (OSError, ValueError):
            return settings
        if isinstance(saved, dict):
            for field in fields(cls):
                value = saved.get(field.name)
                if isinstance(value, type(getattr(settings, field.name))):
                    setattr(settings, field.name, value)
        if settings.video_format not in [f.key for f in FORMATS]:
            settings.video_format = DEFAULT.key  # a format that no longer exists
        if settings.language not in LANGUAGES:
            settings.language = AUTOMATIC
        return settings

    def save(self, path=None):
        """Save the preferences. If it cannot (full disk, no permission), it simply does not."""
        path = path or _path()
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            temp_path = path + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(asdict(self), f, ensure_ascii=False, indent=2)
            os.replace(temp_path, path)
        except OSError:
            pass


def _path():
    return os.path.join(data_folder(), "settings.json")
