import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # Forzar CPU

import tensorflow as tf
from tensorflow.keras import layers, models, backend as K

def ctc_loss_function(y_true, y_pred):
    """
    Función de pérdida CTC personalizada para el modelo híbrido CNN-LSTM
    Args:
        y_true: etiquetas verdaderas
        y_pred: predicciones del modelo
    Returns:
        pérdida CTC calculada
    """
    return y_pred

def create_model(img_height=64, img_width=256, num_channels=1, num_classes=80):
    """
    Crea el modelo híbrido CNN-LSTM.
    num_classes incluye el símbolo blank de CTC (por eso usamos num_classes-1 en las etiquetas)
    """
    # 1. Entrada
    input_img = layers.Input(shape=(img_height, img_width, num_channels), name='input_image')

    # 2. CNN - Extracción de características visuales
    # Agregar más capas convolucionales
    x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(input_img)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(32, (3, 3), activation='relu', padding='same')(x)  # Capa adicional
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 1))(x)
    x = layers.Dropout(0.2)(x)  # Regularización
    
    # Segundo bloque similar
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.Conv2D(64, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)
    x = layers.Dropout(0.2)(x)

    x = layers.Conv2D(128, (3, 3), activation='relu', padding='same')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(pool_size=(2, 2))(x)

    # 3. Preparación para LSTM
    shape = K.int_shape(x)
    x = layers.Reshape((shape[2], shape[1] * shape[3]))(x)

    # 4. LSTM - Procesamiento secuencial
    # LSTM mejorado
    x = layers.Bidirectional(
        layers.LSTM(512, return_sequences=True, 
                    dropout=0.25,
                    recurrent_dropout=0.25,
                    kernel_regularizer=tf.keras.regularizers.L2(0.01))
    )(x)
    x = layers.LayerNormalization()(x)  # Normalización adicional
    
    # 5. Capa de salida (incluye blank symbol)
    outputs = layers.Dense(num_classes, activation='softmax', name='dense')(x)

    # 6. Modelo base
    model = models.Model(inputs=input_img, outputs=outputs)

    # 7. Configuración CTC
    labels = layers.Input(name='labels', shape=(None,), dtype='float32')
    input_length = layers.Input(name='input_length', shape=(1,), dtype='int32')
    label_length = layers.Input(name='label_length', shape=(1,), dtype='int32')

    # Modificar el nombre de la capa Lambda para que coincida con la pérdida
    loss_out = layers.Lambda(
        lambda args: K.ctc_batch_cost(args[0], args[1], args[2], args[3]),
        name='ctc'  # Nombre cambiado a 'ctc'
    )([labels, outputs, input_length, label_length])

    # 8. Modelo de entrenamiento
    model_train = models.Model(
        inputs=[input_img, labels, input_length, label_length],
        outputs=loss_out
    )

    # 9. Compilación mejorada
    optimizer = tf.keras.optimizers.Adam(
        learning_rate=0.001,
        beta_1=0.9,
        beta_2=0.999,
        amsgrad=True
    )
    
    # Compilar modelo con función de pérdida nombrada
    model_train.compile(
        optimizer='adam',
        loss={'ctc': ctc_loss_function}
    )
    
    return model, model_train

# Crear y compilar el modelo
model, model_train = create_model()
print("✅ Modelo CNN-LSTM con CTC compilado correctamente y listo para entrenamiento.")