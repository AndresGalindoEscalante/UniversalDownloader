"""Program window: buttons, progress bar and messages."""

import os
import subprocess
import sys
import threading
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox, ttk

from .actualizaciones import PAGINA, buscar_version_nueva
from .errores import DescargaCancelada, ErrorDescarga
from .estilo import Estilo, activar_alta_resolucion, calcular_escala, escala_monitor, poner_icono
from .formatos import FORMATOS, POR_DEFECTO, por_nombre

CARPETA_POR_DEFECTO = os.path.join(os.path.expanduser("~"), "Downloads")


class Ventana(tk.Tk):
    def __init__(self, descargador):
        activar_alta_resolucion()
        super().__init__()
        self.descargador = descargador
        self.title("UniversalDownloader")
        poner_icono(self)

        self.url = tk.StringVar()
        self.carpeta = tk.StringVar(value=CARPETA_POR_DEFECTO)
        self.formato = tk.StringVar(value=POR_DEFECTO.nombre)
        self.estado = tk.StringVar(value="Pega un enlace y pulsa Descargar.")
        self.ocupado = False
        self.cancelar = threading.Event()  # set by the Cancel button

        self.estilo = Estilo(self)
        self.separaciones = []  # (widget, column, space above, space below) at scale 1
        self.filas = 0
        self.textos_largos = []  # labels that wrap according to the width
        self.ajuste_pendiente = None
        self.crear_controles()
        self.ocupar_pantalla()
        self.ajustar()
        self.bind("<Configure>", self.al_cambiar_tamano)
        self.bind("<Return>", lambda _e: self.iniciar())
        # Once the window is already on screen, so that it never delays the start.
        self.after(500, lambda: threading.Thread(target=self.comprobar_version, daemon=True).start())

    # --- construction ---
    def crear_controles(self):
        self.tarjeta = ttk.Frame(self, style="Tarjeta.TFrame")
        self.tarjeta.columnconfigure(0, weight=1)

        self.fila(ttk.Label(self.tarjeta, text="UniversalDownloader", style="Titulo.TLabel"))
        self.fila(
            ttk.Label(self.tarjeta, text="YouTube, Reddit, TikTok, Instagram, X y más", style="Suave.TLabel"),
            arriba=2,
            abajo=22,
        )

        self.texto_version = ttk.Label(self.tarjeta, style="Campo.TLabel")
        self.aviso_version = (
            self.texto_version,
            ttk.Button(self.tarjeta, text="Descargarla", command=lambda: webbrowser.open(PAGINA)),
        )
        self.fila(*self.aviso_version, abajo=18)
        for control in self.aviso_version:
            control.grid_remove()  # hidden until a new version is found

        self.campo("Enlace")
        entrada = ttk.Entry(self.tarjeta, textvariable=self.url, font=self.estilo.normal)
        self.fila(entrada, ttk.Button(self.tarjeta, text="Pegar", command=self.pegar), abajo=16)
        entrada.focus()

        self.campo("Guardar en")
        self.fila(
            ttk.Entry(self.tarjeta, textvariable=self.carpeta, font=self.estilo.normal),
            ttk.Button(self.tarjeta, text="Elegir…", command=self.elegir_carpeta),
            abajo=16,
        )

        self.campo("Formato")
        nombres = [f.nombre for f in FORMATOS]
        desplegable = ttk.Combobox(
            self.tarjeta, textvariable=self.formato, values=nombres, state="readonly", font=self.estilo.normal
        )
        self.fila(desplegable, abajo=24)

        self.boton = ttk.Button(
            self.tarjeta, text="Descargar", style="Principal.TButton", command=self.iniciar
        )
        self.fila(self.boton, abajo=16)

        self.barra = ttk.Progressbar(self.tarjeta, maximum=100)
        self.fila(self.barra, abajo=10)

        texto_estado = ttk.Label(self.tarjeta, textvariable=self.estado, style="Suave.TLabel")
        abrir = ttk.Button(self.tarjeta, text="Abrir carpeta", command=self.abrir_carpeta)
        self.fila(texto_estado, abrir)
        self.textos_largos.append((texto_estado, abrir))

        if not self.descargador.herramientas.tiene_ffmpeg:
            aviso = ttk.Label(
                self.tarjeta,
                style="Aviso.TLabel",
                text="Aviso: no se encontró ffmpeg. Se descargará la mejor versión que ya "
                "traiga video y audio juntos (a veces menor calidad), y el audio no se "
                "convertirá a MP3.",
            )
            self.fila(aviso, arriba=16)
            self.textos_largos.append((aviso, None))

    def campo(self, texto):
        self.fila(ttk.Label(self.tarjeta, text=texto, style="Campo.TLabel"), abajo=6)

    def fila(self, control, lateral=None, arriba=0, abajo=0):
        """Add a row: a full-width widget, or one with a button on its right."""
        control.grid(row=self.filas, column=0, columnspan=1 if lateral else 2, sticky="ew")
        self.separaciones.append((control, 0, arriba, abajo))
        if lateral:
            lateral.grid(row=self.filas, column=1, sticky="nsew")
            self.separaciones.append((lateral, 1, arriba, abajo))
        self.filas += 1

    # --- size ---
    def ocupar_pantalla(self):
        """Open the window maximized, without covering the taskbar."""
        monitor = escala_monitor(self)
        self.minsize(round(560 * monitor), round(540 * monitor))
        # Size it returns to when the user presses "Restore": medium and centered.
        pantalla_x, pantalla_y = self.winfo_screenwidth(), self.winfo_screenheight()
        ancho = min(round(860 * monitor), round(pantalla_x * 0.9))
        alto = min(round(580 * monitor), round(pantalla_y * 0.85))
        self.geometry(f"{ancho}x{alto}+{(pantalla_x - ancho) // 2}+{(pantalla_y - alto) // 2}")
        if sys.platform == "linux":
            self.attributes("-zoomed", True)
        else:
            self.state("zoomed")
        self.update_idletasks()

    def al_cambiar_tamano(self, evento):
        # The event also fires for every widget, and many times in a row while dragging.
        if evento.widget is self and self.ajuste_pendiente is None:
            self.ajuste_pendiente = self.after(40, self.ajustar)

    def ajustar(self):
        """Lay everything out for the window size and the monitor scale."""
        self.ajuste_pendiente = None
        ancho, alto = self.winfo_width(), self.winfo_height()
        cambio = self.estilo.aplicar(calcular_escala(ancho, alto, escala_monitor(self)))
        px = self.estilo.px
        if cambio:
            self.tarjeta.configure(padding=(px(36), px(28)))
            for control, columna, arriba, abajo in self.separaciones:
                if control.winfo_manager():  # configuring a hidden widget would show it
                    control.grid_configure(padx=(px(10) * columna, 0), pady=(px(arriba), px(abajo)))
        ancho_tarjeta = min(px(820), ancho - px(32))
        for etiqueta, lateral in self.textos_largos:
            ocupado = lateral.winfo_reqwidth() + px(10) if lateral else 0
            etiqueta.configure(wraplength=ancho_tarjeta - 2 * px(36) - ocupado - px(4))
        self.tarjeta.place(relx=0.5, rely=0.5, anchor="center", width=ancho_tarjeta)
        if cambio:
            # Entries do not reposition their text after a font change until it is rewritten.
            self.update_idletasks()
            for variable in (self.url, self.carpeta, self.formato):
                variable.set(variable.get())

    # --- interface actions ---
    def pegar(self):
        try:
            self.url.set(self.clipboard_get().strip())
        except tk.TclError:
            pass

    def elegir_carpeta(self):
        carpeta = filedialog.askdirectory(initialdir=self.carpeta.get())
        if carpeta:
            self.carpeta.set(carpeta)

    def abrir_carpeta(self):
        carpeta = self.carpeta.get()
        if os.path.isdir(carpeta):
            if sys.platform == "win32":
                os.startfile(carpeta)
            elif sys.platform == "darwin":
                subprocess.run(["open", carpeta])
            else:
                subprocess.run(["xdg-open", carpeta])

    def iniciar(self):
        if self.ocupado:
            return
        url = self.url.get().strip()
        if not url.startswith(("http://", "https://")):
            messagebox.showwarning("Enlace no válido", "Pega un enlace que empiece por http:// o https://")
            return
        self.ocupado = True
        self.cancelar.clear()
        # While downloading, the same button cancels.
        self.boton.configure(text="Cancelar", command=self.cancelar_descarga)
        self.barra["value"] = 0
        self.estado.set("Analizando enlace…")
        # The values are read here because tkinter can only be used from the main thread.
        datos = (url, self.carpeta.get(), por_nombre(self.formato.get()))
        threading.Thread(target=self.descargar, args=datos, daemon=True).start()

    def cancelar_descarga(self):
        self.cancelar.set()
        self.boton.state(["disabled"])
        self.estado.set("Cancelando…")

    def mostrar_version_nueva(self, version):
        self.texto_version.configure(text=f"Hay una versión nueva: {version}")
        for control in self.aviso_version:
            control.grid()
        self.estilo.escala = None  # forces the spacing to be applied to the new row
        self.ajustar()

    # --- worker thread: only touches the window through after() ---
    def descargar(self, url, carpeta, formato):
        try:
            titulo = self.descargador.descargar(url, carpeta, formato, self.al_progresar, self.cancelar)
            self.after(0, self.terminar, True, f"Listo: {titulo}")
        except DescargaCancelada:
            self.after(0, self.terminar, None, "Descarga cancelada.")
        except ErrorDescarga as e:
            self.after(0, self.terminar, False, str(e))

    def al_progresar(self, pct, texto):
        self.after(0, self.actualizar, pct, texto)

    def comprobar_version(self):
        version = buscar_version_nueva()
        if version:
            try:
                self.after(0, self.mostrar_version_nueva, version)
            except RuntimeError:
                pass  # the window was closed in the meantime

    # --- back on the main thread ---
    def actualizar(self, pct, texto):
        if self.cancelar.is_set():
            return  # keep showing "Cancelando…" until it stops
        self.barra["value"] = pct
        self.estado.set(texto)

    def terminar(self, ok, texto):
        """ok: True if it finished, False if it failed, None if the user cancelled it."""
        self.ocupado = False
        self.boton.configure(text="Descargar", command=self.iniciar)
        self.boton.state(["!disabled"])
        self.estado.set(texto.split("\n\n")[0])  # the steps to follow go in the dialog
        if ok:
            self.url.set("")
        elif ok is None:
            self.barra["value"] = 0  # the link stays, in case they want to try again
        else:
            self.barra["value"] = 0
            messagebox.showerror("No se pudo descargar", texto)
