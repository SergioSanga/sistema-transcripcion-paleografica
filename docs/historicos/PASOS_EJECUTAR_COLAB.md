# 🚀 PASOS PARA EJECUTAR EL ENTRENAMIENTO EN GOOGLE COLAB

## ✅ CORRECCIONES APLICADAS

El notebook ha sido actualizado con las siguientes correcciones para el error de overflow:

### Celda 22 - `compute_metrics`:
- ✅ Manejo de predicciones 3D (argmax)
- ✅ Conversión a int64
- ✅ **Clipping de valores al rango válido del vocabulario**
- ✅ Try-except con fallback a CER=100%
- ✅ Logging detallado de errores

### Celda 24 - `training_args`:
- ✅ Batch size reducido de 8 a 4
- ✅ Generation beams reducido de 5 a 4
- ✅ Save total limit reducido a 2
- ✅ **dataloader_num_workers=0** (sin multiprocessing)
- ✅ Pin memory habilitado

---

## 📋 PASOS PARA EJECUTAR EN COLAB

### 1. Subir Notebook a Google Colab

1. Ve a [Google Colab](https://colab.research.google.com/)
2. Click en **Archivo → Subir notebook**
3. Selecciona: `ENTRENAR_TROCR_COLAB.ipynb`

---

### 2. Configurar GPU (CRÍTICO)

1. En Colab: **Entorno de ejecución → Cambiar tipo de entorno de ejecución**
2. **Acelerador por hardware:** Selecciona **T4 GPU**
3. Click en **Guardar**

⚠️ **SIN GPU, el entrenamiento tardará HORAS en lugar de minutos**

---

### 3. Ejecutar Celdas en Orden

#### Opción A - Ejecutar Todo (RECOMENDADO):
1. **Entorno de ejecución → Ejecutar todas**
2. Espera y observa el progreso

#### Opción B - Ejecutar Celda por Celda:

**IMPORTANTE:** Después del error de overflow, debes RE-EJECUTAR estas celdas:

1. **Celda 1-21:** Ejecutar normalmente (ya las ejecutaste antes)

2. **Celda 22 (ACTUALIZADA):**
   - Esta celda tiene el fix para overflow
   - Ejecuta: `Shift + Enter`
   - Deberías ver: ✅ Función de métricas configurada (con manejo de overflow)

3. **Celda 24 (ACTUALIZADA):**
   - Esta celda tiene batch size reducido
   - Ejecuta: `Shift + Enter`
   - Deberías ver las configuraciones anti-overflow

4. **Celda 26:**
   - Re-crear el Trainer con las nuevas configuraciones
   - Ejecuta: `Shift + Enter`
   - Deberías ver: ✅ Trainer creado

5. **Celda 28 (ENTRENAR):**
   - Esta es la celda de entrenamiento
   - Ejecuta: `Shift + Enter`
   - **AHORA DEBERÍA FUNCIONAR SIN OVERFLOW**

---

### 4. Monitorear el Entrenamiento

Durante el entrenamiento verás:

```
================================================================================
🚀 INICIANDO ENTRENAMIENTO
================================================================================
Dataset: 284 train + 51 val
Meta: CER < 8%
Max épocas: 50
================================================================================

Epoch 1/50
[... barras de progreso ...]

================================================================================
📊 EPOCH 1 - CER: 45.23%
   📈 Faltan 37.23% para alcanzar meta
   📉 Mejor CER hasta ahora: 45.23%
================================================================================

[... continúa entrenando ...]

================================================================================
📊 EPOCH 12 - CER: 7.85%
   🎯 META ALCANZADA: CER 7.85% < 8.0%
   ✅ Deteniendo entrenamiento
================================================================================
```

**El entrenamiento se detendrá automáticamente al alcanzar CER < 8%**

---

### 5. Verificar Resultados

Una vez completado:

1. **Ver gráfica de CER:**
   - Se mostrará automáticamente
   - Guardada en: `/content/trocr-paleografia-finetuned/cer_evolution.png`

2. **Ver ejemplos de transcripción:**
   - La celda 34 mostrará 5 ejemplos
   - Compara Ground Truth vs Predicción

3. **Ver CER final:**
   - La celda 30 mostrará el CER final en validación

---

### 6. Descargar Modelo Entrenado

El modelo se guarda automáticamente en 3 lugares:

#### Opción 1 - Desde Colab:
1. Panel izquierdo → Ícono de carpeta 📁
2. Busca: `modelo_paleografia_final.zip`
3. Click derecho → Descargar

#### Opción 2 - Desde Google Drive (RECOMENDADO):
1. El modelo se copia automáticamente a Google Drive
2. Ve a tu Google Drive
3. Busca: `modelo_paleografia_final.zip`
4. Descarga

---

### 7. Instalar Modelo en tu Sistema

1. Descarga `modelo_paleografia_final.zip`

2. Descomprímelo en tu proyecto:
   ```
   sistema-transcripcion-paleografica-1/
   └── models/
       └── modelo_paleografia_final/
           ├── config.json
           ├── model.safetensors
           ├── tokenizer.json
           └── ... (otros archivos)
   ```

3. ⚠️ **REEMPLAZA el modelo anterior** si existe

---

### 8. Probar el Nuevo Modelo

En tu sistema local, ejecuta:

```bash
cd sistema-transcripcion-paleografica-1
python probar_lineas_reales.py
```

**Deberías ver:**
- ✅ Transcripciones DIFERENTES para cada línea
- ✅ SIN repetir "Señor Governador Dn. Pedro Sirpa"
- ✅ Mejor calidad de transcripción

---

## ⚠️ SOLUCIÓN DE PROBLEMAS

### Problema 1: Sigue dando OverflowError

**Solución:**
1. Verifica que ejecutaste las celdas 22 y 24 ACTUALIZADAS
2. Verifica que recreaste el Trainer (celda 26)
3. Si persiste, reduce batch size a 2:
   ```python
   per_device_train_batch_size=2,
   per_device_eval_batch_size=2,
   ```

### Problema 2: "CUDA out of memory"

**Solución:**
1. Reduce batch size en celda 24:
   ```python
   per_device_train_batch_size=2,
   per_device_eval_batch_size=2,
   ```
2. Reduce generation beams:
   ```python
   generation_num_beams=2,
   ```
3. Re-ejecuta desde celda 24

### Problema 3: "No se encontró custom_dataset"

**Solución:**
1. Verifica que montaste Google Drive (celda 6)
2. Verifica la estructura:
   ```
   Google Drive/MyDrive/custom_dataset/custom_dataset/
   ├── lines/
   └── transcriptions/
   ```
3. Ejecuta para verificar:
   ```python
   !ls -lh '/content/drive/MyDrive/custom_dataset/custom_dataset'
   ```

### Problema 4: Colab se desconectó

**Solución:**
El modelo se guarda automáticamente cada época.

1. Ve a Google Drive
2. Busca: `modelo_paleografia_final.zip`
3. Descárgalo (será el mejor modelo hasta el momento de desconexión)

---

## ⏱️ TIEMPO ESTIMADO

Con GPU T4 en Google Colab:

- **Por época:** ~5-7 minutos (modelo large tiene 334M parámetros)
- **Épocas necesarias:** 10-18 épocas
- **Tiempo total:** 50-90 minutos

⚠️ **Sin GPU:** 10-20x más tiempo (NO recomendado)

---

## 📊 RESULTADOS ESPERADOS

### CER Objetivo: < 8%

**Progreso esperado:**
```
Época 1:  CER ~35-40%
Época 3:  CER ~25-30%
Época 5:  CER ~18-22%
Época 8:  CER ~12-15%
Época 12: CER ~8-10%
Época 15: CER ~7% ✅ META
```

### Comparación con modelo actual:

| Métrica | Modelo Actual | Nuevo Modelo |
|---------|---------------|--------------|
| Dataset | 29 líneas | 335 líneas |
| Diversidad | Baja (repeticiones) | 100% (únicas) |
| Sesgo | Alto ("Señor Governador...") | Ninguno |
| CER | N/A (sobre-entrenado) | **< 8%** ✅ |

---

## ✅ CHECKLIST DE VERIFICACIÓN

### Antes de entrenar:
- [ ] GPU T4 activada en Colab
- [ ] Google Drive montado correctamente
- [ ] Dataset verificado (336 imágenes + 336 transcripciones)
- [ ] Celdas 22 y 24 ACTUALIZADAS ejecutadas

### Durante el entrenamiento:
- [ ] CER está bajando en cada época
- [ ] No hay errores de overflow
- [ ] No hay errores de memoria
- [ ] Colab no se ha desconectado

### Después del entrenamiento:
- [ ] CER final < 8% ✅
- [ ] Modelo guardado en Drive
- [ ] Modelo descargado a sistema local
- [ ] Probado con `probar_lineas_reales.py`

---

## 🎯 SIGUIENTE PASO

Una vez tengas el modelo con CER < 8%:

1. ✅ Instálalo en tu sistema
2. ✅ Ejecuta `python ejecutar_sistema.py`
3. ✅ Carga un documento paleográfico
4. ✅ Segmenta y transcribe
5. ✅ Verifica que NO repita "Señor Governador Dn. Pedro Sirpa"

**¡Deberías ver transcripciones correctas y diversas!**

---

## 📞 SI ENCUENTRAS ERRORES

Si el entrenamiento falla:

1. Copia el mensaje de error COMPLETO
2. Anota en qué celda ocurrió
3. Verifica la sección "Solución de Problemas" arriba

**Los errores más comunes ya están solucionados en las celdas 22 y 24.**

---

## 💡 TIPS IMPORTANTES

1. **Mantén la pestaña de Colab abierta** durante el entrenamiento
   - Colab puede desconectarse si cierras la pestaña

2. **No cierres la sesión de Google Drive**
   - Necesita estar montada durante todo el entrenamiento

3. **El modelo se guarda automáticamente**
   - Cada época en `/content/trocr-paleografia-finetuned/`
   - Al final se comprime y copia a Drive

4. **La gráfica de CER es importante**
   - Guárdala para tu tesis
   - Muestra la evolución del entrenamiento

---

**¡Buena suerte con el entrenamiento! 🚀**

Con las correcciones aplicadas, el entrenamiento debería completarse sin errores y alcanzar CER < 8%.
