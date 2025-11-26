# 📊 Guía Completa: Sistema de Base de Datos

## Sistema de Base de Datos SQLite para Transcripciones

Tu proyecto **YA TIENE** un sistema completo de base de datos implementado que almacena automáticamente todo lo que transcribes.

---

## 🗄️ Ubicación de la Base de Datos

**Archivo principal:**
```
interfaz/database/transcripciones.db
```

**Gestor de base de datos:**
```
interfaz/database/db_manager.py
```

---

## 📐 Estructura de la Base de Datos

La base de datos tiene **4 tablas** que guardan toda la información:

### 1. **Tabla `documentos`** - Información de cada documento escaneado

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | INTEGER | ID único del documento |
| `nombre_archivo` | TEXT | Nombre del archivo (ej: "IMG_0302.jpg") |
| `ruta_original` | TEXT | Ruta completa donde está guardado |
| `tipo_archivo` | TEXT | Tipo: JPG, PNG, PDF |
| `fecha_carga` | TIMESTAMP | Cuándo fue cargado |
| `estado` | TEXT | Estado: pendiente, segmentado, transcrito |

**Ejemplo de registro:**
```
id: 1
nombre: captura_20241111_143052.jpg
ruta: interfaz/temp/capturas/captura_20241111_143052.jpg
tipo: JPG
fecha: 2024-11-11 14:30:52
estado: transcrito
```

---

### 2. **Tabla `lineas`** - Cada línea segmentada del documento

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | INTEGER | ID único de la línea |
| `documento_id` | INTEGER | A qué documento pertenece |
| `numero_linea` | INTEGER | Número de línea (1, 2, 3...) |
| `ruta_imagen` | TEXT | Imagen de la línea segmentada |
| `transcripcion` | TEXT | **AQUÍ SE GUARDA EL TEXTO TRANSCRITO** |
| `confianza` | REAL | % de confianza de la IA (0.0 - 1.0) |
| `fecha_transcripcion` | TIMESTAMP | Cuándo fue transcrita |
| `revisado` | BOOLEAN | Si ya fue revisada manualmente (0/1) |

**Ejemplo de registro:**
```
id: 15
documento_id: 1
numero_linea: 5
ruta_imagen: interfaz/temp/lineas/doc_1/linea_005.png
transcripcion: "En el año de mil setecientos sesenta y ocho"
confianza: 0.89
fecha: 2024-11-11 15:20:35
revisado: 1
```

---

### 3. **Tabla `historial`** - Historial de cambios en transcripciones

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | INTEGER | ID único del cambio |
| `linea_id` | INTEGER | Línea que cambió |
| `transcripcion_anterior` | TEXT | Texto antes del cambio |
| `transcripcion_nueva` | TEXT | Texto después del cambio |
| `fecha_modificacion` | TIMESTAMP | Cuándo fue modificado |
| `tipo_cambio` | TEXT | automatica (IA) o manual (usuario) |

**Esto te permite:**
- Ver todos los cambios que hiciste
- Recuperar versiones anteriores
- Auditar quién modificó qué

---

### 4. **Tabla `configuracion`** - Configuraciones del sistema

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `clave` | TEXT | Nombre de la configuración |
| `valor` | TEXT | Valor de la configuración |
| `descripcion` | TEXT | Para qué sirve |
| `fecha_modificacion` | TIMESTAMP | Última modificación |

---

## 🔄 Flujo de Trabajo con la Base de Datos

### **Paso 1: Cargar Documento**
```python
# Cuando cargas un documento o escaneas con cámara
doc_id = db.agregar_documento(
    nombre_archivo="documento_colonial.jpg",
    ruta_original="/ruta/completa/documento.jpg",
    tipo_archivo="JPG"
)
# Resultado: Documento guardado con ID único
```

### **Paso 2: Segmentar Líneas**
```python
# Cuando segmentas el documento en líneas
for i, imagen_linea in enumerate(lineas_segmentadas):
    linea_id = db.agregar_linea(
        documento_id=doc_id,
        numero_linea=i+1,
        ruta_imagen=f"temp/lineas/linea_{i}.png"
    )
# Resultado: Cada línea guardada individualmente
```

