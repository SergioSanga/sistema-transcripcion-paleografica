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


# ===============================================
# CLASES OBSOLETAS - Dataset OHG ya no se usa
# ===============================================
# Las siguientes clases fueron usadas para el dataset OHG (Old German Handwriting)
# pero ya no son necesarias ya que el proyecto usa documentos coloniales españoles

# class OHGLinesDataLoader: [REMOVIDA]
# class OHGDataLoader: [REMOVIDA]

# Para cargar el dataset colonial actual, usar CustomDataLoader del archivo
# train_custom_document.py o las utilidades en interfaz/utils/
