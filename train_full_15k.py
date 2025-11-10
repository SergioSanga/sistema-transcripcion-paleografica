#!/usr/bin/env python3
"""
Entrenamiento COMPLETO para alcanzar CER < 10%
- Usa las 15,553 líneas completas del corpus OHG
- 150 épocas con callbacks optimizados
- Data augmentation agresivo
- Configuración optimizada para mejor CER
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras import backend as K, layers, models
from PIL import Image, ImageEnhance
import random

# Configurar para usar GPU si está disponible
print("GPU disponible:", tf.config.list_physical_devices('GPU'))

# ==================== CONFIGURACIÓN ====================

IMG_WIDTH = 512
IMG_HEIGHT = 64
MAX_LABEL_LENGTH = 60
BATCH_SIZE = 8  # Optimizado para CPU
EPOCHS = 200  # Muchas más épocas
LEARNING_RATE = 0.0005  # Más bajo para CPU
MAX_SAMPLES = 12000  # 77% del dataset

# ==================== DATA AUGMENTATION ====================

def augment_image(img_array):
    """Aplicar data augmentation aleatorio"""
    img = Image.fromarray((img_array.squeeze() * 255).astype(np.uint8))

    # 50% de probabilidad de aplicar cada transformación
    if random.random() > 0.5:
        # Ajuste de brillo
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(random.uniform(0.7, 1.3))

    if random.random() > 0.5:
        # Ajuste de contraste
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(random.uniform(0.7, 1.3))

    if random.random() > 0.5:
        # Añadir ruido gaussiano
        img_array = np.array(img, dtype=np.float32) / 255.0
        noise = np.random.normal(0, 0.01, img_array.shape)
        img_array = np.clip(img_array + noise, 0, 1)
        return np.expand_dims(img_array, axis=-1)

    img_array = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(img_array, axis=-1)

# ==================== FUNCIONES INLINE ====================

def create_text_encoder():
    """Crear codificador de texto"""
    alphabet = (
        " !\"#$%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "[]^_abcdefghijklmnopqrstuvwxyzª°ºÁÉÍÓÚáéíñóúüĀāĒēĪīŌōŪū"
    )
    char_to_num = {char: idx for idx, char in enumerate(alphabet)}
    num_to_char = {idx: char for idx, char in enumerate(alphabet)}
    blank_index = len(alphabet)
    return alphabet, char_to_num, num_to_char, blank_index


def load_full_dataset(base_path, img_width, img_height, max_samples=None, use_augmentation=False):
    """Cargar dataset OHG"""
    images_dir = os.path.join(base_path, 'images')
    transcriptions_dir = os.path.join(base_path, 'transcriptions_clean')

    image_files = sorted([f for f in os.listdir(images_dir) if f.endswith('.jpg')])

    # Limitar número de muestras si se especifica
    if max_samples:
        image_files = image_files[:max_samples]

    images = []
    transcriptions = []

    print(f"Cargando TODAS las {len(image_files)} líneas del corpus OHG...")

    for i, img_file in enumerate(image_files):
        if i % 1000 == 0:
            print(f"  Cargadas {i}/{len(image_files)} líneas...")

        # Cargar imagen
        img_path = os.path.join(images_dir, img_file)
        img = Image.open(img_path).convert('L')
        img = img.resize((img_width, img_height))
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=-1)

        # Aplicar augmentation si está activado
        if use_augmentation and random.random() > 0.5:
            img_array = augment_image(img_array)

        images.append(img_array)

        # Cargar transcripción
        trans_file = img_file.replace('.jpg', '.txt')
        trans_path = os.path.join(transcriptions_dir, trans_file)

        with open(trans_path, 'r', encoding='utf-8') as f:
            transcription = f.read().strip()
            transcriptions.append(transcription)

    print(f"✅ Total cargado: {len(images)} líneas")
    return np.array(images), transcriptions


def create_model(img_width, img_height, num_classes, rnn_units=256):
    """Crear modelo CNN-LSTM-CTC MEJORADO"""
    input_img = layers.Input(shape=(img_height, img_width, 1), name='input_image')

    # Bloque CNN 1 - MÁS PROFUNDO
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(input_img)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.25)(x)

    # Bloque CNN 2
    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.25)(x)

    # Bloque CNN 3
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

    # LSTM más profundas con MÁS unidades
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True, dropout=0.25))(x)
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True, dropout=0.25))(x)
    x = layers.Bidirectional(layers.LSTM(rnn_units // 2, return_sequences=True, dropout=0.25))(x)

    # Capa de salida
    x = layers.Dense(num_classes, activation='softmax', name='dense')(x)

    # Modelo con CTC loss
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


# ==================== MAIN ====================

print("\n" + "="*80)
print("🚀 ENTRENAMIENTO LOCAL - 12,000 LÍNEAS OHG")
print("   Objetivo: CER < 15% (óptimo local en CPU)")
print("="*80 + "\n")

# Crear encoder
alphabet, char_to_num, num_to_char, blank_index = create_text_encoder()
num_classes = len(alphabet) + 1
print(f"✅ Alfabeto: {len(alphabet)} caracteres")
print(f"✅ Clases totales: {num_classes}")

# Cargar dataset
images, transcriptions = load_full_dataset(
    base_path='data/ohg_dataset/lines',
    img_width=IMG_WIDTH,
    img_height=IMG_HEIGHT,
    max_samples=MAX_SAMPLES,  # 12,000 líneas
    use_augmentation=True  # ACTIVAR AUGMENTATION
)

print(f"\n✅ Total cargado: {len(images)} líneas")

# Verificación
if len(images) < 10000:
    print(f"\n⚠️ ADVERTENCIA: Solo se cargaron {len(images)} imágenes")
    print(f"   Se esperaban ~15,000 líneas para alcanzar CER < 10%")

# Preparar labels
timesteps = IMG_WIDTH // 8  # 64
num_samples = len(images)

labels = np.full((num_samples, MAX_LABEL_LENGTH), blank_index, dtype=np.int32)
label_length = np.zeros((num_samples, 1), dtype=np.int32)

for i, transcription in enumerate(transcriptions):
    transcription = transcription[:MAX_LABEL_LENGTH]
    label_length[i] = len(transcription)
    for j, char in enumerate(transcription):
        if char in char_to_num:
            labels[i, j] = char_to_num[char]

input_length = np.full((num_samples, 1), timesteps, dtype=np.int32)

print(f"\n✅ Labels preparados:")
print(f"   - Timesteps: {timesteps}")
print(f"   - Max label length: {MAX_LABEL_LENGTH}")
print(f"   - Samples: {num_samples}")

# Crear modelo MEJORADO
print(f"\n🔧 Creando modelo MEJORADO...")
model = create_model(
    img_width=IMG_WIDTH,
    img_height=IMG_HEIGHT,
    num_classes=num_classes,
    rnn_units=256  # MÁS unidades
)

# Optimizador con learning rate scheduler
initial_learning_rate = LEARNING_RATE
lr_schedule = tf.keras.optimizers.schedules.ExponentialDecay(
    initial_learning_rate,
    decay_steps=1000,
    decay_rate=0.96,
    staircase=True
)
optimizer = tf.keras.optimizers.Adam(learning_rate=lr_schedule)

model.compile(optimizer=optimizer, loss={'ctc_loss': lambda y_true, y_pred: y_pred})
print(f"✅ Modelo creado y compilado")

# Callbacks AGRESIVOS para CER < 10%
callbacks = [
    tf.keras.callbacks.ModelCheckpoint(
        'model/checkpoints/best_model_full_15k.keras',
        monitor='val_loss',
        save_best_only=True,
        save_weights_only=False,
        mode='min',
        verbose=1
    ),
    tf.keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=20,  # MÁS paciencia
        restore_best_weights=True,
        verbose=1
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=8,
        min_lr=1e-7,
        verbose=1
    ),
    tf.keras.callbacks.CSVLogger('logs/training/train_full_15k.csv'),
    tf.keras.callbacks.TensorBoard(log_dir='logs/tensorboard/full_15k')
]

# Entrenar
print(f"\n🚀 INICIANDO ENTRENAMIENTO COMPLETO")
print(f"   - Épocas: {EPOCHS}")
print(f"   - Batch size: {BATCH_SIZE}")
print(f"   - Muestras: {len(images)}")
print(f"   - Learning rate inicial: {LEARNING_RATE}")
print(f"   - Data augmentation: ACTIVADO")
print(f"   - Objetivo: CER < 10%")
print("="*80 + "\n")

history = model.fit(
    x={
        'input_image': images,
        'labels': labels,
        'input_length': input_length,
        'label_length': label_length
    },
    y=np.zeros((len(images),)),
    batch_size=BATCH_SIZE,
    epochs=EPOCHS,
    validation_split=0.15,  # 15% para validación
    callbacks=callbacks,
    verbose=1
)

# Guardar modelo final
model.save('model/saved_model/modelo_full_15k_final.keras')
print(f"\n✅ ENTRENAMIENTO COMPLETADO")
print(f"   Mejor modelo: model/checkpoints/best_model_full_15k.keras")
print(f"   Modelo final: model/saved_model/modelo_full_15k_final.keras")
