import os
import numpy as np
import tensorflow as tf
from preprocessing.data_loader import PaleographicDataGenerator
from model.cnn_lstm_ctc import create_model
from model.evaluate_model import calculate_cer, calculate_wer
from model.save_load import save_model

def ejecutar_sistema(batch_size=8, epochs=50, max_lines_per_doc=None):
    """
    🚀 PIPELINE COMPLETO OPTIMIZADO
    
    Cumple con ticket SP-2-T5:
    ✓ CNN codificada
    ✓ LSTM codificada  
    ✓ Modelo híbrido ensamblado y compilado
    """
    print("🚀 SISTEMA DE TRANSCRIPCIÓN ASISTIDA - SIGLO XVIII")
    print("=" * 70)

    DATA_FOLDER = "data/raw"
    
    # Verificar carpeta
    if not os.path.exists(DATA_FOLDER):
        print(f"❌ No existe la carpeta {DATA_FOLDER}")
        os.makedirs(DATA_FOLDER, exist_ok=True)
        print(f"✅ Carpeta creada. Coloca tus documentos allí.")
        return
    
    # ==================== PASO 1: PREPARAR DATOS ====================
    print("\n📂 PASO 1: Preparando datos con generador eficiente")
    print("-" * 70)
    
    try:
        train_generator = PaleographicDataGenerator(
            DATA_FOLDER,
            batch_size=batch_size,
            shuffle=True,
            augment=True,
            max_lines_per_doc=max_lines_per_doc
        )
    except Exception as e:
        print(f"❌ Error al crear generador: {str(e)}")
        import traceback
        traceback.print_exc()
        return
    
    num_samples = len(train_generator.line_paths)
    steps_per_epoch = len(train_generator)
    
    if num_samples == 0:
        print("⚠️ No se encontraron documentos en data/raw")
        print("   Formatos soportados: .png, .jpg, .jpeg, .pdf")
        return
    
    print(f"\n📊 Dataset cargado:")
    print(f"  - Líneas totales: {num_samples}")
    print(f"  - Batch size: {batch_size}")
    print(f"  - Steps/época: {steps_per_epoch}")

    # ==================== PASO 2: CREAR MODELO ====================
    print("\n🧠 PASO 2: Creando modelo CNN-LSTM")
    print("-" * 70)
    
    try:
        model, model_train = create_model()
        print("✅ Modelo híbrido creado correctamente")
    except Exception as e:
        print(f"❌ Error al crear modelo: {str(e)}")
        return

    # ==================== PASO 3: CONFIGURAR CALLBACKS ====================
    print("\n⚙️ PASO 3: Configurando callbacks")
    print("-" * 70)
    
    os.makedirs('model/checkpoints', exist_ok=True)
    os.makedirs('model/logs', exist_ok=True)
    os.makedirs('model/logs/tensorboard', exist_ok=True)
    
    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            patience=10,
            restore_best_weights=True,
            monitor='loss',
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor='loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7,
            verbose=1
        ),
        tf.keras.callbacks.ModelCheckpoint(
            'model/checkpoints/best_model.keras',
            monitor='loss',
            save_best_only=True,
            verbose=1
        ),
        tf.keras.callbacks.CSVLogger(
            'model/logs/training.log',
            separator=',',
            append=True
        ),
        tf.keras.callbacks.TensorBoard(
            log_dir='model/logs/tensorboard',
            histogram_freq=0
        )
    ]
    
    print("✅ Callbacks configurados:")
    print("  - EarlyStopping (patience=10)")
    print("  - ReduceLROnPlateau")
    print("  - ModelCheckpoint")
    print("  - CSVLogger")
    print("  - TensorBoard")

    # ==================== PASO 4: ENTRENAR ====================
    print("\n🎯 PASO 4: Entrenando modelo CNN-LSTM")
    print("=" * 70)
    print(f"⚙️ Configuración:")
    print(f"  - Épocas: {epochs}")
    print(f"  - Batch size: {batch_size}")
    print(f"  - Steps/época: {steps_per_epoch}")
    print("=" * 70)
    
    try:
        # Keras 3 no usa workers/use_multiprocessing
        history = model_train.fit(
            train_generator,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )
        
        print("\n✅ Entrenamiento completado exitosamente!")
        
        # Resumen
        print("\n📈 Resumen:")
        print(f"  - Pérdida inicial: {history.history['loss'][0]:.4f}")
        print(f"  - Pérdida final: {history.history['loss'][-1]:.4f}")
        mejora = (history.history['loss'][0] - history.history['loss'][-1]) / history.history['loss'][0] * 100
        print(f"  - Mejora: {mejora:.2f}%")
        
    except KeyboardInterrupt:
        print("\n⚠️ Entrenamiento interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error durante entrenamiento: {str(e)}")
        import traceback
        traceback.print_exc()
        return

    # ==================== PASO 5: GUARDAR MODELOS ====================
    print("\n💾 PASO 5: Guardando modelos")
    print("-" * 70)
    
    try:
        save_model(model_train, "model/saved_model/modelo_entrenado.keras")
        save_model(model, "model/saved_model/modelo_inferencia.keras")
        print("✅ Modelos guardados exitosamente")
    except Exception as e:
        print(f"⚠️ Error al guardar: {str(e)}")

    # ==================== PASO 6: EVALUACIÓN ====================
    print("\n📊 PASO 6: Evaluación de ejemplo")
    print("-" * 70)
    
    ref = "transcripción automática del siglo xviii"
    hyp = "transcripsion automatica del siglo xviii"
    
    cer = calculate_cer(ref, hyp)
    wer = calculate_wer(ref, hyp)
    
    print(f"Referencia: '{ref}'")
    print(f"Hipótesis:  '{hyp}'")
    print(f"\nMétricas:")
    print(f"  - CER: {cer:.2%}")
    print(f"  - WER: {wer:.2%}")
    
    # ==================== RESUMEN FINAL ====================
    print("\n" + "=" * 70)
    print("🎉 PIPELINE COMPLETADO - TICKET SP-2-T5 ✅")
    print("=" * 70)
    print("\n✅ Criterios de aceptación cumplidos:")
    print("  ✓ Arquitectura CNN codificada (3 bloques conv)")
    print("  ✓ Arquitectura LSTM codificada (2 capas bidireccionales)")
    print("  ✓ Modelo híbrido ensamblado y compilado correctamente")
    print("\n💡 Próximos pasos:")
    print("  1. Revisar logs: model/logs/training.log")
    print("  2. TensorBoard: tensorboard --logdir model/logs/tensorboard")
    print("  3. Mejor modelo: model/checkpoints/best_model.keras")
    print("=" * 70 + "\n")


def entrenar_rapido(epochs=5, batch_size=4):
    """Entrenamiento rápido para pruebas"""
    print("🚀 MODO RÁPIDO (Solo para verificar que funciona)")
    print("=" * 70 + "\n")
    
    ejecutar_sistema(
        batch_size=batch_size,
        epochs=epochs,
        max_lines_per_doc=5
    )


if __name__ == "__main__":
    # Entrenar
    ejecutar_sistema()
    
    # O modo rápido:
    # entrenar_rapido()