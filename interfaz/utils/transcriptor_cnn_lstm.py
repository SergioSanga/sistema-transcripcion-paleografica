"""
Transcriptor usando modelo CNN-LSTM-CTC
Para tesis: Sistema de Transcripcion utilizando HTR, CNN y LSTM
"""
import os
import json
import pickle
from pathlib import Path
from datetime import datetime
import numpy as np
import cv2

# TensorFlow
try:
    import tensorflow as tf
    from tensorflow.keras import backend as K
    from tensorflow.keras.models import model_from_json
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    print("TensorFlow no disponible")


class TranscriptorCNNLSTM:
    """
    Transcriptor de manuscritos usando modelo CNN-LSTM-CTC
    Arquitectura para tesis con HTR, CNN y LSTM
    """

    def __init__(self, ruta_modelo=None):
        self.modelo = None
        self.text_encoder = None
        self.modelo_cargado = False
        self.nombre_modelo = "No cargado"

        # Configuracion por defecto
        self.img_height = 64
        self.img_width = 512
        self.time_steps = self.img_width // 8  # Despues de 3 MaxPooling

        # Carpeta para correcciones
        self.correcciones_dir = Path("data/correcciones_usuario")
        self.correcciones_dir.mkdir(parents=True, exist_ok=True)
        self.log_correcciones = self.correcciones_dir / "correcciones_log.json"

        if ruta_modelo:
            self.cargar_modelo(ruta_modelo)

    def cargar_modelo(self, ruta_modelo):
        """Carga modelo CNN-LSTM-CTC entrenado"""
        if not TF_AVAILABLE:
            print("TensorFlow no disponible")
            return False

        try:
            ruta = Path(ruta_modelo)
            print(f"Cargando modelo CNN-LSTM desde: {ruta}")

            # Cargar configuracion
            config_path = ruta / 'config.json'
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                self.img_height = config.get('img_height', 64)
                self.img_width = config.get('img_width', 512)
                self.time_steps = self.img_width // 8

            # Cargar encoder
            encoder_path = ruta / 'text_encoder.pkl'
            if encoder_path.exists():
                with open(encoder_path, 'rb') as f:
                    self.text_encoder = pickle.load(f)
                print(f"  Encoder cargado: {len(self.text_encoder.chars)} caracteres")
            else:
                print("  Encoder no encontrado, creando por defecto")
                self.text_encoder = self._crear_encoder_defecto()

            # Cargar modelo
            model_json_path = ruta / 'model_config.json'
            weights_path = ruta / 'modelo_prediccion.weights.h5'

            if model_json_path.exists() and weights_path.exists():
                with open(model_json_path, 'r') as f:
                    self.modelo = model_from_json(f.read())
                self.modelo.load_weights(str(weights_path))
                print("  Modelo cargado desde JSON + pesos")
            else:
                # Intentar cargar modelo completo
                keras_path = ruta / 'modelo_prediccion.keras'
                if keras_path.exists():
                    self.modelo = tf.keras.models.load_model(str(keras_path))
                    print("  Modelo cargado desde .keras")
                else:
                    print("  No se encontraron archivos de modelo")
                    return False

            self.modelo_cargado = True
            self.nombre_modelo = ruta.name
            print(f"Modelo CNN-LSTM cargado correctamente")
            return True

        except Exception as e:
            print(f"Error cargando modelo: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _crear_encoder_defecto(self):
        """Crea encoder por defecto"""
        class SimpleEncoder:
            def __init__(self):
                self.chars = list(' abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,;:!?()-/"')
                self.chars += list("'aeiouAEIOUnNaeiouAEIOUuU")
                seen = set()
                self.chars = [c for c in self.chars if not (c in seen or seen.add(c))]
                self.char_to_idx = {c: i for i, c in enumerate(self.chars)}
                self.idx_to_char = {i: c for i, c in enumerate(self.chars)}
                self.blank_idx = len(self.chars)

            def labels_to_text(self, labels):
                return ''.join(self.idx_to_char.get(i, '') for i in labels if i >= 0 and i < len(self.chars))

            def get_num_classes(self):
                return len(self.chars) + 1

        return SimpleEncoder()

    def preprocess_image(self, imagen):
        """Preprocesa imagen para el modelo"""
        # Cargar si es ruta
        if isinstance(imagen, (str, Path)):
            img = cv2.imread(str(imagen), cv2.IMREAD_GRAYSCALE)
        elif isinstance(imagen, np.ndarray):
            if len(imagen.shape) == 3:
                img = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
            else:
                img = imagen
        else:
            # PIL Image
            img = np.array(imagen.convert('L'))

        if img is None:
            return np.zeros((self.img_height, self.img_width, 1), dtype=np.float32)

        # Redimensionar manteniendo aspect ratio
        h, w = img.shape
        new_w = int(w * self.img_height / h)

        if new_w > self.img_width:
            new_w = self.img_width

        img = cv2.resize(img, (new_w, self.img_height))

        # Padding
        if new_w < self.img_width:
            pad = np.ones((self.img_height, self.img_width - new_w), dtype=np.uint8) * 255
            img = np.concatenate([img, pad], axis=1)

        # Normalizar
        img = img.astype(np.float32) / 255.0
        img = np.expand_dims(img, axis=-1)

        return img

    def decode_prediction(self, prediction):
        """Decodifica prediccion CTC"""
        # Greedy decoding
        input_len = np.array([prediction.shape[0]])
        decoded = K.ctc_decode(
            np.expand_dims(prediction, 0),
            input_len,
            greedy=True
        )[0][0]

        decoded_np = K.get_value(decoded)[0]
        text = self.text_encoder.labels_to_text(decoded_np)

        # Calcular confianza (promedio de max probs)
        probs = prediction
        if probs.shape[-1] > 0:
            max_probs = np.max(probs, axis=-1)
            confianza = float(np.mean(max_probs))
        else:
            confianza = 0.5

        return text, confianza

    def transcribir_imagen(self, imagen):
        """Transcribe una imagen de linea"""
        if not self.modelo_cargado:
            return {
                'texto': '[Modelo no cargado]',
                'confianza': 0.0,
                'requiere_revision': True,
                'error': 'Modelo no cargado'
            }

        try:
            # Preprocesar
            img = self.preprocess_image(imagen)
            img_batch = np.expand_dims(img, axis=0)

            # Predecir
            prediction = self.modelo.predict(img_batch, verbose=0)[0]

            # Decodificar
            texto, confianza = self.decode_prediction(prediction)

            requiere_revision = confianza < 0.7 or len(texto) < 3

            return {
                'texto': texto,
                'confianza': confianza,
                'requiere_revision': requiere_revision,
                'modelo': self.nombre_modelo
            }

        except Exception as e:
            print(f"Error en transcripcion: {e}")
            return {
                'texto': '[Error]',
                'confianza': 0.0,
                'requiere_revision': True,
                'error': str(e)
            }

    def transcribir_lote(self, imagenes, verbose=True):
        """Transcribe multiples imagenes"""
        resultados = []
        total = len(imagenes)

        for i, imagen in enumerate(imagenes):
            if verbose:
                print(f"  Transcribiendo {i+1}/{total}...", end='\r')
            resultado = self.transcribir_imagen(imagen)
            resultados.append(resultado)

        if verbose:
            print()

        return resultados

    def guardar_correccion(self, imagen_path, texto_original, texto_corregido, metadata=None):
        """Guarda correccion para aprendizaje activo"""
        try:
            timestamp = datetime.now().isoformat()

            correccion = {
                'timestamp': timestamp,
                'imagen_path': str(imagen_path),
                'texto_original': texto_original,
                'texto_corregido': texto_corregido,
                'fue_corregido': texto_original != texto_corregido,
                'metadata': metadata or {}
            }

            # Cargar log existente
            if self.log_correcciones.exists():
                with open(self.log_correcciones, 'r', encoding='utf-8') as f:
                    log = json.load(f)
            else:
                log = {'correcciones': [], 'stats': {'total': 0, 'corregidas': 0}}

            log['correcciones'].append(correccion)
            log['stats']['total'] += 1
            if correccion['fue_corregido']:
                log['stats']['corregidas'] += 1

            with open(self.log_correcciones, 'w', encoding='utf-8') as f:
                json.dump(log, f, ensure_ascii=False, indent=2)

            # Guardar para reentrenamiento
            if correccion['fue_corregido']:
                self._guardar_para_reentrenamiento(imagen_path, texto_corregido)

            return True

        except Exception as e:
            print(f"Error guardando correccion: {e}")
            return False

    def _guardar_para_reentrenamiento(self, imagen_path, texto_corregido):
        """Guarda muestra para futuro reentrenamiento"""
        try:
            import shutil

            reentrenamiento_dir = self.correcciones_dir / "reentrenamiento"
            lines_dir = reentrenamiento_dir / "lines"
            trans_dir = reentrenamiento_dir / "transcriptions"

            lines_dir.mkdir(parents=True, exist_ok=True)
            trans_dir.mkdir(parents=True, exist_ok=True)

            nombre_base = f"corr_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            ext = Path(imagen_path).suffix or '.png'

            nueva_imagen = lines_dir / f"{nombre_base}{ext}"
            shutil.copy2(imagen_path, nueva_imagen)

            nueva_trans = trans_dir / f"{nombre_base}.txt"
            with open(nueva_trans, 'w', encoding='utf-8') as f:
                f.write(texto_corregido)

        except Exception as e:
            print(f"Error guardando para reentrenamiento: {e}")

    def obtener_estadisticas_correcciones(self):
        """Obtiene estadisticas de correcciones"""
        if not self.log_correcciones.exists():
            return {
                'total_revisadas': 0,
                'total_corregidas': 0,
                'tasa_error': 0.0,
                'listas_para_reentrenar': 0
            }

        try:
            with open(self.log_correcciones, 'r', encoding='utf-8') as f:
                log = json.load(f)

            total = log['stats']['total']
            corregidas = log['stats']['corregidas']

            reentrenamiento_dir = self.correcciones_dir / "reentrenamiento" / "lines"
            listas = len(list(reentrenamiento_dir.glob('*'))) if reentrenamiento_dir.exists() else 0

            return {
                'total_revisadas': total,
                'total_corregidas': corregidas,
                'tasa_error': (corregidas / total * 100) if total > 0 else 0.0,
                'listas_para_reentrenar': listas
            }

        except Exception as e:
            return {'total_revisadas': 0, 'total_corregidas': 0, 'tasa_error': 0.0, 'listas_para_reentrenar': 0}

    def esta_disponible(self):
        """Verifica si el transcriptor esta listo"""
        return self.modelo_cargado and self.modelo is not None


# Instancia global
_transcriptor_cnn_lstm = None

def obtener_transcriptor_cnn_lstm(ruta_modelo=None):
    """Obtiene instancia global del transcriptor CNN-LSTM"""
    global _transcriptor_cnn_lstm

    if _transcriptor_cnn_lstm is None:
        _transcriptor_cnn_lstm = TranscriptorCNNLSTM()

        # Buscar modelo
        if ruta_modelo and os.path.exists(ruta_modelo):
            _transcriptor_cnn_lstm.cargar_modelo(ruta_modelo)
        else:
            posibles_rutas = [
                "models/modelo_cnn_lstm_tesis",
                "modelo_cnn_lstm_tesis",
                "../modelo_cnn_lstm_tesis",
                "c:/Users/SERGIO/OneDrive/Escritorio/tesis/sistema-transcripcion-paleografica-1/models/modelo_cnn_lstm_tesis",
            ]

            for ruta in posibles_rutas:
                if os.path.exists(ruta):
                    _transcriptor_cnn_lstm.cargar_modelo(ruta)
                    break

    return _transcriptor_cnn_lstm


if __name__ == "__main__":
    import sys

    print("Test del Transcriptor CNN-LSTM-CTC\n")

    transcriptor = obtener_transcriptor_cnn_lstm()

    if len(sys.argv) > 1:
        ruta_test = sys.argv[1]

        if os.path.exists(ruta_test):
            print(f"Transcribiendo: {ruta_test}")
            resultado = transcriptor.transcribir_imagen(ruta_test)

            print(f"\nResultado:")
            print(f"  Texto: {resultado['texto']}")
            print(f"  Confianza: {resultado['confianza']:.1%}")
        else:
            print(f"Archivo no encontrado: {ruta_test}")
    else:
        print("Uso: python transcriptor_cnn_lstm.py <ruta_imagen>")
        print(f"\nEstado: {'Disponible' if transcriptor.esta_disponible() else 'No disponible'}")
