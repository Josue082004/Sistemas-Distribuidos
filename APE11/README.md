# APE 11 — Plataforma de cursos basada en microservicios

## Propósito

Esta APE contiene una plataforma educativa tipo LMS dividida en servicios. El
frontend React se comunica principalmente con un API Gateway GraphQL; los
servicios de usuarios, cursos y evaluaciones se conectan con PostgreSQL y
RabbitMQ. También se incluyen servicios y ejercicios complementarios.

## Componentes principales

El proyecto fuente está en
[Sistema_Plataforma_de_Cursos_Microservicios/](Sistema_Plataforma_de_Cursos_Microservicios/).

| Componente | Tecnología | Responsabilidad / puerto local |
|---|---|---|
| `frontend/` | React + Vite | Interfaz; `5173`. |
| `api-gateway/` | Node.js + GraphQL | Entrada para el frontend; `4000`. |
| `ms-usuarios/` | Node.js | Usuarios y autenticación; `3004`. |
| `ms-cursos/` | Spring Boot | Cursos e inscripciones; `8081`. |
| `ms-evaluaciones/` | Spring Boot | Evaluaciones; `8083`, perfil opcional de Compose. |
| `ms-certificados/` | Node.js | Servicio adicional presente en el código. |
| `consenso-bft/` | Java | Simuladores de consenso BFT y elección Bully. |

## Requisitos

- Docker con el plugin Docker Compose.
- Node.js 18 o superior y npm para el frontend.
- JDK/Maven solo si se desea ejecutar un microservicio Java fuera de Docker.
- JDK 11 o superior para compilar y ejecutar el simulador BFT.

## Levantar los servicios con Docker Compose

Desde la raíz del repositorio:

```bash
cd APE11/Sistema_Plataforma_de_Cursos_Microservicios
docker compose up --build -d
docker compose ps
```

La configuración predeterminada inicia RabbitMQ, las bases de datos de
usuarios, cursos y evaluaciones, y los microservicios de usuarios y cursos con
el API Gateway. Las evaluaciones se habilitan con el perfil `evaluaciones`:

```bash
docker compose --profile evaluaciones up --build -d
```

La configuración también define un perfil separado `prototipo-evaluaciones`
para una interfaz de prototipo. No es necesario para la aplicación principal.

## Iniciar el frontend

En una terminal adicional:

```bash
cd APE11/Sistema_Plataforma_de_Cursos_Microservicios/frontend
npm ci
cp .env.example .env
npm run dev
```

Abre `http://localhost:5173`. El archivo de ejemplo configura
`VITE_GATEWAY_URL=http://localhost:4000/graphql`.

## Ejecutar la simulación de fallas bizantinas

El simulador se ejecuta por separado, sin Maven ni Docker. Desde la raíz del
repositorio:

```bash
cd APE11/Sistema_Plataforma_de_Cursos_Microservicios/consenso-bft
mkdir -p bin
javac -encoding UTF-8 -cp lib/jfreechart-1.5.4.jar -sourcepath src -d bin \
  src/ec/edu/unl/lms/bft/presentation/AplicacionConsensoBFT.java
java -Djava.awt.headless=true -cp "bin:lib/jfreechart-1.5.4.jar" \
  ec.edu.unl.lms.bft.presentation.AplicacionConsensoBFT
```

En Windows, reemplaza `:` por `;` en el classpath del comando `java`. La
biblioteca JFreeChart utilizada para el gráfico ya está incluida en `lib/`.

El programa comprueba las direcciones de salud configuradas y después simula
cuatro rondas para cada escenario con 0, 1 y 2 nodos bizantinos. Muestra los
votos y una tabla comparativa, y sobrescribe `resultados_bft_lms.png` en el
directorio actual. Para cuatro nodos, la condición `N >= 3f + 1` se cumple
para `f = 0` y `f = 1`, pero no para `f = 2`.

Las comprobaciones de salud son informativas: los nodos permanecen activos en
la simulación aunque los servicios no respondan. Las URL están fijadas en el
código y no todas coinciden con los puertos del Compose principal; por eso
un mensaje sin respuesta no impide ejecutar la simulación.

## URLs locales

| Servicio | URL |
|---|---|
| Frontend | `http://localhost:5173` |
| GraphQL Gateway | `http://localhost:4000/graphql` |
| RabbitMQ Management | `http://localhost:15672` |
| Microservicio de usuarios | `http://localhost:3004` |
| Microservicio de cursos | `http://localhost:8081` |
| Microservicio de evaluaciones | `http://localhost:8083` cuando se activa el perfil |

RabbitMQ usa las credenciales locales configuradas por Compose (`lms` / `lms123`
por defecto). Las contraseñas, JWT y cuentas de administrador del Compose son
valores de desarrollo: cámbialos antes de cualquier despliegue no local.

## Apagar los servicios

Desde la carpeta del proyecto:

```bash
docker compose down
```

Este comando conserva los volúmenes de datos. No añadas `-v` salvo que quieras
borrar deliberadamente las bases de datos locales.

## Variables de entorno

Cada servicio incluye un `.env.example` cuando necesita configuración local.
Para ejecutar el API Gateway fuera de Docker, copia
`api-gateway/.env.example` como `api-gateway/.env` y define al menos
`JWT_SECRET` y `USUARIOS_URL`; las URL de los otros servicios deben apuntar a
las direcciones accesibles desde el host. Para ejecutar el frontend, copia
`frontend/.env.example` como `frontend/.env`.

No guardes credenciales reales en el repositorio. Usa secretos locales para
cualquier entorno que no sea una demostración desechable.

## Notas sobre el alcance de Compose

- El Compose raíz arranca cursos y usuarios por defecto. Evaluaciones necesita
  el perfil opcional indicado arriba.
- `ms-certificados` y `consenso-bft` están en el repositorio, pero no se inician
  con el Compose raíz.
- También existen configuraciones alternativas de integración y de ejecución
  distribuida en varias computadoras (`docker-compose.integracion.yml`,
  `docker-compose.pc-usuarios.yml` y `docker-compose.pc-cursos.yml`). Revisa
  sus variables e instrucciones antes de utilizarlas; no las combines con el
  Compose principal sobre los mismos puertos.

## Solución de problemas

- **Un contenedor no inicia:** revisa `docker compose ps` y los logs con
  `docker compose logs -f <servicio>`.
- **Puerto ocupado:** detén la otra aplicación que usa ese puerto o modifica
  cuidadosamente el mapeo local de Compose.
- **Frontend sin conexión:** confirma que `api-gateway` esté saludable y que
  `frontend/.env` apunte al gateway en `localhost:4000`.
- **Evaluaciones no disponibles:** inicia Compose con `--profile evaluaciones`
  y espera a que el contenedor esté saludable.

