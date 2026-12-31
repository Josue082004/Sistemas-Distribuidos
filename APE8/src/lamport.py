from __future__ import annotations

from dataclasses import dataclass


@dataclass
class LamportClock:
    """Reloj lógico escalar para orden parcial causal de eventos."""

    node_id: str
    counter: int = 0

    def local_event(self, description: str) -> tuple[int, str]:
        self.counter += 1
        return self.counter, f"[{self.node_id} L={self.counter}] LOCAL: {description}"

    def prepare_send(self, dst: str, text: str) -> dict[str, int | str]:
        self.counter += 1
        return {
            "alg": "lamport",
            "src": self.node_id,
            "dst": dst,
            "ts": self.counter,
            "text": text,
        }

    def on_receive(self, msg: dict) -> tuple[int, str]:
        received_ts = int(msg["ts"])
        self.counter = max(self.counter, received_ts) + 1
        return (
            self.counter,
            f"[{self.node_id} L={self.counter}] RECV from {msg['src']} (ts={received_ts}): {msg['text']}",
        )
