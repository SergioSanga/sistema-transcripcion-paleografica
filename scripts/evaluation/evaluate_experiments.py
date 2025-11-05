#!/usr/bin/env python3
"""
EVALUACIÓN DE LOS 3 EXPERIMENTOS - Issue SP-2-T8
Compara CER y WER de los 3 modelos entrenados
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
        " !\"#$%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "[]^_abcdefghijklmnopqrstuvwxyzª°ºÁÉÍÓÚáéíñóúüĀāĒēĪīŌōŪū"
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


def load_lines_dataset(base_path, img_width, img_height, start_idx=0, end_idx=None):
    """Cargar dataset de líneas segmentadas"""
    images_dir = os.path.join(base_path, 'images')
    transcriptions_dir = os.path.join(base_path, 'transcriptions_clean')

    img_files = sorted([f for f in os.listdir(images_dir) if f.endswith('.png')])

    if end_idx:
        img_files = img_files[start_idx:end_idx]
    else:
        img_files = img_files[start_idx:]

    print(f"🔄 Cargando {len(img_files)} líneas (índices {start_idx}-{start_idx + len(img_files)})...")

    images = []
    transcriptions = []

    for img_file in img_files:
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
                d[i-1][j] + 1,
                d[i][j-1] + 1,
                d[i-1][j-1] + cost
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


def evaluate_model(model_path, test_images, test_transcriptions, char_to_num, num_to_char, blank_index, num_classes):
    """Evaluar un modelo específico"""

    print(f"\n📥 Cargando modelo desde: {model_path}")

    # Crear arquitectura
    model_full = create_model_inline(
        img_height=64,
        img_width=512,
        num_channels=1,
        num_classes=num_classes,
        rnn_units=128
    )

    # Cargar pesos
    try:
        model_full.load_weights(model_path)
        print(f"✅ Pesos cargados exitosamente")
    except Exception as e:
        print(f"❌ Error cargando pesos: {e}")
        return None, None

    # Crear modelo de inferencia
    input_layer = model_full.input[0]
    for layer in model_full.layers:
        if layer.name == 'dense':
            output_layer = layer.output
            break

    prediction_model = tf.keras.models.Model(
        inputs=input_layer,
        outputs=output_layer
    )

    # Predecir
    print(f"🔬 Generando predicciones...")
    predictions = prediction_model.predict(test_images, batch_size=32, verbose=0)

    # Decodificar
    print(f"🔤 Decodificando con CTC...")
    decoded_texts = decode_batch_predictions(predictions, num_to_char, blank_index)

    # Calcular métricas
    cer_values = []
    wer_values = []

    for gt_text, pred_text in zip(test_transcriptions, decoded_texts):
        gt_cleaned = clean_text(gt_text, char_to_num)
        cer = calculate_cer(gt_cleaned, pred_text)
        wer = calculate_wer(gt_cleaned, pred_text)
        cer_values.append(cer)
        wer_values.append(wer)

    avg_cer = np.mean(cer_values)
    avg_wer = np.mean(wer_values)

    return avg_cer, avg_wer


# ==================== MAIN ====================

print("\n" + "="*80)
print("📊 EVALUACIÓN DE LOS 3 EXPERIMENTOS - Issue SP-2-T8")
print("="*80 + "\n")

# Crear encoder
alphabet, char_to_num, num_to_char, blank_index = create_text_encoder()
num_classes = len(alphabet) + 1
print(f"✅ Alfabeto: {len(alphabet)} caracteres")
print(f"✅ Clases totales: {num_classes}")

# Cargar dataset de TEST (últimas 1000 líneas no vistas en ningún experimento)
print(f"\n📂 Cargando dataset de TEST (no visto en entrenamiento)...")
test_images, test_transcriptions = load_lines_dataset(
    base_path='data/ohg_dataset/lines',
    img_width=512,
    img_height=64,
    start_idx=6000,  # Después de las 5000 líneas usadas
    end_idx=7000     # 1000 líneas de test
)

print(f"✅ Test set: {len(test_images)} líneas")

# Definir modelos a evaluar
experiments = [
    {
        'name': 'Experimento 1',
        'description': '1,500 líneas, 20 épocas, batch=32',
        'path': 'model/checkpoints/best_model.keras'
    },
    {
        'name': 'Experimento 2',
        'description': '3,000 líneas, 30 épocas, batch=32',
        'path': 'model/checkpoints/best_model_exp2_3k.keras'
    },
    {
        'name': 'Experimento 3',
        'description': '5,000 líneas, 15 épocas, batch=16',
        'path': 'model/checkpoints/best_model_exp3_5k.keras'
    }
]

# Evaluar cada experimento
results = []

for exp in experiments:
    print(f"\n{'='*80}")
    print(f"🔬 {exp['name']}: {exp['description']}")
    print(f"{'='*80}")

    if not os.path.exists(exp['path']):
        print(f"⚠️  Modelo no encontrado: {exp['path']}")
        results.append({
            'name': exp['name'],
            'cer': None,
            'wer': None
        })
        continue

    avg_cer, avg_wer = evaluate_model(
        exp['path'],
        test_images,
        test_transcriptions,
        char_to_num,
        num_to_char,
        blank_index,
        num_classes
    )

    if avg_cer is not None:
        print(f"\n📈 RESULTADOS:")
        print(f"   CER: {avg_cer:.2f}%")
        print(f"   WER: {avg_wer:.2f}%")
        print(f"   Precisión caracteres: {100 - avg_cer:.2f}%")

        results.append({
            'name': exp['name'],
            'description': exp['description'],
            'cer': avg_cer,
            'wer': avg_wer
        })

# ==================== COMPARACIÓN FINAL ====================

print("\n\n" + "="*80)
print("📊 COMPARACIÓN FINAL DE LOS 3 EXPERIMENTOS")
print("="*80 + "\n")

print(f"{'Experimento':<20} {'Configuración':<35} {'CER':<10} {'WER':<10} {'Estado':<15}")
print("-" * 90)

best_cer = float('inf')
best_exp = None

for result in results:
    if result['cer'] is not None:
        cer_str = f"{result['cer']:.2f}%"
        wer_str = f"{result['wer']:.2f}%"

        if result['cer'] < 10:
            status = "✅ CER < 10%"
        else:
            status = "⚠️  CER >= 10%"

        if result['cer'] < best_cer:
            best_cer = result['cer']
            best_exp = result

        print(f"{result['name']:<20} {result['description']:<35} {cer_str:<10} {wer_str:<10} {status:<15}")
    else:
        print(f"{result['name']:<20} {'No disponible':<35} {'N/A':<10} {'N/A':<10} {'❌ No evaluado':<15}")

# Mejor modelo
if best_exp:
    print("\n" + "="*80)
    print("🏆 MEJOR MODELO SELECCIONADO")
    print("="*80)
    print(f"✅ {best_exp['name']}")
    print(f"   Configuración: {best_exp['description']}")
    print(f"   CER: {best_exp['cer']:.2f}%")
    print(f"   WER: {best_exp['wer']:.2f}%")
    print(f"   Precisión: {100 - best_exp['cer']:.2f}%")

    if best_cer < 10:
        print(f"\n✅ CRITERIO DE ACEPTACIÓN CUMPLIDO: CER < 10%")
    else:
        print(f"\n⚠️  CRITERIO DE ACEPTACIÓN NO CUMPLIDO: CER = {best_cer:.2f}% >= 10%")

print("\n" + "="*80)
print("✅ EVALUACIÓN COMPLETADA")
print("="*80 + "\n")
