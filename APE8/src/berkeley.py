from __future__ import annotations

import argparse
import socket
import time

from protocol import SimulatedClock, recv_udp_json, send_udp_json


def run_slave_loop(clock: SimulatedClock, bind_addr: tuple[str, int], rounds: int = 3) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(bind_addr)
        print(f"[BERKELEY-SLAVE] Escuchando en {bind_addr[0]}:{bind_addr[1]}", flush=True)
        for r in range(1, rounds + 1):
            try:
                msg, master_addr = recv_udp_json(sock, timeout=15.0)
            except TimeoutError:
                continue
            if msg.get("type") == "POLL_TIME":
                local_now = clock.now()
                send_udp_json(sock, master_addr, {"type": "TIME_REPORT", "round": r, "local_time": local_now})
                adj_msg, _ = recv_udp_json(sock, timeout=5.0)
                offset_s = float(adj_msg.get("offset_s", 0.0))
                clock.step(offset_s)
                print(f"[BERKELEY-SLAVE] ronda={r} offset={offset_s:+.3f}s now={clock.now():.3f}", flush=True)


def run_master_loop(
    master_clock: SimulatedClock,
    slaves: list[tuple[str, int]],
    bind_addr: tuple[str, int] = ("0.0.0.0", 5003),
    rounds: int = 3,
    interval: float = 4.0,
) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(bind_addr)
        print(f"[BERKELEY-MASTER] Coordinando {len(slaves)} nodos en {bind_addr[1]}", flush=True)
        for r in range(1, rounds + 1):
            times: dict[str, float] = {"master": master_clock.now()}
            alive_slaves: list[tuple[str, int]] = []
            for slave in slaves:
                key = f"{slave[0]}:{slave[1]}"
                t_req = master_clock.now()
                try:
                    send_udp_json(sock, slave, {"type": "POLL_TIME", "round": r, "t_req": t_req})
                    resp, _ = recv_udp_json(sock, timeout=1.5)
                    t_recv = master_clock.now()
                    rtt_est = max(0.0, t_recv - t_req)
                    times[key] = float(resp["local_time"]) + (rtt_est / 2.0)
                    alive_slaves.append(slave)
                except (TimeoutError, OSError):
                    print(f"[BERKELEY-MASTER] ronda={r} peer={key} SIN_RESPUESTA", flush=True)

            avg_time = sum(times.values()) / len(times)
            master_offset = avg_time - times["master"]
            master_clock.step(master_offset)
            print(f"[BERKELEY-MASTER] ronda={r} avg={avg_time:.3f} adj_master={master_offset:+.3f}s", flush=True)

            for slave in alive_slaves:
                key = f"{slave[0]}:{slave[1]}"
                offset_s = avg_time - times[key]
                send_udp_json(sock, slave, {"type": "ADJUST", "round": r, "offset_s": offset_s})
            time.sleep(interval)


def slave_listen_once(clock: SimulatedClock, bind_addr: tuple[str, int] = ("0.0.0.0", 5004)) -> float:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(bind_addr)
        while True:
            msg, master_addr = recv_udp_json(sock, timeout=60.0)
            if msg.get("type") == "POLL_TIME":
                send_udp_json(sock, master_addr, {"type": "TIME_REPORT", "local_time": clock.now()})
                adj_msg, _ = recv_udp_json(sock, timeout=5.0)
                offset_s = float(adj_msg.get("offset_s", 0.0))
                clock.step(offset_s)
                return offset_s


def main() -> None:
    parser = argparse.ArgumentParser(description="Algoritmo de sincronización de Berkeley (UDP)")
    parser.add_argument("--role", choices=["master", "slave"], required=True)
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=5003)
    parser.add_argument("--offset", type=float, default=0.0)
    parser.add_argument("--slaves", default="", help="Ej: 172.28.0.11:5004,172.28.0.12:5004")
    args = parser.parse_args()

    clock = SimulatedClock(offset_s=args.offset)
    if args.role == "master":
        slaves = [
            (host.strip(), int(port.strip()))
            for host, port in (item.split(":") for item in args.slaves.split(",") if item.strip())
        ]
        offsets = run_master_loop(clock, slaves, bind_addr=(args.host, args.port))
        print(f"[BERKELEY-MASTER] now={clock.now():.3f} offsets={offsets}", flush=True)
        return

    applied = slave_listen_once(clock, bind_addr=(args.host, args.port))
    print(f"[BERKELEY-SLAVE] now={clock.now():.3f} ajuste_aplicado={applied:.3f}s", flush=True)


if __name__ == "__main__":
    main()