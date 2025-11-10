"""
Segmentador de documentos propios (JPG/PNG/PDF) en líneas individuales
Para crear dataset de transcripción manual
"""

import cv2
import numpy as np
import os
from pdf2image import convert_from_path
from PIL import Image


class CustomDocSegmenter:
    """Segmenta documentos personales en líneas para transcripción manual"""

    def __init__(self, input_dir='data/raw', output_dir='data/custom_dataset'):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.img_height = 64
        self.img_width = 512

        # Crear directorios
        os.makedirs(os.path.join(output_dir, 'images'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'transcriptions'), exist_ok=True)

    def preprocess_image(self, img):
        """Preprocesa imagen para mejor detección de líneas"""
        # Convertir a escala de grises si es necesario
        if len(img.shape) == 3:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        else:
            gray = img.copy()

        # Aplicar filtro bilateral para suavizar manteniendo bordes
        denoised = cv2.bilateralFilter(gray, 9, 75, 75)

        # Binarización adaptativa
        binary = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 15, 10
        )

        return gray, binary

    def detect_lines(self, binary_img):
        """Detecta líneas de texto en la imagen con algoritmo mejorado"""
        # Proyección horizontal
        h_proj = np.sum(binary_img, axis=1)

        # Suavizar proyección MENOS para no unir líneas cercanas
        from scipy.ndimage import gaussian_filter1d
        h_proj_smooth = gaussian_filter1d(h_proj, sigma=1.5)  # Reducido de 3 a 1.5

        # Threshold más estricto para separar mejor las líneas
        threshold = np.mean(h_proj_smooth) * 0.5  # Aumentado de 0.3 a 0.5

        # Mínimo espacio entre líneas (para evitar unirlas)
        min_gap = 5  # píxeles de espacio mínimo entre líneas

        # Encontrar regiones con texto
        in_line = False
        lines = []
        start = 0
        gap_start = 0

        for i, val in enumerate(h_proj_smooth):
            if val > threshold and not in_line:
                # Inicio de línea
                start = i
                in_line = True
            elif val <= threshold and in_line:
                # Posible fin de línea - verificar si es gap real o solo espacio entre palabras
                gap_start = i

                # Buscar si continúa texto después del gap
                found_continuation = False
                for j in range(i, min(i + 15, len(h_proj_smooth))):  # Buscar en próximos 15px
                    if h_proj_smooth[j] > threshold:
                        found_continuation = True
                        break

                if not found_continuation or (i - start > 80):  # Gap real o línea muy alta
                    # Fin de línea confirmado
                    if i - start > 10:  # Mínimo altura de línea
                        lines.append((start, i))
                    in_line = False

        # Último segmento
        if in_line and len(h_proj_smooth) - start > 10:
            lines.append((start, len(h_proj_smooth)))

        return lines

    def extract_line(self, img, y_start, y_end, padding=20):
        """Extrae y redimensiona una línea"""
        # Añadir padding vertical AUMENTADO para capturar mayúsculas y descendentes
        y_start = max(0, y_start - padding)
        y_end = min(img.shape[0], y_end + padding)

        # Extraer línea
        line = img[y_start:y_end, :]

        # Redimensionar manteniendo aspecto
        h, w = line.shape

        # Calcular nuevo ancho manteniendo aspecto
        aspect = w / h
        new_h = self.img_height
        new_w = int(new_h * aspect)

        # Si es más ancho que img_width, ajustar
        if new_w > self.img_width:
            new_w = self.img_width
            new_h = int(new_w / aspect)

        # Redimensionar
        resized = cv2.resize(line, (new_w, new_h), interpolation=cv2.INTER_AREA)

        # Crear imagen del tamaño final con padding
        final = np.ones((self.img_height, self.img_width), dtype=np.uint8) * 255

        # Centrar la línea
        y_offset = (self.img_height - new_h) // 2
        x_offset = (self.img_width - new_w) // 2

        final[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized

        return final

    def segment_image(self, img_path, doc_name):
        """Segmenta una imagen en líneas"""
        print(f"\n📄 Procesando: {os.path.basename(img_path)}")

        # Leer imagen
        img = cv2.imread(img_path)
        if img is None:
            print(f"   ❌ Error leyendo imagen")
            return 0

        # Preprocesar
        gray, binary = self.preprocess_image(img)

        # Detectar líneas
        lines = self.detect_lines(binary)
        print(f"   Líneas detectadas: {len(lines)}")

        if len(lines) == 0:
            print(f"   ⚠️  No se detectaron líneas")
            return 0

        # Extraer cada línea
        lines_extracted = 0
        for i, (y_start, y_end) in enumerate(lines):
            # Extraer línea
            line_img = self.extract_line(gray, y_start, y_end)

            # Guardar imagen
            line_filename = f"{doc_name}_line_{i:03d}.png"
            img_output_path = os.path.join(self.output_dir, 'images', line_filename)
            cv2.imwrite(img_output_path, line_img)

            # Crear archivo de transcripción vacío
            txt_filename = f"{doc_name}_line_{i:03d}.txt"
            txt_output_path = os.path.join(self.output_dir, 'transcriptions', txt_filename)
            with open(txt_output_path, 'w', encoding='utf-8') as f:
                f.write("")  # Archivo vacío para que el usuario lo llene

            lines_extracted += 1

        print(f"   ✅ Extraídas: {lines_extracted} líneas")
        return lines_extracted

    def segment_pdf(self, pdf_path, doc_name):
        """Segmenta un PDF en líneas"""
        print(f"\n📄 Procesando PDF: {os.path.basename(pdf_path)}")

        try:
            # Convertir PDF a imágenes
            print(f"   Convirtiendo PDF a imágenes...")
            images = convert_from_path(pdf_path, dpi=300)
            print(f"   Páginas: {len(images)}")

            total_lines = 0
            for page_num, pil_img in enumerate(images):
                print(f"   Página {page_num + 1}/{len(images)}")

                # Convertir PIL a OpenCV
                img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

                # Preprocesar
                gray, binary = self.preprocess_image(img)

                # Detectar líneas
                lines = self.detect_lines(binary)

                # Extraer cada línea
                for i, (y_start, y_end) in enumerate(lines):
                    line_img = self.extract_line(gray, y_start, y_end)

                    # Guardar
                    line_filename = f"{doc_name}_p{page_num:02d}_line_{i:03d}.png"
                    img_output_path = os.path.join(self.output_dir, 'images', line_filename)
                    cv2.imwrite(img_output_path, line_img)

                    # Crear archivo de transcripción vacío
                    txt_filename = f"{doc_name}_p{page_num:02d}_line_{i:03d}.txt"
                    txt_output_path = os.path.join(self.output_dir, 'transcriptions', txt_filename)
                    with open(txt_output_path, 'w', encoding='utf-8') as f:
                        f.write("")

                    total_lines += 1

            print(f"   ✅ Total extraídas: {total_lines} líneas")
            return total_lines

        except Exception as e:
            print(f"   ❌ Error procesando PDF: {str(e)}")
            return 0

    def segment_all(self):
        """Segmenta todos los documentos en input_dir"""
        print("="*80)
        print("SEGMENTACIÓN DE DOCUMENTOS PROPIOS")
        print("="*80)

        total_lines = 0

        # Procesar imágenes JPG/PNG
        for ext in ['*.jpg', '*.png', '*.JPG', '*.PNG']:
            import glob
            for img_path in glob.glob(os.path.join(self.input_dir, ext)):
                doc_name = os.path.splitext(os.path.basename(img_path))[0]
                lines = self.segment_image(img_path, doc_name)
                total_lines += lines

        # Procesar PDFs
        import glob
        for pdf_path in glob.glob(os.path.join(self.input_dir, '*.pdf')):
            doc_name = os.path.splitext(os.path.basename(pdf_path))[0]
            lines = self.segment_pdf(pdf_path, doc_name)
            total_lines += lines

        print(f"\n{'='*80}")
        print(f"✅ SEGMENTACIÓN COMPLETADA")
        print(f"{'='*80}")
        print(f"Total de líneas extraídas: {total_lines}")
        print(f"\nUbicación:")
        print(f"  Imágenes: {self.output_dir}/images/")
        print(f"  Transcripciones: {self.output_dir}/transcriptions/")
        print(f"\n📝 SIGUIENTE PASO:")
        print(f"  1. Abre cada imagen en: {self.output_dir}/images/")
        print(f"  2. Lee el texto manuscrito")
        print(f"  3. Escribe la transcripción en el .txt correspondiente")
        print(f"  4. Ejemplo:")
        print(f"     IMG_0300_line_000.png → Lee la imagen")
        print(f"     IMG_0300_line_000.txt → Escribe: 'En la ciudad de Quito'")

        return total_lines


if __name__ == "__main__":
    segmenter = CustomDocSegmenter()
    segmenter.segment_all()
