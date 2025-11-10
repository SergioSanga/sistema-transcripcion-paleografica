#!/usr/bin/env python3
"""
EVALUACIÓN DEL MODELO 5K - Script aislado
Evalúa el modelo entrenado con 5,000 líneas
"""

import sys
import os
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras import layers, models, backend as K

# Configurar GPU
tf.config.set_visible_devices([], 'GPU')
print("GPU configurada: CPU only")

# ==================== FUNCIONES INLINE ====================

def create_text_encoder():
    """Crear codificador de texto inline"""
    alphabet = (
        " !\"#%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "[]_abcdefghijklmnopqrstuvwxyzª°ºÁÉÍÓÚáéíóúüĀāĒēĪīŌōŪū"
    )
    char_to_num = {char: idx for idx, char in enumerate(alphabet)}
    num_to_char = {idx: char for idx, char in enumerate(alphabet)}
    blank_index = len(alphabet)

    return alphabet, char_to_num, num_to_char, blank_index


def clean_text(text, char_to_num):
    """Limpiar texto"""
    result = []
    for char in text:
        if char in char_to_num:
            result.append(char)
    return ''.join(result)


def load_lines_dataset(base_path, img_width, img_height, max_samples=None):
    """Cargar dataset de líneas segmentadas"""
    images_dir = os.path.join(base_path, 'images')
    transcriptions_dir = os.path.join(base_path, 'transcriptions_clean')

    img_files = sorted([f for f in os.listdir(images_dir) if f.endswith('.png')])

    if max_samples:
        img_files = img_files[:max_samples]

    print(f"🔄 Cargando {len(img_files)} líneas...")

    images = []
    transcriptions = []

    for idx, img_file in enumerate(img_files):
        img_path = os.path.join(images_dir, img_file)
        txt_file = img_file.replace('.png', '.txt')
        txt_path = os.path.join(transcriptions_dir, txt_file)

        if not os.path.exists(txt_path):
            continue

        try:
            img = Image.open(img_path).convert('L')
            if img.size != (img_width, img_height):
                img = img.resize((img_width, img_height))
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=-1)

            with open(txt_path, 'r', encoding='utf-8') as f:
                text = f.read().strip()

            if len(text) < 2:
                continue

            images.append(img_array)
            transcriptions.append(text)

            if (idx + 1) % 1000 == 0:
                print(f"   ✓ Cargadas {len(images)} líneas...")

        except Exception as e:
            continue

    images = np.array(images)
    return images, transcriptions


def create_model_inline(img_height, img_width, num_channels, num_classes, rnn_units):
    """Crear modelo CNN-LSTM-CTC"""
    input_img = layers.Input(shape=(img_height, img_width, num_channels), name='input_image')
    labels = layers.Input(shape=(None,), dtype='int32', name='labels')
    input_length = layers.Input(shape=(1,), dtype='int32', name='input_length')
    label_length = layers.Input(shape=(1,), dtype='int32', name='label_length')

    # CNN
    x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_img)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)
    x = layers.Dropout(0.2)(x)

    # Reshape
    shape = x.shape
    x = layers.Permute((2, 1, 3))(x)
    new_shape = x.shape
    x = layers.Reshape(target_shape=(new_shape[1], new_shape[2] * new_shape[3]))(x)

    # LSTM
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True))(x)
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True))(x)

    # Output
    x = layers.Dense(num_classes, activation='softmax', name='dense')(x)

    # CTC loss
    def ctc_lambda_func(args):
        y_pred, labels, input_length, label_length = args
        return K.ctc_batch_cost(labels, y_pred, input_length, label_length)

    loss_out = layers.Lambda(ctc_lambda_func, name='ctc_loss')([x, labels, input_length, label_length])

    model = models.Model(inputs=[input_img, labels, input_length, label_length], outputs=loss_out)

    return model


def decode_batch_predictions(pred, num_to_char, blank_index):
    """Decodificar predicciones usando CTC greedy decoder"""
    input_len = np.ones(pred.shape[0]) * pred.shape[1]
    results = K.ctc_decode(pred, input_length=input_len, greedy=True)[0][0]

    output_texts = []
    for result in results:
        result = result.numpy()
        text = ""
        for idx in result:
            if idx != -1 and idx != blank_index:
                text += num_to_char.get(idx, "")
        output_texts.append(text)

    return output_texts


def calculate_cer(ground_truth, prediction):
    """Calcular Character Error Rate"""
    if len(ground_truth) == 0:
        return 100.0 if len(prediction) > 0 else 0.0

    # Levenshtein distance
    d = [[0] * (len(prediction) + 1) for _ in range(len(ground_truth) + 1)]

    for i in range(len(ground_truth) + 1):
        d[i][0] = i
    for j in range(len(prediction) + 1):
        d[0][j] = j

    for i in range(1, len(ground_truth) + 1):
        for j in range(1, len(prediction) + 1):
            cost = 0 if ground_truth[i-1] == prediction[j-1] else 1
            d[i][j] = min(
                d[i-1][j] + 1,      # deletion
                d[i][j-1] + 1,      # insertion
                d[i-1][j-1] + cost  # substitution
            )

    return (d[len(ground_truth)][len(prediction)] / len(ground_truth)) * 100


