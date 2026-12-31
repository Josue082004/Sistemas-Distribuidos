from __future__ import annotations

import argparse
import socket

from protocol import SimulatedClock, recv_udp_json, send_udp_json


def run_server(host: str, port: int) -> None:
    clock = SimulatedClock(offset_s=0.0)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((host, port))
        print(f"[CRISTIAN-SRV] Escuchando en {host}:{port}", flush=True)
        while True:
            msg, addr = recv_udp_json(sock, timeout=60.0)
            if msg.get("type") == "TIME_REQ":
                t2 = clock.now()
                send_udp_json(
                    sock,
                    addr,
                    {"type": "TIME_RESP", "t2": t2, "seq": msg.get("seq")},
                )


def sync_once(
    server_addr: tuple[str, int],
    client_clock: SimulatedClock,
    seq: int = 1,
) -> dict[str, float | int]:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        t1 = client_clock.now()
        send_udp_json(sock, server_addr, {"type": "TIME_REQ", "seq": seq, "t1": t1})
        resp, _ = recv_udp_json(sock, timeout=3.0)
        t3 = client_clock.now()

    t2 = float(resp["t2"])
    rtt = max(0.0, t3 - t1)
    delay = rtt / 2.0
    target = t2 + delay
    adjustment = target - t3
    client_clock.step(adjustment)
    return {
        "seq": seq,
        "t1": t1,
        "t2": t2,
        "t3": t3,
        "rtt": rtt,
        "delay": delay,
        "adjustment": adjustment,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Algoritmo de sincronización de Cristian (UDP)")
    parser.add_argument("--mode", choices=["server", "client"], required=True)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--server-host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5002)
    parser.add_argument("--offset", type=float, default=-300.0, help="Desfase inicial en segundos")
    args = parser.parse_args()

    if args.mode == "server":
        run_server(args.host, args.port)
        return

    clock = SimulatedClock(offset_s=args.offset)
    metrics = sync_once((args.server_host, args.port), clock)
    print(
        f"[CRISTIAN-CLI] now={clock.now():.3f} RTT={metrics['rtt'] * 1000:.2f}ms "
        f"Delay={metrics['delay'] * 1000:.2f}ms Adj={metrics['adjustment']:.3f}s",
        flush=True,
    )


if __name__ == "__main__":
    main()