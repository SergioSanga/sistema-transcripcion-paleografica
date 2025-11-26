# 🖥️ Guía de Uso - Interfaz de Escritorio

Guía completa para usar la aplicación de escritorio del Sistema de Transcripción Paleográfica.

---

## 📋 Tabla de Contenidos

1. [Instalación](#instalación)
2. [Inicio Rápido](#inicio-rápido)
3. [Funcionalidades](#funcionalidades)
4. [Flujo de Trabajo](#flujo-de-trabajo)
5. [Solución de Problemas](#solución-de-problemas)

---

## 🔧 Instalación

### Requisitos Previos

- **Python 3.8+** instalado
- **Windows 10/11** (la interfaz está optimizada para Windows)

### Paso 1: Instalar dependencias

Abre una terminal en el directorio del proyecto y ejecuta:

```bash
pip install -r requirements.txt
```

### Paso 2 (Opcional): Para soporte de PDF

Si quieres cargar archivos PDF, necesitas instalar **Poppler**:

1. Descarga Poppler para Windows desde:
   https://github.com/oschwartz10612/poppler-windows/releases

2. Extrae el archivo ZIP y agrega la carpeta `bin` al PATH de Windows

3. Verifica la instalación:
   ```bash
   pdfinfo -v
   ```

---

## 🚀 Inicio Rápido

### Ejecutar la aplicación

Desde el directorio raíz del proyecto:

```bash
python ejecutar_interfaz.py
```

La interfaz gráfica se abrirá automáticamente.

---

## 📱 Funcionalidades

### 1️⃣ Panel de Documentos (Izquierda)

**Cargar Documento:**
- Clic en "📂 Cargar Documento"
- Selecciona un archivo JPG, PNG o PDF
- El documento aparecerá en la lista

**Actualizar Lista:**
- Clic en "🔄 Actualizar" para refrescar la lista de documentos

### 2️⃣ Panel de Visualización (Centro)

**Ver Documento:**
- Selecciona un documento de la lista
- La imagen se mostrará en el visor central

**Controles de Zoom:**
- `Zoom +` - Aumentar el zoom
- `Zoom -` - Disminuir el zoom
- `Reset` - Restablecer zoom original

**Segmentar:**
- Clic en "🔪 Segmentar Líneas"
- El sistema detectará y extraerá líneas automáticamente
- Las líneas aparecerán en el panel derecho

**Transcribir:**
- Clic en "🤖 Transcribir con IA"
- El modelo CNN-LSTM-CTC transcribirá todas las líneas
- Las transcripciones se guardarán automáticamente

### 3️⃣ Panel de Transcripción (Derecha)

**Lista de Líneas:**
- Muestra todas las líneas segmentadas del documento
- ✔️ = Línea revisada
- ⏳ = Pendiente de revisión
- (XX%) = Confianza de la transcripción IA

**Editar Transcripción:**
1. Selecciona una línea de la lista
2. Edita el texto en el área de transcripción
3. Clic en "💾 Guardar" para confirmar cambios

**Marcar como Revisada:**
- Selecciona una línea
- Clic en "✔️ Marcar Revisado" para confirmar que la transcripción es correcta

**Exportar Resultados:**
- Clic en "📤 Exportar"
- Selecciona ubicación para guardar el archivo .txt
- Se exportarán todas las transcripciones del documento

### 4️⃣ Panel de Estadísticas (Abajo)

Muestra métricas en tiempo real:
- **Documentos:** Total de documentos cargados
- **Líneas totales:** Total de líneas segmentadas
- **Transcritas:** Líneas con transcripción
- **Revisadas:** Líneas verificadas manualmente
- **CER promedio:** Character Error Rate estimado

---

## 🔄 Flujo de Trabajo

### Workflow Completo

```
1. CARGAR DOCUMENTO
   ↓
   📂 Cargar Documento → Seleccionar JPG/PNG/PDF

2. SEGMENTAR
   ↓
   🔪 Segmentar Líneas → Sistema detecta líneas automáticamente

3. TRANSCRIBIR
   ↓
   🤖 Transcribir con IA → Modelo genera transcripciones

4. REVISAR Y CORREGIR
   ↓
   Seleccionar línea → Editar texto → 💾 Guardar → ✔️ Marcar Revisado

5. EXPORTAR
   ↓
   📤 Exportar → Guardar archivo .txt
```

### Ejemplo Práctico

**Caso: Transcribir un manuscrito colonial**

1. **Cargar documento:**
   ```
   Clic en "📂 Cargar Documento"
   → Seleccionar "documento_001.jpg"
   → ✅ Documento cargado
   ```

2. **Segmentar:**
   ```
   Seleccionar documento de la lista
   → Clic en "🔪 Segmentar Líneas"
   → ✅ 45 líneas detectadas
   ```

3. **Transcribir con IA:**
   ```
   Clic en "🤖 Transcribir con IA"
   → Esperar procesamiento (1-2 min)
   → ✅ 45 líneas transcritas
   ```

4. **Revisar transcripciones:**
   ```
   Seleccionar "Línea 1" de la lista
   → Revisar texto en panel derecho
   → Corregir si es necesario
   → Clic en "💾 Guardar"
   → Clic en "✔️ Marcar Revisado"
   → Repetir para cada línea
   ```

5. **Exportar resultados:**
   ```
   Clic en "📤 Exportar"
   → Guardar como "documento_001_transcrito.txt"
   → ✅ Archivo guardado
   ```

---

## 🐛 Solución de Problemas

### Problema: "No se detectaron líneas en el documento"

**Causas posibles:**
- Imagen de baja calidad
- Contraste insuficiente
- Documento sin texto visible

**Soluciones:**
1. Mejorar calidad de la imagen (escanear a mayor resolución)
2. Ajustar contraste/brillo antes de cargar
3. Verificar que la imagen contenga texto legible

---

### Problema: "Error al cargar PDF"

**Causas:**
- Poppler no está instalado
- PDF corrupto o protegido

**Soluciones:**
1. Instalar Poppler (ver [Instalación](#instalación))
2. Verificar que el PDF no esté protegido
3. Convertir PDF a JPG manualmente si es necesario

---

### Problema: "El modelo de transcripción no está disponible"

**Causas:**
- TensorFlow no instalado
- Modelo no entrenado

**Soluciones:**
1. Instalar TensorFlow:
   ```bash
   pip install tensorflow
   ```

2. Entrenar el modelo primero:
   ```bash
   python train_custom_document.py
   ```

3. O usar modo manual (sin IA):
   - Segmentar líneas
   - Transcribir manualmente cada línea
   - No usar el botón "🤖 Transcribir con IA"

---

### Problema: "La interfaz se congela durante la transcripción"

**Normal:** El procesamiento con IA puede tardar varios minutos dependiendo del número de líneas.

**Soluciones:**
- Esperar pacientemente (1-2 min por cada 50 líneas)
- No cerrar la aplicación durante el proceso
- Verificar en la barra de estado el progreso

---

## 💡 Consejos y Trucos

### 📸 Mejores Prácticas para Imágenes

1. **Resolución:** Mínimo 300 DPI para escaneados
2. **Formato:** JPG o PNG (mejor calidad)
3. **Contraste:** Texto oscuro sobre fondo claro
4. **Recorte:** Eliminar márgenes excesivos
5. **Orientación:** Documento derecho (no inclinado)

### ⚡ Acelerar el Proceso

1. **Segmentar primero todos los documentos**
2. **Transcribir en lote** (usar botón de IA en cada documento)
3. **Revisar al final** (todas las transcripciones juntas)
4. **Usar atajos de teclado** (Enter para guardar, etc.)

### 🎯 Calidad de Transcripciones

- **Alta confianza (>80%):** Probablemente correcta, revisar rápido
- **Media confianza (50-80%):** Revisar con cuidado
- **Baja confianza (<50%):** Requiere corrección manual

### 💾 Respaldo de Datos

La base de datos se guarda en:
```
interfaz/database/transcripciones.db
```

**Hacer backup regularmente:**
```bash
cp interfaz/database/transcripciones.db backup_transcripciones.db
```

---

## 📚 Recursos Adicionales

- **Entrenamiento del modelo:** [GUIA_ENTRENAMIENTO_COLAB.md](GUIA_ENTRENAMIENTO_COLAB.md)
- **Transcripción manual:** [INSTRUCCIONES_TRANSCRIPCION.md](INSTRUCCIONES_TRANSCRIPCION.md)
- **Estado del proyecto:** [../proyecto/RESUMEN_PROYECTO_ACTUALIZADO.md](../proyecto/RESUMEN_PROYECTO_ACTUALIZADO.md)

---

## 🆘 Ayuda

Si encuentras problemas no cubiertos en esta guía:

1. Revisa la [documentación del proyecto](../../README.md)
2. Verifica los [issues conocidos](../issues/)
3. Contacta al equipo de desarrollo

---

**Última actualización:** Noviembre 10, 2025
**Versión de la interfaz:** 1.0.0
