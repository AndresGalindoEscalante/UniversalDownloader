<img src="res/icon.ico" width="96" alt="Icono de UniversalDownloader">

# UniversalDownloader

Programa para Windows que descarga videos de internet. Pegas el enlace, eliges el formato y listo.

Funciona con YouTube, Reddit, TikTok, Instagram, X, Facebook, Vimeo y muchos sitios más, gracias a
[yt-dlp](https://github.com/yt-dlp/yt-dlp). No descarga contenido protegido con DRM, como el de Netflix
o Disney+.

## Descargar

Descarga `UniversalDownloader.exe` desde
[la página de versiones](https://github.com/AndresGalindoEscalante/UniversalDownloader/releases) y ábrelo
con doble clic. No hay que instalar nada más.

La primera vez, Windows puede avisar de que no reconoce el programa. Para abrirlo, pulsa
**Más información → Ejecutar de todas formas**.

## Cómo se usa

1. Copia el enlace del video y pulsa **Pegar**.
2. Elige el formato.
3. Pulsa **Descargar**. Se guarda en Descargas, o en la carpeta que elijas en **Opciones**.

| Formato | Para qué sirve |
|---|---|
| Video compatible | El recomendado: se ve en casi cualquier dispositivo y aplicación |
| Video máxima calidad | La mejor resolución disponible, hasta 4K. Puede no verse en algunos dispositivos o aplicaciones |
| Video 720p | Ocupa menos |
| Solo audio | Guarda un MP3 |

El programa recuerda el formato que usaste la última vez. En **Opciones** puedes elegir la carpeta
y el formato por defecto, y si quieres que yt-dlp se actualice solo y que te avise de versiones nuevas.

El programa está en español, inglés, portugués, francés, alemán e italiano. Por defecto usa el idioma
de Windows (o español, si no es uno de esos), y puedes cambiarlo en **Opciones → Idioma**.

Algunos sitios, como Reddit, piden iniciar sesión. Entra una vez en el sitio con Firefox y vuelve a
pulsar **Descargar**: el programa usará esa sesión.

Al abrirse, el programa mira en GitHub si hay una versión nueva y, si la hay, te ofrece descargarla.
También mantiene al día yt-dlp, la pieza que entiende cada sitio: si hay una versión nueva, la guarda
en `%LOCALAPPDATA%\UniversalDownloader\yt-dlp` y la usa en lugar de la que trae el .exe. Así los sitios
siguen funcionando aunque cambien, sin esperar a una versión nueva del programa.

Descarga solo videos que tengas derecho a guardar.

## Licencias

El .exe incluye ffmpeg (LGPL, en una versión reducida a lo que usa el programa) y otros programas libres. Los detalles están en la carpeta
[licencias](licenses/README.md).

## Privacidad

El programa solo se conecta a los sitios de los enlaces que pegas y a GitHub, para buscar versiones
nuevas del programa y de yt-dlp. Esto último se puede desactivar en **Opciones**. No envía nada sobre
ti ni sobre lo que descargas. Los detalles están en la
[política de privacidad](CODE_SIGNING_POLICY.md#privacy-policy).

## Code signing policy

Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by
[SignPath Foundation](https://signpath.org). Más detalles en la
[Code signing policy](CODE_SIGNING_POLICY.md).

El .exe se compila desde este código en GitHub Actions ([Build](.github/workflows/build.yml)).
Para compilarlo en tu PC, ejecuta `build.bat`.

## Licencia

UniversalDownloader es software libre bajo la licencia [GPL v3 o posterior](LICENSE).

## Sobre el desarrollo

Parte del código de este proyecto se ha escrito con ayuda de IA (Claude). Todos los cambios los he revisado y probado yo antes de publicarlos.
