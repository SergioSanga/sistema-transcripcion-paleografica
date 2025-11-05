# 🖱️ GUÍA: SEGMENTACIÓN MANUAL DE LÍNEAS

**Para documentos coloniales con tinta manchada y líneas irregulares**

---

## 🎯 ¿POR QUÉ MANUAL?

La segmentación automática **NO funciona bien** con:
- ❌ Tinta manchada
- ❌ Líneas muy juntas
- ❌ Escritura irregular
- ❌ Documentos históricos deteriorados

**Solución:** TÚ marcas con clics dónde cortar cada línea → **100% preciso**

---

## 🚀 INICIO RÁPIDO

```bash
python3 preprocessing/manual_segmenter.py
```

---

## 📖 CÓMO FUNCIONA

### 1. Se abre una ventana con tu documento

```
┌────────────────────────────────────┐
│                                    │
│  [Tu documento escaneado]          │
│                                    │
│  Línea 1 de texto manuscrito       │
│  ← Aquí haces CLIC (entre líneas)  │
│  Línea 2 de texto manuscrito       │
│  ← Aquí haces CLIC                 │
│  Línea 3 de texto manuscrito       │
│                                    │
└────────────────────────────────────┘
```

### 2. Haces clic ENTRE cada par de líneas

**Importante:**
- ✅ Clic EN EL ESPACIO entre líneas
- ❌ NO en el texto mismo
- ✅ De arriba hacia abajo

### 3. Se dibujan líneas rojas donde hiciste clic

```
┌────────────────────────────────────┐
│  Línea 1 de texto manuscrito       │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━ L1    │ ← Línea roja
│  Línea 2 de texto manuscrito       │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━ L2    │ ← Línea roja
│  Línea 3 de texto manuscrito       │
└────────────────────────────────────┘
```

### 4. Verificas y corriges si es necesario

- **'u'** = Deshacer último clic
- **'r'** = Reiniciar (borrar todos los clics)

### 5. Presionas ENTER para confirmar

- Se extraen las líneas automáticamente
- Se guardan como `IMG_0300_line_000.png`, etc.
- Pasa al siguiente documento

---

## ⌨️ CONTROLES

| Tecla | Acción |
|-------|--------|
| **Clic izquierdo** | Marcar separación entre líneas |
| **ENTER** | Confirmar y continuar al siguiente documento |
| **u** | Deshacer (undo) último clic |
| **r** | Reiniciar (borrar todos los clics) |
| **q** | Saltar este documento |

---

## 📋 PROCESO PASO A PASO

### Documento 1: IMG_0300.png

1. **Se abre ventana con el documento**
2. **Haces clic entre línea 1 y línea 2**
   - Aparece línea roja marcada "L1"
3. **Haces clic entre línea 2 y línea 3**
   - Aparece línea roja marcada "L2"
4. **Continúas hasta la última línea**
5. **Presionas ENTER**
   - Se extraen las líneas
   - Guardadas como: IMG_0300_line_000.png, IMG_0300_line_001.png, etc.

### Documento 2: IMG_0302.jpg

1. **Se abre automáticamente el siguiente documento**
2. **Repites el proceso**
3. **Y así con los 7 documentos**

---

## 💡 CONSEJOS

### 1. Tamaño de ventana
- Si la imagen es muy grande, se redimensiona automáticamente
- Puedes hacer zoom en la ventana si necesitas

### 2. Dónde hacer clic
```
Texto de línea 1 con escritura colonial
                                         ← AQUÍ (espacio entre líneas)
Texto de línea 2 con más escritura
```

### 3. Si te equivocas
- **Presiona 'u'** para deshacer el último clic
- **Presiona 'r'** para empezar de nuevo

### 4. Líneas muy juntas
- Haz clic lo más centrado posible en el espacio
- El sistema añade padding automáticamente (20px arriba y abajo)

### 5. Líneas con manchas
- Ignora las manchas
- Solo marca dónde termina una línea y empieza otra

---

## ⚠️ ERRORES COMUNES

### ❌ Hacer clic EN el texto
```
Línea de texto ← NO HAGAS CLIC AQUÍ
```

### ✅ Hacer clic ENTRE líneas
```
Línea de texto
              ← SÍ HAZLO AQUÍ (espacio)
Siguiente línea
```

### ❌ Saltar líneas
```
Línea 1
       ← Clic L1
Línea 2
       ← ¡NO OLVIDES ESTE!
Línea 3
```

