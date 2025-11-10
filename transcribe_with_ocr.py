#!/usr/bin/env python3
"""
TRANSCRIPCIÓN ASISTIDA POR OCR
Usa Tesseract para pre-transcribir, luego corriges manualmente
Ahorra 60-70% del tiempo de transcripción
"""

import os
import sys
from pathlib import Path

try:
    import pytesseract
    from PIL import Image
except ImportError:
    print("📦 Instalando dependencias...")
    os.system('pip install pytesseract pillow -q')
    import pytesseract
    from PIL import Image

print("\n" + "="*80)
print("🤖 TRANSCRIPCIÓN ASISTIDA POR OCR")
print("   Tesseract pre-transcribe → Tú corriges → 100% preciso")
print("="*80 + "\n")

# Configuración
IMAGES_DIR = 'data/custom_dataset/images'
TRANSCRIPTIONS_DIR = 'data/custom_dataset/transcriptions'

# Verificar directorios
if not os.path.exists(IMAGES_DIR):
    print(f"❌ ERROR: No existe {IMAGES_DIR}")
    print(f"\n💡 Primero segmenta tu documento:")
    print(f"   python3 preprocessing/manual_segmenter.py\n")
    sys.exit(1)

os.makedirs(TRANSCRIPTIONS_DIR, exist_ok=True)

# Configurar Tesseract para español
tesseract_config = '--oem 3 --psm 7 -l spa'

# Obtener lista de imágenes
image_files = sorted([f for f in os.listdir(IMAGES_DIR) if f.endswith('.png')])

if not image_files:
    print(f"❌ No se encontraron imágenes en {IMAGES_DIR}\n")
    sys.exit(1)

print(f"📊 Encontradas {len(image_files)} líneas para transcribir\n")

# Estadísticas
transcribed = 0
skipped = 0
corrected = 0

for i, img_file in enumerate(image_files, 1):
    img_path = os.path.join(IMAGES_DIR, img_file)
    txt_file = img_file.replace('.png', '.txt')
    txt_path = os.path.join(TRANSCRIPTIONS_DIR, txt_file)

    # Verificar si ya está transcrita
    if os.path.exists(txt_path):
        with open(txt_path, 'r', encoding='utf-8') as f:
            existing = f.read().strip()
        if len(existing) > 0:
            skipped += 1
            continue

    print("="*80)
    print(f"📄 Línea {i}/{len(image_files)}: {img_file}")
    print("="*80)

    # OCR automático
    try:
        img = Image.open(img_path)
        ocr_text = pytesseract.image_to_string(img, config=tesseract_config).strip()

        if ocr_text:
            print(f"\n🤖 OCR automático sugiere:")
            print(f"   \"{ocr_text}\"")
        else:
            print(f"\n⚠️  OCR no detectó texto")
            ocr_text = ""

    except Exception as e:
        print(f"\n⚠️  Error en OCR: {e}")
        ocr_text = ""

    # Abrir imagen para que el usuario vea
    print(f"\n🖼️  Abriendo imagen para verificar...")
    os.system(f'eog "{img_path}" 2>/dev/null &')

    # Pedir corrección/confirmación
    print(f"\n" + "─"*80)
    print(f"Opciones:")
    print(f"  1. Presiona ENTER si el OCR es correcto")
    print(f"  2. Escribe la transcripción correcta")
    print(f"  3. Escribe 's' para saltar")
    print(f"  4. Escribe 'q' para salir")
    print(f"─"*80)

    user_input = input(f"Transcripción: ").strip()

    # Cerrar visor de imagen
    os.system('pkill eog 2>/dev/null')

    if user_input.lower() == 'q':
        print("\n⚠️  Saliendo...")
        break
    elif user_input.lower() == 's':
        print("⏭️  Saltando línea\n")
        continue
    elif user_input == '':
        # Usuario acepta OCR
        final_text = ocr_text
        if ocr_text:
            print(f"✅ OCR aceptado")
        else:
            print(f"⚠️  Línea vacía guardada")
    else:
        # Usuario corrigió
        final_text = user_input
        corrected += 1
        print(f"✅ Transcripción corregida guardada")

    # Guardar
    if final_text:
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(final_text)
        transcribed += 1

    print()

# Resumen
print("\n" + "="*80)
print("📊 RESUMEN DE TRANSCRIPCIÓN")
print("="*80)
print(f"\n   ✅ Transcritas: {transcribed}")
print(f"   🔧 Corregidas: {corrected}")
print(f"   ⏭️  Ya existían: {skipped}")
print(f"   📊 Total procesadas: {transcribed + skipped}")
print(f"   📈 Progreso: {(transcribed + skipped)/len(image_files)*100:.1f}%")

if corrected > 0:
    print(f"\n💡 OCR acertó en {transcribed - corrected}/{transcribed} casos")
    print(f"   Precisión OCR: {(transcribed - corrected)/transcribed*100:.1f}%")
    print(f"   ⏰ Tiempo ahorrado: ~{corrected * 3} minutos")

print(f"\n🚀 SIGUIENTE PASO:")
print(f"   Continúa transcribiendo hasta tener 100-150 líneas")
print(f"   Luego: python3 train_custom_document.py\n")
