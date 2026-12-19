"""Options window: default folder and format, and automatic updates."""

import os
import tkinter as tk
from tkinter import filedialog, ttk

from .estilo import ACENTO, BORDE, TARJETA
from .formatos import FORMATOS


def elegir_carpeta(padre, inicial):
    """Open the Windows folder picker. Returns the chosen folder, or None if cancelled."""
    carpeta = filedialog.askdirectory(
        parent=padre, initialdir=inicial, mustexist=True, title="Elige dónde guardar los videos"
    )
    return os.path.normpath(carpeta) if carpeta else None


class Opciones(tk.Toplevel):
    """Modal window. Calls al_guardar(ajustes) when the user presses Guardar."""

    def __init__(self, ventana, ajustes, al_guardar):
        super().__init__(ventana)
        self.ajustes = ajustes
        self.al_guardar = al_guardar
        self.title("Opciones")
        self.transient(ventana)
        self.resizable(False, False)
        px = ventana.estilo.px
        self._estilos(ventana.estilo)

        self.carpeta = tk.StringVar(value=ajustes.carpeta)
        self.formato = tk.StringVar(value=ajustes.formato)
        self.actualizar_yt_dlp = tk.BooleanVar(value=ajustes.actualizar_yt_dlp)
        self.avisar_versiones = tk.BooleanVar(value=ajustes.avisar_versiones)

        marco = ttk.Frame(self, style="Tarjeta.TFrame", padding=(px(28), px(22)))
        marco.pack(fill="both", expand=True)
        marco.columnconfigure(0, weight=1, minsize=px(420))
        fuente = ventana.estilo.normal
        espacio = (0, px(14))

        ttk.Label(marco, text="Carpeta de descarga", style="Campo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, px(6))
        )
        ttk.Entry(marco, textvariable=self.carpeta, font=fuente).grid(row=1, column=0, sticky="ew", pady=espacio)
        ttk.Button(marco, text="Elegir…", command=self._elegir).grid(
            row=1, column=1, sticky="nsew", padx=(px(10), 0), pady=espacio
        )

        ttk.Label(marco, text="Formato", style="Campo.TLabel").grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(0, px(6))
        )
        ttk.Combobox(
            marco, textvariable=self.formato, values=[f.nombre for f in FORMATOS], state="readonly", font=fuente
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(0, px(20)))

        ttk.Checkbutton(
            marco, text="Mantener yt-dlp actualizado (recomendado)", variable=self.actualizar_yt_dlp
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, px(8)))
        ttk.Checkbutton(
            marco, text="Avisar cuando haya una versión nueva del programa", variable=self.avisar_versiones
        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=(0, px(22)))

        botones = ttk.Frame(marco, style="Opciones.TFrame")
        botones.grid(row=6, column=0, columnspan=2, sticky="e")
        ttk.Button(botones, text="Guardar", style="Opciones.Principal.TButton", command=self._guardar).grid(
            row=0, column=0, padx=(0, px(10))
        )
        ttk.Button(botones, text="Cancelar", command=self.destroy).grid(row=0, column=1)

        self.bind("<Escape>", lambda _e: self.destroy())
        self.bind("<Return>", lambda _e: self._guardar())
        self._centrar(ventana)
        self.grab_set()  # modal: the main window waits until this one closes
        self.focus_set()

    @staticmethod
    def _estilos(estilo):
        px, conf = estilo.px, estilo.ttk.configure
        conf("Opciones.TFrame", background=TARJETA)
        # Same size as the other buttons, with the colors of the main one.
        conf("Opciones.Principal.TButton", padding=(px(16), px(8)))
        conf("TCheckbutton", background=TARJETA, indicatorbackground=TARJETA, indicatorforeground=ACENTO,
             indicatormargin=(0, 0, px(8), 0), indicatorsize=px(16), bordercolor=BORDE)
        estilo.ttk.map("TCheckbutton", background=[("active", TARJETA)],
                       indicatorbackground=[("pressed", BORDE), ("selected", TARJETA)])

    def _elegir(self):
        carpeta = elegir_carpeta(self, self.carpeta.get())
        if carpeta:
            self.carpeta.set(carpeta)

    def _guardar(self):
        self.ajustes.carpeta = self.carpeta.get().strip() or self.ajustes.carpeta
        self.ajustes.formato = self.formato.get()
        self.ajustes.actualizar_yt_dlp = self.actualizar_yt_dlp.get()
        self.ajustes.avisar_versiones = self.avisar_versiones.get()
        self.al_guardar(self.ajustes)
        self.destroy()

    def _centrar(self, ventana):
        self.update_idletasks()
        x = ventana.winfo_rootx() + (ventana.winfo_width() - self.winfo_reqwidth()) // 2
        y = ventana.winfo_rooty() + (ventana.winfo_height() - self.winfo_reqheight()) // 2
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
