# APE 5 — Telemetría de vehículos con MQTT

## Propósito

Esta práctica simula sensores IoT de una flota y envía sus mediciones a un
broker MQTT. Un suscriptor recibe los mensajes, identifica alertas básicas y
almacena la telemetría en SQLite.

## Archivos principales

- `sensor_simulador.py`: publica GPS, temperatura y combustible de tres
  vehículos cada cinco segundos.
- `mqtt_subscriber.py`: recibe los topics, imprime alertas y registra los datos
  en `telemetria.db`.
- `docker-compose.yml`: define Mosquitto y RabbitMQ; para este flujo solo se
  necesita Mosquitto.

Los mensajes usan topics como `flota/VH-001/gps`,
`flota/VH-001/temperatura` y `flota/VH-001/combustible`. Se generan alertas si
la temperatura supera `4 °C` o si el nivel de combustible es menor a `20 %`.

## Requisitos

- Docker y Docker Compose para iniciar Mosquitto.
- Python 3 con el paquete `paho-mqtt`.

## Ejecución

Desde `APE5-6`, inicia únicamente el broker MQTT:

```bash
docker compose up -d mosquitto
```

Instala el cliente MQTT de Python (opcionalmente dentro de un entorno virtual):

```bash
python3 -m pip install paho-mqtt
```

Abre dos terminales desde `APE5-6`. En la primera inicia el suscriptor:

```bash
python3 mqtt_subscriber.py
```

En la segunda inicia el simulador:

```bash
python3 sensor_simulador.py
```

El suscriptor inicializa las tablas SQLite al arrancar. Observa los mensajes y
alertas en su terminal; detén ambos programas con `Ctrl+C`.

Para apagar el broker desde `APE5-6`:

```bash
docker compose down
```

## Verificación y límites

- El broker escucha MQTT en `localhost:1883`.
- El archivo `telemetria.db` se crea en el directorio desde el que se inicia el
  suscriptor.
- Esta versión usa MQTT local sin autenticación (según la configuración de
  Mosquitto incluida); no la expongas a una red pública.

