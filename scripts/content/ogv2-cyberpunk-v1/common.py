#!/usr/bin/env python3
"""Shared deterministic pixel-art helpers & strict verifier for Cyberpunk Neon City v1 (Carbon Medium)."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BUNDLE_DIR = ROOT / "tiledata" / "cyberpunk-ogv2-v1"
MODULAR_DIR = BUNDLE_DIR / "modular"
TERRAINS_DIR = BUNDLE_DIR / "terrains"
INDOOR_DIR = BUNDLE_DIR / "indoor"
PROPS_DIR = BUNDLE_DIR / "props"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, cols in raw.items():
        out[k] = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
    return out


RAMPS: dict[str, list[RGBA]] = load_ramps()
ALLOWED_RGB: set[RGB] = load_palette(PALETTE_PATH)
INV_RAMP: dict[RGB, tuple[str, int]] = {}
for _rname, _cols in RAMPS.items():
    for _i, _rgba in enumerate(_cols):
        INV_RAMP.setdefault(_rgba[:3], (_rname, _i))


def R(ramp: str, idx: int) -> RGBA:
    cols = RAMPS[ramp]
    c = cols[max(0, min(len(cols) - 1, idx))]
    if c[:3] not in ALLOWED_RGB or c[:3] == (0, 0, 0):
        raise ValueError(f"Invalid palette lookup {ramp}[{idx}] -> {c}")
    return c


def darken_px(rgba: RGBA, steps: int = 1) -> RGBA:
    if rgba[3] == 0:
        return rgba
    hit = INV_RAMP.get(rgba[:3])
    if not hit:
        return rgba
    rname, idx = hit
    return R(rname, max(0, idx - steps))


def hash2d(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((v ^ (v >> 16)) & 0xFFFF)


class Canvas:
    def __init__(self, w: int, h: int, bg: RGBA = TRANSPARENT) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        px = self.im.load()
        if px is None:
            raise RuntimeError("Failed to access PIL pixels")
        self.px = px

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def fill_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, lo), min(self.w - 1, hi) + 1):
            self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo), min(self.h - 1, hi) + 1):
            self.px[x, y] = c

    def stroke_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        self.hline(x0, x0 + w - 1, y0, c)
        self.hline(x0, x0 + w - 1, y0 + h - 1, c)
        self.vline(x0, y0, y0 + h - 1, c)
        self.vline(x0 + w - 1, y0, y0 + h - 1, c)


def save_png(im: Image.Image, filename: str, out_dir: Path = MODULAR_DIR) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(out_dir))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        im.save(tmp_path, format="PNG")
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
    rep = verify_sprite(target, ALLOWED_RGB, forbid_pure_black=True)
    if not rep.ok:
        raise RuntimeError(
            f"Palette/alpha/black violation in {filename}: pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
        )
    return target
