# UniversalDownloader

Programa de escritorio para Windows que descarga videos con [yt-dlp](https://github.com/yt-dlp/yt-dlp).
Funciona con YouTube, Reddit, TikTok, Instagram, X y muchos sitios más. No descarga contenido con DRM
(Netflix, Disney+, etc.).

## Abrir en VS Code

1. Abre la carpeta del proyecto y acepta instalar la extensión de Python recomendada.
2. Ejecuta la tarea **Instalar o actualizar dependencias** (Terminal → Ejecutar tarea).
3. Instala ffmpeg si no lo tienes: `winget install --id Gyan.FFmpeg -e`

| Tecla | Qué hace |
|---|---|
| `F5` | Ejecuta el programa con el depurador |
| `Ctrl+F5` | Lo ejecuta sin depurar |
| `Ctrl+Mayús+B` | Compila `dist\UniversalDownloader.exe` |

Sin VS Code: `Abrir descargador.bat` ejecuta el programa y `compilar.bat` crea el .exe.

## Estructura

```
descargador.py          Arranca el programa
app/
├── ventana.py          Ventana: botones, barra y mensajes
├── estilo.py           Colores, letras y escala según la pantalla
├── descargador.py      Descargador: yt-dlp y sesión de Firefox
├── formatos.py         Formatos del desplegable
├── herramientas.py     Localiza ffmpeg y Deno
└── errores.py          Errores y sus mensajes
res/
├── descargador.ico     El icono del programa
└── icon.png            El dibujo original
requirements.txt        Lo necesario para ejecutarlo
requirements-dev.txt    Lo anterior más PyInstaller, para compilar
```

Para añadir un formato, créalo en `app/formatos.py` y súmalo a `FORMATOS`.

## Notas

- **Sitios que piden sesión** (como Reddit): inicia sesión una vez en Firefox. El programa la usa
  solo cuando el sitio la exige.
- **El .exe no se actualiza solo.** Si un sitio deja de funcionar, vuelve a compilarlo.
- Cierra el programa antes de compilar: Windows no deja reemplazar un .exe abierto.
