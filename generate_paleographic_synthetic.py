#!/usr/bin/env python3
"""
GENERADOR DE DATASET SINTÉTICO PALEOGRÁFICO
Genera líneas sintéticas que simulan manuscritos del siglo XVIII
Optimizado para alcanzar CER < 10%
"""

import os
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys

print("\n" + "="*80)
print("📜 GENERADOR DE DATASET SINTÉTICO PALEOGRÁFICO")
print("   Simulación de manuscritos coloniales del siglo XVIII")
print("="*80 + "\n")

# ==================== CONFIGURACIÓN ====================

IMG_WIDTH = 512
IMG_HEIGHT = 64
NUM_SAMPLES = 3000  # Total de líneas a generar

OUTPUT_DIR = 'data/synthetic_paleographic'
IMAGES_DIR = os.path.join(OUTPUT_DIR, 'images')
TRANSCRIPTIONS_DIR = os.path.join(OUTPUT_DIR, 'transcriptions')

# Crear directorios
os.makedirs(IMAGES_DIR, exist_ok=True)
os.makedirs(TRANSCRIPTIONS_DIR, exist_ok=True)

# ==================== CORPUS DE TEXTO ====================

# Frases típicas de documentos coloniales del siglo XVIII
COLONIAL_PHRASES = [
    "En la Ciudad de Quito, a {dia} dias del mes de {mes} de mil setecientos {año}",
    "Ante mi el Escribano y testigos, parecio {nombre} vecino de esta ciudad",
    "Dixo que por quanto tiene recibido en su poder de {nombre} la cantidad de {cantidad}",
    "En nombre de Dios Todopoderoso y de la Virgen Maria Santissima",
    "Sepan quantos esta carta vieren como yo {nombre} otorgo y conozco",
    "Estando en la Villa de {lugar} en presencia del Señor Alcalde Mayor",
    "Por el tenor de la presente doy mi poder cumplido y bastante",
    "Y para que conste lo firmo ante el presente Escribano Publico",
    "Don {nombre} Cavallero de la Orden de Santiago vezino de {lugar}",
    "Por quanto tengo tratado y conferido con {nombre} sobre el arrendamiento",
    "Me obligo a pagar la dicha cantidad en reales de plata de ocho",
    "Siendo testigos {nombre1} y {nombre2} vecinos de esta ciudad",
    "Lo qual todo que dicho es me obligo a cumplir y pagar bien y fielmente",
    "Y para la seguridad y cumplimiento de todo lo contenido en esta escritura",
    "Renuncio todas y qualesquier leyes, fueros y derechos que sean a mi favor",
    "En fe de lo qual otorgue la presente ante el Escribano del Rey",
    "Doy mi consentimiento para que se proceda conforme a derecho",
    "Por razon de cierto debate y diferencia que entre nosotros ha avido",
    "Prometemos y nos obligamos de estar y pasar por el dicho compromiso",
    "Otrossi declaro que al tiempo de mi fallecimiento dexo por mis herederos",
]

# Variables para rellenar
NOMBRES = ["Joseph", "Francisco", "Antonio", "Juan", "Pedro", "Manuel", "Diego", "Miguel"]
APELLIDOS = ["Garcia", "Lopez", "Martinez", "Rodriguez", "Gonzalez", "Fernandez", "Sanchez", "Perez"]
LUGARES = ["Quito", "Lima", "Mexico", "Bogota", "Caracas", "Santiago", "Buenos Ayres"]
MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto",
         "Septiembre", "Octubre", "Noviembre", "Diciembre"]
CANTIDADES = ["quinientos pesos", "mil reales", "doscientos ducados", "trescientas libras"]

def generate_text():
    """Generar texto colonial aleatorio"""
    phrase = random.choice(COLONIAL_PHRASES)

    # Rellenar variables
    text = phrase.format(
        nombre=f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}",
        nombre1=f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}",
        nombre2=f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}",
        lugar=random.choice(LUGARES),
        mes=random.choice(MESES),
        dia=random.randint(1, 28),
        año=random.randint(20, 99),
        cantidad=random.choice(CANTIDADES)
    )

    return text

# ==================== GENERACIÓN DE IMÁGENES ====================

