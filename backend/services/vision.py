"""MobileNetV2 (ImageNet-1k V1) image classifier, loaded lazily on first use."""
from __future__ import annotations

import os
from io import BytesIO
from threading import Lock
from typing import Any

from config import TORCH_HOME

# Point torchvision at the weights shipped with this repository (no runtime download).
os.environ.setdefault("TORCH_HOME", TORCH_HOME)

_LOCK = Lock()
_MODEL = None
_WEIGHTS = None
_PREPROCESS = None
_CATEGORIES: list[str] = []
_ERROR: str | None = None


def status() -> dict[str, Any]:
    return {
        "ready": _MODEL is not None,
        "error": _ERROR,
        "model": "MobileNetV2",
        "weights": "IMAGENET1K_V1",
        "classes": 1000 if _CATEGORIES else 0,
    }


def load() -> None:
    global _MODEL, _WEIGHTS, _PREPROCESS, _CATEGORIES, _ERROR
    if _MODEL is not None:
        return
    with _LOCK:
        if _MODEL is not None:
            return
        try:
            import torch
            from torchvision.models import MobileNet_V2_Weights, mobilenet_v2

            weights = MobileNet_V2_Weights.IMAGENET1K_V1
            model = mobilenet_v2(weights=weights)
            model.eval()
            _MODEL = model
            _WEIGHTS = weights
            _PREPROCESS = weights.transforms()
            _CATEGORIES = list(weights.meta["categories"])
            _ERROR = None
            # Keep a reference so "torch" is clearly used for inference too.
            _MODEL._torch = torch
        except Exception as exc:  # noqa: BLE001 — surface load failures honestly
            _ERROR = str(exc)
            raise


def classify_bytes(data: bytes, top_k: int = 5) -> dict[str, Any]:
    from PIL import Image
    import torch

    load()
    assert _MODEL is not None and _PREPROCESS is not None
    top_k = max(1, min(int(top_k), 10))
    image = Image.open(BytesIO(data)).convert("RGB")
    tensor = _PREPROCESS(image).unsqueeze(0)
    with torch.no_grad():
        logits = _MODEL(tensor)
        probs = torch.nn.functional.softmax(logits, dim=1)[0]
    values, indices = torch.topk(probs, k=top_k)
    top = [
        {"label": _CATEGORIES[int(idx)], "confidence": round(float(val), 4)}
        for val, idx in zip(values, indices)
    ]
    return {
        "label": top[0]["label"],
        "confidence": top[0]["confidence"],
        "top_k": top,
        "image_width": image.size[0],
        "image_height": image.size[1],
        "model": "MobileNetV2",
        "weights": "IMAGENET1K_V1",
        "dataset": "ImageNet-1k (1000 classes)",
    }
