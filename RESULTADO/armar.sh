#!/bin/sh
# macOS / Linux: une las 2 partes y verifica el video.
set -e
cd "$(dirname "$0")"
cat parte_A_de_2.bin parte_B_de_2.bin > recopilacionjugadas.mp4
echo "Archivo:  recopilacionjugadas.mp4"
echo "Tamano:   $(wc -c < recopilacionjugadas.mp4) (esperado 133256177)"
echo "MD5:      $(md5sum recopilacionjugadas.mp4 2>/dev/null | cut -d' ' -f1 || md5 -q recopilacionjugadas.mp4)"
echo "MD5 esp.: 872d241b859cb340d43c3a9c318f86fe"
