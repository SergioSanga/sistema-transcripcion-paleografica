"""
Interfaz de escritorio para sistema de transcripción paleográfica
Módulo de aplicación de escritorio con Tkinter
"""

__version__ = "1.0.0"
__author__ = "Sistema de Transcripción Paleográfica"

from .app_transcripcion import AplicacionTranscripcion
from .database.db_manager import DatabaseManager
from .utils.segmentador import SegmentadorLineas
from .utils.transcriptor import TranscriptorHTR

__all__ = [
    'AplicacionTranscripcion',
    'DatabaseManager',
    'SegmentadorLineas',
    'TranscriptorHTR'
]
