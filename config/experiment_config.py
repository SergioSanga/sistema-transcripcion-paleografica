"""
Configuraciones de experimentos para optimización del modelo (Ticket SP-2-T8)
Define diferentes combinaciones de hiperparámetros para evaluar
"""

class ExperimentConfig:
    """
    Define múltiples configuraciones de experimentos para encontrar
    los mejores hiperparámetros del modelo CNN-LSTM-CTC
    """

    # Configuración base compartida
    # ACTUALIZADO: IMG_WIDTH=512 para soportar transcripciones más largas (hasta 60 chars)
    BASE_CONFIG = {
        'img_height': 64,
        'img_width': 512,  # Aumentado de 256 a 512 (64 timesteps en lugar de 32)
        'num_channels': 1,
        'train_split': 0.8,
        'val_split': 0.2,
        'early_stopping_patience': 10,
        'reduce_lr_patience': 5,
        'reduce_lr_factor': 0.5,
    }

    # Experimento 1: Configuración conservadora (learning rate bajo, batch pequeño)
    EXPERIMENT_1 = {
        'name': 'exp1_conservative',
        'description': 'Learning rate bajo (0.0005), batch pequeño (16), dropout moderado',
        'learning_rate': 0.0005,
        'batch_size': 16,
        'epochs': 50,
        'rnn_units': 128,
        'dropout_rate': 0.2,
        'optimizer': 'adam',
    }

    # Experimento 2: Configuración balanceada (valores medios)
    EXPERIMENT_2 = {
        'name': 'exp2_balanced',
        'description': 'Learning rate medio (0.001), batch medio (32), dropout bajo',
        'learning_rate': 0.001,
        'batch_size': 32,
        'epochs': 50,
        'rnn_units': 128,
        'dropout_rate': 0.15,
        'optimizer': 'adam',
    }

    # Experimento 3: Configuración agresiva (learning rate adaptativo, batch grande, RNN grande)
    EXPERIMENT_3 = {
        'name': 'exp3_aggressive',
        'description': 'Learning rate alto inicial (0.002), batch grande (64), RNN units alto (256)',
        'learning_rate': 0.002,
        'batch_size': 64,
        'epochs': 50,
        'rnn_units': 256,
        'dropout_rate': 0.25,
        'optimizer': 'adam',
    }

    # Experimento 4 (opcional): Configuración optimizada con RMSprop
    EXPERIMENT_4 = {
        'name': 'exp4_rmsprop',
        'description': 'Optimizer RMSprop, learning rate 0.0008, dropout alto',
        'learning_rate': 0.0008,
        'batch_size': 32,
        'epochs': 50,
        'rnn_units': 128,
        'dropout_rate': 0.3,
        'optimizer': 'rmsprop',
    }

    @staticmethod
    def get_all_experiments():
        """Retorna lista de todos los experimentos"""
        return [
            ExperimentConfig.EXPERIMENT_1,
            ExperimentConfig.EXPERIMENT_2,
            ExperimentConfig.EXPERIMENT_3,
            ExperimentConfig.EXPERIMENT_4,
        ]

    @staticmethod
    def get_experiment_by_name(name):
        """Obtiene configuración de experimento por nombre"""
        experiments = ExperimentConfig.get_all_experiments()
        for exp in experiments:
            if exp['name'] == name:
                return exp
        return None

    @staticmethod
    def merge_with_base(experiment_config):
        """Combina configuración de experimento con configuración base"""
        merged = ExperimentConfig.BASE_CONFIG.copy()
        merged.update(experiment_config)
        return merged
