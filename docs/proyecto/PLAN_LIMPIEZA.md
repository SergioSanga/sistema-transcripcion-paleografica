# 🧹 PLAN DE LIMPIEZA Y ORGANIZACIÓN DEL PROYECTO

## 📋 ARCHIVOS A ELIMINAR/MOVER

### ❌ Scripts de entrenamiento obsoletos (con OHG)
Estos scripts entrenaban con el dataset OHG que ya no usamos:

- `train_12k_local.py` ← Entrenaba con 12k líneas OHG
- `train_exp2_3k.py` ← Experimento 2 con OHG
- `train_exp3_5k.py` ← Experimento 3 con OHG
- `train_final_local.py` ← Entrenamiento final con OHG
- `train_full_15k.py` ← Entrenamiento completo 15k OHG
- `train_isolated_15k.py` ← Experimento 1 con OHG
- `train_local_optimized.py` ← Optimizado para OHG
- `train_synthetic_experiments.py` ← Datos sintéticos (ya no usamos)

### ❌ Scripts de evaluación obsoletos
- `evaluate_5k_model.py` ← Evalúa modelo OHG
- `evaluate_colab_model.py` ← Evalúa experimentos Colab
- `evaluate_synthetic_experiments.py` ← Evalúa datos sintéticos

### ❌ Scripts de preprocesamiento obsoletos
- `preprocessing/clean_ohg_transcriptions.py` ← Limpiaba transcripciones OHG
- `preprocessing/synthetic_dataset.py` ← Generaba datos sintéticos
- `generate_paleographic_synthetic.py` ← Generaba datos sintéticos

### ❌ Scripts de segmentación duplicados/obsoletos
- `segmentar_prueba.py` ← Versión de prueba
- `segmentar_prueba_simple.py` ← Versión de prueba simplificada
- `preprocessing/segmenter_baseline.py` ← Versión baseline antigua

### ❌ Pipelines antiguos
- `pipeline_completo_paleografico.py` ← Pipeline viejo para OHG
- `core/run_pipeline.py` ← Pipeline genérico viejo

### ❌ Scripts de transcripción duplicados
- `transcribe_with_ocr.py` ← Versión vieja (Linux)
- `scripts/transcribir.py` ← Versión duplicada

---

## ✅ ARCHIVOS QUE SE QUEDAN

### ✅ Scripts principales (USAR ESTOS)
- `transcribir_rapido.py` ← **NUEVO** - Transcripción asistida (Windows)
- `train_custom_document.py` ← **USAR** - Entrenamiento con data/raw

### ✅ Módulos del modelo
- `model/cnn_lstm_ctc.py` ← Arquitectura del modelo
- `model/train_model.py` ← Funciones de entrenamiento
- `model/evaluate_model.py` ← Funciones de evaluación
- `model/save_load.py` ← Guardar/cargar modelos

### ✅ Utilidades
- `utils/text_utils.py` ← Funciones de texto y codificación

### ✅ Preprocesamiento activo
- `preprocessing/line_segmenter.py` ← Segmentación de líneas
- `preprocessing/manual_segmenter.py` ← Segmentador manual
- `preprocessing/manual_segmenter_mejorado.py` ← Versión mejorada
- `preprocessing/segment_custom_docs.py` ← Segmentar documentos propios
- `preprocessing/data_loader.py` ← Carga de datos
- `preprocessing/data_augmentation.py` ← Aumento de datos

### ✅ Configuración
- `config/training_config.py` ← Configuración de entrenamiento
- `config/experiment_config.py` ← Configuración de experimentos

### ✅ Verificación
- `verificar_segmentacion.py` ← Verificar calidad de segmentación

### ✅ Documentación
- `INICIO_AQUI.md` ← Punto de entrada principal
- `README.md` ← Documentación general
- `INSTRUCCIONES_TRANSCRIPCION.md` ← **NUEVO** - Guía de transcripción
- `RESUMEN_PROYECTO_ACTUALIZADO.md` ← **NUEVO** - Estado actual
- `docs/` ← Toda la documentación

---

## 📁 NUEVA ESTRUCTURA PROPUESTA

```
sistema-transcripcion-paleografica-1/
│
├── 📝 ARCHIVOS PRINCIPALES (ROOT)
│   ├── transcribir_rapido.py          ← [NUEVO] Transcripción con IA
│   ├── train_custom_document.py       ← [USAR] Entrenar con data/raw
│   ├── verificar_segmentacion.py      ← Verificar segmentación
│   │
│   ├── INICIO_AQUI.md                 ← [LEER PRIMERO]
│   ├── README.md                      ← Documentación
│   ├── INSTRUCCIONES_TRANSCRIPCION.md ← [NUEVO] Guía transcripción
│   └── RESUMEN_PROYECTO_ACTUALIZADO.md ← [NUEVO] Estado actual
│
├── 📂 data/                           ← DATOS
│   ├── raw/                           ← Imágenes originales (6 JPG/PNG)
│   │   ├── IMG_0302.jpg
│   │   ├── IMG_0303.jpg
│   │   └── ...
│   │
│   └── custom_dataset/                ← Dataset procesado
│       ├── images/                    ← 25 líneas segmentadas
│       └── transcriptions/            ← 25 transcripciones
│
├── 📂 model/                          ← MODELO
│   ├── cnn_lstm_ctc.py               ← Arquitectura
│   ├── train_model.py                ← Entrenamiento
│   ├── evaluate_model.py             ← Evaluación
│   ├── save_load.py                  ← Guardar/cargar
│   │
│   ├── checkpoints/                  ← Checkpoints durante entrenamiento
│   └── saved_models/                 ← Modelos finales guardados
│
├── 📂 preprocessing/                  ← PREPROCESAMIENTO
│   ├── line_segmenter.py             ← Segmentación automática
│   ├── manual_segmenter_mejorado.py  ← Segmentación manual
│   ├── segment_custom_docs.py        ← Segmentar documentos
│   ├── data_loader.py                ← Cargar datos
│   └── data_augmentation.py          ← Aumento de datos
│
├── 📂 utils/                          ← UTILIDADES
│   └── text_utils.py                 ← Funciones de texto
│
├── 📂 config/                         ← CONFIGURACIÓN
│   ├── training_config.py            ← Config entrenamiento
│   └── experiment_config.py          ← Config experimentos
│
├── 📂 docs/                           ← DOCUMENTACIÓN
│   ├── issues/                       ← Seguimiento de issues
│   ├── sprints/                      ← Documentos de sprints
│   ├── guias/                        ← Guías de uso
│   └── crisp-dm/                     ← Metodología CRISP-DM
│
├── 📂 logs/                           ← LOGS
│   └── training/                     ← Logs de entrenamiento
│
├── 📂 scripts/                        ← SCRIPTS AUXILIARES
│   └── evaluation/                   ← Scripts de evaluación
│
└── 📂 _obsoletos/                     ← [NUEVO] ARCHIVOS VIEJOS
    ├── train_*_ohg.py                ← Scripts de entrenamiento OHG
    ├── evaluate_*_ohg.py             ← Scripts de evaluación OHG
    └── ...                           ← Otros obsoletos
```

---

## 🎯 ACCIÓN: MOVER A `_obsoletos/`

Voy a crear la carpeta `_obsoletos/` y mover todos los archivos obsoletos ahí.

**Total a mover:** ~20 archivos

**Espacio liberado visualmente:** Proyecto mucho más limpio

**Ventaja:** Si necesitas algo, está en `_obsoletos/`, no se pierde
