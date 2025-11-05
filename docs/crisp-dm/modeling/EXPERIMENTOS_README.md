# Sistema de Optimización de Hiperparámetros (Ticket SP-2-T8)

Este documento describe cómo ejecutar los experimentos de optimización del modelo CNN-LSTM-CTC.

## Objetivo

Realizar al menos 3 experimentos con diferentes hiperparámetros para:
- Lograr CER < 10% en conjunto de validación
- Seleccionar y guardar el mejor modelo como versión final

## Experimentos Definidos

El sistema incluye 4 configuraciones predefinidas:

### Experimento 1: Conservador
- **Learning rate**: 0.0005 (bajo)
- **Batch size**: 16 (pequeño)
- **RNN units**: 128
- **Dropout**: 0.2 (moderado)
- **Descripción**: Configuración segura con aprendizaje lento y gradual

### Experimento 2: Balanceado
- **Learning rate**: 0.001 (medio)
- **Batch size**: 32 (medio)
- **RNN units**: 128
- **Dropout**: 0.15 (bajo)
- **Descripción**: Configuración equilibrada basada en valores estándar

### Experimento 3: Agresivo
- **Learning rate**: 0.002 (alto)
- **Batch size**: 64 (grande)
- **RNN units**: 256 (grande)
- **Dropout**: 0.25 (alto)
- **Descripción**: Configuración para aprendizaje rápido con mayor capacidad

### Experimento 4: RMSprop
- **Learning rate**: 0.0008
- **Batch size**: 32
- **RNN units**: 128
- **Dropout**: 0.3 (alto)
- **Optimizer**: RMSprop (en lugar de Adam)
- **Descripción**: Prueba de optimizador alternativo

## Uso del Sistema

### 1. Verificar que todo funciona

Ejecuta primero el script de prueba:

```bash
python3 test_experiment_system.py
```

Este script verifica que:
- Las configuraciones están correctamente definidas
- El dataset se carga correctamente
- El modelo se crea sin errores
- El sistema de tracking funciona

### 2. Ejecutar Experimentos

#### Modo Rápido (Prueba)

Para hacer una prueba rápida con 500 muestras y solo 10 epochs:

```bash
python3 run_experiments.py --max-samples 500 --quick
```

#### Experimentos Específicos

Para ejecutar solo algunos experimentos (por ejemplo, 1 y 2):

```bash
python3 run_experiments.py --experiments 1,2
```

#### Todos los Experimentos

Para ejecutar los 4 experimentos completos (50 epochs cada uno):

```bash
python3 run_experiments.py
```

**Nota**: En CPU, cada experimento puede tomar varias horas.

### 3. Opciones Disponibles

```bash
python3 run_experiments.py --help
```

- `--max-samples N`: Limitar número de muestras del dataset (None = todas)
- `--experiments N`: Experimentos a ejecutar (ej: "1,2,3" o "all")
- `--quick`: Modo rápido (reduce epochs a 10)

## Resultados

### Durante la Ejecución

El sistema muestra:
- Configuración de cada experimento
- Progreso del entrenamiento (epochs, loss)
- Cálculo de métricas en validación (CER, WER)
- Comparación de todos los experimentos al final

### Archivos Generados

Estructura de salida:

```
experiments/
├── experiment_results.json                    # Resumen de todos los experimentos
├── exp1_conservative_YYYYMMDD_HHMMSS/
│   ├── model.keras                           # Modelo entrenado
│   └── training_history.json                 # Historia del entrenamiento
├── exp2_balanced_YYYYMMDD_HHMMSS/
│   ├── model.keras
│   └── training_history.json
├── exp3_aggressive_YYYYMMDD_HHMMSS/
│   ├── model.keras
│   └── training_history.json
└── exp4_rmsprop_YYYYMMDD_HHMMSS/
    ├── model.keras
    └── training_history.json

models/
└── best_model_sp2_t8.keras                   # Mejor modelo (CER más bajo)
```

### Archivo de Resultados

El archivo `experiments/experiment_results.json` contiene:

```json
{
  "exp1_conservative_20241102_235959": {
    "config": {...},
    "status": "completed",
    "metrics": {
      "cer": 0.0823,
      "wer": 0.2145,
      "cer_percentage": 8.23,
      "wer_percentage": 21.45,
      "num_samples": 3096
    },
    "final_loss": 45.3421,
    "model_path": "experiments/exp1_conservative_20241102_235959/model.keras"
  },
  ...
}
```

## Interpretación de Métricas

### CER (Character Error Rate)
- **Definición**: Porcentaje de caracteres incorrectos en la transcripción
- **Objetivo**: < 10% (0.10)
- **Interpretación**:
  - CER < 5%: Excelente
  - CER 5-10%: Bueno (cumple criterio)
  - CER 10-20%: Aceptable
  - CER > 20%: Necesita mejora

### WER (Word Error Rate)
- **Definición**: Porcentaje de palabras incorrectas en la transcripción
- **Interpretación**: Métrica secundaria, típicamente 2-3x el CER

## Criterios de Aceptación del Ticket

- [x] **Criterio 1**: Realizar al menos 3 experimentos con diferentes hiperparámetros
  - ✅ 4 experimentos definidos con variaciones en: LR, batch size, RNN units, dropout, optimizer

- [ ] **Criterio 2**: Lograr CER < 10% en conjunto de validación
  - Pendiente de verificar tras ejecutar experimentos

- [ ] **Criterio 3**: Seleccionar y guardar el mejor modelo como versión final
  - Se guarda automáticamente en `models/best_model_sp2_t8.keras`

## Próximos Pasos

1. **Ejecutar experimentos**: `python3 run_experiments.py --experiments 1,2,3`
2. **Analizar resultados**: Revisar `experiments/experiment_results.json`
3. **Verificar CER**: Confirmar que al menos un experimento logra CER < 10%
4. **Si CER > 10%**: Ajustar hiperparámetros y ejecutar experimentos adicionales
5. **Documentar**: Agregar resultados finales a documentación del ticket

## Troubleshooting

### Error: "Out of Memory"
- Reducir `batch_size` en la configuración del experimento
- Usar `--max-samples` para entrenar con menos datos

### Entrenamiento muy lento
- Normal en CPU, considerar usar Google Colab con GPU
- Usar `--quick` para pruebas rápidas

### CER no mejora
- Aumentar número de epochs
- Probar diferentes combinaciones de learning rate y batch size
- Verificar que el dataset se carga correctamente

## Contacto y Soporte

Para preguntas sobre los experimentos:
- Revisar logs detallados en la consola
- Verificar archivo `experiments/experiment_results.json`
- Consultar documentación del ticket SP-2-T8
