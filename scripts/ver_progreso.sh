#!/bin/bash

# Script simple para ver el progreso del entrenamiento en tiempo real

LOG_FILE="entrenamiento_lines_15553.log"
PID_FILE="training_lines_final.pid"

clear
echo "========================================"
echo "  MONITOR DE ENTRENAMIENTO EN VIVO"
echo "========================================"
echo ""

# Verificar si el proceso está corriendo
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p $PID > /dev/null 2>&1; then
        CPU_MEM=$(ps -p $PID -o %cpu,%mem,etime --no-headers)
        echo "✅ PROCESO ACTIVO (PID $PID)"
        echo "📊 CPU% MEM% TIEMPO: $CPU_MEM"
    else
        echo "⚠️  Proceso terminado (PID $PID)"
    fi
else
    echo "⚠️  No se encontró PID file"
fi

echo ""
echo "========================================="
echo "  PROGRESO ACTUAL"
echo "========================================="
echo ""

# Mostrar las últimas líneas importantes del log
tail -100 "$LOG_FILE" 2>/dev/null | grep -v "cuda drivers" | grep -v "oneDNN" | grep -v "TensorFlow binary" | tail -30

echo ""
echo "========================================="
echo ""

# Buscar información de epochs
if grep -q "Epoch " "$LOG_FILE" 2>/dev/null; then
    echo "🎯 ÉPOCAS COMPLETADAS:"
    grep "Epoch " "$LOG_FILE" | tail -5
    echo ""
fi

# Buscar métricas de loss
if grep -q "loss:" "$LOG_FILE" 2>/dev/null; then
    echo "📈 ÚLTIMAS MÉTRICAS:"
    grep "loss:" "$LOG_FILE" | tail -3
    echo ""
fi

echo "========================================="
echo ""
echo "💡 COMANDOS ÚTILES:"
echo "   Ver log completo:  tail -f $LOG_FILE"
echo "   Ver solo epochs:   grep 'Epoch' $LOG_FILE"
echo "   Ver este script:   ./ver_progreso.sh"
echo ""
