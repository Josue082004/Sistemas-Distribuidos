# APE 8 — Sincronización de relojes distribuidos

## Objetivo y alcance

Implementar y comparar los algoritmos de Cristian y Berkeley para relojes
físicos simulados, y los relojes lógicos de Lamport y vectores de tiempo.
La práctica utiliza cinco contenedores Docker en una misma computadora y
permite analizar los mensajes de red con Wireshark.

Los desfases se aplican a **relojes simulados**: no se cambia la hora real
del sistema. Los nodos intercambian mensajes JSON mediante UDP en el puerto
5000 y muestran gráficas en la terminal.

| Algoritmo | Qué se observa |
|---|---|
| Cristian | Consulta al coordinador, RTT de aplicación y ajuste del reloj simulado. |
| Berkeley | Consulta de relojes, estimación de desfases y distribución de ajustes. |
| Lamport | Contadores lógicos de envío y recepción. |
| Vectores de tiempo | Orden causal y detección de eventos concurrentes. |

## Requisitos

- Docker y Docker Compose.
- Wireshark para abrir y analizar las capturas.
- `tcpdump` y permisos para capturar paquetes si se usa el script de captura.
- Python 3 para analizar RTT y ejecutar las pruebas en el equipo anfitrión.

Los comandos siguientes se ejecutan en Linux desde la raíz del repositorio.
En cada terminal entra en `APE8` y define esta función para usar el mismo
proyecto de Compose:

```bash
cd APE8
dc() { docker compose -p ape8 "$@"; }
```

Si aparece `compose build requires buildx 0.17.0 or later` y está instalado
el Compose de Debian que se encuentra en esa ruta, utiliza en su lugar:

```bash
dc() { /usr/libexec/docker/cli-plugins/docker-compose -p ape8 "$@"; }
```

La función `dc` solo existe en la terminal donde se define. Mantén la misma
opción de Compose en las terminales utilizadas para esta práctica.

## 1. Crear los nodos sin iniciarlos

En la primera terminal, elige **uno** de los cuatro algoritmos:

```bash
export ALGORITMO=cristian
# Alternativas: berkeley, lamport o vectores
dc create --build
```

Se crean la red y los cinco contenedores, pero todavía no se inicia el
intercambio. Esto permite capturar también los primeros mensajes.

## 2. Iniciar la captura

En esa misma terminal, obtén la interfaz bridge de la red de Docker y comienza
la captura:

```bash
INTERFAZ="br-$(docker network inspect -f '{{.Id}}' ape8_default | cut -c1-12)"
echo "$INTERFAZ"
bash scripts/capture_alg.sh "$INTERFAZ" "$ALGORITMO" "captures/${ALGORITMO}_nueva.pcap"
```

El script no sobrescribe archivos existentes. Si el nombre elegido ya existe,
indica otro como tercer argumento, por ejemplo `captures/cristian_2.pcap`.
Detén la captura con **Ctrl+C** cuando hayas recogido la evidencia.

El script utiliza `sudo -A` y necesita un mecanismo de solicitud de contraseña
configurado. Si aparece el error de que no hay un programa `askpass`, puedes
configurar uno disponible en el equipo. Si no está disponible, abre
Wireshark con permisos de captura, selecciona la interfaz mostrada por
`echo "$INTERFAZ"` y utiliza el filtro de captura `udp port 5000`. Inicia
la captura antes del siguiente paso y después guárdala en formato **pcap**,
no pcapng, para usar el analizador incluido.

## 3. Arrancar y observar los nodos

En una segunda terminal, desde `APE8`, define de nuevo `dc` como se indicó en
los requisitos. Después:

```bash
dc start
dc ps
dc logs -f
```

Cada nodo muestra mensajes y una gráfica de texto que se actualiza cada cinco
segundos. En Cristian y Berkeley representa el desfase del reloj simulado
respecto del reloj del anfitrión; en Lamport representa el contador y en
vectores la suma de sus componentes. Los símbolos muestran la magnitud
normalizada respecto a `escala`; el valor numérico conserva el signo.
**Ctrl+C** deja de mostrar los logs, pero no detiene los contenedores.

## 4. Probar la caída de un nodo

Desde otra terminal en `APE8`, tras definir `dc`, detén el coordinador:

```bash
dc stop nodo1
dc logs -f nodo2 nodo3
```

Después de aproximadamente cuatro segundos sin mensajes, los nodos restantes
eligen el ID activo más pequeño, normalmente `nodo2`, y continúan mostrando
gráficas y actividad. Puedes recuperar el nodo detenido con:

```bash
dc start nodo1
```

Al volver a detectarlo, los nodos pueden elegirlo otra vez como coordinador.
La elección por ausencia de mensajes es una **simulación educativa**: una
partición o un retraso prolongado puede hacer que distintos nodos elijan
coordinadores diferentes. No garantiza consenso ni tolerancia bizantina.

## 5. Analizar en Wireshark

Por ejemplo, para abrir la captura existente de Cristian:

```bash
wireshark captures/cristian.pcap
```

En la barra de filtros **dentro de Wireshark**, aplica `udp.port == 5000`.
Los mensajes incluyen `alg`, `type` y `src`; selecciona un paquete y consulta
sus datos o usa **Follow → UDP Stream**. Los filtros de la tabla se escriben
en Wireshark, no en la terminal.

Filtros útiles para los intercambios, además de `udp.port == 5000`:

| Algoritmo | Filtro de visualización |
|---|---|
| Cristian | `frame contains "TIME_REQ" \|\| frame contains "TIME_RESP"` |
| Berkeley | `frame contains "POLL_TIME" \|\| frame contains "TIME_REPORT" \|\| frame contains "ADJUST"` |
| Lamport | `frame contains "LAMPORT"` |
| Vectores | `frame contains "VECTOR"` |

