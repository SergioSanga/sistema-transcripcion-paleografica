# SOLUCIONES: Texto Paleográfico Inclinado/Ondulado

## PROBLEMA

El texto paleográfico del siglo XVIII no es recto:
- Líneas onduladas/inclinadas
- Letras con trazos largos (f, g, j, p, q, y)
- Al cortar horizontalmente → Se cortan las letras

```
EJEMPLO DEL PROBLEMA:

Original (ondulado):
    En la ciudad de La Paz
        se encontraba el documento

Corte horizontal tradicional:
────────────────────────────  ← Corta la "P" de "Paz"
En la ciudad de La
────────────────────────────  ← Corta la "d" de "documento"
    se encontraba el docu
```

---

## SOLUCIÓN 1: SEGMENTACIÓN CON MÁRGENES GENEROSOS ⭐ RECOMENDADA

### Descripción
Agregar mucho espacio arriba y abajo de cada línea para capturar todos los trazos.

### Ventajas
✅ Simple y rápido
✅ No requiere algoritmos complejos
✅ Funciona bien con CNN (aprende a ignorar espacio extra)

### Desventajas
⚠️ Líneas más altas (más espacio en blanco)
⚠️ Si líneas muy juntas, puede incluir texto de líneas adyacentes

### Implementación
```python
# Márgenes grandes
margin_top = 25 píxeles      # En vez de 10
margin_bottom = 25 píxeles   # En vez de 10

# Resultado: Captura todos los trazos largos
```

### Cuándo usar
- **Documentos con espaciado normal** entre líneas
- **Escritura moderadamente inclinada** (< 15°)
- **Primera opción a probar** ✅

---

## SOLUCIÓN 2: DETECCIÓN AUTOMÁTICA DE BASELINE ⭐⭐ MEJOR CALIDAD

### Descripción
En vez de cortar horizontal, detectar la "línea base" real del texto y seguir la curvatura.

```
Corte tradicional (malo):
────────────────────  (horizontal, corta letras)

Corte siguiendo baseline (bueno):
  ～～～～～～～～～～  (sigue la ondulación)
```

### Ventajas
✅ Captura TODAS las letras sin cortarlas
✅ Sigue la inclinación natural del texto
✅ Mejor resultado final

### Desventajas
⚠️ Más complejo de implementar
⚠️ Requiere algoritmos de detección de baseline
⚠️ Toma más tiempo

### Implementación
Requiere algoritmo de detección automática de baseline (te lo puedo crear).

### Cuándo usar
- **Documentos muy ondulados** (> 15° de inclinación)
- **Líneas muy juntas**
- **Cuando Solución 1 no funciona bien**

---

## SOLUCIÓN 3: SEGMENTACIÓN MANUAL FLEXIBLE ⭐⭐⭐ MÁS CONTROL

### Descripción
En vez de hacer clics horizontales, permitir marcar polígonos/regiones que siguen el texto.

### Ventajas
✅ Control total sobre qué incluir
✅ Puedes ajustar por cada línea problemática
✅ Resultados perfectos

### Desventajas
⚠️ MUY lento (muchos clics por línea)
⚠️ Tedioso para 200+ líneas
⚠️ Propenso a errores humanos

### Cuándo usar
- **Solo para líneas muy problemáticas**
- **Como corrección después de intentar Solución 1 o 2**

---

## RECOMENDACIÓN PARA TU CASO

### PLAN A: Márgenes Generosos (30 minutos - 1 hora)

1. **Modificar márgenes** a 20-30 píxeles
2. **Segmentar normalmente** haciendo clics
3. **Revisar resultados** - ¿Se cortaron letras?
4. **Si funciona**: ¡Listo! → Paso 2 (OCR)
5. **Si no funciona**: Ir a Plan B

**Probabilidad de éxito**: 70-80%

### PLAN B: Detección de Baseline Automática (2-3 horas implementar)

1. **Usar algoritmo de detección de baseline**
2. **Segmentación automática** siguiendo curvatura
3. **Revisar y ajustar manualmente** casos problemáticos
4. **Resultado**: Segmentación perfecta

**Probabilidad de éxito**: 95%+

### PLAN C: Híbrido (RECOMENDADO PARA TI) ⭐

1. **Primero**: Márgenes generosos (Plan A)
2. **Revisar**: ¿Qué % de líneas quedaron bien?
3. **Si > 80% bien**: Continuar y corregir solo las malas
4. **Si < 80% bien**: Implementar detección baseline (Plan B)

---

## IMPLEMENTACIÓN INMEDIATA

Voy a crear 3 versiones para que pruebes:

### Versión 1: Márgenes Generosos (RÁPIDA)
```bash
python preprocessing/segmenter_margenes_grandes.py
```
- Márgenes: 30 píxeles arriba y abajo
- Prueba con 1 documento
- Si funciona → Usar para todos

### Versión 2: Detección de Baseline (PRECISA)
```bash
python preprocessing/segmenter_baseline.py
```
- Detecta curvatura automáticamente
- Más lento pero más preciso
- Para documentos muy ondulados

### Versión 3: Revisión Manual (CORRECCIÓN)
```bash
python preprocessing/revisar_segmentacion.py
```
- Muestra cada línea segmentada
- Permite re-segmentar líneas problemáticas
- Para corrección final

---

## ¿QUÉ HACER AHORA?

### OPCIÓN 1 (RECOMENDADA): Prueba Márgenes Grandes
Te creo el script con márgenes de 30px y pruebas con 1 documento.
- Tiempo: 5 minutos de implementación + 5 min de prueba
- Si funciona: Segmentas los 6 documentos (30-40 min)

### OPCIÓN 2: Implemento Detección de Baseline
Te creo script con algoritmo robusto de baseline detection.
- Tiempo: 30 min de implementación + 40 min de segmentación
- Garantiza no cortar letras

### OPCIÓN 3: Combinado
Márgenes grandes + Herramienta de revisión para casos problemáticos.
- Mejor de ambos mundos
- Más rápido que baseline completo
- Resultados excelentes

---

## MI RECOMENDACIÓN

**EMPIEZA CON OPCIÓN 1** (Márgenes Grandes):

1. Te creo el script con márgenes de 25-30 píxeles
2. Pruebas con IMG_0302.jpg
3. Revisamos 5-10 líneas extraídas
4. ¿Se cortaron letras?
   - NO → ¡Perfecto! Segmenta todos
   - SÍ → Paso a detección de baseline

Esto toma **solo 10-15 minutos** para saber si funciona.

¿Quieres que creemos la versión de márgenes grandes y la probemos primero?
