# APE 10 — Elección de coordinador con el algoritmo Bully

## Propósito

La práctica implementa una simulación local del algoritmo Bully. Cuando se
declara caído el coordinador, un proceso detecta la falla y los procesos activos
con identificadores mayores responden a la elección. El proceso activo con el
ID más alto termina anunciándose como nuevo coordinador.

## Archivos

- `Practica_Bully/Proceso.java`: representa un proceso y registra los mensajes
  enviados.
- `Practica_Bully/SimuladorBully.java`: ejecuta la elección, imprime los
  mensajes y compara escenarios de distintos tamaños.
- `APE10_Josue_Asanza.pdf`: informe, metodología y análisis de resultados.

## Requisitos

- JDK instalado para disponer de `javac` y `java`.
- No se usan bibliotecas Java externas.

## Compilar y ejecutar

Desde la raíz del repositorio:

```bash
cd APE10/Practica_Bully
javac Proceso.java SimuladorBully.java
java SimuladorBully
```

La simulación detallada usa 20 procesos: el coordinador `P20` falla y `P2`
inicia la elección. Después imprime un resumen y una tabla comparativa para
5, 10 y 20 procesos. Los mensajes `ELECTION`, `OK` y `COORDINATOR`, el nuevo
líder, el total de mensajes y el tiempo medido aparecen en la consola.

## Cómo interpretar el resultado

- El ID mayor que siga activo debe ser el nuevo coordinador.
- `ELECTION` solicita respuesta de procesos de ID superior.
- `OK` indica que existe un proceso superior activo que continuará la elección.
- `COORDINATOR` comunica el nuevo líder.
- El tiempo es una medición de la simulación local, no una garantía de latencia
  en una red real.
