"""
Utilidades para procesamiento de texto y conversión a labels
Para documentos paleográficos del siglo XVIII
"""
import re
import numpy as np

class TextEncoder:
    """
    Codificador de texto para HTR
    Maneja caracteres especiales de documentos del siglo XVIII
    """

    def __init__(self):
        # Alfabeto extendido para español colonial del siglo XVIII
        self.alphabet = (
            "abcdefghijklmnopqrstuvwxyz"
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
            "áéíóúüñÁÉÍÓÚÜÑ"
            "0123456789"
            " .,;:!¡?¿-_()[]{}\"'/\\$^"
        )

        # Mapeo: caracteres van de índice 0 a len(alphabet)-1
        # El blank para CTC será num_classes-1 (Keras/TF lo añade automáticamente)
        self.char_to_idx = {char: idx for idx, char in enumerate(self.alphabet)}

        # Mapeo inverso
        self.idx_to_char = {idx: char for char, idx in self.char_to_idx.items()}

        # num_classes = len(alphabet) + 1 para el blank (que será el último índice)
        self.num_classes = len(self.alphabet) + 1

    def clean_text(self, text):
        """
        Limpia texto de marcas especiales del dataset OHG
        Mantiene solo el contenido transcrito
        """
        # Remover marcas especiales como $pag:, $tip:, $ant:, etc.
        text = re.sub(r'\$[a-z]+:[^\s]*', '', text)

        # Remover anotaciones como $^e$., $^s$.
        text = re.sub(r'\$\^[a-z]\$\.', '', text)

        # Normalizar espacios múltiples
        text = re.sub(r'\s+', ' ', text)

        # Remover espacios al inicio y final
        text = text.strip()

        return text

    def text_to_labels(self, text, max_length=None):
        """
        Convierte texto a secuencia de índices

        Args:
            text: String a convertir
            max_length: Longitud máxima (opcional)

        Returns:
            Lista de índices
        """
        # Limpiar texto
        text = self.clean_text(text)

        # Convertir caracteres a índices
        labels = []
        for char in text:
            if char in self.char_to_idx:
                labels.append(self.char_to_idx[char])
            else:
                # Caracteres desconocidos se ignoran
                # (podrías usar un token especial <UNK> si prefieres)
                pass

        # Truncar si es necesario
        if max_length and len(labels) > max_length:
            labels = labels[:max_length]

        return labels

    def labels_to_text(self, labels):
        """
        Convierte secuencia de índices a texto

        Args:
            labels: Lista de índices

        Returns:
            String decodificado
        """
        chars = []
        blank_idx = self.num_classes - 1  # El blank es el último índice

        for idx in labels:
            # Ignorar blank token (último índice) y padding (valores fuera de rango)
            if idx == blank_idx or idx >= self.num_classes:
                continue
            if idx in self.idx_to_char:
                chars.append(self.idx_to_char[idx])

        return ''.join(chars)

    def get_num_classes(self):
        """Retorna el número total de clases (incluyendo blank)"""
        return self.num_classes

    def __len__(self):
        """Retorna el número total de clases"""
        return self.num_classes


# Crear instancia global para importar fácilmente
text_encoder = TextEncoder()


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


if __name__ == "__main__":
    # Tests
    encoder = TextEncoder()

    print("🧪 Testing TextEncoder\n")

    # Test 1: Limpieza de texto
    text_ohg = "$pag:104 en segundo lugar confrontada. $tip:Venta"
    cleaned = encoder.clean_text(text_ohg)
    print(f"Original: {text_ohg}")
    print(f"Limpio:   {cleaned}\n")

    # Test 2: Codificación
    text = "Año 1768"
    labels = encoder.text_to_labels(text)
    print(f"Texto:   {text}")
    print(f"Labels:  {labels}")
    print(f"Decoded: {encoder.labels_to_text(labels)}\n")

    # Test 3: Alfabeto
    print(f"Número de clases: {encoder.get_num_classes()}")
    print(f"Alfabeto: {encoder.alphabet}")
