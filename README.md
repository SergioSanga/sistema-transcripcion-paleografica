# Sistema HTR para Manuscritos Paleográficos Coloniales

> **English overview.** This research project explores assisted transcription of 18th-century Spanish colonial handwriting using a CNN–LSTM–CTC recognition pipeline. Training and evaluation scripts live in this repository; the target character error rate below is a research goal, not a claimed result. See the [portfolio case study](https://sergiosanga.github.io/en/projects/manuscripts/) for architecture and actual training curves.

```mermaid
flowchart LR
  Image[Line image] --> Prep[Preprocessing]
  Prep --> CNN[CNN features]
  CNN --> LSTM[Sequence model]
  LSTM --> CTC[CTC decoding]
  CTC --> Text[Transcription]
```

Sistema de Reconocimiento de Escritura Manuscrita (HTR) para documentos coloniales españoles del siglo XVIII usando CNN-LSTM-CTC.

---

## Descripción

Transcripción automática de manuscritos paleográficos del corpus **Old Hispanic Girona (OHG)** con Deep Learning.

**Objetivo**: CER < 10% usando 15,553 líneas segmentadas de texto colonial español.

---

## Instalación Rápida

```bash
# 1. Clonar repositorio
git clone https://github.com/SergioSanga/sistema-transcripcion-paleografica.git
cd sistema-transcripcion-paleografica

# 2. Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

---

## Uso

### Entrenar Modelos

```bash
# Experimento 1: 1,500 líneas (20 min)
python3 train_isolated_15k.py

# Experimento 2: 3,000 líneas (1h)
python3 train_exp2_3k.py

# Experimento 3: 5,000 líneas (2h)
python3 train_exp3_5k.py
```

### Evaluar Modelos

```bash
python3 scripts/evaluation/evaluate_experiments.py
```

---

## Estructura del Proyecto

```
tesis-transcripcion/
├── config/                 # Configuraciones
├── core/                   # Pipeline principal
├── data/                   # Datasets
│   └── ohg_dataset/lines/  # 15,553 líneas OHG
├── docs/                   # Documentación completa
│   ├── PROYECTO_CRISP-DM_SCRUM.md  # DOCUMENTO MAESTRO
│   ├── crisp-dm/           # Fases CRISP-DM
│   ├── sprints/            # Documentos sprints
│   ├── issues/             # Seguimiento issues
│   └── guias/              # Guías de uso
├── logs/                   # Logs organizados
│   ├── training/           # Entrenamientos
│   ├── evaluation/         # Evaluaciones
│   └── experiments/        # Experimentos
├── model/                  # Modelos y arquitectura
│   ├── checkpoints/        # Modelos guardados
│   └── cnn_lstm_ctc.py     # Arquitectura
├── preprocessing/          # Preprocesamiento datos
├── scripts/                # Scripts organizados
│   ├── experiments/        # Scripts experimentos
│   └── evaluation/         # Scripts evaluación
├── utils/                  # Utilidades
├── train_isolated_15k.py   # Experimento 1
├── train_exp2_3k.py        # Experimento 2
├── train_exp3_5k.py        # Experimento 3
└── requirements.txt        # Dependencias
```

---

## Metodología

**CRISP-DM + Scrum**

| Fase CRISP-DM | Sprint | Estado |
|---------------|--------|--------|
| Business Understanding | Sprint 0 | ✅ Completado |
| Data Understanding | Sprint 1 | ✅ Completado |
| Data Preparation | Sprint 1 | ✅ Completado |
| **Modeling** | **Sprint 2** | **🔄 75%** |
| Evaluation | Sprint 2-3 | ⏳ Pendiente |
| Deployment | Sprint 3 | ⏸️ Planificado |

Ver documentación completa: [`docs/PROYECTO_CRISP-DM_SCRUM.md`](docs/PROYECTO_CRISP-DM_SCRUM.md)

---

## Estado Actual

**Sprint 2 - Modelado**: Issue SP-2-T8 (Optimización)

| Experimento | Estado | CER | Modelo |
|-------------|--------|-----|--------|
| Exp 1 (1.5k) | ✅ Completado | ⏳ | `best_model.keras` |
| Exp 2 (3k) | 🔄 Entrenando | ⏳ | `best_model_exp2_3k.keras` |
| Exp 3 (5k) | ⏸️ Listo | ⏳ | `best_model_exp3_5k.keras` |

**Seguimiento en tiempo real**: [`docs/issues/SP-2-T8_PROGRESO.md`](docs/issues/SP-2-T8_PROGRESO.md)

---

## Arquitectura

**CNN-LSTM-CTC**

```
Input (64, 512, 1)
  ↓
3x CNN Blocks (32→64→128)
  + BatchNorm + MaxPool + Dropout
  ↓
2x Bidirectional LSTM(128)
  ↓
Dense(114) + Softmax + CTC Loss
```

**Alfabeto**: 113 caracteres + blank = 114 clases (incluye ñ, tildes, macrones)

---

## Dataset

**Old Hispanic Girona (OHG)**
- 📄 15,553 líneas segmentadas
- 🖼️ 512x64 px, escala de grises
- ✏️ Manuscritos españoles s. XVIII
- 📊 ~45 chars/línea promedio

---

## Documentación

### Principales

- 📘 **[PROYECTO_CRISP-DM_SCRUM.md](docs/PROYECTO_CRISP-DM_SCRUM.md)** - Documento maestro
- 📊 **[SP-2-T8_PROGRESO.md](docs/issues/SP-2-T8_PROGRESO.md)** - Issue actual
- 📚 **[RESUMEN_ISSUES.md](docs/issues/RESUMEN_ISSUES.md)** - Todos los issues

### Guías

- 📝 **[COMO_TRANSCRIBIR.md](docs/guias/COMO_TRANSCRIBIR.md)**
- 🔧 **[GUIA_SEGMENTACION_MANUAL.md](docs/guias/GUIA_SEGMENTACION_MANUAL.md)**

---

## Tecnologías

- Python 3.10
- TensorFlow 2.x / Keras
- NumPy, Pillow
- Git

---

## Comandos Útiles

```bash
# Monitorear experimento activo
tail -f train_exp2_3k.log

# Ver progreso
grep "Epoch" train_exp2_3k.log | tail -10

# Lanzar Experimento 3
python3 -u train_exp3_5k.py > train_exp3_5k.log 2>&1 &

# Evaluar modelos
python3 scripts/evaluation/evaluate_experiments.py
```

---

## Autor

**Universidad**: [Tu Universidad]
**Programa**: Licenciatura en Ciencias de la Computación
**Año**: 2024-2025

---

## Licencia

MIT License

---

**Nota**: Para documentación completa, ver `docs/PROYECTO_CRISP-DM_SCRUM.md`
