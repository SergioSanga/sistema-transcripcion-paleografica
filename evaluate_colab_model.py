#!/usr/bin/env python3
"""
Evaluación del modelo entrenado en Colab
- Calcula CER y WER en conjunto de test
- Verifica si CER ≤ 10%
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras import backend as K, layers, models
from PIL import Image
import Levenshtein

print("\n" + "="*80)
print("📊 EVALUACIÓN MODELO COLAB - Issue SP-2-T8")
print("   Verificando CER ≤ 10%")
print("="*80 + "\n")

# ==================== CONFIGURACIÓN ====================

IMG_WIDTH = 512
IMG_HEIGHT = 64
MAX_LABEL_LENGTH = 60
MODEL_PATH = 'model/checkpoints/best_model_full_15k.keras'  # Descargado de Colab

# ==================== FUNCIONES ====================

def create_text_encoder():
    """Mismo alfabeto usado en entrenamiento"""
    alphabet = (
        " !\"#$%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "[]^_abcdefghijklmnopqrstuvwxyzª°ºÁÉÍÓÚáéíñóúüĀāĒēĪīŌōŪū"
    )
    char_to_num = {char: idx for idx, char in enumerate(alphabet)}
    num_to_char = {idx: char for idx, char in enumerate(alphabet)}
    blank_index = len(alphabet)
    return alphabet, char_to_num, num_to_char, blank_index


def load_test_dataset(base_path, img_width, img_height, max_samples=None):
    """Cargar conjunto de TEST (últimas 1,500 líneas)"""
    images_dir = os.path.join(base_path, 'images')
    transcriptions_dir = os.path.join(base_path, 'transcriptions_clean')

    image_files = sorted([f for f in os.listdir(images_dir) if f.endswith('.jpg')])

    # Tomar últimas 1,500 líneas como conjunto de test
    total = len(image_files)
    test_start = total - 1500
    test_files = image_files[test_start:]

    if max_samples:
        test_files = test_files[:max_samples]

    images = []
    transcriptions = []

    print(f"Cargando {len(test_files)} líneas de TEST...")

    for i, img_file in enumerate(test_files):
        if i % 500 == 0:
            print(f"  {i}/{len(test_files)}...")

        # Imagen
        img_path = os.path.join(images_dir, img_file)
        img = Image.open(img_path).convert('L')
        img = img.resize((img_width, img_height))
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=-1)
        images.append(img_array)

        # Transcripción
        trans_file = img_file.replace('.jpg', '.txt')
        trans_path = os.path.join(transcriptions_dir, trans_file)

        with open(trans_path, 'r', encoding='utf-8') as f:
            transcription = f.read().strip()
            transcriptions.append(transcription)

    print(f"✅ Cargadas {len(images)} líneas de test\n")
    return np.array(images), transcriptions


def create_model(img_width, img_height, num_classes, rnn_units=256):
    """Recrear arquitectura exacta del modelo entrenado"""
    input_img = layers.Input(shape=(img_height, img_width, 1), name='input_image')

    # CNN Bloque 1
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(input_img)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.25)(x)

    # CNN Bloque 2
    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.25)(x)

    # CNN Bloque 3
    x = layers.Conv2D(256, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(256, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.25)(x)

    # Reshape
    new_shape = ((img_height // 8), (img_width // 8) * 256)
    x = layers.Reshape(target_shape=new_shape)(x)
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.25)(x)

    # LSTM
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True, dropout=0.25))(x)
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True, dropout=0.25))(x)
    x = layers.Bidirectional(layers.LSTM(rnn_units // 2, return_sequences=True, dropout=0.25))(x)

    # Output
    x = layers.Dense(num_classes, activation='softmax', name='dense')(x)

    # CTC Loss
    labels = layers.Input(shape=(None,), name='labels', dtype='int32')
    input_length = layers.Input(shape=(1,), name='input_length', dtype='int32')
    label_length = layers.Input(shape=(1,), name='label_length', dtype='int32')

    loss_out = layers.Lambda(
        lambda inputs: K.ctc_batch_cost(inputs[0], inputs[1], inputs[2], inputs[3]),
        name='ctc_loss'
    )([labels, x, input_length, label_length])

    model = models.Model(
        inputs=[input_img, labels, input_length, label_length],
        outputs=loss_out
    )

    return model


def decode_predictions(predictions, num_to_char, blank_index):
    """Decodificar predicciones CTC"""
    decoded_texts = []

    for pred in predictions:
        # Greedy decoding
        indices = np.argmax(pred, axis=-1)

        # Eliminar duplicados consecutivos y blanks
        chars = []
        prev_idx = -1
        for idx in indices:
            if idx != prev_idx and idx != blank_index:
                if idx in num_to_char:
                    chars.append(num_to_char[idx])
            prev_idx = idx

        decoded_texts.append(''.join(chars))

    return decoded_texts


def calculate_cer(ground_truth, prediction):
    """Calcular Character Error Rate"""
    distance = Levenshtein.distance(ground_truth, prediction)
    cer = distance / len(ground_truth) if len(ground_truth) > 0 else 0
    return cer


def calculate_wer(ground_truth, prediction):
    """Calcular Word Error Rate"""
    gt_words = ground_truth.split()
    pred_words = prediction.split()
    distance = Levenshtein.distance(' '.join(gt_words), ' '.join(pred_words))
    wer = distance / len(' '.join(gt_words)) if len(gt_words) > 0 else 0
    return wer


# ==================== MAIN ====================

# Verificar que el modelo existe
if not os.path.exists(MODEL_PATH):
    print(f"❌ ERROR: Modelo no encontrado en {MODEL_PATH}")
    print(f"\nAsegúrate de:")
    print(f"1. Descargar 'best_model_full_15k.keras' desde Google Drive")
    print(f"2. Guardarlo en: {MODEL_PATH}")
    sys.exit(1)

# Encoder
alphabet, char_to_num, num_to_char, blank_index = create_text_encoder()
num_classes = len(alphabet) + 1

print(f"✅ Alfabeto: {len(alphabet)} caracteres")
print(f"✅ Clases: {num_classes}\n")

# Cargar dataset de TEST
test_images, test_transcriptions = load_test_dataset(
    base_path='data/ohg_dataset/lines',
    img_width=IMG_WIDTH,
    img_height=IMG_HEIGHT,
    max_samples=1500  # Evaluar en 1,500 líneas de test
)

print(f"✅ Test set: {len(test_images)} líneas\n")

# Cargar modelo
print(f"📥 Cargando modelo desde {MODEL_PATH}...")
model_full = create_model(
    img_width=IMG_WIDTH,
    img_height=IMG_HEIGHT,
    num_classes=num_classes,
    rnn_units=256
)

model_full.load_weights(MODEL_PATH)
print(f"✅ Modelo cargado\n")

# Crear modelo de inferencia
print(f"🔧 Creando modelo de inferencia...")
input_layer = model_full.input[0]
for layer in model_full.layers:
    if layer.name == 'dense':
        output_layer = layer.output
        break

prediction_model = tf.keras.models.Model(
    inputs=input_layer,
    outputs=output_layer
)
print(f"✅ Modelo de inferencia listo\n")

# Predecir
print(f"🔬 Generando predicciones en {len(test_images)} imágenes...")
predictions = prediction_model.predict(test_images, batch_size=32, verbose=1)
print(f"✅ Predicciones generadas\n")

# Decodificar
print(f"📝 Decodificando predicciones...")
decoded_predictions = decode_predictions(predictions, num_to_char, blank_index)
print(f"✅ Decodificación completa\n")

# Calcular métricas
print(f"📊 Calculando CER y WER...")
cer_values = []
wer_values = []

for i, (gt, pred) in enumerate(zip(test_transcriptions, decoded_predictions)):
    cer = calculate_cer(gt, pred)
    wer = calculate_wer(gt, pred)
    cer_values.append(cer)
    wer_values.append(wer)

avg_cer = np.mean(cer_values) * 100
avg_wer = np.mean(wer_values) * 100

# RESULTADOS FINALES
print("\n" + "="*80)
print("📊 RESULTADOS FINALES - Issue SP-2-T8")
print("="*80)
print(f"\n🎯 Character Error Rate (CER): {avg_cer:.2f}%")
print(f"🎯 Word Error Rate (WER): {avg_wer:.2f}%")
print(f"\n📈 Muestras evaluadas: {len(test_images)}")

# Verificar criterio de aceptación
print("\n" + "="*80)
print("✅ VERIFICACIÓN CRITERIO SP-2-T8")
print("="*80)

if avg_cer <= 10.0:
    print(f"✅ CER ≤ 10%: CUMPLIDO ({avg_cer:.2f}%)")
    print(f"\n🎉 ISSUE SP-2-T8 COMPLETADO EXITOSAMENTE")
else:
    print(f"❌ CER > 10%: NO CUMPLIDO ({avg_cer:.2f}%)")
    print(f"\n⚠️ Se necesita más entrenamiento o ajuste de hiperparámetros")

# Ejemplos
print("\n" + "="*80)
print("📝 EJEMPLOS DE PREDICCIONES")
print("="*80)

for i in range(min(10, len(test_transcriptions))):
    print(f"\nEjemplo {i+1}:")
    print(f"  GT:   {test_transcriptions[i]}")
    print(f"  PRED: {decoded_predictions[i]}")
    print(f"  CER:  {cer_values[i]*100:.2f}%")

print("\n" + "="*80)

# Guardar resultados
results_file = 'logs/evaluation/colab_model_results.txt'
os.makedirs('logs/evaluation', exist_ok=True)

with open(results_file, 'w', encoding='utf-8') as f:
    f.write("="*80 + "\n")
    f.write("EVALUACIÓN MODELO COLAB - Issue SP-2-T8\n")
    f.write("="*80 + "\n\n")
    f.write(f"CER: {avg_cer:.2f}%\n")
    f.write(f"WER: {avg_wer:.2f}%\n")
    f.write(f"Muestras: {len(test_images)}\n\n")
    f.write(f"Criterio CER ≤ 10%: {'CUMPLIDO' if avg_cer <= 10.0 else 'NO CUMPLIDO'}\n\n")
    f.write("="*80 + "\n")
    f.write("EJEMPLOS\n")
    f.write("="*80 + "\n\n")
    for i in range(min(50, len(test_transcriptions))):
        f.write(f"Ejemplo {i+1}:\n")
        f.write(f"  GT:   {test_transcriptions[i]}\n")
        f.write(f"  PRED: {decoded_predictions[i]}\n")
        f.write(f"  CER:  {cer_values[i]*100:.2f}%\n\n")

print(f"\n💾 Resultados guardados en: {results_file}")
print("="*80 + "\n")
