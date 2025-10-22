import cv2
import numpy as np
import time


class FrameProcessor:
    """
    Procesador de frames con pipeline para CNN
    """

    def __init__(self, target_size=(224, 224)):
        self.target_size = target_size
        self.processing_time_ms = 0

    def process(self, frame):
        """
        Procesa un frame para CNN

        Args:
            frame: numpy array (BGR)

        Returns:
            dict con frame procesado y metadatos
        """
        start_time = time.time()

        # 1. Redimensionar para CNN
        resized = cv2.resize(frame, self.target_size,
                           interpolation=cv2.INTER_LINEAR)

        # 2. Conversión de color BGR → RGB
        rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)

        # 3. Normalización para CNN (ImageNet)
        normalized = rgb.astype(np.float32) / 255.0
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        normalized = (normalized - mean) / std

        self.processing_time_ms = (time.time() - start_time) * 1000

        return {
            'original': frame,
            'resized': resized,
            'rgb': rgb,
            'normalized': normalized,
            'processing_time_ms': self.processing_time_ms
        }
