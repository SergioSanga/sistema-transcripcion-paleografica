# Ticket SP-2-T6: Configuración del Entorno y Pipelines de Entrenamiento

**Estado**: ✅ COMPLETADO
**Fecha**: 2024
**Autor**: Sergio Sanga
**Branch**: `feature/SP-2-T6_configurar_entorno`

## Descripción

Como un científico de datos, quiero configurar el entorno de entrenamiento para poder ejecutar el modelo de manera eficiente y controlada.

## Criterios de Aceptación

### ✅ 1. Se ha definido la función de pérdida (CTC) y el optimizador

**Implementación**:
- **Función de pérdida**: CTC (Connectionist Temporal Classification)
  - Implementada en [`model/cnn_lstm_ctc.py`](../model/cnn_lstm_ctc.py) como Lambda layer
  - Utiliza `K.ctc_batch_cost()` de Keras
  - Configurada en [`config/training_config.py:55`](../config/training_config.py#L55)

- **Optimizador**: Adam
  - Learning rate: 0.001
  - Configurado dinámicamente con `TrainingConfig.get_optimizer()`
  - Soporta múltiples optimizadores (Adam, SGD, RMSprop)

**Validación**:
```bash
python3 tests/test_configuracion_sp2_t6.py::test_01_funcion_perdida_ctc_definida
```

### ✅ 2. Se han establecido los parámetros de entrenamiento

**Hiperparámetros configurados**:

| Parámetro | Valor Producción | Valor Pruebas |
|-----------|------------------|---------------|
| Épocas | 50 | 5 |
| Batch Size | 32 | 4 |
| Learning Rate | 0.001 | 0.001 |
| Train Split | 80% | 80% |
| Val Split | 20% | 20% |

**Callbacks implementados**:
1. **EarlyStopping**
   - Patience: 10 epochs
   - Restaura pesos del mejor modelo

2. **ReduceLROnPlateau**
   - Factor: 0.5
   - Patience: 5 epochs
   - Min LR: 1e-7

3. **ModelCheckpoint**
   - Guarda mejor modelo en `model/checkpoints/best_model.keras`
   - Monitor: 'loss'

4. **CSVLogger**
   - Log de métricas en `model/logs/training.log`

5. **TensorBoard**
   - Logs en `model/logs/tensorboard/`

**Uso**:
```python
from config.training_config import TrainingConfig

# Obtener callbacks
callbacks = TrainingConfig.get_callbacks()

# Obtener optimizador
optimizer = TrainingConfig.get_optimizer()

# Imprimir configuración
TrainingConfig.print_config(quick_mode=False)
```

**Validación**:
```bash
python3 tests/test_configuracion_sp2_t6.py::test_02_parametros_entrenamiento_establecidos
```

### ✅ 3. Se ha configurado el uso de la GPU para acelerar el entrenamiento

**Configuración GPU**:
- **Detección automática**: TensorFlow detecta GPUs disponibles
- **Crecimiento dinámico de memoria**: Activado por defecto
- **Límite de memoria**: Configurable (None = usar toda la GPU)
- **Mixed Precision (FP16)**: Soportado para GPUs modernas
- **Fallback a CPU**: Si no hay GPU disponible

**Uso**:
```python
from config.training_config import TrainingConfig

# Configurar GPU (llamar al inicio del programa)
TrainingConfig.configure_gpu()
```

**Output esperado**:
```
🎮 GPU DETECTADA
   - Dispositivos GPU disponibles: 1
   - GPU 0: /physical_device:GPU:0
   ✅ Crecimiento dinámico de memoria GPU: ACTIVADO
   ✅ Usando toda la memoria GPU disponible
   ✅ GPU configurada correctamente
```

O en caso de no tener GPU:
```
⚠️  NO SE DETECTÓ GPU
   - El entrenamiento se ejecutará en CPU
   - Esto será considerablemente más lento
```

**Validación**:
```bash
python3 tests/test_configuracion_sp2_t6.py::test_03_configuracion_gpu_implementada
```

## Archivos Creados/Modificados

### Nuevo Archivo: `config/training_config.py`

Archivo de configuración centralizada con:
- Clase `TrainingConfig` con todos los hiperparámetros
- Método `configure_gpu()` para configuración de GPU
- Método `get_callbacks()` para obtener callbacks
- Método `get_optimizer()` para obtener optimizador
- Método `print_config()` para imprimir configuración

**Ejemplo de uso completo**:
```python
from config.training_config import TrainingConfig

# 1. Configurar GPU
TrainingConfig.configure_gpu()

# 2. Imprimir configuración
TrainingConfig.print_config(quick_mode=False)

# 3. Obtener componentes
optimizer = TrainingConfig.get_optimizer()
callbacks = TrainingConfig.get_callbacks()

# 4. Usar en entrenamiento
model.compile(optimizer=optimizer, loss=loss_fn)
model.fit(x, y, epochs=TrainingConfig.EPOCHS,
          batch_size=TrainingConfig.BATCH_SIZE,
          callbacks=callbacks)
```

### Modificado: `core/run_pipeline.py`

- Importa `TrainingConfig`
- Usa `TrainingConfig.get_callbacks()` en lugar de callbacks hardcodeados
- Documentado con referencia al ticket SP-2-T6

### Modificado: `main.py`

- Importa `TrainingConfig`
- Llama a `TrainingConfig.configure_gpu()` al inicio
- Integración con configuración centralizada

### Nuevo Archivo: `tests/test_configuracion_sp2_t6.py`

Suite de tests completa con 6 test cases:
1. `test_01_funcion_perdida_ctc_definida`
2. `test_02_parametros_entrenamiento_establecidos`
3. `test_03_configuracion_gpu_implementada`
4. `test_04_callbacks_configurados`
5. `test_05_integracion_modelo_configuracion`
6. `test_06_resumen_cumplimiento_ticket`

## Ejecución de Tests

```bash
# Ejecutar todos los tests del ticket
python3 tests/test_configuracion_sp2_t6.py

# Ejecutar test específico
python3 tests/test_configuracion_sp2_t6.py::TestSP2T6_ConfiguracionEntorno::test_01_funcion_perdida_ctc_definida

# Ver configuración
python3 config/training_config.py
```

## Resultados de Validación

```
test_01_funcion_perdida_ctc_definida ... ok
test_02_parametros_entrenamiento_establecidos ... ok
test_03_configuracion_gpu_implementada ... ok
test_04_callbacks_configurados ... ok
test_05_integracion_modelo_configuracion ... ok
test_06_resumen_cumplimiento_ticket ... ok

================================================================================
📋 RESUMEN DE CUMPLIMIENTO - TICKET SP-2-T6
================================================================================

✅ CRITERIO 1: Función de pérdida CTC y optimizador definidos
   - CTC Loss implementado como Lambda layer en el modelo
   - Optimizador Adam configurado con learning_rate=0.001
   - Función ctc_lambda_func usa K.ctc_batch_cost

✅ CRITERIO 2: Parámetros de entrenamiento establecidos
   - Épocas: 50 (producción), 5 (pruebas)
   - Batch size: 32 (producción), 4 (pruebas)
   - Learning rate: 0.001
   - División datos: 80% train, 20% val
   - Callbacks: EarlyStopping, ReduceLROnPlateau, ModelCheckpoint, CSVLogger, TensorBoard

✅ CRITERIO 3: Configuración de GPU implementada
   - Método TrainingConfig.configure_gpu() implementado
   - Detección automática de GPU
   - Crecimiento dinámico de memoria GPU
   - Soporte para mixed precision training (FP16)
   - Fallback a CPU si no hay GPU disponible

================================================================================
✅ TICKET SP-2-T6 COMPLETADO EXITOSAMENTE
================================================================================
```

## Entrenamiento con Nueva Configuración

```bash
# Modo rápido (100 muestras, 5 epochs)
python3 main.py --quick

# Modo completo con parámetros personalizados
python3 main.py --epochs 50 --batch-size 32

# Ver logs de TensorBoard
tensorboard --logdir=model/logs/tensorboard
```

## Ventajas de la Configuración Centralizada

1. **Mantenibilidad**: Un solo lugar para cambiar hiperparámetros
2. **Reproducibilidad**: Configuración consistente entre ejecuciones
3. **Documentación**: Todos los parámetros están documentados
4. **Testing**: Fácil de probar y validar
5. **GPU automática**: Configuración de GPU centralizada y robusta
6. **Callbacks reutilizables**: No repetir código de callbacks

## Próximos Pasos

Con el entrenamiento configurado (SP-2-T6), los siguientes tickets podrían ser:
- **SP-2-T7**: Entrenamiento del modelo con dataset completo
- **SP-2-T8**: Implementación de métricas de evaluación (CER/WER)
- **SP-2-T9**: Fine-tuning e hiperparámetro optimization
- **SP-3-T1**: Transfer learning con documentos coloniales

## Referencias

- [Keras CTC Loss Documentation](https://keras.io/api/losses/ctc_loss/)
- [TensorFlow GPU Configuration](https://www.tensorflow.org/guide/gpu)
- [Callbacks in Keras](https://keras.io/api/callbacks/)
- Marco Teórico - Sección 10: Metodología de Implementación