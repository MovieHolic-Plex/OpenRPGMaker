#!/usr/bin/env python3
"""OGv2 Wizarding World v2 — Worker WZ-W1: Castle Architecture & Landmarks (1-Pass).

Generates 8 crisp 16px-grid 3/4 top-down pixel-art sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255, pv=0, av=0,
pure_black=0, zero text/letters/Roman numerals):
  1. wz-v2-bld-great-hall.png       (128x128, 8x8, south door dx=3..4, dy=7)
  2. wz-v2-bld-clocktower.png       ( 80x144, 5x9, south door dx=2,    dy=8)
  3. wz-v2-bld-astronomy-tower.png  ( 80x144, 5x9, south door dx=2,    dy=8)
  4. wz-v2-bld-greenhouse.png       ( 96x96,  6x6, south door dx=2..3, dy=5)
  5. wz-v2-wall-cloister-h.png      ( 64x48,  4x3)
  6. wz-v2-wall-cloister-v.png      ( 32x64,  2x4)
  7. wz-v2-gate-boar-arch.png       ( 96x80,  6x5, dx=2..3 open walk-under)
  8. wz-v2-prop-viaduct-bridge.png  ( 64x48,  4x3, dy=1 walkable cobble deck)
"""
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Hogwarts Gothic Architectural Helpers
# ---------------------------------------------------------------------------


