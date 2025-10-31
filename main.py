"""
Sistema de Transcripción Asistida - Documentos del Siglo XVIII
Arquitectura CNN-LSTM con CTC Loss

Ticket: SP-2-T5 - Implementación de la arquitectura del modelo CNN-LSTM
Autor: Sergio Sanga
Fecha: 2024
"""

import sys
import argparse
import numpy as np
from core.run_pipeline import ejecutar_sistema
from preprocessing.data_loader import OHGDataLoader
from model.cnn_lstm_ctc import create_model
from utils.text_utils import TextEncoder
from config.training_config import TrainingConfig


def prepare_labels(transcriptions, text_encoder, max_label_length, img_width):
    """
    Prepara las etiquetas para el entrenamiento con CTC

    Args:
        transcriptions: Lista de textos
        text_encoder: Instancia de TextEncoder
        max_label_length: Longitud máxima de label
        img_width: Ancho de la imagen (para calcular timesteps)

    Returns:
        labels, input_length, label_length
    """
    num_samples = len(transcriptions)

    # Inicializar arrays
    # IMPORTANTE: Padding con blank_index (num_classes - 1), NO con 0
    blank_index = text_encoder.get_num_classes() - 1
    labels = np.full((num_samples, max_label_length), blank_index, dtype=np.int32)
    label_length = np.zeros((num_samples, 1), dtype=np.int32)

    # Calcular timesteps (depende de las capas de pooling en CNN)
    # Con 3 MaxPooling(2,2), el width se reduce: 256 -> 128 -> 64 -> 32
    # Después del Permute y Reshape, timesteps = width/8 = 32
    timesteps = img_width // 8
    input_length = np.full((num_samples, 1), timesteps, dtype=np.int32)

    print(f"   - Timesteps calculados: {timesteps}")

    # Procesar cada transcripción
    for i, text in enumerate(transcriptions):
        # Convertir texto a labels
        label_seq = text_encoder.text_to_labels(text, max_length=max_label_length)

        # Guardar longitud real
        actual_length = len(label_seq)
        label_length[i] = min(actual_length, max_label_length)

        # Guardar labels SIN padding (el resto queda en 0 que es blank, pero CTC lo ignora)
        # IMPORTANTE: Solo guardamos hasta label_length, el resto debe quedar en 0
        if actual_length > 0:
            labels[i, :label_length[i, 0]] = label_seq[:label_length[i, 0]]
        # El resto de labels[i] ya está en 0 (blank/padding)

    return labels, input_length, label_length


