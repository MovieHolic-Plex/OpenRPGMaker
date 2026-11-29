#!/usr/bin/env python3
"""OGv2 Murim Bundle Worker MU-01 — Terrain, Courtyard Flagstones & Lotus Pond Bridge.

Generates 6 authentic 3/4 top-down Wuxia terrain & bridge sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha, zero #000000, zero modern text):
  1. mu-terrain-grass-lush.png      (32x32, 2x2 seamless-tileable, 100% opaque)
  2. mu-terrain-dirt-path.png       (32x32, 2x2 seamless-tileable, 100% opaque)
  3. mu-terrain-bluestone-court.png (32x32, 2x2 seamless-tileable, 100% opaque)
  4. mu-terrain-cliff-rock.png      (32x32, 2x2 blocking cliff wall/ledge, 100% opaque)
  5. mu-terrain-lotus-water.png     (48x48, 3x3 lotus pond block with stone rim, 100% opaque)
  6. mu-prop-arch-bridge.png        (64x48, 4x3 vermilion-railing & white-marble arch bridge)
"""
from __future__ import annotations

import json
import math
import sys
import shutil
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def wpx(self, x: int, y: int, c: Color) -> None:
        """Modulo-wrapped pixel write for seamless tile authoring."""
        self.buf[y % self.h][x % self.w] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        return im


# ==============================================================================
# 1. mu-terrain-grass-lush.png (32x32, 2x2 seamless-tileable)
# ==============================================================================
def build_grass_lush() -> Canvas:
    c = Canvas(32, 32)
    lawn = R["lawn"]
    fol = R["foliage"]
    mid = R["midori"]
    cream = R["cream"]

    # Seamless 16x16 primary meadow rhythm + gentle 32x32 harmonic variation so the tile
    # repeats cleanly on both 16px and 32px grids without harsh dark dots or seams.
    tau = 2.0 * math.pi
    for y in range(32):
        for x in range(32):
            v16 = (
                math.sin(tau * x / 16.0 + 0.4) * 0.52
                + math.cos(tau * y / 16.0 - 0.3) * 0.52
                + math.sin(tau * (x + y) / 16.0 + 0.2) * 0.32
            )
            v32 = math.cos(tau * (x - y) / 32.0 + 0.6) * 0.18
            val = v16 + v32
            if val < -0.68:
                col = fol[2]
            elif val < -0.18:
                col = lawn[2]
            elif val < 0.52:
                col = lawn[3]
            else:
                col = lawn[4]
            c.px(x, y, col)

    # Soft organic turf cushions & cool shaded grass hollows (16px seamless rhythm)
    for qy in (0, 16):
        for qx in (0, 16):
            for dx, dy, col in [
                (3, 2, lawn[4]), (4, 2, lawn[5]), (5, 2, lawn[4]),
                (2, 3, lawn[4]), (3, 3, lawn[5]), (4, 3, lawn[4]), (5, 3, lawn[3]),
                (10, 10, lawn[1]), (11, 10, fol[2]), (12, 10, lawn[1]),
                (11, 11, lawn[1]), (12, 11, lawn[2]),
            ]:
                c.wpx(qx + dx, qy + dy, col)

    def draw_blade_tuft(tx: int, ty: int, tall: bool = False, cool: bool = False) -> None:
        """Crisp 3/4 grass blade cluster: gentle root shade below, sunlit blade tips above."""
        root = fol[2] if cool else lawn[1]
        mid_b = mid[4] if cool else lawn[3]
        lit_b = mid[5] if cool else lawn[5]
        tip = fol[6] if tall else lawn[5]
        # Soft nestled base shadow (avoids harsh isolated black dots)
        c.wpx(tx, ty + 1, root)
        c.wpx(tx + 1, ty + 1, root)
        # Sweeping grass blades
        c.wpx(tx - 1, ty, lit_b)
        c.wpx(tx, ty, mid_b)
        c.wpx(tx + 1, ty, lawn[4])
        c.wpx(tx - 1, ty - 1, tip)
        c.wpx(tx + 1, ty - 1, lit_b)
        if tall:
            c.wpx(tx, ty - 1, lawn[5])
            c.wpx(tx, ty - 2, fol[6])

    tuft_specs = [
        (3, 6, True, False),   (10, 3, False, False),
        (13, 12, False, True), (6, 13, False, False),
        (19, 5, False, False), (26, 4, True, False),
        (29, 11, False, False), (22, 13, False, True),
        (4, 21, False, True),  (11, 19, True, False),
        (14, 28, False, False), (7, 29, False, False),
        (19, 22, True, False), (27, 19, False, False),
        (29, 28, False, True), (22, 29, False, False),
    ]
    for tx, ty, tall, cool in tuft_specs:
        draw_blade_tuft(tx, ty, tall=tall, cool=cool)

    # Subtle 3-leaf clover clusters + tiny pale wildflower specks on two quadrants
    clovers = [(8, 8, True), (24, 9, False), (9, 24, False), (25, 25, True)]
    for cx, cy, has_blossom in clovers:
        c.wpx(cx, cy + 1, lawn[1])
        c.wpx(cx - 1, cy, mid[5])
        c.wpx(cx + 1, cy, fol[5])
        c.wpx(cx, cy - 1, fol[6])
        c.wpx(cx, cy, cream[5] if has_blossom else lawn[4])

    return c


