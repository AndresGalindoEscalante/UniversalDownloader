@echo off
rem Builds dist\UniversalDownloader.exe with Python, yt-dlp, ffmpeg and deno inside.
rem Usage: compilar.bat [sin-pausa]   (sin-pausa: do not wait for a key at the end)
setlocal
cd /d "%~dp0"

python -m pip install -q -U -r requirements-dev.txt || goto error

rem bin\ffmpeg.exe is a minimal build (about 6 MB) made with ffmpeg-minimo\compilar_ffmpeg.sh.
rem If it is missing, the ffmpeg in the PATH is used instead (much larger).
set "FFMPEG="
if exist "bin\ffmpeg.exe" set "FFMPEG=%~dp0bin\ffmpeg.exe"
if not defined FFMPEG for /f "delims=" %%i in ('where ffmpeg 2^>nul') do if not defined FFMPEG set "FFMPEG=%%i"
if not defined FFMPEG (
    echo No se encontro ffmpeg. Instalalo con:  winget install --id Gyan.FFmpeg -e
    goto error
)

set "DENO="
for /f "delims=" %%i in ('python -c "import deno; print(deno.find_deno_bin())"') do set "DENO=%%i"
if not defined DENO goto error

python -m PyInstaller --noconfirm --clean --onefile --windowed --log-level WARN ^
  --name UniversalDownloader ^
  --icon res\descargador.ico ^
  --copy-metadata yt-dlp ^
  --add-data "res\descargador.ico;res" ^
  --add-data "licencias;licencias" ^
  --add-binary "%FFMPEG%;bin" ^
  --add-binary "%DENO%;bin" ^
  descargador.py || goto error

echo.
echo Listo: %~dp0dist\UniversalDownloader.exe
if not "%~1"=="sin-pausa" pause
exit /b 0

:error
echo.
echo No se pudo compilar. Si el descargador esta abierto, cierralo y prueba otra vez.
if not "%~1"=="sin-pausa" pause
exit /b 1
