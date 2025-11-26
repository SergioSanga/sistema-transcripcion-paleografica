# 📁 ESTRUCTURA DEL PROYECTO

**Organización completa y actualizada - Noviembre 10, 2025**

---

## 📂 Vista General

```
sistema-transcripcion-paleografica-1/
│
├── 📝 SCRIPTS PRINCIPALES (ROOT)
│   ├── transcribir_rapido.py          ← [1] TRANSCRIBIR con IA
│   ├── train_custom_document.py       ← [2] ENTRENAR modelo
│   └── verificar_segmentacion.py      ← Verificar calidad
│
├── 📚 DOCUMENTACIÓN (ROOT)
│   ├── INICIO_AQUI.md                      ← [LEER PRIMERO]
│   ├── README.md                           ← Documentación técnica
│   ├── INSTRUCCIONES_TRANSCRIPCION.md      ← Guía transcripción con IA
│   ├── RESUMEN_PROYECTO_ACTUALIZADO.md     ← Estado completo
│   ├── ESTRUCTURA_PROYECTO.md              ← Este archivo
│   ├── PLAN_LIMPIEZA.md                    ← Archivos movidos/eliminados
│   └── requirements.txt                    ← Dependencias Python
│
├── 📂 data/                           ← DATOS
│   ├── raw/                           ← 6 imágenes originales
│   │   ├── IMG_0302.jpg
│   │   ├── IMG_0303.jpg
│   │   ├── IMG_0304.jpg
│   │   ├── IMG_0307.jpg
│   │   ├── IMG_0308.jpg
│   │   ├── IMG_0309.png
│   │   └── temp_lines/                ← Temporal
│   │
│   └── custom_dataset/                ← Dataset procesado
│       ├── images/                    ← 25 líneas segmentadas (512x64px)
│       └── transcriptions/            ← 25 transcripciones manuales
│
├── 📂 model/                          ← MODELO CNN-LSTM-CTC
│   ├── cnn_lstm_ctc.py               ← Arquitectura del modelo
│   ├── train_model.py                ← Funciones de entrenamiento
│   ├── evaluate_model.py             ← Funciones de evaluación
│   ├── save_load.py                  ← Guardar/cargar modelos
│   │
│   ├── checkpoints/                  ← Checkpoints durante entrenamiento
│   └── saved_models/                 ← Modelos finales (.keras)
│
├── 📂 preprocessing/                  ← PREPROCESAMIENTO
│   ├── line_segmenter.py             ← Segmentación automática de líneas
│   ├── manual_segmenter.py           ← Segmentador manual básico
│   ├── manual_segmenter_mejorado.py  ← Segmentador manual mejorado
│   ├── segment_custom_docs.py        ← Segmentar documentos propios
│   ├── data_loader.py                ← Carga de datos
│   └── data_augmentation.py          ← Aumento de datos (rotación, ruido)
│
├── 📂 utils/                          ← UTILIDADES
│   └── text_utils.py                 ← Codificación de texto, alfabeto
│
├── 📂 config/                         ← CONFIGURACIÓN
│   ├── training_config.py            ← Hiperparámetros de entrenamiento
│   └── experiment_config.py          ← Configuración de experimentos
│
├── 📂 core/                           ← NÚCLEO DEL SISTEMA
│   └── experiment_tracker.py         ← Seguimiento de experimentos
│
├── 📂 docs/                           ← DOCUMENTACIÓN COMPLETA
│   ├── issues/                       ← Seguimiento de issues
│   │   ├── RESUMEN_ISSUES.md         ← Resumen de todos los issues
│   │   ├── CUMPLIMIENTO_ISSUE_*.md   ← Evidencia de cumplimiento
│   │   └── SP-2-T8_PROGRESO.md       ← Progreso del sprint actual
│   │
│   ├── sprints/                      ← Documentos de sprints
│   │   ├── PLAN_TESIS_REALISTA.md    ← Planificación completa
│   │   ├── ESTADO_ACTUAL_PROYECTO.md ← Estado del proyecto
│   │   └── DATASET_VERIFICADO.md     ← Verificación de datos
│   │
│   ├── guias/                        ← Guías de uso
│   │   ├── COMO_TRANSCRIBIR.md       ← Guía de transcripción
│   │   └── GUIA_SEGMENTACION_MANUAL.md ← Guía de segmentación
│   │
│   └── crisp-dm/                     ← Metodología CRISP-DM
│       └── [documentos de fases]
│
├── 📂 logs/                           ← LOGS DEL SISTEMA
│   ├── training/                     ← Logs de entrenamiento
│   │   └── train_*.log              ← Logs de cada entrenamiento
│   │
│   └── evaluation/                   ← Logs de evaluación
│
├── 📂 scripts/                        ← SCRIPTS AUXILIARES
│   └── evaluation/                   ← Scripts de evaluación
│       └── evaluate_experiments.py   ← Comparar experimentos
│
└── 📂 _obsoletos/                     ← ARCHIVOS OBSOLETOS
    ├── README_OBSOLETOS.md           ← Info sobre archivos obsoletos
    ├── train_*_ohg.py                ← Scripts de entrenamiento OHG
    ├── evaluate_*_ohg.py             ← Scripts de evaluación OHG
    ├── clean_ohg_transcriptions.py   ← Limpieza de OHG
    ├── synthetic_dataset.py          ← Datos sintéticos
    └── [20+ archivos más]            ← Scripts antiguos/duplicados
```

---

## 🎯 ARCHIVOS CLAVE POR TAREA

