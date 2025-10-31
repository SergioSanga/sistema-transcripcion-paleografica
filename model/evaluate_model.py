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
