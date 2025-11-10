"""
Segmentador de líneas para dataset OHG
Extrae líneas individuales de páginas completas usando coordenadas XML
"""

import os
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
import cv2
from pathlib import Path


class OHGLineSegmenter:
    """
    Segmenta páginas del dataset OHG en líneas individuales
    usando las coordenadas del XML
    """

    def __init__(self, base_path='data/ohg_dataset/OHG', output_dir='data/ohg_dataset/lines'):
        """
        Args:
            base_path: Ruta al directorio OHG con imágenes y XML
            output_dir: Directorio donde guardar líneas segmentadas
        """
        self.base_path = base_path
        self.output_dir = output_dir
        self.img_height = 64
        self.img_width = 512  # Aumentado a 512 para soportar textos más largos

        # Crear directorio de salida
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'images'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'transcriptions'), exist_ok=True)

    def parse_coords(self, coords_str):
        """
        Parsea string de coordenadas del XML

        Args:
            coords_str: String "x1,y1 x2,y2 ..."

        Returns:
            numpy array de puntos [[x1,y1], [x2,y2], ...]
        """
        points = []
        for point_str in coords_str.strip().split():
            x, y = map(int, point_str.split(','))
            points.append([x, y])
        return np.array(points)

    def extract_line_image(self, page_img, coords):
        """
        Extrae región de línea de la imagen de página

        Args:
            page_img: Imagen completa de la página
            coords: Coordenadas de la línea

        Returns:
            Imagen de la línea extraída
        """
        # Obtener bounding box
        x_min = coords[:, 0].min()
        x_max = coords[:, 0].max()
        y_min = coords[:, 1].min()
        y_max = coords[:, 1].max()

        # Añadir margen pequeño
        margin = 5
        y_min = max(0, y_min - margin)
        y_max = min(page_img.shape[0], y_max + margin)
        x_min = max(0, x_min - margin)
        x_max = min(page_img.shape[1], x_max + margin)

        # Extraer región
        line_img = page_img[y_min:y_max, x_min:x_max]

        return line_img

    def segment_page(self, jpg_path, xml_path, txt_path):
        """
        Segmenta una página completa en líneas

        Args:
            jpg_path: Ruta a imagen JPG
            xml_path: Ruta a XML con coordenadas
            txt_path: Ruta a TXT con transcripción

        Returns:
            Lista de tuplas (line_image, line_text)
        """
        # Cargar imagen
        page_img = cv2.imread(jpg_path, cv2.IMREAD_GRAYSCALE)
        if page_img is None:
            return []

        # Cargar transcripción completa
        with open(txt_path, 'r', encoding='utf-8') as f:
            full_text = f.read().strip()

        # Limpiar texto
        import re
        full_text = re.sub(r'\s+', ' ', full_text)
        full_text = re.sub(r'\$[a-zA-Z]+:[^\s]*', '', full_text)
        full_text = re.sub(r'\$-[a-zA-Z]+', '', full_text)
        full_text = re.sub(r'\$\^[a-zA-Z]\.', '', full_text)
        full_text = re.sub(r'\s+', ' ', full_text).strip()

        # Dividir en palabras
        words = full_text.split()

        # Parsear XML
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()

            # Namespace
            ns = {'ns': 'http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15'}

            # Encontrar todas las líneas
            text_lines = root.findall('.//ns:TextLine', ns)

            if not text_lines or not words:
                return []

            # Distribuir palabras entre líneas
            words_per_line = len(words) // len(text_lines)
            remainder = len(words) % len(text_lines)

            lines_data = []
            word_index = 0

            for i, text_line in enumerate(text_lines):
                # Obtener coordenadas
                coords_elem = text_line.find('ns:Coords', ns)
                if coords_elem is None:
                    continue

                coords_str = coords_elem.get('points')
                if not coords_str:
                    continue

                coords = self.parse_coords(coords_str)

                # Extraer imagen de línea
                line_img = self.extract_line_image(page_img, coords)

                # Asignar palabras a esta línea
                num_words = words_per_line + (1 if i < remainder else 0)
                line_words = words[word_index:word_index + num_words]
                word_index += num_words

                if not line_words:
                    continue

                line_text = ' '.join(line_words)

                # Limitar longitud a 50 caracteres
                if len(line_text) > 50:
                    # Truncar en palabra
                    truncated = line_text[:50]
                    last_space = truncated.rfind(' ')
                    if last_space > 35:  # Si hay espacio en últimos 30%
                        line_text = truncated[:last_space]
                    else:
                        line_text = truncated

                # Saltar líneas muy cortas
                if len(line_text) < 3:
                    continue

                lines_data.append((line_img, line_text))

            return lines_data

        except Exception as e:
            print(f"  Error procesando XML: {str(e)}")
            return []

    def segment_dataset(self, max_pages=None, verbose=True):
        """
        Segmenta todo el dataset en líneas

        Args:
            max_pages: Número máximo de páginas a procesar (None = todas)
            verbose: Mostrar progreso

        Returns:
            Número total de líneas extraídas
        """
        if verbose:
            print(f"🔪 Segmentando dataset OHG en líneas...")
            print(f"   Base: {self.base_path}")
            print(f"   Output: {self.output_dir}\n")

        # Encontrar todos los archivos JPG
        jpg_files = sorted([f for f in os.listdir(self.base_path) if f.endswith('.jpg')])

        if max_pages:
            jpg_files = jpg_files[:max_pages]

        total_lines = 0
        skipped_pages = 0

        for idx, jpg_file in enumerate(jpg_files):
            base_name = jpg_file.replace('.jpg', '')

            jpg_path = os.path.join(self.base_path, jpg_file)
            xml_path = os.path.join(self.base_path, f"{base_name}.xml")
            txt_path = os.path.join(self.base_path, 'TXT', f"{base_name}.txt")

            # Verificar que existan todos los archivos
            if not os.path.exists(xml_path):
                if verbose:
                    print(f"⚠️  Saltando {jpg_file}: no XML")
                skipped_pages += 1
                continue

            if not os.path.exists(txt_path):
                if verbose:
                    print(f"⚠️  Saltando {jpg_file}: no TXT")
                skipped_pages += 1
                continue

            if verbose:
                print(f"📄 [{idx+1}/{len(jpg_files)}] Procesando {jpg_file}...")

            # Segmentar página
            lines_data = self.segment_page(jpg_path, xml_path, txt_path)

            if not lines_data:
                if verbose:
                    print(f"   ⚠️  No se extrajeron líneas")
                skipped_pages += 1
                continue

            # Guardar líneas
            for line_idx, (line_img, line_text) in enumerate(lines_data):
                # Redimensionar a tamaño estándar
                line_img_resized = cv2.resize(line_img, (self.img_width, self.img_height))

                # Guardar imagen
                img_filename = f"{base_name}_line{line_idx:03d}.png"
                img_path = os.path.join(self.output_dir, 'images', img_filename)
                cv2.imwrite(img_path, line_img_resized)

                # Guardar transcripción
                txt_filename = f"{base_name}_line{line_idx:03d}.txt"
                txt_out_path = os.path.join(self.output_dir, 'transcriptions', txt_filename)
                with open(txt_out_path, 'w', encoding='utf-8') as f:
                    f.write(line_text)

            total_lines += len(lines_data)

            if verbose:
                print(f"   ✓ {len(lines_data)} líneas extraídas")

        if verbose:
            print(f"\n{'='*80}")
            print(f"✅ Segmentación completada:")
            print(f"   - Páginas procesadas: {len(jpg_files) - skipped_pages}/{len(jpg_files)}")
            print(f"   - Páginas saltadas: {skipped_pages}")
            print(f"   - Total líneas: {total_lines}")
            print(f"   - Promedio líneas/página: {total_lines/(len(jpg_files)-skipped_pages):.1f}")
            print(f"{'='*80}\n")

        return total_lines


