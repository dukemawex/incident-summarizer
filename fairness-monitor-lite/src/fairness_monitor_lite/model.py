from __future__ import annotations

import math
from dataclasses import dataclass

from .data import Dataset


@dataclass
class LogisticModel:
    weights: list[float]
    bias: float


def _sigmoid(v: float) -> float:
    return 1.0 / (1.0 + math.exp(-v))


def train_baseline_classifier(df: Dataset, lr: float = 0.05, epochs: int = 350) -> LogisticModel:
    w = [0.0, 0.0, 0.0]
    b = 0.0
    n = len(df["y"])

    for _ in range(epochs):
        grad_w = [0.0, 0.0, 0.0]
        grad_b = 0.0
        for i in range(n):
            x = [df["x1"][i], df["x2"][i], df["x3"][i]]
            y = df["y"][i]
            pred = _sigmoid(w[0] * x[0] + w[1] * x[1] + w[2] * x[2] + b)
            err = pred - y
            for j in range(3):
                grad_w[j] += err * x[j]
            grad_b += err
        for j in range(3):
            w[j] -= lr * grad_w[j] / n
        b -= lr * grad_b / n

    return LogisticModel(weights=w, bias=b)


def predict_labels(model: LogisticModel, df: Dataset, threshold: float = 0.5) -> list[int]:
    preds: list[int] = []
    for i in range(len(df["y"])):
        score = model.weights[0] * df["x1"][i] + model.weights[1] * df["x2"][i] + model.weights[2] * df["x3"][i] + model.bias
        prob = _sigmoid(score)
        preds.append(1 if prob >= threshold else 0)
    return preds
