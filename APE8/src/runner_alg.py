from __future__ import annotations

import argparse
import os
import select
import socket
import time
from collections import deque

from lamport import LamportClock
from protocol import SimulatedClock, recv_udp_json, send_udp_json
from vector_clock import VectorClock, compare_vectors


DEFAULT_NODES = ",".join(f"{i}=nodo{i}:5000" for i in range(1, 6))
HEARTBEAT_INTERVAL = 1.0
FAILURE_TIMEOUT = 4.0
STARTUP_DELAY = 5.0
ROUND_INTERVAL = 5.0
REPORT_TIMEOUT = 1.5


def parse_nodes(value: str) -> dict[int, tuple[str, int]]:
    nodes = {}
    for entry in value.split(","):
        node_id, address = entry.split("=", 1)
        host, port = address.rsplit(":", 1)
        nodes[int(node_id)] = (host, int(port))
    if set(nodes) != set(range(1, 6)):
        raise ValueError("Se necesitan exactamente los nodos 1 a 5")
    return nodes


class Node:
    def __init__(
        self, node_id: int, algorithm: str, nodes: dict[int, tuple[str, int]],
        clock: SimulatedClock, sock: socket.socket,
    ) -> None:
        self.node_id = node_id
        self.algorithm = algorithm
        self.nodes = nodes
        self.clock = clock
        self.sock = sock
        self.started = time.monotonic()
        self.seen: dict[int, float] = {}
        self.peer_addresses: dict[int, tuple[str, int]] = {}
        self.leader: int | None = None
        self.last_heartbeat = 0.0
        self.last_round = self.started
        self.last_graph = 0.0
        self.sequence = 0
        self.pending_cristian: dict[int, tuple[int, float, float]] = {}
        self.berkeley_round: dict | None = None
        self.pending_poll: tuple[int, int] | None = None
        self.lamport = LamportClock(f"NODO-{node_id}")
        self.vector = VectorClock(index=node_id - 1, size=5)
        self.initial_vector_sent = False
        self.received_vectors: list[list[int]] = []
        self.history: deque[float] = deque(maxlen=30)
        self.unreachable: set[int] = set()

    def log(self, message: str) -> None:
        print(f"[nodo{self.node_id} {self.algorithm}] {message}", flush=True)

    def send(self, destination: int, kind: str, **payload: object) -> None:
        message = {"alg": self.algorithm, "src": self.node_id, "type": kind, **payload}
        try:
            send_udp_json(
                self.sock, self.peer_addresses.get(destination, self.nodes[destination]), message
            )
            self.unreachable.discard(destination)
        except OSError as exc:
            if destination not in self.unreachable:
                self.log(f"No se pudo enviar a nodo{destination}: {exc}")
                self.unreachable.add(destination)

    def active_nodes(self, now: float) -> list[int]:
        return sorted([self.node_id] + [
            node for node, seen_at in self.seen.items()
            if now - seen_at <= FAILURE_TIMEOUT
        ])

    def update_leader(self, now: float) -> None:
        if now - self.started < STARTUP_DELAY:
            return
        leader = min(self.active_nodes(now))
        if leader != self.leader:
            old = self.leader
            self.leader = leader
            self.berkeley_round = None
            self.pending_poll = None
            self.pending_cristian.clear()
            self.log(f"Coordinador: nodo{leader}" + (f" (anterior: nodo{old})" if old else ""))

    def begin_cristian(self) -> None:
        if self.leader is None or self.leader == self.node_id:
            return
        self.sequence += 1
        t1 = self.clock.now()
        self.pending_cristian = {self.sequence: (self.leader, t1, time.monotonic())}
        self.send(self.leader, "TIME_REQ", seq=self.sequence, t1=t1)

    def begin_berkeley(self, now: float) -> None:
        if self.leader != self.node_id or self.berkeley_round is not None:
            return
        self.sequence += 1
        requests = {}
        for peer in self.active_nodes(now):
            if peer != self.node_id:
                t1 = self.clock.now()
                requests[peer] = (t1, time.monotonic())
                self.send(peer, "POLL_TIME", seq=self.sequence, t1=t1)
        self.berkeley_round = {
            "seq": self.sequence, "requests": requests,
            "offsets": {}, "deadline": time.monotonic() + REPORT_TIMEOUT,
        }

    def finish_berkeley(self) -> None:
        assert self.berkeley_round is not None
        round_data = self.berkeley_round
        offsets = round_data["offsets"]
        average = sum(offsets.values()) / (len(offsets) + 1)
        self.clock.step(average)
        for peer, offset in offsets.items():
            self.send(peer, "ADJUST", seq=round_data["seq"], offset_s=average - offset)
        self.log(
            f"Berkeley ronda={round_data['seq']} participantes={len(offsets) + 1} "
            f"ajuste_coordinador={average:+.6f}s"
        )
        self.berkeley_round = None

    def send_lamport(self, now: float) -> None:
        peers = [node for node in self.active_nodes(now) if node != self.node_id]
        if not peers:
            return
        peer = peers[self.sequence % len(peers)]
        self.sequence += 1
        message = self.lamport.prepare_send(f"NODO-{peer}", f"mensaje-{self.sequence}")
        self.send(peer, "LAMPORT", ts=message["ts"], text=message["text"])
        self.log(f"ENVIA a nodo{peer} L={message['ts']} texto={message['text']}")

    def send_vector(self, peer: int, text: str) -> None:
        message = self.vector.prepare_send(peer - 1, text)
        self.send(peer, "VECTOR", vc=message["vc"], text=text)
        self.log(f"ENVIA a nodo{peer} vector={message['vc']} texto={text}")

    def receive(self, message: dict, now: float, address: tuple[str, int]) -> None:
        if message.get("alg") != self.algorithm:
            return
        src = int(message["src"])
        if src not in self.nodes or src == self.node_id:
            return
        self.peer_addresses[src] = (address[0], self.nodes[src][1])
        self.seen[src] = now
        self.update_leader(now)
        kind = message["type"]
        if kind == "HEARTBEAT":
            return
        if self.algorithm == "cristian":
            if kind == "TIME_REQ" and self.leader == self.node_id:
                self.send(src, "TIME_RESP", seq=message["seq"], t2=self.clock.now())
            elif kind == "TIME_RESP":
                pending = self.pending_cristian.pop(int(message["seq"]), None)
                if pending is None or src != pending[0] or src != self.leader:
                    return
                _, t1, sent_at = pending
                t3 = self.clock.now()
                rtt = now - sent_at
                adjustment = float(message["t2"]) + rtt / 2 - t3
                self.clock.step(adjustment)
                self.log(
                    f"Cristian t1={t1:.6f} t2={float(message['t2']):.6f} "
                    f"t3={t3:.6f} RTT={rtt * 1000:.3f}ms ajuste={adjustment:+.6f}s"
                )
        elif self.algorithm == "berkeley":
            if kind == "POLL_TIME" and src == self.leader:
                self.pending_poll = (src, int(message["seq"]))
                self.send(src, "TIME_REPORT", seq=message["seq"], local_time=self.clock.now())
            elif kind == "TIME_REPORT" and self.berkeley_round is not None:
                round_data = self.berkeley_round
                request = round_data["requests"].get(src)
                if int(message["seq"]) != round_data["seq"] or request is None:
                    return
                t1, sent_at = request
                rtt = now - sent_at
                offset = float(message["local_time"]) - (t1 + rtt / 2)
                round_data["offsets"][src] = offset
                self.log(f"Berkeley nodo{src} RTT={rtt * 1000:.3f}ms desfase={offset:+.6f}s")
            elif kind == "ADJUST" and src == self.leader and self.pending_poll == (src, int(message["seq"])):
                offset = float(message["offset_s"])
                self.clock.step(offset)
                self.pending_poll = None
                self.log(f"Berkeley ronda={message['seq']} ajuste={offset:+.6f}s")
        elif self.algorithm == "lamport" and kind == "LAMPORT":
            _, log = self.lamport.on_receive({"src": f"NODO-{src}", **message})
            self.log(log)
        elif self.algorithm == "vectores" and kind == "VECTOR":
            incoming = [int(value) for value in message["vc"]]
            local = self.vector.on_receive(message)
            self.log(f"RECIBE de nodo{src} vector={incoming} local={local}")
            if self.node_id == 3 and message.get("text") == "evento-inicial":
                self.received_vectors.append(incoming)
                if len(self.received_vectors) == 2:
                    relation = compare_vectors(*self.received_vectors)
                    self.log(f"Comparacion de eventos iniciales: {relation}")

    def graph(self) -> None:
        if self.algorithm in ("cristian", "berkeley"):
            label = "desfase respecto al reloj del host (s)"
            value = self.clock.now() - time.time()
        elif self.algorithm == "lamport":
            label = "contador Lamport"
            value = float(self.lamport.counter)
        else:
            label = "suma del vector"
            value = float(sum(self.vector.vector))
        self.history.append(value)
        peak = max((abs(sample) for sample in self.history), default=0.0)
        levels = " .:-=+*#@"
        bars = "".join(levels[round(abs(sample) / peak * 8)] if peak else "." for sample in self.history)
        self.log(f"GRAFICA {label}: {value:+.3f} |{bars}| escala={peak:.3f}")

    def run(self) -> None:
        self.log("Iniciado; esperando descubrimiento de nodos")
        while True:
            now = time.monotonic()
            if now - self.last_heartbeat >= HEARTBEAT_INTERVAL:
                for peer in self.nodes:
                    if peer != self.node_id:
                        self.send(peer, "HEARTBEAT")
                self.last_heartbeat = now
            self.update_leader(now)
            if self.algorithm == "vectores" and self.node_id in (1, 2):
                if not self.initial_vector_sent and now - self.started >= STARTUP_DELAY:
                    self.send_vector(3, "evento-inicial")
                    self.initial_vector_sent = True
            if self.leader is not None and now - self.last_round >= ROUND_INTERVAL:
                if self.algorithm == "cristian":
                    self.begin_cristian()
                elif self.algorithm == "berkeley":
                    self.begin_berkeley(now)
                elif self.algorithm == "lamport":
                    self.send_lamport(now)
                elif now - self.started >= STARTUP_DELAY + 3:
                    peers = [peer for peer in self.active_nodes(now) if peer != self.node_id]
                    if peers:
                        self.sequence += 1
                        self.send_vector(peers[(self.sequence - 1) % len(peers)], f"mensaje-{self.sequence}")
                self.last_round = now
            if self.berkeley_round is not None and now >= self.berkeley_round["deadline"]:
                self.finish_berkeley()
            if now - self.last_graph >= ROUND_INTERVAL:
                self.graph()
                self.last_graph = now
            readable, _, _ = select.select([self.sock], [], [], 0.1)
            if readable:
                try:
                    message, address = recv_udp_json(self.sock)
                    self.receive(message, time.monotonic(), address)
                except (ValueError, KeyError, TypeError) as exc:
                    self.log(f"Mensaje invalido: {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Practica APE8: relojes distribuidos")
    parser.add_argument("--alg", choices=["cristian", "berkeley", "lamport", "vectores"],
                        default=os.environ.get("ALGORITMO", "cristian"))
    parser.add_argument("--node-id", type=int, required=True, choices=range(1, 6))
    parser.add_argument("--nodes", default=os.environ.get("NODES", DEFAULT_NODES))
    parser.add_argument("--bind", default="0.0.0.0")
    parser.add_argument("--offset", type=float, default=0.0)
    args = parser.parse_args()
    if args.alg not in ("cristian", "berkeley", "lamport", "vectores"):
        parser.error("ALGORITMO debe ser cristian, berkeley, lamport o vectores")
    nodes = parse_nodes(args.nodes)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((args.bind, nodes[args.node_id][1]))
        Node(args.node_id, args.alg, nodes, SimulatedClock(offset_s=args.offset), sock).run()


if __name__ == "__main__":
    main()