def load_segmented_lines(lines_dir='data/ohg_dataset/lines', max_samples=None, max_text_length=50, verbose=True):
    """
    Carga líneas segmentadas desde directorio

    Args:
        lines_dir: Directorio con líneas segmentadas
        max_samples: Número máximo de líneas a cargar
        max_text_length: Longitud máxima de transcripción (default 50 para CTC con 64 timesteps)
        verbose: Mostrar información

    Returns:
        (images, transcriptions)
    """
    img_dir = os.path.join(lines_dir, 'images')
    txt_dir = os.path.join(lines_dir, 'transcriptions')

    if not os.path.exists(img_dir) or not os.path.exists(txt_dir):
        raise FileNotFoundError(f"Directorio de líneas no encontrado: {lines_dir}")

    img_files = sorted([f for f in os.listdir(img_dir) if f.endswith('.png')])
    txt_files = sorted([f for f in os.listdir(txt_dir) if f.endswith('.txt')])

    if max_samples:
        img_files = img_files[:max_samples]
        txt_files = txt_files[:max_samples]

    if verbose:
        print(f"📂 Cargando líneas segmentadas desde {lines_dir}...")
        print(f"   Líneas encontradas: {len(img_files)}")

    images = []
    transcriptions = []
    skipped = 0

    for img_file, txt_file in zip(img_files, txt_files):
        # Cargar transcripción primero para filtrar
        txt_path = os.path.join(txt_dir, txt_file)
        with open(txt_path, 'r', encoding='utf-8') as f:
            text = f.read().strip()

        # FILTRAR: Saltar líneas con transcripciones demasiado largas
        # CTC requiere timesteps >= label_length
        # Con timesteps=64 (img_width=512), max_label_length=60, necesitamos margen
        if len(text) > max_text_length:
            skipped += 1
            continue

        # Cargar imagen
        img_path = os.path.join(img_dir, img_file)
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        img = img.astype(np.float32) / 255.0

        images.append(img)
        transcriptions.append(text)

    images = np.array(images).reshape(-1, 64, 512, 1)  # Actualizado a 512 width

    if verbose:
        lengths = [len(t) for t in transcriptions]
        print(f"✅ Líneas cargadas: {len(images)}")
        print(f"   Líneas filtradas (>{max_text_length} chars): {skipped}")
        print(f"   Shape: {images.shape}")
        print(f"   Longitud transcripciones: {min(lengths)}-{max(lengths)} chars (promedio: {np.mean(lengths):.1f})")
        print(f"   Ejemplo: {transcriptions[0][:60]}...")

    return images, transcriptions


if __name__ == "__main__":
    # Segmentar dataset
    segmenter = OHGLineSegmenter()
    total_lines = segmenter.segment_dataset(max_pages=50, verbose=True)

    print(f"\n✅ Se extrajeron {total_lines} líneas")

    # Cargar y mostrar muestra
    print(f"\n📊 Cargando muestra de líneas...")
    images, transcriptions = load_segmented_lines(max_samples=10, verbose=True)