### **Paso 3: Transcribir con IA**
```python
# Cuando la IA transcribe automáticamente
db.actualizar_transcripcion(
    linea_id=15,
    nueva_transcripcion="En el año de mil...",
    confianza=0.89
)
# Resultado: Transcripción guardada + historial registrado
```

### **Paso 4: Editar Manualmente**
```python
# Cuando corriges una transcripción
db.actualizar_transcripcion(
    linea_id=15,
    nueva_transcripcion="En el año de mil setecientos sesenta y ocho",
    confianza=None  # Sin confianza = edición manual
)
# Resultado: Cambio guardado + historial actualizado
```

### **Paso 5: Marcar como Revisado**
```python
# Cuando terminas de revisar una línea
db.marcar_revisado(linea_id=15, revisado=True)
# Resultado: Línea marcada como ✔️ revisada
```

### **Paso 6: Exportar Transcripciones**
```python
# Cuando exportas todo el documento
texto_completo = db.exportar_transcripciones(documento_id=1)
# Resultado: Todas las líneas concatenadas en orden
```

---

## 📊 Consultas Útiles de la Base de Datos

### **Ver estadísticas generales**
```python
stats = db.obtener_estadisticas()

# Retorna:
{
    'total_documentos': 5,
    'total_lineas': 247,
    'lineas_transcritas': 180,
    'lineas_revisadas': 165,
    'confianza_promedio': 0.87
}
```

### **Ver todos los documentos**
```python
documentos = db.obtener_documentos(limite=50)

# Retorna lista de tuplas:
# (id, nombre, tipo, fecha, estado, num_lineas, num_transcritas)
```

### **Ver líneas de un documento**
```python
lineas = db.obtener_lineas_documento(documento_id=1)

# Retorna lista de tuplas:
# (id, numero_linea, ruta_imagen, transcripcion, confianza, revisado, fecha)
```

---

## 🖥️ Cómo Visualizar la Base de Datos

### **Opción 1: Desde Python (más fácil)**

```python
# Ejecuta esto para ver tu base de datos:
python interfaz/database/db_manager.py
```

Salida:
```
✅ Base de datos inicializada correctamente

📊 Estadísticas:
   - Documentos: 5
   - Líneas: 247
   - Transcritas: 180
   - Revisadas: 165
   - Confianza promedio: 87%
```

### **Opción 2: Con DB Browser for SQLite (herramienta gráfica)**

1. **Descargar:** https://sqlitebrowser.org/dl/
2. **Instalar** DB Browser for SQLite
3. **Abrir archivo:** `interfaz/database/transcripciones.db`
4. Ver todas las tablas, registros y hacer consultas SQL

**Captura de ejemplo:**
```
┌─────────────────────────────────────────────┐
│ DB Browser for SQLite                       │
├─────────────────────────────────────────────┤
│ Tabla: lineas                               │
│ ┌────┬──────────┬────────┬───────────────┐ │
│ │ id │ doc_id   │ num    │ transcripcion │ │
│ ├────┼──────────┼────────┼───────────────┤ │
│ │ 1  │ 1        │ 1      │ Señor         │ │
│ │ 2  │ 1        │ 2      │ En el año...  │ │
│ │ 3  │ 1        │ 3      │ mil setec...  │ │
│ └────┴──────────┴────────┴───────────────┘ │
└─────────────────────────────────────────────┘
```

### **Opción 3: Consultas SQL directas**

```bash
# Desde línea de comandos
sqlite3 interfaz/database/transcripciones.db

# Consultas útiles:
sqlite> SELECT COUNT(*) FROM lineas;
sqlite> SELECT * FROM documentos ORDER BY fecha_carga DESC LIMIT 5;
sqlite> SELECT numero_linea, transcripcion FROM lineas WHERE documento_id = 1;
sqlite> SELECT * FROM historial ORDER BY fecha_modificacion DESC LIMIT 10;
```

---

## 💡 Ventajas del Sistema de Base de Datos

