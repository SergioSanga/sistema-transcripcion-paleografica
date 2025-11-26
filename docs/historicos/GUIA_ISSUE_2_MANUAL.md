# GUÍA COMPLETA - ISSUE #2: TRANSCRIPCIONES GROUND TRUTH

**Método**: Segmentación MANUAL + Transcripción manual
**Objetivo**: 50-100 líneas transcritas con alta calidad

---

## 🎯 POR QUÉ SEGMENTACIÓN MANUAL

✅ **Ventajas**:
- Control total sobre dónde cortar cada línea
- No se cortan palabras a la mitad
- Mejor manejo de líneas chuecas/inclinadas
- Mayor calidad en datos de entrenamiento
- Resultados más precisos en el modelo final

❌ **Segmentación automática**:
- Puede cortar palabras
- Problemas con líneas inclinadas
- No entiende el contexto paleográfico

---

## 📋 PROCESO COMPLETO - PASO A PASO

### **PASO 1: Segmentar Manualmente un Documento**

```bash
python segmentar_manual.py data/raw/IMG_0302.jpg
```

**Se abre una ventana con la imagen del documento**

#### **Controles del mouse**:
1. **Click izquierdo y arrastra**: Dibuja rectángulo alrededor de cada línea
2. **Suelta el mouse**: Se guarda la línea

#### **Controles del teclado**:
- **S**: Guardar todas las líneas y continuar
- **Z**: Deshacer última línea
- **R**: Resetear todo (borrar todas las líneas)
- **Q**: Salir sin guardar

#### **Cómo segmentar correctamente**:

1. Empieza desde la **primera línea** (arriba del documento)
2. Click y arrastra para crear un rectángulo que cubra **toda la línea**
3. Asegúrate de incluir:
   - ✅ La línea completa
   - ✅ Todas las palabras enteras
   - ✅ Margen superior e inferior
4. NO cortes palabras a la mitad
5. Si la línea está chueca, el rectángulo seguirá siendo horizontal (pero incluye toda la altura necesaria)
6. Continúa con la siguiente línea
7. Cuando termines todas las líneas: presiona **S**

#### **Ejemplo visual**:
```
┌─────────────────────────────────────┐
│ En la Ciudad de Lima a tres dias   │  ← Línea 1
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ del mes de junio de mil setecientos│  ← Línea 2
└─────────────────────────────────────┘
```

**Resultado**: Se crean archivos PNG + TXT vacíos

---

### **PASO 2: Transcribir las Líneas**

```bash
python transcribir_lineas.py IMG_0302
```

**Se abre una ventana con cada línea**

#### **Proceso**:
1. Ves la imagen de la línea
2. Lees el texto paleográfico
3. Escribes la transcripción en el cuadro de texto
4. Presionas **ENTER** o click **"Guardar"**
5. Automáticamente pasa a la siguiente línea

#### **Normas de transcripción**:

✅ **Respeta mayúsculas/minúsculas** del original:
```
Correcto: "En la Ciudad de Lima"
Incorrecto: "en la ciudad de lima"
```

✅ **Incluye tildes**:
```
Correcto: "días, José, están"
Incorrecto: "dias, Jose, estan"
```

✅ **Mantén puntuación**:
```
Correcto: "a tres días del mes, en la ciudad,"
```

✅ **Abreviaturas de época** (mantener como aparecen):
```
"D.n" → Don
"V.d" → Vuestra merced
"q.e" → que
```

✅ **Texto ilegible**:
```
Carácter ilegible: [?]
Palabra ilegible: [ileg.]
Texto dañado: [...]
```

---

### **PASO 3: Verificar Progreso**

```bash
python ver_progreso.py
```

**Salida**:
```
==================================================
  PROGRESO DE TRANSCRIPCIONES
==================================================

  Lineas transcritas:  15 / 50
  Lineas revisadas:    15
  Total segmentadas:   15

  [===============                                   ] 30%

  Muy bien! Ya llevas 15. Sigue asi!

==================================================
```

---

### **PASO 4: Repetir con Más Documentos**

```bash
# Documento 2
python segmentar_manual.py data/raw/IMG_0303.jpg
python transcribir_lineas.py IMG_0303

# Documento 3
python segmentar_manual.py data/raw/IMG_0304.jpg
python transcribir_lineas.py IMG_0304

# Verificar progreso
python ver_progreso.py
```

**Continúa hasta tener 50+ líneas transcritas**

