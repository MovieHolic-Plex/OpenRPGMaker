#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V29) — Hunter Gate Rune Armory & Relic Auction Hall Interiors.

Handcrafted 1-pass 3/4 modern-fantasy RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0, av=0, #000000=0`),
staged inside `tempfile.TemporaryDirectory()` and atomically installed via
`os.replace` into `tiledata/hunter-gate/ogv2-f180/pieces/` and `meta_v29.json`.

Strict visual & compliance rules:
  - Material-colored dark contours (`kuro[0]`, `ink[0]`, `navy[0]`, `steel[0]`,
    `darkwood[0]`, `red[0]`, `cha[0]`, `glass[0]`), zero `#000000` pure black.
  - Clear 3/4 top planes, sunlit top-left bevels, shaded right 3/4 depth returns,
    2-tone contact ground shadows (`kuro[0]` + `pavement[0]`) on floor items, and
    crisp wall cast shadows on `wall_mounted` (`hang: true`) items.
  - ZERO letters / text / numbers anywhere — pure pixel-art icons, runes & sparklines.

Generates 12 sprites + `tiledata/hunter-gate/ogv2-f180/meta_v29.json`:
  1.  hg-f18-in-mana-furnace-core     (3x3 = 48x48px, tall_furniture)
  2.  hg-f18-in-rune-engraving-bench  (3x2 = 48x32px, low_furniture)
  3.  hg-f18-in-legendary-sword-stand (3x2 = 48x32px, low_furniture)
  4.  hg-f18-in-armor-mannequin-trio  (3x2 = 48x32px, tall_furniture)
  5.  hg-f18-in-weapon-wall-display   (4x2 = 64x32px, wall_mounted, hang=True)
  6.  hg-f18-in-appraisal-counter     (4x2 = 64x32px, low_furniture)
  7.  hg-f18-in-auction-rostrum-stage (4x3 = 64x48px, tall_furniture)
  8.  hg-f18-in-velvet-bidding-seats  (4x2 = 64x32px, low_furniture)
  9.  hg-f18-in-crystal-ticker-board  (4x2 = 64x32px, wall_mounted, hang=True)
  10. hg-f18-in-bullion-safe-rack     (3x3 = 48x48px, tall_furniture)
  11. hg-f18-in-sealed-relic-pedestal (2x2 = 32x32px, tall_furniture)
  12. hg-f18-in-teller-glass-booth    (4x2 = 64x32px, tall_furniture)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v29.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Forbidden #000000 in ramp {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact binary-alpha RGBA canvas locked to hunter-gate.json."""

    def __init__(self, w: int, h: int) -> None:
        if w <= 0 or h <= 0 or w % 16 != 0 or h % 16 != 0:
            raise ValueError(f"Canvas size {w}x{h} must be multiples of 16")
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def rect_under(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                if row[x][3] == 0:
                    row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def floor_shadow(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """2-tone opaque contact ground shadow shifted bottom-right."""
        self.rect_under(x0 + 1, y0 + 1, x1 + 1, y1 + 1, C("pavement", 0))
        self.p(x0 + 1, y1 + 1, TRANSPARENT)
        self.rect_under(x0, y0, x1, y1, C("kuro", 0))

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def _draw_crystal_icon(
    cv: Canvas,
    x0: int,
    y0: int,
    dark: Color,
    mid: Color,
    bright: Color,
    spec: Color,
) -> None:
    """6x7 faceted hexagonal mana crystal icon (no letters/symbols)."""
    cv.hline(x0 + 2, x0 + 3, y0, dark)
    cv.hline(x0 + 1, x0 + 4, y0 + 1, dark)
    cv.rect(x0, y0 + 2, x0 + 5, y0 + 4, dark)
    cv.hline(x0 + 1, x0 + 4, y0 + 5, dark)
    cv.hline(x0 + 2, x0 + 3, y0 + 6, dark)
    cv.p(x0 + 2, y0 + 1, bright)
    cv.p(x0 + 3, y0 + 1, mid)
    cv.p(x0 + 1, y0 + 2, spec)
    cv.p(x0 + 2, y0 + 2, bright)
    cv.p(x0 + 3, y0 + 2, mid)
    cv.p(x0 + 4, y0 + 2, dark)
    cv.p(x0 + 1, y0 + 3, bright)
    cv.p(x0 + 2, y0 + 3, spec)
    cv.p(x0 + 3, y0 + 3, bright)
    cv.p(x0 + 4, y0 + 3, mid)
    cv.p(x0 + 1, y0 + 4, mid)
    cv.p(x0 + 2, y0 + 4, bright)
    cv.p(x0 + 3, y0 + 4, mid)
    cv.p(x0 + 4, y0 + 4, dark)
    cv.p(x0 + 2, y0 + 5, mid)
    cv.p(x0 + 3, y0 + 5, dark)


# =============================================================================
# 1. hg-f18-in-mana-furnace-core (3x3 = 48x48, tall_furniture)
# =============================================================================
def build_mana_furnace_core() -> Canvas:
    cv = Canvas(48, 48)
    cv.floor_shadow(5, 42, 44, 45)

    # --- Top octagonal titanium exhaust flue (x=16..30, y=1..6) ---
    cv.rect(16, 2, 30, 6, C("steel", 0))
    cv.hline(18, 28, 1, C("steel", 0))
    cv.hline(18, 28, 2, C("coolwhite", 4))
    cv.hline(19, 27, 3, C("glass", 4))
    cv.hline(21, 25, 3, C("glass", 6))
    cv.rect(17, 4, 22, 6, C("steel", 4))
    cv.vline(18, 4, 6, C("coolwhite", 4))
    cv.rect(23, 4, 26, 6, C("steel", 3))
    cv.rect(27, 4, 29, 6, C("steel", 1))
    cv.hline(16, 30, 6, C("cha", 4))
    cv.hline(17, 25, 6, C("orange", 4))
    cv.p(19, 6, C("orange", 5))

    # --- Flared 3/4 titanium canopy exhaust hood (y=7..15) ---
    for dy in range(7):
        y = 7 + dy
        lx = 13 - (dy * 8) // 6
        rx = 33 + (dy * 8) // 6
        split_x = 30 + (dy * 5) // 6
        cv.hline(lx - 1, rx + 1, y, C("steel", 0))
        for x in range(lx, rx + 1):
            if x < lx + 3:
                col = C("coolwhite", 4) if dy < 4 else C("steel", 5)
            elif x < 21:
                col = C("steel", 5) if (x + dy) % 4 != 0 else C("ibushi", 5)
            elif x < split_x:
                col = C("steel", 4) if dy < 4 else C("steel", 3)
            elif x == split_x:
                col = C("steel", 5)
            else:
                col = C("steel", 2) if x < rx - 1 else C("steel", 1)
            cv.p(x, y, col)
    cv.rect(4, 13, 43, 15, C("steel", 0))
    cv.hline(5, 35, 13, C("coolwhite", 4))
    cv.hline(36, 42, 13, C("steel", 3))
    cv.hline(5, 35, 14, C("steel", 3))
    cv.hline(36, 42, 14, C("steel", 1))
    for vx in (8, 13, 18, 23, 28, 32):
        cv.hline(vx, vx + 2, 14, C("glass", 5))
        cv.p(vx + 1, 14, C("white", 6))
    for rx in (6, 34, 41):
        cv.p(rx, 13, C("orange", 4))

    # --- Main armored furnace chamber (x=4..43, y=16..35) ---
    cv.rect(4, 16, 43, 35, C("kuro", 0))
    for y in range(16, 35):
        for x in range(5, 36):
            n = hnoise(x, y, 29)
            if y in (21, 28):
                col = C("steel", 1)
            elif x < 9:
                col = C("steel", 4) if n > 90 else C("steel", 3)
            else:
                col = C("steel", 3) if n > 110 else C("steel", 2)
            cv.p(x, y, col)
    cv.vline(5, 16, 34, C("steel", 5))
    cv.vline(36, 16, 35, C("steel", 4))
    for y in range(16, 35):
        for x in range(37, 43):
            cv.p(x, y, C("steel", 1) if (x + y) % 3 else C("kuro", 2))

    # Side high-pressure brass mana conduit pipes & handwheel
    cv.vline(38, 17, 34, C("cha", 5))
    cv.vline(39, 17, 34, C("orange", 3))
    cv.vline(41, 18, 33, C("teal", 3))
    cv.vline(41, 21, 28, C("glass", 5))
    cv.box(39, 23, 42, 26, C("red", 2))
    cv.p(40, 24, C("red", 4))
    cv.p(41, 25, C("orange", 4))

    # --- Left instrumentation panel: twin pressure gauges & sight tube ---
    for gy, needle_col in ((18, C("red", 3)), (25, C("teal", 4))):
        cv.rect(6, gy, 10, gy + 4, C("cha", 2))
        cv.hline(7, 9, gy, C("orange", 4))
        cv.vline(6, gy + 1, gy + 3, C("orange", 4))
        cv.rect(7, gy + 1, 9, gy + 3, C("coolwhite", 5))
        cv.p(8, gy + 2, C("kuro", 1))
        cv.p(9, gy + 1, needle_col)
    cv.rect(7, 31, 9, 34, C("steel", 0))
    cv.vline(8, 31, 33, C("glass", 6))
    cv.p(8, 34, C("blue", 4))

    # --- Arched Arcane Hearth & Roaring Cyan-Blue Mana Flames (x=12..33, y=17..34) ---
    cv.rect(12, 18, 33, 34, C("stone", 1))
    cv.hline(14, 31, 17, C("stone", 4))
    cv.hline(13, 32, 18, C("stone", 3))
    cv.vline(12, 19, 33, C("stone", 4))
    cv.vline(13, 19, 33, C("stone", 2))
    cv.vline(32, 19, 33, C("stone", 2))
    cv.vline(33, 19, 33, C("stone", 0))
    cv.rect(21, 16, 24, 18, C("steel", 2))
    cv.p(22, 17, C("white", 6))
    cv.p(23, 17, C("glass", 5))

    cv.rect(14, 19, 31, 33, C("ink", 0))
    cv.hline(14, 31, 19, C("navy", 1))
    cv.vline(14, 20, 32, C("navy", 1))
    cv.vline(31, 20, 32, C("navy", 1))

    flame_heights = [
        4, 6, 9, 11, 8, 12, 13, 10, 13, 14, 11, 12, 9, 11, 7, 5
    ]
    for i, fh in enumerate(flame_heights):
        fx = 15 + i
        top_y = 32 - fh
        for y in range(top_y, 33):
            depth = 32 - y
            frac = depth / max(1, fh)
            if frac > 0.84:
                col = C("blue", 3)
            elif frac > 0.64:
                col = C("blue", 4) if i % 2 == 0 else C("teal", 3)
            elif frac > 0.42:
                col = C("glass", 5) if (i + y) % 2 == 0 else C("teal", 4)
            elif frac > 0.20:
                col = C("glass", 6)
            else:
                col = C("white", 6) if 3 <= i <= 12 else C("glass", 6)
            cv.p(fx, y, col)
    for sx, sy in ((17, 21), (20, 19), (24, 19), (27, 20), (29, 22)):
        cv.p(sx, sy, C("glass", 6))
    cv.hline(14, 31, 33, C("blue", 4))
    for gx in range(15, 31, 3):
        cv.vline(gx, 31, 33, C("kuro", 1))
        cv.p(gx + 1, 33, C("white", 6))

    # --- 3/4 Foreground Hearth Apron & Glowing Ingot Crucible (y=34..43) ---
    cv.rect(4, 34, 43, 43, C("kuro", 0))
    for y in range(34, 39):
        for x in range(5, 38):
            if 13 <= x <= 31 and y <= 36:
                col = C("glass", 4) if y == 34 else C("tile", 4)
            else:
                col = C("steel", 4) if y == 34 else C("steel", 3)
            cv.p(x, y, col)
        for x in range(38, 43):
            cv.p(x, y, C("steel", 2))
    cv.rect(5, 39, 37, 42, C("steel", 2))
    cv.hline(5, 37, 39, C("steel", 4))
    cv.rect(38, 39, 42, 42, C("steel", 1))
    for bx in (7, 13, 20, 35):
        cv.p(bx, 41, C("orange", 4))

    # Tongs & two glowing cyan-gold rune ingots
    cv.hline(7, 12, 37, C("kuro", 2))
    cv.hline(7, 11, 36, C("steel", 4))
    for ix, iy in ((11, 35), (16, 36)):
        cv.rect(ix, iy, ix + 4, iy + 2, C("blue", 2))
        cv.hline(ix, ix + 3, iy, C("white", 6))
        cv.hline(ix + 1, ix + 4, iy + 1, C("glass", 5))
        cv.p(ix + 2, iy + 1, C("orange", 5))

    # Glowing Ingot Crucible Pot
    cv.rect(24, 33, 35, 42, C("kuro", 0))
    cv.hline(25, 34, 31, C("kuro", 0))
    cv.rect(25, 32, 34, 34, C("kuro", 2))
    cv.hline(26, 33, 32, C("glass", 5))
    cv.hline(27, 32, 32, C("white", 6))
    cv.hline(26, 33, 33, C("teal", 5))
    cv.hline(28, 31, 33, C("white", 6))
    for y in range(35, 42):
        cv.p(25, y, C("steel", 3))
        cv.hline(26, 31, y, C("kuro", 2))
        cv.hline(32, 34, y, C("kuro", 1))
    cv.hline(26, 33, 37, C("glass", 5))
    cv.hline(27, 31, 37, C("white", 6))
    cv.hline(25, 34, 42, C("kuro", 1))

    return cv


# =============================================================================
# 2. hg-f18-in-rune-engraving-bench (3x2 = 48x32, low_furniture)
# =============================================================================
def build_rune_engraving_bench() -> Canvas:
    cv = Canvas(48, 32)
    cv.floor_shadow(4, 27, 45, 29)

    # --- 3/4 Workbench Top Surface (x=3..43, y=7..17) ---
    cv.rect(3, 7, 43, 18, C("steel", 0))
    cv.hline(4, 39, 7, C("coolwhite", 4))
    cv.hline(40, 42, 7, C("steel", 4))
    cv.vline(4, 8, 16, C("coolwhite", 4))
    cv.hline(4, 39, 17, C("steel", 4))
    cv.hline(40, 42, 17, C("steel", 2))
    for y in range(8, 17):
        for x in range(6, 39):
            col = C("navy", 1) if (x + y) % 4 != 0 else C("tile", 1)
            cv.p(x, y, col)
    cv.hline(6, 38, 8, C("navy", 0))
    cv.rect(39, 8, 42, 16, C("steel", 3))
    cv.vline(42, 8, 16, C("steel", 2))
    for bx, by in ((5, 8), (39, 8), (5, 16), (39, 16)):
        cv.p(bx, by, C("orange", 4))

    # --- Lower 3/4 Armored Cabinet Apron, Tool Drawers & Heavy Legs (y=18..28) ---
    cv.rect(3, 18, 43, 28, C("kuro", 0))
    cv.rect(4, 18, 38, 26, C("steel", 2))
    cv.vline(4, 18, 27, C("steel", 4))
    cv.vline(5, 18, 27, C("steel", 3))
    cv.box(7, 19, 20, 25, C("steel", 0))
    cv.rect(8, 20, 19, 21, C("steel", 3))
    cv.hline(12, 15, 20, C("coolwhite", 5))
    cv.rect(8, 23, 19, 24, C("steel", 3))
    cv.hline(12, 15, 23, C("coolwhite", 5))
    cv.box(22, 19, 36, 25, C("steel", 0))
    cv.rect(23, 20, 35, 24, C("navy", 1))
    cv.hline(24, 29, 21, C("glass", 5))
    cv.p(25, 21, C("white", 6))
    cv.hline(24, 28, 23, C("steel", 4))
    cv.rect(32, 21, 34, 23, C("orange", 4))
    cv.p(33, 22, C("green", 4))
    cv.rect(4, 26, 7, 28, C("steel", 1))
    cv.vline(4, 26, 28, C("steel", 3))
    cv.rect(35, 26, 38, 28, C("steel", 1))
    cv.vline(39, 18, 27, C("steel", 3))
    cv.rect(40, 18, 42, 27, C("steel", 1))
    for ly in (20, 22, 24):
        cv.hline(40, 41, ly, C("kuro", 0))

    # --- Clamped Glowing Rune-Inscribed Dagger Blade on Benchtop ---
    for cx in (15, 26):
        cv.rect(cx, 10, cx + 2, 15, C("steel", 0))
        cv.hline(cx, cx + 2, 10, C("orange", 4))
        cv.hline(cx, cx + 2, 15, C("orange", 3))
    cv.rect(9, 12, 12, 13, C("red", 2))
    cv.p(8, 12, C("orange", 5))
    cv.vline(13, 10, 15, C("orange", 4))
    cv.p(13, 11, C("orange", 5))
    cv.hline(14, 29, 11, C("white", 6))
    cv.hline(14, 30, 12, C("coolwhite", 4))
    cv.hline(14, 29, 13, C("steel", 4))
    cv.p(31, 12, C("white", 6))
    for rx in (17, 19, 21, 24, 28):
        cv.p(rx, 12, C("glass", 6) if rx != 21 else C("white", 6))
    cv.p(20, 12, C("teal", 4))
    cv.p(25, 12, C("blue", 4))

    # --- Precision Mana-Laser Engraving Arm ---
    cv.rect(6, 5, 11, 10, C("steel", 0))
    cv.rect(7, 6, 10, 9, C("steel", 4))
    cv.hline(7, 10, 6, C("coolwhite", 4))
    cv.hline(7, 10, 9, C("orange", 4))
    cv.rect(8, 2, 22, 4, C("steel", 0))
    cv.hline(9, 21, 1, C("steel", 0))
    cv.hline(9, 21, 2, C("coolwhite", 5))
    cv.hline(9, 21, 3, C("glass", 5))
    cv.p(14, 2, C("orange", 4))
    cv.rect(20, 3, 23, 7, C("steel", 0))
    cv.rect(21, 3, 22, 5, C("steel", 5))
    cv.hline(21, 22, 6, C("orange", 5))
    cv.hline(21, 22, 7, C("blue", 4))
    cv.vline(21, 8, 12, C("white", 6))
    cv.vline(22, 8, 11, C("glass", 5))
    cv.p(20, 11, C("glass", 6))
    cv.p(22, 11, C("white", 6))

    # --- Jeweler's Articulated Magnifying Lens ---
    cv.line(31, 8, 30, 5, C("steel", 4))
    cv.box(25, 4, 30, 8, C("cha", 2))
    cv.hline(26, 29, 4, C("orange", 5))
    cv.vline(25, 5, 7, C("orange", 4))
    cv.hline(26, 29, 8, C("orange", 3))
    cv.rect(26, 5, 29, 7, C("glass", 4))
    cv.p(26, 5, C("white", 6))
    cv.p(27, 5, C("glass", 6))
    cv.p(28, 6, C("glass", 5))

    # --- Crystal Chisels on Right Benchtop ---
    chisel_tips = [C("glass", 6), C("pink", 4), C("green", 4), C("orange", 5)]
    for i, tip_col in enumerate(chisel_tips):
        cy = 9 + i * 2 if i < 3 else 15
        if cy <= 15:
            cv.p(33, cy, tip_col)
            cv.p(34, cy, C("steel", 5))
            cv.hline(35, 37, cy, C("wood", 4))
            cv.p(38, cy, C("orange", 3))

    return cv


# =============================================================================
# 3. hg-f18-in-legendary-sword-stand (3x2 = 48x32, low_furniture)
# =============================================================================
def build_legendary_sword_stand() -> Canvas:
    cv = Canvas(48, 32)
    cv.floor_shadow(4, 27, 45, 29)

    # --- Upper Illuminated Reinforced Glass & Dark-Gold Vitrine ---
    cv.rect(3, 3, 43, 19, C("cha", 0))
    cv.hline(5, 41, 2, C("cha", 0))
    cv.rect(5, 3, 39, 7, C("glass", 1))
    cv.rect(40, 4, 42, 18, C("glass", 0))
    cv.hline(5, 39, 3, C("orange", 5))
    cv.hline(5, 39, 7, C("orange", 4))
    cv.line(4, 7, 5, 3, C("orange", 5))
    cv.line(39, 7, 41, 3, C("orange", 4))
    cv.vline(4, 7, 18, C("orange", 4))
    cv.vline(39, 7, 18, C("orange", 4))
    cv.vline(42, 4, 18, C("cha", 5))
    cv.line(9, 6, 13, 4, C("glass", 5))
    cv.line(11, 6, 15, 4, C("white", 5))
    cv.line(27, 6, 31, 4, C("glass", 5))

    # --- Tiered Crimson Velvet Cushions Inside Vitrine ---
    cv.rect(5, 8, 38, 12, C("red", 1))
    cv.hline(6, 37, 8, C("red", 3))
    cv.hline(6, 37, 12, C("cha", 5))
    cv.rect(5, 13, 38, 17, C("red", 2))
    cv.hline(6, 37, 13, C("red", 3))
    cv.hline(5, 38, 18, C("glass", 5))
    for lx in (9, 17, 25, 33):
        cv.p(lx, 18, C("white", 6))

    # --- Upper Tier: S-Rank Rune Greatsword ---
    cv.p(7, 9, C("blue", 4))
    cv.p(7, 10, C("orange", 5))
    cv.hline(8, 11, 9, C("darkwood", 3))
    cv.hline(8, 11, 10, C("cha", 5))
    cv.rect(12, 8, 14, 11, C("orange", 4))
    cv.p(12, 8, C("orange", 5))
    cv.p(13, 9, C("white", 6))
    cv.p(13, 10, C("glass", 6))
    cv.hline(15, 35, 9, C("white", 6))
    cv.hline(15, 34, 10, C("coolwhite", 3))
    cv.p(36, 9, C("white", 6))
    for rx in (17, 20, 23, 26, 29, 32):
        cv.p(rx, 9, C("glass", 6))
        cv.p(rx + 1, 10, C("teal", 4))

    # --- Lower Tier: Demon-King Twin Curved Daggers ---
    cv.hline(8, 10, 15, C("orange", 4))
    cv.p(8, 14, C("red", 4))
    cv.vline(11, 14, 16, C("orange", 5))
    cv.hline(12, 18, 14, C("navy", 2))
    cv.hline(13, 20, 15, C("kuro", 1))
    cv.hline(13, 19, 14, C("pink", 4))
    cv.p(16, 14, C("white", 6))
    cv.p(20, 14, C("pink", 5))
    cv.p(21, 14, C("white", 6))

    cv.hline(34, 36, 15, C("orange", 4))
    cv.p(36, 14, C("red", 4))
    cv.vline(33, 14, 16, C("orange", 5))
    cv.hline(26, 32, 14, C("navy", 2))
    cv.hline(24, 31, 15, C("kuro", 1))
    cv.hline(25, 31, 15, C("pink", 4))
    cv.p(28, 14, C("white", 6))
    cv.p(24, 14, C("white", 6))
    cv.p(25, 14, C("pink", 5))

    cv.line(7, 16, 9, 14, C("white", 5))
    cv.line(35, 11, 37, 9, C("glass", 6))

    # --- Lower Dark-Navy & Gold Museum Plinth ---
    cv.rect(3, 19, 43, 28, C("navy", 0))
    cv.hline(4, 39, 19, C("orange", 4))
    cv.hline(40, 42, 19, C("cha", 5))
    cv.rect(4, 20, 39, 27, C("navy", 1))
    cv.vline(4, 20, 27, C("navy", 3))
    cv.box(6, 21, 18, 26, C("cha", 5))
    cv.hline(7, 17, 21, C("orange", 4))
    cv.box(25, 21, 37, 26, C("cha", 5))
    cv.hline(26, 36, 21, C("orange", 4))
    cv.rect(20, 22, 23, 25, C("orange", 4))
    cv.hline(21, 22, 21, C("orange", 5))
    cv.p(21, 23, C("white", 6))
    cv.p(22, 23, C("glass", 5))
    cv.rect(40, 20, 42, 27, C("darkwood", 1))
    cv.vline(40, 20, 27, C("cha", 4))

    return cv


# =============================================================================
# 4. hg-f18-in-armor-mannequin-trio (3x2 = 48x32, tall_furniture)
# =============================================================================
def build_armor_mannequin_trio() -> Canvas:
    cv = Canvas(48, 32)
    cv.floor_shadow(3, 28, 46, 30)

    # --- 3/4 Raised Tactical Steel Platform ---
    cv.rect(2, 22, 45, 29, C("kuro", 0))
    cv.hline(4, 43, 21, C("kuro", 0))
    for y in range(22, 26):
        cv.hline(
            4 if y == 22 else 3,
            41,
            y,
            C("steel", 4) if y == 22 else C("steel", 3),
        )
        cv.hline(42, 44, y, C("steel", 2))
    for ux in (7, 20, 33):
        cv.hline(ux, ux + 6, 24, C("glass", 5))
        cv.hline(ux + 1, ux + 5, 23, C("teal", 3))
        cv.hline(ux + 2, ux + 4, 24, C("white", 6))
    cv.rect(3, 26, 41, 28, C("steel", 1))
    cv.hline(3, 41, 26, C("steel", 5))
    cv.rect(42, 26, 44, 28, C("kuro", 1))
    for bx in (8, 21, 34):
        cv.hline(bx, bx + 4, 27, C("orange", 4))

    # --- Mannequin 1 (Left): Heavy Paladin Plate ---
    cv.rect(8, 3, 12, 7, C("steel", 0))
    cv.hline(9, 11, 2, C("orange", 5))
    cv.rect(9, 3, 11, 6, C("coolwhite", 5))
    cv.p(9, 3, C("white", 6))
    cv.hline(9, 11, 5, C("glass", 6))
    cv.p(10, 6, C("glass", 5))
    cv.rect(5, 8, 15, 14, C("steel", 0))
    cv.hline(6, 14, 7, C("steel", 0))
    cv.rect(6, 8, 8, 11, C("white", 6))
    cv.hline(6, 8, 11, C("orange", 4))
    cv.rect(12, 8, 14, 11, C("coolwhite", 3))
    cv.hline(12, 14, 11, C("orange", 3))
    cv.rect(8, 8, 12, 14, C("coolwhite", 4))
    cv.vline(9, 8, 13, C("white", 6))
    cv.p(10, 10, C("blue", 4))
    cv.p(10, 9, C("glass", 6))
    cv.hline(8, 12, 14, C("orange", 4))
    cv.rect(5, 12, 6, 16, C("steel", 4))
    cv.rect(14, 12, 15, 16, C("steel", 2))
    cv.rect(7, 15, 13, 23, C("steel", 0))
    cv.rect(9, 15, 11, 19, C("blue", 3))
    cv.p(10, 18, C("orange", 5))
    cv.rect(8, 16, 8, 22, C("coolwhite", 5))
    cv.rect(12, 16, 12, 22, C("steel", 3))
    cv.p(8, 23, C("steel", 4))
    cv.p(12, 23, C("steel", 3))

    # --- Mannequin 2 (Center): Shadow Assassin Coat ---
    cv.p(23, 2, C("kuro", 0))
    cv.hline(22, 24, 3, C("navy", 2))
    cv.rect(20, 4, 26, 7, C("kuro", 0))
    cv.rect(21, 4, 25, 6, C("navy", 1))
    cv.p(21, 4, C("navy", 3))
    cv.p(22, 5, C("pink", 5))
    cv.p(24, 5, C("pink", 4))
    cv.rect(18, 8, 28, 17, C("kuro", 0))
    cv.rect(19, 8, 27, 16, C("navy", 1))
    cv.vline(19, 8, 15, C("navy", 3))
    cv.vline(20, 9, 15, C("kuro", 3))
    cv.line(20, 9, 26, 14, C("wood", 3))
    cv.p(23, 10, C("pink", 5))
    cv.p(23, 11, C("red", 3))
    cv.hline(20, 26, 14, C("cha", 4))
    cv.p(21, 14, C("orange", 5))
    cv.p(25, 14, C("pink", 4))
    cv.rect(19, 16, 27, 21, C("kuro", 0))
    cv.rect(20, 16, 22, 20, C("navy", 2))
    cv.rect(24, 16, 26, 20, C("navy", 1))
    cv.rect(20, 21, 21, 23, C("kuro", 2))
    cv.rect(25, 21, 26, 23, C("kuro", 1))

    # --- Mannequin 3 (Right): Ranger Exo-Vest ---
    cv.line(39, 7, 41, 3, C("steel", 0))
    cv.line(39, 6, 40, 3, C("steel", 5))
    cv.p(41, 2, C("glass", 6))
    cv.rect(34, 3, 38, 7, C("foliage", 0))
    cv.hline(35, 37, 3, C("moss", 4))
    cv.hline(35, 37, 4, C("foliage", 3))
    cv.hline(35, 37, 5, C("orange", 5))
    cv.p(35, 5, C("white", 6))
    cv.hline(35, 37, 6, C("kuro", 2))
    cv.rect(31, 8, 41, 16, C("kuro", 0))
    cv.rect(32, 8, 34, 11, C("steel", 4))
    cv.rect(38, 8, 40, 11, C("steel", 3))
    cv.rect(34, 8, 38, 15, C("foliage", 3))
    cv.vline(34, 8, 14, C("foliage", 5))
    cv.p(35, 10, C("green", 5))
    cv.p(37, 10, C("green", 4))
    cv.hline(33, 39, 14, C("cha", 5))
    cv.p(34, 14, C("orange", 4))
    cv.p(38, 14, C("orange", 4))
    cv.rect(33, 16, 39, 23, C("kuro", 0))
    cv.rect(34, 16, 35, 21, C("moss", 3))
    cv.rect(37, 16, 38, 21, C("moss", 2))
    cv.p(34, 19, C("steel", 5))
    cv.p(37, 19, C("steel", 4))
    cv.hline(34, 35, 22, C("kuro", 2))
    cv.hline(37, 38, 22, C("kuro", 1))

    return cv


# =============================================================================
# 5. hg-f18-in-weapon-wall-display (4x2 = 64x32, wall_mounted, hang=True)
# =============================================================================
def build_weapon_wall_display() -> Canvas:
    cv = Canvas(64, 32)
    cv.rect(4, 28, 61, 29, C("kuro", 0))
    cv.hline(5, 61, 30, C("stone", 0))
    cv.vline(61, 5, 29, C("kuro", 0))

    # --- Backlit Titanium Wall Showcase Frame ---
    cv.rect(2, 2, 60, 28, C("steel", 0))
    cv.hline(3, 58, 2, C("coolwhite", 4))
    cv.hline(3, 58, 3, C("steel", 5))
    cv.hline(3, 58, 4, C("steel", 3))
    cv.vline(58, 3, 27, C("steel", 4))
    cv.rect(59, 4, 60, 27, C("steel", 1))
    cv.hline(3, 58, 26, C("steel", 4))
    cv.hline(3, 58, 27, C("steel", 2))
    cv.vline(3, 3, 26, C("coolwhite", 4))

    for y in range(5, 26):
        base = C("navy", 0) if y % 2 == 0 else C("tile", 0)
        cv.hline(4, 57, y, base)
    cv.hline(4, 57, 5, C("glass", 5))
    cv.hline(5, 56, 6, C("blue", 2))
    cv.hline(4, 57, 25, C("glass", 4))
    cv.vline(4, 5, 25, C("glass", 5))
    cv.vline(57, 5, 25, C("glass", 4))
    for dx in (25, 42):
        cv.vline(dx, 5, 25, C("steel", 3))
        cv.vline(dx + 1, 5, 25, C("kuro", 0))
    for bx, by in ((4, 3), (25, 3), (42, 3), (57, 3), (4, 26), (57, 26)):
        cv.p(bx, by, C("orange", 4))

    # --- Bay 1: Rune Spear + Tactical Crossbow ---
    cv.p(9, 10, C("steel", 4))
    cv.p(17, 10, C("steel", 4))
    cv.hline(6, 17, 9, C("wood", 4))
    cv.hline(6, 17, 10, C("darkwood", 2))
    cv.p(6, 9, C("orange", 4))
    cv.p(16, 11, C("red", 4))
    cv.p(17, 12, C("red", 3))
    cv.p(18, 8, C("orange", 5))
    cv.p(18, 10, C("orange", 4))
    cv.hline(19, 23, 9, C("white", 6))
    cv.hline(19, 22, 8, C("glass", 5))
    cv.hline(19, 21, 10, C("coolwhite", 4))

    cv.line(15, 18, 19, 14, C("coolwhite", 3))
    cv.line(15, 19, 19, 23, C("coolwhite", 3))
    cv.line(21, 16, 19, 13, C("steel", 5))
    cv.line(21, 21, 19, 24, C("steel", 4))
    cv.vline(21, 17, 20, C("orange", 4))
    cv.rect(7, 18, 20, 19, C("steel", 3))
    cv.rect(7, 19, 11, 21, C("wood", 3))
    cv.hline(13, 22, 18, C("glass", 6))
    cv.p(23, 18, C("white", 6))

    # --- Bay 2: Pair of Arcane Power Gauntlets ---
    for gx, core_hi, core_mid in (
        (28, C("white", 6), C("glass", 5)),
        (35, C("white", 6), C("orange", 5)),
    ):
        cv.rect(gx, 9, gx + 4, 22, C("steel", 0))
        cv.hline(gx + 1, gx + 3, 8, C("steel", 5))
        cv.p(gx + 1, 9, C("white", 6))
        cv.p(gx + 3, 9, C("coolwhite", 4))
        cv.rect(gx + 1, 10, gx + 3, 14, C("steel", 4))
        cv.hline(gx + 1, gx + 3, 11, C("orange", 4))
        cv.p(gx + 2, 12, core_hi)
        cv.p(gx + 1, 12, core_mid)
        cv.p(gx + 3, 12, core_mid)
        cv.rect(gx + 1, 15, gx + 3, 21, C("coolwhite", 4))
        cv.vline(gx + 3, 15, 21, C("steel", 3))
        cv.hline(gx, gx + 4, 21, C("orange", 4))

    # --- Bay 3: Rune Bucklers ---
    for y in range(8, 19):
        for x in range(44, 55):
            dx = x - 49
            dy = y - 13
            d2 = dx * dx + dy * dy
            if d2 <= 27:
                if d2 >= 19:
                    col = C("orange", 5) if (dx + dy) < 0 else C("cha", 5)
                elif d2 <= 2:
                    col = C("white", 6) if (dx <= 0 and dy <= 0) else C("glass", 5)
                elif d2 <= 6:
                    col = C("orange", 4)
                else:
                    col = C("blue", 4) if (dx + dy) < 0 else C("blue", 2)
                cv.p(x, y, col)
    cv.rect(51, 17, 55, 22, C("red", 2))
    cv.box(50, 16, 56, 23, C("cha", 4))
    cv.hline(51, 55, 16, C("orange", 4))
    cv.vline(50, 17, 22, C("orange", 4))
    cv.p(52, 18, C("red", 4))
    cv.p(53, 19, C("white", 6))
    cv.p(53, 20, C("orange", 5))

    return cv


# =============================================================================
# 6. hg-f18-in-appraisal-counter (4x2 = 64x32, low_furniture)
# =============================================================================
def build_appraisal_counter() -> Canvas:
    cv = Canvas(64, 32)
    cv.floor_shadow(3, 27, 62, 29)

    # --- 3/4 Polished Dark-Navy & Brass Counter Top ---
    cv.rect(2, 6, 60, 17, C("darkwood", 0))
    cv.hline(3, 56, 6, C("orange", 4))
    cv.hline(57, 59, 6, C("cha", 5))
    cv.vline(3, 7, 16, C("orange", 4))
    cv.hline(3, 56, 16, C("orange", 4))
    cv.hline(57, 59, 16, C("cha", 4))
    cv.hline(3, 56, 17, C("wood", 2))
    for y in range(7, 16):
        for x in range(4, 57):
            s = x + y * 2
            if s in (26, 27, 52):
                col = C("navy", 3)
            else:
                col = C("navy", 2) if (x + y) % 5 == 0 else C("navy", 1)
            cv.p(x, y, col)
    cv.rect(57, 7, 59, 15, C("darkwood", 2))

    # --- Lower 3/4 Paneled Navy & Brass Counter Facade ---
    cv.rect(2, 18, 60, 28, C("navy", 0))
    cv.rect(3, 18, 56, 26, C("navy", 1))
    cv.vline(3, 18, 26, C("navy", 3))
    for cx0, cx1 in ((5, 19), (22, 37), (40, 54)):
        cv.box(cx0, 19, cx1, 25, C("cha", 5))
        cv.hline(cx0, cx1, 19, C("orange", 4))
        cv.vline(cx0, 19, 25, C("orange", 4))
    cv.rect(28, 21, 31, 23, C("orange", 4))
    cv.p(29, 20, C("orange", 5))
    cv.p(30, 20, C("orange", 5))
    cv.p(29, 22, C("white", 6))
    cv.p(30, 22, C("glass", 5))
    cv.hline(4, 55, 27, C("orange", 4))
    cv.hline(6, 30, 27, C("orange", 5))
    for sx in (7, 21, 38, 52):
        cv.p(sx, 26, C("cha", 6))
    cv.vline(57, 18, 27, C("cha", 5))
    cv.rect(58, 18, 59, 27, C("darkwood", 1))

    # --- Countertop Props ---
    # 1) Armored Relic Lockbox
    cv.rect(5, 5, 13, 13, C("steel", 0))
    cv.rect(6, 6, 12, 9, C("steel", 4))
    cv.hline(6, 12, 6, C("coolwhite", 4))
    cv.rect(6, 10, 12, 12, C("steel", 2))
    cv.vline(6, 6, 12, C("orange", 4))
    cv.vline(12, 6, 12, C("cha", 5))
    cv.p(9, 10, C("orange", 5))
    cv.p(9, 11, C("green", 4))

    # 2) Crimson Velvet Inspection Mat & Gems
    cv.rect(20, 8, 39, 15, C("cha", 3))
    cv.rect(21, 9, 38, 14, C("red", 1))
    cv.hline(21, 38, 9, C("red", 2))
    for kx, ky in ((20, 8), (39, 8), (20, 15), (39, 15)):
        cv.p(kx, ky, C("orange", 4))
    cv.rect(23, 10, 25, 12, C("glass", 5))
    cv.p(23, 10, C("white", 6))
    cv.p(25, 12, C("blue", 4))
    cv.rect(28, 11, 29, 13, C("pink", 4))
    cv.p(28, 11, C("white", 6))
    cv.p(30, 12, C("navy", 4))
    cv.rect(32, 10, 34, 12, C("orange", 4))
    cv.p(33, 11, C("red", 4))
    cv.p(32, 10, C("white", 6))
    cv.line(35, 13, 37, 10, C("coolwhite", 4))

    # 3) Jeweler's Articulated Mana-Loupe Lamp
    cv.rect(15, 8, 18, 11, C("cha", 2))
    cv.hline(16, 17, 8, C("orange", 4))
    cv.line(16, 8, 15, 3, C("orange", 4))
    cv.line(15, 3, 20, 2, C("orange", 5))
    cv.box(19, 2, 24, 6, C("orange", 4))
    cv.hline(20, 23, 2, C("orange", 5))
    cv.rect(20, 3, 23, 5, C("glass", 5))
    cv.p(20, 3, C("white", 6))
    cv.p(21, 4, C("white", 6))

    # 4) Brass Crystal Precision Balance Scale
    cv.rect(46, 12, 51, 14, C("cha", 2))
    cv.hline(47, 50, 12, C("orange", 5))
    cv.hline(46, 51, 13, C("orange", 4))
    cv.vline(48, 2, 12, C("orange", 5))
    cv.vline(49, 3, 12, C("cha", 5))
    cv.hline(43, 54, 4, C("orange", 5))
    cv.p(43, 3, C("orange", 4))
    cv.p(54, 3, C("orange", 4))
    cv.line(43, 5, 41, 9, C("cha", 6))
    cv.line(43, 5, 45, 9, C("cha", 5))
    cv.hline(41, 45, 10, C("orange", 4))
    cv.hline(42, 44, 9, C("glass", 6))
    cv.p(43, 8, C("white", 6))
    cv.line(54, 5, 52, 9, C("cha", 6))
    cv.line(54, 5, 55, 9, C("cha", 5))
    cv.hline(52, 55, 10, C("orange", 4))
    cv.p(53, 9, C("orange", 5))
    cv.p(54, 9, C("cha", 6))

    return cv


# =============================================================================
# 7. hg-f18-in-auction-rostrum-stage (4x3 = 64x48, tall_furniture)
# =============================================================================
def build_auction_rostrum_stage() -> Canvas:
    cv = Canvas(64, 48)
    cv.floor_shadow(3, 40, 62, 43)
    cv.floor_shadow(21, 43, 42, 46)

    # --- 3/4 Raised Crimson-Carpeted & Gold-Trimmed Stage ---
    cv.rect(2, 17, 60, 41, C("darkwood", 0))
    cv.hline(4, 58, 16, C("darkwood", 0))
    for y in range(17, 35):
        for x in range(4, 58):
            n = hnoise(x, y, 77)
            if y == 17 or y == 34 or x == 4 or x == 57:
                col = C("orange", 4) if (x + y) % 2 == 0 else C("cha", 5)
            elif y == 18 or y == 33 or x == 5 or x == 56:
                col = C("red", 0)
            else:
                if 32 <= x <= 50 and 23 <= y <= 31:
                    col = C("red", 3) if n > 80 else C("red", 2)
                else:
                    col = C("red", 2) if n > 95 else C("red", 1)
            cv.p(x, y, col)

    cv.rect(3, 35, 57, 40, C("darkwood", 2))
    cv.hline(3, 57, 35, C("orange", 4))
    cv.hline(3, 57, 40, C("cha", 4))
    for fx in (7, 15, 45, 53):
        cv.rect(fx, 37, fx + 2, 38, C("orange", 4))
        cv.p(fx + 1, 37, C("aka", 7))
    cv.vline(58, 18, 40, C("cha", 5))
    cv.rect(59, 18, 60, 40, C("darkwood", 1))

    # --- Central 3-Step Crimson & Brass Grand Stairs ---
    for step in range(3):
        sy = 34 + step * 4
        cv.rect(21, sy, 40, sy + 3, C("darkwood", 0))
        cv.rect(22, sy, 23, sy + 2, C("wood", 4))
        cv.rect(38, sy, 39, sy + 2, C("wood", 2))
        cv.rect(24, sy, 37, sy + 1, C("red", 3))
        cv.hline(24, 37, sy + 2, C("orange", 4))
        cv.hline(25, 34, sy + 2, C("orange", 5))

    # --- Velvet Stanchion Posts Flanking Stage Back ---
    for px in (6, 55):
        cv.vline(px, 11, 20, C("orange", 4))
        cv.p(px, 10, C("orange", 5))
        cv.hline(px - 1, px + 1, 20, C("cha", 5))

    # --- Left Focal: Mahogany Auctioneer Gavel Podium ---
    cv.rect(10, 26, 24, 28, C("red", 0))
    cv.rect(10, 10, 22, 26, C("darkwood", 0))
    cv.rect(9, 9, 23, 14, C("darkwood", 0))
    cv.rect(10, 10, 21, 13, C("floorwood", 3))
    cv.hline(10, 21, 10, C("floorwood", 4))
    cv.vline(22, 10, 13, C("wood", 2))
    cv.rect(11, 11, 15, 13, C("coolwhite", 5))
    cv.hline(12, 14, 12, C("steel", 3))
    cv.line(12, 10, 11, 6, C("orange", 4))
    cv.hline(11, 13, 6, C("steel", 5))
    cv.rect(17, 11, 20, 12, C("wood", 2))
    cv.hline(17, 19, 9, C("wood", 4))
    cv.p(18, 9, C("orange", 5))
    cv.line(18, 10, 21, 12, C("floorwood", 4))
    cv.rect(11, 15, 19, 25, C("wood", 2))
    cv.vline(11, 15, 25, C("wood", 4))
    cv.rect(20, 15, 21, 25, C("darkwood", 1))
    cv.box(13, 16, 18, 23, C("orange", 4))
    cv.rect(15, 18, 16, 21, C("orange", 5))
    cv.p(15, 19, C("white", 6))
    cv.hline(10, 21, 26, C("orange", 4))

    # --- Right-Center Focal: Spotlighted Glass Relic Pedestal ---
    cv.rect(34, 27, 52, 29, C("red", 0))
    cv.rect(34, 3, 49, 18, C("cha", 0))
    cv.hline(36, 48, 2, C("cha", 0))
    cv.rect(36, 3, 46, 6, C("glass", 2))
    cv.hline(36, 46, 3, C("orange", 5))
    cv.hline(35, 46, 6, C("orange", 4))
    cv.vline(35, 6, 17, C("orange", 4))
    cv.vline(46, 6, 17, C("orange", 4))
    cv.vline(48, 4, 17, C("cha", 5))
    for y in range(7, 17):
        for x in range(36, 46):
            cv.p(x, y, C("glass", 1) if 38 <= x <= 43 else C("glass", 0))
        cv.p(47, y, C("glass", 0))
    cv.line(37, 5, 39, 3, C("white", 6))
    cv.line(36, 11, 38, 9, C("glass", 5))
    cv.rect(37, 15, 44, 16, C("red", 2))
    cv.hline(36, 46, 17, C("glass", 6))
    cv.hline(38, 43, 12, C("orange", 4))
    cv.hline(38, 43, 11, C("orange", 5))
    cv.p(38, 9, C("orange", 5))
    cv.p(40, 8, C("white", 6))
    cv.p(41, 8, C("orange", 5))
    cv.p(43, 9, C("orange", 5))
    cv.rect(40, 10, 41, 11, C("glass", 6))
    cv.p(40, 10, C("white", 6))
    cv.p(41, 11, C("red", 4))

    cv.rect(34, 18, 49, 28, C("stone", 0))
    cv.hline(35, 46, 18, C("orange", 5))
    cv.hline(47, 48, 18, C("cha", 5))
    for y in range(19, 26):
        cv.p(36, y, C("white", 6))
        cv.p(37, y, C("coolwhite", 4))
        cv.p(38, y, C("white", 5))
        cv.p(39, y, C("coolwhite", 3))
        cv.p(40, y, C("coolwhite", 5))
        cv.p(41, y, C("coolwhite", 3))
        cv.p(42, y, C("coolwhite", 4))
        cv.p(43, y, C("stone", 4))
        cv.p(44, y, C("stone", 4))
        cv.p(45, y, C("stone", 3))
        cv.hline(46, 47, y, C("stone", 2))
    cv.hline(35, 46, 26, C("white", 5))
    cv.hline(47, 48, 26, C("stone", 3))
    cv.hline(35, 46, 27, C("orange", 4))
    cv.hline(47, 48, 27, C("cha", 4))

    return cv


# =============================================================================
# 8. hg-f18-in-velvet-bidding-seats (4x2 = 64x32, low_furniture)
# =============================================================================
def build_velvet_bidding_seats() -> Canvas:
    cv = Canvas(64, 32)
    cv.floor_shadow(4, 27, 61, 29)
    cv.rect(4, 23, 59, 27, C("kuro", 0))

    for i in range(4):
        sx = 5 + i * 13
        cv.rect(sx - 1, 5, sx + 11, 16, C("darkwood", 0))
        cv.hline(sx + 1, sx + 9, 4, C("darkwood", 0))
        cv.hline(sx + 2, sx + 8, 5, C("wood", 5))
        cv.hline(sx, sx + 10, 6, C("wood", 3))
        cv.p(sx + 5, 4, C("orange", 4))

        for y in range(7, 16):
            for x in range(sx, sx + 11):
                lx = x - sx
                if y == 7:
                    col = C("red", 3) if lx < 7 else C("red", 2)
                elif (lx in (3, 7) and y in (9, 13)) or (lx == 5 and y == 11):
                    col = C("red", 0)
                elif (lx in (2, 6) and y in (8, 12)) or (lx == 4 and y == 10):
                    col = C("red", 4)
                else:
                    col = C("red", 2) if lx < 8 else C("red", 1)
                cv.p(x, y, col)

        cv.rect(sx - 1, 16, sx + 11, 23, C("darkwood", 0))
        cv.rect(sx, 16, sx + 10, 19, C("red", 3))
        cv.hline(sx, sx + 8, 16, C("red", 2))
        cv.hline(sx + 1, sx + 7, 17, C("red", 4))
        cv.hline(sx, sx + 10, 20, C("cha", 5))
        cv.hline(sx, sx + 7, 20, C("orange", 4))
        cv.rect(sx, 21, sx + 10, 22, C("red", 1))
        cv.hline(sx, sx + 10, 23, C("wood", 2))

    arm_xs = [3, 16, 29, 42, 55]
    paddle_gems = [C("glass", 5), C("red", 4), C("blue", 4), C("green", 4)]
    for idx, ax in enumerate(arm_xs):
        is_right_end = idx == 4
        aw = 4 if is_right_end else 2
        cv.rect(ax, 11, ax + aw, 27, C("darkwood", 0))
        cv.hline(ax, ax + 1, 12, C("wood", 5))
        cv.rect(ax, 13, ax + 1, 15, C("wood", 3))
        if is_right_end:
            cv.rect(57, 7, 59, 26, C("darkwood", 1))
            cv.vline(57, 7, 26, C("wood", 3))
            cv.box(58, 14, 59, 23, C("cha", 4))
        cv.hline(ax, ax + 1, 16, C("orange", 5))
        cv.vline(ax, 17, 26, C("wood", 3))
        cv.vline(ax + 1, 17, 26, C("darkwood", 2))
        cv.hline(ax, ax + 1, 27, C("orange", 4))

        if idx < 4:
            px = ax + 1
            cv.rect(px, 14, px + 3, 17, C("cha", 3))
            cv.rect(px + 1, 13, px + 3, 15, C("orange", 5))
            cv.p(px + 2, 14, paddle_gems[idx])
            cv.p(px + 1, 16, C("wood", 4))

    return cv


# =============================================================================
# 9. hg-f18-in-crystal-ticker-board (4x2 = 64x32, wall_mounted, hang=True)
# =============================================================================
def build_crystal_ticker_board() -> Canvas:
    cv = Canvas(64, 32)
    cv.rect(4, 28, 61, 29, C("kuro", 0))
    cv.hline(5, 61, 30, C("stone", 0))
    cv.vline(61, 5, 29, C("kuro", 0))

    cv.rect(2, 2, 60, 28, C("steel", 0))
    cv.hline(3, 58, 2, C("coolwhite", 4))
    cv.hline(3, 58, 3, C("steel", 5))
    cv.hline(3, 58, 4, C("cha", 5))
    cv.hline(4, 32, 4, C("orange", 4))
    cv.vline(58, 3, 27, C("steel", 4))
    cv.rect(59, 4, 60, 27, C("steel", 1))
    cv.vline(3, 3, 27, C("coolwhite", 4))
    cv.hline(3, 58, 27, C("steel", 3))

    for y in range(5, 27):
        cv.hline(4, 57, y, C("ink", 0) if y % 2 == 0 else C("glass", 0))
    cv.rect(30, 5, 31, 26, C("steel", 1))
    cv.vline(30, 5, 26, C("steel", 2))
    cv.rect(4, 15, 57, 16, C("steel", 1))
    cv.hline(4, 57, 15, C("steel", 2))

    def draw_sparkline(
        x_start: int,
        y_bottom: int,
        ys: list[int],
        fill_col: Color,
        grid_col: Color,
        line_col: Color,
        tip_col: Color,
    ) -> None:
        for gx in range(x_start, x_start + len(ys), 4):
            cv.p(gx, y_bottom - 6, grid_col)
            cv.p(gx, y_bottom - 3, grid_col)
        for idx, py in enumerate(ys):
            x = x_start + idx
            for fy in range(py + 1, y_bottom + 1):
                cv.p(x, fy, fill_col)
        for idx in range(len(ys) - 1):
            cv.line(
                x_start + idx,
                ys[idx],
                x_start + idx + 1,
                ys[idx + 1],
                line_col,
            )
        cv.p(x_start + len(ys) - 1, ys[-1], tip_col)

    _draw_crystal_icon(
        cv, 6, 7, C("blue", 3), C("glass", 4), C("glass", 6), C("white", 6)
    )
    draw_sparkline(
        14,
        13,
        [12, 12, 11, 11, 12, 10, 9, 9, 10, 8, 8, 9, 7, 6, 6],
        C("teal", 1),
        C("navy", 1),
        C("glass", 6),
        C("white", 6),
    )

    _draw_crystal_icon(
        cv, 33, 7, C("cha", 3), C("orange", 3), C("orange", 5), C("white", 6)
    )
    draw_sparkline(
        41,
        13,
        [12, 11, 11, 10, 11, 10, 9, 8, 9, 9, 8, 7, 8, 7, 6],
        C("cha", 1),
        C("navy", 1),
        C("orange", 5),
        C("white", 6),
    )

    _draw_crystal_icon(
        cv, 6, 18, C("pink", 1), C("pink", 3), C("pink", 5), C("white", 6)
    )
    draw_sparkline(
        14,
        24,
        [18, 18, 19, 19, 18, 20, 21, 20, 21, 22, 21, 22, 23, 23, 24],
        C("red", 0),
        C("navy", 1),
        C("pink", 4),
        C("red", 5),
    )

    _draw_crystal_icon(
        cv, 33, 18, C("foliage", 2), C("foliage", 4), C("green", 5), C("white", 6)
    )
    draw_sparkline(
        41,
        24,
        [23, 23, 22, 21, 22, 21, 20, 20, 21, 19, 19, 18, 19, 18, 17],
        C("foliage", 1),
        C("navy", 1),
        C("green", 5),
        C("white", 6),
    )

    return cv


# =============================================================================
# 10. hg-f18-in-bullion-safe-rack (3x3 = 48x48, tall_furniture)
# =============================================================================
def build_bullion_safe_rack() -> Canvas:
    cv = Canvas(48, 48)
    cv.floor_shadow(5, 43, 44, 46)

    cv.rect(4, 3, 43, 44, C("kuro", 0))
    cv.hline(6, 41, 2, C("kuro", 0))
    for y in range(3, 9):
        lx = 6 if y == 3 else 5
        cv.hline(lx, 37, y, C("coolwhite", 4) if y == 3 else C("steel", 4))
        cv.hline(38, 42, y, C("steel", 2))
    cv.hline(5, 37, 8, C("steel", 5))
    cv.hline(5, 37, 9, C("orange", 4))

    cv.rect(5, 9, 6, 43, C("steel", 4))
    cv.vline(5, 9, 43, C("coolwhite", 4))
    cv.rect(36, 9, 37, 43, C("steel", 3))
    cv.rect(38, 9, 42, 43, C("steel", 1))
    cv.vline(38, 9, 43, C("steel", 2))
    for sy in (14, 21, 28, 35, 41):
        cv.hline(39, 41, sy, C("steel", 3))
        cv.p(40, sy - 1, C("orange", 4))

    cv.rect(7, 10, 35, 42, C("ink", 0))
    for y in range(10, 43, 4):
        cv.hline(7, 35, y, C("kuro", 1))

    def gold_bar(bx: int, by: int) -> None:
        cv.hline(bx, bx + 3, by, C("orange", 5))
        cv.p(bx, by, C("white", 6))
        cv.hline(bx, bx + 2, by + 1, C("orange", 4))
        cv.p(bx + 3, by + 1, C("cha", 4))
        cv.hline(bx, bx + 3, by + 2, C("cha", 2))

    # Shelf 1: Gold Bullion Pyramids
    for px0 in (8, 22):
        for k in range(3):
            gold_bar(px0 + k * 4, 17)
        for k in range(2):
            gold_bar(px0 + 2 + k * 4, 14)
        gold_bar(px0 + 4, 11)
    cv.hline(7, 35, 20, C("steel", 5))
    cv.hline(7, 35, 21, C("steel", 2))

    # Shelf 2: Sealed Cases of S-Rank Mana Crystals
    cv.box(8, 23, 20, 31, C("steel", 4))
    cv.hline(8, 20, 23, C("coolwhite", 4))
    cv.rect(9, 24, 19, 30, C("navy", 0))
    for cx in (10, 14, 17):
        cv.vline(cx, 25, 29, C("glass", 6))
        cv.vline(cx + 1, 26, 29, C("blue", 4))
        cv.p(cx, 25, C("white", 6))
    cv.p(11, 31, C("orange", 4))
    cv.p(17, 31, C("orange", 4))

    cv.box(22, 23, 34, 31, C("steel", 4))
    cv.hline(22, 34, 23, C("coolwhite", 4))
    cv.rect(23, 24, 33, 30, C("kuro", 0))
    for cx, c_hi, c_lo in (
        (24, C("red", 4), C("red", 2)),
        (28, C("pink", 5), C("pink", 2)),
        (31, C("red", 5), C("pink", 3)),
    ):
        cv.vline(cx, 25, 29, c_hi)
        cv.vline(cx + 1, 26, 29, c_lo)
        cv.p(cx, 25, C("white", 6))
    cv.p(25, 31, C("orange", 4))
    cv.p(31, 31, C("orange", 4))

    cv.hline(7, 35, 32, C("steel", 5))
    cv.hline(7, 35, 33, C("steel", 2))

    # Shelf 3: Bullion Vault Chest + Mana-Core Canisters
    cv.rect(8, 36, 20, 42, C("navy", 1))
    cv.box(8, 36, 20, 42, C("cha", 5))
    cv.hline(9, 19, 36, C("orange", 4))
    gold_bar(10, 34)
    gold_bar(15, 34)
    cv.rect(13, 38, 15, 40, C("orange", 5))
    for kx, glow_hi, glow_lo in (
        (23, C("glass", 6), C("teal", 4)),
        (29, C("green", 5), C("foliage", 4)),
    ):
        cv.rect(kx, 34, kx + 4, 42, C("steel", 2))
        cv.hline(kx + 1, kx + 3, 34, C("orange", 4))
        cv.vline(kx + 1, 35, 41, C("coolwhite", 4))
        cv.vline(kx + 2, 36, 40, glow_hi)
        cv.p(kx + 2, 36, C("white", 6))
        cv.vline(kx + 3, 36, 40, glow_lo)
        cv.hline(kx, kx + 4, 42, C("steel", 4))

    cv.hline(5, 37, 43, C("steel", 3))
    for bx in (6, 15, 27, 36):
        cv.p(bx, 43, C("orange", 4))

    return cv


# =============================================================================
# 11. hg-f18-in-sealed-relic-pedestal (2x2 = 32x32, tall_furniture)
# =============================================================================
def build_sealed_relic_pedestal() -> Canvas:
    cv = Canvas(32, 32)
    cv.floor_shadow(5, 27, 27, 29)

    cv.rect(7, 3, 24, 16, C("glass", 0))
    cv.hline(9, 23, 2, C("cha", 2))
    cv.rect(9, 3, 21, 6, C("glass", 2))
    cv.hline(9, 21, 3, C("orange", 5))
    cv.hline(8, 21, 6, C("orange", 4))
    cv.line(11, 5, 13, 3, C("white", 6))
    cv.line(13, 5, 15, 3, C("glass", 5))
    cv.vline(7, 6, 16, C("orange", 4))
    cv.vline(21, 6, 16, C("orange", 4))
    cv.vline(24, 4, 16, C("cha", 5))
    cv.rect(22, 4, 23, 16, C("glass", 1))
    for rx, ry in ((8, 6), (21, 6), (8, 15), (21, 15)):
        cv.p(rx, ry, C("glass", 6))

    cv.rect(9, 14, 20, 15, C("red", 2))
    cv.hline(10, 19, 14, C("red", 3))
    cv.hline(13, 16, 7, C("orange", 5))
    cv.p(14, 6, C("white", 6))
    cv.p(15, 6, C("red", 4))
    cv.hline(12, 17, 9, C("orange", 5))
    cv.p(12, 9, C("white", 6))
    cv.rect(12, 10, 17, 11, C("orange", 4))
    cv.rect(14, 10, 15, 11, C("red", 4))
    cv.p(14, 10, C("white", 6))
    cv.p(15, 10, C("pink", 5))
    cv.vline(14, 12, 13, C("orange", 5))
    cv.vline(15, 12, 13, C("cha", 5))
    cv.hline(13, 16, 14, C("orange", 5))
    cv.line(9, 12, 11, 10, C("glass", 5))

    cv.rect(6, 16, 25, 28, C("stone", 0))
    cv.hline(7, 22, 16, C("glass", 6))
    cv.hline(7, 22, 17, C("orange", 5))
    cv.hline(23, 24, 17, C("cha", 5))
    for y in range(18, 26):
        cv.p(8, y, C("white", 6))
        cv.p(9, y, C("coolwhite", 4))
        cv.p(10, y, C("white", 6))
        cv.p(11, y, C("coolwhite", 3))
        cv.p(12, y, C("white", 5))
        cv.p(13, y, C("coolwhite", 3))
        cv.p(14, y, C("coolwhite", 5))
        cv.p(15, y, C("coolwhite", 3))
        cv.p(16, y, C("coolwhite", 4))
        cv.p(17, y, C("stone", 4))
        cv.p(18, y, C("coolwhite", 3))
        cv.p(19, y, C("stone", 3))
        cv.p(20, y, C("stone", 4))
        cv.p(21, y, C("stone", 3))
        cv.hline(22, 23, y, C("stone", 2))
    cv.rect(5, 26, 26, 28, C("stone", 0))
    cv.hline(6, 22, 26, C("white", 5))
    cv.hline(23, 25, 26, C("stone", 3))
    cv.hline(6, 22, 27, C("orange", 4))
    cv.hline(23, 25, 27, C("cha", 4))

    return cv


# =============================================================================
# 12. hg-f18-in-teller-glass-booth (4x2 = 64x32, tall_furniture)
# =============================================================================
def build_teller_glass_booth() -> Canvas:
    cv = Canvas(64, 32)
    cv.floor_shadow(3, 27, 62, 29)

    cv.rect(3, 2, 59, 15, C("steel", 0))
    cv.hline(4, 56, 2, C("coolwhite", 4))
    cv.hline(57, 58, 2, C("steel", 3))
    cv.hline(4, 56, 3, C("steel", 4))
    cv.hline(4, 56, 4, C("orange", 4))
    cv.hline(57, 58, 4, C("cha", 5))
    cv.hline(16, 18, 3, C("glass", 6))
    cv.hline(43, 45, 3, C("green", 5))

    cv.rect(4, 5, 5, 14, C("steel", 4))
    cv.rect(30, 5, 32, 14, C("steel", 4))
    cv.vline(32, 5, 14, C("steel", 2))
    cv.rect(56, 5, 57, 14, C("steel", 3))
    cv.rect(58, 3, 59, 15, C("steel", 1))

    for wx0, wx1 in ((6, 29), (33, 55)):
        for y in range(5, 14):
            for x in range(wx0, wx1 + 1):
                cv.p(x, y, C("glass", 2) if (x + y) % 7 != 0 else C("glass", 3))
        cv.line(wx0 + 2, 10, wx0 + 6, 6, C("glass", 5))
        cv.line(wx0 + 4, 10, wx0 + 8, 6, C("white", 5))
        cv.line(wx1 - 6, 11, wx1 - 3, 8, C("glass", 5))
        icx = (wx0 + wx1) // 2
        cv.box(icx - 1, 7, icx + 1, 9, C("orange", 4))
        cv.p(icx, 8, C("kuro", 1))
        cv.p(icx - 1, 7, C("orange", 5))
        cv.rect(icx - 4, 12, icx + 4, 14, C("kuro", 0))
        cv.hline(icx - 3, icx + 3, 12, C("orange", 4))

    cv.rect(2, 14, 60, 18, C("steel", 0))
    cv.rect(3, 14, 56, 17, C("coolwhite", 3))
    cv.hline(3, 56, 14, C("white", 5))
    cv.hline(3, 56, 18, C("orange", 4))
    cv.rect(57, 14, 59, 18, C("stone", 2))

    for icx in (17, 44):
        cv.rect(icx - 4, 14, icx + 4, 16, C("steel", 2))
        cv.hline(icx - 3, icx + 3, 15, C("steel", 4))

    cv.rect(6, 13, 11, 16, C("steel", 1))
    for bx in (7, 9):
        cv.rect(bx, 13, bx + 1, 15, C("moss", 4))
        cv.p(bx, 13, C("green", 5))
        cv.p(bx + 1, 14, C("orange", 5))
    cv.rect(23, 14, 27, 16, C("cha", 3))
    cv.hline(24, 26, 14, C("orange", 5))
    cv.p(24, 14, C("white", 6))
    cv.hline(24, 27, 15, C("orange", 4))

    cv.rect(34, 13, 39, 16, C("navy", 0))
    cv.p(35, 14, C("white", 6))
    cv.p(35, 15, C("glass", 5))
    cv.p(37, 14, C("pink", 5))
    cv.p(38, 15, C("orange", 5))
    cv.rect(50, 14, 55, 16, C("steel", 1))
    cv.hline(51, 54, 15, C("glass", 6))
    cv.p(52, 15, C("white", 6))

    cv.rect(2, 19, 60, 28, C("kuro", 0))
    cv.rect(3, 19, 56, 27, C("navy", 1))
    cv.vline(3, 19, 27, C("steel", 4))
    cv.vline(30, 19, 27, C("steel", 3))
    cv.vline(31, 19, 27, C("kuro", 0))
    for px0, px1, emb_x in ((5, 28, 16), (33, 54, 43)):
        cv.box(px0, 20, px1, 26, C("steel", 3))
        cv.hline(px0, px1, 20, C("coolwhite", 4))
        cv.rect(emb_x, 22, emb_x + 2, 24, C("orange", 4))
        cv.p(emb_x + 1, 22, C("orange", 5))
        cv.p(emb_x + 1, 23, C("glass", 5))
    cv.vline(57, 19, 27, C("steel", 3))
    cv.rect(58, 19, 59, 27, C("steel", 1))

    return cv


# =============================================================================
# Metadata & Atomic Runner
# =============================================================================

METADATA_V29: list[dict[str, Any]] = [
    {
        "id": "hg-f18-in-mana-furnace-core",
        "name": "청염 마력 단조 용광로",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "armory",
            "rune-forge",
            "mana-furnace",
            "cyan-flame",
            "crucible",
            "tall-furniture",
        ],
        "description": "티타늄 배기 후드와 압력 게이지, 맹렬히 타오르는 청염 마력 화덕 및 백청색 용융 주괴 도가니를 갖춘 3/4 마력 단조 용광로",
    },
    {
        "id": "hg-f18-in-rune-engraving-bench",
        "name": "룬 각인 정밀 세공대",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "armory",
            "rune-forge",
            "engraving-bench",
            "mana-laser",
            "workbench",
            "low-furniture",
        ],
        "description": "정밀 마력 레이저 각인 암과 확대 루페, 바이스에 고정되어 푸른 룬이 새겨지는 단검 및 크리스탈 조각정이 놓인 3/4 장갑 강철 세공대",
    },
    {
        "id": "hg-f18-in-legendary-sword-stand",
        "name": "S급 성유물 도검 진열대",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "armory",
            "auction-hall",
            "display-case",
            "s-rank",
            "rune-blade",
            "low-furniture",
        ],
        "description": "다크골드 프레임 강화유리 진열장 안 진홍색 벨벳 쿠션 위에 S급 룬 대검과 마왕의 쌍단검 한 쌍이 조명 아래 진열된 성유물 도검 진열대",
    },
    {
        "id": "hg-f18-in-armor-mannequin-trio",
        "name": "헌터 배틀수트 마네킹 3구",
        "type": "tall_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "armory",
            "mannequin",
            "battlesuit",
            "paladin-plate",
            "assassin-coat",
            "tall-furniture",
        ],
        "description": "시안 업라이트가 점등된 강철 연단 위에 중갑 팔라딘 플레이트, 그림자 암살자 코트, 레인저 엑소 베스트 전투복 마네킹 3구가 거치된 진열대",
    },
    {
        "id": "hg-f18-in-weapon-wall-display",
        "name": "벽걸이 룬 병기 쇼케이스",
        "type": "wall_mounted",
        "w": 4,
        "h": 2,
        "hang": True,
        "tags": [
            "hunter-gate",
            "indoor",
            "armory",
            "wall-mounted",
            "hanging",
            "weapon-rack",
            "spear",
            "crossbow",
            "gauntlet",
            "buckler",
        ],
        "description": "시안 백라이트가 둘린 티타늄 벽걸이 쇼케이스에 룬 장창, 전술 석궁, 아케인 파워 건틀릿 한 쌍과 룬 버클러 방패가 정돈된 벽걸이 병기장",
    },
    {
        "id": "hg-f18-in-appraisal-counter",
        "name": "마정석·아티팩트 감정 카운터",
        "type": "low_furniture",
        "w": 4,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "relic-exchange",
            "auction-hall",
            "appraisal-counter",
            "precision-scale",
            "mana-loupe",
            "low-furniture",
        ],
        "description": "연마된 다크네이비·황동 카운터 위에 진홍색 감정 매트와 마정석 원석, 보석용 마나 루페 조명, 황동 정밀 천칭 저울 및 보안 금고함이 놓인 감정 카운터",
    },
    {
        "id": "hg-f18-in-auction-rostrum-stage",
        "name": "성유물 경매장 중앙 연단",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "auction-hall",
            "rostrum",
            "stage",
            "podium",
            "gavel",
            "relic-pedestal",
            "tall-furniture",
        ],
        "description": "진홍색 카펫과 금장 테두리로 마감된 중앙 계단식 경매 연단 위에 마호가니 의사봉 연설대와 스포트라이트를 받는 강화유리 성유물 좌대가 놓인 중앙 연단",
    },
    {
        "id": "hg-f18-in-velvet-bidding-seats",
        "name": "VIP 경매 벨벳 좌석열",
        "type": "low_furniture",
        "w": 4,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "auction-hall",
            "vip-seating",
            "velvet-chair",
            "bidding-paddle",
            "low-furniture",
        ],
        "description": "다이아몬드 퀼팅 진홍색 벨벳 등받이와 조각된 마호가니·황동 팔걸이, 무문자 황금 입찰 패들이 놓인 보조 거치대를 갖춘 4연석 VIP 경매 좌석열",
    },
    {
        "id": "hg-f18-in-crystal-ticker-board",
        "name": "마정석 시세 전광 보드",
        "type": "wall_mounted",
        "w": 4,
        "h": 2,
        "hang": True,
        "tags": [
            "hunter-gate",
            "indoor",
            "relic-exchange",
            "auction-hall",
            "wall-mounted",
            "hanging",
            "ticker-board",
            "sparkline",
            "mana-crystal",
        ],
        "description": "다크 글래스 전광 보드 4분할 화면에 청색·황금·자수정·에메랄드 마정석 결정 아이콘과 등락 스파크라인 차트만 순수 그래픽으로 표시된 무문자 시세 전광판",
    },
    {
        "id": "hg-f18-in-bullion-safe-rack",
        "name": "금괴·마정석 금고 보관장",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "relic-exchange",
            "vault",
            "safe-rack",
            "gold-bullion",
            "mana-crystal",
            "tall-furniture",
        ],
        "description": "리벳 중량 강철 금고 선반 3단에 반짝이는 순금 골드바 피라미드와 S급 청색·진홍 마정석 특수 봉인 케이스, 마나 코어 실린더가 적재된 금고 보관장",
    },
    {
        "id": "hg-f18-in-sealed-relic-pedestal",
        "name": "방탄유리 봉인 아티팩트 좌대",
        "type": "tall_furniture",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "auction-hall",
            "relic-exchange",
            "pedestal",
            "bulletproof-glass",
            "monarch-relic",
            "tall-furniture",
        ],
        "description": "세로 홈이 조각된 백색 대리석과 황동 기둥 좌대 위 조명 방탄유리 큐브 안에 진홍빛 루비 군주의 성배와 부유하는 황금 반지가 봉인된 아티팩트 좌대",
    },
    {
        "id": "hg-f18-in-teller-glass-booth",
        "name": "마정석 환전소 방탄 창구",
        "type": "tall_furniture",
        "w": 4,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "relic-exchange",
            "teller-booth",
            "security-glass",
            "exchange-counter",
            "tall-furniture",
        ],
        "description": "황동 인터컴과 패스스루 트레이가 달린 2연장 방탄 보안유리 상부 격벽과 현금 다발·금괴·마정석 트레이가 놓인 장갑 환전소 창구 카운터",
    },
]