### ✅ **1. Persistencia**
- Todos tus datos quedan guardados permanentemente
- Puedes cerrar la aplicación y tus transcripciones NO se pierden
- Cada cambio queda registrado

### ✅ **2. Historial completo**
- Puedes ver todas las modificaciones que hiciste
- Si te equivocas, puedes recuperar versiones anteriores
- Auditoría completa de cambios (manual vs IA)

### ✅ **3. Búsqueda rápida**
- Buscar transcripciones por documento
- Filtrar líneas revisadas vs pendientes
- Consultar por fecha, confianza, etc.

### ✅ **4. Estadísticas en tiempo real**
- Cuántos documentos has procesado
- Cuántas líneas has transcrito
- % de confianza promedio
- Progreso de revisión

### ✅ **5. Exportación organizada**
- Exportar transcripciones completas por documento
- Mantener orden de líneas
- Incluir metadatos (fecha, confianza, etc.)

---

## 🔍 Ejemplos de Uso en la Interfaz

### **Cuando cargas un documento con cámara:**
```
1. Usuario presiona "📷 ESCANEAR CON CÁMARA"
2. Selecciona cámara disponible
3. Captura imagen
4. Sistema automáticamente:
   ✓ Guarda imagen en interfaz/temp/capturas/
   ✓ Crea registro en tabla 'documentos'
   ✓ Retorna ID único del documento
   ✓ Actualiza lista en panel izquierdo
```

### **Cuando segmentas líneas:**
```
1. Usuario presiona "✂️ SEGMENTAR"
2. Sistema procesa imagen
3. Para cada línea detectada:
   ✓ Guarda imagen en interfaz/temp/lineas/doc_X/
   ✓ Crea registro en tabla 'lineas'
   ✓ Vincula con documento_id
4. Actualiza estadísticas
```

### **Cuando transcribes con IA:**
```
1. Usuario presiona "🤖 TRANSCRIBIR IA"
2. Modelo procesa cada línea
3. Para cada transcripción:
   ✓ Actualiza campo 'transcripcion' en tabla 'lineas'
   ✓ Guarda 'confianza' del modelo
   ✓ Registra fecha_transcripcion
   ✓ Crea entrada en 'historial' (tipo: automatica)
4. Cambia estado documento a 'transcrito'
```

### **Cuando editas manualmente:**
```
1. Usuario selecciona línea
2. Edita texto en el panel derecho
3. Presiona "💾 GUARDAR"
4. Sistema automáticamente:
   ✓ Guarda texto anterior en historial
   ✓ Actualiza transcripcion con nueva versión
   ✓ Registra tipo_cambio = 'manual'
   ✓ Timestamp de modificación
```

### **Cuando marcas como revisado:**
```
1. Usuario presiona "✔️ MARCAR REVISADO"
2. Sistema cambia revisado = 1
3. Línea aparece con ✔️ en la lista
4. Estadísticas se actualizan
```

---

## 🚀 Cómo Usar Durante Tu Transcripción Hoy

### **PASO A PASO:**

1. **Abre la aplicación**
   ```bash
   python ejecutar_interfaz.py
   ```

2. **Carga tus documentos coloniales**
   - Opción A: Botón "➕ CARGAR DOCUMENTO" → Selecciona IMG_0302.jpg
   - Opción B: Botón "📷 ESCANEAR CON CÁMARA" → Escanea directamente
   - ✅ **Automáticamente se guarda en la base de datos**

3. **Segmenta en líneas**
   - Selecciona documento en lista izquierda
   - Botón "✂️ SEGMENTAR"
   - ✅ **Todas las líneas se guardan automáticamente**

4. **Transcribe línea por línea**
   - Selecciona línea en panel derecho
   - Escribe transcripción en editor de texto
   - Botón "💾 GUARDAR"
   - ✅ **Cada transcripción se guarda instantáneamente**

5. **Marca como revisado**
   - Cuando termines una línea perfectamente
   - Botón "✔️ MARCAR REVISADO"
   - ✅ **Queda registrado que está completa**

6. **Exporta cuando termines**
   - Botón "📤 EXPORTAR RESULTADOS"
   - Guarda como .txt
   - ✅ **Archivo de texto listo para usar**

