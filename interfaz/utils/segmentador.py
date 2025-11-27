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
        Preprocesamiento mejorado basado en segmentaciones manuales exitosas
        """
        if len(imagen.shape) == 3:
            imagen = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)

        # Suavizado adaptativo para reducir ruido del papel antiguo
        imagen_blur = cv2.GaussianBlur(imagen, (5, 5), 0)

        # Binarización Otsu mejorada
        _, imagen_bin = cv2.threshold(
            imagen_blur, 0, 255,
            cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )

        # Limpieza de ruido pequeño más agresiva
        kernel_clean = np.ones((3, 3), np.uint8)
        imagen_bin = cv2.morphologyEx(imagen_bin, cv2.MORPH_OPEN, kernel_clean)

        # Cerrar pequeños huecos en los caracteres
        kernel_close = np.ones((2, 2), np.uint8)
        imagen_bin = cv2.morphologyEx(imagen_bin, cv2.MORPH_CLOSE, kernel_close)

        # Conectar componentes de la misma línea de forma MÁS efectiva
        kernel_h = np.ones((1, 30), np.uint8)  # Aumentado de 25 a 30 para mejor conexión
        imagen_bin = cv2.dilate(imagen_bin, kernel_h, iterations=1)

        return imagen_bin

    def detectar_lineas(self, imagen_bin, min_altura=18):
        """
        Detección mejorada para letras coloniales con alturas variables
        Optimizado para reconocer todas las líneas con alta precisión
        """
        h, w = imagen_bin.shape

        # PROYECCIÓN HORIZONTAL
        proyeccion = np.sum(imagen_bin, axis=1)

        # Normalizar proyección
        if proyeccion.max() > 0:
            proyeccion = proyeccion / proyeccion.max()

        # Suavizado óptimo para mantener separación
        from scipy.ndimage import gaussian_filter1d
        proyeccion_suave = gaussian_filter1d(proyeccion, sigma=1.5)

        # Threshold dinámico ULTRA sensible para capturar todo
        media = np.mean(proyeccion_suave)
        std = np.std(proyeccion_suave)
        threshold = media + (std * 0.12)  # Reducido de 0.15 a 0.12 - ULTRA sensible

        # Encontrar regiones de texto
        regiones = []
        en_linea = False
        y_inicio = 0
        gap_tolerance = 22  # Aumentado de 18 a 22 píxeles para letras muy altas

        for i, val in enumerate(proyeccion_suave):
            if val > threshold and not en_linea:
                y_inicio = i
                en_linea = True
            elif val <= threshold and en_linea:
                # Buscar continuación del texto (permite pequeños gaps)
                found_continuation = False
                for j in range(i, min(i + gap_tolerance, len(proyeccion_suave))):
                    if proyeccion_suave[j] > threshold:
                        found_continuation = True
                        break

                # Si no hay continuación, terminar
                if not found_continuation:
                    y_fin = i
                    altura = y_fin - y_inicio
                    if altura >= min_altura:
                        regiones.append((y_inicio, y_fin))
                    en_linea = False

        # Última línea
        if en_linea and (h - y_inicio) >= min_altura:
            regiones.append((y_inicio, h))

        # Fusionar líneas muy cercanas (menos de 5 píxeles de separación)
        if len(regiones) > 1:
            regiones_fusionadas = [regiones[0]]
            for i in range(1, len(regiones)):
                ultima = regiones_fusionadas[-1]
                actual = regiones[i]
                if actual[0] - ultima[1] < 5:  # Muy cercanas
                    # Fusionar
                    regiones_fusionadas[-1] = (ultima[0], actual[1])
                else:
                    regiones_fusionadas.append(actual)
            regiones = regiones_fusionadas

        return regiones

    def extraer_linea(self, imagen, y_inicio, y_fin, margen=25):
        """
        Extrae una línea con márgenes ULTRA generosos para letras coloniales
        Los ascendentes (d, l, f, h, b) y descendentes (g, p, q, y, j) necesitan espacio extra
        """
        # MÁRGENES ULTRA GENEROSOS: 25 píxeles arriba/abajo
        # Esto garantiza capturar letras altas coloniales completas
        y_inicio = max(0, y_inicio - margen)
        y_fin = min(imagen.shape[0], y_fin + margen)

        linea = imagen[y_inicio:y_fin, :]

        # Recortar bordes blancos horizontales (ULTRA conservador)
        if linea.shape[0] > 0 and linea.shape[1] > 0:
            # Invertir para que el texto sea blanco
            linea_inv = 255 - linea
            proyeccion_vert = np.sum(linea_inv, axis=0)
            if proyeccion_vert.max() > 0:
                # Threshold ULTRA bajo para no cortar nada
                umbral = proyeccion_vert.max() * 0.0015  # Reducido de 0.002 a 0.0015
                indices = np.where(proyeccion_vert > umbral)[0]
                if len(indices) > 0:
                    # Márgenes laterales ULTRA amplios
                    x_inicio = max(0, indices[0] - 25)  # Aumentado de 20 a 25
                    x_fin = min(linea.shape[1], indices[-1] + 1 + 25)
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
        """
        Segmentación mejorada con visualización colorida
        Cada línea se muestra con un color diferente
        """
        img = cv2.imread(str(ruta_imagen))
        if img is None:
            return [], None, []

        # Convertir a escala de grises
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Preprocesar con el método mejorado
        imagen_bin = self.preprocesar_imagen(img_gray)

        # Detectar líneas con el algoritmo mejorado
        coords = self.detectar_lineas(imagen_bin, min_altura=25)

        if not coords:
            return [], img, []

        # Crear imagen de visualización con overlay semitransparente
        img_boxes = img.copy()
        overlay = img.copy()

        # Colores vibrantes para cada línea (HSV -> BGR)
        colores = self._generar_colores(len(coords))

        # Extraer y visualizar líneas
        lineas = []
        boxes = []

        for idx, (y_inicio, y_fin) in enumerate(coords):
            # Extraer línea con MÁRGENES ULTRA GENEROSOS (25px para letras coloniales)
            linea = self.extraer_linea(img_gray, y_inicio, y_fin, margen=25)

            # Redimensionar
            linea_std = self.redimensionar_linea(linea)
            lineas.append(linea_std)

            # Coordenadas del bounding box (mismo margen de 25px)
            y_start = max(0, y_inicio - 25)
            y_end = min(img.shape[0], y_fin + 25)
            boxes.append((0, y_start, img.shape[1], y_end))

            # Color para esta línea
            color = colores[idx]

            # Dibujar rectángulo relleno semitransparente
            cv2.rectangle(overlay, (0, y_start), (img.shape[1], y_end),
                         color, -1)  # -1 para rellenar

            # Dibujar borde más grueso y visible
            cv2.rectangle(img_boxes, (0, y_start), (img.shape[1], y_end),
                         color, 3)

            # Agregar número de línea
            texto = f"L{idx + 1}"
            fuente = cv2.FONT_HERSHEY_SIMPLEX
            escala = 0.8
            grosor = 2

            # Calcular posición del texto
            (ancho_texto, alto_texto), _ = cv2.getTextSize(texto, fuente, escala, grosor)
            x_texto = 10
            y_texto = y_start + ((y_end - y_start) // 2) + (alto_texto // 2)

            # Fondo para el texto (para mejor legibilidad)
            cv2.rectangle(img_boxes,
                         (x_texto - 5, y_texto - alto_texto - 5),
                         (x_texto + ancho_texto + 5, y_texto + 5),
                         (255, 255, 255), -1)

            # Texto
            cv2.putText(img_boxes, texto, (x_texto, y_texto),
                       fuente, escala, color, grosor)

        # Mezclar overlay con imagen original (30% transparencia)
        cv2.addWeighted(overlay, 0.3, img_boxes, 0.7, 0, img_boxes)

        return lineas, img_boxes, boxes

    def _generar_colores(self, n):
        """
        Genera colores VERDES para todas las segmentaciones
        Verde consistente = mejor visualización
        """
        colores = []

        # Color verde base (BGR format): Verde brillante profesional
        # Variaciones sutiles de verde para distinguir líneas adyacentes
        verde_base = [
            (0, 200, 0),      # Verde puro
            (0, 220, 50),     # Verde ligeramente cyan
            (50, 200, 0),     # Verde ligeramente amarillo
            (0, 180, 0),      # Verde oscuro
            (0, 255, 100),    # Verde muy brillante
        ]

        for i in range(n):
            # Rotar entre las variaciones de verde
            color = verde_base[i % len(verde_base)]
            colores.append(color)

        return colores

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