def calculate_wer(ground_truth, prediction):
    """Calcular Word Error Rate"""
    gt_words = ground_truth.split()
    pred_words = prediction.split()

    if len(gt_words) == 0:
        return 100.0 if len(pred_words) > 0 else 0.0

    # Levenshtein distance para palabras
    d = [[0] * (len(pred_words) + 1) for _ in range(len(gt_words) + 1)]

    for i in range(len(gt_words) + 1):
        d[i][0] = i
    for j in range(len(pred_words) + 1):
        d[0][j] = j

    for i in range(1, len(gt_words) + 1):
        for j in range(1, len(pred_words) + 1):
            cost = 0 if gt_words[i-1] == pred_words[j-1] else 1
            d[i][j] = min(
                d[i-1][j] + 1,
                d[i][j-1] + 1,
                d[i-1][j-1] + cost
            )

    return (d[len(gt_words)][len(pred_words)] / len(gt_words)) * 100


# ==================== MAIN ====================

print("\n" + "="*80)
print("📊 EVALUACIÓN MODELO 5,000 LÍNEAS")
print("="*80 + "\n")

# Crear encoder
alphabet, char_to_num, num_to_char, blank_index = create_text_encoder()
num_classes = len(alphabet) + 1
print(f"✅ Alfabeto: {len(alphabet)} caracteres")
print(f"✅ Clases totales: {num_classes}")

# Cargar dataset de test (1000 líneas no usadas en entrenamiento)
print(f"\n📂 Cargando dataset de test...")
images, transcriptions = load_lines_dataset(
    base_path='data/ohg_dataset/lines',
    img_width=512,
    img_height=64,
    max_samples=6000  # Cargar 6000 para usar las últimas 1000 como test
)

# Usar las últimas 1000 como test set
test_images = images[5000:]
test_transcriptions = transcriptions[5000:]

print(f"\n✅ Test set: {len(test_images)} líneas (índices 5000-6000)")

# Crear modelo vacío
print(f"\n🧠 Creando arquitectura del modelo...")
model_full = create_model_inline(
    img_height=64,
    img_width=512,
    num_channels=1,
    num_classes=num_classes,
    rnn_units=128
)

# Cargar pesos
print(f"📥 Cargando pesos desde best_model.keras...")
model_full.load_weights('model/checkpoints/best_model.keras')
print(f"✅ Pesos cargados")

# Crear modelo de inferencia (extraer del modelo completo)
print(f"\n🔧 Creando modelo de inferencia...")
# El modelo completo tiene 4 inputs, necesitamos solo input_image
# y el output antes de la lambda de CTC
input_layer = model_full.input[0]  # input_image
# Buscar la capa dense (antes del Lambda de CTC)
for layer in model_full.layers:
    if layer.name == 'dense':
        output_layer = layer.output
        break

prediction_model = tf.keras.models.Model(
    inputs=input_layer,
    outputs=output_layer
)
print(f"✅ Modelo de inferencia creado")

# Predecir
print(f"\n🔬 Generando predicciones en {len(test_images)} imágenes...")
predictions = prediction_model.predict(test_images, batch_size=32, verbose=1)
print(f"✅ Predicciones generadas: {predictions.shape}")

# Decodificar
print(f"\n🔤 Decodificando con CTC...")
decoded_texts = decode_batch_predictions(predictions, num_to_char, blank_index)
print(f"✅ {len(decoded_texts)} textos decodificados")

# Calcular métricas
print(f"\n📈 Calculando métricas...")
print("="*80)

cer_values = []
wer_values = []

for i, (gt_text, pred_text) in enumerate(zip(test_transcriptions, decoded_texts)):
    gt_cleaned = clean_text(gt_text, char_to_num)
    cer = calculate_cer(gt_cleaned, pred_text)
    wer = calculate_wer(gt_cleaned, pred_text)
    cer_values.append(cer)
    wer_values.append(wer)

    if i < 10:
        print(f"\n   Ejemplo {i+1}:")
        print(f"   GT:   {gt_cleaned[:70]}...")
        print(f"   Pred: {pred_text[:70]}...")
        print(f"   CER: {cer:.2f}% | WER: {wer:.2f}%")

avg_cer = np.mean(cer_values)
avg_wer = np.mean(wer_values)

# Resultados finales
print("\n" + "="*80)
print("📈 RESULTADOS FINALES - MODELO 5K LÍNEAS")
print("="*80)
print(f"✅ CER promedio: {avg_cer:.2f}%")
print(f"✅ WER promedio: {avg_wer:.2f}%")
print(f"✅ Precisión caracteres: {100 - avg_cer:.2f}%")
print(f"✅ Precisión palabras: {100 - avg_wer:.2f}%")

print(f"\n🎯 OBJETIVO: CER < 10%")
if avg_cer < 10:
    print(f"   ✅ OBJETIVO CUMPLIDO! CER = {avg_cer:.2f}%")
else:
    print(f"   ⚠️  No alcanzado. CER = {avg_cer:.2f}%")

print(f"\n📊 Estadísticas CER:")
print(f"   - Mínimo: {np.min(cer_values):.2f}%")
print(f"   - Máximo: {np.max(cer_values):.2f}%")
print(f"   - Mediana: {np.median(cer_values):.2f}%")
print(f"   - Desv. estándar: {np.std(cer_values):.2f}%")

print("\n" + "="*80)
print("✅ EVALUACIÓN COMPLETADA")
print("="*80 + "\n")
