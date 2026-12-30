# APE 3 — Cajero automático y exclusión mutua

## Propósito

La práctica demuestra cómo proteger un saldo compartido frente a operaciones
concurrentes. Un backend Spring Boot administra los depósitos y retiros; una
interfaz React permite consultar el saldo, iniciar la simulación y reiniciar la
cuenta.

## Arquitectura y componentes

```text
APE3/
├── backend/   API REST Spring Boot (Java 17)
└── frontend/  Interfaz React + Vite
```

- El servicio del backend mantiene el saldo inicial de **$1000.00** y utiliza
  `ReentrantLock` para que solo una operación modifique o consulte el recurso
  protegido a la vez.
- La simulación inicia concurrentemente retiros de $300 y $250 y un depósito
  de $200.
- El frontend consume la API en `http://localhost:8080` y, por defecto, Vite
  sirve la interfaz en `http://localhost:5173`.

## Requisitos

- JDK 17 o superior.
- Maven.
- Node.js y npm.

## Ejecución local

Abre una terminal para cada componente desde la raíz del repositorio.

### 1. Backend

```bash
cd APE3/backend
mvn spring-boot:run
```

El backend se inicia en el puerto `8080`.

### 2. Frontend

```bash
cd APE3/frontend
npm install
npm run dev
```

Abre la dirección que informe Vite (normalmente
`http://localhost:5173`). Mantén ambas terminales abiertas mientras uses la
aplicación.

## API disponible

Base: `http://localhost:8080/api/cajero`

| Método | Ruta | Uso |
|---|---|---|
| `GET` | `/saldo` | Consultar el saldo protegido por el mutex. |
| `POST` | `/operar?id=1&cantidad=25.00&esDeposito=true` | Depositar (`true`) o retirar (`false`). |
| `POST` | `/simular-practica` | Iniciar los tres procesos concurrentes del ejercicio. |
| `POST` | `/reiniciar` | Restablecer el saldo a $1000.00. |

Los montos deben ser positivos y tener como máximo dos decimales. Un retiro que
supere el saldo se rechaza para evitar sobregiros.

## Verificación

1. Consulta el saldo inicial: `1000.00`.
2. Inicia la simulación con el botón correspondiente o con
   `POST /api/cajero/simular-practica`.
3. Vuelve a consultar el saldo cuando terminen las operaciones: el resultado
   esperado es `650.00`.
4. Usa **Reiniciar** o `POST /api/cajero/reiniciar` para repetir la prueba.

La simulación se inicia en segundo plano, por lo que una consulta inmediata
puede ocurrir antes de que los tres hilos finalicen.

## Solución de problemas

- **No se actualiza el saldo:** comprueba que el backend esté iniciado en el
  puerto `8080`.
- **Error de conexión desde el navegador:** comprueba que se abrió Vite en el
  puerto `5173`, que es el origen permitido por el backend.
- **El saldo no vuelve a $1000:** ejecuta la operación de reinicio antes de una
  nueva simulación.