# ==============================================================================
# 2. mu-terrain-dirt-path.png (32x32, 2x2 seamless-tileable)
# ==============================================================================
def build_dirt_path() -> Canvas:
    c = Canvas(32, 32)
    earth = R["earth"]
    soil = R["soil"]
    straw = R["straw"]
    stone = R["stone"]

    # Warm ochre compacted mountain earth (earth + soil ramps, avoiding olive blobs)
    tau = 2.0 * math.pi
    for y in range(32):
        for x in range(32):
            rut = math.cos(tau * (y + 1.8 * math.sin(tau * x / 16.0 + 0.3)) / 16.0)
            mottle = (
                math.sin(tau * x / 16.0 + 0.8) * 0.40
                + math.cos(tau * (x + y) / 32.0 - 0.4) * 0.32
            )
            score = rut * 0.62 + mottle * 0.50
            if score < -0.58:
                col = earth[1]
            elif score < -0.08:
                col = earth[2]
            elif score < 0.46:
                col = earth[3]
            elif score < 0.80:
                col = earth[4]
            else:
                col = earth[5]
            c.px(x, y, col)

    # Gently undulating cart-wheel grain ripples (1-2px vertical wave, modulo-wrapped)
    wheel_arcs = [
        (1, 5, [0, 0, 1, 1, 0]),
        (11, 5, [0, 1, 1, 0, 0]),
        (19, 6, [0, 0, -1, 0]),
        (26, 5, [0, 0, 1, 1, 0]),
        (4, 13, [0, 1, 1, 0, 0]),
        (14, 12, [0, 0, 1, 0]),
        (22, 13, [0, 1, 1, 1, 0]),
        (2, 21, [0, 0, 1, 1, 0]),
        (12, 21, [0, 1, 0, 0]),
        (20, 22, [0, 0, -1, -1, 0]),
        (28, 21, [0, 1, 1, 0]),
        (6, 29, [0, 0, 1, 1, 0]),
        (16, 28, [0, 1, 1, 0]),
        (24, 29, [0, 0, 1, 0, 0]),
    ]
    for gx, gy, offsets in wheel_arcs:
        for i, dy in enumerate(offsets):
            c.wpx(gx + i, gy + dy, soil[2] if i in (1, 2) else earth[1])
            c.wpx(gx + i, gy + dy - 1, earth[4] if i % 2 == 0 else straw[4])

    # Embedded stone pebbles (crisp upper-left sunlit stone, lower-right soil socket shadow)
    pebbles_large = [
        (4, 8), (21, 7), (13, 16), (29, 16), (7, 25), (23, 25),
    ]
    for px, py in pebbles_large:
        c.wpx(px, py, stone[5])
        c.wpx(px + 1, py, stone[4])
        c.wpx(px, py + 1, stone[3])
        c.wpx(px + 1, py + 1, stone[2])
        c.wpx(px + 2, py + 1, soil[1])
        c.wpx(px + 1, py + 2, earth[0])

    pebbles_small = [
        (9, 2), (16, 3), (26, 2),
        (1, 10), (18, 10), (27, 11),
        (6, 18), (11, 23), (19, 18),
        (3, 30), (14, 30), (29, 31),
    ]
    for px, py in pebbles_small:
        c.wpx(px, py, stone[4])
        c.wpx(px + 1, py, soil[1])
        c.wpx(px, py + 1, earth[0])

    # Subtle warm dry straw/loam dust flecks
    for sx, sy in [(8, 15), (25, 15), (15, 7), (31, 24), (12, 27), (28, 7)]:
        c.wpx(sx, sy, straw[4])
        c.wpx(sx + 1, sy, earth[4])

    return c


