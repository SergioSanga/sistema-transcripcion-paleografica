import tensorflow as tf
import numpy as np
import editdistance

def calculate_cer(reference, hypothesis):
    """
    Calcula el CER (Character Error Rate) entre la transcripción de referencia y la generada.
    """
    ref_len = len(reference)
    if ref_len == 0:
        return 0.0 if len(hypothesis) == 0 else 1.0
    distance = editdistance.eval(reference, hypothesis)
    cer = distance / ref_len
    return cer

def calculate_wer(reference, hypothesis):
    """
    Calcula el WER (Word Error Rate) entre la transcripción de referencia y la generada.
    """
    ref_words = reference.split()
    hyp_words = hypothesis.split()
    ref_len = len(ref_words)
    if ref_len == 0:
        return 0.0 if len(hyp_words) == 0 else 1.0
    distance = editdistance.eval(ref_words, hyp_words)
    wer = distance / ref_len
    return wer

def evaluate_cnn_features(model, test_images):
    """
    Evalúa la extracción de características CNN
    """
    cnn_layer_outputs = []
    for layer in model.layers:
        if isinstance(layer, tf.keras.layers.Conv2D):
            intermediate_model = tf.keras.Model(inputs=model.input, 
                                             outputs=layer.output)
            cnn_layer_outputs.append(intermediate_model.predict(test_images))
    
    return cnn_layer_outputs

def evaluate_lstm_sequences(model, test_images):
    """
    Evalúa las secuencias LSTM
    """
    lstm_outputs = []
    for layer in model.layers:
        if isinstance(layer, tf.keras.layers.LSTM):
            intermediate_model = tf.keras.Model(inputs=model.input,
                                             outputs=layer.output)
            lstm_outputs.append(intermediate_model.predict(test_images))

    return lstm_outputs


def evaluate_model_detailed(model, images, transcriptions, text_encoder, num_samples=100):
    """
    Evalúa el modelo calculando CER y WER en un conjunto de muestras

    Args:
        model: Modelo entrenado
        images: Imágenes de validación
        transcriptions: Transcripciones ground truth
        text_encoder: Codificador de texto
        num_samples: Número de muestras a evaluar

    Returns:
        (cer_avg, wer_avg): Promedios de CER y WER
    """
    from utils.text_utils import decode_predictions

    num_samples = min(num_samples, len(images))

    # Obtener predicciones
    predictions = model.predict(images[:num_samples])

    # Decodificar predicciones
    decoded_preds = decode_predictions(predictions, text_encoder)

    # Calcular CER y WER para cada muestra
    cers = []
    wers = []

    for i in range(num_samples):
        ref = transcriptions[i]
        hyp = decoded_preds[i]

        cer = calculate_cer(ref, hyp)
        wer = calculate_wer(ref, hyp)

        cers.append(cer)
        wers.append(wer)

        # Mostrar algunos ejemplos
        if i < 3:
            print(f"  [{i+1}] Ground truth: '{ref}'")
            print(f"      Predicción:    '{hyp}'")
            print(f"      CER: {cer:.4f}, WER: {wer:.4f}")

    # Calcular promedios
    cer_avg = np.mean(cers) * 100  # Convertir a porcentaje
    wer_avg = np.mean(wers) * 100

    print(f"\n   CER promedio: {cer_avg:.2f}%")
    print(f"   WER promedio: {wer_avg:.2f}%")

    return cer_avg, wer_avg
