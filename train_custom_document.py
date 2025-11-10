#!/usr/bin/env python3
"""
ENTRENAMIENTO CON TU DOCUMENTO COLONIAL
Script optimizado para manuscritos del siglo XVIII transcritos manualmente
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras import backend as K, layers, models
from PIL import Image

# Configurar CPU
tf.config.set_visible_devices([], 'GPU')
print("🔧 CPU only mode")

print("\n" + "="*80)
print("📜 ENTRENAMIENTO CON DOCUMENTO COLONIAL REAL")
print("   Manuscrito siglo XVIII - Transcripción manual")
print("="*80 + "\n")

# ==================== CONFIGURACIÓN ====================

IMG_WIDTH = 512
IMG_HEIGHT = 64
MAX_LABEL_LENGTH = 60
BATCH_SIZE = 8  # Batch pequeño para dataset pequeño
EPOCHS = 100     # Más épocas para dataset pequeño
LEARNING_RATE = 0.0005

# ==================== FUNCIONES ====================

def create_text_encoder():
    """Alfabeto español con caracteres coloniales"""
    alphabet = (
        " !\"#$%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        "[]^_abcdefghijklmnopqrstuvwxyzª°ºÁÉÍÓÚáéíñóúüĀāĒēĪīŌōŪū"
    )
    char_to_num = {char: idx for idx, char in enumerate(alphabet)}
    num_to_char = {idx: char for idx, char in enumerate(alphabet)}
    blank_index = len(alphabet)
    return alphabet, char_to_num, num_to_char, blank_index


def load_custom_dataset(base_path, img_width, img_height):
    """Cargar dataset del documento colonial transcrito"""
    images_dir = os.path.join(base_path, 'images')
    transcriptions_dir = os.path.join(base_path, 'transcriptions')

    if not os.path.exists(images_dir):
        print(f"❌ ERROR: No existe {images_dir}")
        print(f"\n💡 PRIMERO debes segmentar tu documento:")
        print(f"   python3 preprocessing/manual_segmenter.py")
        sys.exit(1)

    if not os.path.exists(transcriptions_dir):
        print(f"❌ ERROR: No existe {transcriptions_dir}")
        print(f"\n💡 PRIMERO debes transcribir las líneas:")
        print(f"   python3 transcribe.py")
        sys.exit(1)

    print(f"📂 Cargando desde: {images_dir}")
    print(f"📂 Transcripciones desde: {transcriptions_dir}")

    image_files = sorted([f for f in os.listdir(images_dir) if f.endswith('.png')])

    print(f"\n🔍 Encontradas {len(image_files)} imágenes")

    images = []
    transcriptions = []
    skipped = 0

    for i, img_file in enumerate(image_files):
        # Imagen
        img_path = os.path.join(images_dir, img_file)

        # Transcripción
        trans_file = img_file.replace('.png', '.txt')
        trans_path = os.path.join(transcriptions_dir, trans_file)

        # Verificar si está transcrita
        if not os.path.exists(trans_path):
            skipped += 1
            continue

        with open(trans_path, 'r', encoding='utf-8') as f:
            transcription = f.read().strip()

        # Saltar si está vacía
        if len(transcription) < 2:
            skipped += 1
            continue

        # Cargar imagen
        img = Image.open(img_path).convert('L')
        img = img.resize((img_width, img_height))
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=-1)

        images.append(img_array)
        transcriptions.append(transcription)

        if (i + 1) % 10 == 0:
            print(f"   Cargadas: {len(images)} líneas...")

    print(f"\n✅ Dataset cargado:")
    print(f"   - Líneas válidas: {len(images)}")
    print(f"   - Líneas sin transcribir: {skipped}")

    if len(images) < 10:
        print(f"\n⚠️  ADVERTENCIA: Solo {len(images)} líneas transcritas")
        print(f"   Recomendado: Mínimo 50 líneas para CER < 20%")
        print(f"   Óptimo: 100-150 líneas para CER < 10%")
        response = input(f"\n¿Continuar con {len(images)} líneas? (s/n): ")
        if response.lower() != 's':
            sys.exit(0)

    return np.array(images), transcriptions


def clean_text(text, char_to_num):
    """Limpiar texto - remover caracteres no soportados"""
    result = []
    removed = []
    for char in text:
        if char in char_to_num:
            result.append(char)
        else:
            if char not in removed:
                removed.append(char)

    if removed:
        print(f"⚠️  Caracteres removidos: {removed}")

    return ''.join(result)


def create_model(img_width, img_height, num_classes):
    """Modelo CNN-LSTM-CTC optimizado para manuscritos históricos"""
    input_img = layers.Input(shape=(img_height, img_width, 1), name='input_image')

    # CNN - 3 bloques
    x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_img)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D((2, 2))(x)
    x = layers.Dropout(0.3)(x)

    # Reshape para RNN
    new_shape = ((img_height // 8), (img_width // 8) * 128)
    x = layers.Reshape(target_shape=new_shape)(x)
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.3)(x)

    # LSTM bidireccional - 2 capas
    x = layers.Bidirectional(layers.LSTM(128, return_sequences=True, dropout=0.25))(x)
    x = layers.Bidirectional(layers.LSTM(128, return_sequences=True, dropout=0.25))(x)

    # Output
    x = layers.Dense(num_classes, activation='softmax', name='output_dense')(x)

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


def prepare_data(images, transcriptions, char_to_num, img_width):
    """Preparar datos para entrenamiento"""
    labels = []
    max_label_len = 0

    # Convertir transcripciones a números
    for trans in transcriptions:
        trans_clean = clean_text(trans, char_to_num)
        label = [char_to_num[char] for char in trans_clean]
        labels.append(label)
        if len(label) > max_label_len:
            max_label_len = len(label)

    print(f"\n📊 Estadísticas del dataset:")
    print(f"   - Longitud máxima de transcripción: {max_label_len} caracteres")
    print(f"   - Promedio: {np.mean([len(l) for l in labels]):.1f} caracteres")

    # Padding de labels
    labels_padded = np.zeros((len(labels), max_label_len))
    for i, label in enumerate(labels):
        labels_padded[i, :len(label)] = label

    # Input lengths (después de CNN: width/8)
    input_length = np.ones((len(images), 1)) * (img_width // 8)

    # Label lengths
    label_length = np.array([[len(label)] for label in labels])

    return labels_padded, input_length, label_length


# ==================== MAIN ====================

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Entrenar modelo con documento colonial')
    parser.add_argument('--dataset', type=str, default='data/custom_dataset',
                       help='Ruta al dataset (default: data/custom_dataset)')
    parser.add_argument('--epochs', type=int, default=EPOCHS,
                       help=f'Número de épocas (default: {EPOCHS})')
    parser.add_argument('--batch', type=int, default=BATCH_SIZE,
                       help=f'Batch size (default: {BATCH_SIZE})')
    args = parser.parse_args()

    print("🚀 Iniciando entrenamiento con documento colonial...")
    print(f"   Dataset: {args.dataset}")
    print(f"   Épocas: {args.epochs}")
    print(f"   Batch size: {args.batch}")

    # Actualizar configuración
    EPOCHS = args.epochs
    BATCH_SIZE = args.batch

    # 1. Verificar que exista el dataset
    dataset_path = args.dataset
    if not os.path.exists(dataset_path):
        print(f"\n❌ ERROR: No existe {dataset_path}")
        print(f"\n📝 PASOS PARA PREPARAR TU DATASET:")
        print(f"   1. Segmentar tu documento:")
        print(f"      python3 preprocessing/manual_segmenter.py")
        print(f"   ")
        print(f"   2. Transcribir las líneas:")
        print(f"      python3 transcribe.py")
        print(f"   ")
        print(f"   3. Volver a ejecutar este script:")
        print(f"      python3 train_custom_document.py")
        sys.exit(1)

    # 2. Cargar dataset
    alphabet, char_to_num, num_to_char, blank_index = create_text_encoder()
    NUM_CLASSES = len(alphabet) + 1  # +1 para blank

    print(f"\n📚 Alfabeto: {len(alphabet)} caracteres")
    print(f"   Clases totales (con blank): {NUM_CLASSES}")

    images, transcriptions = load_custom_dataset(dataset_path, IMG_WIDTH, IMG_HEIGHT)

    # 3. Preparar datos
    labels, input_length, label_length = prepare_data(
        images, transcriptions, char_to_num, IMG_WIDTH
    )

    # 4. Split train/val (80/20)
    n_samples = len(images)
    n_train = int(0.8 * n_samples)

    indices = np.random.permutation(n_samples)
    train_idx = indices[:n_train]
    val_idx = indices[n_train:]

    print(f"\n📊 División de datos:")
    print(f"   - Entrenamiento: {len(train_idx)} líneas ({len(train_idx)/n_samples*100:.0f}%)")
    print(f"   - Validación: {len(val_idx)} líneas ({len(val_idx)/n_samples*100:.0f}%)")

    X_train = images[train_idx]
    y_train = labels[train_idx]
    input_len_train = input_length[train_idx]
    label_len_train = label_length[train_idx]

    X_val = images[val_idx]
    y_val = labels[val_idx]
    input_len_val = input_length[val_idx]
    label_len_val = label_length[val_idx]

    # 5. Crear modelo
    print(f"\n🏗️  Creando modelo CNN-LSTM-CTC...")
    model = create_model(IMG_WIDTH, IMG_HEIGHT, NUM_CLASSES)

    optimizer = tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE)
    model.compile(optimizer=optimizer, loss={'ctc_loss': lambda y_true, y_pred: y_pred})

    model.summary()

    # 6. Callbacks
    os.makedirs('model/checkpoints', exist_ok=True)
    os.makedirs('logs/training', exist_ok=True)

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            'model/checkpoints/best_model_custom.keras',
            monitor='val_loss',
            save_best_only=True,
            verbose=1
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=20,
            restore_best_weights=True,
            verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=10,
            min_lr=1e-6,
            verbose=1
        )
    ]

    # 7. Entrenar
    print(f"\n🚀 Iniciando entrenamiento...")
    print(f"   - Épocas máximas: {EPOCHS}")
    print(f"   - Batch size: {BATCH_SIZE}")
    print(f"   - Learning rate: {LEARNING_RATE}")
    print(f"   - Early stopping: patience=20")
    print(f"\n⏰ Tiempo estimado: {len(train_idx) // BATCH_SIZE * EPOCHS * 2 / 3600:.1f} horas\n")

    history = model.fit(
        {'input_image': X_train, 'labels': y_train,
         'input_length': input_len_train, 'label_length': label_len_train},
        {'ctc_loss': np.zeros(len(X_train))},
        batch_size=BATCH_SIZE,
        epochs=EPOCHS,
        validation_data=(
            {'input_image': X_val, 'labels': y_val,
             'input_length': input_len_val, 'label_length': label_len_val},
            {'ctc_loss': np.zeros(len(X_val))}
        ),
        callbacks=callbacks,
        verbose=1
    )

    # 8. Guardar modelo final
    print(f"\n💾 Guardando modelo final...")
    os.makedirs('model/saved_model', exist_ok=True)
    model.save('model/saved_model/modelo_colonial_custom.keras')

    # Guardar encoder
    import pickle
    with open('model/saved_model/text_encoder_custom.pkl', 'wb') as f:
        pickle.dump({
            'alphabet': alphabet,
            'char_to_num': char_to_num,
            'num_to_char': num_to_char,
            'blank_index': blank_index
        }, f)

    print(f"\n✅ ENTRENAMIENTO COMPLETADO")
    print(f"   Modelo guardado en: model/checkpoints/best_model_custom.keras")
    print(f"   Mejor val_loss: {min(history.history['val_loss']):.4f}")
    print(f"\n📊 SIGUIENTE PASO: Evaluar el modelo")
    print(f"   python3 evaluate_custom.py")
