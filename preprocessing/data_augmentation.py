#!/usr/bin/env python3
"""
Data Augmentation para HTR
Aumenta el dataset aplicando transformaciones realistas
"""

import cv2
import numpy as np
import os
from PIL import Image
import random


class HTRDataAugmenter:
    """Aumenta dataset de líneas manuscritas con transformaciones realistas"""

    def __init__(self, input_dir='data/custom_dataset', output_dir='data/custom_dataset_augmented'):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.images_in = os.path.join(input_dir, 'images')
        self.trans_in = os.path.join(input_dir, 'transcriptions')
        self.images_out = os.path.join(output_dir, 'images')
        self.trans_out = os.path.join(output_dir, 'transcriptions')

        # Crear directorios
        os.makedirs(self.images_out, exist_ok=True)
        os.makedirs(self.trans_out, exist_ok=True)

    def add_noise(self, img):
        """Añade ruido gaussiano"""
        noise = np.random.normal(0, 5, img.shape).astype(np.uint8)
        noisy = cv2.add(img, noise)
        return noisy

    def adjust_brightness(self, img, factor):
        """Ajusta brillo (simula diferentes condiciones de iluminación)"""
        hsv = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR), cv2.COLOR_BGR2HSV)
        hsv = hsv.astype(np.float32)
        hsv[:, :, 2] = hsv[:, :, 2] * factor
        hsv[:, :, 2] = np.clip(hsv[:, :, 2], 0, 255)
        hsv = hsv.astype(np.uint8)
        result = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        return cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)

    def adjust_contrast(self, img, factor):
        """Ajusta contraste"""
        mean = np.mean(img)
        contrasted = mean + factor * (img - mean)
        return np.clip(contrasted, 0, 255).astype(np.uint8)

    def elastic_transform(self, img, alpha=5, sigma=3):
        """Deformación elástica suave (simula variaciones de escritura)"""
        random_state = np.random.RandomState(None)

        shape = img.shape
        dx = cv2.GaussianBlur((random_state.rand(*shape) * 2 - 1), (0, 0), sigma) * alpha
        dy = cv2.GaussianBlur((random_state.rand(*shape) * 2 - 1), (0, 0), sigma) * alpha

        x, y = np.meshgrid(np.arange(shape[1]), np.arange(shape[0]))
        indices = (np.clip(y + dy, 0, shape[0] - 1).astype(np.int32),
                  np.clip(x + dx, 0, shape[1] - 1).astype(np.int32))

        return img[indices]

    def add_blur(self, img, kernel_size=3):
        """Añade desenfoque (simula cámara desenfocada)"""
        return cv2.GaussianBlur(img, (kernel_size, kernel_size), 0)

    def rotate_slight(self, img, angle):
        """Rotación leve (simula inclinación al escanear)"""
        h, w = img.shape
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(img, M, (w, h),
                                 borderMode=cv2.BORDER_CONSTANT,
                                 borderValue=255)
        return rotated

    def augment_image(self, img, aug_type):
        """Aplica una transformación específica"""
        if aug_type == 'original':
            return img
        elif aug_type == 'noise':
            return self.add_noise(img)
        elif aug_type == 'bright':
            return self.adjust_brightness(img, 1.2)
        elif aug_type == 'dark':
            return self.adjust_brightness(img, 0.8)
        elif aug_type == 'contrast+':
            return self.adjust_contrast(img, 1.3)
        elif aug_type == 'contrast-':
            return self.adjust_contrast(img, 0.7)
        elif aug_type == 'elastic':
            return self.elastic_transform(img, alpha=5, sigma=3)
        elif aug_type == 'blur':
            return self.add_blur(img, kernel_size=3)
        elif aug_type == 'rotate+':
            return self.rotate_slight(img, 1.5)
        elif aug_type == 'rotate-':
            return self.rotate_slight(img, -1.5)
        elif aug_type == 'combo1':
            # Combinación: ruido + brillo
            temp = self.add_noise(img)
            return self.adjust_brightness(temp, 1.1)
        elif aug_type == 'combo2':
            # Combinación: contraste + elastic
            temp = self.adjust_contrast(img, 1.2)
            return self.elastic_transform(temp, alpha=3, sigma=2)
        else:
            return img

    def augment_dataset(self, augmentations_per_image=4):
        """
        Aumenta el dataset completo

        Args:
            augmentations_per_image: Cuántas versiones aumentadas por imagen (default: 4)
                                    Total final = original + augmentations_per_image
        """
        print("="*80)
        print("DATA AUGMENTATION PARA HTR")
        print("="*80)

        # Tipos de augmentación disponibles
        aug_types = ['noise', 'bright', 'dark', 'contrast+', 'contrast-',
                     'elastic', 'blur', 'rotate+', 'rotate-', 'combo1', 'combo2']

        # Obtener lista de imágenes
        image_files = sorted([f for f in os.listdir(self.images_in) if f.endswith('.png')])

        print(f"\n📊 Configuración:")
        print(f"   Imágenes originales: {len(image_files)}")
        print(f"   Augmentaciones por imagen: {augmentations_per_image}")
        print(f"   Total final: {len(image_files) * (1 + augmentations_per_image)} líneas")
        print(f"\n🔄 Procesando...\n")

        total_generated = 0

        for img_file in image_files:
            img_path = os.path.join(self.images_in, img_file)
            txt_file = img_file.replace('.png', '.txt')
            txt_path = os.path.join(self.trans_in, txt_file)

            # Leer imagen y transcripción
            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                print(f"   ⚠️  Error leyendo: {img_file}")
                continue

            transcription = ""
            if os.path.exists(txt_path):
                with open(txt_path, 'r', encoding='utf-8') as f:
                    transcription = f.read().strip()

            # Si no hay transcripción, saltar
            if not transcription:
                print(f"   ⏭️  Sin transcripción: {img_file}")
                continue

            # Copiar original
            base_name = img_file.replace('.png', '')

            # Original
            orig_img_out = os.path.join(self.images_out, f"{base_name}_orig.png")
            orig_txt_out = os.path.join(self.trans_out, f"{base_name}_orig.txt")
            cv2.imwrite(orig_img_out, img)
            with open(orig_txt_out, 'w', encoding='utf-8') as f:
                f.write(transcription)
            total_generated += 1

            # Generar augmentaciones
            selected_augs = random.sample(aug_types, min(augmentations_per_image, len(aug_types)))

            for i, aug_type in enumerate(selected_augs):
                aug_img = self.augment_image(img, aug_type)

                aug_img_out = os.path.join(self.images_out, f"{base_name}_aug{i+1}_{aug_type}.png")
                aug_txt_out = os.path.join(self.trans_out, f"{base_name}_aug{i+1}_{aug_type}.txt")

                cv2.imwrite(aug_img_out, aug_img)
                with open(aug_txt_out, 'w', encoding='utf-8') as f:
                    f.write(transcription)

                total_generated += 1

            if total_generated % 50 == 0:
                print(f"   ✅ Generadas: {total_generated} líneas...")

        print(f"\n{'='*80}")
        print(f"✅ AUGMENTATION COMPLETADA")
        print(f"{'='*80}")
        print(f"Total generadas: {total_generated} líneas")
        print(f"\nUbicación:")
        print(f"  Imágenes: {self.images_out}/")
        print(f"  Transcripciones: {self.trans_out}/")

        # Calcular nuevo split
        train = int(total_generated * 0.70)
        val = int(total_generated * 0.15)
        test = int(total_generated * 0.15)

        print(f"\n📊 Nuevo split (70/15/15):")
        print(f"   Training:   {train} líneas")
        print(f"   Validation: {val} líneas")
        print(f"   Test:       {test} líneas")

        if train >= 300:
            print(f"\n🎉 ¡EXCELENTE! {train} líneas de training es suficiente")
        elif train >= 200:
            print(f"\n✅ ACEPTABLE: {train} líneas de training es suficiente para tesis")
        else:
            print(f"\n⚠️  {train} líneas de training es poco, considera más augmentación")

        return total_generated


def main():
    import argparse

    parser = argparse.ArgumentParser(description='Data Augmentation para HTR')
    parser.add_argument('--augmentations', type=int, default=4,
                       help='Augmentaciones por imagen (default: 4)')

    args = parser.parse_args()

    augmenter = HTRDataAugmenter()
    augmenter.augment_dataset(augmentations_per_image=args.augmentations)


if __name__ == "__main__":
    main()
