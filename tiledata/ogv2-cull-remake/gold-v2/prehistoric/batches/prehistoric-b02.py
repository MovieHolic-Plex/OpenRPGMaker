#!/usr/bin/env python3
"""Bespoke gold-standard pixel art generator for micro-batch prehistoric-b02 (10 items).

Tileset: prehistoric
Locked palette: harness/object-gen-v2/palettes/prehistoric.json
Zero shared box templates — every item is individually hand-crafted with organic 3/4 geometry.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "prehistoric-b02_out"

TRANSPARENT = (0, 0, 0, 0)


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    """Direct integer-coordinate RGBA pixel buffer with strictly binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hspan(self, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vspan(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0
                ny = (y - cy) / ry if ry > 0 else 0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def stamp_grid(self, ox: int, oy: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch != " ":
                    self.set(ox + dx, oy + dy, cmap[ch])

    def outline_opaque(self, dark_col: tuple[int, int, int, int], y_min: int = 0, y_max: int = 999) -> None:
        """Add clean 4-neighbor dark outline around existing opaque clusters without isolated confetti."""
        to_set: list[tuple[int, int]] = []
        for y in range(max(0, y_min), min(self.h, y_max + 1)):
            for x in range(self.w):
                if self.px[x, y][3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[nx, ny][3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.px[x, y] = dark_col

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


def draw_leaf_blade(
    c: Canvas,
    spine: list[tuple[int, int]],
    spine_col: tuple[int, int, int, int],
    hi_col: tuple[int, int, int, int],
    mid_col: tuple[int, int, int, int],
    lo_col: tuple[int, int, int, int],
    dark_col: tuple[int, int, int, int],
    width: int = 2,
    serrate: bool = True,
) -> None:
    """Draw a cohesive, connected serrated frond blade with zero stray 1px confetti."""
    # Interpolate spine into 4-connected or 8-connected dense path
    dense: list[tuple[int, int]] = []
    for i in range(len(spine) - 1):
        x0, y0 = spine[i]
        x1, y1 = spine[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps):
            px = int(round(x0 + (x1 - x0) * s / steps))
            py = int(round(y0 + (y1 - y0) * s / steps))
            if not dense or dense[-1] != (px, py):
                dense.append((px, py))
    if not dense or dense[-1] != spine[-1]:
        dense.append(spine[-1])

    n = len(dense)
    body_pixels: list[tuple[int, int, tuple[int, int, int, int]]] = []
    for i, (px, py) in enumerate(dense):
        p0 = dense[max(0, i - 1)]
        p1 = dense[min(n - 1, i + 1)]
        vx, vy = p1[0] - p0[0], p1[1] - p0[1]
        mag = max(0.001, math.hypot(vx, vy))
        nx, ny = -vy / mag, vx / mag
        frac = i / max(1, n - 1)
        if frac < 0.10 or frac > 0.90:
            w_cur = 1
        elif frac > 0.72:
            w_cur = max(1, width - 1)
        else:
            w_cur = width

        for side in (-1, 1):
            # Serrated sawtooth edge: every 2nd step extends 1px further, connected to base!
            tooth = w_cur if (not serrate or (i + (0 if side < 0 else 1)) % 2 == 0) else max(1, w_cur - 1)
            for s in range(1, tooth + 1):
                # Continuous line from spine out to leaflet tip so zero holes!
                tx = int(round(px + (nx * side + 0.25 * (vx / mag)) * s))
                ty = int(round(py + (ny * side + 0.25 * (vy / mag)) * s))
                upper = (ty < py) or (tx < px and ty <= py)
                col = hi_col if (upper and s <= max(1, tooth - 1)) else (mid_col if upper or s == 1 else lo_col)
                body_pixels.append((tx, ty, col))
                # Fill bridge pixel to spine if diagonal jump occurred
                bx = (px + tx) // 2
                by = (py + ty) // 2
                body_pixels.append((bx, by, mid_col if upper else lo_col))

    # Stamp dark silhouette cradle 1px below/around blade first so overlapping fronds separate cleanly!
    for bx, by, _ in body_pixels:
        c.set_if_empty(bx, by + 1, dark_col)
        c.set_if_empty(bx - 1, by, dark_col)
        c.set_if_empty(bx + 1, by, dark_col)
        c.set_if_empty(bx, by - 1, dark_col)
    for px, py in dense:
        c.set_if_empty(px, py + 1, dark_col)
        c.set_if_empty(px, py - 1, dark_col)

    for bx, by, col in body_pixels:
        c.set(bx, by, col)
    for i, (px, py) in enumerate(dense):
        c.set(px, py, spine_col if i < n - 1 else mid_col)


# ---------------------------------------------------------------------------
# 1. ph-cycad (32x48) — 소철 (굵은 비늘 줄기 + 뻣뻣한 잎)
# ---------------------------------------------------------------------------
def build_ph_cycad(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 48)
    kuro = P["kuro"]
    darkw = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    cha = P["cha"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]
    yel = P["yellow"]
    ora = P["orange"]

    # Ground contact shadow & rootlets
    c.ellipse_fill(16.0, 44.0, 10.5, 2.8, kuro[0])
    c.ellipse_fill(15.5, 43.2, 8.5, 2.0, darkw[0])
    for rx, ry, rc in [
        (7, 43, wood[1]), (8, 43, wood[2]), (9, 44, darkw[2]),
        (12, 45, wood[2]), (19, 45, darkw[2]), (22, 44, darkw[1]),
        (24, 43, kuro[1]), (10, 43, cedar[2]), (21, 43, wood[1]),
    ]:
        c.set(rx, ry, rc)

    # Stout barrel-shaped armored cycad caudex (trunk), y=24..43
    trunk_spans = {
        24: (11, 20), 25: (10, 21), 26: (10, 21),
        27: (9, 22), 28: (9, 22), 29: (9, 22),
        30: (8, 23), 31: (8, 23), 32: (8, 23), 33: (8, 23), 34: (8, 23), 35: (8, 23),
        36: (9, 22), 37: (9, 22), 38: (9, 22), 39: (9, 22),
        40: (10, 21), 41: (10, 21), 42: (10, 21), 43: (11, 20),
    }
    for y, (x0, x1) in trunk_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.set(x, y, darkw[0] if x == x1 else darkw[1])
            else:
                t = (x - x0) / max(1, (x1 - x0))
                if t < 0.32:
                    c.set(x, y, cedar[3])
                elif t < 0.62:
                    c.set(x, y, wood[3])
                elif t < 0.82:
                    c.set(x, y, wood[2])
                else:
                    c.set(x, y, darkw[2])

    # Diamond leaf-scar armor scales across trunk
    for row_idx, sy in enumerate(range(27, 43, 3)):
        x_shift = 2 if (row_idx % 2 == 1) else 0
        for sx in range(9 + x_shift, 22, 4):
            x0, x1 = trunk_spans.get(sy, (10, 21))
            if sx - 1 <= x0 or sx + 1 >= x1:
                continue
            t = (sx - x0) / max(1, (x1 - x0))
            if sy <= 29:
                hi = wood[3] if t < 0.5 else wood[2]
                md = wood[2] if t < 0.5 else darkw[2]
                lo = darkw[1]
            else:
                if t < 0.38:
                    hi, md, lo = cha[5], cedar[3], darkw[2]
                elif t < 0.68:
                    hi, md, lo = cedar[4], wood[3], darkw[1]
                else:
                    hi, md, lo = wood[3], darkw[3], darkw[0]
            c.set(sx, sy - 1, hi)
            c.set(sx - 1, sy, hi)
            c.set(sx, sy, md)
            c.set(sx + 1, sy, lo)
            c.set(sx - 1, sy + 1, darkw[1])
            c.set(sx, sy + 1, darkw[0])
            c.set(sx + 1, sy + 1, darkw[0])

    # Solid deep-shadow rosette basin at top of trunk (prevents any sky holes inside crown!)
    c.ellipse_fill(15.5, 17.5, 8.2, 6.2, fol[0])
    c.ellipse_fill(15.5, 17.5, 6.8, 4.8, fol[1])

    # 1) Rear/North cycad fronds (arching up and outward with organic asymmetry & pointed tips)
    draw_leaf_blade(c, [(14, 15), (11, 10), (8, 6), (5, 4)], mid[5], grn[4], fol[4], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(16, 15), (15, 10), (16, 6), (17, 3)], mid[5], grn[4], fol[4], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(18, 15), (21, 10), (24, 6), (27, 4)], fol[4], fol[4], fol[3], fol[1], fol[0], width=2)

    # 2) Wide lateral stiff cycad fronds (arching out left & right)
    draw_leaf_blade(c, [(13, 16), (9, 13), (5, 11), (2, 12)], mid[6], grn[5], grn[4], fol[3], fol[0], width=2)
    draw_leaf_blade(c, [(19, 16), (23, 13), (27, 11), (30, 12)], mid[4], fol[4], fol[3], fol[1], fol[0], width=2)

    draw_leaf_blade(c, [(13, 18), (8, 17), (4, 18), (2, 20)], mid[6], grn[5], grn[4], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(19, 18), (24, 17), (28, 18), (30, 20)], fol[4], fol[4], fol[3], fol[1], fol[0], width=2)

    # 3) Central golden-ochre seed cone (megastrobilus) sitting inside the 3/4 rosette bowl!
    c.ellipse_fill(15.5, 16.5, 4.2, 3.8, fol[0])
    cone_rows = [
        "..oo..",
        ".oyYo.",
        "oYYCco",
        "oYyCbo",
        "oycCbo",
        ".ocbo.",
    ]
    c.stamp_grid(13, 13, cone_rows, {
        "o": darkw[0],
        "b": cha[1],
        "c": cha[4],
        "C": ora[3],
        "y": yel[3],
        "Y": yel[5],
    })

    # 4) Front-drooping stiff cycad fronds cascading forward over upper trunk!
    draw_leaf_blade(c, [(13, 20), (10, 22), (6, 25), (3, 28)], mid[5], grn[5], grn[3], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(18, 20), (21, 22), (25, 25), (28, 28)], mid[4], grn[3], fol[3], fol[1], fol[0], width=2)
    draw_leaf_blade(c, [(15, 20), (13, 24), (11, 27), (10, 30)], mid[5], grn[4], fol[4], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(17, 20), (19, 24), (20, 27), (21, 30)], mid[4], fol[4], fol[3], fol[1], fol[0], width=2)

    return c


