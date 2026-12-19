#!/bin/sh
# Builds a minimal ffmpeg with only what UniversalDownloader (yt-dlp) needs:
# joining video and audio without re-encoding (mp4, webm, m4a, ts, HLS) and converting
# audio to MP3 with LAME. Result: a single ffmpeg.exe of a few MB instead of ~190 MB.
#
# The h264, hevc and vp9 decoders are only there so that ffmpeg can read the picture
# size and format it needs to put them in mp4; video is never re-encoded.
#
# Usage (Linux or WSL, with mingw-w64, nasm, make):
#   sh compilar_ffmpeg.sh <ffmpeg-source> <lame-source> <output-folder> [windows|linux]
# Tested with ffmpeg 9.1 and LAME 3.100.
set -eu

FFMPEG_SRC=$(cd "$1" && pwd)
LAME_SRC=$(cd "$2" && pwd)
mkdir -p "$3"
SALIDA=$(cd "$3" && pwd)
DESTINO=${4:-windows}
TRABAJO="$SALIDA/obra-$DESTINO"
PREFIJO="$TRABAJO/prefijo"
NUCLEOS=$(nproc 2>/dev/null || echo 4)

if [ "$DESTINO" = windows ]; then
    HOST=x86_64-w64-mingw32
    LAME_HOST="--host=$HOST"
    CRUZADO="--enable-cross-compile --arch=x86_64 --target-os=mingw32 --cross-prefix=$HOST-"
    PROPIOS="--enable-w32threads --enable-schannel --extra-ldflags=-static"
else
    LAME_HOST=""
    CRUZADO=""
    PROPIOS="--enable-pthreads"
fi

# LAME (MP3 encoder), static.
rm -rf "$TRABAJO" && mkdir -p "$TRABAJO/lame" "$TRABAJO/ffmpeg"
cd "$TRABAJO/lame"
"$LAME_SRC/configure" $LAME_HOST --prefix="$PREFIJO" --enable-static --disable-shared \
    --disable-frontend --disable-decoder --disable-gtktest >/dev/null
make -j"$NUCLEOS" >/dev/null && make install >/dev/null

cd "$TRABAJO/ffmpeg"
"$FFMPEG_SRC/configure" $CRUZADO $PROPIOS \
    --prefix="$PREFIJO" --pkg-config=false \
    --extra-cflags="-I$PREFIJO/include" --extra-ldflags="-L$PREFIJO/lib" \
    --disable-everything --disable-autodetect --disable-doc --disable-debug \
    --disable-ffplay --disable-ffprobe --disable-avdevice --disable-swscale \
    --enable-static --disable-shared --enable-small \
    --enable-libmp3lame --enable-encoder=libmp3lame \
    --enable-demuxer=mov,matroska,mpegts,flv,aac,mp3,ogg,wav,flac,ac3,eac3,hls,mpegtsraw \
    --enable-muxer=mp4,ipod,mov,matroska,webm,mp3,mpegts,adts,ogg,opus,flac,wav,null \
    --enable-decoder=h264,hevc,vp9,aac,aac_latm,opus,vorbis,mp3,mp3float,mp2,flac,ac3,eac3,alac,pcm_s16le,pcm_s16be,pcm_s24le,pcm_f32le \
    --enable-parser=aac,aac_latm,h264,hevc,vp8,vp9,av1,opus,vorbis,mpegaudio,ac3,flac \
    --enable-bsfs \
    --enable-protocol=file,pipe,http,https,tcp,tls,crypto,hls,data,httpproxy \
    --enable-filter=aresample,aformat,anull,null,format,atrim,trim,acopy,copy >/dev/null
make -j"$NUCLEOS" >/dev/null

if [ "$DESTINO" = windows ]; then
    cp ffmpeg.exe "$SALIDA/ffmpeg.exe" && "$HOST-strip" "$SALIDA/ffmpeg.exe"
else
    cp ffmpeg "$SALIDA/ffmpeg" && strip "$SALIDA/ffmpeg"
fi
echo "Listo: $SALIDA"
