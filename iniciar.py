"""
SISTEMA DE TRANSCRIPCION PALEOGRAFICA
======================================

Ejecutar con: python iniciar.py

Arquitectura: CNN + LSTM + HTR (TrOCR)
Para documentos paleograficos coloniales del siglo XVIII
"""

import os
import sys

# Asegurar directorio correcto
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
sys.path.insert(0, script_dir)

print("=" * 70)
print("  SISTEMA DE TRANSCRIPCION PALEOGRAFICA")
print("  Arquitectura: CNN + LSTM + HTR")
print("=" * 70)
print()

# Verificar dependencias criticas
print("[1/3] Verificando dependencias...")

faltantes = []

try:
    import tkinter
    print("  [OK] tkinter")
except ImportError:
    faltantes.append("tkinter")
    print("  [ERROR] tkinter - instalar Python con Tk")

try:
    from PIL import Image
    print("  [OK] pillow")
except ImportError:
    faltantes.append("pillow")

try:
    import cv2
    print("  [OK] opencv-python")
except ImportError:
    faltantes.append("opencv-python")

try:
    import numpy
    print("  [OK] numpy")
except ImportError:
    faltantes.append("numpy")

try:
    import torch
    print("  [OK] pytorch (HTR)")
except ImportError:
    faltantes.append("torch")

try:
    import transformers
    print("  [OK] transformers (TrOCR)")
except ImportError:
    faltantes.append("transformers")

if faltantes:
    print()
    print("[ERROR] Faltan dependencias:")
    for dep in faltantes:
        print(f"  - {dep}")
    print()
    print("Instalar con: pip install " + " ".join(faltantes))
    input("\nPresiona Enter para salir...")
    sys.exit(1)

print()

# Verificar componentes del sistema
print("[2/3] Verificando componentes del sistema...")

try:
    from pathlib import Path

    # Verificar modelo
    modelo_path = Path("models/modelo_paleografia_final")
    if modelo_path.exists():
        print("  [OK] Modelo TrOCR entrenado")
    else:
        print("  [WARN] Modelo no encontrado (puede tardar en descargar)")

    # Verificar interfaz
    interfaz_path = Path("interfaz/app_hibrida.py")
    if interfaz_path.exists():
        print("  [OK] Interfaz grafica")
    else:
        print("  [ERROR] interfaz/app_hibrida.py no encontrado")
        sys.exit(1)

    # Verificar segmentador
    seg_path = Path("interfaz/utils/segmentador.py")
    if seg_path.exists():
        print("  [OK] Segmentador de lineas")
    else:
        print("  [ERROR] Segmentador no encontrado")
        sys.exit(1)

except Exception as e:
    print(f"  [ERROR] Error verificando componentes: {e}")
    sys.exit(1)

print()

# Iniciar aplicacion
print("[3/3] Iniciando aplicacion...")
print()

try:
    from interfaz.app_hibrida import main
    main()
except KeyboardInterrupt:
    print("\n\nAplicacion cerrada por el usuario.")
except Exception as e:
    print(f"\n[ERROR] Error al iniciar la aplicacion:")
    print(f"  {e}")
    print()
    import traceback
    traceback.print_exc()
    input("\nPresiona Enter para salir...")
    sys.exit(1)