# ---------------------------------------------------------------------------
# 2. ph-dead-tree (32x48) — 타 죽은 고목 (화산)
# ---------------------------------------------------------------------------
def build_ph_dead_tree(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 48)
    kuro = P["kuro"]
    asp = P["asphalt"]
    stone = P["stone"]
    cedar = P["cedar"]
    darkw = P["darkwood"]
    wood = P["wood"]
    red = P["red"]
    ora = P["orange"]
    yel = P["yellow"]

    # Ground shadow & volcanic basalt stones at base
    c.ellipse_fill(16.0, 43.5, 11.8, 3.0, kuro[0])
    c.ellipse_fill(15.5, 43.0, 9.2, 2.0, darkw[0])
    for bx, by, bc in [
        (5, 43, stone[3]), (6, 43, stone[4]), (6, 44, kuro[1]),
        (25, 42, stone[3]), (26, 42, asp[2]), (26, 43, kuro[0]),
        (14, 45, asp[3]), (15, 45, stone[2]), (21, 45, asp[3]),
    ]:
        c.set(bx, by, bc)

    # Two-pass limb sculptor: Pass 1 stamps dark bark silhouette, Pass 2 sculpts 3D ash-bleached & charred wood!
    all_limbs: list[list[tuple[int, int, float]]] = [
        # Gnarled clawed roots gripping volcanic ground
        [(13, 39, 2.2), (10, 41, 1.8), (7, 42, 1.4), (5, 43, 1.1)],
        [(14, 40, 2.1), (12, 42, 1.7), (11, 44, 1.4), (9, 45, 1.0)],
        [(18, 39, 2.2), (20, 41, 1.8), (23, 43, 1.4), (25, 44, 1.1)],
        [(19, 38, 1.9), (23, 40, 1.5), (26, 41, 1.2)],
        # Twisted S-curved main trunk (y=17..40)
        [
            (16, 40, 4.7), (16, 37, 4.3), (15, 34, 4.1), (14, 31, 4.0),
            (15, 28, 3.9), (16, 25, 3.8), (16, 21, 3.5), (15, 18, 3.1),
        ],
        # Major crooked left bough & jagged dead forks
        [(13, 21, 2.5), (10, 19, 2.2), (8, 16, 1.9), (5, 13, 1.5), (2, 10, 1.1)],
        [(8, 16, 1.7), (8, 12, 1.4), (7, 8, 1.2), (5, 5, 1.0)],
        [(12, 28, 1.9), (8, 26, 1.6), (5, 25, 1.3), (3, 26, 1.0)],
        # Central volcano-shattered dead spire
        [(15, 18, 2.6), (15, 14, 2.2), (14, 10, 1.8), (13, 6, 1.5), (12, 3, 1.1)],
        [(15, 12, 1.7), (18, 9, 1.4), (20, 6, 1.1)],
        # Major twisted right limb & claw sub-branches
        [(17, 23, 2.5), (20, 21, 2.1), (23, 18, 1.8), (26, 15, 1.5), (29, 11, 1.1)],
        [(23, 19, 1.6), (26, 20, 1.3), (29, 22, 1.0)],
        [(21, 19, 1.5), (22, 15, 1.2), (23, 11, 1.0)],
    ]

    dense_samples: list[tuple[int, int, float]] = []
    for pts in all_limbs:
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                dense_samples.append((
                    int(round(x0 + (x1 - x0) * t)),
                    int(round(y0 + (y1 - y0) * t)),
                    r0 + (r1 - r0) * t,
                ))

    # Pass 1: Outer charcoal silhouette ring
    for px, py, rad in dense_samples:
        ir = int(math.ceil(rad)) + 1
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if math.hypot(dx, dy) <= rad + 0.35:
                    c.set(px + dx, py + dy, darkw[0] if (dx < 0 and dy <= 0) else kuro[0])

    # Pass 2: Inner 3D cylindrical scorched deadwood & pale volcanic ash bark highlights (never overwritten by outline!)
    for px, py, rad in dense_samples:
        inner_r = max(0.55, rad - 0.55)
        ir = int(math.ceil(inner_r))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if math.hypot(dx, dy) <= inner_r:
                    shade = (dx + dy * 0.65) / max(0.85, inner_r)
                    if shade < -0.30:
                        col = stone[4]   # pale volcanic ash highlight on upper-left bark
                    elif shade < 0.12:
                        col = cedar[3]   # weathered scorched wood mid-light
                    elif shade < 0.48:
                        col = wood[2]    # charred brown-gray
                    else:
                        col = darkw[1]   # deep soot underside
                    c.set(px + dx, py + dy, col)

    # Deep vertical charcoal bark fissures for rugged deadwood grain
    for fx, fy in [
        (12, 29), (12, 30), (13, 34), (13, 35), (14, 38),
        (17, 27), (18, 31), (18, 32), (17, 36), (14, 14), (14, 15),
        (9, 18), (10, 18), (20, 20), (21, 19),
    ]:
        c.set(fx, fy, darkw[0])

    # 3/4 splintered cross-sections & smoldering branch tips
    c.set(12, 3, yel[3])
    c.set(13, 3, ora[3])
    c.set(20, 6, ora[3])
    c.set(3, 26, ora[4])
    c.set(4, 26, red[3])
    c.set(29, 11, red[3])

    # Dramatic glowing volcanic magma/ember fissure split down the hollow charred trunk!
    # Rim the cleft in dark charred soot first so the glowing embers blaze with high contrast
    for y in range(21, 36):
        c.set(14, y, darkw[0])
        c.set(17, y, darkw[0])
    ember_crack = [
        (15, 21, red[2]), (15, 22, red[3]), (16, 22, red[2]),
        (15, 23, ora[3]), (16, 23, red[3]),
        (15, 24, yel[4]), (16, 24, ora[4]),
        (14, 25, red[3]), (15, 25, yel[5]), (16, 25, red[3]),
        (14, 26, ora[3]), (15, 26, ora[5]), (16, 26, red[2]),
        (15, 27, yel[5]), (16, 27, ora[4]),
        (15, 28, ora[4]), (16, 28, red[3]),
        (14, 29, red[3]), (15, 29, ora[5]),
        (15, 30, yel[5]), (16, 30, ora[3]),
        (15, 31, ora[4]), (16, 31, red[3]),
        (15, 32, ora[3]), (16, 32, red[2]),
        (15, 33, red[3]), (16, 34, red[2]),
        # Upper fork smoldering hollow knot
        (14, 16, darkw[0]), (16, 16, darkw[0]),
        (15, 15, red[3]), (15, 16, ora[5]), (15, 17, red[3]),
    ]
    for ex, ey, ecol in ember_crack:
        c.set(ex, ey, ecol)

    return c


