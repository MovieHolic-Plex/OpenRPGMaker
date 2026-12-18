#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH04 batch ph04_b01.

Slug: ph04_megalith_ice_age_camp / Batch: ph04_b01
Title: 태고 열석·고인돌·나선 암각화·천문 관측석 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def get_alpha(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        cut: int,
        col: tuple[int, int, int, int],
    ) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        steps: int = 120,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_opaque(
        self,
        col: tuple[int, int, int, int],
        x0: int = 0,
        y0: int = 0,
        x1: int | None = None,
        y1: int | None = None,
    ) -> None:
        """Recolor boundary opaque pixels touching transparency within region."""
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if snap[y, x] == 255:
                    touch_clear = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if not (0 <= nx < self.w and 0 <= ny < self.h) or snap[ny, nx] == 0:
                            touch_clear = True
                            break
                    if touch_clear:
                        self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def add_moss_patch(c: Canvas, cx: int, cy: int, rad: int, seed: int = 0) -> None:
    ms = R["moss"]
    md = R["midori"]
    for dy in range(-rad, rad + 1):
        for dx in range(-rad - 1, rad + 2):
            dist = dx * dx * 0.7 + dy * dy * 1.2
            hval = ((cx + dx) * 17 + (cy + dy) * 31 + seed * 13) % 7
            if dist <= rad * rad + (hval % 2) and c.get_alpha(cx + dx, cy + dy) == 255:
                if dy < 0 and dx <= 0:
                    c.px(cx + dx, cy + dy, md[5] if hval < 3 else ms[4])
                elif dy > 0:
                    c.px(cx + dx, cy + dy, ms[1] if hval < 3 else ms[2])
                else:
                    c.px(cx + dx, cy + dy, ms[3] if hval < 4 else md[4])


def add_pebble(c: Canvas, cx: int, cy: int, rx: int = 2, ry: int = 1) -> None:
    st = R["stone"]
    c.ellipse(cx, cy, rx, ry, st[1])
    c.px(cx - 1, cy, st[3])
    c.px(cx, cy - max(0, ry - 1), st[4])
    c.px(cx + max(0, rx - 1), cy, st[2])


def draw_spiral(
    c: Canvas,
    cx: int,
    cy: int,
    bright: tuple[int, int, int, int],
    mid: tuple[int, int, int, int],
    groove: tuple[int, int, int, int],
    size: int = 4,
) -> None:
    """Crisp Neolithic spiral petroglyph drawn AFTER stone outlining."""
    if size >= 4:
        pts_b = [
            (cx, cy), (cx + 1, cy), (cx + 1, cy - 1), (cx, cy - 2), (cx - 1, cy - 2),
            (cx - 2, cy - 1), (cx - 2, cy), (cx - 2, cy + 1), (cx - 1, cy + 2),
            (cx, cy + 2), (cx + 1, cy + 2), (cx + 2, cy + 1), (cx + 3, cy),
            (cx + 3, cy - 1), (cx + 2, cy - 3), (cx, cy - 3), (cx - 2, cy - 3),
            (cx - 3, cy - 1), (cx - 3, cy + 1),
        ]
        for px_x, px_y in pts_b:
            c.px(px_x, px_y - 1, groove)
        for idx, (px_x, px_y) in enumerate(pts_b):
            c.px(px_x, px_y, bright if idx % 3 != 2 else mid)
    else:
        pts_s = [
            (cx, cy), (cx + 1, cy), (cx + 1, cy - 1), (cx, cy - 2),
            (cx - 1, cy - 1), (cx - 1, cy), (cx - 1, cy + 1), (cx, cy + 2), (cx + 2, cy + 1),
        ]
        for px_x, px_y in pts_s:
            c.px(px_x, px_y - 1, groove)
        for px_x, px_y in pts_s:
            c.px(px_x, px_y, bright)


# ---------------------------------------------------------------------------
# 1. ph-w04-meg-tri (4x4 = 64x64, Class A)
# Monumental prehistoric trilithon archway of two weathered upright megaliths and heavy lintel.
# ---------------------------------------------------------------------------
def make_meg_tri() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ink = R["ink"]
    ms = R["moss"]
    md = R["midori"]
    cr = R["cream"]

    # Ground shadows under left & right orthostats + faint lintel shadow bar
    c.shadow_ellipse(16, 58, 10, 3.5, ink[0])
    c.shadow_ellipse(49, 58, 10, 3.5, ink[0])
    c.hline(24, 40, 59, ink[1])

    # Left upright megalith (x=8..22, y=19..58) & Right upright megalith (x=41..55, y=19..58)
    for px0, px1, side in ((8, 22, 0), (41, 55, 1)):
        for y in range(19, 59):
            notch_l = 1 if (y in (23, 24, 37, 38, 50)) else 0
            notch_r = 1 if (y in (28, 29, 43, 44, 55)) else 0
            lx = px0 + notch_l
            rx = px1 - notch_r
            for x in range(lx, rx + 1):
                rel = (x - lx) / max(1, rx - lx)
                grain = ((x * 13 + y * 29 + side * 7) % 11)
                if y <= 22:
                    # Deep cast shadow directly under heavy overhanging lintel
                    col = kr[1] if rel > 0.3 else kr[2]
                elif rel < 0.22:
                    col = st[4] if grain < 7 else st[5]
                elif rel < 0.68:
                    col = st[3] if grain < 6 else (fl[3] if grain < 9 else st[4])
                elif rel < 0.88:
                    col = st[2] if grain < 7 else fl[2]
                else:
                    col = st[1]
                c.px(x, y, col)

        # Vertical weathered stone fractures on orthostats
        cx_m = (px0 + px1) // 2
        c.vline(cx_m - 2, 26, 39, st[1])
        c.vline(cx_m - 1, 27, 38, st[4])
        c.vline(cx_m + 3, 40, 53, st[1])
        c.hline(px0 + 2, px0 + 7, 35, st[1])
        c.hline(px0 + 2, px0 + 7, 36, st[4])
        c.hline(px1 - 7, px1 - 2, 47, st[1])

        # Base moss creeping up the orthostats
        add_moss_patch(c, px0 + 4, 54, 3, seed=side + 1)
        add_moss_patch(c, px1 - 4, 55, 3, seed=side + 4)

    # Massive overhanging lintel stone across top (x=4..59, y=4..20)
    # 3/4 Top plane: y=4..12 (9px deep top plane!)
    for y in range(4, 13):
        taper = 2 if y == 4 else (1 if y in (5, 12) else 0)
        chip_l = 1 if y in (7, 8) else 0
        chip_r = 1 if y in (9, 10) else 0
        lx = 4 + taper + chip_l
        rx = 59 - taper - chip_r
        for x in range(lx, rx + 1):
            grain = (x * 19 + y * 17) % 13
            if y == 4 or (y == 5 and x < 48):
                col = st[6] if x < 34 else st[5]
            elif y == 12:
                # Crisp 1px front bevel highlight separating top plane from cliff face
                col = st[6] if x < 44 else st[5]
            else:
                col = st[5] if (x < 38 and grain < 8) else (st[4] if grain < 11 else fl[4])
            c.px(x, y, col)

    # Tenon/mortise joint depressions & cup marks on lintel 3/4 top plane
    c.ellipse(15, 8, 3.5, 1.8, st[3])
    c.hline(14, 17, 9, st[5])
    c.ellipse(48, 8, 3.5, 1.8, st[3])
    c.hline(47, 50, 9, st[5])
    c.line(29, 6, 32, 10, st[3])
    c.line(30, 6, 33, 10, st[5])

    # Lintel front vertical face: y=13..20 (8px thick stone beam)
    for y in range(13, 21):
        inset = 1 if y == 20 else 0
        chip_l = 1 if y in (16, 17) else 0
        chip_r = 1 if y in (15, 18) else 0
        lx = 4 + inset + chip_l
        rx = 59 - inset - chip_r
        for x in range(lx, rx + 1):
            grain = (x * 23 + y * 11) % 12
            if y == 13:
                col = fl[3] if x < 46 else st[2]
            elif y >= 19:
                col = st[1] if y == 19 else kr[1]
            else:
                if x < 16:
                    col = st[4] if grain < 7 else st[3]
                elif x < 46:
                    col = st[3] if grain < 7 else (fl[2] if grain < 10 else st[4])
                else:
                    col = st[2] if grain < 8 else st[1]
            c.px(x, y, col)

    # Strata fractures on lintel front face
    c.line(18, 14, 20, 19, st[1])
    c.line(19, 14, 21, 19, st[4])
    c.line(43, 13, 42, 19, st[1])
    c.hline(9, 15, 17, st[1])
    c.hline(47, 54, 16, st[1])

    # Lush moss cushions draped across lintel shoulders
    add_moss_patch(c, 10, 6, 3, seed=2)
    add_moss_patch(c, 22, 11, 2, seed=5)
    add_moss_patch(c, 53, 7, 3, seed=8)
    c.px(21, 13, ms[2])
    c.px(22, 13, md[4])
    c.px(22, 14, ms[1])
    c.px(53, 13, ms[2])

    # Material-colored dark stone outline
    c.outline_opaque(st[0], 0, 0, 63, 58)

    # Packing boulders & grass tufts around pillar bases
    add_pebble(c, 7, 57, 3, 2)
    add_pebble(c, 22, 57, 2, 1)
    add_pebble(c, 41, 57, 2, 1)
    add_pebble(c, 56, 57, 3, 2)
    for tx, ty in ((6, 55), (23, 56), (40, 56), (57, 55)):
        c.px(tx, ty, md[3])
        c.px(tx, ty - 1, md[5])
        c.px(tx + 1, ty, ms[2])

    # Carved solar portal emblem & spirals AFTER outlining
    # Central solar arch glyph on lintel face (cx=31, cy=16)
    c.hline(29, 33, 15, cr[5])
    c.px(28, 16, cr[4])
    c.px(34, 16, cr[4])
    c.px(31, 16, cr[6])
    c.px(31, 14, cr[4])
    c.px(27, 15, st[1])
    c.px(35, 15, st[1])
    draw_spiral(c, 15, 31, cr[4], cr[3], st[1], size=3)
    draw_spiral(c, 48, 31, cr[4], cr[3], st[1], size=3)

    return c


