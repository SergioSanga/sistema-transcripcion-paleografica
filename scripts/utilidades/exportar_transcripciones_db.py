"""
Script para exportar transcripciones desde la base de datos a archivos .txt
Sincroniza la base de datos con los archivos del filesystem
"""

import os
from pathlib import Path
from interfaz.database.db_manager import DatabaseManager

def exportar_transcripciones():
    """Exporta todas las transcripciones de la BD a archivos"""

    print("=" * 60)
    print("  EXPORTANDO TRANSCRIPCIONES DESDE BASE DE DATOS")
    print("=" * 60)
    print()

    # Inicializar gestor de BD
    db = DatabaseManager()

    # Directorio de transcripciones
    transcriptions_dir = Path("data/custom_dataset/transcriptions")
    transcriptions_dir.mkdir(parents=True, exist_ok=True)

    # Obtener todas las líneas con transcripción
    print("Conectando a base de datos...")
    import sqlite3
    conn = sqlite3.connect(db.db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT l.id, l.ruta_imagen, l.transcripcion, l.revisado, d.nombre_archivo
        FROM lineas l
        JOIN documentos d ON l.documento_id = d.id
        WHERE l.transcripcion IS NOT NULL AND l.transcripcion != ''
        ORDER BY l.id
    """)

    lineas = cursor.fetchall()
    conn.close()

    if not lineas:
        print("No se encontraron transcripciones en la base de datos")
        return 0

    print(f"Encontradas {len(lineas)} transcripciones en la base de datos\n")

    # Exportar cada transcripción
    exportadas = 0
    for linea_id, ruta_imagen, transcripcion, revisado, doc_nombre in lineas:
        # Generar nombre del archivo .txt basado en la imagen
        img_path = Path(ruta_imagen)
        txt_filename = img_path.stem + ".txt"
        txt_path = transcriptions_dir / txt_filename

        # Escribir transcripción
        try:
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write(transcripcion)

            estado = "[OK]" if revisado else "[  ]"
            print(f"{estado} {txt_filename}: {len(transcripcion)} caracteres")
            exportadas += 1

        except Exception as e:
            print(f"ERROR al exportar {txt_filename}: {e}")

    print()
    print("=" * 60)
    print(f"COMPLETADO: {exportadas} transcripciones exportadas")
    print(f"Ubicación: {transcriptions_dir.absolute()}")
    print("=" * 60)

    return exportadas

if __name__ == "__main__":
    try:
        num_exportadas = exportar_transcripciones()

        if num_exportadas >= 50:
            print()
            print("EXCELENTE! Tienes suficientes transcripciones para entrenar")
            print()
            print("Siguiente paso:")
            print("  python train_custom_document.py")
        else:
            print()
            print(f"Te faltan {50 - num_exportadas} transcripciones para el minimo")
            print()
            print("Abre la interfaz y completa mas transcripciones:")
            print("  python ejecutar_interfaz.py")

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()