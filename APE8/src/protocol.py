from __future__ import annotations

import json
import socket
import time
from dataclasses import dataclass


@dataclass
class SimulatedClock:
    """Reloj físico simulado con desfase manual (offset_s) y deriva opcional (drift_ppm)."""

    offset_s: float = 0.0
    drift_ppm: float = 0.0
    _origin_mono: float = 0.0

    def __post_init__(self) -> None:
        self._origin_mono = time.monotonic()

    def now(self) -> float:
        elapsed = time.monotonic() - self._origin_mono
        drift = elapsed * (self.drift_ppm / 1_000_000.0)
        return time.time() + self.offset_s + drift

    def step(self, delta_s: float) -> None:
        self.offset_s += delta_s


def send_udp_json(sock: socket.socket, addr: tuple[str, int], payload: dict) -> None:
    data = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    sock.sendto(data, addr)


def recv_udp_json(sock: socket.socket, timeout: float = 2.0) -> tuple[dict, tuple[str, int]]:
    sock.settimeout(timeout)
    raw, addr = sock.recvfrom(4096)
    return json.loads(raw.decode("utf-8")), addr

def send_tcp_json(sock: socket.socket, payload: dict) -> None:
    data = (json.dumps(payload, separators=(",", ":")) + "\n").encode("utf-8")
    sock.sendall(data)


def recv_tcp_line_json(conn: socket.socket, timeout: float = 3.0) -> dict:
    conn.settimeout(timeout)
    chunks: list[bytes] = []
    while True:
        part = conn.recv(4096)
        if not part:
            break
        chunks.append(part)
        if b"\n" in part:
            break
    raw = b"".join(chunks).split(b"\n", 1)[0]
    return json.loads(raw.decode("utf-8"))