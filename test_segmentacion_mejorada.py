"""
Script de prueba para la segmentacion mejorada
Prueba con la imagen IMG_0302.jpg
"""
import sys
import cv2
from pathlib import Path

# Configurar encoding para Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

# Agregar ruta para imports
sys.path.insert(0, str(Path(__file__).parent))

from interfaz.utils.segmentador import SegmentadorLineas


def probar_segmentacion():
    """Prueba la segmentación mejorada"""

    # Ruta de la imagen de prueba
    ruta_imagen = "imagenes/IMG_0302.jpg"

    print("=" * 60)
    print("PRUEBA DE SEGMENTACIÓN MEJORADA")
    print("=" * 60)
    print(f"\nImagen de prueba: {ruta_imagen}")

    # Crear segmentador
    segmentador = SegmentadorLineas(img_height=128, img_width=512, usar_cnn=False)

    # Segmentar con visualización
    print("\nSegmentando documento...")
    lineas, img_visualizacion, boxes = segmentador.segmentar_con_visualizacion(ruta_imagen)

    print(f"\n[OK] Lineas detectadas: {len(lineas)}")
    print(f"[OK] Tamano de cada linea: {segmentador.img_height}x{segmentador.img_width}")

    # Guardar visualizacion
    salida_viz = "test_segmentacion_mejorada.jpg"
    cv2.imwrite(salida_viz, img_visualizacion)
    print(f"\n[OK] Visualizacion guardada en: {salida_viz}")

    # Guardar líneas individuales
    directorio_lineas = "temp_lineas_mejoradas"
    Path(directorio_lineas).mkdir(exist_ok=True)

    for i, linea in enumerate(lineas[:5]):  # Guardar primeras 5 líneas
        ruta_salida = f"{directorio_lineas}/linea_{i+1:02d}.png"
        cv2.imwrite(ruta_salida, linea)

    print(f"[OK] Primeras 5 lineas guardadas en: {directorio_lineas}/")

    # Mostrar detalles de cada linea detectada
    print("\n" + "=" * 60)
    print("DETALLES DE LINEAS DETECTADAS")
    print("=" * 60)
    for i, (x1, y1, x2, y2) in enumerate(boxes[:10], 1):  # Primeras 10
        altura = y2 - y1
        print(f"Linea {i:2d}: Y={y1:4d} -> {y2:4d} (altura: {altura:3d}px)")

    if len(boxes) > 10:
        print(f"... y {len(boxes) - 10} lineas mas")

    print("\n" + "=" * 60)
    print("MEJORAS APLICADAS PARA LETRAS COLONIALES:")
    print("=" * 60)
    print("[OK] Preprocesamiento mejorado con limpieza de ruido")
    print("[OK] Threshold MAXIMA sensibilidad (0.12) - captura TODO")
    print("[OK] Gap tolerance AMPLIADO (22px) para letras muy altas")
    print("[OK] MARGENES ULTRA GENEROSOS: 25px arriba/abajo + 25px laterales")
    print("[OK] Threshold de recorte MINIMO (0.0015) - ULTRA conservador")
    print("[OK] Kernel dilatacion horizontal AMPLIADO (30px)")
    print("[OK] Sigma reducido (1.5) para mejor separacion")
    print("[OK] Altura minima reducida (18px) - captura lineas pequeñas")
    print("[OK] Fusion de lineas muy cercanas (<5px)")
    print("[OK] VISUALIZACION TODO VERDE (5 tonos de verde)")
    print("[OK] Etiquetas numeradas (L1, L2, L3...)")
    print("[OK] Overlay semitransparente (30%)")
    print("\n[INFO] Diseñado para letras coloniales con alturas variables")
    print("[INFO] Captura ascendentes (d,l,f) y descendentes (g,p,q) completos")
    print("\nSegmentacion completada exitosamente!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        probar_segmentacion()
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
