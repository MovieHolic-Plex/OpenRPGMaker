#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for W03 batch w03_b02.

Slug: w03_herbology_forest_grounds / Batch: w03_b02
Title: 금지된 숲 고목·발광버섯·마법덩굴 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> list[tuple[int, int]]:
        """Bresenham integer pixel line returning plotted coordinates."""
        pts: list[tuple[int, int]] = []
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            pts.append((x, y))
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy
        return pts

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

    def poly_fill(self, verts: list[tuple[float, float]], col: RGBA) -> None:
        """Crisp scanline polygon fill without anti-aliasing."""
        ys = [v[1] for v in verts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(verts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x0, y0 = verts[i]
                x1, y1 = verts[(i + 1) % n]
                if (y0 <= py < y1) or (y1 <= py < y0):
                    t = (py - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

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

    def leaf_tuft(
        self,
        cx: int,
        cy: int,
        ramp: list[RGBA],
        base_idx: int,
        variant: int = 0,
        under_outline: bool = True,
    ) -> None:
        """Stamp an irregular 4-5px scalloped multi-leaf cluster (never a smooth circle)."""
        n = len(ramp)
        c_dark = ramp[max(0, base_idx - 2)]
        c_shd = ramp[max(0, base_idx - 1)]
        c_mid = ramp[min(n - 1, max(0, base_idx))]
        c_lit = ramp[min(n - 1, base_idx + 1)]
        c_hi = ramp[min(n - 1, base_idx + 2)]

        # 3 scalloped pixel-art leaf clump masks (serrated leaves, 4..5px wide, 3..4px tall)
        if variant % 3 == 0:
            # 5x4 lobed oak/shrub tuft
            if under_outline:
                for ox in (-1, 0, 1, 2):
                    self.px(cx + ox, cy + 2, c_dark)
                self.px(cx + 2, cy + 1, c_dark)
            for dx, dy, col in [
                (-1, -1, c_lit), (0, -2, c_lit), (1, -1, c_mid),
                (-2, 0, c_lit), (-1, -1, c_hi), (0, -1, c_lit), (1, 0, c_mid), (2, 0, c_shd),
                (-2, 1, c_mid), (-1, 0, c_lit), (0, 0, c_mid), (1, 1, c_shd),
                (-1, 1, c_shd), (0, 1, c_shd),
            ]:
                self.px(cx + dx, cy + dy, col)
        elif variant % 3 == 1:
            # 4x3 compact serrated leaf cluster
            if under_outline:
                for ox in (-1, 0, 1):
                    self.px(cx + ox, cy + 2, c_dark)
            for dx, dy, col in [
                (-1, -1, c_hi), (0, -1, c_lit), (1, -1, c_mid),
                (-2, 0, c_lit), (-1, 0, c_lit), (0, 0, c_mid), (1, 0, c_shd),
                (-1, 1, c_mid), (0, 1, c_shd), (1, 1, c_dark),
            ]:
                self.px(cx + dx, cy + dy, col)
        else:
            # 5x3 broad forked bough leaf cluster
            if under_outline:
                for ox in (-2, -1, 0, 1, 2):
                    self.px(cx + ox, cy + 2, c_dark)
            for dx, dy, col in [
                (-2, -1, c_lit), (-1, -1, c_hi), (1, -1, c_lit),
                (-2, 0, c_mid), (-1, 0, c_lit), (0, 0, c_mid), (1, 0, c_mid), (2, 0, c_shd),
                (-1, 1, c_shd), (0, 1, c_shd), (1, 1, c_shd),
            ]:
                self.px(cx + dx, cy + dy, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w03-fst-ancient-tr (3x4 = 48x64, Class B)
# Gnarled ancient dark-bark forest oak with sprawling roots and dense layered
# emerald canopy.
# ---------------------------------------------------------------------------
def make_ancient_tr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    tea = R["teal"]
    asp = R["asphalt"]
    sol = R["soil"]

    # Soft bottom-right ground contact shadow under sprawling root flare
    c.shadow_ellipse(25.5, 58.0, 17.5, 4.2, asp[0])
    c.shadow_ellipse(16.0, 58.5, 10.0, 3.0, mid[0])
    c.shadow_ellipse(34.0, 58.5, 9.5, 3.0, asp[0])

    # Mossy forest turf pads around root claws
    for mx, my, rx, ry, col in [
        (11, 58, 4.0, 1.8, mos[1]),
        (21, 60, 5.0, 1.8, fol[1]),
        (33, 60, 5.0, 1.8, mos[1]),
        (38, 57, 3.5, 1.5, fol[1]),
    ]:
        c.ellipse(mx, my, rx, ry, col)

    # Gnarled Oak Trunk & Forked Boughs (y=28..56)
    trunk_poly = [
        (13, 30), (19, 34), (23, 31), (27, 34), (35, 31),
        (32, 38), (29, 44), (31, 51), (36, 56),
        (27, 56), (24, 54), (20, 56), (11, 56),
        (17, 50), (18, 43), (16, 37),
    ]
    c.poly_fill(trunk_poly, dkw[0])

    # Inner trunk wood mass
    inner_poly = [
        (15, 31), (19, 35), (23, 33), (27, 35), (33, 32),
        (30, 38), (28, 44), (29, 51), (33, 55),
        (14, 55), (18, 50), (19, 43), (17, 37),
    ]
    c.poly_fill(inner_poly, dkw[2])

    # 4 Sprawling gnarled buttress roots gripping the earth
    roots = [
        # Far-left root claw
        [(18, 49), (13, 53), (8, 56), (6, 58)],
        # Front-left root claw
        [(21, 51), (18, 56), (15, 60), (13, 61)],
        # Front-right heavy root
        [(26, 51), (29, 56), (32, 60), (34, 61)],
        # Far-right twisted root
        [(28, 48), (34, 52), (39, 55), (42, 57)],
    ]
    for rpts in roots:
        for i in range(len(rpts) - 1):
            x0, y0 = rpts[i]
            x1, y1 = rpts[i + 1]
            pts = c.line(x0, y0, x1, y1, wod[3])
            for px_x, px_y in pts:
                w_off = 2 if i < 2 else 1
                c.px(px_x, px_y + 1, dkw[2])
                c.px(px_x, px_y + w_off, dkw[0])
                c.px(px_x - 1, px_y, wod[4] if px_x < 26 else wod[2])
                c.px(px_x + 1, px_y + 1, dkw[1])

    # Furrowed vertical & twisted bark ridges on trunk (top-left sunlit, right shaded)
    for ry in range(34, 54):
        twist = (ry - 34) // 6
        c.px(18 + (twist % 2), ry, wod[4])
        c.px(19 + (twist % 2), ry, wod[3])
        c.px(20 + (twist % 2), ry, dkw[3])
        c.px(26 + (twist % 2), ry, dkw[1])
        c.px(28, ry, dkw[1])
        if ry % 3 == 0:
            c.px(19, ry, ced[3])
            c.px(27, ry, dkw[0])

    # Sunlit left forked bough bark
    c.line(14, 32, 19, 38, wod[4])
    c.line(15, 33, 20, 39, wod[3])
    # Shaded right forked bough
    c.line(33, 33, 28, 39, dkw[2])
    c.line(34, 34, 28, 40, dkw[1])

    # Ancient dark hollow knot in trunk center (x=21..25, y=43..49)
    c.rect(21, 43, 25, 49, dkw[1])
    c.rect(22, 44, 24, 48, dkw[0])
    c.vline(23, 44, 47, R["ink"][0])
    c.hline(21, 24, 49, wod[3])  # sunlit lower lip of tree hollow
    # Magical glowing lichen & moss around hollow & root knees
    c.px(21, 48, mos[3])
    c.px(22, 48, tea[3])
    c.px(23, 47, tea[4])
    for mx, my, mc in [
        (10, 57, mos[3]), (11, 58, mos[4]), (17, 54, mos[2]), (18, 53, mos[3]),
        (20, 59, mos[2]), (21, 60, fol[3]), (30, 55, mos[2]), (31, 56, mos[3]),
        (35, 59, fol[2]), (39, 57, mos[2]), (13, 59, sol[1]), (25, 57, sol[1]),
    ]:
        c.px(mx, my, mc)

    # -----------------------------------------------------------------------
    # Dense Multi-Lobed Layered Emerald Canopy (x=2..45, y=2..40)
    # Sculpted from irregular bough sub-masses + 60+ overlapping 4-5px leaf tufts!
    # -----------------------------------------------------------------------
    # Pass 1: Irregular dark interior canopy bough silhouette (9 distinct lobes, V-notches)
    dark_lobes = [
        (12, 14, 8.5, 6.5),
        (24, 10, 9.5, 7.0),
        (35, 15, 8.5, 6.5),
        (8, 24, 6.5, 6.5),
        (18, 22, 9.0, 7.5),
        (30, 23, 9.0, 7.5),
        (40, 25, 6.0, 6.0),
        (11, 32, 7.5, 5.5),
        (36, 33, 7.5, 5.5),
    ]
    for lx, ly, lrx, lry in dark_lobes:
        c.ellipse(lx, ly, lrx, lry, fol[0])

    # Carve organic sky/bough clefts so silhouette is gnarled & asymmetric
    for nx, ny in [
        (16, 4), (17, 4), (16, 5),
        (32, 5), (33, 5), (33, 6),
        (3, 19), (3, 20), (44, 19), (44, 20),
        (23, 35), (24, 35), (22, 36), (23, 36), (24, 36), (25, 36),
    ]:
        c.px(nx, ny, None)

    # Pass 2: Lower canopy shaded skirt & deep emerald bough undersides (y=27..38)
    lower_tufts = [
        (7, 33, mid, 1, 0), (11, 35, fol, 1, 2), (15, 34, grn, 1, 1),
        (19, 32, fol, 1, 0), (28, 32, mid, 1, 2), (33, 35, mid, 1, 1),
        (37, 36, fol, 1, 0), (41, 33, mid, 1, 1),
        (6, 28, fol, 2, 1), (11, 29, grn, 2, 0), (16, 29, fol, 2, 2),
        (22, 30, grn, 1, 1), (27, 30, fol, 1, 0), (32, 30, mid, 2, 2),
        (37, 30, fol, 1, 1), (42, 28, mid, 1, 0),
    ]
    for tx, ty, rmp, tidx, var in lower_tufts:
        c.leaf_tuft(tx, ty, rmp, tidx, var, under_outline=True)

    # Dangling Forbidden Forest mossy creeper vines beneath outer boughs
    for vx, vy0, vlen in [(8, 36, 6), (13, 37, 4), (36, 37, 6), (40, 35, 5)]:
        for dy in range(vlen):
            col = mos[3] if dy % 2 == 0 else (grn[2] if dy < vlen - 1 else mos[4])
            c.px(vx + (dy // 3), vy0 + dy, col)
            if dy == 1:
                c.px(vx - 1, vy0 + dy, fol[1])

    # Pass 3: Mid-elevation overlapping emerald bough shelves (y=15..27)
    mid_tufts = [
        (6, 23, fol, 3, 0), (10, 24, grn, 3, 2), (15, 25, fol, 3, 1),
        (20, 25, grn, 2, 0), (25, 26, fol, 2, 2), (30, 25, grn, 2, 1),
        (35, 25, fol, 2, 0), (40, 23, mid, 2, 1),
        (8, 18, fol, 4, 2), (13, 19, grn, 3, 0), (18, 20, fol, 3, 1),
        (23, 21, grn, 3, 2), (28, 20, fol, 3, 0), (33, 19, grn, 2, 1),
        (38, 18, fol, 2, 2),
    ]
    for tx, ty, rmp, tidx, var in mid_tufts:
        c.leaf_tuft(tx, ty, rmp, tidx, var, under_outline=True)

    # Pass 4: Visible 3/4 Top Crown Plane (y=3..16) with top-left daylight leaf clusters
    crown_tufts = [
        (11, 13, fol, 4, 0), (16, 14, grn, 4, 1), (22, 15, fol, 4, 2),
        (28, 15, grn, 3, 0), (34, 14, fol, 3, 1),
        (13, 9, fol, 5, 1), (19, 9, fol, 4, 0), (25, 10, grn, 4, 2),
        (31, 10, fol, 3, 1), (36, 12, grn, 2, 0),
        (21, 5, fol, 5, 0), (26, 6, fol, 4, 1), (18, 7, grn, 4, 2),
    ]
    for tx, ty, rmp, tidx, var in crown_tufts:
        c.leaf_tuft(tx, ty, rmp, tidx, var, under_outline=True)

    # Deep bough separation crevices so multi-lobed structure pops crisply
    for cx0, cy0 in [
        (15, 16), (16, 17), (17, 17),
        (28, 17), (29, 18), (30, 18),
        (13, 27), (14, 27), (32, 27), (33, 28),
    ]:
        c.px(cx0, cy0, fol[0])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-fst-pine-dark (3x4 = 48x64, Class B)
# Tall dark-needle primeval spruce tree with mossy trunk and cool deep forest
# shadows.
# ---------------------------------------------------------------------------
def make_pine_dark() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    mid = R["midori"]
    tea = R["teal"]
    grn = R["green"]
    fol = R["foliage"]
    mos = R["moss"]
    dkw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(25.0, 59.0, 15.5, 3.8, asp[0])
    c.shadow_ellipse(18.0, 59.5, 9.0, 2.5, mid[0])

    # Mossy primeval spruce trunk & root flares (y=12..60)
    # Drawn full height first so dark bark glimpses peek naturally between needle tiers
    c.rect(22, 12, 25, 57, dkw[1])
    c.vline(22, 12, 57, wod[3])
    c.vline(25, 12, 57, dkw[0])

    # Flared lower trunk & roots (y=47..60)
    trunk_base = [
        (20, 47), (27, 47), (29, 54), (35, 59),
        (29, 59), (26, 57), (24, 60), (21, 58), (18, 59), (13, 59), (18, 54),
    ]
    c.poly_fill(trunk_base, dkw[0])
    for ry in range(48, 58):
        c.px(20, ry, wod[3])
        c.px(21, ry, cha[3] if ry % 2 == 0 else wod[2])
        c.px(22, ry, dkw[3])
        c.px(23, ry, dkw[2])
        c.px(24, ry, dkw[2])
        c.px(25, ry, dkw[1])
        c.px(26, ry, dkw[1])
    # Root ridges & lush moss climbing left side of trunk
    c.line(19, 53, 14, 58, wod[3])
    c.line(27, 53, 33, 58, dkw[2])
    for mx, my, mc in [
        (19, 50, mos[2]), (20, 51, mos[3]), (20, 52, mos[4]), (21, 52, mos[2]),
        (18, 54, mos[3]), (19, 55, mos[4]), (20, 55, fol[3]), (16, 57, mos[3]),
        (17, 58, mos[2]), (22, 57, mos[2]), (23, 58, mos[3]), (29, 57, mos[1]),
        (30, 58, mos[2]), (15, 59, cha[2]), (32, 59, cha[2]),
    ]:
        c.px(mx, my, mc)

    # Helper to sculpt a drooping serrated primeval spruce whorl tier
    def draw_spruce_tier(y_top: int, y_mid: int, half_w: int, fingers: list[tuple[int, int, int]]) -> None:
        cx = 23
        # Core dark needle mass of this whorl
        for y in range(y_top, y_mid + 4):
            t = (y - y_top) / max(1, (y_mid + 3 - y_top))
            hw = max(2, int(round(2 + (half_w - 2) * (t ** 0.78))))
            # Asymmetric organic edge jitter
            j_l = ((y * 7) % 3) - 1
            j_r = ((y * 5 + 1) % 3) - 1
            lx = cx - hw + j_l
            rx = cx + hw + j_r
            for x in range(lx, rx + 1):
                rel = (x - lx) / max(1, rx - lx)
                if x == lx or x == rx or y == y_mid + 3:
                    col = mid[0]
                elif rel < 0.34:
                    col = mid[3] if y < y_mid else mid[2]
                elif rel < 0.65:
                    col = mid[2] if y < y_mid else mid[1]
                else:
                    col = tea[0] if (x + y) % 2 == 0 else mid[1]
                c.px(x, y, col)

        # Drooping ragged conifer frond fingers along front & flanks of tier
        for fx_off, droop_h, fw in fingers:
            fx = cx + fx_off
            is_left = fx_off < -2
            is_mid = -3 <= fx_off <= 3
            for dy in range(droop_h):
                py = y_mid + dy
                cur_w = max(1, fw - (dy // 3))
                # Slight outward sweep on outer boughs
                sweep = (-1 if fx_off < -6 else (1 if fx_off > 6 else 0)) * (dy // 3)
                px0 = fx - cur_w // 2 + sweep
                px1 = px0 + cur_w - 1
                # Deep shadow directly underneath finger tip
                if dy == droop_h - 1:
                    c.hline(px0, px1, py + 1, ink[0] if not is_left else mid[0])
                for px_x in range(px0, px1 + 1):
                    if dy == droop_h - 1:
                        col = mid[1] if is_left else tea[0]
                    elif px_x == px0 and is_left:
                        col = mid[4] if dy < 3 else mid[3]
                    elif px_x == px0 and is_mid:
                        col = grn[2] if dy < 2 else mid[3]
                    elif px_x == px1 and not is_left:
                        col = mid[0]
                    else:
                        col = mid[3] if is_left else (mid[2] if is_mid else mid[1])
                    c.px(px_x, py, col)
            # Crisp top-left sunlit needle cluster on upper ridge of frond
            if fx_off <= 4:
                hi_col = mid[5] if fx_off < -3 else (grn[3] if fx_off <= 0 else mid[3])
                c.px(fx, y_mid - 1, hi_col)
                c.px(fx - 1, y_mid, mid[4] if fx_off <= 0 else mid[3])
                if fw >= 3:
                    c.px(fx, y_mid, grn[2] if fx_off <= 1 else mid[2])

    # 5 Tiered Whorls drawn bottom-to-top so upper tiers cast real overhang shadows!
    # Tier 5: Broad primeval lower skirt (y=35..52, width ~40px)
    draw_spruce_tier(
        35, 45, 19,
        [
            (-17, 5, 3), (-13, 6, 3), (-8, 7, 4), (-3, 8, 4),
            (2, 7, 4), (7, 7, 3), (12, 6, 3), (16, 5, 3),
        ],
    )
    # Cast under-whorl shadow band before Tier 4
    c.hline(11, 35, 41, mid[0])
    c.hline(14, 33, 42, ink[0])

    # Tier 4 (y=26..41, width ~34px)
    draw_spruce_tier(
        26, 35, 16,
        [
            (-14, 5, 3), (-10, 6, 3), (-5, 7, 4), (0, 7, 4),
            (5, 6, 3), (10, 6, 3), (14, 5, 3),
        ],
    )
    c.hline(13, 33, 31, mid[0])
    c.hline(16, 31, 32, ink[0])

    # Tier 3 (y=17..31, width ~28px)
    draw_spruce_tier(
        17, 25, 13,
        [
            (-11, 5, 3), (-7, 6, 3), (-2, 7, 4),
            (3, 6, 3), (7, 6, 3), (11, 5, 3),
        ],
    )
    c.hline(16, 30, 21, mid[0])
    c.hline(18, 28, 22, ink[0])

    # Tier 2 (y=9..21, width ~20px)
    draw_spruce_tier(
        9, 16, 9,
        [(-8, 4, 3), (-4, 5, 3), (0, 6, 3), (4, 5, 3), (8, 4, 2)],
    )
    c.hline(19, 27, 13, mid[0])

    # Tier 1: Primeval Spire Leader & Top Crown (y=2..13)
    c.vline(23, 2, 6, mid[0])
    c.px(22, 3, mid[4])
    c.px(23, 3, mid[3])
    c.px(22, 4, mid[5])
    c.px(23, 4, mid[3])
    c.px(24, 5, mid[1])
    draw_spruce_tier(
        5, 9, 6,
        [(-5, 4, 2), (-2, 5, 3), (2, 4, 3), (5, 4, 2)],
    )

    # Old-growth hanging lichen/moss wisps on lower spruce boughs
    for lx, ly in [(9, 48), (15, 50), (31, 49), (12, 38), (29, 39)]:
        c.px(lx, ly, mos[3])
        c.px(lx, ly + 1, mos[4])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-fst-glow-mush (2x2 = 32x32, Class B)
# Cluster of oversized luminous cyan-and-indigo spotted magical toadstools on
# mossy loam.
# ---------------------------------------------------------------------------
def make_glow_mush() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]
    mos = R["moss"]
    fol = R["foliage"]
    sol = R["soil"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.shadow_ellipse(17.0, 28.0, 12.5, 2.8, asp[0])

    # Mossy loam forest floor mound (x=3..29, y=23..29)
    c.ellipse(16.0, 26.5, 12.0, 3.0, sol[0])
    c.ellipse(15.5, 26.0, 11.0, 2.4, sol[1])
    for mx, my, rx, ry, col in [
        (9.0, 25.5, 4.5, 1.8, mos[1]),
        (16.0, 26.5, 5.5, 1.8, fol[1]),
        (23.0, 26.0, 4.5, 1.7, mos[1]),
        (8.5, 25.0, 3.0, 1.2, mos[2]),
        (15.5, 26.0, 3.5, 1.2, mos[3]),
        (22.5, 25.5, 2.5, 1.0, fol[2]),
    ]:
        c.ellipse(mx, my, rx, ry, col)

    # Small dark woodland fern frond tucked behind left toadstool (x=2..8, y=15..22)
    for fx, fy, fc in [
        (3, 18, fol[2]), (4, 17, fol[3]), (4, 19, fol[1]), (5, 18, fol[2]),
        (5, 20, fol[1]), (6, 19, fol[2]), (6, 21, fol[0]), (2, 19, fol[1]),
    ]:
        c.px(fx, fy, fc)

    # Helper for 3/4 luminous magical toadstool
    def draw_toadstool(
        stem_pts: list[tuple[int, int]],
        stem_w: int,
        cap_cx: float,
        cap_cy: float,
        cap_rx: float,
        cap_ry: float,
        spots: list[tuple[int, int, int]],
        cyan_bias: bool = False,
    ) -> None:
        # 1) Curved glowing-lit stem
        for sx, sy in stem_pts:
            x0 = sx - stem_w // 2
            x1 = x0 + stem_w - 1
            c.px(x0 - 1, sy, nav[0])
            c.px(x1 + 1, sy, nav[0])
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = gls[5] if sy < stem_pts[0][1] + 3 else cwh[4]
                elif x == x1:
                    col = blu[3] if sy < stem_pts[0][1] + 3 else cwh[1]
                else:
                    col = gls[6] if sy == stem_pts[0][1] else cwh[3]
                c.px(x, sy, col)

        # 2) 3/4 Cap underside glowing gill rim
        gill_y = int(round(cap_cy + cap_ry * 0.65))
        c.ellipse(cap_cx, gill_y, cap_rx - 0.5, max(1.5, cap_ry * 0.36), nav[0])
        c.ellipse(cap_cx, gill_y, cap_rx - 1.5, max(1.0, cap_ry * 0.26), tea[2])
        for gx in range(int(cap_cx - cap_rx + 2), int(cap_cx + cap_rx - 1), 2):
            c.px(gx, gill_y, gls[4])
            c.px(gx + 1, gill_y, blu[1])

        # 3) Domed 3/4 indigo-to-cyan cap
        x_min = max(0, int(cap_cx - cap_rx - 1))
        x_max = min(c.w - 1, int(cap_cx + cap_rx + 1))
        y_min = max(0, int(cap_cy - cap_ry - 1))
        y_max = gill_y
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cap_cx) / max(cap_rx, 0.1)
                dy = (y - cap_cy) / max(cap_ry, 0.1)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Outline check
                    is_edge = d2 > 0.76 or y == y_max
                    # Top-left magical lighting vector
                    lit = -0.55 * dx - 0.65 * dy
                    if is_edge:
                        col = nav[0] if lit < 0.25 else blu[1]
                    elif cyan_bias:
                        if lit > 0.38:
                            col = gls[5]
                        elif lit > 0.08:
                            col = tea[4]
                        elif lit > -0.22:
                            col = tea[2]
                        else:
                            col = blu[2]
                    else:
                        if lit > 0.45:
                            col = gls[5]
                        elif lit > 0.20:
                            col = tea[3]
                        elif lit > -0.05:
                            col = blu[3]
                        elif lit > -0.32:
                            col = blu[2]
                        else:
                            col = nav[2]
                    c.px(x, y, col)

        # 4) Luminous bioluminescent cyan-white spots
        for spx, spy, sz in spots:
            if sz == 2:
                c.px(spx, spy, whi[6])
                c.px(spx + 1, spy, gls[6])
                c.px(spx, spy + 1, gls[6])
                c.px(spx + 1, spy + 1, tea[4])
            else:
                c.px(spx, spy, gls[6])
                c.px(spx + 1, spy, tea[5])

    # Back-center smaller mushroom for cluster depth
    draw_toadstool(
        [(16, y) for y in range(16, 25)],
        2, 16.0, 14.0, 3.8, 2.8,
        [(15, 13, 1)],
        cyan_bias=False,
    )

    # Hero Tall Magical Toadstool (center-left)
    hero_stem = [
        (12, 13), (12, 14), (12, 15), (12, 16), (12, 17),
        (13, 18), (13, 19), (13, 20), (13, 21), (13, 22), (12, 23), (12, 24), (12, 25),
    ]
    draw_toadstool(
        hero_stem,
        3, 12.0, 8.5, 7.6, 5.4,
        [(8, 6, 2), (13, 5, 2), (10, 10, 2), (16, 8, 1), (6, 9, 1)],
        cyan_bias=False,
    )

    # Medium Tilted Right Toadstool
    right_stem = [(22, 18), (22, 19), (22, 20), (21, 21), (21, 22), (21, 23), (21, 24), (21, 25)]
    draw_toadstool(
        right_stem,
        3, 22.5, 14.5, 6.2, 4.3,
        [(19, 12, 2), (24, 13, 2), (21, 15, 1)],
        cyan_bias=False,
    )

    # Foreground Left Glowing Cyan Sprout Toadstool
    left_stem = [(7, 21), (7, 22), (8, 23), (8, 24), (8, 25), (8, 26)]
    draw_toadstool(
        left_stem,
        2, 7.0, 19.0, 4.0, 2.9,
        [(5, 18, 2), (8, 19, 1)],
        cyan_bias=True,
    )

    # Tiny front-right bud mushroom (x=25..28, y=21..26)
    c.vline(26, 23, 26, cwh[3])
    c.vline(27, 23, 26, blu[3])
    c.rect(25, 21, 28, 23, blu[2])
    c.hline(25, 27, 21, tea[4])
    c.px(26, 21, whi[6])

    # Moss blades overlapping stem bases + glowing fallen spore specks
    for mx, my, mc in [
        (7, 26, mos[3]), (11, 25, mos[4]), (12, 26, fol[2]), (14, 25, mos[2]),
        (20, 26, mos[3]), (22, 26, fol[2]), (10, 27, gls[6]), (17, 26, tea[5]),
        (24, 27, gls[6]), (18, 10, gls[6]),
    ]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-fst-hollow-lg (3x2 = 48x32, Class B)
# Fallen hollow mossy forest log sprouting tiny golden fungi and woodland ferns.
# ---------------------------------------------------------------------------
def make_hollow_lg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    org = R["orange"]
    sol = R["soil"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow beneath fallen log
    c.shadow_ellipse(25.0, 26.5, 20.5, 3.2, asp[0])
    c.shadow_ellipse(14.0, 27.0, 9.5, 2.4, sol[0])

    # Back-left woodland fern fronds rising behind log (x=5..15, y=3..11)
    fern_back = [
        [(10, 10), (7, 5)],
        [(11, 10), (10, 3)],
        [(12, 10), (15, 5)],
    ]
    for (x0, y0), (x1, y1) in fern_back:
        pts = c.line(x0, y0, x1, y1, fol[3])
        for idx, (px_x, px_y) in enumerate(pts):
            c.px(px_x - 1, px_y, fol[4] if idx > 1 else fol[2])
            c.px(px_x + 1, px_y, grn[2] if idx > 1 else fol[1])
            if idx % 2 == 1:
                c.px(px_x - 2, px_y + 1, fol[1])
                c.px(px_x + 2, px_y + 1, fol[0])

    # Main 3/4 Fallen Cylindrical Log Body (x=7..43, y=9..26)
    for x in range(8, 43):
        slope = (x - 8) // 18  # gentle +1px natural forest ground settle
        yt = 9 + slope
        yb = 25 + slope
        # Soft dark-bark top & bottom outlines
        c.px(x, yt, dkw[0])
        c.px(x, yb, dkw[0])
        for y in range(yt + 1, yb):
            dy = y - yt
            # 3/4 top plane (dy=1..5) vs vertical front curved bark (dy=6..15)
            if dy <= 2:
                col = wod[4] if (x + y) % 5 != 0 else wod[5]
            elif dy <= 5:
                col = wod[3] if (x * 3 + y) % 4 != 0 else dkw[3]
            elif dy <= 9:
                col = dkw[3] if (x + dy) % 3 != 0 else wod[2]
            elif dy <= 12:
                col = dkw[2] if (x + y) % 4 != 0 else dkw[1]
            else:
                col = dkw[1] if x % 3 != 0 else dkw[0]
            c.px(x, y, col)

        # Longitudinal furrowed bark ridges
        if x % 4 != 0:
            c.px(x, yt + 6, wod[3])
            c.px(x, yt + 7, dkw[1])
        if (x + 2) % 5 != 0:
            c.px(x, yt + 10, dkw[4])
            c.px(x, yt + 11, dkw[0])

    # Right shattered broken snag end (x=39..45, y=10..26)
    splinters = [
        (40, 11, 44, 11, ced[4]),
        (40, 12, 43, 12, wod[3]),
        (41, 13, 45, 13, dkw[1]),
        (39, 15, 43, 15, ink[0]),
        (39, 16, 44, 16, ced[3]),
        (40, 17, 45, 17, dkw[1]),
        (39, 19, 43, 19, ink[0]),
        (40, 20, 44, 20, wod[3]),
        (39, 22, 43, 22, dkw[2]),
        (39, 23, 42, 23, dkw[0]),
    ]
    for sx0, sy0, sx1, sy1, scol in splinters:
        c.hline(sx0, sx1, sy0, scol)

    # Open 3/4 Hollow Cross-Section Mouth on Left End (cx=8.5, cy=17.5, rx=4.2, ry=8.0)
    c.ellipse(8.5, 17.5, 4.4, 8.0, dkw[0])   # outer bark ring
    c.ellipse(8.5, 17.5, 3.5, 6.8, ced[4])   # pale heartwood ring
    c.ellipse(8.8, 17.8, 3.2, 6.3, wod[4])   # lower-right wood bevel
    c.ellipse(8.6, 17.5, 2.4, 5.1, ink[0])   # deep hollow dark cavity
    # Sunlit bottom inner floor inside the hollow mouth
    c.hline(7, 10, 21, dkw[2])
    c.hline(8, 10, 22, wod[2])

    # Rotted hollow knot opening mid-trunk (x=25..30, y=14..18)
    c.rect(25, 14, 30, 18, dkw[0])
    c.rect(26, 15, 29, 17, ink[0])
    c.hline(26, 29, 18, ced[3])  # sunlit lower splintered rim

    # Plush Velvet Emerald Moss Blanket draped across 3/4 top of log (x=11..38, y=8..17)
    moss_lobes = [
        (14.5, 11.0, 4.2, 2.8),
        (19.5, 11.5, 4.8, 3.4),
        (24.0, 10.5, 3.5, 2.2),
        (32.5, 11.5, 4.5, 3.0),
        (36.5, 12.5, 3.5, 2.6),
    ]
    for mcx, mcy, mrx, mry in moss_lobes:
        c.ellipse(mcx, mcy + 0.8, mrx, mry, dkw[0])  # 1px moss overhang shadow on bark
        c.ellipse(mcx, mcy, mrx, mry, mos[2])
        c.ellipse(mcx - 0.5, mcy - 0.4, mrx * 0.72, mry * 0.70, mos[3])
        c.ellipse(mcx - 0.8, mcy - 0.7, mrx * 0.42, mry * 0.42, mos[4])
    # Crisp emerald moss tuft accents
    for mx, my, mc in [
        (13, 9, mos[5]), (18, 9, mos[5]), (20, 13, fol[3]), (16, 12, fol[2]),
        (31, 10, mos[5]), (34, 12, fol[3]), (37, 13, mos[3]),
    ]:
        c.px(mx, my, mc)

    # Golden Shelf Fungi (bracket polypores) + tiny golden pin-mushrooms on top
    shelf_fungi = [
        (15, 19, 4), (18, 21, 3), (32, 18, 4), (35, 20, 3),
    ]
    for fx, fy, fw in shelf_fungi:
        c.hline(fx, fx + fw - 1, fy + 1, dkw[0])      # shadow under bracket
        c.hline(fx, fx + fw - 1, fy, org[3])          # amber rim
        c.hline(fx, fx + fw - 2, fy - 1, yel[4])      # golden top shelf
        c.px(fx + 1, fy - 1, yel[5])                  # bright specular
    # Tiny sprouting golden mushrooms atop mossy log back
    for gx, gy in [(21, 7), (23, 8), (34, 8)]:
        c.px(gx, gy + 1, ced[4])
        c.hline(gx - 1, gx + 1, gy, org[3])
        c.px(gx, gy - 1, yel[5])
        c.px(gx - 1, gy, yel[4])

    # Front-right woodland fern cluster & base moss (x=33..45, y=21..29)
    fern_front = [
        [(38, 26), (33, 22)],
        [(39, 26), (37, 20)],
        [(39, 26), (42, 21)],
        [(40, 26), (45, 24)],
    ]
    for (x0, y0), (x1, y1) in fern_front:
        pts = c.line(x0, y0, x1, y1, fol[3])
        for idx, (px_x, px_y) in enumerate(pts):
            c.px(px_x, px_y + 1, fol[0])
            if idx > 0:
                c.px(px_x - 1, px_y, fol[4] if px_x <= x0 else grn[3])
                c.px(px_x + 1, px_y, fol[2])
    # Base moss patches along log belly
    for bx, by, bc in [
        (12, 26, mos[2]), (13, 26, mos[3]), (22, 26, fol[2]), (23, 27, mos[2]),
        (24, 26, mos[3]), (29, 27, fol[1]), (30, 26, mos[2]),
    ]:
        c.px(bx, by, bc)

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-fst-spider-wb (3x3 = 48x48, Class B)
# Twisted dead forest branches draped in thick silvery-white giant spider webbing.
# ---------------------------------------------------------------------------
def make_spider_wb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dkw = R["darkwood"]
    pav = R["pavement"]
    stn = R["stone"]
    cwh = R["coolwhite"]
    whi = R["white"]
    til = R["tile"]
    mos = R["moss"]
    sol = R["soil"]
    asp = R["asphalt"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(25.0, 43.0, 17.0, 3.4, asp[0])

    # Deadfall mossy earth & root bed
    c.ellipse(23.5, 42.5, 14.0, 2.6, sol[0])
    for mx, my, mc in [
        (11, 42, mos[1]), (12, 43, mos[2]), (19, 44, mos[2]),
        (29, 43, mos[1]), (30, 44, mos[2]), (36, 42, sol[1]),
    ]:
        c.px(mx, my, mc)

    # Helper to sculpt gnarled bleached-grey/brown deadwood limbs
    def draw_dead_limb(pts: list[tuple[int, int]], radii: list[int]) -> None:
        all_seg_pts: list[tuple[int, int, int]] = []
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            r0, r1 = radii[i], radii[i + 1]
            line_pts = c.line(x0, y0, x1, y1, dkw[0])
            n_p = max(1, len(line_pts) - 1)
            for j, (px_x, px_y) in enumerate(line_pts):
                rad = int(round(r0 + (r1 - r0) * (j / n_p)))
                all_seg_pts.append((px_x, px_y, rad))

        # Pass A: dark-bark outline
        for px_x, px_y, rad in all_seg_pts:
            c.ellipse(px_x, px_y, rad + 0.6, rad + 0.6, dkw[0])
        # Pass B: weathered ashen deadwood shading (top-left sunlit bleached bark)
        for px_x, px_y, rad in all_seg_pts:
            if rad <= 0:
                c.px(px_x, px_y, pav[3])
            else:
                for dy in range(-rad, rad + 1):
                    for dx in range(-rad, rad + 1):
                        if dx * dx + dy * dy <= rad * rad + 0.5:
                            lit = -dx - dy
                            if lit >= rad:
                                col = stn[4]
                            elif lit > 0:
                                col = pav[3]
                            elif lit == 0:
                                col = pav[2]
                            else:
                                col = dkw[2] if (px_x + px_y) % 2 == 0 else pav[1]
                            c.px(px_x + dx, px_y + dy, col)

    # 1) Sculpt Twisted Dead Snag Trunk & Clawed Boughs
    # Main trunk + roots
    draw_dead_limb([(23, 23), (22, 32), (23, 40)], [4, 4, 5])
    draw_dead_limb([(20, 38), (14, 41), (8, 43)], [2, 1, 0])
    draw_dead_limb([(22, 40), (18, 44), (15, 45)], [2, 1, 0])
    draw_dead_limb([(25, 39), (30, 43), (34, 45)], [2, 1, 0])
    draw_dead_limb([(27, 38), (35, 41), (40, 42)], [2, 1, 0])

    # Great Left Clawed Bough + prongs
    draw_dead_limb([(21, 25), (15, 19), (9, 11), (5, 4)], [3, 2, 1, 0])
    draw_dead_limb([(14, 18), (8, 18), (4, 16)], [1, 1, 0])
    draw_dead_limb([(11, 13), (14, 7), (16, 4)], [1, 1, 0])

    # Great Right Forked Bough + prongs
    draw_dead_limb([(25, 24), (32, 17), (38, 10), (42, 4)], [3, 2, 1, 0])
    draw_dead_limb([(32, 17), (28, 9), (26, 5)], [1, 1, 0])
    draw_dead_limb([(26, 28), (35, 26), (41, 28), (44, 30)], [2, 1, 1, 0])
    draw_dead_limb([(36, 26), (41, 22)], [1, 0])

    # Deep hollow split in dead trunk (x=21..24, y=29..37)
    c.rect(21, 30, 24, 37, dkw[1])
    c.rect(22, 31, 23, 36, ink[0])
    # Furrowed deadwood cracks
    c.vline(20, 27, 35, dkw[1])
    c.vline(25, 28, 36, dkw[0])

    # 2) Thick Silvery-White Giant Spider Webbing (coolwhite + white + tile)
    hub_x, hub_y = 22, 17
    anchors = [
        (10, 11), (15, 6), (26, 6), (36, 11),
        (39, 22), (34, 26), (25, 27), (16, 26), (8, 18),
    ]

    # Concentric scalloped spiderweb spiral rings FIRST (so radial spokes stay crisp)
    for ring_t, r_col in [
        (0.28, whi[5]),
        (0.50, cwh[4]),
        (0.72, cwh[3]),
        (0.90, cwh[2]),
    ]:
        ring_pts: list[tuple[int, int]] = []
        for ax, ay in anchors:
            rx = int(round(hub_x + (ax - hub_x) * ring_t))
            ry = int(round(hub_y + (ay - hub_y) * ring_t))
            ring_pts.append((rx, ry))
        for i in range(len(ring_pts)):
            p0 = ring_pts[i]
            p1 = ring_pts[(i + 1) % len(ring_pts)]
            # Slight downward catenary sag at midpoint
            mx = (p0[0] + p1[0]) // 2
            my = (p0[1] + p1[1]) // 2 + (1 if p0[1] >= hub_y else 0)
            c.line(p0[0], p0[1], mx, my, r_col)
            c.line(mx, my, p1[0], p1[1], r_col)

    # Radial silk anchor spokes
    for i, (ax, ay) in enumerate(anchors):
        spoke_col = whi[5] if i in (0, 1, 2, 8) else cwh[4]
        c.line(hub_x, hub_y, ax, ay, spoke_col)

    # Dense matted silk center hub & thick corner web gussets clinging to branches
    c.ellipse(hub_x, hub_y, 2.2, 1.8, cwh[4])
    c.px(hub_x, hub_y, whi[6])
    c.px(hub_x - 1, hub_y - 1, whi[6])

    gusset_polys = [
        # Upper-left fork sheet web
        [(9, 12), (14, 11), (14, 17), (8, 17)],
        # Right fork thick funnel sheet web
        [(28, 11), (32, 16), (36, 12), (31, 13)],
        # Lower trunk root silk shroud
        [(13, 40), (19, 36), (20, 41), (15, 42)],
        # Right root web shroud
        [(26, 37), (33, 41), (28, 42), (25, 40)],
    ]
    for gpoly in gusset_polys:
        c.poly_fill(gpoly, cwh[2])
        # Highlight top-left silk sheen
        gx0, gy0 = gpoly[0]
        gx1, gy1 = gpoly[1]
        c.line(gx0, gy0, gx1, gy1, whi[5])

    # Tattered hanging silk wisps beneath left & right boughs
    for wx, wy0, wlen in [(6, 17, 6), (9, 19, 5), (12, 19, 4), (40, 29, 5), (42, 30, 4)]:
        for dy in range(wlen):
            c.px(wx, wy0 + dy, whi[5] if dy == 0 else (cwh[3] if dy < wlen - 1 else cwh[1]))

    # Suspended Silk-Wrapped Prey Cocoon dangling under right branch (x=34..39, y=15..25)
    c.vline(37, 12, 16, whi[5])  # taut silk suspension line from upper-right bough
    c.ellipse(37.0, 20.5, 2.6, 4.4, til[3])   # cool shadow outline
    c.ellipse(36.8, 20.5, 2.0, 3.8, cwh[3])   # silk body
    c.ellipse(36.3, 19.8, 1.2, 2.8, cwh[5])   # sunlit left silk sheen
    # Horizontal silk binding ribs on cocoon
    for cy in (18, 20, 22):
        c.hline(36, 38, cy, cwh[2])
        c.px(36, cy - 1, whi[6])

    # Dewdrop silk glints
    for dx, dy in [(17, 13), (26, 13), (18, 21), (28, 20), (16, 39)]:
        c.px(dx, dy, whi[6])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-fst-fairy-rg (3x3 = 48x48, Class C, decal=true)
# Walkable forest floor decal forming a neat fairy ring of pale red-capped
# mushrooms.
# ---------------------------------------------------------------------------
def make_fairy_rg() -> Canvas:
    c = Canvas(3, 3)  # 48x48, flat walkable decal (Class C)
    mos = R["moss"]
    fol = R["foliage"]
    aka = R["aka"]
    red = R["red"]
    cre = R["cream"]
    whi = R["white"]
    yel = R["yellow"]
    sol = R["soil"]

    cx, cy = 23.5, 24.5
    rx, ry = 17.5, 13.8

    # 1) Subtle broken ring of dark moss & clover tufts on walkable forest floor
    for i in range(24):
        ang = (2.0 * math.pi * i) / 24.0 + 0.12
        jitter = 0.8 if (i % 3 == 0) else (-0.6 if i % 2 == 1 else 0.0)
        px_f = cx + (rx + jitter) * math.cos(ang)
        py_f = cy + (ry + jitter * 0.7) * math.sin(ang)
        if i % 5 == 2:
            # Leave natural transparent gaps so underlying map tile breathes through
            continue
        c.ellipse(px_f, py_f, 2.4, 1.6, mos[1] if i % 2 == 0 else fol[1])
        c.px(int(round(px_f - 0.5)), int(round(py_f - 0.3)), mos[2] if i % 2 == 0 else fol[2])
        if i % 4 == 0:
            c.px(int(round(px_f)), int(round(py_f)), mos[3])

    # Tiny inner clover/flower flecks (very calm low density so center stays clean)
    for fx, fy, fc in [
        (14, 18, mos[2]), (33, 19, fol[2]), (12, 29, fol[2]), (34, 30, mos[2]),
        (19, 13, yel[4]), (29, 36, yel[4]), (10, 23, cre[5]), (37, 25, cre[5]),
    ]:
        c.px(fx, fy, fc)

    # Helper to draw a cute 3/4 pale-red fairy-ring mushroom
    def draw_mini_mush(mx: int, my: int, size: str = "med") -> None:
        if size == "med":
            # 1px ground contact shadow dot + 2x2 pale cream stem
            c.hline(mx - 1, mx + 1, my + 2, sol[0])
            c.px(mx, my + 1, cre[4])
            c.px(mx + 1, my + 1, cre[2])
            # 5x3 rounded pale-red cap (aka + red + cream spots)
            c.hline(mx - 1, mx + 1, my - 2, aka[5])
            c.hline(mx - 2, mx + 2, my - 1, aka[4])
            c.hline(mx - 2, mx + 2, my, aka[2])
            c.px(mx - 2, my - 1, aka[6])   # pale top-left highlight
            c.px(mx + 2, my, red[1])       # soft dark-red bottom-right rim
            c.px(mx - 2, my, aka[3])
            # Fairy white/cream spots
            c.px(mx - 1, my - 1, whi[6])
            c.px(mx + 1, my - 1, cre[6])
        else:
            # Tiny 3x3 sprout mushroom
            c.hline(mx, mx + 1, my + 1, sol[0])
            c.px(mx, my, cre[4])
            c.hline(mx - 1, mx + 1, my - 1, aka[4])
            c.px(mx, my - 2, aka[6])
            c.px(mx + 1, my - 1, aka[2])
            c.px(mx - 1, my - 1, whi[6])

    # 12 Mushroom stations around the 3/4 fairy ring, sorted back-to-front by Y
    mush_nodes: list[tuple[int, int, str]] = []
    for k in range(12):
        ang = (2.0 * math.pi * k) / 12.0 - math.pi / 2.0 + 0.22
        mx = int(round(cx + rx * math.cos(ang)))
        my = int(round(cy + ry * math.sin(ang)))
        mush_nodes.append((mx, my, "med"))
        # Add a tiny twin companion sprout at 4 cardinal-ish stations
        if k in (1, 4, 7, 10):
            dx_s = 3 if math.cos(ang) >= 0 else -3
            mush_nodes.append((mx + dx_s, my + 1, "sm"))

    mush_nodes.sort(key=lambda t: t[1])
    for mx, my, sz in mush_nodes:
        draw_mini_mush(mx, my, sz)

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-fst-moon-bush (2x2 = 32x32, Class B)
# Dense dark forest shrub dotted with shimmering pale-blue moonberries.
# ---------------------------------------------------------------------------
def make_moon_bush() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mid = R["midori"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    dkw = R["darkwood"]
    wod = R["wood"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 27.5, 12.5, 3.0, asp[0])
    c.shadow_ellipse(11.0, 27.5, 7.0, 2.2, mid[0])

    # Glimpsed gnarled shrub stems & mossy root tufts at base (y=24..28)
    for sx, sy, sc in [
        (11, 26, wod[2]), (12, 26, dkw[2]), (12, 27, dkw[1]),
        (19, 26, wod[2]), (20, 26, dkw[1]), (20, 27, dkw[0]),
        (8, 27, mos[2]), (9, 27, mos[3]), (15, 28, fol[1]), (23, 27, mos[1]),
    ]:
        c.px(sx, sy, sc)

    # Multi-lobed dark forest shrub silhouette (6 distinct lobes, NOT an oval!)
    lobes = [
        (11.0, 13.0, 6.5, 5.8),
        (20.0, 12.5, 6.5, 5.5),
        (7.5, 19.5, 5.2, 5.0),
        (15.5, 19.5, 7.5, 6.2),
        (24.0, 19.5, 5.2, 5.0),
        (15.5, 10.0, 5.5, 4.5),
    ]
    for lx, ly, lrx, lry in lobes:
        c.ellipse(lx, ly, lrx, lry, mid[0])

    # Protruding serrated leaf sprigs around outer edge for crisp organic contour
    for sx, sy, sc in [
        (6, 9, mid[2]), (7, 8, mid[3]), (15, 5, mid[3]), (16, 5, mid[2]),
        (24, 8, mid[1]), (25, 9, mid[1]), (3, 17, mid[2]), (2, 18, mid[1]),
        (28, 17, mid[1]), (29, 18, mid[0]), (5, 24, mid[1]), (26, 24, mid[0]),
    ]:
        c.px(sx, sy, sc)

    # Lower shaded front foliage tufts (y=17..25)
    lower_tufts = [
        (6, 21, mid, 1, 1), (11, 23, mid, 1, 0), (16, 23, fol, 1, 2),
        (21, 23, mid, 1, 1), (25, 21, mid, 1, 0),
        (8, 18, grn, 1, 2), (13, 19, mid, 2, 0), (19, 19, fol, 1, 1), (24, 18, mid, 1, 2),
    ]
    for tx, ty, rmp, tidx, var in lower_tufts:
        c.leaf_tuft(tx, ty, rmp, tidx, var, under_outline=True)

    # Visible 3/4 Upper Crown Plane leaf tufts (y=7..16)
    upper_tufts = [
        (9, 14, mid, 3, 0), (15, 15, grn, 2, 1), (21, 14, mid, 2, 2),
        (11, 10, mid, 4, 1), (16, 9, fol, 3, 0), (21, 10, mid, 3, 2),
        (14, 7, mid, 4, 1),
    ]
    for tx, ty, rmp, tidx, var in upper_tufts:
        c.leaf_tuft(tx, ty, rmp, tidx, var, under_outline=True)

    # Deep bough cleft pockets
    for cx0, cy0 in [(14, 12), (15, 12), (18, 16), (11, 17), (12, 17)]:
        c.px(cx0, cy0, mid[0])

    # Shimmering Pale-Blue Moonberry Clusters (2x2 berries + twin bunches)
    def draw_moonberry(bx: int, by: int) -> None:
        c.px(bx, by + 2, nav[0])          # dark berry calyx shadow
        c.px(bx + 1, by + 2, mid[0])
        c.px(bx, by, whi[6])              # crisp silvery-white moonlit glint
        c.px(bx + 1, by, gls[5])          # luminous pale cyan-blue
        c.px(bx, by + 1, gls[4])          # lower-left glow
        c.px(bx + 1, by + 1, blu[3])      # shaded blue sphere curve

    berries = [
        (8, 11), (10, 12),    # upper-left twin cluster
        (17, 8),              # top crown berry
        (21, 12), (23, 13),   # upper-right twin cluster
        (6, 18),              # left flank berry
        (13, 16), (15, 17),   # center-front twin cluster
        (19, 20),             # lower-right glowing berry
        (10, 21),             # lower-left glowing berry
    ]
    for bx, by in berries:
        draw_moonberry(bx, by)

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-fst-moss-rock (3x2 = 48x32, Class B)
# Large weathered granite forest boulder draped in emerald moss and creeping ivy.
# ---------------------------------------------------------------------------
def make_moss_rock() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    pav = R["pavement"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    dkw = R["darkwood"]
    wod = R["wood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(25.5, 27.0, 19.5, 3.4, asp[0])
    c.shadow_ellipse(38.0, 27.5, 7.0, 2.4, asp[0])

    # Small left companion stone (x=3..10, y=20..27)
    left_rock = [(3, 24), (5, 20), (9, 20), (10, 26), (4, 27)]
    c.poly_fill(left_rock, stn[0])
    c.poly_fill([(4, 24), (5, 21), (8, 21), (9, 25), (5, 26)], stn[3])
    c.hline(5, 8, 21, stn[5])

    # Main Monumental Faceted Granite Boulder (x=7..40, y=4..28)
    boulder_outer = [
        (7, 21), (8, 13), (13, 6), (22, 4), (31, 5),
        (37, 10), (39, 18), (37, 26), (26, 28), (13, 27),
    ]
    c.poly_fill(boulder_outer, stn[0])

    # Facet 1: 3/4 Tilted Top Granite Table Plane (y=5..13)
    top_plane = [
        (9, 13), (14, 7), (22, 5), (30, 6), (36, 10), (31, 14), (20, 14),
    ]
    c.poly_fill(top_plane, stn[4])
    # Brighter top-left sunlit granite crown facet
    c.poly_fill([(10, 12), (14, 7), (22, 5), (25, 10), (18, 13)], stn[5])
    c.hline(15, 22, 6, stn[6])

    # Facet 2: Front-Left Sunlit Granite Cliff Face (x=8..24, y=13..26)
    front_left = [
        (8, 21), (9, 13), (20, 14), (24, 15), (24, 27), (13, 26),
    ]
    c.poly_fill(front_left, stn[3])
    # Crisp 3/4 upper front ridge highlight & weathered granite strata shelves
    c.line(9, 13, 20, 14, stn[5])
    c.line(20, 14, 24, 15, stn[4])
    c.line(10, 19, 19, 20, stn[2])
    c.line(10, 20, 18, 21, stn[4])
    c.poly_fill([(8, 22), (13, 23), (23, 25), (23, 27), (13, 26)], stn[2])

    # Facet 3: Front-Right Shaded Granite Cliff Face (x=24..38, y=10..27)
    front_right = [
        (24, 15), (31, 14), (36, 10), (38, 18), (36, 25), (25, 27),
    ]
    c.poly_fill(front_right, con[2])
    c.poly_fill([(29, 15), (36, 11), (38, 18), (36, 25), (28, 26)], pav[1])
    c.line(25, 15, 31, 14, con[4])

    # Deep weathered fissure crack splitting the boulder (from top table down front)
    c.line(23, 6, 25, 14, stn[1])
    c.line(25, 14, 24, 25, stn[0])
    c.line(25, 15, 25, 24, stn[4])  # sunlit crack edge

    # Granite mineral mottling speckles
    for gx, gy, gc in [
        (12, 16, stn[4]), (13, 16, stn[4]), (16, 17, con[3]), (17, 23, stn[1]),
        (28, 11, stn[5]), (29, 19, con[1]), (33, 16, pav[2]), (32, 22, pav[0]),
    ]:
        c.px(gx, gy, gc)

    # Smaller wedged right companion boulder (x=34..44, y=17..28)
    right_rock = [(34, 23), (36, 18), (41, 17), (44, 22), (43, 27), (36, 28)]
    c.poly_fill(right_rock, stn[0])
    c.poly_fill([(35, 23), (37, 19), (41, 18), (42, 21), (38, 22)], stn[4])
    c.poly_fill([(35, 23), (38, 22), (43, 22), (42, 26), (36, 27)], pav[2])
    c.hline(37, 40, 18, stn[5])

    # Thick Plush Emerald Moss Cap blanketing upper-left shoulder & fissure hollow
    moss_pads = [
        (15.0, 8.0, 5.2, 3.0),
        (20.5, 7.0, 4.5, 2.6),
        (11.5, 11.0, 3.6, 2.4),
        (25.5, 12.0, 3.8, 2.4),
        (38.5, 19.0, 2.4, 1.4),
    ]
    for mcx, mcy, mrx, mry in moss_pads:
        c.ellipse(mcx, mcy + 0.9, mrx, mry, stn[0])  # 1px shadow lip on granite
        c.ellipse(mcx, mcy, mrx, mry, mos[2])
        c.ellipse(mcx - 0.5, mcy - 0.4, mrx * 0.72, mry * 0.70, mos[3])
        c.ellipse(mcx - 0.9, mcy - 0.7, mrx * 0.42, mry * 0.42, mos[4])
    for mx, my, mc in [(14, 6, mos[5]), (19, 5, mos[5]), (11, 10, fol[4]), (24, 11, fol[3])]:
        c.px(mx, my, mc)

    # Creeping Woody Ivy Vines & Sculpted Emerald Ivy Leaves wrapping the front face
    vine_1 = c.line(11, 27, 17, 20, dkw[2]) + c.line(17, 20, 24, 13, wod[3])
    vine_2 = c.line(33, 27, 29, 20, dkw[1]) + c.line(29, 20, 26, 14, dkw[2])
    for vx, vy in vine_1[::2]:
        c.px(vx, vy + 1, stn[0])
    for vx, vy in vine_2[::2]:
        c.px(vx + 1, vy, stn[0])

    ivy_leaves = [
        (12, 25, True), (14, 22, True), (17, 21, False), (16, 18, True),
        (19, 17, True), (21, 15, False), (23, 13, True),
        (32, 25, False), (30, 22, False), (28, 19, True), (27, 16, False),
    ]
    for lx, ly, bright in ivy_leaves:
        c.px(lx, ly + 1, fol[0])
        c.px(lx + 1, ly + 1, fol[1])
        c.px(lx, ly, fol[4] if bright else fol[3])
        c.px(lx + 1, ly, grn[3] if bright else fol[2])
        c.px(lx - 1, ly, fol[3] if bright else grn[1])

    # Base moss & grass tufts anchoring boulder into forest ground
    for bx, by, bc in [
        (6, 27, mos[2]), (7, 27, fol[2]), (14, 27, mos[3]), (15, 28, fol[2]),
        (25, 28, mos[2]), (26, 27, fol[2]), (35, 28, mos[2]), (41, 27, mos[1]),
    ]:
        c.px(bx, by, bc)

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-fst-lantern-tr (2x3 = 32x48, Class A)
# Crooked timber forest trail post hung with a warm glowing brass lantern.
# ---------------------------------------------------------------------------
def make_lantern_tr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stl = R["steel"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    tea = R["teal"]
    gls = R["glass"]
    asp = R["asphalt"]
    sol = R["soil"]

    # Ground contact shadow
    c.shadow_ellipse(15.5, 43.5, 9.5, 2.8, asp[0])

    # Mossy trail stones & earth footing (x=6..21, y=38..45)
    c.ellipse(13.0, 43.0, 7.5, 2.2, sol[0])
    # Back-right footing stone
    c.rect(15, 39, 19, 42, stn[0])
    c.rect(16, 40, 18, 41, stn[3])
    c.px(16, 40, stn[5])

    # Crooked Hand-Hewn Oak Upright Trail Post (y=5..43)
    def post_cx(y: int) -> int:
        if y < 13:
            return 13
        if y < 22:
            return 12
        if y < 33:
            return 11
        return 12

    for y in range(6, 43):
        cx = post_cx(y)
        c.px(cx - 3, y, dkw[0])
        c.px(cx - 2, y, ced[3] if y % 4 != 0 else wod[4])
        c.px(cx - 1, y, wod[4] if y % 3 != 0 else wod[3])
        c.px(cx, y, wod[3] if y % 5 != 0 else dkw[3])
        c.px(cx + 1, y, dkw[2])
        c.px(cx + 2, y, dkw[0])

    # 3/4 Chamfered timber post top plane (y=4..6, cx=13)
    c.hline(11, 14, 4, dkw[0])
    c.hline(10, 15, 5, dkw[0])
    c.hline(11, 14, 5, ced[5])
    c.hline(11, 14, 6, ced[4])
    c.px(11, 5, cre[5])

    # Diagonal timber knee-brace supporting horizontal lantern arm (x=14..20, y=11..17)
    brace_pts = c.line(14, 16, 19, 11, wod[3])
    for bx, by in brace_pts:
        c.px(bx, by - 1, ced[4])
        c.px(bx, by + 1, dkw[1])
        c.px(bx + 1, by + 1, dkw[0])

    # Crooked Horizontal Timber Gallows Arm (x=8..26, y=8..11)
    for x in range(8, 27):
        ay = 8 if x < 19 else 9  # slight weathered droop toward lantern end
        c.px(x, ay - 1, dkw[0])
        c.px(x, ay, ced[4] if x < 22 else ced[3])     # 3/4 sunlit top edge
        c.px(x, ay + 1, wod[3] if x % 3 != 0 else wod[2])
        c.px(x, ay + 2, dkw[1])
        c.px(x, ay + 3, dkw[0])
    c.vline(7, 8, 10, dkw[0])
    c.vline(27, 9, 11, dkw[0])

    # Wrought-iron binding strap collar at post/arm junction (x=10..15, y=8..11)
    c.rect(10, 8, 15, 11, stl[1])
    c.hline(10, 15, 8, stl[4])
    c.hline(10, 15, 9, stl[3])
    c.px(11, 9, stl[5])
    c.px(14, 9, stl[5])

    # Pointed Wooden Wayfinder Trail Signboard nailed to post (x=3..17, y=19..25)
    # Left chevron arrow tip (x=3..6) + horizontal plank (x=6..17)
    sign_poly = [(3, 22), (6, 19), (17, 19), (17, 25), (6, 25)]
    c.poly_fill(sign_poly, dkw[0])
    c.hline(7, 16, 19, ced[5])  # 1px 3/4 top plank thickness
    c.poly_fill([(4, 22), (6, 20), (16, 20), (16, 24), (6, 24)], ced[3])
    c.hline(6, 16, 20, ced[4])
    c.hline(6, 16, 24, wod[2])
    # Carved dark rune/trail lettering marks & iron nail heads
    for rx in (7, 9, 14, 15):
        c.px(rx, 22, dkw[1])
    c.px(8, 21, dkw[2])
    c.px(14, 21, dkw[2])
    c.px(11, 21, stl[5])
    c.px(11, 23, stl[3])

    # Hanging Warm Glowing Brass Lantern (x=19..27, y=12..27)
    # Iron chain links
    c.px(23, 12, stl[2])
    c.px(24, 12, stl[0])
    c.px(23, 13, stl[4])
    c.px(23, 14, stl[1])

    # Brass tiered lantern hood (y=15..18)
    c.hline(22, 24, 15, dkw[0])
    c.hline(21, 25, 16, dkw[0])
    c.hline(22, 24, 16, yel[3])
    c.px(22, 16, yel[4])
    c.hline(19, 27, 17, dkw[0])
    c.hline(20, 26, 17, org[3])
    c.hline(20, 23, 17, yel[4])
    c.hline(19, 27, 18, dkw[0])
    c.hline(20, 26, 18, org[2])

    # Glowing amber glass chamber (x=20..26, y=19..23)
    c.rect(20, 19, 26, 23, dkw[1])       # dark iron cage frame
    c.rect(21, 19, 25, 23, org[4])       # warm outer amber glow
    c.rect(21, 19, 24, 22, yel[4])       # bright golden glow
    c.rect(22, 20, 24, 21, yel[5])       # incandescent flame core
    c.px(23, 20, cre[6])                 # white-hot candle wick glint
    c.vline(23, 22, 23, yel[4])
    # Thin central vertical brass mullion hint at bottom/top
    c.px(23, 19, org[3])

    # Brass lantern base pan & bottom finial (y=24..26)
    c.hline(19, 27, 24, dkw[0])
    c.hline(20, 26, 24, yel[3])
    c.px(25, 24, org[2])
    c.hline(21, 25, 25, dkw[0])
    c.hline(22, 24, 25, org[2])
    c.px(23, 26, dkw[0])

    # Warm golden lantern bounce-light along the right edge of timber post & sign!
    c.px(17, 20, org[4])
    c.px(17, 21, ced[5])
    c.px(17, 22, org[3])
    for ly in range(17, 27):
        cx = post_cx(ly)
        c.px(cx + 1, ly, org[3] if 19 <= ly <= 23 else wod[4])

    # Front-left mossy boulder & creeping moss + tiny glowing blue mushroom at base
    c.rect(7, 40, 11, 43, stn[0])
    c.rect(8, 41, 10, 42, stn[4])
    c.px(8, 40, mos[3])
    c.px(9, 40, mos[4])
    for mx, my, mc in [
        (10, 36, mos[2]), (10, 37, mos[3]), (11, 38, mos[4]), (10, 39, fol[2]),
        (12, 42, mos[2]), (13, 43, fol[2]), (15, 43, mos[3]),
    ]:
        c.px(mx, my, mc)
    # Tiny glowing forest mushroom beside post base (x=18..20, y=41..44)
    c.px(19, 43, cre[4])
    c.hline(18, 20, 42, tea[3])
    c.px(19, 41, gls[6])
    c.px(18, 42, tea[5])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-fst-root-dc (3x1 = 48x16, Class C, decal=true)
# Walkable forest trail decal of gnarled mossy surface roots and fallen pine
# needles.
# ---------------------------------------------------------------------------
def make_root_dc() -> Canvas:
    c = Canvas(3, 1)  # 48x16, flat walkable ground decal (Class C)
    wod = R["wood"]
    ear = R["earth"]
    sol = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]
    mid = R["midori"]
    cha = R["cha"]
    stw = R["straw"]

    # Calm forest loam pockets under emerging root arches
    for lx, ly, rx, ry in [(13, 6, 4.5, 2.0), (24, 8, 5.5, 2.2), (35, 7, 4.5, 2.0)]:
        c.ellipse(lx, ly, rx, ry, sol[2])

    # Helper to draw low-relief walkable 3/4 surface root segments (calm contrast)
    def draw_surface_root(pts: list[tuple[int, int]], thick: bool = True) -> None:
        all_pts: list[tuple[int, int]] = []
        for i in range(len(pts) - 1):
            seg = c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], wod[3])
            all_pts.extend(seg)
        n = max(1, len(all_pts) - 1)
        for idx, (rx, ry) in enumerate(all_pts):
            taper = idx < 3 or idx > n - 3
            if taper or not thick:
                c.px(rx, ry, ear[2])
                c.px(rx, ry + 1, sol[1])
            else:
                c.px(rx, ry - 1, ear[3] if (rx + ry) % 3 != 0 else wod[4])  # sunlit top ridge
                c.px(rx, ry, wod[3])                                        # rounded root core
                c.px(rx, ry + 1, sol[1])                                    # soft ground contact

    # Main gnarled branching roots weaving horizontally across the 3x1 trail
    draw_surface_root([(3, 6), (10, 4), (18, 6), (27, 5), (36, 7), (44, 6)], thick=True)
    draw_surface_root([(14, 5), (19, 9), (26, 11), (34, 10), (41, 12)], thick=True)
    # Thinner secondary rootlets tapering back into the earth
    draw_surface_root([(10, 5), (7, 9), (4, 11)], thick=False)
    draw_surface_root([(27, 5), (31, 3), (36, 3)], thick=False)
    draw_surface_root([(23, 10), (18, 12), (13, 12)], thick=False)

    # Soft moss cushions nestled in the root forks
    for mx, my, mc in [
        (11, 3, mos[2]), (12, 3, mos[3]), (13, 4, fol[2]),
        (16, 7, mos[2]), (17, 7, mos[3]), (18, 8, mos[2]),
        (28, 6, fol[2]), (29, 6, mos[3]), (30, 7, mos[2]),
        (35, 9, mos[2]), (36, 9, mos[3]),
    ]:
        c.px(mx, my, mc)

    # Scattered fallen dry pine needles & tiny woodland litter
    needles = [
        (6, 3, cha[4], 7, 3, cha[3]),
        (9, 11, stw[2], 10, 12, cha[3]),
        (15, 2, mid[2], 16, 2, mid[3]),
        (21, 3, cha[4], 22, 4, cha[3]),
        (24, 13, mid[2], 25, 13, mid[1]),
        (31, 8, stw[2], 32, 8, cha[4]),
        (39, 4, cha[3], 40, 5, cha[4]),
        (43, 10, mid[2], 44, 10, mid[3]),
    ]
    for x0, y0, c0, x1, y1, c1 in needles:
        c.px(x0, y0, c0)
        c.px(x1, y1, c1)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-fst-ancient-tr", 3, 4, "Class B", make_ancient_tr),
    ("wz-w03-fst-pine-dark", 3, 4, "Class B", make_pine_dark),
    ("wz-w03-fst-glow-mush", 2, 2, "Class B", make_glow_mush),
    ("wz-w03-fst-hollow-lg", 3, 2, "Class B", make_hollow_lg),
    ("wz-w03-fst-spider-wb", 3, 3, "Class B", make_spider_wb),
    ("wz-w03-fst-fairy-rg", 3, 3, "Class C (decal)", make_fairy_rg),
    ("wz-w03-fst-moon-bush", 2, 2, "Class B", make_moon_bush),
    ("wz-w03-fst-moss-rock", 3, 2, "Class B", make_moss_rock),
    ("wz-w03-fst-lantern-tr", 2, 3, "Class A", make_lantern_tr),
    ("wz-w03-fst-root-dc", 3, 1, "Class C (decal)", make_root_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 344
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 33, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "W03 Wizarding World Herbology & Forbidden Forest - Batch w03_b02 Ancient Trees, Glow Mushrooms & Vines (4x QA + 1x | fable-city.json)",
        fill=(228, 235, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 36, 48, 255), outline=(58, 68, 86, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset even for 3x4 = 192x256)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (262 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 51, 65, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(53, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 96, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 49, 63, 255), outline=(88, 100, 124, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 241, 249, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 167, 188, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
