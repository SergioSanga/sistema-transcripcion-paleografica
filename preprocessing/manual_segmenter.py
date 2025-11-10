#!/usr/bin/env python3
"""
Segmentador MANUAL de líneas
El usuario hace clic para marcar dónde cortar cada línea
"""

import cv2
import numpy as np
import os
from pathlib import Path


class ManualLineSegmenter:
    """Segmentador manual - tú marcas las líneas con clics"""

    def __init__(self, input_dir='data/raw', output_dir='data/custom_dataset'):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.img_height = 64
        self.img_width = 512

        os.makedirs(os.path.join(output_dir, 'images'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'transcriptions'), exist_ok=True)

        # Estado
        self.y_positions = []  # Posiciones Y donde cortar
        self.current_img = None
        self.display_img = None
        self.doc_name = ""
        self.original_height = 0

    def mouse_callback(self, event, x, y, flags, param):
        """Callback del mouse - registra clics para marcar líneas"""
        if event == cv2.EVENT_LBUTTONDOWN:
            # Ajustar Y a escala original
            scale_factor = self.original_height / self.display_img.shape[0]
            y_original = int(y * scale_factor)

            self.y_positions.append(y_original)
            self.y_positions.sort()

            print(f"   ✓ Línea marcada en Y={y_original}")

            # Redibujar
            self.draw_lines()

    def draw_lines(self):
        """Dibuja las líneas marcadas en la imagen"""
        display = self.display_img.copy()

        scale_factor = display.shape[0] / self.original_height

        # Dibujar líneas marcadas
        for y_orig in self.y_positions:
            y_display = int(y_orig * scale_factor)
            cv2.line(display, (0, y_display), (display.shape[1], y_display),
                    (0, 0, 255), 2)

            # Número de línea
            line_num = self.y_positions.index(y_orig) + 1
            cv2.putText(display, f"L{line_num}", (10, y_display - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        cv2.imshow('Segmentación Manual', display)

    def segment_document(self, img_path):
        """Segmenta un documento manualmente"""
        self.doc_name = os.path.splitext(os.path.basename(img_path))[0]

        print(f"\n{'='*70}")
        print(f"📄 SEGMENTANDO: {self.doc_name}")
        print(f"{'='*70}")

        # Leer imagen
        self.current_img = cv2.imread(img_path)
        if self.current_img is None:
            print(f"❌ Error leyendo imagen")
            return 0

        # Convertir a escala de grises
        if len(self.current_img.shape) == 3:
            gray = cv2.cvtColor(self.current_img, cv2.COLOR_BGR2GRAY)
        else:
            gray = self.current_img.copy()

        self.current_img = gray
        self.original_height = gray.shape[0]

        # Redimensionar para display (si es muy grande)
        max_height = 1000
        if gray.shape[0] > max_height:
            scale = max_height / gray.shape[0]
            new_width = int(gray.shape[1] * scale)
            self.display_img = cv2.resize(gray, (new_width, max_height))
        else:
            self.display_img = gray.copy()

        # Resetear
        self.y_positions = []

        print("\n📝 INSTRUCCIONES:")
        print("   1. Haz CLIC en cada SEPARACIÓN entre líneas")
        print("   2. Los clics marcan dónde CORTAR (entre línea y línea)")
        print("   3. Haz clic de ARRIBA hacia ABAJO")
        print("   4. Presiona 'ENTER' cuando termines")
        print("   5. Presiona 'r' para REINICIAR")
        print("   6. Presiona 'u' para deshacer último clic")
        print("   7. Presiona 'q' para SALTAR este documento")
        print("\n💡 TIP: Haz zoom en la ventana si no se ve bien")
        print(f"\n📊 Imagen: {gray.shape[1]}x{gray.shape[0]} px\n")

        # Crear ventana
        cv2.namedWindow('Segmentación Manual', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Segmentación Manual', 1200, 800)

        # Mostrar imagen inicial ANTES de setear el callback
        cv2.imshow('Segmentación Manual', self.display_img)
        cv2.waitKey(1)  # Dar tiempo para que se cree la ventana

        # Ahora sí configurar el callback
        cv2.setMouseCallback('Segmentación Manual', self.mouse_callback)

        while True:
            key = cv2.waitKey(1) & 0xFF

            if key == 13:  # ENTER
                if len(self.y_positions) == 0:
                    print("\n⚠️  No marcaste ninguna línea")
                    print("   ¿Continuar sin segmentar? (s/n): ", end='')
                    response = input()
                    if response.lower() != 's':
                        continue
                break

            elif key == ord('r'):  # Reiniciar
                print("   🔄 Reiniciando...")
                self.y_positions = []
                cv2.imshow('Segmentación Manual', self.display_img)

            elif key == ord('u'):  # Undo
                if len(self.y_positions) > 0:
                    removed = self.y_positions.pop()
                    print(f"   ⬅️  Eliminada línea en Y={removed}")
                    self.draw_lines()

            elif key == ord('q'):  # Saltar
                print("   ⏭️  Documento saltado")
                cv2.destroyAllWindows()
                return 0

        cv2.destroyAllWindows()

        # Extraer líneas
        lines_extracted = self.extract_lines()

        return lines_extracted

    def extract_lines(self):
        """Extrae las líneas basándose en las posiciones marcadas"""
        if len(self.y_positions) == 0:
            print("\n⚠️  Sin líneas marcadas, no se extrajo nada")
            return 0

        # Agregar inicio y fin
        y_cuts = [0] + self.y_positions + [self.current_img.shape[0]]

        print(f"\n🔄 Extrayendo {len(y_cuts)-1} líneas...")

        lines_extracted = 0

        for i in range(len(y_cuts) - 1):
            y_start = y_cuts[i]
            y_end = y_cuts[i + 1]

            # Extraer región
            line_img = self.current_img[y_start:y_end, :]

            # Verificar que no esté vacía
            if line_img.shape[0] < 10:
                print(f"   ⚠️  Línea {i} muy pequeña, saltando...")
                continue

            # Redimensionar a tamaño estándar
            resized = self.resize_line(line_img)

            # Guardar
            line_filename = f"{self.doc_name}_line_{i:03d}.png"
            img_path = os.path.join(self.output_dir, 'images', line_filename)
            cv2.imwrite(img_path, resized)

            # Crear archivo de transcripción vacío
            txt_filename = f"{self.doc_name}_line_{i:03d}.txt"
            txt_path = os.path.join(self.output_dir, 'transcriptions', txt_filename)
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write("")

            lines_extracted += 1
            print(f"   ✅ Línea {i}: guardada ({line_img.shape[1]}x{line_img.shape[0]} px)")

        print(f"\n✅ Extraídas: {lines_extracted} líneas de {self.doc_name}")
        return lines_extracted

    def resize_line(self, line_img):
        """Redimensiona línea a tamaño estándar manteniendo aspecto"""
        h, w = line_img.shape

        # Calcular nuevo tamaño manteniendo aspecto
        aspect = w / h
        new_h = self.img_height
        new_w = int(new_h * aspect)

        # Si es más ancho que img_width, ajustar
        if new_w > self.img_width:
            new_w = self.img_width
            new_h = int(new_w / aspect)

        # Redimensionar
        resized = cv2.resize(line_img, (new_w, new_h), interpolation=cv2.INTER_AREA)

        # Crear imagen del tamaño final con padding
        final = np.ones((self.img_height, self.img_width), dtype=np.uint8) * 255

        # Centrar la línea
        y_offset = (self.img_height - new_h) // 2
        x_offset = (self.img_width - new_w) // 2

        final[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = resized

        return final

    def segment_all(self):
        """Segmenta todos los documentos en input_dir"""
        print("="*70)
        print("SEGMENTACIÓN MANUAL DE DOCUMENTOS")
        print("="*70)
        print("\n📝 Vas a segmentar cada documento haciendo clic entre líneas\n")

        # Buscar imágenes
        import glob
        image_files = []

        for ext in ['*.jpg', '*.png', '*.JPG', '*.PNG']:
            image_files.extend(glob.glob(os.path.join(self.input_dir, ext)))

        if len(image_files) == 0:
            print("❌ No se encontraron imágenes en", self.input_dir)
            return 0

        print(f"📊 Documentos encontrados: {len(image_files)}\n")

        total_lines = 0

        for i, img_path in enumerate(sorted(image_files)):
            print(f"\n📄 Documento {i+1}/{len(image_files)}")
            lines = self.segment_document(img_path)
            total_lines += lines

            if i < len(image_files) - 1:
                print(f"\n⏳ Siguiente documento en 2 segundos...")
                import time
                time.sleep(2)

        print(f"\n{'='*70}")
        print(f"✅ SEGMENTACIÓN MANUAL COMPLETADA")
        print(f"{'='*70}")
        print(f"Total de líneas extraídas: {total_lines}")
        print(f"\nUbicación:")
        print(f"  Imágenes: {self.output_dir}/images/")
        print(f"  Transcripciones: {self.output_dir}/transcriptions/")
        print(f"\n📝 SIGUIENTE PASO:")
        print(f"  python3 transcribir.py")

        return total_lines


def main():
    print("\n🖱️  SEGMENTADOR MANUAL DE LÍNEAS")
    print("="*70)
    print("Vas a marcar manualmente dónde cortar cada línea")
    print("Esto garantiza segmentación perfecta para documentos coloniales")
    print("="*70)

    input("\n✅ Presiona ENTER para comenzar...")

    segmenter = ManualLineSegmenter()
    segmenter.segment_all()


if __name__ == "__main__":
    main()