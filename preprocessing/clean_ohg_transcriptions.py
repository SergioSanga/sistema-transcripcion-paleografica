#!/usr/bin/env python3
"""
Limpia las transcripciones OHG removiendo símbolos especiales
Convierte formato paleográfico a texto limpio
"""

import os
import glob
import re


def clean_transcription(text):
    """
    Limpia una transcripción removiendo símbolos especiales

    Ejemplos:
    - "dho$.dicho" → "dicho"
    - "S.$^ra$.Señora" → "Señora"
    - "largam.$^te$.largamente" → "largamente"
    - "Sett.$^s$.Setecientos" → "Setecientos"
    """

    # Patrón: palabra$.expansión o palabra.$^super$.expansión
    # Reemplazar por la expansión (lo que está después del último $.)

    # 1. Patrón: palabra$.expansión
    text = re.sub(r'\w+\$\.(\w+)', r'\1', text)

    # 2. Patrón: palabra.$^super$.expansión
    text = re.sub(r'\w+\.\$\^\w+\$\.(\w+)', r'\1', text)

    # 3. Remover superíndices sueltos: $^s$, $^o$, etc.
    text = re.sub(r'\$\^\w+\$', '', text)

    # 4. Remover guiones de continuación: $- texto$
    text = re.sub(r'\$-\s*\w*\$', '', text)
    text = re.sub(r'\$-', '', text)

    # 5. Remover otros patrones con $
    text = re.sub(r'\$[^$]*\$', '', text)

    # 6. Limpiar espacios múltiples
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


def clean_all_transcriptions(input_dir, output_dir):
    """Limpia todas las transcripciones"""

    os.makedirs(output_dir, exist_ok=True)

    txt_files = glob.glob(os.path.join(input_dir, '*.txt'))

    print("="*70)
    print("LIMPIEZA DE TRANSCRIPCIONES OHG")
    print("="*70)
    print(f"Input:  {input_dir}")
    print(f"Output: {output_dir}")
    print(f"Total:  {len(txt_files)} archivos")
    print("\n🔄 Procesando...\n")

    cleaned = 0
    skipped = 0

    for txt_file in txt_files:
        with open(txt_file, 'r', encoding='utf-8') as f:
            original = f.read().strip()

        if not original:
            skipped += 1
            continue

        # Limpiar
        cleaned_text = clean_transcription(original)

        # Guardar
        output_file = os.path.join(output_dir, os.path.basename(txt_file))
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(cleaned_text)

        cleaned += 1

        if cleaned % 1000 == 0:
            print(f"   ✓ {cleaned} archivos limpiados...")

    print(f"\n{'='*70}")
    print(f"✅ LIMPIEZA COMPLETADA")
    print(f"{'='*70}")
    print(f"Limpiados:  {cleaned}")
    print(f"Saltados:   {skipped}")
    print(f"\nUbicación: {output_dir}/")

    return cleaned


def show_samples(input_dir, output_dir, n=10):
    """Muestra muestras de antes/después"""

    import random

    txt_files = glob.glob(os.path.join(input_dir, '*.txt'))
    samples = random.sample(txt_files, min(n, len(txt_files)))

    print(f"\n{'='*70}")
    print(f"MUESTRAS ANTES/DESPUÉS")
    print(f"{'='*70}")

    for i, txt_file in enumerate(samples, 1):
        with open(txt_file, 'r', encoding='utf-8') as f:
            original = f.read().strip()

        cleaned = clean_transcription(original)

        filename = os.path.basename(txt_file)

        print(f"\n{i}. {filename}")
        print(f"   ANTES: '{original}'")
        print(f"   DESPUÉS: '{cleaned}'")
        print(f"   ({len(original)} → {len(cleaned)} caracteres)")

    print(f"\n{'='*70}")


if __name__ == "__main__":
    input_dir = 'data/ohg_dataset/lines/transcriptions'
    output_dir = 'data/ohg_dataset/lines/transcriptions_clean'

    # Mostrar muestras primero
    show_samples(input_dir, output_dir, n=15)

    print("\n⚠️  Se mostrarán 15 muestras de limpieza")
    confirm = input("\n¿Proceder a limpiar todas las transcripciones? (s/n): ")

    if confirm.lower() == 's':
        cleaned = clean_all_transcriptions(input_dir, output_dir)
        print(f"\n✅ {cleaned} transcripciones limpias listas para entrenar")
    else:
        print("❌ Cancelado")