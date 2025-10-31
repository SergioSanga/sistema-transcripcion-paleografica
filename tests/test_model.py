import os
import numpy as np
from PIL import Image
from model.cnn_lstm_ctc import create_model
import unittest

class TestCNNLSTMModel(unittest.TestCase):
    """Tests para la arquitectura CNN-LSTM con dataset OHG"""
    
    def setUp(self):
        """Preparación para los tests"""
        self.model, self.model_train = create_model()
        self.ohg_path = 'data/ohg_dataset/OHG'
    
    def test_model_architecture(self):
        """Verifica la arquitectura CNN-LSTM"""
        # Verificar CNN
        cnn_layers = [l for l in self.model.layers if 'conv2d' in l.name]
        self.assertGreater(len(cnn_layers), 0, "No se encontraron capas CNN")
        
        # Verificar LSTM
        lstm_layers = [l for l in self.model.layers if 'lstm' in l.name]
        self.assertGreater(len(lstm_layers), 0, "No se encontraron capas LSTM")
    
    def test_ohg_compatibility(self):
        """Verifica compatibilidad con dataset OHG"""
        test_input = np.random.rand(1, 64, 256, 1)
        prediction = self.model.predict(test_input, verbose=0)
        self.assertIsNotNone(prediction)

if __name__ == '__main__':
    unittest.main(verbosity=2)