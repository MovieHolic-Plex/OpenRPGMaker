#!/usr/bin/env python3
"""F41 — Authentic object-gen-v2 Gold Standard Snow-North Indoor Sauna, Frost-Sanctum & Smithy Furniture B.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `snow-north`:
  1. sn-f18-in-sauna-stone-stove.png         (3x4 = 48x64px, type: "furniture")
     Nordic Timber-Room Sauna Kiuas Stove heaped with glowing-hot dark river stones,
     iron flue pipe, cedar ladle & birch vihta whisk bucket.
  2. sn-f18-in-sauna-tiered-bench.png        (4x3 = 64x48px, type: "furniture")
     Stepped Two-Tier Pale-Cedar Sauna Bench with folded white linen towels,
     wooden headrest & aroma oil bottles.
  3. sn-f18-in-frost-crystal-altar.png       (4x3 = 64x48px, type: "furniture")
     Glacial-Granite & Celeste-Silk Northern Sanctum Altar crowned with levitating
     cyan frost-crystal shard & silver chalices.
  4. sn-f18-in-dwarven-frost-anvil-forge.png (4x3 = 64x48px, type: "furniture")
     Indoor Snow-Forge Stone Hearth Furnace, Horned Steel Anvil on iron-banded stump,
     glowing coals & runed broadsword blade.
  5. sn-f18-in-mead-brewing-tuns.png         (4x3 = 64x48px, type: "furniture")
     Pair of Large Iron-Hooped Nordic Honey-Mead Fermentation Vats on timber trestle
     with copper transfer pipe & honey jars.
  6. sn-f18-in-polar-bear-pelt-rug.png       (4x3 = 64x48px, type: "furniture")
     Flat 3/4 Pure-White Polar-Bear Full Pelt Rug (hang: false, zero yellow cast!)
     on crimson-trimmed felt backing.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/snow-north.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric Nordic & frost motifs only).
  - Material-colored [0] ramp contours (`stone[0]`, `kuro[0]`, `steel[0]`,
    `cha[0]`, `wood[0]`, `white[0]`, `maple[0]`, `glass[0]`).
  - Generous 3/4 top planes (30-45% top visibility) + grounded 2-tone shadows.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/stone/fur texture."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around snow-north.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 geometry helpers."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[RGBA] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        """Crisp integer Bresenham line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color: RGBA,
        *,
        only_empty: bool = False,
    ) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        color: RGBA,
        *,
        only_empty: bool = False,
    ) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, color, only_empty=only_empty)

    def contact_shadow(
        self,
        x0: int,
        x1: int,
        y_center: int,
        half_h: int,
        outer_col: RGBA,
        inner_col: RGBA,
    ) -> None:
        """Grounded 2-tone elliptical contact shadow shifted slightly SE."""
        cx = (x0 + x1) / 2.0 + 0.5
        rx = (x1 - x0) / 2.0
        ry = max(1.5, half_h - 0.35)
        self.fill_ellipse(cx, y_center, rx, ry, outer_col, only_empty=True)
        self.fill_ellipse(cx, y_center, max(2.0, rx - 3.0), max(1.0, ry - 1.0), inner_col, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# Sprite 1: sn-f18-in-sauna-stone-stove.png (3x4 = 48x64px, furniture)
# Nordic Timber-Room Sauna Kiuas Stove heaped with glowing-hot dark river
# stones, iron flue pipe, cedar ladle & birch vihta whisk bucket.
# ===========================================================================


def _draw_sauna_hearth_and_kiuas_body(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the fireproof fjord-slate hearth apron, iron kiuas cage & firebox."""
    cv.contact_shadow(3, 45, 59, 4, pal.c("pavement", 0), pal.c("ink", 0))

    # Fireproof bevelled fjord-slate hearth slab (x=3..43, y=47..60)
    cv.fill_polygon(
        [(6, 47), (40, 47), (44, 53), (44, 58), (41, 60), (5, 60), (3, 58), (3, 52)],
        pal.c("stone", 0),
    )
    for y in range(48, 58):
        for x in range(4, 44):
            if not cv.is_opaque(x, y):
                continue
            h = dhash(x, y, 7)
            tone = 3 if (x + y < 98 and h > 70) else 2
            if h > 215:
                tone = min(4, tone + 1)
            cv.px(x, y, pal.c("pavement", tone))
    # Slate flagstone mortar joints & front 3px bevel thickness
    cv.hline(6, 40, 48, pal.c("pavement", 4))
    cv.hline(5, 42, 53, pal.c("stone", 1))
    for jx in (15, 27, 36):
        cv.vline(jx, 48, 53, pal.c("stone", 1))
    for jx in (11, 22, 33):
        cv.vline(jx, 54, 57, pal.c("stone", 1))
    cv.hline(4, 43, 58, pal.c("stone", 1))
    cv.hline(5, 41, 59, pal.c("pavement", 0))

    # Warm orange-amber firebox bounce glow cast forward onto slate hearth!
    cv.fill_ellipse(18.0, 56.0, 6.5, 2.2, pal.c("aka", 3))
    cv.fill_ellipse(18.0, 55.8, 4.2, 1.4, pal.c("orange", 3))

    # Cast-iron stove feet resting on hearth (x=7..10 & x=26..29, y=52..55)
    for fx in (7, 26):
        cv.rect(fx, 52, fx + 3, 55, pal.c("kuro", 0))
        cv.rect(fx + 1, 52, fx + 2, 54, pal.c("steel", 2))

    # Vertical Blackened-Iron Flue Pipe rising from rear of kiuas to ceiling collar (x=15..22, y=1..22)
    cv.rect(14, 1, 23, 3, pal.c("kuro", 0))
    cv.hline(15, 22, 1, pal.c("steel", 4))
    cv.hline(15, 22, 2, pal.c("steel", 2))
    for y in range(4, 22):
        cv.px(15, y, pal.c("kuro", 0))
        cv.px(16, y, pal.c("steel", 2))
        cv.px(17, y, pal.c("steel", 4))
        cv.px(18, y, pal.c("steel", 3))
        cv.px(19, y, pal.c("kuro", 3))
        cv.px(20, y, pal.c("kuro", 2))
        cv.px(21, y, pal.c("kuro", 1))
        cv.px(22, y, pal.c("kuro", 0))
    # Riveted flue collar ring (y=10..11) + brass rotary damper handle on right
    cv.rect(14, 10, 23, 11, pal.c("kuro", 0))
    cv.hline(15, 22, 10, pal.c("steel", 4))
    for rx in (16, 19, 21):
        cv.px(rx, 11, pal.c("steel", 5))
    cv.hline(23, 25, 13, pal.c("kuro", 0))
    cv.hline(23, 25, 12, pal.c("orange", 4))
    cv.px(25, 12, pal.c("yellow", 5))

    # Cylindrical/Octagonal Ribbed Cast-Iron Kiuas Stove Drum (x=5..31, y=24..53)
    for y in range(25, 53):
        inset = 1 if y in (25, 52) else 0
        x0, x1 = 5 + inset, 31 - inset
        cv.px(x0, y, pal.c("kuro", 0))
        cv.px(x1, y, pal.c("kuro", 0))
        for x in range(x0 + 1, x1):
            dx = x - 18
            if dx < -8:
                col = pal.c("kuro", 2)
            elif dx < -3:
                col = pal.c("steel", 3)
            elif dx <= 2:
                col = pal.c("kuro", 3)
            elif dx <= 7:
                col = pal.c("kuro", 2)
            else:
                col = pal.c("kuro", 1)
            # Vertical ventilation cage ribs + glowing ember slots in upper cage (y=29..38)
            if x in (9, 13, 18, 23, 27):
                col = pal.c("steel", 4 if dx < 0 else 2)
            elif 30 <= y <= 37 and (y % 3 != 0) and 10 <= x <= 26:
                eh = dhash(x, y, 31)
                if eh > 165:
                    col = pal.c("orange", 4 if eh > 215 else 3)
                elif eh > 110:
                    col = pal.c("red", 3)
                else:
                    col = pal.c("kuro", 0)
            cv.px(x, y, col)

    # Heavy horizontal iron bands at top, waist & base of stove
    for by in (28, 39, 51):
        cv.hline(5, 31, by, pal.c("kuro", 0))
        cv.hline(6, 30, by - 1, pal.c("steel", 3))
        for rx in (8, 13, 18, 23, 28):
            cv.px(rx, by - 1, pal.c("steel", 5))

    # Lower Arched Cast-Iron Firebox Door with blazing birchwood grate (x=11..25, y=41..50)
    cv.rect(11, 42, 25, 50, pal.c("kuro", 0))
    cv.hline(13, 23, 41, pal.c("kuro", 0))
    cv.rect(12, 42, 24, 49, pal.c("kuro", 2))
    cv.hline(13, 23, 42, pal.c("steel", 3))
    # Glowing fire slots inside firebox door
    for gx in (14, 16, 18, 20, 22):
        cv.vline(gx, 44, 48, pal.c("red", 3))
        cv.vline(gx, 45, 47, pal.c("orange", 4))
        if gx in (16, 18, 20):
            cv.px(gx, 46, pal.c("yellow", 5))
    # Forged iron door latch & ash drawer lip
    cv.rect(23, 45, 25, 46, pal.c("steel", 4))
    cv.px(25, 45, pal.c("white", 4))


def _draw_glowing_river_stones_and_loyly_kit(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Heaps glowing dark volcanic river stones on the 3/4 rim + cedar bucket, ladle & birch vihta."""
    # Wide 3/4 Iron Stone-Basket Rim (x=5..31, y=19..29)
    cv.fill_ellipse(18.0, 24.5, 13.2, 5.2, pal.c("kuro", 0))
    cv.fill_ellipse(18.0, 24.5, 12.0, 4.2, pal.c("red", 2))
    cv.fill_ellipse(18.0, 24.8, 10.5, 3.4, pal.c("orange", 3))

    # Heap of 19 individual rounded dark volcanic sauna cobbles with red-hot crevices!
    cobbles = [
        (11, 23, 2.6, 1.8), (15, 21, 2.7, 1.9), (20, 21, 2.8, 1.9), (25, 23, 2.6, 1.8),
        (9, 25, 2.4, 1.7), (13, 24, 2.7, 2.0), (18, 23, 3.0, 2.1), (23, 24, 2.7, 1.9), (27, 25, 2.3, 1.7),
        (15, 19, 2.5, 1.7), (19, 19, 2.7, 1.8), (22, 20, 2.4, 1.7),
        (11, 26, 2.5, 1.6), (15, 26, 2.8, 1.8), (20, 26, 2.8, 1.8), (25, 26, 2.5, 1.6),
        (17, 17, 2.3, 1.6), (20, 18, 2.2, 1.5), (14, 22, 2.2, 1.5),
    ]
    for idx, (cx, cy, rx, ry) in enumerate(cobbles):
        cv.fill_ellipse(cx, cy, rx + 0.5, ry + 0.5, pal.c("red" if idx % 3 == 0 else "kuro", 3 if idx % 3 == 0 else 0))
        cv.fill_ellipse(cx, cy, rx, ry, pal.c("asphalt", 2 + (idx % 2)))
        cv.px(int(cx - 1), int(cy - 1), pal.c("pavement", 4))
        cv.px(int(cx), int(cy - 1), pal.c("stone", 4 if idx % 2 == 0 else 3))
        cv.px(int(cx + 1), int(cy + 1), pal.c("asphalt", 0))

    # Incandescent cherry-orange heat fissures peeking between stones
    for ex, ey, hot in (
        (13, 22, True), (17, 21, True), (21, 22, False), (16, 24, True),
        (19, 25, True), (23, 25, False), (12, 25, False), (20, 20, True),
    ):
        cv.px(ex, ey, pal.c("orange", 5 if hot else 3))
        cv.px(ex + 1, ey, pal.c("red", 4))

    # Front rim of iron basket overlapping lower row of cobbles (y=27..29)
    for x in range(7, 30):
        ry = 28 if 10 <= x <= 26 else 27
        cv.px(x, ry, pal.c("steel", 4 if x < 20 else 2))
        cv.px(x, ry + 1, pal.c("kuro", 0))

    # Crisp pixel-art löyly steam curls rising above hot stones (binary alpha=255!)
    for sx, sy, shade in (
        (11, 14, 4), (10, 12, 5), (11, 10, 6), (12, 8, 5),
        (25, 15, 4), (26, 13, 5), (25, 11, 6), (26, 9, 4),
    ):
        cv.px(sx, sy, pal.c("white", shade))

    # Coopered Pale-Cedar Löyly Water Bucket on right foreground (x=28..43, y=40..57)
    cv.contact_shadow(28, 45, 57, 3, pal.c("pavement", 0), pal.c("ink", 0))
    for y in range(43, 57):
        taper = (y - 43) // 6
        x0, x1 = 28 + taper, 43 - taper
        cv.px(x0, y, pal.c("cha", 0))
        cv.px(x1, y, pal.c("cha", 0))
        for x in range(x0 + 1, x1):
            stave_seam = (x - 28) % 3 == 0
            if stave_seam:
                col = pal.c("cha", 3)
            elif x < 34:
                col = pal.c("cha", 6)
            elif x < 39:
                col = pal.c("cha", 5)
            else:
                col = pal.c("cha", 4)
            cv.px(x, y, col)
    cv.hline(29, 42, 56, pal.c("cha", 0))
    # Two dark wrought-iron bucket hoops (y=46 & y=53)
    for hy, x0, x1 in ((46, 28, 43), (53, 29, 42)):
        cv.hline(x0, x1, hy, pal.c("kuro", 1))
        cv.hline(x0 + 1, x1 - 1, hy, pal.c("steel", 2))
        cv.px(x0 + 3, hy, pal.c("steel", 5))
        cv.px(x1 - 3, hy, pal.c("kuro", 0))

    # 3/4 Cedar Bucket Rim & Clear Blue Sauna Water (x=28..43, y=40..44)
    cv.fill_ellipse(35.5, 42.2, 7.6, 2.7, pal.c("cha", 0))
    cv.fill_ellipse(35.5, 42.2, 6.6, 1.9, pal.c("cha", 6))
    cv.fill_ellipse(35.5, 42.4, 5.4, 1.3, pal.c("glass", 3))
    cv.hline(32, 38, 42, pal.c("glass", 5))
    cv.px(33, 42, pal.c("white", 6))

    # Fragrant Green Birch Vihta Leaf Whisk resting across bucket right rim (x=34..46, y=34..45)
    # Tied birch twig handle sticking out NW (x=31..35, y=38..41)
    cv.line(31, 38, 35, 41, pal.c("cha", 1))
    cv.line(31, 39, 35, 42, pal.c("cha", 5))
    cv.px(33, 40, pal.c("red", 3))
    # Clustered birch leaf fan overhanging NE-E (x=36..46, y=34..44)
    leaf_clusters = [
        (38, 39, 2.5, 2.0, 2), (41, 37, 2.8, 2.1, 3), (43, 40, 2.7, 2.0, 2),
        (39, 36, 2.2, 1.7, 4), (44, 38, 2.2, 1.8, 4), (41, 42, 2.3, 1.6, 1),
    ]
    for lx, ly, rx, ry, g_idx in leaf_clusters:
        cv.fill_ellipse(lx, ly, rx + 0.5, ry + 0.5, pal.c("green", 0), only_empty=True)
        cv.fill_ellipse(lx, ly, rx, ry, pal.c("green", g_idx))
    for hx, hy in ((39, 35), (41, 36), (43, 37), (38, 38), (44, 39)):
        cv.px(hx, hy, pal.c("green", 4))
    cv.px(40, 36, pal.c("green", 5))

    # Long Carved Cedar Ladle leaning across front of stove & bucket (x=21..35, y=47..59)
    cv.line(22, 47, 31, 56, pal.c("cha", 0))
    cv.line(23, 47, 32, 56, pal.c("cha", 6))
    cv.line(23, 48, 31, 56, pal.c("cha", 4))
    cv.px(22, 46, pal.c("red", 3))  # leather hanging loop
    cv.fill_ellipse(33.0, 57.0, 3.0, 2.1, pal.c("cha", 0))
    cv.fill_ellipse(33.0, 56.8, 2.2, 1.4, pal.c("cha", 6))
    cv.hline(32, 34, 57, pal.c("glass", 5))


def build_sauna_stone_stove(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_sauna_hearth_and_kiuas_body(cv, pal)
    _draw_glowing_river_stones_and_loyly_kit(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 2: sn-f18-in-sauna-tiered-bench.png (4x3 = 64x48px, furniture)
# Stepped Two-Tier Pale-Cedar Sauna Bench with folded white linen towels,
# wooden headrest & aroma oil bottles.
# ===========================================================================


def _draw_stepped_pale_cedar_benches(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the upper high bench, lower stepped foot-bench, slats, legs & backrest."""
    cv.contact_shadow(3, 60, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Upper Tier Rear Posts & Low Slatted Cedar Backrest Rail (x=4..59, y=3..9)
    for px_x in (5, 22, 40, 56):
        cv.rect(px_x, 3, px_x + 2, 10, pal.c("cha", 0))
        cv.vline(px_x + 1, 4, 9, pal.c("cha", 6))
    cv.rect(4, 4, 59, 7, pal.c("cha", 0))
    for x in range(5, 59):
        grain = 7 if dhash(x, 5, 19) > 165 else 6
        cv.px(x, 5, pal.c("cha", grain))
        cv.px(x, 6, pal.c("cha", 5))

    # Upper Tier 3/4 Slatted Pale-Cedar Seating Deck (x=3..60, y=9..21 — 4 wide blond slats!)
    cv.rect(3, 9, 60, 21, pal.c("cha", 0))
    slat_rows_upper = [(10, 11), (13, 14), (16, 17), (19, 20)]
    for sy0, sy1 in slat_rows_upper:
        for x in range(4, 60):
            h = dhash(x, sy0, 23)
            top_tone = 7 if (x < 44 and h > 95) else 6
            bot_tone = 6 if h > 150 else 5
            if x in (22, 41) and h > 120:
                bot_tone = 4
            cv.px(x, sy0, pal.c("cha", top_tone))
            cv.px(x, sy1, pal.c("cha", bot_tone))
        # Dark recessed ventilation gap beneath each slat
        if sy1 + 1 <= 20:
            cv.hline(4, 59, sy1 + 1, pal.c("cha", 1))

    # Upper Tier Front Apron Fascia & Recessed Support Posts (y=21..30)
    cv.rect(3, 21, 60, 24, pal.c("cha", 0))
    for x in range(4, 60):
        cv.px(x, 22, pal.c("cha", 5 if dhash(x, 22, 5) > 80 else 4))
        cv.px(x, 23, pal.c("cha", 3))
    # Shadowed under-bench modesty slats behind lower bench (y=25..29)
    cv.rect(5, 25, 58, 28, pal.c("cha", 1))
    for ux in (5, 21, 41, 56):
        cv.rect(ux, 24, ux + 2, 39, pal.c("cha", 0))
        cv.vline(ux + 1, 25, 38, pal.c("cha", 3))

    # Lower-Front Stepped Foot/Seating Tier projecting forward (x=6..57, y=26..44)
    # 3/4 Slatted Top Plane (y=26..35 — 3 blond cedar slats)
    cv.rect(6, 26, 57, 35, pal.c("cha", 0))
    slat_rows_lower = [(27, 28), (30, 31), (33, 34)]
    for sy0, sy1 in slat_rows_lower:
        for x in range(7, 57):
            h = dhash(x, sy0, 41)
            top_tone = 7 if (x < 46 and h > 110) else 6
            bot_tone = 5 if h < 160 else 6
            cv.px(x, sy0, pal.c("cha", top_tone))
            cv.px(x, sy1, pal.c("cha", bot_tone))
        if sy1 + 1 <= 34:
            cv.hline(7, 56, sy1 + 1, pal.c("cha", 1))

    # Lower Tier Front Fascia Board (y=35..38) with wood dowels
    cv.rect(6, 35, 57, 38, pal.c("cha", 0))
    for x in range(7, 57):
        cv.px(x, 36, pal.c("cha", 5 if x < 45 else 4))
        cv.px(x, 37, pal.c("cha", 4 if x < 35 else 3))
    for dx in (10, 25, 38, 53):
        cv.px(dx, 36, pal.c("cha", 2))

    # Four Sturdy Front Mortised Cedar Legs + Stretcher Rail (y=38..44)
    cv.rect(10, 40, 53, 41, pal.c("cha", 1))
    cv.hline(11, 52, 40, pal.c("cha", 3))
    for lx in (8, 24, 37, 52):
        cv.rect(lx, 38, lx + 3, 44, pal.c("cha", 0))
        cv.vline(lx + 1, 38, 43, pal.c("cha", 6))
        cv.vline(lx + 2, 38, 43, pal.c("cha", 4))
        cv.hline(lx + 1, lx + 2, 43, pal.c("cha", 2))


def _draw_sauna_headrest_towels_and_oils(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Places the curved wooden headrest, crisp pure-white folded linen towels & 3 oil bottles."""
    # 1) Ergonomic Curved Slatted Cedar Sauna Headrest on Upper-Left (x=7..21, y=8..17)
    cv.fill_polygon([(8, 16), (20, 13), (21, 15), (9, 17)], pal.c("cha", 2))  # tight angled shadow
    # Front & back curved cedar side rails
    cv.fill_polygon([(7, 13), (19, 8), (21, 11), (21, 13), (9, 16), (7, 15)], pal.c("cha", 0))
    cv.line(8, 13, 18, 9, pal.c("cha", 6))
    cv.line(9, 15, 20, 11, pal.c("cha", 5))
    # Five pale-birch slatted crossbars spanning between the curved headrest rails
    for step in range(5):
        sx = 8 + step * 3
        sy = 13 - (step * 4) // 4
        cv.line(sx, sy, sx + 1, sy + 2, pal.c("cha", 7))
        cv.px(sx + 1, sy + 2, pal.c("cedar", 5))
        cv.px(sx, sy - 1, pal.c("cha", 0))

    # 2) Crisp Double-Stacked Pure-White Folded Linen Sauna Towels on Upper-Center (x=24..41, y=7..19)
    cv.rect(25, 17, 42, 18, pal.c("cha", 2))  # tight contact shadow on slats
    # Bottom thicker folded bath towel (x=24..41, y=11..17)
    cv.rect(24, 11, 41, 17, pal.c("white", 0))
    cv.rect(25, 12, 40, 14, pal.c("white", 5))
    cv.hline(25, 39, 12, pal.c("white", 6))
    # Front folded edge showing two crisp linen layers + Nordic ice-blue woven stripe!
    cv.hline(25, 40, 15, pal.c("glass", 4))
    cv.hline(25, 40, 16, pal.c("white", 3))
    cv.px(25, 15, pal.c("glass", 5))
    cv.px(40, 16, pal.c("white", 1))
    # Upper neatly folded hand towel stacked slightly inset (x=26..39, y=7..13)
    cv.rect(26, 7, 39, 13, pal.c("white", 0))
    for y in range(8, 11):
        for x in range(27, 39):
            shade = 6 if (x + y < 68 and dhash(x, y, 71) > 70) else 5
            cv.px(x, y, pal.c("white", shade))
    cv.hline(27, 38, 11, pal.c("glass", 5))
    cv.hline(27, 38, 12, pal.c("white", 4))

    # 3) Small Cedar Tray with 3 Sauna Essential-Oil Bottles on Upper-Right (x=44..58, y=6..18)
    cv.rect(44, 13, 58, 18, pal.c("cha", 0))
    cv.rect(45, 14, 57, 16, pal.c("cha", 4))
    cv.hline(45, 57, 17, pal.c("cha", 2))
    # Bottle A: Tall Emerald Pine-Needle Oil Bottle (x=45..48, y=6..15)
    cv.rect(45, 9, 48, 15, pal.c("green", 0))
    cv.rect(46, 10, 47, 14, pal.c("green", 3))
    cv.px(46, 10, pal.c("green", 5))
    cv.px(46, 11, pal.c("white", 6))
    cv.rect(46, 7, 47, 8, pal.c("green", 0))
    cv.px(46, 6, pal.c("cha", 6))
    # Bottle B: Medium Cobalt-Ice Eucalyptus Oil Bottle (x=50..53, y=7..15)
    cv.rect(50, 10, 53, 15, pal.c("glass", 0))
    cv.rect(51, 11, 52, 14, pal.c("glass", 4))
    cv.px(51, 11, pal.c("white", 6))
    cv.px(52, 13, pal.c("glass", 2))
    cv.rect(51, 8, 52, 9, pal.c("glass", 0))
    cv.px(51, 7, pal.c("cha", 6))
    # Bottle C: Round Amber Birch-Honey Aroma Vial (x=54..57, y=9..15)
    cv.rect(54, 11, 57, 15, pal.c("orange", 0))
    cv.rect(55, 12, 56, 14, pal.c("orange", 4))
    cv.px(55, 12, pal.c("yellow", 5))
    cv.px(55, 9, pal.c("cha", 6))
    cv.px(55, 10, pal.c("orange", 0))

    # 4) Lower Bench Props: Rolled White Towel with Draped Tail (x=11..22) + Soap Dish & Sandglass
    cv.rect(13, 31, 21, 38, pal.c("white", 0))
    cv.rect(14, 31, 20, 37, pal.c("white", 5))
    cv.vline(14, 31, 36, pal.c("white", 6))
    cv.vline(20, 32, 37, pal.c("white", 3))
    cv.hline(14, 20, 36, pal.c("glass", 4))
    cv.fill_ellipse(16.5, 27.5, 5.8, 3.3, pal.c("white", 0))
    cv.fill_ellipse(16.5, 27.3, 4.9, 2.4, pal.c("white", 5))
    cv.hline(13, 19, 26, pal.c("white", 6))
    cv.px(20, 27, pal.c("white", 2))
    cv.px(19, 28, pal.c("white", 3))

    # Small Cedar Sauna Sandglass Timer on lower center-right (x=31..35, y=26..33)
    cv.rect(31, 26, 35, 33, pal.c("cha", 0))
    cv.hline(32, 34, 26, pal.c("cha", 6))
    cv.hline(32, 34, 33, pal.c("cha", 5))
    cv.rect(32, 27, 34, 29, pal.c("glass", 5))
    cv.px(33, 29, pal.c("white", 6))
    cv.rect(32, 30, 34, 32, pal.c("yellow", 4))
    cv.px(33, 31, pal.c("orange", 4))

    # Birch-bark dish with pale herbal sauna soap bar & pumice stone on lower right (x=42..52, y=27..33)
    cv.fill_ellipse(47.0, 30.2, 4.8, 2.5, pal.c("cha", 0))
    cv.fill_ellipse(47.0, 30.0, 3.9, 1.7, pal.c("cha", 4))
    cv.rect(44, 28, 46, 30, pal.c("white", 6))
    cv.px(46, 30, pal.c("white", 3))
    cv.rect(48, 29, 50, 31, pal.c("stone", 4))
    cv.px(49, 29, pal.c("stone", 6))

    # Pale cedar duckboard floor mat peeking out between front bench legs (x=27..36, y=42..45)
    cv.rect(27, 42, 36, 45, pal.c("cha", 0))
    for sy in (43, 44):
        cv.hline(28, 35, sy, pal.c("cha", 5 if sy == 43 else 3))
    for gx in (30, 33):
        cv.vline(gx, 43, 44, pal.c("cha", 1))


def build_sauna_tiered_bench(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_stepped_pale_cedar_benches(cv, pal)
    _draw_sauna_headrest_towels_and_oils(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 3: sn-f18-in-frost-crystal-altar.png (4x3 = 64x48px, furniture)
# Glacial-Granite & Celeste-Silk Northern Sanctum Altar crowned with
# levitating cyan frost-crystal shard & silver chalices.
# ===========================================================================


def _draw_glacial_granite_altar_and_silk(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the carved glacial-granite mensa, fluted pilasters & celeste-silk frontal."""
    cv.contact_shadow(3, 60, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Stepped Glacial-Granite Plinth Base (x=5..58, y=39..44)
    cv.rect(5, 39, 58, 44, pal.c("stone", 0))
    for x in range(6, 58):
        cv.px(x, 40, pal.c("concrete", 5 if x < 46 else 4))
        cv.px(x, 41, pal.c("concrete", 3 if x < 42 else 2))
        cv.px(x, 42, pal.c("stone", 2))
        cv.px(x, 43, pal.c("stone", 1))
    for jx in (16, 26, 37, 47):
        cv.vline(jx, 40, 43, pal.c("stone", 0))
        cv.px(jx + 1, 40, pal.c("white", 5))

    # Recessed Colonnaded Altar Body (x=8..55, y=26..39)
    cv.rect(8, 26, 55, 39, pal.c("stone", 0))
    for y in range(27, 39):
        for x in range(9, 55):
            h = dhash(x, y, 53)
            tone = 3 if (y < 32 and h > 85) else 2
            cv.px(x, y, pal.c("concrete", tone))
    # Two arched frost-stone side niches (left x=13..20, right x=43..50) with geometric diamond motif
    for nx0 in (13, 43):
        cv.rect(nx0, 28, nx0 + 7, 37, pal.c("stone", 0))
        cv.rect(nx0 + 1, 29, nx0 + 6, 36, pal.c("tile", 1))
        # Pure geometric frost-diamond relief inside niche (zero text!)
        cx_n = nx0 + 3
        cv.px(cx_n, 30, pal.c("glass", 5))
        cv.hline(cx_n - 1, cx_n + 2, 32, pal.c("glass", 4))
        cv.hline(cx_n, cx_n + 1, 31, pal.c("white", 5))
        cv.hline(cx_n, cx_n + 1, 33, pal.c("glass", 5))
        cv.px(cx_n + 1, 35, pal.c("glass", 3))
    # Four Fluted Glacial-Granite Pilasters (x=9..11, 21..23, 40..42, 52..54)
    for px0 in (9, 21, 40, 52):
        cv.rect(px0, 27, px0 + 2, 38, pal.c("concrete", 4))
        cv.vline(px0, 27, 38, pal.c("concrete", 6))
        cv.vline(px0 + 2, 27, 38, pal.c("stone", 1))
        cv.hline(px0, px0 + 2, 27, pal.c("white", 5))
        cv.hline(px0, px0 + 2, 38, pal.c("stone", 2))

    # Overhanging 3/4 Glacial-Granite Altar Mensa Slab (x=6..57, y=16..26 — 11px deep!)
    cv.rect(6, 16, 57, 26, pal.c("stone", 0))
    for y in range(17, 24):
        for x in range(7, 57):
            h = dhash(x, y, 61)
            if y == 17:
                col = pal.c("white", 5)
            elif x + y < 60 and h > 70:
                col = pal.c("concrete", 6)
            elif h > 165:
                col = pal.c("white", 4)
            else:
                col = pal.c("concrete", 5)
            cv.px(x, y, col)
    # Bevelled front granite cornice lip (y=24..26)
    cv.hline(7, 56, 24, pal.c("white", 6))
    cv.hline(7, 56, 25, pal.c("concrete", 3))
    cv.hline(6, 57, 26, pal.c("stone", 0))

    # Shimmering Celeste-Silk Altar Cloth Runner & Pointed Chevron Frontal (x=23..40, y=16..41)
    # Top 3/4 runner across mensa slab
    cv.rect(23, 16, 40, 25, pal.c("glass", 0))
    for y in range(17, 25):
        for x in range(24, 40):
            if x in (24, 39):
                col = pal.c("white", 5)  # silver brocade border
            elif (x + y) % 5 == 0:
                col = pal.c("glass", 5)
            else:
                col = pal.c("blue", 4 if y < 22 else 5)
            cv.px(x, y, col)
    # Hanging front silk antependium tapering to a royal chevron point at (31..32, 41)
    for y in range(25, 42):
        shrink = max(0, y - 34)
        x0, x1 = 23 + shrink, 40 - shrink
        if x0 > x1:
            break
        cv.px(x0, y, pal.c("blue", 0))
        cv.px(x1, y, pal.c("blue", 0))
        for x in range(x0 + 1, x1):
            if x in (x0 + 1, x1 - 1) or y == 40 - shrink:
                col = pal.c("white", 5)
            elif y < 28:
                col = pal.c("blue", 2)  # shadow under mensa lip
            else:
                col = pal.c("blue", 3 if x > 32 else 4)
            cv.px(x, y, col)
    # Geometric 8-point silver-frost star emblem on front silk (center x=31..32, y=31..35, zero text!)
    cv.rect(31, 32, 32, 33, pal.c("white", 6))
    for ox, oy in ((31, 30), (32, 30), (31, 35), (32, 35), (29, 32), (29, 33), (34, 32), (34, 33)):
        cv.px(ox, oy, pal.c("glass", 6))
    for dx, dy in ((30, 31), (33, 31), (30, 34), (33, 34)):
        cv.px(dx, dy, pal.c("ibushi", 6))
    # Silver tassels at corners & tip
    for tx, ty in ((24, 35), (39, 35), (31, 41), (32, 41)):
        cv.px(tx, ty, pal.c("white", 6))


def _draw_levitating_frost_shard_and_chalices(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Crowning levitating cyan frost-crystal shard, silver containment ring & twin chalices."""
    # Engraved Silver Containment Focus Ring on tabletop directly under floating crystal (y=18..22)
    cv.fill_ellipse(31.5, 20.5, 6.2, 2.3, pal.c("steel", 0))
    cv.fill_ellipse(31.5, 20.5, 5.2, 1.6, pal.c("ibushi", 6))
    cv.fill_ellipse(31.5, 20.5, 3.6, 1.0, pal.c("glass", 5))
    cv.hline(30, 33, 20, pal.c("white", 6))

    # Levitating Multi-Faceted Cyan Frost-Crystal Shard floating in mid-air (x=26..37, y=1..16 — 3px air gap!)
    shard_poly = [(31, 1), (32, 1), (36, 6), (37, 10), (34, 15), (32, 16), (31, 16), (29, 15), (26, 10), (27, 6)]
    cv.fill_polygon(shard_poly, pal.c("glass", 0))
    # Left sunlit glacial facet
    cv.fill_polygon([(31, 2), (31, 15), (29, 14), (27, 10), (28, 6)], pal.c("glass", 6))
    # Center luminous aurora-cyan core facet
    cv.fill_polygon([(31, 3), (33, 7), (33, 13), (31, 15), (30, 10)], pal.c("foliage", 6))
    # Right deep sapphire-teal refracted facet
    cv.fill_polygon([(32, 2), (35, 6), (36, 10), (34, 14), (32, 15)], pal.c("glass", 3))
    cv.line(34, 7, 35, 11, pal.c("glass", 2))
    # Specular razor ridges & pure snow-white apex glints
    cv.line(31, 2, 28, 8, pal.c("white", 6))
    cv.vline(31, 2, 12, pal.c("white", 6))
    cv.px(30, 7, pal.c("white", 6))
    cv.px(32, 5, pal.c("foliage", 5))

    # Crisp orbiting frost-magic sparkles in air around levitating crystal (binary alpha=255!)
    for sx, sy, col in (
        (23, 6, pal.c("white", 6)), (24, 6, pal.c("glass", 5)), (23, 5, pal.c("glass", 5)),
        (40, 5, pal.c("white", 6)), (39, 5, pal.c("glass", 5)), (40, 6, pal.c("glass", 5)),
        (24, 13, pal.c("foliage", 6)), (39, 13, pal.c("foliage", 6)),
        (21, 9, pal.c("glass", 6)), (42, 9, pal.c("glass", 6)),
    ):
        cv.px(sx, sy, col)

    # Flanking Twin Ornate Hammered-Silver Sanctum Chalices (left cx=15, right cx=48, y=11..22)
    for cx in (15, 48):
        # Shadow on granite slab
        cv.fill_ellipse(cx + 0.5, 22.0, 3.6, 1.2, pal.c("concrete", 3))
        # Flared silver chalice foot (y=20..22)
        cv.rect(cx - 3, 21, cx + 3, 22, pal.c("steel", 0))
        cv.hline(cx - 2, cx + 2, 21, pal.c("ibushi", 6))
        cv.px(cx - 1, 21, pal.c("white", 6))
        # Knopped stem (y=17..20)
        cv.rect(cx - 1, 17, cx + 1, 20, pal.c("steel", 0))
        cv.vline(cx, 17, 20, pal.c("ibushi", 6))
        cv.hline(cx - 1, cx + 1, 18, pal.c("white", 5))
        # Goblet cup brimming with glowing cyan sanctum wine (y=11..17)
        cv.rect(cx - 3, 12, cx + 3, 16, pal.c("steel", 0))
        cv.hline(cx - 2, cx + 2, 17, pal.c("steel", 0))
        for y in range(13, 17):
            cv.px(cx - 2, y, pal.c("white", 5 if y < 15 else 4))
            cv.px(cx - 1, y, pal.c("ibushi", 7))
            cv.px(cx, y, pal.c("ibushi", 5))
            cv.px(cx + 1, y, pal.c("ibushi", 3))
            cv.px(cx + 2, y, pal.c("steel", 2))
        # Blue-gem cabochon set in goblet front + cyan wine meniscus
        cv.px(cx, 15, pal.c("glass", 5))
        cv.hline(cx - 2, cx + 2, 12, pal.c("glass", 5))
        cv.px(cx - 1, 12, pal.c("white", 6))
        cv.hline(cx - 3, cx + 3, 11, pal.c("ibushi", 7))
        cv.px(cx - 3, 11, pal.c("steel", 0))
        cv.px(cx + 3, 11, pal.c("steel", 0))

    # Outer Corner Silver Frost-Votive Candlesticks (x=9..10 & x=53..54, y=13..21)
    for vx in (9, 53):
        cv.rect(vx, 16, vx + 2, 21, pal.c("steel", 0))
        cv.vline(vx + 1, 16, 20, pal.c("white", 5))
        cv.hline(vx, vx + 2, 20, pal.c("ibushi", 6))
        # Cold cyan-white frost flame
        cv.px(vx + 1, 15, pal.c("glass", 4))
        cv.px(vx + 1, 14, pal.c("foliage", 6))
        cv.px(vx + 1, 13, pal.c("white", 6))


def build_frost_crystal_altar(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_glacial_granite_altar_and_silk(cv, pal)
    _draw_levitating_frost_shard_and_chalices(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 4: sn-f18-in-dwarven-frost-anvil-forge.png (4x3 = 64x48px, furniture)
# Indoor Snow-Forge Stone Hearth Furnace, Horned Steel Anvil on iron-banded
# stump, glowing coals & runed broadsword blade.
# ===========================================================================


def _draw_dwarven_stone_forge_and_coals(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the left-side stone hearth furnace, tapered dwarven hood & roaring coal bed."""
    cv.contact_shadow(2, 61, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Shared Flagstone Smithy Floor Apron under forge & anvil stump (x=3..59, y=39..45)
    cv.rect(3, 40, 58, 44, pal.c("stone", 0))
    for x in range(4, 58):
        cv.px(x, 41, pal.c("pavement", 3 if dhash(x, 41, 83) > 90 else 2))
        cv.px(x, 42, pal.c("pavement", 2))
        cv.px(x, 43, pal.c("stone", 1))
    for jx in (13, 24, 35, 46):
        cv.vline(jx, 41, 43, pal.c("stone", 0))

    # Tapered Dwarven Granite Chimney Hood at upper-left (x=6..30, y=2..20)
    cv.fill_polygon([(10, 2), (26, 2), (30, 15), (30, 20), (6, 20), (6, 15)], pal.c("stone", 0))
    for y in range(3, 19):
        shrink = max(0, (15 - y) // 3)
        x0, x1 = 7 + shrink, 29 - shrink
        for x in range(x0, x1 + 1):
            h = dhash(x, y, 91)
            base = 4 if x < 17 else (3 if x < 24 else 2)
            if y % 4 == 0 or (x + (y // 4) * 5) % 8 == 0:
                base = max(1, base - 1)
            elif h > 210 and x < 22:
                base = min(5, base + 1)
            cv.px(x, y, pal.c("stone", base))
    # Dwarven geometric chevron frieze & riveted iron tie-band across hood brow (y=15..18)
    cv.rect(6, 16, 30, 18, pal.c("kuro", 0))
    cv.hline(7, 29, 16, pal.c("steel", 4))
    for rx in range(8, 29, 4):
        cv.px(rx, 17, pal.c("steel", 5))
    # Top cornice cap (y=2..4)
    cv.rect(9, 2, 27, 4, pal.c("stone", 0))
    cv.hline(10, 26, 3, pal.c("stone", 5))

    # Heavy Stone Hearth Body & Wide 3/4 Coal Basin (x=3..34, y=19..41)
    cv.rect(3, 20, 34, 41, pal.c("stone", 0))
    for y in range(21, 41):
        for x in range(4, 34):
            h = dhash(x, y, 97)
            sh = 4 if (y < 24 and x < 26) else (3 if x < 20 else 2)
            if y in (25, 31, 36) or (x + (y // 5) * 4) % 9 == 0:
                sh = 1
            elif h > 205 and y < 30:
                sh = min(5, sh + 1)
            cv.px(x, y, pal.c("stone", sh))

    # Deep 3/4 Recessed Forge Fire-Pit heaped with Incandescent Coals (x=6..31, y=21..30)
    cv.rect(6, 21, 31, 30, pal.c("kuro", 0))
    cv.rect(7, 22, 30, 29, pal.c("kuro", 1))
    for y in range(22, 30):
        for x in range(7, 31):
            dx = (x - 18.5) / 11.5
            dy = (y - 25.5) / 4.0
            r2 = dx * dx + dy * dy
            eh = dhash(x, y, 103)
            if r2 < 0.22 and eh > 70:
                col = pal.c("yellow", 5)
            elif r2 < 0.50:
                col = pal.c("orange", 5 if eh > 120 else 4)
            elif r2 < 0.82:
                col = pal.c("red", 4 if eh > 100 else 3)
            elif eh > 150:
                col = pal.c("red", 2)
            else:
                col = pal.c("kuro", 1)
            cv.px(x, y, col)
    # Dark charcoal clinker chunks floating atop molten coal bed for crisp contrast
    for cx, cy in ((11, 24), (15, 23), (22, 24), (13, 27), (20, 27), (26, 26)):
        cv.rect(cx, cy, cx + 1, cy, pal.c("kuro", 0))

    # Front stone curb lip (y=30..32) catching warm orange firelight + lower arched ash/coal vault
    cv.hline(5, 32, 30, pal.c("aka", 5))
    cv.hline(4, 33, 31, pal.c("stone", 4))
    cv.rect(12, 34, 25, 41, pal.c("kuro", 0))
    cv.hline(14, 23, 33, pal.c("kuro", 0))
    cv.rect(13, 35, 24, 40, pal.c("kuro", 1))
    # Glowing ember ash & split logs inside vault
    cv.hline(15, 22, 39, pal.c("red", 3))
    cv.hline(16, 20, 39, pal.c("orange", 4))
    # Iron blacksmith tongs leaning against right stone cheek of furnace (x=33..35, y=27..41)
    cv.line(33, 27, 35, 41, pal.c("kuro", 0))
    cv.line(34, 28, 35, 39, pal.c("steel", 4))
    cv.px(32, 26, pal.c("steel", 5))
    cv.px(34, 26, pal.c("steel", 5))


def _draw_horned_anvil_stump_and_runed_blade(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the iron-banded timber stump, horned steel anvil, runed broadsword & hammer."""
    # Thick Cylindrical Spruce Timber Stump (x=40..56, y=28..43)
    cv.fill_ellipse(48.0, 42.5, 8.5, 2.2, pal.c("wood", 0))
    for y in range(30, 43):
        cv.px(40, y, pal.c("wood", 0))
        cv.px(56, y, pal.c("wood", 0))
        for x in range(41, 56):
            bark = dhash(x, y, 113)
            if x < 45:
                col = pal.c("wood", 4 if bark > 90 else 3)
            elif x < 51:
                col = pal.c("wood", 3 if bark > 110 else 2)
            else:
                col = pal.c("wood", 1)
            if (x - 41) % 4 == 0:
                col = pal.c("darkwood", 2)
            cv.px(x, y, col)
    # Two heavy riveted black-iron reinforcing hoops around stump (y=33..34 & y=39..40)
    for hy in (33, 39):
        cv.rect(40, hy, 56, hy + 1, pal.c("kuro", 0))
        cv.hline(41, 55, hy, pal.c("steel", 3))
        for rx in (43, 48, 53):
            cv.px(rx, hy, pal.c("steel", 5))
    # Exposed 3/4 pale-endgrain wood top of stump around anvil feet (x=40..56, y=28..31)
    cv.fill_ellipse(48.0, 29.8, 8.2, 2.4, pal.c("wood", 0))
    cv.fill_ellipse(48.0, 29.8, 7.2, 1.7, pal.c("cha", 6))
    cv.hline(43, 53, 29, pal.c("cha", 7))

    # Horned Dwarven Frost-Steel Anvil (x=35..61, y=18..31)
    # Flared cast-steel anvil base feet bolted to stump (x=43..54, y=28..30)
    cv.rect(43, 28, 54, 30, pal.c("steel", 0))
    cv.hline(44, 53, 28, pal.c("steel", 4))
    cv.hline(44, 53, 29, pal.c("steel", 2))
    # Sculpted concave anvil waist (x=45..52, y=24..27)
    cv.rect(45, 24, 52, 27, pal.c("steel", 0))
    cv.rect(46, 24, 51, 27, pal.c("steel", 2))
    cv.vline(46, 24, 27, pal.c("steel", 4))

    # Conical Tapered Left Horn projecting toward forge (x=35..43, y=20..24)
    cv.fill_polygon([(35, 22), (43, 19), (43, 24), (38, 24)], pal.c("steel", 0))
    cv.line(36, 22, 43, 20, pal.c("steel", 6))
    cv.line(37, 22, 43, 21, pal.c("steel", 4))
    cv.line(38, 23, 43, 23, pal.c("steel", 2))

    # Broad Mirror-Polished 3/4 Anvil Face & Stepped Heel (x=42..60, y=18..24)
    cv.rect(42, 18, 60, 24, pal.c("steel", 0))
    for y in range(19, 22):
        for x in range(43, 60):
            col = pal.c("steel", 6 if y == 19 or x < 50 else 5)
            cv.px(x, y, col)
    cv.hline(43, 56, 19, pal.c("white", 5))
    # Front vertical bevel of anvil body + square hardy hole on right heel
    cv.hline(43, 59, 22, pal.c("steel", 3))
    cv.hline(43, 59, 23, pal.c("steel", 2))
    cv.rect(57, 20, 58, 20, pal.c("kuro", 0))  # square hardy hole

    # Runed Frost-Steel Broadsword resting diagonally across anvil face (x=38..59, y=15..22)
    # Hilt, pommel & golden crossguard at NE (x=53..59, y=15..19)
    cv.line(55, 17, 58, 16, pal.c("cha", 1))
    cv.line(55, 16, 58, 15, pal.c("cha", 5))
    cv.rect(58, 15, 59, 16, pal.c("orange", 4))  # pommel
    cv.line(53, 15, 55, 19, pal.c("orange", 0))
    cv.line(53, 16, 55, 18, pal.c("yellow", 5))  # crossguard
    # Broad steel blade & glowing geometric cyan frost-energy fuller marks (zero text!)
    blade_pts = [(39, 21), (53, 16), (54, 18), (40, 22)]
    cv.fill_polygon(blade_pts, pal.c("steel", 0))
    cv.line(40, 21, 53, 17, pal.c("white", 6))
    cv.line(41, 21, 53, 18, pal.c("steel", 5))
    # Forged tip warmed amber near the forge + 3 crisp cyan frost-crystal nodes along fuller
    cv.px(39, 21, pal.c("orange", 5))
    cv.px(40, 21, pal.c("yellow", 5))
    for rx, ry in ((44, 20), (47, 19), (50, 18)):
        cv.px(rx, ry, pal.c("foliage", 6))
        cv.px(rx + 1, ry, pal.c("glass", 5))

    # Heavy Dwarven Cross-Peen Blacksmith Hammer resting at front of stump (x=36..42, y=38..44)
    cv.line(36, 44, 40, 40, pal.c("cha", 0))
    cv.line(37, 44, 41, 40, pal.c("cha", 6))
    cv.rect(39, 38, 42, 41, pal.c("steel", 0))
    cv.rect(40, 39, 41, 40, pal.c("steel", 5))
    cv.px(40, 39, pal.c("white", 5))


def build_dwarven_frost_anvil_forge(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_dwarven_stone_forge_and_coals(cv, pal)
    _draw_horned_anvil_stump_and_runed_blade(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 5: sn-f18-in-mead-brewing-tuns.png (4x3 = 64x48px, furniture)
# Pair of Large Iron-Hooped Nordic Honey-Mead Fermentation Vats on timber
# trestle with copper transfer pipe & honey jars.
# ===========================================================================


def _draw_trestle_and_coopered_mead_vats(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the heavy timber brewery trestle & twin iron-hooped honey-mead vats."""
    cv.contact_shadow(3, 60, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Heavy Mortised Dark-Timber Brewery Trestle Frame (x=4..59, y=34..44)
    cv.rect(4, 36, 59, 39, pal.c("darkwood", 0))
    for x in range(5, 59):
        cv.px(x, 37, pal.c("wood", 4 if x < 42 else 3))
        cv.px(x, 38, pal.c("wood", 2))
    # Four sturdy trestle legs with iron bolts (x=6..9, 23..26, 37..40, 53..56)
    for lx in (6, 23, 37, 53):
        cv.rect(lx, 35, lx + 3, 44, pal.c("darkwood", 0))
        cv.vline(lx + 1, 36, 43, pal.c("wood", 4))
        cv.vline(lx + 2, 36, 43, pal.c("wood", 2))
        cv.px(lx + 1, 37, pal.c("steel", 5))

    # Pair of Large Coopered Nordic Honey-Mead Fermentation Vats (Left cx=16.5, Right cx=46.5)
    for vat_idx, (vx0, vx1) in enumerate(((5, 28), (35, 58))):
        vcx = (vx0 + vx1) / 2.0
        # Barrel stave body (y=13..36) with subtle bilge swell at mid-height
        for y in range(13, 37):
            swell = 1 if 20 <= y <= 29 else 0
            xa, xb = vx0 - swell, vx1 + swell
            cv.px(xa, y, pal.c("cha", 0))
            cv.px(xb, y, pal.c("cha", 0))
            for x in range(xa + 1, xb):
                rel = x - vcx
                stave_joint = (x - vx0) % 4 == 0
                if stave_joint:
                    tone = 2 if rel > 2 else 3
                elif rel < -5:
                    tone = 5
                elif rel < 1:
                    tone = 7 if dhash(x, y, 131 + vat_idx) > 135 else 6
                elif rel < 6:
                    tone = 5
                else:
                    tone = 4 if rel < 9 else 3
                cv.px(x, y, pal.c("cha", tone))
        cv.hline(vx0 + 1, vx1 - 1, 36, pal.c("cha", 0))

        # Three heavy riveted wrought-iron hoops per tun (y=17..18, 25..26, 33..34)
        for hy, swell in ((17, 0), (25, 1), (33, 0)):
            ha, hb = vx0 - swell, vx1 + swell
            cv.rect(ha, hy, hb, hy + 1, pal.c("kuro", 0))
            for x in range(ha + 1, hb):
                sh = 4 if x < vcx - 1 else (3 if x < vcx + 4 else 1)
                cv.px(x, hy, pal.c("steel", sh))
            for rx in (ha + 3, int(vcx), hb - 3):
                cv.px(rx, hy, pal.c("white", 4) if rx <= vcx else pal.c("steel", 4))

    # Left Vat 3/4 Top Opening: Bubbling Golden Honey-Mead Wort + Half-Cover + Mash Paddle (y=4..16)
    cv.fill_ellipse(16.5, 13.0, 11.5, 4.2, pal.c("cha", 0))
    cv.fill_ellipse(16.5, 13.0, 10.3, 3.3, pal.c("cha", 6))
    # Golden fermenting honey-mead wort surface inside rim
    cv.fill_ellipse(16.5, 13.4, 8.8, 2.4, pal.c("orange", 3))
    cv.fill_ellipse(16.0, 13.4, 7.2, 1.8, pal.c("orange", 5))
    # Creamy white krausen yeast foam rings & golden bubbles
    for fx, fy, w_idx in (
        (11, 13, 6), (12, 12, 5), (14, 14, 6), (16, 13, 5),
        (18, 12, 6), (19, 14, 5), (21, 13, 4), (15, 12, 6),
    ):
        cv.px(fx, fy, pal.c("white", w_idx))
    cv.px(13, 13, pal.c("yellow", 5))
    cv.px(17, 14, pal.c("yellow", 5))
    # Long wooden brewer's mash paddle sticking out of Left Tun at NW (x=8..13, y=3..13)
    cv.line(8, 3, 12, 13, pal.c("cha", 0))
    cv.line(9, 3, 13, 13, pal.c("cha", 7))
    cv.hline(7, 10, 3, pal.c("cha", 0))
    cv.hline(8, 9, 4, pal.c("cha", 6))
    # Semicircular hinged cedar half-lid resting on back-right of Left Tun (x=17..27, y=9..13)
    cv.fill_polygon([(18, 9), (26, 11), (27, 13), (17, 12)], pal.c("cha", 0))
    cv.line(18, 10, 25, 11, pal.c("cha", 6))
    cv.line(18, 11, 26, 12, pal.c("cha", 5))

    # Right Vat 3/4 Closed Cedar Fermentation Lid + Copper Dome Airlock (y=6..16)
    cv.fill_ellipse(46.5, 13.0, 11.5, 4.2, pal.c("cha", 0))
    cv.fill_ellipse(46.5, 13.0, 10.3, 3.3, pal.c("cha", 5))
    cv.fill_ellipse(46.5, 12.8, 8.8, 2.4, pal.c("cha", 6))
    for sx in (41, 45, 49, 52):
        cv.line(sx, 11, sx, 14, pal.c("cha", 4))
    # Domed Copper Fermentation Airlock & Bubbling Glass Sight-Tube atop Right Vat (x=44..50, y=5..13)
    cv.rect(44, 9, 49, 12, pal.c("brick", 0))
    cv.rect(45, 9, 48, 11, pal.c("aka", 5))
    cv.px(45, 9, pal.c("aka", 7))
    cv.rect(45, 5, 48, 8, pal.c("glass", 0))
    cv.rect(46, 6, 47, 8, pal.c("glass", 5))
    cv.px(46, 6, pal.c("white", 6))


def _draw_copper_transfer_pipe_and_honey_jars(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Adds the arched copper transfer pipe, valve wheel, brass spigots & golden honey jars."""
    # Overhead Arched Burnished-Copper Siphon Transfer Pipe bridging Left Tun -> Right Tun (x=24..39, y=6..18)
    # Flanged copper bulkhead collars on vat rims
    for fx, fy in ((24, 13), (38, 13)):
        cv.rect(fx, fy, fx + 2, fy + 3, pal.c("brick", 0))
        cv.rect(fx + 1, fy + 1, fx + 1, fy + 2, pal.c("aka", 6))
    # Vertical risers & horizontal overhead bridge (y=7..9)
    cv.rect(25, 7, 27, 14, pal.c("brick", 0))
    cv.vline(26, 8, 13, pal.c("aka", 6))
    cv.rect(36, 7, 38, 14, pal.c("brick", 0))
    cv.vline(37, 8, 13, pal.c("aka", 5))
    cv.rect(25, 7, 38, 9, pal.c("brick", 0))
    cv.hline(26, 37, 8, pal.c("aka", 6))
    cv.hline(27, 35, 7, pal.c("aka", 7))  # warm copper specular highlight!

    # Central Crimson-Spoked Brass Pressure Valve Wheel on overhead pipe (x=30..33, y=4..10)
    cv.fill_ellipse(31.5, 6.5, 2.5, 2.5, pal.c("red", 0))
    cv.fill_ellipse(31.5, 6.5, 1.7, 1.7, pal.c("red", 4))
    cv.px(31, 6, pal.c("yellow", 5))
    cv.px(31, 10, pal.c("orange", 4))  # brass valve body below pipe

    # Mid-level Copper Equalizer Manifold & Sight-Glass linking lower belly of both tuns (x=28..35, y=28..31)
    cv.rect(28, 28, 35, 30, pal.c("brick", 0))
    cv.hline(29, 34, 29, pal.c("aka", 6))
    cv.rect(31, 28, 32, 30, pal.c("glass", 0))
    cv.hline(31, 32, 29, pal.c("orange", 5))  # golden wort visible in sight-glass!

    # Front Brass Draw-Off Spigots on both vats (x=16, y=30..33 & x=46, y=30..33)
    for sx in (16, 46):
        cv.rect(sx - 1, 30, sx + 1, 32, pal.c("orange", 0))
        cv.px(sx, 30, pal.c("yellow", 5))
        cv.px(sx, 31, pal.c("orange", 4))
        cv.px(sx, 32, pal.c("orange", 3))

    # Small Wooden Tasting/Drip Bucket beneath Left Spigot (x=13..19, y=39..45)
    cv.rect(13, 39, 19, 45, pal.c("cha", 0))
    cv.rect(14, 40, 18, 44, pal.c("cha", 5))
    cv.vline(14, 40, 44, pal.c("cha", 6))
    cv.hline(13, 19, 42, pal.c("kuro", 1))
    cv.hline(14, 18, 39, pal.c("orange", 4))  # golden mead inside tasting bucket!

    # Cluster of Golden Nordic Wildflower Honey Jars & Stoneware Mead Jug in center-front (x=27..44, y=34..46)
    # Jar 1: Plump Glass Honey Pot with Crimson Cloth Bonnet (x=28..35, y=35..45)
    cv.fill_ellipse(31.5, 41.0, 3.8, 3.6, pal.c("orange", 0))
    cv.fill_ellipse(31.5, 41.0, 2.9, 2.7, pal.c("orange", 4))
    cv.fill_ellipse(31.0, 40.5, 1.8, 1.6, pal.c("orange", 5))
    cv.px(30, 39, pal.c("white", 6))  # crisp glass specular glint
    cv.px(31, 40, pal.c("yellow", 5))
    # Scalloped crimson cloth lid tied with twine (y=35..38)
    cv.rect(29, 35, 34, 38, pal.c("red", 0))
    cv.hline(30, 33, 36, pal.c("red", 4))
    cv.hline(29, 34, 37, pal.c("yellow", 4))
    cv.px(30, 35, pal.c("red", 5))

    # Jar 2: Crisp Open Glass Honey Pot with Amber Rim & Grooved Wooden Dipper (x=36..42, y=37..45)
    cv.rect(37, 39, 41, 44, pal.c("orange", 0))
    cv.rect(36, 40, 42, 43, pal.c("orange", 0))
    cv.rect(37, 40, 41, 43, pal.c("orange", 4))
    cv.rect(38, 40, 40, 42, pal.c("orange", 5))
    cv.px(37, 40, pal.c("white", 6))
    # Crisp glass collar & golden honey meniscus at mouth of jar
    cv.rect(37, 38, 41, 39, pal.c("glass", 0))
    cv.hline(38, 40, 38, pal.c("glass", 6))
    cv.hline(38, 40, 39, pal.c("yellow", 5))
    # Wooden honey dipper sticking diagonally up-right (x=40..44, y=34..38)
    cv.line(40, 38, 44, 34, pal.c("cha", 0))
    cv.line(40, 37, 43, 34, pal.c("cha", 7))

    # Wax-Sealed Stoneware Mead Flagon at far right foreground (x=55..61, y=35..45)
    cv.fill_ellipse(58.0, 41.5, 3.2, 3.5, pal.c("stone", 0))
    cv.fill_ellipse(58.0, 41.5, 2.3, 2.6, pal.c("cream", 4))
    cv.px(57, 40, pal.c("white", 6))
    cv.hline(56, 60, 42, pal.c("cha", 4))  # stoneware glaze band
    cv.rect(57, 36, 59, 38, pal.c("stone", 0))
    cv.vline(58, 35, 37, pal.c("red", 3))  # red beeswax bottle seal!
    cv.px(58, 35, pal.c("red", 5))


def build_mead_brewing_tuns(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_trestle_and_coopered_mead_vats(cv, pal)
    _draw_copper_transfer_pipe_and_honey_jars(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 6: sn-f18-in-polar-bear-pelt-rug.png (4x3 = 64x48px, furniture)
# Flat 3/4 Pure-White Polar-Bear Full Pelt Rug (hang: false, zero yellow cast!)
# on crimson-trimmed felt backing.
# ===========================================================================


def _draw_crimson_felt_and_polar_bear_body(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the crimson-trimmed felt backing & pure arctic-white splayed ursine pelt.

    CRITICAL: Uses ONLY `white` (#626f80..#f7fbff) & `coolwhite` (#55677c..#e7f3ff)
    on the bear fur — every single RGB has B >= G >= R (0% yellow cast!).
    """
    # 1) Scalloped Crimson Wool-Felt Backing Silhouette + subtle SE floor contact shadow
    torso_felt = [
        (11, 14), (21, 11), (35, 11), (46, 13), (50, 18),
        (50, 30), (46, 35), (35, 37), (21, 37), (11, 34), (7, 24),
    ]
    limbs_felt = [
        # NW Hind Leg & Wide Bear Paw
        [(18, 15), (12, 8), (8, 8), (6, 11), (9, 16), (14, 19)],
        # SW Hind Leg & Wide Bear Paw
        [(18, 33), (12, 40), (8, 40), (6, 37), (9, 32), (14, 29)],
        # NE Foreleg & Massive Polar-Bear Front Paw
        [(36, 14), (44, 6), (49, 6), (52, 10), (48, 16), (41, 18)],
        # SE Foreleg & Massive Polar-Bear Front Paw
        [(36, 34), (44, 42), (49, 42), (52, 38), (48, 32), (41, 30)],
    ]
    # Subtle 1px SE floor contact shadow under felt backing
    cv.fill_polygon([(x + 1, y + 1) for x, y in torso_felt], pal.c("pavement", 0), only_empty=True)
    for lp in limbs_felt:
        cv.fill_polygon([(x + 1, y + 1) for x, y in lp], pal.c("pavement", 0), only_empty=True)

    # Rich dark-crimson contour & scarlet-maple wool felt interior
    cv.fill_polygon(torso_felt, pal.c("maple", 0))
    for lp in limbs_felt:
        cv.fill_polygon(lp, pal.c("maple", 0))
    cv.fill_ellipse(6.5, 24.0, 3.2, 2.8, pal.c("maple", 0))  # stubby bear tail backing

    # Inset crimson felt fill (maple[3] + red[2..3] bright scarlet pinked trim!)
    for y in range(6, 43):
        for x in range(5, 53):
            if not cv.is_opaque(x, y):
                continue
            if all(cv.is_opaque(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                edge_dist = sum(
                    1 for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)) if not cv.is_opaque(x + ox, y + oy)
                )
                if edge_dist > 0 and (x + y) % 2 == 0:
                    cv.px(x, y, pal.c("red", 3))
                else:
                    cv.px(x, y, pal.c("maple", 3 if y < 28 else 2))

    # Crisp silver-white whip-stitch ticks along crimson felt border
    for sx in range(18, 39, 3):
        cv.px(sx, 12, pal.c("white", 4))
        cv.px(sx, 36, pal.c("white", 3))

    # 2) Broad Splayed Pure-White Polar-Bear Fur Pelt (inset ~2px inside crimson felt)
    torso_fur = [
        (13, 16), (22, 13), (35, 13), (45, 15), (48, 19),
        (48, 29), (45, 33), (35, 35), (22, 35), (13, 32), (9, 24),
    ]
    limbs_fur = [
        [(19, 17), (12, 10), (9, 10), (8, 12), (11, 16), (16, 19)],
        [(19, 31), (12, 38), (9, 38), (8, 36), (11, 32), (16, 29)],
        [(37, 16), (44, 8), (48, 8), (50, 11), (46, 16), (41, 18)],
        [(37, 32), (44, 40), (48, 40), (50, 37), (46, 32), (41, 30)],
    ]
    # Soft cool-silver fur contour (`coolwhite[0]`, never black!)
    cv.fill_polygon(torso_fur, pal.c("coolwhite", 0))
    for lf in limbs_fur:
        cv.fill_polygon(lf, pal.c("coolwhite", 0))
    cv.fill_ellipse(7.5, 24.0, 2.3, 2.0, pal.c("coolwhite", 0))  # stubby polar-bear tail

    # Sculpt thick, plush pure-white Arctic fur tufts across torso, shoulder hump & limbs!
    for y in range(8, 41):
        for x in range(7, 51):
            if cv.get(x, y) != pal.c("coolwhite", 0):
                continue
            inner = all(
                cv.get(x + ox, y + oy) not in (CLEAR, pal.c("pavement", 0), pal.c("maple", 0), pal.c("maple", 2), pal.c("maple", 3), pal.c("red", 3))
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if not inner:
                # Soften top-left sunlit fur rim so pelt reads fluffy & plush
                if x + y < 52:
                    cv.px(x, y, pal.c("white", 2))
                continue

            dy_spine = abs(y - 24)
            h = dhash(x // 2, y, 151)  # 2px-wide horizontal fur lock clusters!
            if dy_spine <= 1 and 14 <= x <= 43:
                # Subtle cool silver-ice spinal fur ridge
                col = pal.c("coolwhite", 3 if h > 95 else 2)
            elif 32 <= x <= 41 and dy_spine <= 5:
                # Raised polar-bear shoulder hump catching pure snow-white crown light
                col = pal.c("white", 6 if (y <= 25 and h > 60) else 5)
            elif y < 23:
                # Sunlit upper-north flank in gleaming pure snow-white (#f7fbff / #e6f0fc)
                col = pal.c("white", 6 if h > 90 else 5)
            elif y <= 28:
                col = pal.c("white", 5 if h > 110 else 4)
            else:
                # Cool blue-white shaded south flank (#d8e3f0 / #c4cfde)
                col = pal.c("white", 4 if h > 130 else 3)
            cv.px(x, y, col)

    # Fluffy tufted fur locks breaking straight edges + 5 curved dark-ebony claws on all 4 paws!
    paw_claws = [
        # NW Hind Paw claws pointing NW
        [(7, 9), (8, 8), (10, 8), (6, 11), (6, 13)],
        # SW Hind Paw claws pointing SW
        [(7, 39), (8, 40), (10, 40), (6, 37), (6, 35)],
        # NE Forepaw massive ursine claws pointing NE
        [(46, 6), (48, 6), (50, 7), (51, 9), (51, 11)],
        # SE Forepaw massive ursine claws pointing SE
        [(46, 42), (48, 42), (50, 41), (51, 39), (51, 37)],
    ]
    for claw_set in paw_claws:
        for cx, cy in claw_set:
            cv.px(cx, cy, pal.c("kuro", 0))
            if cx >= 46:
                cv.px(cx - 1, cy, pal.c("steel", 4))


def _draw_polar_bear_head_and_muzzle(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the 3D taxidermy pure-white polar-bear head, ears, snout & coal-black nose."""
    # Tightly fitted crimson felt head-collar & snout trim under 3D raised bear head
    cv.fill_ellipse(50.5, 24.4, 6.8, 7.2, pal.c("maple", 0))
    cv.fill_ellipse(56.2, 24.5, 5.2, 4.7, pal.c("maple", 0))
    cv.fill_ellipse(50.5, 24.4, 5.8, 6.2, pal.c("maple", 3))
    cv.fill_ellipse(56.0, 24.5, 4.2, 3.7, pal.c("red", 3))

    # Small Rounded Ursine Ears at NW (x=45..49, y=15..19) & SW (x=45..49, y=29..33)
    for ey, inner_y in ((17.0, 17), (31.0, 31)):
        cv.fill_ellipse(47.2, ey, 2.5, 2.2, pal.c("coolwhite", 0))
        cv.fill_ellipse(47.2, ey, 1.7, 1.5, pal.c("white", 6 if ey < 24 else 4))
        cv.px(47, inner_y, pal.c("pink", 2))
        cv.px(48, inner_y, pal.c("coolwhite", 2))

    # Broad Domed Polar-Bear Skull & Cheek Ruff (x=45..56, y=17..31)
    cv.fill_ellipse(50.5, 24.0, 5.6, 5.9, pal.c("coolwhite", 0))
    for y in range(18, 30):
        for x in range(45, 56):
            nx = (x - 50.5) / 4.8
            ny = (y - 24.0) / 5.0
            if nx * nx + ny * ny <= 1.0:
                if y < 23:
                    col = pal.c("white", 6)
                elif y < 27:
                    col = pal.c("white", 5)
                else:
                    col = pal.c("white", 4 if x < 52 else 3)
                cv.px(x, y, col)
    # Subtle cool-silver brow furrow between eyes
    cv.hline(49, 53, 24, pal.c("coolwhite", 3))
    cv.px(48, 22, pal.c("coolwhite", 3))
    cv.px(48, 26, pal.c("coolwhite", 3))

    # Long Tapered Ursine Snout / Bridge of Nose projecting East (x=52..60, y=20..28)
    cv.fill_ellipse(56.0, 24.0, 4.3, 3.5, pal.c("coolwhite", 0))
    for y in range(21, 28):
        for x in range(53, 60):
            nx = (x - 55.8) / 3.5
            ny = (y - 24.0) / 2.6
            if nx * nx + ny * ny <= 1.0:
                sh = 6 if y <= 23 else (5 if y <= 25 else 4)
                cv.px(x, y, pal.c("white", sh))

    # Dark Glass Taxidermy Eyes with crisp pure-white catchlights
    cv.rect(52, 20, 53, 21, pal.c("kuro", 0))
    cv.px(52, 20, pal.c("steel", 5))
    cv.rect(52, 27, 53, 28, pal.c("kuro", 0))
    cv.px(52, 27, pal.c("steel", 5))

    # Glossy Coal-Black Polar-Bear Nose Pad & Dark Lip Seam (x=58..60, y=22..26)
    cv.rect(58, 23, 60, 25, pal.c("kuro", 0))
    cv.px(59, 22, pal.c("kuro", 1))
    cv.px(58, 23, pal.c("steel", 5))  # wet nose specular highlight!
    cv.hline(55, 58, 26, pal.c("kuro", 1))  # dark ursine mouth line


def build_polar_bear_pelt_rug(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_crimson_felt_and_polar_bear_body(cv, pal)
    _draw_polar_bear_head_and_muzzle(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("sn-f18-in-sauna-stone-stove.png", (48, 64), build_sauna_stone_stove),
    ("sn-f18-in-sauna-tiered-bench.png", (64, 48), build_sauna_tiered_bench),
    ("sn-f18-in-frost-crystal-altar.png", (64, 48), build_frost_crystal_altar),
    ("sn-f18-in-dwarven-frost-anvil-forge.png", (64, 48), build_dwarven_frost_anvil_forge),
    ("sn-f18-in-mead-brewing-tuns.png", (64, 48), build_mead_brewing_tuns),
    ("sn-f18-in-polar-bear-pelt-rug.png", (64, 48), build_polar_bear_pelt_rug),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f41_snow_interiors_b_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0:
                failed += 1
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )
            staged_files.append(stage_path)

            if preview_4x_dir is not None:
                preview_4x_dir.mkdir(parents=True, exist_ok=True)
                up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
                up.save(preview_4x_dir / filename, format="PNG")

        if failed:
            print(f"F41 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F41 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F41 Snow-North Indoor Sauna, Frost-Sanctum & Smithy Furniture B (6 PNGs)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Target output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path (snow-north.json)",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