def get_font():
    """Intentar cargar fuentes que simulen escritura antigua"""
    # Fuentes que simulan manuscritos (usar las disponibles en el sistema)
    font_paths = [
        '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',
    ]

    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size=random.randint(32, 40))
            except:
                continue

    # Fallback a fuente por defecto
    return ImageFont.load_default()


def add_noise(img):
    """Añadir ruido para simular deterioro del papel"""
    # Convertir a array
    img_array = np.array(img)

    # Ruido gaussiano
    noise = np.random.normal(0, 10, img_array.shape)
    img_array = img_array + noise

    # Manchas aleatorias (simular tinta corrida)
    if random.random() > 0.7:
        for _ in range(random.randint(1, 3)):
            x = random.randint(0, IMG_WIDTH-50)
            y = random.randint(0, IMG_HEIGHT-20)
            size = random.randint(10, 30)
            img_array[y:y+size, x:x+size] -= random.randint(20, 40)

    # Clip valores
    img_array = np.clip(img_array, 0, 255)

    return Image.fromarray(img_array.astype('uint8'))


def generate_image(text, index):
    """Generar imagen sintética de línea manuscrita"""
    # Crear imagen blanca con algo de textura (papel viejo)
    background_color = random.randint(240, 255)
    img = Image.new('L', (IMG_WIDTH, IMG_HEIGHT), color=background_color)
    draw = ImageDraw.Draw(img)

    # Cargar fuente
    font = get_font()

    # Posición del texto (con ligera variación vertical)
    x_start = random.randint(5, 15)
    y_start = random.randint(8, 16)

    # Color de tinta (negro con variación)
    ink_color = random.randint(0, 30)

    # Dibujar texto
    draw.text((x_start, y_start), text, fill=ink_color, font=font)

    # Añadir efectos de envejecimiento
    img = add_noise(img)

    # Blur ligero (simular tinta extendida)
    if random.random() > 0.5:
        img = img.filter(ImageFilter.GaussianBlur(radius=0.3))

    # Rotación ligera (papel no perfectamente alineado)
    angle = random.uniform(-1.5, 1.5)
    img = img.rotate(angle, fillcolor=background_color, expand=False)

    return img


# ==================== GENERACIÓN PRINCIPAL ====================

def generate_dataset():
    """Generar dataset completo"""
    print(f"🎨 Generando {NUM_SAMPLES} líneas sintéticas paleográficas...\n")

    for i in range(NUM_SAMPLES):
        # Generar texto
        text = generate_text()

        # Generar imagen
        img = generate_image(text, i)

        # Guardar imagen
        img_filename = f"synthetic_line_{i:05d}.png"
        img_path = os.path.join(IMAGES_DIR, img_filename)
        img.save(img_path)

        # Guardar transcripción
        txt_filename = f"synthetic_line_{i:05d}.txt"
        txt_path = os.path.join(TRANSCRIPTIONS_DIR, txt_filename)
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(text)

        # Progreso
        if (i + 1) % 100 == 0:
            print(f"   ✓ Generadas: {i+1}/{NUM_SAMPLES} líneas ({(i+1)/NUM_SAMPLES*100:.1f}%)")

    print(f"\n✅ DATASET GENERADO EXITOSAMENTE")
    print(f"   📂 Imágenes: {IMAGES_DIR}")
    print(f"   📂 Transcripciones: {TRANSCRIPTIONS_DIR}")
    print(f"   📊 Total: {NUM_SAMPLES} líneas")

    # Mostrar ejemplos
    print(f"\n📝 Ejemplos de texto generado:")
    for i in range(3):
        txt_file = os.path.join(TRANSCRIPTIONS_DIR, f"synthetic_line_{i:05d}.txt")
        with open(txt_file, 'r', encoding='utf-8') as f:
            print(f"   {i+1}. {f.read()}")

    print(f"\n🚀 SIGUIENTE PASO:")
    print(f"   python3 train_synthetic_experiments.py")


# ==================== EJECUCIÓN ====================

if __name__ == '__main__':
    try:
        generate_dataset()
    except KeyboardInterrupt:
        print("\n\n⚠️  Generación interrumpida por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
