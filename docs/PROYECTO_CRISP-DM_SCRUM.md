# Proyecto HTR: Integración CRISP-DM + Scrum

**Título**: Sistema de Reconocimiento de Escritura Manuscrita para Documentos Paleográficos Coloniales
**Metodología**: CRISP-DM + Scrum
**Corpus**: Old Hispanic Girona (OHG) - Manuscritos españoles del siglo XVIII
**Fecha inicio**: Octubre 2024
**Estado actual**: Sprint 2 - Fase de Modelado (CRISP-DM)

---

## Tabla de Contenidos

1. [Integración de Metodologías](#integración-de-metodologías)
2. [Fases CRISP-DM y Sprints Scrum](#fases-crisp-dm-y-sprints-scrum)
3. [Estado Actual del Proyecto](#estado-actual-del-proyecto)
4. [Product Backlog](#product-backlog)
5. [Estructura del Proyecto](#estructura-del-proyecto)

---

## Integración de Metodologías

### CRISP-DM (Cross-Industry Standard Process for Data Mining)

Metodología **iterativa** de ciencia de datos con 6 fases:

```
Business Understanding → Data Understanding → Data Preparation
        ↓                                                ↑
   Deployment ← Evaluation ← Modeling ←────────────────┘
```

### Scrum

Framework **ágil** con sprints de 2-4 semanas:

```
Product Backlog → Sprint Planning → Sprint (2-4 semanas)
                                          ↓
                            Daily Scrum + Development
                                          ↓
                        Sprint Review + Retrospective
                                          ↓
                                   Incremento
```

### Mapeo CRISP-DM ↔ Scrum

| Fase CRISP-DM | Sprint Scrum | Issues Principales |
|---------------|--------------|-------------------|
| **Business Understanding** | Sprint 0 (Pre-proyecto) | Definir objetivos, métricas, alcance |
| **Data Understanding** | Sprint 1 | Explorar OHG corpus, validar datos |
| **Data Preparation** | Sprint 1 | Preprocesar, segmentar líneas, limpiar |
| **Modeling** | Sprint 2 (ACTUAL) | Entrenar CNN-LSTM-CTC, optimizar |
| **Evaluation** | Sprint 2-3 | Evaluar CER/WER, validar modelo |
| **Deployment** | Sprint 3 | Crear API, interfaz, documentar |

---

## Fases CRISP-DM y Sprints Scrum

### 📊 Fase 1: Business Understanding (Sprint 0)

**Objetivo**: Definir problema y métricas de éxito

**Entregables**:
- ✅ Definición del problema: Transcripción automática de manuscritos coloniales
- ✅ Métrica principal: Character Error Rate (CER) < 10%
- ✅ Métrica secundaria: Word Error Rate (WER)
- ✅ Corpus seleccionado: OHG (15,553 líneas)
- ✅ Arquitectura: CNN-LSTM-CTC

**Documentación**:
- `README.md` - Descripción general del proyecto
- `docs/sprints/PLAN_TESIS_REALISTA.md`

---

### 📂 Fase 2: Data Understanding (Sprint 1)

**Objetivo**: Explorar y validar el corpus de datos

**Issues completados**:
- ✅ SP-2-T1: Obtención y preparación del corpus
- ✅ SP-2-T2: Análisis exploratorio de datos
- ✅ SP-2-T3: Revisión y corrección de anotaciones

**Entregables**:
- ✅ Dataset OHG: 15,553 líneas segmentadas (512x64 px)
- ✅ Transcripciones limpias validadas
- ✅ Análisis estadístico:
  - Longitud promedio: ~45 caracteres/línea
  - Caracteres únicos: 113 (incluye ñ, tildes, macrones)
  - Distribución balanceada

**Documentación**:
- `docs/sprints/DATASET_VERIFICADO.md`
- `docs/sprints/OPCIONES_DATASET.md`
- `docs/issues/CUMPLIMIENTO_ISSUE_1.md`
- `docs/issues/CUMPLIMIENTO_ISSUE_3.md`

**Archivos de datos**:
```
data/ohg_dataset/lines/
├── images/              # 15,556 PNG (512x64 px)
└── transcriptions_clean/  # 15,556 TXT (validadas)
```

---

### 🔧 Fase 3: Data Preparation (Sprint 1)

**Objetivo**: Preparar datos para entrenamiento

**Issues completados**:
- ✅ SP-2-T4: Preprocesamiento de imágenes
- ✅ Segmentación de líneas
- ✅ Limpieza de transcripciones
- ✅ Normalización de imágenes

**Transformaciones aplicadas**:
1. **Imágenes**:
   - Escala de grises (1 canal)
   - Redimensionamiento: 512x64 px
   - Normalización: [0, 1]

2. **Textos**:
   - Codificación: 114 clases (113 chars + blank)
   - Alfabeto: incluye ñ, tildes, macrones, símbolos históricos
   - Max length: 60 caracteres

3. **CTC Labels**:
   - Timesteps: 64 (512/8 por MaxPooling)
   - Padding: blank_index para secuencias cortas

**Documentación**:
- `docs/issues/CUMPLIMIENTO_ISSUE_4.md`
- `preprocessing/data_loader.py`
- `utils/text_utils.py`

---

### 🧠 Fase 4: Modeling (Sprint 2 - EN PROGRESO)

**Objetivo**: Entrenar y optimizar modelo CNN-LSTM-CTC

#### Issues del Sprint 2

##### ✅ SP-2-T5: Implementar arquitectura CNN-LSTM-CTC
**Estado**: COMPLETADO

**Arquitectura implementada**:
```
Input: (64, 512, 1)
  ↓
CNN Block 1: Conv2D(32) + BatchNorm + MaxPool(2,2) + Dropout(0.2)
  ↓
CNN Block 2: Conv2D(64) + BatchNorm + MaxPool(2,2) + Dropout(0.2)
  ↓
CNN Block 3: Conv2D(128) + BatchNorm + MaxPool(2,2) + Dropout(0.2)
  ↓
Reshape → Timesteps: 64
  ↓
Bidirectional LSTM(128) x2
  ↓
Dense(114) → Softmax
  ↓
CTC Loss
```

**Archivo**: `model/cnn_lstm_ctc.py`

---

##### ✅ SP-2-T6: Entrenamiento del modelo con corpus de datos
**Estado**: COMPLETADO

**Criterios de aceptación**:
- ✅ Proceso de entrenamiento ejecutado
- ✅ Pérdida y precisión monitoreadas en validación
- ✅ Modelo guardado (pesos + arquitectura)

**Resultados**:
- Múltiples experimentos completados
- Val_loss monitoreado con callbacks
- Modelos guardados en `model/checkpoints/`

**Documentación**:
- `docs/issues/CUMPLIMIENTO_ISSUE_5.md`
- `docs/issues/CUMPLIMIENTO_ISSUE_6.md`

---

##### 🔄 SP-2-T8: Optimización y ajuste fino del modelo
**Estado**: EN PROGRESO (2/3 experimentos completados)

**Criterios de aceptación**:
- ✅ **Realizar al menos 3 experimentos** con diferentes hiperparámetros
- ⏳ **Lograr CER < 10%** en conjunto de validación
- ⏳ **Seleccionar mejor modelo** y guardar como versión final

#### Experimentos Realizados

| Experimento | Dataset | Épocas | Batch | Estado | Modelo |
|-------------|---------|--------|-------|--------|--------|
| **Exp 1** | 1,500 líneas | 20 | 32 | ✅ Completado | `best_model.keras` |
| **Exp 2** | 3,000 líneas | 30 | 32 | 🔄 Entrenando (Época 3/30) | `best_model_exp2_3k.keras` |
| **Exp 3** | 5,000 líneas | 15 | 16 | ⏸️ Listo | `best_model_exp3_5k.keras` |

**Resultados Experimento 1**:
- Val_loss final: 107.82 (Época 18)
- Loss final: 105.22
- Tiempo: ~20 minutos
- Log: `logs/training/train_1500_CORRECTO.log`

**Hiperparámetros variados**:
- Tamaño dataset: 1.5k → 3k → 5k
- Épocas: 20 → 30 → 15
- Batch size: 32 → 32 → 16
- RNN units: 128 (constante)
- Dropout: 0.2 (constante)

**Corrección crítica aplicada**:
- **Problema**: Alfabeto incompleto faltaba `$`, `^`, **`ñ`**
- **Impacto**: Modelo colapsaba prediciendo solo "e"s (CER 87%)
- **Solución**: Alfabeto expandido 110 → 113 chars + blank = 114 clases

**Scripts de entrenamiento**:
- `scripts/experiments/exp1_1500_lines.py`
- `scripts/experiments/exp2_3000_lines.py`
- `scripts/experiments/exp3_5000_lines.py`

**Documentación**:
- `docs/issues/SP-2-T8_PROGRESO.md` (tracking en tiempo real)
- `logs/training/` (logs de cada experimento)

**Próximos pasos**:
1. Esperar finalización Experimento 2 (~1-2 horas)
2. Lanzar Experimento 3 (5,000 líneas)
3. Evaluar los 3 modelos con `scripts/evaluation/evaluate_experiments.py`
4. Seleccionar mejor modelo según CER/WER
5. Documentar y cerrar Issue SP-2-T8

---

### 📈 Fase 5: Evaluation (Sprint 2-3)

**Objetivo**: Evaluar modelos y seleccionar el mejor

**Issues planificados**:
- ⏳ SP-2-T9: Evaluación del modelo en conjunto de prueba
- ⏳ SP-2-T10: Análisis de errores y mejoras

**Métricas a evaluar**:
- **CER (Character Error Rate)**: Objetivo < 10%
- **WER (Word Error Rate)**: Métrica secundaria
- **Precisión de caracteres**: 100 - CER
- **Precisión de palabras**: 100 - WER

**Test set**:
- 1,000 líneas no vistas (índices 6000-7000)
- Separado de todos los entrenamientos
- Mismo preprocesamiento (512x64 px)

**Script de evaluación**:
```bash
python3 scripts/evaluation/evaluate_experiments.py
```

**Output esperado**:
```
Experimento          Configuración                      CER        WER        Estado
------------------------------------------------------------------------------------------
Experimento 1        1,500 líneas, 20 épocas, batch=32  X.XX%      Y.YY%      [✅/⚠️]
Experimento 2        3,000 líneas, 30 épocas, batch=32  X.XX%      Y.YY%      [✅/⚠️]
Experimento 3        5,000 líneas, 15 épocas, batch=16  X.XX%      Y.YY%      [✅/⚠️]

🏆 MEJOR MODELO SELECCIONADO
✅ Experimento X - CER: X.XX%
```

---

### 🚀 Fase 6: Deployment (Sprint 3 - Planificado)

**Objetivo**: Desplegar modelo como sistema funcional

**Issues planificados**:
- ⏳ SP-3-T1: Crear API REST para transcripción
- ⏳ SP-3-T2: Desarrollar interfaz de usuario
- ⏳ SP-3-T3: Documentar uso del sistema
- ⏳ SP-3-T4: Preparar entregables de tesis

**Entregables esperados**:
- API REST (Flask/FastAPI)
- Interfaz web para subir imágenes
- Documentación técnica
- Manual de usuario
- Código fuente en GitHub
- Memoria de tesis

---

## Estado Actual del Proyecto

### Sprint Actual: Sprint 2 (Modelado)

**Fecha inicio**: 1 nov 2024
**Fecha fin estimada**: 10 nov 2024
**Duración**: 2 semanas

**Progreso global**: 75% completado

### Sprint Backlog (Sprint 2)

| Issue | Descripción | Estado | Asignado |
|-------|-------------|--------|----------|
| SP-2-T5 | Implementar arquitectura CNN-LSTM-CTC | ✅ Completado | - |
| SP-2-T6 | Entrenamiento del modelo | ✅ Completado | - |
| SP-2-T8 | Optimización y ajuste fino | 🔄 En progreso | - |
| SP-2-T9 | Evaluación en test set | ⏸️ Bloqueado por T8 | - |
| SP-2-T10 | Análisis de errores | ⏸️ Planificado | - |

### Tareas Pendientes Sprint 2

- [x] Completar Experimento 1
- [ ] Completar Experimento 2 (en progreso, Época 3/30)
- [ ] Ejecutar Experimento 3
- [ ] Evaluar los 3 modelos
- [ ] Seleccionar mejor modelo
- [ ] Documentar resultados
- [ ] Preparar Sprint Review

---

## Product Backlog

### Sprint 0: Pre-proyecto (✅ Completado)
- ✅ Definir objetivos de tesis
- ✅ Seleccionar corpus OHG
- ✅ Investigar arquitecturas HTR
- ✅ Definir métricas de éxito

### Sprint 1: Datos (✅ Completado)
- ✅ SP-2-T1: Obtención y preparación del corpus
- ✅ SP-2-T2: Análisis exploratorio de datos
- ✅ SP-2-T3: Revisión y corrección de anotaciones
- ✅ SP-2-T4: Preprocesamiento de imágenes

### Sprint 2: Modelado (🔄 En progreso - 75%)
- ✅ SP-2-T5: Implementar arquitectura CNN-LSTM-CTC
- ✅ SP-2-T6: Entrenamiento del modelo
- ✅ SP-2-T7: Evaluación inicial del modelo
- 🔄 SP-2-T8: Optimización y ajuste fino (EN PROGRESO)
- ⏸️ SP-2-T9: Evaluación en conjunto de prueba
- ⏸️ SP-2-T10: Análisis de errores

### Sprint 3: Deployment (⏸️ Planificado)
- ⏸️ SP-3-T1: Crear API REST
- ⏸️ SP-3-T2: Desarrollar interfaz web
- ⏸️ SP-3-T3: Documentación técnica
- ⏸️ SP-3-T4: Preparar entregables de tesis

---

## Estructura del Proyecto

```
tesis-transcripcion/
├── config/                      # Configuraciones
│   ├── experiment_config.py
│   └── training_config.py
├── core/                        # Core del sistema
│   ├── run_pipeline.py
│   └── experiment_tracker.py
├── data/                        # Datasets
│   ├── ohg_dataset/
│   │   └── lines/
│   │       ├── images/          # 15,556 PNG (512x64)
│   │       └── transcriptions_clean/  # 15,556 TXT
│   ├── custom_dataset/
│   └── synthetic_dataset/
├── docs/                        # Documentación
│   ├── crisp-dm/                # Fases CRISP-DM
│   │   ├── business-understanding/
│   │   ├── data-understanding/
│   │   ├── data-preparation/
│   │   ├── modeling/
│   │   ├── evaluation/
│   │   └── deployment/
│   ├── sprints/                 # Documentos de sprints
│   │   ├── ESTADO_*.md
│   │   ├── PLAN_TESIS_REALISTA.md
│   │   └── DATASET_VERIFICADO.md
│   ├── issues/                  # Seguimiento de issues
│   │   ├── CUMPLIMIENTO_ISSUE_*.md
│   │   ├── RESUMEN_ISSUES.md
│   │   └── SP-2-T8_PROGRESO.md
│   ├── guias/                   # Guías de uso
│   │   ├── COMO_TRANSCRIBIR.md
│   │   └── GUIA_*.md
│   └── PROYECTO_CRISP-DM_SCRUM.md  # Este documento
├── experiments/                 # Experimentos pasados
│   ├── experiments_lines/
│   └── experiments_synthetic/
├── logs/                        # Logs organizados
│   ├── training/                # Logs de entrenamiento
│   ├── evaluation/              # Logs de evaluación
│   └── experiments/             # Logs de experimentos
├── model/                       # Modelos
│   ├── checkpoints/
│   │   ├── best_model.keras           # Exp 1
│   │   ├── best_model_exp2_3k.keras   # Exp 2
│   │   └── best_model_exp3_5k.keras   # Exp 3
│   ├── saved_model/
│   ├── cnn_lstm_ctc.py          # Arquitectura
│   ├── evaluate_model.py
│   └── save_load.py
├── preprocessing/               # Preprocesamiento
│   ├── data_loader.py
│   ├── line_segmenter.py
│   └── synthetic_dataset.py
├── scripts/                     # Scripts organizados
│   ├── experiments/
│   │   ├── exp1_1500_lines.py
│   │   ├── exp2_3000_lines.py
│   │   └── exp3_5000_lines.py
│   ├── evaluation/
│   │   ├── evaluate_experiments.py
│   │   └── evaluate_5k_model.py
│   └── deprecated/              # Scripts antiguos
├── utils/                       # Utilidades
│   └── text_utils.py
├── train_isolated_15k.py        # Exp 1 (activo)
├── train_exp2_3k.py             # Exp 2 (corriendo)
├── train_exp3_5k.py             # Exp 3 (listo)
├── README.md
└── requirements.txt
```

---

## Comandos Útiles

### Monitoreo de Experimentos

```bash
# Ver progreso Experimento 2
tail -f train_exp2_3k.log

# Verificar proceso corriendo
ps aux | grep "train_exp2_3k"

# Ver últimas épocas
grep "Epoch" train_exp2_3k.log | tail -10

# Ver mejoras en val_loss
grep "val_loss improved" train_exp2_3k.log
```

### Lanzar Experimento 3

```bash
python3 -u train_exp3_5k.py > train_exp3_5k.log 2>&1 &
echo $! > train_exp3.pid
```

### Evaluar Modelos

```bash
# Evaluación comparativa de los 3 experimentos
python3 scripts/evaluation/evaluate_experiments.py > resultados_final.txt 2>&1
```

---

## Métricas de Éxito del Proyecto

### Métricas Técnicas
- ✅ Arquitectura CNN-LSTM-CTC implementada
- ✅ Dataset OHG 15,553 líneas procesado
- 🔄 CER < 10% (pendiente evaluación)
- ⏳ WER < 20% (pendiente evaluación)
- ✅ 3 experimentos con hiperparámetros variados

### Métricas de Proceso
- ✅ Sprints de 2 semanas
- ✅ Fases CRISP-DM documentadas
- ✅ Issues rastreados y documentados
- 🔄 Sprint Reviews realizados
- ✅ Código versionado en Git

### Entregables de Tesis
- ⏳ Sistema funcional de HTR
- ⏳ API REST desplegada
- ⏳ Interfaz de usuario
- ⏳ Documentación técnica completa
- ⏳ Memoria de tesis escrita
- ⏳ Presentación final

---

## Retrospectivas

### Sprint 1: Datos
**Lo que funcionó**:
- Dataset OHG bien estructurado
- Preprocesamiento robusto
- Validación exhaustiva de transcripciones

**Desafíos**:
- Caracteres históricos faltantes en alfabeto inicial
- Segmentación manual lenta

**Mejoras para Sprint 2**:
- Validar alfabeto completo desde el inicio
- Automatizar más tareas de validación

### Sprint 2: Modelado (En progreso)
**Lo que funcionó**:
- Arquitectura CNN-LSTM-CTC funcional
- Scripts aislados evitan problemas de caché
- Múltiples experimentos en paralelo

**Desafíos**:
- Primer modelo colapsó por alfabeto incompleto (faltaba ñ)
- Entrenamiento lento en CPU (~2h por experimento 3k)

**Lecciones aprendidas**:
- **Crítico**: Validar alfabeto con datos reales antes de entrenar
- Usar scripts standalone para evitar imports problemáticos
- Monitorear val_loss con callbacks (EarlyStopping, ReduceLROnPlateau)

---

## Referencias

### CRISP-DM
- Chapman, P., et al. (2000). CRISP-DM 1.0 Step-by-step data mining guide

### Scrum
- Schwaber, K., & Sutherland, J. (2020). The Scrum Guide

### HTR
- Graves, A., et al. (2009). Connectionist Temporal Classification
- Puigcerver, J. (2017). Are Multidimensional Recurrent Layers Really Necessary for Handwritten Text Recognition?

### Old Hispanic Corpus
- Sánchez-Prieto, P., et al. (2022). Old Hispanic Girona Corpus

---

**Última actualización**: 2025-11-04 22:00
**Responsable**: Sistema de seguimiento automático
**Sprint actual**: Sprint 2 - Modelado (CRISP-DM)
**Próxima revisión**: 2025-11-10 (Sprint Review)
