from __future__ import annotations

import math
import random
from typing import TypedDict


class Dataset(TypedDict):
    x1: list[float]
    x2: list[float]
    x3: list[float]
    group: list[int]
    y: list[int]


FEATURE_COLUMNS = ["x1", "x2", "x3"]


def _sigmoid(v: float) -> float:
    return 1.0 / (1.0 + math.exp(-v))


def _build_dataset(n: int, seed: int, shift: bool) -> Dataset:
    rng = random.Random(seed)
    x1: list[float] = []
    x2: list[float] = []
    x3: list[float] = []
    group: list[int] = []
    y: list[int] = []

    for _ in range(n):
        g = 1 if rng.random() < 0.5 else 0
        if shift:
            f1 = rng.gauss(g * 0.9, 1.1)
            f2 = rng.gauss(0.1, 1.0)
            f3 = rng.gauss(-g * 0.35, 1.0)
            logit = 1.0 * f1 - 0.2 * f2 + 0.2 * f3 + 0.7 * g - 0.1
        else:
            f1 = rng.gauss(g * 0.4, 1.0)
            f2 = rng.gauss(0.0, 1.0)
            f3 = rng.gauss(-g * 0.2, 1.0)
            logit = 0.9 * f1 - 0.3 * f2 + 0.4 * f3 + 0.35 * g - 0.2

        p = _sigmoid(logit)
        label = 1 if rng.random() < p else 0

        x1.append(f1)
        x2.append(f2)
        x3.append(f3)
        group.append(g)
        y.append(label)

    return {"x1": x1, "x2": x2, "x3": x3, "group": group, "y": y}


def make_baseline_data(n: int = 1200, seed: int = 42) -> Dataset:
    return _build_dataset(n, seed, shift=False)


def make_shifted_data(n: int = 1200, seed: int = 777) -> Dataset:
    return _build_dataset(n, seed, shift=True)
