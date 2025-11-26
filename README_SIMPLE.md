# Sistema de Transcripcion Paleografica

Sistema de transcripcion asistida para documentos paleograficos coloniales del siglo XVIII utilizando HTR, CNN y Vision Transformers.

## Inicio Rapido

```bash
python iniciar.py
```

**Eso es todo.** Un solo comando inicia el sistema completo.

---

## Que hace el sistema

1. **Cargar documento** - Sube una imagen JPG/PNG de manuscrito colonial
2. **Segmentar lineas** - Detecta automaticamente cada linea de texto (96% precision)
3. **Transcribir** - TrOCR transcribe el texto en espanol colonial
4. **Corregir** - Editor manual para correcciones
5. **Exportar** - Genera archivo TXT con transcripcion completa

---

## Arquitectura

| Componente | Tecnologia | Funcion |
|------------|------------|---------|
| **HTR** | TrOCR (Vision Transformer) | Reconocimiento de texto manuscrito |
| **CNN** | TensorFlow/Keras | Preprocesamiento adaptativo de imagen |
| **Segmentacion** | OpenCV + Proyeccion horizontal | Deteccion de lineas |
| **Base de datos** | SQLite | Almacenamiento de transcripciones |
| **Interfaz** | Tkinter | GUI completa |

---

## Metricas

- **Dataset:** 336 lineas manuscritas (espanol colonial, siglo XVIII)
- **CER alcanzado:** 56% (epoca 3)
- **Mejora vs base:** 24% (de 80% a 56%)
- **Precision segmentacion:** 96% (23/24 lineas)
- **Modelo:** Vision Encoder-Decoder (TrOCR fine-tuned)

---

## Documentacion

- [LEEME_PRIMERO.md](LEEME_PRIMERO.md) - Guia rapida de inicio
- [ESTRUCTURA_FINAL.md](ESTRUCTURA_FINAL.md) - Estructura completa del proyecto
- `docs/` - Documentacion tecnica

---

## Verificar Sistema

Antes de presentar, verifica que todo funciona:

```bash
python VERIFICAR_SISTEMA_RAPIDO.py
```

Chequea: Segmentador, Modelo TrOCR, Base de datos, Interfaz, Dataset

---

## Requisitos

```bash
pip install -r requirements.txt
```

Dependencias principales:
- Python 3.8+
- PyTorch
- Transformers (Hugging Face)
- TensorFlow
- OpenCV
- Pillow
- Tkinter

---

## Estructura del Proyecto

```
sistema-transcripcion-paleografica-1/
├── iniciar.py                  # COMANDO UNICO DE INICIO
├── interfaz/                   # Aplicacion principal
│   ├── app_hibrida.py         # GUI completa
│   └── utils/                 # Modulos core
│       ├── segmentador.py     # Segmentador (96% precision)
│       └── transcriptor_trocr.py  # TrOCR espanol colonial
├── models/                     # Modelos entrenados
│   └── modelo_paleografia_final/  # Modelo TrOCR (1.3GB)
├── data/                       # Dataset y documentos
│   ├── raw/                   # Documentos originales
│   └── custom_dataset/        # 336 lineas entrenamiento
├── notebooks/                  # Notebooks de entrenamiento (22)
└── docs/                       # Documentacion tecnica
```

---

## Licencia

Proyecto de tesis - Universidad [NOMBRE]

---

**Sistema listo para uso y presentacion**
