# APE 7 — Análisis comparativo de algoritmos de sincronización

## Propósito

Esta actividad de investigación compara mecanismos y algoritmos que coordinan
procesos e hilos y protegen recursos compartidos. El informe revisa sus
propiedades, costos y escenarios de uso.

## Contenido de la entrega

- [U2_APE7.docx.pdf](U2_APE7.docx.pdf): informe de la práctica.
- Análisis de los algoritmos clásicos de Peterson y Dekker.
- Comparación de mutex, semáforos, monitores y spinlocks.
- Discusión de espera activa frente a espera bloqueante y de sincronización
  distribuida, incluido el algoritmo de Lamport.
- Preguntas de control y referencias bibliográficas.

## Conceptos que se comparan

- **Condición de carrera:** resultado dependiente del orden de accesos
  concurrentes a datos compartidos.
- **Sección crítica:** código que accede a un recurso que debe protegerse.
- **Mutex y semáforo:** exclusión mutua de un recurso frente a control de una
  cantidad limitada de accesos o recursos.
- **Monitor:** estructura que agrupa estado compartido, exclusión mutua y
  coordinación mediante condiciones.
- **Spinlock:** espera activa que puede consumir CPU mientras el candado está
  ocupado.
- **Lamport:** uso de marcas de tiempo lógicas y mensajes para ordenar
  solicitudes en un entorno distribuido.