BUILDERS: list[tuple[str, Callable[[], Canvas], tuple[int, int]]] = [
    ("hg-f18-in-mana-furnace-core.png", build_mana_furnace_core, (48, 48)),
    ("hg-f18-in-rune-engraving-bench.png", build_rune_engraving_bench, (48, 32)),
    ("hg-f18-in-legendary-sword-stand.png", build_legendary_sword_stand, (48, 32)),
    ("hg-f18-in-armor-mannequin-trio.png", build_armor_mannequin_trio, (48, 32)),
    ("hg-f18-in-weapon-wall-display.png", build_weapon_wall_display, (64, 32)),
    ("hg-f18-in-appraisal-counter.png", build_appraisal_counter, (64, 32)),
    ("hg-f18-in-auction-rostrum-stage.png", build_auction_rostrum_stage, (64, 48)),
    ("hg-f18-in-velvet-bidding-seats.png", build_velvet_bidding_seats, (64, 32)),
    ("hg-f18-in-crystal-ticker-board.png", build_crystal_ticker_board, (64, 32)),
    ("hg-f18-in-bullion-safe-rack.png", build_bullion_safe_rack, (48, 48)),
    ("hg-f18-in-sealed-relic-pedestal.png", build_sealed_relic_pedestal, (32, 32)),
    ("hg-f18-in-teller-glass-booth.png", build_teller_glass_booth, (64, 32)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v29.json",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    # Stage on same filesystem as out_dir.parent so os.replace is strictly atomic
    with tempfile.TemporaryDirectory(
        prefix=".ogv2_v29_stage_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            if (cv.w, cv.h) != expected_size:
                raise RuntimeError(
                    f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
                )
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:38s} {rep.width:2d}x{rep.height:<2d} "
                f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations != 0
                or rep.alpha_violations != 0
                or rep.pure_black_pixels != 0
            ):
                raise RuntimeError(f"Verification failed for {filename}: {rep.errors}")
            staged_pngs.append((stage_path, out_dir / filename))

        staged_meta = stage_dir / "meta_v29.json"
        staged_meta.write_text(
            json.dumps(METADATA_V29, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomic os.replace for all 12 PNGs + meta_v29.json
        for src, dst in staged_pngs:
            os.replace(src, dst)
            final_rep = verify_sprite(dst, allowed, forbid_pure_black=True)
            if (
                not final_rep.ok
                or final_rep.palette_violations != 0
                or final_rep.alpha_violations != 0
                or final_rep.pure_black_pixels != 0
            ):
                raise RuntimeError(
                    f"Post-replace verification failed for {dst.name}: {final_rep.errors}"
                )

        os.replace(staged_meta, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V29)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
