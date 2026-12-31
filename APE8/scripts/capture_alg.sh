#!/usr/bin/env bash
set -euo pipefail

IFACE="${1:?Uso: $0 <interfaz_bridge> <algoritmo>}"
ALG="${2:?Indica cristian, berkeley, lamport o vectores}"
case "$ALG" in
    cristian|berkeley|lamport|vectores) ;;
    *) echo "Algoritmo desconocido: $ALG" >&2; exit 1 ;;
esac
mkdir -p captures
OUT_FILE="${3:-captures/${ALG}.pcap}"
if [[ -e "$OUT_FILE" ]]; then
    echo "La captura $OUT_FILE ya existe; indica otra ruta como tercer argumento." >&2
    exit 1
fi

echo "Capturando ${ALG} en ${IFACE} (UDP 5000) -> ${OUT_FILE}"
echo "Pulsa Ctrl+C para terminar."
sudo -A tcpdump -i "$IFACE" -s 0 -U -Z "$(id -un)" -w "$OUT_FILE" 'udp port 5000'