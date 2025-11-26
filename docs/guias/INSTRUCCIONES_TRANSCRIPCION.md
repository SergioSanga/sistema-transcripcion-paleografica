# 📝 GUÍA RÁPIDA: TRANSCRIPCIÓN ASISTIDA CON IA

## 🎯 TU SITUACIÓN ACTUAL

- ✅ Ya tienes: **25 líneas transcritas**
- 🎯 Meta mínima: **50 líneas** (te faltan 25)
- 🌟 Meta ideal: **100 líneas** (te faltan 75)

---

## 🚀 OPCIÓN 1: CON TESSERACT OCR (Recomendado - 60% más rápido)

### Paso 1: Instalar Tesseract (5 minutos)

**En Windows:**

1. Descarga el instalador:
   - https://github.com/UB-Mannheim/tesseract/wiki
   - Busca la versión más reciente para Windows (tesseract-ocr-w64-setup-v5.x.x.exe)

2. Instala con estas opciones:
   - ✅ Marca "Spanish language data" en el instalador
   - ✅ Deja la ruta por defecto: `C:\Program Files\Tesseract-OCR`

3. Verifica instalación:
```bash
tesseract --version
```

### Paso 2: Transcribir con IA

```bash
python transcribir_rapido.py
```

**Cómo funciona:**

1. El script abre cada imagen
2. Tesseract OCR lee el texto automáticamente
3. Te muestra: `🤖 OCR sugiere: "texto detectado"`
4. Tú decides:
   - Si es correcto → presiona ENTER (¡rápido!)
   - Si tiene errores → escribes la corrección
   - Si no detectó nada → escribes el texto completo

**Ventajas:**
- 60-70% más rápido que transcribir todo
- Para manuscritos coloniales, OCR acierta ~40-60%
- Solo corriges errores, no escribes todo

**Tiempo estimado:**
- 25 líneas más (mínimo) → ~30-45 minutos
- 75 líneas más (ideal) → ~2-3 horas

---

## 🚀 OPCIÓN 2: SIN OCR (Manual - más lento)

Si no quieres instalar Tesseract, puedes usar el mismo script:

```bash
python transcribir_rapido.py
```

El script detectará que no hay OCR y te dejará escribir directamente.

**Tiempo estimado:**
- 25 líneas más → ~1-1.5 horas
- 75 líneas más → ~4-5 horas

---

## 💡 CONSEJOS PARA TRANSCRIBIR RÁPIDO

### 1. **Trabaja en bloques**
- Sesión 1: 10-15 líneas (~30 min)
- Descanso
- Sesión 2: 10-15 líneas (~30 min)
- Etc.

### 2. **El OCR comete errores típicos:**
- Confunde `ſ` (s larga) con `f`
- Confunde `q̃` (q con tilde) con `q`
- Lee `~` como `-` o no lo detecta

### 3. **Caracteres especiales coloniales:**
Si ves estos símbolos en el manuscrito, escríbelos así:
- Tilde nasal (~): usa `ñ` → ejemplo: `señor` (no `señor`)
- S larga (ſ): usa `s` normal → ejemplo: `casa` (no `caſa`)
- Abreviaturas: escribe completas → `q̃` = `que`

### 4. **Líneas difíciles:**
- Si no estás seguro, escribe lo mejor que puedas
- Es mejor tener algo aproximado que saltar la línea
- El modelo aprende incluso con pequeños errores

---

## 📊 MONITOREANDO TU PROGRESO

El script te muestra en tiempo real:

```
📊 ESTADO ACTUAL:
   ✅ Ya transcritas: 25
   ⏳ Pendientes: 244
   📈 Progreso: 9.3%

💡 META MÍNIMA: 50 líneas (faltan 25)
💡 META IDEAL: 100 líneas (faltan 75)
```

