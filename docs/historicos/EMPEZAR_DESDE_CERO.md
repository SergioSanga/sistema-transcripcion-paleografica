# GUIA: EMPEZAR DESDE CERO - TRANSCRIPCIONES

**Estado actual**: Sistema reseteado, base de datos limpia, listo para empezar

---

## PASO 1: ABRIR LA INTERFAZ

```bash
cd C:\Users\SERGIO\OneDrive\Escritorio\tesis\sistema-transcripcion-paleografica-1
python ejecutar_interfaz.py
```

**Esperar**: La interfaz se abrira en unos 10-15 segundos (TensorFlow se esta cargando)

---

## PASO 2: CARGAR PRIMER DOCUMENTO

1. **Click** en boton **"+ CARGAR DOCUMENTO"** (esquina superior izquierda)

2. **Navegar** a: `data/raw/`

3. **Seleccionar**: `IMG_0302.jpg` (o cualquier otro documento)

4. **Click** "Abrir"

**Resultado**: Veras el documento en la lista izquierda

---

## PASO 3: SEGMENTAR LINEAS

1. **Click** en el documento que acabas de cargar (en lista izquierda)

2. **Click** en boton **"SEGMENTAR"** (parte superior)

3. **Esperar**: 5-10 segundos mientras se segmenta

4. **Resultado**: Veras mensaje "Se segmentaron X lineas"

5. **Verificar**: En la lista derecha apareceran las lineas:
   - Linea 1
   - Linea 2
   - Linea 3
   - ... etc

---

## PASO 4: TRANSCRIBIR PRIMERA LINEA

### 4.1 Seleccionar Linea

1. **Click** en **"Linea 1"** (lista derecha)

2. **Resultado**: Veras la imagen de esa linea en el panel central

### 4.2 Ver la Imagen

- Usa los botones **"+"** y **"-"** para hacer ZOOM
- Usa **"RESET"** para volver al tamano original
- Observa bien cada letra del texto paleografico

### 4.3 Escribir la Transcripcion

1. **Click** en el area de texto (abajo de la imagen)

2. **Escribir** exactamente lo que dice la linea, letra por letra

   **Ejemplo**:
   ```
   Si la imagen dice: "En la Ciudad de Lima a tres dias"
   Tu escribes:       "En la Ciudad de Lima a tres dias"
   ```

3. **Reglas**:
   - Respeta mayusculas/minusculas
   - Incluye tildes (á, é, í, ó, ú)
   - Incluye puntuacion (comas, puntos)
   - Si no puedes leer algo: [?] o [ileg.]

### 4.4 Guardar

1. **Click** en boton **"GUARDAR"**

2. **Resultado**: Mensaje "Transcripcion guardada"

### 4.5 Marcar como Revisado

1. **Click** en boton **"MARCAR REVISADO"**

2. **Resultado**: La linea cambiara de color/estado

---

## PASO 5: CONTINUAR CON MAS LINEAS

1. **Click** en **"Linea 2"**

2. **Repetir** Paso 4 (Ver imagen → Transcribir → Guardar → Marcar)

3. **Click** en **"Linea 3"**

4. **Repetir** Paso 4

... continuar hasta completar **50 lineas**

---

## VERIFICAR PROGRESO

### Opcion 1: En la interfaz

Observa el contador de lineas transcritas en la interfaz

### Opcion 2: Script de verificacion

En otra terminal (sin cerrar la interfaz):

```bash
python verificar_estado_real.py
```

**Resultado**:
```
Total de lineas en BD:           25
Lineas con transcripcion real:   15
```

---

## CUANDO COMPLETAR 50 LINEAS

### 1. Exportar transcripciones

```bash
python exportar_transcripciones_db.py
```

**Debe mostrar**:
```
COMPLETADO: 50+ transcripciones exportadas
EXCELENTE! Tienes suficientes transcripciones para entrenar
```

### 2. Entrenar el modelo

```bash
python train_custom_document.py
```

**Tiempo**: 3-5 horas (automatico, puede dejarse corriendo)

### 3. Evaluar

```bash
python model/evaluate_model.py --model model/modelo_final.keras
```

**Objetivo**: CER < 10%

---

## TIPS IMPORTANTES

### Velocidad

- **Lineas cortas**: 2-3 minutos
- **Lineas largas**: 4-5 minutos
- **Promedio**: 3 minutos/linea

**50 lineas = 2.5 horas aprox**

### Trabajo en Bloques

Recomendacion:
- Bloque 1: 15 lineas (45 min) → Break 15 min
- Bloque 2: 15 lineas (45 min) → Break 15 min
- Bloque 3: 15 lineas (45 min) → Break 15 min
- Bloque 4: 5 lineas extras (15 min)

**Total**: 3 horas con breaks

### Calidad vs Velocidad

**Prioridad**: Calidad > Velocidad

- Toma tu tiempo para leer bien
- No adivines, usa [?] si no esta claro
- Revisa antes de guardar
- Se consistente con criterios

### Guardar Frecuentemente

- **SIEMPRE** click "GUARDAR" despues de escribir
- **SIEMPRE** click "MARCAR REVISADO" cuando estes seguro
- La base de datos guarda automaticamente

---

## PROBLEMAS COMUNES

### "No veo la imagen de la linea"

**Solucion**:
- Asegurate de hacer click en la linea
- Usa ZOOM+ para agrandar
- Revisa que la segmentacion funciono

### "Borre algo por error"

**Solucion**:
- Escribe de nuevo
- Click GUARDAR
- No hay problema, puedes sobrescribir

### "No se si transcribi bien"

**Solucion**:
- Si tienes 80% de seguridad → GUARDAR
- Si tienes < 50% de seguridad → Usa [?] o [ileg.]
- El modelo puede tolerar algunos errores

### "La interfaz se cerro"

**Solucion**:
- Ejecuta de nuevo: `python ejecutar_interfaz.py`
- Tus transcripciones estan guardadas en la BD
- Continua donde te quedaste

---

## CHECKLIST DE HOY

- [ ] Abrir interfaz: `python ejecutar_interfaz.py`
- [ ] Cargar documento IMG_0302.jpg
- [ ] Segmentar lineas
- [ ] Transcribir lineas 1-15 (Bloque 1)
- [ ] Break 15 min
- [ ] Transcribir lineas 16-30 (Bloque 2)
- [ ] Break 15 min
- [ ] Transcribir lineas 31-45 (Bloque 3)
- [ ] Break 15 min
- [ ] Transcribir lineas 46-50 (Bloque 4)
- [ ] Verificar: `python verificar_estado_real.py`
- [ ] Exportar: `python exportar_transcripciones_db.py`
- [ ] Entrenar: `python train_custom_document.py`

---

## AHORA MISMO

```bash
python ejecutar_interfaz.py
```

**Tu puedes! El trabajo duro de programacion ya esta hecho. Solo falta tu expertise paleografico.**

**Objetivo de hoy: 50 lineas transcritas = Tesis casi completa!**