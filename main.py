"""
Sistema de Transcripción Asistida - Documentos del Siglo XVIII
Arquitectura CNN-LSTM con CTC Loss

Ticket: SP-2-T5 - Implementación de la arquitectura del modelo CNN-LSTM
Autor: Sergio Sanga
Fecha: 2024
"""

import sys
import argparse
from core.run_pipeline import ejecutar_sistema, entrenar_rapido

def main():
    """Punto de entrada principal"""
    
    parser = argparse.ArgumentParser(
        description='Sistema CNN-LSTM para Transcripción del Siglo XVIII',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:

  # Entrenamiento completo
  python main.py
  
  # Entrenamiento rápido (solo para probar)
  python main.py --quick
  
  # Personalizado
  python main.py --epochs 100 --batch-size 16
  
  # Limitar líneas por documento
  python main.py --max-lines 50
        """
    )
    
    parser.add_argument(
        '--epochs',
        type=int,
        default=50,
        help='Épocas de entrenamiento (default: 50)'
    )
    
    parser.add_argument(
        '--batch-size',
        type=int,
        default=8,
        help='Tamaño del batch (default: 8)'
    )
    
    parser.add_argument(
        '--max-lines',
        type=int,
        default=None,
        help='Máx. líneas por documento (default: sin límite)'
    )
    
    parser.add_argument(
        '--quick',
        action='store_true',
        help='Modo rápido: 5 épocas, 5 líneas/doc'
    )
    
    args = parser.parse_args()
    
    # Banner
    print("\n" + "=" * 70)
    print("  SISTEMA DE TRANSCRIPCIÓN - SIGLO XVIII")
    print("  Ticket SP-2-T5: CNN-LSTM con CTC Loss")
    print("=" * 70 + "\n")
    
    try:
        if args.quick:
            print("🚀 MODO RÁPIDO activado\n")
            entrenar_rapido(epochs=5, batch_size=4)
        else:
            print(f"📊 Configuración:")
            print(f"  - Épocas: {args.epochs}")
            print(f"  - Batch size: {args.batch_size}")
            if args.max_lines:
                print(f"  - Máx. líneas/doc: {args.max_lines}")
            print()
            
            ejecutar_sistema(
                batch_size=args.batch_size,
                epochs=args.epochs,
                max_lines_per_doc=args.max_lines
            )
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrumpido por el usuario")
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    print("\n✅ Proceso completado\n")


if __name__ == "__main__":
    main()