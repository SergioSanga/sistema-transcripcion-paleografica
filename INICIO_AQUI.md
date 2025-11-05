# 🎯 EMPEZAR AQUÍ - Proyecto HTR Manuscritos Coloniales

**Bienvenido al proyecto de transcripción automática de manuscritos paleográficos coloniales**

---

## 📖 ¿Qué es este proyecto?

Sistema de **Reconocimiento de Escritura Manuscrita (HTR)** usando Deep Learning para transcribir automáticamente documentos coloniales españoles del siglo XVIII.

**Objetivo**: Lograr CER < 10% con 15,553 líneas del corpus Old Hispanic Girona (OHG).

---

## 🚀 Inicio Rápido (3 pasos)

### 1. Instalar

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Entrenar

```bash
# Experimento rápido (20 min)
python3 train_isolated_15k.py
```

### 3. Evaluar

```bash
python3 scripts/evaluation/evaluate_experiments.py
```

---

## 📚 Documentación Principal

### Para entender TODO el proyecto:
**📘 [`docs/PROYECTO_CRISP-DM_SCRUM.md`](docs/PROYECTO_CRISP-DM_SCRUM.md)**
- Documento maestro completo
- Integración CRISP-DM + Scrum
- Todas las fases y sprints
- Estado actual del proyecto

### Para ver el estado actual:
**📊 [`docs/issues/SP-2-T8_PROGRESO.md`](docs/issues/SP-2-T8_PROGRESO.md)**
- Issue actual en progreso
- Experimentos en ejecución
- Próximos pasos

### Para uso rápido:
**📄 [`README.md`](README.md)**
- Inicio rápido
- Comandos principales
- Estructura del proyecto

---

## 📁 Estructura Simplificada

```
tesis-transcripcion/
├── docs/                        # 📘 TODA LA DOCUMENTACIÓN
│   └── PROYECTO_CRISP-DM_SCRUM.md  ← LEER PRIMERO
├── data/ohg_dataset/lines/      # 📄 15,553 líneas OHG
├── model/                       # 🧠 Arquitectura y modelos guardados
├── logs/                        # 📝 Todos los logs organizados
├── scripts/                     # 🔧 Scripts organizados
├── train_isolated_15k.py        # 🚀 Experimento 1
├── train_exp2_3k.py             # 🚀 Experimento 2 (corriendo)
└── train_exp3_5k.py             # 🚀 Experimento 3 (listo)
```

---

## 🎯 Estado Actual (Sprint 2)

**Metodología**: CRISP-DM + Scrum

| Fase | Estado | Progreso |
|------|--------|----------|
| Business Understanding | ✅ Completado | 100% |
| Data Understanding | ✅ Completado | 100% |
| Data Preparation | ✅ Completado | 100% |
| **Modeling** | **🔄 En progreso** | **75%** |
| Evaluation | ⏳ Pendiente | 0% |
| Deployment | ⏸️ Planificado | 0% |

### Experimentos (Issue SP-2-T8)

| Exp | Dataset | Estado | CER |
|-----|---------|--------|-----|
| 1 | 1,500 líneas | ✅ Completado | ⏳ |
| 2 | 3,000 líneas | 🔄 Entrenando | ⏳ |
| 3 | 5,000 líneas | ⏸️ Listo | ⏳ |

---

## 🔄 Flujo de Trabajo

### 1. Entrenamiento
```bash
python3 train_isolated_15k.py  # Experimento 1
```

### 2. Monitoreo
```bash
tail -f train_1500_CORRECTO.log
```

### 3. Evaluación (cuando terminen los 3)
```bash
python3 scripts/evaluation/evaluate_experiments.py
```

### 4. Selección del mejor modelo
- Comparar CER/WER
- Guardar como versión final
- Documentar resultados

---

## 📖 Guías Disponibles

### Documentación Técnica

- **[PROYECTO_CRISP-DM_SCRUM.md](docs/PROYECTO_CRISP-DM_SCRUM.md)** - Documento maestro
- **[RESUMEN_ISSUES.md](docs/issues/RESUMEN_ISSUES.md)** - Todos los issues
- **[SP-2-T8_PROGRESO.md](docs/issues/SP-2-T8_PROGRESO.md)** - Estado actual

### Guías de Uso

