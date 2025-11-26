# 📘 INSTRUCCIONES PARA ENTRENAR EN GOOGLE COLAB

## 🇪🇸 MODELO EN ESPAÑOL HISTÓRICO

**IMPORTANTE:** El notebook usa `Riksarkivet/trocr-base-historical-spanish-v1`

**Ventajas sobre el modelo en inglés:**
- ✅ Pre-entrenado en **documentos históricos españoles**
- ✅ Conoce vocabulario español (ñ, á, é, í, ó, ú, ü, etc.)
- ✅ Entiende abreviaturas antiguas (Dn., Sr., etc.)
- ✅ Converge **más rápido** (menos épocas = menos tiempo)
- ✅ **CER inicial más bajo** (empieza de ~20% en lugar de ~40%)

---

## ✅ Requisitos Previos

### 1. Dataset en Google Drive

Tu Google Drive debe tener esta estructura:

```
Google Drive/
└── MyDrive/
    └── custom_dataset/
        ├── lines/              (336 imágenes PNG)
        └── transcriptions/     (336 archivos TXT)
```

**Ya lo tienes listo** ✅

### 2. Notebook de Colab

Archivo: `ENTRENAR_TROCR_COLAB.ipynb` (en esta carpeta)

---

## 🚀 PASOS PARA ENTRENAR

### Paso 1: Subir Notebook a Google Colab

