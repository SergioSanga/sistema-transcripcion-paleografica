#!/usr/bin/env python3
"""
Herramienta SIMPLE: Copia cada línea al escritorio para que la veas
"""

import os
import shutil


class TranscriptorSimple:
    """Copia cada imagen al escritorio para transcribir"""

    def __init__(self, dataset_dir='data/custom_dataset'):
        self.dataset_dir = dataset_dir
        self.images_dir = os.path.join(dataset_dir, 'images')
        self.transcriptions_dir = os.path.join(dataset_dir, 'transcriptions')

        # Directorio donde copiar las imágenes (Escritorio)
        self.desktop_dir = os.path.expanduser('~/Desktop')
        self.current_image_name = 'LINEA_ACTUAL_TRANSCRIBIR.png'
        self.current_image_path = os.path.join(self.desktop_dir, self.current_image_name)

        # Obtener lista de imágenes
        self.image_files = sorted([f for f in os.listdir(self.images_dir) if f.endswith('.png')])

        # Cargar progreso
        self.load_progress()

    def load_progress(self):
        """Carga el progreso de transcripción"""
        self.transcribed = []
        self.pending = []

        for img_file in self.image_files:
            txt_file = img_file.replace('.png', '.txt')
            txt_path = os.path.join(self.transcriptions_dir, txt_file)

            if os.path.exists(txt_path):
                with open(txt_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        self.transcribed.append(img_file)
                    else:
                        self.pending.append(img_file)
            else:
                self.pending.append(img_file)

    def show_stats(self):
        """Muestra estadísticas"""
        total = len(self.image_files)
        done = len(self.transcribed)

        print("\n" + "="*70)
        print("📊 PROGRESO")
        print("="*70)
        print(f"Total:        {total} líneas")
        print(f"✅ Transcritas: {done} ({100*done/total:.1f}%)")
        print(f"⏳ Pendientes:  {total-done}")

        if done >= 50:
            print(f"\n🎉 ¡{done} líneas! LISTO PARA ENTRENAR")
        elif done > 0:
            print(f"\n⏳ Llevas {done} - Faltan {50-done} para entrenar")

        print("="*70 + "\n")

    def transcribir(self, start_from=0):
        """Transcribir líneas"""
        print("\n" + "="*70)
        print("🖊️  TRANSCRIPTOR SIMPLE")
        print("="*70)
        print("CÓMO FUNCIONA:")
        print("  1. Se copia la imagen a tu ESCRITORIO como:")
        print(f"     {self.current_image_name}")
        print("  2. Abre esa imagen (doble-clic en el escritorio)")
        print("  3. Mira la imagen y escribe EXACTAMENTE lo que dice")
        print("  4. Presiona ENTER y continúa con la siguiente")
        print("")
        print("COMANDOS: 'q'=salir, 's'=saltar, 'p'=anterior")
        print("="*70)

        input("\n✅ Presiona ENTER para empezar...")

        current_index = start_from

        while current_index < len(self.image_files):
            img_file = self.image_files[current_index]
            txt_file = img_file.replace('.png', '.txt')

            # Rutas
            img_path = os.path.join(self.images_dir, img_file)
            txt_path = os.path.join(self.transcriptions_dir, txt_file)

            # Copiar imagen al escritorio
            shutil.copy2(img_path, self.current_image_path)

            # Cargar transcripción existente
            existing = ""
            if os.path.exists(txt_path):
                with open(txt_path, 'r', encoding='utf-8') as f:
                    existing = f.read().strip()

            # Mostrar info
            print(f"\n{'='*70}")
            print(f"📄 LÍNEA {current_index + 1}/{len(self.image_files)}")
            print(f"📁 {img_file}")
            print("="*70)

            if existing:
                print(f"✅ Ya transcrita: '{existing}'")

            print(f"\n🖼️  IMAGEN COPIADA AL ESCRITORIO:")
            print(f"   Abre: {self.current_image_path}")
            print(f"   (Haz doble-clic en '{self.current_image_name}' en tu escritorio)")

            # Pedir transcripción
            print("\n" + "─"*70)
            if existing:
                prompt = f"Transcripción [ENTER=mantener '{existing}']: "
            else:
                prompt = "Transcripción: "

            transcription = input(prompt).strip()

            # Procesar
            if transcription.lower() == 'q':
                print("\n👋 Saliendo...")
                break
            elif transcription.lower() == 's':
                print("⏭️  Saltada")
                current_index += 1
                continue
            elif transcription.lower() == 'p':
                if current_index > 0:
                    current_index -= 1
                    print("⬅️  Anterior...")
                else:
                    print("⚠️  Primera línea")
                continue
            elif transcription == "" and existing:
                print(f"✅ Mantenida")
                current_index += 1
                continue
            elif transcription == "":
                print("⚠️  Vacía - saltando")
                current_index += 1
                continue

            # Guardar
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(transcription)

            print(f"✅ GUARDADA: '{transcription}'")
            current_index += 1

        # Limpiar imagen del escritorio
        if os.path.exists(self.current_image_path):
            os.remove(self.current_image_path)
            print(f"\n🗑️  Imagen temporal eliminada del escritorio")

        # Stats finales
        self.load_progress()
        self.show_stats()


def main():
    tool = TranscriptorSimple()
    tool.show_stats()

    print("OPCIONES:")
    print("  1. Transcribir pendientes")
    print("  2. Transcribir desde inicio")
    print("  3. Salir")

    choice = input("\nOpción [1]: ").strip() or "1"

    if choice == "1":
        start = len(tool.transcribed)
        if start >= len(tool.image_files):
            print("\n✅ ¡Todo transcrito!")
        else:
            tool.transcribir(start_from=start)
    elif choice == "2":
        tool.transcribir(start_from=0)
    else:
        print("👋 Adiós!")
        return

    # Resumen final
    if choice in ["1", "2"]:
        print("\n" + "="*70)
        print("📊 RESUMEN FINAL")
        print("="*70)
        tool.load_progress()
        done = len(tool.transcribed)
        print(f"Transcritas: {done}/143")

        if done >= 50:
            print("\n🎉 ¡LISTO! Ejecuta: python3 run_experiments.py")
        elif done > 0:
            print(f"\n💪 Continúa - Faltan {50-done}")

        print("="*70)


if __name__ == "__main__":
    main()
