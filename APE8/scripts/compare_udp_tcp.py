from __future__ import annotations
from pathlib import Path

import argparse
import socket
import statistics
import threading
import time
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from protocol import recv_tcp_line_json, recv_udp_json, send_tcp_json, send_udp_json

def udp_server(host: str, port: int, stop: threading.Event) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((host, port))
        s.settimeout(0.5)
        while not stop.is_set():
            try:
                msg, addr = recv_udp_json(s, timeout=0.5)
                send_udp_json(s, addr, {"seq": msg["seq"], "t2": time.time()})
            except TimeoutError:
                continue


def tcp_server(host: str, port: int, stop: threading.Event) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((host, port))
        srv.listen(8)
        srv.settimeout(0.5)
        while not stop.is_set():
            try:
                conn, _ = srv.accept()
            except TimeoutError:
                continue
            with conn:
                msg = recv_tcp_line_json(conn, timeout=2.0)
                send_tcp_json(conn, {"seq": msg["seq"], "t2": time.time()})


def bench_udp(addr: tuple[str, int], n: int = 50) -> list[float]:
    rtts: list[float] = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        for i in range(n):
            t1 = time.perf_counter()
            send_udp_json(s, addr, {"seq": i, "t1": time.time()})
            recv_udp_json(s, timeout=2.0)
            rtts.append((time.perf_counter() - t1) * 1000.0)
    return rtts


def bench_tcp(addr: tuple[str, int], n: int = 50) -> list[float]:
    rtts: list[float] = []
    for i in range(n):
        t1 = time.perf_counter()
        with socket.create_connection(addr, timeout=2.0) as s:
            send_tcp_json(s, {"seq": i, "t1": time.time()})
            recv_tcp_line_json(s, timeout=2.0)
        rtts.append((time.perf_counter() - t1) * 1000.0)
    return rtts


def summarize(name: str, samples: list[float]) -> None:
    print(
        f"{name:4s} | n={len(samples)} | avg={statistics.mean(samples):.3f}ms "
        f"| p95={statistics.quantiles(samples, n=20)[-1]:.3f}ms | max={max(samples):.3f}ms"
    )


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--udp-port", type=int, default=5102)
    p.add_argument("--tcp-port", type=int, default=5103)
    args = p.parse_args()

    stop = threading.Event()
    threading.Thread(target=udp_server, args=(args.host, args.udp_port, stop), daemon=True).start()
    threading.Thread(target=tcp_server, args=(args.host, args.tcp_port, stop), daemon=True).start()
    time.sleep(0.3)

    u = bench_udp((args.host, args.udp_port))
    t = bench_tcp((args.host, args.tcp_port))
    stop.set()

    summarize("UDP", u)
    summarize("TCP", t)


if __name__ == "__main__":
    main()