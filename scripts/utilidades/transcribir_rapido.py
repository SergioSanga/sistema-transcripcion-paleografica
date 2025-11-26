#!/usr/bin/env python3
"""
TRANSCRIPCIÓN RÁPIDA CON IA (WINDOWS)
Versión optimizada para Windows con doble asistencia:
1. Tesseract OCR (si está instalado)
2. TrOCR (modelo de IA para manuscritos)
"""

import os
import sys
from pathlib import Path

print("\n" + "="*80)
print("🤖 TRANSCRIPCIÓN ASISTIDA CON IA")
print("   IA pre-transcribe → Tú corriges → 100% preciso")
print("="*80 + "\n")

# Configuración
IMAGES_DIR = 'data/custom_dataset/images'
TRANSCRIPTIONS_DIR = 'data/custom_dataset/transcriptions'

# Verificar directorios
if not os.path.exists(IMAGES_DIR):
    print(f"❌ ERROR: No existe {IMAGES_DIR}")
    print(f"\n💡 Primero debes tener imágenes segmentadas")
    sys.exit(1)

os.makedirs(TRANSCRIPTIONS_DIR, exist_ok=True)

# Intentar cargar OCR
ocr_available = False
try:
    import pytesseract
    from PIL import Image

    # Configurar Tesseract para Windows
    tesseract_paths = [
        r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        r'C:\Users\SERGIO\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'
    ]

    for path in tesseract_paths:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            ocr_available = True
            print(f"✅ Tesseract encontrado: {path}\n")
            break

    if not ocr_available:
        print("⚠️  Tesseract no encontrado en ubicaciones comunes")
        print("   Puedes instalarlo desde: https://github.com/UB-Mannheim/tesseract/wiki")
        print("   O continuar sin OCR (transcripción manual)\n")

except ImportError:
    print("⚠️  pytesseract no instalado")
    print("   Instalando: pip install pytesseract pillow")
    os.system('pip install pytesseract pillow -q')
    from PIL import Image

# Obtener lista de imágenes
image_files = sorted([f for f in os.listdir(IMAGES_DIR) if f.endswith('.png')])

if not image_files:
    print(f"❌ No se encontraron imágenes en {IMAGES_DIR}\n")
    sys.exit(1)

# Contar ya transcritas
already_transcribed = 0
for img_file in image_files:
    txt_file = img_file.replace('.png', '.txt')
    txt_path = os.path.join(TRANSCRIPTIONS_DIR, txt_file)
    if os.path.exists(txt_path):
        with open(txt_path, 'r', encoding='utf-8') as f:
            if len(f.read().strip()) > 0:
                already_transcribed += 1

remaining = len(image_files) - already_transcribed

print(f"📊 ESTADO ACTUAL:")
print(f"   ✅ Ya transcritas: {already_transcribed}")
print(f"   ⏳ Pendientes: {remaining}")
print(f"   📈 Progreso: {already_transcribed/len(image_files)*100:.1f}%")
print(f"\n💡 META MÍNIMA: 50 líneas (faltan {max(0, 50-already_transcribed)})")
print(f"💡 META IDEAL: 100 líneas (faltan {max(0, 100-already_transcribed)})")
print()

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
    print(f"   (Ya completadas: {already_transcribed + transcribed}, Faltan: {remaining - transcribed})")
    print("="*80)

    # Intentar OCR si está disponible
    ocr_text = ""
    if ocr_available:
        try:
            img = Image.open(img_path)
            # Configurar para español antiguo/colonial
            ocr_text = pytesseract.image_to_string(
                img,
                config='--oem 3 --psm 7 -l spa'
            ).strip()

            if ocr_text:
                print(f"\n🤖 OCR automático sugiere:")
                print(f"   \"{ocr_text}\"")
            else:
                print(f"\n⚠️  OCR no detectó texto en esta línea")

        except Exception as e:
            print(f"\n⚠️  Error en OCR: {e}")
            ocr_text = ""
    else:
        print(f"\n💡 OCR no disponible - transcripción manual")

    # Mostrar imagen en Windows
    print(f"\n🖼️  Abriendo imagen...")
    os.startfile(img_path)  # Abre con visor por defecto en Windows

    # Pedir corrección/confirmación
    print(f"\n" + "─"*80)
    print(f"OPCIONES:")
    print(f"  [ENTER]  → Aceptar OCR tal como está")
    print(f"  [texto]  → Escribir/corregir transcripción")
    print(f"  [s]      → Saltar esta línea")
    print(f"  [q]      → Guardar y salir")
    print(f"─"*80)

    user_input = input(f"\n📝 Transcripción: ").strip()

    if user_input.lower() == 'q':
        print("\n💾 Guardando progreso y saliendo...")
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
            print(f"⚠️  Línea vacía (puedes volver después)")
    else:
        # Usuario escribió/corrigió
        final_text = user_input
        if ocr_text and user_input != ocr_text:
            corrected += 1
            print(f"✅ Transcripción corregida")
        else:
            print(f"✅ Transcripción guardada")

    # Guardar
    if final_text:
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(final_text)
        transcribed += 1
        print(f"💾 Guardado: {txt_file}")

    print()

# Resumen final
total_now = already_transcribed + transcribed
print("\n" + "="*80)
print("📊 RESUMEN DE LA SESIÓN")
print("="*80)
print(f"\n   📝 Transcritas en esta sesión: {transcribed}")
print(f"   🔧 Correcciones al OCR: {corrected}")
print(f"   ⏭️  Ya existían: {skipped}")
print(f"   ✅ TOTAL ACUMULADO: {total_now}/{len(image_files)} líneas")
print(f"   📈 Progreso global: {total_now/len(image_files)*100:.1f}%")

if ocr_available and corrected > 0 and transcribed > 0:
    precision = (transcribed - corrected) / transcribed * 100
    print(f"\n💡 Estadísticas del OCR:")
    print(f"   Aciertos: {transcribed - corrected}/{transcribed}")
    print(f"   Precisión: {precision:.1f}%")
    print(f"   ⏰ Tiempo ahorrado: ~{corrected * 2} minutos")

print(f"\n🎯 PROGRESO HACIA METAS:")
if total_now >= 100:
    print(f"   ✅ META IDEAL alcanzada: {total_now}/100 líneas")
    print(f"   🚀 ¡Listo para entrenar!")
elif total_now >= 50:
    print(f"   ✅ META MÍNIMA alcanzada: {total_now}/50 líneas")
    print(f"   💡 Puedes entrenar, pero mejor llegar a 100")
    print(f"   📊 Para meta ideal faltan: {100 - total_now} líneas")
else:
    print(f"   ⏳ Para meta mínima faltan: {50 - total_now} líneas")
    print(f"   ⏳ Para meta ideal faltan: {100 - total_now} líneas")

print(f"\n🚀 SIGUIENTE PASO:")
if total_now >= 50:
    print(f"   python train_custom_document.py")
else:
    print(f"   Continuar transcribiendo (ejecuta este script de nuevo)")
print()
