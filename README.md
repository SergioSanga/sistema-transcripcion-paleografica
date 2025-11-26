# 📜 Sistema de Transcripción Paleográfica - TrOCR

Sistema híbrido de reconocimiento de escritura manuscrita (HTR) para documentos coloniales españoles del siglo XVIII utilizando **TrOCR**, **CNN** y **LSTM**.

---

## 🚀 Inicio Rápido

### 1. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 2. Ejecutar Sistema de Transcripción

```bash
python ejecutar_sistema.py
```

### 3. Evaluar el Modelo Actual

```bash
python evaluar_modelo.py
```

Evalúa el rendimiento del modelo TrOCR con tus **336 líneas transcritas**.

### 4. Entrenar Modelo Mejorado (Fine-Tuning)

```bash
python entrenar_modelo.py
```

Mejora el modelo con tus transcripciones corregidas.

---

## 📊 Estado Actual

| Componente | Estado | Descripción |
|------------|--------|-------------|
| **HTR** | ✅ | TrOCR (Vision Transformer + RoBERTa) |
| **CNN** | ✅ | Preprocesador 3 capas (38K params) |
| **LSTM** | ✅ | Procesador secuencial (ventana 5 líneas) |
| **Transcripciones** | ✅ | **336 líneas transcritas** |
| **Base de Datos** | ✅ | SQLite con historial |
| **Interfaz Gráfica** | ✅ | Tkinter GUI completa |
| **Modelo Fine-Tuned** | ✅ | `models/modelo_paleografia_final/` |
| **Segmentación** | ✅ | Detección por contornos adaptativos |

**Sistema completamente funcional y listo para usar** 🎉

---

## 📁 Estructura del Proyecto

```
sistema-transcripcion-paleografica-1/
│
├── 📝 SCRIPTS PRINCIPALES
│   ├── ejecutar_sistema.py            ← [1] Lanzar interfaz gráfica
│   ├── evaluar_modelo.py              ← [2] Evaluar rendimiento (CER)
│   └── entrenar_modelo.py             ← [3] Fine-tuning con tus datos
│
├── 📂 interfaz/
│   ├── app_hibrida.py                 ← Interfaz Tkinter principal
│   ├── utils/
│   │   ├── segmentador.py             ← Segmentación por contornos
│   │   ├── transcriptor_trocr.py      ← HTR con TrOCR
│   │   └── preprocesador_cnn.py       ← CNN (38K) + LSTM
│   └── database/
│       ├── db_manager.py              ← Gestor SQLite
│       └── transcripciones.db         ← 336 líneas transcritas
│
├── 📂 models/
│   └── modelo_paleografia_final/      ← Modelo TrOCR fine-tuneado
│
├── 📂 data/
│   ├── documentos/                    ← Documentos cargados
│   └── lineas_segmentadas/            ← Líneas extraídas
│
├── 📄 ARQUITECTURA_TESIS.md           ← Documentación técnica completa
├── 📄 README.md                       ← Este archivo
└── 📄 requirements.txt                ← Dependencias Python
```

---

## 🧠 Arquitectura

### Pipeline Completo HTR + CNN + LSTM

```
DOCUMENTO PALEOGRÁFICO
    ↓
[CNN] Preprocesamiento (38K params)
    • Conv2D(32) + BatchNorm + ReLU
    • Conv2D(64) + BatchNorm + ReLU
    • Conv2D(32) + BatchNorm + ReLU
    • Skip Connection (Residual)
    ↓
[SEGMENTACIÓN] Contornos Adaptativos
    • Detección componentes conectados
    • Agrupación vertical (proximidad)
    • Bounding boxes dinámicos
    ↓
[HTR - TrOCR] Transcripción
    • Vision Transformer (Encoder)
    • RoBERTa (Decoder)
    • Beam Search (4 beams)
    ↓
[LSTM] Post-procesamiento Secuencial
    • Ventana contexto: 5 líneas
    • Memoria histórica
    • Corrección contextual
    ↓
TRANSCRIPCIÓN FINAL
```

**Detalles completos**: [ARQUITECTURA_TESIS.md](ARQUITECTURA_TESIS.md)

---

## 📊 Rendimiento Esperado

| Métrica | Con Modelo Base | Después de Fine-Tuning |
|---------|-----------------|------------------------|
| **CER** | 30-50% | 10-20% |
| **Confianza** | 40-60% | 70-90% |
| **Líneas correctas** | 20-40% | 70-85% |

**Nota**: Con 336 líneas transcritas, puedes mejorar significativamente el modelo.

---

## 🎯 Flujo de Trabajo Recomendado

### Primera Vez (Evaluación):

1. **Ejecuta**: `python ejecutar_sistema.py` → Carga documentos
2. **Segmenta**: Divide en líneas
3. **Transcribe**: Automáticamente con TrOCR
4. **Evalúa**: `python evaluar_modelo.py` → Mide CER actual

### Si CER > 30% (Mejorar Modelo):

1. **Corrige**: Transcripciones en la interfaz (marca como "Revisado")
2. **Entrena**: `python entrenar_modelo.py` → Fine-tuning (2-4 horas)
3. **Re-evalúa**: `python evaluar_modelo.py` → Verifica mejora
4. **Itera**: Repite hasta CER < 20%

---

## 📖 Documentación

- **📘 Arquitectura completa**: [ARQUITECTURA_TESIS.md](ARQUITECTURA_TESIS.md)
- **📄 Código fuente documentado**: Ver `interfaz/` y comentarios

---

## 🛠️ Tecnologías

- **Python 3.8+**
- **TensorFlow 2.13+** (CNN)
- **PyTorch 2.0+** (TrOCR)
- **Transformers 4.30+** (HuggingFace)
- **OpenCV 4.8+** (Segmentación)
- **Tkinter** (GUI)
- **SQLite** (Base de datos)

---

## ⚡ Próximos Pasos

1. **Evalúa el modelo actual**:
   ```bash
   python evaluar_modelo.py
   ```

2. **Si CER > 30%, entrena**:
   ```bash
   python entrenar_modelo.py
   ```

3. **Transcribe nuevos documentos**:
   ```bash
   python ejecutar_sistema.py
   ```

---

## 📚 Para la Tesis

✅ **Cumple con todos los requisitos del título**:
- HTR: TrOCR (Vision Transformer + RoBERTa)
- CNN: Preprocesador 3 capas (38,081 parámetros)
- LSTM: Procesamiento secuencial contextual (5 líneas)

📊 **Datos disponibles**:
- 336 líneas transcritas manualmente
- Base de datos con historial de correcciones
- Modelo fine-tuneado para paleografía

🎓 **Documentación completa**:
- Arquitectura técnica detallada
- Código fuente comentado
- Scripts de evaluación y entrenamiento

---

**Última actualización:** Noviembre 24, 2025
**Estado:** Sistema completamente funcional - Listo para evaluación y mejora continua
