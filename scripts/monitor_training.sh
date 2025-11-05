#!/bin/bash

# Script para monitorear el entrenamiento en tiempo real

LOG_FILE="entrenamiento_lines_5k.log"

echo "================================"
echo "  MONITOR DE ENTRENAMIENTO"
echo "================================"
echo ""

# Función para mostrar estado
show_status() {
    echo "📊 ESTADO ACTUAL ($(date '+%H:%M:%S')):"
    echo "-----------------------------------"

    # Mostrar últimas 3 líneas del log
    tail -3 "$LOG_FILE" | grep -E "Epoch|loss|📊|✅|❌"

    echo ""
    echo "-----------------------------------"
}

# Mostrar estado cada 30 segundos
while true; do
    clear
    show_status

    # Verificar si terminó
    if grep -q "🎉 Entrenamiento completado" "$LOG_FILE" 2>/dev/null; then
        echo "✅ ENTRENAMIENTO COMPLETADO!"
        echo ""
        echo "📋 Resultados finales:"
        tail -20 "$LOG_FILE" | grep -E "CER|WER|Mejor"
        break
    fi

    # Verificar si hay error
    if grep -q "❌ Error" "$LOG_FILE" 2>/dev/null; then
        echo "⚠️ ERROR DETECTADO - Revisa el log completo"
        tail -10 "$LOG_FILE"
        break
    fi

    sleep 30
done