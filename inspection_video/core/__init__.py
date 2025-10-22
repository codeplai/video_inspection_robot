"""
Core modules for inspection video system
"""

from .capture import VideoCapture
from .processor import FrameProcessor
from .system import InspectionVideoSystem

__all__ = [
    'VideoCapture',
    'FrameProcessor',
    'InspectionVideoSystem',
]
