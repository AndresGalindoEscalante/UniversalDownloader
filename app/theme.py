"""Window appearance: colors, fonts and scaling to any screen."""

import ctypes
import os
import sys
from tkinter import font, ttk

BACKGROUND = "#eef1f7"
CARD = "#ffffff"
BORDER = "#cfd6e4"
TEXT = "#1c2434"
MUTED_TEXT = "#5a6478"
ACCENT = "#2f57d0"
ACCENT_DARK = "#2446ad"
DISABLED = "#a9b4cf"
WARNING = "#8f4f00"

# In the .exe, res/ is bundled inside (sys._MEIPASS); otherwise it sits next to app/.
ROOT = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ICON = os.path.join(ROOT, "res", "icon.ico")

# Window size (at 96 dpi) that the base measurements are designed for.
BASE_WIDTH, BASE_HEIGHT = 1100, 640
MIN_SCALE, MAX_SCALE = 0.8, 1.5


def enable_high_dpi():
    """Ask Windows for true sharpness on 2K/4K screens. Must be called before creating the window."""
    if sys.platform != "win32":
        return
    try:
        # -4: each monitor uses its own scale (Windows 10 or later).
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except (AttributeError, OSError):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass


def set_icon(window):
    """Set the icon of the window, its dialogs and the taskbar."""
    if sys.platform != "win32" or not os.path.isfile(ICON):
        return
    try:
        # Without its own identifier, the taskbar would show the Python icon.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("UniversalDownloader")
    except (AttributeError, OSError):
        pass
    window.iconbitmap(default=ICON)


def monitor_scale(window):
    """Windows scale of the monitor the window is on (1.0 = 100%)."""
    if sys.platform == "win32":
        try:
            return (ctypes.windll.user32.GetDpiForWindow(window.winfo_id()) or 96) / 96
        except (AttributeError, OSError):
            pass
    return 1.0


def compute_scale(width, height, monitor):
    """Combine the monitor scale with the space available in the window."""
    space = min(width / monitor / BASE_WIDTH, height / monitor / BASE_HEIGHT)
    return monitor * max(MIN_SCALE, min(MAX_SCALE, space))


class Theme:
    def __init__(self, window):
        self.scale = None
        self.normal = font.Font(window, family="Segoe UI")
        self.bold = font.Font(window, family="Segoe UI", weight="bold")
        self.title = font.Font(window, family="Segoe UI", weight="bold")
        self.ttk = ttk.Style(window)
        self.ttk.theme_use("clam")
        window.configure(background=BACKGROUND)
        window.option_add("*TCombobox*Listbox.font", self.normal)
        window.option_add("*TCombobox*Listbox.background", CARD)
        window.option_add("*TCombobox*Listbox.foreground", TEXT)
        window.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
        self._colors()

    def px(self, size):
        return round(size * self.scale)

    def apply(self, scale):
        """Adjust fonts and sizes. Returns False if they were already at that scale."""
        if self.scale == scale:
            return False
        self.scale = scale
        # In tkinter, a negative size means pixels.
        self.normal.configure(size=-self.px(15))
        self.bold.configure(size=-self.px(15))
        self.title.configure(size=-self.px(27))
        px, conf = self.px, self.ttk.configure
        conf("TEntry", padding=(px(10), px(8)))
        conf("TCombobox", padding=(px(10), px(8)), arrowsize=px(22))
        conf("TButton", padding=(px(16), px(8)))
        conf("Primary.TButton", padding=(px(16), px(12)))
        conf("Horizontal.TProgressbar", arrowsize=px(12))  # in this theme, it sets the thickness
        return True

    def _colors(self):
        conf, style_map = self.ttk.configure, self.ttk.map
        conf(".", background=CARD, foreground=TEXT, font=self.normal)
        conf("Card.TFrame", background=CARD, bordercolor=BORDER, relief="solid", borderwidth=1)
        conf("Title.TLabel", font=self.title)
        conf("Field.TLabel", font=self.bold)
        conf("Muted.TLabel", foreground=MUTED_TEXT)
        conf("Warning.TLabel", foreground=WARNING)
        for field in ("TEntry", "TCombobox"):
            conf(field, fieldbackground=CARD, bordercolor=BORDER, lightcolor=CARD, darkcolor=CARD)
            style_map(field, bordercolor=[("focus", ACCENT)], lightcolor=[("focus", ACCENT)])
        conf("TCombobox", background=CARD, arrowcolor=MUTED_TEXT)
        style_map(
            "TCombobox",
            fieldbackground=[("readonly", CARD)],
            background=[("readonly", CARD)],
            selectbackground=[("readonly", CARD)],
            selectforeground=[("readonly", TEXT)],
            # clam paints the text white when a read-only list has the focus, as it happens
            # after closing it, which made the choice invisible on the white field.
            foreground=[("readonly", TEXT)],
        )
        conf("TButton", background=BACKGROUND, bordercolor=BORDER, lightcolor=BACKGROUND, darkcolor=BACKGROUND, focuscolor=ACCENT)
        style_map("TButton", background=[("pressed", BORDER), ("active", "#e0e6f2")])
        conf(
            "Primary.TButton",
            font=self.bold,
            background=ACCENT,
            foreground="#ffffff",
            bordercolor=ACCENT,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
            focuscolor="#ffffff",
        )
        changes = [("disabled", DISABLED), ("pressed", ACCENT_DARK), ("active", ACCENT_DARK)]
        style_map(
            "Primary.TButton",
            background=changes,
            bordercolor=changes,
            lightcolor=changes,
            darkcolor=changes,
            foreground=[("disabled", "#ffffff")],
        )
        conf(
            "Horizontal.TProgressbar",
            background=ACCENT,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
            troughcolor=BACKGROUND,
            bordercolor=BORDER,
        )
