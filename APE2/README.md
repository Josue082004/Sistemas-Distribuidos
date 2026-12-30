# APE 2 — Comunicación entre cliente y servidor

## Propósito

Esta práctica implementa un intercambio sencillo de mensajes usando archivos
como canal compartido. El cliente escribe una petición, el servidor la detecta,
la transforma a mayúsculas y guarda la respuesta para que el cliente la lea.


## Estructura

```text
APE2/
├── cliente/
│   └── cliente.py
├── servidor/
│   └── servidor.py
└── canal_comunicacion/
    ├── entrada_servidor.txt
    └── salida_servidor.txt
```

- `servidor/servidor.py`: revisa periódicamente el archivo de entrada y escribe
  `PROCESADO: <MENSAJE>` en el archivo de salida.
- `cliente/cliente.py`: solicita mensajes al usuario, los escribe en el canal y
  muestra la respuesta.
- `canal_comunicacion/`: contiene los archivos que comparten ambos programas.

## Requisitos

- Python 3 instalado y disponible como `python` o `python3`.
- No se requieren paquetes externos.

## Ejecución

Abre **dos terminales** desde la raíz del repositorio.

En la primera, inicia el servidor desde su propia carpeta:

```bash
cd APE2/servidor
python3 servidor.py
```

En la segunda, inicia el cliente desde su propia carpeta:

```bash
cd APE2/cliente
python3 cliente.py
```

Es importante ejecutar cada archivo desde la carpeta indicada: ambos programas
construyen las rutas al canal de comunicación como rutas relativas al directorio
actual.

Escribe un mensaje en la terminal del cliente. El servidor lo procesará y el
cliente mostrará la respuesta. Escribe `salir` en el cliente para terminarlo;
detén el servidor con `Ctrl+C`.

## Flujo de datos

1. El cliente limpia la respuesta anterior y escribe en
   `canal_comunicacion/entrada_servidor.txt`.
2. El servidor comprueba el archivo aproximadamente una vez por segundo.
3. Si detecta un contenido nuevo, lo convierte a mayúsculas y lo escribe en
   `canal_comunicacion/salida_servidor.txt`.
4. El cliente espera brevemente y lee el archivo de salida.

## Alcance y limitaciones

- El canal es local al sistema de archivos: cliente y servidor deben compartir
  la misma copia del directorio del proyecto.

