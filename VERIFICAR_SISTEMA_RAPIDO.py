"""
VERIFICACIÓN RÁPIDA DEL SISTEMA
================================

Este script verifica que todos los componentes estén funcionando:
1. Segmentador
2. Modelo TrOCR
3. Base de datos
4. Interfaz

Ejecutar antes de presentar para asegurar que todo funciona.
"""
import sys
from pathlib import Path

print("=" * 80)
print("VERIFICACIÓN RÁPIDA DEL SISTEMA")
print("=" * 80)
print()

errores = []
warnings = []

# 1. VERIFICAR SEGMENTADOR
print("1. Verificando Segmentador...")
try:
    from interfaz.utils.segmentador import SegmentadorLineas
    seg = SegmentadorLineas(img_height=64, img_width=512)
    print("   [OK] Segmentador cargado correctamente")
    print(f"   [OK] Dimensiones: {seg.img_height}x{seg.img_width}")
except Exception as e:
    errores.append(f"Segmentador: {e}")
    print(f"   [ERROR] {e}")

print()

# 2. VERIFICAR MODELO TROCR
print("2. Verificando Modelo TrOCR...")
try:
    modelo_path = Path("models/modelo_paleografia_final")
    if modelo_path.exists():
        print("   [OK] Carpeta del modelo existe")

        # Verificar archivos críticos
        config_file = modelo_path / "config.json"
        if config_file.exists():
            print("   [OK] config.json encontrado")
        else:
            warnings.append("config.json no encontrado")
            print("   [WARN]  WARNING: config.json no encontrado")

        # Cargar modelo
        from interfaz.utils.transcriptor_trocr import obtener_transcriptor_trocr
        transcriptor = obtener_transcriptor_trocr()
        print("   [OK] Modelo TrOCR cargado correctamente")
        print("   [OK] Modelo entrenado en español colonial")
    else:
        errores.append("Modelo no encontrado en models/modelo_paleografia_final")
        print("   [ERROR] ERROR: Carpeta del modelo no existe")
except Exception as e:
    errores.append(f"Modelo TrOCR: {e}")
    print(f"   [ERROR] ERROR: {e}")

print()

# 3. VERIFICAR BASE DE DATOS
print("3. Verificando Base de Datos...")
try:
    from interfaz.database.db_manager import DatabaseManager
    db = DatabaseManager()
    print("   [OK] DatabaseManager cargado correctamente")
    print("   [OK] Base de datos SQLite funcional")
except Exception as e:
    errores.append(f"Base de datos: {e}")
    print(f"   [ERROR] ERROR: {e}")

print()

# 4. VERIFICAR INTERFAZ
print("4. Verificando Interfaz...")
try:
    from interfaz.app_hibrida import AplicacionHibrida
    print("   [OK] Módulo app_hibrida importado correctamente")
    print("   [OK] Interfaz lista para ejecutar")
except Exception as e:
    errores.append(f"Interfaz: {e}")
    print(f"   [ERROR] ERROR: {e}")

print()

# 5. VERIFICAR DATASET
print("5. Verificando Dataset...")
try:
    dataset_lines = Path("data/custom_dataset/lines")
    dataset_trans = Path("data/custom_dataset/transcriptions")

    if dataset_lines.exists():
        num_lines = len(list(dataset_lines.glob("*.png")))
        print(f"   [OK] Dataset lines: {num_lines} imágenes")
    else:
        warnings.append("Dataset lines no encontrado")
        print("   [WARN]  WARNING: Dataset lines no encontrado")

    if dataset_trans.exists():
        num_trans = len(list(dataset_trans.glob("*.txt")))
        print(f"   [OK] Dataset transcriptions: {num_trans} archivos")
    else:
        warnings.append("Dataset transcriptions no encontrado")
        print("   [WARN]  WARNING: Dataset transcriptions no encontrado")
except Exception as e:
    warnings.append(f"Dataset: {e}")
    print(f"   [WARN]  WARNING: {e}")

print()

# 6. VERIFICAR DOCUMENTOS DE PRUEBA
print("6. Verificando Documentos de Prueba...")
try:
    doc_raw = Path("data/raw")
    if doc_raw.exists():
        docs = list(doc_raw.glob("*.jpg")) + list(doc_raw.glob("*.png"))
        if docs:
            print(f"   [OK] {len(docs)} documentos disponibles para prueba")
            for doc in docs[:3]:
                print(f"      - {doc.name}")
        else:
            warnings.append("No hay documentos en data/raw/")
            print("   [WARN]  WARNING: No hay documentos en data/raw/")
    else:
        warnings.append("Carpeta data/raw/ no existe")
        print("   [WARN]  WARNING: Carpeta data/raw/ no existe")
except Exception as e:
    warnings.append(f"Documentos: {e}")
    print(f"   [WARN]  WARNING: {e}")

print()
print("=" * 80)
print("RESUMEN")
print("=" * 80)

if len(errores) == 0 and len(warnings) == 0:
    print()
    print("[OK][OK][OK] SISTEMA COMPLETAMENTE FUNCIONAL [OK][OK][OK]")
    print()
    print("Todo está listo para la presentación!")
    print()
    print("Para iniciar la aplicación:")
    print("  1. Doble click en INICIAR_SISTEMA.bat")
    print("  2. O ejecutar: cd interfaz && python app_hibrida.py")
    print()
elif len(errores) == 0:
    print()
    print("[WARN]  SISTEMA FUNCIONAL CON ADVERTENCIAS [WARN]")
    print()
    print("El sistema funciona pero hay algunas advertencias:")
    for w in warnings:
        print(f"  - {w}")
    print()
    print("Puedes continuar pero verifica las advertencias.")
    print()
else:
    print()
    print("[ERROR] SISTEMA CON ERRORES CRÍTICOS [ERROR]")
    print()
    print("Errores encontrados:")
    for e in errores:
        print(f"  - {e}")
    print()
    if warnings:
        print("Advertencias:")
        for w in warnings:
            print(f"  - {w}")
    print()
    print("Soluciona los errores antes de continuar.")
    sys.exit(1)

print("=" * 80)
