# 🖊️ CÓMO TRANSCRIBIR TUS DOCUMENTOS

**Última actualización:** 2025-11-04

---

## 🚀 INICIO RÁPIDO

```bash
python3 transcribe.py
```

**Selecciona opción 1** (Transcribir líneas pendientes)

---

## 📖 ¿CÓMO FUNCIONA?

### 1. La herramienta muestra información de la línea
```
======================================================================
📄 Línea 1/143
📁 Archivo: IMG_0300_line_000.png
======================================================================
   ⏳ Sin transcribir
   📐 Dimensiones: 512x64 px

   Abriendo imagen...
   🖼️  Imagen abierta en visor (eog)
   💡 La imagen quedará abierta mientras transcribes
   💡 Cierra la imagen cuando termines esta línea
```

### 2. Se abre automáticamente la imagen en eog
- La ventana de la imagen permanece ABIERTA
- Puedes verla mientras escribes
- Usa la ventana de la imagen como referencia

### 3. Escribe la transcripción EXACTA
```
----------------------------------------------------------------------
Transcripción: [escribe aquí el texto que ves en la imagen]
```

### 4. La transcripción se guarda automáticamente
```
✅ Guardada: 'tu transcripción'
```

### 5. La imagen se cierra y pasa a la siguiente línea

---

## ⌨️ COMANDOS DISPONIBLES

Durante la transcripción puedes usar:

| Comando | Acción |
|---------|--------|
| `q` | Salir y guardar progreso |
| `s` | Saltar esta línea (dejar para después) |
| `p` | Volver a la línea anterior |
| `ver` | Abrir la imagen nuevamente |
| `ENTER` | Si ya hay transcripción, mantenerla |

---

## ✅ REGLAS DE TRANSCRIPCIÓN

### LO QUE DEBES HACER:

1. **Transcribe EXACTAMENTE como aparece:**
   ```
   Si dice: "En la Ciudad de Quito..."
   Escribe: "En la Ciudad de Quito..."
   ```

2. **Mantén mayúsculas y minúsculas originales:**
   ```
   Si dice: "Don Joseph de la Cruz"
   Escribe: "Don Joseph de la Cruz"
   (NO cambies a "don joseph de la cruz")
   ```

3. **Incluye toda la puntuación original:**
   ```
   Si dice: "En el año de 1750, se presentó..."
   Escribe: "En el año de 1750, se presentó..."
   ```

4. **Respeta abreviaturas coloniales:**
   ```
   Si dice: "q.e" (que)
   Escribe: "q.e"
   (NO expandas a "que")
   ```

5. **Mantén ortografía histórica:**
   ```
   Si dice: "dixo" (antiguo español)
   Escribe: "dixo"
   (NO corrijas a "dijo")
   ```

### LO QUE NO DEBES HACER:

❌ NO corrijas ortografía
❌ NO modernices el texto
❌ NO interpretes abreviaturas
❌ NO agregues puntuación que no existe
❌ NO cambies mayúsculas/minúsculas

---

## 🎯 OBJETIVOS DE TRANSCRIPCIÓN

### Mínimo para empezar:
- **50 líneas** = Puedes entrenar el modelo inicial
- Tiempo estimado: 2-3 horas

### Recomendado:
- **100 líneas** = Buen modelo, CER < 10% probable
- Tiempo estimado: 5-8 horas

### Completo (óptimo):
- **143 líneas** = Modelo óptimo para tu corpus
- Tiempo estimado: 7-12 horas

**💡 Tip:** No tienes que hacerlo todo de una vez. Puedes:
- Transcribir 20-30 líneas por sesión
- Salir con `q` (se guarda automáticamente)
- Retomar después ejecutando nuevamente `python3 transcribe.py`

---

## 📊 VERIFICAR PROGRESO

En cualquier momento, verifica cuántas líneas llevas:

```bash
python3 verify_transcriptions.py
```

Verás algo como:
```
======================================================================
🔍 VERIFICACIÓN DE TRANSCRIPCIONES
======================================================================

📊 Estadísticas:
   Imágenes encontradas:        143
   Transcripciones encontradas: 143
   Coincidencias:               143

📝 Verificando contenido...
   ✅ Con contenido:  25
   ⚠️  Vacías:        118

======================================================================
📊 RESUMEN:
   Total líneas:           143
   Transcritas (válidas):  25 (17.5%)
   Pendientes:             118 (82.5%)
======================================================================

⏳ En progreso...
   Tienes 25 transcripciones
   Faltan 25 para el mínimo recomendado (50)
```

