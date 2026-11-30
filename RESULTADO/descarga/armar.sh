#!/bin/sh
# Une las partes y verifica el MD5 del video final.
set -e
cd "$(dirname "$0")"
cat parte_*.mp4part > recopilacionjugadas.mp4
echo "MD5 esperado: 872d241b859cb340d43c3a9c318f86fe"
md5sum recopilacionjugadas.mp4 || md5 recopilacionjugadas.mp4 || echo "(sin md5 disponible: verificá el tamaño 133256177 bytes)"
ls -l recopilacionjugadas.mp4
