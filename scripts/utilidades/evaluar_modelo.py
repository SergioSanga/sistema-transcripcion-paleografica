"""
Script de evaluación del modelo TrOCR
Evalúa el rendimiento del modelo con las transcripciones existentes
"""
import sqlite3
import os
from pathlib import Path
from PIL import Image
import numpy as np
from tqdm import tqdm

# Importar transcriptor
from interfaz.utils.transcriptor_trocr import obtener_transcriptor_trocr

# Métrica de similitud (Character Error Rate)
def calcular_cer(referencia, prediccion):
    """
    Calcula Character Error Rate (CER)
    Métrica estándar para evaluar HTR
    """
    if len(referencia) == 0:
        return 0.0 if len(prediccion) == 0 else 1.0

    # Matriz de distancia de Levenshtein
    m, n = len(referencia), len(prediccion)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if referencia[i-1] == prediccion[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])

    distancia = dp[m][n]
    cer = distancia / len(referencia)
    return cer


def obtener_lineas_con_transcripcion(db_path="interfaz/database/transcripciones.db"):
    """Obtiene todas las líneas que tienen transcripción manual"""

    # Verificar que la base de datos existe
    if not os.path.exists(db_path):
        print(f"❌ Base de datos no encontrada: {db_path}")
        print("   Ejecuta primero el sistema para crear datos")
        return []

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Primero intentar con líneas revisadas
    cursor.execute("""
        SELECT l.id, l.ruta_imagen, l.transcripcion, d.nombre_archivo
        FROM lineas l
        JOIN documentos d ON l.documento_id = d.id
        WHERE l.transcripcion IS NOT NULL
        AND l.transcripcion != ''
        AND l.revisado = 1
    """)

    lineas = cursor.fetchall()

    # Si no hay líneas revisadas, usar todas las transcritas
    if len(lineas) == 0:
        print("⚠️  No hay líneas marcadas como revisadas")
        print("   Usando todas las líneas transcritas...")
        cursor.execute("""
            SELECT l.id, l.ruta_imagen, l.transcripcion, d.nombre_archivo
            FROM lineas l
            JOIN documentos d ON l.documento_id = d.id
            WHERE l.transcripcion IS NOT NULL
            AND l.transcripcion != ''
        """)
        lineas = cursor.fetchall()

    conn.close()

    return lineas


