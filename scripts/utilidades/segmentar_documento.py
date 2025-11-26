"""
Script para segmentar un documento en lineas desde terminal
Sin necesidad de interfaz grafica
"""

import sys
import cv2
from pathlib import Path
from interfaz.utils.segmentador import SegmentadorLineas

def segmentar_documento(ruta_imagen):
    """Segmenta un documento y guarda las lineas"""

    print("=" * 70)
    print("  SEGMENTACION DE DOCUMENTO")
    print("=" * 70)
    print()

    # Verificar que existe la imagen
    imagen_path = Path(ruta_imagen)
    if not imagen_path.exists():
        print(f"ERROR: No se encuentra el archivo {ruta_imagen}")
        return False

    print(f"Documento: {imagen_path.name}")
    print("Segmentando lineas...")
    print()

    # Crear segmentador
    segmentador = SegmentadorLineas()

    # Segmentar
    try:
        lineas = segmentador.segmentar_documento(str(imagen_path), min_gap=10, min_height=20)

        if not lineas:
            print("No se detectaron lineas en el documento")
            return False

        print(f"Se detectaron {len(lineas)} lineas")
        print()

        # Crear directorios
        lines_dir = Path("data/custom_dataset/lines")
        lines_dir.mkdir(parents=True, exist_ok=True)

        transcriptions_dir = Path("data/custom_dataset/transcriptions")
        transcriptions_dir.mkdir(parents=True, exist_ok=True)

        # Guardar cada linea
        base_name = imagen_path.stem

        for i, linea in enumerate(lineas, start=1):
            # Guardar imagen de la linea
            line_filename = f"{base_name}_line_{i:03d}.png"
            line_path = lines_dir / line_filename
            cv2.imwrite(str(line_path), linea)

            # Crear archivo de transcripcion vacio
            txt_filename = f"{base_name}_line_{i:03d}.txt"
            txt_path = transcriptions_dir / txt_filename
            txt_path.write_text("", encoding='utf-8')

            print(f"  [{i:2d}] {line_filename}")

        print()
        print("=" * 70)
        print("  SEGMENTACION COMPLETADA")
        print("=" * 70)
        print()
        print(f"Lineas guardadas en: {lines_dir.absolute()}")
        print(f"Archivos de transcripcion en: {transcriptions_dir.absolute()}")
        print()
        print("SIGUIENTE PASO:")
        print(f"  python transcribir_lineas.py {base_name}")
        print()

        return True

    except Exception as e:
        print(f"ERROR durante la segmentacion: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python segmentar_documento.py <ruta_imagen>")
        print()
        print("Ejemplo:")
        print("  python segmentar_documento.py data/raw/IMG_0302.jpg")
        print()

        # Mostrar documentos disponibles
        raw_dir = Path("data/raw")
        if raw_dir.exists():
            docs = list(raw_dir.glob("*.jpg")) + list(raw_dir.glob("*.png"))
            if docs:
                print("Documentos disponibles en data/raw/:")
                for doc in sorted(docs):
                    print(f"  - {doc.name}")
        sys.exit(1)

    ruta = sys.argv[1]
    segmentar_documento(ruta)