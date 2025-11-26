# Sistema de Transcripción Paleográfica - GUÍA RÁPIDA

## Estado del Sistema: ✅ FUNCIONANDO

**Última actualización:** 25 Nov 2025

---

## 🚀 INICIAR LA APLICACIÓN

### COMANDO ÚNICO
```bash
python iniciar.py
```

Este es el **único comando** que necesitas. El script:
- Verifica dependencias automáticamente
- Chequea componentes del sistema
- Inicia la interfaz gráfica

---

## 📁 ESTRUCTURA DEL PROYECTO

```
sistema-transcripcion-paleografica-1/
│
├── interfaz/                    # 🎨 APLICACIÓN PRINCIPAL
│   ├── app_hibrida.py          # Interfaz gráfica completa
│   ├── utils/
│   │   ├── segmentador.py      # ✅ Segmentador funcional (23/24 líneas)
│   │   ├── transcriptor_trocr.py  # ✅ Modelo TrOCR entrenado
│   │   └── preprocesador_cnn.py   # CNN para preprocesamiento
│   └── database/
│       └── db_manager.py       # Gestión de transcripciones
│
├── models/                      # 🧠 MODELOS
│   ├── modelo_paleografia_final/  # ✅ Modelo TrOCR entrenado (español colonial)
│   └── modelo_paleografia_final_backup/  # Respaldo
│
├── data/                        # 📊 DATOS
│   ├── raw/                    # Documentos originales
│   └── custom_dataset/         # Dataset de entrenamiento (335 líneas)
│       ├── lines/              # Líneas segmentadas
│       └── transcriptions/     # Transcripciones ground truth
│
├── preprocessing/               # 🔧 SCRIPTS DE PREPROCESAMIENTO
│   └── segment_custom_docs.py # Segmentador original (funciona)
│
├── docs/                        # 📚 DOCUMENTACIÓN
│   └── historicos/             # Documentos de desarrollo históricos
│
├── _obsoletos/                  # 🗑️ ARCHIVOS EXPERIMENTALES
│
├── README.md                    # Documentación general
├── MEJORAS_APLICADAS_HOY.md    # ✅ Log de mejoras aplicadas
└── RESUMEN_EJECUTIVO_FINAL.md  # Resumen del sistema
```

---

## ⚙️ COMPONENTES ACTIVOS

### ✅ Modelo TrOCR
- **Ubicación:** `models/modelo_paleografia_final/`
- **Estado:** Entrenado en 335 líneas de español colonial (siglo XVIII)
- **CER:** ~56% (época 3)
- **Parámetros anti-repetición:** Activados
- **Idioma:** Español colonial

### ✅ Segmentador
- **Archivo:** `interfaz/utils/segmentador.py`
- **Algoritmo:** Proyección horizontal con gaussian smoothing (sigma=1.5)
- **Precisión:** 96% (23/24 líneas detectadas en IMG_0302)
- **Threshold:** 0.5 * media de proyección

### ✅ Base de datos
- **Sistema:** SQLite
- **Ubicación:** `interfaz/database/transcripciones.db`
- **Función:** Almacenar transcripciones y correcciones

---

## 🎯 WORKFLOW COMPLETO

1. **Cargar Documento**
   - Click en "Cargar Documento"
   - Seleccionar imagen JPG/PNG

2. **Segmentar Líneas**
   - Click en "Segmentar Líneas"
   - El sistema detecta automáticamente cada línea
   - Boxes verdes marcan cada línea detectada

3. **Transcribir**
   - Click en "Transcribir Documento"
   - TrOCR procesa cada línea (español colonial)
   - Indicadores de confianza:
     - 🟢 Verde: Alta confianza (>80%)
     - 🟡 Amarillo: Media confianza (50-80%)
     - 🔴 Rojo: Baja confianza (<50%)

4. **Revisar y Corregir**
   - Click en cualquier línea para editarla
   - Las correcciones se guardan automáticamente

5. **Exportar**
   - Click en "Exportar a TXT"
   - Genera archivo de texto plano

---

## 📊 CARACTERÍSTICAS DEL SISTEMA

### Tecnologías Implementadas

| Componente | Tecnología | Función |
|------------|------------|---------|
| **HTR** | TrOCR (Transformer) | Reconocimiento de texto manuscrito |
| **CNN** | Preprocesamiento adaptativo | Mejora de imagen pre-segmentación |
| **Segmentación** | Proyección horizontal | Detección de líneas |
| **Base de datos** | SQLite | Almacenamiento de transcripciones |
| **Interfaz** | Tkinter | GUI completa |