### ✅ Marcar TODAS las separaciones
```
Línea 1
       ← Clic L1
Línea 2
       ← Clic L2
Línea 3
```

---

## 📊 EJEMPLO COMPLETO

### Documento con 5 líneas:

```
┌─────────────────────────────────────────┐
│                                         │
│  En la ciudad de Quito                  │  Línea 0
│  ═══════════════════════════════════ L1 │  ← CLIC 1
│  a los veinte días del mes              │  Línea 1
│  ═══════════════════════════════════ L2 │  ← CLIC 2
│  de marzo del año mil setecientos       │  Línea 2
│  ═══════════════════════════════════ L3 │  ← CLIC 3
│  cincuenta compareció Don Joseph        │  Línea 3
│  ═══════════════════════════════════ L4 │  ← CLIC 4
│  ante el escribano para declarar        │  Línea 4
│                                         │
└─────────────────────────────────────────┘
```

**Resultado:**
- 4 clics → 5 líneas extraídas
- Guardadas como:
  - IMG_0300_line_000.png (línea 0)
  - IMG_0300_line_001.png (línea 1)
  - IMG_0300_line_002.png (línea 2)
  - IMG_0300_line_003.png (línea 3)
  - IMG_0300_line_004.png (línea 4)

---

## 🎯 RESULTADOS ESPERADOS

### Con segmentación manual:

**Ventajas:**
✅ 100% precisión (tú decides dónde cortar)
✅ Funciona con tinta manchada
✅ Funciona con líneas irregulares
✅ Cada línea sale perfecta
✅ No se cortan letras

**Tiempo estimado:**
- 5-10 minutos por documento
- 7 documentos = 35-70 minutos total
- **Mucho mejor que transcribir mal segmentado**

---

## 🚀 DESPUÉS DE SEGMENTAR

### 1. Verifica cuántas líneas obtuviste:
```bash
ls data/custom_dataset/images/*.png | wc -l
```

### 2. Transcribe las líneas:
```bash
python3 transcribir.py
```

### 3. Aplica Data Augmentation:
```bash
python3 preprocessing/data_augmentation.py --augmentations 4
```

### 4. Entrena:
```bash
python3 run_experiments.py --dataset augmented
```

---

## ❓ PREGUNTAS FRECUENTES

### ¿Y si una línea está muy manchada?
- Marca la separación lo mejor que puedas
- La línea se extraerá con padding (20px extra arriba/abajo)
- En la transcripción, escribe lo que se alcanza a leer

### ¿Y si dos líneas están MUY juntas?
- Haz clic lo más centrado posible entre ellas
- Si es imposible separarlas, déjalas juntas (1 línea)
- Luego en la transcripción escribes todo el texto

### ¿Puedo pausar y continuar después?
- No, debes terminar todos los documentos en una sesión
- Pero son solo 7 documentos (35-70 minutos)

### ¿Puedo re-segmentar un documento?
- Sí, simplemente vuelve a ejecutar el script
- Sobrescribirá las líneas anteriores

---

## ✅ CHECKLIST

Antes de empezar:
- [ ] Cerré otras ventanas para concentrarme
- [ ] Tengo mouse o touchpad funcional
- [ ] Entiendo que debo hacer clic ENTRE líneas (no en el texto)

Durante la segmentación:
- [ ] Hago clic de arriba hacia abajo
- [ ] Marco TODAS las separaciones
- [ ] Uso 'u' si me equivoco
- [ ] Verifico las líneas rojas antes de ENTER

Después de segmentar:
- [ ] Verifico cuántas líneas obtuve
- [ ] Las líneas se ven bien (completas, sin cortes)
- [ ] Listo para transcribir

---

## 🎉 VENTAJAS DE ESTE MÉTODO

### vs Segmentación Automática:

| Criterio | Automática | Manual |
|----------|------------|--------|
| Precisión | 60-80% | 100% ✅ |
| Tiempo | 5 min | 35-70 min |
| Con manchas | ❌ Falla | ✅ Funciona |
| Líneas juntas | ❌ No separa | ✅ Tú decides |
| Resultado | Muchos errores | Perfecto ✅ |

**Para tu tesis:** Vale la pena 1 hora extra para tener dataset perfecto

---

## 🚀 ¡LISTO PARA EMPEZAR!

```bash
python3 preprocessing/manual_segmenter.py
```

**Tiempo total:** 35-70 minutos
**Resultado:** Líneas perfectamente segmentadas para tu tesis

**¡Suerte!** 🎉