---

## 📈 Monitoreo de Progreso

### **Panel de Estadísticas (parte inferior)**

```
┌──────────────┬──────────────┬──────────────┬──────────────┬──────────────┐
│ 📚 DOCUMENTOS │ 📊 LÍNEAS   │ ✍️ TRANSCRITAS│ ✔️ REVISADAS │ 🎯 CONFIANZA │
│      5       │     247     │      180     │      165     │     87%      │
└──────────────┴──────────────┴──────────────┴──────────────┴──────────────┘
```

**En tiempo real muestra:**
- Total de documentos cargados
- Total de líneas segmentadas
- Cuántas ya transcribiste
- Cuántas ya revisaste
- Confianza promedio de la IA

---

## 🔒 Seguridad y Respaldos

### **Ubicación de archivos importantes:**

```
proyecto/
├── interfaz/
│   ├── database/
│   │   └── transcripciones.db    ← ⭐ BASE DE DATOS PRINCIPAL
│   └── temp/
│       ├── capturas/               ← Documentos escaneados
│       └── lineas/                 ← Líneas segmentadas
│           └── doc_1/
│               ├── linea_001.png
│               ├── linea_002.png
│               └── ...
```

### **Hacer respaldo:**

```bash
# Opción 1: Copiar toda la carpeta interfaz/
cp -r interfaz/ backup_interfaz_2024-11-11/

# Opción 2: Solo la base de datos
cp interfaz/database/transcripciones.db backups/transcripciones_2024-11-11.db
```

### **Restaurar desde respaldo:**

```bash
# Simplemente copia de vuelta
cp backups/transcripciones_2024-11-11.db interfaz/database/transcripciones.db
```

---

## 🎯 Resumen: ¿Qué se Guarda Automáticamente?

| Acción | ¿Se guarda? | Dónde |
|--------|-------------|-------|
| Cargar documento | ✅ SÍ | Tabla `documentos` |
| Escanear con cámara | ✅ SÍ | Tabla `documentos` + archivo JPG |
| Segmentar líneas | ✅ SÍ | Tabla `lineas` + imágenes PNG |
| Transcribir con IA | ✅ SÍ | Campo `transcripcion` + `confianza` |
| Editar transcripción | ✅ SÍ | Campo `transcripcion` + tabla `historial` |
| Marcar revisado | ✅ SÍ | Campo `revisado` = 1 |
| Exportar a .txt | ✅ SÍ | Archivo .txt externo |

**RESPUESTA: TODO SE GUARDA AUTOMÁTICAMENTE** 🎉

---

## ❓ Preguntas Frecuentes

### **P: ¿Dónde se guardan mis transcripciones?**
R: En `interfaz/database/transcripciones.db`, tabla `lineas`, campo `transcripcion`.

### **P: ¿Se pierde algo si cierro la aplicación?**
R: NO. Todo queda guardado en la base de datos SQLite.

### **P: ¿Puedo ver el historial de cambios?**
R: SÍ. Tabla `historial` tiene todos los cambios con fecha y tipo.

### **P: ¿Cómo exporto TODO lo que transcribí?**
R: Desde la interfaz: Botón "📤 EXPORTAR RESULTADOS" por cada documento.

### **P: ¿Puedo usar la base de datos en otro programa?**
R: SÍ. Es SQLite estándar, compatible con cualquier lenguaje.

### **P: ¿Qué pasa si borro un archivo de imagen?**
R: La transcripción PERMANECE en la base de datos, solo se pierde la imagen.

---

## 🎓 Conclusión

Tu sistema **YA TIENE** una base de datos completa y profesional que:

✅ Guarda **TODO automáticamente**
✅ Mantiene **historial completo**
✅ Permite **recuperación** de datos
✅ Ofrece **estadísticas en tiempo real**
✅ Facilita **exportación** organizada

**No necesitas configurar nada más.** Simplemente usa la interfaz y todo se guardará automáticamente.

---

**Documentado por:** Sistema de Transcripción Paleográfica
**Última actualización:** 2024-11-11
**Versión:** 1.0.0
