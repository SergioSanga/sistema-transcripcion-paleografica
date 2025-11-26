# 🖥️ Interfaz de Escritorio - Sistema de Transcripción Paleográfica

Aplicación de escritorio para Windows que permite transcribir manuscritos coloniales del siglo XVIII usando Deep Learning (CNN-LSTM-CTC).

---

## 📋 Características

✅ **Carga de documentos:** JPG, PNG y PDF
✅ **Segmentación automática:** Detecta y extrae líneas de texto
✅ **Transcripción con IA:** Modelo CNN-LSTM-CTC entrenado
✅ **Edición manual:** Revisa y corrige transcripciones
✅ **Base de datos:** Historial de documentos y transcripciones
✅ **Exportación:** Guarda resultados en archivos .txt
✅ **Estadísticas:** Métricas en tiempo real

---

## 🚀 Inicio Rápido

### Ejecutar la aplicación

Desde el directorio raíz del proyecto:

```bash
python ejecutar_interfaz.py
```

### Primer uso

1. **Cargar documento** → Botón "📂 Cargar Documento"
2. **Segmentar líneas** → Botón "🔪 Segmentar Líneas"
3. **Transcribir con IA** → Botón "🤖 Transcribir con IA"
4. **Revisar y exportar** → Editar transcripciones y guardar

---

## 📁 Estructura

```
interfaz/
├── app_transcripcion.py    ← Aplicación principal (Tkinter)
├── database/
│   ├── db_manager.py       ← Gestor de base de datos SQLite
│   └── transcripciones.db  ← Base de datos (creada automáticamente)
├── utils/
│   ├── segmentador.py      ← Segmentación de líneas
│   └── transcriptor.py     ← Integración del modelo CNN-LSTM-CTC
└── temp/                   ← Archivos temporales (líneas segmentadas)
```

---

## 🔧 Requisitos

### Obligatorios

- Python 3.8+
- OpenCV (`opencv-python`)
- Pillow (PIL)
- NumPy
- Tkinter (incluido en Python estándar)

### Opcionales

- **TensorFlow** - Para transcripción con IA
- **pdf2image** - Para soporte de archivos PDF
- **Poppler** - Requerido por pdf2image (Windows)

### Instalación

```bash
# Requisitos básicos
pip install -r requirements.txt

# Para PDF (opcional)
pip install pdf2image
# + Descargar Poppler: https://github.com/oschwartz10612/poppler-windows/releases
```

---

## 💾 Base de Datos

La aplicación usa SQLite para almacenar:

- **Documentos:** Archivos cargados (JPG, PNG, PDF)
- **Líneas:** Líneas segmentadas de cada documento
- **Transcripciones:** Texto transcrito (IA o manual)
- **Historial:** Cambios y revisiones
- **Configuración:** Ajustes de la aplicación

**Ubicación:** `interfaz/database/transcripciones.db`

### Esquema de tablas

```sql
documentos (
    id, nombre_archivo, ruta_original, tipo_archivo,
    fecha_carga, estado
)

lineas (
    id, documento_id, numero_linea, ruta_imagen,
    transcripcion, confianza, fecha_transcripcion, revisado
)

historial (
    id, linea_id, transcripcion_anterior,
    transcripcion_nueva, fecha_cambio
)

configuracion (
    clave, valor
)
```

---

## 🤖 Integración con el Modelo

La interfaz se integra con el modelo CNN-LSTM-CTC del proyecto:

### Segmentación de líneas

**Módulo:** `interfaz/utils/segmentador.py`

- Proyección horizontal para detectar líneas
- Binarización adaptativa
- Redimensionamiento a 64x512 píxeles
- Compatible con documentos custom (no OHG)

### Transcripción

**Módulo:** `interfaz/utils/transcriptor.py`

- Carga el modelo entrenado (`.keras`)
- Preprocesa imágenes de líneas
- Predice usando CNN-LSTM-CTC
- Decodifica con CTC greedy decoder
- Calcula confianza de predicciones

**Busca modelos en:**
1. `models/modelo_final.keras`
2. `models/best_model.keras`
3. `modelo_final.keras`

---

## 📊 Flujo de Datos

```
CARGAR DOCUMENTO (JPG/PNG/PDF)
    ↓
[Base de datos: tabla documentos]
    ↓
SEGMENTAR LÍNEAS (segmentador.py)
    ↓
[Guardar líneas: interfaz/temp/lineas/]
[Base de datos: tabla lineas]
    ↓
TRANSCRIBIR CON IA (transcriptor.py)
    ↓
[Modelo CNN-LSTM-CTC: predicción]
    ↓
[Base de datos: actualizar transcripciones]
    ↓
EDITAR MANUALMENTE
    ↓
[Base de datos: historial de cambios]
    ↓
EXPORTAR RESULTADOS (.txt)
```

---

## 🎨 Interfaz Gráfica

### Componentes

1. **Panel Izquierdo - Documentos**
   - Lista de documentos cargados
   - Botones: Cargar, Actualizar

2. **Panel Central - Visualización**
   - Visor de imágenes con zoom
   - Controles: Zoom +/-, Reset
   - Botones: Segmentar, Transcribir

3. **Panel Derecho - Transcripción**
   - Lista de líneas segmentadas
   - Editor de texto
   - Botones: Guardar, Marcar Revisado, Exportar

4. **Panel Inferior - Estadísticas**
   - Documentos totales
   - Líneas segmentadas/transcritas
   - Líneas revisadas
   - CER promedio

---

## 🐛 Solución de Problemas

### Error: "No se pudo cargar la imagen"

**Causa:** Ruta incorrecta o archivo corrupto

**Solución:** Verificar que el archivo existe y no está dañado

---

### Error: "Modelo no disponible"

**Causa:** TensorFlow no instalado o modelo no entrenado

**Solución:**
```bash
# Instalar TensorFlow
pip install tensorflow

# Entrenar modelo
python train_custom_document.py
```

---

### Error: PDF no se puede cargar

**Causa:** `pdf2image` o Poppler no instalados

**Solución:**
```bash
# Instalar pdf2image
pip install pdf2image

# Descargar e instalar Poppler
# https://github.com/oschwartz10612/poppler-windows/releases
```

---

## 📚 Documentación

- **Guía de uso completa:** [docs/guias/GUIA_USO_INTERFAZ.md](../docs/guias/GUIA_USO_INTERFAZ.md)
- **Documentación general:** [../README.md](../README.md)
- **Estado del proyecto:** [docs/proyecto/RESUMEN_PROYECTO_ACTUALIZADO.md](../docs/proyecto/RESUMEN_PROYECTO_ACTUALIZADO.md)

---

## 📝 Notas Técnicas

### Tecnologías utilizadas

- **GUI:** Tkinter (framework nativo de Python)
- **Base de datos:** SQLite3 (sin dependencias externas)
- **Procesamiento de imágenes:** OpenCV + Pillow
- **Deep Learning:** TensorFlow/Keras
- **Modelo:** CNN-LSTM-CTC custom

### Compatibilidad

- ✅ Windows 10/11
- ⚠️ Linux/macOS (no probado, debería funcionar con ajustes)

---

**Versión:** 1.0.0
**Última actualización:** Noviembre 10, 2025
**Autor:** Sistema de Transcripción Paleográfica
