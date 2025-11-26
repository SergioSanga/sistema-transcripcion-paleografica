"""
Script rapido para ver tu progreso de transcripciones
Ejecuta esto mientras trabajas para ver cuantas llevas
"""

import sqlite3

db_path = "interfaz/database/transcripciones.db"

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Contar transcripciones reales (no placeholders)
    cursor.execute("""
        SELECT COUNT(*) FROM lineas
        WHERE transcripcion IS NOT NULL
        AND transcripcion != ''
        AND transcripcion != '[Modelo no cargado]'
        AND LENGTH(transcripcion) > 5
    """)
    transcritas = cursor.fetchone()[0]

    # Contar revisadas
    cursor.execute("SELECT COUNT(*) FROM lineas WHERE revisado = 1")
    revisadas = cursor.fetchone()[0]

    # Total de lineas
    cursor.execute("SELECT COUNT(*) FROM lineas")
    total = cursor.fetchone()[0]

    conn.close()

    # Mostrar progreso
    print()
    print("=" * 50)
    print("  PROGRESO DE TRANSCRIPCIONES")
    print("=" * 50)
    print()
    print(f"  Lineas transcritas:  {transcritas} / 50")
    print(f"  Lineas revisadas:    {revisadas}")
    print(f"  Total segmentadas:   {total}")
    print()

    # Barra de progreso
    porcentaje = int((transcritas / 50) * 100) if transcritas <= 50 else 100
    barra_llena = int(porcentaje / 2)
    barra_vacia = 50 - barra_llena
    barra = "[" + "=" * barra_llena + " " * barra_vacia + "]"

    print(f"  {barra} {porcentaje}%")
    print()

    # Mensaje motivacional
    if transcritas == 0:
        print("  Empieza ahora! Objetivo: 50 lineas")
    elif transcritas < 15:
        print(f"  Buen inicio! Te faltan {50 - transcritas} lineas")
    elif transcritas < 30:
        print(f"  Muy bien! Ya llevas {transcritas}. Sigue asi!")
    elif transcritas < 45:
        print(f"  Excelente! Solo {50 - transcritas} lineas mas!")
    elif transcritas < 50:
        print(f"  CASI! Solo {50 - transcritas} lineas para el objetivo!")
    else:
        print(f"  OBJETIVO CUMPLIDO! Tienes {transcritas} transcripciones")
        print("  Siguiente paso: python exportar_transcripciones_db.py")

    print()
    print("=" * 50)
    print()

except FileNotFoundError:
    print("Base de datos no encontrada")
    print("Abre la interfaz primero: python ejecutar_interfaz.py")
except Exception as e:
    print(f"Error: {e}")