---

## ⏱️ ESTIMACIÓN DE TIEMPO

| Tarea | Tiempo por documento | Líneas aprox |
|-------|---------------------|--------------|
| Segmentar manualmente | 5-10 min | 10-15 líneas |
| Transcribir líneas | 20-30 min | 10-15 líneas |
| **Total por documento** | **25-40 min** | **10-15 líneas** |

**Para 50 líneas**: 4-5 documentos × 30 min = **2-2.5 horas**

---

## 💡 TIPS PARA SEGMENTACIÓN MANUAL

### ✅ **Buenas prácticas**:

1. **Incluye margen superior e inferior**
   - No cortes muy ajustado
   - Deja espacio para letras altas (h, l, b) y bajas (g, p, q)

2. **Líneas chuecas**
   - El rectángulo será horizontal
   - Pero incluye toda la altura necesaria para que no se corte nada

3. **Palabras al borde**
   - Asegúrate de incluir la palabra completa
   - Mejor sobrar que cortar

4. **Usa ZOOM si es necesario**
   - Puedes hacer zoom con Ctrl + rueda del mouse
   - O ajustar el tamaño de la ventana

5. **Deshacer con Z**
   - Si te equivocaste, presiona Z
   - Puedes deshacer múltiples veces

### ❌ **Evita**:

1. ❌ Cortar palabras a la mitad
2. ❌ Dejar letras fuera del rectángulo
3. ❌ Rectangulos muy ajustados (sin margen)
4. ❌ Saltar líneas (ve en orden de arriba a abajo)

---

## 📊 CRITERIOS DE ACEPTACIÓN (ISSUE #2)

- [x] Mínimo 50 líneas transcritas
- [x] Cada línea tiene imagen PNG correspondiente
- [x] Cada línea tiene transcripción en archivo TXT
- [x] Transcripciones tienen >5 caracteres (no vacías)
- [x] Segmentación manual sin cortar palabras
- [x] Calidad paleográfica alta

---

## 🚀 WORKFLOW RESUMIDO

```bash
# 1. SEGMENTAR MANUALMENTE (primera vez toma ~10 min)
python segmentar_manual.py data/raw/IMG_0302.jpg

# 2. TRANSCRIBIR (toma ~30 min)
python transcribir_lineas.py IMG_0302

# 3. VERIFICAR
python ver_progreso.py

# 4. REPETIR hasta 50+ líneas
python segmentar_manual.py data/raw/IMG_0303.jpg
python transcribir_lineas.py IMG_0303
python ver_progreso.py

# 5. CUANDO LLEGUES A 50+
# ✅ ISSUE #2 COMPLETADO
```

---

## 🎯 SIGUIENTE ACCIÓN

```bash
python segmentar_manual.py data/raw/IMG_0302.jpg
```

**Instrucciones en pantalla**:
- Click y arrastra para crear rectángulos
- Presiona S cuando termines
- Luego ejecuta: `python transcribir_lineas.py IMG_0302`

---

## ❓ PROBLEMAS COMUNES

### **"La ventana no se abre"**
**Solución**: Instalar dependencias de OpenCV
```bash
pip install opencv-python
```

### **"No puedo dibujar el rectángulo"**
**Solución**: Asegúrate de mantener presionado el click izquierdo mientras arrastras

### **"Me equivoqué en una línea"**
**Solución**: Presiona Z para deshacer

### **"Quiero empezar de nuevo"**
**Solución**: Presiona R para resetear

### **"Cerré la ventana sin guardar"**
**Solución**: Ejecuta el comando de nuevo, las líneas NO se guardaron

---

## ✅ CHECKLIST DE HOY

- [ ] Limpiar archivos anteriores (ya hecho ✓)
- [ ] Segmentar manualmente IMG_0302.jpg
- [ ] Transcribir líneas de IMG_0302
- [ ] Segmentar manualmente IMG_0303.jpg
- [ ] Transcribir líneas de IMG_0303
- [ ] Segmentar manualmente IMG_0304.jpg
- [ ] Transcribir líneas de IMG_0304
- [ ] Segmentar manualmente IMG_0307.jpg (si necesitas más)
- [ ] Verificar: `python ver_progreso.py` muestra 50+
- [ ] ✅ ISSUE #2 COMPLETADO

---

**¡Empecemos ahora!** 🚀

```bash
python segmentar_manual.py data/raw/IMG_0302.jpg
```