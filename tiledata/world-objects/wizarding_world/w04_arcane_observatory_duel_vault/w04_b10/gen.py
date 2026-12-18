#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b10.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b10
Title: 마법 정원·약초 온실·분수·유리돔·마법 수목 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
Foliage Rule: Strictly clustered, irregular, jagged/serrated leaf tufts (ZERO smooth ovals/circles).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 64) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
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
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def jagged_leaf_tuft(
        self,
        cx: int,
        cy: int,
        ramp: list[RGBA],
        base_idx: int,
        variant: int = 0,
        silver_tip: RGBA | None = None,
    ) -> None:
        """Stamp an irregular, jagged/serrated 4-6px multi-leaf cluster (NEVER a smooth oval)."""
        n = len(ramp)
        c_dark = ramp[max(0, base_idx - 2)]
        c_shd = ramp[max(0, base_idx - 1)]
        c_mid = ramp[min(n - 1, max(0, base_idx))]
        c_lit = ramp[min(n - 1, base_idx + 1)]
        c_hi = silver_tip if silver_tip is not None else ramp[min(n - 1, base_idx + 2)]

        v = variant % 4
        if v == 0:
            # 3-pointed serrated crown leaf clump (jagged spikes up/left/right)
            pts = [
                (-2, -1, c_lit), (0, -2, c_hi), (2, -1, c_mid),
                (-3, 0, c_lit), (-1, -1, c_hi), (0, -1, c_lit), (1, 0, c_mid), (3, 0, c_shd),
                (-2, 1, c_mid), (-1, 0, c_lit), (0, 0, c_mid), (2, 1, c_shd),
                (-1, 2, c_dark), (1, 2, c_dark),
            ]
        elif v == 1:
            # Asymmetric left-swept serrated bough tuft
            pts = [
                (-2, -2, c_hi), (0, -1, c_lit), (2, -2, c_mid),
                (-3, -1, c_lit), (-1, -1, c_lit), (1, -1, c_mid),
                (-2, 0, c_mid), (-1, 0, c_mid), (0, 0, c_shd), (2, 0, c_shd),
                (-3, 1, c_shd), (0, 1, c_dark), (1, 1, c_dark),
            ]
        elif v == 2:
            # Forked spiky shrub/briar cluster
            pts = [
                (-1, -2, c_hi), (1, -2, c_lit),
                (-2, -1, c_lit), (0, -1, c_lit), (2, -1, c_mid),
                (-3, 0, c_mid), (-1, 0, c_mid), (1, 0, c_shd), (3, 0, c_dark),
                (-2, 1, c_dark), (0, 1, c_shd), (2, 1, c_dark),
            ]
        else:
            # Cascading pointed willow/topiary feather-leaf tuft
            pts = [
                (0, -2, c_hi), (-2, -1, c_lit), (1, -1, c_mid),
                (-1, 0, c_lit), (0, 0, c_mid), (2, 0, c_shd),
                (-2, 1, c_mid), (0, 1, c_shd), (1, 2, c_dark), (-1, 2, c_shd),
            ]
        for dx, dy, col in pts:
            self.px(cx + dx, cy + dy, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w04-grd-tre (4x5 = 64x80, Class C)
# Ancient gnarled wizard-grounds weeping willow tree with cascading irregular jagged emerald-and-silver foliage clusters.
# CRITICAL FOLIAGE RULE: 100% clustered, irregular, jagged/serrated organic foliage (ZERO smooth ovals/circles).
# ---------------------------------------------------------------------------
def make_grd_tre() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]
    mos = R["moss"]
    gls = R["glass"]

    # Jagged mossy root tufts on ground (polygonal/serrated tufts, zero smooth ellipses)
    for rx0, ry0 in ((12, 73), (22, 75), (36, 75), (47, 73)):
        c.jagged_leaf_tuft(rx0, ry0, mos, 2, variant=rx0)

    # Layer 1: Deep cool-shadow rear weeping willow boughs (irregular staggered clusters)
    rear_boughs = [
        (15, 19), (22, 13), (31, 10), (41, 13), (49, 20),
        (10, 27), (19, 25), (32, 23), (44, 25), (53, 28),
    ]
    for idx, (bx, by) in enumerate(rear_boughs):
        c.jagged_leaf_tuft(bx, by, mid, 2, variant=idx)
        c.jagged_leaf_tuft(bx + 2, by + 2, fol, 1, variant=idx + 1)

    # Ancient gnarled twisted willow trunk & 5 sprawling buttress root claws (y=32..75)
    c.poly(
        [
            (22, 33), (28, 37), (33, 33), (40, 35),
            (37, 45), (36, 56), (39, 66), (47, 73),
            (37, 74), (32, 70), (26, 75), (16, 73),
            (24, 65), (26, 55), (25, 44),
        ],
        dw[2],
    )
    # Furrowed sunlit left bark ridges & dark right bark crevices + glowing hollow knot
    for ty in range(38, 69):
        tw = (ty // 5) % 2
        c.px(26 + tw, ty, wd[4])
        c.px(27 + tw, ty, cd[3])
        c.px(29 + tw, ty, wd[2])
        c.px(35 + tw, ty, dw[1])
        c.px(36 + tw, ty, dw[0])
    # Sprawling root claws
    c.line(25, 65, 13, 73, wd[4])
    c.line(26, 66, 14, 73, wd[2])
    c.line(29, 68, 22, 75, wd[3])
    c.line(35, 68, 40, 75, dw[2])
    c.line(37, 65, 50, 72, dw[1])
    # Arcane glowing tree-hollow knot in trunk center (x=30..33, y=54..59)
    c.rect(30, 54, 33, 59, dw[0])
    c.vline(31, 55, 58, gls[4])
    c.hline(30, 33, 59, wd[3])

    # Layer 2:Cascading irregular jagged Weeping Willow Frond Curtains!
    # Staggered vertical/diagonal serrated leaf strands of varied uneven lengths (y_end 42..64)
    frond_specs = [
        # (x_top, y_top, y_bot, sway_dir, shade_bias)
        (6, 26, 54, -1, 3), (9, 22, 60, -1, 4), (12, 18, 51, 0, 4), (15, 15, 63, -1, 3),
        (18, 13, 47, 0, 4), (21, 11, 56, -1, 5), (24, 9, 43, 0, 5), (27, 8, 40, 0, 4),
        (31, 7, 38, 0, 4), (35, 9, 41, 1, 4), (38, 11, 46, 0, 3), (41, 12, 58, 1, 3),
        (44, 15, 50, 1, 3), (47, 17, 64, 1, 2), (50, 20, 55, 1, 3), (53, 23, 61, 1, 2),
        (56, 27, 52, 1, 2),
    ]
    for fi, (fx, y0, y1, sway, sb) in enumerate(frond_specs):
        cur_x = fx
        for y in range(y0, y1 + 1):
            dy = y - y0
            # Irregular jagged leaf barbs jutting left/right every 2-3px
            if dy > 6 and dy % 7 == (fi % 5):
                cur_x = max(3, min(60, cur_x + sway))
            # Core strand tone transitions from emerald crown down to shimmering silver-teal tips
            if y > y1 - 5:
                col_core = cw[4] if sb >= 4 else tl[4]
            elif dy < 10:
                col_core = grn[min(5, sb)]
            else:
                col_core = fol[min(6, sb)] if fi % 2 == 0 else mid[min(6, sb + 1)]
            c.px(cur_x, y, col_core)
            # Serrated alternating side leaf blades (never smooth vertical bars!)
            if dy % 3 == 0:
                c.px(cur_x - 1, y, tl[5] if y > y1 - 7 else fol[min(6, sb + 1)])
            elif dy % 3 == 1:
                c.px(cur_x + 1, y, mid[max(1, sb - 1)])

    # Layer 3: Multi-lobed jagged crown bough clusters & silver-leafed sunlit tufts (y=5..31)
    crown_clusters = [
        # Uppermost jagged crown crest
        (25, 7, grn, 4, cw[5]), (31, 6, fol, 4, cw[5]), (37, 8, mid, 4, tl[5]),
        # Sunlit top-left & mid-crown multi-lobed boughs
        (18, 11, grn, 4, wh[5]), (23, 12, fol, 5, cw[5]), (29, 11, grn, 4, cw[5]),
        (13, 16, grn, 4, cw[5]), (19, 18, fol, 4, tl[5]), (26, 17, mid, 5, cw[5]),
        (34, 14, fol, 3, tl[4]), (41, 13, mid, 4, tl[5]), (46, 17, fol, 3, None),
        # Lower overhanging serrated willow bough lobes with deep recesses between them
        (9, 22, grn, 4, cw[5]), (15, 24, fol, 4, tl[5]), (22, 23, grn, 3, tl[4]),
        (37, 21, mid, 3, tl[4]), (44, 23, fol, 3, None), (51, 23, mid, 3, None),
    ]
    for idx, (cx0, cy0, cramp, bidx, stip) in enumerate(crown_clusters):
        c.jagged_leaf_tuft(cx0, cy0, cramp, bidx, variant=idx, silver_tip=stip)

    c.shadow_under(13, 51, 76, 77, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline shimmering silver-leaf glints & glowing hollow rune sparks!
    silver_glints = [
        (25, 5), (31, 5), (17, 10), (22, 11), (12, 15), (9, 58),
        (15, 61), (21, 54), (41, 56), (47, 62), (31, 56),
    ]
    for gx, gy in silver_glints:
        c.px_if_opaque(gx, gy, wh[6] if gy != 56 else gls[6])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-grd-fnt (4x3 = 64x48, Class C)
# Carved white-marble academy courtyard fountain crowned with a rearing unicorn statue and sparkling water.
# ---------------------------------------------------------------------------
def make_grd_fnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    gls = R["glass"]
    yl = R["yellow"]

    # Wide 3/4 carved white-marble octagonal courtyard pool base & rim (x=5..58, y=23..44)
    c.ellipse(31.5, 36.5, 26.5, 7.8, cw[1])
    c.ellipse(31.5, 34.0, 26.5, 7.8, cw[3])
    c.ellipse(31.5, 31.0, 26.0, 7.5, wh[5])
    # Carved fluted front marble masonry panels around pool skirt (y=35..42)
    for fx in range(11, 53, 6):
        c.vline(fx, 36, 41, cw[2])
        c.vline(fx + 1, 36, 41, wh[4])

    # Shimmering enchanted turquoise-cyan fountain pool inside marble rim
    c.ellipse(31.5, 31.0, 22.5, 5.6, tl[3])
    c.ellipse(31.5, 31.0, 19.5, 4.6, gls[4])
    c.ellipse_ring(31.5, 31.2, 15.5, 3.4, gls[5], 40)
    c.ellipse_ring(31.5, 31.2, 10.0, 2.2, cw[5], 32)

    # Central carved marble pedestal & upper scalloped spillover bowl (x=23..40, y=18..31)
    c.rect(28, 22, 35, 31, cw[3])
    c.vline(29, 22, 31, wh[5])
    c.ellipse(31.5, 20.5, 8.5, 2.8, cw[3])
    c.ellipse(31.5, 19.8, 8.2, 2.4, wh[5])
    c.ellipse(31.5, 19.8, 6.2, 1.6, gls[5])

    # Sparkling water jets cascading from upper bowl into main pool!
    for wx in (24, 27, 31, 35, 39):
        c.vline(wx, 21, 30, gls[5])
        c.px(wx, 30, wh[6])
        if wx in (27, 35):
            c.vline(wx + 1, 22, 29, cw[5])

    # Sculpted White-Marble Rearing Unicorn Statue crowning center (x=25..38, y=3..19)!
    # Hind legs & marble plinth on upper bowl
    c.rect(29, 17, 34, 19, wh[4])
    c.line(30, 17, 29, 13, wh[5])  # Hind quarters
    c.line(31, 17, 30, 13, cw[3])
    # Rearing equine torso, arched neck, flowing marble mane & tail
    c.poly([(29, 14), (32, 8), (35, 10), (33, 15)], wh[5])
    c.line(28, 14, 25, 16, cw[4])  # Flowing marble tail on left
    c.line(31, 8, 29, 10, wh[6])   # Sculpted mane
    # Rearing forelegs pawing the air on right (x=34..37, y=10..14)
    c.line(34, 11, 37, 10, wh[5])
    c.line(34, 12, 36, 13, cw[4])
    # Unicorn head & gleaming golden spiral horn pointing skyward (y=3..8)!
    c.rect(32, 6, 35, 8, wh[6])
    c.line(35, 6, 38, 3, yl[4])

    c.shadow_ellipse(32.0, 43.0, 26.5, 3.5, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline golden unicorn horn & sparkling water foam highlights
    c.px_if_opaque(37, 4, yl[5])
    c.px_if_opaque(36, 5, wh[6])
    for gx, gy in ((24, 25), (31, 24), (39, 26), (19, 31), (43, 31), (28, 33)):
        c.px_if_opaque(gx, gy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-grd-pot (3x2 = 48x32, Class B)
# Cedar greenhouse bench lined with terracotta pots sprouting leafy mandrakes and glowing blue blossoms.
# ---------------------------------------------------------------------------
def make_grd_pot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    brk = R["brick"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    bl = R["blue"]
    gls = R["glass"]

    # Lower slatted cedar greenhouse shelf + copper watering can & spare pot (y=23..27)
    c.rect(6, 24, 41, 26, wd[2])
    c.hline(6, 41, 24, cd[4])
    c.rect(11, 21, 15, 24, R["orange"][3])  # Copper watering can
    c.line(15, 23, 18, 21, R["yellow"][4])
    c.rect(32, 21, 36, 24, brk[3])          # Spare terracotta pot

    # 3/4 Cedar Greenhouse Bench Top Plane & 4 stout legs (x=3..44, y=14..28)
    for lx in (4, 41):
        c.rect(lx, 19, lx + 2, 28, wd[3])
        c.vline(lx, 19, 28, cd[4])
    c.poly([(5, 14), (42, 14), (44, 18), (3, 18)], cd[4])
    c.hline(5, 42, 14, cd[5])
    c.hline(3, 44, 18, cd[5])
    c.rect(3, 19, 44, 20, wd[3])

    def draw_pot(cx: int, y_rim: int) -> None:
        c.poly([(cx - 4, y_rim + 1), (cx + 4, y_rim + 1), (cx + 3, y_rim + 5), (cx - 3, y_rim + 5)], brk[3])
        c.vline(cx - 3, y_rim + 1, y_rim + 5, brk[5])
        c.hline(cx - 4, cx + 4, y_rim, brk[4])
        c.hline(cx - 3, cx + 3, y_rim, sol[1])
        c.hline(cx - 4, cx + 4, y_rim + 1, brk[5])

    # Pot 1 (Left, cx=11): Chubby Mandrake Root peeking out + serrated leaf crown!
    draw_pot(11, 11)
    c.rect(10, 9, 12, 11, cd[3])
    c.px(10, 10, dw[0])
    c.px(12, 10, dw[0])
    c.jagged_leaf_tuft(11, 6, grn, 3, variant=0)

    # Pot 2 (Center, cx=23): Taller leafy Mandrake with waving rootlet arms!
    draw_pot(23, 11)
    c.rect(22, 8, 24, 11, cd[4])
    c.px(21, 9, cd[3])
    c.px(25, 9, cd[3])
    c.px(22, 9, dw[0])
    c.px(24, 9, dw[0])
    c.jagged_leaf_tuft(23, 5, fol, 4, variant=2)

    # Pot 3 (Right, cx=36): Serrated dark leaves & 3 glowing star-blue magical blossoms!
    draw_pot(36, 11)
    c.jagged_leaf_tuft(36, 8, fol, 3, variant=1)
    for fx, fy in ((34, 5), (38, 6), (36, 3)):
        c.hline(fx - 1, fx + 1, fy, bl[4])
        c.vline(fx, fy - 1, fy + 1, gls[5])

    c.shadow_under(4, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Glowing blue blossom cores
    for fx, fy in ((34, 5), (38, 6), (36, 3)):
        c.px_if_opaque(fx, fy, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-grd-gze (4x3 = 64x48, Class C)
# Delicate wrought-iron Victorian conservatory gazebo arch entwined with blooming crimson roses.
# CRITICAL FOLIAGE RULE: Clustered, irregular, jagged/serrated organic rose foliage (ZERO smooth ovals).
# ---------------------------------------------------------------------------
def make_grd_gze() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    cw = R["coolwhite"]
    stn = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]

    # 3/4 Hexagonal carved stone gazebo floor curb & rear wrought-iron columns (y=20..44)
    c.poly([(13, 35), (50, 35), (57, 42), (6, 42)], stn[4])
    c.poly([(15, 37), (48, 37), (53, 41), (10, 41)], stn[5])
    c.hline(6, 57, 43, stn[2])
    # Rear two wrought-iron conservatory columns + decorative side lattice
    for rx_p in (15, 48):
        c.vline(rx_p, 16, 36, kur[3])
        c.vline(rx_p + 1, 16, 36, stl[2])

    # Victorian Wrought-Iron & Frosted-Glass Conservatory Dome Vault (x=7..56, y=3..18)
    for y in range(5, 18):
        t = (y - 5) / 12.0
        half_w = int(round(8 + 17 * math.sqrt(t)))
        xl, xr = 31 - half_w, 32 + half_w
        for x in range(xl, xr + 1):
            # Curved glass vault ribs every 6px
            if x in (xl, xr) or (x - 31) % 6 == 0:
                col = stl[4] if x < 32 else kur[2]
            else:
                col = gls[5] if (x < 30 and y < 12) else (gls[4] if x < 35 else gls[2])
            c.px(x, y, col)
    # Diagonal sheen across conservatory glass panes
    c.line(20, 13, 27, 7, cw[5])
    c.line(27, 15, 34, 8, cw[5])
    # Wrought-iron eave cornice ring & brass roof spire finial (y=1..5, y=17..19)
    c.hline(6, 57, 18, kur[2])
    c.hline(6, 57, 17, stl[4])
    c.rect(30, 3, 33, 4, yl[4])
    c.vline(31, 1, 3, yl[5])

    # Front two ornate wrought-iron archway pillars + scrollwork spandrels (x=7..9 and x=54..56, y=18..43)
    for fx_p in (7, 54):
        c.rect(fx_p, 18, fx_p + 2, 42, kur[2])
        c.vline(fx_p, 18, 42, stl[4])
        c.rect(fx_p - 1, 40, fx_p + 3, 43, stn[3])
    # Open Gothic iron filigree archway framing front entrance (y=19..25)
    c.line(10, 25, 19, 19, stl[3])
    c.line(53, 25, 44, 19, stl[3])

    # Irregular, jagged/serrated thorny climbing rose vines & crimson blooms entwining columns & arch!
    vine_nodes = [
        # Left column climbing briar tufts
        (8, 37, fol, 3), (9, 32, grn, 3), (7, 27, fol, 4), (10, 22, grn, 4),
        # Arch eave cascading jagged briar clusters
        (14, 18, grn, 4), (20, 17, fol, 4), (25, 18, grn, 3),
        (39, 18, fol, 3), (45, 17, grn, 3), (50, 19, fol, 3),
        # Right column climbing briar tufts
        (55, 24, fol, 3), (53, 30, mid := R["midori"], 3), (55, 36, fol, 2),
    ]
    for idx, (vx, vy, vr, bi) in enumerate(vine_nodes):
        c.jagged_leaf_tuft(vx, vy, vr, bi, variant=idx)

    # Multi-petal irregular crimson & pink rose blossoms nestled among serrated briar leaves
    roses = [
        (8, 35, rd), (10, 29, pk), (8, 23, rd), (15, 17, rd), (21, 18, pk),
        (44, 18, rd), (51, 18, pk), (54, 26, rd), (55, 33, rd),
    ]
    for rx0, ry0, rr in roses:
        # Irregular 5-pixel rose rosette (zero circle!)
        c.px(rx0, ry0, rr[2])
        c.px(rx0 - 1, ry0, rr[4])
        c.px(rx0, ry0 - 1, rr[5])
        c.px(rx0 + 1, ry0, rr[3])
        c.px(rx0, ry0 + 1, rr[2])

    c.shadow_under(5, 12, 44, 45, stn[1])
    c.shadow_under(52, 59, 44, 45, stn[1])
    c.outline_silhouette(ink)

    c.px_if_opaque(31, 1, R["white"][6])
    c.px_if_opaque(24, 9, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-grd-shb (2x3 = 32x48, Class B)
# Layered serrated-leaf sculpted garden topiary shrub trimmed into a charming perched owl silhouette.
# CRITICAL FOLIAGE RULE: 100% clustered, irregular, jagged/serrated leaf tufts (ZERO smooth ovals/circles).
# ---------------------------------------------------------------------------
def make_grd_shb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    stn = R["stone"]
    wh = R["white"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    yl = R["yellow"]
    cd = R["cedar"]

    # Carved limestone square-fluted garden urn planter pedestal (x=7..24, y=33..44)
    c.poly([(9, 33), (22, 33), (24, 36), (7, 36)], stn[5])
    c.poly([(10, 34), (21, 34), (22, 35), (9, 35)], sol[1])  # Dark soil inside rim
    c.hline(7, 24, 36, stn[6])
    c.rect(9, 37, 22, 41, stn[4])
    for fx in (11, 15, 19):
        c.vline(fx, 37, 41, stn[2])
    c.rect(7, 42, 24, 44, stn[3])
    c.hline(7, 24, 42, stn[5])

    # Short woody topiary stem entering soil at y=32..34
    c.rect(14, 32, 17, 34, R["darkwood"][3])

    # Perched Owl Topiary sculpted ENTIRELY from overlapping jagged/serrated leaf tufts!
    # 1) Lower tail & jagged base skirt overhanging planter rim (y=28..32)
    for idx, (tx, ty, tr, bi) in enumerate([
        (11, 30, fol, 2), (16, 31, fol, 2), (20, 30, fol, 1),
    ]):
        c.jagged_leaf_tuft(tx, ty, tr, bi, variant=idx + 1)

    # 2) Folded serrated leafy owl wings on left (sunlit) & right (shaded) + scalloped breast (y=17..28)
    body_tufts = [
        # Left wing serrated feathers (jutting out x=5..10)
        (8, 26, grn, 3, 1), (7, 22, grn, 4, 0), (8, 18, grn, 4, 2),
        # Right wing serrated feathers (x=21..26)
        (23, 26, fol, 2, 2), (24, 22, fol, 2, 3), (23, 18, fol, 3, 1),
        # Layered leafy owl breast tufts (center x=12..19, with deep shadow chevrons between layers)
        (13, 27, fol, 3, 3), (18, 27, fol, 3, 0),
        (12, 23, mos, 3, 0), (16, 23, grn, 4, 3), (19, 23, fol, 3, 2),
        (13, 19, grn, 4, 1), (18, 19, mos, 3, 2),
    ]
    for tx, ty, tr, bi, var in body_tufts:
        c.jagged_leaf_tuft(tx, ty, tr, bi, variant=var)

    # 3) Sculpted Owl Head & Pointed Horned Ear-Tuft Plumes (y=5..16) — jagged leaf teeth!
    head_tufts = [
        (12, 14, fol, 3, 0), (19, 14, fol, 2, 2),
        (11, 10, grn, 4, 1), (16, 10, grn, 4, 0), (20, 10, fol, 3, 2),
    ]
    for tx, ty, tr, bi, var in head_tufts:
        c.jagged_leaf_tuft(tx, ty, tr, bi, variant=var)

    # Prominent spiky ear-horn leaf plumes jutting diagonally at top-left & top-right!
    c.line(11, 9, 8, 5, grn[4])
    c.px(7, 5, grn[5])
    c.px(9, 7, fol[5])
    c.line(20, 9, 23, 5, fol[3])
    c.px(24, 5, fol[4])
    c.px(22, 7, fol[2])

    # Golden marigold-blossom topiary "owl eyes" & carved pinecone beak (y=11..15)
    for ex in (12, 19):
        c.rect(ex, 11, ex + 1, 12, fol[0])  # Deep leaf eye-socket shadow
        c.px(ex, 11, yl[5])
        c.px(ex + 1, 12, R["orange"][4])
    # Tiny wooden pinecone beak between eyes
    c.px(15, 13, cd[4])
    c.px(16, 13, cd[3])
    c.px(15, 14, cd[5])

    c.shadow_under(7, 25, 45, 46, stn[1])
    c.outline_silhouette(ink)

    c.px_if_opaque(12, 11, wh[6])
    c.px_if_opaque(19, 11, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-grd-lnt (1x3 = 16x48, Class A)
# Curved wrought-iron garden path lamppost holding a glass lantern glowing bright cyan fairy light.
# ---------------------------------------------------------------------------
def make_grd_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    gls = R["glass"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]

    # Mossy stone garden plinth & wrought-iron post on left (x=2..6, y=7..44)
    c.rect(2, 40, 7, 44, stn[3])
    c.hline(2, 7, 40, stn[5])
    c.px(6, 43, R["moss"][3])
    c.rect(3, 8, 5, 39, kur[2])
    c.vline(3, 8, 39, stl[4])
    c.hline(2, 6, 26, yl[3])  # Brass collar ring

    # Graceful shepherd's-crook wrought-iron arch & spiral brace (x=4..12, y=3..11)
    c.line(4, 8, 7, 4, stl[4])
    c.hline(7, 10, 4, stl[4])
    c.line(10, 4, 11, 8, kur[2])
    c.line(5, 12, 9, 6, kur[3])
    c.px(7, 8, stl[3])

    # Hanging hexagonal brass-and-glass garden lantern blazing bright cyan fairy light (x=8..13, y=9..19)
    c.hline(9, 12, 9, yl[4])
    c.poly([(8, 11), (13, 11), (12, 17), (9, 17)], gls[4])
    c.rect(9, 12, 12, 16, gls[5])
    c.hline(8, 13, 11, kur[2])
    c.hline(9, 12, 18, yl[3])
    c.px(10, 19, yl[4])

    c.shadow_under(2, 9, 45, 46, stn[1])
    c.outline_silhouette(ink)

    # Post-outline fairy-light core & tiny drifting cyan sparkle inside glass
    c.px_if_opaque(10, 13, wh[6])
    c.px_if_opaque(11, 14, gls[6])
    c.px_if_opaque(10, 15, tl[5])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-grd-bnc (3x2 = 48x32, Class B)
# Carved curved limestone wizard garden bench accented with scrolling ivy leaves.
# ---------------------------------------------------------------------------
def make_grd_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    stn = R["stone"]
    flg = R["flagstone"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    pk = R["pink"]

    # Twin carved scroll limestone bench pedestal legs (x=7..12 and x=35..40, y=20..28)
    for lx in (7, 35):
        c.rect(lx, 20, lx + 5, 28, stn[3])
        c.vline(lx, 20, 28, stn[5])
        c.vline(lx + 5, 20, 28, stn[1])
        c.hline(lx - 1, lx + 6, 27, stn[4])
        c.hline(lx - 1, lx + 6, 28, stn[2])

    # Gently curved 3/4 carved limestone backrest rail & slab seat (x=4..43, y=9..21)
    # Low sculpted stone backrest crest (y=9..13)
    c.poly([(8, 9), (39, 9), (42, 13), (5, 13)], stn[4])
    c.hline(8, 39, 9, stn[6])
    # Curved 3/4 stone seat top plane (y=13..19) + chiselled front molding (y=19..21)
    c.poly([(6, 13), (41, 13), (44, 18), (3, 18)], stn[5])
    c.hline(7, 40, 14, stn[6])
    c.rect(4, 19, 43, 21, stn[3])
    c.hline(4, 43, 19, stn[4])
    # Recessed carved crescent-and-vine relief along front stone apron
    c.hline(14, 33, 20, flg[2])
    c.px(23, 20, R["yellow"][4])

    # Jagged serrated scrolling ivy sprigs creeping over left & right corners of stone bench!
    c.jagged_leaf_tuft(7, 13, grn, 3, variant=1)
    c.jagged_leaf_tuft(9, 24, mos, 3, variant=2)
    c.jagged_leaf_tuft(40, 17, fol, 3, variant=0)
    c.jagged_leaf_tuft(38, 23, mos, 2, variant=3)
    # Tiny violet-pink periwinkle blossoms tucked in ivy
    c.px(7, 12, pk[4])
    c.px(40, 16, pk[5])

    c.shadow_under(5, 43, 29, 30, stn[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-grd-sun (2x2 = 32x32, Class B)
# Moss-touched carved marble garden sundial pillar topped with a gleaming brass gnomon ring.
# ---------------------------------------------------------------------------
def make_grd_sun() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    stn = R["stone"]
    yl = R["yellow"]
    og = R["orange"]
    mos = R["moss"]

    # Stepped moss-touched marble pedestal foot & fluted octagonal pillar (x=8..23, y=14..28)
    c.poly([(10, 24), (21, 24), (23, 27), (8, 27)], cw[3])
    c.hline(8, 23, 28, cw[1])
    c.rect(12, 15, 19, 24, cw[3])
    c.vline(12, 15, 24, wh[5])
    c.vline(15, 15, 24, wh[4])
    c.vline(19, 15, 24, cw[1])
    # Serrated moss tufts clinging to marble base
    c.jagged_leaf_tuft(10, 26, mos, 3, variant=1)
    c.px(20, 26, mos[2])

    # 3/4 Engraved marble & brass sundial top table (cx=15.5, cy=13.5, rx=7.8, ry=3.6)
    c.ellipse(15.5, 14.2, 7.8, 3.4, cw[2])
    c.ellipse(15.5, 13.2, 7.8, 3.4, wh[5])
    c.ellipse(15.5, 13.2, 6.0, 2.4, yl[3])
    c.ellipse(15.5, 13.2, 4.6, 1.8, cw[4])
    # Cast shadow line on sundial face
    c.line(15, 13, 20, 14, cw[1])

    # Gleaming brass astronomical armillary ring & triangular gnomon fin above dial (y=4..13)!
    c.ellipse_ring(15.5, 8.5, 4.8, 4.5, yl[4], 28)
    c.line(11, 10, 20, 7, og[3])      # Equatorial brass band
    c.poly([(15, 5), (18, 12), (14, 12)], yl[4])  # Angled gnomon fin
    c.vline(15, 5, 12, yl[5])

    c.shadow_under(8, 24, 29, 30, stn[1])
    c.outline_silhouette(ink)

    c.px_if_opaque(15, 4, wh[6])
    c.px_if_opaque(12, 6, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-grd-msh (2x2 = 32x32, Class B)
# Cluster of bioluminescent violet-and-cyan spotted magic mushrooms growing by mossy roots.
# ---------------------------------------------------------------------------
def make_grd_msh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    mos = R["moss"]
    fol = R["foliage"]
    pk = R["pink"]
    nv = R["navy"]
    gls = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Gnarled mossy root & jagged forest-fern clump at base (x=4..27, y=21..28)
    c.poly([(5, 25), (14, 21), (25, 23), (27, 27), (6, 28)], dw[2])
    c.line(6, 25, 16, 22, wd[3])
    c.jagged_leaf_tuft(8, 25, mos, 3, variant=0)
    c.jagged_leaf_tuft(23, 25, fol, 2, variant=2)

    def draw_magic_shroom(cx: int, y_cap: int, rx: int, ry: int, y_stem_bot: int, lean: int) -> None:
        # Curved pale luminous stem + glowing cyan under-gills
        for y in range(y_cap + ry, y_stem_bot + 1):
            sx = cx + (lean if y > (y_cap + y_stem_bot) // 2 else 0)
            c.px(sx, y, cw[5])
            c.px(sx + 1, y, gls[4])
        # Under-cap glowing cyan gill rim
        c.hline(cx - rx + 1, cx + rx - 1, y_cap + ry, tl[4])
        # Domed violet-magenta magical mushroom cap (shaded right, vibrant violet-pink left)
        for dy in range(-ry, ry):
            w_row = max(1, int(round(rx * math.sqrt(max(0.05, 1.0 - (dy / max(ry, 1.0)) ** 2)))))
            for dx in range(-w_row, w_row + 1):
                if dx < -w_row // 3 and dy <= 0:
                    col = pk[3]
                elif dx <= w_row // 3:
                    col = pk[2]
                else:
                    col = nv[2] if dy < 1 else R["ink"][2]
                c.px(cx + dx, y_cap + dy, col)

    # Trio of staggered bioluminescent magic mushrooms (hero tall center-left, medium right, baby front-left)
    draw_magic_shroom(13, 10, 6, 4, 24, -1)
    draw_magic_shroom(22, 15, 5, 3, 25, 1)
    draw_magic_shroom(7, 18, 3, 2, 25, 0)

    c.shadow_under(5, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline bioluminescent cyan & white cap spots + floating spore motes!
    spots = [
        (10, 9, wh[6]), (13, 8, gls[6]), (16, 10, tl[5]), (12, 11, gls[5]),
        (20, 14, wh[6]), (23, 15, gls[6]), (7, 17, gls[6]),
    ]
    for sx, sy, scol in spots:
        c.px_if_opaque(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-grd-stp (3x2 = 48x32, Class B, decal=True)
# Flat trio of carved moonlight-gray garden stepping stones etched with tiny golden stars.
# ---------------------------------------------------------------------------
def make_grd_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    # Flat walkable floor decal: ZERO vertical walls, ZERO drop shadow, ZERO dark ink outline!
    lan = R["lane"]
    pav = R["pavement"]
    lwn = R["lawn"]
    mos = R["moss"]
    st = R["straw"]
    yl = R["yellow"]

    # Trio of irregular polygonal moonlight-gray flagstones along a gentle winding garden arc
    stones = [
        # Left stepping stone (cx~11, cy~19)
        ([(5, 17), (10, 14), (17, 16), (18, 21), (13, 24), (6, 22)], 11, 19, "star"),
        # Center-upper stepping stone (cx~25, cy~11)
        ([(19, 9), (25, 6), (31, 8), (32, 13), (26, 16), (20, 14)], 25, 11, "moon"),
        # Right stepping stone (cx~38, cy~20)
        ([(32, 18), (37, 15), (43, 17), (44, 22), (39, 25), (33, 23)], 38, 20, "star"),
    ]
    for verts, cx, cy, motif in stones:
        # Soft 1px mossy turf collar on south/east edge (low-contrast natural blend)
        shifted = [(vx + 1, vy + 1) for vx, vy in verts]
        c.poly(shifted, pav[2])
        c.poly(verts, lan[3])
        # Sunlit top-left flagstone bevel edge
        c.line(int(verts[0][0]), int(verts[0][1]), int(verts[1][0]), int(verts[1][1]), lan[5])
        c.line(int(verts[1][0]), int(verts[1][1]), int(verts[2][0]), int(verts[2][1]), lan[4])

        # Etched golden celestial star / crescent moon inlay in center of each stone
        if motif == "star":
            c.hline(cx - 2, cx + 2, cy, st[4])
            c.vline(cx, cy - 2, cy + 2, st[4])
            c.px(cx, cy, yl[5])
            c.px(cx + 3, cy - 1, yl[4])
        else:
            # Golden crescent moon + tiny companion star
            c.px(cx - 1, cy - 1, yl[4])
            c.px(cx - 2, cy, yl[5])
            c.px(cx - 1, cy + 1, yl[4])
            c.px(cx, cy + 1, st[4])
            c.px(cx + 2, cy - 1, yl[5])

    # Tiny low-contrast mossy clover tufts nestled beside stones (2-3px runs, zero pepper noise)
    for mx, my in ((17, 23), (20, 15), (31, 14), (33, 24)):
        c.hline(mx, mx + 1, my, mos[3])
        c.px(mx + 1, my + 1, lwn[2])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-grd-tre", 4, 5, "Class C", make_grd_tre),
    ("wz-w04-grd-fnt", 4, 3, "Class C", make_grd_fnt),
    ("wz-w04-grd-pot", 3, 2, "Class B", make_grd_pot),
    ("wz-w04-grd-gze", 4, 3, "Class C", make_grd_gze),
    ("wz-w04-grd-shb", 2, 3, "Class B", make_grd_shb),
    ("wz-w04-grd-lnt", 1, 3, "Class A", make_grd_lnt),
    ("wz-w04-grd-bnc", 3, 2, "Class B", make_grd_bnc),
    ("wz-w04-grd-sun", 2, 2, "Class B", make_grd_sun),
    ("wz-w04-grd-msh", 2, 2, "Class B", make_grd_msh),
    ("wz-w04-grd-stp", 3, 2, "Class B", make_grd_stp),
]


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 340, 464
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Wizarding World - Batch w04_b10 Enchanted Gardens, Willow & Fountain (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 336
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("w04_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
