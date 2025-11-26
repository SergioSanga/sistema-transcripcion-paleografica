"""
Transcriptor usando TrOCR (modelo entrenado en Colab)
Sistema hibrido: IA transcribe + Usuario corrige + Sistema aprende
"""
import os
import json
from pathlib import Path
from datetime import datetime
from PIL import Image
import numpy as np

# Imports de Transformers (TrOCR)
try:
    from transformers import TrOCRProcessor, VisionEncoderDecoderModel
    import torch
    TROCR_AVAILABLE = True
except ImportError:
    TROCR_AVAILABLE = False
    print("Transformers/PyTorch no disponible. Instala con: pip install transformers torch")

# Import del preprocesador CNN
try:
    from .preprocesador_cnn import PreprocesadorCNN, obtener_preprocesador_cnn
    CNN_PREPROCESADOR_DISPONIBLE = True
except ImportError:
    CNN_PREPROCESADOR_DISPONIBLE = False
    print("Preprocesador CNN no disponible (opcional)")


class TranscriptorTrOCR:
    """
    Transcriptor de manuscritos usando TrOCR (Vision Encoder Decoder)
    Incluye funcionalidad de aprendizaje activo (guardar correcciones)
    """

    def __init__(self, ruta_modelo=None, usar_cnn=True):
        """
        Args:
            ruta_modelo: Ruta al modelo fine-tuneado (carpeta con model + processor)
            usar_cnn: Si usar preprocesador CNN (default: True)
        """
        self.modelo = None
        self.processor = None
        self.device = None
        self.modelo_cargado = False
        self.nombre_modelo = "No cargado"

        # Preprocesador CNN (integración con arquitectura de tesis)
        self.preprocesador_cnn = None
        self.usar_cnn = usar_cnn and CNN_PREPROCESADOR_DISPONIBLE

        if self.usar_cnn:
            try:
                self.preprocesador_cnn = obtener_preprocesador_cnn()
                print("✓ Preprocesador CNN activado en transcriptor")
            except Exception as e:
                print(f"⚠ CNN no disponible: {e}")
                self.usar_cnn = False

        # Carpeta para guardar correcciones (aprendizaje activo)
        self.correcciones_dir = Path("data/correcciones_usuario")
        self.correcciones_dir.mkdir(parents=True, exist_ok=True)

        # Archivo de log de correcciones
        self.log_correcciones = self.correcciones_dir / "correcciones_log.json"

        # Cargar modelo si se proporciona ruta
        if ruta_modelo:
            self.cargar_modelo(ruta_modelo)

    def cargar_modelo(self, ruta_modelo):
        """
        Carga modelo TrOCR fine-tuneado

        Args:
            ruta_modelo: Ruta a la carpeta del modelo

        Returns:
            True si se cargo exitosamente
        """
        if not TROCR_AVAILABLE:
            print("TrOCR no disponible (instala transformers y torch)")
            return False

        try:
            print(f"Cargando modelo TrOCR desde: {ruta_modelo}")

            # Detectar dispositivo
            if torch.cuda.is_available():
                self.device = torch.device('cuda')
                print("  Usando GPU")
            else:
                self.device = torch.device('cpu')
                print("  Usando CPU")

            # Cargar processor y modelo
            self.processor = TrOCRProcessor.from_pretrained(ruta_modelo)
            self.modelo = VisionEncoderDecoderModel.from_pretrained(ruta_modelo)
            self.modelo = self.modelo.to(self.device)
            self.modelo.eval()

            self.modelo_cargado = True
            self.nombre_modelo = os.path.basename(ruta_modelo)

            print(f"Modelo TrOCR cargado correctamente")
            return True

        except Exception as e:
            print(f"Error cargando modelo TrOCR: {e}")
            print("IMPORTANTE: No se cargó ningún modelo de respaldo")
            print("Solo se usará el modelo entrenado en models/modelo_paleografia_final/")
            return False

    def cargar_modelo_base(self):
        """
        FUNCIÓN DESACTIVADA
        Esta función está desactivada para evitar que se cargue el modelo base
        en inglés. El sistema SOLO debe usar el modelo entrenado en español.
        """
        print("=" * 70)
        print("ADVERTENCIA: cargar_modelo_base() está DESACTIVADA")
        print("=" * 70)
        print("El sistema solo acepta el modelo entrenado en:")
        print("  models/modelo_paleografia_final/")
        print()
        print("NO se permiten modelos de respaldo.")
        print("=" * 70)
        return False

    def mejorar_imagen_para_ocr(self, imagen):
        """
        Mejora la imagen antes de transcribir para mayor precisión
        AHORA INTEGRADO CON CNN (arquitectura de tesis)
        """
        import cv2

        # Convertir a array numpy
        if isinstance(imagen, Image.Image):
            img_array = np.array(imagen.convert('L'))  # Grayscale
        else:
            img_array = imagen

        # NUEVO: Usar CNN preprocesador si está disponible
        if self.usar_cnn and self.preprocesador_cnn is not None:
            try:
                img_array = self.preprocesador_cnn.preprocesar(img_array)
                # Convertir a RGB y retornar
                img_rgb = cv2.cvtColor(img_array, cv2.COLOR_GRAY2RGB)
                return Image.fromarray(img_rgb)
            except Exception as e:
                print(f"⚠ Error en CNN, usando preprocesamiento clásico: {e}")
                # Continuar con preprocesamiento clásico

        # Preprocesamiento CLÁSICO (fallback o si CNN no disponible)
        # 1. Binarización adaptativa
        img_bin = cv2.adaptiveThreshold(
            img_array, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 11, 2
        )

        # 2. Reducir ruido
        img_denoised = cv2.fastNlMeansDenoising(img_bin, None, 10, 7, 21)

        # 3. Aumentar contraste (CLAHE)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        img_enhanced = clahe.apply(img_denoised)

        # Convertir de vuelta a PIL RGB
        img_rgb = cv2.cvtColor(img_enhanced, cv2.COLOR_GRAY2RGB)
        return Image.fromarray(img_rgb)

    def transcribir_imagen(self, imagen, calcular_confianza=True, usar_ensemble=False):
        """
        Transcribe una imagen de linea con preprocesamiento mejorado

        Args:
            imagen: PIL Image, numpy array, o ruta a imagen
            calcular_confianza: Si calcular score de confianza
            usar_ensemble: Si usar ensemble con múltiples versiones de la imagen

        Returns:
            dict con 'texto', 'confianza', y metadata
        """
        if not self.modelo_cargado:
            return {
                'texto': '[Modelo no cargado]',
                'confianza': 0.0,
                'requiere_revision': True,
                'error': 'Modelo no cargado'
            }

        try:
            # Cargar imagen si es ruta
            if isinstance(imagen, (str, Path)):
                imagen = Image.open(imagen).convert('RGB')
            elif isinstance(imagen, np.ndarray):
                imagen = Image.fromarray(imagen).convert('RGB')
            elif not isinstance(imagen, Image.Image):
                imagen = imagen.convert('RGB')

            # MEJORAR IMAGEN antes de transcribir
            imagen_mejorada = self.mejorar_imagen_para_ocr(imagen)

            # Preprocesar
            pixel_values = self.processor(imagen_mejorada, return_tensors='pt').pixel_values
            pixel_values = pixel_values.to(self.device)

            # Generar transcripcion con parámetros OPTIMIZADOS
            # Ahora usando modelo BASE (sin sesgo del Colab)
            with torch.no_grad():
                if calcular_confianza:
                    # Parámetros BALANCEADOS para paleografía colonial
                    # AJUSTE: Reducir agresividad para permitir palabras comunes repetidas
                    outputs = self.modelo.generate(
                        pixel_values,
                        max_length=128,
                        num_beams=5,
                        early_stopping=True,
                        return_dict_in_generate=True,
                        output_scores=True,
                        # Parámetros MODERADOS (balancean repeticiones vs naturalidad)
                        repetition_penalty=1.2,  # ← REDUCIDO de 1.5 a 1.2 (menos agresivo)
                        length_penalty=1.0,      # Mantiene longitud razonable
                        no_repeat_ngram_size=3,  # Mantiene control de n-gramas
                        temperature=1.0,         # ← AUMENTADO de 0.9 a 1.0 (más natural)
                        top_k=50,                # Limita opciones
                        top_p=0.95,              # Nucleus sampling
                        diversity_penalty=0.3    # ← REDUCIDO de 0.5 a 0.3 (menos forzado)
                    )

                    # Decodificar texto
                    texto = self.processor.batch_decode(
                        outputs.sequences,
                        skip_special_tokens=True
                    )[0]

                    # Calcular confianza aproximada
                    if hasattr(outputs, 'sequences_scores') and outputs.sequences_scores is not None:
                        log_score = outputs.sequences_scores[0].item()
                        confianza = min(1.0, max(0.0, (log_score + 5) / 5))
                    else:
                        confianza = 0.5
                else:
                    # Generar sin scores (con parámetros BALANCEADOS)
                    outputs = self.modelo.generate(
                        pixel_values,
                        max_length=128,
                        num_beams=5,
                        repetition_penalty=1.2,  # ← REDUCIDO (menos agresivo)
                        length_penalty=1.0,
                        no_repeat_ngram_size=3,
                        temperature=1.0,         # ← AUMENTADO (más natural)
                        top_k=50,
                        top_p=0.95,
                        diversity_penalty=0.3    # ← REDUCIDO (menos forzado)
                    )
                    texto = self.processor.batch_decode(outputs, skip_special_tokens=True)[0]
                    confianza = 0.5

            # POST-PROCESAMIENTO: Limpiar y corregir texto
            texto = self.post_procesar_texto(texto)

            # Determinar si requiere revision
            requiere_revision = confianza < 0.7 or len(texto) < 3

            return {
                'texto': texto,
                'confianza': confianza,
                'requiere_revision': requiere_revision,
                'modelo': self.nombre_modelo
            }

        except Exception as e:
            print(f"Error en transcripcion: {e}")
            import traceback
            traceback.print_exc()
            return {
                'texto': '[Error en transcripcion]',
                'confianza': 0.0,
                'requiere_revision': True,
                'error': str(e)
            }

    def post_procesar_texto(self, texto):
        """
        Post-procesa el texto transcrito para corregir errores comunes
        """
        # 1. Quitar espacios extra
        texto = ' '.join(texto.split())

        # 2. Correcciones comunes en español colonial
        correcciones = {
            # Confusiones comunes de letras similares
            'vn': 'un',
            'qve': 'que',
            'qua': 'cua',
            'qval': 'cual',
            'ſ': 's',  # s larga
            'ﬁ': 'fi',  # ligaduras
            'ﬂ': 'fl',
            # Abreviaturas comunes
            'q̃': 'que',
            'dõ': 'don',
            # Números romanos en minúscula a mayúscula
        }

        for incorrecto, correcto in correcciones.items():
            texto = texto.replace(incorrecto, correcto)

        # 3. Capitalizar inicio de oración
        if len(texto) > 0:
            texto = texto[0].upper() + texto[1:]

        # 4. Eliminar caracteres extraños al inicio/final
        texto = texto.strip('.,;:!?¿¡-–—')

        return texto

    def transcribir_lote(self, imagenes, verbose=True):
        """
        Transcribe multiples imagenes

        Args:
            imagenes: Lista de imagenes (PIL, numpy, o rutas)
            verbose: Mostrar progreso

        Returns:
            Lista de resultados
        """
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
        """
        Guarda una correccion del usuario para aprendizaje activo

        Args:
            imagen_path: Ruta a la imagen original
            texto_original: Texto generado por el modelo
            texto_corregido: Texto corregido por el usuario
            metadata: Info adicional (documento, linea, etc)

        Returns:
            True si se guardo correctamente
        """
        try:
            timestamp = datetime.now().isoformat()

            # Crear entrada de correccion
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

            # Agregar correccion
            log['correcciones'].append(correccion)
            log['stats']['total'] += 1
            if correccion['fue_corregido']:
                log['stats']['corregidas'] += 1

            # Guardar log actualizado
            with open(self.log_correcciones, 'w', encoding='utf-8') as f:
                json.dump(log, f, ensure_ascii=False, indent=2)

            # Copiar imagen a carpeta de correcciones (para reentrenamiento)
            if correccion['fue_corregido']:
                self._guardar_para_reentrenamiento(imagen_path, texto_corregido)

            return True

        except Exception as e:
            print(f"Error guardando correccion: {e}")
            return False

    def _guardar_para_reentrenamiento(self, imagen_path, texto_corregido):
        """Guarda imagen y texto corregido para futuro reentrenamiento"""
        try:
            # Crear carpetas
            reentrenamiento_dir = self.correcciones_dir / "reentrenamiento"
            lines_dir = reentrenamiento_dir / "lines"
            trans_dir = reentrenamiento_dir / "transcriptions"

            lines_dir.mkdir(parents=True, exist_ok=True)
            trans_dir.mkdir(parents=True, exist_ok=True)

            # Copiar imagen
            import shutil
            nombre_base = f"corr_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"

            # Determinar extension
            ext = Path(imagen_path).suffix or '.png'
            nueva_imagen = lines_dir / f"{nombre_base}{ext}"
            shutil.copy2(imagen_path, nueva_imagen)

            # Guardar transcripcion
            nueva_trans = trans_dir / f"{nombre_base}.txt"
            with open(nueva_trans, 'w', encoding='utf-8') as f:
                f.write(texto_corregido)

        except Exception as e:
            print(f"Error guardando para reentrenamiento: {e}")

    def obtener_estadisticas_correcciones(self):
        """
        Obtiene estadisticas de correcciones del usuario

        Returns:
            dict con estadisticas
        """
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

            # Contar imagenes para reentrenamiento
            reentrenamiento_dir = self.correcciones_dir / "reentrenamiento" / "lines"
            if reentrenamiento_dir.exists():
                listas = len(list(reentrenamiento_dir.glob('*')))
            else:
                listas = 0

            return {
                'total_revisadas': total,
                'total_corregidas': corregidas,
                'tasa_error': (corregidas / total * 100) if total > 0 else 0.0,
                'listas_para_reentrenar': listas
            }

        except Exception as e:
            print(f"Error leyendo estadisticas: {e}")
            return {
                'total_revisadas': 0,
                'total_corregidas': 0,
                'tasa_error': 0.0,
                'listas_para_reentrenar': 0
            }

    def exportar_correcciones_para_entrenamiento(self, destino):
        """
        Exporta todas las correcciones en formato listo para entrenamiento

        Args:
            destino: Carpeta destino

        Returns:
            Numero de muestras exportadas
        """
        try:
            import shutil

            destino = Path(destino)
            destino.mkdir(parents=True, exist_ok=True)

            # Crear estructura
            lines_dest = destino / "lines"
            trans_dest = destino / "transcriptions"
            lines_dest.mkdir(exist_ok=True)
            trans_dest.mkdir(exist_ok=True)

            # Copiar archivos de reentrenamiento
            reentrenamiento_dir = self.correcciones_dir / "reentrenamiento"

            count = 0
            if (reentrenamiento_dir / "lines").exists():
                for img_file in (reentrenamiento_dir / "lines").glob('*'):
                    shutil.copy2(img_file, lines_dest / img_file.name)
                    count += 1

            if (reentrenamiento_dir / "transcriptions").exists():
                for txt_file in (reentrenamiento_dir / "transcriptions").glob('*.txt'):
                    shutil.copy2(txt_file, trans_dest / txt_file.name)

            print(f"Exportadas {count} muestras a {destino}")
            return count

        except Exception as e:
            print(f"Error exportando: {e}")
            return 0

    def esta_disponible(self):
        """Verifica si el transcriptor esta listo"""
        return self.modelo_cargado and self.modelo is not None