def evaluar_modelo():
    """Evalúa el modelo con todas las transcripciones manuales"""

    print("=" * 70)
    print("EVALUACIÓN DEL MODELO TrOCR - DOCUMENTOS PALEOGRÁFICOS")
    print("=" * 70)
    print()

    # Cargar transcriptor
    print("1. Cargando transcriptor TrOCR...")
    transcriptor = obtener_transcriptor_trocr()

    if not transcriptor.esta_disponible():
        print("❌ ERROR: No se pudo cargar el modelo TrOCR")
        return

    print(f"   ✅ Modelo cargado: {transcriptor.nombre_modelo}")
    print()

    # Obtener líneas de prueba
    print("2. Obteniendo líneas transcritas manualmente...")
    lineas = obtener_lineas_con_transcripcion()

    if len(lineas) == 0:
        print("❌ No hay líneas transcritas en la base de datos")
        print("   Primero transcribe algunas líneas manualmente")
        return

    print(f"   ✅ Encontradas: {len(lineas)} líneas transcritas")
    print()

    # Evaluar cada línea
    print("3. Evaluando líneas...")
    print()

    resultados = []
    errores = []

    for linea_id, ruta_imagen, transcripcion_real, nombre_doc in tqdm(lineas, desc="Evaluando"):
        # Verificar que la imagen existe
        if not os.path.exists(ruta_imagen):
            errores.append(f"Imagen no encontrada: {ruta_imagen}")
            continue

        try:
            # Transcribir con el modelo
            resultado = transcriptor.transcribir_imagen(ruta_imagen, calcular_confianza=True)
            prediccion = resultado['texto']
            confianza = resultado['confianza']

            # Calcular CER
            cer = calcular_cer(transcripcion_real, prediccion)

            # Guardar resultado
            resultados.append({
                'linea_id': linea_id,
                'documento': nombre_doc,
                'real': transcripcion_real,
                'prediccion': prediccion,
                'cer': cer,
                'confianza': confianza,
                'correcto': cer < 0.1  # Menos del 10% de error
            })

        except Exception as e:
            errores.append(f"Error procesando línea {linea_id}: {e}")

    print()

    # Análisis de resultados
    if len(resultados) == 0:
        print("❌ No se pudieron evaluar líneas")
        return

    print("=" * 70)
    print("RESULTADOS DE LA EVALUACIÓN")
    print("=" * 70)
    print()

    # Métricas generales
    cer_promedio = np.mean([r['cer'] for r in resultados])
    cer_mediana = np.median([r['cer'] for r in resultados])
    confianza_promedio = np.mean([r['confianza'] for r in resultados])

    correctas = sum(1 for r in resultados if r['correcto'])
    tasa_acierto = correctas / len(resultados) * 100

    print(f"📊 MÉTRICAS GENERALES:")
    print(f"   • Líneas evaluadas: {len(resultados)}")
    print(f"   • CER Promedio: {cer_promedio:.2%}")
    print(f"   • CER Mediana: {cer_mediana:.2%}")
    print(f"   • Confianza Promedio: {confianza_promedio:.2%}")
    print(f"   • Líneas correctas (<10% error): {correctas}/{len(resultados)} ({tasa_acierto:.1f}%)")
    print()

    # Interpretación
    print(f"💡 INTERPRETACIÓN:")
    if cer_promedio < 0.15:
        print(f"   ✅ EXCELENTE: El modelo funciona muy bien para este tipo de documentos")
    elif cer_promedio < 0.30:
        print(f"   ⚠️  ACEPTABLE: El modelo funciona razonablemente bien")
        print(f"      Considera fine-tuning adicional para mejorar")
    elif cer_promedio < 0.50:
        print(f"   ⚠️  REGULAR: El modelo tiene dificultades con estos documentos")
        print(f"      Se recomienda fuertemente hacer fine-tuning")
    else:
        print(f"   ❌ DEFICIENTE: El modelo NO funciona bien para estos documentos")
        print(f"      URGENTE: Necesitas fine-tuning con datos paleográficos")
    print()

    # Mostrar ejemplos
    print("📝 EJEMPLOS (mejores y peores):")
    print()

    # Ordenar por CER
    resultados_ordenados = sorted(resultados, key=lambda x: x['cer'])

    print("✅ MEJOR TRANSCRIPCIÓN:")
    mejor = resultados_ordenados[0]
    print(f"   Documento: {mejor['documento']}")
    print(f"   Real:       '{mejor['real']}'")
    print(f"   Predicción: '{mejor['prediccion']}'")
    print(f"   CER: {mejor['cer']:.2%}")
    print()

    print("❌ PEOR TRANSCRIPCIÓN:")
    peor = resultados_ordenados[-1]
    print(f"   Documento: {peor['documento']}")
    print(f"   Real:       '{peor['real']}'")
    print(f"   Predicción: '{peor['prediccion']}'")
    print(f"   CER: {peor['cer']:.2%}")
    print()

    # Mostrar 3 ejemplos aleatorios del medio
    print("📄 EJEMPLOS REPRESENTATIVOS:")
    medio_inicio = len(resultados_ordenados) // 3
    ejemplos_medio = resultados_ordenados[medio_inicio:medio_inicio+3]

    for i, ej in enumerate(ejemplos_medio, 1):
        print(f"   {i}. Real:       '{ej['real']}'")
        print(f"      Predicción: '{ej['prediccion']}'")
        print(f"      CER: {ej['cer']:.2%}")
        print()

    # Errores
    if errores:
        print(f"⚠️  ERRORES ENCONTRADOS: {len(errores)}")
        for error in errores[:5]:  # Mostrar solo los primeros 5
            print(f"   • {error}")
        if len(errores) > 5:
            print(f"   ... y {len(errores) - 5} errores más")
        print()

    # Recomendaciones
    print("=" * 70)
    print("🎯 RECOMENDACIONES:")
    print("=" * 70)
    print()

    if cer_promedio > 0.30:
        print("1. FINE-TUNING NECESARIO:")
        print(f"   • Tienes {len(resultados)} líneas transcritas")
        print("   • Mínimo recomendado: 200-300 líneas")
        print("   • Óptimo: 500-1000 líneas")
        print()

        if len(resultados) >= 200:
            print("   ✅ Tienes suficientes datos para fine-tuning")
            print("   📌 Ejecuta: python entrenar_modelo.py")
        else:
            print(f"   ⚠️  Te faltan ~{200 - len(resultados)} líneas")
            print("   📌 Continúa transcribiendo y corrigiendo manualmente")
        print()

    print("2. MEJORA DE SEGMENTACIÓN:")
    print("   • Revisa que las líneas estén bien segmentadas")
    print("   • Líneas mal cortadas generan transcripciones incorrectas")
    print()

    print("3. PREPROCESAMIENTO:")
    print("   • Verifica que la CNN esté activa")
    print("   • Mejora contraste y reduce ruido antes de segmentar")
    print()

    # Guardar reporte
    reporte_path = "evaluacion_modelo.txt"
    with open(reporte_path, 'w', encoding='utf-8') as f:
        f.write(f"EVALUACIÓN DEL MODELO TrOCR\n")
        f.write(f"{'=' * 70}\n\n")
        f.write(f"Modelo: {transcriptor.nombre_modelo}\n")
        f.write(f"Líneas evaluadas: {len(resultados)}\n")
        f.write(f"CER Promedio: {cer_promedio:.2%}\n")
        f.write(f"Tasa de acierto: {tasa_acierto:.1f}%\n\n")

        f.write("RESULTADOS DETALLADOS:\n")
        f.write("-" * 70 + "\n")
        for r in resultados_ordenados:
            f.write(f"\nLínea {r['linea_id']} - Doc: {r['documento']}\n")
            f.write(f"Real:       {r['real']}\n")
            f.write(f"Predicción: {r['prediccion']}\n")
            f.write(f"CER: {r['cer']:.2%}\n")

    print(f"📄 Reporte completo guardado en: {reporte_path}")
    print()


if __name__ == "__main__":
    evaluar_modelo()
