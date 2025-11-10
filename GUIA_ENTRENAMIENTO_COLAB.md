# Guía Completa: Entrenamiento en Google Colab

## Objetivo: Completar Issue SP-2-T8 con CER ≤ 10%

**Duración total**: 3-4 horas (2-3h entrenamiento + 30min setup + 30min evaluación)

---

## Prerequisitos

- Cuenta de Google (Gmail)
- Acceso a Google Drive
- Acceso a Google Colab (https://colab.research.google.com)

---

## PASO 1: Subir Dataset a Google Drive (10 minutos)

### 1.1 Localizar el archivo comprimido

El dataset ya está comprimido y listo en tu escritorio:

```
/home/university/Desktop/ohg_lines.tar.gz
```

**Tamaño**: 385 MB

### 1.2 Subir a Google Drive

1. Abre tu navegador
2. Ve a https://drive.google.com
3. Inicia sesión con tu cuenta de Google
4. Haz clic en "Nuevo" → "Subir archivo"
5. Selecciona el archivo: `/home/university/Desktop/ohg_lines.tar.gz`
6. Espera a que termine la subida (385MB ~ 5-10 minutos según tu conexión)
7. **Verifica** que el archivo esté en la **raíz** de tu Google Drive (no dentro de ninguna carpeta)

---

## PASO 2: Abrir Google Colab y Configurar GPU (5 minutos)

### 2.1 Abrir el notebook

1. Ve a https://colab.research.google.com
2. En la ventana que se abre, haz clic en "Subir"
3. Selecciona el archivo: `/home/university/Desktop/tesis-transcripcion/COLAB_ENTRENAMIENTO_COMPLETO.ipynb`
4. El notebook se abrirá en Colab

**Alternativa**: También puedes subir el notebook a Google Drive y abrirlo desde allí con "Abrir con → Google Colaboratory"

### 2.2 Activar GPU T4

**IMPORTANTE**: Sin GPU, el entrenamiento tardará 10-15 horas en lugar de 2-3 horas.

1. En el menú superior de Colab: `Entorno de ejecución` → `Cambiar tipo de entorno de ejecución`
2. En "Acelerador por hardware", selecciona: **T4 GPU**
3. Haz clic en "Guardar"

### 2.3 Verificar GPU

Ejecuta la **Celda 1** del notebook (haz clic en el botón de play ▶️ a la izquierda de la celda).

Deberías ver algo como:

```
✅ GPU detectada: [PhysicalDevice(name='/physical_device:GPU:0', device_type='GPU')]
   Nombre: /device:GPU:0
```

Si ves "❌ NO HAY GPU", repite el paso 2.2.

---

## PASO 3: Montar Google Drive y Extraer Dataset (2 minutos)

### 3.1 Ejecutar Celda 2 (primera parte)

1. Ejecuta la **Celda 2** (primera parte del notebook)
2. Aparecerá un enlace: "Go to this URL in a browser"
3. Haz clic en el enlace
4. Selecciona tu cuenta de Google
5. Haz clic en "Permitir"
6. Copia el código de autorización que aparece
7. Pégalo en el campo de Colab y presiona Enter

Deberías ver:

```
✅ Dataset encontrado: /content/drive/MyDrive/ohg_lines.tar.gz
-rw------- 1 root root 385M ...
```

### 3.2 Ejecutar Celda 2 (segunda parte)

1. Ejecuta la siguiente celda de código (extraer dataset)
2. Esto toma ~1 minuto
3. Deberías ver:

```
✅ Dataset completo listo para entrenar
   Imágenes: 15553
   Transcripciones: 15553
```

---

## PASO 4: Entrenar el Modelo (2-3 horas) ⏰

### 4.1 Iniciar entrenamiento

1. Ejecuta la **Celda 3** (código de entrenamiento)
2. El entrenamiento comenzará automáticamente
3. Verás el progreso época por época:

```
Epoch 1/150
... progress bar ...
loss: 45.2341 - val_loss: 42.1234
```

### 4.2 Monitorear el progreso

El entrenamiento mostrará:
- **Época actual** (X/150)
- **Loss de entrenamiento** (debería bajar)
- **Val loss** (debería bajar y estabilizarse)
- **Tiempo por época** (~60-90 segundos con GPU T4)

**Señales de buen entrenamiento**:
- ✅ Val loss disminuye gradualmente
- ✅ "Epoch X: val_loss improved from X to Y" cada pocas épocas
- ✅ No hay errores de memoria

**Señales de problemas**:
- ❌ "ResourceExhaustedError" → Reduce BATCH_SIZE en la celda 3
- ❌ Val loss no baja después de 20 épocas → Puede terminar con Early Stopping (esto es normal)

### 4.3 Esperar finalización

El entrenamiento terminará cuando:
1. Llegue a 150 épocas, O
2. Early Stopping se active (si val_loss no mejora en 20 épocas)

Cuando termine, verás:

```
✅ ENTRENAMIENTO COMPLETADO
   Mejor modelo: /content/best_model_full_15k.keras
   Modelo final: /content/modelo_final_15k.keras

📊 Loss final: X.XXXX
📊 Val loss final: X.XXXX
📊 Mejor val loss: X.XXXX
```

**IMPORTANTE**: Anota el **mejor val loss**. Si es menor a ~15-20, hay buenas probabilidades de CER < 10%.

---

## PASO 5: Guardar Modelo en Google Drive (1 minuto)

### 5.1 Ejecutar Celda 4

1. Ejecuta la **Celda 4** (copiar modelo a Drive)
2. Espera a que termine (toma ~30 segundos)
3. Verás:

```
✅ MODELOS GUARDADOS EN GOOGLE DRIVE:
   - best_model_full_15k.keras (mejor durante entrenamiento)
   - modelo_final_15k.keras (última época)
```

### 5.2 Verificar en Google Drive

1. Ve a https://drive.google.com
2. Deberías ver los dos archivos en la raíz:
   - `best_model_full_15k.keras` (~250 MB)
   - `modelo_final_15k.keras` (~250 MB)

---

## PASO 6: Descargar Modelo a tu PC (5 minutos)

### 6.1 Descargar desde Google Drive

1. Ve a https://drive.google.com
2. Busca el archivo: `best_model_full_15k.keras`
3. Haz clic derecho → "Descargar"
4. Espera a que termine la descarga (250 MB)

**Ubicación de descarga** (normalmente):
```
/home/university/Descargas/best_model_full_15k.keras
```

### 6.2 Mover modelo a la carpeta del proyecto

Ejecuta en tu terminal:

```bash
mv ~/Descargas/best_model_full_15k.keras ~/Desktop/tesis-transcripcion/model/checkpoints/
```

Verifica que esté en su lugar:

```bash
ls -lh ~/Desktop/tesis-transcripcion/model/checkpoints/best_model_full_15k.keras
```

Deberías ver algo como:
```
-rw-rw-r-- 1 university university 250M nov 5 XX:XX best_model_full_15k.keras
```

---

## PASO 7: Evaluar el Modelo Localmente (10 minutos)

### 7.1 Activar entorno virtual

```bash
cd ~/Desktop/tesis-transcripcion
source venv/bin/activate
```

### 7.2 Ejecutar evaluación

```bash
python3 evaluate_colab_model.py
```

### 7.3 Interpretar resultados

El script mostrará:

```
📊 RESULTADOS FINALES - Issue SP-2-T8
================================================================================

🎯 Character Error Rate (CER): X.XX%
🎯 Word Error Rate (WER): XX.XX%

📈 Muestras evaluadas: 1500

================================================================================
✅ VERIFICACIÓN CRITERIO SP-2-T8
================================================================================
✅ CER ≤ 10%: CUMPLIDO (X.XX%)

🎉 ISSUE SP-2-T8 COMPLETADO EXITOSAMENTE
```

**Casos**:

1. **CER ≤ 10%**: ✅ **ISSUE COMPLETADO** → Continúa al Paso 8
2. **CER entre 10-15%**: ⚠️ Muy cerca, podrías:
   - Entrenar más épocas en Colab (aumentar EPOCHS a 200)
   - Ajustar hiperparámetros
3. **CER > 15%**: ❌ Necesitas reentrenar con ajustes:
   - Aumentar épocas (200-250)
   - Aumentar RNN_UNITS a 512
   - Verificar que usaste GPU T4 en Colab

---

## PASO 8: Documentar Resultados (15 minutos)

### 8.1 Resultados automáticos guardados

El script ya guardó resultados en:
```
logs/evaluation/colab_model_results.txt
```

### 8.2 Actualizar documentación del issue

Crea un documento resumen con:

```markdown
# Issue SP-2-T8 - Resultados Finales

## Criterios de Aceptación

✅ **1. Realizar al menos 3 experimentos**
- Experimento 1: 1,500 líneas, 20 épocas, val_loss: 107.82
- Experimento 2: 3,000 líneas, 30 épocas, val_loss: 107.33
- **Experimento 3: 15,553 líneas, 150 épocas, CER: X.XX%** ← FINAL

✅ **2. CER < 10%**
- **CER obtenido: X.XX%** ✅

✅ **3. Modelo guardado**
- Modelo: `model/checkpoints/best_model_full_15k.keras`
- Tamaño: 250 MB
- Arquitectura: CNN-LSTM-CTC (6 capas CNN, 3 capas LSTM)

## Configuración Final

- Dataset: 15,553 líneas OHG
- Épocas: 150 (con Early Stopping)
- Batch size: 16
- RNN units: 256
- Optimizador: Adam con learning rate decay
- Data augmentation: Activado
- Hardware: GPU T4 en Google Colab
- Tiempo de entrenamiento: ~2.5 horas

## Métricas Finales

- **CER**: X.XX%
- **WER**: XX.XX%
- **Val loss**: X.XXXX
```

---

## PASO 9: Commit y Cierre del Issue (10 minutos)

### 9.1 Hacer commit de los resultados

```bash
cd ~/Desktop/tesis-transcripcion

# Añadir archivos
git add logs/evaluation/colab_model_results.txt
git add evaluate_colab_model.py
git add COLAB_ENTRENAMIENTO_COMPLETO.ipynb
git add GUIA_ENTRENAMIENTO_COLAB.md

# Commit
git commit -m "$(cat <<'EOF'
Issue SP-2-T8: Optimización completada con CER ≤ 10%

Resultados:
- CER: X.XX% ✅
- WER: XX.XX%
- Modelo: best_model_full_15k.keras

Configuración:
- Dataset: 15,553 líneas OHG
- Épocas: 150 con Early Stopping
- GPU: T4 en Google Colab
- Arquitectura: CNN-LSTM-CTC optimizada

Criterios SP-2-T8:
✅ 3 experimentos realizados
✅ CER < 10% alcanzado
✅ Mejor modelo guardado

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Co-Authored-By: Claude <noreply@anthropic.com>
EOF
)"

# Push
git push origin main
```

### 9.2 Cerrar issue en GitLab

1. Ve a tu repositorio GitLab
2. Abre el Issue SP-2-T8
3. Escribe un comentario final:

```
Issue completado exitosamente.

**Resultados finales**:
- CER: X.XX% ✅
- WER: XX.XX%

**Criterios de aceptación**: TODOS CUMPLIDOS ✅

Modelo guardado en: model/checkpoints/best_model_full_15k.keras
Logs en: logs/evaluation/colab_model_results.txt

Commit: [hash del commit]
```

4. Cierra el issue

---

## Resumen de Archivos Generados

```
tesis-transcripcion/
├── COLAB_ENTRENAMIENTO_COMPLETO.ipynb    # Notebook de Colab
├── GUIA_ENTRENAMIENTO_COLAB.md           # Esta guía
├── evaluate_colab_model.py               # Script de evaluación
├── model/checkpoints/
│   └── best_model_full_15k.keras         # Modelo entrenado (250 MB)
└── logs/evaluation/
    └── colab_model_results.txt           # Resultados detallados
```

---

## Solución de Problemas

### Problema: "No se encontró ohg_lines.tar.gz en Drive"

**Solución**:
1. Verifica que el archivo esté en la **raíz** de Google Drive
2. Asegúrate de que se llame exactamente: `ohg_lines.tar.gz`
3. Refresca la conexión de Drive en Colab (vuelve a ejecutar la celda 2)

### Problema: "ResourceExhaustedError" (memoria agotada)

**Solución**:
1. En la Celda 3, cambia `BATCH_SIZE = 16` a `BATCH_SIZE = 8`
2. Reinicia el entorno (Entorno de ejecución → Reiniciar entorno de ejecución)
3. Vuelve a ejecutar todas las celdas

### Problema: Val loss no mejora después de muchas épocas

**Solución**:
- Esto es normal. Early Stopping detendrá el entrenamiento automáticamente.
- El mejor modelo se guarda automáticamente cuando val_loss es mínimo.

### Problema: CER > 10% después de entrenar

**Opciones**:
1. **Entrenar más tiempo**: Aumenta `EPOCHS = 200` o `EPOCHS = 250`
2. **Modelo más grande**: Aumenta `rnn_units=512`
3. **Más data augmentation**: Aumenta probabilidad en función `augment_image`
4. **Verificar dataset**: Asegúrate de que se cargaron las 15,553 líneas

---

## Tiempo Estimado Total

| Paso | Actividad | Tiempo |
|------|-----------|--------|
| 1 | Subir dataset a Drive | 10 min |
| 2 | Configurar Colab y GPU | 5 min |
| 3 | Montar Drive y extraer | 2 min |
| 4 | **Entrenar modelo** | **2-3 horas** |
| 5 | Guardar en Drive | 1 min |
| 6 | Descargar a PC | 5 min |
| 7 | Evaluar localmente | 10 min |
| 8 | Documentar | 15 min |
| 9 | Commit y cerrar issue | 10 min |
| **TOTAL** | | **~3-4 horas** |

---

## Notas Importantes

1. **No cierres la pestaña de Colab** mientras entrena (se perderá el progreso)
2. **Guarda progreso frecuentemente**: Colab puede desconectarse después de ~12h de inactividad
3. **GPU gratis tiene límites**: Si se te acaba el tiempo de GPU, espera 24h o usa Colab Pro
4. **Descarga el modelo inmediatamente**: No dejes archivos importantes solo en Colab

---

## Siguiente Paso: Sprint 3

Una vez completado SP-2-T8, continuar con:
- **Issue SP-3-T9**: Evaluación del modelo
- **Issue SP-3-T10**: Deployment y herramienta de transcripción

---

**¡Éxito con tu entrenamiento!** 🚀
