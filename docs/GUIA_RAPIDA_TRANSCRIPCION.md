# 🚀 GUÍA RÁPIDA - Empezar a Transcribir AHORA

## ✅ Estado Actual
- **Documentos disponibles**: 6 imágenes en data/raw/
- **Líneas segmentadas**: 25 líneas listas
- **Transcripciones completas**: 1/25
- **NECESITAS**: 49 líneas más (mínimo 50 total)

---

## 📝 OPCIÓN 1: Usar la Interfaz Gráfica (RECOMENDADO)

### Paso 1: Abrir la aplicación
```bash
cd C:\Users\SERGIO\OneDrive\Escritorio\tesis\sistema-transcripcion-paleografica-1
python ejecutar_interfaz.py
```

### Paso 2: Cargar documento
1. Click **"+ CARGAR DOCUMENTO"**
2. Seleccionar `data/raw/IMG_0302.jpg`
3. Click **"Abrir"**

### Paso 3: Segmentar líneas
1. Seleccionar el documento en la lista izquierda
2. Click **"✂️ SEGMENTAR"**
3. Esperar mensaje: "✅ Se segmentaron X líneas"

### Paso 4: Transcribir
Para cada línea:
1. Click en la línea en lista derecha (ejemplo: "⏳ Línea 1")
2. Ver la imagen de la línea
3. Escribir la transcripción en el editor de texto
4. Click **"💾 GUARDAR"**
5. Click **"✔️ MARCAR REVISADO"**
6. Pasar a la siguiente línea

### Ventajas de la interfaz:
- ✅ Guardado automático en base de datos
- ✅ Progreso persistente (puedes pausar y continuar)
- ✅ Estadísticas en tiempo real
- ✅ Vista previa de cada línea

---

## 📝 OPCIÓN 2: Transcripción Manual (Más Rápido)

Si prefieres escribir directamente en archivos de texto:

### Ver qué archivos necesitan transcripción:
```bash
cd C:\Users\SERGIO\OneDrive\Escritorio\tesis\sistema-transcripcion-paleografica-1\data\custom_dataset
dir transcriptions\*.txt
```

### Editar cada archivo:
Abre cada archivo `.txt` y escribe la transcripción:
- `transcriptions/IMG_0302_line_001.txt`
- `transcriptions/IMG_0302_line_002.txt`
- etc.

### Ver la imagen correspondiente:
Las imágenes están en: `lines/IMG_0302_line_001.png`

**IMPORTANTE**: Asegúrate de que cada archivo `.txt` tenga al menos 3 caracteres de contenido real.

---

## 📋 Normas de Transcripción

### Reglas generales:
1. **Mantén minúsculas** excepto nombres propios
2. **Respeta la puntuación** original del documento
3. **Mantén abreviaturas** de la época tal como aparecen
4. **Usa acentos** (á, é, í, ó, ú) cuando corresponda

### Caracteres especiales paleográficos:
- `ñ` → eñe
- `á, é, í, ó, ú` → vocales con tilde
- `ü` → u con diéresis
- `, . ; :` → puntuación

### Para texto difícil de leer:
- Carácter ilegible: `[?]`
- Palabra ilegible: `[ileg.]`
- Texto faltante: `[...]`

### Ejemplo de transcripción:
```
En la ciudad de Lima, a veinte y tres dias del mes de junio
de mil setecientos y ochenta y dos años, ante mi el escribano
```

---

## ⏱️ Velocidad Estimada

- **Líneas cortas**: 2-3 minutos/línea
- **Líneas largas**: 4-5 minutos/línea
- **Promedio**: 3-4 minutos/línea

**Para 50 líneas**: 2.5 - 3.5 horas de trabajo

---

## 📊 Verificar tu Progreso

```bash
cd C:\Users\SERGIO\OneDrive\Escritorio\tesis\sistema-transcripcion-paleografica-1
python -c "import os; txt_files = [f for f in os.listdir('data/custom_dataset/transcriptions') if f.endswith('.txt')]; non_empty = [f for f in txt_files if os.path.getsize(f'data/custom_dataset/transcriptions/{f}') > 3]; print(f'Progreso: {len(non_empty)}/{len(txt_files)} transcripciones completas'); print(f'Te faltan: {max(0, 50-len(non_empty))} para llegar al mínimo')"
```

---

## ✅ Cuando Completes 50 Transcripciones

### Verificar que todo está bien:
```bash
python -c "import os; txt_files = [f for f in os.listdir('data/custom_dataset/transcriptions') if f.endswith('.txt')]; non_empty = [f for f in txt_files if os.path.getsize(f'data/custom_dataset/transcriptions/{f}') > 3]; print(f'✅ Listo para entrenar!' if len(non_empty) >= 50 else f'❌ Faltan {50-len(non_empty)} transcripciones'); print(f'Total: {len(non_empty)}/50')"
```

### Entrenar el modelo:
```bash
python train_custom_document.py
```

Esto tardará 3-5 horas en CPU (se ejecuta automáticamente).

---

## 💡 TIPS para Transcribir Rápido

1. **Usa la interfaz gráfica** - es más cómoda y segura
2. **Trabaja en bloques** - 15 líneas, toma un break de 15 min
3. **No te obsesiones** con la perfección en la primera pasada
4. **Marca como revisado** solo cuando estés seguro
5. **Guarda frecuentemente** (Ctrl+S en la interfaz)

---

## 🎯 META DE HOY

**Mínimo aceptable**: 50 líneas transcritas
**Ideal**: 75-100 líneas transcritas

Tiempo estimado: **3-6 horas** (con breaks incluidos)

---

## 🚀 ¡EMPIEZA AHORA!

```bash
python ejecutar_interfaz.py
```

**¡Tú puedes! 💪**

La parte difícil (código, arquitectura, segmentación) ya está hecha.
Solo falta tu trabajo manual de transcripción, y después el modelo hace el resto.