- En Cristian, empareja solicitud y respuesta por IP del cliente y `seq`.
  Para estimar el RTT completo desde los paquetes, captura tanto la salida de
  la solicitud como la llegada de la respuesta en la interfaz **del cliente**.
  Compara ese intervalo con el `RTT` del registro del mismo cliente y la misma
  ejecución; los instantes de captura y procesamiento no son idénticos.
  El `ajuste` también depende del desfase del reloj, por lo que no equivale
  al RTT. Cristian supone un retraso similar de ida y vuelta.
- En Berkeley, revisa solicitud, respuesta y ajuste. El coordinador estima el
  desfase de cada respuesta con la mitad de su RTT antes de promediarlos.
- En Lamport, compara `ts` del envío con el contador mostrado al recibirlo.
- En vectores, los nodos 1 y 2 envían sus eventos iniciales a nodo 3. Compara
  sus vectores y busca `CONCURRENT` en los logs de nodo 3. La concurrencia es
  lógica aunque Wireshark muestre que un paquete llegó antes que el otro.

En **Statistics → I/O Graphs** puedes graficar la cantidad de paquetes por
intervalo con los filtros anteriores. Esa gráfica es de tráfico, **no de
RTT**.

El analizador siguiente resta los timestamps de captura de cada pareja de
solicitud y respuesta de Cristian:

Para obtener una captura desde el lado del cliente en Docker Engine para
Linux, con Cristian y `nodo2` ya en ejecución, identifica su interfaz virtual
en el anfitrión:

```bash
IFINDEX=$(dc exec -T nodo2 cat /sys/class/net/eth0/iflink)
IFACE_CLIENTE=$(ip -o link show | awk -F': ' -v idx="$IFINDEX" '$1 == idx {split($2, a, "@"); print a[1]}')
echo "$IFACE_CLIENTE"
```

Selecciona esa interfaz en Wireshark, captura con el filtro `udp port 5000`
durante al menos 20 segundos y guarda el resultado como
`captures/cristian_cliente.pcap` en formato pcap. Si `echo` no muestra una
interfaz o no tienes permisos de captura, resuelve ese problema antes de
continuar. Este método depende de la red bridge de Docker Engine en Linux;
puede no aplicarse a Docker Desktop u otras configuraciones.

Después ejecuta:

```bash
python3 scripts/pcap_rtt.py captures/cristian_cliente.pcap
```

Sustituye el nombre por el de una captura **tomada desde el cliente**. El
analizador acepta pcap Ethernet con IPv4/UDP y dibuja los intervalos en
milisegundos. Una solicitud sin respuesta no produce una muestra. Para
registrar la gráfica en un archivo de texto:

```bash
python3 scripts/pcap_rtt.py captures/cristian_cliente.pcap > captures/rtt_cristian.txt
```

**Limitación de la evidencia incluida:** `captures/cristian.pcap` se capturó
desde el coordinador. La diferencia entre solicitud recibida y respuesta
enviada allí no es el RTT completo del cliente, aunque el analizador la
etiquete como RTT. No la uses como medición de ida y vuelta completa.

## 6. Comparar TCP y UDP

El experimento adicional usa el loopback del anfitrión, no la red bridge.
En una terminal inicia la captura con un nombre nuevo:

```bash
CAPTURA="captures/tcp_udp_$(date +%Y%m%d_%H%M%S).pcap"
sudo -A tcpdump -i lo -s 0 -U -Z "$(id -un)" -w "$CAPTURA" 'udp port 5102 or tcp port 5103'
```

En otra terminal, desde `APE8`, ejecuta:

```bash
python3 scripts/compare_udp_tcp.py
```

Detén `tcpdump` con **Ctrl+C** y abre la captura en Wireshark. El programa
informa media, percentil 95 y máximo. Cada muestra TCP incluye la creación de
una conexión nueva, mientras UDP reutiliza un socket: tenlo en cuenta al
interpretar la comparación. Como alternativa a `tcpdump`, captura en Wireshark
la interfaz `lo` con el mismo filtro.

## 7. Cambiar de algoritmo o terminar

Detén la captura antes de cambiar de algoritmo. Después, en una terminal que
tenga definida la función `dc`:

```bash
dc down
export ALGORITMO=berkeley
dc create --build
```

Repite desde el paso 2. Haz lo mismo con `lamport` y `vectores`. Al terminar:

```bash
dc down
```

Esto elimina los contenedores y la red de este proyecto; no borra los archivos
de `captures/`. Los programas independientes `src/cristian.py` y
`src/berkeley.py` son versiones anteriores; el flujo descrito aquí utiliza
`src/runner_alg.py`.

## Evidencias incluidas

En [captures/](captures/) se encuentran las capturas de red de los cuatro
algoritmos y una comparación adicional de TCP y UDP. Las capturas de cada
algoritmo se tomaron desde un nodo de la simulación; no son una vista completa
de todos los enlaces. Los resultados de la comparación TCP/UDP están en
[comparacion_tcp_udp.txt](captures/comparacion_tcp_udp.txt).
Los archivos de terminal y las capturas de Wireshark de ejecuciones distintas
no deben compararse como si fueran la misma medición.

## Pruebas y entrega

```bash
python3 -m unittest discover -s tests -v
```

Para el informe, conserva las cuatro capturas reales, las gráficas y los logs;
documenta la metodología con Docker, la prueba de caída, la comparación de los
cuatro algoritmos y el impacto de la latencia. Completa con las preguntas de
control, conclusiones, bibliografía y video solicitados en la guía. No se
simula latencia artificial automáticamente; registra únicamente lo observado.
