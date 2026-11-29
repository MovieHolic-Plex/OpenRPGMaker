#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator:
Fallen Star (beodeul_city P2 remake) — Wave 2: Nature, Riverside Mill & Harbor Craft (6 sprites)

Sprites produced into tiledata/ogv2-fallen-p2/pieces/:
  1. fs-p2-bd-deep-forest-path-stump.png          (16x16)
  2. fs-p2-bd-deep-forest-path-campfire.png       (16x16)
  3. fs-p2-bd-swamp-stilt-snag.png                (48x64)
  4. fs-p2-bd-riverside-mill-waterwheel.png       (48x64)
  5. fs-p2-bd-riverside-mill-wheat-stooks-a.png   (32x32)
  6. fs-p2-bd-sea-cave-fish-net.png               (16x16)
"""

import json
import math
import os
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "ogv2-fallen-p2" / "pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette():
    with open(PALETTE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]):
        self.w = w
        self.h = h
        self.ramps = ramps
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r = self.ramps[ramp]
        idx = max(0, min(len(r) - 1, idx))
        return r[idx]

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)


# =============================================================================
# 1. fs-p2-bd-deep-forest-path-stump.png (16x16)
# =============================================================================
def gen_stump(ramps) -> Image.Image:
    cv = Canvas(16, 16, ramps)
    c = cv.c

    # Grounding shadow under flared roots (opaque dark earth/bark tones)
    for x, y in [
        (2, 13), (3, 13), (4, 14), (5, 14), (6, 14), (7, 13), (8, 13),
        (9, 14), (10, 14), (11, 14), (12, 13), (13, 13), (14, 13),
    ]:
        cv.set(x, y, c("darkwood", 0))

    # Trunk body & 4 flared buttress roots (y=5..13)
    # Row spans for bark silhouette
    row_spans = {
        5: (3, 12),
        6: (3, 12),
        7: (3, 12),
        8: (3, 12),
        9: (2, 13),
        10: (2, 13),
        11: (1, 14),
        12: (1, 14),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            # Cylindrical NW -> SE bark lighting + vertical ridge modulation
            rel = (x - x0) / max(1, (x1 - x0))
            ridge = ((x * 3 + (y // 2)) % 3) - 1
            if x == x0:
                col = c("wood", 1) if y < 10 else c("darkwood", 1)
            elif x == x1:
                col = c("darkwood", 0)
            elif rel < 0.32:
                col = c("cedar", 4 if ridge > 0 else 3)
            elif rel < 0.58:
                col = c("wood", 4 if ridge >= 0 else 2)
            elif rel < 0.80:
                col = c("wood", 2 if ridge >= 0 else 1)
            else:
                col = c("darkwood", 2 if ridge > 0 else 1)
            cv.set(x, y, col)

    # Carve organic notches between front roots at y=12..13 and shape root claws
    # Clear transparent corners at extreme lower outer edges and root arches
    cv.set(1, 11, None)
    cv.set(14, 11, None)
    cv.set(7, 12, c("darkwood", 0))
    cv.set(8, 12, c("darkwood", 0))
    # Root tips at y=13: left claw (1..2), front-left claw (4..6), front-right claw (9..11), right claw (13..14)
    cv.set(1, 12, c("wood", 1))
    cv.set(2, 12, c("cedar", 3))
    cv.set(2, 13, c("darkwood", 1))
    cv.set(4, 13, c("wood", 3))
    cv.set(5, 13, c("cedar", 3))
    cv.set(6, 13, c("wood", 1))
    cv.set(9, 13, c("wood", 2))
    cv.set(10, 13, c("wood", 3))
    cv.set(11, 13, c("darkwood", 1))
    cv.set(13, 12, c("wood", 1))
    cv.set(13, 13, c("darkwood", 0))
    # Deep vertical bark furrows
    for y in range(7, 12):
        cv.set(6, y, c("wood", 1) if y < 10 else c("darkwood", 1))
        cv.set(9, y, c("darkwood", 1))
    # Sunlit bark highlights on front-left & center-left ribs
    for x, y in [(4, 8), (4, 9), (5, 10), (5, 11), (7, 8), (7, 9), (8, 10)]:
        cv.set(x, y, c("cedar", 4))

    # 3/4 Oval Cut-Wood Top (y=2..7, x=3..12)
    # Outer bark collar around oval
    top_bark = {
        2: (5, 10),
        3: (4, 11),
        4: (3, 12),
        5: (3, 12),
        6: (4, 11),
        7: (5, 10),
    }
    for y, (x0, x1) in top_bark.items():
        for x in range(x0, x1 + 1):
            if y == 2:
                cv.set(x, y, c("wood", 2) if x < 9 else c("wood", 1))
            elif y == 7:
                cv.set(x, y, c("wood", 1) if x > 7 else c("wood", 2))
            elif x == x0:
                cv.set(x, y, c("wood", 2))
            elif x == x1:
                cv.set(x, y, c("darkwood", 1))

    # Cut wood face interior (x=4..11, y=3..6) with concentric woodgrain rings
    cut_rows = {
        3: (5, 10),
        4: (4, 11),
        5: (4, 11),
        6: (5, 10),
    }
    for y, (x0, x1) in cut_rows.items():
        for x in range(x0, x1 + 1):
            # Distance from center (7.5, 4.5) scaled for 3/4 oval
            dx = (x - 7.5) / 3.6
            dy = (y - 4.5) / 1.9
            d = math.sqrt(dx * dx + dy * dy)
            nw_bias = -0.12 if (x <= 7 and y <= 4) else (0.10 if (x >= 9 and y >= 5) else 0.0)
            if d < 0.32:
                # Dark heartwood pith
                col = c("cedar", 2)
            elif d < 0.58:
                # Inner growth ring (golden-tan)
                col = c("cream", 4) if nw_bias < 0 else c("straw", 4)
            elif d < 0.82:
                # Darker annual grain ring
                col = c("cedar", 4) if x <= 8 else c("cedar", 3)
            else:
                # Outer pale sapwood ring
                col = c("cream", 5) if (x <= 8 and y <= 4) else c("cream", 4)
            cv.set(x, y, col)

    # Crisp radial split notch on right edge of cut top
    cv.set(10, 5, c("wood", 2))
    cv.set(9, 5, c("cedar", 2))

    # Lush Green Moss Patch on NW/left bark shoulder & root (x=2..6, y=5..10)
    moss_pixels = [
        (3, 5, c("moss", 4)), (4, 5, c("foliage", 5)),
        (2, 6, c("moss", 2)), (3, 6, c("foliage", 5)), (4, 6, c("moss", 4)), (5, 6, c("foliage", 3)),
        (2, 7, c("foliage", 3)), (3, 7, c("moss", 4)), (4, 7, c("foliage", 4)), (5, 7, c("moss", 2)),
        (3, 8, c("foliage", 3)), (4, 8, c("moss", 3)),
        (2, 10, c("moss", 3)), (3, 10, c("foliage", 4)), (3, 11, c("moss", 2)),
    ]
    for x, y, col in moss_pixels:
        cv.set(x, y, col)

    # 1 Tiny Red-Cap Mushroom nestled on right root (x=11..14, y=9..12)
    cv.set(12, 9, c("red", 4))
    cv.set(13, 9, c("red", 3))
    cv.set(11, 10, c("red", 3))
    cv.set(12, 10, c("cream", 6))  # tiny white cap spot!
    cv.set(13, 10, c("red", 2))
    cv.set(14, 10, c("red", 1))
    cv.set(12, 11, c("cream", 5))  # plump mushroom stem
    cv.set(13, 11, c("cream", 3))
    cv.set(12, 12, c("wood", 1))

    return cv.img


# =============================================================================
# 2. fs-p2-bd-deep-forest-path-campfire.png (16x16)
# =============================================================================
def gen_campfire(ramps) -> Image.Image:
    cv = Canvas(16, 16, ramps)
    c = cv.c

    # 1) Solid dark ash & charcoal pit base (ZERO accidental transparent holes inside ring!)
    cv.disc(7.5, 10.5, 6.2, 3.8, c("darkwood", 0))
    cv.disc(7.5, 10.3, 5.0, 2.9, c("ink", 0))
    cv.disc(7.5, 10.2, 3.8, 2.1, c("asphalt", 1))

    #Helper to draw a rounded 3/4 fieldstone cobble
    def draw_stone(sx: int, sy: int, sw: int, sh: int, warm_inner: str = ""):
        for dy in range(sh):
            for dx in range(sw):
                if sw >= 3 and sh >= 3 and dx in (0, sw - 1) and dy in (0, sh - 1):
                    if dy == sh - 1:
                        cv.set(sx + dx, sy + dy, c("ink", 0))
                    continue
                px, py = sx + dx, sy + dy
                if dy == sh - 1 or dx == sw - 1:
                    col = c("pavement", 0) if dy == sh - 1 else c("stone", 1)
                elif dx == 0 and dy == 0:
                    col = c("stone", 5)
                elif dy == 0:
                    col = c("stone", 4)
                elif dx == 0:
                    col = c("pavement", 3)
                else:
                    col = c("stone", 3)
                cv.set(px, py, col)
        # Warm firelight rim on inner-facing edge
        if warm_inner == "top":
            cv.set(sx + sw // 2, sy, c("rooftile", 4))
        elif warm_inner == "right":
            cv.set(sx + sw - 1, sy + 1, c("stone", 4))
        elif warm_inner == "left":
            cv.set(sx, sy + 1, c("rooftile", 4))

    # Back ring stones (y=6..9)
    draw_stone(3, 6, 3, 3)
    draw_stone(6, 6, 4, 2)
    draw_stone(10, 6, 3, 3)

    # Left & right ring stones (y=8..12)
    draw_stone(1, 8, 3, 3, "right")
    draw_stone(12, 8, 3, 3, "left")
    draw_stone(1, 10, 3, 3, "right")
    draw_stone(12, 10, 3, 3, "left")

    # Crossed oak firewood logs inside pit (diagonal X)
    # Log A: top-left (4,8) -> bottom-right (11,12)
    log_a = [(4, 8), (5, 8), (5, 9), (6, 9), (9, 10), (10, 11), (11, 11)]
    for lx, ly in log_a:
        cv.set(lx, ly, c("wood", 4))
        cv.set(lx, ly + 1, c("darkwood", 2))
    # Log B: top-right (11,8) -> bottom-left (4,12)
    log_b = [(11, 8), (10, 8), (10, 9), (9, 9), (6, 10), (5, 11), (4, 11)]
    for lx, ly in log_b:
        cv.set(lx, ly, c("cedar", 3))
        cv.set(lx, ly + 1, c("darkwood", 1))
    # Cut oak log ends poking out toward front-left & front-right
    cv.set(4, 11, c("cedar", 5))
    cv.set(11, 11, c("cedar", 4))

    # Glowing red-orange ember coals in the center bed
    embers = [
        (6, 10, c("red", 3)), (7, 10, c("orange", 4)), (8, 10, c("red", 4)), (9, 10, c("red", 2)),
        (6, 11, c("red", 2)), (7, 11, c("orange", 3)), (8, 11, c("yellow", 4)), (9, 11, c("red", 3)),
    ]
    for ex, ey, ecol in embers:
        cv.set(ex, ey, ecol)

    # Front ring stones overlapping bottom of pit (y=11..14) + ground shadow y=15
    draw_stone(2, 11, 4, 3, "top")
    draw_stone(6, 12, 4, 3, "top")
    draw_stone(10, 11, 4, 3, "top")
    # Crisp dark crevices separating front stones & grounding shadow
    for x in (5, 9):
        cv.set(x, 13, c("ink", 0))
    for x in range(3, 13):
        if cv.get(x, 14)[3] == 0 and cv.get(x, 13)[3] == 255:
            cv.set(x, 14, c("ink", 0))
    for x in range(6, 10):
        cv.set(x, 14, c("pavement", 0))
        cv.set(x, 15, c("ink", 0))

    # Lively layered golden-orange campfire flame (y=1..10, x=4..11)
    flame = [
        # Floating spark & peak tongue (y=1..2)
        (7, 1, c("orange", 3)), (10, 1, c("orange", 4)),
        (7, 2, c("orange", 4)), (8, 2, c("red", 3)),
        # Upper tongues (y=3..4)
        (6, 3, c("orange", 3)), (7, 3, c("yellow", 4)), (8, 3, c("orange", 4)), (10, 3, c("red", 3)),
        (5, 4, c("red", 3)), (6, 4, c("orange", 4)), (7, 4, c("yellow", 5)), (8, 4, c("yellow", 3)),
        (9, 4, c("orange", 3)), (10, 4, c("orange", 4)),
        # Mid roaring body (y=5..7)
        (5, 5, c("orange", 3)), (6, 5, c("yellow", 4)), (7, 5, c("cream", 6)), (8, 5, c("yellow", 4)),
        (9, 5, c("orange", 4)), (10, 5, c("red", 3)),
        (4, 6, c("red", 3)), (5, 6, c("orange", 4)), (6, 6, c("yellow", 5)), (7, 6, c("cream", 6)),
        (8, 6, c("yellow", 5)), (9, 6, c("yellow", 3)), (10, 6, c("orange", 3)), (11, 6, c("red", 2)),
        (4, 7, c("red", 2)), (5, 7, c("orange", 3)), (6, 7, c("yellow", 4)), (7, 7, c("cream", 6)),
        (8, 7, c("cream", 6)), (9, 7, c("yellow", 4)), (10, 7, c("orange", 4)), (11, 7, c("red", 3)),
        # Base licking logs (y=8..9)
        (5, 8, c("red", 3)), (6, 8, c("orange", 4)), (7, 8, c("yellow", 5)), (8, 8, c("cream", 6)),
        (9, 8, c("yellow", 4)), (10, 8, c("red", 3)),
        (6, 9, c("red", 3)), (7, 9, c("orange", 4)), (8, 9, c("yellow", 4)), (9, 9, c("orange", 3)),
    ]
    for fx, fy, fcol in flame:
        cv.set(fx, fy, fcol)

    return cv.img


# =============================================================================
# 3. fs-p2-bd-swamp-stilt-snag.png (48x64)
# =============================================================================
def gen_swamp_snag(ramps) -> Image.Image:
    cv = Canvas(48, 64, ramps)
    c = cv.c

    # Murky swamp water & peat shadow pool at base of stilt roots (opaque!)
    cv.disc(24, 58, 18.5, 4.2, c("teal", 0))
    cv.disc(24, 58, 15.0, 3.2, c("ink", 0))
    # Subtle swamp water ripple gleams around stilt root toes
    for rx, ry, rcol in [
        (9, 58, c("teal", 2)), (10, 58, c("teal", 3)), (11, 58, c("teal", 1)),
        (19, 61, c("teal", 2)), (20, 61, c("teal", 3)), (21, 61, c("teal", 1)),
        (31, 60, c("teal", 2)), (32, 60, c("teal", 3)),
        (38, 57, c("teal", 2)), (39, 57, c("teal", 1)),
    ]:
        cv.set(rx, ry, rcol)

    # Helper: draw tapered gnarled limb along polyline [(x, y, radius), ...]
    # Stores material mask first so bark ridges & cylindrical shading look seamless
    limb_rad: dict[tuple[int, int], tuple[float, float, float]] = {}

    def add_tube(pts: list[tuple[float, float, float]]):
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
            # Normal vector for cylindrical NW lighting
            dx, dy = x1 - x0, y1 - y0
            ln = max(0.001, math.hypot(dx, dy))
            nx, ny = -dy / ln, dx / ln
            # Orient normal toward NW (-0.7, -0.7)
            if nx * (-0.7) + ny * (-0.7) < 0:
                nx, ny = -nx, -ny
            for s in range(steps + 1):
                t = s / steps
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                cr = r0 + (r1 - r0) * t
                ir = int(math.ceil(cr + 1))
                for py in range(int(cy) - ir, int(cy) + ir + 1):
                    for px in range(int(cx) - ir, int(cx) + ir + 1):
                        if 0 <= px < 48 and 0 <= py < 64:
                            d = math.hypot(px - cx, py - cy)
                            if d <= cr:
                                # Cross-axis position (-1 = SE shadow, +1 = NW lit)
                                light = ((px - cx) * nx + (py - cy) * ny) / max(0.6, cr)
                                edge = d / max(0.6, cr)
                                prev = limb_rad.get((px, py))
                                if prev is None or cr > prev[0]:
                                    limb_rad[(px, py)] = (cr, light, edge)

    # Main gnarled S-twisted trunk (y=20..51)
    add_tube([
        (24.0, 50.0, 7.6),
        (22.5, 43.0, 6.8),
        (21.2, 36.0, 6.4),
        (22.5, 29.0, 6.0),
        (24.0, 23.0, 5.0),
    ])

    # 5 Splayed Stilt / Buttress Roots arching into swamp base (y=46..61)
    # Far-left buttress root
    add_tube([(19.0, 46.0, 3.6), (13.0, 50.0, 2.8), (8.5, 54.0, 2.1), (6.0, 57.0, 1.3)])
    # Front-left stilt arch root
    add_tube([(21.0, 48.0, 3.8), (17.5, 53.0, 2.9), (15.0, 58.0, 2.2), (13.5, 60.0, 1.4)])
    # Center-front gnarled anchor root
    add_tube([(24.0, 49.0, 3.6), (23.5, 55.0, 2.8), (24.5, 60.0, 2.0), (25.5, 61.0, 1.3)])
    # Front-right stilt arch root
    add_tube([(27.0, 48.0, 3.8), (30.5, 53.0, 2.9), (33.5, 58.0, 2.2), (35.0, 60.0, 1.3)])
    # Far-right buttress root
    add_tube([(28.5, 45.0, 3.4), (35.0, 49.0, 2.6), (40.0, 53.0, 1.9), (42.5, 56.0, 1.2)])

    # Dramatic Crooked Bare Limbs filling 48x64 canvas naturally
    # 1) Great upper-left sweeping bough + forks
    add_tube([
        (21.5, 26.0, 4.0),
        (15.5, 21.0, 3.1),
        (10.0, 15.0, 2.3),
        (6.5, 9.5, 1.6),
        (4.0, 5.0, 0.9),
    ])
    add_tube([(14.5, 20.0, 2.1), (15.5, 13.0, 1.5), (14.0, 7.0, 1.0), (12.0, 3.0, 0.7)])
    add_tube([(9.5, 15.0, 1.5), (5.0, 15.5, 1.0), (2.5, 13.5, 0.7)])

    # 2) Lower-left crooked dead snag arm
    add_tube([(18.5, 36.0, 2.6), (12.0, 33.0, 1.9), (7.5, 29.5, 1.3), (4.5, 26.5, 0.8)])
    add_tube([(11.5, 33.0, 1.3), (9.0, 36.5, 0.9)])

    # 3) Center lightning-shattered spire crown
    add_tube([(24.0, 23.0, 3.8), (23.0, 15.5, 2.7), (22.0, 9.0, 1.7), (21.0, 4.0, 0.9)])
    add_tube([(23.5, 14.5, 1.9), (26.5, 9.5, 1.2), (28.0, 6.0, 0.8)])

    # 4) Great upper-right twisted bough + claw forks
    add_tube([
        (26.0, 25.5, 3.9),
        (32.5, 20.5, 3.0),
        (38.0, 15.0, 2.2),
        (41.5, 10.0, 1.5),
        (44.0, 5.5, 0.9),
    ])
    add_tube([(33.0, 20.5, 2.2), (39.0, 23.0, 1.6), (43.0, 26.5, 1.1), (45.0, 30.0, 0.8)])
    add_tube([(37.5, 15.0, 1.5), (35.5, 9.5, 1.0), (36.5, 5.5, 0.7)])

    # 5) Mid-right broken snag branch
    add_tube([(27.0, 35.0, 2.4), (33.5, 33.5, 1.7), (38.0, 35.5, 1.1), (41.0, 38.5, 0.8)])

    # Shade bark across all trunk/root/limb pixels with weathered grey-brown deadwood ridges
    for (px, py), (cr, light, edge) in limb_rad.items():
        # Twisted diagonal bark ridge wave
        twist = math.sin((px * 0.85) + (py * 0.32)) + 0.5 * math.cos((px * 0.4) - (py * 0.55))
        if edge > 0.86:
            # Material-colored bark outline (no #000000!)
            col = c("stone", 1) if light > 0.25 else (c("darkwood", 1) if light > -0.2 else c("darkwood", 0))
        elif py < 11 and light > 0.15:
            # Sun-bleached bone-pale splintered deadwood tips at crown
            col = c("cream", 4) if light > 0.45 else c("stone", 5)
        elif light > 0.42:
            col = c("stone", 5) if twist > 0.2 else c("soil", 4)
        elif light > 0.12:
            col = c("stone", 4) if twist > 0.0 else (c("soil", 3) if twist > -0.6 else c("wood", 2))
        elif light > -0.22:
            col = c("soil", 2) if twist > 0.1 else (c("stone", 2) if twist > -0.5 else c("darkwood", 2))
        elif light > -0.55:
            col = c("wood", 1) if twist > -0.2 else c("darkwood", 1)
        else:
            col = c("darkwood", 0)
        cv.set(px, py, col)

    # Carve dramatic dark hollow trunk knot cavity (x=21..25, y=32..39) with raised callus bark rim
    for hy in range(32, 40):
        for hx in range(20, 26):
            dx = (hx - 22.8) / 2.6
            dy = (hy - 35.5) / 3.8
            d = dx * dx + dy * dy
            if d < 0.48:
                cv.set(hx, hy, c("darkwood", 0))
            elif d < 0.78:
                cv.set(hx, hy, c("ink", 0) if hx >= 23 else c("darkwood", 1))
            elif d < 1.08:
                cv.set(hx, hy, c("stone", 4) if (hx <= 22 and hy <= 35) else c("wood", 2))

    # Carve dark swamp arch hollows between stilt roots so stilt legs read clearly!
    for arch_cx, arch_cy, arx, ary in [
        (12.0, 55.5, 2.2, 2.6),
        (19.8, 56.5, 2.3, 3.0),
        (28.5, 56.5, 2.3, 3.0),
        (36.8, 54.5, 2.0, 2.2),
    ]:
        cv.disc(arch_cx, arch_cy, arx, ary, c("ink", 0))
        cv.disc(arch_cx, arch_cy + 1.0, arx * 0.75, ary * 0.6, c("teal", 0))

    # Shelf / bracket fungi clusters on damp lower trunk
    fungi = [
        # Right cluster (27..31, 43..45)
        (27, 43, c("rooftile", 5)), (28, 43, c("cream", 5)), (29, 43, c("rooftile", 5)), (30, 43, c("rooftile", 4)),
        (27, 44, c("rooftile", 3)), (28, 44, c("rooftile", 4)), (29, 44, c("rooftile", 3)), (30, 44, c("brick", 2)),
        (29, 45, c("rooftile", 5)), (30, 45, c("cream", 4)), (31, 45, c("rooftile", 3)),
        # Left lower cluster (16..18, 47..48)
        (16, 47, c("cream", 4)), (17, 47, c("rooftile", 5)), (18, 47, c("rooftile", 3)),
        (16, 48, c("rooftile", 3)), (17, 48, c("brick", 2)),
    ]
    for fx, fy, fcol in fungi:
        cv.set(fx, fy, fcol)

    # Damp green swamp moss cushions on root shoulders & trunk forks
    moss_blobs = [
        (18, 47), (19, 48), (15, 51), (16, 52), (23, 50), (24, 51),
        (30, 50), (31, 51), (20, 26), (21, 25), (26, 25),
    ]
    for mx, my in moss_blobs:
        cv.set(mx, my, c("moss", 4))
        cv.set(mx + 1, my, c("foliage", 3))
        cv.set(mx, my + 1, c("moss", 2))

    # Hanging Swamp Moss Wisps (Spanish moss strands) draping from crooked limbs!
    wisps = [
        # (x, y_start, length)
        (6, 11, 7), (8, 13, 5),
        (4, 16, 6),
        (12, 18, 8), (13, 19, 5),
        (16, 22, 6),
        (7, 30, 7), (8, 31, 4),
        (11, 37, 5),
        (27, 11, 6),
        (33, 22, 9), (34, 22, 6),
        (39, 16, 7), (40, 17, 4),
        (41, 25, 8), (42, 26, 5),
        (44, 30, 6),
        (36, 35, 6), (37, 36, 4),
    ]
    for wx, wy0, wlen in wisps:
        for dy in range(wlen):
            py = wy0 + dy
            t = dy / max(1, wlen - 1)
            if dy == 0:
                col = c("moss", 1)
            elif t < 0.35:
                col = c("moss", 2)
            elif t < 0.75:
                col = c("moss", 3) if (wx + dy) % 2 == 0 else c("midori", 4)
            else:
                col = c("moss", 4) if dy < wlen - 1 else c("moss", 5)
            cv.set(wx, py, col)

    return cv.img


# =============================================================================
# 4. fs-p2-bd-riverside-mill-waterwheel.png (48x64)
# =============================================================================
def gen_waterwheel(ramps) -> Image.Image:
    cv = Canvas(48, 64, ramps)
    c = cv.c

    # Match before footprint (48x64, top-left wooden flume x=0..28, wheel center ~(21,28),
    # right mill-wall mount x=40..47, sturdy timber/stone support piers x=3..7 & x=41..45 down to y=60,
    # ZERO semi-transparent pixels!)

    # 1) Back timber mill-wall mounting housing on right (x=40..47, y=17..48)
    for y in range(18, 48):
        for x in range(41, 48):
            if y in (18, 47):
                cv.set(x, y, c("darkwood", 0))
            elif y in (24, 25, 32, 33) and x < 45:
                # Gap between upper & lower wall tie beams (matches before silhouette!)
                continue
            else:
                shade = 3 if y < 22 else (2 if x < 45 else 1)
                cv.set(x, y, c("darkwood", shade))
    # Iron bearing strap on wall mount
    for y in range(26, 32):
        cv.set(41, y, c("steel", 2))
        cv.set(42, y, c("steel", 3 if y < 29 else 1))

    # 2) Back Wheel Rim & Back Spokes (offset dx=+4, dy=-1 from front center (21,28) -> (25,27))
    bcx, bcy = 25.0, 27.0
    fcx, fcy = 21.0, 28.0

    # Back spokes (8 spokes)
    for k in range(8):
        ang = k * (math.pi / 4.0) + 0.18
        bx1 = int(round(bcx + math.cos(ang) * 14.5))
        by1 = int(round(bcy + math.sin(ang) * 15.5))
        cv.line(int(bcx), int(bcy), bx1, by1, c("darkwood", 2))

    # Back rim ring (rx=15.0, ry=16.0, thickness ~2.5px)
    for y in range(9, 46):
        for x in range(8, 43):
            d = math.hypot((x - bcx) / 15.2, (y - bcy) / 16.2)
            if 0.80 <= d <= 1.02:
                cv.set(x, y, c("darkwood", 1 if d > 0.93 else 2))

    # 3) 12 Angled 3/4 Wooden Bucket Paddles connecting Front Rim to Back Rim!
    for k in range(12):
        ang = k * (2.0 * math.pi / 12.0) - math.pi / 2.0
        ca, sa = math.cos(ang), math.sin(ang)
        # Front paddle root & tip
        fx_in = fcx + ca * 13.0
        fy_in = fcy + sa * 14.0
        fx_out = fcx + ca * 16.8
        fy_out = fcy + sa * 17.8
        # Back paddle root & tip
        bx_in = bcx + ca * 12.5
        by_in = bcy + sa * 13.5
        bx_out = bcx + ca * 16.2
        by_out = bcy + sa * 17.2

        # Determine if bucket is on sunlit NW side or wet cascading E/SE side
        is_wet = ca > 0.15 or sa > 0.55
        plank_hi = c("wood", 4) if is_wet else c("cedar", 4)
        plank_mid = c("darkwood", 3) if is_wet else c("wood", 3)
        plank_lo = c("darkwood", 1)

        # Fill quad between front and back paddle blades
        for s in range(9):
            u = s / 8.0
            px0 = fx_in + (bx_in - fx_in) * u
            py0 = fy_in + (by_in - fy_in) * u
            px1 = fx_out + (bx_out - fx_out) * u
            py1 = fy_out + (by_out - fy_out) * u
            col = plank_hi if u < 0.35 else (plank_mid if u < 0.75 else plank_lo)
            cv.line(int(round(px0)), int(round(py0)), int(round(px1)), int(round(py1)), col)

        # Brimming cyan-white water inside descending right-side buckets!
        if ca > 0.25 and -0.65 <= sa <= 0.85:
            wx = int(round((fx_out + bx_out) * 0.5))
            wy = int(round((fy_out + by_out) * 0.5))
            cv.set(wx, wy, c("glass", 5))
            cv.set(wx - 1, wy, c("white", 6))
            cv.set(wx, wy + 1, c("glass", 4))

    # 4) Front Oak Wheel: Inner bracing ring, 8 Radial Oak Spokes, Outer Oak Rim & Iron Hub
    # Inner iron/oak stiffening ring (rx=9.5, ry=10.2)
    for y in range(16, 41):
        for x in range(10, 33):
            d = math.hypot((x - fcx) / 9.5, (y - fcy) / 10.2)
            if 0.86 <= d <= 1.03:
                nw = (x - fcx) + (y - fcy) < 0
                cv.set(x, y, c("wood", 4) if nw else c("darkwood", 2))

    # 8 Front radial oak spokes (2px sturdy timber spokes with sunlit edge + dark shadow edge)
    for k in range(8):
        ang = k * (math.pi / 4.0)
        ca, sa = math.cos(ang), math.sin(ang)
        px_n, py_n = -sa, ca
        if px_n * (-0.7) + py_n * (-0.7) < 0:
            px_n, py_n = -px_n, -py_n
        for r_step in range(3, 31):
            r = r_step * 0.5
            sx = fcx + ca * r
            sy = fcy + sa * (r * 1.06)
            cv.set(int(round(sx + px_n * 0.45)), int(round(sy + py_n * 0.45)), c("cedar", 4))
            cv.set(int(round(sx - px_n * 0.45)), int(round(sy - py_n * 0.45)), c("wood", 2))

    # Front Weathered Oak Rim (outer rx=16.0, ry=17.0, inner rx=12.6, ry=13.5)
    for y in range(9, 47):
        for x in range(3, 39):
            dx = (x - fcx) / 16.2
            dy = (y - fcy) / 17.2
            d = math.hypot(dx, dy)
            if 0.77 <= d <= 1.02:
                ang = math.atan2(dy, dx)
                nw = (dx * -0.7 + dy * -0.7)
                wet = dx > 0.25 and dy > -0.2
                # Felloe plank joint lines every 45 deg
                joint = abs(((ang + math.pi) % (math.pi / 4.0)) - (math.pi / 8.0)) < 0.055
                if d > 0.95 or d < 0.81:
                    col = c("darkwood", 0) if nw < -0.1 else c("wood", 1)
                elif joint:
                    col = c("darkwood", 1)
                elif wet:
                    col = c("wood", 3) if nw > -0.1 else c("darkwood", 2)
                elif nw > 0.35:
                    col = c("cedar", 5) if 0.85 <= d <= 0.91 else c("cedar", 4)
                elif nw > -0.15:
                    col = c("wood", 4)
                else:
                    col = c("wood", 2)
                cv.set(x, y, col)

    # Iron rivets on front oak rim
    for k in range(8):
        ang = k * (math.pi / 4.0)
        rx_p = int(round(fcx + math.cos(ang) * 14.3))
        ry_p = int(round(fcy + math.sin(ang) * 15.2))
        cv.set(rx_p, ry_p, c("steel", 5 if math.cos(ang) + math.sin(ang) < 0 else 3))

    # 5) Heavy Timber Support Piers (left x=2..6, right x=41..45 down to y=60) + Axle A-Frame Strut!
    # Diagonal front-left & front-right oak A-frame struts bracing central axle hub to piers
    for step in range(22):
        t = step / 21.0
        # Left brace: hub (20, 29) -> left pier (5, 44)
        lx = int(round(20.0 + (5.0 - 20.0) * t))
        ly = int(round(29.0 + (44.0 - 29.0) * t))
        cv.set(lx, ly - 1, c("cedar", 4))
        cv.set(lx, ly, c("wood", 3))
        cv.set(lx, ly + 1, c("darkwood", 1))
        # Right brace: hub (22, 29) -> right pier (42, 44)
        rx2 = int(round(22.0 + (42.0 - 22.0) * t))
        ry2 = int(round(29.0 + (44.0 - 29.0) * t))
        cv.set(rx2, ry2 - 1, c("wood", 4))
        cv.set(rx2, ry2, c("wood", 2))
        cv.set(rx2, ry2 + 1, c("darkwood", 0))

    # Left & right vertical timber-and-stone tailrace piers (y=39..60, matching before's twin columns, 100% opaque!)
    for pier_x0 in (2, 41):
        for y in range(39, 61):
            for dx in range(5):
                px = pier_x0 + dx
                if y < 46:
                    # Heavy wet oak post above waterline
                    if dx == 0:
                        col = c("wood", 1)
                    elif dx == 4:
                        col = c("darkwood", 0)
                    elif dx == 1:
                        col = c("cedar", 4)
                    elif dx == 2:
                        col = c("wood", 3)
                    else:
                        col = c("wood", 2)
                elif y == 46:
                    # Crisp white water-foam collar around pier
                    col = c("white", 6) if dx in (1, 2) else c("glass", 5)
                elif y == 47:
                    col = c("glass", 5) if dx in (1, 3) else c("teal", 3)
                else:
                    # Opaque submerged masonry/water pier in tailrace stream (replaces semi-alpha!)
                    if dx in (0, 4):
                        col = c("teal", 1)
                    elif (y + dx) % 4 == 0:
                        col = c("glass", 4)
                    elif dx == 1:
                        col = c("glass", 3)
                    else:
                        col = c("teal", 2)
                cv.set(px, y, col)

    # Central Iron Axle Shaft & Bolted Flange Hub (cx=21, cy=28)
    # Horizontal iron axle barrel connecting to back hub
    for ax in range(21, 27):
        cv.set(ax, 27, c("steel", 4))
        cv.set(ax, 28, c("steel", 2))
        cv.set(ax, 29, c("steel", 0))
    cv.disc(21, 28, 3.6, 3.6, c("steel", 1))
    cv.disc(21, 28, 2.6, 2.6, c("steel", 3))
    cv.set(20, 27, c("steel", 6))
    cv.set(21, 27, c("steel", 5))
    cv.set(20, 28, c("steel", 5))
    cv.set(22, 29, c("steel", 1))
    for bx, by in [(19, 26), (23, 26), (19, 30), (23, 30)]:
        cv.set(bx, by, c("steel", 5))

    # 6) Top-Left Wooden Overhead Flume / Launder (x=0..28, y=0..7) + Flowing Water!
    for x in range(0, 29):
        # Back rim of trough (y=0..1)
        cv.set(x, 0, c("darkwood", 1))
        cv.set(x, 1, c("wood", 3))
        # Swift cyan-white water inside flume (y=2..3)
        if x < 27:
            ripple = (x % 5) in (1, 2)
            cv.set(x, 2, c("white", 6) if ripple else c("glass", 5))
            cv.set(x, 3, c("glass", 5) if ripple else c("glass", 3))
        # Front oak plank wall of flume (y=4..6) + dark underside (y=7)
        cv.set(x, 4, c("cedar", 5) if x % 7 != 0 else c("wood", 3))
        cv.set(x, 5, c("wood", 4))
        cv.set(x, 6, c("wood", 2))
        if x < 16:
            cv.set(x, 7, c("darkwood", 0))
    # Iron flume binding straps & left upright header post (x=0..1, y=0..9)
    for sx in (5, 14, 23):
        for sy in range(4, 7):
            cv.set(sx, sy, c("steel", 3 if sy == 4 else 1))
    for sy in range(0, 9):
        cv.set(0, sy, c("wood", 3))
        cv.set(1, sy, c("darkwood", 1))

    # 7) Cascading Water Spout (x=25..39, y=3..28) & Bottom Paddle Splash/Tailrace Foam (y=42..57)!
    # Arching water stream pouring from flume mouth (26..29, 3..11) onto top-right buckets
    spout_px = [
        (26, 3, c("white", 6)), (27, 3, c("glass", 5)), (28, 3, c("white", 6)),
        (27, 4, c("white", 6)), (28, 4, c("glass", 6)), (29, 4, c("glass", 4)),
        (28, 5, c("glass", 5)), (29, 5, c("white", 6)), (30, 5, c("glass", 5)),
        (29, 6, c("glass", 4)), (30, 6, c("white", 6)), (31, 6, c("glass", 6)),
        (30, 7, c("glass", 5)), (31, 7, c("white", 6)), (32, 7, c("glass", 4)),
        (31, 8, c("white", 6)), (32, 8, c("glass", 5)), (33, 8, c("teal", 4)),
        (32, 9, c("glass", 6)), (33, 9, c("white", 6)),
        # Secondary water ribbons spilling down descending right rim (x=35..40, y=13..42)
        (36, 13, c("white", 6)), (37, 14, c("glass", 5)), (37, 15, c("white", 6)),
        (38, 19, c("glass", 6)), (39, 20, c("white", 6)), (39, 21, c("glass", 4)),
        (39, 26, c("white", 6)), (40, 27, c("glass", 5)), (40, 28, c("glass", 4)),
        (38, 33, c("white", 6)), (39, 34, c("glass", 5)), (38, 35, c("teal", 4)),
        (36, 39, c("white", 6)), (37, 40, c("glass", 6)), (36, 41, c("glass", 4)),
    ]
    for wx, wy, wcol in spout_px:
        cv.set(wx, wy, wcol)

    # Crisp opaque cyan-white water spray & tailrace foam splashing along bottom paddles (x=8..39, y=43..56)
    # Base tailrace churn wave
    splash_spans = {
        44: [(12, 16), (20, 25), (30, 36)],
        45: [(10, 37)],
        46: [(8, 38)],
        47: [(8, 39)],
        48: [(9, 38)],
        49: [(10, 36)],
        50: [(12, 35)],
        51: [(16, 29), (31, 35)],
        52: [(18, 26), (31, 34)],
        53: [(19, 25)],
    }
    for sy, segs in splash_spans.items():
        for x0, x1 in segs:
            for sx in range(x0, x1 + 1):
                wave = math.sin(sx * 0.75 + sy * 0.6)
                if sy <= 45:
                    col = c("white", 6) if wave > -0.2 else c("glass", 6)
                elif sy <= 47:
                    col = c("white", 6) if wave > 0.25 else (c("glass", 5) if wave > -0.35 else c("teal", 4))
                elif sy <= 49:
                    col = c("glass", 5) if wave > 0.3 else (c("glass", 3) if wave > -0.3 else c("teal", 2))
                else:
                    col = c("glass", 3) if wave > 0.2 else (c("teal", 2) if wave > -0.3 else c("teal", 1))
                cv.set(sx, sy, col)

    # Flying opaque white/cyan spray droplets around bottom paddles
    droplets = [
        (8, 43, c("white", 6)), (10, 42, c("glass", 6)), (14, 43, c("white", 6)),
        (19, 43, c("white", 6)), (23, 43, c("glass", 6)), (28, 43, c("white", 6)),
        (34, 42, c("white", 6)), (38, 43, c("glass", 6)), (40, 44, c("white", 6)),
        (7, 48, c("glass", 5)), (11, 51, c("glass", 4)), (37, 50, c("glass", 5)),
    ]
    for dx, dy, dcol in droplets:
        cv.set(dx, dy, dcol)

    return cv.img


# =============================================================================
# 5. fs-p2-bd-riverside-mill-wheat-stooks-a.png (32x32)
# =============================================================================
def gen_wheat_stooks(ramps) -> Image.Image:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # Warm grounding earth/chaff shadow under the trio of sheaves (y=26..30)
    cv.disc(15.5, 27.8, 13.0, 2.3, c("soil", 0))
    cv.disc(15.5, 27.5, 10.5, 1.8, c("wood", 0))

    # Dark interior tent-hollow where the three sheaves lean together (opaque rich shadow, no white hole!)
    cv.disc(15.5, 24.0, 3.2, 4.0, c("darkwood", 0))

    def draw_sheaf(cx: float, top_y: int, waist_y: int, bot_y: int, waist_r: float, base_r: float, lean_dx: float):
        # 1) Plump conical splayed wheat-stalk skirt (waist_y .. bot_y)
        skirt_h = max(1, bot_y - waist_y)
        for y in range(waist_y, bot_y + 1):
            t = (y - waist_y) / skirt_h
            # Slight convex bell flare
            cur_r = waist_r + (base_r - waist_r) * (t ** 0.85)
            row_cx = cx + lean_dx * (1.0 - t) * 0.6
            x0 = int(round(row_cx - cur_r))
            x1 = int(round(row_cx + cur_r))
            for x in range(x0, x1 + 1):
                rel = (x - row_cx) / max(1.0, cur_r)  # -1 (left/NW lit) .. +1 (right/SE shadow)
                # Diagonal stalk bundle groove pattern radiating from waist
                stalk_idx = int(round((x - row_cx) * (1.3 - 0.35 * t) * 2.0))
                groove = (stalk_idx % 3 == 0)
                # Scalloped ragged cut-straw bottom hem on last 2 rows
                if y == bot_y and (x + int(cx)) % 2 == 1:
                    continue
                if y == bot_y or (y == bot_y - 1 and (x + int(cx)) % 2 == 1):
                    col = c("straw", 1) if rel < 0 else c("wood", 1)
                elif x == x0:
                    col = c("straw", 2) if rel < -0.5 else c("yellow", 1)
                elif x == x1:
                    col = c("wood", 1) if y > waist_y + 2 else c("yellow", 0)
                elif rel < -0.35:
                    col = c("yellow", 3) if groove else c("yellow", 5 if t < 0.55 else 4)
                elif rel < 0.15:
                    col = c("yellow", 2) if groove else c("yellow", 4 if (x + y) % 3 != 0 else 3)
                elif rel < 0.58:
                    col = c("straw", 1) if groove else c("yellow", 2)
                else:
                    col = c("yellow", 0) if groove else c("straw", 1)
                cv.set(x, y, col)

        # 2) Braided Straw Waist Band (2px cinched cord at waist_y - 1 .. waist_y)
        band_cx = cx + lean_dx * 0.6
        bx0 = int(round(band_cx - waist_r + 0.4))
        bx1 = int(round(band_cx + waist_r - 0.4))
        for x in range(bx0, bx1 + 1):
            rel = (x - band_cx) / max(1.0, waist_r)
            twist = (x % 2 == 0)
            if x in (bx0, bx1):
                cv.set(x, waist_y - 1, c("wood", 1))
                cv.set(x, waist_y, c("wood", 0))
            else:
                top_c = c("cream", 5) if (twist and rel < 0.2) else (c("orange", 5) if rel < 0.3 else c("orange", 3))
                bot_c = c("orange", 3) if (not twist and rel < 0.2) else c("wood", 2)
                cv.set(x, waist_y - 1, top_c)
                cv.set(x, waist_y, bot_c)

        # 3) Sunlit Stalk Neck & Drooping Ripe Golden Wheat-Ear Plumes (top_y .. waist_y - 2)
        neck_h = max(1, (waist_y - 1) - top_y)
        for y in range(top_y + 2, waist_y - 1):
            t = (y - (top_y + 2)) / max(1, neck_h - 2)
            nr = waist_r * (0.78 + 0.22 * (1.0 - t))
            ncx = band_cx + lean_dx * (1.0 - t) * 0.5
            nx0, nx1 = int(round(ncx - nr)), int(round(ncx + nr))
            for x in range(nx0, nx1 + 1):
                rel = (x - ncx) / max(1.0, nr)
                if x == nx0:
                    col = c("yellow", 2)
                elif x == nx1:
                    col = c("yellow", 0)
                elif rel < -0.2:
                    col = c("cream", 5) if (x + y) % 2 == 0 else c("yellow", 5)
                elif rel < 0.3:
                    col = c("yellow", 4) if (x + y) % 2 == 0 else c("orange", 4)
                else:
                    col = c("yellow", 2)
                cv.set(x, y, col)

        # Arching / drooping individual golden wheat-ear heads fanning left, center & right!
        crown_cx = band_cx + lean_dx * 0.5
        ears = [
            # Left-drooping plump ear
            (crown_cx - waist_r - 1.5, top_y + 2, c("yellow", 4)),
            (crown_cx - waist_r - 0.5, top_y + 1, c("cream", 5)),
            (crown_cx - waist_r + 0.5, top_y + 1, c("yellow", 5)),
            (crown_cx - waist_r - 2.0, top_y + 3, c("orange", 4)),
            # Center-left tall ear
            (crown_cx - 1.2, top_y, c("cream", 6)),
            (crown_cx - 0.2, top_y, c("yellow", 5)),
            (crown_cx - 1.5, top_y + 1, c("yellow", 5)),
            # Center-right tall ear
            (crown_cx + 1.0, top_y, c("yellow", 4)),
            (crown_cx + 1.8, top_y + 1, c("orange", 4)),
            # Right-drooping plump ear
            (crown_cx + waist_r - 0.5, top_y + 1, c("yellow", 4)),
            (crown_cx + waist_r + 0.5, top_y + 1, c("orange", 4)),
            (crown_cx + waist_r + 1.5, top_y + 2, c("yellow", 3)),
            (crown_cx + waist_r + 2.0, top_y + 3, c("yellow", 1)),
        ]
        for ex, ey, ecol in ears:
            cv.set(int(round(ex)), int(round(ey)), ecol)

    # Draw Back-Center Tall Stook first (y=2..24)
    draw_sheaf(cx=16.0, top_y=2, waist_y=10, bot_y=24, waist_r=3.2, base_r=6.4, lean_dx=0.0)

    # Dark ambient occlusion separator on back stook behind the two front stooks
    for y in range(13, 25):
        for x in range(10, 22):
            if cv.get(x, y)[3] == 255:
                if y > 19 and 13 <= x <= 18:
                    cv.set(x, y, c("darkwood", 1 if y < 22 else 0))

    # Draw Front-Left Plump Stook (leaning slightly right toward center)
    draw_sheaf(cx=9.2, top_y=6, waist_y=15, bot_y=28, waist_r=3.1, base_r=6.8, lean_dx=1.1)

    # Draw Front-Right Plump Stook (leaning slightly left toward center)
    draw_sheaf(cx=22.2, top_y=7, waist_y=16, bot_y=28, waist_r=3.1, base_r=6.8, lean_dx=-1.1)

    # Stray sunlit golden straw wisps & grain kernels at ground hem for extra natural charm
    for sx, sy, scol in [
        (2, 28, c("yellow", 4)), (3, 29, c("straw", 3)),
        (13, 28, c("yellow", 3)), (18, 28, c("yellow", 4)),
        (28, 28, c("straw", 4)), (29, 29, c("yellow", 2)),
    ]:
        cv.set(sx, sy, scol)

    return cv.img


# =============================================================================
# 6. fs-p2-bd-sea-cave-fish-net.png (16x16)
# =============================================================================
def gen_fish_net(ramps) -> Image.Image:
    cv = Canvas(16, 16, ramps)
    c = cv.c

    # 1) Weathered coastal rocks & upright driftwood drying stakes in 3/4 view
    # Left sea-cave boulder (x=1..4, y=8..13)
    rock_left = [
        (2, 8, c("stone", 4)), (3, 8, c("stone", 3)),
        (1, 9, c("stone", 4)), (2, 9, c("stone", 5)), (3, 9, c("kawara", 3)), (4, 9, c("stone", 2)),
        (1, 10, c("stone", 3)), (2, 10, c("kawara", 3)), (3, 10, c("kawara", 2)), (4, 10, c("stone", 1)),
        (1, 11, c("kawara", 2)), (2, 11, c("kawara", 1)), (3, 11, c("stone", 1)), (4, 11, c("ink", 0)),
        (1, 12, c("kawara", 0)), (2, 12, c("ink", 0)), (3, 12, c("ink", 0)),
    ]
    for rx, ry, rcol in rock_left:
        cv.set(rx, ry, rcol)

    # Right smaller coastal bracing stone (x=12..14, y=10..13)
    rock_right = [
        (12, 10, c("stone", 4)), (13, 10, c("stone", 3)),
        (12, 11, c("kawara", 3)), (13, 11, c("kawara", 2)), (14, 11, c("stone", 1)),
        (12, 12, c("kawara", 1)), (13, 12, c("stone", 1)), (14, 12, c("ink", 0)),
        (13, 13, c("ink", 0)), (14, 13, c("ink", 0)),
    ]
    for rx, ry, rcol in rock_right:
        cv.set(rx, ry, rcol)

    # Left upright driftwood drying stake (x=2..3, y=2..9)
    cv.set(2, 2, c("cedar", 5))
    cv.set(3, 2, c("cedar", 3))
    for y in range(3, 9):
        cv.set(2, y, c("wood", 4) if y < 6 else c("wood", 3))
        cv.set(3, y, c("darkwood", 2))

    # Right upright driftwood drying stake (x=12..13, y=3..10)
    cv.set(12, 3, c("cedar", 4))
    cv.set(13, 3, c("wood", 3))
    for y in range(4, 10):
        cv.set(12, y, c("wood", 4) if y < 7 else c("wood", 2))
        cv.set(13, y, c("darkwood", 1))

    # 2) Organic draped hempen mesh body with dark shadowed gaps & pooled bottom fold
    # Catenary top curve y_top(x) from x=3..12, draping down to pooled hem y_bot(x) ~13..14
    y_top = {3: 4, 4: 4, 5: 5, 6: 5, 7: 6, 8: 6, 9: 5, 10: 5, 11: 4, 12: 4}
    y_bot = {3: 12, 4: 13, 5: 13, 6: 14, 7: 14, 8: 14, 9: 14, 10: 13, 11: 13, 12: 12}

    for x in range(3, 13):
        yt = y_top[x]
        yb = y_bot[x]
        for y in range(yt, yb + 1):
            # Organic diagonal diamond mesh equation with sag distortion
            sag = 1 if 6 <= x <= 9 else 0
            on_strand_a = ((x + y - sag) % 2 == 0)
            on_strand_b = ((x - y + sag) % 3 == 0)
            is_pooled_fold = (y >= yb - 1)
            if y == yt:
                # Headline rope
                col = c("cream", 4) if x < 8 else c("straw", 4)
            elif is_pooled_fold:
                # Gathered hempen rope fold resting on ground in 3/4 view
                if y == yb:
                    col = c("wood", 1) if (x % 2 == 0) else c("ink", 0)
                else:
                    col = c("straw", 3) if x < 8 else c("straw", 2)
            elif on_strand_a or on_strand_b:
                # Woven hemp twine knot/strand shaded NW -> SE
                if x <= 6 and y <= yt + 3:
                    col = c("straw", 5) if (x + y) % 4 == 0 else c("straw", 4)
                elif x <= 9 and y <= yt + 5:
                    col = c("straw", 3)
                else:
                    col = c("straw", 2) if on_strand_a else c("soil", 2)
            else:
                # Dark shadowed interior mesh gaps (with 3 airy transparent openings near center-bottom arch)
                if (x, y) in [(6, 11), (8, 11), (10, 10)]:
                    continue
                col = c("ink", 0) if y >= yt + 3 else c("kawara", 0)
            cv.set(x, y, col)

    # Extra draped front rope loop sweeping from left rock (3, 9) across (7, 11) to right stake (11, 8)
    for lx, ly, lcol in [
        (3, 8, c("straw", 4)), (4, 9, c("cream", 4)), (5, 10, c("straw", 4)),
        (6, 10, c("straw", 5)), (7, 11, c("straw", 4)), (8, 10, c("straw", 3)),
        (9, 10, c("straw", 3)), (10, 9, c("straw", 2)), (11, 8, c("straw", 3)),
    ]:
        cv.set(lx, ly, lcol)

    # 3) Tiny Warm Cork Floats along headline & draped border edge!
    cork_floats = [
        # (x, y) warm terracotta-orange cork bobbins
        (4, 4), (7, 5), (10, 4), (6, 10),
    ]
    for fx, fy in cork_floats:
        cv.set(fx, fy, c("orange", 5))
        cv.set(fx + 1, fy, c("rooftile", 3))
        cv.set(fx, fy + 1, c("orange", 3))

    # Tiny grey lead sinker weights along bottom hem
    for wx, wy in [(5, 13), (8, 14), (11, 13)]:
        cv.set(wx, wy, c("steel", 4))

    return cv.img


# =============================================================================
# Programmatic Verification & Entry Point
# =============================================================================
def verify_sprite(path: Path, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> dict:
    im = Image.open(path)
    assert im.mode == "RGBA", f"{path.name}: expected RGBA, got {im.mode}"
    assert im.size == expected_size, f"{path.name}: expected {expected_size}, got {im.size}"

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in allowed_rgb:
                palette_violations += 1

    return {
        "file": path.name,
        "size": f"{im.size[0]}x{im.size[1]}",
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette()

    specs = [
        ("fs-p2-bd-deep-forest-path-stump.png", (16, 16), gen_stump),
        ("fs-p2-bd-deep-forest-path-campfire.png", (16, 16), gen_campfire),
        ("fs-p2-bd-swamp-stilt-snag.png", (48, 64), gen_swamp_snag),
        ("fs-p2-bd-riverside-mill-waterwheel.png", (48, 64), gen_waterwheel),
        ("fs-p2-bd-riverside-mill-wheat-stooks-a.png", (32, 32), gen_wheat_stooks),
        ("fs-p2-bd-sea-cave-fish-net.png", (16, 16), gen_fish_net),
    ]

    all_ok = True
    for filename, expected_size, builder in specs:
        img = builder(ramps)
        out_path = OUT_DIR / filename
        img.save(out_path, "PNG")
        res = verify_sprite(out_path, expected_size, allowed_rgb)
        print(
            f"{res['file']:44s} | size={res['size']:5s} | opaque={res['opaque_pixels']:4d} | "
            f"pv={res['palette_violations']} | av={res['alpha_violations']} | black={res['pure_black']}"
        )
        if res["palette_violations"] != 0 or res["alpha_violations"] != 0 or res["pure_black"] != 0:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
