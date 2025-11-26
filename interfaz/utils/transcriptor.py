"""
Módulo de transcripción usando modelo CNN-LSTM-CTC
Integra el modelo entrenado para transcribir líneas de texto
"""
import os
import numpy as np
import cv2
from pathlib import Path

# Imports de TensorFlow
try:
    import tensorflow as tf
    from tensorflow.keras import backend as K
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("⚠️ TensorFlow no disponible. Transcripción no funcionará.")


class TranscriptorHTR:
    """
    Transcriptor de manuscritos usando modelo CNN-LSTM-CTC
    """

    def __init__(self, ruta_modelo=None, ruta_encoder=None):
        """
        Args:
            ruta_modelo: Ruta al modelo entrenado (.keras)
            ruta_encoder: Ruta al encoder de texto (pickle)
        """
        self.modelo = None
        self.text_encoder = None
        self.modelo_cargado = False

        # Configuración de imagen
        self.img_height = 64
        self.img_width = 512  # Usar 512 para soportar textos largos

        # Cargar modelo si se proporciona ruta
        if ruta_modelo and os.path.exists(ruta_modelo):
            self.cargar_modelo(ruta_modelo, ruta_encoder)

    def cargar_modelo(self, ruta_modelo, ruta_encoder=None):
        """
        Carga modelo entrenado y encoder de texto

        Args:
            ruta_modelo: Ruta al archivo .keras del modelo
            ruta_encoder: Ruta al encoder (opcional, crea uno nuevo si no existe)

        Returns:
            True si se cargó exitosamente
        """
        if not TENSORFLOW_AVAILABLE:
            print("❌ TensorFlow no está disponible")
            return False

        try:
            # Cargar modelo
            print(f"📥 Cargando modelo desde: {ruta_modelo}")

            # Crear un modelo de predicción (sin CTC loss)
            from model.cnn_lstm_ctc import create_model

            # Cargar o crear text encoder
            if ruta_encoder and os.path.exists(ruta_encoder):
                import pickle
                with open(ruta_encoder, 'rb') as f:
                    self.text_encoder = pickle.load(f)
            else:
                # Crear encoder por defecto
                from utils.text_utils import TextEncoder
                self.text_encoder = TextEncoder()

            num_classes = self.text_encoder.get_num_classes()

            # Crear modelo completo (con CTC)
            modelo_completo = create_model(
                img_height=self.img_height,
                img_width=self.img_width,
                num_classes=num_classes
            )

            # Cargar pesos
            if os.path.exists(ruta_modelo):
                modelo_completo.load_weights(ruta_modelo)
                print(f"✅ Pesos cargados desde {ruta_modelo}")
            else:
                print(f"⚠️ No se encontró archivo de pesos: {ruta_modelo}")
                print("   Usando modelo sin entrenar (solo para testing)")

            # Crear modelo de predicción (solo input_img -> output)
            self.modelo = tf.keras.Model(
                inputs=modelo_completo.get_layer('input_image').input,
                outputs=modelo_completo.layers[-2].output  # Antes de CTC loss
            )

            self.modelo_cargado = True
            print(f"✅ Modelo cargado correctamente")
            print(f"   - Clases: {num_classes}")
            print(f"   - Input: ({self.img_height}, {self.img_width}, 1)")

            return True

        except Exception as e:
            print(f"❌ Error cargando modelo: {e}")
            import traceback
            traceback.print_exc()
            return False

    def preprocesar_imagen(self, imagen):
        """
        Preprocesa imagen para el modelo

        Args:
            imagen: Imagen (numpy array o ruta)

        Returns:
            Imagen preprocesada (batch de 1)
        """
        # Cargar si es ruta
        if isinstance(imagen, (str, Path)):
            imagen = cv2.imread(str(imagen), cv2.IMREAD_GRAYSCALE)

        # Asegurar que es escala de grises
        if len(imagen.shape) == 3:
            imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

        # Redimensionar si no tiene el tamaño correcto
        if imagen.shape != (self.img_height, self.img_width):
            imagen = cv2.resize(imagen, (self.img_width, self.img_height))

        # Normalizar a [0, 1]
        imagen = imagen.astype(np.float32) / 255.0

        # Añadir dimensiones: (height, width) -> (1, height, width, 1)
        imagen = np.expand_dims(imagen, axis=-1)  # Canal
        imagen = np.expand_dims(imagen, axis=0)   # Batch

        return imagen

    def decodificar_prediccion(self, prediccion):
        """
        Decodifica predicción del modelo usando CTC greedy decoder

        Args:
            prediccion: Output del modelo (logits)

        Returns:
            (texto_decodificado, confianza)
        """
        if not TENSORFLOW_AVAILABLE:
            return "", 0.0

        # Calcular input_length (timesteps)
        input_length = np.array([prediccion.shape[1]])

        # CTC greedy decoder
        decoded = K.ctc_decode(
            prediccion,
            input_length=input_length,
            greedy=True
        )[0][0]

        # Convertir a numpy
        decoded_np = K.get_value(decoded)[0]

        # Decodificar con text_encoder
        texto = self.text_encoder.labels_to_text(decoded_np)

        # Calcular confianza aproximada (probabilidad promedio del mejor camino)
        # Tomar máximo de softmax para cada timestep
        probs = tf.nn.softmax(prediccion[0], axis=-1).numpy()
        confianzas = np.max(probs, axis=-1)
        confianza_promedio = np.mean(confianzas)

        return texto, float(confianza_promedio)

    def transcribir_imagen(self, imagen):
        """
        Transcribe una imagen de línea

        Args:
            imagen: Imagen (numpy array o ruta)

        Returns:
            dict con 'texto' y 'confianza'
        """
        if not self.modelo_cargado:
            return {
                'texto': '[Modelo no cargado]',
                'confianza': 0.0,
                'error': 'Modelo no está cargado'
            }

        try:
            # Preprocesar
            img_prep = self.preprocesar_imagen(imagen)

            # Predecir
            prediccion = self.modelo.predict(img_prep, verbose=0)

            # Decodificar
            texto, confianza = self.decodificar_prediccion(prediccion)

            return {
                'texto': texto,
                'confianza': confianza
            }

        except Exception as e:
            print(f"❌ Error en transcripción: {e}")
            return {
                'texto': '[Error en transcripción]',
                'confianza': 0.0,
                'error': str(e)
            }

    def transcribir_lote(self, imagenes, verbose=True):
        """
        Transcribe múltiples imágenes en lote

        Args:
            imagenes: Lista de imágenes (numpy arrays o rutas)
            verbose: Mostrar progreso

        Returns:
            Lista de dicts con resultados
        """
        if not self.modelo_cargado:
            return [{'texto': '[Modelo no cargado]', 'confianza': 0.0}
                    for _ in imagenes]

        resultados = []

        for i, imagen in enumerate(imagenes):
            if verbose:
                print(f"  Transcribiendo línea {i+1}/{len(imagenes)}...", end='\r')

            resultado = self.transcribir_imagen(imagen)
            resultados.append(resultado)

        if verbose:
            print()  # Nueva línea después del progreso

        return resultados

    def esta_disponible(self):
        """
        Verifica si el transcriptor está listo para usar

        Returns:
            True si modelo está cargado
        """
        return self.modelo_cargado and self.text_encoder is not None