# ==============================================================================
# 3. mu-terrain-bluestone-court.png (32x32, 2x2 seamless-tileable)
# ==============================================================================
def build_bluestone_court() -> Canvas:
    c = Canvas(32, 32)
    kaw = R["kawara"]
    pav = R["pavement"]
    flg = R["flagstone"]
    moss = R["moss"]

    # 4 ashlar courses of 8px height (0..7, 8..15, 16..23, 24..31), staggered running-bond
    # bluestone slabs wrapping cleanly modulo 32.
    courses = [
        (0,  [(0, 16, 0), (16, 16, 1)]),
        (8,  [(8, 16, 2), (24, 16, 0)]),
        (16, [(4, 15, 1), (19, 17, 2)]),
        (24, [(12, 15, 0), (27, 17, 1)]),
    ]

    for y0, slabs in courses:
        for xs, sw, variant in slabs:
            if variant == 0:
                face_main, face_cloud = kaw[4], kaw[5]
                hi_top, hi_left = kaw[6], kaw[5]
                sh_edge = kaw[3]
            elif variant == 1:
                face_main, face_cloud = kaw[4], pav[3]
                hi_top, hi_left = kaw[5], kaw[5]
                sh_edge = pav[2]
            else:
                face_main, face_cloud = pav[3], kaw[4]
                hi_top, hi_left = kaw[6], pav[4]
                sh_edge = kaw[3]

            for dy in range(8):
                y = y0 + dy
                for dx in range(sw):
                    x = (xs + dx) % 32
                    if dy == 7 or dx == sw - 1:
                        if dy == 7 and dx == sw - 1:
                            col = kaw[0]
                        elif dy == 7:
                            col = kaw[1]
                        else:
                            col = pav[0]
                    elif dy == 0 and dx == 0:
                        col = kaw[6]
                    elif dy == 0:
                        col = hi_top if dx < sw - 2 else kaw[4]
                    elif dx == 0:
                        col = hi_left if dy < 6 else kaw[4]
                    elif dy == 6 or dx == sw - 2:
                        col = sh_edge
                    else:
                        # Smooth broad dressed-stone mineral clouds (no polka-dot noise)
                        in_upper_left = (dx + dy * 2) <= 7
                        in_lower_wear = (dx >= sw - 6 and dy >= 4)
                        if in_upper_left:
                            col = face_cloud
                        elif in_lower_wear and variant == 1:
                            col = flg[3]
                        else:
                            col = face_main
                    c.px(x, y, col)

    # Subtle martial-courtyard chisel marks & weathered hairline stone cracks
    for cx, cy, col in [
        (6, 2, kaw[2]), (7, 3, kaw[2]), (8, 3, kaw[3]), (7, 2, kaw[5]),
        (24, 19, kaw[2]), (25, 20, kaw[2]), (26, 20, pav[2]), (25, 19, kaw[5]),
        (13, 11, kaw[5]), (14, 11, kaw[5]), (20, 27, flg[3]), (21, 27, flg[3]),
    ]:
        c.wpx(cx, cy, col)

    # Tiny moss flecks nestled in mortar T-junctions
    for mx, my in [(15, 7), (7, 15), (18, 23), (26, 31)]:
        c.wpx(mx, my, moss[2])
        c.wpx(mx + 1, my, moss[3])
        c.wpx(mx - 1, my, moss[1])
        c.wpx(mx, my - 1, moss[4])

    return c


