"""
Utilidades para procesamiento de texto y conversión a labels
Para documentos paleográficos del siglo XVIII
"""
import re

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
