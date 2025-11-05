"""
Sistema de tracking de experimentos para optimización del modelo (Ticket SP-2-T8)
Gestiona la ejecución, evaluación y comparación de múltiples experimentos
"""

import os
import json
import numpy as np
from datetime import datetime
import tensorflow as tf
from tensorflow import keras

from model.evaluate_model import calculate_cer, calculate_wer
from utils.text_utils import TextEncoder


class ExperimentTracker:
    """
    Gestiona experimentos de optimización de hiperparámetros
    Registra métricas, guarda modelos y compara resultados
    """

    def __init__(self, experiments_dir='experiments'):
        """
        Args:
            experiments_dir: Directorio donde se guardarán los resultados
        """
        self.experiments_dir = experiments_dir
        self.results_file = os.path.join(experiments_dir, 'experiment_results.json')
        self.text_encoder = TextEncoder()

        # Crear directorio si no existe
        os.makedirs(experiments_dir, exist_ok=True)

        # Cargar resultados previos si existen
        self.results = self._load_results()

    def _load_results(self):
        """Carga resultados de experimentos previos"""
        if os.path.exists(self.results_file):
            with open(self.results_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _save_results(self):
        """Guarda resultados actuales a archivo JSON"""
        with open(self.results_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)

    def start_experiment(self, experiment_config):
        """
        Inicia un nuevo experimento

        Args:
            experiment_config: Diccionario con configuración del experimento

        Returns:
            experiment_id: ID único del experimento
        """
        experiment_name = experiment_config['name']
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        experiment_id = f"{experiment_name}_{timestamp}"

        # Crear directorio para este experimento
        exp_dir = os.path.join(self.experiments_dir, experiment_id)
        os.makedirs(exp_dir, exist_ok=True)

        # Inicializar registro del experimento
        self.results[experiment_id] = {
            'config': experiment_config,
            'start_time': timestamp,
            'status': 'running',
            'exp_dir': exp_dir,
        }

        self._save_results()

        print(f"\n{'='*80}")
        print(f"🧪 EXPERIMENTO INICIADO: {experiment_id}")
        print(f"{'='*80}")
        print(f"📝 Descripción: {experiment_config.get('description', 'N/A')}")
        print(f"📁 Directorio: {exp_dir}")
        print(f"\n⚙️  Configuración:")
        for key, value in experiment_config.items():
            if key not in ['name', 'description']:
                print(f"   {key}: {value}")
        print(f"{'='*80}\n")

        return experiment_id

    def calculate_validation_metrics(self, model, val_images, val_transcriptions):
        """
        Calcula métricas en conjunto de validación

        Args:
            model: Modelo entrenado
            val_images: Imágenes de validación
            val_transcriptions: Transcripciones de referencia

        Returns:
            dict con métricas (CER, WER)
        """
        print("\n📊 Calculando métricas en conjunto de validación...")

        # Crear modelo de predicción (solo input de imagen)
        # Buscar la capa Dense antes de CTC loss
        dense_output = None
        for layer in reversed(model.layers):
            if isinstance(layer, tf.keras.layers.Dense):
                dense_output = layer.output
                break

        if dense_output is None:
            raise ValueError("No se encontró capa Dense en el modelo")

        # Buscar el input de imagen
        image_input = None
        for input_tensor in model.inputs:
            if 'input_image' in input_tensor.name:
                image_input = input_tensor
                break

        if image_input is None:
            raise ValueError("No se encontró input_image en el modelo")

        prediction_model = keras.Model(
            inputs=image_input,
            outputs=dense_output
        )

        # Realizar predicciones
        predictions = prediction_model.predict(val_images, verbose=0)

        # Decodificar predicciones usando CTC decode
        input_length = np.ones(predictions.shape[0]) * predictions.shape[1]
        decoded, _ = tf.keras.backend.ctc_decode(
            predictions,
            input_length,
            greedy=True
        )

        decoded = tf.keras.backend.get_value(decoded[0])

        # Calcular CER y WER
        cer_scores = []
        wer_scores = []

        for i, (pred_indices, reference_text) in enumerate(zip(decoded, val_transcriptions)):
            # Convertir predicción a texto
            pred_text = self.text_encoder.labels_to_text(pred_indices)

            # Limpiar referencia
            reference_text = self.text_encoder.clean_text(reference_text)

            # Calcular métricas
            cer = calculate_cer(reference_text, pred_text)
            wer = calculate_wer(reference_text, pred_text)

            cer_scores.append(cer)
            wer_scores.append(wer)

            # Mostrar algunas predicciones de ejemplo
            if i < 3:
                print(f"\n  Ejemplo {i+1}:")
                print(f"    Referencia: {reference_text[:80]}...")
                print(f"    Predicción: {pred_text[:80]}...")
                print(f"    CER: {cer:.4f}, WER: {wer:.4f}")

        avg_cer = np.mean(cer_scores)
        avg_wer = np.mean(wer_scores)

        print(f"\n✅ Métricas promedio:")
        print(f"   CER: {avg_cer:.4f} ({avg_cer*100:.2f}%)")
        print(f"   WER: {avg_wer:.4f} ({avg_wer*100:.2f}%)")

        return {
            'cer': float(avg_cer),
            'wer': float(avg_wer),
            'cer_percentage': float(avg_cer * 100),
            'wer_percentage': float(avg_wer * 100),
            'num_samples': len(val_transcriptions),
        }

    def finish_experiment(self, experiment_id, model, history, val_images, val_transcriptions):
        """
        Finaliza experimento, calcula métricas y guarda modelo

        Args:
            experiment_id: ID del experimento
            model: Modelo entrenado
            history: Historia del entrenamiento (keras History object)
            val_images: Imágenes de validación
            val_transcriptions: Transcripciones de validación
        """
        print(f"\n🏁 Finalizando experimento: {experiment_id}")

        exp_dir = self.results[experiment_id]['exp_dir']

        # Calcular métricas de validación
        metrics = self.calculate_validation_metrics(model, val_images, val_transcriptions)

        # Guardar modelo
        model_path = os.path.join(exp_dir, 'model.keras')
        model.save(model_path)
        print(f"💾 Modelo guardado en: {model_path}")

        # Guardar historia de entrenamiento
        history_dict = {key: [float(v) for v in values] for key, values in history.history.items()}
        history_path = os.path.join(exp_dir, 'training_history.json')
        with open(history_path, 'w') as f:
            json.dump(history_dict, f, indent=2)
        print(f"📈 Historia de entrenamiento guardada en: {history_path}")

        # Actualizar resultados
        self.results[experiment_id].update({
            'status': 'completed',
            'end_time': datetime.now().strftime('%Y%m%d_%H%M%S'),
            'metrics': metrics,
            'final_loss': float(history.history['loss'][-1]) if 'loss' in history.history else None,
            'model_path': model_path,
            'history_path': history_path,
        })

        self._save_results()

        # Mostrar resumen
        print(f"\n{'='*80}")
        print(f"✅ EXPERIMENTO COMPLETADO: {experiment_id}")
        print(f"{'='*80}")
        print(f"📊 CER: {metrics['cer_percentage']:.2f}%")
        print(f"📊 WER: {metrics['wer_percentage']:.2f}%")
        print(f"📊 Loss final: {self.results[experiment_id]['final_loss']:.4f}")
        print(f"{'='*80}\n")

    def get_best_experiment(self):
        """
        Encuentra el experimento con menor CER

        Returns:
            tuple: (experiment_id, experiment_data)
        """
        completed_experiments = {
            exp_id: data for exp_id, data in self.results.items()
            if data.get('status') == 'completed' and 'metrics' in data
        }

        if not completed_experiments:
            return None, None

        best_exp_id = min(
            completed_experiments.keys(),
            key=lambda exp_id: completed_experiments[exp_id]['metrics']['cer']
        )

        return best_exp_id, completed_experiments[best_exp_id]

    def save_best_model(self, output_path='models/best_model.keras'):
        """
        Guarda el mejor modelo encontrado

        Args:
            output_path: Ruta donde guardar el mejor modelo
        """
        best_exp_id, best_exp_data = self.get_best_experiment()

        if best_exp_id is None:
            print("❌ No hay experimentos completados")
            return None

        # Crear directorio si no existe
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Cargar y guardar el mejor modelo
        best_model_path = best_exp_data['model_path']
        model = keras.models.load_model(best_model_path)
        model.save(output_path)

        print(f"\n{'='*80}")
        print(f"🏆 MEJOR MODELO GUARDADO")
        print(f"{'='*80}")
        print(f"📝 Experimento: {best_exp_id}")
        print(f"📊 CER: {best_exp_data['metrics']['cer_percentage']:.2f}%")
        print(f"📊 WER: {best_exp_data['metrics']['wer_percentage']:.2f}%")
        print(f"💾 Guardado en: {output_path}")
        print(f"{'='*80}\n")

        return output_path

    def print_summary(self):
        """Imprime resumen de todos los experimentos"""
        print(f"\n{'='*80}")
        print(f"📋 RESUMEN DE EXPERIMENTOS")
        print(f"{'='*80}\n")

        if not self.results:
            print("No hay experimentos registrados\n")
            return

        completed = [exp for exp in self.results.values() if exp.get('status') == 'completed']

        print(f"Total de experimentos: {len(self.results)}")
        print(f"Completados: {len(completed)}\n")

        if completed:
            print(f"{'Experimento':<30} {'CER (%)':<10} {'WER (%)':<10} {'Loss':<10}")
            print(f"{'-'*70}")

            for exp_id, data in sorted(self.results.items()):
                if data.get('status') == 'completed':
                    cer = data['metrics']['cer_percentage']
                    wer = data['metrics']['wer_percentage']
                    loss = data.get('final_loss', 0)
                    print(f"{exp_id[:28]:<30} {cer:<10.2f} {wer:<10.2f} {loss:<10.4f}")

            # Mostrar el mejor
            best_exp_id, best_exp_data = self.get_best_experiment()
            if best_exp_id:
                print(f"\n🏆 Mejor experimento: {best_exp_id}")
                print(f"   CER: {best_exp_data['metrics']['cer_percentage']:.2f}%")
                print(f"   WER: {best_exp_data['metrics']['wer_percentage']:.2f}%")

        print(f"\n{'='*80}\n")
