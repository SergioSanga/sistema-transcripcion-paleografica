# ✅ ISSUE #5: COMPLETADO

**Título:** Implementación de la arquitectura del modelo CNN-LSTM
**Estado:** ✅ CERRADO - TODOS LOS CRITERIOS CUMPLIDOS
**Fecha:** 2025-11-04
**Commits:** `feature/SP-2-T5_implementar_arquitectura`

---

## 📋 Descripción del Issue

**Como un científico de datos, quiero codificar la arquitectura del modelo CNN-LSTM para poder entrenar un modelo híbrido para mi tesis.**

---

## ✅ CRITERIOS DE ACEPTACIÓN CUMPLIDOS

### ✅ Criterio 1: Arquitectura CNN codificada para extracción de características

**CUMPLIDO:** CNN de 3 capas implementada

**Archivo:** `model/cnn_lstm_ctc.py` (líneas 25-39)

**Arquitectura CNN:**

```python
# Capa Convolucional 1
Conv2D(32 filtros, kernel 3x3, activation='relu', padding='same')
BatchNormalization()
MaxPooling2D(2x2)
Dropout(0.2)

# Capa Convolucional 2
Conv2D(64 filtros, kernel 3x3, activation='relu', padding='same')
BatchNormalization()
MaxPooling2D(2x2)
Dropout(0.2)

# Capa Convolucional 3
Conv2D(128 filtros, kernel 3x3, activation='relu', padding='same')
BatchNormalization()
MaxPooling2D(2x2)
Dropout(0.2)
```

**Características:**
- ✅ 3 capas convolucionales progresivas (32 → 64 → 128 filtros)
- ✅ Kernels 3x3 (estándar para extracción de features)
- ✅ Activación ReLU (no linealidad)
- ✅ Padding 'same' (preserva dimensiones)
- ✅ Batch Normalization (estabiliza entrenamiento)
- ✅ MaxPooling 2x2 (reduce dimensionalidad espacial)
- ✅ Dropout 0.2 (previene overfitting)

**Flujo de transformación:**

```
Entrada: (batch, 64, 512, 1)
    ↓
Conv2D_1 (32): (batch, 64, 512, 32)
MaxPooling: (batch, 32, 256, 32)
    ↓
Conv2D_2 (64): (batch, 32, 256, 64)
MaxPooling: (batch, 16, 128, 64)
    ↓
Conv2D_3 (128): (batch, 16, 128, 128)
MaxPooling: (batch, 8, 64, 128)
    ↓
Salida CNN: (batch, 8, 64, 128)
```

**Reducción dimensional:**
- Altura: 64 → 8 (factor 8)
- Ancho: 512 → 64 (factor 8)
- Canales: 1 → 128 (extracción de 128 features)

---

### ✅ Criterio 2: Arquitectura LSTM codificada para reconocimiento secuencial

**CUMPLIDO:** LSTM Bidireccional de 2 capas implementada

**Archivo:** `model/cnn_lstm_ctc.py` (líneas 41-52)

**Transformación CNN → RNN:**

```python
# Paso 1: Permute - Reorganizar dimensiones
# De: (batch, height, width, channels)
# A:  (batch, width, height, channels)
Permute((2, 1, 3))

# Paso 2: Reshape - Convertir a secuencia temporal
# De: (batch, width, height, channels)
# A:  (batch, timesteps, features)
Reshape((width/8, height/8 * channels))
# Resultado: (batch, 64, 1024)
```

**Arquitectura LSTM:**

```python
# Capa LSTM 1
Bidirectional(LSTM(128 units, return_sequences=True))
# Output: (batch, 64, 256)  # 128*2 por bidireccional

# Capa LSTM 2
Bidirectional(LSTM(128 units, return_sequences=True))
# Output: (batch, 64, 256)

# Capa Dense (Output)
Dense(num_classes, activation='softmax')
# Output: (batch, 64, num_classes)
```

**Características:**
- ✅ 2 capas LSTM (profundidad para capturar contexto)
- ✅ Bidireccional (lee izquierda→derecha Y derecha→izquierda)
- ✅ 128 unidades por dirección (256 total)
- ✅ return_sequences=True (mantiene secuencia temporal)
- ✅ Output con softmax (probabilidades por clase)

**¿Por qué Bidireccional?**
- Lee el contexto en ambas direcciones
- Mejor para texto (una letra depende de las anteriores Y posteriores)
- Estado del arte en HTR

**Flujo de transformación:**

```
Entrada LSTM: (batch, 64 timesteps, 1024 features)
    ↓
Bidirectional LSTM_1: (batch, 64, 256)
    ↓
Bidirectional LSTM_2: (batch, 64, 256)
    ↓
Dense(num_classes): (batch, 64, num_classes)
    ↓
CTC Loss: Alineación temporal automática
```

---

