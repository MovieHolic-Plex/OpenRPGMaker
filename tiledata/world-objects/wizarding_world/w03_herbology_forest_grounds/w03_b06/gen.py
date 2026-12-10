#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W03 batch w03_b06.

Slug: w03_herbology_forest_grounds / Batch: w03_b06
Title: 마법 정원·분수·미로생울타리·해시계 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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

    def px_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def leaf_tuft(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        c_hi: tuple[int, int, int, int],
        c_mid: tuple[int, int, int, int],
        c_sh: tuple[int, int, int, int],
    ) -> None:
        """Paint an organic clustered leaf tuft with top-left light & bottom pocket."""
        self.rect(x, y, x + w - 1, y + h - 1, c_mid)
        self.px(x, y, c_hi)
        if w >= 3:
            self.px(x + 1, y, c_hi)
        if w >= 4 and h >= 2:
            self.px(x + 2, y + 1, c_hi)
        # Organic corner clip on bottom-right & tucked shadow
        self.hline(x + 1, x + w - 1, y + h, c_sh)
        if w >= 3 and h >= 2:
            self.px(x + w - 1, y + h - 1, c_sh)

    def crimson_rose(self, cx: int, cy: int, large: bool = True) -> None:
        """Paint a sculpted multi-pixel crimson climbing rose blossom."""
        red = R["red"]
        mpl = R["maple"]
        pnk = R["pink"]
        if large:
            # 3x3 swirled crimson rose cup
            self.rect(cx - 1, cy - 1, cx + 1, cy + 1, red[2])
            self.px(cx - 1, cy - 1, red[4])
            self.px(cx, cy - 1, pnk[3])
            self.px(cx - 1, cy, red[3])
            self.px(cx, cy, mpl[2])       # deep ruby swirl core
            self.px(cx + 1, cy - 1, red[3])
            self.px(cx + 1, cy, mpl[3])
            self.px(cx, cy + 1, mpl[2])
            self.px(cx + 1, cy + 1, mpl[1])
            self.px(cx - 1, cy + 1, red[2])
        else:
            # 2x2 rosebud
            self.px(cx, cy, red[4])
            self.px(cx + 1, cy, pnk[3])
            self.px(cx, cy + 1, red[2])
            self.px(cx + 1, cy + 1, mpl[1])

    def white_rose(self, cx: int, cy: int, large: bool = True) -> None:
        """Paint a plump multi-pixel white garden rose with warm ivory heart."""
        whi = R["white"]
        cre = R["cream"]
        kin = R["kinari"]
        if large:
            self.rect(cx - 1, cy - 1, cx + 1, cy + 1, whi[4])
            self.px(cx - 1, cy - 1, whi[6])
            self.px(cx, cy - 1, whi[6])
            self.px(cx - 1, cy, whi[5])
            self.px(cx, cy, cre[4])       # warm ivory-gold rose center
            self.px(cx + 1, cy - 1, whi[5])
            self.px(cx + 1, cy, cre[5])
            self.px(cx - 1, cy + 1, kin[3])
            self.px(cx, cy + 1, whi[3])
            self.px(cx + 1, cy + 1, whi[2])
        else:
            self.px(cx, cy, whi[6])
            self.px(cx + 1, cy, cre[5])
            self.px(cx, cy + 1, whi[4])
            self.px(cx + 1, cy + 1, whi[2])

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w03-grd-hedge-w (4x3 = 64x48, Class B)
# Tall dense clipped yew hedge wall dusted with tiny pale flowers and stone curb.
# ---------------------------------------------------------------------------
def make_hedge_wall() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    mos = R["moss"]
    stn = R["stone"]
    con = R["concrete"]
    cre = R["cream"]
    whi = R["white"]
    pnk = R["pink"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Bottom-right opaque contact shadow
    c.rect(4, 45, 62, 46, asp[0])
    c.hline(6, 61, 47, asp[1])

    # Tall clipped yew hedge silhouette (x=2..61, y=2..40)
    c.rect(3, 2, 60, 40, fol[0])
    c.rect(2, 5, 61, 39, fol[0])

    # Organic clipped leaf notches along outer boundary (never a rigid rectangle)
    for nx in (6, 13, 21, 29, 36, 44, 52, 58):
        c.px(nx, 2, None)
        c.px(nx + 1, 2, None)
    for ny in (8, 15, 23, 31, 37):
        c.px(2, ny, None)
        c.px(61, (ny + 3) % 34 + 5, None)

    # 1) 3/4 Clipped Top Plane (y=3..15 -> 13px deep sunlit yew crown, ~31% height)
    c.rect(3, 3, 60, 15, fol[4])
    c.hline(4, 59, 3, fol[3])  # subtle north back-edge bevel
    c.hline(54, 60, 4, fol[3])

    # Clustered leafy tufts across the flat pruned top plane (3~6px clusters)
    top_tufts = [
        (4, 4, 5, 3), (11, 3, 5, 3), (18, 5, 4, 3), (24, 3, 6, 3), (32, 4, 5, 3),
        (39, 3, 5, 3), (46, 5, 5, 3), (53, 4, 5, 3),
        (5, 8, 6, 3), (13, 9, 5, 3), (20, 8, 6, 3), (28, 9, 5, 3), (35, 8, 6, 3),
        (43, 9, 5, 3), (50, 8, 6, 3),
        (4, 12, 5, 3), (11, 12, 6, 3), (19, 12, 5, 3), (26, 12, 6, 3),
        (34, 12, 5, 3), (41, 12, 6, 3), (49, 12, 5, 3), (55, 12, 5, 3),
    ]
    for tx, ty, tw, th in top_tufts:
        c.rect(tx, ty, tx + tw - 1, ty + th - 1, fol[5])
        c.px(tx + 1, ty, fol[6])
        if tw >= 5:
            c.px(tx + 3, ty + 1, fol[6])
        c.px(tx + tw - 1, ty + th - 1, lwn[2])

    # Deep yew leaf dimples between top tufts
    for dx, dy in [
        (10, 6), (17, 4), (23, 7), (31, 6), (38, 7), (45, 4), (52, 7),
        (12, 11), (25, 11), (33, 11), (48, 11),
    ]:
        c.rect(dx, dy, dx + 1, dy + 1, fol[2])
        c.px(dx, dy, grn[1])

    # Sunlit front-top clipped hedge shoulder (y=15..16)
    for sx in range(3, 59, 4):
        c.hline(sx, sx + 2, 15, fol[5])
        c.px(sx + 1, 15, fol[6])
        c.px(sx + 3, 15, fol[3])
        c.hline(sx + 1, sx + 3, 16, fol[1])  # crisp overhang tuft shadow

    # 2) Tall Vertical Front Yew Elevation (y=17..39 -> 23px dense maze wall)
    c.rect(3, 17, 60, 26, fol[2])
    c.rect(3, 27, 60, 34, grn[1])
    c.rect(3, 35, 60, 39, fol[1])
    # Slight right-end vertical shadow falloff
    c.rect(56, 17, 60, 39, fol[1])
    c.vline(60, 16, 39, fol[0])

    # 3 staggered rows of 3D overlapping leaf tufts on front face
    row1_x = [4, 10, 16, 22, 29, 35, 42, 48, 54]
    for idx, fx in enumerate(row1_x):
        fy = 17 + (idx % 2)
        c.leaf_tuft(fx, fy, 5, 4, fol[5], fol[3], fol[0])
        c.px(fx + 2, fy + 1, grn[3])

    row2_x = [3, 9, 15, 21, 27, 34, 40, 47, 53]
    for idx, fx in enumerate(row2_x):
        fy = 23 + ((idx + 1) % 2)
        c.leaf_tuft(fx, fy, 5, 4, fol[4], grn[2], fol[0])
        c.px(fx + 1, fy + 2, mid[3])

    row3_x = [5, 11, 18, 24, 31, 37, 44, 50, 55]
    for idx, fx in enumerate(row3_x):
        fy = 30 + (idx % 2)
        c.leaf_tuft(fx, fy, 4, 4, fol[3], fol[2], fol[0])

    # Lower shaded foliage pockets above stone curb (y=35..39)
    for lx in range(4, 58, 6):
        c.rect(lx, 36, lx + 3, 38, fol[2])
        c.px(lx, 36, grn[2])
        c.hline(lx, lx + 4, 39, fol[0])

    # 3) Tiny pale magical yew blossoms dusted across crown shoulder & upper wall
    blossoms = [
        (7, 13, whi[6], cre[5]), (15, 10, cre[6], yel[4]), (22, 14, pnk[5], whi[6]),
        (30, 8, whi[6], cre[5]), (37, 13, cre[6], pnk[4]), (46, 11, whi[6], yel[4]),
        (54, 14, pnk[5], whi[5]), (9, 19, whi[6], cre[4]), (19, 21, cre[6], pnk[4]),
        (27, 18, whi[5], yel[4]), (34, 22, pnk[5], whi[6]), (43, 19, cre[6], cre[4]),
        (51, 21, whi[6], pnk[4]), (14, 27, cre[5], whi[4]), (39, 27, whi[5], cre[4]),
    ]
    for bx, by, c1, c2 in blossoms:
        c.px(bx, by, c1)
        c.px(bx + 1, by, c2)
        c.px(bx, by + 1, fol[4])

    # 4) Carved Cut-Stone Garden Curb Base (x=1..62, y=40..45)
    c.rect(1, 40, 62, 45, stn[0])
    c.hline(2, 61, 40, stn[2])       # curb back crease against hedge roots
    c.hline(2, 61, 41, stn[5])       # 3/4 stone curb top surface
    c.hline(2, 61, 42, stn[6])       # crisp sunlit front bevel
    c.rect(2, 43, 61, 44, stn[3])    # ashlar cut-stone front face
    c.hline(2, 54, 43, stn[4])

    # Ashlar curb joints & creeping damp moss tufts
    for jx in (13, 25, 38, 50):
        c.vline(jx, 41, 44, con[1])
        c.vline(jx + 1, 41, 44, stn[5])
        c.px(jx - 1, 44, mos[2])
        c.px(jx - 2, 44, mos[3])
    for mx, my, mc in [
        (5, 44, mos[3]), (6, 43, mos[4]), (18, 44, mos[2]), (29, 44, mos[3]),
        (30, 43, mos[4]), (43, 44, mos[2]), (56, 44, mos[3]), (57, 44, mos[2]),
    ]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 2. wz-w03-grd-hedge-ar (3x3 = 48x48, Class B)
# Sculpted green topiary archway framing a cobbled garden entrance.
# ---------------------------------------------------------------------------
def make_hedge_arch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    mos = R["moss"]
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    con = R["concrete"]
    cre = R["cream"]
    whi = R["white"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Ground contact shadow under piers and threshold
    c.rect(3, 45, 16, 46, asp[0])
    c.rect(32, 45, 46, 46, asp[0])
    c.hline(16, 32, 45, asp[1])

    # 1) Walkable Cobbled Garden Entrance Threshold (x=14..33, y=31..44)
    c.rect(14, 31, 33, 44, flg[1])
    cobbles = [
        (15, 32, 4, 2, pav[3]), (20, 32, 4, 2, stn[4]), (25, 32, 4, 2, pav[4]), (30, 32, 3, 2, flg[3]),
        (14, 35, 4, 2, flg[2]), (19, 35, 5, 2, pav[4]), (25, 35, 4, 2, stn[5]), (30, 35, 3, 2, pav[3]),
        (15, 38, 4, 2, pav[3]), (20, 38, 4, 2, flg[4]), (25, 38, 5, 2, pav[4]), (31, 38, 2, 2, flg[3]),
        (15, 41, 5, 3, flg[3]), (21, 41, 5, 3, stn[4]), (27, 41, 5, 3, pav[4]),
    ]
    for cx0, cy0, cw, ch, col in cobbles:
        c.rect(cx0, cy0, cx0 + cw - 1, cy0 + ch - 1, col)
        c.px(cx0, cy0, stn[5] if col in (stn[4], pav[4]) else pav[4])
        c.px(cx0 + cw - 1, cy0 + ch - 1, flg[2])
    # Cast shadow from left hedge pier onto left side of cobbles
    for sy in range(32, 44):
        c.px(15, sy, pav[1])
        c.px(16, sy, pav[2])
    # Tiny moss specks between cobbles
    for mx, my in [(19, 34), (24, 37), (29, 40), (20, 43)]:
        c.px(mx, my, mos[2])

    # 2) Sculpted Yew Topiary Arch Mass (x=2..45, y=4..40) + Finial Crest (x=20..27, y=1..5)
    c.rect(3, 5, 44, 40, fol[0])
    c.rect(2, 8, 45, 39, fol[0])
    # Curved top arch profile clipping corners
    for x in (3, 4, 43, 44):
        c.px(x, 5, None)
    c.px(3, 6, None)
    c.px(44, 6, None)

    # Carve central Gothic-rounded archway opening (x=15..32, y=18..40)
    for y in range(18, 41):
        for x in range(15, 33):
            if y >= 25:
                c.px(x, y, None)
            else:
                dx = (x - 23.5) / 9.0
                dy = (y - 25.0) / 7.2
                if dx * dx + dy * dy <= 1.0:
                    c.px(x, y, None)

    # Redraw cobbled threshold where arch carve overlapped y=31..40
    for y in range(31, 41):
        for x in range(15, 33):
            if c.get_a(x, y) == 0:
                c.px(x, y, flg[1])
    for cx0, cy0, cw, ch, col in cobbles:
        if cy0 < 41:
            c.rect(max(15, cx0), cy0, min(32, cx0 + cw - 1), cy0 + ch - 1, col)
            if cx0 >= 15:
                c.px(cx0, cy0, stn[5] if col in (stn[4], pav[4]) else pav[4])
    for sy in range(31, 41):
        c.px(15, sy, pav[1])
        c.px(16, sy, pav[2])

    # 3/4 Inner Arch Vault Soffit & Inner Left Pier Thickness (3px deep dark yew tunnel reveal!)
    for x in range(15, 33):
        for y in range(18, 26):
            if c.get_a(x, y) == 0 and c.get_a(x, y - 1) == 255:
                # 3px thick dark underside soffit of the topiary arch
                c.px(x, y, fol[0])
                c.px(x, y + 1, mid[0])
                c.px(x, y + 2, fol[1] if x > 22 else fol[0])
                break
    # Inner right reveal of left pier (x=15..16, y=23..39) showing 3/4 pier depth
    for y in range(23, 40):
        c.px(15, y, mid[1])
        c.px(16, y, fol[0])

    # 3) 3/4 Clipped Top Plane of Arch Crown (y=5..13 -> 9px deep sunlit crown!)
    for y in range(6, 14):
        x0 = 4 if y >= 7 else 5
        x1 = 43 if y >= 7 else 42
        c.hline(x0, x1, y, fol[4])
    c.hline(6, 41, 6, fol[3])

    # Top plane leaf clusters
    arch_top_tufts = [
        (5, 7, 5, 3), (11, 6, 5, 3), (18, 6, 5, 3), (25, 6, 5, 3), (32, 6, 5, 3), (38, 7, 5, 3),
        (4, 10, 5, 3), (10, 10, 6, 3), (17, 10, 6, 3), (25, 10, 6, 3), (32, 10, 6, 3), (39, 10, 4, 3),
    ]
    for tx, ty, tw, th in arch_top_tufts:
        c.rect(tx, ty, tx + tw - 1, ty + th - 1, fol[5])
        c.px(tx + 1, ty, fol[6])
        c.px(tx + tw - 1, ty + th - 1, lwn[2])

    # Ornamental sculpted topiary finial crest at apex (x=20..27, y=1..7)
    c.ellipse(23.5, 4.0, 3.8, 3.0, fol[0])
    c.ellipse(23.5, 4.0, 2.8, 2.1, fol[4])
    c.rect(22, 2, 24, 3, fol[5])
    c.px(22, 2, fol[6])
    c.px(23, 1, fol[5])
    c.hline(21, 26, 6, fol[1])  # finial base crease on top plane

    # Sunlit front-top brow across arch crown (y=13..14)
    for sx in range(4, 42, 4):
        c.hline(sx, sx + 2, 13, fol[5])
        c.px(sx + 1, 13, fol[6])
        c.hline(sx + 1, sx + 3, 14, fol[1])

    # 4) Front Elevation of Arch Spandrels & Twin Piers (y=15..39)
    # Fill front elevation base tones where opaque and y >= 15
    for y in range(15, 40):
        for x in range(3, 45):
            if c.get_a(x, y) == 255 and x not in (2, 15, 16, 45):
                # Keep outer 1px contour dark
                if x in (3, 44) and y >= 38:
                    continue
                if y < 25:
                    # Check not overwriting inner soffit
                    if 15 <= x <= 32 and y >= 18 and (y + 1 < 48 and c.get_a(x, y + 1) == 0):
                        continue
                    c.px(x, y, fol[2] if x < 38 else fol[1])
                elif x <= 14 or x >= 33:
                    if (x == 14 or x == 33):
                        c.px(x, y, fol[0])
                    else:
                        c.px(x, y, grn[1] if y < 33 else fol[1])

    # Sculpted leaf clusters on left pier (x=3..13), right pier (x=34..43), and arch spandrels
    pier_tufts = [
        (4, 15, 5, 3, fol[5], fol[3]), (10, 15, 5, 3, fol[5], fol[3]),
        (17, 15, 5, 2, fol[5], fol[3]), (26, 15, 5, 2, fol[4], grn[2]),
        (33, 15, 5, 3, fol[4], fol[3]), (39, 15, 5, 3, fol[4], fol[2]),
        (3, 20, 5, 4, fol[4], fol[3]), (9, 20, 4, 4, fol[4], grn[2]),
        (35, 20, 4, 4, fol[4], grn[2]), (40, 20, 4, 4, fol[3], fol[2]),
        (4, 26, 5, 4, fol[4], grn[2]), (9, 27, 4, 4, fol[3], fol[2]),
        (34, 26, 5, 4, fol[3], grn[2]), (39, 27, 5, 4, fol[3], fol[2]),
        (3, 33, 5, 4, fol[3], fol[2]), (9, 33, 4, 4, grn[2], fol[1]),
        (34, 33, 5, 4, fol[3], fol[2]), (39, 33, 4, 4, grn[2], fol[1]),
    ]
    for tx, ty, tw, th, chi, cmid in pier_tufts:
        c.leaf_tuft(tx, ty, tw, th, chi, cmid, fol[0])

    # Tiny pale garden flowers on arch spandrels & piers
    for bx, by, c1, c2 in [
        (7, 12, whi[6], cre[5]), (15, 11, pnk[5], whi[6]), (31, 11, cre[6], whi[5]),
        (40, 12, whi[6], pnk[4]), (6, 22, cre[6], whi[5]), (37, 22, pnk[5], cre[5]),
        (8, 30, whi[5], cre[4]), (38, 31, cre[6], pnk[4]),
    ]:
        c.px(bx, by, c1)
        c.px(bx + 1, by, c2)

    # 5) Twin Carved Stone Pier Curbs (left x=1..15, right x=32..46, y=40..45)
    for sx0, sx1 in [(1, 15), (32, 46)]:
        c.rect(sx0, 40, sx1, 45, stn[0])
        c.hline(sx0 + 1, sx1 - 1, 41, stn[5])
        c.hline(sx0 + 1, sx1 - 1, 42, stn[6])
        c.rect(sx0 + 1, 43, sx1 - 1, 44, stn[3])
        c.hline(sx0 + 1, sx1 - 3, 43, stn[4])
        mid_x = (sx0 + sx1) // 2
        c.vline(mid_x, 41, 44, con[1])
        c.vline(mid_x + 1, 41, 44, stn[5])
        c.px(mid_x - 1, 44, mos[3])
        c.px(sx0 + 2, 44, mos[2])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w03-grd-topiary (2x3 = 32x48, Class B)
# Manicured emerald bush sculpted into a perched owl sitting on a carved stone plinth.
# ---------------------------------------------------------------------------
def make_owl_topiary() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    mos = R["moss"]
    stn = R["stone"]
    cre = R["cream"]
    yel = R["yellow"]
    ora = R["orange"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(6, 45, 28, 46, asp[0])
    c.hline(8, 27, 47, asp[1])

    # 1) Carved Limestone Plinth (x=4..27, y=31..45)
    # 3/4 Top Stone Platform (x=5..26, y=31..35 -> 5px deep visible top plane!)
    c.rect(5, 31, 26, 36, stn[0])
    c.rect(6, 32, 25, 34, stn[5])
    c.hline(6, 25, 32, stn[4])       # rear bevel
    c.hline(6, 25, 35, stn[6])       # crisp sunlit front lip
    c.hline(6, 25, 36, stn[1])       # 1px overhang shadow

    # Plinth Carved Shaft (x=6..25, y=37..42)
    c.rect(6, 37, 25, 42, stn[0])
    c.rect(7, 37, 21, 42, stn[4])    # sunlit front-left stone
    c.rect(22, 37, 24, 42, stn[2])   # shaded right edge
    # Recessed carved Gothic shield/quatrefoil panel (x=9..20, y=38..41)
    c.frame(9, 38, 20, 41, stn[2])
    c.hline(10, 20, 41, stn[5])      # sunlit bottom inner sill
    c.vline(20, 38, 41, stn[5])
    c.rect(13, 39, 16, 40, cre[5])   # carved central floral boss
    c.px(13, 39, stn[6])

    # Stepped Moulded Stone Footing (x=4..27, y=43..45)
    c.rect(4, 43, 27, 45, stn[0])
    c.hline(5, 26, 43, stn[5])
    c.hline(5, 22, 43, stn[6])
    c.hline(5, 26, 44, stn[3])
    c.hline(22, 26, 44, stn[2])
    # Moss tufts on plinth base
    for mx, my, mc in [(6, 44, mos[3]), (7, 43, mos[4]), (21, 44, mos[2]), (22, 44, mos[3]), (8, 42, mos[2])]:
        c.px(mx, my, mc)

    # 2) Sculpted Leafy Perch Wreath & Owl Talons on Plinth Cap (y=30..34)
    # Contact shadow of owl bush on top of stone platform
    c.rect(9, 33, 23, 34, stn[2])
    # Sculpted boxwood perch ring
    c.ellipse(15.5, 31.5, 6.8, 2.2, fol[0])
    c.ellipse(15.5, 31.2, 5.8, 1.5, fol[2])
    # Two 3-toed emerald talons gripping the front of the perch ring
    for tx in (10, 18):
        c.rect(tx, 31, tx + 3, 33, fol[0])
        c.px(tx, 31, mos[4])
        c.px(tx + 1, 32, mos[5])
        c.px(tx + 2, 31, mos[4])
        c.px(tx + 1, 31, fol[4])

    # 3) Plump Perched Owl Topiary Body & Folded Wings (x=5..26, y=15..31)
    c.ellipse(15.5, 23.0, 9.8, 8.2, fol[0])
    c.ellipse(15.5, 23.0, 8.8, 7.2, fol[2])

    # Left sunlit folded wing (x=5..10, y=16..29)
    c.ellipse(8.0, 22.8, 3.2, 6.5, fol[0])
    c.ellipse(8.2, 22.8, 2.3, 5.6, fol[4])
    for wy in (18, 21, 24, 27):
        c.hline(6, 9, wy, fol[5])
        c.px(6, wy, fol[6])
        c.hline(7, 9, wy + 1, fol[1])

    # Right shaded folded wing (x=21..26, y=16..30)
    c.ellipse(23.2, 23.2, 3.2, 6.8, fol[0])
    c.ellipse(23.0, 23.2, 2.3, 5.8, grn[1])
    for wy in (19, 22, 25, 28):
        c.hline(22, 24, wy, fol[3])
        c.hline(22, 25, wy + 1, fol[0])

    # Rounded emerald owl breast with scalloped V-tuft plumage (x=10..21, y=16..29)
    c.ellipse(15.5, 23.0, 6.0, 6.6, grn[3])
    c.ellipse(14.5, 21.5, 4.5, 4.8, fol[4])
    # Scalloped topiary feather rows across chest
    feather_tufts = [
        (11, 17), (14, 17), (17, 17),
        (10, 20), (13, 20), (16, 20), (19, 20),
        (11, 23), (14, 23), (17, 23),
        (12, 26), (15, 26), (18, 26),
    ]
    for fx, fy in feather_tufts:
        c.hline(fx, fx + 1, fy, fol[5] if fx < 17 else fol[4])
        if fx <= 14:
            c.px(fx, fy, fol[6])
        c.px(fx + 1, fy + 1, fol[1])

    # 4) Sculpted Owl Head, 3/4 Crown, Horned Ear-Tufts & Facial Disc (y=2..16)
    # Main head sphere
    c.ellipse(15.5, 9.5, 8.0, 6.2, fol[0])
    c.ellipse(15.5, 9.5, 7.0, 5.3, fol[3])
    # Visible 3/4 sunlit rounded leafy top of head (y=4..8)
    c.ellipse(15.0, 6.5, 5.6, 2.5, fol[5])
    c.hline(12, 17, 5, fol[6])
    c.px(14, 6, fol[6])

    # Prominent Great-Horned Owl ear tufts (left x=6..10, right x=21..25, y=2..7)
    # Left ear tuft (sunlit)
    c.line(7, 2, 10, 5, fol[0])
    c.line(6, 3, 8, 7, fol[0])
    c.px(7, 3, fol[6])
    c.px(8, 3, fol[5])
    c.px(8, 4, fol[6])
    c.px(9, 5, fol[5])
    c.px(7, 5, fol[4])
    # Right ear tuft
    c.line(24, 2, 21, 5, fol[0])
    c.line(25, 3, 23, 7, fol[0])
    c.px(24, 3, fol[5])
    c.px(23, 3, fol[4])
    c.px(23, 4, fol[5])
    c.px(22, 5, fol[3])
    c.px(24, 5, grn[2])

    # Sculpted concave facial disc & V-shaped emerald brow ridge (y=8..15)
    # Recessed dark leafy eye sockets
    c.rect(9, 9, 13, 13, fol[1])
    c.rect(18, 9, 22, 13, fol[1])
    c.hline(9, 22, 15, fol[0])  # neck shadow crease under chin

    # Dramatic sunlit V-brow sweeping down toward central beak
    c.line(9, 8, 14, 10, fol[6])
    c.line(22, 8, 17, 10, fol[5])
    c.px(15, 10, fol[5])
    c.px(16, 10, fol[4])

    # Gleaming golden-amber topiary berry/brass owl eyes
    for ex in (10, 19):
        c.rect(ex, 10, ex + 2, 12, ora[3])
        c.px(ex, 10, yel[5])
        c.px(ex + 1, 10, yel[4])
        c.px(ex + 1, 11, ink[0])  # dark pupil

    # Hooked sculpted moss-green beak (x=15..16, y=11..14)
    c.rect(15, 11, 16, 13, mos[4])
    c.px(15, 11, mos[5])
    c.px(15, 14, mos[3])
    c.px(16, 14, fol[0])

    return c


# ---------------------------------------------------------------------------
# 4. wz-w03-grd-sundial (2x2 = 32x32, Class A)
# Octagonal limestone pedestal topped with an engraved bronze sundial gnomon.
# ---------------------------------------------------------------------------
def make_sundial() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    cre = R["cream"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    mos = R["moss"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.5, 28.0, 10.5, 2.8, asp[0])

    # 1) Stepped Octagonal Limestone Base (x=5..26, y=23..29)
    c.rect(7, 23, 24, 29, stn[0])
    c.rect(5, 25, 26, 28, stn[0])
    # 3/4 Top octagonal bevel step (y=24..25)
    c.hline(8, 23, 24, stn[5])
    c.hline(6, 19, 25, cre[5])
    c.hline(20, 25, 25, stn[4])
    # Three visible vertical octagonal base facets (y=26..28)
    c.rect(6, 26, 10, 28, stn[5])    # left sunlit facet
    c.rect(11, 26, 20, 28, stn[4])   # center front facet
    c.vline(11, 26, 28, stn[6])      # facet ridge highlight
    c.rect(21, 26, 25, 28, stn[2])   # right shaded facet
    c.hline(8, 23, 29, stn[0])

    # Mossy courtyard tufts at base
    for mx, my, mc in [(6, 28, mos[3]), (7, 27, mos[4]), (11, 28, mos[2]), (23, 28, mos[3]), (24, 28, mos[2])]:
        c.px(mx, my, mc)

    # 2) Octagonal Carved Limestone Pedestal Column (x=9..22, y=13..23)
    c.rect(9, 13, 22, 23, stn[0])
    c.rect(10, 14, 12, 23, cre[5])   # sunlit left facet
    c.rect(13, 14, 18, 23, stn[4])   # front center facet
    c.vline(13, 15, 22, stn[5])
    # Subtle engraved arcane rune/flute groove on front facet
    c.vline(15, 16, 21, stn[2])
    c.vline(16, 16, 21, stn[5])
    c.rect(19, 14, 21, 23, stn[2])   # shaded right facet

    # Flared octagonal capital & overhang shadow under dial table (x=7..24, y=12..14)
    c.hline(7, 24, 13, stn[0])
    c.hline(8, 23, 14, stn[1])       # crisp overhang shadow

    # 3) 3/4 Octagonal Limestone & Bronze Sundial Table (x=4..27, y=3..13 -> 10px top plane!)
    # Outer octagonal marble/limestone table slab
    c.ellipse(15.5, 8.2, 11.5, 4.8, stn[0])
    c.ellipse(15.5, 8.8, 11.2, 4.4, stn[2])  # slab thickness
    c.ellipse(15.5, 7.8, 10.6, 4.0, stn[5])  # sunlit limestone rim top
    # Crisp sunlit front-left rim highlight
    for rx in range(7, 21):
        c.px(rx, 11, cre[6] if rx < 16 else stn[6])
    c.hline(10, 21, 12, stn[3])      # front stone thickness apron

    # Inset Engraved Bronze Dial Plate (cx=15.5, cy=7.7, rx=8.2, ry=3.0)
    c.ellipse(15.5, 7.7, 8.2, 3.0, cha[2])
    c.ellipse(15.5, 7.8, 7.4, 2.5, cha[4])
    # Aged verdigris patina & engraved celestial ring
    c.px(9, 8, mid[3])
    c.px(21, 9, mid[3])
    c.px(11, 6, cha[5])
    c.px(12, 9, cha[5])
    # Golden Roman hour tick marks around perimeter of bronze plate
    for hx, hy in [(9, 7), (11, 6), (14, 5), (17, 5), (20, 6), (22, 7), (21, 9), (18, 10), (13, 10), (10, 9)]:
        c.px(hx, hy, yel[4])

    # Cast shadow of gnomon across the bronze dial toward upper-right (sun from top-left!)
    c.line(16, 8, 22, 7, cha[0])
    c.px(20, 8, cha[1])

    # 4) Raised Triangular Bronze Gnomon Blade (x=13..18, y=1..8)
    # Right-triangle fin anchored from (14,8)..(18,8) rising to gothic apex (14,1)
    c.vline(14, 1, 8, ink[1])        # dark vertical north edge outline
    for gy in range(2, 9):
        span = max(1, (gy - 1) * 4 // 7)
        for gx in range(15, 15 + span):
            c.px(gx, gy, yel[4] if gx == 15 else cha[5])
        c.px(15 + span, gy, cha[1])  # sloped hypotenuse spine
    # Bright golden glint on gnomon tip & pierced star hole
    c.px(14, 2, yel[5])
    c.px(15, 3, yel[5])
    c.px(16, 6, cha[1])              # tiny pierced arcane eyelet

    return c


# ---------------------------------------------------------------------------
# 5. wz-w03-grd-gazebo (4x4 = 64x64, Class A)
# Airy wrought-iron gothic garden pavilion with dark slate cupola roof and stone floor.
# ---------------------------------------------------------------------------
def make_gazebo() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kaw = R["kawara"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    stn = R["stone"]
    pav = R["pavement"]
    cre = R["cream"]
    yel = R["yellow"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(32.5, 58.0, 27.5, 4.5, asp[0])
    c.rect(22, 60, 42, 62, asp[0])

    # 1) Raised Octagonal Cut-Stone Floor Platform (x=5..58, y=42..61)
    # Fill 3/4 octagonal floor interior (y=42..54 -> 13px deep visible floor!)
    for y in range(42, 56):
        # Taper corners for octagonal floor plan
        trim = max(0, (46 - y) * 2) if y < 46 else max(0, (y - 51) * 2)
        x0, x1 = 6 + trim, 57 - trim
        c.hline(x0, x1, y, stn[0])
        if 43 <= y <= 54:
            c.hline(x0 + 1, x1 - 1, y, stn[5] if y < 50 else stn[4])

    # Inlaid octagonal slate ring & central compass-star mosaic on floor (y=44..53)
    c.frame(16, 45, 47, 52, pav[3])
    c.hline(24, 39, 44, pav[3])
    c.hline(24, 39, 53, pav[3])
    # Radial ashlar floor joints
    c.hline(9, 54, 48, stn[3])
    c.vline(31, 43, 54, stn[3])
    c.vline(21, 44, 53, stn[3])
    c.vline(42, 44, 53, stn[3])
    # Compass-star centerpiece (x=27..36, y=46..51)
    c.ellipse(31.5, 48.5, 4.5, 2.3, kaw[3])
    c.ellipse(31.5, 48.5, 2.5, 1.3, cre[5])
    c.px(31, 48, yel[4])
    c.px(32, 48, yel[4])

    # Front 3/4 Octagonal Stone Plinth Wall (y=53..58)
    # Left angled plinth facet (x=6..19, y=52..57)
    for dx in range(14):
        px_x = 6 + dx
        py = 52 + (dx // 4)
        c.px(px_x, py, stn[6])
        c.vline(px_x, py + 1, py + 3, stn[4])
        c.px(px_x, py + 4, stn[0])
    # Right angled plinth facet (x=44..57, y=52..57)
    for dx in range(14):
        px_x = 57 - dx
        py = 52 + (dx // 4)
        c.px(px_x, py, stn[4])
        c.vline(px_x, py + 1, py + 3, stn[2])
        c.px(px_x, py + 4, stn[0])
    # Center front plinth wall & 2 projecting courtyard entrance steps (x=20..43, y=54..61)
    c.rect(20, 54, 43, 59, stn[0])
    c.hline(20, 43, 54, stn[6])
    c.rect(21, 55, 42, 57, stn[3])
    # Projecting Entrance Steps (x=23..40, y=55..61)
    c.rect(23, 55, 40, 61, stn[0])
    c.hline(24, 39, 55, cre[5])      # upper step sunlit tread
    c.hline(24, 39, 56, stn[3])      # upper step riser
    c.hline(24, 39, 57, stn[1])
    c.hline(23, 40, 58, stn[6])      # lower step sunlit tread
    c.hline(23, 40, 59, stn[3])      # lower step riser
    c.hline(23, 40, 60, stn[2])
    # Moss & creeping ivy tufts at plinth corners
    for mx, my, mc in [
        (10, 56, mos[3]), (11, 55, mos[4]), (18, 58, mos[3]), (19, 57, fol[3]),
        (44, 58, mos[2]), (45, 57, mos[3]), (52, 56, mos[2]),
    ]:
        c.px(mx, my, mc)

    # 2) Background Rear Wrought-Iron Columns & Balustrade (y=27..44, drawn behind!)
    for rx in (15, 48):
        c.rect(rx, 27, rx + 1, 43, kur[1])
        c.vline(rx, 28, 42, kur[2])
    # Rear low iron railing along back of stone platform (x=17..47, y=38..43)
    c.hline(17, 47, 38, kur[2])
    c.hline(17, 47, 42, kur[1])
    for bx in range(18, 47, 3):
        c.vline(bx, 39, 42, kur[1])
    # Faint rear glazed transom arches just under rear eaves (y=27..30)
    for gx in range(17, 47):
        if gx % 6 != 0:
            c.px(gx, 28, gls[2])
            c.px(gx, 29, gls[3])

    # 3) Foreground Airy Gothic Wrought-Iron Structure (y=26..55)
    # Waist-high wrought-iron gothic railings in left bay (x=9..19) & right bay (x=44..54)
    for rx0, rx1, is_left in [(9, 19, True), (44, 54, False)]:
        rail_hi = kur[5] if is_left else kur[3]
        c.hline(rx0, rx1, 46, rail_hi)   # top iron handrail
        c.hline(rx0, rx1, 47, kur[1])
        c.hline(rx0, rx1, 53, kur[1])    # bottom rail
        for px_x in range(rx0 + 1, rx1, 2):
            c.vline(px_x, 48, 52, kur[1] if not is_left else kur[2])
            # Tiny gothic lancet cusp at top of picket
            c.px(px_x, 48, kur[3])
            # Cast bar shadow onto pale stone floor behind
            if px_x + 1 < rx1:
                c.px(px_x + 1, 51, stn[3])
                c.px(px_x + 1, 52, stn[3])

    # Upper Pierced Gothic Wrought-Iron & Leaded-Glass Arch Spandrels (y=26..36)
    # Left Bay Glazed Gothic Lancet Transom (x=9..19, y=26..35)
    for y in range(27, 35):
        for x in range(9, 20):
            # Pointed arch opening below y=31 stays open!
            arch_top = 31 + abs(x - 14) // 2
            if y <= arch_top:
                c.px(x, y, gls[5] if (x + y) % 4 != 0 else kur[2])
                if y == 28 and x in (11, 12, 16):
                    c.px(x, y, gls[6])
    for x in range(9, 20):
        ay = 31 + abs(x - 14) // 2
        c.px(x, ay, kur[0])
        c.px(x, ay - 1, kur[3])

    # Right Bay Glazed Gothic Lancet Transom (x=44..54, y=26..35)
    for y in range(27, 35):
        for x in range(44, 55):
            arch_top = 31 + abs(x - 49) // 2
            if y <= arch_top:
                c.px(x, y, gls[3] if (x + y) % 4 != 0 else kur[1])
                if y == 28 and x in (47, 51):
                    c.px(x, y, gls[5])
    for x in range(44, 55):
        ay = 31 + abs(x - 49) // 2
        c.px(x, ay, kur[0])
        c.px(x, ay - 1, kur[2])

    # Center Grand Open Gothic Wrought-Iron Archway (x=23..40, y=26..35)
    for x in range(23, 41):
        dist = abs(x - 31.5)
        ay = 29 + int((dist * dist) / 11.0)
        # Glass fanlight corners in upper spandrels
        for y in range(27, ay):
            c.px(x, y, gls[5] if (x + y) % 3 != 0 else kur[2])
            if y == 27 and x in (25, 37):
                c.px(x, y, cwh[5])
        c.px(x, ay, kur[0])
        c.px(x, ay - 1, kur[4] if x < 32 else kur[2])
    # Delicate wrought-iron scroll curls inside center arch corners
    for cx, sgn in [(24, 1), (39, -1)]:
        c.px(cx, 34, kur[2])
        c.px(cx + sgn, 33, kur[3])
        c.px(cx + sgn, 35, kur[1])

    # Four Foreground Slender Gothic Wrought-Iron Columns (y=26..55)
    col_specs = [
        (6, 53, True),    # outer-left
        (20, 55, True),   # center-left
        (41, 55, False),  # center-right
        (55, 53, False),  # outer-right
    ]
    for cx, y_bot, sunlit in col_specs:
        c.rect(cx, 26, cx + 2, y_bot, kur[0])
        c.vline(cx + 1, 27, y_bot - 1, kur[4] if sunlit else kur[2])
        if sunlit:
            c.vline(cx, 28, y_bot - 2, kur[2])
        # Molded iron capital & base plinth boot
        c.hline(cx - 1, cx + 3, 27, kur[3] if sunlit else kur[2])
        c.rect(cx - 1, y_bot - 2, cx + 3, y_bot, kur[1])
        c.hline(cx - 1, cx + 2, y_bot - 2, stl[4] if sunlit else kur[3])

    # 4) Octagonal Dark-Slate & Glass-Ribbed Cupola Dome Roof (y=1..27 -> 27px tall 3/4 canopy!)
    # Main octagonal mansard/cupola dome (y=12..25)
    for y in range(12, 26):
        t = (y - 12) / 13.0
        # Curved cupola profile widening smoothly from upper lantern (half=10) to eaves (half=29)
        half = int(round(10 + 19 * (t ** 0.78)))
        x0, x1 = 32 - half, 31 + half
        # Left, center, and right octagonal facet boundaries
        rib_l = 32 - int(round(half * 0.42))
        rib_r = 31 + int(round(half * 0.42))
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c.px(x, y, kur[0])
            elif x in (rib_l, rib_r):
                c.px(x, y, kur[1])
                if x == rib_l and x + 1 <= x1:
                    c.px(x + 1, y, kur[4])
            elif x < rib_l:
                # Sunlit left slate facet + arched skylight window
                in_glass = (15 <= y <= 22) and (x0 + 4 <= x <= rib_l - 3)
                if in_glass:
                    c.px(x, y, cwh[5] if (x + y) % 5 == 0 else gls[5])
                else:
                    c.px(x, y, kaw[5] if y % 3 != 0 else kaw[3])
            elif x <= rib_r:
                # Center front slate facet + framed Gothic glass skylight
                in_glass = (15 <= y <= 22) and (rib_l + 3 <= x <= rib_r - 3)
                if in_glass:
                    if x in (31, 32) or y == 18:
                        c.px(x, y, kur[2])  # iron muntin cross
                    elif (x + y) in (43, 44, 48):
                        c.px(x, y, cwh[5])  # diagonal sky reflection glint
                    else:
                        c.px(x, y, gls[5] if x < 32 else gls[4])
                else:
                    c.px(x, y, kaw[4] if y % 3 != 0 else kaw[2])
            else:
                # Shaded right slate facet + shaded glass skylight
                in_glass = (15 <= y <= 22) and (rib_r + 3 <= x <= x1 - 4)
                if in_glass:
                    c.px(x, y, gls[3] if (x + y) % 5 != 0 else gls[4])
                else:
                    c.px(x, y, kaw[2] if y % 3 != 0 else kaw[1])

    # Scalloped Wrought-Iron Eave Cornice & Gothic Valance Cresting (x=3..60, y=24..27)
    c.hline(3, 60, 24, kur[4])
    c.hline(45, 60, 24, kur[2])
    c.hline(3, 60, 25, kur[0])
    for vx in range(4, 60, 3):
        c.px(vx, 26, kur[1])
        c.px(vx + 1, 26, kur[3] if vx < 36 else kur[1])
        c.px(vx, 27, kur[0])

    # Upper Cupola Lantern Tier (x=22..41, y=6..12)
    c.hline(22, 41, 12, kur[0])
    # Glowing clerestory glass band (y=9..11)
    c.rect(23, 9, 40, 11, kur[0])
    for lx in range(24, 40):
        if lx in (27, 31, 32, 36):
            c.vline(lx, 9, 11, kur[1])
        else:
            c.vline(lx, 9, 11, gls[6] if lx < 32 else gls[4])
            c.px(lx, 9, cwh[5] if lx < 31 else gls[5])
    # Mini cupola slate cap (y=6..8)
    c.hline(25, 38, 6, kur[0])
    c.hline(24, 39, 7, kaw[5])
    c.hline(33, 39, 7, kaw[3])
    c.hline(22, 41, 8, kur[3])

    # Ornate Wrought-Iron & Brass Gothic Spire Finial (x=30..33, y=1..6)
    c.vline(31, 1, 5, kur[1])
    c.vline(32, 2, 5, kur[0])
    c.px(31, 1, stl[5])
    # Gilded brass orb at finial waist (y=3..4)
    c.rect(30, 3, 33, 4, yel[3])
    c.px(30, 3, yel[5])
    c.px(31, 3, cre[6])
    c.px(33, 4, kur[0])

    return c


# ---------------------------------------------------------------------------
# 6. wz-w03-grd-rose-arch (3x3 = 48x48, Class A)
# Curved black wrought-iron garden trellis covered in blooming crimson climbing roses.
# ---------------------------------------------------------------------------
def make_rose_arch() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    stn = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    red = R["red"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Ground contact shadows under front & rear trellis footings
    c.rect(4, 39, 15, 46, asp[0])
    c.rect(34, 39, 45, 46, asp[0])
    # Carve outer shadow corners for natural 3/4 diagonal footprint
    c.rect(4, 43, 7, 46, None)
    c.rect(34, 39, 37, 41, None)

    # 1) Four Small Carved Stone Anchor Footings (Rear posts higher Y, Front posts lower Y!)
    # Rear-left footing (x=4..8, y=37..40)
    c.rect(4, 37, 8, 40, stn[0])
    c.hline(5, 7, 38, stn[5])
    c.hline(5, 7, 39, stn[3])
    # Rear-right footing (x=39..43, y=37..40)
    c.rect(39, 37, 43, 40, stn[0])
    c.hline(40, 42, 38, stn[4])
    c.hline(40, 42, 39, stn[2])
    # Front-left footing (x=9..13, y=42..45)
    c.rect(9, 42, 13, 45, stn[0])
    c.hline(10, 12, 43, stn[6])
    c.hline(10, 12, 44, stn[4])
    # Front-right footing (x=34..38, y=42..45)
    c.rect(34, 42, 38, 45, stn[0])
    c.hline(35, 37, 43, stn[5])
    c.hline(35, 37, 44, stn[3])

    # 2) True 3/4 Double-Frame Wrought-Iron Lattice Arch (kuro ramp — NEVER #000000!)
    # Rear Wrought-Iron Arch (x=6..41, peaking at y=4, posts down to y=37)
    c.vline(6, 15, 37, kur[1])
    c.vline(41, 15, 37, kur[1])
    for deg in range(0, 181, 2):
        rad = math.radians(deg)
        rx = int(round(23.5 - 17.5 * math.cos(rad)))
        ry = int(round(15.0 - 11.0 * math.sin(rad)))
        c.px(rx, ry, kur[1])
        c.px(rx, ry + 1, kur[2])

    # Side 3/4 Horizontal Lattice Crossbars connecting Rear Post to Front Post
    for ly in range(17, 39, 4):
        c.line(6, ly, 11, ly + 4, kur[2])     # left trellis rung
        c.line(41, ly, 36, ly + 4, kur[1])    # right trellis rung
    # Intermediate vertical lattice rod on each side panel
    c.vline(8, 16, 40, kur[2])
    c.vline(39, 16, 40, kur[1])

    # 3/4 Top Vault Cross-Purlins connecting Rear Arch to Front Arch (10px deep 3/4 canopy!)
    for deg in (20, 45, 70, 90, 110, 135, 160):
        rad = math.radians(deg)
        bx = int(round(23.5 - 17.5 * math.cos(rad)))
        by = int(round(15.0 - 11.0 * math.sin(rad)))
        fx = int(round(23.5 - 12.5 * math.cos(rad)))
        fy = int(round(19.0 - 10.0 * math.sin(rad)))
        c.line(bx, by, fx, fy, kur[2] if deg <= 110 else kur[1])

    # Front Wrought-Iron Arch (posts at x=11 and x=36 down to y=42, arch peaking at y=9)
    c.vline(10, 19, 42, kur[0])
    c.vline(11, 19, 42, kur[4])  # sunlit front-left iron post
    c.vline(36, 19, 42, kur[2])  # front-right iron post
    c.vline(37, 19, 42, kur[0])
    for deg in range(0, 181, 2):
        rad = math.radians(deg)
        fx = int(round(23.5 - 13.0 * math.cos(rad)))
        fy = int(round(19.0 - 10.0 * math.sin(rad)))
        c.px(fx, fy, kur[0])
        c.px(fx, fy - 1, kur[4] if deg < 110 else kur[2])
        if 40 <= deg <= 105:
            c.px(fx, fy - 2, stl[4])  # crisp iron arch highlight

    # Delicate wrought-iron inner scroll brackets at arch springlines
    for sx, sgn in [(12, 1), (35, -1)]:
        c.px(sx, 21, kur[2])
        c.px(sx + sgn, 20, kur[3])
        c.px(sx + sgn, 22, kur[1])
        c.px(sx, 24, kur[2])

    # 3) Lush Climbing Rose Vines & Leaf Clusters Wrapping the 3/4 Trellis
    vine_clusters = [
        # Left trellis column vines (y=15..41)
        (4, 34, 5, 3), (7, 36, 5, 3), (5, 29, 6, 3), (8, 31, 5, 3),
        (4, 24, 6, 3), (7, 26, 5, 3), (5, 19, 6, 3), (8, 21, 5, 3), (5, 14, 6, 3),
        # Right trellis column vines (y=15..41)
        (37, 35, 5, 3), (35, 37, 5, 3), (37, 30, 6, 3), (35, 32, 5, 3),
        (37, 25, 6, 3), (35, 27, 5, 3), (37, 20, 6, 3), (35, 22, 5, 3), (37, 15, 6, 3),
        # 3/4 Top arched canopy foliage blanket (y=3..16)
        (8, 10, 6, 3), (12, 7, 6, 3), (17, 4, 6, 4), (22, 3, 6, 4),
        (27, 4, 6, 4), (31, 7, 6, 3), (34, 10, 6, 3),
        (10, 13, 5, 3), (15, 9, 6, 3), (21, 7, 6, 3), (27, 9, 6, 3), (33, 13, 5, 3),
    ]
    for vx, vy, vw, vh in vine_clusters:
        hi = fol[6] if (vy < 14 and vx < 32) else fol[5]
        mid_c = fol[4] if vy < 24 else grn[2]
        c.leaf_tuft(vx, vy, vw, vh, hi, mid_c, fol[0])

    # Trailing green rose tendrils hanging 1-2px under the arch vault
    for tx, ty in [(15, 14), (19, 11), (24, 10), (28, 11), (32, 14)]:
        c.px(tx, ty, fol[3])
        c.px(tx, ty + 1, fol[5])

    # 4) Blooming Crimson Climbing Roses & Rosebuds
    large_roses = [
        (7, 35), (10, 29), (6, 23), (9, 17),
        (11, 11), (16, 7), (21, 5), (26, 6), (31, 8), (35, 12),
        (38, 18), (40, 24), (37, 30), (39, 36),
    ]
    for rx, ry in large_roses:
        c.crimson_rose(rx, ry, large=True)

    rose_buds = [
        (5, 31), (11, 24), (7, 14), (14, 11), (19, 9), (24, 4),
        (29, 10), (34, 15), (36, 22), (41, 29), (36, 38),
    ]
    for bx, by in rose_buds:
        c.crimson_rose(bx, by, large=False)

    # Fallen crimson rose petals & moss specks around stone footings
    for px_x, py, col in [
        (7, 41, red[3]), (13, 45, pnk[3]), (14, 44, red[4]),
        (33, 45, red[3]), (40, 41, pnk[3]), (10, 44, mos[3]), (37, 44, mos[2]),
    ]:
        c.px(px_x, py, col)

    return c


# ---------------------------------------------------------------------------
# 7. wz-w03-grd-stone-bn (3x2 = 48x32, Class A)
# Weathered pale-stone curved courtyard bench shaded by small mossy base tufts.
# ---------------------------------------------------------------------------
def make_stone_bench() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    cre = R["cream"]
    pav = R["pavement"]
    flg = R["flagstone"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    def curve_dy(x: int) -> int:
        # Smooth crescent courtyard curve: center (x=23.5) sits back, wings curve forward +4px
        u = (x - 23.5) / 19.5
        return int(round(4.2 * u * u))

    # 1) Curved Ground Contact Shadow
    for x in range(4, 45):
        dy = curve_dy(x)
        c.vline(x, 23 + dy, 25 + dy, asp[0])
    c.hline(6, 43, 29, asp[1])

    # 2) Recessed Shadow Cavity & Three Carved Stone Pedestal Supports (y=15+dy..24+dy)
    for x in range(5, 43):
        dy = curve_dy(x)
        c.vline(x, 15 + dy, 21 + dy, stn[0])
        c.vline(x, 16 + dy, 19 + dy, pav[0])

    # Three carved scrolled stone leg supports (Left x=6..11, Center x=21..26, Right x=36..41)
    supports = [(6, 11, True), (21, 26, True), (36, 41, False)]
    for sx0, sx1, sunlit in supports:
        for x in range(sx0, sx1 + 1):
            dy = curve_dy(x)
            y_top = 15 + dy
            y_bot = 23 + dy
            c.vline(x, y_top, y_bot, stn[0])
            if x == sx0:
                c.vline(x, y_top + 1, y_bot - 1, stn[1])
            elif x == sx1:
                c.vline(x, y_top + 1, y_bot - 1, stn[0])
            elif x == sx0 + 1:
                c.vline(x, y_top + 1, y_bot - 1, stn[5] if sunlit else stn[4])
            elif x == sx1 - 1:
                c.vline(x, y_top + 1, y_bot - 1, stn[2])
            else:
                c.vline(x, y_top + 1, y_bot - 1, stn[4] if sunlit else stn[3])
            # Carved lion-paw / scroll foot flare at bottom of pedestal
            c.px(x, y_bot - 1, stn[5] if (sunlit and x < sx1) else stn[3])

    # 3) Broad 3/4 Curved Pale-Stone Seat Slab (y=5+dy..16+dy -> 9px deep sunlit top plane!)
    for x in range(3, 45):
        dy = curve_dy(x)
        yt = 5 + dy
        yb = 16 + dy
        if x in (3, 44):
            c.vline(x, yt + 1, yb - 1, stn[0])
            continue
        c.px(x, yt, stn[0])                  # rear outer contour
        c.px(x, yt + 1, cre[5] if x < 34 else stn[5])  # low sculpted rear coping rim
        c.px(x, yt + 2, stn[3])              # subtle 1px inner coping step
        # 7px flat 3/4 sunlit weathered limestone seat surface (yt+3 .. yt+8)
        seat_col = stn[5] if x < 33 else stn[4]
        c.vline(x, yt + 3, yt + 8, seat_col)
        if x < 28:
            c.px(x, yt + 4, cre[4])
            c.px(x, yt + 7, stn[6])
        # Crisp 1px front bullnose seat lip (yt+9)
        c.px(x, yt + 9, cre[5] if x < 30 else stn[5])
        # 2px carved ogee front apron (yt+10) + bottom slab outline (yt+11)
        c.px(x, yt + 10, stn[3] if x < 34 else stn[2])
        c.px(x, yt + 11, stn[0])

    # Radial wedge-cut ashlar stone joints across curved seat top + weather fissures
    for jx, tilt in [(12, -1), (19, 0), (28, 0), (35, 1)]:
        dy = curve_dy(jx)
        for step in range(2, 11):
            sx = jx + (step * tilt) // 5
            c.px(sx, 5 + dy + step, stn[2])
            if sx + 1 < 43:
                c.px(sx + 1, 5 + dy + step, stn[6] if jx < 30 else stn[5])

    # Weathered pitting & pale lichen/moss flecks on stone seat
    for wx, wy, wc in [
        (9, 13, stn[4]), (15, 10, cre[5]), (16, 11, flg[3]), (24, 9, cre[5]),
        (25, 11, stn[4]), (31, 10, flg[3]), (38, 13, mos[3]), (39, 14, mos[2]),
    ]:
        c.px(wx, wy, wc)

    # Carved Scrolled Stone Armrests at Left End (x=3..6) & Right End (x=41..44)
    for ax0, sunlit in [(3, True), (41, False)]:
        dy = curve_dy(ax0 + 1)
        c.rect(ax0, 8 + dy, ax0 + 3, 16 + dy, stn[0])
        c.rect(ax0 + 1, 9 + dy, ax0 + 2, 15 + dy, stn[5] if sunlit else stn[3])
        c.px(ax0 + 1, 9 + dy, cre[5] if sunlit else stn[5])
        c.px(ax0 + 2, 13 + dy, stn[2])  # carved scroll spiral eye

    # 4) Small Mossy Base Tufts Shading the Pedestal Feet
    moss_tufts = [
        (5, 25, 4, 3), (10, 24, 3, 2), (19, 21, 3, 3),
        (25, 22, 4, 2), (35, 25, 3, 2), (40, 26, 4, 2),
    ]
    for mx, my, mw, mh in moss_tufts:
        c.rect(mx, my, mx + mw - 1, my + mh - 1, mos[2])
        c.px(mx, my, mos[4])
        if mw >= 3:
            c.px(mx + 1, my, fol[4])
            c.px(mx + mw - 1, my + mh - 1, mos[1])

    return c


# ---------------------------------------------------------------------------
# 8. wz-w03-grd-birdbath (2x2 = 32x32, Class A)
# Carved limestone pedestal basin filled with clear blue rainwater.
# ---------------------------------------------------------------------------
def make_birdbath() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    cre = R["cream"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(17.0, 27.8, 9.5, 2.5, asp[0])

    # 1) Molded Limestone Plinth Base (x=8..23, y=23..28)
    c.rect(8, 23, 23, 28, stn[0])
    c.hline(9, 22, 23, stn[5])
    c.hline(9, 18, 24, cre[5])
    c.hline(19, 22, 24, stn[4])
    c.rect(9, 25, 18, 27, stn[4])
    c.rect(19, 25, 22, 27, stn[2])
    c.vline(10, 25, 27, stn[5])

    # Small mossy tufts hugging base
    for mx, my, mc in [(7, 27, mos[3]), (8, 26, mos[4]), (9, 27, fol[3]), (22, 27, mos[2]), (23, 27, mos[3])]:
        c.px(mx, my, mc)

    # 2) Turned Baluster Limestone Pedestal Stem (x=11..20, y=14..23)
    stem_profile = [
        (14, 12, 19),
        (15, 12, 19),
        (16, 13, 18),  # narrow upper neck
        (17, 12, 19),
        (18, 11, 20),  # swelled vase belly
        (19, 11, 20),
        (20, 11, 20),
        (21, 12, 19),
        (22, 12, 19),  # base collar
    ]
    for sy, x0, x1 in stem_profile:
        c.hline(x0, x1, sy, stn[0])
        for sx in range(x0 + 1, x1):
            if sy <= 15:
                c.px(sx, sy, stn[1])  # deep bowl overhang shadow
            elif sx <= x0 + 2:
                c.px(sx, sy, cre[5] if sx == x0 + 1 else stn[5])
            elif sx >= x1 - 2:
                c.px(sx, sy, stn[2])
            else:
                c.px(sx, sy, stn[4])

    # 3) Wide Carved Scalloped Limestone Basin (x=4..27, y=3..14 -> 12px 3/4 elliptical top!)
    # Fluted underside bowl belly (y=9..14)
    c.ellipse(15.5, 9.6, 10.2, 4.6, stn[0])
    c.ellipse(15.5, 9.4, 9.2, 4.0, stn[3])
    # Carved vertical scallop flutes along underside of basin
    for fx in (8, 11, 14, 17, 20, 23):
        c.vline(fx, 11, 13, stn[2] if fx > 16 else stn[4])
        if fx <= 17:
            c.px(fx - 1, 12, stn[5])

    # Broad 3/4 Basin Rim (cx=15.5, cy=7.8, rx=11.5, ry=4.6)
    c.ellipse(15.5, 7.8, 11.5, 4.6, stn[0])
    c.ellipse(15.5, 7.8, 10.5, 3.8, stn[5])
    # Sunlit upper-left & front scalloped stone lip highlights
    for rx in range(6, 22):
        if rx % 3 != 0:
            c.px(rx, 11, cre[5] if rx < 16 else stn[6])
    for rx in range(8, 20):
        c.px(rx, 4, cre[5] if rx < 15 else stn[5])

    # 4) Clear Blue Rainwater Pool (cx=15.5, cy=7.8, rx=8.6, ry=2.8)
    c.ellipse(15.5, 7.8, 8.6, 2.8, tel[2])
    c.ellipse(15.5, 8.1, 8.0, 2.3, gls[4])
    c.ellipse(15.5, 8.3, 6.8, 1.8, gls[5])
    # Subtle blue depth & crisp concentric rainwater ripple + sky glint
    c.hline(11, 20, 9, blu[4])
    c.hline(12, 18, 7, gls[6])
    c.px(11, 8, gls[6])
    c.px(19, 8, gls[6])
    c.px(12, 7, cwh[5])
    c.px(13, 7, cwh[5])
    c.px(17, 9, gls[6])

    # Tiny damp moss fleck on right rim
    c.px(23, 9, mos[3])
    c.px(24, 8, mos[4])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w03-grd-flowerbed (3x2 = 48x32, Class B)
# Low cut-stone rectangular garden bed bursting with purple lavender and white roses.
# ---------------------------------------------------------------------------
def make_flowerbed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    cre = R["cream"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    nav = R["navy"]
    pnk = R["pink"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 46, 29, asp[0])
    c.hline(6, 45, 30, asp[1])

    # 1) True 3/4 Rectangular Cut-Stone Planter Border (x=2..45, y=8..28, vertical sides!)
    c.rect(2, 8, 45, 28, stn[0])
    # Rear stone rim
    c.hline(3, 44, 9, stn[4])
    # Left & Right 3/4 stone side coping ledges (x=3..5 and x=42..44)
    c.rect(3, 9, 5, 21, stn[5])
    c.vline(5, 9, 21, stn[6])
    c.rect(42, 9, 44, 21, stn[4])
    c.vline(42, 9, 21, stn[5])

    # Rich dark garden loam inside the bed (x=6..41, y=10..20)
    c.rect(6, 10, 41, 20, sol[0])
    for sx, sy in [(8, 19), (18, 18), (27, 19), (37, 18)]:
        c.rect(sx, sy, sx + 2, sy + 1, sol[1])

    # Front Cut-Stone Border Wall (x=2..45, y=21..28)
    c.hline(3, 44, 21, stn[5])       # 3/4 coping top
    c.hline(3, 38, 22, cre[5])       # crisp sunlit front lip
    c.hline(39, 44, 22, stn[6])
    c.rect(3, 23, 44, 27, stn[3])    # ashlar cut-stone front elevation
    c.hline(3, 38, 23, stn[4])
    c.hline(3, 44, 27, stn[2])

    # Stone block mortar joints & mossy base tufts
    for jx in (13, 24, 35):
        c.vline(jx, 21, 27, con[1])
        c.vline(jx + 1, 21, 27, stn[5])
        c.px(jx - 1, 27, mos[3])
        c.px(jx - 2, 27, mos[2])
    for mx, my, mc in [(5, 27, mos[3]), (6, 26, mos[4]), (18, 27, mos[2]), (30, 27, mos[3]), (41, 27, mos[2])]:
        c.px(mx, my, mc)

    # 2) Lush Botanical Base Cushions: Silvery-Sage Lavender Mounds & Emerald Rose Foliage
    # Lavender sage-green mounds (left-back, center, right-back)
    sage_mounds = [
        (6, 7, 11, 9), (19, 10, 11, 9), (31, 7, 11, 9),
    ]
    for mx, my, mw, mh in sage_mounds:
        c.ellipse(mx + mw / 2.0, my + mh / 2.0, mw / 2.0, mh / 2.0, mid[1])
        c.ellipse(mx + mw / 2.0, my + mh / 2.0 - 0.5, mw / 2.0 - 1.0, mh / 2.0 - 1.0, mid[3])
        for lx in range(mx + 1, mx + mw - 1, 3):
            c.px(lx, my + 2, mid[5])
            c.px(lx + 1, my + 3, mid[4])

    # Glossy emerald rose leaf bushes (left-front, center-back, right-front, spilling slightly over curb!)
    rose_bushes = [
        (5, 13, 13, 9), (16, 5, 14, 8), (30, 13, 13, 9),
    ]
    for bx, by, bw, bh in rose_bushes:
        c.ellipse(bx + bw / 2.0, by + bh / 2.0, bw / 2.0, bh / 2.0, fol[0])
        c.ellipse(bx + bw / 2.0, by + bh / 2.0, bw / 2.0 - 1.0, bh / 2.0 - 1.0, fol[3])
        c.leaf_tuft(bx + 2, by + 1, 4, 3, fol[6], fol[4], fol[1])
        c.leaf_tuft(bx + 7, by + 2, 4, 3, fol[5], grn[3], fol[1])
        c.leaf_tuft(bx + 4, by + 5, 5, 2, fol[5], fol[3], fol[0])

    # Trailing rose leaf sprigs spilling 1-2px over the front stone coping (y=21..23)
    for sx in (9, 14, 33, 38):
        c.px(sx, 21, fol[4])
        c.px(sx + 1, 21, fol[5])
        c.px(sx, 22, fol[2])
        c.px(sx + 1, 22, fol[0])

    # 3) Upright Purple Lavender Flower Spikes (tapered 2x4 / 2x5 violet-periwinkle spikes!)
    lavender_spikes = [
        # Left lavender drift
        (7, 5, 4), (9, 4, 5), (11, 5, 4), (13, 4, 5), (15, 6, 4),
        # Center-front lavender drift
        (20, 10, 5), (22, 9, 5), (24, 8, 5), (26, 9, 5), (28, 10, 4),
        # Right lavender drift
        (32, 5, 4), (34, 4, 5), (36, 3, 5), (38, 5, 4), (40, 6, 4),
    ]
    for lx, ly, lh in lavender_spikes:
        # Stem & deep violet calyx base
        c.px(lx, ly + lh, mid[4])
        c.px(lx, ly + lh - 1, ink[2])
        c.px(lx + 1, ly + lh - 1, pnk[1])
        # Vibrant purple-lavender middle whorls
        for wy in range(ly + 1, ly + lh - 1):
            c.px(lx, wy, nav[4])
            c.px(lx + 1, wy, nav[3] if wy % 2 == 0 else pnk[2])
        # Sunlit pale-lavender tip floret
        c.px(lx, ly, nav[5])
        if lh >= 5:
            c.px(lx + 1, ly + 1, nav[5])

    # 4) Blooming White Roses & Ivory Rosebuds
    for rx, ry in [(8, 16), (13, 18), (19, 7), (24, 6), (28, 8), (33, 17), (38, 16)]:
        c.white_rose(rx, ry, large=True)
    for bx, by in [(6, 19), (15, 14), (21, 10), (31, 14), (40, 19)]:
        c.white_rose(bx, by, large=False)

    return c


# ---------------------------------------------------------------------------
# 10. wz-w03-grd-step-dc (3x1 = 48x16, Class C, decal=true)
# Walkable row of mossy weathered flat limestone garden stepping stones.
# ---------------------------------------------------------------------------
def make_stepping_stones_decal() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    stn = R["stone"]
    flg = R["flagstone"]
    cre = R["cream"]
    mos = R["moss"]
    lwn = R["lawn"]

    # Three staggered flat rounded limestone flagstones + two small garden pebble chips
    stones = [
        (8.5, 8.0, 5.6, 4.0, [(3, 5), (13, 5), (5, 12)]),
        (24.0, 8.6, 6.0, 4.1, [(18, 6), (29, 6), (27, 13)]),
        (39.2, 7.6, 5.6, 4.0, [(34, 4), (44, 10), (36, 11)]),
    ]

    for cx, cy, rx, ry, notches in stones:
        # 1px dark earth/stone contact base shifted +1px south for flat walkable 1px thickness
        c.ellipse(cx, cy + 0.9, rx, ry, flg[0])
        # 1px southern weathered stone edge bevel
        c.ellipse(cx, cy + 0.4, rx - 0.3, ry - 0.2, stn[2])
        # Flat walkable weathered limestone top face (calm contrast)
        c.ellipse(cx, cy - 0.3, rx - 0.5, ry - 0.5, stn[4])
        c.ellipse(cx - 0.6, cy - 0.6, rx - 1.6, ry - 1.3, stn[5])

        # Carve tiny organic hand-split notches so stones aren't geometric ovals
        for nx, ny in notches:
            c.px(nx, ny, flg[1])

        # Gentle northwest sunlit limestone rim & shallow weathered stone grain
        ix, iy = int(round(cx)), int(round(cy))
        c.hline(ix - 2, ix + 1, iy - 3, stn[6])
        c.px(ix - 3, iy - 2, cre[4])
        # Shallow weathered fissure across flat stone surface
        c.px(ix - 1, iy, flg[3])
        c.px(ix, iy, stn[3])
        c.px(ix + 1, iy + 1, flg[4])

    # Two small natural limestone pebble chips between main stepping stones
    for px_x, py in [(15, 10), (31, 5)]:
        c.rect(px_x, py, px_x + 1, py + 1, flg[1])
        c.px(px_x, py, stn[5])
        c.px(px_x + 1, py, stn[4])

    # Creeping emerald moss & tiny clover tufts hugging stone edges (no background turf box!)
    moss_fringes = [
        (3, 9, mos[2]), (4, 10, mos[3]), (5, 10, mos[4]),
        (12, 10, mos[3]), (13, 9, lwn[2]),
        (18, 10, mos[2]), (19, 11, mos[4]), (20, 11, mos[3]),
        (28, 5, mos[3]), (29, 6, mos[2]),
        (34, 9, mos[3]), (35, 10, mos[4]), (43, 5, mos[2]), (44, 6, mos[3]),
    ]
    for mx, my, mc in moss_fringes:
        c.px(mx, my, mc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w03-grd-hedge-w", 4, 3, "Class B", make_hedge_wall),
    ("wz-w03-grd-hedge-ar", 3, 3, "Class B", make_hedge_arch),
    ("wz-w03-grd-topiary", 2, 3, "Class B", make_owl_topiary),
    ("wz-w03-grd-sundial", 2, 2, "Class A", make_sundial),
    ("wz-w03-grd-gazebo", 4, 4, "Class A", make_gazebo),
    ("wz-w03-grd-rose-arch", 3, 3, "Class A", make_rose_arch),
    ("wz-w03-grd-stone-bn", 3, 2, "Class A", make_stone_bench),
    ("wz-w03-grd-birdbath", 2, 2, "Class A", make_birdbath),
    ("wz-w03-grd-flowerbed", 3, 2, "Class B", make_flowerbed),
    ("wz-w03-grd-step-dc", 3, 1, "Class C (decal)", make_stepping_stones_decal),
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
    cell_w, cell_h = 330, 356
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "W03 Wizarding World Herbology, Forest & Grounds - Batch w03_b06 Magical Garden, Maze Hedge & Sundial (4x QA + 1x | fable-city.json)",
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

        # Checkerboard stage sized to 4x sprite (handles up to 4x4 = 256x256 cleanly)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
