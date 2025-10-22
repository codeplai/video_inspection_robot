import cv2
import numpy as np
from threading import Thread, Lock
import time
import logging

logger = logging.getLogger(__name__)


class VideoCapture:
    """
    Capturador de video optimizado con threading.
    Versión simplificada para un solo consumidor (CNN).
    """

    def __init__(self, src=0):
        """
        Args:
            src: ID de cámara o ruta de video (0 = cámara por defecto)
        """
        self.src = src
        self.cap = cv2.VideoCapture(src)

        # Configuración optimizada para Raspberry Pi
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimizar latencia

        # Verificar que se abrió correctamente
        if not self.cap.isOpened():
            raise RuntimeError(f"No se pudo abrir la fuente de video: {src}")

        # Frame actual y sincronización
        self.current_frame = None
        self.current_timestamp = None
        self.lock = Lock()

        # Control de threading
        self.running = False
        self.thread = None

        # Estadísticas
        self.frame_count = 0
        self.fps_actual = 0
        self.last_fps_time = time.time()

        # Obtener información de video
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.fps = int(self.cap.get(cv2.CAP_PROP_FPS))

        logger.info(f"✓ Cámara inicializada: {self.width}x{self.height} @ {self.fps}fps")

    def start(self):
        """Inicia el thread de captura"""
        if self.running:
            logger.warning("El capturador ya está en ejecución")
            return self

        self.running = True
        self.thread = Thread(target=self._capture_loop, daemon=True)
        self.thread.start()
        logger.info("✓ Thread de captura iniciado")
        return self

    def _capture_loop(self):
        """Loop de captura en thread separado"""
        while self.running:
            ret, frame = self.cap.read()

            if not ret:
                logger.error("Error al capturar frame")
                time.sleep(0.1)
                continue

            # Actualizar frame actual con lock
            with self.lock:
                self.current_frame = frame
                self.current_timestamp = time.time()

            self.frame_count += 1

            # Calcular FPS real
            if self.frame_count % 30 == 0:
                current_time = time.time()
                elapsed = current_time - self.last_fps_time
                self.fps_actual = 30 / elapsed
                self.last_fps_time = current_time

    def read(self):
        """
        Lee el frame más reciente
        Returns:
            (ret, frame, timestamp)
        """
        with self.lock:
            if self.current_frame is not None:
                return True, self.current_frame.copy(), self.current_timestamp
            else:
                return False, None, None

    def get_stats(self):
        """Obtiene estadísticas de captura"""
        return {
            'frame_count': self.frame_count,
            'fps_actual': self.fps_actual,
            'resolution': f"{self.width}x{self.height}"
        }

    def stop(self):
        """Detiene la captura y libera recursos"""
        self.running = False

        if self.thread is not None:
            self.thread.join(timeout=2.0)

        self.cap.release()
        logger.info("✓ Captura detenida y recursos liberados")

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