Al terminar cada sesión:
```
📊 RESUMEN DE LA SESIÓN
   ✅ TOTAL ACUMULADO: 50/269 líneas
   📈 Progreso global: 18.6%

🎯 PROGRESO HACIA METAS:
   ✅ META MÍNIMA alcanzada: 50/50 líneas
   🚀 ¡Listo para entrenar!
```

---

## ⚡ ATAJOS DEL TECLADO

Mientras transcribes:
- **ENTER** → Acepta el OCR tal como está
- **s** → Salta esta línea (vuelves después)
- **q** → Guarda y sale (puedes continuar luego)

---

## 🎯 DESPUÉS DE TRANSCRIBIR 50 LÍNEAS

Una vez alcances 50 líneas transcritas:

```bash
python train_custom_document.py
```

Esto entrenará tu modelo con tus datos reales.

**Resultado esperado:**
- Con 50 líneas: CER ~15-20%
- Con 100 líneas: **CER < 10%** ✅ (objetivo de tesis)

---

## ❓ PREGUNTAS FRECUENTES

### ¿Qué pasa si me equivoco?

No pasa nada. El script crea archivos `.txt` individuales. Si te equivocas:
1. Ve a `data/custom_dataset/transcriptions/`
2. Abre el archivo `.txt` correspondiente
3. Corrígelo manualmente
4. Guarda

### ¿Puedo parar y continuar después?

¡Sí! El script:
- Guarda cada transcripción inmediatamente
- Salta las líneas ya transcritas
- Puedes salir con 'q' y continuar después

### ¿Debo transcribir TODAS las 269 líneas?

No. Con 50-100 líneas es suficiente para entrenar un buen modelo.

**Progresión realista:**
- 50 líneas → modelo funcional (CER ~15-20%)
- 75 líneas → modelo bueno (CER ~12-15%)
- 100 líneas → modelo excelente (CER < 10%) ✅
- 150+ líneas → modelo óptimo (CER < 5%)

---

## 🚨 ERRORES COMUNES

### "Tesseract not found"
→ No instalaste Tesseract o no está en PATH
→ Solución: Reinstala desde https://github.com/UB-Mannheim/tesseract/wiki

### "No se encontraron imágenes"
→ No hay imágenes en `data/custom_dataset/images/`
→ Verifica que las 25 líneas segmentadas estén ahí

### OCR da resultados raros
→ Es normal con manuscritos antiguos
→ Por eso corriges manualmente

---

## 📈 PROGRESIÓN SUGERIDA

### Hoy (30-45 minutos)
- ✅ Instalar Tesseract OCR
- ✅ Probar el script con 5-10 líneas
- ✅ Familiarizarte con el flujo

### Mañana (1-2 horas)
- 🎯 Transcribir hasta 50 líneas totales
- 🎯 Entrenar primer modelo
- 🎯 Ver resultados iniciales

### Esta semana (2-4 horas más)
- 🌟 Transcribir hasta 75-100 líneas
- 🌟 Re-entrenar con más datos
- 🌟 Alcanzar CER < 10%

---

## ✅ CHECKLIST PARA MAÑANA

- [ ] Instalar Tesseract OCR (5 min)
- [ ] Verificar instalación: `tesseract --version`
- [ ] Ejecutar: `python transcribir_rapido.py`
- [ ] Transcribir al menos 25 líneas más (45-60 min)
- [ ] Verificar progreso: 50/269 líneas ✅
- [ ] Entrenar modelo: `python train_custom_document.py`

---

## 🆘 SI NECESITAS AYUDA

1. Verifica que estés en la carpeta correcta:
```bash
cd c:\Users\SERGIO\OneDrive\Escritorio\tesis\sistema-transcripcion-paleografica-1
```

2. Verifica que existan las imágenes:
```bash
dir data\custom_dataset\images
```

3. Ejecuta el script:
```bash
python transcribir_rapido.py
```

---

**¡Ánimo! Ya tienes 25 líneas hechas (25% del camino). Solo te faltan 25 más para tener un modelo funcional.**

🚀 La IA va a hacer el trabajo pesado. Tú solo corriges.
