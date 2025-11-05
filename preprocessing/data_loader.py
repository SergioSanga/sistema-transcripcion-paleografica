import os
import numpy as np
from PIL import Image
from pdf2image import convert_from_path
import cv2
import tensorflow as tf
from pathlib import Path

IMG_WIDTH = 256
IMG_HEIGHT = 64
CHANNELS = 1

class PaleographicDataGenerator(tf.keras.utils.Sequence):
    """
    Generador EFICIENTE - carga imágenes bajo demanda
    NO carga todo en memoria de una vez
    """
    def __init__(self, data_folder, batch_size=8, num_classes=80, 
                 shuffle=True, augment=False, max_lines_per_doc=None):
        self.data_folder = data_folder
        self.batch_size = batch_size
        self.num_classes = num_classes
        self.shuffle = shuffle
        self.augment = augment
        self.max_lines_per_doc = max_lines_per_doc
        
        # Escanear y preparar líneas
        self.line_paths = self._scan_documents()
        self.indexes = np.arange(len(self.line_paths))
        
        if self.shuffle:
            np.random.shuffle(self.indexes)
        
        print(f"✅ Generador creado con {len(self.line_paths)} líneas")
    
    def _scan_documents(self):
        """Escanea documentos y extrae líneas"""
        print(f"🔍 Escaneando documentos en {self.data_folder}...")
        line_paths = []
        
        # Crear carpeta temporal para líneas
        temp_dir = Path(self.data_folder) / "temp_lines"
        temp_dir.mkdir(exist_ok=True)
        
        for filename in sorted(os.listdir(self.data_folder)):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.pdf')):
                file_path = os.path.join(self.data_folder, filename)
                print(f"📄 Procesando: {filename}")
                
                try:
                    if filename.lower().endswith('.pdf'):
                        pages = convert_from_path(file_path)
                        for page_idx, page in enumerate(pages):
                            lines = self._extract_and_save_lines(
                                page, filename, page_idx, temp_dir
                            )
                            line_paths.extend(lines)
                            print(f"  ✓ Página {page_idx+1}: {len(lines)} líneas")
                    else:
                        img = Image.open(file_path)
                        lines = self._extract_and_save_lines(
                            img, filename, 0, temp_dir
                        )
                        line_paths.extend(lines)
                        print(f"  ✓ {len(lines)} líneas extraídas")
                        
                except Exception as e:
                    print(f"⚠️ Error procesando {filename}: {str(e)}")
                    continue
        
        return line_paths
    
    def _extract_and_save_lines(self, img, doc_name, page_idx, temp_dir):
        """Extrae líneas y las guarda"""
        img_array = np.array(img)
        lines = self._segment_lines(img_array)
        
        if self.max_lines_per_doc:
            lines = lines[:self.max_lines_per_doc]
        
        saved_paths = []
        for line_idx, line in enumerate(lines):
            line_name = f"{Path(doc_name).stem}_p{page_idx}_l{line_idx}.png"
            line_path = temp_dir / line_name
            cv2.imwrite(str(line_path), line)
            saved_paths.append(str(line_path))
        
        return saved_paths
    
    def _segment_lines(self, image):
        """Segmenta documento en líneas"""
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY_INV, 11, 2
        )

        kernel = np.ones((1, 40), np.uint8)
        dilated = cv2.dilate(binary, kernel, iterations=1)

        contours, _ = cv2.findContours(
            dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        line_images = []
        for contour in sorted(contours, key=lambda x: cv2.boundingRect(x)[1]):
            x, y, w, h = cv2.boundingRect(contour)
            if w > 50 and h > 10:
                line = gray[y:y+h, x:x+w]
                line_images.append(line)
        
        return line_images
    
    def __len__(self):
        """Número de batches por época"""
        return int(np.ceil(len(self.line_paths) / self.batch_size))
    
    def __getitem__(self, index):
        """Genera un batch - SE LLAMA AUTOMÁTICAMENTE"""
        batch_indexes = self.indexes[
            index * self.batch_size:(index + 1) * self.batch_size
        ]
        
        batch_images = []
        for idx in batch_indexes:
            img = self._load_and_preprocess(self.line_paths[idx])
            batch_images.append(img)
        
        batch_images = np.array(batch_images)
        labels, input_length, label_length = self._generate_labels(len(batch_images))
        
        inputs = {
            'input_image': batch_images,
            'labels': labels,
            'input_length': input_length,
            'label_length': label_length
        }
        
        outputs = np.zeros((len(batch_images),))
        return inputs, outputs
    
    def _load_and_preprocess(self, image_path):
        """Carga UNA imagen individual"""
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        img = cv2.resize(img, (IMG_WIDTH, IMG_HEIGHT))
        img = img.astype(np.float32) / 255.0
        
        if self.augment and np.random.random() > 0.5:
            img = self._augment_image(img)
        
        img = np.expand_dims(img, axis=-1)
        return img
    
    def _augment_image(self, img):
        """Data augmentation"""
        if np.random.random() > 0.5:
            angle = np.random.uniform(-3, 3)
            h, w = img.shape
            M = cv2.getRotationMatrix2D((w/2, h/2), angle, 1.0)
            img = cv2.warpAffine(img, M, (w, h), borderValue=1.0)
        
        if np.random.random() > 0.5:
            brightness = np.random.uniform(0.85, 1.15)
            img = np.clip(img * brightness, 0, 1)
        
        return img
    
    def _generate_labels(self, batch_size):
        """Genera etiquetas dummy"""
        timesteps = IMG_WIDTH // 4
        input_length = np.full((batch_size, 1), timesteps, dtype=np.int32)
        
        max_label_len = min(timesteps // 2, 30)
        label_length = np.array([
            np.random.randint(5, max_label_len)
            for _ in range(batch_size)
        ], dtype=np.int32).reshape(-1, 1)

        labels = np.zeros((batch_size, max_label_len), dtype=np.int32)
        max_index = self.num_classes - 2
        
        for i in range(batch_size):
            length = label_length[i][0]
            labels[i, :length] = np.random.randint(0, max_index, size=length)
            labels[i, length:] = 0

        return labels, input_length, label_length
    
    def on_epoch_end(self):
        """Al final de cada época"""
        if self.shuffle:
            np.random.shuffle(self.indexes)


# Funciones legacy para compatibilidad
def generate_dummy_labels(num_samples, num_classes=80):
    timesteps = IMG_WIDTH // 4
    input_length = np.full((num_samples, 1), timesteps, dtype=np.int32)
    
    max_label_len = min(timesteps // 2, 30)
    label_length = np.array([
        np.random.randint(5, max_label_len)
        for _ in range(num_samples)
    ], dtype=np.int32).reshape(-1, 1)

    labels = np.zeros((num_samples, max_label_len), dtype=np.int32)
    max_index = num_classes - 2
    
    for i in range(num_samples):
        length = label_length[i][0]
        labels[i, :length] = np.random.randint(0, max_index, size=length)
        labels[i, length:] = 0

    return labels, input_length, label_length


def load_images_from_folder(folder_path, batch_size=16):
    """FUNCIÓN PRINCIPAL - USA GENERADOR"""
    print("✅ Usando generador eficiente (carga bajo demanda)")
    return PaleographicDataGenerator(
        folder_path,
        batch_size=batch_size,
        shuffle=True,
        augment=False
    )


class OHGLinesDataLoader:
    """
    Cargador para las líneas segmentadas del dataset OHG
    Carga desde data/ohg_dataset/lines/
    """
    def __init__(self, base_path='data/ohg_dataset/lines', img_width=512, img_height=64, max_samples=None, max_text_length=128):
        self.images_dir = os.path.join(base_path, 'images')
        self.transcriptions_dir = os.path.join(base_path, 'transcriptions_clean')
        self.img_width = img_width
        self.img_height = img_height
        self.max_samples = max_samples
        self.max_text_length = max_text_length

    def load_dataset(self, verbose=True):
        """
        Carga dataset de líneas segmentadas

        Returns:
            images: Array de imágenes normalizadas (N, height, width, 1)
            transcriptions: Lista de transcripciones limpias
        """
        # Obtener todos los archivos PNG
        img_files = sorted([f for f in os.listdir(self.images_dir) if f.endswith('.png')])

        # Limitar si se especifica max_samples
        if self.max_samples:
            img_files = img_files[:self.max_samples]

        if verbose:
            print(f"🔄 Cargando {len(img_files)} líneas del dataset OHG...")

        images = []
        transcriptions = []
        loaded_count = 0
        skipped_count = 0

        for idx, img_file in enumerate(img_files):
            # Construir paths
            img_path = os.path.join(self.images_dir, img_file)
            txt_file = img_file.replace('.png', '.txt')
            txt_path = os.path.join(self.transcriptions_dir, txt_file)

            # Verificar que exista la transcripción
            if not os.path.exists(txt_path):
                skipped_count += 1
                continue

            try:
                # Cargar imagen
                img = Image.open(img_path).convert('L')  # Grayscale
                # Redimensionar si es necesario
                if img.size != (self.img_width, self.img_height):
                    img = img.resize((self.img_width, self.img_height))
                img_array = np.array(img) / 255.0  # Normalizar [0, 1]
                img_array = np.expand_dims(img_array, axis=-1)  # Añadir canal

                # Cargar transcripción
                with open(txt_path, 'r', encoding='utf-8') as f:
                    text = f.read().strip()

                # Verificar que no esté vacío
                if len(text) < 2:
                    skipped_count += 1
                    continue

                # Truncar si es muy largo
                if len(text) > self.max_text_length:
                    text = text[:self.max_text_length]

                images.append(img_array)
                transcriptions.append(text)
                loaded_count += 1

                # Mostrar progreso cada 2000 muestras
                if verbose and (idx + 1) % 2000 == 0:
                    print(f"   ✓ Cargadas {loaded_count} líneas...")

            except Exception as e:
                if verbose:
                    print(f"   ⚠️  Error en {img_file}: {str(e)}")
                skipped_count += 1
                continue

        # Convertir a numpy array
        images = np.array(images)

        if verbose:
            print(f"✅ Dataset cargado:")
            print(f"   - Líneas cargadas: {loaded_count}")
            print(f"   - Líneas saltadas: {skipped_count}")
            print(f"   - Shape: {images.shape}")

        return images, transcriptions


class OHGDataLoader:
    def __init__(self, base_path='data/ohg_dataset/OHG', max_samples=None, max_text_length=50):
        """
        Cargador para dataset OHG del siglo XVIII
        Args:
            base_path: Ruta al directorio OHG
            max_samples: Número máximo de muestras a cargar (None = todas)
            max_text_length: Longitud máxima de texto a procesar (50 por defecto para CTC)
        """
        self.base_path = base_path
        self.img_height = 64
        self.img_width = 256
        self.max_samples = max_samples
        self.max_text_length = max_text_length

    def load_dataset(self, verbose=True):
        """
        Carga dataset con imágenes y transcripciones reales

        Returns:
            images: Array de imágenes normalizadas
            transcriptions: Lista de transcripciones limpias
        """
        images = []
        transcriptions = []

        img_dir = self.base_path
        txt_dir = os.path.join(self.base_path, 'TXT')

        if not os.path.exists(txt_dir):
            raise FileNotFoundError(f"No se encontró directorio de transcripciones: {txt_dir}")

        img_files = sorted([f for f in os.listdir(img_dir) if f.endswith('.jpg')])
        txt_files = sorted([f for f in os.listdir(txt_dir) if f.endswith('.txt')])

        # Emparejar por nombre base (sin extensión)
        img_bases = {os.path.splitext(f)[0]: f for f in img_files}
        txt_bases = {os.path.splitext(f)[0]: f for f in txt_files}
        common_bases = sorted(set(img_bases.keys()) & set(txt_bases.keys()))

        if not common_bases:
            raise FileNotFoundError("No se encontraron pares imagen-txt en el dataset OHG")

        # Limitar si se especifica max_samples
        if self.max_samples:
            common_bases = common_bases[:self.max_samples]

        if verbose:
            print(f"🔄 Cargando {len(common_bases)} pares imagen-texto del dataset OHG...")

        loaded_count = 0
        skipped_count = 0

        for idx, base in enumerate(common_bases):
            img_path = os.path.join(img_dir, img_bases[base])
            txt_path = os.path.join(txt_dir, txt_bases[base])

            try:
                # Cargar imagen
                img = Image.open(img_path).convert('L')
                img = img.resize((self.img_width, self.img_height))
                img = np.array(img) / 255.0

                # Cargar transcripción
                with open(txt_path, 'r', encoding='utf-8') as f:
                    text = f.read().strip()

                # Limpiar y procesar transcripción
                # 1. Eliminar múltiples espacios/saltos de línea
                import re
                text = re.sub(r'\s+', ' ', text)

                # 2. Eliminar caracteres especiales de marcado ($tip, $pag, etc.)
                text = re.sub(r'\$[a-zA-Z]+:[^\s]*', '', text)
                text = re.sub(r'\$-[a-zA-Z]+', '', text)
                text = re.sub(r'\$\^[a-zA-Z]\.', '', text)

                # 3. Limpiar espacios resultantes
                text = re.sub(r'\s+', ' ', text).strip()

                # 4. Truncar a longitud máxima
                if len(text) > self.max_text_length:
                    # Truncar en un espacio si es posible
                    truncated = text[:self.max_text_length]
                    last_space = truncated.rfind(' ')
                    if last_space > self.max_text_length * 0.7:  # Si hay espacio en últimas 30%
                        text = truncated[:last_space]
                    else:
                        text = truncated

                # Saltar líneas vacías o muy cortas después de limpieza
                if len(text) < 3:
                    skipped_count += 1
                    continue

                images.append(img)
                transcriptions.append(text)
                loaded_count += 1

                # Mostrar progreso cada 1000 muestras
                if verbose and (idx + 1) % 1000 == 0:
                    print(f"  Procesadas: {idx + 1}/{len(common_bases)}")

            except Exception as e:
                if verbose:
                    print(f"⚠️  Error cargando {base}: {str(e)}")
                skipped_count += 1
                continue

        images = np.array(images).reshape(-1, self.img_height, self.img_width, 1)

        if verbose:
            lengths = [len(t) for t in transcriptions]
            print(f"✅ Dataset OHG cargado:")
            print(f"   - Muestras cargadas: {loaded_count}")
            print(f"   - Muestras omitidas: {skipped_count}")
            print(f"   - Shape imágenes: {images.shape}")
            print(f"   - Longitud transcripciones: {min(lengths)}-{max(lengths)} chars (promedio: {np.mean(lengths):.1f})")
            print(f"   - Ejemplo transcripción: {transcriptions[0][:80]}...")

        return images, transcriptions


def text_to_labels(text, char_to_idx):
    return [char_to_idx.get(c, 0) for c in text]  # 0 para caracteres desconocidos

data_loader = OHGDataLoader('data/ohg_dataset/OHG')
images, transcriptions = data_loader.load_dataset()
