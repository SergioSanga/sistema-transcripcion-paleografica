# 🎯 INICIO AQUÍ

**Primera vez en el proyecto? Empieza aquí.**

---

## 📊 ¿Dónde estás?

Proyecto de **transcripción automática de manuscritos coloniales** usando Deep Learning (CNN-LSTM-CTC).

**Progreso actual:** 75% completado

```
✅ Corpus organizado (6 documentos)
✅ Segmentación (269 líneas)
🔄 Transcripción (25/100 líneas) ← ESTÁS AQUÍ
⏳ Entrenamiento (pendiente)
⏳ Evaluación (pendiente)
```

---

## 🚀 Tu Próximo Paso

### 🆕 OPCIÓN 1: Usar la Interfaz de Escritorio (RECOMENDADO)

```bash
python ejecutar_interfaz.py
```

**¿Qué hace?**
- ✅ Interfaz gráfica completa
- ✅ Carga documentos JPG, PNG, PDF
- ✅ Segmenta líneas automáticamente
- ✅ Transcribe con IA
- ✅ Edita y exporta resultados

📖 **Guía completa:** [docs/guias/GUIA_USO_INTERFAZ.md](docs/guias/GUIA_USO_INTERFAZ.md)

---

### OPCIÓN 2: Transcribir líneas con script (Método tradicional)

```bash
python transcribir_rapido.py
```

**Necesitas:** 25 líneas más (meta mínima: 50 total)
**Tiempo:** 30-45 minutos con IA

📖 **Guía completa:** [docs/guias/INSTRUCCIONES_TRANSCRIPCION.md](docs/guias/INSTRUCCIONES_TRANSCRIPCION.md)

---

## 📁 Archivos Principales

| Archivo | Para qué sirve |
|---------|----------------|
| [ejecutar_interfaz.py](ejecutar_interfaz.py) | **🆕 Aplicación de escritorio (NUEVO)** |
| [transcribir_rapido.py](transcribir_rapido.py) | Transcribir con IA (script) |
| [train_custom_document.py](train_custom_document.py) | Entrenar modelo |
| [README.md](README.md) | Documentación técnica |

---

## 📂 Estructura

```
📁 Proyecto
├── transcribir_rapido.py       ← [1] Usa ESTO para transcribir
├── train_custom_document.py    ← [2] Usa ESTO para entrenar
│
├── 📂 data/
│   ├── raw/                    ← 6 imágenes originales
│   └── custom_dataset/
│       ├── images/             ← 25 líneas segmentadas
│       └── transcriptions/     ← 25 transcripciones
│
├── 📂 model/                   ← Código del modelo
├── 📂 preprocessing/           ← Preprocesamiento
├── 📂 docs/                    ← Toda la documentación
│   ├── guias/                  ← Guías de uso
│   ├── analisis/               ← Análisis técnicos
│   ├── proyecto/               ← Estado del proyecto
│   ├── issues/                 ← Seguimiento
│   └── sprints/                ← Planificación
│
└── 📂 _obsoletos/              ← Archivos viejos (ignorar)
```

---

## ✅ Checklist

### HOY
- [ ] 🆕 Probar interfaz de escritorio: `python ejecutar_interfaz.py`
- [ ] Cargar un documento de prueba (JPG/PNG)
- [ ] Segmentar y transcribir con la interfaz

### MAÑANA
- [ ] Transcribir hasta 50 líneas usando la interfaz
- [ ] Revisar y corregir transcripciones
- [ ] Ejecutar: `python train_custom_document.py`

### ESTA SEMANA
- [ ] Transcribir hasta 100 líneas (ideal)
- [ ] Entrenar modelo con dataset completo
- [ ] Evaluar modelo final
- [ ] Documentar resultados

---

## 🎯 Metas

| Meta | Actual | Objetivo |
|------|--------|----------|
| Líneas transcritas | 25 | 100 |
| CER | - | < 10% |

---

## 📖 Documentación

### Guías
- **Transcripción:** [docs/guias/INSTRUCCIONES_TRANSCRIPCION.md](docs/guias/INSTRUCCIONES_TRANSCRIPCION.md)
- **Entrenamiento Colab:** [docs/guias/GUIA_ENTRENAMIENTO_COLAB.md](docs/guias/GUIA_ENTRENAMIENTO_COLAB.md)

### Proyecto
- **Estado completo:** [docs/proyecto/RESUMEN_PROYECTO_ACTUALIZADO.md](docs/proyecto/RESUMEN_PROYECTO_ACTUALIZADO.md)
- **Estructura:** [docs/proyecto/ESTRUCTURA_PROYECTO.md](docs/proyecto/ESTRUCTURA_PROYECTO.md)
- **Guía rápida:** [docs/proyecto/GUIA_RAPIDA.txt](docs/proyecto/GUIA_RAPIDA.txt)

### Análisis técnico
- [docs/analisis/](docs/analisis/)

### Issues
- [docs/issues/](docs/issues/)

---

## ⏱️ Tiempo Restante

- Transcripción: 1-3 horas (con IA)
- Entrenamiento: 4-6 horas (CPU)
- Evaluación: 30 min

**Total: ~2-4 días de trabajo**

---

## 🚀 Comando Más Importante

### 🆕 NUEVO - Interfaz de Escritorio:
```bash
python ejecutar_interfaz.py
```

### Alternativa - Script tradicional:
```bash
python transcribir_rapido.py
```

---

**Última actualización:** Noviembre 10, 2025
**Tu siguiente acción:** Ejecutar `python transcribir_rapido.py`
