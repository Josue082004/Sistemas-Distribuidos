from __future__ import annotations

from dataclasses import dataclass, field


def compare_vectors(v: list[int], w: list[int]) -> str:
    if len(v) != len(w):
        raise ValueError("Vectores de distinta dimensión")
    le = all(a <= b for a, b in zip(v, w))
    ge = all(a >= b for a, b in zip(v, w))
    if v == w:
        return "EQUAL"
    if le and not ge:
        return "BEFORE"
    if ge and not le:
        return "AFTER"
    return "CONCURRENT"


@dataclass
class VectorClock:
    index: int
    size: int = 3
    vector: list[int] = field(init=False)

    def __post_init__(self) -> None:
        if not (0 <= self.index < self.size):
            raise ValueError("index fuera de rango para el tamaño del vector")
        self.vector = [0] * self.size

    def local_event(self) -> list[int]:
        self.vector[self.index] += 1
        return list(self.vector)

    def prepare_send(self, dst_index: int, text: str) -> dict[str, object]:
        self.vector[self.index] += 1
        return {
            "alg": "vector",
            "src": self.index,
            "dst": dst_index,
            "vc": list(self.vector),
            "text": text,
        }

    def on_receive(self, msg: dict) -> list[int]:
        incoming = [int(x) for x in msg["vc"]]
        if len(incoming) != self.size:
            raise ValueError("Vector entrante con tamaño incompatible")
        self.vector = [max(a, b) for a, b in zip(self.vector, incoming)]
        self.vector[self.index] += 1
        return list(self.vector)
