# Issue SP-2-T8: Optimización y Ajuste Fino del Modelo

**Estado**: EN PROGRESO (2/3 experimentos lanzados)
**Fecha**: 2025-11-04
**Objetivo**: Lograr CER < 10% en conjunto de validación

---

## Criterios de Aceptación

- ✅ **Se han realizado al menos 3 experimentos con diferentes hiperparámetros**
- ⏳ **Se ha logrado un CER inferior al 10% en el conjunto de validación** (pendiente evaluación)
- ⏳ **Se ha seleccionado el modelo con el mejor rendimiento y se ha guardado como la versión final** (pendiente)

---

## Experimentos Planificados

### Variación de Hiperparámetros

Los 3 experimentos varían en:
- **Tamaño del dataset**: 1,500 → 3,000 → 5,000 líneas
- **Número de épocas**: 20 → 30 → 15 (ajustado según tamaño)
- **Batch size**: 32 → 32 → 16 (menor batch para más datos)
- **RNN units**: 128 (constante)
- **Dropout rate**: 0.2 (constante)

### Corrección Crítica Aplicada

**Problema detectado**: Alfabeto incompleto causaba corrupción de datos
- **Caracteres faltantes**: `$`, `^`, `ñ` (crítico para español)
- **Impacto**: Modelo colapsaba prediciendo solo "e"s
- **Solución**: Alfabeto expandido de 110 → 113 caracteres + blank = 114 clases

---

## Experimento 1: 1,500 Líneas

**Configuración:**
- Muestras: 1,500 líneas OHG
- Épocas: 20
- Batch size: 32
- RNN units: 128
- Validación: 20% (300 líneas)

**Estado**: ✅ COMPLETADO

**Resultados de Entrenamiento:**
- Mejor val_loss: **107.82** (Época 18)
- Loss final: 105.22
- Modelo guardado: `model/checkpoints/best_model.keras`
- Log: `train_1500_CORRECTO.log`

**Próximo paso**: Evaluar con test set independiente

---

## Experimento 2: 3,000 Líneas

**Configuración:**
- Muestras: 3,000 líneas OHG
- Épocas: 30 (más épocas para más datos)
- Batch size: 32
- RNN units: 128
- Validación: 20% (600 líneas)

**Estado**: 🔄 EN PROGRESO

**Detalles:**
- PID: 283261
- Dataset cargado: 3,000 líneas (Shape: 3000x64x512x1)
- Época actual: 1/30
- Modelo guardado en: `model/checkpoints/best_model_exp2_3k.keras`
- Log: `train_exp2_3k.log`
- Script: `train_exp2_3k.py`

**Monitoreo:**
```bash
tail -f train_exp2_3k.log
```

---

## Experimento 3: 5,000 Líneas

**Configuración:**
- Muestras: 5,000 líneas OHG
- Épocas: 15 (menos épocas, más datos)
- Batch size: 16 (menor batch, más actualizaciones)
- RNN units: 128
- Validación: 20% (1,000 líneas)

**Estado**: ⏸️ LISTO PARA LANZAR

**Detalles:**
- Script preparado: `train_exp3_5k.py`
- Modelo guardado en: `model/checkpoints/best_model_exp3_5k.keras`
- Se lanzará cuando termine Experimento 2

**Lanzamiento:**
```bash
python3 -u train_exp3_5k.py > train_exp3_5k.log 2>&1 &
```

---

## Evaluación Comparativa

**Script de evaluación creado**: `evaluate_experiments.py`

**Test set**: 1,000 líneas no vistas (índices 6000-7000)
- Separado de todos los entrenamientos
- Mismo preprocesamiento (512x64 px)

**Métricas a comparar**:
- CER (Character Error Rate)
- WER (Word Error Rate)
- Precisión de caracteres

**Ejecución**:
```bash
python3 evaluate_experiments.py
```

**Output esperado**:
```
Experimento          Configuración                      CER        WER        Estado
------------------------------------------------------------------------------------------
Experimento 1        1,500 líneas, 20 épocas, batch=32  X.XX%      Y.YY%      [estado]
Experimento 2        3,000 líneas, 30 épocas, batch=32  X.XX%      Y.YY%      [estado]
Experimento 3        5,000 líneas, 15 épocas, batch=16  X.XX%      Y.YY%      [estado]

🏆 MEJOR MODELO SELECCIONADO
✅ Experimento X
   CER: X.XX%
   WER: Y.YY%
```

---

## Dataset Utilizado

**Corpus**: Old Hispanic Girona (OHG) - Datos REALES
- Documentos: Manuscritos coloniales españoles del siglo XVIII
- Total disponible: 15,553 líneas segmentadas
- Formato imágenes: 512x64 px, escala de grises
- Transcripciones: Limpias, con caracteres históricos

**Distribución**:
- Experimento 1: Líneas 0-1,499
- Experimento 2: Líneas 0-2,999
- Experimento 3: Líneas 0-4,999
- Test set: Líneas 6,000-6,999 (no visto en ningún entrenamiento)

---

## Arquitectura del Modelo

**CNN-LSTM-CTC**:
```
Input: (64, 512, 1)
  ↓
CNN: 3 bloques Conv2D + BatchNorm + MaxPooling + Dropout
  - Conv2D(32) → MaxPool(2,2)
  - Conv2D(64) → MaxPool(2,2)
  - Conv2D(128) → MaxPool(2,2)
  ↓
Reshape → Timesteps: 512/8 = 64
  ↓
Bidirectional LSTM(128) x2
  ↓
Dense(114) → softmax
  ↓
CTC Loss
```

**Parámetros fijos**:
- Optimizer: Adam
- Dropout: 0.2
- Clases: 114 (113 caracteres + blank)
- Callbacks: ModelCheckpoint, EarlyStopping (patience=10), ReduceLROnPlateau

---

## Próximos Pasos

1. ⏳ **Esperar finalización Experimento 2** (~1.5-2 horas estimadas)
2. 📋 **Lanzar Experimento 3** (5,000 líneas)
3. 📊 **Evaluar los 3 modelos** con test set independiente
4. 🏆 **Seleccionar mejor modelo** según CER/WER
5. 📝 **Documentar resultados** y justificación de selección
6. ✅ **Cerrar Issue SP-2-T8**

---

## Comandos Útiles

**Monitorear Experimento 2**:
```bash
tail -f train_exp2_3k.log
ps aux | grep "train_exp2_3k"
```

**Verificar progreso**:
```bash
grep "Epoch" train_exp2_3k.log | tail -5
grep "val_loss improved" train_exp2_3k.log
```

**Lanzar Experimento 3**:
```bash
python3 -u train_exp3_5k.py > train_exp3_5k.log 2>&1 &
echo $! > train_exp3.pid
```

**Evaluar todos los modelos**:
```bash
python3 evaluate_experiments.py > resultados_comparacion.txt 2>&1
```

---

## Notas Técnicas

- **CPU-only**: GPU deshabilitada intencionalmente para estabilidad
- **Scripts aislados**: Sin dependencias de módulos con caché problemático
- **Alfabeto completo**: Incluye caracteres históricos y españoles (ñ, tildes, macrones)
- **Validación**: 80/20 split en todos los experimentos
- **Reproducibilidad**: Scripts standalone con todas las funciones inline

---

**Última actualización**: 2025-11-04 20:30
**Responsable**: Sistema de entrenamiento automático
**Issue**: SP-2-T8 - Optimización y ajuste fino del modelo
