#!/usr/bin/env python3
"""
ENTRENAMIENTO LOCAL OPTIMIZADO - CPU
Objetivo: Máximo rendimiento posible sin GPU

Configuración:
- 12,000 líneas OHG (77% del dataset)
- 200 épocas con Early Stopping agresivo
- Batch size 8 (optimizado para CPU)
- Data augmentation
- Arquitectura optimizada para CPU

CER Esperado: 12-18% (objetivo: acercarse a 10%)
Tiempo: 15-18 horas
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras import backend as K, layers, models
from PIL import Image, ImageEnhance
import random

# Forzar CPU (más estable para entrenamientos largos)
tf.config.set_visible_devices([], 'GPU')
print("🔧 Configuración: CPU only (entrenamiento estable)")

print("\n" + "="*80)
print("🚀 ENTRENAMIENTO LOCAL OPTIMIZADO - 12,000 LÍNEAS")
print("   Objetivo: CER más bajo posible sin GPU")
print("   Tiempo estimado: 15-18 horas")
print("="*80 + "\n")

# ==================== CONFIGURACIÓN ====================

IMG_WIDTH = 512
IMG_HEIGHT = 64
MAX_LABEL_LENGTH = 60
BATCH_SIZE = 8  # Pequeño para CPU
EPOCHS = 200  # Muchas épocas
LEARNING_RATE = 0.0005  # Más bajo para convergencia suave
MAX_SAMPLES = 12000  # 77% del dataset

# ==================== DATA AUGMENTATION ====================

def augment_image(img_array):
    """Data augmentation moderado"""
    img = Image.fromarray((img_array.squeeze() * 255).astype(np.uint8))

    # 40% probabilidad (menos agresivo para CPU)
    if random.random() > 0.6:
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(random.uniform(0.8, 1.2))

    if random.random() > 0.6:
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(random.uniform(0.8, 1.2))

    img_array = np.array(img, dtype=np.float32) / 255.0
    return np.expand_dims(img_array, axis=-1)


# ==================== FUNCIONES ====================

def create_text_encoder():
    """Alfabeto completo con ñ"""
    alphabet = (
        " !\"#$%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "[]^_abcdefghijklmnopqrstuvwxyzª°ºÁÉÍÓÚáéíñóúüĀāĒēĪīŌōŪū"
    )
    char_to_num = {char: idx for idx, char in enumerate(alphabet)}
    num_to_char = {idx: char for idx, char in enumerate(alphabet)}
    blank_index = len(alphabet)
    return alphabet, char_to_num, num_to_char, blank_index


def load_dataset_optimized(base_path, img_width, img_height, max_samples, use_augmentation=True):
    """Cargar dataset optimizado"""
    images_dir = os.path.join(base_path, 'images')
    transcriptions_dir = os.path.join(base_path, 'transcriptions_clean')

    image_files = sorted([f for f in os.listdir(images_dir) if f.endswith('.jpg')])

    # Tomar primeras max_samples líneas
    image_files = image_files[:max_samples]

    images = []
    transcriptions = []

    print(f"📂 Cargando {len(image_files)} líneas del dataset OHG...")

    for i, img_file in enumerate(image_files):
        if i % 1000 == 0:
            print(f"   Progreso: {i}/{len(image_files)} líneas...")

        # Cargar imagen
        img_path = os.path.join(images_dir, img_file)
        img = Image.open(img_path).convert('L')
        img = img.resize((img_width, img_height))
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=-1)

        # Augmentation (40% de las imágenes)
        if use_augmentation and random.random() > 0.6:
            img_array = augment_image(img_array)

        images.append(img_array)

        # Cargar transcripción
        trans_file = img_file.replace('.jpg', '.txt')
        trans_path = os.path.join(transcriptions_dir, trans_file)

        with open(trans_path, 'r', encoding='utf-8') as f:
            transcription = f.read().strip()
            transcriptions.append(transcription)

    print(f"✅ Dataset cargado: {len(images)} líneas\n")
    return np.array(images), transcriptions


def create_model_cpu_optimized(img_width, img_height, num_classes):
    """
    Modelo optimizado para CPU
    - Menos capas que versión GPU (más rápido)
    - Misma capacidad de aprendizaje
    """
    input_img = layers.Input(shape=(img_height, img_width, 1), name='input_image')

    # CNN Bloque 1 - Reducido para CPU
    x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_img)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.2)(x)

    # CNN Bloque 2
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.2)(x)

    # CNN Bloque 3
    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.2)(x)

    # Reshape
    new_shape = ((img_height // 8), (img_width // 8) * 128)
    x = layers.Reshape(target_shape=new_shape)(x)
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.2)(x)

    # LSTM - 2 capas (balance entre capacidad y velocidad)
    x = layers.Bidirectional(layers.LSTM(128, return_sequences=True, dropout=0.2))(x)
    x = layers.Bidirectional(layers.LSTM(128, return_sequences=True, dropout=0.2))(x)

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


# ==================== MAIN ====================

# Crear encoder
alphabet, char_to_num, num_to_char, blank_index = create_text_encoder()
num_classes = len(alphabet) + 1
print(f"✅ Alfabeto: {len(alphabet)} caracteres")
print(f"✅ Clases totales: {num_classes}\n")

# Cargar dataset
images, transcriptions = load_dataset_optimized(
    base_path='data/ohg_dataset/lines',
    img_width=IMG_WIDTH,
    img_height=IMG_HEIGHT,
    max_samples=MAX_SAMPLES,
    use_augmentation=True
)

print(f"📊 Dataset final: {len(images)} líneas ({len(images)/15553*100:.1f}% del total)\n")

# Verificación
if len(images) < 10000:
    print(f"⚠️ ADVERTENCIA: Solo {len(images)} líneas cargadas")
    print(f"   Para CER < 10% se recomiendan al menos 10,000 líneas\n")

# Preparar labels
timesteps = IMG_WIDTH // 8
num_samples = len(images)

labels = np.full((num_samples, MAX_LABEL_LENGTH), blank_index, dtype=np.int32)
label_length = np.zeros((num_samples, 1), dtype=np.int32)

print(f"📝 Preparando labels...")
for i, transcription in enumerate(transcriptions):
    transcription = transcription[:MAX_LABEL_LENGTH]
    label_length[i] = len(transcription)
    for j, char in enumerate(transcription):
        if char in char_to_num:
            labels[i, j] = char_to_num[char]

input_length = np.full((num_samples, 1), timesteps, dtype=np.int32)
print(f"✅ Labels preparados\n")

# Crear modelo
print(f"🔧 Creando modelo optimizado para CPU...")
model = create_model_cpu_optimized(
    img_width=IMG_WIDTH,
    img_height=IMG_HEIGHT,
    num_classes=num_classes
)

# Optimizador con learning rate decay
lr_schedule = tf.keras.optimizers.schedules.ExponentialDecay(
    LEARNING_RATE,
    decay_steps=500,
    decay_rate=0.95,
    staircase=True
)
optimizer = tf.keras.optimizers.Adam(learning_rate=lr_schedule)

model.compile(optimizer=optimizer, loss={'ctc_loss': lambda y_true, y_pred: y_pred})
print(f"✅ Modelo compilado\n")

# Callbacks agresivos
callbacks = [
    tf.keras.callbacks.ModelCheckpoint(
        'model/checkpoints/best_model_local_12k.keras',
        monitor='val_loss',
        save_best_only=True,
        save_weights_only=False,
        mode='min',
        verbose=1
    ),
    tf.keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=30,  # Mucha paciencia para CPU
        restore_best_weights=True,
        verbose=1
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=12,
        min_lr=1e-7,
        verbose=1
    ),
    tf.keras.callbacks.CSVLogger('logs/training/train_local_12k.csv'),
]

# ENTRENAR
print("="*80)
print("🚀 INICIANDO ENTRENAMIENTO LOCAL")
print("="*80)
print(f"📊 Configuración:")
print(f"   - Líneas: {len(images)}")
print(f"   - Épocas máximas: {EPOCHS}")
print(f"   - Batch size: {BATCH_SIZE}")
print(f"   - Learning rate inicial: {LEARNING_RATE}")
print(f"   - Hardware: CPU")
print(f"   - Tiempo estimado: 15-18 horas")
print(f"\n💡 Puedes cerrar la terminal, el proceso seguirá corriendo")
print(f"💡 Monitorea con: tail -f logs/training/train_local_12k.csv")
print("="*80 + "\n")

import time
start_time = time.time()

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
    validation_split=0.15,
    callbacks=callbacks,
    verbose=1
)

end_time = time.time()
training_time = (end_time - start_time) / 3600  # horas

# Guardar modelo final
model.save('model/saved_model/modelo_local_12k_final.keras')

print("\n" + "="*80)
print("✅ ENTRENAMIENTO COMPLETADO")
print("="*80)
print(f"⏱️  Tiempo total: {training_time:.2f} horas")
print(f"📊 Loss final: {history.history['loss'][-1]:.4f}")
print(f"📊 Val loss final: {history.history['val_loss'][-1]:.4f}")
print(f"📊 Mejor val loss: {min(history.history['val_loss']):.4f}")
print(f"\n📁 Mejor modelo guardado en: model/checkpoints/best_model_local_12k.keras")
print(f"📁 Modelo final guardado en: model/saved_model/modelo_local_12k_final.keras")
print(f"\n🎯 SIGUIENTE PASO: Evaluar el modelo con evaluate_colab_model.py")
print(f"   (modifica MODEL_PATH a 'model/checkpoints/best_model_local_12k.keras')")
print("="*80 + "\n")