# ---------------------------------------------------------------------------
# 2. ph-w04-meg-dlm (4x3 = 64x48, Class A)
# Massive overhanging capstone boulder balanced on three mossy supporting orthostats.
# ---------------------------------------------------------------------------
def make_meg_dlm() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ink = R["ink"]
    ms = R["moss"]
    md = R["midori"]
    fol = R["foliage"]
    cr = R["cream"]

    # Ground shadow beneath broad dolmen chamber & pillars
    c.shadow_ellipse(32, 42, 24, 4.5, ink[0])

    # Dark recessed chamber interior behind/between the three supporting orthostats
    c.rect(18, 22, 45, 39, kr[0])
    # Recessed back-center orthostat inside the shadow (x=27..36, y=22..38)
    for y in range(22, 39):
        for x in range(27, 37):
            c.px(x, y, kr[2] if (x < 31 and y > 25) else kr[1])
    c.vline(31, 25, 37, kr[0])

    # Left & Right front supporting orthostats (mossy rough boulders)
    for px0, px1, s in ((11, 21, 0), (42, 52, 1)):
        for y in range(21, 43):
            nl = 1 if y in (26, 27, 38, 42) else 0
            nr = 1 if y in (31, 32, 41, 42) else 0
            for x in range(px0 + nl, px1 - nr + 1):
                rel = (x - px0) / max(1, px1 - px0)
                g = (x * 17 + y * 23 + s * 5) % 9
                if y <= 25:
                    col = kr[1] if rel > 0.35 else kr[2]
                elif rel < 0.28:
                    col = st[4] if g < 6 else st[5]
                elif rel < 0.72:
                    col = st[3] if g < 6 else fl[2]
                else:
                    col = st[2] if g < 5 else st[1]
                c.px(x, y, col)
        add_moss_patch(c, px0 + 4, 39, 3, seed=s + 2)
        c.vline((px0 + px1) // 2, 27, 38, st[1])

    # Massive overhanging boulder capstone (x=3..60, y=3..24)
    # 3/4 Top slab plane: y=3..16 (14px deep organic boulder top!)
    top_profile = [
        (16, 47), (11, 52), (8, 56), (6, 58), (5, 59),
        (4, 60), (3, 60), (3, 60), (4, 59), (4, 59),
        (5, 58), (6, 57), (7, 56), (9, 54),
    ]
    for idx, (lx, rx) in enumerate(top_profile):
        y = 3 + idx
        for x in range(lx, rx + 1):
            g = (x * 29 + y * 13) % 13
            if idx <= 1 or x <= lx + 2:
                col = st[6] if x < 42 else st[5]
            elif idx == len(top_profile) - 1:
                col = st[6] if x < 44 else st[5]
            else:
                if x < 34:
                    col = st[5] if g < 7 else (st[4] if g < 11 else cr[4])
                else:
                    col = st[4] if g < 8 else fl[3]
            c.px(x, y, col)

    # Front thick rock face of overhanging capstone: y=17..23
    face_profile = [
        (5, 58), (4, 59), (4, 59), (5, 58), (6, 57), (8, 55), (11, 52),
    ]
    for idx, (lx, rx) in enumerate(face_profile):
        y = 17 + idx
        for x in range(lx, rx + 1):
            g = (x * 19 + y * 31) % 11
            if idx == 0:
                col = fl[3] if x < 42 else st[2]
            elif idx >= 5:
                col = kr[1] if idx == 6 else st[1]
            else:
                if x < 20:
                    col = st[4] if g < 6 else st[3]
                elif x < 44:
                    col = st[3] if g < 6 else (fl[2] if g < 9 else st[2])
                else:
                    col = st[2] if g < 7 else st[1]
            c.px(x, y, col)

    # Carved ritual cup-marks and drainage channels on top of dolmen capstone
    for cx_m, cy_m in ((25, 9), (33, 8), (38, 11), (29, 12)):
        c.px(cx_m, cy_m, st[2])
        c.px(cx_m + 1, cy_m, st[3])
        c.px(cx_m, cy_m + 1, st[6])
    c.line(26, 9, 29, 12, st[3])

    # Thick mossy carpet across top-left and right of capstone + cascading moss fronds
    add_moss_patch(c, 14, 8, 5, seed=1)
    add_moss_patch(c, 21, 7, 4, seed=3)
    add_moss_patch(c, 47, 10, 5, seed=6)
    add_moss_patch(c, 42, 14, 3, seed=9)
    # Cascading moss tendrils over the front edge (y=15..20)
    for mx, mh in ((12, 3), (13, 4), (14, 2), (43, 3), (44, 4), (49, 2)):
        for dy in range(mh):
            c.px(mx, 16 + dy, md[5] if dy == 0 else (ms[3] if dy < mh - 1 else ms[1]))

    # Rock cracks on capstone face
    c.line(23, 17, 25, 22, st[1])
    c.line(24, 17, 26, 21, st[4])
    c.line(39, 18, 37, 22, st[1])

    c.outline_opaque(st[0], 0, 0, 63, 43)

    # Small glowing offering stone / fern tufts at chamber mouth AFTER outline
    for fx in (8, 9, 53, 54):
        c.px(fx, 41, fol[2])
        c.px(fx, 40, fol[4])
        c.px(fx + (1 if fx < 30 else -1), 41, md[4])
    add_pebble(c, 25, 41, 2, 1)
    add_pebble(c, 38, 41, 3, 1)

    return c


# ---------------------------------------------------------------------------
# 3. ph-w04-meg-sun (3x4 = 48x64, Class A)
# Tall carved megalith pierced with a central circular solar alignment oculus.
# ---------------------------------------------------------------------------
def make_meg_sun() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ink = R["ink"]
    cr = R["cream"]
    org = R["orange"]
    ms = R["moss"]
    md = R["midori"]

    # Ground contact shadow
    c.shadow_ellipse(25, 57, 15, 4, ink[0])

    # Socketed packing stone mound at base (x=9..38, y=49..58)
    c.ellipse(23.5, 53.5, 14.5, 4.5, st[2])
    c.ellipse(23.5, 52.5, 13, 3.5, st[3])

    # Tall carved standing stone monolith (x=12..35, y=4..54)
    # 3/4 Top plane: y=4..10 (7px deep top face!)
    for y in range(4, 11):
        inset = 2 if y == 4 else (1 if y in (5, 10) else 0)
        for x in range(13 + inset, 34 - inset + 1):
            if y <= 5:
                col = st[6] if x < 27 else st[5]
            elif y == 10:
                col = st[6] if x < 29 else st[5]
            else:
                col = st[5] if x < 28 else st[4]
            c.px(x, y, col)
    # Solar alignment sight-groove cut across 3/4 top plane!
    c.vline(23, 4, 10, st[2])
    c.vline(24, 4, 10, cr[5])

    # Front elevation of monolith: y=11..54
    for y in range(11, 55):
        chip_l = 1 if y in (16, 17, 36, 37, 47) else 0
        chip_r = 1 if y in (21, 22, 41, 42) else 0
        widen = 1 if y >= 46 else 0
        lx = 12 - widen + chip_l
        rx = 35 + widen - chip_r
        for x in range(lx, rx + 1):
            rel = (x - lx) / max(1, rx - lx)
            g = (x * 19 + y * 29) % 13
            if rel < 0.2:
                col = st[5] if g < 5 else st[4]
            elif rel < 0.72:
                col = st[3] if g < 7 else (cr[3] if g == 7 else fl[3])
            elif rel < 0.9:
                col = st[2]
            else:
                col = st[1]
            c.px(x, y, col)

    # Weathered fractures & moss on lower half
    c.line(15, 38, 19, 44, st[1])
    c.line(16, 38, 20, 44, st[4])
    c.line(32, 15, 29, 20, st[1])
    add_moss_patch(c, 15, 50, 3, seed=2)
    add_moss_patch(c, 31, 51, 3, seed=5)
    add_moss_patch(c, 16, 7, 2, seed=7)

    # Pierced circular solar oculus at (cx=23.5, cy=27.5):
    # First carve outer bevel ring, 3/4 inner bore wall thickness, and true transparent hole!
    oc_x, oc_y = 23.5, 27.5
    for y in range(19, 37):
        for x in range(15, 33):
            dist = math.hypot(x - oc_x, y - oc_y)
            if dist <= 3.3:
                # True pierced aperture (transparent!)
                c.px(x, y, None)
            elif dist <= 5.4:
                # 3/4 inner stone bore thickness: top-left soffit in shadow, bottom-right inner rim sunlit!
                if (x - oc_x) + (y - oc_y) > 0.8:
                    c.px(x, y, st[5] if dist < 4.5 else st[4])
                else:
                    c.px(x, y, kr[1] if dist < 4.4 else st[1])

    # Base wedging boulders around socket
    add_pebble(c, 11, 55, 3, 2)
    add_pebble(c, 18, 56, 3, 2)
    add_pebble(c, 29, 56, 3, 2)
    add_pebble(c, 36, 55, 3, 2)

    # Outline outer perimeter & inner oculus aperture cleanly
    c.outline_opaque(st[0], 0, 0, 47, 57)

    # Carved concentric sun rings & golden-ochre solstice rays AFTER outlining!
    c.ellipse_ring(oc_x, oc_y, 7.2, 7.2, cr[4], steps=48)
    # 8 radial solstice ray carvings around oculus
    rays = [
        (0, -10, 0, -8), (0, 8, 0, 11), (-9, 0, -7, 0), (8, 0, 10, 0),
        (-7, -7, -5, -5), (6, -7, 5, -5), (-7, 7, -5, 5), (6, 7, 5, 5),
    ]
    for x0, y0, x1, y1 in rays:
        c.line(int(23 + x0), int(27 + y0), int(23 + x1), int(27 + y1), org[4])
        c.px(int(23 + x0), int(27 + y0) - 1, st[1])
    # Solstice horizon line & vertical meridian carved below oculus
    c.vline(23, 39, 47, st[1])
    c.vline(24, 39, 47, cr[5])
    c.hline(19, 28, 42, org[3])
    c.px(23, 42, org[5])
    c.px(24, 42, org[5])

    # Tiny moss/grass sprigs at base
    for gx, gy in ((9, 54), (38, 54), (23, 57)):
        c.px(gx, gy, md[4])
        c.px(gx, gy - 1, md[6])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w04-meg-pet (3x3 = 48x48, Class A)
# Broad dark granite boulder incised with pale prehistoric hunting and whale petroglyphs.
# ---------------------------------------------------------------------------
def make_meg_pet() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kr = R["kuro"]
    asp = R["asphalt"]
    st = R["stone"]
    ink = R["ink"]
    cr = R["cream"]
    sw = R["straw"]
    ms = R["moss"]
    md = R["midori"]

    # Ground shadow
    c.shadow_ellipse(25, 42, 20, 4, ink[0])

    # Broad dark granite/basalt boulder (x=4..43, y=5..42)
    # 3/4 Top plane: y=5..12 (8px deep angled dark granite shelf)
    top_spans = [
        (11, 36), (8, 39), (6, 41), (5, 42),
        (5, 43), (4, 43), (5, 42), (6, 41),
    ]
    for idx, (lx, rx) in enumerate(top_spans):
        y = 5 + idx
        for x in range(lx, rx + 1):
            g = (x * 17 + y * 13) % 11
            if idx <= 1:
                col = kr[5] if x < 30 else kr[4]
            elif idx == 7:
                # 1px top-front bevel edge catching top-left sun
                col = kr[6] if x < 31 else kr[5]
            else:
                col = kr[4] if (x < 30 and g < 7) else (asp[4] if g < 10 else kr[3])
            c.px(x, y, col)

    # Flat split dark rock face for petroglyphs: y=13..41
    for y in range(13, 42):
        nl = 1 if y in (19, 20, 35, 40, 41) else (2 if y == 42 else 0)
        nr = 1 if y in (16, 29, 30, 39, 41) else 0
        lx = 4 + nl
        rx = 43 - nr
        for x in range(lx, rx + 1):
            g = (x * 23 + y * 19) % 15
            if x <= lx + 1:
                col = kr[4]
            elif x >= rx - 2 or y >= 39:
                col = kr[1]
            else:
                # Smooth cleaved dark basalt tablet center
                col = kr[2] if g < 9 else (asp[2] if g < 13 else kr[3])
            c.px(x, y, col)

    # Natural diagonal rock fissure & lichen patches around perimeter
    c.line(31, 6, 28, 12, kr[2])
    c.line(8, 14, 11, 21, kr[1])
    add_moss_patch(c, 10, 8, 3, seed=1)
    add_moss_patch(c, 38, 9, 2, seed=4)
    add_moss_patch(c, 8, 39, 3, seed=7)
    add_moss_patch(c, 39, 40, 3, seed=9)

    # Base pebbles
    add_pebble(c, 7, 42, 3, 1)
    add_pebble(c, 40, 42, 3, 1)

    c.outline_opaque(kr[0], 0, 0, 47, 43)

    # Incised pale prehistoric petroglyphs (Bangudae whale + hunter + stag + boat) AFTER outlining!
    # Helper to peck bright limestone-pale glyph with 1px dark top incision
    def peck(px_x: int, px_y: int, bright: bool = True) -> None:
        if c.get_alpha(px_x, px_y - 1) == 255:
            c.px(px_x, px_y - 1, kr[0])
        c.px(px_x, px_y, cr[5] if bright else sw[4])

    # 1) Great prehistoric whale (x=9..26, y=18..27)
    for wx in range(13, 23):
        peck(wx, 21, True)
        peck(wx, 22, True)
        peck(wx, 23, False)
    for wx in range(15, 22):
        peck(wx, 20, True)
        peck(wx, 24, False)
    # Rounded sperm/baleen whale snout on left (x=11..14)
    for wy in range(20, 24):
        peck(12, wy, True)
    peck(11, 21, True)
    peck(11, 22, True)
    # Eye/gill gap & internal rib lines (x-ray prehistoric style!)
    c.px(14, 21, kr[1])
    c.px(17, 22, kr[1])
    c.px(19, 22, kr[1])
    # Pectoral fin
    peck(15, 25, False)
    peck(16, 26, False)
    # Tapering tail peduncle & vertical flukes (x=23..27)
    peck(23, 22, True)
    peck(24, 22, True)
    peck(25, 21, True)
    peck(26, 19, True)
    peck(26, 20, True)
    peck(25, 23, False)
    peck(26, 24, False)
    peck(26, 25, False)
    # Whale blowhole water spout!
    peck(14, 18, False)
    peck(13, 17, True)
    peck(15, 17, True)

    # 2) Prehistoric hunter with bow/spear on right (x=31..38, y=18..28)
    peck(34, 19, True)  # head
    for hy in range(20, 25):
        peck(34, hy, True)  # torso
    peck(33, 25, False)
    peck(32, 26, False)  # back leg
    peck(35, 25, True)
    peck(36, 26, True)  # front leg
    peck(32, 21, True)
    peck(33, 21, True)
    peck(35, 21, True)  # arms
    # Drawn bow arc
    peck(31, 19, False)
    peck(30, 20, True)
    peck(30, 21, True)
    peck(30, 22, True)
    peck(31, 23, False)
    peck(29, 21, True)  # arrow tip aimed at whale/stag

    # 3) Running horned stag & dugout canoe below (y=31..37)
    # Stag on left-bottom (x=12..19, y=32..36)
    for sx in range(13, 18):
        peck(sx, 34, True)
    peck(18, 33, True)
    peck(18, 32, True)
    peck(19, 31, False)  # antler
    peck(17, 31, False)  # antler
    peck(13, 35, False)
    peck(12, 36, False)
    peck(17, 35, False)
    peck(18, 36, False)

    # Prehistoric hunting canoe with 4 crew strokes (x=24..37, y=34..36)
    for bx in range(25, 36):
        peck(bx, 36, True)
    peck(24, 35, True)
    peck(36, 35, True)
    for crew_x in (27, 29, 31, 33):
        peck(crew_x, 34, False)
        peck(crew_x, 35, True)

    # Grass sprigs at boulder foot
    c.px(11, 42, md[4])
    c.px(11, 41, md[6])
    c.px(36, 42, md[4])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w04-meg-cir (3x3 = 48x48, Class B, decal=True)
# Flat carved circular stone sundial inlaid with radial cardinal grooves and central gnomon.
# ---------------------------------------------------------------------------
def make_meg_cir() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    cr = R["cream"]
    aka = R["aka"]
    ms = R["moss"]
    md = R["midori"]

    cx, cy = 23.5, 23.5
    rx_out, ry_out = 20.5, 19.0

    # Flat flush ground-embedded circular stone disk (decal: only 1-2px outer rim curb, no tall front cliff)
    for y in range(3, 45):
        for x in range(2, 46):
            dx = (x - cx) / rx_out
            dy = (y - cy) / ry_out
            d = math.hypot(dx, dy)
            if d <= 1.0:
                ang = math.atan2(y - cy, x - cx)
                seg = int(((ang + math.pi) / (2 * math.pi)) * 12)
                g = (x * 13 + y * 17) % 11
                if d > 0.92:
                    # 1px flush stone curb edge (top-left lit, bottom-right shaded)
                    col = st[5] if (dx + dy < 0) else st[1]
                elif d > 0.76:
                    # Outer 12-stone ring blocks
                    col = st[4] if (seg % 2 == 0 and g < 8) else (fl[3] if g < 9 else st[3])
                elif d > 0.71:
                    # Concentric circular groove
                    col = st[1] if (dx + dy < 0.2) else st[5]
                elif d > 0.34:
                    # Main sundial stone face (warm limestone-granite blend)
                    col = cr[3] if (g < 5 and dx + dy < 0.3) else (st[4] if g < 9 else fl[4])
                elif d > 0.28:
                    # Inner solar ring groove
                    col = st[1]
                else:
                    # Central socket disk
                    col = st[4] if (dx + dy < 0) else st[3]
                c.px(x, y, col)

    # Mortar joint lines between the 12 outer ring stones & moss tucked into joints
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        for r_step in range(14, 20):
            jx = int(round(cx + (r_step * 1.02) * math.cos(ang)))
            jy = int(round(cy + (r_step * 0.94) * math.sin(ang)))
            if c.get_alpha(jx, jy) == 255:
                c.px(jx, jy, st[1])
        if i in (2, 5, 9, 11):
            mx = int(round(cx + 17.0 * math.cos(ang + 0.12)))
            my = int(round(cy + 15.6 * math.sin(ang + 0.12)))
            add_moss_patch(c, mx, my, 2, seed=i)

    # Outer edge soft stone outline
    c.outline_opaque(st[0], 0, 0, 47, 47)

    # 8 Radial cardinal & intercardinal inlaid grooves AFTER outlining!
    # Intercardinals (NE, NW, SE, SW)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for step in range(5, 11):
            gx = int(round(cx + sx * step * 0.78))
            gy = int(round(cy + sy * step * 0.72))
            c.px(gx, gy, st[2])
            c.px(gx + 1, gy, cr[5])

    # 4 Main cardinal grooves (N, S, W, E) inlaid with red-ochre & pale limestone markers
    # North
    c.vline(23, 6, 17, st[1])
    c.vline(24, 6, 17, cr[5])
    c.rect(23, 6, 24, 8, aka[5])
    # South
    c.vline(23, 30, 40, st[1])
    c.vline(24, 30, 40, cr[5])
    c.rect(23, 38, 24, 40, aka[4])
    # West
    c.hline(6, 17, 23, st[1])
    c.hline(6, 17, 24, cr[5])
    c.rect(6, 23, 8, 24, aka[5])
    # East
    c.hline(30, 41, 23, st[1])
    c.hline(30, 41, 24, cr[5])
    c.rect(39, 23, 41, 24, aka[4])

    # Crisp diagonal sundial shadow cast by central gnomon toward SE (bottom-right)
    for s_step in range(2, 11):
        c.px(24 + s_step, 23 + (s_step * 3) // 4, kr[1])
        c.px(24 + s_step, 24 + (s_step * 3) // 4, st[1])

    # Central compact chiseled stone gnomon fin (x=22..25, y=18..25)
    c.line(23, 18, 22, 24, cr[6])
    c.line(24, 18, 24, 24, cr[4])
    c.line(24, 19, 25, 24, st[2])
    c.hline(22, 25, 25, st[1])
    c.px(23, 18, cr[6])

    # Tiny border moss flecks
    c.px(9, 11, md[4])
    c.px(38, 34, md[3])

    return c


# ---------------------------------------------------------------------------
# 6. ph-w04-meg-run (3x3 = 48x48, Class A)
# Trio of staggered mossy standing stones engraved with concentric Neolithic spirals.
# ---------------------------------------------------------------------------
def make_meg_run() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ink = R["ink"]
    cr = R["cream"]
    ms = R["moss"]
    md = R["midori"]

    # Ground contact shadow spanning staggered trio
    c.shadow_ellipse(25, 42, 20, 4, ink[0])

    def draw_monolith(
        x0: int,
        x1: int,
        y_top: int,
        y_top_end: int,
        y_bot: int,
        shade_shift: int,
        seed: int,
    ) -> None:
        # 3/4 Top plane
        for y in range(y_top, y_top_end + 1):
            ins = 2 if y == y_top else (1 if y in (y_top + 1, y_top_end) else 0)
            for x in range(x0 + ins, x1 - ins + 1):
                if y == y_top or y == y_top_end:
                    col = st[min(6, 5 + shade_shift)] if x < (x0 + x1) // 2 + 2 else st[4 + shade_shift]
                else:
                    col = st[4 + shade_shift] if x < (x0 + x1) // 2 + 2 else fl[3 + shade_shift]
                c.px(x, y, col)
        # Front vertical chiseled stone body
        for y in range(y_top_end + 1, y_bot + 1):
            nl = 1 if ((y + seed) % 11 in (0, 1)) else 0
            nr = 1 if ((y + seed * 3) % 13 in (0, 1)) else 0
            for x in range(x0 + nl, x1 - nr + 1):
                rel = (x - x0) / max(1, x1 - x0)
                g = (x * 17 + y * 23 + seed * 7) % 10
                if rel < 0.24:
                    col = st[4 + shade_shift] if g < 6 else st[3 + shade_shift]
                elif rel < 0.74:
                    col = st[3 + shade_shift] if g < 6 else fl[2 + shade_shift]
                else:
                    col = st[1 + max(0, shade_shift)]
                c.px(x, y, col)
        # Outline this stone right away so front stones overlap back stone cleanly!
        c.outline_opaque(st[0], x0 - 1, y_top - 1, x1 + 1, y_bot)

    # 1) Back-center tallest standing stone (x=17..31, y=4..38)
    draw_monolith(17, 31, 4, 9, 38, shade_shift=0, seed=1)
    add_moss_patch(c, 22, 6, 2, seed=2)
    # Cast vertical shadow onto center stone where front stones flank it
    c.vline(19, 16, 38, kr[1])
    c.vline(29, 18, 38, kr[1])

    # 2) Front-left standing stone (x=4..18, y=13..43)
    draw_monolith(4, 18, 13, 18, 43, shade_shift=1, seed=4)
    add_moss_patch(c, 9, 15, 2, seed=5)
    add_moss_patch(c, 8, 40, 3, seed=6)

    # 3) Front-right broad standing stone (x=29..43, y=15..43)
    draw_monolith(29, 43, 15, 20, 43, shade_shift=0, seed=8)
    add_moss_patch(c, 38, 17, 2, seed=9)
    add_moss_patch(c, 37, 40, 3, seed=11)

    # Base wedging cobbles across front
    for px_c, py_c in ((7, 43), (17, 43), (24, 41), (32, 43), (41, 43)):
        add_pebble(c, px_c, py_c, 2, 1)

    # Concentric Neolithic triskele spirals engraved on all three stones AFTER outlining!
    draw_spiral(c, 24, 17, cr[5], ms[5], st[1], size=4)
    draw_spiral(c, 24, 28, cr[4], ms[4], st[1], size=3)
    draw_spiral(c, 11, 27, cr[6], ms[5], st[1], size=4)
    draw_spiral(c, 36, 29, cr[5], ms[5], st[1], size=4)

    # Connecting S-scroll link on right stone & grass tufts
    c.px(35, 34, cr[4])
    c.px(36, 35, ms[5])
    c.px(37, 35, cr[4])
    for gx, gy in ((4, 42), (21, 41), (27, 41), (44, 42)):
        c.px(gx, gy, md[4])
        c.px(gx, gy - 1, md[6])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w04-meg-alt (3x2 = 48x32, Class B)
# Flat-topped carved megalith altar flanked by shallow fire bowls and ochre handprints.
# ---------------------------------------------------------------------------
def make_meg_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ink = R["ink"]
    aka = R["aka"]
    red = R["red"]
    org = R["orange"]
    rt = R["rooftile"]
    cr = R["cream"]
    ms = R["moss"]

    # Ground shadow under central altar & flanking fire bowls
    c.shadow_ellipse(24, 28, 22, 3, ink[0])

    # Central flat-topped carved megalith altar (x=11..36, y=5..27)
    # Stepped plinth base (x=10..37, y=24..27)
    c.rect(10, 24, 37, 27, st[2])
    c.hline(10, 36, 24, st[4])

    # 3/4 Flat sacrificial tabletop: y=5..13 (9px deep top plane!)
    for y in range(5, 14):
        ins = 1 if y in (5, 13) else 0
        for x in range(11 + ins, 36 - ins + 1):
            g = (x * 17 + y * 13) % 11
            if y == 5 or y == 13:
                col = cr[4] if x < 28 else st[4]
            else:
                # Warm ochre-stained ritual sandstone slab
                if 15 <= x <= 32 and 7 <= y <= 11:
                    col = aka[4] if g < 4 else (aka[5] if g < 8 else cr[3])
                else:
                    col = st[4] if g < 7 else cr[3]
            c.px(x, y, col)
    # Carved ritual basin rim groove on tabletop
    c.hline(14, 33, 7, st[2])
    c.hline(14, 33, 11, cr[5])
    c.vline(14, 7, 11, st[2])
    c.vline(33, 7, 11, cr[4])

    # Front vertical carved face of altar: y=14..23
    for y in range(14, 24):
        for x in range(12, 36):
            g = (x * 23 + y * 19) % 10
            if y == 14:
                col = st[1]
            elif x < 15:
                col = st[4] if g < 6 else aka[5]
            elif x > 32:
                col = st[1] if g < 6 else aka[2]
            else:
                col = st[3] if g < 6 else (aka[3] if g == 6 else fl[2])
            c.px(x, y, col)

    # Flanking shallow stone fire-bowl pedestals on left (x=2..9) and right (x=38..45)
    for bx in (5.5, 41.5):
        ix0 = int(bx - 3.5)
        ix1 = int(bx + 3.5)
        # Pedestal column (y=17..26)
        for y in range(17, 27):
            for x in range(ix0 + 1, ix1):
                c.px(x, y, st[3] if x < bx else st[2])
        c.hline(ix0, ix1, 26, st[2])
        # Shallow stone bowl rim (3/4 ellipse at y=15)
        c.ellipse(bx, 15.5, 4.0, 2.5, st[2])
        c.ellipse(bx, 14.8, 3.8, 2.2, st[4])
        c.ellipse(bx, 14.8, 2.6, 1.4, kr[1])

    add_moss_patch(c, 12, 25, 2, seed=3)
    add_moss_patch(c, 35, 25, 2, seed=6)

    c.outline_opaque(st[0], 0, 0, 47, 28)

    # Ritual details, ochre handprints, bone knife, and glowing embers/flames AFTER outlining!
    # Bone knife & red ochre bowl sitting on top of the altar slab
    c.hline(18, 23, 9, cr[6])
    c.px(17, 9, aka[4])
    c.px(24, 9, cr[4])
    c.ellipse(29, 9, 2.0, 1.3, st[2])
    c.px(29, 9, red[4])
    c.px(28, 9, red[3])

    # Two unmistakable red-ochre prehistoric handprints stamped on front face!
    for hx in (17, 28):
        # Palm (3x2)
        c.rect(hx, 19, hx + 2, 20, red[3])
        c.px(hx + 1, 19, red[4])
        # Splayed fingers above palm!
        c.px(hx - 1, 18, red[3])  # thumb
        c.px(hx, 17, red[4])
        c.px(hx + 1, 16, red[4])
        c.px(hx + 1, 17, red[3])
        c.px(hx + 2, 17, red[4])
        c.px(hx + 3, 18, red[3])

    # Roaring embers & small flames inside both flanking fire bowls
    for bx in (5, 41):
        c.hline(bx - 1, bx + 2, 15, red[3])
        c.hline(bx - 1, bx + 1, 14, org[3])
        c.px(bx, 13, org[4])
        c.px(bx + 1, 13, org[5])
        c.px(bx, 12, rt[6])
        c.px(bx + 1, 11, org[4])
        c.px(bx - 1, 10, org[3])  # spark

    return c


# ---------------------------------------------------------------------------
# 8. ph-w04-meg-tmb (4x3 = 64x48, Class A)
# Grass-and-moss mounded passage-tomb entrance framed by massive leaning stone slabs.
# ---------------------------------------------------------------------------
def make_meg_tmb() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ink = R["ink"]
    ms = R["moss"]
    md = R["midori"]
    fol = R["foliage"]
    sl = R["soil"]
    cr = R["cream"]

    # Ground shadow across front of tumulus & portal
    c.shadow_ellipse(32, 43, 28, 4, ink[0])

    # Rounded grass-and-moss earthen barrow mound (x=3..60, y=4..41)
    for y in range(4, 42):
        # Dome profile widest at y=28..38
        t = max(0.0, (24.0 - y) / 20.0) if y < 24 else 0.0
        half_w = int(round(28.5 * math.sqrt(max(0.08, 1.0 - t * t * 0.88))))
        lx = max(3, 32 - half_w)
        rx = min(60, 31 + half_w)
        for x in range(lx, rx + 1):
            rel_x = (x - 32) / max(1, half_w)
            hval = (x * 19 + y * 31 + (x // 3) * 7) % 13
            if y < 21:
                # Lush 3/4 turf & moss top crown (2-4px organic turf clusters)
                cl = ((x // 2) * 11 + (y // 2) * 17) % 9
                if rel_x < -0.25 and y < 15:
                    col = md[6] if cl < 3 else (md[5] if cl < 7 else fol[4])
                elif rel_x > 0.38:
                    col = ms[2] if cl < 5 else md[3]
                else:
                    col = md[4] if cl < 4 else (ms[3] if cl < 7 else fol[3])
            else:
                # Lower earthen bank & retaining stone kerb
                col = sl[2] if hval < 6 else (ms[1] if hval < 10 else sl[1])
            c.px(x, y, col)

    # Retaining megalithic kerbstones framing left (x=4..18) and right (x=45..59) flanks (y=24..42)
    kerb_blocks = [
        (4, 10, 27, 41), (11, 18, 25, 42),
        (45, 52, 25, 42), (53, 59, 27, 41),
    ]
    for kx0, kx1, ky0, ky1 in kerb_blocks:
        # 3/4 stone top ledge
        c.rect(kx0, ky0, kx1, ky0 + 2, st[4])
        c.hline(kx0, kx1, ky0, st[5])
        # Stone front face
        for y in range(ky0 + 3, ky1 + 1):
            for x in range(kx0, kx1 + 1):
                g = (x * 13 + y * 17) % 8
                c.px(x, y, st[3] if (x < kx0 + 3 and g < 6) else (st[2] if g < 6 else fl[1]))
        c.vline(kx0, ky0, ky1, st[1])
        c.vline(kx1, ky0, ky1, st[0])
        add_moss_patch(c, (kx0 + kx1) // 2, ky0 + 1, 2, seed=kx0)

    # Deep shadowy subterranean tomb passage in center (x=25..38, y=19..43)
    c.rect(25, 19, 38, 43, kr[0])
    # Receding 3/4 stone threshold steps leading down into dark burial chamber
    c.rect(26, 40, 37, 43, st[2])
    c.hline(26, 37, 40, st[4])
    c.rect(27, 36, 36, 39, st[1])
    c.hline(27, 36, 36, st[3])
    c.hline(28, 35, 33, kr[2])

    # Massive inward-leaning stone portal orthostats (left x=18..25, right x=38..45, y=19..44)
    for side, x_base in ((-1, 18), (1, 38)):
        for y in range(19, 45):
            lean = (44 - y) // 9  # slight inward prehistoric lean toward lintel!
            lx = x_base + (lean if side == -1 else 0)
            rx = x_base + 7 + (lean if side == -1 else -lean)
            for x in range(lx, rx + 1):
                rel = (x - lx) / max(1, rx - lx)
                g = (x * 17 + y * 23) % 9
                if y <= 21:
                    col = kr[1]
                elif rel < 0.3:
                    col = st[4] if g < 6 else st[5]
                elif rel < 0.75:
                    col = st[3] if g < 6 else fl[2]
                else:
                    col = st[1]
                c.px(x, y, col)
        c.outline_opaque(st[0], x_base - 1, 19, x_base + 9, 44)

    # Heavy carved portal lintel slab spanning the tomb entrance (x=15..48, y=12..19)
    # 3/4 Top ledge of lintel emerging from turf mound: y=12..15
    for y in range(12, 16):
        ins = 1 if y == 12 else 0
        for x in range(15 + ins, 48 - ins + 1):
            c.px(x, y, st[5] if (y in (12, 15) and x < 38) else st[4])
    # Front carved brow of lintel: y=16..19
    for y in range(16, 20):
        for x in range(15, 49):
            c.px(x, y, st[1] if y == 19 else (st[3] if x < 38 else st[2]))
    add_moss_patch(c, 18, 13, 2, seed=4)
    add_moss_patch(c, 45, 13, 2, seed=8)

    c.outline_opaque(st[0], 0, 0, 63, 44)

    # Newgrange-style triple spiral kerb carving across the portal lintel brow AFTER outlining!
    for sx in (24, 31, 38):
        c.px(sx, 17, cr[5])
        c.px(sx + 1, 17, cr[4])
        c.px(sx, 18, ms[5])
        c.px(sx - 1, 17, st[1])
    # Hanging moss tendrils over dark tomb mouth
    for mx in (27, 28, 35):
        c.px(mx, 20, ms[3])
        c.px(mx, 21, ms[2])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w04-meg-id1 (2x3 = 32x48, Class A)
# Rounded hand-pecked limestone prehistoric idol statue draped with dried wildflowers.
# ---------------------------------------------------------------------------
def make_meg_id1() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    ink = R["ink"]
    yl = R["yellow"]
    red = R["red"]
    mp = R["maple"]
    fol = R["foliage"]
    ms = R["moss"]

    # Ground shadow
    c.shadow_ellipse(16.5, 44, 11.5, 3, ink[0])

    # Mossy stepped limestone pedestal (x=5..26, y=34..44)
    # 3/4 Top platform of pedestal: y=34..38
    for y in range(34, 39):
        ins = 1 if y in (34, 38) else 0
        for x in range(5 + ins, 26 - ins + 1):
            c.px(x, y, st[5] if y in (34, 38) and x < 20 else st[4])
    # Front face of pedestal: y=39..44
    for y in range(39, 45):
        for x in range(5, 27):
            c.px(x, y, st[3] if x < 18 else (st[2] if x < 23 else st[1]))
    add_moss_patch(c, 8, 41, 2, seed=2)
    add_moss_patch(c, 23, 42, 2, seed=5)

    # Prehistoric Venus / Mother Goddess hand-pecked limestone statue (x=7..24, y=4..36)
    def shade_limestone(x: int, y: int, cx_s: float, rx_s: float, top_bias: float = 0.0) -> tuple[int, int, int, int]:
        nx = (x - cx_s) / max(1.0, rx_s)
        peck = (x * 19 + y * 29) % 9
        light = -nx * 0.7 - top_bias * 0.4
        if light > 0.38:
            return cr[6] if peck < 5 else cr[5]
        if light > 0.08:
            return cr[4] if peck < 6 else kn[4]
        if light > -0.28:
            return cr[3] if peck < 6 else kn[2]
        if light > -0.58:
            return cr[2] if peck < 6 else kn[1]
        return cr[1]

    # 1) Sturdy tapered lower legs/pillars resting on pedestal (y=29..36)
    for y in range(29, 37):
        w = 4 if y < 34 else 3
        for x in range(15 - w, 16 + w + 1):
            if x == 15 and y >= 31:
                c.px(x, y, cr[1])  # central leg division groove
            else:
                c.px(x, y, shade_limestone(x, y, 15.5, w + 1.0))

    # 2) Broad rounded fertility hips & belly (y=20..30)
    for y in range(20, 31):
        dy = (y - 25.0) / 5.5
        rx = 8.2 * math.sqrt(max(0.15, 1.0 - dy * dy * 0.75))
        for x in range(int(15.5 - rx), int(15.5 + rx) + 1):
            c.px(x, y, shade_limestone(x, y, 15.5, rx, (y - 25.0) / 8.0))
    # Carved navel & hip crease
    c.px(15, 26, cr[1])
    c.px(16, 26, cr[2])
    c.hline(12, 19, 29, cr[2])

    # 3) Rounded shoulders, folded arms, and voluminous chest (y=13..21)
    for y in range(13, 22):
        dy = (y - 17.0) / 4.8
        rx = 7.2 * math.sqrt(max(0.2, 1.0 - dy * dy * 0.65))
        for x in range(int(15.5 - rx), int(15.5 + rx) + 1):
            c.px(x, y, shade_limestone(x, y, 15.5, rx, (y - 17.0) / 6.0))
    # Sculpted chest & folded arm grooves
    c.px(15, 18, cr[2])
    c.hline(11, 14, 20, cr[2])
    c.hline(17, 20, 20, cr[1])
    c.px(13, 17, cr[6])
    c.px(17, 17, cr[5])

    # 4) Rounded hand-pecked head with braided concentric crown (cx=15.5, cy=9, rx=5, ry=5)
    for y in range(4, 14):
        dy = (y - 8.8) / 5.0
        if abs(dy) <= 1.0:
            rx = 5.0 * math.sqrt(max(0.1, 1.0 - dy * dy))
            for x in range(int(15.5 - rx), int(15.5 + rx) + 1):
                col = shade_limestone(x, y, 15.5, rx, dy)
                # Concentric braided coiffure rows (Willendorf style!)
                if y in (6, 8, 10) and (x + y) % 2 == 0:
                    col = cr[2] if x > 15 else cr[3]
                c.px(x, y, col)

    # Warm dark outline
    c.outline_opaque(cr[0], 0, 0, 31, 35)
    c.outline_opaque(st[0], 0, 34, 31, 45)

    # Dried wildflower & golden straw garland draped around shoulders + base offerings AFTER outlining!
    garland = [
        (10, 14, fol[4]), (11, 15, yl[5]), (12, 15, red[4]), (13, 16, fol[5]),
        (14, 16, yl[4]), (15, 16, mp[4]), (16, 16, red[5]), (17, 16, fol[4]),
        (18, 15, yl[5]), (19, 15, red[4]), (20, 14, fol[3]),
    ]
    for gx, gy, gcol in garland:
        c.px(gx, gy, gcol)
    # Wildflower crown sprig on head-left & offering bouquet on pedestal
    c.px(11, 6, red[4])
    c.px(12, 5, yl[5])
    c.px(10, 7, fol[4])
    # Base wildflower offering on left of plinth
    c.px(8, 36, fol[4])
    c.px(9, 36, red[4])
    c.px(10, 37, yl[5])
    c.px(22, 37, fol[4])
    c.px(23, 36, mp[4])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w04-meg-way (3x3 = 48x48, Class A)
# Matched low weathered stone portal pillars marking an ancient sacred path.
# ---------------------------------------------------------------------------
def make_meg_way() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ink = R["ink"]
    cr = R["cream"]
    red = R["red"]
    sw = R["straw"]
    ms = R["moss"]
    md = R["midori"]

    # Ground shadows under left & right boundary pillars
    c.shadow_ellipse(12, 42, 8.5, 3.5, ink[0])
    c.shadow_ellipse(37, 42, 8.5, 3.5, ink[0])

    # Low flat threshold stepping stones marking the sacred path between pillars (x=19..28, y=38..42)
    c.ellipse(22, 40, 3.5, 1.8, fl[2])
    c.hline(20, 23, 39, fl[4])
    c.ellipse(27, 42, 2.8, 1.4, fl[2])
    c.hline(26, 28, 41, fl[4])

    # Matched pair of weathered portal pillars: Left (x=5..16, y=9..42), Right (x=31..42, y=9..42)
    for px0, px1, side in ((5, 16, 0), (31, 42, 1)):
        # 3/4 Beveled cap top plane: y=9..15 (7px deep top face!)
        for y in range(9, 16):
            ins = 2 if y == 9 else (1 if y in (10, 15) else 0)
            for x in range(px0 + ins, px1 - ins + 1):
                if y <= 10 or y == 15:
                    col = st[6] if x < (px0 + px1) // 2 + 2 else st[5]
                else:
                    col = st[5] if x < (px0 + px1) // 2 + 2 else st[4]
                c.px(x, y, col)
        # Cup-mark carved on top cap plane
        cx_p = (px0 + px1) // 2
        c.px(cx_p, 12, st[2])
        c.px(cx_p + 1, 12, st[3])
        c.px(cx_p, 13, st[6])

        # Vertical weathered stone pillar shaft: y=16..42
        for y in range(16, 43):
            nl = 1 if (y + side * 3) in (23, 24, 36) else 0
            nr = 1 if (y + side * 2) in (28, 29, 39) else 0
            widen = 1 if y >= 37 else 0
            lx = px0 - widen + nl
            rx = px1 + widen - nr
            for x in range(lx, rx + 1):
                rel = (x - lx) / max(1, rx - lx)
                g = (x * 17 + y * 29 + side * 11) % 11
                if rel < 0.25:
                    col = st[5] if g < 4 else st[4]
                elif rel < 0.72:
                    col = st[3] if g < 7 else fl[2]
                else:
                    col = st[2] if g < 5 else st[1]
                c.px(x, y, col)

        # Weathered crack & mossy foot
        c.line(px0 + 3, 25, px0 + 6, 31, st[1])
        add_moss_patch(c, px0 + 3, 39, 3, seed=side + 2)
        add_moss_patch(c, px1 - 2, 12, 2, seed=side + 5)
        add_pebble(c, px0, 42, 2, 1)
        add_pebble(c, px1 + 1, 42, 2, 1)

    c.outline_opaque(st[0], 0, 0, 47, 43)

    # Braided straw & red-ochre sacred boundary cords + chevron waymark glyphs AFTER outlining!
    for px0, px1, inward in ((5, 16, 1), (31, 42, -1)):
        # Braided straw & red-ochre cord wrapped around neck (y=19..21)
        for x in range(px0, px1 + 1):
            c.px(x, 19, sw[4] if x % 2 == 0 else sw[3])
            c.px(x, 20, red[4] if (x - px0) < 8 else red[2])
            c.px(x, 21, kr[1])
        # Hanging red leather/ochre knot tassel on inward path-facing side
        kx = px1 - 2 if inward == 1 else px0 + 2
        c.px(kx, 21, red[4])
        c.px(kx, 22, red[4])
        c.px(kx, 23, red[3])
        c.px(kx + inward, 23, sw[4])

        # Incised pale sacred waymark chevron & dot on front face (y=26..32)
        cx_p = (px0 + px1) // 2
        c.px(cx_p, 26, cr[6])
        c.line(cx_p - 2, 29, cx_p, 27, cr[5])
        c.line(cx_p + 2, 29, cx_p, 27, cr[4])
        c.line(cx_p - 2, 32, cx_p, 30, cr[5])
        c.line(cx_p + 2, 32, cx_p, 30, cr[4])

    # Grass sprigs along sacred path threshold
    for gx, gy in ((17, 42), (30, 42)):
        c.px(gx, gy, md[4])
        c.px(gx, gy - 1, md[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w04-meg-tri", 4, 4, "Class A", make_meg_tri),
    ("ph-w04-meg-dlm", 4, 3, "Class A", make_meg_dlm),
    ("ph-w04-meg-sun", 3, 4, "Class A", make_meg_sun),
    ("ph-w04-meg-pet", 3, 3, "Class A", make_meg_pet),
    ("ph-w04-meg-cir", 3, 3, "Class B (decal)", make_meg_cir),
    ("ph-w04-meg-run", 3, 3, "Class A", make_meg_run),
    ("ph-w04-meg-alt", 3, 2, "Class B", make_meg_alt),
    ("ph-w04-meg-tmb", 4, 3, "Class A", make_meg_tmb),
    ("ph-w04-meg-id1", 2, 3, "Class A", make_meg_id1),
    ("ph-w04-meg-way", 3, 3, "Class A", make_meg_way),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> tuple[int, int]:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: shape {buf.shape} != {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque_mask = buf[:, :, 3] == 255
    opaque = buf[opaque_mask][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    uniq = np.unique(opaque, axis=0)
    for r, g, b in uniq:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel detected")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")
    return int(len(opaque)), int(len(uniq))


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)
    stage_box_h = max(260, max_sp4_h + 12)
    footer_h = max(78, max_sp_h + 24)
    cell_w = 324
    cell_h = 16 + stage_box_h + footer_h
    hdr_h = 36

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "PH04 Megalith & Ice-Age Camp - Batch ph04_b01 Megaliths, Dolmens & Petroglyphs (4x QA | prehistoric.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 44, 255),
            outline=(58, 68, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (stage_box_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        stage_rect = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(stage_rect), outline=(84, 98, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # Place 1x inset cleanly inside footer area strictly outside the 4x stage box
        ix = x0 + cell_w - sw - 14
        iy = y0 + 14 + stage_box_h + (footer_h - sh - 12) // 2
        inset_rect = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        if not (
            inset_rect[2] < stage_rect[0]
            or inset_rect[0] > stage_rect[2]
            or inset_rect[3] < stage_rect[1]
            or inset_rect[1] > stage_rect[3]
        ):
            raise ValueError(f"{item_id}: 1x inset {inset_rect} overlaps 4x stage {stage_rect}")

        draw.rectangle(list(inset_rect), fill=(40, 47, 60, 255), outline=(88, 102, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w04-", "")
        text_y = y0 + 16 + stage_box_h
        draw.text((x0 + 12, text_y), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, text_y + 18), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 168, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: (it["w"], it["h"]) for it in cat["batches"]["ph04_b01"]["items"]}
    if len(ITEMS) != 10 or {it[0] for it in ITEMS} != set(cat_items.keys()):
        raise ValueError("ITEMS mismatch against catalog.json ph04_b01")

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        if (wt, ht) != cat_items[item_id]:
            raise ValueError(f"{item_id}: tile size {(wt, ht)} != catalog {cat_items[item_id]}")
        canvas = fn()
        opaque_cnt, uniq_cnt = verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name}: {canvas.w}x{canvas.h}px | opaque={opaque_cnt} colors={uniq_cnt} pv=0 av=0 blk=0")

    build_preview_4x(generated)
    if not PREVIEW_PATH.is_file():
        raise ValueError("preview_4x.png was not created")
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