def draw_ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "stone",
    course_h: int = 5,
    block_w: int = 8,
    seed: int = 17,
    shade_shift: int = 0,
) -> None:
    """Weathered Scottish castle limestone ashlar with top-left light and mortar."""
    span_w = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        ry = y - y0
        row_i = ry // course_h
        in_r = ry % course_h
        stagger = (row_i % 2) * (block_w // 2)
        for x in range(x0, x1 + 1):
            rx = x - x0
            col_i = (rx + stagger) // block_w
            in_c = (rx + stagger) % block_w
            h = _hash2(col_i, row_i, seed)

            base = (4 if rx < span_w * 0.60 else 3) + shade_shift
            if h < 42:
                base -= 1
            elif h > 212:
                base += 1

            if in_r == course_h - 1 or in_c == block_w - 1:
                idx = max(1, base - 2)
            elif in_r == 0 and in_c > 0 and h > 95:
                idx = min(6, base + 1)
            else:
                idx = max(1, min(5, base))

            # Occasional warm cream limestone block or moss speck near base
            if in_r in (1, 2) and in_c in (2, 3, 4) and h > 236 and ramp == "stone":
                cv.px(x, y, rc("cream", min(5, idx)))
            elif y > y1 - 8 and h < 18 and in_r == course_h - 1:
                cv.px(x, y, rc("moss", 2))
            else:
                cv.px(x, y, rc(ramp, idx))


def draw_slate_roof_trapezoid(
    cv: Canvas,
    y_top: int,
    y_bot: int,
    x0_top: int,
    x1_top: int,
    x0_bot: int,
    x1_bot: int,
    *,
    seed: int = 41,
) -> None:
    """Steep 3/4 Gothic blue-grey scalloped slate roof with top-left daylight."""
    h_span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h_span
        xl = int(round(x0_top + (x0_bot - x0_top) * t))
        xr = int(round(x1_top + (x1_bot - x1_top) * t))
        course = (y - y_top) // 4
        in_c = (y - y_top) % 4
        stagger = (course % 2) * 3
        w_span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.px(x, y, rc("kawara", 0))
                continue
            if x == xl + 1:
                cv.px(x, y, rc("kawara", 5))
                continue
            if x == xr - 1:
                cv.px(x, y, rc("kawara", 1))
                continue

            nx = (x - xl) / w_span
            base = 4 if nx < 0.35 else (3 if nx < 0.72 else 2)
            if t < 0.22:
                base += 1

            shingle_i = (x + stagger) // 6
            in_s = (x + stagger) % 6
            hv = _hash2(shingle_i, course, seed)
            if hv < 45:
                base -= 1
            elif hv > 208:
                base += 1

            # Scalloped slate overlap shadow line
            if in_c == 3 and in_s in (1, 2, 3, 4):
                c = rc("kawara", max(1, base - 2))
            elif in_s == 0 and in_c in (1, 2):
                c = rc("kawara", max(1, base - 1))
            elif in_c == 0 and in_s in (2, 3) and hv > 110:
                c = rc("tile", min(5, base + 1))
            elif hv > 244 and y > y_top + h_span // 2:
                c = rc("moss", 3)
            else:
                c = rc("kawara", max(1, min(6, base)))
            cv.px(x, y, c)


def draw_ridge_cresting(cv: Canvas, x0: int, x1: int, y_ridge: int) -> None:
    """Ornate Gothic wrought-iron & gilded fleur-de-lis roof ridge cresting."""
    cv.hline(x0, x1, y_ridge, rc("kawara", 6))
    cv.hline(x0, x1, y_ridge + 1, rc("kawara", 2))
    for x in range(x0 + 1, x1, 4):
        cv.px(x, y_ridge - 1, rc("kuro", 1))
        cv.px(x, y_ridge - 2, rc("kuro", 2))
        if (x - x0) % 8 == 1:
            cv.px(x, y_ridge - 3, rc("yellow", 4))
            cv.px(x - 1, y_ridge - 1, rc("kuro", 2))
            cv.px(x + 1, y_ridge - 1, rc("kuro", 1))


def draw_spirelet(cv: Canvas, cx: int, y_peak: int, y_base: int, half_w: int) -> None:
    """Pointed octagonal Gothic slate turret spirelet with brass finial."""
    # Brass finial
    cv.px(cx, y_peak, rc("yellow", 5))
    cv.px(cx, y_peak + 1, rc("yellow", 4))
    cv.hline(cx - 1, cx + 1, y_peak + 2, rc("orange", 3))
    cv.px(cx, y_peak + 2, rc("yellow", 5))
    cv.px(cx, y_peak + 3, rc("yellow", 3))

    y_start = y_peak + 4
    span = max(1, y_base - y_start)
    for y in range(y_start, y_base + 1):
        t = (y - y_start) / span
        hw = max(1, int(round(1 + (half_w - 1) * t)))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dx == -hw or dx == hw:
                cv.px(x, y, rc("kawara", 0))
            elif dx < 0:
                sh = 5 if (y % 3 != 2) else 4
                cv.px(x, y, rc("kawara", sh))
            elif dx == 0:
                cv.px(x, y, rc("tile", 4 if y % 3 != 2 else 3))
            else:
                sh = 2 if (y % 3 != 2) else 1
                cv.px(x, y, rc("kawara", sh))
    # Corbelled stone cornice collar under spirelet
    cv.hline(cx - half_w - 1, cx + half_w + 1, y_base + 1, rc("cream", 5))
    cv.hline(cx - half_w, cx + half_w, y_base + 2, rc("stone", 2))
    cv.px(cx - half_w - 1, y_base + 1, rc("stone", 0))
    cv.px(cx + half_w + 1, y_base + 1, rc("stone", 0))


def draw_lancet_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    warm: bool = True,
) -> None:
    """Pointed Gothic lancet window with cream hood-mould and diamond-leaded amber glow."""
    w = x1 - x0 + 1
    cx = (x0 + x1) / 2.0
    arch_h = max(3, w // 2 + 1)

    for y in range(y0, y1 + 1):
        if y < y0 + arch_h:
            t = (y - y0) / max(1, arch_h)
            hw = max(1, int(round((w / 2.0) * math.sin(t * math.pi / 2.0))))
            xl, xr = int(round(cx - hw)), int(round(cx + hw))
        else:
            xl, xr = x0, x1

        for x in range(xl - 1, xr + 2):
            if x == xl - 1 or x == xr + 1 or y == y0 - 1:
                continue
            if x == xl or x == xr or (y == y0 and abs(x - cx) <= 1.2):
                # Cream limestone hood-mould / jambs (lit left, shaded right)
                cv.px(x, y, rc("cream", 5) if x <= cx else rc("stone", 3))
            elif y == y1:
                cv.px(x, y, rc("cream", 5))
            else:
                # Warm candlelit leaded glass interior
                if warm:
                    vy = (y - y0) / max(1, y1 - y0)
                    lead = ((x + y) % 4 == 0) or (w >= 7 and int(round(cx)) == x)
                    if lead:
                        cv.px(x, y, rc("orange", 2 if vy > 0.4 else 1))
                    elif vy > 0.68:
                        cv.px(x, y, rc("yellow", 5 if abs(x - cx) < 1.6 else 4))
                    elif vy > 0.35:
                        cv.px(x, y, rc("orange", 4 if x <= cx else 3))
                    else:
                        cv.px(x, y, rc("orange", 2))
                else:
                    cv.px(x, y, rc("ink", 0))

    # Window sill shadow
    cv.hline(x0 - 1, x1 + 1, y1, rc("cream", 5))
    cv.hline(x0, x1 + 1, y1 + 1, rc("stone", 1))


def draw_wall_lantern(cv: Canvas, cx: int, y_top: int) -> None:
    """Wrought-iron & warm glowing amber castle wall lantern."""
    cv.px(cx, y_top, rc("kuro", 0))
    cv.hline(cx - 1, cx + 1, y_top + 1, rc("kuro", 1))
    cv.px(cx, y_top + 1, rc("yellow", 4))
    cv.rect(cx - 1, y_top + 2, cx + 1, y_top + 4, rc("orange", 4))
    cv.px(cx, y_top + 3, rc("yellow", 5))
    cv.px(cx, y_top + 2, rc("white", 6))
    cv.px(cx - 1, y_top + 2, rc("kuro", 1))
    cv.px(cx + 1, y_top + 2, rc("kuro", 1))
    cv.px(cx, y_top + 5, rc("kuro", 1))


def draw_buttress(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    y_bot: int,
    *,
    pinnacle: bool = True,
) -> None:
    """Stepped Gothic limestone buttress with sloped stone weatherings and right shadow."""
    cx = (x0 + x1) // 2
    if pinnacle:
        cv.px(cx, y_top - 6, rc("cream", 6))
        cv.vline(cx, y_top - 5, y_top - 4, rc("cream", 5))
        cv.rect(x0 + 1, y_top - 3, x1 - 1, y_top - 1, rc("stone", 5))
        cv.vline(x1 - 1, y_top - 3, y_top - 1, rc("stone", 2))
        cv.hline(x0, x1, y_top, rc("cream", 5))

    mid1 = y_top + (y_bot - y_top) // 3
    mid2 = y_top + 2 * (y_bot - y_top) // 3

    for y in range(y_top + 1, y_bot + 1):
        bx0 = x0 - (1 if y > mid2 else 0)
        bx1 = x1 + (1 if y > mid2 else 0)
        if y in (mid1, mid2):
            cv.hline(bx0, bx1, y, rc("cream", 6))
            cv.px(bx0, y, rc("stone", 0))
            cv.px(bx1, y, rc("stone", 1))
            continue
        if y in (mid1 + 1, mid2 + 1):
            cv.hline(bx0, bx1, y, rc("stone", 2))
            continue
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                cv.px(x, y, rc("stone", 1))
            elif x == bx0 + 1:
                cv.px(x, y, rc("cream", 5 if y % 5 != 4 else 3))
            elif x == bx1:
                cv.px(x, y, rc("stone", 0))
            elif x == bx1 - 1:
                cv.px(x, y, rc("stone", 2))
            else:
                cv.px(x, y, rc("stone", 4 if y % 5 != 4 else 2))
        # Cast shadow onto adjacent recessed wall bay on the right
        cv.px(bx1 + 1, y, rc("stone", 1))


# ---------------------------------------------------------------------------
# 1. wz-v2-bld-great-hall.png (128x128, 8x8, south entrance dx=3..4, dy=7)
# ---------------------------------------------------------------------------


def make_wz_bld_great_hall() -> Canvas:
    cv = Canvas(128, 128)

    # 1) Main Steep 3/4 Slate Roof (y=18..55, x tapering 24..103 -> 10..117)
    draw_slate_roof_trapezoid(cv, 18, 55, 24, 103, 10, 117, seed=53)
    draw_ridge_cresting(cv, 24, 103, 17)

    # Central Hogwarts Great Hall Roof Lantern Flèche (cx=63..64, y=1..22)
    cv.vline(63, 1, 3, rc("yellow", 5))
    cv.hline(62, 65, 4, rc("orange", 3))
    cv.hline(63, 64, 4, rc("yellow", 5))
    for y in range(5, 13):
        hw = 1 + (y - 5) // 2
        for x in range(63 - hw, 64 + hw + 1):
            if x in (63 - hw, 64 + hw):
                cv.px(x, y, rc("kawara", 0))
            elif x <= 63:
                cv.px(x, y, rc("kawara", 5))
            else:
                cv.px(x, y, rc("kawara", 2))
    # Open louvered stone lantern stage on ridge (y=13..20)
    cv.rect(59, 13, 68, 20, rc("stone", 4))
    cv.hline(58, 69, 13, rc("cream", 5))
    cv.vline(61, 15, 19, rc("ink", 0))
    cv.vline(63, 15, 19, rc("yellow", 4))
    cv.vline(64, 15, 19, rc("orange", 3))
    cv.vline(66, 15, 19, rc("ink", 0))
    cv.hline(58, 69, 20, rc("stone", 2))

    # 4 Roof Dormer Gables along main slate slope (cx=34, 47, 80, 93)
    for dcx in (34, 93):
        for dy in range(8):
            hw = 1 + dy // 2
            cv.hline(dcx - hw, dcx + hw, 34 + dy, rc("stone", 4))
            cv.px(dcx - hw, 34 + dy, rc("cream", 5))
            cv.px(dcx + hw, 34 + dy, rc("stone", 1))
        cv.px(dcx, 32, rc("yellow", 4))
        cv.px(dcx, 33, rc("cream", 6))
        cv.rect(dcx - 2, 42, dcx + 2, 48, rc("stone", 4))
        cv.rect(dcx - 1, 43, dcx + 1, 47, rc("yellow", 4))
        cv.px(dcx, 44, rc("yellow", 5))
        cv.hline(dcx - 3, dcx + 3, 48, rc("cream", 5))

    # 2) Main Nave Ashlar Limestone Facade (x=10..117, y=56..121)
    draw_ashlar_wall(cv, 10, 56, 117, 121, ramp="stone", course_h=5, block_w=8, seed=19)
    # Moulded stone eaves parapet & corbel table (y=54..58)
    cv.hline(9, 118, 54, rc("cream", 6))
    cv.hline(9, 118, 55, rc("stone", 4))
    for x in range(11, 117, 4):
        cv.hline(x, x + 1, 56, rc("cream", 5))
        cv.hline(x, x + 1, 57, rc("stone", 1))

    # Weathered battered flagstone plinth along base (y=114..123)
    cv.hline(8, 119, 113, rc("cream", 5))
    draw_ashlar_wall(cv, 8, 114, 119, 123, ramp="flagstone", course_h=4, block_w=7, seed=71)
    cv.vline(7, 114, 123, rc("flagstone", 0))
    cv.vline(120, 114, 123, rc("flagstone", 0))
    cv.hline(8, 120, 124, rc("ink", 0))
    cv.hline(10, 121, 125, rc("kuro", 1))

    # 3) Twin Octagonal Corner Turrets & Spirelets (left cx=13, right cx=114)
    for tcx, is_left in ((13, True), (114, False)):
        draw_spirelet(cv, tcx, 5, 29, 7)
        draw_ashlar_wall(
            cv, tcx - 6, 32, tcx + 6, 122,
            ramp="stone", course_h=5, block_w=6, seed=29 if is_left else 37,
            shade_shift=0 if is_left else -1,
        )
        cv.vline(tcx - 7, 32, 122, rc("stone", 0))
        cv.vline(tcx + 7, 32, 122, rc("stone", 0))
        cv.vline(tcx - 6, 32, 122, rc("cream", 5 if is_left else 4))
        cv.vline(tcx + 6, 32, 122, rc("stone", 2 if is_left else 1))
        # Narrow turret lancet slits
        draw_lancet_window(cv, tcx - 2, 42, tcx + 2, 54)
        draw_lancet_window(cv, tcx - 2, 70, tcx + 2, 86)
        draw_lancet_window(cv, tcx - 2, 96, tcx + 2, 108)

    # 4) Warm Amber Tall Gothic Lancet Windows in Side Bays
    # Left bays: x=22..30 and x=35..43; Right bays: x=84..92 and x=97..105
    for wx0, wx1 in ((22, 29), (35, 42), (85, 92), (98, 105)):
        draw_lancet_window(cv, wx0, 64, wx1, 102)
        # Quatrefoil roundel above each lancet
        qcx = (wx0 + wx1) // 2
        cv.disc(qcx, 60, 2.3, rc("cream", 5))
        cv.disc(qcx, 60, 1.3, rc("yellow", 5))

    # Intermediate Nave Buttresses
    draw_buttress(cv, 30, 34, 53, 122, pinnacle=True)
    draw_buttress(cv, 93, 97, 53, 122, pinnacle=True)

    # 5) Projecting Central Entrance Gable Wing (x=44..83, peak at y=28)
    for y in range(28, 58):
        hw = int(round((y - 28) * 20 / 30.0))
        xl, xr = 63 - hw, 64 + hw
        # Slate verge + limestone gable coping + ashlar gable tympanum
        draw_ashlar_wall(cv, xl + 2, y, xr - 2, y, ramp="stone", seed=83)
        cv.hline(xl, xl + 1, y, rc("cream", 6))
        cv.hline(xr - 1, xr, y, rc("cream", 4))
        cv.px(xl - 1, y, rc("stone", 0))
        cv.px(xr + 1, y, rc("stone", 0))
        if y >= 32:
            cv.px(xl + 2, y, rc("stone", 2))
            cv.px(xr - 2, y, rc("stone", 1))
    # Brass gable cross/finial at peak
    cv.vline(63, 23, 27, rc("yellow", 5))
    cv.hline(62, 65, 25, rc("yellow", 4))

    # Central gable front wall & flanking portal buttresses
    draw_ashlar_wall(cv, 45, 58, 82, 123, ramp="stone", course_h=5, block_w=8, seed=97)
    draw_buttress(cv, 43, 47, 48, 123, pinnacle=True)
    draw_buttress(cv, 80, 84, 48, 123, pinnacle=True)

    # 6) Magnificent Gothic Rose Window (cx=63.5, cy=61, r=12)
    rcx, rcy = 63.5, 61.0
    cv.disc(rcx, rcy, 12.6, rc("stone", 1))
    cv.disc(rcx, rcy, 11.6, rc("cream", 5))
    cv.disc(rcx, rcy, 9.8, rc("ink", 1))
    # Stained-glass jewel petals (12 radial sectors, zero text!)
    petal_colors = [
        rc("yellow", 5), rc("orange", 4), rc("red", 4),
        rc("teal", 4), rc("blue", 4), rc("yellow", 4),
    ]
    for py in range(49, 74):
        for px_i in range(51, 77):
            dx, dy = px_i - rcx, py - rcy
            d = math.hypot(dx, dy)
            if 2.5 <= d <= 9.3:
                ang = (math.atan2(dy, dx) + math.pi) / (2 * math.pi)
                sec = int(ang * 12) % 12
                if abs((ang * 12) - round(ang * 12)) < 0.13 or abs(d - 6.0) < 0.65:
                    cv.px(px_i, py, rc("cream", 4))  # stone wheel tracery spokes
                else:
                    cv.px(px_i, py, petal_colors[sec % len(petal_colors)])
            elif d < 2.5:
                cv.px(px_i, py, rc("yellow", 5) if d < 1.5 else rc("cream", 5))

    # 7) Grand Moulded Gothic Arch Portal & Oak Double Doors at dx=3..4 (x=48..79, dy=7)
    # Pointed stone archivolts (x=49..78, y=79..122)
    for y in range(79, 123):
        if y < 93:
            t = (y - 79) / 14.0
            hw = int(round(14 * math.sin(t * math.pi / 2.0)))
        else:
            hw = 14
        xl, xr = 63 - hw, 64 + hw
        for x in range(xl, xr + 1):
            dist_edge = min(x - xl, xr - x)
            if dist_edge == 0:
                cv.px(x, y, rc("cream", 6) if x <= 63 else rc("stone", 3))
            elif dist_edge == 1:
                cv.px(x, y, rc("stone", 2))
            elif dist_edge == 2:
                cv.px(x, y, rc("cream", 5) if x <= 63 else rc("stone", 4))
            elif dist_edge == 3:
                cv.px(x, y, rc("ink", 0))
            else:
                # Heavy vertical oak planks + wrought-iron hinges
                plank = (x - 52) % 3
                base_w = 5 if x < 63 else 4
                if y < 86:
                    # Warm glazed fanlight transom above oak doors
                    cv.px(x, y, rc("yellow", 5 if (x + y) % 3 else 3))
                elif y == 86:
                    cv.px(x, y, rc("darkwood", 1))
                elif x in (63, 64):
                    cv.px(x, y, rc("darkwood", 0))
                else:
                    sh = base_w if plank != 0 else (base_w - 1)
                    cv.px(x, y, rc("wood", sh))

    # Ornate wrought-iron strap hinges & brass ring knockers on oak doors
    for hy in (92, 103, 114):
        cv.hline(53, 61, hy, rc("kuro", 1))
        cv.px(61, hy - 1, rc("kuro", 2))
        cv.px(61, hy + 1, rc("kuro", 2))
        cv.hline(66, 74, hy, rc("kuro", 1))
        cv.px(66, hy - 1, rc("kuro", 2))
        cv.px(66, hy + 1, rc("kuro", 2))
    # Brass ring knockers
    cv.frame(59, 106, 61, 108, rc("yellow", 5))
    cv.frame(66, 106, 68, 108, rc("yellow", 4))

    # Flanking portal lanterns
    draw_wall_lantern(cv, 48, 93)
    draw_wall_lantern(cv, 79, 93)

    # Broad 3-stepped flagstone entrance stairs centered on dx=3..4, dy=7 (x=48..79, y=121..127)
    for step_i, (sx0, sx1, sy) in enumerate([(50, 77, 121), (48, 79, 123), (46, 81, 125)]):
        cv.hline(sx0, sx1, sy, rc("cream", 5 - step_i // 2))
        cv.hline(sx0, sx1, sy + 1, rc("flagstone", 3 - step_i // 2))
        cv.px(sx0 - 1, sy, rc("flagstone", 0))
        cv.px(sx1 + 1, sy, rc("flagstone", 0))
    cv.hline(46, 82, 127, rc("ink", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. wz-v2-bld-clocktower.png (80x144, 5x9, south entrance dx=2, dy=8)
# ---------------------------------------------------------------------------


def make_wz_bld_clocktower() -> Canvas:
    cv = Canvas(80, 144)

    # 1) Steep Gothic Slate Spire Roof (y=1..46, widening to overhanging eaves x=8..71)
    # Gilded sunburst weathervane finial (y=1..6)
    cv.vline(39, 1, 6, rc("yellow", 5))
    cv.vline(40, 2, 6, rc("orange", 3))
    cv.hline(37, 42, 3, rc("yellow", 4))
    cv.px(39, 3, rc("white", 6))

    draw_slate_roof_trapezoid(cv, 7, 45, 37, 42, 8, 71, seed=61)
    # 4 Corner Pinnacle Spirelets at base of main spire
    draw_spirelet(cv, 11, 25, 43, 4)
    draw_spirelet(cv, 68, 25, 43, 4)

    # Front gabled lucarne dormer on spire slope (cx=39..40, y=22..38)
    for dy in range(10):
        hw = 1 + dy // 2
        cv.hline(39 - hw, 40 + hw, 22 + dy, rc("cream", 5))
        cv.px(39 - hw - 1, 22 + dy, rc("kawara", 0))
        cv.px(40 + hw + 1, 22 + dy, rc("kawara", 0))
    cv.px(39, 20, rc("yellow", 5))
    cv.px(39, 21, rc("cream", 6))
    cv.rect(36, 31, 43, 39, rc("stone", 4))
    cv.rect(38, 32, 41, 38, rc("yellow", 4))
    cv.vline(39, 33, 37, rc("yellow", 5))
    cv.hline(35, 44, 39, rc("cream", 5))

    # 2) Corbelled Eaves & Triple Gothic Belfry Stage (y=46..68, x=11..68)
    cv.hline(7, 72, 46, rc("cream", 6))
    cv.hline(8, 71, 47, rc("stone", 3))
    for x in range(10, 70, 4):
        cv.hline(x, x + 1, 48, rc("cream", 5))
        cv.hline(x, x + 1, 49, rc("stone", 1))

    draw_ashlar_wall(cv, 11, 50, 68, 138, ramp="stone", course_h=5, block_w=7, seed=43)

    # Three Gothic Belfry Arches with Hanging Brass Bells (y=52..65)
    for bx0, bx1 in ((17, 27), (34, 45), (52, 62)):
        bcx = (bx0 + bx1) // 2
        draw_lancet_window(cv, bx0, 52, bx1, 65, warm=False)
        # Hanging bronze/brass bell inside belfry arch
        cv.vline(bcx, 54, 56, rc("kuro", 2))
        cv.hline(bcx - 1, bcx + 1, 57, rc("yellow", 4))
        cv.rect(bcx - 2, 58, bcx + 2, 60, rc("yellow", 4))
        cv.vline(bcx - 2, 58, 60, rc("yellow", 5))
        cv.vline(bcx + 2, 58, 60, rc("orange", 2))
        cv.hline(bcx - 3, bcx + 3, 61, rc("yellow", 5))
        cv.px(bcx, 62, rc("orange", 4))

    # Carved quatrefoil stone balustrade under belfry (y=66..69)
    cv.hline(9, 70, 66, rc("cream", 6))
    cv.hline(10, 69, 67, rc("stone", 4))
    for x in range(13, 67, 4):
        cv.px(x, 68, rc("ink", 0))
    cv.hline(9, 70, 69, rc("cream", 5))
    cv.hline(10, 69, 70, rc("stone", 1))

    # 3) Stepped Corner Buttresses Flanking Tower Shaft (x=8..13 and x=66..71)
    draw_buttress(cv, 8, 13, 50, 139, pinnacle=False)
    draw_buttress(cv, 66, 71, 50, 139, pinnacle=False)

    # 4) Ornate Brass & Cream Astronomical Clock Face (cx=39.5, cy=89.5, r=16)
    # ZERO Roman numerals or letters — strictly dot markers & brass hands!
    ccx, ccy = 39.5, 89.5
    # Recessed square stone clock panel with corner spandrel trefoils
    cv.frame(20, 71, 59, 108, rc("cream", 5))
    cv.frame(21, 72, 58, 107, rc("stone", 2))
    for sx, sy in ((23, 74), (56, 74), (23, 105), (56, 105)):
        cv.disc(sx, sy, 1.6, rc("yellow", 4))
        cv.px(sx, sy, rc("orange", 2))

    # Circular clock rings
    for y in range(72, 108):
        for x in range(22, 58):
            dx, dy = x - ccx, y - ccy
            d = math.hypot(dx, dy)
            if 14.5 <= d <= 16.2:
                # Outer gilded brass & stone bezel
                cv.px(x, y, rc("yellow", 5 if (dx + dy) < 0 else 2))
            elif 13.3 <= d < 14.5:
                cv.px(x, y, rc("orange", 3 if dx < 0 else 1))
            elif 9.6 <= d < 13.3:
                # Cream enamel dial ring
                cv.px(x, y, rc("cream", 6 if (dx + dy) < 4 else 5))
            elif 8.6 <= d < 9.6:
                # Inner brass astrolabe ring
                cv.px(x, y, rc("yellow", 4))
            elif d < 8.6:
                # Deep midnight-blue celestial astrolabe core
                cv.px(x, y, rc("navy", 2 if (dx + dy) < 0 else 1))

    # Eccentric brass celestial ecliptic circle inside blue core (no letters!)
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        ex = int(round(ccx + 1.2 + 4.8 * math.cos(rad)))
        ey = int(round(ccy - 0.8 + 4.8 * math.sin(rad)))
        cv.px(ex, ey, rc("yellow", 3))

    # 12 crisp pure DOT hour markers around cream chapter ring (r=11.4, ZERO numerals!)
    for hr in range(12):
        ang = math.radians(hr * 30 - 90)
        mx = int(round(ccx + 11.4 * math.cos(ang)))
        my = int(round(ccy + 11.4 * math.sin(ang)))
        if hr % 3 == 0:
            # Cardinal hour gold-and-crimson jewel dot
            cv.px(mx, my, rc("red", 3))
            cv.px(mx, my - 1 if hr == 0 else my, rc("yellow", 4))
        else:
            cv.px(mx, my, rc("ink", 1))

    # Brass Clock Hands (~10:10 angle) + Central Golden Sun Boss
    cv.line(40, 90, 32, 84, rc("ink", 0))     # drop shadow
    cv.line(40, 90, 48, 82, rc("ink", 0))
    cv.line(39, 89, 31, 83, rc("yellow", 5))  # hour hand
    cv.line(40, 89, 49, 81, rc("yellow", 5))  # minute hand
    cv.px(32, 84, rc("orange", 4))
    cv.px(48, 82, rc("orange", 4))
    cv.disc(ccx, ccy, 2.1, rc("orange", 3))
    cv.disc(ccx, ccy, 1.2, rc("yellow", 5))

    # 5) Lower Tower Base, Stringcourse & Arched Oak Door at dx=2, dy=8 (x=32..47, y=128..143)
    cv.hline(8, 71, 110, rc("cream", 6))
    cv.hline(8, 71, 111, rc("stone", 2))
    draw_ashlar_wall(cv, 7, 130, 72, 140, ramp="flagstone", course_h=4, block_w=7, seed=88)
    cv.vline(6, 130, 140, rc("flagstone", 0))
    cv.vline(73, 130, 140, rc("flagstone", 0))

    # Side lancet slits
    draw_lancet_window(cv, 17, 115, 22, 128)
    draw_lancet_window(cv, 57, 115, 62, 128)

    # Gabled Gothic South Portal at dx=2 (x=29..50, door x=34..45, y=116..139)
    for dy in range(8):
        hw = 2 + int(dy * 1.3)
        cv.hline(39 - hw, 40 + hw, 111 + dy, rc("cream", 5))
    for y in range(116, 140):
        hw = 8 if y >= 123 else int(round(8 * math.sin(((y - 116) / 7.0) * math.pi / 2.0)))
        xl, xr = 39 - hw, 40 + hw
        for x in range(xl, xr + 1):
            d = min(x - xl, xr - x)
            if d == 0:
                cv.px(x, y, rc("cream", 6) if x <= 39 else rc("stone", 3))
            elif d == 1:
                cv.px(x, y, rc("stone", 2))
            elif d == 2:
                cv.px(x, y, rc("ink", 0))
            else:
                plank = (x - 34) % 3
                cv.px(x, y, rc("wood", (5 if x < 40 else 4) - (1 if plank == 0 else 0)))
    # Iron strap hinges & brass ring handle
    cv.hline(35, 39, 125, rc("kuro", 1))
    cv.hline(41, 44, 125, rc("kuro", 1))
    cv.hline(35, 39, 133, rc("kuro", 1))
    cv.hline(41, 44, 133, rc("kuro", 1))
    cv.px(41, 129, rc("yellow", 5))
    draw_wall_lantern(cv, 27, 121)
    draw_wall_lantern(cv, 52, 121)

    # Threshold steps centered on dx=2, dy=8 (x=32..47, y=139..143)
    cv.hline(31, 48, 139, rc("cream", 5))
    cv.hline(31, 48, 140, rc("flagstone", 3))
    cv.hline(29, 50, 141, rc("cream", 4))
    cv.hline(29, 50, 142, rc("flagstone", 2))
    cv.hline(7, 74, 141, rc("ink", 0))
    cv.hline(29, 51, 143, rc("ink", 0))

    return cv


# ---------------------------------------------------------------------------
# 3. wz-v2-bld-astronomy-tower.png (80x144, 5x9, south entrance dx=2, dy=8)
# ---------------------------------------------------------------------------


def make_wz_bld_astronomy_tower() -> Canvas:
    cv = Canvas(80, 144)

    # 1) Brass Armillary Sphere Spire Atop Dome (cx=39.5, cy=10, y=1..19)
    cv.vline(39, 1, 19, rc("yellow", 5))
    cv.vline(40, 2, 19, rc("orange", 3))
    cv.px(39, 1, rc("white", 6))
    # Outer brass meridian & tilted ecliptic rings (open transparent sky inside!)
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        # Circular meridian ring (r=7)
        rx1 = int(round(39.5 + 7.0 * math.cos(rad)))
        ry1 = int(round(10.0 + 7.0 * math.sin(rad)))
        cv.px(rx1, ry1, rc("yellow", 5 if math.cos(rad) < 0.2 else 3))
        # Tilted equatorial ellipse 1
        rx2 = int(round(39.5 + 7.2 * math.cos(rad)))
        ry2 = int(round(10.0 + 2.6 * math.sin(rad) + 1.8 * math.cos(rad)))
        cv.px(rx2, ry2, rc("orange", 4 if math.sin(rad) < 0 else 2))
        # Tilted equatorial ellipse 2
        rx3 = int(round(39.5 + 6.8 * math.cos(rad)))
        ry3 = int(round(10.0 + 2.6 * math.sin(rad) - 1.8 * math.cos(rad)))
        cv.px(rx3, ry3, rc("yellow", 4))
    # Central celestial teal-blue earth orb
    cv.disc(39.5, 10.0, 2.0, rc("teal", 4))
    cv.px(39, 9, rc("teal", 5))

    # Brass cupola collar (y=18..20)
    cv.hline(35, 44, 18, rc("yellow", 5))
    cv.hline(34, 45, 19, rc("orange", 3))
    cv.hline(33, 46, 20, rc("yellow", 2))

    # 2) Verdigris Oxidized Copper Octagonal Dome (y=21..47, widening to x=13..66)
    for y in range(21, 48):
        t = (y - 21) / 26.0
        # Dome profile curve (sinusoidal 3/4 hemisphere)
        hw = int(round(6 + 20.5 * math.sin(t * math.pi / 2.0)))
        xl, xr = int(round(39.5 - hw)), int(round(39.5 + hw))
        w = max(1, xr - xl)
        seam_row = (y - 21) % 5 == 0
        for x in range(xl, xr + 1):
            nx = (x - xl) / w
            if x == xl or x == xr:
                cv.px(x, y, rc("teal", 0))
                continue
            # Standing-seam octagonal copper ribs
            is_rib = abs(nx - 0.24) < 0.025 or abs(nx - 0.50) < 0.022 or abs(nx - 0.76) < 0.025
            if is_rib:
                cv.px(x, y, rc("teal", 5 if nx < 0.55 else 2))
                continue
            if nx < 0.24:
                c = rc("teal", 5 if t < 0.55 else 4)
            elif nx < 0.52:
                c = rc("midori", 5 if not seam_row else 4)
            elif nx < 0.76:
                c = rc("teal", 3 if not seam_row else 2)
            else:
                c = rc("midori", 2 if not seam_row else 1)
            # Specular highlight on upper-left dome curve
            if 0.12 < nx < 0.28 and 0.15 < t < 0.45:
                c = rc("midori", 6)
            cv.px(x, y, c)

    # Copper bull's-eye oculus dormers on dome (cx=28 and cx=51, cy=36)
    for ocx in (28, 51):
        cv.disc(ocx, 36, 3.6, rc("teal", 1))
        cv.disc(ocx, 36, 2.6, rc("yellow", 4))
        cv.disc(ocx, 36, 1.5, rc("yellow", 5))
        cv.px(ocx - 1, 35, rc("white", 6))

    # 3) Cantilevered Arched Stone Parapet Observation Balcony (y=48..61, x=8..71)
    # Brass star-gazing telescope peeking over right balcony rail (x=53..66, y=42..48)
    cv.line(54, 47, 65, 42, rc("orange", 2))
    cv.line(54, 46, 65, 41, rc("yellow", 5))
    cv.px(66, 41, rc("glass", 6))
    cv.line(58, 45, 56, 49, rc("kuro", 1))
    cv.line(58, 45, 61, 49, rc("kuro", 1))

    # Pierced Gothic parapet railing (y=48..54)
    cv.hline(8, 71, 48, rc("cream", 6))
    cv.rect(8, 49, 71, 54, rc("stone", 4))
    cv.vline(8, 48, 54, rc("stone", 0))
    cv.vline(71, 48, 54, rc("stone", 0))
    for x in range(11, 69, 5):
        # Arched pierced openings in balcony parapet
        cv.rect(x, 50, x + 2, 53, rc("ink", 0) if 14 <= x <= 64 else TRANSPARENT)
        cv.px(x + 1, 50, rc("stone", 2))
    cv.hline(8, 71, 54, rc("cream", 5))
    # Machicolated corbel arches supporting balcony (y=55..61)
    for y in range(55, 62):
        inset = (y - 54) // 2
        cv.hline(9 + inset, 70 - inset, y, rc("stone", 3 if y % 2 == 0 else 2))
    for x in range(12, 68, 6):
        cv.vline(x, 55, 59, rc("cream", 4))
        cv.vline(x + 3, 55, 59, rc("stone", 1))

    # 4) Tall Octagonal Stone Tower Shaft (y=62..139, 3 visible angled facets!)
    # Left lit facet: x=13..25 | Front facet: x=26..53 | Right shadowed facet: x=54..66
    draw_ashlar_wall(cv, 13, 62, 25, 128, ramp="stone", course_h=5, block_w=6, seed=11, shade_shift=1)
    draw_ashlar_wall(cv, 26, 62, 53, 128, ramp="stone", course_h=5, block_w=7, seed=23, shade_shift=0)
    draw_ashlar_wall(cv, 54, 62, 66, 128, ramp="stone", course_h=5, block_w=6, seed=31, shade_shift=-1)

    # Vertical stone quoin ridges separating octagonal faces
    cv.vline(12, 62, 128, rc("stone", 0))
    cv.vline(67, 62, 128, rc("stone", 0))
    for y in range(62, 129):
        cv.px(25, y, rc("cream", 5 if y % 4 != 3 else 4))
        cv.px(53, y, rc("stone", 2 if y % 4 != 3 else 1))

    # Owlery Open Gothic Arches (y=66..81) + Snowy Owl Perched on Sill!
    draw_lancet_window(cv, 16, 67, 22, 80, warm=False)
    draw_lancet_window(cv, 30, 66, 37, 80, warm=False)
    draw_lancet_window(cv, 42, 66, 49, 80, warm=False)
    draw_lancet_window(cv, 57, 67, 63, 80, warm=False)
    # Miniature snowy owl on left-center owlery sill (x=32..35, y=74..79)
    cv.rect(33, 75, 35, 79, rc("white", 5))
    cv.hline(33, 35, 74, rc("white", 6))
    cv.px(33, 75, rc("yellow", 5))
    cv.px(35, 75, rc("yellow", 5))
    cv.px(34, 76, rc("orange", 3))

    cv.hline(12, 67, 83, rc("cream", 5))
    cv.hline(12, 67, 84, rc("stone", 1))

    # Spiral-staircase warm amber lancet slits stepping diagonally down facets!
    draw_lancet_window(cv, 17, 89, 21, 102, warm=True)
    draw_lancet_window(cv, 37, 94, 42, 108, warm=True)
    draw_lancet_window(cv, 58, 99, 62, 112, warm=True)
    draw_lancet_window(cv, 17, 111, 21, 123, warm=True)

    # 5) Battered Octagonal Plinth Base & South Door at dx=2, dy=8 (x=32..47, y=128..143)
    cv.hline(10, 69, 128, rc("cream", 5))
    draw_ashlar_wall(cv, 10, 129, 69, 140, ramp="flagstone", course_h=4, block_w=7, seed=59)
    cv.vline(9, 129, 140, rc("flagstone", 0))
    cv.vline(70, 129, 140, rc("flagstone", 0))

    # Moulded Gothic Doorway at dx=2 (x=32..47, y=115..139)
    for y in range(115, 140):
        hw = 7 if y >= 122 else int(round(7 * math.sin(((y - 115) / 7.0) * math.pi / 2.0)))
        xl, xr = 39 - hw, 40 + hw
        for x in range(xl, xr + 1):
            d = min(x - xl, xr - x)
            if d == 0:
                cv.px(x, y, rc("cream", 6) if x <= 39 else rc("stone", 3))
            elif d == 1:
                cv.px(x, y, rc("stone", 2))
            elif d == 2:
                cv.px(x, y, rc("ink", 0))
            else:
                plank = (x - 35) % 3
                cv.px(x, y, rc("wood", (5 if x < 40 else 4) - (1 if plank == 0 else 0)))
    cv.hline(35, 39, 125, rc("kuro", 1))
    cv.hline(40, 44, 125, rc("kuro", 1))
    cv.px(41, 129, rc("yellow", 5))
    draw_wall_lantern(cv, 29, 120)
    draw_wall_lantern(cv, 50, 120)

    # Flagstone threshold steps at dx=2, dy=8
    cv.hline(32, 47, 139, rc("cream", 5))
    cv.hline(32, 47, 140, rc("flagstone", 3))
    cv.hline(30, 49, 141, rc("cream", 4))
    cv.hline(30, 49, 142, rc("flagstone", 2))
    cv.hline(10, 71, 141, rc("ink", 0))
    cv.hline(30, 50, 143, rc("ink", 0))

    return cv


# ---------------------------------------------------------------------------
# 4. wz-v2-bld-greenhouse.png (96x96, 6x6, south entrance dx=2..3, dy=5)
# ---------------------------------------------------------------------------


def make_wz_bld_greenhouse() -> Canvas:
    cv = Canvas(96, 96)

    # 1) Raised Clerestory Glass Monitor & Wrought-Iron Cresting (y=3..19, x=18..77)
    # Small warm brick stove chimney at back-right (x=73..79, y=4..18)
    draw_ashlar_wall(cv, 73, 6, 78, 18, ramp="brick", course_h=3, block_w=5, seed=14)
    cv.hline(72, 79, 5, rc("cream", 5))
    cv.hline(73, 78, 4, rc("brick", 2))
    cv.vline(72, 5, 18, rc("brick", 0))
    cv.vline(79, 5, 18, rc("brick", 0))

    # Wrought-iron ridge cresting along monitor peak (x=18..71, y=3..6)
    cv.hline(18, 71, 6, rc("steel", 5))
    for x in range(19, 71, 4):
        cv.px(x, 5, rc("steel", 2))
        cv.px(x, 4, rc("steel", 3))
        if x % 8 == 3:
            cv.px(x, 3, rc("yellow", 4))

    # Clerestory slanted 3/4 glass roof & vertical clerestory transom (y=7..19)
    for y in range(7, 20):
        inset = max(0, (13 - y) // 2) if y < 13 else 0
        xl, xr = 16 + inset, 79 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                cv.px(x, y, rc("steel", 1))
            elif (x - 16) % 9 == 0 or y in (13, 19):
                cv.px(x, y, rc("steel", 3 if x < 48 else 2))
            else:
                streak = (x + y) % 11
                if streak in (0, 1):
                    cv.px(x, y, rc("coolwhite", 5))
                elif y < 13:
                    cv.px(x, y, rc("glass", 5 if x < 54 else 4))
                else:
                    cv.px(x, y, rc("teal", 4 if (x + y) % 5 else 3))

    # 2) Broad 3/4 Barrel-Vaulted Teal-Aqua Glass Conservatory Roof (y=20..46, x=12..83 -> 6..89)
    rib_xs_top = [12, 24, 36, 48, 59, 71, 83]
    rib_xs_bot = [6, 20, 34, 48, 61, 75, 89]
    for y in range(20, 47):
        t = (y - 20) / 26.0
        # Curved barrel-vault flare
        curve = math.sin(t * math.pi / 2.0)
        xl = int(round(12 - 6 * curve))
        xr = int(round(83 + 6 * curve))
        rib_set = {
            int(round(rt + (rb - rt) * curve))
            for rt, rb in zip(rib_xs_top, rib_xs_bot)
        }
        is_purlin = y in (28, 37, 46)

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.px(x, y, rc("steel", 0))
            elif x in rib_xs_bot and y > 43:
                cv.px(x, y, rc("steel", 2))
            elif x in rib_set:
                cv.px(x, y, rc("steel", 4 if x < 48 else 2))
            elif is_purlin:
                cv.px(x, y, rc("steel", 3 if x < 48 else 1))
            else:
                # Gleaming 3/4 glass top with diagonal specular sky streaks + foliage hints underneath!
                diag = (x + y * 2) % 17
                hv = _hash2(x // 2, y // 2, 77)
                if diag in (0, 1) and t < 0.78:
                    cv.px(x, y, rc("coolwhite", 5 if diag == 0 else 4))
                elif diag == 2:
                    cv.px(x, y, rc("glass", 6))
                elif t > 0.58 and hv > 150:
                    # Lush botanical canopy visible beneath lower glass vault
                    cv.px(x, y, rc("teal", 4 if hv > 205 else 3))
                else:
                    sh = 5 if (x < 48 and t < 0.45) else (4 if x < 64 else 3)
                    cv.px(x, y, rc("glass" if (x + y) % 3 else "teal", sh))

    # Moulded wrought-iron eaves gutter (y=47..48)
    cv.hline(5, 90, 47, rc("steel", 5))
    cv.hline(5, 90, 48, rc("steel", 1))

    # 3) Vertical Glazed Side Bays Packed with Lush Magical Plants (y=49..72, x=6..89)
    for y in range(49, 73):
        for x in range(6, 90):
            if x in (6, 89):
                cv.px(x, y, rc("steel", 0))
            elif x in (7, 20, 32, 63, 75, 88) or y in (60, 72):
                cv.px(x, y, rc("steel", 3 if x < 48 else 2))
            else:
                # Botanical foliage silhouettes & exotic blooms behind glass
                hv = _hash2(x, y, 105)
                canopy_y = 54 + int(4 * math.sin(x * 0.35))
                diag_glint = (x + y) % 15 == 0
                if diag_glint:
                    cv.px(x, y, rc("glass", 6))
                elif y >= canopy_y:
                    if hv > 242 and y > 58:
                        cv.px(x, y, rc("orange" if x % 2 == 0 else "pink", 4))
                    elif hv > 175:
                        cv.px(x, y, rc("foliage", 5 if y < 65 else 4))
                    elif hv > 90:
                        cv.px(x, y, rc("green", 3 if y < 66 else 2))
                    else:
                        cv.px(x, y, rc("foliage", 2))
                else:
                    cv.px(x, y, rc("glass", 3 if x < 48 else 2))

    # 4) Warm Red-Brown Brick Lower Base Wall (y=73..90, x=6..89)
    cv.hline(5, 90, 73, rc("cream", 6))
    cv.hline(6, 89, 74, rc("stone", 4))
    draw_ashlar_wall(cv, 6, 75, 89, 89, ramp="brick", course_h=4, block_w=7, seed=64)
    # Brick pilaster piers under iron ribs
    for px0 in (6, 19, 63, 74, 87):
        cv.vline(px0, 75, 89, rc("brick", 5))
        cv.vline(px0 + 2, 75, 89, rc("brick", 1))
    cv.vline(5, 73, 90, rc("brick", 0))
    cv.vline(90, 73, 90, rc("brick", 0))
    # Mossy flagstone foundation curb
    cv.hline(5, 90, 90, rc("flagstone", 3))
    cv.hline(6, 91, 91, rc("ink", 0))
    cv.hline(8, 92, 92, rc("kuro", 1))

    # 5) Projecting Central Entrance Gable & Double Glass Doors at dx=2..3, dy=5 (x=32..63)
    # Pointed wrought-iron & glass porch gable (x=30..65, peak at y=28)
    cv.vline(47, 24, 27, rc("yellow", 5))
    cv.hline(46, 49, 26, rc("yellow", 4))
    for y in range(28, 49):
        hw = int(round((y - 28) * 17 / 20.0))
        xl, xr = 47 - hw, 48 + hw
        for x in range(xl, xr + 1):
            d = min(x - xl, xr - x)
            if d == 0:
                cv.px(x, y, rc("steel", 0))
            elif d in (1, 2):
                cv.px(x, y, rc("steel", 5 if x <= 47 else 3))
            else:
                # Decorative iron wheel rose inside glass porch gable
                dist_w = math.hypot(x - 47.5, y - 40.0)
                if 4.2 <= dist_w <= 5.4 or abs(dist_w - 1.5) < 0.8:
                    cv.px(x, y, rc("steel", 4))
                else:
                    cv.px(x, y, rc("teal", 5 if (x + y) % 4 == 0 else 3))

    # Porch iron columns & brick piers (x=31..34 and x=61..64, y=49..90)
    for lx0 in (31, 61):
        cv.rect(lx0, 49, lx0 + 3, 72, rc("steel", 3))
        cv.vline(lx0, 49, 72, rc("steel", 5))
        cv.vline(lx0 + 3, 49, 72, rc("steel", 1))
        draw_ashlar_wall(cv, lx0, 73, lx0 + 3, 90, ramp="brick", course_h=3, block_w=4, seed=91)
        cv.hline(lx0 - 1, lx0 + 4, 73, rc("cream", 5))

    # Double Glass Conservatory Doors (x=35..60, y=50..89, center seam x=47..48)
    cv.rect(35, 49, 60, 51, rc("steel", 4))
    for y in range(52, 90):
        for x in range(35, 61):
            if x in (35, 47, 48, 60) or y in (52, 74, 89):
                cv.px(x, y, rc("steel", 2 if x >= 48 else 3))
            elif y > 74:
                # Lower panelled iron kick-plates with brass trim
                cv.px(x, y, rc("teal", 1 if (x in (36, 46, 49, 59) or y == 75) else 2))
            else:
                # Warm golden lantern glow + lush fern fronds visible inside glass doors!
                if (x + y) % 11 == 0:
                    cv.px(x, y, rc("coolwhite", 5))
                elif y > 64 and _hash2(x, y, 33) > 130:
                    cv.px(x, y, rc("foliage", 5 if _hash2(x, y, 33) > 200 else 3))
                elif 40 <= x <= 55 and 55 <= y <= 63:
                    cv.px(x, y, rc("yellow", 4 if (x + y) % 2 == 0 else 3))
                else:
                    cv.px(x, y, rc("teal", 3))

    # Brass door handles & flanking lanterns
    cv.vline(45, 70, 73, rc("yellow", 5))
    cv.vline(50, 70, 73, rc("yellow", 4))
    draw_wall_lantern(cv, 28, 56)
    draw_wall_lantern(cv, 67, 56)

    # Terracotta & flagstone conservatory steps at dx=2..3, dy=5 (x=32..63, y=90..95)
    cv.hline(33, 62, 90, rc("cream", 5))
    cv.hline(33, 62, 91, rc("brick", 4))
    cv.hline(31, 64, 92, rc("cream", 4))
    cv.hline(31, 64, 93, rc("flagstone", 3))
    cv.hline(31, 65, 94, rc("ink", 0))

    return cv


# ---------------------------------------------------------------------------
# 5. wz-v2-wall-cloister-h.png (64x48, 4x3)
# ---------------------------------------------------------------------------


def make_wz_wall_cloister_h() -> Canvas:
    cv = Canvas(64, 48)

    # 1) 3/4 Pitched Slate Roof Top (y=3..20, sculpted ridge cresting + transparent top sky y=0..2)
    draw_ridge_cresting(cv, 0, 63, 4)
    # Subtle north back-slope glimpse (y=5..6)
    cv.hline(0, 63, 5, rc("kawara", 2))
    cv.hline(0, 63, 6, rc("kawara", 1))
    # Sunlit 3/4 south slate slope (y=7..19)
    draw_slate_roof_trapezoid(cv, 7, 19, 0, 63, 0, 63, seed=119)
    # Restore horizontal tileability on left/right edges of roof (remove vertical border bars)
    for y in range(7, 20):
        cv.px(0, y, cv.get(2, y))
        cv.px(63, y, cv.get(61, y))

    # Moulded limestone eaves cornice & corbel dentils (y=20..22)
    cv.hline(0, 63, 20, rc("cream", 6))
    cv.hline(0, 63, 21, rc("stone", 4))
    for x in range(1, 64, 4):
        cv.hline(x, x + 1, 22, rc("cream", 5))
        cv.hline(x + 2, min(63, x + 3), 22, rc("stone", 1))

    # 2) Limestone Arcade Spandrels, Buttress-Pillars & Shadowed Gothic Arch Openings (y=23..44)
    draw_ashlar_wall(cv, 0, 23, 63, 43, ramp="stone", course_h=4, block_w=6, seed=131)

    # 4 Rhythmic Gothic Cloister Arches (16px module: centers at x=8, 24, 40, 56)
    for bay in range(4):
        bx0 = bay * 16 + 3
        bx1 = bay * 16 + 12
        bcx = (bx0 + bx1) / 2.0
        for y in range(25, 43):
            if y < 31:
                t = (y - 25) / 6.0
                hw = max(1, int(round(5.0 * math.sin(t * math.pi / 2.0))))
                xl, xr = int(round(bcx - hw)), int(round(bcx + hw))
            else:
                xl, xr = bx0, bx1

            for x in range(xl - 1, xr + 2):
                if x == xl - 1 or x == xr + 1:
                    # Carved cream stone archivolt voussoirs
                    cv.px(x, y, rc("cream", 5) if x < bcx else rc("stone", 3))
                elif y == 25 and abs(x - bcx) <= 1.0:
                    cv.px(x, y, rc("cream", 6))
                elif (y == 28 and x in (xl, xr)) or (y == 27 and abs(x - bcx) < 0.8):
                    # Trefoil cusp stone tracery inside arch crown!
                    cv.px(x, y, rc("stone", 4))
                elif y >= 39:
                    # Recessed cloister walkway flagstone floor & dwarf sill
                    if y in (39, 40) and bay in (0, 3):
                        # Low carved dwarf stone balustrade in outer bays
                        cv.px(x, y, rc("cream", 5) if y == 39 else rc("stone", 3))
                    else:
                        cv.px(x, y, rc("pavement", 2 if (x + y) % 3 else 1))
                else:
                    # Deep shadowed Gothic vault interior + subtle rear warm sconce glow
                    if 31 <= y <= 34 and abs(x - bcx) < 1.2 and bay in (1, 2):
                        cv.px(x, y, rc("orange", 2 if y == 32 else 1))
                    else:
                        cv.px(x, y, rc("ink", 0 if y < 35 else 1))

    # Projecting stepped arcade buttress-pillars between the 4 arches (x=0..1, 14..17, 30..33, 46..49, 62..63)
    for px0, px1 in ((0, 1), (14, 17), (30, 33), (46, 49), (62, 63)):
        for y in range(23, 45):
            if y in (29, 39):
                cv.hline(px0, px1, y, rc("cream", 6))
            elif y in (30, 40):
                cv.hline(px0, px1, y, rc("stone", 2))
            else:
                for x in range(px0, px1 + 1):
                    sh = 5 if x <= (px0 + px1) // 2 else 3
                    cv.px(x, y, rc("stone", sh))
            if px1 + 1 < 64 and y >= 25:
                cv.px(px1 + 1, y, rc("stone", 1))

    # Flagstone base curb & contact shadow (y=44..46, leaving y=47 transparent)
    cv.hline(0, 63, 44, rc("flagstone", 2))
    cv.hline(0, 63, 45, rc("ink", 0))
    cv.hline(1, 62, 46, rc("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 6. wz-v2-wall-cloister-v.png (32x64, 2x4)
# ---------------------------------------------------------------------------


def make_wz_wall_cloister_v() -> Canvas:
    cv = Canvas(32, 64)

    # 1) North-South Slate Gable Roof Running y=0..46 (x=5..26, outer buttresses jutting to x=2..29!)
    for y in range(0, 47):
        course = y // 4
        in_c = y % 4
        # West (left) sunlit slate slope (x=5..14)
        for x in range(5, 15):
            if x == 5:
                cv.px(x, y, rc("kawara", 0))
            elif x == 6:
                cv.px(x, y, rc("cream", 5))  # stone eaves coping
            else:
                hv = _hash2(x, course, 149)
                sh = 5 if x < 11 else 4
                if in_c == 3:
                    sh -= 1
                elif hv > 210:
                    sh += 1
                cv.px(x, y, rc("tile" if hv > 180 else "kawara", min(6, max(2, sh))))

        # Central north-south stone/lead ridge spine + iron cresting studs (x=15..16)
        if y % 4 == 1:
            cv.px(15, y, rc("yellow", 4))
            cv.px(16, y, rc("kuro", 1))
        else:
            cv.px(15, y, rc("kawara", 6))
            cv.px(16, y, rc("kawara", 3))

        # East (right) shadowed slate slope (x=17..26)
        for x in range(17, 27):
            if x == 26:
                cv.px(x, y, rc("kawara", 0))
            elif x == 25:
                cv.px(x, y, rc("stone", 3))  # shadowed stone eaves coping
            else:
                hv = _hash2(x, course, 157)
                sh = 3 if x < 21 else 2
                if in_c == 3 or hv < 55:
                    sh = max(1, sh - 1)
                cv.px(x, y, rc("kawara", sh))
        # Cast shadow along east side
        cv.px(27, y, rc("ink", 0))

    # Rhythmic Projecting Stone Side Buttresses every 16px (serrated organic silhouette!)
    for by0 in (4, 20, 36):
        # Left lit buttress projection (x=2..6, y=by0..by0+7)
        cv.hline(2, 6, by0, rc("cream", 6))
        cv.rect(2, by0 + 1, 5, by0 + 6, rc("stone", 5))
        cv.vline(2, by0, by0 + 7, rc("stone", 0))
        cv.hline(2, 5, by0 + 7, rc("stone", 2))
        # Right shadowed buttress projection (x=26..29, y=by0..by0+7)
        cv.hline(26, 29, by0, rc("cream", 4))
        cv.rect(26, by0 + 1, 29, by0 + 6, rc("stone", 3))
        cv.vline(29, by0, by0 + 7, rc("stone", 0))
        cv.hline(26, 29, by0 + 7, rc("stone", 1))
        cv.vline(30, by0 + 2, by0 + 8, rc("ink", 0))

    # 2) 3/4 South Gable End Facade & Vaulted Cloister Portal (y=38..61)
    for y in range(38, 49):
        hw = int(round((y - 38) * 11 / 10.0))
        xl, xr = 15 - hw, 16 + hw
        draw_ashlar_wall(cv, xl + 1, y, xr - 1, y, ramp="stone", seed=163)
        cv.px(xl, y, rc("cream", 6))
        cv.px(xr, y, rc("stone", 3))
        cv.px(xl - 1, y, rc("stone", 0))
        cv.px(xr + 1, y, rc("stone", 0))
    cv.px(15, 36, rc("yellow", 5))
    cv.px(15, 37, rc("cream", 6))

    # South wall face + twin flanking corner buttresses (y=48..61)
    draw_ashlar_wall(cv, 4, 48, 27, 60, ramp="stone", course_h=4, block_w=6, seed=173)
    draw_buttress(cv, 3, 7, 46, 61, pinnacle=False)
    draw_buttress(cv, 24, 28, 46, 61, pinnacle=False)

    # Pointed Gothic Cloister Archway on south face (x=10..21, y=47..60)
    for y in range(47, 61):
        hw = 5 if y >= 52 else int(round(5 * math.sin(((y - 47) / 5.0) * math.pi / 2.0)))
        xl, xr = 15 - hw, 16 + hw
        for x in range(xl, xr + 1):
            d = min(x - xl, xr - x)
            if d == 0:
                cv.px(x, y, rc("cream", 5) if x <= 15 else rc("stone", 3))
            elif y >= 58:
                cv.px(x, y, rc("pavement", 2))
            else:
                cv.px(x, y, rc("ink", 0 if y < 55 else 1))

    cv.hline(3, 29, 61, rc("ink", 0))
    cv.hline(4, 29, 62, rc("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 7. wz-v2-gate-boar-arch.png (96x80, 6x5, dx=2..3 transparent walk-under!)
# ---------------------------------------------------------------------------


def _draw_winged_boar_statue(cv: Canvas, cx: int, y_base: int, facing_right: bool) -> None:
    """Sculpted patinated bronze Hogwarts winged-boar statue atop gate pillar."""
    s = 1 if facing_right else -1
    # Molded bronze pedestal plinth (y_base-2 .. y_base)
    cv.rect(cx - 7, y_base - 2, cx + 7, y_base, rc("cha", 2))
    cv.hline(cx - 7, cx + 7, y_base - 2, rc("straw", 3))
    cv.px(cx - 7, y_base - 1, rc("cha", 0))
    cv.px(cx + 7, y_base - 1, rc("cha", 0))

    # Sweeping raised feathered bronze wings (extending upward y_base-17 .. y_base-7)
    for wy in range(11):
        y = y_base - 7 - wy
        # Wing sweeps back away from snout
        wx0 = cx - s * (1 + wy // 2)
        wx1 = cx - s * (6 + wy // 3)
        xa, xb = min(wx0, wx1), max(wx0, wx1)
        for x in range(xa, xb + 1):
            if x == xa or x == xb or wy == 10:
                cv.px(x, y, rc("cha", 1))
            elif (x + wy) % 2 == 0:
                cv.px(x, y, rc("yellow", 4) if wy > 6 else rc("cha", 5))
            else:
                cv.px(x, y, rc("midori", 3) if wy < 3 else rc("cha", 4))
        # Individual primary feather tips along upper wing edge
        if wy in (5, 7, 9):
            cv.px(xa - 1 if not facing_right else xa, y - 1, rc("straw", 4))

    # Muscular seated bronze boar body & haunches (y_base-9 .. y_base-3)
    for dy in range(7):
        y = y_base - 3 - dy
        x_back = cx - s * (5 - dy // 3)
        x_front = cx + s * (4 - dy // 4)
        xa, xb = min(x_back, x_front), max(x_back, x_front)
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                cv.px(x, y, rc("cha", 1))
            elif x < cx:
                cv.px(x, y, rc("cha", 5 if dy > 3 else 4))
            else:
                cv.px(x, y, rc("cha", 3 if dy < 4 else 4))

    # Bristled dorsal mane ridge
    for i in range(4):
        cv.px(cx - s * i, y_base - 10 + i // 2, rc("straw", 4))

    # Boar head, lowered snout & gleaming curved ivory/brass tusk!
    hx0 = cx + s * 3
    hx1 = cx + s * 7
    xa, xb = min(hx0, hx1), max(hx0, hx1)
    cv.rect(xa, y_base - 9, xb, y_base - 6, rc("cha", 4))
    cv.px(cx + s * 4, y_base - 10, rc("cha", 5))  # pointed ear
    cv.px(cx + s * 5, y_base - 8, rc("yellow", 5))  # gleaming bronze eye
    cv.px(cx + s * 7, y_base - 7, rc("cha", 2))     # snout tip
    # Curved gleaming tusk!
    cv.px(cx + s * 7, y_base - 6, rc("cream", 6))
    cv.px(cx + s * 8, y_base - 7, rc("yellow", 5))
    # Front hooves braced on plinth
    cv.vline(cx + s * 3, y_base - 5, y_base - 3, rc("cha", 4))
    cv.vline(cx + s * 4, y_base - 5, y_base - 3, rc("cha", 2))


def make_wz_gate_boar_arch() -> Canvas:
    cv = Canvas(96, 80)

    # 1) Flanking Low Wrought-Iron School Fence Wings on dx=0 (x=2..12) and dx=5 (x=83..93)
    for fx0, fx1 in ((2, 12), (83, 93)):
        # Low stone curb wall (y=64..75)
        cv.hline(fx0, fx1, 64, rc("cream", 5))
        draw_ashlar_wall(cv, fx0, 65, fx1, 74, ramp="flagstone", course_h=4, block_w=5, seed=181)
        cv.hline(fx0, fx1, 75, rc("ink", 0))
        # Horizontal iron rails
        cv.hline(fx0, fx1, 49, rc("kuro", 1))
        cv.hline(fx0, fx1, 62, rc("kuro", 1))
        # Vertical spear-tipped iron palings
        for x in range(fx0 + 1, fx1 + 1, 3):
            cv.vline(x, 47, 63, rc("kuro", 2 if x < 48 else 1))
            cv.px(x, 45, rc("yellow", 4))
            cv.px(x, 46, rc("yellow", 3))

    # 2) Two Tall Ashlar Limestone Gatehouse Pillars:
    # Left pillar strictly inside x=12..31 (dx=0..1); Right pillar strictly inside x=64..83 (dx=4..5)!
    # Leaving dx=2..3 (x=32..63) 100% OPEN & TRANSPARENT at bottom (y=30..79)!
    for px0, px1, is_left in ((13, 30, True), (65, 82, False)):
        # 3/4 Topped Cornice Slab (y=23..29, overhanging 1px but NEVER entering x=32..63 at bottom!)
        cx0 = 12 if is_left else 64
        cx1 = 31 if is_left else 83
        cv.rect(cx0, 23, cx1, 25, rc("cream", 6 if is_left else 5))
        cv.frame(cx0, 23, cx1, 26, rc("stone", 1))
        cv.hline(cx0 + 1, cx1 - 1, 24, rc("stone", 5))
        cv.hline(cx0, cx1, 27, rc("stone", 3))
        for x in range(cx0 + 2, cx1 - 1, 4):
            cv.hline(x, x + 1, 28, rc("cream", 5))
            cv.hline(x, x + 1, 29, rc("stone", 1))

        # Tall Ashlar Pillar Shaft with Recessed Gothic Panel (y=30..67)
        draw_ashlar_wall(
            cv, px0, 30, px1, 67,
            ramp="stone", course_h=5, block_w=6, seed=191 if is_left else 199,
            shade_shift=0 if is_left else -1,
        )
        cv.vline(px0, 30, 67, rc("stone", 0))
        cv.vline(px1, 30, 67, rc("stone", 0))
        cv.vline(px0 + 1, 30, 67, rc("cream", 5))
        cv.vline(px1 - 1, 30, 67, rc("stone", 2))
        # Recessed pointed Gothic stone niche on front of pillar
        draw_lancet_window(cv, px0 + 5, 35, px1 - 5, 58, warm=False)
        # Fill niche interior with carved stone instead of dark void, plus glowing pillar lantern!
        draw_ashlar_wall(cv, px0 + 6, 37, px1 - 6, 57, ramp="stone", shade_shift=-1, seed=211)
        pcx = (px0 + px1) // 2
        draw_wall_lantern(cv, pcx, 42)

        # Stepped Flagstone Pillar Plinth Base (y=68..76, strictly <=31 on left and >=64 on right!)
        cv.hline(cx0, cx1, 68, rc("cream", 5))
        draw_ashlar_wall(cv, cx0, 69, cx1, 75, ramp="flagstone", course_h=3, block_w=6, seed=223)
        cv.vline(cx0, 68, 76, rc("flagstone", 0))
        cv.vline(cx1, 68, 76, rc("flagstone", 0))
        cv.hline(cx0, cx1, 76, rc("ink", 0))
        cv.hline(cx0 + 1, cx1, 77, rc("kuro", 1))

    # 3) Bronze Winged-Boar Statues Perched Atop Left & Right Pillars (y=4..22)
    _draw_winged_boar_statue(cv, 21, 22, facing_right=True)
    _draw_winged_boar_statue(cv, 74, 22, facing_right=False)

    # 4) Grand Overarching Wrought-Iron School Archway (x=31..64, y=3..29)
    # Every pixel in x=32..63, y=30..79 stays strictly TRANSPARENT so characters walk under!
    for x in range(31, 65):
        nx = (x - 47.5) / 16.5  # -1.0 .. +1.0
        y_lower = int(round(16 + 11 * (nx * nx)))  # 16 at center, 27 at pillars
        y_upper = int(round(9 + 11 * (nx * nx)))   # 9 at center, 20 at pillars
        # Upper & lower curved iron arch girders
        cv.vline(x, y_upper, y_upper + 1, rc("kuro", 1))
        cv.px(x, y_upper, rc("steel", 4 if x < 48 else 3))
        cv.vline(x, y_lower, y_lower + 1, rc("kuro", 0))
        cv.px(x, y_lower, rc("steel", 3))
        # Openwork S-scroll wrought-iron filigree bars between girders (with sky showing through!)
        if (x - 31) % 3 == 0:
            cv.vline(x, y_upper + 2, y_lower - 1, rc("kuro", 2))
        elif (x + y_upper) % 4 == 0 and y_lower - y_upper >= 5:
            ymid = (y_upper + y_lower) // 2
            cv.px(x, ymid, rc("yellow", 3))

    # Central Gilded Crest Medallion & Finial Spear at Arch Apex (cx=47..48, y=2..17 — zero letters!)
    cv.vline(47, 2, 6, rc("yellow", 5))
    cv.vline(48, 3, 6, rc("orange", 3))
    cv.hline(46, 49, 5, rc("yellow", 4))
    cv.frame(44, 7, 51, 15, rc("yellow", 4))
    cv.rect(45, 8, 50, 14, rc("navy", 2))
    # Four house-colored gem quarters inside crest shield (red, green, yellow, blue — zero text!)
    cv.rect(45, 8, 47, 10, rc("red", 4))
    cv.rect(48, 8, 50, 10, rc("green", 4))
    cv.rect(45, 12, 47, 14, rc("yellow", 4))
    cv.rect(48, 12, 50, 14, rc("blue", 4))
    cv.hline(45, 50, 11, rc("yellow", 5))
    cv.vline(47, 8, 14, rc("yellow", 5))

    # Hanging Central Arch Lantern (x=46..49, y=18..26 — ends at y=26, leaving y=27..79 open!)
    cv.vline(47, 17, 19, rc("kuro", 1))
    cv.hline(46, 49, 20, rc("kuro", 2))
    cv.rect(46, 21, 49, 24, rc("orange", 4))
    cv.rect(47, 21, 48, 23, rc("yellow", 5))
    cv.px(47, 21, rc("white", 6))
    cv.hline(46, 49, 25, rc("kuro", 1))
    cv.px(47, 26, rc("yellow", 3))

    # Open wrought-iron gate leaves swung flat back against inner pillar jambs (x=31 and x=64 only!)
    cv.vline(31, 30, 74, rc("kuro", 1))
    cv.vline(64, 30, 74, rc("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 8. wz-v2-prop-viaduct-bridge.png (64x48, 4x3)
# ---------------------------------------------------------------------------


def make_wz_prop_viaduct_bridge() -> Canvas:
    cv = Canvas(64, 48)

    # Helper for tapered outer corner mask so outer sky/water corners are strictly transparent:
    # Top row (dy=0, y=0..15): outer corners x<5 & x>58 taper inward on y=0..6, plus sculpted refuge bastions!
    # Bottom row (dy=2, y=32..47): outer corners x<6 & x>57 taper inward on y=36..47 + open viaduct arches!

    # 1) Middle Row (dy=1, y=16..31) — Flat Walkable Cobblestone Deck (full width x=0..63)
    for y in range(16, 32):
        row_i = (y - 16) // 4
        in_r = (y - 16) % 4
        stagger = (row_i % 2) * 4
        for x in range(64):
            col_i = (x + stagger) // 7
            in_c = (x + stagger) % 7
            hv = _hash2(col_i, row_i, 241)

            # Slight crown along center footpath (y=21..26 brighter)
            base = 5 if 20 <= y <= 26 else 4
            if hv < 55:
                base -= 1
            elif hv > 215:
                base += 1

            if y in (16, 31):
                # Curb gutter shadow & occasional moss
                cv.px(x, y, rc("moss", 2) if hv > 220 else rc("pavement", 1))
            elif in_r == 3 or in_c == 6:
                cv.px(x, y, rc("pavement", max(2, base - 2)))
            elif in_r == 0 and in_c in (1, 2) and hv > 100:
                cv.px(x, y, rc("stone", min(6, base + 1)))
            else:
                cv.px(x, y, rc("pavement" if hv % 2 == 0 else "flagstone", min(5, max(2, base))))

    # 2) Top Row (dy=0, y=0..15) — North Stone Parapet Railing + Refuge Bastions + Iron Braziers
    for y in range(2, 16):
        # Outer sky corners transparent on y=2..6
        for x in range(64):
            in_bastion = (14 <= x <= 21) or (42 <= x <= 49)
            y_top_here = 2 if in_bastion else 4
            if y < y_top_here:
                continue
            # Taper outer corners (x=0..5 and x=58..63) at y=4..7 so corners are transparent!
            corner_cut = max(0, 8 - y)
            if x < corner_cut or x >= 64 - corner_cut:
                continue

            if y == y_top_here:
                cv.px(x, y, rc("stone", 0))
            elif y <= y_top_here + 3:
                # 3/4 Top stone coping slab of north parapet
                cv.px(x, y, rc("cream", 6 if y == y_top_here + 1 else 5))
            elif y == y_top_here + 4:
                cv.px(x, y, rc("stone", 2))
            elif y == 15:
                cv.px(x, y, rc("stone", 1))
            else:
                # South-facing inner parapet wall with carved Gothic trefoil recesses
                in_panel = ((x % 8) in (2, 3, 4, 5)) and not in_bastion and 10 <= y <= 13
                if in_panel:
                    cv.px(x, y, rc("stone", 2 if y == 10 else 3))
                else:
                    cv.px(x, y, rc("stone", 4 if (x + y) % 5 else 3))

    # Glowing Wrought-Iron Lantern Braziers on the two north refuge bastions (cx=17, cx=46)
    for bcx in (17, 46):
        cv.rect(bcx - 1, 0, bcx + 1, 3, rc("kuro", 1))
        cv.hline(bcx - 1, bcx + 1, 1, rc("orange", 4))
        cv.px(bcx, 1, rc("yellow", 5))
        cv.px(bcx, 0, rc("white", 6))
        cv.vline(bcx, 3, 4, rc("kuro", 2))

    # 3) Bottom Row (dy=2, y=32..47) — South Stone Parapet + Viaduct Piers & Open Gothic Arches!
    for y in range(32, 48):
        for x in range(64):
            in_bastion = (14 <= x <= 21) or (42 <= x <= 49)
            # Outer water/chasm corners transparent (x<6 and x>57 below y=35)
            if y >= 35:
                corner_cut = min(7, (y - 33) // 2 + 2)
                if x < corner_cut or x >= 64 - corner_cut:
                    continue

            # Two open pointed Gothic viaduct arches underneath (x=15..26 and x=37..48, y=40..47)
            in_arch_void = False
            in_arch_ring = False
            for acx in (20.5, 42.5):
                if y >= 39:
                    t = min(1.0, (y - 39) / 5.0)
                    hw = 5.5 * math.sin(t * math.pi / 2.0)
                    adx = abs(x - acx)
                    if adx <= hw - 1.2 and y >= 41:
                        in_arch_void = True
                    elif adx <= hw + 0.6:
                        in_arch_ring = True

            if in_arch_void:
                # Transparent water/chasm opening under viaduct arch (with 2px dark soffit on left)
                if x in (16, 17, 38, 39) and y <= 46:
                    cv.px(x, y, rc("ink", 0))
                continue

            if y == 32:
                cv.px(x, y, rc("stone", 1))
            elif y in (33, 34) or (y == 35 and in_bastion):
                # 3/4 Top stone coping slab of south parapet
                cv.px(x, y, rc("cream", 6 if y == 33 else 5))
            elif y == 35 or (y == 36 and in_bastion):
                cv.px(x, y, rc("stone", 1))
            elif y == 37:
                # Corbelled stringcourse under parapet
                cv.px(x, y, rc("cream", 4) if x % 3 != 0 else rc("stone", 2))
            elif in_arch_ring:
                cv.px(x, y, rc("cream", 5) if x < 32 else rc("stone", 4))
            else:
                # Battered stone viaduct spandrels & central cutwater pier (x=27..36)
                hv = _hash2(x // 4, y // 3, 251)
                sh = 4 if (28 <= x <= 32 or x < 14) else 3
                if hv < 50 or (y % 4 == 3):
                    sh -= 1
                if x in (7, 28, 50) and y >= 39:
                    sh = 5  # lit left edge of cutwater piers
                elif x in (14, 35, 56) and y >= 39:
                    sh = 2  # shaded right edge of cutwater piers
                cv.px(x, y, rc("stone", max(1, min(5, sh))))

        # Crisp dark contour along outer pier edges on bottom rows
        for x in range(64):
            if cv.get(x, y) != TRANSPARENT:
                if x == 0 or cv.get(x - 1, y) == TRANSPARENT:
                    if y >= 36:
                        cv.px(x, y, rc("stone", 0))
                if x == 63 or cv.get(x + 1, y) == TRANSPARENT:
                    if y >= 36:
                        cv.px(x, y, rc("stone", 0))

    return cv


# ---------------------------------------------------------------------------
# Entrypoint — Stage in TemporaryDirectory, Verify All 8, Copy Only on 8/8 PASS
# ---------------------------------------------------------------------------


SPRITES = [
    ("wz-v2-bld-great-hall.png", (128, 128), make_wz_bld_great_hall),
    ("wz-v2-bld-clocktower.png", (80, 144), make_wz_bld_clocktower),
    ("wz-v2-bld-astronomy-tower.png", (80, 144), make_wz_bld_astronomy_tower),
    ("wz-v2-bld-greenhouse.png", (96, 96), make_wz_bld_greenhouse),
    ("wz-v2-wall-cloister-h.png", (64, 48), make_wz_wall_cloister_h),
    ("wz-v2-wall-cloister-v.png", (32, 64), make_wz_wall_cloister_v),
    ("wz-v2-gate-boar-arch.png", (96, 80), make_wz_gate_boar_arch),
    ("wz-v2-prop-viaduct-bridge.png", (64, 48), make_wz_prop_viaduct_bridge),
]


def main() -> int:
    allowed_rgb = load_palette(PALETTE_PATH)
    reports = []

    with tempfile.TemporaryDirectory(prefix="wz-v2-w01-") as tmp:
        stage_dir = Path(tmp)
        all_ok = True

        for filename, expected_size, builder in SPRITES:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
            )
            staged_path = stage_dir / filename
            cv.save(staged_path)
            rep = verify_sprite(staged_path, allowed_rgb, forbid_pure_black=True)
            reports.append((filename, staged_path, rep))
            if not rep.ok:
                all_ok = False

        for filename, _, rep in reports:
            status = "PASS" if rep.ok else f"FAIL({rep.errors})"
            print(
                f"{status} | {filename:30s} | {rep.width:3d}x{rep.height:<3d} | "
                f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
                f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
                f"sha256={rep.pixel_sha256}"
            )

        if not all_ok:
            print("ABORT: Not all sprites passed verification; nothing copied.", file=sys.stderr)
            return 1

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for filename, staged_path, _ in reports:
            shutil.copy2(staged_path, OUT_DIR / filename)

    print(f"Copied 8 verified sprites -> {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
