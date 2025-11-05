
# NO FORZAR CPU - Permitir GPU si está disponible
import tensorflow as tf
from tensorflow.keras import layers, models, backend as K
import numpy as np

def create_model(img_height=64, img_width=256, num_channels=1, num_classes=80, rnn_units=128, dropout_rate=0.2):
    """
    Arquitectura híbrida CNN-LSTM para HTR

    Args:
        img_height: Altura de la imagen
        img_width: Ancho de la imagen
        num_channels: Número de canales (1 para escala de grises)
        num_classes: Número de clases (alfabeto + blank)
        rnn_units: Unidades en capas LSTM
        dropout_rate: Tasa de dropout para regularización
    """
    # Input layers
    input_img = layers.Input(shape=(img_height, img_width, num_channels), name='input_image')
    labels = layers.Input(shape=(None,), dtype='int32', name='labels')
    input_length = layers.Input(shape=(1,), dtype='int32', name='input_length')
    label_length = layers.Input(shape=(1,), dtype='int32', name='label_length')

    # CNN - Extracción de características
    x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_img)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)
    x = layers.Dropout(dropout_rate)(x)

    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)
    x = layers.Dropout(dropout_rate)(x)

    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)
    x = layers.Dropout(dropout_rate)(x)

    # Preparar para RNN
    # Después de 3 MaxPooling(2,2): (batch, height/8, width/8, 128)
    # Reshape a (batch, width/8, height/8 * 128) para secuencia temporal
    shape = x.shape
    # Transponer para que width sea la dimensión temporal
    x = layers.Permute((2, 1, 3))(x)  # (batch, width/8, height/8, 128)
    new_shape = x.shape
    x = layers.Reshape(target_shape=(new_shape[1], new_shape[2] * new_shape[3]))(x)

    # LSTM
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True))(x)
    x = layers.Bidirectional(layers.LSTM(rnn_units, return_sequences=True))(x)

    # Output
    x = layers.Dense(num_classes, activation='softmax')(x)

    # CTC loss
    def ctc_lambda_func(args):
        y_pred, labels, input_length, label_length = args
        return K.ctc_batch_cost(labels, y_pred, input_length, label_length)

    loss_out = layers.Lambda(ctc_lambda_func, name='ctc_loss')([x, labels, input_length, label_length])

    model = models.Model(inputs=[input_img, labels, input_length, label_length], outputs=loss_out)

    # NO compilamos aquí - se compilará externamente con el optimizador configurado
    # Esto permite mayor flexibilidad en los experimentos

    return model