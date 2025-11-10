#!/bin/bash
# Script para iniciar entrenamiento local optimizado en background

echo "================================================================================"
echo "🚀 ENTRENAMIENTO LOCAL OPTIMIZADO - 12,000 LÍNEAS"
echo "================================================================================"
echo ""
echo "📊 Configuración:"
echo "   - Dataset: 12,000 líneas (77% del total)"
echo "   - Épocas: 200 (con Early Stopping)"
echo "   - Batch size: 8"
echo "   - Hardware: CPU"
echo "   - Tiempo estimado: 15-18 horas"
echo ""
echo "🎯 CER Esperado: 12-18% (objetivo: lo más cercano a 10%)"
echo ""
echo "================================================================================"
echo ""

# Verificar entorno virtual
if [ ! -d "venv" ]; then
    echo "❌ ERROR: No se encuentra el entorno virtual 'venv'"
    echo "   Ejecuta primero: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activar entorno
source venv/bin/activate

# Crear directorio de logs si no existe
mkdir -p logs/training

# Lanzar entrenamiento en background
echo "🔧 Iniciando entrenamiento en background..."
echo ""

nohup python3 -u train_local_optimized.py > logs/training/train_local_12k_$(date +%Y%m%d_%H%M%S).log 2>&1 &
PID=$!
echo $PID > training_local.pid

echo "✅ Entrenamiento iniciado exitosamente"
echo ""
echo "📊 PID del proceso: $PID"
echo "📝 Log principal: logs/training/train_local_12k_*.log"
echo "📈 CSV con métricas: logs/training/train_local_12k.csv"
echo ""
echo "================================================================================"
echo "📖 COMANDOS ÚTILES PARA MONITOREAR"
echo "================================================================================"
echo ""
echo "# Ver progreso en tiempo real:"
echo "  tail -f logs/training/train_local_12k_*.log"
echo ""
echo "# Ver métricas época por época:"
echo "  tail -f logs/training/train_local_12k.csv"
echo ""
echo "# Verificar que el proceso sigue corriendo:"
echo "  ps -p $PID"
echo "  # o"
echo "  ps aux | grep train_local_optimized"
echo ""
echo "# Ver uso de CPU:"
echo "  top -p $PID"
echo ""
echo "# Detener el entrenamiento (si es necesario):"
echo "  kill $PID"
echo ""
echo "================================================================================"
echo "⏰ TIEMPO ESTIMADO"
echo "================================================================================"
echo ""
echo "Inicio: $(date)"
echo "Fin estimado: $(date -d '+18 hours')"
echo ""
echo "💡 TIP: Deja tu PC encendido durante la noche"
echo "💡 TIP: El entrenamiento se detendrá solo si converge antes (Early Stopping)"
echo ""
echo "================================================================================"
echo ""
echo "🎉 ¡Entrenamiento en progreso! Revisa el log para ver el avance."
echo ""