def main():
    """Punto de entrada principal del sistema de transcripción"""
    parser = argparse.ArgumentParser(
        description='Sistema CNN-LSTM para Transcripción de Documentos del Siglo XVIII',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--quick',
        action='store_true',
        help='Modo rápido para pruebas (100 muestras, 5 epochs)'
    )

    parser.add_argument(
        '--test',
        action='store_true',
        help='Ejecutar suite de tests'
    )

    parser.add_argument(
        '--epochs',
        type=int,
        default=50,
        help='Número de epochs para entrenamiento'
    )

    parser.add_argument(
        '--batch-size',
        type=int,
        default=32,
        help='Tamaño del batch'
    )

    parser.add_argument(
        '--max-samples',
        type=int,
        default=None,
        help='Número máximo de muestras a cargar (None = todas)'
    )

    args = parser.parse_args()

    # Ejecutar tests si se solicita
    if args.test:
        print("\n🧪 Ejecutando suite de tests...")
        import unittest
        loader = unittest.TestLoader()
        suite = loader.discover('tests')
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        sys.exit(0 if result.wasSuccessful() else 1)

    print("\n" + "="*80)
    print("🔬 SISTEMA DE TRANSCRIPCIÓN ASISTIDA - DOCUMENTOS SIGLO XVIII")
    print("   Arquitectura: CNN-LSTM-CTC")
    print("   Dataset: OHG (Old Hispanic Girona)")
    print("="*80 + "\n")

    # ==================== CONFIGURAR GPU (SP-2-T6) ====================
    print("🎮 CONFIGURACIÓN DE GPU (Ticket SP-2-T6)")
    print("-" * 80)
    TrainingConfig.configure_gpu()

    # ==================== PASO 1: INICIALIZAR ENCODER ====================
    print("📝 PASO 1: Inicializando codificador de texto")
    print("-" * 80)
    text_encoder = TextEncoder()
    print(f"✅ Alfabeto configurado:")
    print(f"   - Caracteres: {len(text_encoder.alphabet)}")
    print(f"   - Clases totales (+ blank): {text_encoder.get_num_classes()}")
    print(f"   - Alfabeto: {text_encoder.alphabet[:50]}...")

    # ==================== PASO 2: CARGAR DATASET ====================
    print("\n📂 PASO 2: Cargando dataset OHG")
    print("-" * 80)

    # Configurar parámetros
    max_samples = 100 if args.quick else args.max_samples

    data_loader = OHGDataLoader(
        base_path='data/ohg_dataset/OHG',
        max_samples=max_samples,
        max_text_length=128
    )

    images, transcriptions = data_loader.load_dataset(verbose=True)

    # Mostrar estadísticas
    print(f"\n📊 Estadísticas del dataset:")
    print(f"   - Total de muestras: {len(images)}")
    print(f"   - Shape de imágenes: {images.shape}")
    print(f"   - Longitud promedio de texto: {np.mean([len(t) for t in transcriptions]):.1f} caracteres")
    print(f"   - Longitud máxima de texto: {max([len(t) for t in transcriptions])} caracteres")

    # Mostrar ejemplos
    print(f"\n📄 Ejemplos de transcripciones:")
    for i in range(min(3, len(transcriptions))):
        print(f"   [{i+1}] Original: {transcriptions[i][:100]}...")
        cleaned = text_encoder.clean_text(transcriptions[i])
        print(f"       Limpio:   {cleaned[:100]}...")

    # ==================== PASO 3: PREPARAR LABELS ====================
    print("\n🏷️  PASO 3: Preparando labels para CTC")
    print("-" * 80)

    # IMPORTANTE: max_label_length debe ser <= timesteps para CTC
    # timesteps = img_width // 8 = 256 // 8 = 32
    # Usaremos max_label_length = 30 para dejar margen
    max_label_length = 30
    labels, input_length, label_length = prepare_labels(
        transcriptions,
        text_encoder,
        max_label_length,
        img_width=256
    )

    print(f"✅ Labels preparados:")
    print(f"   - Shape labels: {labels.shape}")
    print(f"   - Shape input_length: {input_length.shape}")
    print(f"   - Shape label_length: {label_length.shape}")
    print(f"   - Timesteps: {input_length[0][0]}")
    print(f"   - Label length promedio: {np.mean(label_length):.1f}")

    # Debug: Mostrar algunos ejemplos
    print(f"\n🔍 Verificación de codificación:")
    for i in range(min(2, len(transcriptions))):
        original = transcriptions[i][:50]
        cleaned = text_encoder.clean_text(original)
        encoded_labels = labels[i][:label_length[i, 0]]
        decoded = text_encoder.labels_to_text(encoded_labels)

        print(f"\n   Muestra {i+1}:")
        print(f"   - Original:  {original}")
        print(f"   - Limpio:    {cleaned}")
        print(f"   - Decodificado: {decoded}")
        print(f"   - Match: {'✓' if cleaned == decoded else '✗'}")

    # ==================== PASO 4: CREAR MODELO ====================
    print("\n🧠 PASO 4: Creando modelo CNN-LSTM-CTC")
    print("-" * 80)

    model = create_model(
        img_height=64,
        img_width=256,
        num_channels=1,
        num_classes=text_encoder.get_num_classes(),
        rnn_units=128
    )

    print(f"✅ Modelo creado:")
    print(f"   - Input shape: (64, 256, 1)")
    print(f"   - Num classes: {text_encoder.get_num_classes()}")
    print(f"   - RNN units: 128")

    # ==================== PASO 5: CONFIGURAR ENTRENAMIENTO ====================
    print("\n⚙️  PASO 5: Configurando entrenamiento")
    print("-" * 80)

    epochs = 5 if args.quick else args.epochs
    batch_size = args.batch_size

    print(f"✅ Parámetros:")
    print(f"   - Épocas: {epochs}")
    print(f"   - Batch size: {batch_size}")
    print(f"   - Muestras totales: {len(images)}")
    print(f"   - Batches por época: {len(images) // batch_size}")

    # ==================== PASO 6: EJECUTAR PIPELINE ====================
    print("\n🚀 PASO 6: Iniciando entrenamiento")
    print("=" * 80)

    ejecutar_sistema(
        model_train=model,
        images=images,
        labels=labels,
        input_length=input_length,
        label_length=label_length,
        epochs=epochs,
        batch_size=batch_size
    )

    print("\n" + "="*80)
    print("✅ PROCESO COMPLETADO")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
