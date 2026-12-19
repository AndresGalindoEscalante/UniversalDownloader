# ffmpeg mínimo

`bin/ffmpeg.exe` es un ffmpeg 9.1 compilado solo con lo que usa UniversalDownloader. Pesa unos 6 MB,
frente a los ~190 MB de la compilación "full" de gyan.dev, y reduce el .exe en unos 70 MB.

Qué sabe hacer:

- Unir video y audio sin recodificar en mp4 (H.264, HEVC, VP9 y AV1 con AAC u Opus).
- Pasar audio a MP3 con LAME, desde AAC, Opus, Vorbis, MP3, FLAC, AC-3 y PCM.
- Arreglar y descargar streams HLS (.m3u8 y .ts), también por HTTPS.

No sabe recodificar video, incrustar miniaturas ni subtítulos, ni hacer de ffprobe. Si algún día el
programa necesita algo de eso, hay que añadirlo a `compilar_ffmpeg.sh` y volver a compilar.

## Cómo volver a compilarlo

Desde Linux o WSL (Ubuntu):

```sh
sudo apt install mingw-w64 nasm make
git clone --depth 1 --branch n9.1 https://github.com/FFmpeg/FFmpeg ffmpeg
curl -L -o lame.tar.gz https://sourceforge.net/projects/lame/files/lame/3.100/lame-3.100.tar.gz/download
tar xzf lame.tar.gz
sh compilar_ffmpeg.sh ffmpeg lame-3.100 salida windows
```

Deja `salida/ffmpeg.exe`: cópialo a `bin/ffmpeg.exe`. Con `linux` en lugar de `windows` se compila
una versión para Linux, útil para probarla.
