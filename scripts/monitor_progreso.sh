#!/bin/bash

# Script para monitorear el progreso del entrenamiento

LOG_FILE="entrenamiento_ohg_main.log"
PID_FILE="training_main.pid"

echo "========================================"
echo "  MONITOR DE ENTRENAMIENTO CNN-LSTM-CTC"
echo "========================================"
echo ""

# Función para mostrar estado
show_status() {
    # Verificar si el proceso está corriendo
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p $PID > /dev/null 2>&1; then
            # Obtener uso de CPU y memoria
            CPU_MEM=$(ps -p $PID -o %cpu,%mem,etime --no-headers)
            echo "📊 PROCESO: PID $PID - $CPU_MEM (CPU% MEM% TIEMPO)"
        else
            echo "⚠️  PROCESO TERMINADO (PID $PID)"
        fi
    fi

    echo ""
    echo "📝 ÚLTIMAS LÍNEAS DEL LOG:"
    echo "----------------------------------------"

    # Mostrar últimas 15 líneas, filtrando TensorFlow warnings
    tail -15 "$LOG_FILE" | grep -v "Could not find cuda" | grep -v "oneDNN" | grep -v "TensorFlow binary"

    echo ""
    echo "----------------------------------------"

    # Buscar información de epochs si ya empezó
    if grep -q "Epoch " "$LOG_FILE" 2>/dev/null; then
        echo ""
        echo "🎯 PROGRESO DE EPOCHS:"
        grep "Epoch " "$LOG_FILE" | tail -3
    fi

    # Buscar métricas
    if grep -q "loss:" "$LOG_FILE" 2>/dev/null; then
        echo ""
        echo "📈 ÚLTIMAS MÉTRICAS:"
        grep "loss:" "$LOG_FILE" | tail -2
    fi
}

# Bucle de monitoreo
while true; do
    clear
    echo "$(date '+%Y-%m-%d %H:%M:%S')"
    echo ""
    show_status

    # Verificar si terminó
    if grep -q "PROCESO COMPLETADO" "$LOG_FILE" 2>/dev/null || \
       grep -q "Entrenamiento completado" "$LOG_FILE" 2>/dev/null; then
        echo ""
        echo "✅ ENTRENAMIENTO COMPLETADO!"
        break
    fi

    # Verificar si hay error fatal
    if grep -q "Error" "$LOG_FILE" 2>/dev/null && \
       ! ps -p $(cat "$PID_FILE" 2>/dev/null) > /dev/null 2>&1; then
        echo ""
        echo "❌ ERROR DETECTADO - Proceso terminado"
        break
    fi

    echo ""
    echo "⏱️  Actualizando en 30 segundos... (Ctrl+C para salir)"
    sleep 30
done
