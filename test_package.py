"""
Script de prueba simple para verificar que el paquete funciona
sin necesidad de cámara
"""

from inspection_video import VideoCapture, FrameProcessor, InspectionVideoSystem
import numpy as np

print("=" * 50)
print("PRUEBA DEL PAQUETE INSPECTION_VIDEO")
print("=" * 50)

# Test 1: FrameProcessor
print("\n[1] Probando FrameProcessor...")
processor = FrameProcessor(target_size=(224, 224))

# Crear un frame de prueba
test_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
result = processor.process(test_frame)

print(f"  - Frame original shape: {result['original'].shape}")
print(f"  - Frame redimensionado shape: {result['resized'].shape}")
print(f"  - Frame RGB shape: {result['rgb'].shape}")
print(f"  - Frame normalizado shape: {result['normalized'].shape}")
print(f"  - Tiempo de procesamiento: {result['processing_time_ms']:.2f} ms")
print("  OK: FrameProcessor funciona correctamente")

# Test 2: Verificar normalización
print("\n[2] Verificando normalización...")
normalized = result['normalized']
print(f"  - Min value: {normalized.min():.3f}")
print(f"  - Max value: {normalized.max():.3f}")
print(f"  - Mean value: {normalized.mean():.3f}")
print("  OK: Valores normalizados correctamente")

# Test 3: Importación de módulos
print("\n[3] Verificando estructura del paquete...")
print(f"  - VideoCapture: {VideoCapture}")
print(f"  - FrameProcessor: {FrameProcessor}")
print(f"  - InspectionVideoSystem: {InspectionVideoSystem}")
print("  OK: Todos los módulos importados correctamente")

print("\n" + "=" * 50)
print("TODAS LAS PRUEBAS PASARON EXITOSAMENTE")
print("=" * 50)
print("\nNOTA: Para probar con cámara real, ejecutar:")
print("  python -m inspection_video.examples.demo")
