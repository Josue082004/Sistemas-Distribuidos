# APE 6 — Integración de telemetría con RabbitMQ

## Propósito

Esta práctica conecta MQTT con RabbitMQ: el simulador publica telemetría, un
puente clasifica y reenvía mensajes a colas y el servicio Spring Boot los
consume. Se demuestra así la integración de un broker ligero de IoT con un
sistema de mensajería AMQP.

## Componentes principales

- `sensor_simulador.py`: publica GPS, temperatura y combustible por MQTT.
- `mqtt_rabbitmq_bridge.py`: se suscribe a `flota/#` y reenvía a RabbitMQ:
  - GPS a `cola.gps.telemetria`.
  - Alertas de temperatura a `cola.alertas.temperatura`.
  - Alertas de combustible a `cola.combustible.nivel`.
- `fleet-monitor/`: aplicación Spring Boot que escucha las colas, registra los
  mensajes en consola y expone una API de estado.
- `docker-compose.yml`: inicia Mosquitto y RabbitMQ.

Se envía una alerta de temperatura si supera `4 °C` y una alerta de combustible
si el nivel cae por debajo de `20 %`.

## Requisitos

- Docker y Docker Compose.
- Python 3 con `paho-mqtt` y `pika`.
- JDK 17 y Maven; puede usarse el Maven Wrapper del proyecto Java.

## Ejecución

Desde `APE5-6`, inicia los dos brokers:

```bash
docker compose up -d
docker compose ps
```

Instala las dependencias Python:

```bash
python3 -m pip install paho-mqtt pika
```

Abre terminales separadas, todas con el directorio de trabajo indicado:

1. Desde `APE5-6/fleet-monitor`, inicia los consumidores:

   ```bash
   ./mvnw spring-boot:run
   ```

2. Desde `APE5-6`, inicia el puente MQTT–RabbitMQ:

   ```bash
   python3 mqtt_rabbitmq_bridge.py
   ```

3. Desde `APE5-6`, inicia el simulador de telemetría:

   ```bash
   python3 sensor_simulador.py
   ```

El servicio Java escucha en `http://localhost:8080`. Sus endpoints de ejemplo
son:

- `GET http://localhost:8080/api/fleet/status`
- `GET http://localhost:8080/api/fleet/vehicle/VH-001/telemetria`

Los mensajes procesados también se muestran en los logs de Spring Boot. La
consola de administración RabbitMQ está en `http://localhost:15672` y,
si no se cambiaron los valores predeterminados, acepta `guest` / `guest`.

## Apagar el entorno

Detén el simulador y el puente con `Ctrl+C`, detén Spring Boot y luego, desde
`APE5-6`, apaga los contenedores:

```bash
docker compose down
```

## Notas

- `mqtt_subscriber.py` es una ruta alternativa de APE 5 que guarda directamente
  en SQLite; no es necesaria para el flujo RabbitMQ de esta práctica.
- La base H2 está incluida en el backend Java para sus datos locales; el
  consumidor GPS actual registra el mensaje en logs.