# ==============================================================================
# 4. mu-terrain-cliff-rock.png (32x32, 2x2 blocking cliff wall/ledge)
# ==============================================================================
def build_cliff_rock() -> Canvas:
    c = Canvas(32, 32)
    stone = R["stone"]
    kaw = R["kawara"]
    pav = R["pavement"]
    moss = R["moss"]
    fol = R["foliage"]

    # Horizontally-seamless craggy cliff brow line around y=8..9 (top 10px = rocky plateau top)
    brow_y = [
        8, 8, 9, 9, 9, 8, 8, 7,
        8, 9, 9, 9, 8, 8, 9, 9,
        8, 8, 7, 8, 9, 9, 9, 8,
        8, 9, 9, 8, 8, 9, 9, 8,
    ]

    # 1) Top 10px (y=0..brow_y): Cohesive rocky plateau slabs & mountain moss (no polka-dots)
    tau = 2.0 * math.pi
    for x in range(32):
        by = brow_y[x]
        for y in range(0, by + 1):
            if y == by:
                c.px(x, y, stone[6] if x % 8 not in (3, 4) else stone[5])
            elif y == by - 1:
                c.px(x, y, stone[5])
            else:
                swell = math.sin(tau * x / 16.0 + 0.4) + math.cos(y * 0.7 - x * 0.2) * 0.5
                if swell > 0.55:
                    col = stone[5]
                elif swell < -0.55:
                    col = pav[4]
                else:
                    col = stone[4]
                c.px(x, y, col)

    # Plateau rock slab seams & lush cliff-top moss cushions (wraps x mod 32)
    for fx, fy in [(8, 3), (9, 4), (10, 4), (20, 2), (21, 3), (22, 3), (23, 4)]:
        c.wpx(fx, fy, stone[3])
        c.wpx(fx, fy - 1, stone[5])
    for mx, my in [(2, 1), (3, 1), (4, 2), (14, 1), (15, 2), (16, 1), (27, 1), (28, 2), (29, 1)]:
        c.wpx(mx, my, moss[3])
        c.wpx(mx, my + 1, moss[2])
        c.wpx(mx - 1, my, moss[4])
    for mx in (3, 15, 28):
        c.wpx(mx, 0, fol[4])

    # 2) Lower ~22px (y > brow_y): Organic stepped Wuxia axe-cut vertical rock strata
    # Iterate every (x, y) directly so 100% of pixels are filled with zero gaps!
    for x in range(32):
        by = brow_y[x]
        for y in range(by + 1, 32):
            dy_lip = y - (by + 1)
            # Subtle 1px horizontal crag step below y=20 so vertical fissures jog naturally
            sx = (x - (1 if y > 20 else 0)) % 32
            b_idx = sx // 8
            lx = sx % 8
            bw = 8
            shelf_y = 19 + (b_idx % 2) * 2

            if dy_lip == 0:
                col = stone[0] if lx > 1 else stone[1]
            elif lx == bw - 1:
                col = stone[0] if y < 25 else kaw[0]
            elif y == shelf_y and 1 <= lx <= bw - 3:
                col = stone[4] if lx <= bw // 2 else stone[3]
            elif y == shelf_y + 1 and 1 <= lx <= bw - 3:
                col = stone[1] if lx <= bw // 2 else stone[0]
            elif lx == 0:
                col = stone[4] if y < shelf_y else stone[3]
            elif lx <= bw // 2 - 1:
                band = (y // 3 + b_idx) % 3
                if y >= 26:
                    col = kaw[3] if band != 0 else stone[2]
                else:
                    col = stone[3] if band != 0 else stone[2]
            elif lx == bw // 2:
                col = stone[2] if y < 24 else kaw[2]
            else:
                col = stone[1] if y < 23 else kaw[1]

            if y >= 29 and lx >= bw - 2:
                col = kaw[0] if y == 31 else stone[0]
            c.px(x, y, col)

    # Angular diagonal rock clefts & tiny clinging moss tufts on mid-cliff ledges
    for cx, cy in [(3, 14), (4, 15), (11, 13), (12, 14), (19, 15), (20, 16), (27, 13), (28, 14)]:
        c.px(cx, cy, stone[1])
        c.px(cx - 1, cy, stone[4])
    for mx, my in [(9, 20), (10, 20), (25, 20), (26, 20)]:
        c.px(mx, my, moss[2])
        c.px(mx, my - 1, moss[3])

    return c


# ==============================================================================
# 5. mu-terrain-lotus-water.png (48x48, 3x3 pond tile block with stone rim)
# ==============================================================================
def build_lotus_water() -> Canvas:
    c = Canvas(48, 48)
    teal = R["teal"]
    glass = R["glass"]
    navy = R["navy"]
    stone = R["stone"]
    kaw = R["kawara"]
    moss = R["moss"]
    lawn = R["lawn"]
    fol = R["foliage"]
    mid = R["midori"]
    pink = R["pink"]
    wh = R["white"]
    yel = R["yellow"]

    # 1) Smooth radial/organic jade-emerald pond basin water (zero rectangular rings!)
    for y in range(48):
        for x in range(48):
            rx_n = (x - 23.5) / 20.5
            ry_n = (y - 25.5) / 19.0
            r2 = rx_n * rx_n + ry_n * ry_n
            wave = (
                math.sin(x * 0.28 + math.sin(y * 0.3) * 0.8) * 0.45
                + math.cos(y * 0.36 - x * 0.12) * 0.35
            )
            # Extra north-wall overhang shadow right below north stone wall (y=7..9)
            if y <= 8 or x <= 4 or x >= 43 or y >= 43:
                col = navy[0] if y <= 8 else teal[0]
            elif r2 > 0.86:
                col = teal[0] if wave < 0.2 else glass[1]
            elif r2 > 0.52:
                col = teal[1] if wave < 0.15 else glass[2]
            else:
                if wave > 0.32:
                    col = teal[3]
                elif wave > -0.22:
                    col = teal[2]
                else:
                    col = glass[2]
            c.px(x, y, col)

    # 2) Carved 3/4 Stone Rim Border around all 4 sides (100% opaque)
    # North rim: top dressed stone coping y=0..3 + visible 3/4 vertical inner pond wall y=4..6
    for x in range(48):
        joint = x in (0, 11, 23, 35, 47)
        for y in range(0, 4):
            if joint:
                col = kaw[1] if y > 0 else stone[2]
            elif y == 0:
                col = stone[6] if x % 4 != 0 else stone[5]
            elif y == 3:
                col = stone[3]
            else:
                col = stone[5] if (x + y) % 5 != 0 else kaw[6]
            c.px(x, y, col)
        c.px(x, 4, kaw[1] if joint else stone[2])
        c.px(x, 5, stone[0] if joint else kaw[2])
        c.px(x, 6, navy[0] if x % 4 == 0 else teal[0])

    # South rim: y=44..47
    for x in range(48):
        joint = x in (0, 12, 24, 36, 47)
        c.px(x, 44, stone[3] if joint else stone[6])
        c.px(x, 45, kaw[2] if joint else stone[5])
        c.px(x, 46, stone[1] if joint else stone[3])
        c.px(x, 47, kaw[0] if joint else stone[1])

    # West & East stone coping rims (x=0..3 and x=44..47)
    for y in range(3, 46):
        joint = y in (12, 24, 36)
        for x in range(0, 4):
            if joint:
                col = kaw[1]
            elif x == 0:
                col = stone[6]
            elif x == 3:
                col = stone[2] if y > 6 else stone[3]
            else:
                col = stone[5] if (x + y) % 4 != 0 else stone[4]
            c.px(x, y, col)
        for x in range(44, 48):
            if joint:
                col = kaw[1]
            elif x == 44:
                col = stone[5]
            elif x == 47:
                col = stone[2]
            else:
                col = stone[4] if (x + y) % 4 != 0 else kaw[5]
            c.px(x, y, col)

    # Corner stone miter blocks + pond-edge moss tufts
    for bx, by in [(0, 0), (44, 0), (0, 44), (44, 44)]:
        c.rect(bx, by, bx + 3, by + 3, stone[4])
        c.hline(bx, bx + 3, by, stone[6])
        c.vline(bx, by, by + 3, stone[6])
        c.hline(bx, bx + 3, by + 3, stone[2])
        c.vline(bx + 3, by, by + 3, stone[2])
    for mx, my in [(4, 3), (5, 3), (42, 3), (43, 4), (3, 18), (44, 30), (14, 44), (38, 44)]:
        c.px(mx, my, moss[3])
        c.px(mx + 1 if mx < 46 else mx - 1, my, moss[2])

    # 3) Shimmering horizontal water ripple highlights
    ripples = [
        (8, 11, 5, teal[4], glass[5]),
        (18, 10, 4, teal[3], teal[4]),
        (36, 11, 5, teal[3], teal[4]),
        (8, 38, 6, teal[3], teal[4]),
        (20, 40, 6, teal[4], glass[5]),
        (37, 23, 4, teal[3], glass[4]),
    ]
    for rx, ry, rlen, c1, c2 in ripples:
        for i in range(rlen):
            c.px(rx + i, ry, c2 if 1 <= i <= rlen - 2 else c1)

    # 4) Two floating round 3/4 foreshortened lotus pads (foliage / lawn)
    def draw_lotus_pad(cx: int, cy: int, rx: int, ry: int, notch_dir: tuple[int, int]) -> None:
        nx, ny = notch_dir

        def in_notch(vx: int, vy: int) -> bool:
            dot = vx * nx + vy * ny
            return dot > 1 and abs(vx * ny - vy * nx) <= max(1, dot // 2)

        # Subtle water ripple & cast shadow ONLY under actual leaf blade (not inside V-notch!)
        for y in range(cy - ry - 1, cy + ry + 3):
            for x in range(cx - rx - 1, cx + rx + 3):
                vx_s, vy_s = x - (cx + 1), y - (cy + 1)
                dx_s = vx_s / (rx + 0.35)
                dy_s = vy_s / (ry + 0.35)
                if dx_s * dx_s + dy_s * dy_s <= 1.0 and not in_notch(vx_s, vy_s):
                    c.px(x, y, teal[0])

        # Lotus pad leaf blade
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                vx, vy = x - cx, y - cy
                dx = vx / (rx + 0.35)
                dy = vy / (ry + 0.35)
                dist2 = dx * dx + dy * dy
                if dist2 > 1.0 or in_notch(vx, vy):
                    continue
                if dist2 > 0.72:
                    col = fol[6] if (vx + vy * 2 < 0) else lawn[1]
                elif (vx + vy) < -2:
                    col = lawn[4]
                elif (vx + vy) > 3:
                    col = lawn[2]
                else:
                    col = lawn[3]
                c.px(x, y, col)

        # Navel center & delicate radial veins
        c.px(cx, cy, mid[6])
        for vx, vy in [(-3, -1), (-2, 2), (2, 2), (-4, 0), (0, -2)]:
            if abs(vx) < rx and abs(vy) < ry and not in_notch(vx, vy):
                c.px(cx + vx, cy + vy, fol[5])

    # Pad 1 (larger, left-center) with notch facing upper-left + dew pearl
    draw_lotus_pad(15, 26, rx=7, ry=5, notch_dir=(-1, -1))
    c.px(17, 25, glass[6])
    # Gentle horizontal ripple arc south of Pad 1
    c.hline(12, 18, 33, teal[4])

    # Pad 2 (medium, lower-right) with notch facing upper-right
    draw_lotus_pad(33, 33, rx=6, ry=4, notch_dir=(1, -1))
    c.hline(31, 36, 39, teal[4])

    # 5) Blooming pink / white sacred Jianghu lotus flower floating cleanly at (29, 17)
    fx, fy = 29, 17
    # Soft compact water shadow & pink petal reflection right beneath flower cup
    c.hline(fx - 3, fx + 3, fy + 4, teal[0])
    c.hline(fx - 2, fx + 2, fy + 5, pink[2])
    # Outer spreading lotus petals (pink[2..4])
    outer_petals = [
        (-5, 1, pink[3]), (-4, 2, pink[2]), (5, 1, pink[2]), (4, 2, pink[2]),
        (-4, 0, pink[4]), (4, 0, pink[3]),
        (-3, 3, pink[2]), (-2, 3, pink[3]), (0, 3, pink[3]), (2, 3, pink[2]), (3, 3, pink[2]),
        (-3, -2, pink[4]), (3, -2, pink[3]), (0, -3, wh[5]),
    ]
    for dx, dy, col in outer_petals:
        c.px(fx + dx, fy + dy, col)
    # Inner cupped petals (pink[4..5] -> white[5..6] tips)
    for dy in range(-2, 3):
        for dx in range(-3, 4):
            if abs(dx) + abs(dy) <= 4:
                if dy <= -1:
                    col = wh[6] if dx <= 0 else wh[5]
                elif dy == 0:
                    col = pink[5] if abs(dx) >= 2 else wh[5]
                elif dy == 1:
                    col = pink[4] if dx <= 0 else pink[3]
                else:
                    col = pink[3]
                c.px(fx + dx, fy + dy, col)
    # Upright petal tips & golden stamen center
    c.px(fx - 2, fy - 3, wh[6])
    c.px(fx, fy - 4, wh[6])
    c.px(fx + 2, fy - 3, pink[5])
    c.px(fx - 1, fy, yel[5])
    c.px(fx, fy, yel[4])
    c.px(fx + 1, fy, yel[3])
    c.px(fx, fy - 1, yel[5])

    return c


# ==============================================================================
# 6. mu-prop-arch-bridge.png (64x48, 4x3 curved vermilion & white-marble bridge)
# ==============================================================================
def build_arch_bridge() -> Canvas:
    c = Canvas(64, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    stone = R["stone"]
    kaw = R["kawara"]
    pav = R["pavement"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    cedar = R["cedar"]
    wood = R["wood"]
    kuro = R["kuro"]
    teal = R["teal"]
    moss = R["moss"]

    # Smooth 3/4 arch lift across x=0..63 (0px at east/west approaches -> 3px at center crown)
    # Walkable east-west deck sits squarely across y=16..35!
    def arch_lift(x: int) -> int:
        d = min(x, 63 - x)
        if d < 7:
            return 0
        if d < 15:
            return 1
        if d < 23:
            return 2
        return 3

    deck_top = [19 - arch_lift(x) for x in range(64)]  # 19 at ends -> 16 at crown
    deck_bot = [34 - arch_lift(x) for x in range(64)]  # 34 at ends -> 31 at crown

    def masonry_bot(x: int) -> int:
        d_edge = min(x, 63 - x)
        if d_edge == 0:
            return 41
        if d_edge == 1:
            return 43
        if d_edge == 2:
            return 44
        if 14 <= x <= 49:
            nx = (x - 31.5) / 18.5
            rise = int(round(8.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            return 45 - rise
        return 45

    # 1) North White-Marble Curb & Ornate Vermilion Lacquered Balustrade (far side)
    for x in range(64):
        dt = deck_top[x]
        c.px(x, dt - 2, wh[6] if x % 8 != 0 else wh[4])
        c.px(x, dt - 1, wh[4] if x % 8 != 0 else stone[3])

        r_top = dt - 8
        c.px(x, r_top - 1, red[0])           # Deep crimson-lacquer top edge
        c.px(x, r_top, red[5])               # Sunlit vermilion handrail top
        c.px(x, r_top + 1, red[3])           # Handrail side
        c.px(x, dt - 3, aka[2])              # Lower rail sill above marble curb

        # Carved Chinese vermilion lattice railing panels (rich crimson fretwork with subtle dark recesses)
        xm = x % 6
        for ry in range(r_top + 2, dt - 3):
            ry_rel = ry - (r_top + 2)
            if xm in (0, 3):
                col = red[3] if xm == 0 else aka[4]
            elif ry_rel == 1:
                col = red[4]
            else:
                col = red[1] if (xm + ry_rel) % 2 == 0 else aka[2]
            c.px(x, ry, col)

    # 6 North vermilion posts + carved white-marble plinths + golden lotus finials
    post_xs = [3, 14, 25, 36, 47, 58]
    for px in post_xs:
        dt = deck_top[px + 1]
        ptop = dt - 11
        c.px(px + 1, ptop - 2, red[0])
        c.px(px, ptop - 1, yel[3])
        c.px(px + 1, ptop - 1, yel[5])
        c.px(px + 2, ptop - 1, yel[2])
        c.hline(px, px + 2, ptop, yel[4])
        for py in range(ptop + 1, dt - 2):
            c.px(px, py, red[4])
            c.px(px + 1, py, red[3])
            c.px(px + 2, py, red[1])
        c.hline(px, px + 2, dt - 2, wh[6])
        c.hline(px, px + 2, dt - 1, wh[4])

    # 2) Cohesive Walkable East-West Stepped Flagstone & Timber-Inlaid Deck (y=16..35)
    step_riser_xs = {6, 14, 22, 41, 49, 57}
    for x in range(64):
        dt = deck_top[x]
        db = deck_bot[x]
        is_riser = x in step_riser_xs

        for y in range(dt, db + 1):
            rel_y = y - dt
            height_y = db - dt
            if rel_y == 0:
                col = stone[2]
            elif rel_y == 1:
                col = wh[6] if is_riser else wh[5]
            elif rel_y >= height_y - 1:
                col = wh[4]
            elif is_riser:
                # Crisp white-marble step risers climbing from both ends to the crown
                col = wh[6] if x < 32 else stone[3]
            elif (x - 1) in step_riser_xs and x < 32:
                col = kaw[6]
            elif (x + 1) in step_riser_xs and x > 32:
                col = kaw[3]
            else:
                # Cohesive dressed bluestone & warm cedar plank bridge treads across entire span
                if 28 <= x <= 35 and 4 <= rel_y <= height_y - 4:
                    # Subtle carved lotus-diamond stone centerpiece on crown
                    md = abs(x - 31.5) + abs(rel_y - height_y / 2.0)
                    if md < 1.6:
                        col = yel[4]
                    elif md < 3.1:
                        col = wh[6]
                    else:
                        col = kaw[5]
                elif rel_y in (2, height_y - 2):
                    # Inner pale stone border along deck edges
                    col = wh[4] if x % 4 != 0 else stone[3]
                else:
                    # Transverse seasoned cedar/bluestone deck planks with crisp joints
                    if x % 4 == 0:
                        col = wood[2]
                    elif x % 4 == 1:
                        col = cedar[5] if rel_y < height_y // 2 else cedar[4]
                    else:
                        col = cedar[4] if (x + rel_y) % 4 != 0 else cedar[3]
            c.px(x, y, col)

    # 3) Carved White-Marble Arched Masonry Side Parapet / Spandrel Wall (South 3/4 elevation)
    for x in range(64):
        db = deck_bot[x]
        mb = masonry_bot(x)
        curb_y0 = db + 1
        curb_y1 = db + 2

        c.px(x, curb_y0, wh[6] if x % 8 != 0 else wh[4])
        c.px(x, curb_y1, wh[4] if x % 8 != 0 else stone[3])

        for y in range(curb_y1 + 1, mb + 1):
            if 14 <= x <= 49 and y >= mb - 1:
                col = kuro[0] if y == mb else stone[1]
            elif 13 <= x <= 50 and mb - 3 <= y <= mb - 2:
                if 30 <= x <= 33:
                    col = wh[6] if y == mb - 3 else yel[4]
                else:
                    col = wh[6] if (x + y) % 3 != 0 else cw[4]
            elif y >= 43 and (x <= 13 or x >= 50):
                if y == mb:
                    col = kuro[1]
                elif y == 44 and x in (5, 6, 11, 52, 57, 58):
                    col = moss[2]
                elif y == 43:
                    col = teal[2] if x in (12, 13, 50, 51) else stone[3]
                else:
                    col = stone[2]
            else:
                course = (y - curb_y1) // 3
                is_hjoint = (y - curb_y1) % 3 == 0
                is_vjoint = (x + course * 4) % 8 == 0
                if is_hjoint:
                    col = stone[3] if y == curb_y1 + 1 else wh[2]
                elif is_vjoint:
                    col = wh[2]
                else:
                    col = wh[5] if (x + course) % 5 != 0 else cw[4]
            c.px(x, y, col)

    # Carved cloud-scroll relief panels on left & right marble spandrels
    for sx in (7, 53):
        sy = deck_bot[sx] + 5
        c.hline(sx, sx + 3, sy, pav[3])
        c.hline(sx, sx + 3, sy + 1, wh[6])
        c.px(sx + 1, sy + 2, stone[3])
        c.px(sx + 2, sy + 2, wh[5])

    # 4) South Vermilion Lacquered Balustrade & Golden-Finial Posts (near-side foreground)
    for x in range(64):
        db = deck_bot[x]
        sr_top = db - 5
        c.px(x, sr_top - 1, red[0])
        c.px(x, sr_top, red[5])
        c.px(x, sr_top + 1, red[3])
        c.px(x, db, aka[2])
        xm = x % 6
        for ry in range(sr_top + 2, db):
            if xm in (0, 3):
                col = red[3] if xm == 0 else aka[4]
            else:
                col = red[1] if (xm + ry) % 2 == 0 else aka[2]
            c.px(x, ry, col)

    for px in post_xs:
        db = deck_bot[px + 1]
        ptop = db - 8
        c.px(px + 1, ptop - 2, red[0])
        c.px(px, ptop - 1, yel[3])
        c.px(px + 1, ptop - 1, yel[5])
        c.px(px + 2, ptop - 1, yel[2])
        c.hline(px, px + 2, ptop, yel[4])
        for py in range(ptop + 1, db + 1):
            c.px(px, py, red[4])
            c.px(px + 1, py, red[3])
            c.px(px + 2, py, red[1])
        c.hline(px, px + 2, db + 1, wh[6])
        c.hline(px, px + 2, db + 2, wh[4])

    # Trim outer corners outside the bridge silhouette cleanly to TRANSPARENT
    c.clear_rect(0, 0, 2, 10)
    c.clear_rect(61, 0, 63, 10)
    c.clear_rect(0, 42, 1, 47)
    c.clear_rect(62, 42, 63, 47)
    for y in range(45, 48):
        c.px(2, y, TRANSPARENT)
        c.px(61, y, TRANSPARENT)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    builders = [
        ("mu-terrain-grass-lush.png", build_grass_lush, True),
        ("mu-terrain-dirt-path.png", build_dirt_path, True),
        ("mu-terrain-bluestone-court.png", build_bluestone_court, True),
        ("mu-terrain-cliff-rock.png", build_cliff_rock, True),
        ("mu-terrain-lotus-water.png", build_lotus_water, True),
        ("mu-prop-arch-bridge.png", build_arch_bridge, False),
    ]

    with tempfile.TemporaryDirectory() as tmp:
        stage_dir = Path(tmp)
        all_ok = True
        for filename, fn, must_be_full_opaque in builders:
            canvas = fn()
            staged = stage_dir / filename
            canvas.to_image().save(staged)
            rep = verify_sprite(staged, allowed, forbid_pure_black=True)
            expected_opaque = rep.width * rep.height
            opaque_ok = (
                rep.opaque_pixels == expected_opaque
                if must_be_full_opaque
                else rep.opaque_pixels < expected_opaque
            )
            ok = rep.ok and opaque_ok
            status = "PASS" if ok else f"FAIL({'; '.join(rep.errors)} opaque_ok={opaque_ok})"
            print(
                f"{filename:34s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:4d}/{expected_opaque:<4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
            )
            if not ok:
                all_ok = False
        if not all_ok:
            raise SystemExit(1)
        for filename, _, _ in builders:
            shutil.copy2(stage_dir / filename, OUT_DIR / filename)


if __name__ == "__main__":
    main()
