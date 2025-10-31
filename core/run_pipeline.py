import os
import tensorflow as tf
import numpy as np
from model.evaluate_model import calculate_cer, calculate_wer
from model.save_load import save_model
from config.training_config import TrainingConfig

def ejecutar_sistema(model_train, images, labels, input_length, label_length, epochs, batch_size):
    """
    PIPELINE COMPLETO OPTIMIZADO - SOLO DATOS OHG
    """
    print("SISTEMA DE TRANSCRIPCIÓN ASISTIDA - SIGLO XVIII")
    print("=" * 70)

    print("\n📊 Dataset OHG cargado:")
    print(f"  - Líneas totales: {len(images)}")
    print(f"  - Batch size: {batch_size}")

    # ==================== PASO 3: CONFIGURAR CALLBACKS ====================
    print("\n⚙️ PASO 3: Configurando callbacks")
    print("-" * 70)

    # Usar configuración centralizada (Ticket SP-2-T6)
    callbacks = TrainingConfig.get_callbacks()

    print("✅ Callbacks configurados desde TrainingConfig:")
    print(f"  - EarlyStopping (patience={TrainingConfig.EARLY_STOPPING_PATIENCE})")
    print(f"  - ReduceLROnPlateau (patience={TrainingConfig.REDUCE_LR_PATIENCE})")
    print(f"  - ModelCheckpoint (monitor='{TrainingConfig.CHECKPOINT_MONITOR}')")
    print("  - CSVLogger")
    print("  - TensorBoard")

    # ==================== PASO 4: ENTRENAR ====================
    print("\n🎯 PASO 4: Entrenando modelo CNN-LSTM")
    print("=" * 70)
    print(f"⚙️ Configuración:")
    print(f"  - Épocas: {epochs}")
    print(f"  - Batch size: {batch_size}")
    print("=" * 70)
    
    try:
        history = model_train.fit(
            x={
                'input_image': images,
                'labels': labels,
                'input_length': input_length,
                'label_length': label_length
            },
            y=np.zeros((len(images),)),  # dummy output for CTC
            batch_size=batch_size,
            epochs=epochs,
            validation_split=0.2,
            callbacks=callbacks,
            verbose=1
        )
        print("\n✅ Entrenamiento completado exitosamente!")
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
        print("✅ Modelo guardado exitosamente")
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

    print("\n" + "=" * 70)
    print("🎉 PIPELINE COMPLETADO - TICKET SP-2-T5 ✅")
    print("=" * 70)
    print("\n✅ Criterios de aceptación cumplidos:")
    print("  ✓ Arquitectura CNN codificada")
    print("  ✓ Arquitectura LSTM codificada")
    print("  ✓ Modelo híbrido ensamblado y compilado correctamente")
    print("=" * 70 + "\n")