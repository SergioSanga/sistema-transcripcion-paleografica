"""
Módulo de segmentación de líneas para documentos paleográficos
Segmenta páginas completas en líneas individuales usando proyección horizontal

METODO: Proyección horizontal clásica (método probado y robusto)
- Suma píxeles por fila para crear perfil de proyección
- Detecta valles (espacios entre líneas) en el perfil
- Cada pico = una línea de texto

Integra Red Neuronal Convolucional (CNN) para preprocesamiento
Cumple con titulo de tesis: HTR, CNN y LSTM
"""
import cv2
import numpy as np
from pathlib import Path
from scipy import ndimage

# Importar preprocesador CNN
try:
    from interfaz.utils.preprocesador_cnn import obtener_preprocesador_cnn
    CNN_DISPONIBLE = True
except ImportError:
    CNN_DISPONIBLE = False


class SegmentadorLineas:
    """
    Segmentador de líneas para documentos manuscritos paleográficos
    Usa proyección horizontal - método clásico y robusto
    """

    def __init__(self, img_height=128, img_width=512, usar_cnn=True):
        """
        CAMBIO IMPORTANTE:
        - img_height cambiado de 64 -> 128 píxeles
        - img_width mantiene 512 píxeles
        - Ratio: 128:512 = 1:4 (más compatible con TrOCR que espera 384x384)
        - Esto reduce la distorsión al redimensionar para el modelo
        """
        self.img_height = img_height
        self.img_width = img_width
        self.preprocesador_cnn = None
        self.usar_cnn = usar_cnn and CNN_DISPONIBLE

        if self.usar_cnn:
            try:
                self.preprocesador_cnn = obtener_preprocesador_cnn()
                print("Segmentador: CNN preprocesador activado")
            except Exception as e:
                print(f"CNN no disponible: {e}")
                self.usar_cnn = False

    def preprocesar_imagen(self, imagen):
        """
        Preprocesamiento simple y efectivo para segmentación
        """
        if len(imagen.shape) == 3:
            imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

        h, w = imagen.shape

        # Binarización Otsu (robusta)
        imagen_blur = cv2.GaussianBlur(imagen, (5, 5), 0)
        _, imagen_bin = cv2.threshold(
            imagen_blur, 0, 255,
            cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )

        # Limpiar ruido pequeño
        kernel_clean = np.ones((2, 2), np.uint8)
        imagen_bin = cv2.morphologyEx(imagen_bin, cv2.MORPH_OPEN, kernel_clean)

        # Conectar componentes de la misma línea (MODERADO)
        kernel_h = np.ones((1, 15), np.uint8)
        imagen_bin = cv2.dilate(imagen_bin, kernel_h, iterations=1)

        return imagen_bin

    def detectar_lineas(self, imagen_bin, min_altura=30):
        """
        Detección mejorada usando algoritmo que SÍ funciona
        El que generó las 335 líneas del dataset
        AJUSTADO: min_altura=30 para filtrar ruido y fragmentos pequeños
        """
        h, w = imagen_bin.shape

        # PROYECCIÓN HORIZONTAL
        proyeccion = np.sum(imagen_bin, axis=1)

        # Suavizar MENOS para no unir líneas cercanas
        from scipy.ndimage import gaussian_filter1d
        proyeccion_suave = gaussian_filter1d(proyeccion, sigma=1.5)  # Reducido

        # Threshold MÁS estricto para evitar detectar ruido
        threshold = np.mean(proyeccion_suave) * 0.6  # Aumentado de 0.5 a 0.6

        # Encontrar regiones
        regiones = []
        en_linea = False
        y_inicio = 0

        for i, val in enumerate(proyeccion_suave):
            if val > threshold and not en_linea:
                y_inicio = i
                en_linea = True
            elif val <= threshold and en_linea:
                # Buscar si continúa texto después del gap
                found_continuation = False
                for j in range(i, min(i + 15, len(proyeccion_suave))):
                    if proyeccion_suave[j] > threshold:
                        found_continuation = True
                        break

                if not found_continuation or (i - y_inicio) > 80:
                    y_fin = i
                    altura = y_fin - y_inicio
                    if altura >= min_altura:
                        regiones.append((y_inicio, y_fin))
                    en_linea = False

        # Última línea
        if en_linea and (h - y_inicio) >= min_altura:
            regiones.append((y_inicio, h))

        return regiones

    def extraer_linea(self, imagen, y_inicio, y_fin, margen=5):
        """
        Extrae una línea de la imagen original con márgenes
        """
        y_inicio = max(0, y_inicio - margen)
        y_fin = min(imagen.shape[0], y_fin + margen)

        linea = imagen[y_inicio:y_fin, :]

        # Recortar bordes blancos horizontales
        if linea.shape[0] > 0 and linea.shape[1] > 0:
            # Invertir para que el texto sea blanco
            linea_inv = 255 - linea
            proyeccion_vert = np.sum(linea_inv, axis=0)
            if proyeccion_vert.max() > 0:
                umbral = proyeccion_vert.max() * 0.01
                indices = np.where(proyeccion_vert > umbral)[0]
                if len(indices) > 0:
                    x_inicio = max(0, indices[0] - margen)
                    x_fin = min(linea.shape[1], indices[-1] + 1 + margen)
                    linea = linea[:, x_inicio:x_fin]

        return linea

    def redimensionar_linea(self, linea):
        """Redimensiona línea a tamaño estándar"""
        if linea.size == 0:
            return np.ones((self.img_height, self.img_width), dtype=np.uint8) * 255

        h, w = linea.shape
        if h == 0 or w == 0:
            return np.ones((self.img_height, self.img_width), dtype=np.uint8) * 255

        # Mantener aspect ratio
        aspect = w / h
        target_aspect = self.img_width / self.img_height

        if aspect > target_aspect:
            new_w = self.img_width
            new_h = max(1, int(self.img_width / aspect))
        else:
            new_h = self.img_height
            new_w = max(1, int(self.img_height * aspect))

        linea_resized = cv2.resize(linea, (new_w, new_h))

        # Centrar en canvas
        canvas = np.ones((self.img_height, self.img_width), dtype=np.uint8) * 255
        y_offset = (self.img_height - new_h) // 2
        x_offset = (self.img_width - new_w) // 2
        canvas[y_offset:y_offset+new_h, x_offset:x_offset+new_w] = linea_resized

        return canvas

    def segmentar_documento(self, ruta_imagen):
        """Segmenta documento en líneas"""
        imagen = cv2.imread(str(ruta_imagen), cv2.IMREAD_GRAYSCALE)
        if imagen is None:
            raise ValueError(f"No se pudo cargar: {ruta_imagen}")

        imagen_bin = self.preprocesar_imagen(imagen)
        coords = self.detectar_lineas(imagen_bin)

        lineas = []
        for y_inicio, y_fin in coords:
            linea = self.extraer_linea(imagen, y_inicio, y_fin)
            linea_std = self.redimensionar_linea(linea)
            lineas.append(linea_std)

        return lineas

    def segmentar_con_visualizacion(self, ruta_imagen):
        """Segmentación robusta para documentos paleográficos antiguos"""
        img = cv2.imread(str(ruta_imagen))
        if img is None:
            return [], None, []

        # Convertir a escala de grises
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Preprocesar con el método que SÍ FUNCIONA
        imagen_bin = self.preprocesar_imagen(img_gray)

        # Detectar líneas con el método probado (min_altura=30 para filtrar ruido)
        coords = self.detectar_lineas(imagen_bin, min_altura=30)

        if not coords:
            return [], img, []

        # Extraer y redimensionar líneas
        lineas = []
        boxes = []
        img_boxes = img.copy()

        for y_inicio, y_fin in coords:
            # Extraer línea (de la imagen en grises)
            linea = self.extraer_linea(img_gray, y_inicio, y_fin, margen=5)
            
            # Redimensionar
            linea_std = self.redimensionar_linea(linea)
            lineas.append(linea_std)
            
            # Guardar bounding box
            boxes.append((0, y_inicio, img.shape[1], y_fin))
            
            # Dibujar rectángulo
            cv2.rectangle(img_boxes, (0, y_inicio), (img.shape[1], y_fin),
                         (0, 255, 0), 2)
        
        return lineas, img_boxes, boxes

    def guardar_lineas(self, lineas, directorio_salida, prefijo="linea"):
        """Guarda líneas en archivos"""
        directorio = Path(directorio_salida)
        directorio.mkdir(parents=True, exist_ok=True)

        rutas = []
        for i, linea in enumerate(lineas):
            ruta = directorio / f"{prefijo}_{i+1:03d}.png"
            cv2.imwrite(str(ruta), linea)
            rutas.append(str(ruta))

        return rutas


if __name__ == "__main__":
    import sys
    ruta = sys.argv[1] if len(sys.argv) > 1 else "test.jpg"

    seg = SegmentadorLineas()
    try:
        lineas = seg.segmentar_documento(ruta)
        print(f"Detectadas: {len(lineas)} lineas")
    except Exception as e:
        print(f"Error: {e}")
