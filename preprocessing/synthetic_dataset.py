"""
Generador de dataset sintético para HTR
Crea imágenes de texto renderizado con fuentes para entrenar el modelo
Este dataset tiene alineación perfecta imagen-transcripción (ground truth perfecto)
"""

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
import os
import random
import string

class SyntheticHTRDataset:
    """
    Genera dataset sintético de texto manuscrito/impreso
    para entrenar modelos HTR con ground truth perfecto
    """

    def __init__(self, output_dir='data/synthetic_dataset', img_width=512, img_height=64):
        self.output_dir = output_dir
        self.img_width = img_width
        self.img_height = img_height

        os.makedirs(os.path.join(output_dir, 'images'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'transcriptions'), exist_ok=True)

    def generate_text_samples(self, num_samples=5000):
        """Genera textos variados en español"""

        # Palabras comunes en español del s. XVIII
        words = [
            'del', 'que', 'los', 'las', 'con', 'por', 'para', 'desde', 'hasta', 'entre',
            'sobre', 'bajo', 'ante', 'tras', 'durante', 'mediante', 'contra', 'segun',
            'segundo', 'lugar', 'fue', 'assi', 'despues', 'orden', 'grado', 'otro',
            'bienes', 'todos', 'sus', 'obligacion', 'fechas', 'azetada', 'expressados',
            'confrontada', 'anno', 'dia', 'mes', 'ciudad', 'villa', 'Rey', 'Señor',
            'Don', 'Doña', 'escribano', 'testigo', 'firmo', 'presente', 'otorgo',
            'Dios', 'Amen', 'nombre', 'parte', 'causa', 'razon', 'manera', 'forma',
            'tiempo', 'vez', 'caso', 'cosa', 'derecho', 'ley', 'justicia', 'verdad',
            'fee', 'doy', 'carta', 'escrivania', 'notario', 'publico', 'real',
        ]

        samples = []
        for _ in range(num_samples):
            # Generar frase de 2-8 palabras
            num_words = random.randint(2, 8)
            text = ' '.join(random.choices(words, k=num_words))

            # Limitar a 50 caracteres
            if len(text) > 50:
                text = text[:50].rsplit(' ', 1)[0]

            samples.append(text)

        return samples

    def render_text_image(self, text, output_path, add_noise=True):
        """
        Renderiza texto como imagen simulando escritura manuscrita
        """
        # Crear imagen blanca
        img = Image.new('L', (self.img_width, self.img_height), color=255)
        draw = ImageDraw.Draw(img)

        # Intentar usar fuente manuscrita, si no usar default
        try:
            # Fuentes del sistema que simulan manuscrito
            font_candidates = [
                '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',
                '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
                '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
            ]

            font = None
            for font_path in font_candidates:
                if os.path.exists(font_path):
                    font = ImageFont.truetype(font_path, size=random.randint(28, 36))
                    break

            if font is None:
                font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()

        # Calcular posición centrada verticalmente, con variación horizontal
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        x = random.randint(5, max(5, 20))  # Pequeña variación horizontal
        y = (self.img_height - text_height) // 2 + random.randint(-3, 3)

        # Dibujar texto en gris oscuro/negro
        color = random.randint(0, 60)
        draw.text((x, y), text, fill=color, font=font)

        # Convertir a numpy array
        img_array = np.array(img)

        if add_noise:
            # Añadir ruido gaussiano ligero
            noise = np.random.normal(0, 8, img_array.shape)
            img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)

            # Añadir ligera rotación
            angle = random.uniform(-2, 2)
            center = (self.img_width // 2, self.img_height // 2)
            rot_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            img_array = cv2.warpAffine(img_array, rot_matrix, (self.img_width, self.img_height),
                                      borderValue=255)

        # Guardar
        cv2.imwrite(output_path, img_array)

        return img_array

    def generate_dataset(self, num_samples=5000, verbose=True):
        """
        Genera dataset sintético completo

        Args:
            num_samples: Número de muestras a generar
            verbose: Mostrar progreso

        Returns:
            Número de muestras generadas
        """
        if verbose:
            print(f"🎨 Generando dataset sintético...")
            print(f"   Muestras: {num_samples}")
            print(f"   Dimensiones: {self.img_width}x{self.img_height}")
            print(f"   Output: {self.output_dir}\n")

        # Generar textos
        texts = self.generate_text_samples(num_samples)

        generated = 0
        for i, text in enumerate(texts):
            if verbose and (i + 1) % 500 == 0:
                print(f"   Generadas: {i+1}/{num_samples}")

            # Generar nombre de archivo
            img_filename = f"synthetic_{i:05d}.png"
            txt_filename = f"synthetic_{i:05d}.txt"

            img_path = os.path.join(self.output_dir, 'images', img_filename)
            txt_path = os.path.join(self.output_dir, 'transcriptions', txt_filename)

            # Renderizar imagen
            self.render_text_image(text, img_path, add_noise=True)

            # Guardar transcripción
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(text)

            generated += 1

        if verbose:
            print(f"\n✅ Dataset sintético generado:")
            print(f"   Total de muestras: {generated}")
            print(f"   Imágenes: {self.output_dir}/images/")
            print(f"   Transcripciones: {self.output_dir}/transcriptions/")

        return generated


if __name__ == "__main__":
    generator = SyntheticHTRDataset()
    generator.generate_dataset(num_samples=10000, verbose=True)
