import tensorflow as tf
import os

# Función para guardar el modelo
def save_model(model, filepath):
    """
    Guarda el modelo CNN-LSTM
    """
    print("💾 Guardando modelo CNN-LSTM...")
    model.save(filepath)
    print(f"✅ Modelo guardado en: {filepath}")

# Función para cargar el modelo
def load_model(filepath):
    """
    Carga el modelo CNN-LSTM
    """
    print("🔄 Cargando modelo CNN-LSTM...")
    model = tf.keras.models.load_model(filepath)
    print("✅ Modelo cargado exitosamente")
    return model

# Ejecución directa para pruebas
if __name__ == "__main__":
    from model.cnn_lstm_ctc import model_train
    save_model(model_train)
    model = load_model()
