#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W03 batch w03_b03.

Slug: w03_herbology_forest_grounds / Batch: w03_b03
Title: 신비동물 사육장·둥지·먹이통·울타리 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w03-cr-hippo-nest (3x2 = 48x32, Class A)
# Large woven circular nest of twigs, golden straw, and silver feathers on forest earth.
# ---------------------------------------------------------------------------
def make_hippo_nest() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soi = R["soil"]
    ear = R["earth"]
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    strw = R["straw"]
    yel = R["yellow"]
    cre = R["cream"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Forest earth apron & soft bottom-right contact shadow
    c.ellipse(24.5, 20.5, 21.5, 9.8, asp[0])
    c.ellipse(23.5, 19.8, 21.0, 9.2, soi[1])
    c.ellipse(23.2, 19.2, 19.8, 8.5, soi[2])
    # Scattered earth lumps & moss tufts at skirt edge
    for ex, ey, ec in [
        (3, 20, soi[1]), (4, 22, ear[1]), (6, 25, soi[2]), (9, 27, mos[1]),
        (10, 27, mos[3]), (38, 27, soi[1]), (41, 25, soi[2]), (43, 22, mos[2]),
        (44, 21, mos[3]), (15, 29, soi[1]), (32, 29, soi[1]),
    ]:
        c.px(ex, ey, ec)

    # 3/4 Woven outer nest wall (front elevation y=14..28 + rim y=4..22)
    cx, cy = 23.5, 16.2
    for y in range(4, 29):
        for x in range(3, 45):
            dx = (x - cx) / 19.5
            dy_top = (y - 13.5) / 9.2
            dy_bot = (y - 17.5) / 10.6
            # Combine upper rim ellipse and thicker lower woven basket wall
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = y >= 13 and (dx * dx + dy_bot * dy_bot) <= 1.0
            if not (in_top or in_bot):
                continue

            # Outer boundary check for soft dark twig outline
            edge_d = min(
                1.0 - (dx * dx + dy_top * dy_top) if in_top else 9.0,
                1.0 - (dx * dx + dy_bot * dy_bot) if in_bot else 9.0,
            )
            if not (in_top and in_bot):
                edge_d = (1.0 - (dx * dx + dy_top * dy_top)) if in_top else (1.0 - (dx * dx + dy_bot * dy_bot))

            if edge_d < 0.11:
                c.px(x, y, dkw[1] if (x + y) % 2 == 0 else wod[1])
                continue

            # Woven cross-hatched twig + straw texture on outer wall & rim
            weave = ((x * 3 + y * 5) % 7)
            light = (cx - x) * 0.03 + (15.0 - y) * 0.05
            if y >= 18:
                # Front elevation of woven twig basket wall
                if weave in (0, 1):
                    col = wod[2] if light < 0 else wod[3]
                elif weave in (2, 3):
                    col = ced[2] if light < -0.1 else ced[3]
                elif weave in (4, 5):
                    col = strw[2] if light < 0 else strw[3]
                else:
                    col = dkw[2]
            else:
                # Upper raised woven rim ring
                if weave in (0, 1):
                    col = strw[4] if light >= -0.05 else strw[3]
                elif weave in (2, 3):
                    col = ced[4] if light >= 0 else ced[3]
                elif weave == 4:
                    col = yel[3] if light >= 0 else strw[2]
                else:
                    col = wod[3] if light >= 0 else wod[2]
            c.px(x, y, col)

    # Protruding woven twig tips & golden straw stalks breaking the silhouette organically
    twigs = [
        (3, 15, 5, 16, wod[2]), (2, 18, 4, 18, strw[3]), (5, 24, 7, 23, wod[3]),
        (11, 27, 13, 26, strw[4]), (19, 28, 21, 28, ced[3]), (27, 28, 30, 27, wod[2]),
        (35, 27, 37, 26, strw[3]), (41, 23, 44, 24, wod[2]), (43, 17, 45, 16, strw[3]),
        (41, 11, 43, 10, ced[3]), (6, 10, 4, 9, ced[4]), (14, 5, 12, 4, strw[4]),
        (32, 5, 34, 4, wod[3]),
    ]
    for x0, y0, x1, y1, tc in twigs:
        c.line(x0, y0, x1, y1, tc)

    # Sunlit top-left rim crown arc highlights
    for ang_deg in range(155, 330, 6):
        rad = math.radians(ang_deg)
        rx_p = int(round(cx + 16.5 * math.cos(rad)))
        ry_p = int(round(13.2 + 7.2 * math.sin(rad)))
        c.px(rx_p, ry_p, strw[5] if ang_deg % 12 == 0 else yel[4])
    # Front-top lip highlight along y=19..21
    for x in range(11, 37):
        ry_front = int(round(13.5 + 7.4 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 16.8) ** 2))))
        c.px(x, ry_front, strw[4] if x % 2 == 0 else ced[4])
        c.px(x, ry_front + 1, wod[1] if x % 3 == 0 else strw[2])

    # Recessed 3/4 concave inner straw bowl (cx=23.5, cy=13.5, rx=13.8, ry=5.8)
    for y in range(7, 20):
        for x in range(9, 39):
            dx = (x - 23.5) / 13.8
            dy = (y - 13.5) / 5.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if dy < -0.45:
                    # Deep overhang shadow under the rear inner twig lip
                    c.px(x, y, dkw[2] if (x + y) % 2 == 0 else wod[2])
                elif dy < -0.15:
                    c.px(x, y, strw[1] if (x + y) % 2 == 0 else wod[3])
                else:
                    # Warm golden straw bedding inside basin
                    swirl = (x * 2 - y * 3) % 5
                    if swirl == 0:
                        c.px(x, y, yel[4])
                    elif swirl in (1, 2):
                        c.px(x, y, strw[4])
                    elif swirl == 3:
                        c.px(x, y, cre[4])
                    else:
                        c.px(x, y, strw[3])

    # Crisscross golden straw stalks inside bowl
    for x0, y0, x1, y1, sc in [
        (13, 13, 20, 15, yel[4]), (17, 16, 26, 14, cre[5]),
        (24, 12, 33, 15, strw[5]), (15, 11, 23, 13, strw[4]),
        (21, 17, 30, 16, yel[4]),
    ]:
        c.line(x0, y0, x1, y1, sc)

    # Gleaming silver-white Hippogriff feathers nestled in the bowl & over front-left rim!
    def draw_feather(x0: int, y0: int, dx_step: int, length: int) -> None:
        for i in range(length):
            fx = x0 + (i * dx_step) // 2
            fy = y0 - (i // 3)
            c.px(fx, fy, whi[6] if i > 1 else cwh[3])
            if 1 <= i <= length - 2:
                c.px(fx, fy - 1, cwh[5] if i % 2 == 0 else whi[5])
                c.px(fx, fy + 1, cwh[3] if i % 2 == 0 else cwh[4])

    draw_feather(15, 15, 2, 6)   # Center-left silver plume
    draw_feather(25, 14, 2, 7)   # Right silver plume
    draw_feather(19, 17, -2, 5)  # Lower tucked feather
    # One prominent silver wing-feather draped over front-left woven rim
    c.line(9, 20, 14, 17, whi[6])
    c.line(10, 21, 14, 18, cwh[4])
    c.line(9, 19, 13, 17, cwh[5])
    c.px(8, 21, cwh[2])  # quill tip

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-cr-paddock-fn (4x2 = 64x32, Class A)
# Sturdy split-rail timber paddock fence with lashed posts and stone footings.
# ---------------------------------------------------------------------------
def make_paddock_fn() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    stn = R["stone"]
    flg = R["flagstone"]
    strw = R["straw"]
    cre = R["cream"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow along fence line & posts
    c.rect(2, 27, 62, 29, asp[0])
    for px0 in (4, 28, 52):
        c.rect(px0 - 1, 26, px0 + 9, 30, asp[0])

    # Stone footings around the 3 post bases (x=4..11, 28..35, 52..59)
    for px0 in (4, 28, 52):
        # Rough fieldstone collar (x=px0-2 .. px0+9, y=22..29)
        c.rect(px0 - 2, 23, px0 + 9, 28, stn[0])
        c.rect(px0 - 1, 22, px0 + 8, 28, stn[2])
        # Individual rounded stones in 3/4 top+front light
        c.rect(px0 - 1, 23, px0 + 2, 25, stn[5])
        c.hline(px0 - 1, px0 + 2, 26, stn[3])
        c.rect(px0 + 3, 24, px0 + 6, 26, flg[4])
        c.hline(px0 + 3, px0 + 6, 27, flg[2])
        c.rect(px0 + 6, 23, px0 + 8, 25, stn[4])
        c.hline(px0 - 1, px0 + 8, 28, stn[1])
        # Moss & tiny grass tufts
        c.px(px0, 27, mos[3])
        c.px(px0 + 1, 26, mos[4])
        c.px(px0 + 7, 27, mos[2])
        c.px(px0 - 2, 28, fol[3])
        c.px(px0 + 5, 28, mos[3])

    # Back half of vertical posts (drawn before rails where rails lap across front, ormortised)
    for px0 in (5, 29, 53):
        px1 = px0 + 5  # 6px thick timber post
        c.rect(px0, 4, px1, 25, dkw[1])
        # Bark shaft shading (sunlit left -> shaded right)
        c.vline(px0 + 1, 7, 24, ced[3])
        c.vline(px0 + 2, 7, 24, wod[4])
        c.vline(px0 + 3, 7, 24, wod[3])
        c.vline(px0 + 4, 7, 24, wod[2])
        # Bark vertical fissures
        for by in (10, 16, 22):
            c.px(px0 + 2, by, dkw[2])
            c.px(px0 + 3, by + 1, dkw[2])
        # 3/4 Cut-log top plane (y=4..7: 4px oval end-grain heartwood!)
        c.hline(px0 + 1, px1 - 1, 4, wod[2])
        c.rect(px0 + 1, 5, px1 - 1, 6, cre[4])
        c.px(px0 + 2, 5, cre[5])
        c.px(px0 + 3, 6, ced[4])  # growth ring center
        c.hline(px0 + 1, px1 - 1, 7, ced[5])  # crisp front chamfer highlight

    # Two heavy horizontal split-rail logs spanning x=1..62 (y=9..14 and y=17..22)
    for ry in (9, 17):
        # Soft dark bark outline top & bottom
        c.hline(1, 62, ry, dkw[2])
        c.hline(1, 62, ry + 5, dkw[1])
        c.vline(1, ry + 1, ry + 4, dkw[2])
        c.vline(62, ry + 1, ry + 4, dkw[1])
        # 3/4 Sunlit upper split-log plane (2px tall: ry+1, ry+2)
        c.hline(2, 61, ry + 1, ced[4])
        c.hline(2, 61, ry + 2, ced[5])
        # Front split-wood face (2px tall: ry+3, ry+4)
        c.hline(2, 61, ry + 3, wod[4])
        c.hline(2, 61, ry + 4, wod[2])
        # Organic split-rail wave, knots & grain streaks
        for gx in range(4, 60, 7):
            c.px(gx, ry + 1, ced[3])
            c.px(gx + 1, ry + 2, cre[4])
            c.px(gx + 2, ry + 3, wod[3])
            c.px(gx + 3, ry + 4, dkw[2])
        # End-grain heartwood face on left end (x=1..2)
        c.vline(2, ry + 2, ry + 3, cre[4])

    # Hemp rope X-lashings binding both rails tightly to all 3 posts!
    for px0 in (5, 29, 53):
        for ry in (9, 17):
            # Vertical & diagonal rope wraps across x=px0..px0+5, y=ry..ry+5
            c.vline(px0, ry, ry + 5, strw[2])
            c.vline(px0 + 5, ry, ry + 5, strw[1])
            c.line(px0 + 1, ry, px0 + 4, ry + 5, strw[4])
            c.line(px0 + 4, ry, px0 + 1, ry + 5, strw[5])
            c.px(px0 + 2, ry + 2, cre[5])  # sunlit rope knot highlight
            c.px(px0 + 3, ry + 3, strw[3])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-cr-paddock-gt (3x2 = 48x32, Class A)
# Heavy double timber ranch gate with wrought-iron hinges and hanging warning plaque.
# ---------------------------------------------------------------------------
def make_paddock_gt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    stn = R["stone"]
    flg = R["flagstone"]
    stl = R["steel"]
    kur = R["kuro"]
    cre = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    mos = R["moss"]
    soi = R["soil"]
    asp = R["asphalt"]

    # Worn cobblestone & dirt paddock threshold underneath gate (x=4..43, y=25..30)
    c.rect(3, 27, 45, 30, asp[0])
    c.rect(8, 25, 39, 29, soi[1])
    for sx in (10, 16, 22, 28, 34):
        c.rect(sx, 26, sx + 4, 28, flg[3])
        c.hline(sx, sx + 4, 26, flg[4])
        c.hline(sx, sx + 4, 28, flg[1])

    # Double Timber Ranch Gate Leaves: Left (x=9..23) & Right (x=24..38), y=7..26
    for side, (lx0, lx1) in enumerate(((9, 23), (24, 38))):
        c.rect(lx0, 7, lx1, 26, dkw[1])
        # Vertical rough-sawn planks inside leaf
        for px in range(lx0 + 1, lx1, 3):
            c.vline(px, 9, 25, ced[3])
            c.vline(px + 1, 9, 25, wod[4])
            if px + 2 < lx1:
                c.vline(px + 2, 9, 25, dkw[2])  # plank groove
        # Upper horizontal timber rail (y=7..11) with 3/4 sunlit top plane (y=7..9)
        c.hline(lx0 + 1, lx1 - 1, 7, dkw[2])
        c.hline(lx0 + 1, lx1 - 1, 8, ced[5])
        c.hline(lx0 + 1, lx1 - 1, 9, ced[4])
        c.hline(lx0 + 1, lx1 - 1, 10, wod[3])
        c.hline(lx0 + 1, lx1 - 1, 11, dkw[2])
        # Lower horizontal timber rail (y=22..25)
        c.hline(lx0 + 1, lx1 - 1, 22, ced[4])
        c.hline(lx0 + 1, lx1 - 1, 23, wod[4])
        c.hline(lx0 + 1, lx1 - 1, 24, wod[2])
        c.hline(lx0 + 1, lx1 - 1, 25, dkw[1])
        # Diagonal Z-brace strut rising from outer hinge bottom toward center latch!
        if side == 0:
            c.line(lx0 + 1, 22, lx1 - 2, 11, ced[4])
            c.line(lx0 + 2, 22, lx1 - 1, 11, wod[3])
        else:
            c.line(lx1 - 2, 22, lx0 + 1, 11, ced[4])
            c.line(lx1 - 3, 22, lx0, 11, wod[3])

    # Center meeting gap & heavy iron slide-bolt latch (x=21..27, y=15..18)
    c.vline(23, 7, 26, dkw[0])
    c.vline(24, 7, 26, dkw[1])
    c.rect(20, 15, 27, 17, kur[1])
    c.hline(21, 26, 16, stl[4])
    c.px(25, 17, stl[5])  # drop-pin handle

    # Heavy Left & Right Gateposts (x=2..8 and x=39..45, y=3..29)
    for px0, px1 in ((2, 8), (39, 45)):
        # Mossy stone footing (y=23..29)
        c.rect(px0 - 1, 23, px1 + 1, 29, stn[0])
        c.rect(px0, 23, px1, 28, stn[3])
        c.hline(px0, px1, 23, stn[5])
        c.px(px0 + 1, 27, mos[3])
        c.px(px1 - 1, 26, mos[2])
        # Heavy square oak post shaft (y=3..23)
        c.rect(px0, 3, px1, 23, dkw[1])
        c.rect(px0 + 1, 4, px1 - 1, 22, wod[3])
        c.vline(px0 + 1, 8, 22, ced[3])
        c.vline(px0 + 2, 8, 22, wod[4])
        c.vline(px1 - 1, 8, 22, wod[2])
        # Wrought-iron collar band under post cap (y=8..9)
        c.hline(px0, px1, 8, kur[2])
        c.hline(px0 + 1, px1 - 1, 8, stl[4])
        c.hline(px0, px1, 9, kur[0])
        # 3/4 Bevelled timber cap top plane (y=4..7)
        c.rect(px0 + 1, 4, px1 - 1, 6, ced[4])
        c.hline(px0 + 1, px1 - 1, 4, ced[3])
        c.hline(px0 + 1, px1 - 1, 7, ced[6])

    # 4 Wrought-iron strap hinges with rivets extending onto both gate leaves
    for hy in (9, 23):
        # Left strap hinge
        c.rect(7, hy, 15, hy + 1, kur[1])
        c.hline(8, 14, hy, stl[3])
        c.px(10, hy, stl[5])
        c.px(13, hy, stl[5])
        # Right strap hinge
        c.rect(32, hy, 40, hy + 1, kur[1])
        c.hline(33, 39, hy, stl[3])
        c.px(34, hy, stl[5])
        c.px(37, hy, stl[5])

    # Hanging Beast Warning Plaque on left gate leaf (x=12..19, y=13..20)
    c.px(13, 12, stl[4])  # left chain link
    c.px(18, 12, stl[4])  # right chain link
    c.rect(12, 13, 19, 20, dkw[1])
    c.rect(13, 14, 18, 19, cre[5])
    c.hline(13, 18, 19, cre[3])
    # Bold crimson beast-hazard diamond/claw emblem on plaque
    c.hline(15, 16, 15, red[3])
    c.hline(14, 17, 16, red[2])
    c.hline(14, 17, 17, red[3])
    c.hline(15, 16, 18, red[2])
    c.px(15, 16, yel[5])  # bright hazard mark center

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-cr-meat-trough (3x2 = 48x32, Class A)
# Carved stone animal feeding trough filled with hay and iron water pail beside it.
# ---------------------------------------------------------------------------
def make_meat_trough() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    flg = R["flagstone"]
    strw = R["straw"]
    yel = R["yellow"]
    cre = R["cream"]
    brk = R["brick"]
    red = R["red"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    mos = R["moss"]
    ced = R["cedar"]
    asp = R["asphalt"]

    # Ground shadows under stone trough & iron water pail
    c.rect(3, 28, 34, 30, asp[0])
    c.ellipse(40.5, 28.0, 5.8, 2.2, asp[0])

    # --- LEFT/CENTER: Heavy Carved Stone Trough (x=2..33, y=6..29) ---
    # Stepped stone plinth feet (x=3..10 and x=25..32, y=26..29)
    for fx0, fx1 in ((3, 10), (25, 32)):
        c.rect(fx0, 26, fx1, 29, stn[0])
        c.rect(fx0 + 1, 26, fx1 - 1, 28, stn[3])
        c.hline(fx0 + 1, fx1 - 1, 28, stn[1])
    c.rect(10, 26, 25, 28, stn[0])
    c.hline(10, 25, 26, stn[2])

    # Outer trough bounding box (x=2..33, y=6..26)
    c.rect(2, 6, 33, 26, stn[0])

    # 3/4 Top Carved Stone Rim Plane (x=3..32, y=7..15 -> 9px deep top plane!)
    c.rect(3, 7, 32, 15, stn[5])
    c.hline(3, 32, 7, stn[4])
    c.hline(3, 32, 15, stn[6])  # bright front stone lip
    c.vline(32, 7, 15, stn[4])
    # Chiselled block joints on rim
    for jx in (11, 23):
        c.vline(jx, 7, 8, stn[3])
        c.vline(jx, 14, 15, stn[3])

    # Recessed trough interior cavity (x=5..30, y=9..13) brimming with hay & feed!
    c.rect(5, 9, 30, 13, stn[1])
    # Lush golden hay bedding filling trough (x=5..29, y=8..14)
    for y in range(8, 15):
        for x in range(5, 30):
            if (x == 5 or x == 29) and (y == 8 or y == 14):
                continue
            sw = (x * 3 + y * 2) % 5
            if sw == 0:
                c.px(x, y, yel[4])
            elif sw in (1, 2):
                c.px(x, y, strw[4])
            elif sw == 3:
                c.px(x, y, strw[5])
            else:
                c.px(x, y, strw[3])
    # Beast-feed cured meat haunches with bone tip nestled atop hay on right side (x=20..27, y=8..12)
    c.ellipse(23.5, 10.2, 3.6, 2.2, brk[2])
    c.ellipse(23.2, 10.0, 2.8, 1.6, red[3])
    c.px(22, 9, red[4])
    c.px(23, 9, brk[5])  # juicy highlight
    c.hline(26, 28, 10, cre[6])  # marrow bone end sticking out
    c.px(28, 9, cre[5])
    c.px(28, 11, cre[4])
    # Spilled golden hay wisps hanging over front rim (y=15..17)
    for hx, hy in [(9, 15), (10, 16), (11, 17), (15, 15), (16, 16), (19, 15)]:
        c.px(hx, hy, yel[4] if hy % 2 == 0 else strw[4])

    # Sculpted Front Stone Wall Elevation (x=3..32, y=16..25)
    c.hline(3, 32, 16, stn[1])  # under-rim shadow
    c.rect(3, 17, 32, 25, stn[3])
    c.vline(3, 17, 25, stn[4])  # sunlit left chamfer
    c.vline(32, 17, 25, stn[2])
    # Two carved recessed stone relief panels on front face
    for px0, px1 in ((6, 16), (19, 29)):
        c.rect(px0, 18, px1, 23, stn[2])
        c.hline(px0, px1, 18, stn[1])
        c.vline(px0, 18, 23, stn[1])
        c.hline(px0 + 1, px1, 23, stn[4])
        c.vline(px1, 19, 23, stn[4])
    # Iron tether ring on front-left pillar (x=4..5, y=19..21)
    c.px(4, 19, stl[1])
    c.px(4, 20, stl[5])
    c.px(5, 20, stl[3])
    c.px(4, 21, stl[2])
    # Creeping damp moss patches along stone trough base & corners
    for mx, my, mi in [
        (4, 24, 3), (5, 25, 4), (6, 25, 2), (17, 24, 3), (18, 25, 2),
        (29, 25, 3), (30, 24, 4), (31, 25, 2), (5, 27, 3), (28, 27, 3),
    ]:
        c.px(mx, my, mos[mi])

    # --- RIGHT: Iron Water Pail (x=35..45, y=13..28) ---
    # Tapered cylindrical bucket body (y=16..28)
    for y in range(16, 29):
        shrink = 1 if y >= 24 else 0
        bx0 = 35 + shrink
        bx1 = 45 - shrink
        c.px(bx0, y, stl[1])
        c.px(bx1, y, stl[0])
        for x in range(bx0 + 1, bx1):
            if x <= bx0 + 2:
                col = stl[5] if x == bx0 + 2 else stl[4]
            elif x <= bx0 + 5:
                col = stl[3]
            else:
                col = stl[2]
            c.px(x, y, col)
    # Dark riveted iron hoops at y=20 and y=26
    c.hline(36, 44, 20, stl[1])
    c.px(38, 20, ibu[6])
    c.hline(37, 43, 26, stl[1])
    c.hline(37, 43, 28, stl[0])

    # 3/4 Elliptical open top rim brimming with clear glinting water (cx=40, cy=15.5)
    c.ellipse(40.0, 15.5, 5.0, 2.4, stl[1])
    c.ellipse(40.0, 15.5, 4.2, 1.8, ibu[5])
    c.ellipse(40.0, 15.7, 3.5, 1.3, gls[4])
    c.hline(38, 41, 15, gls[2])  # rear rim inner shadow on water
    c.hline(38, 40, 16, gls[6])  # bright water ripple highlight
    c.px(39, 16, cwh[5])
    # Front iron lip highlight & wire bail handle drooping in front (y=18..22)
    c.hline(37, 43, 17, ibu[6])
    c.px(35, 16, stl[4])  # left handle lug
    c.px(45, 16, stl[2])  # right handle lug
    c.line(35, 17, 38, 22, stl[5])
    c.line(45, 17, 42, 22, stl[2])
    c.hline(39, 41, 22, ced[4])  # wooden carry grip on wire bail

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-cr-saddle-rk (2x2 = 32x32, Class A)
# Wooden trestle stand holding an ornate strapped leather winged-beast saddle.
# ---------------------------------------------------------------------------
def make_saddle_rk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    flw = R["floorwood"]
    yel = R["yellow"]
    cre = R["cream"]
    stl = R["steel"]
    strw = R["straw"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 28, 30, asp[0])

    # --- Wooden A-frame Saddle Trestle Stand (x=2..29, y=11..29) ---
    # Rear splayed legs (in 3/4 depth, slightly darker & ending at y=26)
    c.line(7, 13, 5, 26, dkw[2])
    c.line(8, 13, 6, 26, wod[2])
    c.line(23, 13, 25, 26, dkw[2])
    c.line(24, 13, 26, 26, wod[2])

    # Lower slatted stretcher shelf between legs (x=6..25, y=23..25)
    c.rect(6, 23, 25, 25, dkw[1])
    c.hline(7, 24, 24, ced[3])
    # Coiled leather harness & grooming brush resting on lower shelf
    c.rect(10, 21, 15, 23, cha[2])
    c.hline(11, 14, 22, cha[4])
    c.rect(18, 22, 21, 23, strw[4])
    c.hline(18, 21, 21, wod[4])

    # Front splayed A-frame legs (reaching y=29)
    for lx0, lx_bot in ((5, 3), (25, 27)):
        c.line(lx0, 12, lx_bot, 29, dkw[1])
        c.line(lx0 + 1, 12, lx_bot + 1, 29, ced[4])
        c.line(lx0 + 2, 12, lx_bot + 2, 29, wod[3])
        c.line(lx0 + 3, 12, lx_bot + 3, 29, dkw[1])

    # Protruding horizontal ridge-beam ends (x=2..6 and x=25..29, y=10..13)
    c.rect(2, 10, 6, 13, dkw[1])
    c.hline(3, 6, 11, ced[5])  # sunlit 3/4 top of ridge beam
    c.hline(3, 6, 12, wod[4])
    c.px(2, 11, cre[4])  # end-grain
    c.rect(25, 10, 29, 13, dkw[1])
    c.hline(25, 28, 11, ced[4])
    c.hline(25, 28, 12, wod[3])

    # Draped leather bridle & brass bit ring hanging on left beam peg (x=3..6, y=13..22)
    c.vline(4, 13, 20, cha[2])
    c.vline(5, 13, 19, cha[4])
    c.frame(3, 20, 5, 22, yel[4])  # gleaming brass bit ring
    c.px(3, 20, yel[5])

    # --- Ornate Strapped Winged-Beast Leather Saddle (x=7..25, y=4..22) ---
    # Saddle silhouette outline in rich dark leather cha[0]
    # Pommel horn at left (x=7..11, y=4..11) + Seat (x=11..20, y=6..12) + High Cantle at right (x=20..25, y=4..12)
    c.rect(8, 5, 10, 11, cha[0])
    c.px(9, 4, cha[0])
    c.rect(11, 7, 20, 12, cha[0])
    c.rect(21, 5, 24, 12, cha[0])
    c.px(22, 4, cha[0])
    c.px(23, 4, cha[0])

    # Pommel fill & brass pommel cap
    c.rect(8, 6, 10, 10, cha[4])
    c.hline(8, 10, 5, yel[4])
    c.px(9, 4, yel[5])
    c.px(9, 6, yel[3])

    # High swept cantle arch at right (3/4 top bevel + cushioned inner lip)
    c.rect(21, 5, 23, 10, cha[4])
    c.vline(21, 5, 9, yel[4])  # brass cantle binding
    c.px(22, 4, yel[5])
    c.vline(24, 6, 11, cha[2])

    # Quilted 3/4 top seat plane (x=11..20, y=8..11) with wing-joint contour notch!
    c.rect(11, 8, 20, 11, cha[3])
    c.hline(11, 20, 8, cha[5])  # sunlit seat bolster
    for qx in (13, 16, 19):
        c.px(qx, 9, cha[2])
        c.px(qx - 1, 10, cha[4])

    # Contoured Front Saddle Skirt & Wing-Cutout Flap (x=8..24, y=11..21)
    # Scalloped wing notch on upper-front shoulder (x=10..12) + deep hanging flap (x=9..23, y=12..21)
    for y in range(12, 22):
        x_l = 9 + (1 if y >= 19 else 0) + (1 if y == 21 else 0)
        x_r = 23 - (1 if y >= 19 else 0) - (1 if y == 21 else 0)
        c.px(x_l, y, cha[0])
        c.px(x_r, y, cha[0])
        for x in range(x_l + 1, x_r):
            if y == 21:
                c.px(x, y, cha[0])
            elif y == 20:
                c.px(x, y, yel[3] if x % 2 == 0 else cha[2])  # gold-trimmed skirt border
            else:
                # Warm russet leather shading
                col = flw[4] if (x + y < 28) else (cha[4] if x < 18 else cha[3])
                c.px(x, y, col)

    # Twin dark girth straps & gleaming brass buckles on saddle flap
    for sx in (12, 19):
        c.vline(sx, 12, 20, cha[1])
        c.px(sx, 16, yel[5])  # brass buckle
        c.px(sx, 17, yel[3])

    # Hanging center stirrup leather & gleaming brass stirrup iron (x=14..17, y=12..26)
    c.vline(15, 12, 22, cha[1])
    c.vline(16, 12, 22, cha[3])
    c.hline(14, 17, 23, yel[4])
    c.vline(14, 23, 25, yel[5])
    c.vline(17, 23, 25, yel[3])
    c.hline(14, 17, 26, yel[4])  # flat bottom tread of stirrup

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-cr-crate-beast (3x2 = 48x32, Class A)
# Heavy iron-reinforced timber transport crate with breathing slits and warning stencils.
# ---------------------------------------------------------------------------
def make_crate_beast() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    stl = R["steel"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    red = R["red"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground drop shadow
    c.rect(4, 28, 45, 30, asp[0])
    c.hline(5, 44, 31, asp[1])

    # Heavy oak skid runners beneath crate (y=27..29)
    for sx0, sx1 in ((5, 10), (21, 26), (37, 42)):
        c.rect(sx0, 27, sx1, 29, dkw[0])
        c.rect(sx0 + 1, 27, sx1 - 1, 28, wod[3])
        c.px(sx0 + 1, 27, ced[4])

    # Outer crate bounding contour (x=3..44, y=3..27)
    c.rect(3, 3, 44, 27, kur[0])

    # --- 3/4 Top Plank Lid Plane (x=4..43, y=4..12 -> 9px deep flat top!) ---
    c.rect(4, 4, 43, 11, ced[4])
    for py, col_hi, col_mid in ((4, ced[3], wod[4]), (6, ced[5], ced[4]), (8, ced[5], ced[4]), (10, ced[4], wod[4])):
        c.hline(4, 43, py, col_hi)
        c.hline(4, 43, py + 1, col_mid)
    # Dark horizontal plank seams on top plane
    for sy in (6, 8, 10):
        c.hline(4, 43, sy, wod[2])
    # Subtle wood grain knots on top planks
    for gx, gy in [(11, 5), (17, 7), (31, 5), (36, 9), (14, 11), (29, 11)]:
        c.px(gx, gy, ced[5])
        c.px(gx + 1, gy, wod[3])

    # Crisp 1px front bevel highlight of top lid (y=12) + 1px overhang shadow (y=13)
    c.hline(4, 43, 12, ced[6])
    c.hline(4, 43, 13, dkw[0])

    # Iron reinforcement bands across top plane (left x=4..6, center x=22..25, right x=41..43)
    for ix0, ix1 in ((4, 6), (22, 25), (41, 43)):
        c.rect(ix0, 3, ix1, 12, kur[1])
        c.rect(ix0 + 1, 4, ix1 - (1 if ix1 - ix0 > 2 else 0), 11, stl[3])
        c.hline(ix0, ix1, 12, ibu[5])  # metallic front corner gleam
        c.px(ix0 + 1, 5, stl[5])
        c.px(ix0 + 1, 10, stl[5])
    # Heavy iron hoist rings at top-left & top-right corners
    c.frame(6, 5, 8, 7, stl[5])
    c.frame(39, 5, 41, 7, stl[4])

    # --- Front Elevation (x=4..43, y=14..26) ---
    c.rect(4, 14, 43, 26, wod[3])
    # Horizontal plank seams on front wall
    c.hline(4, 43, 14, ced[4])
    c.hline(4, 43, 20, ced[4])
    c.hline(4, 43, 23, dkw[2])
    c.hline(4, 43, 26, dkw[1])

    # Upper barred breathing slits (Left: x=8..19, Right: x=28..39, y=15..19)
    for wx0, wx1 in ((8, 19), (28, 39)):
        c.rect(wx0, 15, wx1, 19, ink[0])
        c.hline(wx0, wx1, 19, ced[4])  # sunlit lower wooden sill
        # Vertical iron prison bars every 3px
        for bx in range(wx0 + 2, wx1, 3):
            c.vline(bx, 15, 18, stl[4])
            c.px(bx, 16, ibu[6])
    # Glowing golden beast eyes peering out from left dark slit!
    c.px(12, 17, yel[5])
    c.px(13, 17, ora[3])
    c.px(16, 17, yel[5])
    c.px(17, 17, ora[3])

    # Iron corner straps, vertical center locking bar (x=22..25), and heavy brass padlock
    for vx0, vx1 in ((4, 6), (22, 25), (41, 43)):
        c.rect(vx0, 13, vx1, 26, kur[1])
        c.vline(vx0 + 1, 14, 25, stl[3])
        for ry in (15, 19, 25):
            c.px(vx0 + 1, ry, stl[5])  # iron rivets
    # Heavy brass padlock hanging on center hasp (x=23..25, y=19..22)
    c.px(24, 19, stl[5])
    c.rect(23, 20, 25, 22, yel[3])
    c.px(23, 20, yel[5])
    c.px(24, 21, dkw[1])  # keyhole

    # Ministry Beast Hazard Stencils on lower wooden panels (y=21..25)
    # Left panel: Crimson & cream hazard placard (x=9..18, y=21..25)
    c.rect(9, 21, 18, 25, cre[5])
    c.frame(9, 21, 18, 25, red[2])
    c.line(11, 22, 13, 24, red[3])
    c.line(15, 22, 17, 24, red[3])
    c.px(14, 23, yel[4])
    # Right panel: Painted orange/red claw-mark stencil & shipping stripes (x=29..38, y=21..25)
    for cx_s in (30, 33, 36):
        c.line(cx_s, 21, cx_s + 1, 24, red[3])
        c.px(cx_s, 22, ora[4])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-cr-unicorn-sh (3x2 = 48x32, Class A)
# Moss-rimmed natural forest spring basin shimmering with luminous silver-cyan water.
# ---------------------------------------------------------------------------
def make_unicorn_sh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    flg = R["flagstone"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground shadow under natural boulder perimeter
    c.ellipse(24.5, 20.5, 21.5, 9.5, asp[0])

    # Outer mossy boulder ring base (cx=24.0, cy=17.5, rx=21.0, ry=10.5)
    boulders = [
        # Rear elevated spring-head boulders (y=3..13)
        (15.0, 8.5, 6.5, 4.5),
        (24.0, 7.0, 7.2, 4.5),
        (33.0, 8.5, 6.5, 4.5),
        # Side boulders
        (7.5, 14.0, 5.5, 4.8),
        (40.5, 14.5, 5.5, 4.8),
        (6.5, 20.0, 5.2, 4.5),
        (41.0, 20.5, 5.2, 4.5),
        # Front 3/4 rim boulders (y=20..28)
        (13.0, 23.5, 6.5, 4.5),
        (24.0, 24.5, 7.5, 4.2),
        (35.0, 23.5, 6.5, 4.5),
    ]

    # First pass: dark stone contour of all boulders
    for bx, by, brx, bry in boulders:
        c.ellipse(bx, by, brx + 0.8, bry + 0.8, stn[0])

    # Second pass: sculpted 3/4 stone & plush moss cushions on each boulder
    for bx, by, brx, bry in boulders:
        x_min, x_max = max(0, int(bx - brx - 1)), min(47, int(bx + brx + 1))
        y_min, y_max = max(0, int(by - bry - 1)), min(31, int(by + bry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - bx) / brx
                dy = (y - by) / bry
                if dx * dx + dy * dy <= 1.0:
                    # Top plane of boulder gets moss cushion or sunlit granite
                    mossy = ((int(bx) + x * 2 + y * 3) % 7) < 4 and dy < 0.25
                    if dy < -0.25:
                        col = mos[4] if mossy else stn[5]
                        if dx < -0.2:
                            col = mos[5] if mossy else con[6]
                    elif dy < 0.3:
                        col = mos[3] if mossy else stn[4]
                        if dx > 0.35:
                            col = mos[2] if mossy else stn[3]
                    else:
                        # Front vertical elevation of boulder
                        col = stn[2] if dx < 0.2 else flg[1]
                    c.px(x, y, col)

    # Luminous Silver-Cyan Spring Water Basin (cx=24.0, cy=16.5, rx=16.2, ry=6.0)
    for y in range(10, 23):
        for x in range(7, 41):
            dx = (x - 24.0) / 16.2
            dy = (y - 16.5) / 6.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if dy < -0.62:
                    # Submerged stone rim shadow under rear rock overhang
                    c.px(x, y, gls[2])
                elif d2 > 0.78:
                    # Shallow silver-teal edge
                    c.px(x, y, tel[3] if dy < 0 else gls[4])
                elif d2 > 0.42:
                    c.px(x, y, gls[5] if (x + y) % 3 != 0 else tel[4])
                else:
                    # Radiant silver-cyan magical spring core
                    c.px(x, y, gls[6] if (x + y) % 2 == 0 else cwh[4])

    # Trickling silver spring cascade from rear central rock cleft (x=22..25, y=5..12)
    c.rect(22, 5, 25, 11, gls[4])
    c.vline(23, 5, 12, cwh[5])
    c.vline(24, 6, 12, whi[6])
    # Concentric silver splash ripples & magical star-glints on water surface
    for rx_r, ry_r, rc in ((4.5, 1.6, whi[6]), (8.5, 2.8, cwh[5]), (12.5, 4.0, gls[6])):
        for ang in range(0, 360, 18):
            if 40 < ang < 140 or 210 < ang < 330:
                rad = math.radians(ang)
                px_x = int(round(23.8 + rx_r * math.cos(rad)))
                px_y = int(round(14.8 + ry_r * math.sin(rad)))
                if 9 <= px_x <= 39 and 11 <= px_y <= 21:
                    c.px(px_x, px_y, rc)

    # Crisp 4-point silver unicorn-light sparkles on water
    for sx, sy in [(14, 16), (31, 15), (26, 19)]:
        c.px(sx, sy, whi[6])
        c.px(sx - 1, sy, cwh[5])
        c.px(sx + 1, sy, cwh[5])
        c.px(sx, sy - 1, cwh[5])
        c.px(sx, sy + 1, cwh[5])

    # Tiny luminous white moon-blossoms & emerald fern tufts tucked into mossy stones
    for fx, fy in [(9, 11), (10, 24), (37, 11), (38, 23), (19, 6)]:
        c.px(fx, fy, whi[6])
        c.px(fx + 1, fy, grn[4])
        c.px(fx, fy + 1, fol[3])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-cr-niffler-br (2x2 = 32x32, Class A)
# Mossy earthen burrow mound beneath tree roots glinting with pilfered gold coins.
# ---------------------------------------------------------------------------
def make_niffler_br() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    soi = R["soil"]
    ear = R["earth"]
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    mos = R["moss"]
    fol = R["foliage"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    red = R["red"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Soft ground shadow
    c.ellipse(16.5, 23.0, 14.2, 6.8, asp[0])

    # 3/4 Rounded Earthen & Mossy Knoll Mound (cx=15.5, y=4..27)
    for y in range(4, 28):
        # Tapered dome width wider toward base
        t = (y - 4) / 23.0
        hw = 6.5 + 7.5 * math.sin(min(1.0, t * 1.15) * (math.pi / 2))
        x0 = max(2, int(round(15.5 - hw)))
        x1 = min(29, int(round(15.5 + hw)))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 4 or (y == 27 and abs(x - 15.5) > 9):
                c.px(x, y, soi[0] if y >= 11 else fol[1])
                continue
            # Upper mossy forest cap (y=5..13) vs lower earthen embankment (y=14..27)
            moss_edge = 12 + int(2 * math.sin(x * 0.7))
            if y <= moss_edge:
                if x < 15 and y < 10:
                    col = mos[4] if (x + y) % 2 == 0 else fol[4]
                else:
                    col = mos[3] if (x + y) % 3 != 0 else fol[2]
            else:
                if x < 13:
                    col = soi[4] if (x + y) % 3 == 0 else ear[2]
                elif x < 21:
                    col = soi[3]
                else:
                    col = soi[2] if (x + y) % 2 == 0 else soi[1]
            c.px(x, y, col)

    # Gnarled Ancient Tree Roots crowning & arching over the burrow mouth!
    root_strokes = [
        # Thick upper root crown & arch brow
        (11, 4, 7, 11, wod[4]), (12, 4, 8, 11, ced[4]), (7, 11, 4, 18, wod[3]),
        (15, 3, 15, 9, ced[4]), (16, 3, 18, 9, wod[3]),
        (19, 4, 24, 12, wod[3]), (20, 5, 26, 15, dkw[3]), (24, 12, 27, 20, wod[2]),
        # Overhanging root brow framing tunnel arch (y=10..14)
        (9, 12, 15, 10, ced[5]), (15, 10, 21, 13, ced[4]),
        (9, 13, 15, 11, wod[4]), (15, 11, 21, 14, wod[3]),
        (8, 14, 6, 21, wod[3]), (22, 14, 24, 21, dkw[3]),
    ]
    for x0, y0, x1, y1, rc in root_strokes:
        c.line(x0, y0, x1, y1, rc)

    # Dark Hollowed Burrow Tunnel Entrance (x=10..20, y=12..21)
    for y in range(12, 22):
        arch_hw = 5.2 * math.sqrt(max(0.0, 1.0 - ((max(12, 18 - y) - 12) / 6.5) ** 2)) if y < 18 else 5.2
        bx0 = int(round(15.0 - arch_hw))
        bx1 = int(round(15.0 + arch_hw))
        for x in range(bx0, bx1 + 1):
            if y <= 13:
                c.px(x, y, dkw[1])
            elif x == bx0 or x == bx1:
                c.px(x, y, soi[0])
            else:
                c.px(x, y, ink[0] if y < 19 else dkw[0])

    # Spilled Earth Apron & Glittering Pilfered Gold Coin Hoard (x=6..26, y=19..29)!
    c.ellipse(15.5, 24.5, 10.5, 4.2, soi[2])
    c.ellipse(15.5, 24.0, 8.8, 3.4, ear[2])

    # Tumbling pile of gold Galleons spilling out of the tunnel mouth
    coin_spots = [
        (14, 19), (16, 19), (12, 20), (15, 20), (18, 20),
        (11, 21), (13, 21), (16, 21), (19, 21),
        (10, 22), (12, 22), (14, 22), (17, 22), (20, 22),
        (11, 23), (13, 23), (15, 23), (18, 23), (21, 23),
        (9, 24), (12, 24), (16, 24), (19, 24), (23, 24),
        (13, 25), (15, 25), (17, 25), (21, 25),
        (10, 26), (14, 26), (19, 26), (24, 26),
        (7, 25), (17, 27), (22, 27),
    ]
    for idx, (cx_c, cy_c) in enumerate(coin_spots):
        c.px(cx_c, cy_c, yel[4] if idx % 2 == 0 else yel[5])
        c.px(cx_c + 1, cy_c, ora[3] if idx % 3 == 0 else yel[3])
        if cy_c < 27:
            c.px(cx_c, cy_c + 1, yel[1])  # coin thickness rim

    # Tipped golden goblet at left of hoard (x=7..10, y=22..24)
    c.line(7, 23, 9, 22, yel[5])
    c.line(7, 24, 9, 23, ora[3])
    c.px(10, 22, dkw[1])  # dark inside of tipped cup

    # Silver pocket-watch chain & crimson ruby + teal gem accents!
    c.line(18, 21, 22, 23, cwh[5])
    c.px(23, 23, whi[6])
    c.px(15, 22, red[4])   # gleaming stolen ruby
    c.px(15, 21, cre[6])   # specular glint
    c.px(19, 24, tel[5])   # turquoise gem
    c.px(12, 20, cre[6])   # gold sparkle

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-cr-hay-stack (2x2 = 32x32, Class A)
# Tall stacked golden hay mound with a wooden pitchfork leaning against it.
# ---------------------------------------------------------------------------
def make_hay_stack() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    strw = R["straw"]
    yel = R["yellow"]
    ora = R["orange"]
    cre = R["cream"]
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    stl = R["steel"]
    ibu = R["ibushi"]
    asp = R["asphalt"]

    # Ground contact shadow & scattered loose straw base
    c.ellipse(15.5, 26.5, 13.0, 4.0, asp[0])

    # Plump Conical/Domed Golden Haystack (cx=14.0, y=4..28)
    for y in range(4, 28):
        t = (y - 4) / 23.0
        # Classic bell-dome haystack profile: narrow topknot -> plump shoulder -> tucked base
        if t < 0.12:
            hw = 1.8 + t * 22.0
        elif t < 0.78:
            hw = 4.4 + 8.2 * math.sin(((t - 0.12) / 0.66) * (math.pi * 0.52))
        else:
            hw = 12.6 - (t - 0.78) * 5.0
        x0 = max(2, int(round(14.0 - hw)))
        x1 = min(26, int(round(14.0 + hw)))

        for x in range(x0, x1 + 1):
            # Warm dark straw/ochre contour (never pure black!)
            if x == x0 or x == x1 or y == 4:
                c.px(x, y, strw[0] if x >= 14 else strw[1])
                continue
            if y == 27:
                c.px(x, y, strw[0] if (x % 2 == 0) else strw[2])
                continue

            # Top-left sunlight + radial straw thatch strand texture
            nx = (x - 14.0) / max(hw, 1.0)
            strand = (x * 3 + y * 2) % 6
            # 3 overlapping thatch skirt tiers at y=13, y=19, y=24
            is_tier_shadow = (y in (13, 19) and (x % 3 != 0))
            if is_tier_shadow:
                col = strw[1] if nx > 0 else strw[2]
            elif y < 13:
                # Sunlit upper dome crown
                if nx < -0.15:
                    col = cre[5] if strand == 0 else (yel[5] if strand < 3 else strw[5])
                elif nx < 0.35:
                    col = yel[4] if strand < 3 else strw[4]
                else:
                    col = ora[4] if strand == 0 else strw[3]
            else:
                # Lower layered straw flanks
                if nx < -0.2:
                    col = yel[4] if strand < 2 else strw[4]
                elif nx < 0.3:
                    col = strw[4] if strand == 0 else (yel[3] if strand < 3 else strw[3])
                else:
                    col = ora[3] if strand == 1 else (strw[2] if strand < 4 else strw[1])
            c.px(x, y, col)

    # Shaggy protruding golden wisps around haystack hem & loose ground stalks
    wisps = [
        (13, 3, yel[5]), (14, 3, strw[4]),
        (2, 23, strw[4]), (1, 24, yel[4]), (3, 27, yel[4]), (6, 28, strw[4]),
        (9, 28, yel[4]), (12, 28, strw[5]), (16, 28, strw[3]), (27, 26, strw[3]),
        (4, 29, yel[4]), (5, 29, strw[4]), (10, 29, strw[4]), (28, 28, yel[3]),
    ]
    for wx, wy, wc in wisps:
        c.px(wx, wy, wc)

    # --- Leaning Wooden-Handled 3-Tine Iron Pitchfork (x=19..28, y=5..29) ---
    # D-grip top handle at (25..28, 5..8)
    c.hline(25, 28, 5, dkw[2])
    c.px(25, 6, ced[4])
    c.px(28, 6, wod[3])
    c.hline(25, 27, 7, ced[5])
    # Diagonal ash-wood handle shaft from (26, 7) down to fork collar (22, 20)
    c.line(26, 8, 22, 20, ced[5])
    c.line(27, 8, 23, 20, wod[2])
    # Iron socket ferrule & curved fork shoulder bar (x=19..25, y=20..22)
    c.rect(21, 20, 23, 21, stl[2])
    c.hline(19, 25, 21, stl[1])
    c.hline(19, 25, 22, ibu[6])
    # 3 Curved gleaming steel tines reaching down to y=28!
    for tx in (19, 22, 25):
        c.line(tx, 23, tx - 1, 28, ibu[6] if tx < 25 else stl[4])
        c.vline(tx, 23, 26, stl[2])
        c.px(tx - 1, 29, stl[3])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-cr-claw-dc (2x2 = 32x32, Class C, decal=True)
# Walkable mud decal stamped with giant talons and hoof prints.
# ---------------------------------------------------------------------------
def make_claw_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    soi = R["soil"]
    ear = R["earth"]
    dkw = R["darkwood"]
    stn = R["stone"]
    strw = R["straw"]

    # Organic walkable mud trail patches (strictly flat Class C decal, generous transparent margins)
    mud_lobes = [
        (10.5, 10.5, 7.2, 5.5),
        (16.0, 15.5, 6.5, 5.0),
        (21.5, 21.0, 7.2, 5.5),
        (21.5, 9.0, 4.8, 3.6),
        (9.5, 22.0, 4.8, 3.6),
    ]
    for mx, my, mrx, mry in mud_lobes:
        for y in range(2, 30):
            for x in range(2, 30):
                dx = (x - mx) / mrx
                dy = (y - my) / mry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Feathered damp-earth edge transitioning into soft mud interior
                    if d2 > 0.74:
                        if (x * 3 + y * 5) % 4 != 0:
                            c.px(x, y, ear[2] if (x + y) % 2 == 0 else soi[3])
                    else:
                        c.px(x, y, soi[3] if (x * 2 + y) % 3 != 0 else ear[1])

    # Tiny mud splatter droplets, pebbles & 2 stray fallen straw bits
    for sx, sy, sc in [
        (3, 8, soi[3]), (16, 4, ear[2]), (28, 12, soi[2]), (4, 18, ear[2]),
        (28, 25, soi[3]), (15, 28, ear[2]),
        (15, 11, stn[4]), (17, 19, stn[3]),  # tiny pebbles
        (13, 16, strw[4]), (14, 16, strw[5]), (18, 13, strw[4]),  # stray straw wisps
    ]:
        c.px(sx, sy, sc)

    # Helper: stamp a deep 3-toed Giant Beast Talon Print into the mud
    # Deep dark recessed trench + sunlit lower-right displaced mud ridge!
    def stamp_talon(cx_t: int, cy_t: int) -> None:
        # Central palm pad depression
        c.rect(cx_t - 1, cy_t, cx_t + 1, cy_t + 1, soi[1])
        c.px(cx_t, cy_t, dkw[1])
        c.hline(cx_t - 1, cx_t + 2, cy_t + 2, ear[4])  # sunlit bottom mud ridge
        # Left forward toe + sharp claw tip pointing up-left
        c.line(cx_t - 1, cy_t, cx_t - 4, cy_t - 3, dkw[1])
        c.px(cx_t - 5, cy_t - 4, soi[0])
        c.line(cx_t - 1, cy_t + 1, cx_t - 3, cy_t - 1, ear[4])
        # Middle forward toe + long claw groove pointing up-right/up
        c.line(cx_t, cy_t - 1, cx_t, cy_t - 5, dkw[0])
        c.px(cx_t + 1, cy_t - 5, soi[1])
        c.vline(cx_t + 1, cy_t - 4, cy_t - 1, ear[5])  # crisp sunlit right mud lip
        # Right forward toe + sharp claw tip pointing right-up
        c.line(cx_t + 1, cy_t, cx_t + 5, cy_t - 2, dkw[1])
        c.px(cx_t + 5, cy_t - 3, soi[0])
        c.line(cx_t + 2, cy_t + 1, cx_t + 5, cy_t - 1, ear[4])
        # Rear hallux talon spur mark
        c.line(cx_t, cy_t + 2, cx_t - 1, cy_t + 4, dkw[1])
        c.px(cx_t, cy_t + 4, ear[4])

    stamp_talon(10, 11)
    stamp_talon(21, 21)

    # Helper: stamp a crisp U-shaped Equine / Unicorn Hoof Print
    def stamp_hoof(hx: int, hy: int) -> None:
        # Recessed dark U-crescent hoof wall
        for ox, oy in [(-2, 1), (-2, 0), (-1, -1), (0, -1), (1, -1), (2, 0), (2, 1)]:
            c.px(hx + ox, hy + oy, dkw[1] if oy <= 0 else soi[0])
        # Raised frog center & sunlit lower mud rim
        c.px(hx, hy, soi[3])
        c.px(hx - 1, hy + 1, ear[4])
        c.px(hx + 1, hy + 1, ear[4])
        c.hline(hx - 2, hx + 2, hy + 2, ear[5])

    stamp_hoof(21, 9)
    stamp_hoof(9, 22)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-cr-hippo-nest", 3, 2, "Class A", make_hippo_nest),
    ("wz-w03-cr-paddock-fn", 4, 2, "Class A", make_paddock_fn),
    ("wz-w03-cr-paddock-gt", 3, 2, "Class A", make_paddock_gt),
    ("wz-w03-cr-meat-trough", 3, 2, "Class A", make_meat_trough),
    ("wz-w03-cr-saddle-rk", 2, 2, "Class A", make_saddle_rk),
    ("wz-w03-cr-crate-beast", 3, 2, "Class A", make_crate_beast),
    ("wz-w03-cr-unicorn-sh", 3, 2, "Class A", make_unicorn_sh),
    ("wz-w03-cr-niffler-br", 2, 2, "Class A", make_niffler_br),
    ("wz-w03-cr-hay-stack", 2, 2, "Class A", make_hay_stack),
    ("wz-w03-cr-claw-dc", 2, 2, "Class C (decal)", make_claw_dc),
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
    cell_w, cell_h = 300, 260
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wizarding World W03 - Batch w03_b03 Magical Creatures Paddock, Nests, Trough & Fences (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (176 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
