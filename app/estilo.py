"""Window appearance: colors, fonts and scaling to any screen."""

import ctypes
import os
import sys
from tkinter import font, ttk

FONDO = "#eef1f7"
TARJETA = "#ffffff"
BORDE = "#cfd6e4"
TEXTO = "#1c2434"
TEXTO_SUAVE = "#5a6478"
ACENTO = "#2f57d0"
ACENTO_OSCURO = "#2446ad"
DESACTIVADO = "#a9b4cf"
AVISO = "#8f4f00"

# In the .exe, res/ is bundled inside (sys._MEIPASS); otherwise it sits next to app/.
RAIZ = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ICONO = os.path.join(RAIZ, "res", "descargador.ico")

# Window size (at 96 dpi) that the base measurements are designed for.
ANCHO_BASE, ALTO_BASE = 1100, 640
ESCALA_MIN, ESCALA_MAX = 0.8, 1.5


def activar_alta_resolucion():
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


def poner_icono(ventana):
    """Set the icon of the window, its dialogs and the taskbar."""
    if sys.platform != "win32" or not os.path.isfile(ICONO):
        return
    try:
        # Without its own identifier, the taskbar would show the Python icon.
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("UniversalDownloader")
    except (AttributeError, OSError):
        pass
    ventana.iconbitmap(default=ICONO)


def escala_monitor(ventana):
    """Windows scale of the monitor the window is on (1.0 = 100%)."""
    if sys.platform == "win32":
        try:
            return (ctypes.windll.user32.GetDpiForWindow(ventana.winfo_id()) or 96) / 96
        except (AttributeError, OSError):
            pass
    return 1.0


def calcular_escala(ancho, alto, monitor):
    """Combine the monitor scale with the space available in the window."""
    espacio = min(ancho / monitor / ANCHO_BASE, alto / monitor / ALTO_BASE)
    return monitor * max(ESCALA_MIN, min(ESCALA_MAX, espacio))


class Estilo:
    def __init__(self, ventana):
        self.escala = None
        self.normal = font.Font(ventana, family="Segoe UI")
        self.negrita = font.Font(ventana, family="Segoe UI", weight="bold")
        self.titulo = font.Font(ventana, family="Segoe UI", weight="bold")
        self.ttk = ttk.Style(ventana)
        self.ttk.theme_use("clam")
        ventana.configure(background=FONDO)
        ventana.option_add("*TCombobox*Listbox.font", self.normal)
        ventana.option_add("*TCombobox*Listbox.background", TARJETA)
        ventana.option_add("*TCombobox*Listbox.foreground", TEXTO)
        ventana.option_add("*TCombobox*Listbox.selectBackground", ACENTO)
        self._colores()

    def px(self, medida):
        return round(medida * self.escala)

    def aplicar(self, escala):
        """Adjust fonts and sizes. Returns False if they were already at that scale."""
        if self.escala == escala:
            return False
        self.escala = escala
        # In tkinter, a negative size means pixels.
        self.normal.configure(size=-self.px(15))
        self.negrita.configure(size=-self.px(15))
        self.titulo.configure(size=-self.px(27))
        px, conf = self.px, self.ttk.configure
        conf("TEntry", padding=(px(10), px(8)))
        conf("TCombobox", padding=(px(10), px(8)), arrowsize=px(22))
        conf("TButton", padding=(px(16), px(8)))
        conf("Principal.TButton", padding=(px(16), px(12)))
        conf("Horizontal.TProgressbar", arrowsize=px(12))  # in this theme, it sets the thickness
        return True

    def _colores(self):
        conf, mapa = self.ttk.configure, self.ttk.map
        conf(".", background=TARJETA, foreground=TEXTO, font=self.normal)
        conf("Tarjeta.TFrame", background=TARJETA, bordercolor=BORDE, relief="solid", borderwidth=1)
        conf("Titulo.TLabel", font=self.titulo)
        conf("Campo.TLabel", font=self.negrita)
        conf("Suave.TLabel", foreground=TEXTO_SUAVE)
        conf("Aviso.TLabel", foreground=AVISO)
        for campo in ("TEntry", "TCombobox"):
            conf(campo, fieldbackground=TARJETA, bordercolor=BORDE, lightcolor=TARJETA, darkcolor=TARJETA)
            mapa(campo, bordercolor=[("focus", ACENTO)], lightcolor=[("focus", ACENTO)])
        conf("TCombobox", background=TARJETA, arrowcolor=TEXTO_SUAVE)
        mapa(
            "TCombobox",
            fieldbackground=[("readonly", TARJETA)],
            background=[("readonly", TARJETA)],
            selectbackground=[("readonly", TARJETA)],
            selectforeground=[("readonly", TEXTO)],
        )
        conf("TButton", background=FONDO, bordercolor=BORDE, lightcolor=FONDO, darkcolor=FONDO, focuscolor=ACENTO)
        mapa("TButton", background=[("pressed", BORDE), ("active", "#e0e6f2")])
        conf(
            "Principal.TButton",
            font=self.negrita,
            background=ACENTO,
            foreground="#ffffff",
            bordercolor=ACENTO,
            lightcolor=ACENTO,
            darkcolor=ACENTO,
            focuscolor="#ffffff",
        )
        cambios = [("disabled", DESACTIVADO), ("pressed", ACENTO_OSCURO), ("active", ACENTO_OSCURO)]
        mapa(
            "Principal.TButton",
            background=cambios,
            bordercolor=cambios,
            lightcolor=cambios,
            darkcolor=cambios,
            foreground=[("disabled", "#ffffff")],
        )
        conf(
            "Horizontal.TProgressbar",
            background=ACENTO,
            lightcolor=ACENTO,
            darkcolor=ACENTO,
            troughcolor=FONDO,
            bordercolor=BORDE,
        )
