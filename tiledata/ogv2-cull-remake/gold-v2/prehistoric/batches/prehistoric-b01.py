#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for prehistoric-b01 (10 items).

Every sprite is individually hand-crafted in 3/4 top-down orthographic perspective
using locked colors from harness/object-gen-v2/palettes/prehistoric.json only.
Zero generic box templates, zero pure black (#000000), binary alpha (0 or 255).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/prehistoric.json"
OUT_DIR = Path(__file__).resolve().parent / "prehistoric-b01_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, c)

    def poly_fill(self, pts: list[tuple[float, float]], c: tuple[int, int, int, int]) -> None:
        ys = [p[1] for p in pts]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x_a, y_a = pts[i]
                x_b, y_b = pts[(i + 1) % n]
                if (y_a <= yc < y_b) or (y_b <= yc < y_a):
                    t = (yc - y_a) / (y_b - y_a)
                    xs.append(x_a + t * (x_b - x_a))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k]))
                xb = int(math.floor(xs[k + 1]))
                for x in range(xa, xb + 1):
                    self.set(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. ph-araucaria (48x80, 3x5): 아라우카리아(층층 가지 침엽수)
# ---------------------------------------------------------------------------
def draw_araucaria(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 80)
    kuro = P["kuro"]
    dw = P["darkwood"]
    wood = P["wood"]
    cha = P["cha"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]
    moss = P["moss"]
    stone = P["stone"]

    # Grounded 2-step contact shadow (offset slightly bottom-right)
    cv.ellipse_fill(25.5, 75.2, 15.0, 3.4, kuro[0])
    cv.ellipse_fill(24.0, 74.6, 11.8, 2.5, kuro[1])

    # Small mossy stones around root base
    for rx, ry, rc in [
        (12, 75, stone[2]), (13, 75, stone[3]), (13, 74, stone[4]), (14, 75, kuro[2]),
        (33, 76, stone[2]), (34, 76, stone[3]), (34, 75, stone[4]), (35, 76, kuro[1]),
    ]:
        cv.set(rx, ry, rc)

    # Straight ringed Araucaria trunk (y=12..75) widening naturally into solid buttress flare
    for y in range(13, 76):
        if y < 36:
            half_l, half_r = 2, 2
        elif y < 62:
            half_l, half_r = 3, 3
        elif y < 70:
            half_l, half_r = 3, 4
        elif y < 73:
            half_l, half_r = 4, 5
        else:
            half_l, half_r = 6, 7
        cx = 23
        x0, x1 = cx - half_l, cx + half_r
        for x in range(x0, x1 + 1):
            if x == x0:
                c = dw[1]
            elif x == x1 or y == 75:
                c = dw[0]
            elif x <= cx - 1:
                c = cha[4] if (y % 3 != 0) else wood[3]
            elif x == cx:
                c = cha[3] if (y % 3 != 0) else dw[2]
            elif x <= cx + 2:
                c = wood[3] if (y % 3 != 0) else dw[2]
            else:
                c = dw[2] if x < x1 - 1 else dw[1]
            cv.set(x, y, c)

    # Carved root ridges & dark hollows between buttress roots (no transparent holes!)
    for rx, ry, rc in [
        (18, 73, cha[5]), (17, 74, cha[4]), (16, 75, cha[3]),
        (21, 73, cha[4]), (21, 74, cha[4]), (20, 75, cha[3]),
        (19, 74, dw[1]), (19, 75, dw[0]),
        (24, 74, dw[1]), (24, 75, dw[0]),
        (26, 73, wood[3]), (27, 74, wood[3]), (28, 75, wood[2]),
        (29, 74, dw[0]), (30, 75, wood[2]), (31, 75, dw[1]),
    ]:
        cv.set(rx, ry, rc)

    # Cohesive spiky monkey-puzzle branch pad cluster (no detached single pixels)
    def draw_spiky_pad(cx: int, cy: int, rx: int, ry: int, tilt: int, bright: int = 0) -> None:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                px = cx + dx
                py = cy + dy + (dx * tilt) // max(3, rx)
                d = (dx / (rx + 0.45)) ** 2 + (dy / (ry + 0.45)) ** 2
                if d <= 1.0:
                    if dy == ry or dx == rx:
                        col = fol[0]
                    elif dy == ry - 1:
                        col = fol[1]
                    elif dx >= rx - 1 and dy >= 0:
                        col = fol[1]
                    else:
                        lit = -dx * 0.55 - dy * 1.15
                        if lit > 1.9:
                            col = grn[5] if bright >= 1 else grn[4]
                        elif lit > 0.5:
                            col = grn[4]
                        elif lit > -0.8:
                            col = grn[3]
                        elif lit > -1.9:
                            col = grn[2] if (px + py) % 2 == 0 else fol[3]
                        else:
                            col = fol[2]
                    cv.set(px, py, col)

        # Connected 2px upturned scaly Araucaria needle-tufts along upper crown of pad
        for sx in range(cx - rx + 2, cx + rx - 1, 3):
            ty = cy - ry + ((sx - cx) * tilt) // max(3, rx)
            top_c = grn[5] if (sx <= cx + 1 and bright >= 1) else grn[4]
            shd_c = grn[3] if sx <= cx + 1 else fol[3]
            cv.set(sx, ty - 1, top_c)
            cv.set(sx, ty, top_c)
            cv.set(sx + 1, ty, shd_c)

        # Crisp dark crevice notches along lower edge
        for sx in range(cx - rx + 2, cx + rx - 1, 4):
            by = cy + ry + ((sx - cx) * tilt) // max(3, rx)
            cv.set(sx, by, fol[0])
            cv.set(sx, by - 1, fol[1])

    def draw_whorl_branches(y_stem: int, spans: list[tuple[int, int, int]]) -> None:
        cv.hline(20, 26, y_stem + 2, dw[0])
        cv.hline(21, 25, y_stem + 3, dw[1])
        for tx, ty, thick in spans:
            cv.line(23, y_stem, tx, ty, wood[2] if tx < 23 else dw[2])
            cv.line(23, y_stem + 1, tx, ty + 1, dw[0])
            if thick > 1:
                cv.line(23, y_stem - 1, tx, ty - 1, cha[4] if tx < 23 else wood[3])

    # --- TIER 4 (Lowest broad asymmetric whorl, y=53..65) ---
    draw_whorl_branches(60, [(6, 57, 2), (14, 62, 2), (33, 61, 2), (41, 58, 2)])
    draw_spiky_pad(11, 56, 6, 3, -1, 0)
    draw_spiky_pad(36, 57, 6, 3, 1, 0)
    draw_spiky_pad(6, 56, 5, 3, -2, 1)
    draw_spiky_pad(41, 57, 5, 3, 2, 0)
    # Hanging ancient moss beards
    for mx, my, ml in [(5, 60, 3), (12, 62, 2), (36, 61, 3), (42, 61, 2)]:
        for i in range(ml):
            cv.set(mx, my + i, moss[3 - min(2, i)])
    draw_spiky_pad(15, 61, 6, 3, 0, 1)
    draw_spiky_pad(31, 60, 6, 3, 0, 0)
    draw_spiky_pad(23, 62, 7, 3, 0, 1)

    # --- TIER 3 (Lower-mid wide umbrella whorl, y=38..50; trunk visible at y=50..54) ---
    draw_whorl_branches(45, [(7, 42, 2), (15, 46, 1), (32, 47, 1), (39, 43, 2)])
    draw_spiky_pad(12, 41, 6, 3, -1, 1)
    draw_spiky_pad(34, 42, 6, 3, 1, 0)
    draw_spiky_pad(7, 41, 5, 3, -2, 1)
    draw_spiky_pad(39, 42, 5, 3, 2, 0)
    for mx, my in [(7, 45), (7, 46), (39, 46), (39, 47)]:
        cv.set(mx, my, moss[2])
    draw_spiky_pad(16, 45, 6, 3, 0, 1)
    draw_spiky_pad(30, 46, 6, 3, 0, 0)
    draw_spiky_pad(23, 46, 6, 3, 0, 1)

    # --- TIER 2 (Upper-mid whorl, y=23..34; trunk visible at y=34..38) ---
    draw_whorl_branches(29, [(10, 27, 1), (36, 28, 1)])
    draw_spiky_pad(14, 26, 5, 3, -1, 1)
    draw_spiky_pad(32, 27, 5, 3, 1, 0)
    draw_spiky_pad(10, 26, 4, 3, -2, 1)
    draw_spiky_pad(36, 27, 4, 3, 2, 0)
    draw_spiky_pad(18, 29, 5, 3, 0, 1)
    draw_spiky_pad(29, 30, 5, 3, 0, 0)
    draw_spiky_pad(23, 30, 6, 3, 0, 1)

    # --- TIER 1 (Lush umbrella-dome top crown, y=3..18; trunk visible at y=18..23) ---
    draw_spiky_pad(15, 13, 5, 3, -1, 1)
    draw_spiky_pad(31, 13, 5, 3, 1, 0)
    draw_spiky_pad(12, 13, 4, 2, -2, 1)
    draw_spiky_pad(34, 14, 4, 2, 2, 0)
    draw_spiky_pad(23, 8, 8, 4, 0, 1)
    draw_spiky_pad(18, 13, 6, 3, 0, 1)
    draw_spiky_pad(28, 13, 6, 3, 0, 0)
    draw_spiky_pad(23, 14, 7, 3, 0, 1)

    #Lush fern tufts around trunk foot
    for fx, fy, d in [(15, 75, -1), (16, 75, -1), (31, 75, 1), (32, 75, 1)]:
        cv.set(fx, fy, fol[1])
        cv.set(fx + d, fy - 1, grn[3])
        cv.set(fx + 2 * d, fy - 2, grn[4] if d < 0 else mid[5])
        cv.set(fx + d, fy - 2, grn[5] if d < 0 else grn[3])

    return cv


# ---------------------------------------------------------------------------
# 2. ph-basalt-columns (32x48, 2x3): 현무암 기둥 무리(육각 윗면)
# ---------------------------------------------------------------------------
def draw_basalt_columns(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 48)
    kuro = P["kuro"]
    asp = P["asphalt"]
    stone = P["stone"]
    moss = P["moss"]
    grn = P["green"]

    # Ground contact shadow
    cv.ellipse_fill(16.5, 44.2, 13.8, 3.0, kuro[0])
    cv.ellipse_fill(15.5, 43.6, 11.8, 2.2, kuro[1])

    def draw_hex_pillar(cx: int, ty: int, by: int, shade_shift: int = 0) -> None:
        """Draw a sharp hexagonal prismatic basalt column (width 11: cx-5..cx+5) with 7px-tall angular hex cap."""
        # True angular 11px-wide hexagon top face (7 rows: ty..ty+6):
        # Row 0 (ty):   cx-2 .. cx+2  (5px flat rear edge — dark outline)
        # Row 1 (ty+1): cx-3 .. cx+3  (7px angled back-left / back-right)
        # Row 2 (ty+2): cx-4 .. cx+4  (9px angled back-left / back-right)
        # Row 3 (ty+3): cx-5 .. cx+5  (11px sharp left/right side vertices!)
        # Row 4 (ty+4): cx-4 .. cx+4  (9px front-left / front-right bevel edge!)
        # Row 5 (ty+5): cx-3 .. cx+3  (7px front-left / front-right bevel edge!)
        # Row 6 (ty+6): cx-2 .. cx+2  (5px flat front-most bevel edge!)
        # Notice how the 3 visible vertical prism faces align EXACTLY with vertices:
        # Left oblique facet:  [cx-5 .. cx-3]
        # Center front facet:  [cx-2 .. cx+2]
        # Right oblique facet: [cx+3 .. cx+5]

        # 1. Draw vertical 3-faceted prism shaft from ty+3 down to by
        for y in range(ty + 3, by + 1):
            for x in range(cx - 5, cx + 6):
                if x == cx - 5 or x == cx + 5 or y == by:
                    c = kuro[0]
                elif x < cx - 2:
                    # Sunlit front-left oblique facet
                    c = stone[3 - shade_shift] if (y - ty) < 16 else kuro[5 - shade_shift]
                elif x == cx - 2:
                    # Crisp vertical hexagonal corner ridge (front-left vertex!)
                    c = stone[5 - shade_shift] if (y - ty) < 14 else stone[3 - shade_shift]
                elif x < cx + 2:
                    # Flat center-front facet
                    c = kuro[4 - shade_shift] if (y - ty) < 18 else kuro[3 - min(1, shade_shift)]
                elif x == cx + 2:
                    # Front-right hexagonal corner ridge
                    c = kuro[2]
                else:
                    # Shaded front-right oblique facet
                    c = asp[1] if x == cx + 3 else kuro[1]
                cv.set(x, y, c)

            # Transverse volcanic cooling joint cracks across the 3 facets
            if (y - ty) in (13, 22, 31) and y < by - 2:
                cv.hline(cx - 4, cx - 3, y, kuro[3])
                cv.hline(cx - 2, cx + 1, y, kuro[2])
                cv.hline(cx + 2, cx + 4, y, kuro[1])
                if y + 1 < by - 1:
                    cv.set(cx - 3, y + 1, stone[4 - shade_shift])
                    cv.set(cx - 1, y + 1, kuro[5 - shade_shift])

        # 2. Cast 1px eave shadow directly beneath the angled front hexagonal overhang!
        for x, sy in [
            (cx - 4, ty + 5), (cx - 3, ty + 6),
            (cx - 2, ty + 7), (cx - 1, ty + 7), (cx, ty + 7), (cx + 1, ty + 7), (cx + 2, ty + 7),
            (cx + 3, ty + 6), (cx + 4, ty + 5),
        ]:
            if sy < by:
                cv.set(x, sy, kuro[1] if x >= cx - 2 else kuro[2])

        # 3. Draw angular 7px-tall hexagonal top plane
        hex_rows = [
            (ty, 2),
            (ty + 1, 3),
            (ty + 2, 4),
            (ty + 3, 5),
            (ty + 4, 4),
            (ty + 5, 3),
            (ty + 6, 2),
        ]
        cap_base = stone[4 - shade_shift]
        cap_lit = stone[5 - shade_shift]
        cap_edge = stone[6 - shade_shift]
        for r_idx, (yy, span) in enumerate(hex_rows):
            xa, xb = cx - span, cx + span
            for x in range(xa, xb + 1):
                if r_idx == 0:
                    c = kuro[0]
                elif r_idx in (1, 2) and (x == xa or x == xb):
                    c = kuro[1] if x == xa else kuro[0]
                elif r_idx == 3 and (x == xa or x == xb):
                    c = kuro[1] if x == xa else kuro[0]
                elif r_idx == 6:
                    # Flat front-most 5px hexagonal bevel edge!
                    c = cap_edge if x <= cx else cap_lit
                elif r_idx in (4, 5) and (x == xa or x == xb):
                    # Angled front-left & front-right hexagonal bevel edges!
                    c = cap_edge if x == xa else cap_lit
                else:
                    # Flat hexagonal top interior
                    if x < cx - 1 and r_idx <= 3:
                        c = cap_lit
                    elif (x + yy) % 6 == 0 and x > cx:
                        c = kuro[5 - shade_shift]
                    else:
                        c = cap_base
                cv.set(x, yy, c)

    # 7 stepped hexagonal columns in painter's back-to-front order
    draw_hex_pillar(cx=11, ty=2, by=38, shade_shift=0)
    draw_hex_pillar(cx=20, ty=5, by=39, shade_shift=1)
    draw_hex_pillar(cx=7, ty=15, by=42, shade_shift=0)
    draw_hex_pillar(cx=24, ty=17, by=42, shade_shift=1)
    draw_hex_pillar(cx=15, ty=12, by=44, shade_shift=0)
    draw_hex_pillar(cx=9, ty=27, by=44, shade_shift=0)
    draw_hex_pillar(cx=21, ty=30, by=45, shade_shift=0)

    # Moss cushions & tiny sprouts in stepped basalt crevices
    moss_patches = [
        [(13, 11), (14, 11), (13, 10)],
        [(6, 26), (7, 26), (8, 26), (7, 25)],
        [(18, 29), (19, 29), (20, 29), (19, 28)],
        [(13, 43), (14, 44), (15, 44), (14, 43)],
        [(25, 41), (26, 42), (27, 42)],
    ]
    for patch in moss_patches:
        for i, (mx, my) in enumerate(patch):
            cv.set(mx, my, grn[4] if i == len(patch) - 1 else (moss[3] if i % 2 == 0 else grn[2]))

    # Fallen broken hexagonal basalt piece at front-left base
    for x in range(2, 6):
        cv.set(x, 43, stone[4] if x < 4 else stone[3])
        cv.set(x, 44, kuro[2] if x < 4 else kuro[0])
    cv.set(3, 42, stone[5])

    return cv


# ---------------------------------------------------------------------------
# 3. ph-basket (16x16, 1x1): 곡식 바구니
# ---------------------------------------------------------------------------
def draw_basket(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    dw = P["darkwood"]
    cha = P["cha"]
    crm = P["cream"]
    yel = P["yellow"]
    org = P["orange"]
    aka = P["aka"]
    rt = P["rooftile"]

    # Ground contact shadow
    cv.hline(4, 13, 15, kuro[0])
    cv.hline(3, 14, 14, kuro[0])
    cv.set(14, 13, kuro[0])

    # Basket front woven body (y=6..14, x=2..13)
    body_rows = [
        (6, 2, 13),
        (7, 2, 13),
        (8, 2, 13),
        (9, 2, 13),
        (10, 2, 13),
        (11, 2, 13),
        (12, 3, 12),
        (13, 3, 12),
        (14, 4, 11),
    ]
    for y, x0, x1 in body_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 14:
                c = dw[0] if x >= 9 or y == 14 else dw[1]
            else:
                weave = (x + y) % 2 == 0
                if y == 8:
                    # Crisp 1px eave shadow right beneath the braided top rim!
                    c = dw[2] if x <= 8 else dw[1]
                elif y == 10:
                    # Tribal red-ochre & cream woven belly band (clearly separated from rim!)
                    if x % 3 == 1:
                        c = crm[4] if x <= 9 else crm[2]
                    elif x <= 6:
                        c = aka[5]
                    elif x <= 9:
                        c = aka[4]
                    else:
                        c = aka[2]
                else:
                    if x <= 5:
                        c = cha[6] if weave else cha[5]
                    elif x <= 8:
                        c = cha[5] if weave else cha[4]
                    elif x <= 10:
                        c = cha[4] if weave else cha[3]
                    else:
                        c = cha[2] if weave else cha[1]
            cv.set(x, y, c)

    # Braided ear handles on left (x=1, y=6..8) and right (x=14, y=6..8)
    cv.set(1, 6, dw[1])
    cv.set(1, 7, cha[6])
    cv.set(1, 8, dw[0])
    cv.set(14, 6, dw[1])
    cv.set(14, 7, cha[3])
    cv.set(14, 8, dw[0])

    # 3/4 Elliptical Braided Rim (y=2..7, 6px tall oval top!)
    rim_rows = [
        (2, 4, 11),
        (3, 3, 12),
        (4, 2, 13),
        (5, 2, 13),
        (6, 3, 12),
        (7, 4, 11),
    ]
    for y, x0, x1 in rim_rows:
        for x in range(x0, x1 + 1):
            if y == 2:
                cv.set(x, y, dw[1])
            elif x == x0 or x == x1:
                cv.set(x, y, dw[1] if x < 8 else dw[0])
            elif y == 7:
                cv.set(x, y, cha[7] if x <= 7 else (cha[6] if x <= 9 else cha[4]))
            elif y == 6 and (x == x0 + 1 or x == x1 - 1):
                cv.set(x, y, cha[6] if x < 8 else cha[4])

    cv.set(3, 7, cha[6])
    cv.set(12, 7, cha[3])

    # Heaped golden grain mound inside open basket mouth (y=1..6)
    grain_rows = [
        (1, 6, 9),
        (2, 5, 10),
        (3, 4, 11),
        (4, 3, 12),
        (5, 3, 12),
        (6, 4, 11),
    ]
    for y, x0, x1 in grain_rows:
        for x in range(x0, x1 + 1):
            if y == 1:
                cv.set(x, y, dw[1])
            elif y == 2 and (x == 5 or x == 10):
                cv.set(x, y, cha[3])
            else:
                lit = (8 - x) + (4 - y)
                seed = (x * 5 + y * 3) % 4
                if lit >= 4:
                    c = yel[5] if seed != 0 else rt[6]
                elif lit >= 1:
                    c = rt[6] if seed == 1 else (yel[4] if seed != 3 else org[4])
                elif lit >= -1:
                    c = org[4] if seed % 2 == 0 else yel[3]
                else:
                    c = org[3] if seed % 2 == 0 else yel[2]
                cv.set(x, y, c)

    return cv


# ---------------------------------------------------------------------------
# 4. ph-berry-bush (32x16, 2x1): 열매 덤불
# ---------------------------------------------------------------------------
def draw_berry_bush(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 16)
    kuro = P["kuro"]
    dw = P["darkwood"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]
    red = P["red"]
    maple = P["maple"]
    pink = P["pink"]

    # Ground contact shadow
    cv.hline(3, 29, 14, kuro[0])
    cv.hline(6, 27, 15, kuro[0])

    # Multi-mound organic shrub silhouette reaching naturally down to y=13
    mounds = [
        (6, 9, 5, 4),
        (13, 7, 7, 6),
        (20, 8, 6, 5),
        (26, 9, 5, 4),
        # Lower foreground leaf lobes so front face is plush & rounded, not cut flat!
        (9, 11, 4, 2),
        (16, 11, 5, 2),
        (23, 11, 4, 2),
    ]
    for cx, cy, rx, ry in mounds:
        for dy in range(-ry - 1, ry + 1):
            for dx in range(-rx - 1, rx + 2):
                px, py = cx + dx, cy + dy
                if py >= 14 or py < 1 or px < 1 or px >= 31:
                    continue
                d = (dx / (rx + 0.45)) ** 2 + (dy / (ry + 0.45)) ** 2
                if d <= 1.0:
                    if py == 13:
                        c = fol[0]
                    elif py == 12:
                        c = fol[1] if (px % 4 == 0) else fol[2]
                    else:
                        lit = -dx * 0.4 - (py - 6) * 0.9
                        if lit > 2.0:
                            c = grn[5]
                        elif lit > 0.7:
                            c = grn[4]
                        elif lit > -0.8:
                            c = grn[3]
                        elif lit > -2.2:
                            c = grn[2] if (px + py) % 2 == 0 else fol[3]
                        else:
                            c = fol[2]
                    cv.set(px, py, c)

    # Crisp dark outer underside & right edge outline + woody root peeks
    for x in range(2, 30):
        for y in range(2, 14):
            if cv.get(x, y)[3] > 0:
                # Bottom boundary pixel gets dark foliage outline
                if y == 13 or cv.get(x, y + 1)[3] == 0:
                    cv.set(x, y, fol[0])
                elif x >= 27 and cv.get(x + 1, y)[3] == 0:
                    cv.set(x, y, fol[0])
                elif y <= 4 and cv.get(x, y - 1)[3] == 0:
                    cv.set(x, y, fol[2] if x < 20 else fol[1])

    # Tiny woody stems peeking at bottom gaps
    for sx in (8, 15, 22):
        cv.set(sx, 13, dw[1])

    # Organic leaf-cluster crevices between sub-crowns
    for cx, cy, cc in [
        (9, 8, fol[2]), (10, 9, fol[1]),
        (17, 7, fol[2]), (18, 8, fol[1]),
        (23, 9, fol[2]), (24, 10, fol[1]),
        (7, 12, fol[1]), (13, 12, fol[1]), (20, 12, fol[1]), (26, 12, fol[1]),
    ]:
        cv.set(cx, cy, cc)

    # Sunlit upper-left leaf cluster highlights & spiky side leaves + rounded organic top crest
    cv.clear(11, 1)
    cv.clear(15, 1)
    cv.set(12, 1, fol[2])
    cv.set(13, 1, fol[2])
    for lx, ly, lc in [
        (4, 7, grn[5]), (5, 6, grn[5]), (6, 7, grn[4]),
        (11, 3, grn[5]), (12, 2, grn[5]), (13, 2, grn[5]), (14, 3, grn[4]), (15, 3, grn[4]),
        (19, 4, grn[5]), (20, 5, grn[4]),
        (24, 6, grn[4]), (25, 7, mid[6]),
        (8, 10, grn[3]), (15, 10, grn[3]), (22, 11, grn[3]),
        (1, 10, fol[2]), (2, 9, grn[4]), (30, 10, fol[1]), (29, 9, grn[3]),
    ]:
        cv.set(lx, ly, lc)

    # Plump glossy red prehistoric berry clusters (2x2 bunches with specular glint)
    def berry(bx: int, by: int) -> None:
        cv.set(bx, by, pink[5])
        cv.set(bx + 1, by, red[4])
        cv.set(bx, by + 1, red[3])
        cv.set(bx + 1, by + 1, maple[2])

    for bx, by in [(5, 8), (10, 5), (13, 8), (16, 4), (19, 6), (21, 9), (26, 8)]:
        berry(bx, by)
    for sx, sy in [(8, 10), (16, 10), (24, 6)]:
        cv.set(sx, sy, red[4])
        cv.set(sx + 1, sy, maple[2])

    return cv


# ---------------------------------------------------------------------------
# 5. ph-bone-pile (16x16, 1x1): 뼈 더미
# ---------------------------------------------------------------------------
def draw_bone_pile(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    dw = P["darkwood"]
    soil = P["soil"]
    crm = P["cream"]
    strw = P["straw"]

    # Ground contact shadow & dark earth hollow
    cv.ellipse_fill(8.2, 12.2, 6.2, 2.5, kuro[0])
    cv.ellipse_fill(7.8, 11.4, 5.2, 2.0, dw[0])
    cv.set(3, 13, soil[1])
    cv.set(12, 13, soil[0])

    # Bone 1 (Back-left to lower-right thick crossed bone — SOLID 2px shaft, zero floating dots!)
    # Upper-left double condyle knob at (2..4, 5..7)
    for bx, by, bc in [
        (3, 4, dw[1]), (4, 4, dw[1]),
        (2, 5, dw[1]), (3, 5, crm[6]), (4, 5, crm[5]), (5, 5, dw[1]),
        (2, 6, crm[5]), (3, 6, crm[5]), (4, 6, crm[4]), (5, 6, crm[4]),
        (2, 7, dw[1]), (3, 7, strw[3]), (4, 7, crm[4]), (5, 7, crm[4]), (6, 7, crm[3]),
        (5, 8, strw[3]), (6, 8, crm[3]), (7, 8, crm[3]),
    ]:
        cv.set(bx, by, bc)

    # Bone 2 (Foreground heavy femur from bottom-left (1,12) to mid-right (13,10))
    # Left double condyle knob
    for bx, by, bc in [
        (1, 11, dw[1]), (2, 10, dw[1]), (3, 10, dw[1]),
        (1, 12, crm[5]), (2, 11, crm[6]), (3, 11, crm[5]),
        (2, 12, crm[6]), (3, 12, crm[4]),
        (1, 13, dw[0]), (2, 13, strw[3]), (3, 13, strw[2]),
    ]:
        cv.set(bx, by, bc)
    # Solid 2px femur shaft angled naturally upward from (4,12) to (10,10)
    for x in range(4, 11):
        y = 12 if x <= 5 else (11 if x <= 8 else 10)
        cv.set(x, y - 1, dw[1])
        cv.set(x, y, crm[5] if x < 8 else crm[4])
        cv.set(x, y + 1, strw[3] if x < 8 else strw[2])
        cv.set(x, y + 2, dw[0])
    # Right condyle knob
    for bx, by, bc in [
        (11, 9, crm[5]), (12, 9, crm[5]), (13, 9, dw[1]),
        (11, 10, crm[4]), (12, 10, crm[4]), (13, 10, crm[3]), (14, 10, dw[0]),
        (11, 11, strw[2]), (12, 11, strw[2]), (13, 11, dw[0]),
    ]:
        cv.set(bx, by, bc)

    # Prehistoric beast skull resting cleanly on top-right in 3/4 view (x=5..14, y=2..9)
    # Dark outer skull silhouette rim
    for ox, oy in [
        (7, 1), (8, 1), (9, 1), (10, 1),
        (6, 2), (11, 2), (5, 3), (12, 3), (5, 4), (13, 4),
        (5, 5), (14, 5), (5, 6), (14, 6), (6, 7), (14, 7),
    ]:
        cv.set(ox, oy, dw[1] if ox < 11 else dw[0])

    # Solid 3/4 skull cranium top + snout
    skull_pts = [
        (7, 2, crm[5]), (8, 2, crm[6]), (9, 2, crm[6]), (10, 2, crm[5]),
        (6, 3, crm[5]), (7, 3, crm[6]), (8, 3, crm[6]), (9, 3, crm[6]), (10, 3, crm[5]), (11, 3, crm[4]),
        (6, 4, crm[4]), (7, 4, crm[5]), (8, 4, crm[5]), (9, 4, crm[5]), (10, 4, crm[4]), (11, 4, crm[4]), (12, 4, crm[3]),
        (6, 5, crm[4]), (7, 5, crm[4]), (10, 5, crm[4]), (11, 5, crm[5]), (12, 5, crm[4]), (13, 5, crm[3]),
        (6, 6, strw[3]), (7, 6, crm[3]), (10, 6, crm[4]), (11, 6, crm[4]), (12, 6, crm[3]), (13, 6, strw[3]),
        (7, 7, strw[2]), (8, 7, crm[4]), (9, 7, crm[4]), (10, 7, crm[4]), (11, 7, crm[3]), (12, 7, crm[3]), (13, 7, strw[2]),
        (8, 8, crm[4]), (9, 8, dw[1]), (10, 8, crm[4]), (11, 8, dw[1]), (12, 8, crm[3]), (13, 8, dw[0]),
    ]
    for sx, sy, sc in skull_pts:
        cv.set(sx, sy, sc)

    # Deep dark eye socket & nostril
    for ex, ey in [(8, 5), (9, 5), (8, 6), (9, 6)]:
        cv.set(ex, ey, dw[0])
    cv.set(13, 6, dw[0])

    return cv


# ---------------------------------------------------------------------------
# 6. ph-bone-pile-l (32x16, 2x1): 큰 뼈 더미(엄니 하나)
# ---------------------------------------------------------------------------
def draw_bone_pile_large(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 16)
    kuro = P["kuro"]
    dw = P["darkwood"]
    soil = P["soil"]
    crm = P["cream"]
    strw = P["straw"]
    yel = P["yellow"]
    aka = P["aka"]

    # Ground contact shadow & dark bone-bed hollow
    cv.ellipse_fill(15.5, 13.0, 13.8, 2.3, kuro[0])
    cv.ellipse_fill(12.5, 11.2, 9.8, 2.8, dw[0])
    cv.hline(3, 28, 14, kuro[0])
    for sx in (5, 11, 18, 24):
        cv.set(sx, 13, soil[1])

    # 1. Left section (x=2..14): Curved spinal ridge + 3 angled 3/4 rib arches + foreground femur
    # Vertebrae spine running across upper-back (x=4..14, y=3..5)
    for vx in range(4, 15):
        vy = 4 if vx < 11 else 5
        cv.set(vx, vy - 1, dw[1])
        cv.set(vx, vy, crm[6] if vx % 2 == 0 else crm[4])
        cv.set(vx, vy + 1, strw[3])
        # Dorsal neural spine nubs every 2px!
        if vx % 2 == 1:
            cv.set(vx, vy - 1, crm[5])
            cv.set(vx, vy - 2, dw[1])

    # 3 curved forward-sweeping ribs hanging from the spine in 3/4 angle
    rib_curves = [
        [(5, 5), (4, 6), (3, 8), (3, 10), (4, 11)],
        [(8, 5), (7, 6), (6, 8), (6, 10), (7, 11)],
        [(11, 5), (10, 6), (9, 8), (9, 10)],
        [(13, 6), (12, 7), (12, 9), (12, 10)],
    ]
    for curve in rib_curves:
        for i, (rx, ry) in enumerate(curve):
            cv.set(rx, ry, crm[5] if i <= 1 else crm[4])
            cv.set(rx + 1, ry, crm[4] if i == 0 else strw[3])
            cv.set(rx + 2, ry, dw[0])

    # Heavy foreground femur bone angled naturally across lower-left (x=1..13, y=12..10)
    for bx, by, bc in [
        (1, 12, crm[5]), (2, 11, crm[6]), (2, 12, crm[6]), (2, 13, strw[3]),
        (3, 12, crm[5]), (3, 13, crm[4]),
    ]:
        cv.set(bx, by, bc)
    for x in range(4, 11):
        fy = 12 if x <= 6 else 11
        cv.set(x, fy, crm[5] if x < 8 else crm[4])
        cv.set(x, fy + 1, strw[3] if x < 8 else strw[2])
        cv.set(x, fy + 2, dw[0])
    for bx, by, bc in [
        (11, 10, crm[5]), (12, 10, crm[4]),
        (11, 11, crm[4]), (12, 11, strw[3]),
        (11, 12, strw[2]), (12, 12, dw[0]),
    ]:
        cv.set(bx, by, bc)

    # 2. Center megafauna skull / cranium in 3/4 top-front view (x=13..23, y=3..12)
    for ox in range(15, 21):
        cv.set(ox, 2, dw[1])
    for y in range(3, 12):
        for x in range(14, 23):
            if y == 3 and (x < 15 or x > 20):
                continue
            if y == 11 and (x < 15 or x > 21):
                continue
            if x == 14 and y >= 7:
                c = strw[3]
            elif y <= 6:
                c = crm[6] if (x <= 19 and y <= 5) else (crm[5] if x <= 21 else crm[4])
            elif y <= 9:
                c = crm[5] if x <= 16 else (crm[4] if x <= 20 else strw[3])
            else:
                c = crm[4] if x <= 18 else strw[2]
            cv.set(x, y, c)

    # Skull suture crack, hollow dark eye orbit, nasal opening, and jaw teeth
    cv.set(18, 4, strw[3])
    cv.set(19, 5, strw[3])
    for ex, ey in [(16, 7), (17, 7), (16, 8), (17, 8)]:
        cv.set(ex, ey, dw[0])
    cv.set(18, 8, dw[1])
    cv.set(21, 7, dw[0])
    cv.set(21, 8, dw[1])
    for tx in (15, 17, 19):
        cv.set(tx, 12, crm[4])
        cv.set(tx + 1, 12, dw[0])

    # 3. ONE prominent sweeping Mammoth Tusk ("엄니 하나") curving out and upward to gleaming tip!
    tusk_centerline = [
        (19, 9, 3),
        (20, 10, 3),
        (21, 10, 3),
        (22, 11, 3),
        (23, 11, 3),
        (24, 11, 3),
        (25, 10, 3),
        (26, 9, 3),
        (27, 8, 2),
        (28, 7, 2),
        (28, 6, 2),
        (29, 5, 2),
        (29, 4, 2),
        (29, 3, 1),
        (28, 2, 1),
    ]
    for tx, ty, th in tusk_centerline:
        cv.set(tx, ty + th, dw[0])
        cv.set(tx + 1, ty + th - 1, dw[1])
        cv.set(tx - 1, ty - 1, dw[1])

    for idx, (tx, ty, th) in enumerate(tusk_centerline):
        if th == 3:
            if idx == 1:
                cv.set(tx, ty, aka[4])
                cv.set(tx, ty + 1, aka[3])
                cv.set(tx, ty + 2, aka[1])
            else:
                cv.set(tx, ty, crm[6] if idx >= 4 else crm[5])
                cv.set(tx, ty + 1, yel[5] if idx % 3 != 0 else crm[4])
                cv.set(tx, ty + 2, strw[3])
        elif th == 2:
            cv.set(tx, ty, crm[6])
            cv.set(tx + 1, ty, crm[4])
            cv.set(tx, ty + 1, yel[5])
        else:
            cv.set(tx, ty, crm[6])
            cv.set(tx + 1, ty + 1, crm[4])

    cv.hline(21, 29, 14, kuro[0])
    cv.hline(23, 28, 13, kuro[0])

    return cv


# ---------------------------------------------------------------------------
# 7. ph-bonfire (32x32, 2x2): 큰 화톳불(돌 테 + 세운 장작)
# ---------------------------------------------------------------------------
def draw_bonfire(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(32, 32)
    kuro = P["kuro"]
    asp = P["asphalt"]
    stone = P["stone"]
    dw = P["darkwood"]
    wood = P["wood"]
    cha = P["cha"]
    ced = P["cedar"]
    red = P["red"]
    org = P["orange"]
    yel = P["yellow"]
    rt = P["rooftile"]
    crm = P["cream"]

    # Ground contact shadow under stone ring
    cv.ellipse_fill(16.5, 25.0, 14.2, 5.8, kuro[0])
    cv.ellipse_fill(16.0, 24.0, 12.5, 5.0, kuro[1])

    def draw_boulder(cx: int, cy: int, rx: int, ry: int, fire_dir: tuple[int, int]) -> None:
        fx, fy = fire_dir
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx / (rx + 0.35)) ** 2 + (dy / (ry + 0.35)) ** 2 <= 1.0:
                    px, py = cx + dx, cy + dy
                    is_border = ((dx / (rx - 0.55)) ** 2 + (dy / (ry - 0.55)) ** 2 > 1.0) if (rx > 1 and ry > 1) else False
                    fire_dot = dx * fx + dy * fy
                    if dy == ry or (is_border and dy > 0):
                        c = kuro[0]
                    elif is_border and fire_dot <= 0:
                        c = kuro[1]
                    elif dy <= 0:
                        if fire_dot > 1:
                            c = org[4] if fire_dot > 3 else org[2]
                        elif dx <= 0:
                            c = stone[4]
                        else:
                            c = stone[3]
                    else:
                        if fire_dot > 2:
                            c = org[2]
                        elif dx <= 0:
                            c = stone[2]
                        else:
                            c = kuro[2]
                    cv.set(px, py, c)

    # 1. Back half of stone ring
    for s in [
        (7, 19, 3, 2, (1, 1)),
        (11, 17, 3, 2, (1, 1)),
        (16, 16, 3, 2, (0, 1)),
        (21, 17, 3, 2, (-1, 1)),
        (25, 19, 3, 2, (-1, 1)),
    ]:
        draw_boulder(*s)

    # 2. Glowing ash & ember pit inside ring
    cv.ellipse_fill(16.0, 22.0, 9.2, 3.6, dw[0])
    cv.ellipse_fill(16.0, 22.0, 7.8, 2.8, red[1])
    cv.ellipse_fill(16.0, 21.8, 5.8, 2.0, red[3])
    for ex, ey, ec in [
        (11, 22, org[3]), (13, 23, org[4]), (15, 22, org[5]),
        (17, 23, org[4]), (19, 22, org[3]), (21, 22, red[4]),
        (14, 21, rt[6]), (18, 21, org[5]), (12, 21, asp[1]), (20, 23, asp[1]),
    ]:
        cv.set(ex, ey, ec)

    # Helper to draw a distinct standing split timber log with bark + cut 3/4 oval end-grain
    def draw_standing_log(x_top: int, y_top: int, x_bot: int, y_bot: int, inner_side: int) -> None:
        steps = max(abs(x_bot - x_top), abs(y_bot - y_top), 1)
        for i in range(steps + 1):
            t = i / steps
            lx = round(x_top + (x_bot - x_top) * t)
            ly = round(y_top + (y_bot - y_top) * t)
            cv.set(lx - 1, ly, org[3] if (inner_side == -1 and 2 < i < steps - 1) else dw[0])
            cv.set(lx, ly, cha[4] if i % 3 != 0 else wood[2])
            cv.set(lx + 1, ly, org[3] if (inner_side == 1 and 2 < i < steps - 1) else dw[1])
        # Crisp sawn wood top cap at (x_top, y_top)
        cv.set(x_top, y_top - 1, ced[5])
        cv.set(x_top - 1, y_top, ced[4])
        cv.set(x_top, y_top, ced[6])
        cv.set(x_top + 1, y_top, cha[4])

    # 3. Back/Side Standing Tepee Logs ("세운 장작") visibly poking out left & right of flame!
    draw_standing_log(9, 12, 7, 22, 1)
    draw_standing_log(23, 12, 25, 22, -1)
    draw_standing_log(13, 9, 10, 22, 1)
    draw_standing_log(19, 9, 22, 22, -1)

    # 4. Roaring Multi-Tongued Bonfire Flame (y=2..21) rising through the tepee of logs
    outer_flames = [
        [(16, 2), (14, 7), (11, 10), (10, 15), (10, 19), (12, 21), (20, 21), (22, 19), (22, 14), (20, 10), (18, 6)],
        [(11, 8), (10, 12), (12, 13)],
        [(21, 8), (22, 12), (20, 14)],
    ]
    for poly in outer_flames:
        cv.poly_fill(poly, red[3])
    for fx, fy in [(10, 11), (10, 14), (10, 18), (22, 11), (22, 15), (22, 18), (15, 3), (17, 4)]:
        cv.set(fx, fy, red[2])

    cv.poly_fill([(16, 5), (14, 9), (12, 13), (11, 18), (13, 21), (19, 21), (21, 18), (20, 13), (18, 9)], org[3])
    cv.poly_fill([(16, 7), (14, 11), (13, 17), (14, 21), (18, 21), (19, 17), (18, 12)], org[4])
    cv.poly_fill([(16, 10), (14, 14), (14, 19), (18, 19), (18, 14)], org[5])
    for gx, gy in [(16, 8), (15, 9), (14, 13), (18, 14), (14, 16), (18, 16), (15, 17), (17, 17)]:
        cv.set(gx, gy, rt[6])
    for wx, wy in [(15, 18), (16, 18), (17, 18), (15, 19), (16, 19), (17, 19), (16, 17)]:
        cv.set(wx, wy, crm[6] if wx == 16 else yel[5])

    # 5. Foreground Standing Tepee Logs leaning inward at lower fire base (flames lick naturally over upper tips!)
    # Front-left standing log: bottom (10, 24) leaning up-inward to (13, 18)
    for i in range(7):
        lx = 10 + (i * 3) // 6
        ly = 24 - i
        cv.set(lx - 1, ly, dw[0] if i < 5 else red[2])
        cv.set(lx, ly, cha[4] if i < 4 else (cha[3] if i < 6 else org[3]))
        cv.set(lx + 1, ly, wood[2] if i < 3 else (red[3] if i < 5 else org[5]))
    cv.set(10, 24, ced[5])
    cv.set(9, 24, cha[4])

    # Front-right standing log: bottom (22, 24) leaning up-inward to (19, 18)
    for i in range(7):
        rx_p = 22 - (i * 3) // 6
        ry_p = 24 - i
        cv.set(rx_p + 1, ry_p, dw[0] if i < 5 else red[2])
        cv.set(rx_p, ry_p, wood[3] if i < 4 else (wood[2] if i < 6 else org[3]))
        cv.set(rx_p - 1, ry_p, cha[3] if i < 3 else (red[3] if i < 5 else org[5]))
    cv.set(22, 24, ced[4])
    cv.set(23, 24, wood[3])

    # Central front vertical-ish split log stub at (16, 21..25) wrapped by bright flame licks above
    for ly in range(21, 25):
        cv.set(15, ly, red[3] if ly == 21 else dw[1])
        cv.set(16, ly, cha[3] if ly >= 22 else org[3])
        cv.set(17, ly, red[2] if ly == 21 else dw[0])
    # Bright flame licks wrapping cleanly around the tepee intersection
    for fx, fy, fc in [(14, 17, rt[6]), (15, 17, crm[6]), (16, 18, crm[6]), (17, 17, rt[6]), (16, 19, yel[5]), (15, 20, org[5]), (17, 20, org[4])]:
        cv.set(fx, fy, fc)

    # Rising sparks
    for sx, sy, sc in [
        (16, 1, org[4]), (13, 3, org[5]), (13, 4, red[3]),
        (19, 2, rt[6]), (10, 6, org[4]), (22, 6, red[4]),
        (8, 9, org[3]), (24, 9, org[4]),
    ]:
        cv.set(sx, sy, sc)

    # 6. Front half of 3/4 stone ring overlapping log bases
    for s in [
        (5, 22, 3, 3, (1, 0)),
        (27, 22, 3, 3, (-1, 0)),
        (8, 25, 3, 3, (1, -1)),
        (24, 25, 3, 3, (-1, -1)),
        (13, 27, 3, 3, (0, -1)),
        (19, 27, 3, 3, (0, -1)),
    ]:
        draw_boulder(*s)

    return cv


# ---------------------------------------------------------------------------
# 8. ph-bridge-post (16x32, 1x2): 다리 기둥(밧줄 감은 말뚝 한 쌍)
# ---------------------------------------------------------------------------
def draw_bridge_post(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(16, 32)
    kuro = P["kuro"]
    dw = P["darkwood"]
    wood = P["wood"]
    cha = P["cha"]
    ced = P["cedar"]
    strw = P["straw"]
    yel = P["yellow"]
    stone = P["stone"]
    soil = P["soil"]

    # Ground contact shadow
    cv.ellipse_fill(8.8, 29.0, 6.2, 2.2, kuro[0])
    cv.ellipse_fill(8.0, 28.3, 5.0, 1.8, dw[0])

    def draw_timber_stake(x0: int, x1: int, ty: int, by: int) -> None:
        """Draw a hand-hewn round timber post with chamfered bark crown & 4px-tall 3/4 oval cut top."""
        mid_x = (x0 + x1) // 2
        for y in range(ty + 2, by + 1):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or y == by:
                    c = dw[0] if x == x1 or y == by else dw[1]
                elif x == x0 + 1:
                    c = cha[5] if (y * 3 + x) % 5 != 0 else cha[4]
                elif x <= mid_x:
                    c = cha[4] if (y + x) % 4 != 0 else wood[3]
                elif x < x1 - 1:
                    c = cha[3] if (y % 5 != 0) else wood[2]
                else:
                    c = dw[2]
                cv.set(x, y, c)
            if y == ty + 4:
                for x in range(x0 + 1, x1):
                    cv.set(x, y, dw[1])

        # Rounded 4px-tall 3/4 oval end-grain cap (chamfered outer corners so not boxy!)
        for x in range(x0 + 1, x1):
            cv.set(x, ty, dw[1])
            cv.set(x, ty + 3, ced[6] if x <= mid_x else ced[5])
        for y in (ty + 1, ty + 2):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    c = dw[1] if x == x0 else dw[0]
                elif x == mid_x and y == ty + 2:
                    c = cha[4]
                else:
                    c = ced[6] if x <= mid_x else ced[4]
                cv.set(x, y, c)

    # Pair of staggered timber posts ("말뚝 한 쌍"):
    # Back-left taller stake (x=2..8, y=2..28) + Front-right companion stake (x=7..13, y=5..29)
    draw_timber_stake(2, 8, 2, 28)
    draw_timber_stake(7, 13, 5, 29)

    # Contoured braided hemp rope coils wrapping naturally around the TWO round cylinders!
    # Notice the 1px 3/4 curve dip across each post + pinched waist at x=7..8 between posts!
    def draw_curved_rope_band(y_base: int, n_coils: int) -> None:
        for c_idx in range(n_coils):
            for x in range(2, 14):
                # 3/4 cylinder curvature: rope curves down +1px on front of each round post
                if x in (4, 5, 6):
                    dy = 1
                elif x in (9, 10, 11):
                    dy = 2
                elif x in (7, 8):
                    dy = 1  # pinched figure-8 lashing notch between the two posts!
                elif x in (2, 3):
                    dy = 0
                else:
                    dy = 1
                ry = y_base + c_idx + dy
                if x == 2:
                    col = dw[1]
                elif x == 13:
                    col = dw[0]
                elif x in (7, 8):
                    # Cross-lashed vertical/diagonal binding knot in center cleft
                    col = yel[5] if (c_idx + x) % 2 == 0 else strw[2]
                else:
                    twist = (x + c_idx) % 3
                    if x <= 6:
                        col = yel[5] if twist == 0 else (strw[4] if twist == 1 else strw[3])
                    elif x <= 10:
                        col = strw[4] if twist == 0 else (strw[3] if twist == 1 else strw[2])
                    else:
                        col = strw[2] if twist != 2 else strw[1]
                cv.set(x, ry, col)
                # Top & bottom shadow lines hugging the curved coil band
                if c_idx == 0 and x not in (2, 13):
                    cv.set(x, ry - 1, dw[1])
                if c_idx == n_coils - 1 and x not in (2, 13):
                    cv.set(x, ry + 1, dw[0])

    # Upper heavy figure-8 bridge rope lashing (4 coils) + side mooring ring/knot
    draw_curved_rope_band(y_base=10, n_coils=4)
    # Chunky rope knot & hanging frayed tail at front-center + side taut cable stub
    cv.set(1, 11, dw[1])
    cv.set(1, 12, yel[4])
    cv.set(1, 13, strw[3])
    cv.set(1, 14, dw[0])
    cv.set(14, 12, dw[1])
    cv.set(14, 13, strw[3])
    cv.set(14, 14, strw[2])
    cv.set(14, 15, dw[0])
    for ty, tx in [(16, 7), (17, 6), (18, 6), (19, 5)]:
        cv.set(tx, ty, yel[4] if ty < 18 else strw[4])
        cv.set(tx + 1, ty, dw[0])

    # Lower reinforcing rope binding (3 curved coils)
    draw_curved_rope_band(y_base=20, n_coils=3)

    # Wedged river stones & earth anchoring post pair into ground
    for sx, sy, sc in [
        (2, 28, stone[3]), (3, 27, stone[4]), (3, 28, stone[3]), (4, 28, stone[2]), (3, 29, kuro[1]),
        (5, 29, soil[2]), (6, 29, soil[1]),
        (11, 29, stone[3]), (12, 28, stone[4]), (12, 29, stone[2]), (13, 29, kuro[2]), (12, 30, kuro[0]),
    ]:
        cv.set(sx, sy, sc)

    return cv


# ---------------------------------------------------------------------------
# 9. ph-bush (16x16, 1x1): 덤불
# ---------------------------------------------------------------------------
def draw_bush(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(16, 16)
    kuro = P["kuro"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]

    # Ground contact shadow (wide & grounded — no lollipop stem!)
    cv.hline(2, 14, 14, kuro[0])
    cv.hline(4, 13, 15, kuro[0])

    # Grounded 3-mound prehistoric wild shrub sitting directly on the earth (y=3..13, x=1..14)
    crowns = [
        (5, 10, 4, 3),
        (11, 10, 4, 3),
        (8, 7, 5, 4),
        (8, 11, 5, 2),
    ]
    for cx, cy, rx, ry in crowns:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                px, py = cx + dx, cy + dy
                if not (1 <= px <= 14 and 2 <= py <= 13):
                    continue
                if (dx / (rx + 0.45)) ** 2 + (dy / (ry + 0.45)) ** 2 <= 1.0:
                    if py == 13:
                        c = fol[0]
                    elif py == 12:
                        c = fol[1] if (px % 3 == 0) else fol[2]
                    else:
                        lit = -dx * 0.5 - (py - 6) * 0.95
                        if lit > 1.9:
                            c = grn[5]
                        elif lit > 0.6:
                            c = grn[4]
                        elif lit > -0.7:
                            c = grn[3]
                        elif lit > -1.8:
                            c = grn[2] if (px + py) % 2 == 0 else fol[3]
                        else:
                            c = fol[2] if px < 13 else fol[1]
                    cv.set(px, py, c)

    # Arching prehistoric fern fronds sprouting from top & sides for unmistakable Stone-Age flora silhouette!
    fronds = [
        # Upper-left arching frond
        (3, 5, grn[5]), (2, 4, grn[5]), (1, 4, grn[4]), (2, 5, grn[4]),
        # Top crest frond
        (6, 2, grn[5]), (7, 2, grn[5]), (8, 2, grn[4]),
        # Upper-right frond
        (12, 5, grn[4]), (13, 4, mid[6]), (14, 4, grn[3]), (13, 5, grn[3]),
        # Lower-left & lower-right spreading leaves
        (1, 9, grn[4]), (1, 10, grn[3]), (1, 11, fol[1]),
        (14, 9, grn[3]), (14, 10, fol[2]), (14, 11, fol[0]),
    ]
    for fx, fy, fc in fronds:
        cv.set(fx, fy, fc)

    # Crisp interior leaf-cluster pockets & bottom grounding outline
    for cx, cy, cc in [
        (7, 6, grn[3]), (8, 6, fol[3]),
        (5, 7, grn[3]), (6, 8, fol[2]), (6, 9, fol[1]),
        (10, 7, fol[3]), (10, 8, fol[2]), (10, 9, fol[1]),
        (4, 12, fol[1]), (8, 12, fol[1]), (12, 12, fol[0]),
        (5, 5, grn[5]), (6, 4, grn[5]), (4, 8, grn[4]), (8, 9, grn[4]), (9, 9, grn[3]),
    ]:
        cv.set(cx, cy, cc)
    for x in range(2, 14):
        if cv.get(x, 13)[3] > 0:
            cv.set(x, 13, fol[0])

    return cv


# ---------------------------------------------------------------------------
# 10. ph-canoe (48x16, 3x1): 통나무배(속을 판)
# ---------------------------------------------------------------------------
def draw_canoe(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 16)
    kuro = P["kuro"]
    dw = P["darkwood"]
    wood = P["wood"]
    cha = P["cha"]
    fw = P["floorwood"]
    ced = P["cedar"]
    strw = P["straw"]
    yel = P["yellow"]
    aka = P["aka"]
    crm = P["cream"]

    # Ground / shore contact shadow under curved keel
    cv.hline(8, 40, 15, kuro[0])
    cv.hline(5, 43, 14, kuro[0])
    cv.hline(3, 45, 13, kuro[1])

    # Sleek tapered dugout log geometry across x=1..46
    for x in range(1, 47):
        dist_end = min(x - 1, 46 - x)  # 0 at tips, 22 at midship
        if dist_end == 0:
            y_top, y_rim_s, y_bot = 3, 5, 7
        elif dist_end == 1:
            y_top, y_rim_s, y_bot = 3, 6, 8
        elif dist_end == 2:
            y_top, y_rim_s, y_bot = 3, 7, 10
        elif dist_end == 3:
            y_top, y_rim_s, y_bot = 3, 8, 11
        elif dist_end <= 5:
            y_top, y_rim_s, y_bot = 3, 9, 12
        else:
            y_top, y_rim_s, y_bot = 3, 9, 13

        # 1. North (far) gunwale rim + outline
        cv.set(x, y_top, dw[1] if x < 38 else dw[0])
        if dist_end >= 2:
            cv.set(x, y_top + 1, cha[6] if x < 35 else cha[5])

        # 2. Hollowed-out dugout interior trough ("속을 판" 3/4 top plane)
        if dist_end >= 5:
            for y in range(y_top + 2, y_rim_s):
                if y == y_top + 2:
                    cv.set(x, y, dw[1] if (x % 4 != 0) else dw[2])
                elif y == y_top + 3:
                    cv.set(x, y, wood[2] if (x + y) % 3 != 0 else cha[2])
                else:
                    cv.set(x, y, cha[3] if (x % 5 != 0) else wood[3])
        else:
            # Solid carved tapered bow/stern decks
            for y in range(y_top + 1, y_rim_s):
                cv.set(x, y, cha[6] if (y == y_top + 1 and x < 24) else cha[4])

        # 3. South (near) gunwale rim top edge (1px bright chiseled lip!)
        if dist_end >= 1:
            cv.set(x, y_rim_s, cha[7] if (5 <= x <= 34) else cha[6])

        # 4. Front 3/4 vertical curved log hull flank
        for y in range(y_rim_s + 1, y_bot + 1):
            if y == y_bot or dist_end == 0:
                c = dw[0]
            elif y == y_rim_s + 1:
                c = fw[4] if (x + y) % 6 != 0 else cha[4]
                if x > 39:
                    c = cha[3]
            elif y == y_rim_s + 2:
                c = cha[3] if x <= 37 else wood[2]
            else:
                c = wood[1] if x <= 37 else dw[1]
            cv.set(x, y, c)

    # Upswept carved dugout prow tips at bow (x=1..3) & stern (x=44..46)
    cv.set(1, 2, dw[1])
    cv.set(2, 2, dw[1])
    cv.set(2, 3, cha[6])
    cv.set(1, 3, cha[6])
    cv.set(46, 2, dw[0])
    cv.set(45, 2, dw[1])
    cv.set(45, 3, cha[5])
    cv.set(46, 3, cha[4])

    # Braided vine/rope mooring lashings wrapped around bow (x=7..8) and stern (x=39..40)
    for lx in (7, 8, 39, 40):
        for ly in range(3, 13):
            if ly in (3, 12):
                cv.set(lx, ly, dw[0])
            elif ly in (4, 8, 9):
                cv.set(lx, ly, yel[4] if lx % 2 == 1 else strw[4])
            else:
                cv.set(lx, ly, strw[3] if lx % 2 == 1 else strw[2])

    # Two transverse wooden thwarts / bench planks set inside the hollowed trough
    for tx in (15, 16, 31, 32):
        for ty in range(5, 9):
            cv.set(tx, ty, ced[5] if tx in (15, 31) else ced[4])
        if tx in (16, 32):
            for ty in range(5, 9):
                cv.set(tx + 1, ty, dw[0])

    # Hand-carved wooden paddle resting inside the canoe trough (x=18..30, y=6..8)
    cv.set(18, 7, yel[5])
    for px in range(19, 26):
        cv.set(px, 7, yel[4] if px < 24 else fw[4])
        cv.set(px, 8, dw[1])
    for bx in range(26, 31):
        cv.set(bx, 6, yel[5] if bx < 29 else fw[5])
        cv.set(bx, 7, fw[4])
        cv.set(bx, 8, dw[0])

    # Tribal red-ochre & bone-white chevron warpaint motif along outer hull flank
    for wx in range(11, 37, 4):
        cv.set(wx, 10, aka[4])
        cv.set(wx + 1, 11, aka[3])
        cv.set(wx + 2, 10, aka[4])
        cv.set(wx + 1, 10, crm[4])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    P = load_palette()

    builders = {
        "ph-araucaria": (48, 80, draw_araucaria),
        "ph-basalt-columns": (32, 48, draw_basalt_columns),
        "ph-basket": (16, 16, draw_basket),
        "ph-berry-bush": (32, 16, draw_berry_bush),
        "ph-bone-pile": (16, 16, draw_bone_pile),
        "ph-bone-pile-l": (32, 16, draw_bone_pile_large),
        "ph-bonfire": (32, 32, draw_bonfire),
        "ph-bridge-post": (16, 32, draw_bridge_post),
        "ph-bush": (16, 16, draw_bush),
        "ph-canoe": (48, 16, draw_canoe),
    }

    for item_id, (ew, eh, fn) in builders.items():
        cv = fn(P)
        assert (cv.w, cv.h) == (ew, eh), f"{item_id}: got {(cv.w, cv.h)}, expected {(ew, eh)}"
        out_path = OUT_DIR / f"{item_id}.png"
        cv.save(out_path)
        print(f"wrote {out_path.name} ({cv.w}x{cv.h})")


if __name__ == "__main__":
    main()