### Parámetros Anti-Repetición (TrOCR)
```python
repetition_penalty=1.5      # Penaliza repeticiones fuertemente
temperature=0.9             # Aumenta variedad
no_repeat_ngram_size=3      # No repite secuencias de 3 tokens
top_k=50                    # Limita candidatos
top_p=0.95                  # Nucleus sampling
diversity_penalty=0.5       # Fomenta diversidad en beams
```

---

## 🔍 VERIFICAR ESTADO

### Test rápido del modelo:
```bash
cd interfaz/utils
python -c "from transcriptor_trocr import obtener_transcriptor_trocr; t = obtener_transcriptor_trocr(); print('Modelo cargado OK')"
```

### Test del segmentador:
```bash
cd interfaz/utils
python -c "from segmentador import SegmentadorLineas; s = SegmentadorLineas(); print('Segmentador cargado OK')"
```

---

## 📝 ARCHIVOS CLAVE

### Código Principal
- `interfaz/app_hibrida.py` - Aplicación principal
- `interfaz/utils/segmentador.py` - Segmentador de líneas ✅
- `interfaz/utils/transcriptor_trocr.py` - Transcriptor TrOCR ✅

### Documentación Importante
- `MEJORAS_APLICADAS_HOY.md` - Log de mejoras (25 Nov 2025)
- `RESUMEN_EJECUTIVO_FINAL.md` - Resumen del sistema
- `README.md` - Documentación general

### Scripts Útiles
- `iniciar.py` - Comando único para iniciar la aplicación
- `VERIFICAR_SISTEMA_RAPIDO.py` - Verificar estado del sistema
- `preprocessing/segment_custom_docs.py` - Segmentador original

---

## ⚠️ NOTAS IMPORTANTES

### Modelo TrOCR
- ✅ El modelo en `models/modelo_paleografia_final/` es el ENTRENADO
- ✅ Hay backup en `models/modelo_paleografia_final_backup/`
- ❌ NO usar `models/modelo_trocr_base/` (modelo base sin entrenar)

### Segmentador
- ✅ El archivo `interfaz/utils/segmentador.py` tiene los parámetros CORRECTOS
- ✅ Parámetros: sigma=1.5, threshold=0.5*mean
- ❌ Los archivos en `_obsoletos/` contienen versiones antiguas que NO funcionan

### Base de datos
- Se crea automáticamente en primer uso
- Ubicación: `interfaz/database/transcripciones.db`

---

## 🐛 SOLUCIÓN DE PROBLEMAS

### La aplicación no inicia
```bash
# Verificar dependencias
pip install -r requirements.txt

# Verificar Python
python --version  # Debe ser 3.8+
```

### Modelo no transcribe en español
- Verificar que existe `models/modelo_paleografia_final/`
- Si no existe, restaurar desde `models/modelo_paleografia_final_backup/`

### Segmentación detecta pocas líneas
- Verificar que `interfaz/utils/segmentador.py` tiene:
  - `sigma=1.5` en línea 84
  - `threshold = np.mean(proyeccion_suave) * 0.5` en línea 87

---

## 👨‍💻 DESARROLLO

### Carpetas de desarrollo:
- `_obsoletos/` - Scripts experimentales y tests
- `docs/historicos/` - Documentación de desarrollo
- `logs/` - Logs de entrenamiento

### Notebooks de entrenamiento:
- `ENTRENAR_336_LINEAS.ipynb` - Notebook Colab para entrenar
- `CNN_LSTM_TrOCR_FIXED.ipynb` - Versión fija del modelo híbrido

---

## 🎓 PARA TU PRESENTACIÓN

**Puntos clave a mencionar:**

1. **Modelo TrOCR fine-tuneado** en 335 líneas de español colonial (siglo XVIII)
2. **Segmentador profesional** con proyección horizontal optimizada
3. **Parámetros anti-repetición** para evitar sobreajuste
4. **CER 56%** - mejora significativa vs modelo base (~80%)
5. **Sistema funcional** para asistir transcripción paleográfica

**Arquitectura:**
- **CNN:** Preprocesamiento de imagen
- **TrOCR:** Reconocimiento de texto (Vision Encoder-Decoder)
- **Proyección horizontal:** Segmentación de líneas

---

## ✅ CHECKLIST PRE-PRESENTACIÓN

- [ ] Ejecutar `python iniciar.py`
- [ ] Cargar documento de prueba (IMG_0302.jpg)
- [ ] Verificar segmentación (debe detectar ~23 líneas)
- [ ] Transcribir y verificar que el texto está en español
- [ ] Verificar que NO hay repeticiones
- [ ] Probar corrección manual de una línea
- [ ] Exportar transcripciones a TXT

---

**Sistema listo para uso y presentación** ✅
