import tensorflow as tf
import os

# Función para guardar el modelo
def save_model(model, path="model/saved_model/model.keras"):
    """
    Guarda el modelo en formato .keras (nuevo formato recomendado)
    
    Args:
        model: Modelo de Keras para guardar
        path: Ruta donde guardar el modelo, debe terminar en .keras
    """
    # Crear el directorio si no existe
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    model.save(path)
    print(f"✅ Modelo guardado en {path}")

# Función para cargar el modelo
def load_model(path="model/saved_model/model.keras"):
    """
    Carga un modelo guardado
    
    Args:
        path: Ruta al modelo guardado
    Returns:
        El modelo cargado
    """
    model = tf.keras.models.load_model(path, compile=False)
    print(f"📂 Modelo cargado desde {path}")
    return model

# Ejecución directa para pruebas
if __name__ == "__main__":
    from model.cnn_lstm_ctc import model_train
    save_model(model_train)
    model = load_model()
