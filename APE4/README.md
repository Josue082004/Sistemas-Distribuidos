# APE 4 — Sincronización y concurrencia

## Propósito

Esta carpeta agrupa simulaciones y ejercicios de sincronización. En conjunto
ilustran el uso de semáforos, monitores, colas y procesos trabajadores para
coordinar recursos compartidos.

## Proyectos incluidos

| Proyecto | Qué demuestra | Ejecución |
|---|---|---|
| [Estacionamiento](APE3_SistemasDistribuidos/Estacionamiento/) | Semáforo contador: limita cuántos vehículos ocupan espacios simultáneamente. | Backend Spring Boot y UI web estática. |
| [Fábrica Productor-Consumidor](APE3_SistemasDistribuidos/Producto-Consumidor/Practica%203/) | Productores y consumidores comparten una cola de capacidad limitada. | Spring Boot; también incluye Docker Compose. |
| [Puente](APE3_SistemasDistribuidos/Puente/) | Monitor y espera/notificación para alternar el tránsito de dos direcciones. | Backend Spring Boot y UI web estática. |
| [Práctica 4](APE3_SistemasDistribuidos/Practica4/) | Colas IPC, clasificación de peticiones con IA y despacho TCP a workers. | Scripts Python y workers independientes. |

Los proyectos Spring Boot son independientes entre sí; no intentes levantarlos
simultáneamente si usan el mismo puerto.

## Requisitos

- Java 17 y Maven para las aplicaciones Spring Boot.
- Docker y Docker Compose solo si se elige la ejecución en contenedor de la
  fábrica.
- Python 3, `requests` y `python-dotenv` para los scripts de Práctica 4.
- Acceso a una API compatible con Open WebUI/Ollama si se desea usar la
  clasificación asistida por IA.

## Ejecución de las aplicaciones Spring Boot

### Estacionamiento

```bash
cd APE4/APE3_SistemasDistribuidos/Estacionamiento
mvn spring-boot:run
```

Abre `src/frontend/index.html` en un navegador o con Live Server. El backend
usa por defecto el puerto `8080`. La API está bajo
`http://localhost:8080/api/estacionamiento`:

- `POST /iniciar`: inicia una simulación.
- `GET /estado`: consulta estado, ocupación y eventos.
- `POST /limpiar`: limpia la bitácora.

### Puente

```bash
cd APE4/APE3_SistemasDistribuidos/Puente
./mvnw spring-boot:run
```

En Windows se puede usar `mvnw.cmd spring-boot:run`; también sirve
`mvn spring-boot:run` si Maven está instalado. Abre `src/frontend/index.html`
en un navegador. El servicio usa el puerto `8082`; su API está bajo
`http://localhost:8082/api/puente`:

- `POST /iniciar`: inicia el cruce con los parámetros enviados en el cuerpo
  JSON.
- `GET /estado`: consulta dirección activa, vehículos y bitácora.
- `POST /limpiar`: limpia la bitácora.

### Fábrica Productor-Consumidor

Desde la carpeta del proyecto:

```bash
cd "APE4/APE3_SistemasDistribuidos/Producto-Consumidor/Practica 3"
docker compose up --build
```

El contenedor publica el backend en `http://localhost:8080`. Si prefieres
ejecutar sin Docker, usa `mvn spring-boot:run` en esa misma carpeta. La API
comienza con `/api/fabrica`; incluye `/iniciar`, `/detener`, `/velocidad` y
`/estado`.

## Ejecución de Práctica 4 (Python)

Los workers deben estar escuchando antes de enviar peticiones. Abre tres
terminales desde `APE4/APE3_SistemasDistribuidos/Practica4`:

```bash
python3 -m pip install requests python-dotenv
python3 worker.py 7001
```

En una segunda terminal inicia el otro worker:

```bash
python3 worker.py 7002
```

En una tercera terminal inicia el productor y el procesador central:

```bash
python3 main.py
```

`main.py` recibe una consulta, la coloca en colas de procesos locales y llama a
`agente_ia.py`. El agente necesita `OLLAMA_API_URL`, `OPEN_WEBUI_API_KEY` y,
opcionalmente, `OLLAMA_MODEL` en un archivo `.env` local. No publiques ni
compartas credenciales. Si la consulta a IA falla, el programa enruta la
petición al worker de respaldo (puerto `7001`).

`gateway.py` es otra implementación de gateway TCP que escucha en el puerto
`6000` y reenvía a los workers `7001`/`7002`. Es un flujo alternativo, no un
proceso que `main.py` inicie automáticamente. Ese script también requiere
`OLLAMA_API_URL` y, opcionalmente, `OLLAMA_MODEL`.