- **[COMO_TRANSCRIBIR.md](docs/guias/COMO_TRANSCRIBIR.md)** - Guía de transcripción
- **[GUIA_SEGMENTACION_MANUAL.md](docs/guias/GUIA_SEGMENTACION_MANUAL.md)** - Segmentar líneas

### Documentos de Sprint

- **[PLAN_TESIS_REALISTA.md](docs/sprints/PLAN_TESIS_REALISTA.md)** - Planificación
- **[DATASET_VERIFICADO.md](docs/sprints/DATASET_VERIFICADO.md)** - Validación datos

---

## 🛠️ Comandos Útiles

### Ver progreso en tiempo real
```bash
tail -f train_exp2_3k.log
```

### Verificar proceso activo
```bash
ps aux | grep "train_exp2"
```

### Ver últimas épocas
```bash
grep "Epoch" train_exp2_3k.log | tail -10
```

### Monitorear mejoras
```bash
grep "val_loss improved" train_exp2_3k.log
```

---

## 🎓 Arquitectura del Modelo

**CNN-LSTM-CTC**

```
Input (64, 512, 1)
  ↓
3x CNN Blocks (Conv2D + BatchNorm + MaxPool + Dropout)
  ↓
2x Bidirectional LSTM(128)
  ↓
Dense(114) + Softmax
  ↓
CTC Loss
```

**Alfabeto**: 113 caracteres + blank = 114 clases
- Incluye: ñ, tildes, macrones, símbolos históricos

---

## 📊 Datos

**Old Hispanic Girona (OHG)**
- 15,553 líneas segmentadas
- 512x64 px, escala de grises
- Manuscritos españoles s. XVIII
- Transcripciones limpias y validadas

**Ubicación**: `data/ohg_dataset/lines/`

---

## ✅ TODO List

- [x] Completar Experimento 1 (1,500 líneas)
- [ ] Completar Experimento 2 (3,000 líneas) - EN PROGRESO
- [ ] Ejecutar Experimento 3 (5,000 líneas)
- [ ] Evaluar los 3 modelos
- [ ] Comparar CER/WER
- [ ] Seleccionar mejor modelo
- [ ] Documentar resultados finales
- [ ] Cerrar Issue SP-2-T8

---

## 🆘 Ayuda

### ¿Cómo empiezo?
1. Lee [`README.md`](README.md) para inicio rápido
2. Lee [`docs/PROYECTO_CRISP-DM_SCRUM.md`](docs/PROYECTO_CRISP-DM_SCRUM.md) para entender TODO

### ¿Dónde está la documentación?
**TODO está en `/docs/`**, organizado por:
- `crisp-dm/` - Fases del proyecto
- `sprints/` - Documentos de cada sprint
- `issues/` - Seguimiento de issues
- `guias/` - Guías de uso

### ¿Cómo monitoreo el entrenamiento?
```bash
tail -f train_exp2_3k.log
```

### ¿Dónde están los modelos entrenados?
`model/checkpoints/` - Modelos guardados (.keras)

### ¿Dónde están los logs?
`logs/` - Organizados por tipo:
- `training/` - Entrenamientos
- `evaluation/` - Evaluaciones
- `experiments/` - Experimentos

---

## 🔗 Enlaces Rápidos

| Documento | Descripción | Ubicación |
|-----------|-------------|-----------|
| **Documento Maestro** | Todo el proyecto | [`docs/PROYECTO_CRISP-DM_SCRUM.md`](docs/PROYECTO_CRISP-DM_SCRUM.md) |
| **Estado Actual** | Issue en progreso | [`docs/issues/SP-2-T8_PROGRESO.md`](docs/issues/SP-2-T8_PROGRESO.md) |
| **Inicio Rápido** | Comandos básicos | [`README.md`](README.md) |
| **Issues Completados** | Historial | [`docs/issues/RESUMEN_ISSUES.md`](docs/issues/RESUMEN_ISSUES.md) |

---

## 📞 Contacto

**Para dudas sobre el proyecto**: Ver documentación en `/docs/`
**Para reportar bugs**: Crear issue en repositorio
**Para contribuir**: Leer `README.md` sección "Contribuir"

---

**Última actualización**: 2025-11-04
**Sprint actual**: Sprint 2 - Modelado (75% completado)
**Próximo milestone**: Completar 3 experimentos y evaluar modelos
