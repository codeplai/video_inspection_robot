from queue import Queue, Full, Empty
from threading import Thread
import time
import logging

from .capture import VideoCapture
from .processor import FrameProcessor

logger = logging.getLogger(__name__)


class InspectionVideoSystem:
    """
    Sistema simplificado de video para inspección con CNN.
    Optimizado para un solo consumidor.
    """

    def __init__(self, camera_id=0, target_size=(224, 224), queue_size=5):
        """
        Args:
            camera_id: ID de la cámara
            target_size: Tamaño objetivo para CNN
            queue_size: Tamaño de cola para procesamiento CNN
        """
        self.camera_id = camera_id
        self.target_size = target_size

        # Componentes
        self.capture = VideoCapture(src=camera_id)
        self.processor = FrameProcessor(target_size=target_size)

        # Cola para CNN (un solo consumidor)
        self.frame_queue = Queue(maxsize=queue_size)

        # Control de distribución
        self.running = False
        self.distribution_thread = None

        # Estadísticas
        self.frames_queued = 0
        self.frames_dropped = 0

        logger.info("✓ Sistema de inspección creado")

    def start(self):
        """Inicia el sistema completo"""
        self.capture.start()

        # Iniciar thread de distribución
        self.running = True
        self.distribution_thread = Thread(target=self._distribution_loop, daemon=True)
        self.distribution_thread.start()

        logger.info("✓ Sistema de inspección iniciado")
        return self

    def _distribution_loop(self):
        """Loop que distribuye frames procesados a la cola de CNN"""
        while self.running:
            ret, frame, timestamp = self.capture.read()

            if not ret or frame is None:
                time.sleep(0.01)
                continue

            # Procesar frame
            processed = self.processor.process(frame)

            # Preparar datos para CNN
            frame_data = {
                'frame': processed['normalized'],  # Frame listo para CNN
                'original': processed['original'],  # Frame original para visualización
                'timestamp': timestamp,
                'frame_id': self.frames_queued + self.frames_dropped
            }

            # Intentar poner en cola sin bloquear
            try:
                self.frame_queue.put_nowait(frame_data)
                self.frames_queued += 1
            except Full:
                # Si la cola está llena, descartar frame
                self.frames_dropped += 1

            # Pequeña pausa para no saturar CPU
            time.sleep(0.001)

    def get_frame_for_cnn(self, timeout=0.1):
        """
        Obtiene el siguiente frame para procesamiento CNN

        Args:
            timeout: Tiempo de espera en segundos

        Returns:
            dict con frame y metadatos, o None si no hay disponible
        """
        try:
            return self.frame_queue.get(timeout=timeout)
        except Empty:
            return None

    def get_latest_frame(self):
        """Obtiene el frame más reciente directamente (sin procesar)"""
        ret, frame, timestamp = self.capture.read()
        if ret:
            return {
                'frame': frame,
                'timestamp': timestamp
            }
        return None

    def get_stats(self):
        """Obtiene estadísticas completas del sistema"""
        capture_stats = self.capture.get_stats()

        return {
            'capture': capture_stats,
            'frames_queued': self.frames_queued,
            'frames_dropped': self.frames_dropped,
            'queue_size': self.frame_queue.qsize(),
            'drop_rate': self.frames_dropped / max(self.frames_queued + self.frames_dropped, 1),
            'processing_time_ms': self.processor.processing_time_ms
        }

    def stop(self):
        """Detiene el sistema completo"""
        self.running = False

        if self.distribution_thread is not None:
            self.distribution_thread.join(timeout=2.0)

        self.capture.stop()
        logger.info("✓ Sistema de inspección detenido")

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
