@echo off
rem Builds dist\UniversalDownloader.exe with Python, yt-dlp, ffmpeg and deno inside.
rem Usage: build.bat [no-pause]   (no-pause: do not wait for a key at the end)
setlocal
cd /d "%~dp0"

python -m pip install -q -U -r requirements-dev.txt || goto error

rem bin\ffmpeg.exe is a minimal build (about 6 MB) made with ffmpeg-minimal\build_ffmpeg.sh.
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

rem Product name and version shown in the .exe properties (taken from app\updates.py).
python build_scripts\write_version_info.py version_info.txt || goto error

rem mutagen (GPL) is left out: yt-dlp only uses it to embed thumbnails, which the program never does.
python -m PyInstaller --noconfirm --clean --onefile --windowed --log-level WARN ^
  --name UniversalDownloader ^
  --icon res\icon.ico ^
  --version-file version_info.txt ^
  --copy-metadata yt-dlp ^
  --exclude-module mutagen ^
  --add-data "res\icon.ico;res" ^
  --add-data "licenses;licenses" ^
  --add-binary "%FFMPEG%;bin" ^
  --add-binary "%DENO%;bin" ^
  main.py || goto error

echo.
echo Listo: %~dp0dist\UniversalDownloader.exe
if not "%~1"=="no-pause" pause
exit /b 0

:error
echo.
echo No se pudo compilar. Si el descargador esta abierto, cierralo y prueba otra vez.
if not "%~1"=="no-pause" pause
exit /b 1