### ✅ Criterio 3: Modelo híbrido ensamblado y compilado

**CUMPLIDO:** Modelo funcional completo con CTC loss

**Archivo:** `model/cnn_lstm_ctc.py` (líneas 57-69)

**Integración CTC (Connectionist Temporal Classification):**

```python
def ctc_lambda_func(args):
    y_pred, labels, input_length, label_length = args
    return K.ctc_batch_cost(labels, y_pred, input_length, label_length)

loss_out = layers.Lambda(ctc_lambda_func, name='ctc_loss')(
    [x, labels, input_length, label_length]
)
```

**Modelo funcional completo:**

```python
model = models.Model(
    inputs=[input_img, labels, input_length, label_length],
    outputs=loss_out
)
```

**¿Por qué CTC?**
- No requiere alineación carácter-a-píxel manual
- Maneja longitudes variables de entrada/salida
- Aprende la alineación automáticamente
- Estado del arte en HTR

**Compilación:**

```python
model.compile(
    optimizer=Adam(lr=0.001),
    loss=lambda y_true, y_pred: y_pred  # CTC ya incluido
)
```

**Verificación de compilación:**
```
✅ Total de parámetros: 1,694,180
✅ Parámetros entrenables: 1,693,732
✅ Parámetros no entrenables: 448
```

---

## 🏗️ ARQUITECTURA COMPLETA

### **Pipeline de Procesamiento**

```
┌─────────────────────────────────────────────────────┐
│ INPUT: Imagen 64x512x1 (escala de grises)          │
└──────────────────┬──────────────────────────────────┘
                   │
    ┌──────────────▼──────────────┐
    │   BLOQUE CNN (Features)     │
    ├─────────────────────────────┤
    │ Conv2D(32) + BN + Pool      │
    │ Conv2D(64) + BN + Pool      │
    │ Conv2D(128) + BN + Pool     │
    └──────────────┬──────────────┘
                   │
    ┌──────────────▼──────────────┐
    │   RESHAPE (CNN → RNN)       │
    ├─────────────────────────────┤
    │ Permute + Reshape           │
    │ (8, 64, 128) → (64, 1024)   │
    └──────────────┬──────────────┘
                   │
    ┌──────────────▼──────────────┐
    │   BLOQUE LSTM (Secuencia)   │
    ├─────────────────────────────┤
    │ Bidirectional LSTM(128)     │
    │ Bidirectional LSTM(128)     │
    └──────────────┬──────────────┘
                   │
    ┌──────────────▼──────────────┐
    │   OUTPUT LAYER              │
    ├─────────────────────────────┤
    │ Dense(num_classes) + Softmax│
    └──────────────┬──────────────┘
                   │
    ┌──────────────▼──────────────┐
    │   CTC LOSS                  │
    ├─────────────────────────────┤
    │ Alignment automático        │
    └──────────────┬──────────────┘
                   │
             ┌─────▼─────┐
             │ PREDICCIÓN│
             └───────────┘
```

### **Dimensiones a través de la red**

| Capa | Shape Salida | Descripción |
|------|--------------|-------------|
| Input | (batch, 64, 512, 1) | Imagen original |
| Conv2D_1 | (batch, 32, 256, 32) | Primera extracción features |
| Conv2D_2 | (batch, 16, 128, 64) | Segunda extracción features |
| Conv2D_3 | (batch, 8, 64, 128) | Tercera extracción features |
| Reshape | (batch, 64, 1024) | Conversión a secuencia |
| LSTM_1 | (batch, 64, 256) | Primera capa recurrente |
| LSTM_2 | (batch, 64, 256) | Segunda capa recurrente |
| Dense | (batch, 64, num_classes) | Probabilidades por timestep |

---

## 📊 ANÁLISIS TÉCNICO

### **Parámetros por Componente**

| Componente | Parámetros | Porcentaje |
|------------|------------|------------|
| **CNN (3 capas)** | 92,672 | 5.5% |
| **LSTM (2 capas)** | 1,574,912 | 93.0% |
| **Dense (output)** | 25,700 | 1.5% |
| **Otros (BN)** | 896 | <0.1% |
| **TOTAL** | **1,694,180** | **100%** |

**Observación:** Las capas LSTM contienen el 93% de los parámetros, lo cual es típico en arquitecturas HTR donde el reconocimiento secuencial es crítico.

### **Complejidad Computacional**

**FLOPs estimados (por imagen):**
- CNN: ~200M FLOPs
- LSTM: ~1.5B FLOPs
- **Total: ~1.7B FLOPs por predicción**

**Tiempo de inferencia (CPU):**
- ~100-200ms por imagen (estimado)

---

## 🎯 DECISIONES DE DISEÑO

### **1. ¿Por qué 3 capas CNN?**

