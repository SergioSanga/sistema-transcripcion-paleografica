"""
Herramienta para segmentacion MANUAL de lineas
Permite seleccionar regiones manualmente para evitar cortar palabras
"""

import cv2
import numpy as np
from pathlib import Path
import sys

class SegmentadorManual:
    """Segmentador manual interactivo"""

    def __init__(self, ruta_imagen):
        self.ruta_imagen = Path(ruta_imagen)
        self.imagen = cv2.imread(str(ruta_imagen))
        self.imagen_gray = cv2.cvtColor(self.imagen, cv2.COLOR_BGR2GRAY)
        self.lineas = []
        self.punto_inicio = None
        self.punto_fin = None
        self.dibujando = False
        self.imagen_display = self.imagen.copy()

        # Directorios de salida
        self.lines_dir = Path("data/custom_dataset/lines")
        self.lines_dir.mkdir(parents=True, exist_ok=True)

        self.transcriptions_dir = Path("data/custom_dataset/transcriptions")
        self.transcriptions_dir.mkdir(parents=True, exist_ok=True)

        self.base_name = self.ruta_imagen.stem

    def mouse_callback(self, event, x, y, flags, param):
        """Callback para eventos del mouse"""

        if event == cv2.EVENT_LBUTTONDOWN:
            # Inicio del rectangulo
            self.punto_inicio = (x, y)
            self.dibujando = True

        elif event == cv2.EVENT_MOUSEMOVE:
            # Dibujando el rectangulo
            if self.dibujando:
                self.imagen_display = self.imagen.copy()

                # Dibujar lineas ya guardadas
                for i, (y1, y2) in enumerate(self.lineas, 1):
                    cv2.rectangle(self.imagen_display,
                                (0, y1),
                                (self.imagen.shape[1], y2),
                                (0, 255, 0), 2)
                    cv2.putText(self.imagen_display, f"L{i}",
                              (10, y1 + 20),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                # Dibujar rectangulo actual
                cv2.rectangle(self.imagen_display,
                            self.punto_inicio,
                            (x, y),
                            (255, 0, 0), 2)

        elif event == cv2.EVENT_LBUTTONUP:
            # Fin del rectangulo
            self.dibujando = False
            self.punto_fin = (x, y)

            # Guardar coordenadas Y de la linea
            y1 = min(self.punto_inicio[1], self.punto_fin[1])
            y2 = max(self.punto_inicio[1], self.punto_fin[1])

            # Validar que tenga altura minima
            if y2 - y1 > 10:
                self.lineas.append((y1, y2))
                print(f"  Linea {len(self.lineas)} agregada: y={y1} a y={y2} (altura={y2-y1}px)")
            else:
                print("  Linea muy pequena, ignorada")

            # Actualizar visualizacion
            self.actualizar_display()

    def actualizar_display(self):
        """Actualiza la imagen mostrada con todas las lineas"""
        self.imagen_display = self.imagen.copy()

        for i, (y1, y2) in enumerate(self.lineas, 1):
            # Dibujar rectangulo con linea gruesa y color brillante
            cv2.rectangle(self.imagen_display,
                        (0, y1),
                        (self.imagen.shape[1], y2),
                        (0, 255, 0), 4)  # Linea mas gruesa (4 px)

            # Dibujar semi-transparente para ver mejor
            overlay = self.imagen_display.copy()
            cv2.rectangle(overlay,
                        (0, y1),
                        (self.imagen.shape[1], y2),
                        (0, 255, 0), -1)  # Relleno
            cv2.addWeighted(overlay, 0.15, self.imagen_display, 0.85, 0, self.imagen_display)

            # Numero de linea grande y visible
            cv2.putText(self.imagen_display, f"LINEA {i}",
                      (10, y1 + 30),
                      cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 3)

            # Lineas horizontales para marcar inicio y fin
            cv2.line(self.imagen_display, (0, y1), (self.imagen.shape[1], y1), (255, 0, 0), 3)
            cv2.line(self.imagen_display, (0, y2), (self.imagen.shape[1], y2), (0, 0, 255), 3)

    def segmentar(self):
        """Proceso interactivo de segmentacion"""

        print("=" * 70)
        print("  SEGMENTACION MANUAL DE LINEAS")
        print("=" * 70)
        print()
        print(f"Documento: {self.ruta_imagen.name}")
        print()
        print("INSTRUCCIONES:")
        print("  1. Click y arrastra para dibujar rectangulo alrededor de cada linea")
        print("  2. Asegurate de incluir la linea completa (sin cortar palabras)")
        print("  3. Presiona 'S' para guardar todas las lineas")
        print("  4. Presiona 'Z' para deshacer ultima linea")
        print("  5. Presiona 'R' para resetear todo")
        print("  6. Presiona 'Q' para salir sin guardar")
        print()
        print("TIP: Dibuja desde arriba hacia abajo, linea por linea")
        print()

        # Crear ventana
        cv2.namedWindow('Segmentacion Manual', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Segmentacion Manual', 1200, 800)
        cv2.setMouseCallback('Segmentacion Manual', self.mouse_callback)

        while True:
            cv2.imshow('Segmentacion Manual', self.imagen_display)
            key = cv2.waitKey(1) & 0xFF

            if key == ord('s') or key == ord('S'):
                # Guardar lineas
                if len(self.lineas) > 0:
                    self.guardar_lineas()
                    break
                else:
                    print("No hay lineas para guardar")

            elif key == ord('z') or key == ord('Z'):
                # Deshacer ultima linea
                if len(self.lineas) > 0:
                    self.lineas.pop()
                    print(f"Linea eliminada. Total: {len(self.lineas)}")
                    self.actualizar_display()

            elif key == ord('r') or key == ord('R'):
                # Resetear todo
                self.lineas = []
                self.actualizar_display()
                print("Todas las lineas eliminadas")

            elif key == ord('q') or key == ord('Q'):
                # Salir sin guardar
                print("Cancelado")
                break

        cv2.destroyAllWindows()

    def guardar_lineas(self):
        """Guarda las lineas segmentadas"""

        print()
        print("Guardando lineas...")
        print()

        for i, (y1, y2) in enumerate(self.lineas, 1):
            # Extraer region de la imagen
            linea_img = self.imagen_gray[y1:y2, :]

            # Nombre del archivo
            line_filename = f"{self.base_name}_line_{i:03d}.png"
            line_path = self.lines_dir / line_filename

            # Guardar imagen
            cv2.imwrite(str(line_path), linea_img)

            # Crear archivo de transcripcion vacio
            txt_filename = f"{self.base_name}_line_{i:03d}.txt"
            txt_path = self.transcriptions_dir / txt_filename
            txt_path.write_text("", encoding='utf-8')

            print(f"  [{i:2d}] {line_filename} - {linea_img.shape[1]}x{linea_img.shape[0]}px")

        print()
        print("=" * 70)
        print("  SEGMENTACION COMPLETADA")
        print("=" * 70)
        print()
        print(f"Total de lineas: {len(self.lineas)}")
        print(f"Imagenes guardadas en: {self.lines_dir.absolute()}")
        print(f"Archivos de transcripcion en: {self.transcriptions_dir.absolute()}")
        print()
        print("SIGUIENTE PASO:")
        print(f"  python transcribir_lineas.py {self.base_name}")
        print()

def main():
    if len(sys.argv) < 2:
        print("Uso: python segmentar_manual.py <ruta_imagen>")
        print()
        print("Ejemplo:")
        print("  python segmentar_manual.py data/raw/IMG_0302.jpg")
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

    # Verificar que existe
    if not Path(ruta).exists():
        print(f"ERROR: No se encuentra el archivo {ruta}")
        sys.exit(1)

    # Crear segmentador y ejecutar
    segmentador = SegmentadorManual(ruta)
    segmentador.segmentar()

if __name__ == "__main__":
    main()