# Instancia global
_transcriptor_trocr = None

def obtener_transcriptor_trocr(ruta_modelo=None):
    """
    Obtiene instancia global del transcriptor TrOCR

    Args:
        ruta_modelo: Ruta al modelo (opcional, busca automaticamente)

    Returns:
        TranscriptorTrOCR
    """
    global _transcriptor_trocr

    if _transcriptor_trocr is None:
        _transcriptor_trocr = TranscriptorTrOCR()

        # Buscar modelo entrenado
        if ruta_modelo and os.path.exists(ruta_modelo):
            _transcriptor_trocr.cargar_modelo(ruta_modelo)
        else:
            # Buscar en rutas comunes
            posibles_rutas = [
                "models/modelo_paleografia_final",
                "models/modelo_trocr",
                "modelo_paleografia_final",
                "../modelo_paleografia_final",
                os.path.expanduser("~/modelo_paleografia_final"),
                # Rutas absolutas comunes
                "c:/Users/SERGIO/OneDrive/Escritorio/tesis/sistema-transcripcion-paleografica-1/models/modelo_paleografia_final",
            ]

            modelo_encontrado = False
            for ruta in posibles_rutas:
                if os.path.exists(ruta):
                    print(f"Modelo encontrado: {ruta}")
                    _transcriptor_trocr.cargar_modelo(ruta)
                    modelo_encontrado = True
                    break

            if not modelo_encontrado:
                print("=" * 70)
                print("ERROR: No se encontró modelo entrenado")
                print("=" * 70)
                print("El sistema requiere el modelo entrenado en:")
                print("  models/modelo_paleografia_final/")
                print()
                print("NO se cargará ningún modelo de respaldo.")
                print("El sistema NO funcionará sin el modelo entrenado.")
                print("=" * 70)

    return _transcriptor_trocr


if __name__ == "__main__":
    # Test del transcriptor
    import sys

    print("Test del Transcriptor TrOCR\n")

    transcriptor = obtener_transcriptor_trocr()

    if len(sys.argv) > 1:
        ruta_test = sys.argv[1]

        if os.path.exists(ruta_test):
            print(f"Transcribiendo: {ruta_test}")
            resultado = transcriptor.transcribir_imagen(ruta_test)

            print(f"\nResultado:")
            print(f"  Texto: {resultado['texto']}")
            print(f"  Confianza: {resultado['confianza']:.1%}")
            print(f"  Requiere revision: {resultado['requiere_revision']}")
        else:
            print(f"Archivo no encontrado: {ruta_test}")
    else:
        print("Uso: python transcriptor_trocr.py <ruta_imagen>")
        print(f"\nEstado del transcriptor:")
        print(f"  Disponible: {transcriptor.esta_disponible()}")
        print(f"  Modelo: {transcriptor.nombre_modelo}")
