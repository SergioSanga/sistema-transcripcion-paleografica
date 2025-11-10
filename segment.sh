#!/bin/bash
# Wrapper para manual_segmenter.py que configura el entorno correctamente

export QT_QPA_PLATFORM=xcb
export DISPLAY=${DISPLAY:-:0}

cd "$(dirname "$0")"
python3 preprocessing/manual_segmenter.py "$@"
