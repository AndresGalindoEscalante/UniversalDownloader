"""Program window: buttons, progress bar and messages."""

import os
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

from .updates import PAGE, find_new_version
from .errors import DownloadCancelled, DownloadFailed
from .theme import Theme, enable_high_dpi, compute_scale, monitor_scale, set_icon
from .formats import FORMATS, DEFAULT, by_key
from .languages import t, use
from .options import OptionsWindow


class MainWindow(tk.Tk):
    def __init__(self, downloader, settings):
        enable_high_dpi()
        super().__init__()
        self.downloader = downloader
        self.settings = settings  # saved preferences (app/settings.py)
        self.title("UniversalDownloader")
        set_icon(self)

        self.url = tk.StringVar()
        self.folder = tk.StringVar(value=settings.folder)
        # Shows the format name in the current language; settings.video_format keeps its key.
        self.video_format = tk.StringVar(value=by_key(settings.video_format).name)  # the folder is chosen in Options
        self.status = tk.StringVar(value=t("ready_hint"))
        self.busy = False
        self.new_version = None
        self.cancel_event = threading.Event()  # set by the Cancel button

        self.theme = Theme(self)
        self.spacings = []  # (widget, column, space above, space below) at scale 1
        self.rows = 0
        self.wrapping_labels = []  # labels that wrap according to the width
        self.pending_layout = None
        self.build_widgets()
        self.fill_screen()
        self.relayout()
        self.bind("<Configure>", self.on_resize)
        self.bind("<Return>", lambda _e: self.start())
        self.protocol("WM_DELETE_WINDOW", self.close)
        if settings.notify_new_versions:
            # Once the window is already on screen, so that it never delays the start.
            self.after(500, lambda: threading.Thread(target=self.check_version, daemon=True).start())

    # --- construction ---
    def build_widgets(self):
        self.card = ttk.Frame(self, style="Card.TFrame")
        self.card.columnconfigure(0, weight=1)

        options_button = ttk.Button(self.card, text=t("options"), command=self.open_options)
        self.add_row(ttk.Label(self.card, text="UniversalDownloader", style="Title.TLabel"), options_button)
        options_button.grid_configure(sticky="e")
        self.add_row(
            ttk.Label(self.card, text=t("subtitle"), style="Muted.TLabel"),
            above=2,
            below=22,
        )

        self.version_label = ttk.Label(self.card, style="Field.TLabel")
        self.version_notice = (
            self.version_label,
            ttk.Button(self.card, text=t("get_new_version"), command=lambda: webbrowser.open(PAGE)),
        )
        self.add_row(*self.version_notice, below=18)
        for control in self.version_notice:
            control.grid_remove()  # hidden until a new version is found

        self.add_label(t("link"))
        entry = ttk.Entry(self.card, textvariable=self.url, font=self.theme.normal)
        self.add_row(entry, ttk.Button(self.card, text=t("paste"), command=self.paste), below=16)
        entry.focus()

        self.add_label(t("format"))
        names = [f.name for f in FORMATS]
        dropdown = ttk.Combobox(
            self.card, textvariable=self.video_format, values=names, state="readonly", font=self.theme.normal
        )
        dropdown.bind("<<ComboboxSelected>>", lambda _e: self.save_settings())
        self.add_row(dropdown, below=24)

        self.button = ttk.Button(
            self.card, text=t("download"), style="Primary.TButton", command=self.start
        )
        self.add_row(self.button, below=16)

        self.progress_bar = ttk.Progressbar(self.card, maximum=100)
        self.add_row(self.progress_bar, below=10)

        status_label = ttk.Label(self.card, textvariable=self.status, style="Muted.TLabel")
        open_folder_button = ttk.Button(self.card, text=t("open_folder"), command=self.open_folder)
        self.add_row(status_label, open_folder_button)
        self.wrapping_labels.append((status_label, open_folder_button))

        if not self.downloader.tools.has_ffmpeg:
            warning = ttk.Label(
                self.card,
                style="Warning.TLabel",
                text=t("no_ffmpeg"),
            )
            self.add_row(warning, above=16)
            self.wrapping_labels.append((warning, None))

    def rebuild_widgets(self):
        """Build the window again, for example in another language, keeping what it shows."""
        progress = self.progress_bar["value"]
        self.card.destroy()
        self.spacings, self.rows, self.wrapping_labels = [], 0, []
        self.build_widgets()
        self.progress_bar["value"] = progress
        if self.cancel_event.is_set() and self.busy:
            self.button.configure(text=t("cancel"), command=self.cancel_download)
            self.button.state(["disabled"])
            self.status.set(t("cancelling"))
        elif self.busy:
            self.button.configure(text=t("cancel"), command=self.cancel_download)
        else:
            self.status.set(t("ready_hint"))
        if self.new_version:
            self.show_new_version(self.new_version)
        self.theme.scale = None  # forces fonts and spacing to be applied to the new widgets
        self.relayout()

    def add_label(self, text):
        self.add_row(ttk.Label(self.card, text=text, style="Field.TLabel"), below=6)

    def add_row(self, control, side=None, above=0, below=0):
        """Add a row: a full-width widget, or one with a button on its right."""
        control.grid(row=self.rows, column=0, columnspan=1 if side else 2, sticky="ew")
        self.spacings.append((control, 0, above, below))
        if side:
            side.grid(row=self.rows, column=1, sticky="nsew")
            self.spacings.append((side, 1, above, below))
        self.rows += 1

    # --- size ---
    def fill_screen(self):
        """Open the window maximized, without covering the taskbar."""
        monitor = monitor_scale(self)
        self.minsize(round(560 * monitor), round(540 * monitor))
        # Size it returns to when the user presses "Restore": medium and centered.
        screen_width, screen_height = self.winfo_screenwidth(), self.winfo_screenheight()
        width = min(round(860 * monitor), round(screen_width * 0.9))
        height = min(round(580 * monitor), round(screen_height * 0.85))
        self.geometry(f"{width}x{height}+{(screen_width - width) // 2}+{(screen_height - height) // 2}")
        if sys.platform == "linux":
            self.attributes("-zoomed", True)
        else:
            self.state("zoomed")
        self.update_idletasks()

    def on_resize(self, event):
        # The event also fires for every widget, and many times in a row while dragging.
        if event.widget is self and self.pending_layout is None:
            self.pending_layout = self.after(40, self.relayout)

    def relayout(self):
        """Lay everything out for the window size and the monitor scale."""
        self.pending_layout = None
        width, height = self.winfo_width(), self.winfo_height()
        changed = self.theme.apply(compute_scale(width, height, monitor_scale(self)))
        px = self.theme.px
        if changed:
            self.card.configure(padding=(px(36), px(28)))
            for control, column, above, below in self.spacings:
                if control.winfo_manager():  # configuring a hidden widget would show it
                    control.grid_configure(padx=(px(10) * column, 0), pady=(px(above), px(below)))
        card_width = min(px(820), width - px(32))
        for label, side in self.wrapping_labels:
            side_width = side.winfo_reqwidth() + px(10) if side else 0
            label.configure(wraplength=card_width - 2 * px(36) - side_width - px(4))
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=card_width)
        if changed:
            # Entries do not reposition their text after a font change until it is rewritten.
            self.update_idletasks()
            for variable in (self.url, self.folder, self.video_format):
                variable.set(variable.get())

    # --- interface actions ---
    def paste(self):
        try:
            self.url.set(self.clipboard_get().strip())
        except tk.TclError:
            pass

    def open_options(self):
        self.save_settings()  # so that the window shows what is on screen now
        OptionsWindow(self, self.settings, self.on_options_saved)

    def on_options_saved(self, settings, language_changed):
        self.folder.set(settings.folder)
        if language_changed:
            use(settings.language)
        self.video_format.set(by_key(settings.video_format).name)
        settings.save()
        if language_changed:
            self.rebuild_widgets()

    def selected_format(self):
        return next((f for f in FORMATS if f.name == self.video_format.get()), DEFAULT)

    def save_settings(self):
        self.settings.video_format = self.selected_format().key
        self.settings.save()

    def close(self):
        self.save_settings()
        self.destroy()

    def open_folder(self):
        folder = self.folder.get()
        if os.path.isdir(folder):
            if sys.platform == "win32":
                os.startfile(folder)
            elif sys.platform == "darwin":
                subprocess.run(["open", folder])
            else:
                subprocess.run(["xdg-open", folder])

    def start(self):
        if self.busy:
            return
        url = self.url.get().strip()
        if not url.startswith(("http://", "https://")):
            messagebox.showwarning(t("invalid_link"), t("invalid_link_text"))
            return
        self.busy = True
        self.save_settings()
        self.cancel_event.clear()
        # While downloading, the same button cancels.
        self.button.configure(text=t("cancel"), command=self.cancel_download)
        self.progress_bar["value"] = 0
        self.status.set(t("analyzing"))
        # The values are read here because tkinter can only be used from the main thread.
        job = (url, self.folder.get(), self.selected_format())
        threading.Thread(target=self.download, args=job, daemon=True).start()

    def cancel_download(self):
        self.cancel_event.set()
        self.button.state(["disabled"])
        self.status.set(t("cancelling"))

    def show_new_version(self, version):
        self.new_version = version
        self.version_label.configure(text=t("new_version", version=version))
        for control in self.version_notice:
            control.grid()
        self.theme.scale = None  # forces the spacing to be applied to the new row
        self.relayout()

    # --- worker thread: only touches the window through after() ---
    def download(self, url, folder, video_format):
        try:
            title = self.downloader.download(url, folder, video_format, self.on_progress, self.cancel_event)
            self.after(0, self.finish, True, t("done", title=title))
        except DownloadCancelled:
            self.after(0, self.finish, None, t("cancelled"))
        except DownloadFailed as e:
            self.after(0, self.finish, False, str(e))

    def on_progress(self, pct, text):
        self.after(0, self.show_progress, pct, text)

    def check_version(self):
        version = find_new_version()
        if version:
            try:
                self.after(0, self.show_new_version, version)
            except RuntimeError:
                pass  # the window was closed in the meantime

    # --- back on the main thread ---
    def show_progress(self, pct, text):
        if self.cancel_event.is_set():
            return  # keep showing "Cancelando…" until it stops
        self.progress_bar["value"] = pct
        self.status.set(text)

    def finish(self, ok, text):
        """ok: True if it finished, False if it failed, None if the user cancelled it."""
        self.busy = False
        self.button.configure(text=t("download"), command=self.start)
        self.button.state(["!disabled"])
        self.status.set(text.split("\n\n")[0])  # the steps to follow go in the dialog
        if ok:
            self.url.set("")
        elif ok is None:
            self.progress_bar["value"] = 0  # the link stays, in case they want to try again
        else:
            self.progress_bar["value"] = 0
            messagebox.showerror(t("failed_title"), text)
