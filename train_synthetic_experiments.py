#!/usr/bin/env python3
"""
ENTRENAMIENTO DE 3 EXPERIMENTOS CON DATASET SINTÉTICO
Cumple con los criterios del Issue SP-2-T8
"""

import os
import sys
import subprocess
import time

print("\n" + "="*80)
print("🧪 ENTRENAMIENTO DE 3 EXPERIMENTOS - ISSUE SP-2-T8")
print("   Dataset: Sintético paleográfico (3,000 líneas)")
print("="*80 + "\n")

# Verificar que existe el dataset sintético
if not os.path.exists('data/synthetic_paleographic'):
    print("❌ ERROR: Dataset sintético no encontrado")
    print("\n📝 Primero genera el dataset:")
    print("   python3 generate_paleographic_synthetic.py\n")
    sys.exit(1)

# ==================== CONFIGURACIÓN DE EXPERIMENTOS ====================

EXPERIMENTS = [
    {
        'name': 'Experimento 1',
        'samples': 1000,
        'epochs': 30,
        'batch_size': 16,
        'description': 'Baseline con 1,000 líneas'
    },
    {
        'name': 'Experimento 2',
        'samples': 2000,
        'epochs': 40,
        'batch_size': 16,
        'description': '2,000 líneas - Dataset medio'
    },
    {
        'name': 'Experimento 3',
        'samples': 3000,
        'epochs': 50,
        'batch_size': 16,
        'description': '3,000 líneas - Dataset completo'
    }
]

# ==================== CREAR SUBSETS ====================

def create_subset(num_samples, exp_name):
    """Crear subset del dataset para experimento"""
    import shutil

    src_img = 'data/synthetic_paleographic/images'
    src_txt = 'data/synthetic_paleographic/transcriptions'

    dst_base = f'data/exp{exp_name[-1]}_synthetic'
    dst_img = os.path.join(dst_base, 'images')
    dst_txt = os.path.join(dst_base, 'transcriptions')

    # Limpiar y crear directorios
    if os.path.exists(dst_base):
        shutil.rmtree(dst_base)

    os.makedirs(dst_img, exist_ok=True)
    os.makedirs(dst_txt, exist_ok=True)

    # Copiar primeras N imágenes
    files = sorted(os.listdir(src_img))[:num_samples]

    print(f"   📦 Creando subset de {num_samples} líneas...")

    for f in files:
        shutil.copy(os.path.join(src_img, f), dst_img)
        txt_f = f.replace('.png', '.txt')
        shutil.copy(os.path.join(src_txt, txt_f), dst_txt)

    print(f"   ✅ Subset creado en: {dst_base}\n")

    return dst_base


# ==================== ENTRENAR EXPERIMENTO ====================

def train_experiment(exp_num, config):
    """Entrenar un experimento"""
    print(f"\n{'='*80}")
    print(f"🧪 {config['name']}")
    print(f"   {config['description']}")
    print(f"{'='*80}\n")

    # Crear subset
    dataset_path = create_subset(config['samples'], config['name'])

    # Comando de entrenamiento
    cmd = [
        'python3', 'train_custom_document.py',
        '--dataset', dataset_path,
        '--epochs', str(config['epochs']),
        '--batch', str(config['batch_size'])
    ]

    # Log file
    log_file = f"logs/training/exp{exp_num}_synthetic_{config['samples']}lines.log"
    os.makedirs('logs/training', exist_ok=True)

    print(f"📝 Comando: {' '.join(cmd)}")
    print(f"📄 Log: {log_file}\n")

    # Ejecutar entrenamiento
    start_time = time.time()

    with open(log_file, 'w') as f:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )

        # Mostrar output en tiempo real
        for line in process.stdout:
            print(line, end='')
            f.write(line)

        process.wait()

    elapsed_time = time.time() - start_time

    if process.returncode == 0:
        print(f"\n✅ {config['name']} COMPLETADO")
        print(f"   ⏱️  Tiempo: {elapsed_time/60:.1f} minutos\n")
        return True
    else:
        print(f"\n❌ {config['name']} FALLÓ")
        print(f"   Ver log: {log_file}\n")
        return False


# ==================== MAIN ====================

if __name__ == '__main__':
    print("🚀 Iniciando entrenamiento de 3 experimentos...\n")

    results = []
    total_start = time.time()

    for i, exp_config in enumerate(EXPERIMENTS, 1):
        success = train_experiment(i, exp_config)
        results.append({
            'name': exp_config['name'],
            'success': success,
            'samples': exp_config['samples']
        })

        if not success:
            print(f"\n⚠️  Experimento {i} falló. ¿Continuar con el siguiente? (s/n): ", end='')
            response = input().lower()
            if response != 's':
                break

    total_time = time.time() - total_start

    # Resumen
    print("\n" + "="*80)
    print("📊 RESUMEN DE EXPERIMENTOS")
    print("="*80 + "\n")

    for result in results:
        status = "✅ COMPLETADO" if result['success'] else "❌ FALLIDO"
        print(f"   {result['name']}: {status} ({result['samples']} líneas)")

    print(f"\n⏱️  Tiempo total: {total_time/3600:.1f} horas")

    # Instrucciones finales
    successful = sum(1 for r in results if r['success'])

    if successful >= 3:
        print(f"\n🎉 ¡TODOS LOS EXPERIMENTOS COMPLETADOS!")
        print(f"\n📊 SIGUIENTE PASO: Evaluar resultados")
        print(f"   python3 evaluate_synthetic_experiments.py")
        print(f"\n✅ CRITERIO 1: 3 experimentos realizados ✓")
        print(f"⏳ CRITERIO 2: CER < 10% (pendiente evaluación)")
        print(f"⏳ CRITERIO 3: Seleccionar mejor modelo (pendiente evaluación)")
    else:
        print(f"\n⚠️  Solo {successful}/3 experimentos completados")
        print(f"   Revisa los logs en: logs/training/")

    print(f"\n{'='*80}\n")
