"""Shared metric helpers used by the evaluation script and GET /api/metrics."""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
)


def compute_metrics(
    y_true: Iterable,
    y_pred: Iterable,
    labels: list[str],
    *,
    confidences: Iterable[float] | None = None,
) -> dict[str, Any]:
    y_true = list(y_true)
    y_pred = list(y_pred)
    acc = float(accuracy_score(y_true, y_pred))
    prec, rec, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, zero_division=0
    )
    macro_p, macro_r, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="macro", zero_division=0
    )
    weighted_p, weighted_r, weighted_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average="weighted", zero_division=0
    )
    matrix = confusion_matrix(y_true, y_pred, labels=labels).tolist()
    per_class = {}
    for i, name in enumerate(labels):
        per_class[name] = {
            "precision": round(float(prec[i]), 4),
            "recall": round(float(rec[i]), 4),
            "f1": round(float(f1[i]), 4),
            "support": int(support[i]),
        }
    result: dict[str, Any] = {
        "accuracy": round(acc, 4),
        "correct": int(sum(t == p for t, p in zip(y_true, y_pred))),
        "n_test": len(y_true),
        "labels": list(labels),
        "macro_precision": round(float(macro_p), 4),
        "macro_recall": round(float(macro_r), 4),
        "macro_f1": round(float(macro_f1), 4),
        "weighted_precision": round(float(weighted_p), 4),
        "weighted_recall": round(float(weighted_r), 4),
        "weighted_f1": round(float(weighted_f1), 4),
        "per_class": per_class,
        "confusion_matrix": matrix,
    }
    if confidences is not None:
        result["accuracy_by_confidence"] = _accuracy_by_confidence(y_true, y_pred, list(confidences))
    return result


def _accuracy_by_confidence(y_true: list, y_pred: list, confidences: list[float]) -> list[dict[str, Any]]:
    buckets = [(0.0, 0.5), (0.5, 0.7), (0.7, 0.9), (0.9, 1.01)]
    labels = ["< 0.5", "0.5–0.7", "0.7–0.9", "≥ 0.9"]
    groups: dict[str, list[bool]] = defaultdict(list)
    for truth, pred, conf in zip(y_true, y_pred, confidences):
        placed = False
        for (lo, hi), name in zip(buckets, labels):
            if lo <= float(conf) < hi:
                groups[name].append(truth == pred)
                placed = True
                break
        if not placed:
            groups[labels[-1]].append(truth == pred)
    out = []
    for name in labels:
        rows = groups.get(name, [])
        if not rows:
            out.append({"bucket": name, "n": 0, "accuracy": None})
        else:
            out.append(
                {
                    "bucket": name,
                    "n": len(rows),
                    "accuracy": round(float(np.mean(rows)), 4),
                }
            )
    return out
