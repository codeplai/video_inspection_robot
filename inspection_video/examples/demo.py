import cv2
import logging

from inspection_video import InspectionVideoSystem

# Configurar logging
logging.basicConfig(level=logging.INFO)


def main():
    """
    Ejemplo de uso del sistema de inspección de video
    """
    # Crear sistema de inspección
    system = InspectionVideoSystem(
        camera_id=0,
        target_size=(224, 224),
        queue_size=5
    )

    try:
        # Iniciar sistema
        system.start()

        print("\n🎥 Sistema de inspección de video iniciado")
        print("Presiona 'q' para salir\n")

        # Simulación: procesamiento CNN
        cnn_frame_count = 0

        # Loop principal
        while True:
            # Obtener frame para CNN
            frame_data = system.get_frame_for_cnn(timeout=0.1)

            if frame_data:
                cnn_frame_count += 1

                # AQUÍ IRÍA LA INFERENCIA DE CNN
                # Ejemplo: result = cnn_model.predict(frame_data['frame'])

                # Visualización del frame original
                display_frame = frame_data['original'].copy()

                # Añadir información en pantalla
                stats = system.get_stats()
                info_text = [
                    f"FPS: {stats['capture']['fps_actual']:.1f}",
                    f"Frame ID: {frame_data['frame_id']}",
                    f"Cola: {stats['queue_size']}/{5}",
                    f"Descartados: {stats['frames_dropped']}",
                    f"Proceso: {stats['processing_time_ms']:.1f}ms",
                    f"CNN Procesados: {cnn_frame_count}"
                ]

                y_offset = 30
                for text in info_text:
                    cv2.putText(display_frame, text, (10, y_offset),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    y_offset += 25

                # Mostrar
                cv2.imshow('Inspeccion de Linea - Video Stream', display_frame)

                # Log cada 30 frames
                if cnn_frame_count % 30 == 0:
                    print(f"📊 CNN procesando frame #{frame_data['frame_id']} "
                          f"| Drop rate: {stats['drop_rate']:.1%}")

            # Salir con 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("\n\n⏹ Deteniendo sistema...")

    finally:
        # Detener sistema y limpiar
        system.stop()
        cv2.destroyAllWindows()

        # Mostrar estadísticas finales
        final_stats = system.get_stats()
        print("\n📊 Estadísticas finales:")
        print(f"  Frames capturados: {final_stats['capture']['frame_count']}")
        print(f"  Frames encolados: {final_stats['frames_queued']}")
        print(f"  Frames descartados: {final_stats['frames_dropped']}")
        print(f"  Tasa de descarte: {final_stats['drop_rate']:.1%}")
        print(f"  FPS promedio: {final_stats['capture']['fps_actual']:.1f}")
        print("\n✓ Sistema detenido correctamente")


if __name__ == "__main__":
    main()
