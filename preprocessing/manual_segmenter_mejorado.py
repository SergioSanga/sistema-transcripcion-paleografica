#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Segmentador MANUAL MEJORADO de líneas
Corrige problemas: visualización parcial, texto cortado, palabras en los bordes
"""

import sys
import io

# Configurar codificacion UTF-8 para Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np
import os
from pathlib import Path


class ManualLineSegmenterMejorado:
    """Segmentador manual mejorado - versión corregida"""

    def __init__(self, input_dir='data/raw', output_dir='data/custom_dataset'):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.img_height = 64
        self.img_width = 512

        # NUEVO: Márgenes GENEROSOS de seguridad (en píxeles originales)
        # Para texto paleográfico inclinado/ondulado con trazos largos
        self.margin_top = 30     # Margen superior extra (captura f, l, t altas)
        self.margin_bottom = 30  # Margen inferior extra (captura g, j, p, q, y bajas)

        os.makedirs(os.path.join(output_dir, 'images'), exist_ok=True)
        os.makedirs(os.path.join(output_dir, 'transcriptions'), exist_ok=True)

        # Estado
        self.y_positions = []
        self.current_img = None
        self.display_img = None
        self.doc_name = ""
        self.original_height = 0
        self.original_width = 0
        self.scale_factor = 1.0

    def mouse_callback(self, event, x, y, flags, param):
        """Callback del mouse - registra clics para marcar líneas"""
        if event == cv2.EVENT_LBUTTONDOWN:
            # Ajustar Y a escala original
            y_original = int(y / self.scale_factor)

            self.y_positions.append(y_original)
            self.y_positions.sort()

            print(f"   ✓ Línea marcada en Y={y_original}")

            # Redibujar
            self.draw_lines()

    def draw_lines(self):
        """Dibuja las líneas marcadas en la imagen"""
        display = self.display_img.copy()

        # Dibujar líneas marcadas
        for y_orig in self.y_positions:
            y_display = int(y_orig * self.scale_factor)
            cv2.line(display, (0, y_display), (display.shape[1], y_display),
                    (0, 0, 255), 2)

            # Número de línea
            line_num = self.y_positions.index(y_orig) + 1
            cv2.putText(display, f"L{line_num}", (10, y_display - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        cv2.imshow('Segmentación Manual - MEJORADA', display)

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
        self.original_width = gray.shape[1]

        # MEJORADO: Redimensionar COMPLETO para display
        # Calcular escala para que quepa TODA la imagen en pantalla
        max_display_height = 900  # Altura máxima de ventana
        max_display_width = 1400  # Ancho máximo de ventana

        # Calcular factor de escala que respete AMBAS dimensiones
        scale_h = max_display_height / gray.shape[0]
        scale_w = max_display_width / gray.shape[1]
        self.scale_factor = min(scale_h, scale_w, 1.0)  # No agrandar, solo reducir

        new_height = int(gray.shape[0] * self.scale_factor)
        new_width = int(gray.shape[1] * self.scale_factor)

        self.display_img = cv2.resize(gray, (new_width, new_height))

        # Resetear
        self.y_positions = []

        print("\n📝 INSTRUCCIONES PARA TEXTO PALEOGRÁFICO:")
        print("   1. Verás la imagen COMPLETA del documento")
        print("   2. Haz CLIC en el ESPACIO entre cada línea de texto")
        print("   3. NO te preocupes por:")
        print("      - Texto inclinado/ondulado → Se capturará completo")
        print("      - Letras con trazos largos (f,g,j,p,q,y) → Márgenes de 30px")
        print("      - Líneas levemente curvas → El margen las captura")
        print("   4. IMPORTANTE: Marca SOLO en espacios claros entre líneas")
        print("   5. Mejor marcar MENOS líneas bien que muchas mal")
        print("   ")
        print("   CONTROLES:")
        print("   - ENTER: Finalizar y extraer líneas")
        print("   - 'u': Deshacer último clic")
        print("   - 'r': Reiniciar todo")
        print("   - 'q': Saltar este documento")
        print(f"\n📊 Imagen original: {gray.shape[1]}x{gray.shape[0]} px")
        print(f"   Escala de visualización: {self.scale_factor:.2f}x")
        print(f"   Tamaño en pantalla: {new_width}x{new_height} px\n")

        # Crear ventana con tamaño exacto
        cv2.namedWindow('Segmentación Manual - MEJORADA', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Segmentación Manual - MEJORADA', new_width, new_height)

        # Mostrar imagen inicial
        cv2.imshow('Segmentación Manual - MEJORADA', self.display_img)
        cv2.waitKey(100)  # Dar tiempo para que se dibuje

        # Configurar callback
        cv2.setMouseCallback('Segmentación Manual - MEJORADA', self.mouse_callback)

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
                cv2.imshow('Segmentación Manual - MEJORADA', self.display_img)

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

        # Extraer líneas con márgenes de seguridad
        lines_extracted = self.extract_lines()

        return lines_extracted

    def extract_lines(self):
        """Extrae las líneas CON MÁRGENES DE SEGURIDAD"""
        if len(self.y_positions) == 0:
            print("\n⚠️  Sin líneas marcadas, no se extrajo nada")
            return 0

        # Agregar inicio y fin
        y_cuts = [0] + self.y_positions + [self.current_img.shape[0]]

        print(f"\n🔄 Extrayendo {len(y_cuts)-1} líneas CON MÁRGENES...")

        lines_extracted = 0

        for i in range(len(y_cuts) - 1):
            y_start = y_cuts[i]
            y_end = y_cuts[i + 1]

            # NUEVO: Agregar márgenes de seguridad
            # Esto evita cortar palabras en los bordes
            y_start_safe = max(0, y_start - self.margin_top)
            y_end_safe = min(self.current_img.shape[0], y_end + self.margin_bottom)

            # Extraer región CON MÁRGENES
            line_img = self.current_img[y_start_safe:y_end_safe, :]

            # Verificar que no esté vacía
            if line_img.shape[0] < 15:  # Aumentado mínimo
                print(f"   ⚠️  Línea {i} muy pequeña, saltando...")
                continue

            # NUEVO: Limpiar bordes (quitar espacios en blanco extremos)
            line_img = self.trim_whitespace(line_img)

            # Redimensionar a tamaño estándar
            resized = self.resize_line_improved(line_img)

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
            print(f"   ✅ Línea {i}: {line_img.shape[1]}x{line_img.shape[0]} → 512x64 px")

        print(f"\n✅ Extraídas: {lines_extracted} líneas de {self.doc_name}")
        return lines_extracted

    def trim_whitespace(self, img):
        """Elimina espacios en blanco excesivos arriba y abajo"""
        # Proyección vertical
        vertical_proj = np.sum(img < 240, axis=1)  # Contar píxeles oscuros

        # Encontrar primera y última línea con contenido
        rows_with_content = np.where(vertical_proj > 5)[0]

        if len(rows_with_content) == 0:
            return img  # Sin contenido, devolver como está

        top = max(0, rows_with_content[0] - 5)  # Dejar 5px de margen
        bottom = min(img.shape[0], rows_with_content[-1] + 5)

        return img[top:bottom, :]

    def resize_line_improved(self, line_img):
        """Redimensiona línea MEJORADO - maneja mejor proporciones"""
        h, w = line_img.shape

        # Calcular nuevo tamaño manteniendo aspecto
        aspect = w / h
        target_h = self.img_height
        target_w = int(target_h * aspect)

        # Si es más ancho que img_width, ajustar
        if target_w > self.img_width:
            target_w = self.img_width
            target_h = int(target_w / aspect)

        # Si quedó más bajo que img_height después del ajuste, reajustar
        if target_h > self.img_height:
            target_h = self.img_height
            target_w = int(target_h * aspect)
            if target_w > self.img_width:
                target_w = self.img_width

        # Redimensionar con interpolación de alta calidad
        resized = cv2.resize(line_img, (target_w, target_h),
                           interpolation=cv2.INTER_AREA)

        # Crear imagen del tamaño final con padding blanco
        final = np.ones((self.img_height, self.img_width), dtype=np.uint8) * 255

        # Centrar la línea verticalmente y horizontalmente
        y_offset = (self.img_height - target_h) // 2
        x_offset = (self.img_width - target_w) // 2

        final[y_offset:y_offset+target_h, x_offset:x_offset+target_w] = resized

        return final

    def segment_all(self):
        """Segmenta todos los documentos en input_dir"""
        print("="*70)
        print("SEGMENTACIÓN MANUAL MEJORADA DE DOCUMENTOS")
        print("="*70)
        print("\n🔧 MEJORAS EN ESTA VERSIÓN:")
        print("  ✅ Muestra la imagen COMPLETA (no cortada)")
        print("  ✅ Márgenes GENEROSOS de 30px (captura letras altas/bajas)")
        print("  ✅ Perfecto para texto paleográfico inclinado/ondulado")
        print("  ✅ NO corta trazos largos (f, g, j, p, q, y)")
        print("  ✅ Limpia espacios en blanco excesivos")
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
        print(f"  python pipeline_completo_paleografico.py --step 2")

        return total_lines


def main():
    print("\n🖱️  SEGMENTADOR MANUAL MEJORADO")
    print("="*70)
    print("✅ CORRECCIONES APLICADAS:")
    print("  1. Visualización COMPLETA de la imagen")
    print("  2. Márgenes de seguridad (no corta palabras)")
    print("  3. Mejor manejo de texto chueco")
    print("  4. Limpieza automática de espacios en blanco")
    print("="*70)

    input("\n✅ Presiona ENTER para comenzar...")

    segmenter = ManualLineSegmenterMejorado()
    segmenter.segment_all()


if __name__ == "__main__":
    main()