# Crear instancia global para uso fácil
transcriptor_global = None

def obtener_transcriptor():
    """
    Obtiene instancia global del transcriptor
    Busca modelo entrenado automáticamente

    Returns:
        TranscriptorHTR instance
    """
    global transcriptor_global

    if transcriptor_global is None:
        transcriptor_global = TranscriptorHTR()

        # Buscar modelo entrenado
        posibles_rutas = [
            "models/modelo_final.keras",
            "models/best_model.keras",
            "modelo_final.keras",
            "best_model.keras"
        ]

        for ruta in posibles_rutas:
            if os.path.exists(ruta):
                print(f"🔍 Modelo encontrado: {ruta}")
                transcriptor_global.cargar_modelo(ruta)
                break

    return transcriptor_global


if __name__ == "__main__":
    # Test del transcriptor
    import sys

    print("🧪 Test del Transcriptor HTR\n")

    # Crear transcriptor
    transcriptor = TranscriptorHTR()

    # Buscar modelo
    if os.path.exists("models/modelo_final.keras"):
        transcriptor.cargar_modelo("models/modelo_final.keras")
    else:
        print("⚠️ No se encontró modelo entrenado")
        print("   Creando modelo sin entrenar para testing...")

        # Crear modelo vacío para testing
        from utils.text_utils import TextEncoder
        transcriptor.text_encoder = TextEncoder()

        from model.cnn_lstm_ctc import create_model
        modelo = create_model(
            img_height=64,
            img_width=512,
            num_classes=transcriptor.text_encoder.get_num_classes()
        )

        transcriptor.modelo = tf.keras.Model(
            inputs=modelo.get_layer('input_image').input,
            outputs=modelo.layers[-2].output
        )
        transcriptor.modelo_cargado = True

    # Test con imagen
    if len(sys.argv) > 1:
        ruta_test = sys.argv[1]

        if os.path.exists(ruta_test):
            print(f"📄 Transcribiendo: {ruta_test}")
            resultado = transcriptor.transcribir_imagen(ruta_test)

            print(f"\n📝 Resultado:")
            print(f"   Texto: {resultado['texto']}")
            print(f"   Confianza: {resultado['confianza']:.2%}")
        else:
            print(f"❌ Archivo no encontrado: {ruta_test}")
    else:
        print("💡 Uso: python transcriptor.py <ruta_imagen>")
