#!/usr/bin/env python3
"""Render a dark terminal-style PNG from a text file (for the journal)."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BG = (10, 12, 10)
FG = (232, 238, 224)
DIM = (154, 163, 146)
ACCENT = (118, 185, 0)
RED = (227, 93, 93)


def font(size: int, mono=True):
    candidates = [
        "/usr/share/fonts/truetype/ibm-plex/IBMPlexMono-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def render(text: str, out: Path, title: str = "terminal") -> None:
    body = font(16)
    lines = text.replace("\t", "    ").splitlines() or [""]
    # wrap very long lines
    wrapped = []
    for line in lines:
        while len(line) > 110:
            wrapped.append(line[:110])
            line = "      " + line[110:]
        wrapped.append(line)
    width = 980
    line_h = 22
    height = 48 + line_h * len(wrapped) + 28
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, width, 32), fill=(18, 22, 18))
    draw.ellipse((14, 10, 26, 22), fill=(227, 93, 93))
    draw.ellipse((34, 10, 46, 22), fill=(224, 176, 74))
    draw.ellipse((54, 10, 66, 22), fill=(118, 185, 0))
    draw.text((86, 8), title, font=font(13), fill=DIM)
    y = 48
    for line in wrapped:
        color = FG
        stripped = line.strip()
        if stripped.startswith("$") or stripped.startswith("===") or stripped.startswith("--"):
            color = ACCENT
        elif "HTTP 400" in line or "error" in line.lower() and "HTTP" in line:
            color = RED
        elif stripped.startswith("{") or stripped.startswith("["):
            color = FG
        draw.text((22, y), line, font=body, fill=color)
        y += line_h
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    src = Path(sys.argv[1])
    dest = Path(sys.argv[2])
    title = sys.argv[3] if len(sys.argv) > 3 else src.stem
    render(src.read_text(), dest, title)
