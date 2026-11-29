#!/usr/bin/env python3
"""Strict Fable-City palette canvas and pixel-art primitives for Wave 3B outdoor structures."""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v4" / "outdoor_structs"


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols = [hex_to_rgb(h) for h in hexes]
        ramps[name] = cols
        for c in cols:
            if c != (0, 0, 0):
                allowed.add(c)
    return ramps, allowed


RAMPS, ALLOWED_RGB = load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    rgb = RAMPS[ramp][idx]
    assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Invalid color {ramp}[{idx}]={rgb}"
    return (rgb[0], rgb[1], rgb[2], 255)


TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[y][x] = TRANSPARENT
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb in ALLOWED_RGB, f"Off-palette RGB {rgb} at ({x},{y})"
                self.px[y][x] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, TRANSPARENT)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        flat = [col for row in self.px for col in row]
        im.putdata(flat)
        out_path = OUT_DIR / name
        im.save(out_path)
        return out_path


def hash2d(x: int, y: int, seed: int = 1337) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFFFFFFFF


def ashlar_stone_color(
    x: int,
    y: int,
    course_h: int = 4,
    block_w: int = 8,
    tone_shift: int = 0,
    warm_mix: bool = True,
    wrap_w: int = 64,
) -> tuple[int, int, int, int]:
    """Dressed Scottish limestone ashlar block shading with crisp mortar joints."""
    wx = x % wrap_w
    row = y // course_h
    cy = y % course_h
    stag = (block_w // 2) if (row % 2 == 1) else 0
    bx = (wx + stag) % block_w
    block_id = ((wx + stag) // block_w) % max(1, (wrap_w // block_w))
    h = hash2d(block_id, row, 71)

    # Mortar lines
    if cy == 0:
        return C("pavement", max(1, min(5, 2 + tone_shift)))
    if bx == 0:
        return C("pavement", max(1, min(5, 2 + tone_shift)))

    ramp = "stone" if (warm_mix and (h % 3 != 0)) else "pavement"
    base_idx = 3 + (1 if (h % 5 == 0) else (-1 if (h % 7 == 0) else 0)) + tone_shift
    if cy == 1 and bx < block_w - 1:
        base_idx += 1  # top bevel highlight of stone course
    elif cy == course_h - 1 and (h % 4 == 0):
        base_idx -= 1
    base_idx = max(1, min(6, base_idx))
    return C(ramp, base_idx)
