"""
Script de Fine-Tuning de TrOCR para Documentos Paleográficos
Entrena el modelo con las transcripciones manuales corregidas
"""
import os
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime
import json

print("=" * 70)
print("ENTRENAMIENTO DE TrOCR - DOCUMENTOS PALEOGRÁFICOS SIGLO XVIII")
print("=" * 70)
print()

# Verificar dependencias
try:
    import torch
    from transformers import (
        TrOCRProcessor,
        VisionEncoderDecoderModel,
        Seq2SeqTrainer,
        Seq2SeqTrainingArguments,
        default_data_collator
    )
    from datasets import Dataset
    from PIL import Image
    import numpy as np
    print("✅ Dependencias cargadas correctamente")
except ImportError as e:
    print("❌ ERROR: Faltan dependencias")
    print(f"   {e}")
    print()
    print("Instala las dependencias con:")
    print("   pip install torch transformers datasets accelerate")
    exit(1)


def obtener_lineas_transcritas(db_path="interfaz/database/transcripciones.db"):
    """Obtiene todas las líneas transcritas y revisadas de la base de datos"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT l.ruta_imagen, l.transcripcion
        FROM lineas l
        WHERE l.transcripcion IS NOT NULL
        AND l.transcripcion != ''
        AND l.revisado = 1
    """)

    lineas = cursor.fetchall()
    conn.close()

    return lineas


def preparar_datos():
    """Prepara los datos de entrenamiento"""
    print("1. PREPARACIÓN DE DATOS")
    print("-" * 70)

    # Obtener líneas de la base de datos
    print("   Extrayendo líneas de la base de datos...")
    lineas = obtener_lineas_transcritas()

    if len(lineas) < 100:
        print(f"   ⚠️  ADVERTENCIA: Solo {len(lineas)} líneas disponibles")
        print("   Se recomienda al menos 200-300 líneas para buen rendimiento")
        respuesta = input("   ¿Continuar de todas formas? (s/n): ")
        if respuesta.lower() != 's':
            exit(0)

    print(f"   ✅ Encontradas {len(lineas)} líneas transcritas")

    # Filtrar líneas con imágenes que existen
    datos = []
    faltantes = 0
    for ruta_img, transcripcion in lineas:
        if os.path.exists(ruta_img):
            datos.append({
                'image_path': ruta_img,
                'text': transcripcion
            })
        else:
            faltantes += 1

    if faltantes > 0:
        print(f"   ⚠️  {faltantes} imágenes no encontradas (omitidas)")

    print(f"   ✅ {len(datos)} muestras válidas para entrenamiento")

    # Dividir en train/val (90/10)
    np.random.seed(42)
    indices = np.random.permutation(len(datos))
    split_idx = int(len(datos) * 0.9)

    train_data = [datos[i] for i in indices[:split_idx]]
    val_data = [datos[i] for i in indices[split_idx:]]

    print(f"   • Train: {len(train_data)} muestras")
    print(f"   • Validación: {len(val_data)} muestras")
    print()

    return train_data, val_data


def crear_dataset_hf(data, processor):
    """Crea un Dataset de HuggingFace con preprocesamiento"""

    def preprocess_function(examples):
        # Cargar imágenes
        images = [Image.open(path).convert("RGB") for path in examples['image_path']]

        # Preprocesar imágenes
        pixel_values = processor(images, return_tensors="pt").pixel_values

        # Tokenizar textos
        labels = processor.tokenizer(
            examples['text'],
            padding="max_length",
            max_length=64,
            truncation=True
        ).input_ids

        # Reemplazar padding con -100 (ignorado en loss)
        labels = [[label if label != processor.tokenizer.pad_token_id else -100 for label in label_seq] for label_seq in labels]

        return {
            "pixel_values": pixel_values,
            "labels": labels
        }

    # Convertir a Dataset de HuggingFace
    dataset = Dataset.from_list(data)

    # Aplicar preprocesamiento
    dataset = dataset.map(
        preprocess_function,
        batched=True,
        remove_columns=['image_path', 'text']
    )

    dataset.set_format(type="torch")

    return dataset