---

## 🛠️ SOLUCIÓN DE PROBLEMAS

### La imagen no se abre automáticamente

**Solución 1:** Abre manualmente
- La herramienta muestra la ruta completa
- Abre el archivo desde tu explorador de archivos

**Solución 2:** Usa comando 'ver'
- Si la imagen se cerró, escribe `ver` para abrirla nuevamente

**Solución 3:** Verifica que eog esté instalado
```bash
which eog
# Debería mostrar: /usr/bin/eog
```

Si no está instalado:
```bash
sudo apt install eog
```

### La imagen se cierra muy rápido

- Esto es normal si presionas ENTER sin transcribir
- La herramienta cierra la imagen antes de pasar a la siguiente
- Si necesitas ver la imagen nuevamente, usa comando `ver`

### Cometí un error en la transcripción anterior

Usa el comando `p` para volver a la línea anterior:
```
Transcripción: p
⬅️  Volviendo a línea anterior...
```

### Quiero saltar líneas difíciles

Usa el comando `s` para saltar:
```
Transcripción: s
⏭️  Línea saltada
```

Podrás volver a ellas después eligiendo opción 2 (Transcribir desde el inicio).

---

## 📁 ESTRUCTURA DE ARCHIVOS

### Imágenes segmentadas:
```
data/custom_dataset/images/
├── IMG_0300_line_000.png  ← Imagen de la línea
├── IMG_0300_line_001.png
├── IMG_0300_line_002.png
...
```

### Transcripciones (se crean automáticamente):
```
data/custom_dataset/transcriptions/
├── IMG_0300_line_000.txt  ← Tu transcripción
├── IMG_0300_line_001.txt
├── IMG_0300_line_002.txt
...
```

**Cada archivo .txt contiene:**
```
texto exacto que transcribiste de la imagen correspondiente
```

---

## 🎯 DESPUÉS DE TRANSCRIBIR

### Cuando tengas 50+ líneas transcritas:

1. **Verifica tus transcripciones:**
   ```bash
   python3 verify_transcriptions.py
   ```

2. **Revisa algunas manualmente:**
   ```bash
   python3 transcribe.py
   # Selecciona opción 3: Ver últimas transcripciones
   ```

3. **Entrena el modelo:**
   ```bash
   python3 run_experiments.py
   ```

4. **Espera resultados** (varias horas en CPU)

5. **Verifica que CER < 10%** ✅

---

## 💡 CONSEJOS PARA TRANSCRIBIR MÁS RÁPIDO

1. **Ambiente de trabajo:**
   - Coloca las ventanas lado a lado (terminal + imagen)
   - Usa pantalla completa para ver mejor las imágenes
   - Buena iluminación

2. **Técnica:**
   - Lee la línea completa antes de empezar
   - Transcribe frase por frase (no letra por letra)
   - Si una palabra es ilegible, intenta por contexto
   - Si definitivamente no se lee, usa `[ilegible]`

3. **Organización:**
   - Haz sesiones de 20-30 líneas
   - Toma descansos cada hora
   - Lleva un registro mental del progreso

4. **Velocidad:**
   - Primeras 10 líneas: lentas (aprendiendo)
   - Líneas 10-30: velocidad normal
   - Líneas 30+: mucho más rápido (ya dominas la caligrafía)

---

## ✅ CHECKLIST ANTES DE ENTRENAR

- [ ] Mínimo 50 líneas transcritas
- [ ] Verificado con `python3 verify_transcriptions.py`
- [ ] Revisadas algunas transcripciones (sin errores obvios)
- [ ] Listo para ejecutar `python3 run_experiments.py`

---

## 📞 AYUDA

Si tienes problemas:

1. **Verifica el estado:**
   ```bash
   python3 verify_transcriptions.py
   ```

2. **Revisa la documentación:**
   - [DATASET_VERIFICADO.md](DATASET_VERIFICADO.md)
   - [RESUMEN_ISSUES.md](RESUMEN_ISSUES.md)

3. **Archivos útiles:**
   - `transcribe.py` - Herramienta principal
   - `verify_transcriptions.py` - Verificar progreso

---

**¡Suerte con las transcripciones! 🎉**

Una vez tengas 50+ líneas, estarás listo para entrenar tu modelo y alcanzar el CER < 10% que necesitas para tu tesis.