**Opción A - Subir directamente:**
1. Ve a [Google Colab](https://colab.research.google.com/)
2. Archivo → Subir notebook
3. Selecciona `ENTRENAR_TROCR_COLAB.ipynb`

**Opción B - Desde Google Drive:**
1. Sube `ENTRENAR_TROCR_COLAB.ipynb` a tu Google Drive
2. Doble clic en el archivo
3. Se abrirá automáticamente en Google Colab

---

### Paso 2: Configurar GPU (MUY IMPORTANTE)

1. En Colab, ve a: **Entorno de ejecución → Cambiar tipo de entorno de ejecución**
2. **Acelerador por hardware:** Selecciona **T4 GPU** (o cualquier GPU disponible)
3. Click en **Guardar**

⚠️ **SIN GPU, el entrenamiento tomará HORAS en lugar de minutos**

---

### Paso 3: Ejecutar el Notebook

**Opción recomendada - Ejecutar todo:**

1. En el menú: **Entorno de ejecución → Ejecutar todas**
2. Espera y observa el progreso

**O ejecuta celda por celda:**

1. Click en cada celda y presiona `Shift + Enter`
2. Espera a que termine antes de ejecutar la siguiente

---

### Paso 4: Montar Google Drive

Cuando ejecutes la celda de "Montar Google Drive":

1. Aparecerá un botón "Conectar a Google Drive"
2. Click en el botón
3. Selecciona tu cuenta de Google
4. Acepta los permisos
5. Espera a ver: ✅ "Mounted at /content/drive"

---

### Paso 5: Monitorear el Entrenamiento

Durante el entrenamiento verás mensajes como:

```
================================================================================
📊 EPOCH 1 - CER: 45.23%
   📈 Faltan 37.23% para alcanzar meta
   📉 Mejor CER hasta ahora: 45.23%
================================================================================

[... entrenamiento ...]

================================================================================
📊 EPOCH 8 - CER: 7.85%
   🎯 META ALCANZADA: CER 7.85% < 8.0%
   ✅ Deteniendo entrenamiento
================================================================================
```

**El entrenamiento se detendrá automáticamente al alcanzar CER < 8%**

---

### Paso 6: Descargar el Modelo Entrenado

Una vez completado el entrenamiento:

#### Método 1 - Descargar desde Colab:

1. En el panel izquierdo de Colab, click en el ícono de carpeta 📁
2. Busca el archivo `modelo_paleografia_final.zip`
3. Click derecho → Descargar

#### Método 2 - Desde Google Drive:

El modelo se copió automáticamente a:
```
Google Drive/MyDrive/modelo_paleografia_final.zip
```

Descárgalo desde Drive.

---

### Paso 7: Instalar el Modelo en tu Sistema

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

3. ⚠️ **IMPORTANTE:** Reemplaza el modelo anterior si existe

---

### Paso 8: Probar el Nuevo Modelo

Ejecuta en tu sistema local:

```bash
cd sistema-transcripcion-paleografica-1
python probar_lineas_reales.py
```

**Deberías ver transcripciones DIFERENTES para cada línea, sin repetir "Señor Governador Dn. Pedro Sirpa"**

---

## 📊 RESULTADOS ESPERADOS

### Métricas objetivo:

- ✅ **CER < 8%** en validación
- ✅ **Transcripciones diversas** (no repeticiones)
- ✅ **Mejor que modelo base** (que tiene CER ~30-40% en paleografía)

### Comparación con modelo actual:

| Métrica | Modelo Actual | Nuevo Modelo |
|---------|---------------|--------------|
| Dataset | 29 líneas | 335 líneas |
| Diversidad | Baja (repeticiones) | 100% (únicas) |
| Sesgo | Alto ("Señor Governador...") | Ninguno |
| CER esperado | N/A (sobre-entrenado) | **< 8%** |

---

## ⏱️ TIEMPO ESTIMADO

Con GPU T4 en Google Colab + Modelo en Español:

- **Por época:** ~3-5 minutos
- **Épocas necesarias:** 5-12 épocas (menos que con modelo en inglés)
- **Tiempo total:** 20-60 minutos

**Por qué es más rápido:**
- El modelo español ya conoce el idioma
- Empieza con CER ~20% (vs ~40% del inglés)
- Converge más rápido al objetivo de 8%

⚠️ **Sin GPU:** Puede tomar 10-20x más tiempo

---

## 🔧 SOLUCIÓN DE PROBLEMAS

### Problema: "RuntimeError: CUDA out of memory"

**Solución:**
1. Edita la celda de training arguments
2. Reduce `per_device_train_batch_size` de 8 a 4:
   ```python
   per_device_train_batch_size=4,
   per_device_eval_batch_size=4,
   ```

### Problema: "No se encontró custom_dataset"

**Solución:**
1. Verifica que la carpeta esté en `Google Drive/MyDrive/custom_dataset/`
2. Asegúrate de haber montado Google Drive correctamente
3. Ejecuta esta celda para verificar:
   ```python
   !ls -lh '/content/drive/MyDrive/custom_dataset/'
   ```

### Problema: "El entrenamiento no se detiene en CER < 8%"

**Solución:**

Si después de 25+ épocas no alcanza CER < 8%:

1. **Revisa las transcripciones del dataset:**
   - ¿Son correctas?
   - ¿Hay muchos errores?

2. **Ajusta hiperparámetros:**
   - Aumenta épocas a 100
   - Reduce learning rate a `3e-5`
   - Aumenta batch size a 16 (si hay memoria)

3. **Considera usar el modelo con el CER más bajo alcanzado**
   - Aún con CER ~10-12% será MUCHO mejor que el actual

### Problema: "Colab se desconectó"

**Solución:**

El modelo se guarda automáticamente en Google Drive cada época.

1. Ve a Google Drive
2. Busca `modelo_paleografia_final.zip`
3. Descárgalo (será el mejor modelo hasta el momento de desconexión)

---

## 📈 MONITOREO DURANTE EL ENTRENAMIENTO

### Qué observar:

1. **CER debe BAJAR** en cada época (o casi siempre)
   ```
   Época 1: CER 45%
   Época 2: CER 38%
   Época 3: CER 32%
   ...
   Época 12: CER 7.5% ← META ALCANZADA
   ```

2. **Training loss y Validation loss:**
   - Ambos deben bajar
   - Si train baja pero val sube → sobre-entrenamiento

3. **Ejemplos de transcripciones:**
   - Al final verás 5 ejemplos
   - Compara "Ground Truth" vs "Predicción"
   - Deberían ser MUY similares si CER < 8%

---

## ✅ CHECKLIST DE VERIFICACIÓN

Antes de entrenar, verifica:

- [ ] Carpeta `custom_dataset` en Google Drive con `lines/` y `transcriptions/`
- [ ] GPU activada en Colab (T4 o superior)
- [ ] Notebook subido a Colab correctamente
- [ ] Espacio suficiente en Google Drive (~2 GB para modelo final)

Durante el entrenamiento:

- [ ] CER está bajando en cada época
- [ ] No hay errores de memoria
- [ ] Colab no se ha desconectado

Después del entrenamiento:

- [ ] CER final < 8% ✅
- [ ] Modelo guardado en Drive
- [ ] Descargado a tu sistema local
- [ ] Probado con `probar_lineas_reales.py`

---

## 💡 TIPS ADICIONALES

1. **Mantén la pestaña de Colab abierta** durante el entrenamiento
   - Colab puede desconectarse si cierras la pestaña

2. **Ejecuta en horarios de baja demanda** (madrugada, madrugada)
   - Más probabilidad de obtener GPU buena

3. **No cierres la sesión de Google Drive**
   - Necesita estar montada durante todo el entrenamiento

4. **Guarda la gráfica de CER**
   - Se genera automáticamente: `cer_evolution.png`
   - Útil para tu tesis

5. **Anota el CER final**
   - Lo necesitarás para documentar en tu tesis

---

## 🎯 SIGUIENTE PASO DESPUÉS DE ENTRENAR

Una vez tengas el modelo con CER < 8%:

1. Instálalo en tu sistema
2. Ejecuta `python ejecutar_sistema.py`
3. Carga un documento paleográfico
4. Segmenta y transcribe
5. Verifica que las transcripciones sean DIFERENTES y sin sesgo

**Deberías ver transcripciones correctas sin repetir siempre "Señor Governador Dn. Pedro Sirpa"**

---

## 📞 SI NECESITAS AYUDA

Si encuentras algún error durante el entrenamiento:

1. Copia el mensaje de error completo
2. Anota en qué celda ocurrió
3. Verifica la sección "Solución de Problemas" arriba

---

**¡Buena suerte con el entrenamiento! 🚀**

Con 335 líneas únicas y data augmentation, deberías alcanzar CER < 8% sin problemas.
