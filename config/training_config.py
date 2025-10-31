"""
Configuración centralizada del entorno de entrenamiento
Ticket: SP-2-T6 - Configuración del entorno y pipelines de entrenamiento
Autor: Sergio Sanga
Fecha: 2024
"""

import tensorflow as tf
import os

class TrainingConfig:
    """
    Configuración de hiperparámetros y entorno de entrenamiento
    para el modelo CNN-LSTM-CTC
    """

    # ==================== ARQUITECTURA ====================
    IMG_HEIGHT = 64
    IMG_WIDTH = 256
    NUM_CHANNELS = 1
    RNN_UNITS = 128

    # ==================== DATOS ====================
    MAX_LABEL_LENGTH = 30  # Debe ser <= timesteps (32)
    MAX_TEXT_LENGTH = 128
    TRAIN_SPLIT = 0.8
    VAL_SPLIT = 0.2

    # ==================== HIPERPARÁMETROS DE ENTRENAMIENTO ====================
    # Épocas y batch size
    EPOCHS = 50
    EPOCHS_QUICK = 5  # Para pruebas rápidas
    BATCH_SIZE = 32
    BATCH_SIZE_QUICK = 4  # Para pruebas rápidas

    # Optimizador
    OPTIMIZER = 'adam'
    LEARNING_RATE = 0.001

    # Loss function: CTC (Connectionist Temporal Classification)
    # Ya implementado en model/cnn_lstm_ctc.py como Lambda layer
    LOSS_FUNCTION = 'ctc'  # Implementado como K.ctc_batch_cost

    # ==================== CALLBACKS ====================
    # EarlyStopping
    EARLY_STOPPING_PATIENCE = 10
    EARLY_STOPPING_MONITOR = 'loss'

    # ReduceLROnPlateau
    REDUCE_LR_FACTOR = 0.5
    REDUCE_LR_PATIENCE = 5
    REDUCE_LR_MIN_LR = 1e-7

    # ModelCheckpoint
    CHECKPOINT_DIR = 'model/checkpoints'
    CHECKPOINT_FILE = 'best_model.keras'
    CHECKPOINT_MONITOR = 'loss'

    # Logs
    LOG_DIR = 'model/logs'
    CSV_LOG_FILE = 'training.log'
    TENSORBOARD_DIR = 'model/logs/tensorboard'

    # ==================== CONFIGURACIÓN DE GPU ====================
    # TensorFlow detecta automáticamente la GPU
    # Aquí configuramos el uso de memoria GPU
    GPU_MEMORY_GROWTH = True  # Crecimiento dinámico de memoria
    GPU_MEMORY_LIMIT = None   # None = usar toda la GPU, o especificar en MB (ej: 4096)
    MIXED_PRECISION = False   # Mixed precision training (FP16) para GPUs modernas

    @staticmethod
    def configure_gpu():
        """
        Configura el uso de GPU para TensorFlow

        Criterio de aceptación: "Se ha configurado el uso de la GPU para acelerar el entrenamiento"
        """
        # Obtener lista de GPUs disponibles
        gpus = tf.config.list_physical_devices('GPU')

        if gpus:
            print("🎮 GPU DETECTADA")
            print(f"   - Dispositivos GPU disponibles: {len(gpus)}")
            for i, gpu in enumerate(gpus):
                print(f"   - GPU {i}: {gpu.name}")

            try:
                # Configurar crecimiento dinámico de memoria
                if TrainingConfig.GPU_MEMORY_GROWTH:
                    for gpu in gpus:
                        tf.config.experimental.set_memory_growth(gpu, True)
                    print("   ✅ Crecimiento dinámico de memoria GPU: ACTIVADO")

                # Configurar límite de memoria si se especifica
                if TrainingConfig.GPU_MEMORY_LIMIT:
                    for gpu in gpus:
                        tf.config.set_logical_device_configuration(
                            gpu,
                            [tf.config.LogicalDeviceConfiguration(
                                memory_limit=TrainingConfig.GPU_MEMORY_LIMIT
                            )]
                        )
                    print(f"   ✅ Límite de memoria GPU: {TrainingConfig.GPU_MEMORY_LIMIT} MB")
                else:
                    print("   ✅ Usando toda la memoria GPU disponible")

                # Configurar mixed precision si está habilitado
                if TrainingConfig.MIXED_PRECISION:
                    policy = tf.keras.mixed_precision.Policy('mixed_float16')
                    tf.keras.mixed_precision.set_global_policy(policy)
                    print("   ✅ Mixed Precision (FP16): ACTIVADO")

                print("   ✅ GPU configurada correctamente\n")
                return True

            except RuntimeError as e:
                print(f"   ⚠️  Error al configurar GPU: {e}")
                return False
        else:
            print("⚠️  NO SE DETECTÓ GPU")
            print("   - El entrenamiento se ejecutará en CPU")
            print("   - Esto será considerablemente más lento\n")
            return False

    @staticmethod
    def get_callbacks():
        """
        Retorna lista de callbacks configurados para el entrenamiento

        Criterio de aceptación: "Se han establecido los parámetros de entrenamiento"
        """
        # Crear directorios si no existen
        os.makedirs(TrainingConfig.CHECKPOINT_DIR, exist_ok=True)
        os.makedirs(TrainingConfig.LOG_DIR, exist_ok=True)
        os.makedirs(TrainingConfig.TENSORBOARD_DIR, exist_ok=True)

        callbacks = [
            # Early Stopping: detiene el entrenamiento si no mejora
            tf.keras.callbacks.EarlyStopping(
                monitor=TrainingConfig.EARLY_STOPPING_MONITOR,
                patience=TrainingConfig.EARLY_STOPPING_PATIENCE,
                restore_best_weights=True,
                verbose=1
            ),

            # Reduce Learning Rate: reduce LR cuando la métrica se estanca
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor=TrainingConfig.EARLY_STOPPING_MONITOR,
                factor=TrainingConfig.REDUCE_LR_FACTOR,
                patience=TrainingConfig.REDUCE_LR_PATIENCE,
                min_lr=TrainingConfig.REDUCE_LR_MIN_LR,
                verbose=1
            ),

            # Model Checkpoint: guarda el mejor modelo
            tf.keras.callbacks.ModelCheckpoint(
                os.path.join(TrainingConfig.CHECKPOINT_DIR, TrainingConfig.CHECKPOINT_FILE),
                monitor=TrainingConfig.CHECKPOINT_MONITOR,
                save_best_only=True,
                save_freq='epoch',
                verbose=1
            ),

            # CSV Logger: guarda métricas en CSV
            tf.keras.callbacks.CSVLogger(
                os.path.join(TrainingConfig.LOG_DIR, TrainingConfig.CSV_LOG_FILE),
                separator=',',
                append=True
            ),

            # TensorBoard: visualización de métricas
            tf.keras.callbacks.TensorBoard(
                log_dir=TrainingConfig.TENSORBOARD_DIR,
                histogram_freq=0,
                write_graph=True,
                update_freq='epoch'
            )
        ]

        return callbacks

    @staticmethod
    def print_config(quick_mode=False):
        """
        Imprime la configuración actual del entrenamiento
        """
        print("⚙️  CONFIGURACIÓN DE ENTRENAMIENTO")
        print("=" * 80)
        print(f"\n📐 ARQUITECTURA:")
        print(f"   - Dimensiones imagen: ({TrainingConfig.IMG_HEIGHT}, {TrainingConfig.IMG_WIDTH}, {TrainingConfig.NUM_CHANNELS})")
        print(f"   - Unidades RNN: {TrainingConfig.RNN_UNITS}")
        print(f"   - Max label length: {TrainingConfig.MAX_LABEL_LENGTH}")

        print(f"\n🎯 HIPERPARÁMETROS:")
        epochs = TrainingConfig.EPOCHS_QUICK if quick_mode else TrainingConfig.EPOCHS
        batch_size = TrainingConfig.BATCH_SIZE_QUICK if quick_mode else TrainingConfig.BATCH_SIZE
        print(f"   - Épocas: {epochs}")
        print(f"   - Batch size: {batch_size}")
        print(f"   - Optimizador: {TrainingConfig.OPTIMIZER}")
        print(f"   - Learning rate: {TrainingConfig.LEARNING_RATE}")
        print(f"   - Función de pérdida: {TrainingConfig.LOSS_FUNCTION} (CTC)")

        print(f"\n📊 DIVISIÓN DE DATOS:")
        print(f"   - Train: {TrainingConfig.TRAIN_SPLIT * 100}%")
        print(f"   - Validation: {TrainingConfig.VAL_SPLIT * 100}%")

        print(f"\n🔔 CALLBACKS:")
        print(f"   - EarlyStopping (patience={TrainingConfig.EARLY_STOPPING_PATIENCE})")
        print(f"   - ReduceLROnPlateau (patience={TrainingConfig.REDUCE_LR_PATIENCE}, factor={TrainingConfig.REDUCE_LR_FACTOR})")
        print(f"   - ModelCheckpoint (monitor='{TrainingConfig.CHECKPOINT_MONITOR}')")
        print(f"   - CSVLogger")
        print(f"   - TensorBoard")

        print("\n" + "=" * 80 + "\n")

    @staticmethod
    def get_optimizer():
        """
        Retorna el optimizador configurado

        Criterio de aceptación: "Se ha definido el optimizador"
        """
        if TrainingConfig.OPTIMIZER.lower() == 'adam':
            return tf.keras.optimizers.Adam(learning_rate=TrainingConfig.LEARNING_RATE)
        elif TrainingConfig.OPTIMIZER.lower() == 'sgd':
            return tf.keras.optimizers.SGD(learning_rate=TrainingConfig.LEARNING_RATE, momentum=0.9)
        elif TrainingConfig.OPTIMIZER.lower() == 'rmsprop':
            return tf.keras.optimizers.RMSprop(learning_rate=TrainingConfig.LEARNING_RATE)
        else:
            raise ValueError(f"Optimizador no reconocido: {TrainingConfig.OPTIMIZER}")


# Crear instancia global para fácil importación
config = TrainingConfig()


if __name__ == "__main__":
    # Test de configuración
    print("\n🧪 TESTING TRAINING CONFIG\n")

    # Test GPU
    TrainingConfig.configure_gpu()

    # Test configuración
    TrainingConfig.print_config(quick_mode=False)

    # Test callbacks
    callbacks = TrainingConfig.get_callbacks()
    print(f"✅ {len(callbacks)} callbacks configurados\n")

    # Test optimizer
    optimizer = TrainingConfig.get_optimizer()
    print(f"✅ Optimizador: {optimizer.__class__.__name__}")
    print(f"   - Learning rate: {optimizer.learning_rate.numpy()}\n")
