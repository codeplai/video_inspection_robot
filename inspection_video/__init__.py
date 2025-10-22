"""
Inspection Video System
Sistema de captura y procesamiento de video para inspección con CNN
"""

__version__ = "0.1.0"

from .core.capture import VideoCapture
from .core.processor import FrameProcessor
from .core.system import InspectionVideoSystem

__all__ = [
    'VideoCapture',
    'FrameProcessor',
    'InspectionVideoSystem',
]
