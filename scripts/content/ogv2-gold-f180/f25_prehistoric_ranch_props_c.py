#!/usr/bin/env python3
"""F25 — Authentic object-gen-v2 Gold Standard Prehistoric Outdoor Dino-Ranch & Ritual Props C.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `prehistoric`:
  1. pr-f18-prop-dino-feeding-trough.png (4x2 = 64x32px, type: "prop")
     Hollowed Log & Basalt Dino Feed Trough heaped with lush cycad fronds,
     giant red berries & bone tether ring.
  2. pr-f18-prop-obsidian-waymarker.png  (2x4 = 32x64px, type: "prop")
     Standing Black-Obsidian Monolith Waystone carved with glowing red-ochre
     sun-spiral & lashed feather fetishes.
  3. pr-f18-prop-tar-bucket-winch.png    (3x3 = 48x48px, type: "prop")
     Timber Tripod Pitch-Gathering Winch hoisting a dripping pitch-clay pot
     over a basalt rim.
  4. pr-f18-prop-bee-log-apiary.png      (3x3 = 48x48px, type: "prop")
     Wild Jungle Hollowed-Stump Honey Apiary oozing golden honeycomb with
     woven grass smoker & clay honey jar.
  5. pr-f18-prop-bone-chime-arch.png     (3x4 = 48x64px, type: "prop")
     Curved Antler & Driftwood Entrance Archway hung with rattling bleached
     bone wind-chimes, shells & feathers.
  6. pr-f18-prop-petroglyph-boulder.png  (4x3 = 64x48px, type: "prop")
     Mossy Red-Sandstone Cliff Boulder painted in red/white/charcoal ochre
     with a mammoth-hunt mural scene (pure hunting silhouettes, zero letters!).

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/prehistoric.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric & figurative prehistoric motifs).
  - Material-colored [0] ramp contours (`wood[0]`, `stone[0]`, `kuro[0]`,
    `cream[0]`, `cha[0]`, `aka[0]`, `straw[0]`, `foliage[0]`).
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around prehistoric.json returning exact opaque RGBA colors."""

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

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        shader: Callable[[int, int], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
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
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    col = shader(x, y)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def contact_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        def _shade(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            return inner if d < 0.72 else outer

        self.fill_ellipse(cx, cy, rx, ry, _shade, only_empty=True)

    def draw_cobble_34(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[RGBA],
        *,
        moss_top: RGBA | None = None,
    ) -> None:
        """Sculpted 3/4 rounded basalt/sandstone cobble with sunlit top & material [0] contour."""
        def _shade(x: int, y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            if d > 0.83:
                return ramp[0]
            if moss_top is not None and ny < -0.25 and ((x + y) % 3 != 0):
                return moss_top
            lit = -0.45 * nx - 0.75 * ny
            if lit > 0.36:
                return ramp[min(len(ramp) - 1, 5)]
            if lit > 0.08:
                return ramp[min(len(ramp) - 1, 4)]
            if lit > -0.22:
                return ramp[min(len(ramp) - 1, 3)]
            if lit > -0.50:
                return ramp[min(len(ramp) - 1, 2)]
            return ramp[1]

        self.fill_ellipse(cx, cy, rx, ry, _shade)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        return im


# ===========================================================================
# 1. pr-f18-prop-dino-feeding-trough.png (4x2 = 64x32px, type: "prop")
#    Hollowed Log & Basalt Dino Feed Trough heaped with lush cycad fronds,
#    giant red berries & bone tether ring.
# ===========================================================================


def _draw_trough_ground_and_basalt_cradles(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    flagstone = pal.ramp("flagstone")
    moss = pal.ramp("moss")

    # Wide grounded 2-tone contact shadow under hollowed log & basalt saddles
    cv.contact_shadow_ellipse(32.5, 26.8, 28.5, 4.2, ink[0], asphalt[0])
    cv.contact_shadow_ellipse(12.0, 27.5, 7.5, 3.2, ink[0], ink[1])
    cv.contact_shadow_ellipse(52.0, 27.5, 7.5, 3.2, ink[0], ink[1])

    # Left & Right notched columnar basalt saddle blocks supporting the log
    for side_idx, (bx0, bx1) in enumerate(((7, 16), (47, 56))):
        # Polygonal basalt pillar block with U-notch at top
        pts = [
            (bx0 + 1, 16),
            (bx1 - 1, 16),
            (bx1 + 1, 20),
            (bx1 + 1, 27),
            (bx1 - 1, 29),
            (bx0 + 1, 29),
            (bx0 - 1, 27),
            (bx0 - 1, 20),
        ]

        def _basalt_saddle(x: int, y: int, x0: int = bx0, x1: int = bx1, sidx: int = side_idx) -> RGBA:
            if y == 29 or x <= x0 - 1 or x >= x1 + 1:
                return stone[0]
            if y <= 18:
                return stone[5] if x < (x0 + x1) // 2 else stone[4]
            # Vertical columnar facets across front of basalt saddle
            mid = (x0 + x1) // 2
            if x == mid or x == x0 + 2:
                return stone[1]
            if x < mid:
                return stone[4] if ((x + y + sidx) % 4 != 0) else stone[3]
            if x < x1 - 1:
                return stone[2] if ((x + y) % 3 != 0) else flagstone[2]
            return stone[1]

        cv.fill_polygon(pts, _basalt_saddle)
        # Chiseled top outer ears flanking the log cradle
        cv.rect(bx0 - 1, 14, bx0 + 1, 18, stone[4])
        cv.hline(bx0 - 1, bx0 + 1, 14, stone[6])
        cv.vline(bx0 - 2, 15, 27, stone[0])
        cv.rect(bx1 - 1, 14, bx1 + 1, 18, stone[3])
        cv.hline(bx1 - 1, bx1 + 1, 14, stone[5])
        cv.vline(bx1 + 2, 15, 27, stone[0])
        cv.hline(bx0 - 1, bx1 + 1, 29, stone[0])
        # Moss tufts growing on damp lower basalt corners
        cv.px(bx0, 26, moss[3])
        cv.px(bx0 + 1, 27, moss[2])
        cv.px(bx1 - 1, 27, moss[2])

    # Small wedged chock cobbles beside cradles
    cv.draw_cobble_34(6.0, 27.5, 2.6, 1.8, flagstone, moss_top=moss[3])
    cv.draw_cobble_34(57.5, 27.5, 2.8, 1.9, stone, moss_top=moss[4])


def _draw_hollowed_log_body(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    darkwood = pal.ramp("darkwood")
    floorwood = pal.ramp("floorwood")
    moss = pal.ramp("moss")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")

    # Main 3/4 cylindrical hollowed tree-trunk body (x=4..59, y=9..25)
    for y in range(9, 26):
        # Curved end profiles at left & right
        dy = (y - 17.0) / 8.2
        inset = int(round(max(0.0, dy * dy * 2.6)))
        lx = 4 + inset
        rx = 59 - inset
        for x in range(lx, rx + 1):
            # Contour along outer rim & bottom belly
            if y == 9 or y == 25 or x == lx or x == rx:
                cv.px(x, y, wood[0])
                continue
            # Back bark rim top bevel (y=10..11)
            if y == 10:
                cv.px(x, y, cedar[5] if ((x * 5) % 7 != 0) else cedar[4])
                continue
            if y == 11:
                cv.px(x, y, cedar[3] if ((x + 2) % 5 != 0) else wood[4])
                continue
            # Deep carved trough hollow interior (y=12..16)
            if 12 <= y <= 16 and (lx + 4) <= x <= (rx - 4):
                if y == 12:
                    cv.px(x, y, floorwood[2] if x % 6 != 0 else darkwood[3])
                elif y <= 14:
                    cv.px(x, y, darkwood[1] if ((x + y) % 4 != 0) else darkwood[2])
                else:
                    cv.px(x, y, darkwood[2] if ((x * 3) % 5 != 0) else wood[2])
                continue
            # Front carved lip of hollowed log (y=17)
            if y == 17 and (lx + 3) <= x <= (rx - 3):
                cv.px(x, y, cedar[5] if ((x + 1) % 6 != 0) else floorwood[4])
                continue
            # Front rounded furrowed bark belly (y=18..24)
            furrow = ((x * 3 + y * 2) % 9 == 0) or (y == 21 and (x % 7 in (2, 3)))
            knot = (x in (19, 20, 42, 43)) and (y in (20, 21))
            if knot:
                cv.px(x, y, wood[1] if y == 21 else wood[2])
            elif y == 18:
                cv.px(x, y, wood[5] if not furrow else wood[3])
            elif y in (19, 20):
                cv.px(x, y, wood[4] if not furrow else wood[2])
            elif y in (21, 22):
                cv.px(x, y, wood[3] if not furrow else wood[1])
            elif y == 23:
                cv.px(x, y, wood[2] if not furrow else darkwood[1])
            else:
                cv.px(x, y, wood[1])

    # Left & Right visible 3/4 cross-cut sapwood end-grain disks
    def _end_grain(x: int, y: int, nx: float, ny: float) -> RGBA:
        r = math.hypot(nx, ny)
        if r > 0.84:
            return wood[0]
        if r > 0.68:
            return wood[2]
        if 0.40 < r < 0.54:
            return floorwood[3]
        if r < 0.22:
            return floorwood[1]
        return cedar[5] if (nx + ny < 0.1) else cedar[4]

    cv.fill_ellipse(5.8, 17.2, 3.2, 6.8, _end_grain)
    # Carve top notch into left end-grain so trough hollow clearly connects
    cv.rect(5, 12, 8, 15, darkwood[2])
    cv.hline(5, 8, 11, floorwood[4])

    # Right end cap bevel (partially turned away in 3/4)
    for y in range(12, 24):
        cv.px(58, y, wood[2] if y < 18 else wood[1])
        cv.px(57, y, cedar[3] if y < 17 else wood[2])

    # Damp emerald jungle moss patches creeping across bark belly
    for mx, my in ((16, 19), (17, 19), (17, 20), (38, 22), (39, 22), (40, 23), (44, 19), (45, 19)):
        cv.px(mx, my, moss[4] if my <= 19 else moss[3])
        cv.px(mx, my + 1, moss[2])

    # Heavy braided fiber/rawhide straps lashing log down onto the two basalt cradles
    for sx in (11, 12, 51, 52):
        for y in range(17, 26):
            if y in (17, 25):
                cv.px(sx, y, cha[0])
            else:
                cv.px(sx, y, straw[4] if ((sx + y) % 2 == 0) else cha[4])
        cv.px(sx - 1, 20, cha[1])
        cv.px(sx + 1, 22, cha[1])


def _draw_cycad_fronds_berries_and_tether(cv: PixelCanvas, pal: PaletteBank) -> None:
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    white = pal.ramp("white")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")

    # Helper for lush multi-leaflet prehistoric cycad fronds arching out of trough
    def _cycad_frond(rx0: int, ry0: int, rx1: int, ry1: int, bright: bool) -> None:
        steps = max(abs(rx1 - rx0), abs(ry1 - ry0), 1)
        for i in range(steps + 1):
            t = i / steps
            fx = int(round(rx0 + (rx1 - rx0) * t))
            fy = int(round(ry0 + (ry1 - ry0) * t - math.sin(t * math.pi) * 2.3))
            cv.px(fx, fy, green[4] if bright else foliage[5])
            cv.px(fx, fy + 1, foliage[2], only_empty=True)
            if 1 <= i <= steps - 1:
                span = 2 if (0.2 < t < 0.82) else 1
                c_up = green[5] if bright else foliage[6]
                c_mid = green[3] if bright else foliage[4]
                cv.vline(fx - 1, fy - span, fy - 1, c_up if i % 2 == 0 else c_mid)
                cv.vline(fx + 1, fy + 1, fy + span, foliage[3] if span == 1 else foliage[2])

    # Dense mounded bed of chopped jungle greens inside trough hollow (x=9..55, y=8..16)
    for y in range(8, 17):
        arch = int(round(2.4 * math.sin(((y - 8) / 8.0) * math.pi)))
        for x in range(10 - arch // 2, 54 + arch // 2):
            top_edge = 9 + max(-2, min(2, int(round(1.6 * math.sin(x * 0.34) + math.cos(x * 0.21)))))
            if top_edge <= y <= 16:
                if y == top_edge:
                    cv.px(x, y, foliage[1])
                elif y == top_edge + 1:
                    cv.px(x, y, green[4] if (x // 2) % 2 == 0 else foliage[6])
                elif y <= 13:
                    cv.px(x, y, foliage[4] if ((x // 2 + y) % 2 == 0) else green[2])
                else:
                    cv.px(x, y, foliage[2] if y <= 15 else foliage[1])

    for args_f in (
        (18, 14, 8, 5, True), (23, 13, 15, 4, False), (30, 13, 27, 3, True),
        (35, 13, 41, 4, True), (43, 14, 52, 5, False), (47, 15, 57, 8, True),
        (19, 15, 14, 20, True), (41, 15, 46, 20, False),
    ):
        _cycad_frond(*args_f)

    # Plump glossy giant crimson dino-berries heaped among cycad fronds + 1 spilled on ground
    for bcx, bcy, br in (
        (16.0, 12.5, 2.2), (19.5, 13.8, 2.0), (26.5, 11.2, 2.4),
        (29.8, 13.2, 2.2), (32.5, 11.8, 2.0), (37.5, 13.5, 2.3),
        (40.5, 11.8, 2.1), (48.5, 13.2, 2.2), (45.5, 28.2, 2.0),
    ):
        cv.fill_ellipse(bcx, bcy, br, br * 0.92, lambda _x, _y, nx, ny: (
            red[0] if math.hypot(nx, ny) > 0.82 else (
                white[6] if (nx < -0.18 and ny < -0.18 and math.hypot(nx, ny) < 0.55) else (
                    red[5] if nx + ny < -0.15 else (red[3] if nx + ny < 0.30 else red[1])
                )
            )
        ))
        cv.px(int(bcx), int(bcy - br), orange[4])

    # Spilled cycad leaflet beside ground berry
    cv.line(18, 28, 23, 29, foliage[4])
    cv.line(19, 29, 22, 30, foliage[1])

    # Carved Bleached Mammoth-Bone Tether Ring mounted on front-center of log (x=25..33, y=18..27)
    # Bone staple socket driven into bark
    cv.rect(27, 18, 31, 20, cream[4])
    cv.hline(27, 31, 17, cream[0])
    cv.px(28, 18, white[6])
    cv.px(30, 18, white[6])
    # Heavy circular carved bone ring hanging from staple
    for ry in range(19, 27):
        for rx in range(25, 34):
            dx = (rx - 29.0) / 3.8
            dy = (ry - 22.8) / 3.6
            d = math.hypot(dx, dy)
            if 0.45 <= d <= 1.02:
                if d > 0.86 or d < 0.56:
                    cv.px(rx, ry, cream[0])
                elif dx + dy < -0.2:
                    cv.px(rx, ry, white[6])
                elif dx + dy < 0.3:
                    cv.px(rx, ry, cream[5])
                else:
                    cv.px(rx, ry, kinari[2])
    # Braided rawhide lead-rope stub knotted to bottom of bone tether ring
    cv.line(29, 25, 34, 29, straw[4])
    cv.line(29, 26, 33, 29, cha[3])
    cv.px(34, 29, cha[0])


def build_dino_feeding_trough(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_trough_ground_and_basalt_cradles(cv, pal)
    _draw_hollowed_log_body(cv, pal)
    _draw_cycad_fronds_berries_and_tether(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. pr-f18-prop-obsidian-waymarker.png (2x4 = 32x64px, type: "prop")
#    Standing Black-Obsidian Monolith Waystone carved with glowing red-ochre
#    sun-spiral & lashed feather fetishes.
# ===========================================================================


def _draw_waymarker_cairn_plinth(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    flagstone = pal.ramp("flagstone")
    moss = pal.ramp("moss")
    foliage = pal.ramp("foliage")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    aka = pal.ramp("aka")

    # Grounded 2-tone contact shadow
    cv.contact_shadow_ellipse(16.5, 57.5, 13.5, 4.8, ink[0], asphalt[0])

    # Stepped mossy basalt & sandstone socket cairn (x=4..27, y=46..59)
    plinth_pts = [
        (7, 46),
        (24, 46),
        (28, 50),
        (28, 56),
        (24, 59),
        (7, 59),
        (3, 56),
        (3, 50),
    ]

    def _plinth_shade(x: int, y: int) -> RGBA:
        if y >= 58 or x <= 4 or x >= 27:
            return stone[0]
        # 3/4 top terrace ring of cairn socket (y=46..50)
        if y <= 50:
            if y == 46:
                return stone[0]
            return stone[5] if x < 16 else stone[4]
        # Stepped stone front masonry blocks
        joint = (y == 54) or (y < 54 and x in (11, 20)) or (y > 54 and x in (8, 16, 23))
        if joint:
            return stone[1]
        if x < 12:
            return stone[4] if ((x + y) % 3 != 0) else stone[3]
        if x < 21:
            return stone[3] if ((x + y) % 4 != 0) else flagstone[2]
        return stone[2]

    cv.fill_polygon(plinth_pts, _plinth_shade)

    # Wedged chock cobbles & emerald jungle moss cushions around socket base
    cv.draw_cobble_34(7.2, 55.8, 3.8, 2.5, stone, moss_top=moss[4])
    cv.draw_cobble_34(24.5, 55.5, 3.6, 2.4, flagstone, moss_top=moss[3])
    cv.draw_cobble_34(14.0, 56.8, 4.2, 2.4, stone, moss_top=moss[4])

    # Lush fern & moss tufts sprouting from stone crevices
    for fx, fy in ((5, 51), (6, 50), (7, 51), (25, 50), (26, 51)):
        cv.px(fx, fy, foliage[5] if fy == 50 else moss[3])
    cv.line(4, 53, 2, 50, foliage[4])
    cv.line(27, 53, 29, 51, foliage[3])

    # Small bleached raptor-skull / spiral shell ritual offering at front-right foot
    cv.fill_ellipse(20.5, 57.2, 2.6, 1.8, lambda _x, _y, nx, ny: (
        cream[0] if math.hypot(nx, ny) > 0.80 else (white[6] if nx + ny < -0.1 else cream[4])
    ))
    cv.px(20, 57, aka[3])


def _draw_obsidian_monolith_shaft(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")

    # Tall tapered hexagonal black-obsidian monolith (x=8..24, y=3..50)
    # 1) Sculpted 3/4 multi-faceted volcanic-glass top crown (y=3..15 — prominent 3/4 top bevels!)
    crown_top_left = [(15, 3), (19, 5), (15, 13), (9, 10), (11, 5)]
    crown_top_right = [(15, 3), (21, 6), (23, 11), (19, 14), (15, 13)]

    def _crown_tl(x: int, y: int) -> RGBA:
        if y <= 4 or x <= 10:
            return kuro[0]
        # Mirror-bright sunlit obsidian bevel!
        if x + y < 20:
            return glass[6] if (x + y) % 3 == 0 else kuro[7]
        return glass[5] if x < 14 else kuro[6]

    def _crown_tr(x: int, y: int) -> RGBA:
        if x >= 22 or y <= 5:
            return kuro[0]
        return kuro[5] if y < 10 else glass[3]

    cv.fill_polygon(crown_top_left, _crown_tl)
    cv.fill_polygon(crown_top_right, _crown_tr)

    # 2) Broad front chipped obsidian face (x=8..20, y=10..49) + darker 3D right side plane (x=20..24)
    front_pts = [
        (9, 10),
        (15, 13),
        (20, 13),
        (21, 48),
        (15, 50),
        (8, 48),
    ]
    right_pts = [
        (20, 13),
        (23, 11),
        (24, 46),
        (21, 48),
    ]

    def _obsidian_front(x: int, y: int) -> RGBA:
        if x <= 8 or y >= 49:
            return kuro[0]
        # Crisp left specular ridge between top-left light and front obsidian plane
        if x == 9:
            return glass[5] if (y % 5 != 0) else kuro[6]
        if x == 10 and y < 38:
            return kuro[4]
        # Conchoidal curved glass fracture ripples across volcanic stone
        ripple = int(round(2.0 * math.sin((y * 0.32) + (x * 0.25))))
        if ripple == 2 and (11 <= x <= 18) and (y % 6 in (1, 2)):
            return glass[2] if x < 16 else kuro[3]
        if (x + y * 2) % 11 == 0:
            return kuro[3]
        return kuro[2] if x < 16 else kuro[1]

    def _obsidian_right(x: int, y: int) -> RGBA:
        if x >= 23 or y >= 47:
            return kuro[0]
        if x == 20:
            return kuro[3]  # front-to-side arris highlight
        return kuro[1] if ((x + y) % 4 != 0) else glass[0]

    cv.fill_polygon(front_pts, _obsidian_front)
    cv.fill_polygon(right_pts, _obsidian_right)

    # Crisp volcanic-glass silhouette & facet ridge accents
    cv.line(15, 3, 10, 9, kuro[0])
    cv.line(15, 3, 22, 9, kuro[0])
    cv.line(9, 10, 15, 13, glass[6])
    cv.line(15, 13, 20, 13, kuro[6])
    cv.line(20, 13, 23, 11, kuro[4])
    # Chipped obsidian flake scars along side edges
    for ny in (19, 27, 36, 43):
        cv.px(9, ny, kuro[6])
        cv.px(10, ny + 1, glass[4])
        cv.px(22, ny - 1, kuro[3])


def _draw_sun_spiral_and_feather_fetishes(cv: PixelCanvas, pal: PaletteBank) -> None:
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")

    # 1) Lashed sinew & rawhide neck collar across upper notches (y=15..17)
    for y in range(15, 18):
        for x in range(8, 24):
            if y == 15 or y == 17:
                cv.px(x, y, cha[0] if x in (8, 23) else cha[3])
            else:
                cv.px(x, y, straw[4] if (x % 2 == 0) else cha[5])

    # 2) Glowing Carved Red-Ochre Sun-Spiral on broad front face (cx=14.5, cy=28.5, zero text!)
    cx, cy = 14.5, 28.5
    # Recessed dark ochre groove halo so glowing pigment pops against obsidian
    for y in range(21, 37):
        for x in range(10, 20):
            if math.hypot(x - cx, y - cy) <= 6.2:
                cv.px(x, y, aka[0])

    # Archimedean spiral traced at dense subpixel steps -> crisp continuous 1px spiral
    for step in range(0, 95):
        theta = step * 0.19
        r = 0.35 + theta * 0.29
        if r > 5.2:
            break
        sx = int(round(cx + r * math.cos(theta)))
        sy = int(round(cy + r * math.sin(theta) * 1.12))
        if r < 1.6:
            col = yellow[5]
        elif r < 3.3:
            col = orange[5] if (step % 4 != 0) else orange[4]
        else:
            col = red[4] if (step % 3 != 0) else red[5]
        cv.px(sx, sy, col)

    # Radiant ochre solar ray ticks around outer spiral ring (8 compass rays)
    for deg in (0, 45, 90, 135, 180, 225, 270, 315):
        rad = math.radians(deg)
        rx0 = int(round(cx + 5.8 * math.cos(rad)))
        ry0 = int(round(cy + 6.6 * math.sin(rad)))
        rx1 = int(round(cx + 6.9 * math.cos(rad)))
        ry1 = int(round(cy + 7.8 * math.sin(rad)))
        if 9 <= rx0 <= 19:
            cv.px(rx0, ry0, orange[4])
        if 10 <= rx1 <= 19:
            cv.px(rx1, ry1, red[3])

    # Lower carved geometric trail-chevron bars & ochre dots (y=39..46, pure geometric!)
    for base_y, col_main, col_hi in ((39, red[3], orange[4]), (43, aka[4], orange[3])):
        cv.line(11, base_y + 2, 14, base_y, col_main)
        cv.line(14, base_y, 18, base_y + 2, col_main)
        cv.px(14, base_y, col_hi)
        cv.px(14, base_y + 1, aka[1])

    # 3) Lashed Feather & Bleached Bone Fetishes dangling on left & right of monolith
    # Left fetish cluster (x=3..8, y=16..34): scarlet + turquoise feathers + raptor claw
    cv.line(8, 16, 5, 20, straw[3])
    # Scarlet tail feather
    cv.line(6, 19, 3, 29, red[4])
    cv.line(7, 20, 4, 30, red[2])
    cv.line(5, 20, 3, 27, orange[4])
    cv.px(3, 30, red[0])
    # Iridescent turquoise-emerald feather behind
    cv.line(7, 21, 5, 33, teal[4])
    cv.line(8, 22, 6, 33, foliage[4])
    cv.px(5, 34, teal[0])
    # Bleached bone bead & curved fang charm
    cv.rect(6, 18, 7, 19, white[6])
    cv.line(7, 24, 6, 28, cream[5])
    cv.px(6, 29, white[6])

    # Right fetish cluster (x=23..28, y=16..32): golden-ochre + crimson feathers + bone rattle
    cv.line(23, 16, 26, 20, straw[3])
    cv.line(25, 19, 28, 28, orange[4])
    cv.line(24, 20, 27, 29, red[3])
    cv.px(28, 29, red[0])
    cv.line(24, 21, 26, 31, teal[3])
    cv.px(26, 32, teal[0])
    # Hanging hollow bone beads
    cv.px(25, 18, white[6])
    cv.vline(24, 23, 27, cream[5])
    cv.px(24, 28, cream[0])


def build_obsidian_waymarker(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 64)
    _draw_waymarker_cairn_plinth(cv, pal)
    _draw_obsidian_monolith_shaft(cv, pal)
    _draw_sun_spiral_and_feather_fetishes(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. pr-f18-prop-tar-bucket-winch.png (3x3 = 48x48px, type: "prop")
#    Timber Tripod Pitch-Gathering Winch hoisting a dripping pitch-clay pot
#    over a basalt rim.
# ===========================================================================


def _draw_basalt_tar_pit_rim(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    flagstone = pal.ramp("flagstone")
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")
    moss = pal.ramp("moss")

    # Ground contact shadow beneath circular basalt pit & tripod feet
    cv.contact_shadow_ellipse(24.5, 38.0, 20.5, 8.2, ink[0], asphalt[0])

    # 3/4 Circular Basalt Rim Curb (cx=24.0, cy=35.5, outer rx=17.5, ry=7.8)
    cx, cy = 24.0, 35.5
    # Outer vertical skirt thickness of stone curb (y shifted +3px)
    for dy_off in (3, 2, 1):
        def _skirt(x: int, y: int, nx: float, ny: float, dyo: int = dy_off) -> RGBA:
            d = math.hypot(nx, ny)
            if d > 0.88 or dyo == 3:
                return stone[0]
            # Radial mortar joints between basalt blocks
            ang = int((math.atan2(ny, nx) + math.pi) * 4.5)
            if ang % 2 == 0 and abs(nx * 5 - int(nx * 5)) < 0.16:
                return stone[1]
            # Tar stains spilled over front stones
            if 20 <= x <= 27 and y >= 39:
                return kuro[1] if dyo == 2 else kuro[2]
            return stone[3] if nx < 0.0 else stone[2]

        cv.fill_ellipse(cx, cy + dy_off, 17.2, 7.2, _skirt)

    # Top sunlit 3/4 ring of basalt stones
    def _rim_top(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.92:
            return stone[0]
        if d < 0.66:
            return None
        # Radial joints separating ~10 wedged basalt curb blocks
        deg = (math.degrees(math.atan2(ny, nx)) + 360.0) % 360.0
        if int(deg) % 36 in (0, 1):
            return stone[1]
        # Sticky black tar splashes on inner edge
        if d < 0.74 and ((x + y) % 3 == 0):
            return kuro[1]
        if nx + ny < -0.25:
            return stone[6] if ((x + y) % 5 == 0) else stone[5]
        if nx + ny < 0.35:
            return stone[4]
        return flagstone[3]

    cv.fill_ellipse(cx, cy, 17.2, 7.2, _rim_top)

    # Bubbling Glossy Black Pitch / Tar Pool inside the basalt rim (rx=11.8, ry=4.8)
    def _tar_pool(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return kuro[0]
        # Slick iridescent oil-sheen swirl across viscous black tar
        swirl = math.sin(nx * 4.2 + ny * 3.1)
        if 0.35 < swirl < 0.65 and d < 0.72:
            return glass[1] if ny > 0 else kuro[3]
        if -0.55 < nx < -0.15 and -0.55 < ny < -0.15:
            return kuro[4]
        return kuro[1] if ((x + y) % 4 != 0) else kuro[0]

    cv.fill_ellipse(cx, cy + 0.6, 11.8, 4.8, _tar_pool)

    # Viscous tar bubbles & concentric ripple rings on pool surface
    for bx, by in ((18, 35), (30, 36)):
        cv.rect(bx - 1, by, bx + 1, by + 1, kuro[2])
        cv.px(bx, by, kuro[6])
        cv.px(bx - 2, by + 1, kuro[3])
        cv.px(bx + 2, by + 1, kuro[3])

    # Damp moss & chock cobbles around outer basalt curb
    cv.px(9, 38, moss[3])
    cv.px(10, 39, moss[2])
    cv.px(38, 38, moss[3])


def _draw_tripod_winch_and_dripping_pot(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    kuro = pal.ramp("kuro")
    glass = pal.ramp("glass")
    cream = pal.ramp("cream")
    white = pal.ramp("white")

    # Helper to draw a thick 3D shaded debarked timber pole with [0] bark contours
    def _timber_pole(x0: float, y0: float, x1: float, y1: float, half_w: float, back_leg: bool = False) -> None:
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        dx = x1 - x0
        dy = y1 - y0
        ln = max(1.0, math.hypot(dx, dy))
        px_n = -dy / ln
        py_n = dx / ln
        for i in range(steps + 1):
            t = i / steps
            cx_p = x0 + dx * t
            cy_p = y0 + dy * t
            for off in range(-int(half_w) - 1, int(half_w) + 2):
                foff = off * 0.75
                if abs(foff) > half_w + 0.45:
                    continue
                xx = int(round(cx_p + px_n * foff))
                yy = int(round(cy_p + py_n * foff))
                if abs(foff) >= half_w - 0.15:
                    col = wood[0]
                elif back_leg:
                    col = wood[3] if foff < 0 else wood[1]
                elif foff < -0.25:
                    col = cedar[5] if (yy % 5 != 0) else cedar[4]
                elif foff < 0.45:
                    col = wood[4]
                else:
                    col = wood[2]
                cv.px(xx, yy, col)

    # 1) Back-center tripod leg planted behind basalt rim (drawn BEFORE pot & spool)
    _timber_pole(24.0, 5.0, 24.5, 29.0, 1.5, back_leg=True)

    # 2) Suspended Pitch-Clay Pot + Twin Taut Hoist Ropes + Viscous Dripping Tar
    # Twin vertical hemp ropes dropping from spool (y=17..23)
    for ry in range(17, 24):
        cv.px(22, ry, straw[4] if ry % 2 == 0 else cha[3])
        cv.px(26, ry, straw[3] if ry % 2 == 0 else cha[2])
        cv.px(21, ry, cha[0], only_empty=True)
        cv.px(27, ry, cha[0], only_empty=True)

    # Plump cord-wrapped terracotta clay pot (cx=24.0, y=22..32)
    def _pot_body(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return cha[0]
        # Horizontal braided fiber sling band around pot belly (y=26..27)
        if y == 26:
            return straw[5] if x < 24 else straw[4]
        if y == 27:
            return cha[4] if x < 24 else cha[3]
        # Black pitch stains streaked down front of terracotta pot
        if x in (23, 24) and y >= 24:
            return kuro[1] if x == 24 else kuro[3]
        if nx + ny < -0.22:
            return aka[6]
        if nx + ny < 0.25:
            return aka[4]
        return cha[3]

    cv.fill_ellipse(24.0, 27.5, 5.4, 4.8, _pot_body)

    # 3/4 Open clay rim brimming with glossy black pitch (y=22..25)
    cv.fill_ellipse(24.0, 23.4, 4.6, 2.2, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.84 else (
            aka[5] if math.hypot(nx, ny) > 0.62 else (
                kuro[5] if (nx < -0.15 and ny < 0) else kuro[1]
            )
        )
    ))

    # Viscous black tar pouring/dripping from pot lip down into the pit!
    cv.vline(24, 24, 34, kuro[1])
    cv.vline(23, 24, 31, kuro[3])
    cv.px(23, 26, glass[5])  # glossy wet tar glint
    # Falling tar droplets mid-air & splash ring in pit
    cv.rect(24, 33, 25, 34, kuro[0])
    cv.px(24, 33, kuro[5])
    cv.px(21, 30, kuro[0])
    cv.px(21, 32, kuro[2])
    cv.hline(22, 26, 36, kuro[4])  # splash crown on tar surface

    # 3) Front-Left & Front-Right Splayed Timber Tripod Legs (straddling pit!)
    _timber_pole(22.5, 4.0, 6.5, 42.0, 1.8, back_leg=False)
    _timber_pole(25.5, 4.0, 41.5, 42.0, 1.8, back_leg=False)

    # Heavy horizontal-wrap rope crown binding all 3 tripod poles at apex (x=19..28, y=5..10)
    for y in range(5, 11):
        w_span = 3 if y in (5, 10) else 4
        for x in range(24 - w_span, 24 + w_span + 1):
            if y in (5, 10) or abs(x - 24) == w_span:
                cv.px(x, y, cha[0])
            elif y % 2 == 0:
                cv.px(x, y, straw[5] if x < 24 else straw[4])
            else:
                cv.px(x, y, cha[4] if x < 25 else cha[3])
    # Projecting pole tips above apex lashing
    cv.line(21, 4, 19, 2, cedar[5])
    cv.px(19, 2, wood[0])
    cv.line(27, 4, 29, 2, cedar[4])
    cv.px(29, 2, wood[0])
    cv.vline(24, 2, 4, wood[3])

    # 4) Horizontal Wooden Windlass Spool, Rope Coil & Carved Antler Crank (y=13..19)
    # Forked wooden bearing blocks lashed to left & right tripod legs (x=14..16, x=32..34)
    for bx in (15, 33):
        cv.rect(bx - 1, 13, bx + 1, 18, cha[4])
        cv.hline(bx - 1, bx + 1, 13, cha[0])
        cv.hline(bx - 1, bx + 1, 18, cha[0])

    # Cylindrical wooden axle + coiled hemp rope drum (x=16..32, y=13..18)
    for y in range(13, 19):
        for x in range(16, 33):
            in_coil = 19 <= x <= 29
            if y == 13 or y == 18:
                cv.px(x, y, cha[0] if in_coil else wood[0])
            elif in_coil:
                # Crisp vertical rope strands coiled around spool
                strand = (x % 2 == 0)
                if y == 14:
                    cv.px(x, y, straw[5] if strand else straw[4])
                elif y <= 16:
                    cv.px(x, y, straw[4] if strand else cha[4])
                else:
                    cv.px(x, y, straw[2] if strand else cha[2])
            else:
                cv.px(x, y, cedar[5] if y == 14 else (wood[4] if y <= 16 else wood[2]))

    # Bleached Deer-Antler Crank Handle mounted on right axle end (x=34..41, y=10..20)
    cv.hline(34, 37, 15, cream[5])
    cv.hline(34, 37, 16, cream[1])
    cv.vline(37, 10, 16, cream[5])
    cv.vline(38, 10, 16, cream[2])
    cv.hline(37, 41, 10, white[6])
    cv.hline(37, 41, 11, cream[3])
    cv.px(41, 10, cream[0])

    # Tar-stained wooden stirring paddle leaning against front-left rim (x=9..15, y=34..44)
    cv.line(14, 34, 9, 43, cedar[4])
    cv.line(15, 34, 10, 43, wood[1])
    cv.rect(8, 41, 11, 44, kuro[1])
    cv.px(9, 42, kuro[5])


def build_tar_bucket_winch(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_basalt_tar_pit_rim(cv, pal)
    _draw_tripod_winch_and_dripping_pot(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. pr-f18-prop-bee-log-apiary.png (3x3 = 48x48px, type: "prop")
#    Wild Jungle Hollowed-Stump Honey Apiary oozing golden honeycomb with
#    woven grass smoker & clay honey jar.
# ===========================================================================


def _draw_apiary_plinth_and_hollow_stump(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    flagstone = pal.ramp("flagstone")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    darkwood = pal.ramp("darkwood")
    moss = pal.ramp("moss")
    foliage = pal.ramp("foliage")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")

    # Ground contact shadows under stone slab, left smoker, and right honey jar
    cv.contact_shadow_ellipse(24.0, 40.5, 16.5, 5.2, ink[0], asphalt[0])
    cv.contact_shadow_ellipse(9.5, 42.2, 6.2, 2.8, ink[0], ink[1])
    cv.contact_shadow_ellipse(38.5, 42.5, 6.2, 2.8, ink[0], ink[1])

    # Flat raised basalt/flagstone ant-guard slab beneath bee stump (x=11..36, y=33..42)
    slab_pts = [
        (14, 33),
        (33, 33),
        (37, 36),
        (37, 40),
        (33, 42),
        (14, 42),
        (10, 40),
        (10, 36),
    ]

    def _slab_shade(x: int, y: int) -> RGBA:
        if y == 42 or x in (10, 37):
            return stone[0]
        if y <= 36:
            return stone[5] if x < 24 else stone[4]
        if y == 37:
            return stone[6] if x < 22 else stone[4]
        return flagstone[3] if x < 24 else stone[2]

    cv.fill_polygon(slab_pts, _slab_shade)
    # Jungle moss & fern fronds hugging base of stone plinth
    for fx in (11, 12, 34, 35):
        cv.px(fx, 36, moss[4])
        cv.px(fx, 37, moss[2])
    cv.line(11, 41, 8, 39, foliage[4])
    cv.line(36, 41, 39, 39, foliage[3])

    # Upright Hollowed Jungle Stump Hive Body (x=14..33, y=15..38)
    for y in range(15, 39):
        # Slight natural root flare near bottom of stump (y=34..38)
        flare = 1 if y >= 35 else (2 if y >= 37 else 0)
        lx = 14 - flare
        rx = 33 + flare
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 38:
                cv.px(x, y, wood[0])
                continue
            nx = (x - 23.5) / 9.5
            furrow = ((x * 3 + y) % 7 == 0) or (x in (17, 29) and y % 4 != 0)
            if nx < -0.38:
                cv.px(x, y, cedar[5] if not furrow else wood[4])
            elif nx < 0.18:
                cv.px(x, y, wood[4] if not furrow else wood[2])
            elif nx < 0.62:
                cv.px(x, y, wood[3] if not furrow else wood[1])
            else:
                cv.px(x, y, wood[1])

    # Split Bark Cavity & Flight Opening packed with Oozing Golden Honeycomb (x=18..29, y=20..33)
    for y in range(20, 33):
        for x in range(18, 30):
            dx = (x - 23.5) / 5.6
            dy = (y - 26.2) / 6.2
            d = math.hypot(dx, dy)
            if d > 1.0:
                continue
            if d > 0.82:
                # Carved sapwood inner bark bevel around hive opening
                cv.px(x, y, cedar[5] if dx + dy < 0 else wood[0])
            elif y <= 22:
                # Deep dark hive upper shadow above comb slabs
                cv.px(x, y, darkwood[0] if y == 20 else darkwood[1])
            else:
                # Sculpted 3/4 golden-amber hexagonal honeycomb tiers!
                cell = ((x + (y % 2)) % 3 == 0) and (y % 2 == 0)
                if cell:
                    cv.px(x, y, orange[2])  # dark amber honey-filled cell pit
                elif dx + dy < -0.1:
                    cv.px(x, y, yellow[5] if ((x + y) % 3 == 0) else orange[5])
                elif dx + dy < 0.35:
                    cv.px(x, y, orange[4])
                else:
                    cv.px(x, y, orange[3])

    # Wooden bee landing peg ledge + thick golden honey drips oozing down front bark!
    cv.rect(19, 31, 28, 32, cedar[5])
    cv.hline(19, 28, 33, wood[0])
    # Glossy golden honey strands dripping over ledge onto stump bark (y=31..37)
    for hx, hlen in ((21, 36), (23, 37), (24, 35), (26, 36)):
        cv.vline(hx, 31, hlen, orange[4])
        cv.px(hx, 32, yellow[5])
        cv.px(hx, hlen, orange[5])


def _draw_apiary_thatch_cap_smoker_and_jar(cv: PixelCanvas, pal: PaletteBank) -> None:
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")
    wood = pal.ramp("wood")
    darkwood = pal.ramp("darkwood")
    white = pal.ramp("white")
    coolwhite = pal.ramp("coolwhite")

    # 1) Conical Braided-Grass & Giant Jungle-Leaf Rain Hood (x=10..37, y=4..19, rich 3/4 top!)
    hood_pts = [
        (22, 5),
        (25, 5),
        (32, 9),
        (37, 15),
        (35, 18),
        (24, 20),
        (12, 18),
        (10, 15),
        (15, 9),
    ]

    def _hood_shade(x: int, y: int) -> RGBA:
        if y == 5 or x in (10, 37):
            return straw[0]
        # Scalloped lower thatch eaves edge
        eave_y = 18 + (1 if 16 <= x <= 31 else 0) + (1 if x % 3 == 1 and 14 <= x <= 33 else 0)
        if y >= eave_y:
            return straw[0] if y == eave_y else None
        dx = x - 23.5
        rib = int(dx * 0.8 + (y - 5) * 0.35) % 3 == 0
        if dx < -3:
            return yellow[5] if (y < 12 and rib) else (straw[5] if rib else straw[4])
        if dx < 4:
            return straw[4] if rib else straw[3]
        return straw[3] if rib else straw[1]

    cv.fill_polygon(hood_pts, _hood_shade)

    # Top tied thatch finial knot + sinew binding ring (x=21..26, y=3..8)
    cv.rect(22, 3, 25, 6, straw[5])
    cv.hline(22, 25, 3, straw[0])
    cv.hline(21, 26, 7, cha[3])
    cv.px(21, 7, cha[0])
    cv.px(26, 7, cha[0])

    # Overlapping lush emerald palm/banana leaf rain-flaps lashed across top of thatch hood
    cv.line(23, 8, 13, 14, green[4])
    cv.line(23, 9, 14, 15, foliage[4])
    cv.line(24, 8, 34, 14, foliage[5])
    cv.line(24, 9, 33, 15, foliage[3])

    # 2) Crisp Wild Jungle Bees hovering around the honeycomb opening (5 tiny pixel bees!)
    for bx, by in ((15, 22), (19, 25), (28, 23), (32, 26), (25, 19)):
        cv.px(bx, by, yellow[5])
        cv.px(bx + 1, by, darkwood[0])
        cv.px(bx, by - 1, white[6])  # tiny translucent wing glint!

    # 3) Left Accessory: Woven Grass & Terracotta Bee-Smoker puffing gentle smoke (x=4..13, y=20..43)
    # Terracotta ember base pot + snugly seated conical woven-straw nozzle hood (x=5..13, y=30..43)
    cv.fill_ellipse(9.0, 39.2, 4.4, 3.8, lambda _x, y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.82 else (
            aka[6] if nx + ny < -0.2 else (aka[4] if y < 40 else cha[3])
        )
    ))
    cv.fill_polygon([(8, 30), (10, 30), (13, 37), (5, 37)], lambda x, y: (
        cha[0] if y == 37 else (
            straw[0] if x in (5, 13) or y == 30 else (
                straw[5] if x <= 8 else (straw[4] if x <= 10 else straw[2])
            )
        )
    ))
    # Warm glowing ember vent hole at side of smoker
    cv.px(8, 39, orange[5])
    cv.px(9, 39, yellow[5])
    # Gentle curling pixel smoke wisps drifting up from spout (y=20..29)
    for sx, sy, scol in (
        (9, 28, coolwhite[4]),
        (8, 27, white[5]),
        (8, 26, coolwhite[5]),
        (10, 25, coolwhite[3]),
        (9, 24, white[6]),
        (7, 23, coolwhite[4]),
        (8, 22, coolwhite[2]),
        (6, 21, coolwhite[3]),
    ):
        cv.px(sx, sy, scol)

    # 4) Right Accessory: Plump Clay Honey Jar oozing golden honey + wooden dipper (x=34..44, y=31..44)
    cv.fill_ellipse(39.0, 38.8, 4.8, 4.6, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.84 else (
            aka[6] if nx + ny < -0.25 else (aka[4] if nx + ny < 0.25 else cha[3])
        )
    ))
    # Tied golden rawhide/cloth lid over jar mouth + oozing golden honey drip!
    cv.fill_ellipse(39.0, 33.8, 3.6, 1.9, lambda _x, _y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.84 else (straw[5] if nx + ny < 0.1 else straw[3])
    ))
    cv.hline(36, 42, 35, cha[2])
    # Thick golden honey drip down front of clay jar
    cv.vline(38, 35, 40, orange[5])
    cv.px(38, 36, yellow[5])
    cv.px(39, 38, orange[4])
    # Wooden honey-dipper stick leaning beside jar
    cv.line(42, 31, 44, 42, wood[5])
    cv.px(42, 31, orange[5])


def build_bee_log_apiary(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_apiary_plinth_and_hollow_stump(cv, pal)
    _draw_apiary_thatch_cap_smoker_and_jar(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. pr-f18-prop-bone-chime-arch.png (3x4 = 48x64px, type: "prop")
#    Curved Antler & Driftwood Entrance Archway hung with rattling bleached
#    bone wind-chimes, shells & feathers.
# ===========================================================================


def _draw_arch_cairns_and_driftwood_posts(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    flagstone = pal.ramp("flagstone")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    aka = pal.ramp("aka")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    moss = pal.ramp("moss")
    foliage = pal.ramp("foliage")

    # Separate left & right grounded shadows so central ranch portal stays completely open!
    cv.contact_shadow_ellipse(9.5, 58.5, 7.8, 3.6, ink[0], asphalt[0])
    cv.contact_shadow_ellipse(38.5, 58.5, 7.8, 3.6, ink[0], asphalt[0])

    # Left & Right Twisted Driftwood Side Posts (y=17..56)
    for side, base_x in ((-1, 9.0), (1, 38.5)):
        for y in range(17, 57):
            # Organic driftwood S-bend
            wobble = math.sin((y - 17) * 0.16) * 1.1 * side
            cx = base_x + wobble
            hw = 2.6 if y < 48 else 3.2
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            is_ochre = y in (29, 30, 31, 41, 42)
            is_lash = y in (21, 22, 23, 46, 47)
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    cv.px(x, y, cha[0] if (is_ochre or is_lash) else wood[0])
                elif is_lash:
                    cv.px(x, y, straw[5] if ((x + y) % 2 == 0) else cha[4])
                elif is_ochre:
                    cv.px(x, y, aka[5] if x < cx else aka[3])
                else:
                    grain = (x * 2 + y) % 6 == 0
                    if x < cx - 0.5:
                        cv.px(x, y, cedar[5] if not grain else cedar[4])
                    elif x < cx + 0.8:
                        cv.px(x, y, cedar[3] if not grain else wood[4])
                    else:
                        cv.px(x, y, wood[2])

    # Left & Right Basalt Cairn Socket Bases wedging the driftwood posts (y=50..60)
    for cx_b in (9.5, 38.5):
        cv.draw_cobble_34(cx_b - 3.2, 56.2, 3.4, 2.5, stone, moss_top=moss[3])
        cv.draw_cobble_34(cx_b + 3.2, 56.5, 3.4, 2.4, flagstone, moss_top=moss[4])
        cv.draw_cobble_34(cx_b, 57.5, 4.0, 2.6, stone)
        # Small jungle fern sprout beside post base
        fx = int(cx_b - 5 if cx_b < 24 else cx_b + 5)
        cv.line(fx, 56, fx + (-2 if cx_b < 24 else 2), 52, foliage[4])
        cv.px(fx, 55, foliage[6])


def _draw_antler_arch_crown_and_bone_chimes(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    white = pal.ramp("white")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    pink = pal.ramp("pink")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")

    # 1) Curved Driftwood Lintel Beam spanning across both posts (x=5..42, y=12..21)
    for x in range(5, 43):
        nx = (x - 23.5) / 19.0
        arch_y = int(round(14.0 + nx * nx * 5.2))
        for dy in range(0, 5):
            y = arch_y + dy
            if dy == 0 or dy == 4 or x in (5, 42):
                cv.px(x, y, wood[0])
            elif dy == 1:
                # Clear 3/4 sunlit driftwood top plane!
                cv.px(x, y, cedar[6] if (x % 5 != 0) else cedar[5])
            elif dy == 2:
                cv.px(x, y, cedar[4] if (x % 4 != 0) else wood[4])
            else:
                cv.px(x, y, wood[2])

    # 2) Giant Sweeping Megaloceros Palmate Antlers crowning the archway (y=2..19)
    for side in (-1, 1):
        # Main sweeping antler beam curving from outer brow up toward center crest
        for step in range(0, 28):
            t = step / 27.0
            ax = 23.5 + side * (19.5 * (1.0 - t * 0.86))
            ay = 18.0 - math.sin(t * math.pi * 0.82) * 12.2 - t * 2.0
            rad = 2.1 - t * 0.7

            def _antler_px(_x: int, _y: int, nx: float, ny: float) -> RGBA:
                d = math.hypot(nx, ny)
                if d > 0.82:
                    return cream[0]
                if nx + ny < -0.20:
                    return white[6]
                if nx + ny < 0.30:
                    return cream[5]
                return kinari[2]

            cv.fill_ellipse(ax, ay, max(1.2, rad), max(1.2, rad), _antler_px)

        # Upward sharp palmate antler tines along the crown!
        tines = [
            (8 if side < 0 else 39, 13, 4 if side < 0 else 43, 6),
            (12 if side < 0 else 35, 9, 10 if side < 0 else 37, 2),
            (16 if side < 0 else 31, 7, 15 if side < 0 else 32, 2),
        ]
        for tx0, ty0, tx1, ty1 in tines:
            cv.line(tx0, ty0, tx1, ty1, cream[6])
            cv.line(tx0 + side, ty0, tx1 + side, ty1 + 1, cream[1])
            cv.px(tx1, ty1, white[6])
            cv.px(tx1, ty1 - 1, cream[0], only_empty=True)

        # Heavy sinew lashing knots binding antlers to post tops
        kx = 9 if side < 0 else 38
        cv.rect(kx - 2, 16, kx + 2, 19, straw[4])
        cv.hline(kx - 2, kx + 2, 15, cha[0])
        cv.hline(kx - 2, kx + 2, 20, cha[0])

    # 3) Central Carved Horned Dino/Bull Skull Crest at Keystone (x=19..28, y=7..16)
    skull_pts = [(21, 7), (26, 7), (28, 11), (26, 16), (23, 17), (21, 16), (19, 11)]

    def _skull_shade(x: int, y: int) -> RGBA:
        if y == 7 or y >= 16 or x in (19, 28):
            return cream[0]
        # Dark hollow eye sockets
        if y in (11, 12) and x in (21, 22, 25, 26):
            return cream[0]
        # Painted red-ochre sun dot on skull forehead
        if 23 <= x <= 24 and 9 <= y <= 10:
            return red[4] if y == 9 else aka[4]
        return white[6] if x <= 23 and y <= 11 else (cream[5] if x <= 25 else kinari[3])

    cv.fill_polygon(skull_pts, _skull_shade)

    # 4) Rattling Curtain of Bleached Bone Wind-Chimes, Shells & Feathers (x=13..34, y=17..35)
    # Leaves y=36..60 completely open below as a tall walkable archway!
    chime_specs = [
        (14, 18, 33, "bone"),
        (17, 17, 30, "shell"),
        (20, 17, 34, "feather_red"),
        (23, 18, 28, "bead_bone"),
        (25, 18, 29, "bead_bone"),
        (28, 17, 34, "feather_teal"),
        (31, 17, 30, "shell"),
        (34, 18, 33, "bone"),
    ]
    for cx_c, y_top, y_bot, kind in chime_specs:
        # Thin taut sinew cord from lintel beam
        cv.vline(cx_c, y_top, y_top + 3, straw[3])
        if kind == "bone":
            # 2px shaded bleached femur chime segments separated by turquoise bead
            cv.vline(cx_c, y_top + 4, y_top + 8, white[6])
            cv.vline(cx_c + 1, y_top + 4, y_top + 8, cream[2])
            cv.px(cx_c, y_top + 9, teal[4])
            cv.vline(cx_c, y_top + 10, y_bot, cream[5])
            cv.vline(cx_c + 1, y_top + 10, y_bot, cream[1])
            cv.px(cx_c, y_bot + 1, cream[0])
        elif kind == "shell":
            # Spiral pink/cream conch shell + shaded dangling bone splint
            cv.rect(cx_c - 1, y_top + 4, cx_c + 1, y_top + 6, pink[4])
            cv.px(cx_c, y_top + 4, pink[5])
            cv.px(cx_c + 1, y_top + 6, pink[1])
            cv.vline(cx_c, y_top + 7, y_bot, cream[5])
            cv.vline(cx_c + 1, y_top + 7, y_bot, cream[2])
            cv.px(cx_c, y_bot + 1, cream[0])
        elif kind == "feather_red":
            # Shaded bone tube + crimson/gold jungle tail feather
            cv.vline(cx_c, y_top + 3, y_top + 8, cream[5])
            cv.vline(cx_c + 1, y_top + 3, y_top + 8, cream[2])
            cv.px(cx_c, y_top + 9, orange[4])
            cv.line(cx_c, y_top + 10, cx_c - 1, y_bot, red[4])
            cv.line(cx_c + 1, y_top + 11, cx_c, y_bot, red[2])
            cv.px(cx_c - 1, y_bot + 1, red[0])
        elif kind == "feather_teal":
            cv.vline(cx_c, y_top + 3, y_top + 8, cream[5])
            cv.vline(cx_c - 1, y_top + 3, y_top + 8, cream[2])
            cv.px(cx_c, y_top + 9, teal[5])
            cv.line(cx_c, y_top + 10, cx_c + 1, y_bot, teal[4])
            cv.line(cx_c - 1, y_top + 11, cx_c, y_bot, foliage[4])
            cv.px(cx_c + 1, y_bot + 1, teal[0])
        else:
            # Central portal clearance chime (turquoise bead + shaded ivory fang)
            cv.px(cx_c, y_top + 3, teal[4])
            cv.vline(cx_c, y_top + 4, y_bot - 1, cream[6])
            cv.vline(cx_c + 1, y_top + 4, y_bot - 1, cream[2])
            cv.px(cx_c, y_bot, cream[3])
            cv.px(cx_c, y_bot + 1, cream[0])


def build_bone_chime_arch(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_arch_cairns_and_driftwood_posts(cv, pal)
    _draw_antler_arch_crown_and_bone_chimes(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. pr-f18-prop-petroglyph-boulder.png (4x3 = 64x48px, type: "prop")
#    Mossy Red-Sandstone Cliff Boulder painted in red/white/charcoal ochre
#    with a mammoth-hunt mural scene (pure hunting silhouettes, zero letters!).
# ===========================================================================


def _draw_sandstone_boulder_and_moss_crown(cv: PixelCanvas, pal: PaletteBank) -> None:
    ink = pal.ramp("ink")
    asphalt = pal.ramp("asphalt")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    rooftile = pal.ramp("rooftile")
    soil = pal.ramp("soil")
    moss = pal.ramp("moss")
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")

    # Wide grounded 2-tone contact shadow
    cv.contact_shadow_ellipse(32.0, 41.5, 29.0, 5.2, ink[0], asphalt[0])

    # 1) Massive Polygonal Red-Sandstone Cliff Boulder Body (x=4..59, y=4..42)
    boulder_pts = [
        (13, 4),
        (33, 3),
        (50, 5),
        (57, 11),
        (60, 22),
        (59, 36),
        (52, 41),
        (11, 41),
        (5, 37),
        (4, 23),
        (7, 11),
    ]

    def _boulder_shade(x: int, y: int) -> RGBA:
        # Material-colored dark sandstone outer contour
        if y <= 4 or y >= 41 or x <= 4 or x >= 59:
            return cha[0]
        # Generous 3/4 Sunlit Sandstone Top Shelf (y=4..15 — ~32% top plane!)
        brow_y = 15 + int(round(1.4 * math.sin(x * 0.16)))
        if y < brow_y:
            strata = (y + x // 9) % 4 == 0
            if x < 36:
                return cha[7] if (y <= 8 and not strata) else (cha[6] if not strata else rooftile[4])
            return cha[5] if not strata else aka[4]
        # Overhang lip shadow separating top terrace from sheltered mural canvas
        if y == brow_y:
            return cha[1] if 11 <= x <= 51 else cha[4]
        if y == brow_y + 1 and 12 <= x <= 50:
            return cha[1]
        # Sheltered, smooth flat sandstone rock-shelter canvas (x=12..50, y=17..38)
        if 12 <= x <= 50 and y <= 38:
            grain = ((x * 5 + y * 3) % 17 == 0)
            bedding = y in (25, 33) and ((x % 5) != 0)
            if bedding:
                return soil[2]
            return cha[3] if not grain else soil[3]
        # Rugged horizontal-bedded sandstone flank facets (clustered courses, zero checkerboard!)
        if x < 12:
            return cha[4] if (y // 4) % 2 == 0 else aka[3]
        if x > 50:
            return cha[2] if (y // 4) % 2 == 0 else cha[1]
        return cha[2] if y == 39 else cha[1]

    cv.fill_polygon(boulder_pts, _boulder_shade)

    # Crisp geological fissure lines on outer flanks (staying clear of mural canvas)
    cv.line(8, 13, 11, 26, cha[1])
    cv.line(9, 13, 12, 26, cha[5])
    cv.line(53, 14, 51, 31, cha[0])
    cv.line(52, 14, 50, 31, cha[3])

    # 2) Thick Clustered Emerald Moss Cushions & Overhanging Fern Fronds on 3/4 Top Brow
    moss_lobes = [
        (14.0, 8.5, 6.2, 3.4),
        (22.5, 6.8, 5.5, 2.8),
        (45.0, 8.0, 6.8, 3.2),
        (52.5, 11.2, 4.8, 2.8),
    ]
    for mcx, mcy, mrx, mry in moss_lobes:
        def _moss_lobe(x: int, y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            if d > 0.85:
                return foliage[0]
            tuft = ((x // 2) + (y // 2)) % 2 == 0
            if nx + ny < -0.25:
                return green[4] if tuft else foliage[5]
            if nx + ny < 0.25:
                return foliage[4] if tuft else moss[3]
            return foliage[2]

        cv.fill_ellipse(mcx, mcy, mrx, mry, _moss_lobe)

    # Cascading fern leaflets draping slightly over top-left & top-right sandstone brow
    for fx0, fy0, fx1, fy1 in ((12, 11, 9, 17), (16, 11, 15, 16), (47, 11, 49, 16), (52, 12, 55, 18)):
        cv.line(fx0, fy0, fx1, fy1, foliage[5])
        cv.px(fx1, fy1, green[4])
        cv.px(fx1, fy1 + 1, foliage[0])


def _draw_mammoth_hunt_mural_and_ochre_bowls(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    stone = pal.ramp("stone")
    moss = pal.ramp("moss")

    # =======================================================================
    # Prehistoric Cave Mural on Front Sandstone Canvas (x=14..49, y=18..37)
    # 100% Pure Figurative Hunting Silhouettes (Woolly Mammoth + Spear Hunters)
    # ZERO letters, numbers, or text-like symbols anywhere!
    # =======================================================================

    # 1) Charging Red-Ochre & Charcoal Woolly Mammoth facing Right (x=15..32, y=20..36)
    # Humped dorsal back & domed head silhouette in rich red-ochre (`aka[4..5]` / `red[3..4]`)
    mammoth_body = [
        (17, 26),
        (21, 21),  # high woolly shoulder hump
        (25, 23),
        (28, 21),  # domed crown of head
        (30, 24),
        (29, 30),
        (17, 31),
        (15, 28),
    ]
    cv.fill_polygon(mammoth_body, lambda x, y: (
        kuro[1] if y <= 22 else (red[4] if (x + y) % 3 != 0 else aka[5])
    ))
    # Four sturdy pillar legs painted below mammoth belly (y=31..36)
    for lx in (17, 20, 25, 28):
        cv.vline(lx, 31, 35, red[3])
        cv.vline(lx + 1, 31, 35, aka[4])
    # Shaggy tail on left rump
    cv.line(16, 27, 14, 31, kuro[1])
    # Raised trumpeting trunk curving forward on right (x=29..33, y=23..28)
    cv.line(29, 25, 32, 27, red[4])
    cv.line(32, 27, 33, 23, red[4])
    cv.px(33, 22, orange[4])
    # Sweeping curved chalk-white ivory tusks + bright eye pip!
    cv.px(28, 24, white[6])  # mammoth eye dot
    cv.line(29, 27, 33, 29, cream[6])
    cv.line(33, 29, 35, 26, white[6])
    cv.line(35, 26, 34, 24, white[6])  # upward curved tusk tip
    cv.line(28, 28, 32, 30, cream[4])  # second inner tusk

    # Charcoal dorsal contour stroke & heart-line hunting motif inside mammoth
    cv.line(17, 25, 21, 21, kuro[0])
    cv.line(21, 21, 25, 23, kuro[0])
    cv.line(25, 23, 28, 21, kuro[0])
    cv.rect(22, 26, 23, 27, yellow[5])  # glowing ochre vital heart mark

    # 2) Flying Diagonal Spears mid-air aimed toward the mammoth (x=32..37, y=20..25)
    cv.line(37, 21, 32, 19, cream[6])
    cv.px(32, 19, red[5])
    cv.line(36, 25, 32, 24, cream[5])
    cv.px(32, 24, orange[5])

    # 3) Two Well-Separated Dynamic Cave-Art Spear Hunters on Right (x=37..49, y=22..36)
    def _cave_hunter(hx: int, hy: int, pigment: RGBA, spear_col: RGBA) -> None:
        cv.rect(hx, hy, hx + 1, hy + 1, pigment)          # round head
        cv.vline(hx, hy + 2, hy + 5, pigment)             # torso
        cv.line(hx, hy + 5, hx - 2, hy + 8, pigment)      # front striding leg
        cv.line(hx, hy + 5, hx + 2, hy + 8, pigment)      # back leg
        cv.line(hx, hy + 3, hx + 2, hy + 1, pigment)      # cocked spear-throwing arm
        cv.line(hx, hy + 3, hx - 2, hy + 3, pigment)      # pointing lead arm
        cv.line(hx + 3, hy, hx - 2, hy + 1, spear_col)    # poised hunting spear

    _cave_hunter(39, 27, cream[6], orange[5])
    _cave_hunter(46, 23, orange[5], cream[6])

    # 4) Painted Sun-Burst Medallion at upper mural sky (cx=35, cy=19)
    cv.rect(35, 19, 36, 20, yellow[5])
    for dx, dy in ((-2, 0), (3, 0), (0, -1), (0, 2), (-1, -1), (2, 2)):
        cv.px(35 + dx, 19 + dy, orange[4])

    # 5) Foreground Base Props: Two Hollowed Stone Ochre Pigment Bowls & Cobbles (y=38..45)
    # Left mossy scree cobbles
    cv.draw_cobble_34(10.5, 41.2, 4.2, 2.6, stone, moss_top=moss[4])
    cv.draw_cobble_34(16.5, 42.2, 3.2, 2.1, stone)

    # Right stone mortar bowls filled with crushed red-ochre & yellow-ochre pigment!
    # Bowl 1: Red-ochre mortar (cx=46.5, cy=42.0)
    cv.fill_ellipse(46.5, 42.2, 4.2, 2.6, lambda _x, _y, nx, ny: (
        stone[0] if math.hypot(nx, ny) > 0.82 else (
            red[5] if math.hypot(nx, ny) < 0.45 and ny < 0 else (
                red[3] if math.hypot(nx, ny) < 0.58 else stone[4]
            )
        )
    ))
    # Bowl 2: Sun-yellow ochre mortar (cx=53.5, cy=41.5)
    cv.fill_ellipse(53.5, 41.5, 3.6, 2.3, lambda _x, _y, nx, ny: (
        stone[0] if math.hypot(nx, ny) > 0.82 else (
            yellow[5] if math.hypot(nx, ny) < 0.48 else (
                orange[4] if math.hypot(nx, ny) < 0.60 else stone[3]
            )
        )
    ))
    # Bone pigment brush/reed resting beside red-ochre bowl
    cv.line(40, 43, 44, 41, cream[6])
    cv.px(44, 41, red[4])


def build_petroglyph_boulder(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_sandstone_boulder_and_moss_crown(cv, pal)
    _draw_mammoth_hunt_mural_and_ochre_bowls(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pr-f18-prop-dino-feeding-trough.png", (64, 32), build_dino_feeding_trough),
    ("pr-f18-prop-obsidian-waymarker.png", (32, 64), build_obsidian_waymarker),
    ("pr-f18-prop-tar-bucket-winch.png", (48, 48), build_tar_bucket_winch),
    ("pr-f18-prop-bee-log-apiary.png", (48, 48), build_bee_log_apiary),
    ("pr-f18-prop-bone-chime-arch.png", (48, 64), build_bone_chime_arch),
    ("pr-f18-prop-petroglyph-boulder.png", (64, 48), build_petroglyph_boulder),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f25_prehistoric_ranch_") as tmp:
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
            print(f"F25 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F25 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate F25 Prehistoric Outdoor Dino-Ranch & Ritual Props C (6 PNGs)")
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
        help="Locked JSON palette path (prehistoric.json)",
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
