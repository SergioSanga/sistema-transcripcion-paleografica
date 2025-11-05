# 📝 Guía de Transcripción - Tus Documentos Coloniales

## ✅ COMPLETADO: Segmentación

He segmentado tus documentos en **269 líneas individuales**.

```
📁 data/custom_dataset/
   📁 images/              ← 269 imágenes de líneas (PNG)
   📁 transcriptions/      ← 269 archivos de texto (TXT vacíos)
```

---

## 🎯 TU TRABAJO: Transcribir las Líneas

### Opción 1: Herramienta Interactiva (RECOMENDADA) ⭐

**Ejecuta:**
```bash
python3 transcribe_tool.py
```

**Qué hace:**
1. Te muestra cada imagen de línea
2. Tú escribes el texto que ves
3. Se guarda automáticamente
4. Puedes pausar y continuar después

**Controles:**
- Escribir texto + ENTER = Guardar y siguiente
- `s` + ENTER = Saltar esta línea
- `p` + ENTER = Volver a la anterior
- `q` + ENTER = Guardar y salir

### Opción 2: Manual (Más tedioso)

1. Abre la imagen: `data/custom_dataset/images/IMG_0300_line_000.png`
2. Lee el texto manuscrito
3. Abre el archivo: `data/custom_dataset/transcriptions/IMG_0300_line_000.txt`
4. Escribe el texto exacto
5. Guarda el archivo
6. Repite para cada línea

---

## 📋 Reglas de Transcripción

### ✅ HACER:

1. **Transcribir exactamente lo que ves**
   ```
   Imagen: "En la ciudad de Quito"
   TXT:    En la ciudad de Quito
   ```

2. **Respetar mayúsculas y minúsculas**
   ```
   Correcto:   Don Joseph de Miranda
   Incorrecto: don joseph de miranda
   ```

3. **Incluir puntuación original**
   ```
   Correcto:   certifico, que el presente...
   Incorrecto: certifico que el presente
   ```

4. **Abreviaturas como aparecen**
   ```
   Si dice "D." escribe: D.
   Si dice "Sr." escribe: Sr.
   ```

5. **Caracteres especiales históricos**
   - ſ (s larga) → transcribe como "s"
   - ñ → ñ
   - Acentos → mantener si están

### ❌ NO HACER:

1. ❌ NO corrijas ortografía histórica
   ```
   Si dice "hazienda" NO cambies a "hacienda"
   Si dice "rrey" NO cambies a "rey"
   ```

2. ❌ NO añadas puntuación que no existe

3. ❌ NO interpretes, transcribe literalmente

4. ❌ NO dejes líneas en blanco (si no puedes leer, escribe: [ilegible])

---

## 💡 Consejos Prácticos

### Para Escritura Difícil:

1. **Zoom in**: Amplía la imagen para ver mejor
2. **Compara con líneas cercanas**: Misma página, misma mano
3. **Contexto**: ¿Tiene sentido en el contexto?
4. **Consulta paleografía**: Si necesitas ayuda con letras antiguas

### Si no puedes leer algo:

```
Transcripción parcial: En la ciudad de [ilegible] a veinte dias
```

### Líneas muy largas (>50 caracteres):

Si una línea tiene más de 50 caracteres, **transcríbela completa de todos modos**. Yo filtraré después si es necesario.

---

## 📊 ¿Cuántas Líneas Transcribir?

**Mínimo para entrenar:** 50 líneas
**Recomendado:** 100 líneas
**Óptimo:** 200+ líneas

### Distribución Sugerida:

- **Primera sesión (2-3 horas)**: 50 líneas
  - Entrenaremos con estas para ver resultados iniciales

- **Segunda sesión (2-3 horas)**: 50 líneas más
  - Total 100 líneas = Buen dataset para tesis

- **Opcional (5-10 horas)**: Resto hasta 200
  - Mejores resultados finales

---

## 🚀 Flujo de Trabajo

### DÍA 1:
1. ✅ YO: Segmenté tus documentos (HECHO)
2. 📝 TÚ: Transcribes 50 líneas (~2-3 horas)
3. 🤖 YO: Entreno modelo con tus 50 líneas (~2 horas)
4. 📊 VEMOS: Primeros resultados

### DÍA 2-3:
5. 📝 TÚ: Transcribes 50 líneas más (~2-3 horas)
6. 🤖 YO: Re-entreno con 100 líneas totales
7. ✅ TENEMOS: Sistema funcional para tesis

### OPCIONAL (Días 4-7):
8. 📝 TÚ: Transcribes más líneas (hasta 200)
9. 🤖 YO: Modelo final optimizado
10. 🎓 TESIS: Resultados finales publicables

---

## 📁 Estructura de Archivos

```
data/custom_dataset/
├── images/
│   ├── IMG_0300_line_000.png          ← Abres esto
│   ├── IMG_0300_line_001.png
│   ├── IMG_0300_line_002.png
│   └── ...
└── transcriptions/
    ├── IMG_0300_line_000.txt          ← Escribes aquí
    ├── IMG_0300_line_001.txt
    ├── IMG_0300_line_002.txt
    └── ...
```

**IMPORTANTE:** El nombre del .txt debe ser **idéntico** al .png (solo cambia la extensión)

---

## ✅ Verificar Progreso

**Ver cuántas has transcrito:**
```bash
# Contar archivos no vacíos
find data/custom_dataset/transcriptions/ -name "*.txt" ! -empty | wc -l
```

**Ver tu progreso:**
```bash
python3 transcribe_tool.py
# Opción 2: Ver todas las transcripciones
```

---

## 🆘 Ayuda

**Si tienes dudas:**
1. No te preocupes por errores menores
2. Haz tu mejor esfuerzo leyendo
3. Si algo es totalmente ilegible: [ilegible]
4. La consistencia es más importante que la perfección

**Tiempo estimado por línea:** 2-5 minutos
- Líneas fáciles: 1-2 min
- Líneas difíciles: 5-10 min
- Promedio: 3 min/línea

**50 líneas = ~2.5 horas de trabajo**

---

## 🎯 Siguiente Paso

**EMPIEZA AHORA:**

```bash
cd /home/university/Desktop/tesis-transcripcion
python3 transcribe_tool.py
```

¡Cuando termines las primeras 50 líneas, avísame para entrenar el modelo!

---

**¡Éxito con la transcripción!** 📝✨
