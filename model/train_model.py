import numpy as np
import tensorflow as tf
from model.cnn_lstm_ctc import model_train
from tensorflow.keras import callbacks

# Parámetros de entrenamiento
batch_size = 4
epochs = 10
img_width = 256
img_height = 64
num_channels = 1
max_label_length = 32

# Simulación de datos de entrenamiento
def generate_dummy_data(batch_size):
    # Imágenes aleatorias
    images = np.random.rand(batch_size, img_width, img_height, num_channels).astype(np.float32)

    # Etiquetas aleatorias (secuencias de enteros)
    labels = np.random.randint(1, 79, size=(batch_size, max_label_length)).astype(np.float32)

    # Longitudes de entrada y etiquetas
    input_length = np.ones((batch_size, 1)) * (img_width // 4)
    label_length = np.ones((batch_size, 1)) * max_label_length

    # Salida ficticia para la pérdida CTC
    outputs = np.zeros((batch_size, 1))

    return [images, labels, input_length, label_length], outputs

# Entrenamiento del modelo
def train_model(model, train_data, val_data, epochs=50, batch_size=32):
    """
    Entrena el modelo CNN-LSTM
    """
    # Callbacks
    early_stopping = callbacks.EarlyStopping(
        monitor='val_loss',
        patience=5,
        restore_best_weights=True
    )
    
    model_checkpoint = callbacks.ModelCheckpoint(
        'model/checkpoints/best_model.keras',
        monitor='val_loss',
        save_best_only=True
    )
    
    # Entrenamiento
    history = model.fit(
        x=train_data[0],
        y=train_data[1],
        validation_data=val_data,
        epochs=epochs,
        batch_size=batch_size,
        callbacks=[early_stopping, model_checkpoint]
    )
    
    return history

for epoch in range(epochs):
    x, y = generate_dummy_data(batch_size)
    try:
        loss = model_train.train_on_batch(x, y)
        print(f"Época {epoch + 1}/{epochs} - Pérdida: {loss:.4f}")
    except Exception as e:
        print(f"⚠️ Error en la época {epoch + 1}: {e}")

print("✅ Entrenamiento simulado completado. Puedes reemplazar los datos por tu corpus real.")
