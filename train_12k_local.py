#!/usr/bin/env python3
"""
ENTRENAMIENTO COMPLETO - 15,553 líneas
Script COMPLETAMENTE AISLADO sin imports problemáticos
"""

import sys
import os
import numpy as np
from PIL import Image
import tensorflow as tf
from tensorflow.keras import layers, models, backend as K

# Configurar GPU
tf.config.set_visible_devices([], 'GPU')  # Forzar CPU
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
    # Remover caracteres no soportados
    result = []
    for char in text:
        if char in char_to_num:
            result.append(char)
    return ''.join(result)


def text_to_labels(text, char_to_num, max_length):
    """Convertir texto a labels"""
    labels = []
    for char in text:
        if char in char_to_num:
            labels.append(char_to_num[char])
    return labels[:max_length]


# ==================== CARGAR DATASET ====================

def load_lines_dataset(base_path, img_width, img_height, max_samples=None):
    """
    Cargar dataset de líneas segmentadas
    """
    images_dir = os.path.join(base_path, 'images')
    transcriptions_dir = os.path.join(base_path, 'transcriptions_clean')

    print(f"📂 Cargando desde: {images_dir}")
    print(f"📂 Transcripciones desde: {transcriptions_dir}")

    # Obtener archivos
    img_files = sorted([f for f in os.listdir(images_dir) if f.endswith('.png')])

    if max_samples:
        img_files = img_files[:max_samples]

    print(f"🔄 Cargando {len(img_files)} líneas...")

    images = []
    transcriptions = []
    loaded = 0

    for idx, img_file in enumerate(img_files):
        img_path = os.path.join(images_dir, img_file)
        txt_file = img_file.replace('.png', '.txt')
        txt_path = os.path.join(transcriptions_dir, txt_file)

        if not os.path.exists(txt_path):
            continue

        try:
            # Cargar imagen
            img = Image.open(img_path).convert('L')
            if img.size != (img_width, img_height):
                img = img.resize((img_width, img_height))
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=-1)

            # Cargar transcripción
            with open(txt_path, 'r', encoding='utf-8') as f:
                text = f.read().strip()

            if len(text) < 2:
                continue

            images.append(img_array)
            transcriptions.append(text)
            loaded += 1

            if (idx + 1) % 2000 == 0:
                print(f"   ✓ Cargadas {loaded} líneas...")

        except Exception as e:
            continue

    images = np.array(images)

    print(f"✅ Dataset cargado:")
    print(f"   - Líneas: {loaded}")
    print(f"   - Shape: {images.shape}")

    return images, transcriptions


# ==================== CREAR MODELO ====================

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

    # Reshape para RNN
    shape = x.shape
    x = layers.Permute((2, 1, 3))(x)
    new_shape = x.shape
    x = layers.Reshape(target_shape=(new_shape[1], new_shape[2] * new_shape[3]))(x)

    # LSTM
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True))(x)
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True))(x)

    # Output
    x = layers.Dense(num_classes, activation='softmax')(x)

    # CTC loss
    def ctc_lambda_func(args):
        y_pred, labels, input_length, label_length = args
        return K.ctc_batch_cost(labels, y_pred, input_length, label_length)

    loss_out = layers.Lambda(ctc_lambda_func, name='ctc_loss')([x, labels, input_length, label_length])

    model = models.Model(inputs=[input_img, labels, input_length, label_length], outputs=loss_out)

    return model


# ==================== MAIN ====================

print("\n" + "="*80)
print("🚀 ENTRENAMIENTO LOCAL - 12,000 LÍNEAS OHG")
print("   Objetivo: MENOR CER posible en CPU")
print("="*80 + "\n")

# Crear encoder
alphabet, char_to_num, num_to_char, blank_index = create_text_encoder()
num_classes = len(alphabet) + 1  # +1 para blank
print(f"✅ Alfabeto: {len(alphabet)} caracteres")
print(f"✅ Clases totales: {num_classes}")

# Cargar dataset
images, transcriptions = load_lines_dataset(
    base_path='data/ohg_dataset/lines',
    img_width=512,
    img_height=64,
    max_samples=12000  # 12,000 LÍNEAS - MÁXIMO LOCAL
)

print(f"\n✅ Total cargado: {len(images)} líneas")

# Verificación crítica
if len(images) < 1200:
    print(f"\n❌ ERROR: Solo se cargaron {len(images)} imágenes!")
    print(f"   Se esperaban al menos 1200 líneas")
    sys.exit(1)

# Preparar labels
max_label_length = 60
timesteps = 512 // 8  # 64
num_samples = len(images)

labels = np.full((num_samples, max_label_length), blank_index, dtype=np.int32)
label_length = np.zeros((num_samples, 1), dtype=np.int32)
input_length = np.full((num_samples, 1), timesteps, dtype=np.int32)

print(f"\n🏷️  Preparando labels...")
for i, text in enumerate(transcriptions):
    cleaned = clean_text(text, char_to_num)
    label_seq = text_to_labels(cleaned, char_to_num, max_label_length)
    actual_length = len(label_seq)
    label_length[i] = min(actual_length, max_label_length)
    if actual_length > 0:
        labels[i, :label_length[i, 0]] = label_seq[:label_length[i, 0]]

print(f"✅ Labels preparados: {labels.shape}")

# Crear modelo
print(f"\n🧠 Creando modelo...")
model = create_model_inline(
    img_height=64,
    img_width=512,
    num_channels=1,
    num_classes=num_classes,
    rnn_units=128
)

model.compile(optimizer='adam', loss={'ctc_loss': lambda y_true, y_pred: y_pred})
print(f"✅ Modelo creado y compilado")

# Entrenar
print(f"\n🚀 INICIANDO ENTRENAMIENTO")
print(f"   - Épocas: 200 (con Early Stopping)")
print(f"   - Batch size: 32")
print(f"   - Muestras: {len(images)}")
print(f"   - Tiempo estimado: 15-18 horas")
print("="*80 + "\n")

callbacks = [
    tf.keras.callbacks.ModelCheckpoint(
        'model/checkpoints/best_model.keras',
        monitor='val_loss',
        save_best_only=True,
        verbose=1
    ),
    tf.keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=10,
        verbose=1
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=5,
        verbose=1
    )
]

history = model.fit(
    x={
        'input_image': images,
        'labels': labels,
        'input_length': input_length,
        'label_length': label_length
    },
    y=np.zeros((len(images),)),
    batch_size=32,
    epochs=200,
    validation_split=0.2,
    callbacks=callbacks,
    verbose=1
)

# Guardar
model.save('model/saved_model/modelo_tesis_1500.keras')
print(f"\n✅ ENTRENAMIENTO COMPLETADO")
print(f"   Modelo guardado en: model/saved_model/modelo_tesis_1500.keras")