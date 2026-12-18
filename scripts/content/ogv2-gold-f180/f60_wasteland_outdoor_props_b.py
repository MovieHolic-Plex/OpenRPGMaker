#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F60) — Wasteland-Ruins Outdoor Mutant-Flora, Camp & Salvage Props B.

Handcrafted strict 3/4 top-down RPG pixel-art generator locked 100% to
`harness/object-gen-v2/palettes/wasteland-ruins.json` (`pv=0, av=0, #000000=0`).
Enforces material-specific `ramp[0]` soft contours, generous 3/4 top planes,
ash-grey charred oak bark, oxidized rust steel, bunker concrete, and vivid
cyan-teal / emerald mutant bioluminescence with ZERO text/letters anywhere.

Produces 6 sprites:
  1. wl-f18-tree-scorched-snag-oak.png    (4x5 = 64x80px, type: "prop")
  2. wl-f18-prop-biolume-spore-cluster.png (3x3 = 48x48px, type: "prop")
  3. wl-f18-prop-burn-barrel-hobo-camp.png (4x3 = 64x48px, type: "prop")
  4. wl-f18-prop-rusted-vending-relic.png  (3x3 = 48x48px, type: "prop")
  5. wl-f18-prop-rad-sludge-drum-spill.png (4x2 = 64x32px, type: "prop")
  6. wl-f18-prop-brahmin-scrap-trough.png  (4x2 = 64x32px, type: "prop")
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

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "meta_f60.json"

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
                raise ValueError(f"Pure black detected in {name}: {h}")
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
    """Pixel-exact RGBA canvas with binary alpha and material-ramp helpers."""

    def __init__(self, w: int, h: int) -> None:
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

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx - 1)) + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.p(x, y, c)

    def ellipse_under(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx - 1)) + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.p_under(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [pt[1] for pt in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    self.px[y][x] = c

    def shadow_base(self, cx: float, cy: float, rx: float, ry: float) -> None:
        self.ellipse_under(cx + 1.0, cy + 1.0, rx + 1.5, ry + 1.0, C("asphalt", 1))
        self.ellipse_under(cx, cy, rx, ry, C("asphalt", 0))

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        img.putdata(flat)
        return img


# ===========================================================================
# 1. wl-f18-tree-scorched-snag-oak.png (4x5 = 64x80px, prop)
# ===========================================================================
def build_scorched_snag_oak() -> Image.Image:
    """Twisted dead fallout oak snag tree with charred grey-ash limbs,
    crow nest and glowing cyan-green rad-fungus shelf clusters at roots."""
    cv = Canvas(64, 80)

    # 1. Ground contact shadow & scorched fallout root mound
    cv.shadow_base(32, 71, 23, 6.5)
    cv.ellipse_under(20, 72, 11, 4.0, C("asphalt", 1))
    cv.ellipse_under(45, 72, 11, 4.0, C("asphalt", 1))

    for y in range(62, 77):
        for x in range(9, 55):
            dx = (x - 32.0) / 22.0
            dy = (y - 69.5) / 6.5
            d = dx * dx + dy * dy + (hnoise(x, y, 11) / 255.0 - 0.5) * 0.22
            if d <= 0.96:
                n = hnoise(x, y, 13)
                if d > 0.78:
                    cv.p(x, y, C("soil", 0))
                elif y < 67 and x < 34:
                    cv.p(x, y, C("soil", 3 if n > 140 else 2))
                else:
                    cv.p(x, y, C("soil", 2 if n > 160 else 1))

    # Cracked slate chunks & ash patches around roots
    for sx, sy, rx, ry in [(13, 69, 3.2, 1.8), (49, 70, 3.6, 2.0), (39, 75, 2.8, 1.5), (21, 75, 3.0, 1.6)]:
        cv.ellipse(sx, sy, rx, ry, C("stone", 0))
        cv.ellipse(sx, sy - 0.5, rx - 0.8, ry - 0.5, C("stone", 2))
        cv.p(int(sx - 1), int(sy - 1), C("stone", 4))

    # 2. Helper to sculpt organic furrowed charred-ash bark limbs
    def draw_limb(
        pts: list[tuple[float, float, float]],
        seed: int,
        char_tip: bool = True,
    ) -> None:
        steps = max(18, len(pts) * 14)
        samples: list[tuple[float, float, float]] = []
        for s in range(steps + 1):
            t = s / steps * (len(pts) - 1)
            idx = min(len(pts) - 2, int(t))
            lt = t - idx
            x0, y0, r0 = pts[idx]
            x1, y1, r1 = pts[idx + 1]
            samples.append((x0 + (x1 - x0) * lt, y0 + (y1 - y0) * lt, r0 + (r1 - r0) * lt))

        # Pass A: dark bark contour
        for sx, sy, sr in samples:
            cv.disc(sx, sy, sr + 0.95, C("darkwood", 0))

        # Pass B: directional 3/4 ash-bark & charred underside shading
        total = len(samples)
        for i, (sx, sy, sr) in enumerate(samples):
            prog = i / max(1, total - 1)
            ri = int(math.ceil(sr + 1))
            for oy in range(-ri, ri + 1):
                for ox in range(-ri, ri + 1):
                    px, py = int(round(sx)) + ox, int(round(sy)) + oy
                    dist = math.hypot(px - sx, py - sy)
                    if dist <= sr:
                        # Light from top-left (-0.65, -0.75)
                        nx = (px - sx) / max(0.8, sr)
                        ny = (py - sy) / max(0.8, sr)
                        lit = -0.62 * nx - 0.58 * ny
                        furrow = ((px + py * 2 + hnoise(px, py, seed) // 64) % 4 == 0)
                        if char_tip and prog > 0.78:
                            c = C("kuro", 2 if lit > 0.1 else 1)
                        elif lit > 0.36:
                            c = C("straw", 4 if not furrow else 3)
                        elif lit > 0.05:
                            c = C("cedar", 3 if not furrow else 1)
                        elif lit > -0.28:
                            c = C("wood", 2 if not furrow else 1)
                        else:
                            c = C("kuro", 1 if hnoise(px, py, seed + 5) > 90 else 0)
                        cv.p(px, py, c)

    # 3. Five gnarled buttress roots gripping the scorched mound
    draw_limb([(28, 57, 4.0), (22, 63, 3.0), (15, 67, 2.0), (10, 70, 1.1)], 21, False)
    draw_limb([(35, 57, 4.0), (42, 62, 3.1), (49, 67, 2.0), (54, 71, 1.1)], 22, False)
    draw_limb([(26, 60, 3.2), (21, 67, 2.3), (17, 73, 1.3)], 23, False)
    draw_limb([(31, 60, 3.6), (31, 67, 2.6), (33, 74, 1.4)], 24, False)
    draw_limb([(36, 60, 3.2), (41, 68, 2.3), (44, 74, 1.2)], 25, False)

    # 4. Main S-curved ancient trunk & primary dead snag limbs
    draw_limb(
        [(31.5, 61, 6.2), (30.0, 51, 5.5), (28.5, 41, 5.0), (30.5, 31, 4.3), (32.0, 22, 3.2)],
        30,
        False,
    )
    # Central-top towering lightning-split snag spire
    draw_limb([(31.5, 24, 3.1), (30.0, 15, 2.2), (28.0, 8, 1.4), (26.0, 4, 0.8)], 31, True)
    draw_limb([(32.5, 20, 2.3), (35.0, 12, 1.6), (37.5, 6, 0.9)], 32, True)
    draw_limb([(29.5, 13, 1.3), (24.0, 9, 0.8)], 33, True)

    # Sweeping upper-left crooked dead bough & staghorn forks
    draw_limb([(29.0, 34, 3.4), (21.0, 29, 2.6), (14.0, 23, 1.9), (8.0, 17, 1.2), (5.0, 12, 0.7)], 34, True)
    draw_limb([(19.0, 27, 1.8), (16.0, 18, 1.2), (14.0, 10, 0.7)], 35, True)
    draw_limb([(13.0, 22, 1.4), (8.0, 24, 0.9), (5.0, 26, 0.6)], 36, True)
    draw_limb([(23.0, 31, 1.5), (18.0, 35, 1.0), (13.0, 37, 0.7)], 37, True)

    # Lower-left snapped stub limb
    draw_limb([(28.5, 45, 2.4), (20.0, 43, 1.7), (14.0, 45, 1.1), (11.0, 43, 0.7)], 38, True)

    # Heavy right-reaching nest bough & 3-way fork
    draw_limb([(32.0, 33, 3.5), (40.0, 29, 2.8), (48.0, 26, 2.1), (55.0, 21, 1.3), (59.0, 15, 0.8)], 39, True)
    draw_limb([(43.0, 28, 1.9), (46.0, 20, 1.3), (50.0, 13, 0.8)], 40, True)
    draw_limb([(49.0, 26, 1.7), (55.0, 28, 1.1), (59.0, 26, 0.7)], 41, True)

    # Lower-right gnarled limb
    draw_limb([(32.5, 46, 2.5), (41.0, 44, 1.8), (48.0, 46, 1.2), (53.0, 43, 0.7)], 42, True)

    # 5. Trunk hollow cavity & vertical lightning heartwood split scar
    for y in range(32, 52):
        sx = 30 + (1 if y < 38 else 0)
        cv.p(sx, y, C("darkwood", 0))
        cv.p(sx + 1, y, C("floorwood", 3 if y % 3 else 2))
        if y % 4 == 0:
            cv.p(sx - 1, y, C("straw", 4))

    cv.ellipse(31, 58, 3.6, 5.2, C("wood", 1))
    cv.ellipse(31, 58.5, 2.5, 4.0, C("darkwood", 0))
    cv.p(30, 55, C("straw", 3))
    cv.p(31, 61, C("teal", 3))
    cv.p(32, 61, C("foliage", 5))

    # Hanging dry fallout moss wisps under limbs
    for mx, my, mh in [(11, 25, 5), (17, 30, 6), (22, 34, 4), (42, 31, 5), (54, 29, 5), (45, 46, 4)]:
        for dy in range(mh):
            cv.p(mx + (dy % 2 if dy > 2 else 0), my + dy, C("moss", 3 if dy == 0 else (2 if dy < mh - 1 else 1)))

    # 6. Woven Crow Nest in right bough fork (x=39..54, y=18..27) + perched crow & mutant eggs
    cv.ellipse(46.5, 23.5, 7.5, 4.2, C("darkwood", 0))
    for y in range(20, 28):
        for x in range(39, 55):
            dx = (x - 46.5) / 7.2
            dy = (y - 23.5) / 3.9
            if dx * dx + dy * dy <= 1.0:
                n = hnoise(x, y, 71)
                if y <= 22 and abs(x - 46.5) <= 4.8:
                    cv.p(x, y, C("darkwood", 1 if n > 140 else 0))
                else:
                    twig = (x * 3 + y * 5 + n // 40) % 4
                    if twig == 0:
                        cv.p(x, y, C("cedar", 4 if y < 24 else 3))
                    elif twig == 1:
                        cv.p(x, y, C("cha", 4 if x < 47 else 2))
                    elif twig == 2:
                        cv.p(x, y, C("wood", 3 if y < 25 else 1))
                    else:
                        cv.p(x, y, C("darkwood", 1))
    # Protruding twig ends & glinting scrap wire woven into nest
    for x0, y0, x1, y1, col in [
        (38, 22, 40, 23, C("cedar", 4)),
        (37, 25, 40, 25, C("wood", 3)),
        (53, 22, 56, 21, C("cedar", 3)),
        (53, 25, 56, 26, C("wood", 2)),
        (43, 25, 45, 26, C("steel", 5)),
        (49, 24, 51, 25, C("steel", 4)),
    ]:
        cv.line(x0, y0, x1, y1, col)

    # Two speckled cyan-ash mutant eggs in the 3/4 nest cup
    for ex, ey in [(46, 22), (49, 22)]:
        cv.rect(ex, ey - 1, ex + 1, ey, C("teal", 4))
        cv.p(ex, ey - 1, C("coolwhite", 4))
        cv.p(ex + 1, ey, C("teal", 2))

    # Perched dark fallout crow on left rim of nest (x=39..45, y=13..20)
    cv.poly([(40, 19), (41, 15), (44, 15), (45, 19), (42, 21)], C("kuro", 0))
    cv.rect(41, 16, 43, 19, C("kuro", 1))
    cv.p(42, 16, C("kawara", 3))
    cv.p(43, 17, C("kawara", 2))
    cv.rect(40, 13, 42, 15, C("kuro", 1))
    cv.p(40, 12, C("kuro", 2))
    cv.p(41, 13, C("kuro", 0))
    cv.p(40, 14, C("red", 4))  # glowing red mutant crow eye
    cv.p(38, 14, C("yellow", 3))  # sharp beak
    cv.p(39, 14, C("yellow", 4))
    cv.line(44, 19, 46, 21, C("kuro", 0))  # tail feathers

    # 7. Glowing Cyan-Green Rad-Fungus Bracket Shelf Clusters at roots & lower trunk
    def draw_rad_shelf(cx: int, cy: int, rx: int, ry: int, bright: bool = True) -> None:
        cv.ellipse(cx, cy + 1, rx + 1, ry + 1, C("foliage", 0))
        cv.ellipse(cx, cy + 1, rx, ry, C("foliage", 2))
        cv.ellipse(cx, cy, rx, max(1, ry - 1), C("foliage", 4 if bright else 3))
        cv.ellipse(cx - 1, cy - 1, max(1, rx - 1), max(1, ry - 1.4), C("teal", 4 if bright else 3))
        cv.p(cx - 1, cy - 1, C("foliage", 6 if bright else 5))
        if rx >= 3:
            cv.p(cx + 1, cy - 1, C("white", 6) if bright else C("teal", 5))

    # Left root cluster, right trunk-knee tiers, and lower foreground shelf
    for scx, scy, srx, sry, br in [
        (22, 60, 4, 2, True),
        (19, 63, 3, 2, True),
        (24, 64, 3, 2, False),
        (36, 53, 3, 2, True),
        (38, 56, 4, 2, True),
        (35, 59, 3, 2, False),
        (41, 61, 4, 2, True),
        (28, 67, 4, 2, True),
        (33, 69, 3, 2, True),
    ]:
        draw_rad_shelf(scx, scy, srx, sry, br)

    # Subtle cyan biolume bounce light on adjacent root bark & floating spore glints
    for bx, by in [(25, 58), (26, 59), (34, 54), (34, 57), (37, 63), (27, 65)]:
        cv.p(bx, by, C("teal", 2))
    for gx, gy in [(17, 57), (23, 55), (41, 50), (44, 57), (31, 64)]:
        cv.p(gx, gy, C("foliage", 6))

    return cv.to_image()


# ===========================================================================
# 2. wl-f18-prop-biolume-spore-cluster.png (3x3 = 48x48px, prop)
# ===========================================================================
def build_biolume_spore_cluster() -> Image.Image:
    """Mutant giant bioluminescent cyan-teal and emerald mushroom pod colony
    sprouting from cracked concrete and rusted barrel."""
    cv = Canvas(48, 48)

    # 1. Ground contact shadow
    cv.shadow_base(24, 39, 19.5, 6.2)

    # 2. Cracked 3/4 highway concrete slab base (x=4..43, y=29..44)
    slab_top = [(7, 30), (27, 28), (42, 32), (39, 40), (19, 42), (5, 37)]
    slab_front = [(5, 37), (19, 42), (39, 40), (42, 32), (42, 36), (39, 44), (19, 45), (5, 41)]
    cv.poly(slab_front, C("concrete", 0))
    cv.poly(slab_top, C("concrete", 0))

    # Sculpt 3/4 top concrete plane & front vertical fracture thickness
    for y in range(28, 46):
        for x in range(5, 43):
            if cv.get(x, y) != TRANSPARENT:
                n = hnoise(x, y, 101)
                if y >= 41 or (x >= 39 and y >= 35) or (x <= 7 and y >= 38):
                    cv.p(x, y, C("concrete", 0 if y >= 44 else (1 if n > 110 else 2)))
                else:
                    tone = 4 if (x + y < 48 and n > 150) else (3 if n > 95 else 2)
                    cv.p(x, y, C("concrete", tone))

    # Protruding rusted rebar rods from fractured concrete edges
    cv.line(3, 39, 6, 38, C("brick", 2))
    cv.p(3, 38, C("aka", 4))
    cv.line(41, 41, 45, 42, C("brick", 2))
    cv.p(44, 41, C("aka", 4))

    # Glowing mycelium fissure cracks across the concrete slab
    for x0, y0, x1, y1 in [(11, 35, 22, 37), (22, 37, 29, 41), (18, 32, 24, 38)]:
        cv.line(x0, y0, x1, y1, C("foliage", 1))
    for gx, gy in [(14, 36), (19, 37), (21, 36), (25, 39), (20, 34)]:
        cv.p(gx, gy, C("foliage", 5))

    # 3. Half-buried ruptured rusted steel hazard barrel on right (x=25..43, y=22..38)
    cv.ellipse(34, 31, 8.8, 6.2, C("brick", 0))
    for y in range(24, 38):
        for x in range(26, 43):
            dx = (x - 34.0) / 8.5
            dy = (y - 31.0) / 5.8
            if dx * dx + dy * dy <= 1.0:
                n = hnoise(x, y, 109)
                rib = (x in (30, 37))
                if rib:
                    cv.p(x, y, C("steel", 3 if y < 30 else 1))
                elif y < 28:
                    cv.p(x, y, C("aka", 4 if n > 130 else 3))
                elif y < 33:
                    cv.p(x, y, C("brick", 3 if n > 120 else 2))
                else:
                    cv.p(x, y, C("brick", 1 if n > 100 else 0))
    # Jagged torn metal barrel opening & seeping glowing sludge
    cv.ellipse(33, 26, 5.5, 3.0, C("steel", 0))
    cv.ellipse(33, 26, 4.3, 2.1, C("foliage", 2))
    for px, py in [(29, 24), (33, 23), (37, 24), (39, 27)]:
        cv.p(px, py, C("steel", 4))
    for sx, sy in [(32, 28), (33, 29), (33, 30), (34, 31), (34, 32), (35, 33)]:
        cv.p(sx, sy, C("foliage", 5 if sy % 2 == 0 else 4))

    # 4. Mushroom stalks & creeping glowing mycelium tendrils
    def draw_stalk(pts: list[tuple[float, float, float]]) -> None:
        for i in range(16):
            t = i / 15.0 * (len(pts) - 1)
            idx = min(len(pts) - 2, int(t))
            lt = t - idx
            sx = pts[idx][0] + (pts[idx + 1][0] - pts[idx][0]) * lt
            sy = pts[idx][1] + (pts[idx + 1][1] - pts[idx][1]) * lt
            sr = pts[idx][2] + (pts[idx + 1][2] - pts[idx][2]) * lt
            cv.disc(sx, sy, sr + 0.9, C("foliage", 0))
        for i in range(16):
            t = i / 15.0 * (len(pts) - 1)
            idx = min(len(pts) - 2, int(t))
            lt = t - idx
            sx = pts[idx][0] + (pts[idx + 1][0] - pts[idx][0]) * lt
            sy = pts[idx][1] + (pts[idx + 1][1] - pts[idx][1]) * lt
            sr = pts[idx][2] + (pts[idx + 1][2] - pts[idx][2]) * lt
            ri = int(math.ceil(sr + 1))
            for oy in range(-ri, ri + 1):
                for ox in range(-ri, ri + 1):
                    px, py = int(round(sx)) + ox, int(round(sy)) + oy
                    if math.hypot(px - sx, py - sy) <= sr:
                        nx = (px - sx) / max(0.8, sr)
                        if nx < -0.25:
                            cv.p(px, py, C("teal", 5))
                        elif nx < 0.25:
                            cv.p(px, py, C("moss", 4))
                        else:
                            cv.p(px, py, C("teal", 2))

    # Hero central stalk + left twin stalks
    draw_stalk([(21.5, 35, 3.0), (20.0, 28, 2.4), (19.5, 21, 2.2), (20.0, 16, 2.5)])
    draw_stalk([(13.0, 35, 1.9), (11.5, 30, 1.5), (11.0, 25, 1.5)])
    draw_stalk([(16.0, 37, 1.4), (15.0, 33, 1.2)])

    # 5. Hero Giant 3/4 Bioluminescent Cyan-Teal Canopy Cap (x=8..31, y=4..20)
    cv.ellipse(19.5, 13.5, 11.2, 6.8, C("foliage", 0))
    # Pleated glowing gill underside visible along front-bottom arc
    for y in range(15, 20):
        for x in range(10, 30):
            dx = (x - 19.5) / 10.2
            dy = (y - 15.5) / 4.2
            if dx * dx + dy * dy <= 1.0:
                gill = (x % 2 == 0)
                cv.p(x, y, C("green", 3 if gill else 1))

    # Lush 3/4 domed cap top with concentric bioluminescence & raised glowing warts
    for y in range(5, 18):
        for x in range(9, 31):
            dx = (x - 19.5) / 10.4
            dy = (y - 11.8) / 6.0
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                lit = -0.5 * dx - 0.65 * dy + (1.0 - r2) * 0.45
                if r2 > 0.84:
                    cv.p(x, y, C("foliage", 2 if y < 13 else 1))
                elif lit > 0.52:
                    cv.p(x, y, C("teal", 5))
                elif lit > 0.25:
                    cv.p(x, y, C("foliage", 5))
                elif lit > 0.0:
                    cv.p(x, y, C("foliage", 4))
                else:
                    cv.p(x, y, C("foliage", 3))
    # Raised glowing spore warts on hero cap
    for wx, wy, big in [(15, 8, True), (20, 7, True), (24, 9, False), (13, 12, False), (19, 11, True), (26, 13, False), (16, 14, False)]:
        if big:
            cv.rect(wx, wy, wx + 1, wy + 1, C("teal", 5))
            cv.p(wx, wy, C("white", 6))
        else:
            cv.p(wx, wy, C("foliage", 6))
            cv.p(wx + 1, wy, C("teal", 4))

    # 6. Bulbous Emerald Spore-Pod Mushroom erupting out of the Rusted Barrel (x=27..42, y=11..25)
    cv.ellipse(34.5, 18.5, 7.2, 6.8, C("green", 0))
    for y in range(12, 25):
        for x in range(28, 42):
            dx = (x - 34.5) / 6.4
            dy = (y - 18.5) / 5.9
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                lit = -0.5 * dx - 0.55 * dy + (1.0 - r2) * 0.4
                if lit > 0.48:
                    cv.p(x, y, C("green", 5))
                elif lit > 0.20:
                    cv.p(x, y, C("green", 4))
                elif lit > -0.08:
                    cv.p(x, y, C("green", 3))
                else:
                    cv.p(x, y, C("green", 2 if y < 22 else 1))
    # Apical crater pore at top of pod with glowing rim
    cv.ellipse(34.5, 14.5, 3.2, 1.8, C("green", 5))
    cv.ellipse(34.5, 14.5, 2.0, 1.0, C("foliage", 0))
    cv.p(33, 14, C("white", 6))
    for wx, wy in [(30, 17), (38, 17), (32, 20), (37, 21)]:
        cv.p(wx, wy, C("foliage", 6))

    # 7. Left Twin Cyan Toadstool Caps & Foreground Juvenile Spore Bulbs
    def draw_small_cap(cx: float, cy: float, rx: float, ry: float) -> None:
        cv.ellipse(cx, cy, rx + 0.9, ry + 0.9, C("foliage", 0))
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    lit = -0.5 * dx - 0.6 * dy
                    cv.p(x, y, C("teal", 5 if lit > 0.25 else (4 if lit > -0.1 else 2)))
        cv.p(int(cx - 1), int(cy - 1), C("white", 6))

    draw_small_cap(11.0, 23.5, 5.2, 3.2)
    draw_small_cap(15.0, 30.5, 3.6, 2.3)

    # Foreground glowing mini-bulbs along slab crack
    for bx, by in [(24, 36), (27, 37), (29, 35)]:
        cv.disc(bx, by, 2.2, C("foliage", 0))
        cv.disc(bx, by, 1.4, C("foliage", 5))
        cv.p(bx, by - 1, C("white", 6))

    # Floating biolume spore motes drifting above the pods
    for sx, sy, c in [
        (34, 9, C("white", 6)),
        (36, 7, C("green", 5)),
        (32, 6, C("foliage", 6)),
        (38, 10, C("teal", 5)),
        (13, 5, C("teal", 5)),
        (26, 4, C("foliage", 6)),
        (8, 17, C("teal", 4)),
        (42, 14, C("green", 4)),
    ]:
        cv.p(sx, sy, c)

    return cv.to_image()


# ===========================================================================
# 3. wl-f18-prop-burn-barrel-hobo-camp.png (4x3 = 64x48px, prop)
# ===========================================================================
def build_burn_barrel_hobo_camp() -> Image.Image:
    """Perforated rusted oil-drum fire barrel blazing warm embers surrounded by
    car-seat sofa, milk crate stool and tin coffee pot."""
    cv = Canvas(64, 48)

    # 1. Ground contact shadows & ash-dusted tarmac camp circle
    cv.shadow_base(16, 31, 13.0, 5.5)
    cv.shadow_base(34, 38, 11.5, 5.0)
    cv.shadow_base(51, 34, 8.5, 4.2)
    cv.shadow_base(22, 40, 6.5, 3.2)

    for y in range(28, 45):
        for x in range(6, 58):
            dx = (x - 33.0) / 25.0
            dy = (y - 36.5) / 7.8
            if dx * dx + dy * dy <= 0.92:
                n = hnoise(x, y, 201)
                dist_fire = math.hypot(x - 34.5, y - 38.0)
                if dist_fire < 9.5:
                    cv.p_under(x, y, C("cha", 2 if n > 130 else 1))
                else:
                    cv.p_under(x, y, C("asphalt", 2 if n > 145 else 1))

    # 2. Back-Left Salvaged Pre-War Car-Seat Sofa on Cinderblocks (x=3..27, y=11..35)
    # Two cinderblock supports under front/side corners
    for bx, by in [(5, 29), (20, 30)]:
        cv.rect(bx, by, bx + 5, by + 4, C("concrete", 0))
        cv.rect(bx + 1, by + 1, bx + 4, by + 3, C("concrete", 2))
        cv.p(bx + 2, by + 2, C("ink", 0))
        cv.p(bx + 4, by + 2, C("ink", 0))

    # Sofa outer contour (angled 3/4 bench facing slightly SE toward the fire)
    cv.poly([(4, 24), (6, 12), (24, 13), (27, 24), (26, 31), (5, 30)], C("brick", 0))

    # Tufted leather backrest: top roll (3/4 visible top) + vertical pleated cushions
    for y in range(13, 23):
        for x in range(6, 25):
            pleat = ((x - 6) % 4 == 0)
            fire_warm = x >= 20
            if y <= 15:
                cv.p(x, y, C("cha", 5 if fire_warm else 4) if not pleat else C("brick", 2))
            elif y <= 19:
                cv.p(x, y, C("rooftile", 4 if not pleat else 2) if not fire_warm else C("aka", 5 if not pleat else 3))
            else:
                cv.p(x, y, C("brick", 2 if not pleat else 1))

    # Deep 3/4 seat cushion top plane (y=22..27) + front apron (y=28..30)
    for y in range(22, 28):
        for x in range(6, 26):
            pleat = ((x - 6) % 4 == 0)
            fire_warm = x >= 19
            if fire_warm:
                cv.p(x, y, C("aka", 6 if y < 25 else 5) if not pleat else C("aka", 3))
            else:
                cv.p(x, y, C("cha", 5 if y < 25 else 4) if not pleat else C("brick", 2))
    for x in range(6, 26):
        cv.p(x, 28, C("brick", 2 if x < 19 else 3))
        cv.p(x, 29, C("brick", 1))

    # Left & right side bolsters + torn foam patch & silver duct-tape repair
    cv.rect(4, 19, 6, 28, C("brick", 1))
    cv.vline(5, 19, 25, C("rooftile", 3))
    cv.rect(24, 19, 26, 29, C("aka", 4))
    cv.vline(26, 20, 29, C("aka", 6))  # warm fire rim-light on right armrest
    # Torn upholstery exposing yellow foam & steel coil spring + duct tape strip
    cv.rect(10, 23, 13, 25, C("yellow", 3))
    cv.p(11, 24, C("yellow", 4))
    cv.p(12, 24, C("steel", 4))
    cv.line(16, 16, 19, 18, C("steel", 5))
    cv.line(16, 17, 19, 19, C("steel", 3))

    # 3. Right Upside-Down Cobalt Milk Crate Stool + Enamel Mug (x=45..59, y=17..37)
    # 3/4 top grid plane (y=22..26), front face (y=27..36), right shaded side (x=56..58)
    cv.poly([(46, 25), (49, 22), (58, 22), (58, 34), (55, 37), (46, 37)], C("navy", 0))
    # 3/4 top grid surface
    for y in range(23, 26):
        for x in range(47 + (25 - y), 58):
            grid = ((x + y) % 2 == 0)
            cv.p(x, y, C("blue", 4 if grid else 2))
    cv.hline(46, 55, 26, C("blue", 4))
    cv.vline(46, 26, 36, C("aka", 5))  # warm orange firelight catching left edge of crate!
    # Front lattice wall (x=47..54, y=27..36)
    for y in range(27, 36):
        for x in range(47, 55):
            if y == 28 and 49 <= x <= 52:
                cv.p(x, y, C("ink", 0))  # hand-grip cutout
            elif (x + y) % 2 == 0 or y in (27, 36):
                cv.p(x, y, C("blue", 3 if x < 50 else 2))
            else:
                cv.p(x, y, C("navy", 1))
    # Right shaded lattice side (x=55..57, y=24..36)
    for y in range(24, 36):
        for x in range(55, 58):
            cv.p(x, y, C("blue", 1 if (x + y) % 2 == 0 else 0))

    # Tin ration can & spoon resting on the milk crate top
    cv.rect(51, 18, 54, 23, C("steel", 1))
    cv.rect(52, 19, 53, 22, C("steel", 4))
    cv.hline(52, 53, 20, C("red", 3))
    cv.hline(51, 54, 18, C("steel", 5))
    cv.p(55, 17, C("steel", 5))

    # 4. Center Perforated Rusted Oil-Drum Burn Barrel & Blazing Fire (x=27..42, y=3..41)
    # Cylindrical drum body (x=28..41, y=18..40)
    cv.ellipse(34.5, 39.0, 6.8, 2.5, C("brick", 0))
    cv.rect(28, 19, 41, 39, C("brick", 0))
    for y in range(20, 40):
        rib = y in (25, 32)
        for x in range(29, 41):
            nx = (x - 34.5) / 6.0
            n = hnoise(x, y, 211)
            if rib:
                cv.p(x, y, C("steel", 3 if nx < 0 else 1))
            elif y <= 21:
                cv.p(x, y, C("kuro", 2 if nx < 0 else 1))
            elif nx < -0.35:
                cv.p(x, y, C("aka", 3 if n > 120 else 2))
            elif nx < 0.25:
                cv.p(x, y, C("brick", 3 if n > 110 else 2))
            else:
                cv.p(x, y, C("brick", 1 if n > 90 else 0))

    # Glowing perforated air-draft holes in 3 staggered rows!
    for hx, hy in [
        (30, 23), (33, 24), (36, 23), (39, 24),
        (31, 28), (34, 29), (38, 28),
        (30, 35), (33, 36), (36, 35), (39, 36),
    ]:
        cv.rect(hx, hy, hx + 1, hy + 1, C("red", 4))
        cv.p(hx, hy, C("yellow", 5) if hy < 30 else C("aka", 6))

    # 3/4 Open Top Rim Ellipse (y=17..21) + glowing coal bed & rebar grill bars
    cv.ellipse(34.5, 19.0, 6.8, 2.4, C("kuro", 0))
    cv.ellipse(34.5, 19.0, 5.5, 1.6, C("red", 4))
    cv.ellipse(34.5, 19.2, 4.2, 1.1, C("aka", 7))
    # Rebar grate across right half of drum rim
    cv.line(35, 17, 40, 20, C("steel", 2))
    cv.line(37, 17, 41, 19, C("steel", 3))

    # Multi-layered blazing campfire tongues & embers rising from drum mouth (y=3..19)
    flame_outer = [(29, 19), (29, 13), (31, 9), (33, 11), (35, 4), (37, 9), (39, 7), (40, 14), (40, 19)]
    flame_mid = [(30, 19), (31, 13), (33, 12), (35, 7), (37, 11), (39, 13), (39, 19)]
    flame_core = [(32, 19), (33, 14), (35, 10), (37, 14), (38, 19)]
    cv.poly(flame_outer, C("red", 3))
    for x, y in [(30, 12), (34, 6), (38, 9), (39, 12)]:
        cv.p(x, y, C("red", 4))
    cv.poly(flame_mid, C("aka", 6))
    cv.poly(flame_core, C("yellow", 5))
    cv.rect(34, 15, 36, 18, C("white", 6))
    # Floating rising ember sparks
    for sx, sy, c in [(28, 9, C("red", 4)), (32, 5, C("aka", 6)), (36, 2, C("yellow", 4)), (40, 5, C("red", 5)), (42, 10, C("aka", 5))]:
        cv.p(sx, sy, c)

    # 5. Foreground Hearth Stone, Tin Coffee Pot with Steam & Firewood Sticks (x=17..45, y=32..45)
    # Flat concrete hearth slab (x=17..26, y=36..43)
    cv.poly([(18, 37), (25, 36), (26, 40), (25, 43), (17, 42)], C("concrete", 0))
    cv.poly([(18, 37), (25, 36), (25, 40), (18, 40)], C("concrete", 3))

    # Classic tall spouted blue-enamel / tin camp coffee pot (x=19..25, y=29..39)
    cv.rect(20, 31, 24, 39, C("navy", 0))
    cv.rect(21, 32, 23, 38, C("blue", 3))
    cv.vline(23, 32, 37, C("aka", 5))  # firelight reflection on pot side!
    cv.vline(21, 32, 37, C("blue", 5))
    cv.hline(20, 24, 38, C("kuro", 1))  # soot-blackened pot bottom
    # Conical lid & finial knob + handle (left) + spout (right)
    cv.hline(20, 24, 31, C("steel", 5))
    cv.hline(21, 23, 30, C("blue", 4))
    cv.p(22, 29, C("steel", 6))
    cv.p(19, 33, C("navy", 0))
    cv.p(18, 34, C("steel", 3))
    cv.p(18, 35, C("steel", 2))
    cv.p(19, 36, C("navy", 0))
    cv.p(25, 33, C("blue", 4))
    cv.p(26, 32, C("steel", 5))
    # Curling steam wisps above coffee pot
    cv.p(25, 29, C("white", 4))
    cv.p(24, 27, C("white", 5))
    cv.p(25, 25, C("white", 3))

    # Stacked dry scrap firewood sticks in front of barrel (x=31..44, y=41..45)
    cv.line(31, 43, 41, 41, C("wood", 0))
    cv.line(31, 42, 41, 40, C("cedar", 3))
    cv.line(34, 41, 44, 44, C("wood", 0))
    cv.line(34, 40, 44, 43, C("wood", 4))
    cv.p(31, 42, C("aka", 5))

    return cv.to_image()


# ===========================================================================
# 4. wl-f18-prop-rusted-vending-relic.png (3x3 = 48x48px, prop)
# ===========================================================================
def build_rusted_vending_relic() -> Image.Image:
    """Tilted pre-war steel soda/snack machine overgrown with dry vines,
    cracked glass front and spilled bottles (bottle silhouette icon only, zero letters)."""
    cv = Canvas(48, 48)

    # 1. Ground contact shadow & cracked sidewalk concrete pad
    cv.shadow_base(24, 39, 17.5, 5.8)

    pad_top = [(6, 35), (38, 34), (43, 39), (40, 44), (7, 44), (4, 39)]
    cv.poly(pad_top, C("pavement", 0))
    for y in range(35, 44):
        for x in range(5, 42):
            if cv.get(x, y) != TRANSPARENT:
                n = hnoise(x, y, 301)
                if y >= 42:
                    cv.p(x, y, C("pavement", 1 if n > 110 else 0))
                else:
                    cv.p(x, y, C("pavement", 3 if n > 140 else 2))
    cv.line(14, 36, 21, 43, C("asphalt", 0))
    cv.line(31, 36, 36, 42, C("asphalt", 0))

    # Rubble stone wedge propping left base corner (causing a subtle 1px rightward tilt)
    cv.rect(7, 35, 12, 38, C("stone", 0))
    cv.rect(8, 35, 11, 37, C("stone", 3))
    cv.p(9, 35, C("stone", 5))

    # 2. Tilted 3/4 Pre-War Steel Vending Machine Cabinet (x=9..39, y=4..39)
    # Helper tilt offset: shifts y down by +1 on right half (x >= 24) for subtle tilted stance
    def ty(x: int, y: int) -> int:
        return y + (1 if x >= 24 else 0)

    # Outer cabinet silhouette in dark oxidized steel/crimson contour
    for y in range(5, 38):
        for x in range(9, 40):
            yy = ty(x, y)
            if y == 5 and 12 <= x <= 35:
                cv.p(x, yy, C("red", 0))
            elif 6 <= y <= 11 and (10 <= x <= 38):
                cv.p(x, yy, C("red", 0))
            elif 12 <= y <= 37 and (9 <= x <= 39):
                cv.p(x, yy, C("brick", 0 if x < 35 else 0))

    # Generous 3/4 Top Roof Deck (y=6..11, x=11..37) — weathered red & cream two-tone steel
    for y in range(6, 12):
        for x in range(11, 38):
            yy = ty(x, y)
            n = hnoise(x, y, 309)
            if x >= 34:
                cv.p(x, yy, C("red", 2))
            elif y <= 7:
                cv.p(x, yy, C("red", 4 if n > 100 else 3))
            elif 15 <= x <= 28 and 8 <= y <= 10:
                # Sun-bleached cream roof insert with rust spots
                cv.p(x, yy, C("cha", 3) if n > 210 else C("cream", 4 if y == 8 else 3))
            else:
                cv.p(x, yy, C("brick", 3) if n > 195 else C("red", 3))
    # Roof cooling louver slot
    for x in range(18, 26, 2):
        cv.p(x, ty(x, 9), C("steel", 1))

    # Front Cabinet Frame (x=10..34, y=12..36) & 3/4 Right Side Wall (x=35..38, y=8..36)
    for y in range(12, 37):
        for x in range(10, 35):
            yy = ty(x, y)
            n = hnoise(x, y, 313)
            rust = n > 205
            if x in (10, 34) or y in (12, 18, 36):
                cv.p(x, yy, C("cha", 2) if rust else C("red", 2 if x < 28 else 1))
            else:
                cv.p(x, yy, C("red", 3 if not rust else 1))

    # Shaded 3/4 Right Side Wall with stamped steel seam & lower cooling vents
    for y in range(8, 37):
        for x in range(35, 39):
            yy = ty(x, y)
            n = hnoise(x, y, 317)
            if 28 <= y <= 34 and x in (36, 37) and y % 2 == 0:
                cv.p(x, yy, C("kuro", 0))
            elif n > 190:
                cv.p(x, yy, C("brick", 2))
            else:
                cv.p(x, yy, C("red", 1 if x < 38 else 0))

    # 3. Backlit Graphic Header Panel (x=11..33, y=13..17) — BOTTLE SILHOUETTE ICON ONLY (ZERO TEXT!)
    for y in range(13, 18):
        for x in range(11, 34):
            yy = ty(x, y)
            if x >= 28 and (x + y) % 2 == 0:
                cv.p(x, yy, C("pavement", 2))  # cracked burned-out right bulb zone
            else:
                cv.p(x, yy, C("cream", 5 if y in (14, 15) and x < 26 else 3))
    # Horizontal Bottle Silhouette Icon centered in header (cap + slim neck + curvy body, ZERO letters)
    # Cap at x=16, neck x=17..19, shoulder x=20, body x=21..26, waist x=24, base x=27
    for bx in range(20, 28):
        half_h = 1 if bx != 24 else 0
        for by in range(15 - half_h, 15 + half_h + 1):
            cv.p(bx, ty(bx, by), C("red", 3 if by == 15 else 2))
    cv.hline(17, 19, ty(18, 15), C("red", 3))
    cv.p(16, ty(16, 15), C("steel", 2))  # bottlecap tip
    cv.hline(21, 23, ty(22, 14), C("red", 5))  # glossy highlight on bottle silhouette

    # 4. Left Cracked Glass Display Window & Surviving Bottles/Snacks Inside (x=11..26, y=19..32)
    for y in range(19, 33):
        for x in range(11, 27):
            cv.p(x, ty(x, y), C("glass", 0 if y < 26 else 1))
    # Three interior wire shelves (bottom one collapsed diagonally!)
    for sx in range(12, 26):
        cv.p(sx, ty(sx, 23), C("steel", 3))
        cv.p(sx, ty(sx, 27), C("steel", 3))
        cv.p(sx, ty(sx, 30 + (1 if sx > 19 else 0)), C("steel", 2))

    # Colorful tiny bottles & snack packs inside showcase
    for bx, by, col_a, col_b in [
        (13, 21, C("teal", 5), C("teal", 3)),
        (16, 21, C("teal", 4), C("teal", 2)),
        (22, 21, C("red", 4), C("red", 2)),
        (14, 25, C("cha", 6), C("cha", 4)),
        (18, 25, C("green", 4), C("green", 2)),
        (23, 25, C("blue", 4), C("blue", 2)),
        (13, 28, C("red", 4), C("red", 2)),
        (21, 29, C("teal", 5), C("teal", 3)),
    ]:
        cv.p(bx, ty(bx, by), col_a)
        cv.p(bx, ty(bx, by + 1), col_b)

    # Shattered glass reflection & dark central smash hole + spiderweb cracks
    for x, y in [(12, 20), (13, 20), (12, 21), (24, 30), (25, 31)]:
        cv.p(x, ty(x, y), C("glass", 5))
    cv.rect(17, 25, 20, 28, C("ink", 0))  # jagged broken hole in glass
    for x0, y0, x1, y1 in [(17, 25, 12, 20), (20, 25, 25, 20), (17, 28, 12, 32), (20, 28, 25, 31)]:
        cv.line(x0, ty(x0, y0), x1, ty(x1, y1), C("coolwhite", 4))

    # 5. Right Brushed-Steel Control Strip (coin slot + color buttons, zero digits) & Delivery Chute
    for y in range(19, 33):
        for x in range(28, 34):
            cv.p(x, ty(x, y), C("steel", 3 if x < 31 else 2))
    cv.vline(29, ty(29, 20), ty(29, 21), C("ink", 0))  # coin slot
    cv.p(31, ty(31, 21), C("steel", 5))  # coin return lever
    for idx, bcol in enumerate([C("teal", 5), C("red", 4), C("yellow", 4), C("green", 4)]):
        cv.p(30, ty(30, 24 + idx * 2), bcol)
        cv.p(31, ty(31, 24 + idx * 2), C("steel", 1))

    # Jammed-open bottom delivery chute (x=12..26, y=33..35)
    for y in range(33, 36):
        for x in range(12, 27):
            cv.p(x, ty(x, y), C("ink", 0) if y >= 34 else C("steel", 2))
    cv.p(19, ty(19, 35), C("teal", 5))  # glowing bottle jammed in chute

    # 6. Overgrown Dry Thorny Wasteland Vines climbing roof, side & front corner
    vine_paths = [
        [(39, 36), (38, 29), (37, 22), (36, 14), (33, 9), (26, 7), (19, 7), (13, 10), (10, 16), (11, 22)],
        [(36, 15), (32, 13), (27, 12), (24, 15)],
        [(19, 7), (22, 11), (20, 15)],
    ]
    for path in vine_paths:
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            cv.line(x0, y0, x1, y1, C("wood", 1))
            cv.p((x0 + x1) // 2, (y0 + y1) // 2 - 1, C("straw", 3))
    # Desiccated dry olive-grey leaves along vines
    for lx, ly in [(34, 8), (29, 6), (23, 7), (16, 8), (11, 13), (38, 24), (37, 18), (26, 12), (10, 19)]:
        cv.p(lx, ly, C("moss", 2))
        cv.p(lx + 1, ly - 1, C("midori", 4))

    # 7. Spilled Glowing Cyan & Crimson Soda Bottles scattered across cracked pavement
    for bx, by, c1, c2, horiz in [
        (15, 40, C("teal", 5), C("teal", 2), True),
        (21, 42, C("red", 4), C("red", 2), True),
        (27, 39, C("teal", 5), C("foliage", 3), False),
        (33, 41, C("teal", 4), C("teal", 2), True),
        (38, 39, C("red", 4), C("brick", 2), True),
    ]:
        if horiz:
            cv.rect(bx, by, bx + 2, by + 1, c2)
            cv.p(bx + 1, by, c1)
            cv.p(bx, by, C("white", 6))
            cv.p(bx + 3, by, C("steel", 4))
        else:
            cv.rect(bx, by, bx + 1, by + 2, c2)
            cv.p(bx, by + 1, c1)
            cv.p(bx, by, C("steel", 4))

    return cv.to_image()


# ===========================================================================
# 5. wl-f18-prop-rad-sludge-drum-spill.png (4x2 = 64x32px, prop)
# ===========================================================================
def build_rad_sludge_drum_spill() -> Image.Image:
    """Toppled yellow/gunmetal biohazard drums leaking glowing cyan-green
    radioactive puddle on cracked asphalt."""
    cv = Canvas(64, 32)

    # 1. Cracked Asphalt Apron & Contact Shadows (x=3..61, y=14..30)
    cv.shadow_base(22, 23, 18.0, 5.8)
    cv.shadow_base(43, 24, 16.5, 5.2)

    apron = [(6, 17), (36, 15), (59, 19), (61, 25), (49, 30), (14, 29), (3, 24)]
    cv.poly(apron, C("asphalt", 0))
    for y in range(15, 30):
        for x in range(4, 61):
            if cv.get(x, y) != TRANSPARENT:
                n = hnoise(x, y, 401)
                if y >= 28:
                    cv.p(x, y, C("asphalt", 0))
                elif n > 180:
                    cv.p(x, y, C("asphalt", 3))
                elif n > 95:
                    cv.p(x, y, C("asphalt", 2))
                else:
                    cv.p(x, y, C("asphalt", 1))
    # Jagged tarmac cracks & loose asphalt chunks
    cv.line(8, 22, 18, 26, C("ink", 0))
    cv.line(18, 26, 25, 28, C("ink", 0))
    cv.rect(7, 25, 9, 26, C("stone", 2))
    cv.rect(19, 27, 21, 28, C("stone", 3))

    # 2. Back-Left Upright Gunmetal- & Hazard-Striped Drum (x=5..18, y=2..23)
    cv.ellipse(11.5, 21.5, 6.5, 2.2, C("steel", 0))
    cv.rect(5, 5, 18, 21, C("steel", 0))
    for y in range(6, 22):
        rib = y in (10, 16)
        band = 11 <= y <= 15
        for x in range(6, 18):
            nx = (x - 11.5) / 6.0
            n = hnoise(x, y, 409)
            if rib:
                cv.p(x, y, C("steel", 4 if nx < 0 else 2))
            elif band:
                if n > 205:
                    cv.p(x, y, C("brick", 2))
                else:
                    cv.p(x, y, C("yellow", 4 if nx < -0.2 else (3 if nx < 0.3 else 2)))
            else:
                if n > 200:
                    cv.p(x, y, C("brick", 2))
                else:
                    cv.p(x, y, C("steel", 4 if nx < -0.25 else (3 if nx < 0.25 else 1)))

    # Geometric 3-dot trefoil hazard mark on yellow band (ZERO letters)
    cv.p(10, 12, C("kuro", 0))
    cv.p(12, 12, C("kuro", 0))
    cv.p(11, 14, C("kuro", 0))

    # 3/4 Elliptical Top Lid of Upright Drum (y=2..7) with bungs & green corrosion seep
    cv.ellipse(11.5, 5.0, 6.5, 2.5, C("steel", 0))
    cv.ellipse(11.5, 5.0, 5.5, 1.8, C("steel", 4))
    cv.ellipse(11.0, 4.8, 3.8, 1.1, C("steel", 5))
    cv.rect(8, 4, 9, 5, C("kuro", 1))
    cv.p(14, 5, C("steel", 2))
    cv.vline(13, 6, 14, C("foliage", 4))
    cv.p(13, 15, C("foliage", 5))

    # 3. Center-Left Tilted Corroded Hazard-Yellow Drum (x=16..30, y=5..24)
    cv.poly([(16, 22), (18, 7), (30, 9), (28, 24)], C("cha", 0))
    for y in range(8, 24):
        for x in range(17, 30):
            if cv.get(x, y) == C("cha", 0) and 18 <= x <= 28 and 8 <= y <= 23:
                nx = (x - 23.0) / 5.5
                rib = y in (13, 18)
                n = hnoise(x, y, 419)
                if rib:
                    cv.p(x, y, C("brick", 3 if nx < 0 else 1))
                elif n > 185:
                    cv.p(x, y, C("aka", 3 if nx < 0 else 2))
                elif nx < -0.2:
                    cv.p(x, y, C("cha", 7))
                elif nx < 0.25:
                    cv.p(x, y, C("cha", 6))
                else:
                    cv.p(x, y, C("cha", 4))
    # Tilted 3/4 lid ellipse
    cv.ellipse(24.0, 8.0, 6.0, 2.3, C("brick", 0))
    cv.ellipse(24.0, 8.0, 4.8, 1.5, C("cha", 6))
    cv.p(22, 8, C("steel", 1))
    cv.p(26, 8, C("brick", 3))

    # 4. Center-Right Toppled Horizontal Ruptured Biohazard Drum (x=25..47, y=10..23)
    cv.ellipse(27.5, 16.5, 2.8, 5.8, C("steel", 0))
    cv.rect(27, 11, 44, 22, C("steel", 0))
    for y in range(12, 22):
        ny = (y - 16.5) / 5.2
        for x in range(27, 44):
            rib = x in (32, 38)
            yellow_mid = 33 <= x <= 37
            n = hnoise(x, y, 431)
            if rib:
                cv.p(x, y, C("steel", 5 if ny < -0.2 else (3 if ny < 0.3 else 1)))
            elif yellow_mid:
                if n > 195:
                    cv.p(x, y, C("aka", 3))
                else:
                    cv.p(x, y, C("yellow", 5 if ny < -0.25 else (4 if ny < 0.25 else 2)))
            else:
                if n > 190:
                    cv.p(x, y, C("brick", 3 if ny < 0 else 1))
                else:
                    cv.p(x, y, C("kuro", 5 if ny < -0.3 else (3 if ny < 0.2 else 1)))

    # 3-dot trefoil on horizontal yellow band
    cv.p(35, 14, C("kuro", 0))
    cv.p(34, 16, C("kuro", 0))
    cv.p(36, 16, C("kuro", 0))

    # Open 3/4 Circular Front-Right Drum Head & Gushing Radioactive Stream (x=41..47, y=11..22)
    cv.ellipse(44.0, 16.5, 3.0, 5.6, C("steel", 0))
    cv.ellipse(44.0, 16.5, 2.2, 4.6, C("steel", 3))
    cv.ellipse(44.2, 16.8, 1.5, 3.6, C("ink", 0))
    # Thick glowing waterfall stream pouring out of ruptured lower bung/mouth
    for y in range(16, 24):
        cv.hline(43, 46 + (y - 16) // 3, y, C("foliage", 5 if y % 2 == 0 else 4))
        cv.p(44, y, C("teal", 5))
    cv.p(45, 18, C("white", 6))

    # 5. Multi-lobed Glowing Cyan-Green Radioactive Puddle & Bubbles (x=24..60, y=19..29)
    lobes = [
        (45.0, 24.5, 13.5, 4.2),
        (33.0, 25.5, 8.5, 3.2),
        (53.5, 23.5, 6.5, 2.8),
        (41.0, 27.0, 8.0, 2.5),
    ]
    for cx, cy, rx, ry in lobes:
        cv.ellipse(cx, cy, rx + 1.0, ry + 0.8, C("foliage", 0))
    for cx, cy, rx, ry in lobes:
        cv.ellipse(cx, cy, rx, ry, C("foliage", 2))
    for cx, cy, rx, ry in lobes:
        cv.ellipse(cx, cy - 0.3, rx * 0.82, ry * 0.76, C("foliage", 4))
    for cx, cy, rx, ry in lobes:
        cv.ellipse(cx - 0.4, cy - 0.4, rx * 0.58, ry * 0.52, C("teal", 5))
    cv.ellipse(45.0, 24.0, 5.2, 1.5, C("foliage", 6))

    # Spherical toxic gas bubbles, white-hot biolume glints & popped steel bung cap
    for bx, by in [(31, 25), (38, 24), (44, 23), (49, 25), (55, 23), (42, 27)]:
        cv.rect(bx, by, bx + 1, by + 1, C("foliage", 5))
        cv.p(bx, by, C("white", 6))
    # Tiny bleached bone scrap half-dissolved in left edge of puddle
    cv.line(34, 26, 37, 25, C("coolwhite", 4))
    cv.p(34, 25, C("white", 5))
    cv.p(37, 26, C("coolwhite", 3))
    # Popped steel bung cap lying on asphalt at far right
    cv.rect(57, 26, 59, 27, C("steel", 1))
    cv.p(58, 26, C("steel", 5))

    return cv.to_image()


# ===========================================================================
# 6. wl-f18-prop-brahmin-scrap-trough.png (4x2 = 64x32px, prop)
# ===========================================================================
def build_brahmin_scrap_trough() -> Image.Image:
    """Cut bathtub livestock feed-and-water trough welded on cinderblocks
    with mutant gourd fodder and rope hitch post."""
    cv = Canvas(64, 32)

    # 1. Ranch trampled earth pad, scattered dry straw & contact shadows
    cv.shadow_base(9, 26, 6.0, 2.8)
    cv.shadow_base(36, 25, 21.0, 5.2)
    cv.shadow_base(56, 25, 6.0, 2.8)

    for y in range(21, 30):
        for x in range(5, 60):
            dx = (x - 33.5) / 27.5
            dy = (y - 25.5) / 4.5
            if dx * dx + dy * dy <= 0.92:
                n = hnoise(x, y, 501)
                cv.p_under(x, y, C("soil", 2 if n > 140 else 1))

    # Scattered golden-ash fodder straw wisps on the ground
    for x0, y0, x1, y1 in [(13, 27, 17, 28), (29, 28, 34, 29), (44, 28, 49, 27), (51, 29, 55, 28)]:
        cv.line(x0, y0, x1, y1, C("yellow", 3))

    # 2. Left Timber & Scrap-Pipe Rope Hitch Post (x=4..16, y=2..27)
    # Stone wedge & rusted steel collar at post base
    cv.rect(5, 23, 12, 27, C("stone", 0))
    cv.rect(6, 24, 11, 26, C("stone", 3))
    cv.rect(6, 19, 11, 24, C("steel", 0))
    cv.rect(7, 20, 10, 23, C("steel", 3))
    cv.p(7, 21, C("brick", 3))

    # Vertical weathered timber post (x=7..10, y=3..20) with 3/4 bevel top cap
    cv.rect(6, 3, 11, 20, C("wood", 0))
    for y in range(4, 20):
        cv.p(7, y, C("cedar", 4 if y % 3 else 3))
        cv.p(8, y, C("wood", 4))
        cv.p(9, y, C("wood", 2))
        cv.p(10, y, C("wood", 1))
    cv.rect(7, 3, 10, 4, C("cedar", 5))
    # Horizontal iron hitch bar & ring + coiled braided hemp rope
    cv.rect(4, 8, 6, 10, C("steel", 2))
    cv.p(4, 8, C("steel", 5))
    cv.rect(4, 10, 6, 12, C("steel", 4))
    cv.p(5, 11, C("ink", 0))
    for ry in (7, 9, 11):
        cv.hline(6, 11, ry, C("cha", 6))
        cv.p(7, ry, C("yellow", 4))
        cv.p(10, ry, C("cha", 4))
    # Trailing tether rope catenary looping from post to trough bracket
    for rx, ry in [(11, 11), (12, 13), (13, 15), (14, 16), (15, 16), (16, 15), (17, 13)]:
        cv.p(rx, ry, C("cha", 6 if rx % 2 == 0 else 4))
        cv.p(rx, ry + 1, C("wood", 0))

    # 3. Welded Cinderblock Plinths cradling the Bathtub Trough (x=18..53, y=20..28)
    for bx in (19, 44):
        cv.rect(bx, 20, bx + 9, 28, C("concrete", 0))
        cv.rect(bx + 1, 21, bx + 8, 23, C("concrete", 3))
        cv.rect(bx + 1, 24, bx + 8, 27, C("concrete", 2))
        # Distinct hollow cinderblock cells on front face!
        cv.rect(bx + 2, 25, bx + 3, 26, C("ink", 0))
        cv.rect(bx + 6, 25, bx + 7, 26, C("ink", 0))
        # Welded rusted angle-iron cradle bracket gripping tub bottom
        cv.rect(bx + 2, 19, bx + 7, 21, C("brick", 1))
        cv.hline(bx + 3, bx + 6, 20, C("aka", 4))

    # 4. Salvaged Cut Cast-Iron Porcelain Bathtub Livestock Trough (x=16..55, y=7..24)
    # Rounded cast-iron bathtub belly & front wall (y=12..24)
    for y in range(12, 25):
        inset = 0 if y <= 17 else (1 if y <= 20 else (2 if y <= 22 else 4))
        x0, x1 = 16 + inset, 55 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 24:
                cv.p(x, y, C("steel", 0))
            else:
                ny = (y - 12) / 11.0
                n = hnoise(x, y, 513)
                # Welded corrugated scrap-steel repair patch across center-left belly
                if 26 <= x <= 39 and 16 <= y <= 22:
                    if x in (26, 39) or y in (16, 22):
                        cv.p(x, y, C("steel", 1))
                    elif x % 2 == 0:
                        cv.p(x, y, C("steel", 4 if y < 20 else 3))
                    else:
                        cv.p(x, y, C("brick", 2) if n > 180 else C("steel", 2))
                elif n > 190 or y >= 22:
                    cv.p(x, y, C("brick", 2 if ny < 0.6 else 1))
                elif ny < 0.35:
                    cv.p(x, y, C("cream", 5 if x < 42 else 4))
                elif ny < 0.7:
                    cv.p(x, y, C("cream", 3))
                else:
                    cv.p(x, y, C("coolwhite", 1))
    # Bright weld rivets on patch plate
    for rx, ry in [(27, 17), (38, 17), (27, 21), (38, 21)]:
        cv.p(rx, ry, C("aka", 6))

    # Generous 3/4 Rolled Porcelain Tub Rim & Divided Interior (y=7..15, x=16..55)
    cv.ellipse(35.5, 11.5, 19.8, 4.6, C("steel", 0))
    cv.ellipse(35.5, 11.5, 18.8, 3.8, C("cream", 5))
    cv.ellipse(35.5, 11.2, 18.2, 3.2, C("cream", 6))
    # Chipped dark enamel spots along rolled porcelain rim
    for cx, cy in [(21, 9), (29, 14), (43, 8), (50, 13)]:
        cv.p(cx, cy, C("brick", 1))

    # Interior basin divided at x=35..36 by welded steel baffle plate
    for y in range(9, 15):
        for x in range(19, 53):
            dx = (x - 35.5) / 16.8
            dy = (y - 11.5) / 2.7
            if dx * dx + dy * dy <= 1.0:
                if 35 <= x <= 36:
                    cv.p(x, y, C("steel", 3 if y < 12 else 1))
                elif x < 35:
                    # Left Basin: shimmering brackish drinking water!
                    ripple = ((x + y * 2) % 5 == 0)
                    cv.p(x, y, C("coolwhite", 5) if ripple and y == 11 else C("teal", 3 if y > 10 else 2))
                else:
                    # Right Basin: golden-ash chopped hay & grain mash base
                    cv.p(x, y, C("cha", 5 if (x + y) % 2 == 0 else 4))

    # Welded center divider flange protruding slightly above rim + old brass faucet on left end
    cv.rect(35, 7, 36, 15, C("steel", 1))
    cv.vline(35, 8, 14, C("steel", 4))
    cv.rect(17, 8, 19, 10, C("cha", 5))
    cv.p(18, 7, C("cha", 7))
    cv.p(20, 10, C("teal", 5))  # water droplet under faucet

    # 5. Mutant Wasteland Gourds / Striped Melons heaped in Right Fodder Side & Ground Bucket
    def draw_gourd(cx: int, cy: int, rx: int, ry: int, kind: str) -> None:
        cv.ellipse(cx, cy, rx + 0.8, ry + 0.8, C("green" if kind == "melon" else "brick", 0))
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / max(1.0, rx)) ** 2 + ((y - cy) / max(1.0, ry)) ** 2 <= 1.0:
                    stripe = (x - cx) % 2 == 0
                    if kind == "melon":
                        cv.p(x, y, C("foliage", 5 if y < cy else 4) if stripe else C("green", 2))
                    else:
                        cv.p(x, y, C("aka", 6 if y < cy else 5) if stripe else C("cha", 4))
        cv.p(cx, cy - ry, C("straw", 4))

    draw_gourd(41, 10, 3, 2, "melon")
    draw_gourd(46, 9, 3, 2, "amber")
    draw_gourd(50, 11, 2, 2, "melon")
    draw_gourd(44, 12, 2, 1, "amber")

    # Galvanized steel feed bucket & extra mutant gourd resting beside right cinderblock (x=54..61, y=18..27)
    cv.poly([(54, 19), (60, 19), (59, 26), (55, 26)], C("steel", 0))
    cv.rect(55, 20, 59, 25, C("steel", 3))
    cv.vline(56, 20, 25, C("steel", 5))
    cv.ellipse(57.0, 19.0, 3.0, 1.2, C("steel", 5))
    cv.ellipse(57.0, 19.0, 2.0, 0.7, C("cha", 5))
    draw_gourd(52, 25, 2, 2, "amber")

    return cv.to_image()


# ===========================================================================
# Metadata & CLI Runner
# ===========================================================================
METADATA_F60: list[dict[str, object]] = [
    {
        "id": "wl-f18-tree-scorched-snag-oak",
        "name": "방사능 버섯과 까마귀 둥지가 얹힌 그을린 고사 참나무",
        "type": "prop",
        "w": 4,
        "h": 5,
        "tags": [
            "wasteland-ruins",
            "prop",
            "tree",
            "snag",
            "oak",
            "crow-nest",
            "rad-fungus",
            "mutant-flora",
        ],
        "description": "벼락과 열폭풍에 잿빛으로 뒤틀려 말라죽은 거대 참나무 가지 사이에 변이 까마귀 둥지가 틀어져 있고 뿌리 밑동마다 청록빛 방사능 말굽버섯 군락이 발광하는 황무지 고사목",
    },
    {
        "id": "wl-f18-prop-biolume-spore-cluster",
        "name": "갈라진 콘크리트와 녹슨 드럼통의 발광 변이 포자버섯 군락",
        "type": "prop",
        "w": 3,
        "h": 3,
        "tags": [
            "wasteland-ruins",
            "prop",
            "mutant-flora",
            "mushroom",
            "bioluminescent",
            "spores",
            "barrel",
        ],
        "description": "균사체 균열이 번진 깨진 도로 콘크리트와 파열된 녹슨 철제 드럼통을 뚫고 청록·에메랄드빛 거대 발광 버섯갓과 포자 주머니가 솟아올라 형광 포자를 뿜는 변이 균류 군락",
    },
    {
        "id": "wl-f18-prop-burn-barrel-hobo-camp",
        "name": "타공 드럼통 모닥불과 폐차 시트 소파 노숙 야영지",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": [
            "wasteland-ruins",
            "prop",
            "burn-barrel",
            "camp",
            "campfire",
            "car-seat",
            "salvage",
        ],
        "description": "구멍 뚫린 녹슨 드럼통 화로에서 따뜻한 불꽃과 불티가 타오르고 블록 위에 얹은 낡은 폐차 가죽시트 소파, 뒤집은 플라스틱 우유상자 스툴, 김이 피어오르는 양철 커피포트가 둘러선 황무지 야영지",
    },
    {
        "id": "wl-f18-prop-rusted-vending-relic",
        "name": "마른 덩굴이 감긴 기울어진 구시대 탄산음료 자판기 유물",
        "type": "prop",
        "w": 3,
        "h": 3,
        "tags": [
            "wasteland-ruins",
            "prop",
            "vending-machine",
            "pre-war",
            "relic",
            "salvage",
            "vines",
        ],
        "description": "병 실루엣 아이콘만 남은 바랜 적백 철제 외함에 마른 가시덩굴이 뒤엉키고 깨진 전면 유리창과 배출구 밖으로 형광 탄산병들이 쏟아져 나온 기울어진 구시대 자판기",
    },
    {
        "id": "wl-f18-prop-rad-sludge-drum-spill",
        "name": "청록 방사능 폐액이 유출된 전도된 생물재해 드럼통 더미",
        "type": "prop",
        "w": 4,
        "h": 2,
        "tags": [
            "wasteland-ruins",
            "prop",
            "biohazard",
            "rad-sludge",
            "drums",
            "toxic",
            "hazard",
        ],
        "description": "갈라진 아스팔트 위에 쓰러진 황색·건메탈 방사능 드럼통 파열구에서 기포가 끓어오르는 형광 청록빛 독성 슬러지 웅덩이가 흘러나온 위험 구역 소품",
    },
    {
        "id": "wl-f18-prop-brahmin-scrap-trough",
        "name": "반절 주물 욕조 가축 여물·물 구유와 밧줄 말뚝",
        "type": "prop",
        "w": 4,
        "h": 2,
        "tags": [
            "wasteland-ruins",
            "prop",
            "trough",
            "brahmin",
            "ranch",
            "bathtub",
            "salvage",
        ],
        "description": "시멘트 블록 위에 용접해 얹고 철판 칸막이로 물칸과 여물칸을 나눈 구시대 법랑 주물 욕조 구유에 줄무늬 변이 호박 사료가 가득 담기고 옆에 밧줄 매듭 말뚝이 선 황무지 목장 구유",
    },
]

BUILDERS: list[tuple[str, Callable[[], Image.Image], tuple[int, int]]] = [
    ("wl-f18-tree-scorched-snag-oak.png", build_scorched_snag_oak, (64, 80)),
    ("wl-f18-prop-biolume-spore-cluster.png", build_biolume_spore_cluster, (48, 48)),
    ("wl-f18-prop-burn-barrel-hobo-camp.png", build_burn_barrel_hobo_camp, (64, 48)),
    ("wl-f18-prop-rusted-vending-relic.png", build_rusted_vending_relic, (48, 48)),
    ("wl-f18-prop-rad-sludge-drum-spill.png", build_rad_sludge_drum_spill, (64, 32)),
    ("wl-f18-prop-brahmin-scrap-trough.png", build_brahmin_scrap_trough, (64, 32)),
]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_PIECES_DIR)
    ap.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    ap.add_argument("--preview-4x-dir", type=Path, default=None)
    args = ap.parse_args(argv)

    allowed = load_palette(PALETTE_PATH)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f60_wl_props_b_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            img = builder()
            if img.size != expected_size:
                raise AssertionError(f"{filename}: got {img.size}, expected {expected_size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:44s} {rep.width:3d}x{rep.height:<3d} "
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
                all_ok = False
            else:
                staged.append(stage_path)

        if not all_ok:
            return 1

        for sp in staged:
            dest = out_dir / sp.name
            shutil.copy2(sp, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                    im4.save(args.preview_4x_dir / sp.name, format="PNG")

    meta_out = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(json.dumps(METADATA_F60, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[META] Wrote {len(METADATA_F60)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