def entrenar():
    """Función principal de entrenamiento"""

    # 1. Preparar datos
    train_data, val_data = preparar_datos()

    # 2. Cargar modelo y processor
    print("2. CARGANDO MODELO BASE")
    print("-" * 70)

    # Detectar dispositivo
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"   Dispositivo: {device}")

    # Cargar processor y modelo
    print("   Cargando microsoft/trocr-base-handwritten...")
    processor = TrOCRProcessor.from_pretrained('microsoft/trocr-base-handwritten')
    model = VisionEncoderDecoderModel.from_pretrained('microsoft/trocr-base-handwritten')

    # Configurar modelo para generación
    model.config.decoder_start_token_id = processor.tokenizer.cls_token_id
    model.config.pad_token_id = processor.tokenizer.pad_token_id
    model.config.vocab_size = model.config.decoder.vocab_size

    # Mover a dispositivo
    model = model.to(device)

    print("   ✅ Modelo base cargado")
    print(f"   • Parámetros: {sum(p.numel() for p in model.parameters()):,}")
    print(f"   • Parámetros entrenables: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
    print()

    # 3. Crear datasets
    print("3. CREANDO DATASETS")
    print("-" * 70)
    print("   Preprocesando imágenes y textos...")

    train_dataset = crear_dataset_hf(train_data, processor)
    val_dataset = crear_dataset_hf(val_data, processor)

    print(f"   ✅ Datasets creados")
    print(f"   • Train: {len(train_dataset)} muestras")
    print(f"   • Validación: {len(val_dataset)} muestras")
    print()

    # 4. Configurar entrenamiento
    print("4. CONFIGURACIÓN DE ENTRENAMIENTO")
    print("-" * 70)

    # Directorio de salida
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f"models/modelo_paleografia_{timestamp}"

    # Hiperparámetros ajustados para dataset pequeño
    num_epochs = 30 if len(train_data) < 300 else 20
    batch_size = 4
    learning_rate = 5e-5

    print(f"   Configuración:")
    print(f"   • Épocas: {num_epochs}")
    print(f"   • Batch size: {batch_size}")
    print(f"   • Learning rate: {learning_rate}")
    print(f"   • Output: {output_dir}")
    print()

    training_args = Seq2SeqTrainingArguments(
        output_dir=output_dir,
        per_device_train_batch_size=batch_size,
        per_device_eval_batch_size=batch_size,
        num_train_epochs=num_epochs,
        learning_rate=learning_rate,
        weight_decay=0.01,
        warmup_steps=100,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=3,
        logging_steps=50,
        predict_with_generate=True,
        fp16=torch.cuda.is_available(),  # Mixed precision si hay GPU
        dataloader_num_workers=0,  # Evita problemas en Windows
        remove_unused_columns=False,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
    )

    # 5. Entrenar
    print("5. ENTRENAMIENTO")
    print("-" * 70)
    print("   Iniciando fine-tuning...")
    print()

    trainer = Seq2SeqTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=val_dataset,
        data_collator=default_data_collator,
    )

    # Entrenar
    train_result = trainer.train()

    print()
    print("   ✅ Entrenamiento completado")
    print()

    # 6. Guardar modelo final
    print("6. GUARDANDO MODELO")
    print("-" * 70)

    final_dir = "models/modelo_paleografia_final"

    # Hacer backup del modelo anterior si existe (TU MODELO DE COLAB)
    if os.path.exists(final_dir):
        backup_dir = f"models/modelo_paleografia_colab_backup_{timestamp}"
        print(f"   📦 Haciendo backup de tu modelo de Colab...")
        print(f"   Guardando en: {backup_dir}")
        shutil.copytree(final_dir, backup_dir)  # COPIAR, no mover
        print(f"   ✅ Backup completado (tu modelo original está seguro)")
        print()

        # Ahora sí, limpiar el directorio final
        print(f"   Limpiando directorio para nuevo modelo...")
        shutil.rmtree(final_dir)
        print(f"   ✅ Listo para guardar nuevo modelo")
    print()

    # Guardar nuevo modelo
    print(f"   Guardando modelo en: {final_dir}")
    trainer.save_model(final_dir)
    processor.save_pretrained(final_dir)

    print("   ✅ Modelo guardado")
    print()

    # 7. Guardar métricas
    print("7. MÉTRICAS DE ENTRENAMIENTO")
    print("-" * 70)

    metrics = {
        'timestamp': timestamp,
        'train_samples': len(train_data),
        'val_samples': len(val_data),
        'epochs': num_epochs,
        'batch_size': batch_size,
        'learning_rate': learning_rate,
        'train_loss': train_result.training_loss,
        'final_dir': final_dir
    }

    metrics_path = os.path.join(final_dir, 'training_metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=2)

    print(f"   • Loss final: {train_result.training_loss:.4f}")
    print(f"   • Tiempo: {train_result.metrics.get('train_runtime', 0):.1f} segundos")
    print()

    # 8. Resumen
    print("=" * 70)
    print("✅ ENTRENAMIENTO COMPLETADO EXITOSAMENTE")
    print("=" * 70)
    print()
    print(f"📁 Modelo guardado en: {final_dir}")
    print()
    print("📊 Próximos pasos:")
    print("   1. Evalúa el modelo con: python evaluar_modelo.py")
    print("   2. El sistema cargará automáticamente el nuevo modelo")
    print("   3. Prueba transcribiendo nuevos documentos")
    print()


if __name__ == "__main__":
    try:
        entrenar()
    except KeyboardInterrupt:
        print("\n\n⚠️  Entrenamiento interrumpido por el usuario")
    except Exception as e:
        print(f"\n\n❌ ERROR durante el entrenamiento:")
        print(f"   {e}")
        import traceback
        traceback.print_exc()