### 🔥 **PARA TRANSCRIBIR (AHORA)**
```
transcribir_rapido.py              ← Script principal con IA
INSTRUCCIONES_TRANSCRIPCION.md     ← Guía completa
data/custom_dataset/images/        ← Imágenes a transcribir
data/custom_dataset/transcriptions/ ← Guardar transcripciones aquí
```

### 🔥 **PARA ENTRENAR (DESPUÉS)**
```
train_custom_document.py           ← Script principal
config/training_config.py          ← Hiperparámetros
model/cnn_lstm_ctc.py             ← Arquitectura
logs/training/                    ← Ver progreso aquí
```

### 🔥 **PARA EVALUAR (AL FINAL)**
```
model/evaluate_model.py           ← Evaluación
scripts/evaluation/               ← Scripts de análisis
```

---

## 📊 TAMAÑOS Y ESTADÍSTICAS

### Datos
- **Imágenes originales:** 6 archivos (≈70 MB total)
- **Líneas segmentadas:** 269 archivos PNG (≈15 MB)
- **Transcripciones:** 25 archivos TXT (≈2 KB)

### Código
- **Scripts Python:** 22 archivos activos + 20 obsoletos
- **Documentación:** 20+ archivos Markdown
- **Total proyecto:** ≈100 MB

### Archivos movidos a `_obsoletos/`
- **22 archivos Python** relacionados con OHG
- **Liberado:** Raíz del proyecto mucho más limpia

---

## 🗂️ CARPETAS POR PROPÓSITO

### 📝 **Desarrollo Activo**
- `model/` - Código del modelo
- `preprocessing/` - Preprocesamiento
- `utils/` - Utilidades
- `config/` - Configuración

### 💾 **Datos**
- `data/raw/` - Imágenes originales
- `data/custom_dataset/` - Datos procesados

### 📊 **Resultados**
- `logs/` - Logs de ejecución
- `model/checkpoints/` - Checkpoints
- `model/saved_models/` - Modelos finales

### 📚 **Documentación**
- `docs/` - Toda la documentación del proyecto
- Root/*.md - Guías rápidas

### 🗑️ **Archivados**
- `_obsoletos/` - Scripts viejos (no usar)

---

## 🔍 BÚSQUEDA RÁPIDA

### "¿Dónde está...?"

| Busco | Está en |
|-------|---------|
| **Script para transcribir** | `transcribir_rapido.py` |
| **Script para entrenar** | `train_custom_document.py` |
| **Arquitectura del modelo** | `model/cnn_lstm_ctc.py` |
| **Mis transcripciones** | `data/custom_dataset/transcriptions/` |
| **Líneas segmentadas** | `data/custom_dataset/images/` |
| **Imágenes originales** | `data/raw/` |
| **Configuración** | `config/training_config.py` |
| **Logs de entrenamiento** | `logs/training/` |
| **Documentación issues** | `docs/issues/` |
| **Guías de uso** | `docs/guias/` |
| **Estado del proyecto** | `RESUMEN_PROYECTO_ACTUALIZADO.md` |
| **Scripts viejos** | `_obsoletos/` (no usar) |

---

## ⚠️ IMPORTANTE: NO USAR

### ❌ Carpetas/archivos obsoletos:
- `_obsoletos/` - Todo el contenido (scripts con OHG)
- `data/ohg_dataset/` - Ya no existe (fue eliminado)

### ❌ Scripts movidos a obsoletos:
- `train_12k_local.py` → Ahora en `_obsoletos/`
- `train_exp*.py` → Ahora en `_obsoletos/`
- `evaluate_*_ohg.py` → Ahora en `_obsoletos/`
- Y 17 más...

---

## ✅ ARCHIVOS QUE SÍ DEBES USAR

### Scripts principales:
1. ✅ `transcribir_rapido.py` - Transcripción con IA
2. ✅ `train_custom_document.py` - Entrenamiento

### Documentación:
1. ✅ `INICIO_AQUI.md` - Leer primero
2. ✅ `INSTRUCCIONES_TRANSCRIPCION.md` - Guía transcripción
3. ✅ `RESUMEN_PROYECTO_ACTUALIZADO.md` - Estado completo
4. ✅ `README.md` - Documentación técnica

---

## 📝 CONVENCIONES

### Nombres de archivos
- **Scripts principales:** `verbo_sustantivo.py` (ej: `transcribir_rapido.py`)
- **Módulos:** `sustantivo.py` (ej: `text_utils.py`)
- **Documentación:** `MAYUSCULAS.md` (ej: `README.md`)
- **Obsoletos:** En carpeta `_obsoletos/`

### Estructura de directorios
- **Código:** Carpetas sin guión bajo (ej: `model/`, `preprocessing/`)
- **Archivado:** Carpetas con guión bajo (ej: `_obsoletos/`)
- **Temporal:** Carpetas con `temp_` (ej: `data/raw/temp_lines/`)

---

## 🔄 FLUJO DE TRABAJO TÍPICO

```
1. Transcripción
   └─ transcribir_rapido.py
      └─ data/custom_dataset/transcriptions/*.txt

2. Entrenamiento
   └─ train_custom_document.py
      └─ model/checkpoints/best_model.keras
         └─ logs/training/train_*.log

3. Evaluación
   └─ model/evaluate_model.py
      └─ Métricas CER/WER
         └─ Documentar en docs/

4. Tesis
   └─ Capítulos 3, 4, 5
      └─ Usar documentación de docs/
```

---

**Última actualización:** Noviembre 10, 2025
**Archivos activos:** 3 scripts principales + 22 módulos + 20+ docs
**Archivos obsoletos:** 22 scripts movidos a `_obsoletos/`
