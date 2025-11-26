"""
Script interactivo para transcribir lineas desde terminal
Muestra cada imagen y permite escribir la transcripcion
"""

import sys
import cv2
from pathlib import Path
import matplotlib
matplotlib.use('TkAgg')  # Backend mas estable para Windows
import matplotlib.pyplot as plt
from matplotlib.widgets import TextBox, Button

def transcribir_lineas(base_name):
    """Transcribe lineas de forma interactiva"""

    print("=" * 70)
    print("  TRANSCRIPCION INTERACTIVA DE LINEAS")
    print("=" * 70)
    print()

    lines_dir = Path("data/custom_dataset/lines")
    transcriptions_dir = Path("data/custom_dataset/transcriptions")

    # Buscar todas las lineas del documento
    pattern = f"{base_name}_line_*.png"
    line_files = sorted(list(lines_dir.glob(pattern)))

    if not line_files:
        print(f"ERROR: No se encontraron lineas para {base_name}")
        print(f"Patron buscado: {pattern}")
        print(f"En directorio: {lines_dir.absolute()}")
        print()
        print("Primero ejecuta:")
        print(f"  python segmentar_manual.py data/raw/{base_name}.jpg")
        return

    print(f"Encontradas {len(line_files)} lineas para transcribir")
    print()
    print("INSTRUCCIONES:")
    print("  - Se mostrara cada linea en una ventana")
    print("  - Escribe la transcripcion en el cuadro de texto")
    print("  - Presiona ENTER o click 'Guardar' para continuar")
    print("  - Click 'Saltar' para dejar vacia esta linea")
    print("  - Cierra la ventana para terminar")
    print()
    print("Normas de transcripcion:")
    print("  - Respeta mayusculas/minusculas")
    print("  - Incluye tildes (á, é, í, ó, ú)")
    print("  - Incluye puntuacion (comas, puntos)")
    print("  - Caracter ilegible: [?]")
    print("  - Palabra ilegible: [ileg.]")
    print()
    input("Presiona ENTER para empezar...")
    print()

    # Contador de transcripciones completadas
    total_transcritas = 0

    # Procesar cada linea
    for idx, line_file in enumerate(line_files):
        txt_file = transcriptions_dir / (line_file.stem + ".txt")

        # Leer la imagen
        try:
            imagen = cv2.imread(str(line_file), cv2.IMREAD_GRAYSCALE)
            if imagen is None:
                print(f"ERROR: No se pudo leer {line_file.name}")
                continue
        except Exception as e:
            print(f"ERROR al leer {line_file.name}: {e}")
            continue

        # Calcular aspect ratio correcto para que no se deforme
        altura, ancho = imagen.shape
        aspect_ratio = ancho / altura

        # Ajustar tamaño de figura para mantener proporcion
        fig_width = 14
        fig_height = fig_width / aspect_ratio if aspect_ratio > 3 else 4

        # Crear figura
        fig = plt.figure(figsize=(fig_width, fig_height))
        fig.canvas.manager.set_window_title(f'Transcripcion - Linea {idx + 1}/{len(line_files)}')

        # Layout de la figura
        ax = plt.axes([0.05, 0.25, 0.9, 0.7])

        # Mostrar imagen SIN deformacion
        ax.imshow(imagen, cmap='gray', aspect='equal', interpolation='bilinear')
        ax.set_title(f'Linea {idx + 1}/{len(line_files)}: {line_file.name} ({ancho}x{altura}px)',
                     fontsize=14, fontweight='bold', pad=10)
        ax.axis('off')

        # Area de texto para transcripcion
        axbox = plt.axes([0.15, 0.08, 0.7, 0.08])
        text_box = TextBox(axbox, 'Transcripcion:\n', initial='',
                          textalignment='left')

        # Cargar transcripcion existente si hay
        transcripcion_previa = ""
        if txt_file.exists():
            try:
                contenido = txt_file.read_text(encoding='utf-8').strip()
                if contenido and contenido != "[Modelo no cargado]":
                    transcripcion_previa = contenido
                    text_box.set_val(contenido)
            except Exception as e:
                print(f"ADVERTENCIA: No se pudo leer transcripcion previa: {e}")

        # Variables para controlar el flujo
        guardado = [False]  # Usar lista para modificar en nested function
        cerrar_ventana = [False]

        # Boton guardar
        axbutton_guardar = plt.axes([0.72, 0.01, 0.12, 0.05])
        btn_guardar = Button(axbutton_guardar, 'Guardar', color='lightgreen', hovercolor='green')

        # Boton saltar
        axbutton_saltar = plt.axes([0.86, 0.01, 0.12, 0.05])
        btn_saltar = Button(axbutton_saltar, 'Saltar', color='lightgray', hovercolor='gray')

        def guardar_transcripcion(event=None):
            """Guarda la transcripcion y cierra la ventana"""
            if guardado[0]:  # Evitar doble guardado
                return

            transcripcion = text_box.text.strip()

            if transcripcion:
                try:
                    # Guardar en archivo
                    txt_file.write_text(transcripcion, encoding='utf-8')
                    guardado[0] = True

                    print(f"[{idx + 1:2d}/{len(line_files)}] {line_file.name}: {len(transcripcion)} caracteres - GUARDADO")

                    # Cerrar figura
                    plt.close(fig)
                except Exception as e:
                    print(f"ERROR al guardar: {e}")
            else:
                print(f"[{idx + 1:2d}/{len(line_files)}] ADVERTENCIA: Transcripcion vacia")
                # Permitir guardar vacio si se presiona Guardar de nuevo
                if event is not None:  # Si vino del boton
                    try:
                        txt_file.write_text("", encoding='utf-8')
                        guardado[0] = True
                        plt.close(fig)
                    except Exception as e:
                        print(f"ERROR al guardar: {e}")

        def saltar_linea(event):
            """Salta esta linea sin guardar"""
            print(f"[{idx + 1:2d}/{len(line_files)}] {line_file.name}: SALTADA")
            guardado[0] = True  # Marcar como procesada
            plt.close(fig)

        def on_close(event):
            """Manejador de cierre de ventana"""
            if not guardado[0]:
                print(f"[{idx + 1:2d}/{len(line_files)}] Ventana cerrada sin guardar")
            cerrar_ventana[0] = True

        # Conectar eventos
        btn_guardar.on_clicked(guardar_transcripcion)
        btn_saltar.on_clicked(saltar_linea)
        text_box.on_submit(guardar_transcripcion)
        fig.canvas.mpl_connect('close_event', on_close)

        # Mostrar ventana (bloqueante)
        plt.show()

        # Si el usuario cerro la ventana, terminar
        if cerrar_ventana[0] and not guardado[0]:
            print("\nProceso interrumpido por el usuario")
            break

        # Contar transcripciones completadas
        if guardado[0]:
            total_transcritas += 1

    # Resumen final
    print()
    print("=" * 70)
    print("  TRANSCRIPCION COMPLETADA")
    print("=" * 70)
    print()
    print(f"Total de lineas transcritas: {total_transcritas}/{len(line_files)}")
    print(f"Archivos guardados en: {transcriptions_dir.absolute()}")
    print()

    # Contar todas las transcripciones en el dataset
    all_transcriptions = list(transcriptions_dir.glob("*.txt"))
    total_dataset = 0
    for txt_file in all_transcriptions:
        try:
            contenido = txt_file.read_text(encoding='utf-8').strip()
            if contenido and len(contenido) > 5:  # Minimo 5 caracteres
                total_dataset += 1
        except:
            pass

    print(f"Total en dataset completo: {total_dataset} transcripciones")
    print()

    if total_dataset >= 50:
        print("¡EXCELENTE! Tienes suficientes transcripciones para entrenar")
        print()
        print("SIGUIENTE PASO:")
        print("  python train_custom_document.py")
    else:
        print(f"Necesitas {50 - total_dataset} transcripciones mas")
        print()
        print("Opciones:")
        print("  1. Segmentar y transcribir otro documento:")
        print("     python segmentar_manual.py data/raw/IMG_0302.jpg")
        print("     python transcribir_lineas.py IMG_0302")
    print()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python transcribir_lineas.py <base_name>")
        print()
        print("Ejemplo:")
        print("  python transcribir_lineas.py IMG_0300")
        print()

        # Buscar documentos segmentados
        lines_dir = Path("data/custom_dataset/lines")
        if lines_dir.exists():
            # Obtener nombres base unicos
            line_files = list(lines_dir.glob("*_line_*.png"))
            base_names = set(f.name.rsplit('_line_', 1)[0] for f in line_files)

            if base_names:
                print("Documentos segmentados disponibles:")
                for name in sorted(base_names):
                    count = len(list(lines_dir.glob(f"{name}_line_*.png")))
                    print(f"  - {name} ({count} lineas)")
                print()
                print("Para transcribir, usa:")
                print(f"  python transcribir_lineas.py {sorted(base_names)[0]}")
        else:
            print("No hay documentos segmentados.")
            print("Primero ejecuta:")
            print("  python segmentar_manual.py data/raw/IMG_0300.png")

        sys.exit(1)

    base_name = sys.argv[1]
    transcribir_lineas(base_name)