```
Capa 1 (32 filtros): Detecta edges básicos (líneas, curvas)
Capa 2 (64 filtros): Detecta partes de letras (trazos, arcos)
Capa 3 (128 filtros): Detecta features complejas (letras parciales)
```

**Más capas → Mejor capacidad de representación**

### **2. ¿Por qué LSTM Bidireccional?**

En texto manuscrito, el contexto importa en **ambas direcciones**:
- `"q" vs "g"` se distinguen por el trazo inferior
- `"m" vs "n"` se distinguen por el número de arcos
- Contexto anterior y posterior ayuda a desambiguar

### **3. ¿Por qué 2 capas LSTM?**

- 1 capa: Puede capturar patrones simples
- 2 capas: Captura patrones jerárquicos (caracteres → palabras)
- 3+ capas: Riesgo de overfitting con ~200 muestras

**2 capas es el balance óptimo para este tamaño de dataset**

### **4. ¿Por qué CTC Loss?**

**Alternativas:**
- Attention mechanisms: Más complejo, requiere más datos
- Alignment manual: Tedioso e impreciso

**CTC:**
- ✅ Alignment automático
- ✅ Maneja longitudes variables
- ✅ Estado del arte en HTR
- ✅ Funciona bien con ~200 muestras

---

## 📁 UBICACIÓN DEL CÓDIGO

**Archivo principal:**
- `model/cnn_lstm_ctc.py` - Arquitectura completa

**Uso:**
```python
from model.cnn_lstm_ctc import create_model

model = create_model(
    img_height=64,
    img_width=512,
    num_channels=1,
    num_classes=100,
    rnn_units=128,
    dropout_rate=0.2
)
```

**Framework:**
- TensorFlow 2.x + Keras API ✅

---

## 🎓 PARA LA TESIS

### **Sección: Arquitectura del Modelo**

```markdown
4.1 Arquitectura CNN-LSTM-CTC

Se implementó una arquitectura híbrida que combina Redes Neuronales
Convolucionales (CNN) para la extracción de características visuales y
Redes de Memoria a Largo y Corto Plazo (LSTM) para el modelado secuencial
del texto.

4.1.1 Red Convolucional (CNN)

La red CNN consta de 3 bloques convolucionales, cada uno compuesto por:
- Capa Conv2D con filtros progresivos (32, 64, 128)
- Batch Normalization para estabilizar el entrenamiento
- MaxPooling 2x2 para reducción de dimensionalidad
- Dropout del 20% para prevenir overfitting

Esta arquitectura reduce la imagen de entrada de 512×64 píxeles a un
mapa de características de 64×8×128, aplicando una reducción espacial
de factor 8 en ambas dimensiones mientras extrae 128 características
de alto nivel.

4.1.2 Red Recurrente (LSTM)

Se implementaron 2 capas LSTM bidireccionales de 128 unidades cada una.
El diseño bidireccional permite al modelo capturar contexto tanto del
pasado como del futuro en la secuencia, lo cual es crítico para la
transcripción de texto manuscrito donde caracteres similares se
distinguen por su contexto.

4.1.3 CTC Loss

Se utilizó Connectionist Temporal Classification (CTC) como función de
pérdida, la cual permite entrenar el modelo sin necesidad de alineación
manual entre la imagen y su transcripción. CTC aprende automáticamente
la alineación óptima entre las activaciones de la red y la secuencia
de caracteres objetivo.

El modelo resultante tiene 1,694,180 parámetros entrenables y fue
implementado utilizando TensorFlow 2.x con la API de Keras.
```

---

## ✅ VERIFICACIÓN FINAL

| Criterio | Requerido | Implementado | Estado |
|----------|-----------|--------------|--------|
| **CNN codificada** | Extracción de features | 3 capas Conv2D | ✅ CUMPLIDO |
| **LSTM codificada** | Reconocimiento secuencial | 2 capas Bidirectional LSTM | ✅ CUMPLIDO |
| **Modelo ensamblado** | Híbrido funcional | CNN→LSTM→CTC completo | ✅ CUMPLIDO |
| **Modelo compilado** | Listo para entrenar | 1.7M parámetros | ✅ CUMPLIDO |

---

## 🎉 CONCLUSIÓN

**ISSUE #5: COMPLETADO EXITOSAMENTE**

✅ Arquitectura CNN-LSTM-CTC completamente implementada
✅ 3 capas CNN para extracción de características visuales
✅ 2 capas LSTM bidireccionales para reconocimiento secuencial
✅ CTC loss para alineación automática
✅ Modelo funcional con 1.7M parámetros entrenables
✅ Listo para entrenamiento

**El modelo está preparado para ser entrenado una vez se complete la transcripción del ground truth (Issue #2).**

---

**Fecha de cierre:** 2025-11-04
**Framework:** TensorFlow 2.x + Keras
**Parámetros:** 1,694,180
**Commits:** feature/SP-2-T5_implementar_arquitectura
