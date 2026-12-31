from __future__ import annotations

import argparse
import json
import socket
import struct
import sys
from pathlib import Path


def cristian_samples(path: Path) -> list[tuple[int, str, float]]:
    pending: dict[tuple[bytes, bytes, int], float] = {}
    samples = []
    with path.open("rb") as capture:
        header = capture.read(24)
        if len(header) != 24:
            raise ValueError("Cabecera pcap incompleta")
        formats = {
            b"\xd4\xc3\xb2\xa1": ("<", 1_000_000),
            b"\xa1\xb2\xc3\xd4": (">", 1_000_000),
            b"\x4d\x3c\xb2\xa1": ("<", 1_000_000_000),
            b"\xa1\xb2\x3c\x4d": (">", 1_000_000_000),
        }
        if header[:4] not in formats:
            raise ValueError("Se necesita un archivo pcap, no pcapng")
        endian, resolution = formats[header[:4]]
        if struct.unpack_from(endian + "I", header, 20)[0] != 1:
            raise ValueError("Se necesita una captura Ethernet del bridge de Docker")

        while record := capture.read(16):
            if len(record) != 16:
                raise ValueError("Cabecera de paquete incompleta")
            seconds, fraction, size, _ = struct.unpack(endian + "IIII", record)
            if size > 16 * 1024 * 1024:
                raise ValueError("Tamano de paquete invalido")
            packet = capture.read(size)
            if len(packet) != size:
                raise ValueError("Paquete incompleto")
            parsed = parse_udp(packet)
            if parsed is None:
                continue
            src, dst, payload = parsed
            try:
                message = json.loads(payload)
                if not isinstance(message, dict) or message.get("alg") != "cristian":
                    continue
                kind = message.get("type")
                if kind not in ("TIME_REQ", "TIME_RESP"):
                    continue
                seq = int(message["seq"])
            except (ValueError, KeyError, TypeError, UnicodeDecodeError):
                continue
            timestamp = seconds + fraction / resolution
            if kind == "TIME_REQ":
                pending[(src, dst, seq)] = timestamp
            else:
                sent_at = pending.pop((dst, src, seq), None)
                if sent_at is not None and timestamp >= sent_at:
                    samples.append((seq, socket.inet_ntoa(dst), (timestamp - sent_at) * 1000))
    return samples


def parse_udp(frame: bytes) -> tuple[bytes, bytes, bytes] | None:
    if len(frame) < 14:
        return None
    ethertype = int.from_bytes(frame[12:14], "big")
    offset = 14
    while ethertype in (0x8100, 0x88A8):
        if len(frame) < offset + 4:
            return None
        ethertype = int.from_bytes(frame[offset + 2:offset + 4], "big")
        offset += 4
    if ethertype != 0x0800 or len(frame) < offset + 20:
        return None
    ip = frame[offset:]
    header_len = (ip[0] & 15) * 4
    if ip[0] >> 4 != 4 or header_len < 20 or len(ip) < header_len + 8 or ip[9] != 17:
        return None
    if int.from_bytes(ip[6:8], "big") & 0x3FFF:
        return None
    udp = ip[header_len:]
    source_port, destination_port, udp_length = struct.unpack_from("!HHH", udp)
    if 5000 not in (source_port, destination_port) or udp_length < 8 or len(udp) < udp_length:
        return None
    return ip[12:16], ip[16:20], udp[8:udp_length]


def main() -> None:
    parser = argparse.ArgumentParser(description="Calcula RTT de Cristian a partir de una captura pcap")
    parser.add_argument("capture", type=Path)
    args = parser.parse_args()
    try:
        samples = cristian_samples(args.capture)
    except (OSError, ValueError) as exc:
        print(f"No se pudo analizar la captura: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    if not samples:
        print("No se encontraron parejas TIME_REQ/TIME_RESP de Cristian.", file=sys.stderr)
        raise SystemExit(1)
    maximum = max(rtt for _, _, rtt in samples)
    print("Muestra  Cliente          Secuencia  RTT (ms)  Grafica")
    for index, (seq, client, rtt) in enumerate(samples, 1):
        bars = "#" * max(1, round(rtt / maximum * 40)) if maximum else ""
        print(f"{index:7d}  {client:15s}  {seq:9d}  {rtt:8.3f}  {bars}")
    print(f"Promedio: {sum(item[2] for item in samples) / len(samples):.3f} ms; maximo: {maximum:.3f} ms")


if __name__ == "__main__":
    main()
