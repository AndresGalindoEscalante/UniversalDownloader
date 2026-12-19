"""Options window: default folder and format, language, and automatic updates."""

import os
import tkinter as tk
from tkinter import filedialog, ttk

from .theme import ACCENT, BORDER, CARD
from .formats import FORMATS, by_key
from .languages import AUTOMATIC, LANGUAGES, t


def choose_folder(parent, initial):
    """Open the Windows folder picker. Returns the chosen folder, or None if cancelled."""
    folder = filedialog.askdirectory(
        parent=parent, initialdir=initial, mustexist=True, title=t("browse_title")
    )
    return os.path.normpath(folder) if folder else None


class OptionsWindow(tk.Toplevel):
    """Modal window. Calls on_save(settings, language_changed) when the user presses Save."""

    def __init__(self, window, settings, on_save):
        super().__init__(window)
        self.settings = settings
        self.on_save = on_save
        self.title(t("options"))
        self.transient(window)
        self.resizable(False, False)
        px = window.theme.px
        self._styles(window.theme)

        self.folder = tk.StringVar(value=settings.folder)
        self.video_format = tk.StringVar(value=by_key(settings.video_format).name)
        # Each language in its own name, so that anyone can find theirs.
        self.languages = {t("language_automatic"): AUTOMATIC, **{m.NAME: c for c, m in LANGUAGES.items()}}
        self.language = tk.StringVar(value=next(n for n, c in self.languages.items() if c == settings.language))
        self.update_yt_dlp = tk.BooleanVar(value=settings.update_yt_dlp)
        self.notify_new_versions = tk.BooleanVar(value=settings.notify_new_versions)

        frame = ttk.Frame(self, style="Card.TFrame", padding=(px(28), px(22)))
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1, minsize=px(420))
        entry_font = window.theme.normal
        space = (0, px(14))

        ttk.Label(frame, text=t("download_folder"), style="Field.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, px(6))
        )
        ttk.Entry(frame, textvariable=self.folder, font=entry_font).grid(row=1, column=0, sticky="ew", pady=space)
        ttk.Button(frame, text=t("browse"), command=self._choose).grid(
            row=1, column=1, sticky="nsew", padx=(px(10), 0), pady=space
        )

        ttk.Label(frame, text=t("default_format"), style="Field.TLabel").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(0, px(6))
        )
        ttk.Combobox(
            frame, textvariable=self.video_format, values=[f.name for f in FORMATS], state="readonly", font=entry_font
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=space)

        ttk.Label(frame, text=t("language"), style="Field.TLabel").grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(0, px(6))
        )
        ttk.Combobox(
            frame, textvariable=self.language, values=list(self.languages), state="readonly", font=entry_font
        ).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(0, px(20)))

        ttk.Checkbutton(
            frame, text=t("update_yt_dlp"), variable=self.update_yt_dlp
        ).grid(row=6, column=0, columnspan=2, sticky="w", pady=(0, px(8)))
        ttk.Checkbutton(
            frame, text=t("notify_new_versions"), variable=self.notify_new_versions
        ).grid(row=7, column=0, columnspan=2, sticky="w", pady=(0, px(22)))

        buttons = ttk.Frame(frame, style="Options.TFrame")
        buttons.grid(row=8, column=0, columnspan=2, sticky="e")
        ttk.Button(buttons, text=t("save"), style="Options.Primary.TButton", command=self._save).grid(
            row=0, column=0, padx=(0, px(10))
        )
        ttk.Button(buttons, text=t("cancel"), command=self.destroy).grid(row=0, column=1)

        self.bind("<Escape>", lambda _e: self.destroy())
        self.bind("<Return>", lambda _e: self._save())
        self._center(window)
        self.grab_set()  # modal: the main window waits until this one closes
        self.focus_set()

    @staticmethod
    def _styles(theme):
        px, conf = theme.px, theme.ttk.configure
        conf("Options.TFrame", background=CARD)
        # Same size as the other buttons, with the colors of the main one.
        conf("Options.Primary.TButton", padding=(px(16), px(8)))
        conf("TCheckbutton", background=CARD, indicatorbackground=CARD, indicatorforeground=ACCENT,
             indicatormargin=(0, 0, px(8), 0), indicatorsize=px(16), bordercolor=BORDER)
        theme.ttk.map("TCheckbutton", background=[("active", CARD)],
                       indicatorbackground=[("pressed", BORDER), ("selected", CARD)])

    def _choose(self):
        folder = choose_folder(self, self.folder.get())
        if folder:
            self.folder.set(folder)

    def _save(self):
        self.settings.folder = self.folder.get().strip() or self.settings.folder
        self.settings.video_format = next((f.key for f in FORMATS if f.name == self.video_format.get()),
                                    self.settings.video_format)
        language = self.languages.get(self.language.get(), self.settings.language)
        language_changed = language != self.settings.language
        self.settings.language = language
        self.settings.update_yt_dlp = self.update_yt_dlp.get()
        self.settings.notify_new_versions = self.notify_new_versions.get()
        self.destroy()  # first, so that the main window can be rebuilt without it on top
        self.on_save(self.settings, language_changed)

    def _center(self, window):
        self.update_idletasks()
        x = window.winfo_rootx() + (window.winfo_width() - self.winfo_reqwidth()) // 2
        y = window.winfo_rooty() + (window.winfo_height() - self.winfo_reqheight()) // 2
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
