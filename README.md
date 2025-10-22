# Inspection Video System

Sistema de captura y procesamiento de video optimizado para inspección con CNN en tiempo real.

## Características

- **Captura de video con threading**: Captura continua de frames en un thread separado para minimizar latencia
- **Procesamiento optimizado**: Pipeline de procesamiento de frames para CNNs (redimensionado, normalización ImageNet)
- **Sistema de colas**: Gestión eficiente de frames con cola para procesamiento CNN
- **Estadísticas en tiempo real**: Monitoreo de FPS, frames procesados, y tasa de descarte
- **Context managers**: Uso sencillo con `with` statement para manejo automático de recursos

## Instalación

### Desde el código fuente

```bash
# Clonar el repositorio
git clone https://github.com/yourusername/inspection-video.git
cd inspection-video

# Instalar el paquete
pip install -e .
```

### Instalación con pip

```bash
pip install -r requirements.txt
pip install -e .
```

## Uso Rápido

```python
from inspection_video import InspectionVideoSystem
import cv2

# Crear e iniciar el sistema
system = InspectionVideoSystem(
    camera_id=0,           # ID de la cámara
    target_size=(224, 224), # Tamaño para CNN
    queue_size=5            # Tamaño de cola
)

system.start()

try:
    while True:
        # Obtener frame procesado para CNN
        frame_data = system.get_frame_for_cnn(timeout=0.1)

        if frame_data:
            # frame_data['frame'] está listo para CNN
            # frame_data['original'] es el frame original

            # Aquí va tu modelo CNN
            # prediction = model.predict(frame_data['frame'])

            # Mostrar frame
            cv2.imshow('Video', frame_data['original'])

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    system.stop()
    cv2.destroyAllWindows()
```

## Uso con Context Manager

```python
from inspection_video import InspectionVideoSystem

with InspectionVideoSystem(camera_id=0) as system:
    while True:
        frame_data = system.get_frame_for_cnn()
        if frame_data:
            # Procesar con CNN
            pass
```

## Estructura del Paquete

```
inspection_video/
├── __init__.py
├── core/
│   ├── __init__.py
│   ├── capture.py      # VideoCapture class
│   ├── processor.py    # FrameProcessor class
│   └── system.py       # InspectionVideoSystem class
├── utils/
│   └── __init__.py
└── examples/
    ├── __init__.py
    └── demo.py         # Script de ejemplo
```

## Componentes Principales

### VideoCapture

Captura de video con threading para minimizar latencia.

```python
from inspection_video import VideoCapture

capture = VideoCapture(src=0)
capture.start()

ret, frame, timestamp = capture.read()
stats = capture.get_stats()

capture.stop()
```

### FrameProcessor

Procesamiento de frames para CNNs (normalización ImageNet).

```python
from inspection_video import FrameProcessor

processor = FrameProcessor(target_size=(224, 224))
processed = processor.process(frame)

# processed contiene:
# - 'normalized': frame normalizado para CNN
# - 'rgb': frame en RGB
# - 'original': frame original
```

### InspectionVideoSystem

Sistema completo que integra captura, procesamiento y cola.

```python
from inspection_video import InspectionVideoSystem

system = InspectionVideoSystem(camera_id=0)
system.start()

frame_data = system.get_frame_for_cnn()
stats = system.get_stats()

system.stop()
```

## Ejemplo Completo

Ver `inspection_video/examples/demo.py` para un ejemplo completo con visualización.

```bash
python -m inspection_video.examples.demo
```

## Estadísticas

El sistema proporciona estadísticas en tiempo real:

```python
stats = system.get_stats()
print(stats)
# {
#     'capture': {'frame_count': 1500, 'fps_actual': 29.8, 'resolution': '640x480'},
#     'frames_queued': 1450,
#     'frames_dropped': 50,
#     'queue_size': 3,
#     'drop_rate': 0.033,
#     'processing_time_ms': 5.2
# }
```

## Requisitos

- Python >= 3.7
- OpenCV >= 4.5.0
- NumPy >= 1.19.0

## Optimizaciones para Raspberry Pi

El sistema está optimizado para Raspberry Pi:
- Resolución configurada a 640x480
- FPS objetivo de 30
- Buffer mínimo (buffersize=1) para reducir latencia
- Threading para captura continua
- Cola con descarte de frames para mantener flujo

## Licencia

MIT License

## Autor

Your Name - your.email@example.com
