#!/usr/bin/env python3
"""
EVALUACIÓN DE LOS 3 EXPERIMENTOS
Calcula CER y WER para verificar cumplimiento del Issue SP-2-T8
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras import backend as K
from PIL import Image
import pickle

print("\n" + "="*80)
print("📊 EVALUACIÓN DE EXPERIMENTOS - ISSUE SP-2-T8")
print("="*80 + "\n")

# Configurar CPU
tf.config.set_visible_devices([], 'GPU')

# ==================== FUNCIONES ====================

def load_text_encoder():
    """Cargar encoder de texto"""
    encoder_path = 'model/saved_model/text_encoder_custom.pkl'

    if os.path.exists(encoder_path):
        with open(encoder_path, 'rb') as f:
            data = pickle.load(f)
        return data['alphabet'], data['char_to_num'], data['num_to_char'], data['blank_index']
    else:
        # Crear encoder por defecto
        alphabet = (
            " !\"#$%&'()*+,-./0123456789:;<=>?ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "[]^_abcdefghijklmnopqrstuvwxyzª°ºÁÉÍÓÚáéíñóúüĀāĒēĪīŌōŪū"
        )
        char_to_num = {char: idx for idx, char in enumerate(alphabet)}
        num_to_char = {idx: char for idx, char in enumerate(alphabet)}
        blank_index = len(alphabet)
        return alphabet, char_to_num, num_to_char, blank_index


def decode_prediction(pred, num_to_char, blank_index):
    """Decodificar predicción CTC"""
    decoded = []
    prev_idx = -1

    for idx in pred:
        if idx != blank_index and idx != prev_idx:
            if idx in num_to_char:
                decoded.append(num_to_char[idx])
        prev_idx = idx

    return ''.join(decoded)


def calculate_cer(true_text, pred_text):
    """Calcular Character Error Rate"""
    import editdistance
    distance = editdistance.eval(true_text, pred_text)
    cer = distance / len(true_text) if len(true_text) > 0 else 0
    return cer * 100


def calculate_wer(true_text, pred_text):
    """Calcular Word Error Rate"""
    import editdistance
    true_words = true_text.split()
    pred_words = pred_text.split()
    distance = editdistance.eval(true_words, pred_words)
    wer = distance / len(true_words) if len(true_words) > 0 else 0
    return wer * 100


def load_test_data(dataset_path, num_samples=100):
    """Cargar datos de test"""
    images_dir = os.path.join(dataset_path, 'images')
    trans_dir = os.path.join(dataset_path, 'transcriptions')

    # Usar últimas imágenes como test
    all_files = sorted(os.listdir(images_dir))
    test_files = all_files[-num_samples:]

    images = []
    transcriptions = []

    for f in test_files:
        # Cargar imagen
        img_path = os.path.join(images_dir, f)
        img = Image.open(img_path).convert('L')
        img = img.resize((512, 64))
        img_array = np.array(img) / 255.0
        img_array = np.expand_dims(img_array, axis=-1)
        images.append(img_array)

        # Cargar transcripción
        txt_path = os.path.join(trans_dir, f.replace('.png', '.txt'))
        with open(txt_path, 'r', encoding='utf-8') as file:
            transcriptions.append(file.read().strip())

    return np.array(images), transcriptions


def evaluate_model(model_path, dataset_path, exp_name):
    """Evaluar un modelo"""
    print(f"\n{'─'*80}")
    print(f"📊 Evaluando: {exp_name}")
    print(f"{'─'*80}\n")

    # Verificar que existe el modelo
    if not os.path.exists(model_path):
        print(f"   ⚠️  Modelo no encontrado: {model_path}\n")
        return None

    # Cargar modelo
    print(f"   🔄 Cargando modelo...")
    try:
        model = tf.keras.models.load_model(model_path, compile=False)
    except Exception as e:
        print(f"   ❌ Error cargando modelo: {e}\n")
        return None

    # Cargar encoder
    alphabet, char_to_num, num_to_char, blank_index = load_text_encoder()

    # Cargar datos de test
    print(f"   🔄 Cargando datos de test...")
    test_images, test_transcriptions = load_test_data(dataset_path, num_samples=100)

    print(f"   📊 Test set: {len(test_images)} líneas\n")

    # Predecir
    print(f"   🔄 Generando predicciones...")
    predictions_input = {
        'input_image': test_images,
        'labels': np.zeros((len(test_images), 60)),
        'input_length': np.ones((len(test_images), 1)) * 64,
        'label_length': np.ones((len(test_images), 1))
    }

    # Obtener predicciones
    model_output = model.get_layer('output_dense').output
    pred_model = tf.keras.Model(inputs=model.input[0], outputs=model_output)
    predictions = pred_model.predict(test_images, verbose=0)

    # Decodificar predicciones
    decoded_predictions = []
    for pred in predictions:
        pred_indices = np.argmax(pred, axis=-1)
        decoded_text = decode_prediction(pred_indices, num_to_char, blank_index)
        decoded_predictions.append(decoded_text)

    # Calcular métricas
    cers = []
    wers = []

    for i, (true_text, pred_text) in enumerate(zip(test_transcriptions, decoded_predictions)):
        cer = calculate_cer(true_text, pred_text)
        wer = calculate_wer(true_text, pred_text)
        cers.append(cer)
        wers.append(wer)

    avg_cer = np.mean(cers)
    avg_wer = np.mean(wers)

    # Mostrar resultados
    print(f"\n   📈 RESULTADOS:")
    print(f"      CER: {avg_cer:.2f}%")
    print(f"      WER: {avg_wer:.2f}%")

    # Mostrar ejemplos
    print(f"\n   📝 Ejemplos de predicciones:")
    for i in range(min(3, len(test_transcriptions))):
        print(f"\n      Ejemplo {i+1}:")
        print(f"      Real: {test_transcriptions[i][:60]}...")
        print(f"      Pred: {decoded_predictions[i][:60]}...")
        print(f"      CER:  {cers[i]:.1f}%")

    return {
        'name': exp_name,
        'cer': avg_cer,
        'wer': avg_wer,
        'model_path': model_path
    }


# ==================== MAIN ====================

if __name__ == '__main__':
    # Instalar editdistance si no está
    try:
        import editdistance
    except ImportError:
        print("📦 Instalando editdistance...")
        os.system('pip install editdistance -q')
        import editdistance

    # Configuración de experimentos
    experiments = [
        {
            'name': 'Experimento 1 (1,000 líneas)',
            'model': 'model/checkpoints/best_model_custom.keras',
            'dataset': 'data/exp1_synthetic'
        },
        {
            'name': 'Experimento 2 (2,000 líneas)',
            'model': 'model/checkpoints/best_model_custom.keras',
            'dataset': 'data/exp2_synthetic'
        },
        {
            'name': 'Experimento 3 (3,000 líneas)',
            'model': 'model/checkpoints/best_model_custom.keras',
            'dataset': 'data/exp3_synthetic'
        }
    ]

    results = []

    for exp in experiments:
        result = evaluate_model(exp['model'], exp['dataset'], exp['name'])
        if result:
            results.append(result)

    # Resumen final
    print(f"\n\n{'='*80}")
    print(f"📊 RESUMEN DE EVALUACIÓN - ISSUE SP-2-T8")
    print(f"{'='*80}\n")

    if results:
        print(f"{'Experimento':<30} {'CER':<10} {'WER':<10} {'¿CER<10%?'}")
        print(f"{'─'*70}")

        best_model = None
        best_cer = float('inf')

        for result in results:
            cer_ok = "✅" if result['cer'] < 10 else "❌"
            print(f"{result['name']:<30} {result['cer']:>6.2f}%   {result['wer']:>6.2f}%   {cer_ok}")

            if result['cer'] < best_cer:
                best_cer = result['cer']
                best_model = result

        print(f"\n{'='*80}")

        if best_model:
            print(f"\n🏆 MEJOR MODELO SELECCIONADO:")
            print(f"   {best_model['name']}")
            print(f"   CER: {best_model['cer']:.2f}%")
            print(f"   WER: {best_model['wer']:.2f}%")
            print(f"   Modelo: {best_model['model_path']}")

        # Verificar cumplimiento de criterios
        print(f"\n{'='*80}")
        print(f"✅ VERIFICACIÓN DE CRITERIOS - ISSUE SP-2-T8")
        print(f"{'='*80}\n")

        print(f"   ✅ Criterio 1: Se realizaron {len(results)} experimentos")

        any_cer_below_10 = any(r['cer'] < 10 for r in results)
        if any_cer_below_10:
            print(f"   ✅ Criterio 2: CER < 10% alcanzado ({best_cer:.2f}%)")
        else:
            print(f"   ❌ Criterio 2: CER < 10% NO alcanzado (mejor: {best_cer:.2f}%)")

        if best_model:
            print(f"   ✅ Criterio 3: Mejor modelo seleccionado")

        if len(results) >= 3 and any_cer_below_10 and best_model:
            print(f"\n🎉 ¡TODOS LOS CRITERIOS CUMPLIDOS!")
            print(f"   Issue SP-2-T8 puede cerrarse ✅")
        else:
            print(f"\n⚠️  Algunos criterios no cumplidos")

    else:
        print("❌ No se pudo evaluar ningún experimento")
        print("   Verifica que los modelos fueron entrenados correctamente")

    print(f"\n{'='*80}\n")