# ---------------------------------------------------------------------------
# 3. ph-dino-skull (48x32) — 공룡 머리뼈 화석
# ---------------------------------------------------------------------------
def build_ph_dino_skull(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    darkw = P["darkwood"]
    wood = P["wood"]
    soil = P["soil"]
    stone = P["stone"]
    crm = P["cream"]
    yel = P["yellow"]
    moss = P["moss"]
    fol = P["foliage"]

    # Grounded shadow & prehistoric excavation earth bed (y=23..30)
    c.ellipse_fill(24.0, 27.0, 20.5, 3.6, kuro[0])
    c.ellipse_fill(23.5, 26.2, 18.0, 2.8, soil[0])
    for sx, sy, scol in [
        (5, 26, soil[2]), (6, 26, soil[3]), (7, 27, soil[1]),
        (11, 28, soil[2]), (12, 28, soil[3]), (16, 29, soil[2]),
        (25, 29, soil[2]), (26, 29, soil[3]), (34, 28, soil[2]),
        (39, 27, stone[2]), (40, 27, stone[3]), (41, 28, stone[1]),
        (42, 26, soil[2]), (8, 25, stone[3]), (9, 25, stone[2]),
    ]:
        c.set(sx, sy, scol)

    # Lower mandible (heavy fossilized T-Rex jawbone resting tilted in soil, x=6..41, y=21..28)
    jaw_rows = [
        "....ooBBBBBBBBBBBBbbb..............",
        "..ooBBLLLLLLLLbbb..ootttt..tt.t....",
        ".oBBLLLmmmmmmbbbbboBBBBLLLLLLLLbbo.",
        ".oBLmmmssssssmmmmmBBLLLmmmmmmmmmmbo",
        "..oBmmssddddssmmmmmmssssssssssssbbo",
        "...ooBssssssssmmmmssssoossssssbboo.",
        ".....ooooooooobbbbbooo..ooooooo....",
    ]
    c.stamp_grid(6, 21, jaw_rows, {
        "o": darkw[0],
        "b": crm[1],
        "s": crm[2],
        "m": crm[3],
        "L": crm[4],
        "B": crm[5],
        "t": yel[4],
        "d": darkw[1],
    })

    # Upper cranium & robust snout with organic anatomical squamosal notch at rear-left (no flat left wall!)
    # and distinct 3/4 sunlit dorsal skull roof (y=3..10) + shaded brow ridge (y=10..11) + lateral face (y=11..20)
    skull_rows = [
        ".....oooooooooooo...........................",
        "...ooHHHHHHHHHHHHoooo.......................",
        "..oHHWWWWWWWWWWWWHHHHo......................",
        ".oHWWWWWfffffWWWWWWWWHoooo..................",
        "oHHWWWWffdddfWWWWWWWHHHHHHoooooo............",
        "oHWWWWWWfffffWWWWWWWHWWWWWWWWWWWHoooo.......",
        ".oHWWWWWWWWWWWWWWWWWHWWWWWWWWWWWWWWWWHooo...",
        "..oBLLLLLLLLLLLLLLLLfLLLLLLLLLLLLLLLLWWWHoo.",
        ".oBBmmmmmmmBBBBBBBBmmmmmmBBBBBBBmmmmmmLLLWWHo",
        "oBmmddddmmBBooooooBBmmmmBooooooBBmmmmmmddLHo",
        "oBmmdssddmBo......oBmmmBo......oBBmmmmdddLHo",
        "oBmmdssddmBo......oBmmmBo...ss..oBmmmmmmLLHo",
        ".oBmddddmmBo.....ooBmmmBo..sdds.oBmmmmmmLLBo",
        ".oBmmmmmmmBBoooooBBmmmmBBoo.ss.ooBmmmmmmmBBo",
        "..oBmmmmmmmmBBBBBBmmmmmmmBBBBBBBBmmmmmmmssBo",
        "..oBmmmmssssmmmmmmmmmmssssssssmmmmmmssssssBo",
        "...oBBssssssssmmmmmmssssssssssssmmsssssssBo.",
        "....ooBBBBooooooooooooooooooooooooBBBBBBoo..",
    ]
    c.stamp_grid(3, 3, skull_rows, {
        "o": darkw[0],
        "s": crm[2],
        "m": crm[3],
        "L": crm[4],
        "B": crm[5],
        "H": crm[5],
        "W": crm[6],
        "f": yel[3],
        "d": darkw[1],
    })

    # 1) Lateral temporal fenestra (x=7..10, y=12..16)
    for y in range(12, 17):
        for x in range(7, 11):
            c.set(x, y, darkw[0] if x < 10 else wood[1])
    c.set(8, 16, crm[1])
    c.set(9, 16, crm[2])

    # 2) Keyhole Orbit / Eye socket (x=14..20, y=12..16) with bright supraorbital brow ridge
    c.hspan(11, 14, 20, crm[6])
    for y in range(12, 17):
        for x in range(14, 21):
            if (x == 14 and y == 16) or (x == 20 and y == 12):
                continue
            c.set(x, y, darkw[0])
    c.vspan(19, 13, 16, darkw[2])
    c.hspan(16, 15, 19, crm[1])

    # 3) Antorbital fenestra (x=27..34, y=12..16)
    for y in range(12, 17):
        for x in range(27, 35):
            if (x == 27 and y == 12) or (x == 34 and y >= 15):
                continue
            c.set(x, y, darkw[0])
    c.hspan(16, 28, 33, crm[1])
    c.set(31, 14, wood[2])
    c.set(31, 15, crm[1])

    # 4) Deep nostril cavity (naris) near front of snout (x=40..42, y=12..14)
    c.set(40, 12, darkw[0])
    c.set(41, 12, darkw[0])
    c.set(40, 13, darkw[0])
    c.set(41, 13, darkw[1])
    c.set(42, 13, darkw[0])

    # Second dorsal supratemporal fossa & weathered cranial sutures on top skull table
    for x, y, col in [
        (17, 6, yel[3]), (18, 6, crm[2]), (19, 6, crm[2]),
        (17, 7, crm[2]), (18, 7, darkw[2]), (19, 7, crm[3]),
        (14, 5, crm[3]), (15, 6, crm[2]), (15, 7, crm[3]),
        (24, 8, crm[3]), (25, 9, crm[2]), (26, 9, crm[3]),
        (32, 9, crm[4]), (33, 10, crm[2]), (34, 11, crm[3]),
        (38, 10, yel[4]), (39, 10, yel[4]),
    ]:
        c.set(x, y, col)

    # Serrated curved ivory T-Rex maxillary fangs overhanging the dark jaw gap
    teeth = [
        (20, 20, 2), (22, 20, 3), (25, 20, 4), (26, 20, 3),
        (29, 20, 4), (30, 20, 2), (33, 20, 3), (36, 20, 3),
        (39, 20, 2), (41, 19, 2),
    ]
    for tx, ty, tlen in teeth:
        for dy in range(tlen):
            c.set(tx, ty + dy, yel[3] if dy == 0 else (crm[6] if dy == tlen - 1 else crm[5]))
        c.set_if_empty(tx + 1, ty + tlen - 1, darkw[0])

    # Prehistoric moss tufts clinging to skull base
    for mx, my, mc in [
        (6, 23, moss[3]), (7, 23, fol[4]), (8, 24, moss[2]),
        (5, 24, fol[3]), (6, 24, fol[2]), (7, 25, fol[1]),
        (36, 27, fol[3]), (37, 27, moss[3]), (37, 28, fol[1]),
    ]:
        c.set(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 4. ph-dolmen (48x32) — 고인돌
# ---------------------------------------------------------------------------
def build_ph_dolmen(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    ink = P["ink"]
    stone = P["stone"]
    flag = P["flagstone"]
    pav = P["pavement"]
    moss = P["moss"]
    fol = P["foliage"]
    aka = P["aka"]
    crm = P["cream"]

    # Wide grounded megalith shadow
    c.ellipse_fill(24.0, 27.2, 20.5, 3.5, kuro[0])
    c.ellipse_fill(24.0, 26.2, 16.5, 2.8, ink[0])

    # Dark burial chamber interior & recessed rear stone slab
    for y in range(17, 28):
        for x in range(14, 34):
            c.set(x, y, kuro[0] if y < 25 else ink[0])
    for y in range(19, 26):
        for x in range(19, 29):
            c.set(x, y, kuro[1] if x < 24 else kuro[0])
    # Ritual red-ochre offering pot & bone at burial threshold
    c.set(22, 25, aka[3])
    c.set(23, 25, aka[4])
    c.set(22, 26, aka[2])
    c.set(23, 26, aka[1])
    c.set(26, 26, crm[4])
    c.set(27, 26, crm[2])

    # Two rugged, organically chipped upright orthostat boulders (non-cylindrical angled slabs!)
    left_pillar = [
        "..oooooooo.",
        ".oSmmmmmsoo",
        ".oSLmmmssoo",
        "oSSLmmssdso",
        "oSSLmmsddso",
        "oSLmmmsddo.",
        "oSmmmmssdo.",
        "oSmmmsssdo.",
        ".oSmsssddo.",
        ".oossssdoo.",
        "..ooooooo..",
    ]
    right_pillar = [
        ".oooooooo..",
        "oossmmmmSo.",
        "odssmmLLSo.",
        "odssmmLLSSo",
        "oddsmmLLSSo",
        ".oddsmmmLSo",
        ".odssmmmmSo",
        ".odsssmmmSo",
        ".oddssssmSo",
        "..ooddddoo.",
        "..ooooooo..",
    ]
    pillar_map = {
        "o": kuro[0],
        "d": stone[0],
        "s": stone[1],
        "m": stone[2],
        "L": stone[3],
        "S": stone[4],
    }
    c.stamp_grid(7, 18, left_pillar, pillar_map)
    c.stamp_grid(30, 18, right_pillar, pillar_map)

    # Massive irregular granite capstone: 12px deep 3/4 Top Plane (y=2..13) + 5px Front Cliff Rim (y=13..18)
    capstone_spans = {
        2: (12, 34), 3: (8, 39), 4: (6, 42), 5: (4, 44),
        6: (3, 45), 7: (2, 45), 8: (2, 45), 9: (2, 45),
        10: (3, 44), 11: (3, 44), 12: (4, 43), 13: (5, 42),
        14: (5, 42), 15: (6, 42), 16: (6, 41), 17: (8, 39), 18: (11, 36),
    }
    front_edge_y = 13
    for y, (x0, x1) in capstone_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0 or x == x1 or y == 2 or y == 18
                or x < capstone_spans.get(y - 1, (99, -1))[0]
                or x > capstone_spans.get(y - 1, (99, -1))[1]
                or x < capstone_spans.get(y + 1, (99, -1))[0]
                or x > capstone_spans.get(y + 1, (99, -1))[1]
            )
            if is_border:
                c.set(x, y, stone[1] if (y <= 8 and x < 30) else stone[0])
                continue

            t_x = (x - 2) / 43.0
            if y < front_edge_y:
                # Natural faceted granite slab planes (clustered rock patches, no noisy dither)
                if y <= 5 and t_x < 0.58:
                    c.set(x, y, stone[6])
                elif t_x < 0.38 and y <= 9:
                    c.set(x, y, stone[6] if (x + y * 2) % 7 < 4 else stone[5])
                elif t_x < 0.72:
                    c.set(x, y, stone[5] if y <= 9 else stone[4])
                else:
                    c.set(x, y, stone[4] if y <= 8 else pav[4])
            elif y == front_edge_y:
                c.set(x, y, stone[6] if t_x < 0.65 else stone[5])
            else:
                if y == 17:
                    c.set(x, y, stone[1])
                elif t_x < 0.35:
                    c.set(x, y, stone[3] if y < 16 else stone[2])
                elif t_x < 0.72:
                    c.set(x, y, flag[2] if y < 16 else stone[2])
                else:
                    c.set(x, y, stone[1])

    # Chipped stepped front brow & weathered rock fractures across capstone
    for x in range(7, 13):
        c.set(x, 12, stone[6])
        c.set(x, 13, stone[3])
    for x in range(34, 41):
        c.set(x, 12, stone[5])
        c.set(x, 13, flag[2])
    # Surface fracture lines & facets on top slab + front cliff
    for cx, cy, cc in [
        (14, 4, stone[4]), (15, 5, stone[3]), (16, 6, stone[4]),
        (30, 4, stone[3]), (31, 5, stone[3]), (31, 6, stone[4]),
        (16, 14, stone[1]), (16, 15, stone[1]), (17, 16, stone[0]),
        (28, 14, stone[1]), (29, 15, stone[1]), (29, 16, stone[0]),
        (36, 13, stone[1]), (36, 14, stone[0]),
    ]:
        c.set(cx, cy, cc)

    # Prehistoric cup-marks (성혈) & distinct carved spiral petroglyph on capstone top plane
    for mx, my in [(12, 7), (15, 9), (11, 10), (32, 7), (35, 9)]:
        c.set(mx, my, stone[2])
        c.set(mx + 1, my + 1, stone[6])
    spiral_pts = [
        (22, 6), (23, 6), (24, 6), (25, 6),
        (21, 7), (26, 7),
        (21, 8), (23, 8), (24, 8), (26, 8),
        (21, 9), (25, 9),
        (22, 10), (23, 10), (24, 10),
    ]
    for sx, sy in spiral_pts:
        c.set(sx, sy, stone[2])
        c.set_if_empty(sx, sy + 1, stone[6])

    # Emerald moss patches creeping over stone corners & base chock boulders
    for mx, my, mc in [
        (7, 5, moss[4]), (8, 5, fol[4]), (9, 5, moss[3]), (10, 4, moss[4]),
        (6, 6, fol[3]), (7, 6, fol[4]), (8, 6, moss[2]), (5, 7, fol[2]),
        (38, 6, moss[3]), (39, 6, fol[3]), (40, 7, fol[2]), (41, 7, fol[1]),
        (39, 7, moss[2]), (40, 8, fol[3]),
        (5, 26, stone[3]), (6, 26, stone[4]), (5, 27, stone[1]), (6, 27, stone[2]),
        (9, 27, fol[3]), (10, 27, moss[3]), (10, 28, fol[1]),
        (40, 26, stone[3]), (41, 26, stone[2]), (40, 27, stone[1]),
        (36, 27, fol[3]), (37, 27, fol[2]),
    ]:
        c.set(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 5. ph-drum (16x16) — 가죽 북
# ---------------------------------------------------------------------------
def build_ph_drum(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(16, 16)
    kuro = P["kuro"]
    darkw = P["darkwood"]
    cha = P["cha"]
    flw = P["floorwood"]
    crm = P["cream"]
    yel = P["yellow"]
    red = P["red"]
    aka = P["aka"]

    # Plump barrel-shaped 3/4 shaman hide drum:
    # Warm rawhide 5px elliptical top + snug V-zigzag rawhide lacing over carved hardwood shell + feet
    rows = [
        "....oooooooo....",
        "..ooHHHHHHHHoo..",
        ".oHHYYYYYYYYLHo.",
        ".oHYYYrrYYYYLHo.",
        "..oHHLLLLLLLBo..",
        "..oBBmmmmmmBBo..",
        ".oCLbbLLbbLLcdo.",
        ".oCbLLbbLLbbcdo.",
        ".oECrCCCCrCCcdo.",
        ".oECrrrCCrrrCdo.",
        ".oECCrCCCCrCcdo.",
        "..oECCCCCCCcdo..",
        "..ooCCCccccdoo..",
        "...oCoossssobo..",
        "..sssosssssosss.",
        "....sssssssss...",
    ]
    c.stamp_grid(0, 0, rows, {
        "o": darkw[0],
        "s": kuro[0],
        "d": darkw[1],
        "b": flw[1],
        "c": cha[2],
        "C": cha[4],
        "E": cha[5],
        "m": crm[2],
        "B": crm[3],
        "L": yel[4],
        "Y": yel[5],
        "H": crm[5],
        "r": red[3],
    })
    c.set(7, 3, aka[4])
    c.set(8, 3, red[3])
    c.set(4, 2, crm[6])
    c.set(5, 2, crm[6])

    return c


# ---------------------------------------------------------------------------
# 6. ph-drying-rack (32x32) — 가죽 말리는 시렁 (장대 둘 위에 펼쳐 넌 가죽)
# ---------------------------------------------------------------------------
def build_ph_drying_rack(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    darkw = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    flw = P["floorwood"]
    cha = P["cha"]
    crm = P["cream"]
    yel = P["yellow"]
    straw = P["straw"]

    # 1) 3/4 Ground contact shadows connecting rear brace feet (y=24) forward to front pole feet (y=29)
    for y in range(25, 30):
        c.hspan(y, 4, 27, kuro[0] if y in (27, 28) else kuro[1])
    c.line(3, 29, 8, 24, kuro[0])
    c.line(4, 29, 9, 24, kuro[0])
    c.line(28, 29, 23, 24, kuro[0])
    c.line(27, 29, 22, 24, kuro[0])

    # 2) Rear diagonal A-frame brace poles (clearly visible sticking up as X-forks at y=2..5
    #    AND angling inward-back behind the air gaps & below the lower pole at y=10..25!)
    for i in range(23):
        ry = 2 + i
        lx = 4 + (i * 4) // 22   # slants from x=4 (top X-tip) inward to x=8 (rear foot at y=24)
        rx = 27 - (i * 4) // 22  # slants from x=27 (top X-tip) inward to x=23 (rear foot at y=24)
        c.set(lx - 1, ry, darkw[0])
        c.set(lx, ry, wood[2])
        c.set(lx + 1, ry, darkw[1])
        c.set(rx - 1, ry, darkw[1])
        c.set(rx, ry, wood[2])
        c.set(rx + 1, ry, darkw[0])

    # 3) Upper horizontal ridge pole (장대 1: x=1..30, y=5..7) resting in the A-frame X-notches
    c.hspan(5, 2, 29, darkw[1])
    c.hspan(6, 1, 30, cedar[5])
    c.hspan(7, 1, 30, flw[3])
    c.hspan(8, 2, 29, darkw[0])
    c.set(1, 6, darkw[1])
    c.set(30, 6, darkw[0])

    # 4) Lower horizontal stretcher pole (장대 2: x=1..30, y=22..24) lashed across front legs
    c.hspan(22, 2, 29, darkw[1])
    c.hspan(23, 1, 30, cedar[4])
    c.hspan(24, 1, 30, wood[2])
    c.hspan(25, 2, 29, darkw[0])

    # 5) Taut diagonal rawhide lacing cords stretching the hide out to the poles across open air gaps!
    c.line(6, 7, 10, 9, straw[4])
    c.line(25, 7, 21, 9, straw[4])
    c.line(5, 14, 10, 14, straw[4])
    c.line(26, 14, 21, 14, straw[4])
    c.line(5, 22, 9, 20, straw[4])
    c.line(26, 22, 22, 20, straw[4])

    # 6) Organic Splayed Beast Pelt (visible neck tab + 4 stretched leg tabs + narrow curved waist
    #    leaving clear 3-4px open air gaps between hide waist x=10..21 and side poles x=4..5 / 26..27!)
    hide_rows = [
        "oo......oooo......oo",  # y=7  foreleg loops & neck crest over top pole
        "oBooooooBHHBooooooBo",  # y=8
        ".oBHHHHLLLLLLHHHHBo.",  # y=9  wide shoulders
        "..oBHLCCddCCddCLHBo.",  # y=10
        "...oBLCdCCCCCCdCLBo.",  # y=11 curving inward
        "....oBLCCCddCCCLBo..",  # y=12 narrow taut waist (open air on left & right!)
        "....oBLCCddddCCLBo..",  # y=13
        "....oBLCCCCCCCCLBo..",  # y=14
        "...oBLCCddCCddCCLBo.",  # y=15 flaring out toward hindquarters
        "..oBHLCCCCCCCCCCLHBo",  # y=16
        "..oBHLCddCCCCddCLHBo",  # y=17
        ".oBHHCCCCCCCCCCCCHBo",  # y=18
        ".oBHHLLLLLLLLLLLLHBo",  # y=19
        "oBHBooooBBBBooooBHBo",  # y=20 splayed hind-leg tabs + tail base
        "ooo.....oCCo.....ooo",  # y=21
        "........oCdo........",  # y=22 beast tail hanging down over lower stretcher pole!
        "........oddo........",  # y=23
        ".........oo.........",  # y=24
    ]
    c.stamp_grid(6, 7, hide_rows, {
        "o": darkw[1],
        "B": crm[3],
        "H": crm[5],
        "L": cha[6],
        "C": cha[5],
        "d": cha[2],
    })
    # Directional upper-left fur highlight & lower-right shade on the stretched hide
    for y in range(9, 20):
        for x in range(17, 25):
            cur = c.get(x, y)
            if cur == cha[5]:
                c.set(x, y, cha[4])
            elif cur == cha[6]:
                c.set(x, y, cha[5])
            elif cur == crm[5]:
                c.set(x, y, crm[4])

    # 7) Front A-frame slanted timber poles (sticking out at top X-fork y=2..5 and descending forward to y=29!)
    for i in range(28):
        fy = 2 + i
        lx = 6 - (i * 3) // 27   # slants forward-outward from x=6 (top X-fork) to x=3 (front foot at y=29)
        rx = 25 + (i * 3) // 27  # slants forward-outward from x=25 (top X-fork) to x=28 (front foot at y=29)
        c.set(lx - 1, fy, darkw[1])
        c.set(lx, fy, cedar[5] if fy < 23 else cedar[4])
        c.set(lx + 1, fy, flw[3])
        c.set(lx + 2, fy, darkw[0])

        c.set(rx - 2, fy, darkw[1])
        c.set(rx - 1, fy, cedar[4])
        c.set(rx, fy, wood[3])
        c.set(rx + 1, fy, darkw[0])

    c.hspan(29, 2, 5, darkw[0])
    c.hspan(29, 26, 29, darkw[0])

    # Rawhide X-lashings binding the 4 pole intersections
    for jx, jy in [(5, 6), (26, 6), (4, 23), (27, 23)]:
        c.set(jx, jy, yel[4])
        c.set(jx + 1, jy, straw[3])
        c.set(jx, jy + 1, straw[4])
        c.set(jx - 1, jy + 1, yel[3])

    return c


# ---------------------------------------------------------------------------
# 7. ph-fern-giant (32x32) — 큰 고사리 포기
# ---------------------------------------------------------------------------
def build_ph_fern_giant(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    darkw = P["darkwood"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]
    yel = P["yellow"]

    # Grounded contact shadow + solid dark emerald interior cushion (ZERO transparent pinholes inside clump!)
    c.ellipse_fill(16.0, 27.5, 11.5, 3.0, kuro[0])
    c.ellipse_fill(16.0, 19.5, 10.2, 7.8, fol[0])
    c.ellipse_fill(16.0, 19.0, 8.6, 6.4, fol[1])

    # Cohesive, connected serrated fern frond blades radiating in 3/4 depth!
    # Back-north upright arching fronds
    draw_leaf_blade(c, [(14, 17), (12, 12), (9, 7), (6, 4)], mid[5], grn[4], fol[4], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(16, 16), (16, 11), (16, 6), (17, 3)], mid[5], grn[4], fol[4], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(18, 17), (20, 12), (23, 7), (26, 5)], fol[4], fol[4], fol[3], fol[1], fol[0], width=2)

    # Wide lateral sweeping fronds (upper-left brightly sunlit, right deep jungle emerald)
    draw_leaf_blade(c, [(13, 18), (9, 15), (5, 12), (2, 12)], mid[6], grn[5], grn[4], fol[3], fol[0], width=3)
    draw_leaf_blade(c, [(19, 18), (23, 15), (27, 12), (30, 13)], mid[4], fol[4], fol[3], fol[1], fol[0], width=3)

    draw_leaf_blade(c, [(13, 20), (8, 19), (4, 19), (1, 21)], mid[6], grn[5], grn[3], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(19, 20), (24, 19), (28, 19), (30, 21)], fol[4], fol[4], fol[3], fol[1], fol[0], width=2)

    # Deep dark central rosette pocket around rhizome & fiddleheads
    c.ellipse_fill(16.0, 19.5, 4.2, 2.8, fol[0])
    c.ellipse_fill(16.0, 22.0, 3.2, 1.8, darkw[1])

    # Front cascading fronds draping southward toward the viewer
    draw_leaf_blade(c, [(13, 22), (10, 24), (7, 26), (4, 28)], mid[5], grn[5], grn[3], fol[2], fol[0], width=2)
    draw_leaf_blade(c, [(19, 22), (22, 24), (25, 26), (27, 28)], mid[4], grn[3], fol[3], fol[1], fol[0], width=2)
    draw_leaf_blade(c, [(16, 22), (15, 25), (15, 27), (14, 29)], mid[5], grn[4], fol[4], fol[2], fol[0], width=2)

    # 2 Iconic coiled Fiddlehead Croziers unfurling cleanly from the dark center pocket!
    fiddle_rows = [
        ".ooo....",
        "oYYGo...",
        "oYoGo.oo",
        ".oGooYYo",
        ".oG.oYGo",
        ".oG..oGo",
        "..oG.oGo",
        "..oGoo..",
    ]
    c.stamp_grid(12, 12, fiddle_rows, {
        "o": fol[0],
        "G": grn[5],
        "Y": yel[4],
    })

    return c


# ---------------------------------------------------------------------------
# 8. ph-fern-s (16x16) — 작은 고사리
# ---------------------------------------------------------------------------
def build_ph_fern_s(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(16, 16)
    kuro = P["kuro"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]
    yel = P["yellow"]

    # Crisp 16x16 feathery prehistoric fern rosette + bright coiled central fiddlehead
    rows = [
        "................",
        "...oo......oo...",
        "..oLGo....oFFo..",
        ".oLLGGo..oFFffo.",
        "..ooLGGoofFFfo..",
        ".oo.oLGYYFFfo.o.",
        "oLLGooyoyfFfooFo",
        "oLLLGGoYyFFffFFo",
        ".oLoLGGgGfffFoFo",
        "..o.oGddddffo.o.",
        ".oLLGGddddfFFfo.",
        "oLLLGoGddfoFFFfo",
        "oLo.oLGooFFo.ofo",
        ".o..oGoosffo..o.",
        "...sssossssos...",
        "....ssssssss....",
    ]
    c.stamp_grid(0, 0, rows, {
        "o": fol[0],
        "s": kuro[0],
        "d": fol[1],
        "f": fol[2],
        "F": fol[4],
        "g": grn[3],
        "G": grn[4],
        "L": grn[5],
        "y": mid[6],
        "Y": yel[4],
    })

    return c


# ---------------------------------------------------------------------------
# 9. ph-firepit (16x16) — 모닥불 (돌 테)
# ---------------------------------------------------------------------------
def build_ph_firepit(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(16, 16)
    kuro = P["kuro"]
    darkw = P["darkwood"]
    wood = P["wood"]
    stone = P["stone"]
    cha = P["cha"]
    red = P["red"]
    ora = P["orange"]
    yel = P["yellow"]
    crm = P["cream"]

    # 16x16 stone-ringed prehistoric campfire with distinct rounded river cobbles,
    # charred logs, roaring multi-tongue flame, warm inner stone rim & grounded shadow
    rows = [
        ".......o........",
        "......oYo..y....",
        "......oOo.......",
        ".....oOYOo.o....",
        ".....oOYYoORo...",
        "....oROYYOORo...",
        "...ooROYWYORoo..",
        "..oSSrOYWWYOrSo.",
        ".oSSdrwYWWYwrSdo",
        ".oSdoowrYYrwoodo",
        ".oCCoooorroooCmo",
        ".oCSdoCCooCCoSdo",
        "..ooodCSddSCdoo.",
        "..kkoooddddoook.",
        "...kkkkkkkkkkkk.",
        ".....kkkkkkkk...",
    ]
    c.stamp_grid(0, 0, rows, {
        "k": kuro[0],
        "o": darkw[0],
        "d": stone[1],
        "s": stone[2],
        "m": stone[3],
        "S": stone[4],
        "C": cha[5],
        "w": wood[2],
        "r": red[3],
        "R": red[4],
        "O": ora[4],
        "Y": ora[5],
        "y": yel[4],
        "W": crm[6],
    })
    c.set(7, 5, yel[5])
    c.set(8, 6, yel[5])
    c.set(3, 10, stone[4])
    c.set(12, 10, cha[4])
    c.set(7, 11, stone[4])
    c.set(9, 11, stone[3])

    return c


# ---------------------------------------------------------------------------
# 10. ph-fish-rack (32x32) — 생선 말리는 평상 (갈대 발 위 생선)
# ---------------------------------------------------------------------------
def build_ph_fish_rack(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    darkw = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    flw = P["floorwood"]
    cha = P["cha"]
    straw = P["straw"]
    yel = P["yellow"]
    crm = P["cream"]
    tile = P["tile"]
    teal = P["teal"]
    wht = P["white"]
    aka = P["aka"]
    red = P["red"]
    ora = P["orange"]

    # 1) Grounded shadow beneath the raised 4-post drying platform (y=23..29)
    for y in range(23, 30):
        pad = abs(y - 26)
        c.hspan(y, 4 + pad // 2, 27 - pad // 2, kuro[0] if 24 <= y <= 28 else kuro[1])

    # 2) Rear support legs (recessed higher & darker under the platform, y=20..25)
    for lx in (7, 22):
        for y in range(20, 26):
            c.set(lx, y, darkw[0])
            c.set(lx + 1, y, darkw[2])
            c.set(lx + 2, y, darkw[1])
            c.set(lx + 3, y, darkw[0])

    # Small prehistoric woven salt/herb bowl tucked under the platform (x=13..18, y=23..27)
    basket_rows = [
        ".oooo.",
        "obyybo",
        "oBssBo",
        "obbbbo",
        ".oooo.",
    ]
    c.stamp_grid(13, 23, basket_rows, {
        "o": darkw[0],
        "b": cha[2],
        "B": cha[4],
        "s": straw[3],
        "y": crm[5],
    })

    # 3) Front support legs (lower & brighter foreground timber posts, y=20..29)
    for lx, is_left in [(3, True), (25, False)]:
        for y in range(20, 29):
            c.set(lx, y, darkw[1])
            c.set(lx + 1, y, cedar[4] if is_left else cedar[3])
            c.set(lx + 2, y, wood[3] if is_left else wood[2])
            c.set(lx + 3, y, darkw[0])
        c.hspan(29, lx, lx + 3, darkw[0])

    # 4) Unmistakable Horizontal 3/4 Raised Reed-Mat Platform (x=2..29, y=7..20)
    # Rear cross-pole (y=6..7)
    c.hspan(6, 3, 28, darkw[1])
    c.hspan(7, 2, 29, cedar[4])
    c.set(2, 7, darkw[1])
    c.set(29, 7, darkw[0])

    # Flat woven reed mat tabletop plane (x=4..27, y=8..18 — 11px deep horizontal 3/4 mat!)
    for y in range(8, 19):
        c.set(3, y, darkw[1])
        c.set(4, y, cedar[5] if y % 3 != 0 else yel[4])
        c.set(27, y, wood[3] if y % 3 != 0 else straw[3])
        c.set(28, y, darkw[0])
        for x in range(5, 27):
            if x in (10, 16, 21):
                col = straw[2] if (y % 2 == 0) else cha[3]
            else:
                if y < 12 and x < 19:
                    col = straw[4] if ((x + y) % 3 != 0) else straw[5]
                elif x > 21 or y > 16:
                    col = straw[2] if ((x + y) % 3 == 0) else straw[3]
                else:
                    col = straw[3] if ((x + y) % 2 == 0) else straw[4]
            c.set(x, y, col)

    # Ragged reed stalk ends poking 1px out on left/right sides
    for ry in (9, 12, 15, 17):
        c.set(2, ry, straw[4])
        c.set(29, ry, straw[2])

    # Front lashed cross-pole & 1px under-platform eave shadow (y=19..21)
    c.hspan(19, 1, 30, cedar[5])
    c.hspan(20, 1, 30, flw[2])
    c.hspan(21, 3, 28, darkw[0])
    c.set(1, 19, darkw[1])
    c.set(1, 20, darkw[0])
    c.set(30, 19, darkw[0])
    c.set(30, 20, darkw[0])
    for kx in (4, 5, 26, 27):
        c.set(kx, 19, yel[4])
        c.set(kx, 20, straw[3])

    # 5) Four foreshortened prehistoric fish lying FLAT horizontally across the 3/4 reed mat!
    #    (Horizontal orientation + 1px drop shadow onto reeds makes the tabletop plane read 100% flat!)
    # Upper-left Fish A (silvery river trout facing left, x=5..15, y=8..12)
    fish_a = [
        "..dddddd..",
        ".dTTTTTTd.d",
        "deWWLLLLTdT",
        ".ssssssss.d",
    ]
    c.stamp_grid(5, 8, fish_a, {
        "d": tile[1],
        "T": tile[4],
        "L": tile[5],
        "W": wht[5],
        "e": kuro[0],
        "s": straw[1],  # crisp contact shadow on reed mat!
    })

    # Upper-right Fish B (emerald-back prehistoric carp facing left, x=16..26, y=8..12)
    fish_b = [
        "..gggggg..",
        ".gGGGGGGg.g",
        "geWWLLLLGgG",
        ".ssssssss.g",
    ]
    c.stamp_grid(16, 8, fish_b, {
        "g": teal[1],
        "G": teal[3],
        "L": teal[5],
        "W": wht[5],
        "e": kuro[0],
        "s": straw[1],
    })

    # Lower-left Fish C (butterflied red-orange salmon fillet laid flat showing white spine! x=5..16, y=13..18)
    fish_c = [
        "..rrrrrrr..",
        ".rRRRRRRRr.r",
        "roWWWWWWWror",
        ".raaaaaaar.r",
        "..ssssssss..",
    ]
    c.stamp_grid(5, 13, fish_c, {
        "r": red[2],
        "R": aka[4],
        "a": ora[4],
        "o": red[3],
        "W": crm[6],
        "s": straw[1],
    })

    # Lower-right Fish D (plump silvery-blue river fish facing right, x=17..26, y=14..18)
    fish_d = [
        "..dddddd..",
        "d.dTTTTTTd.",
        "TdTLLLLWWed",
        "d.ssssssss.",
    ]
    c.stamp_grid(16, 14, fish_d, {
        "d": tile[1],
        "T": tile[4],
        "L": tile[5],
        "W": wht[5],
        "e": kuro[0],
        "s": straw[1],
    })

    return c


BUILDERS = [
    ("ph-cycad", 32, 48, build_ph_cycad),
    ("ph-dead-tree", 32, 48, build_ph_dead_tree),
    ("ph-dino-skull", 48, 32, build_ph_dino_skull),
    ("ph-dolmen", 48, 32, build_ph_dolmen),
    ("ph-drum", 16, 16, build_ph_drum),
    ("ph-drying-rack", 32, 32, build_ph_drying_rack),
    ("ph-fern-giant", 32, 32, build_ph_fern_giant),
    ("ph-fern-s", 16, 16, build_ph_fern_s),
    ("ph-firepit", 16, 16, build_ph_firepit),
    ("ph-fish-rack", 32, 32, build_ph_fish_rack),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    palette = load_palette()
    allowed = {col[:3] for cols in palette.values() for col in cols}

    for item_id, ew, eh, fn in BUILDERS:
        canvas = fn(palette)
        assert (canvas.w, canvas.h) == (ew, eh), f"Size mismatch for {item_id}: {(canvas.w, canvas.h)} != {(ew, eh)}"
        for y in range(canvas.h):
            for x in range(canvas.w):
                r, g, b, a = canvas.get(x, y)
                assert a in (0, 255), f"Alpha violation in {item_id} at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black in {item_id} at ({x},{y})"
                    assert (r, g, b) in allowed, f"Palette violation in {item_id} at ({x},{y}): {(r, g, b)}"
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({ew}x{eh})")


if __name__ == "__main__":
    main()
