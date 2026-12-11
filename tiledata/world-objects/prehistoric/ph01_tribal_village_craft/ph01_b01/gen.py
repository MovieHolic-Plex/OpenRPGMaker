#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b01.

Slug: ph01_tribal_village_craft / Batch: ph01_b01
Title: 족장 움집 가구·매머드 뼈 의자·모피 침상 (10)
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w01-hut-thr (3x3 = 48x48, Class A)
# Carved driftwood and curved ivory mammoth-tusk chieftain seat draped with spotted fur pelt.
# ---------------------------------------------------------------------------
def make_hut_thr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    rd = R["red"]
    st = R["stone"]

    # Stepped granite & driftwood dais base (y=36..44)
    c.chamfer_rect(6, 36, 41, 43, 2, st[1])
    c.chamfer_rect(7, 36, 40, 41, 2, st[3])
    c.hline(8, 39, 36, st[5])
    c.hline(7, 40, 42, st[2])
    for gx in (13, 23, 33):
        c.vline(gx, 37, 42, st[1])
        c.px(gx + 1, 38, st[4])

    # Carved driftwood throne block & front legs (y=24..39)
    c.rect(11, 24, 36, 38, wd[1])
    c.rect(12, 24, 35, 36, wd[3])
    # Left & right thick driftwood front legs
    for lx in (9, 34):
        c.rect(lx, 26, lx + 4, 40, wd[1])
        c.rect(lx + 1, 26, lx + 3, 39, wd[3])
        c.vline(lx + 1, 27, 38, cd[4])
        c.vline(lx + 3, 28, 39, wd[2])
        # Rawhide cross-lashing on legs
        c.hline(lx, lx + 4, 31, ak[3])
        c.hline(lx, lx + 4, 32, ak[5])

    # Tall carved driftwood backrest slab (x=14..33, y=7..28)
    c.chamfer_rect(13, 8, 34, 28, 2, wd[1])
    c.chamfer_rect(14, 9, 33, 27, 2, wd[3])
    # Vertical driftwood grain & sun-clan relief carving at top
    for vx in (16, 20, 27, 31):
        c.vline(vx, 10, 24, wd[2])
        c.vline(vx + 1, 10, 23, cd[3])
    # Carved ochre sun emblem at crown (cx=23.5, cy=11)
    c.ellipse(23.5, 11.0, 4.2, 3.2, rd[2])
    c.ellipse(23.5, 11.0, 2.5, 2.0, rd[4])
    c.px(23, 10, yl[4])
    c.px(24, 11, rd[5])

    # Draped spotted sabertooth / leopard fur pelt over backrest, seat & front apron
    # Backrest pelt drape
    c.poly([(16, 13), (31, 13), (33, 25), (15, 25)], ch[3])
    c.poly([(17, 14), (29, 14), (31, 24), (16, 24)], ch[5])
    c.hline(17, 29, 14, ch[6])
    # 3/4 Top plane of seat cushion (y=24..31)
    c.chamfer_rect(13, 24, 34, 31, 1, ch[4])
    c.chamfer_rect(14, 25, 33, 30, 1, ch[6])
    c.hline(15, 30, 25, ch[7])
    # Hanging ragged front pelt tail & paws (y=31..39)
    c.poly([(15, 31), (32, 31), (30, 38), (24, 40), (17, 38)], ch[3])
    c.poly([(17, 31), (30, 31), (28, 37), (24, 39), (19, 37)], ch[5])
    # Spotted fur rosettes across backrest, seat & front drape
    spots = [(19, 16), (25, 17), (28, 20), (21, 21), (18, 27), (24, 26), (29, 28), (21, 34), (26, 35), (23, 37)]
    for sx, sy in spots:
        c.px(sx, sy, dw[1])
        c.px(sx + 1, sy, ch[2])
        c.px(sx, sy + 1, ch[2])

    # Driftwood armrests (y=21..28)
    for ax0, ax1 in ((8, 13), (34, 39)):
        c.rect(ax0, 22, ax1, 27, cd[1])
        c.rect(ax0 + 1, 22, ax1 - 1, 25, cd[4])
        c.hline(ax0 + 1, ax1 - 1, 22, cd[5])

    # Sweeping curved bleached mammoth-ivory tusks flanking both sides!
    # Left tusk curves up-out-in from x=10,y=24 -> x=4,y=14 -> x=8,y=3
    left_tusk = [
        (10, 24), (8, 21), (6, 17), (5, 13), (5, 9), (7, 5), (10, 3),
    ]
    right_tusk = [
        (37, 24), (39, 21), (41, 17), (42, 13), (42, 9), (40, 5), (37, 3),
    ]
    for side, pts in ((-1, left_tusk), (1, right_tusk)):
        for i in range(len(pts) - 1):
            r = 2 if i < 4 else 1
            c.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r, cr[1])
        for i in range(len(pts) - 1):
            r = 1 if i < 5 else 0
            ox = -1 if side == -1 else 0
            c.thick_line(pts[i][0] + ox, pts[i][1], pts[i + 1][0] + ox, pts[i + 1][1], r, cr[4])
        # Ivory specular spine & growth rings
        for tx, ty in pts[1:]:
            c.px(tx, ty, cr[6])
            c.px(tx, ty + 1, yl[3])
        # Sharp ivory tip
        tip_x, tip_y = pts[-1]
        c.px(tip_x + (1 if side == -1 else -1), tip_y - 1, cr[6])

    # Red-ochre rawhide lashing straps binding tusks to throne frame
    for bx, by in ((8, 21), (6, 15), (38, 21), (40, 15)):
        c.rect(bx - 1, by, bx + 2, by + 1, rd[2])
        c.px(bx, by, rd[4])
        # Hanging bone & feather charm under upper tusk binding
    for fx in (6, 41):
        c.vline(fx, 17, 20, rd[3])
        c.px(fx, 21, cr[5])

    # Crisp darkwood material contour & grounded contact shadow
    c.outline_silhouette(dw[0], 2, 1, 45, 44)
    c.shadow_under(6, 42, 44, 45, dw[0])
    c.shadow_under(8, 40, 46, 46, R["ink"][0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-hut-bed (3x2 = 48x32, Class B)
# Low log-framed primitive bed layered with woven reeds and warm tawny fur hides.
# ---------------------------------------------------------------------------
def make_hut_bed() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    ch = R["cha"]
    fw = R["floorwood"]
    cr = R["cream"]
    ak = R["aka"]

    # Back log rail (y=5..9)
    c.rect(5, 6, 42, 9, wd[2])
    c.hline(6, 41, 6, cd[4])
    c.hline(6, 41, 7, wd[4])

    # Woven cattail-reed mattress platform (top plane y=8..20, front edge y=21..23)
    c.rect(5, 8, 42, 22, sw[1])
    c.rect(6, 8, 41, 20, sw[3])
    # Herringbone woven reed texture across visible mattress border
    for y in range(8, 21):
        for x in range(6, 42):
            if ((x + y) % 4) == 0:
                c.px(x, y, sw[4])
            elif ((x - y) % 5) == 0:
                c.px(x, y, sw[2])
            if y == 8 and x % 2 == 0:
                c.px(x, y, sw[5])

    # Warm tawny sabertooth fur hide blanket draped over center-right of bed (x=13..40, y=8..25)
    c.poly([(14, 8), (39, 8), (40, 21), (37, 25), (27, 26), (17, 25), (13, 20)], ch[2])
    c.poly([(15, 9), (38, 9), (39, 20), (36, 24), (27, 25), (18, 24), (14, 19)], ch[4])
    c.poly([(16, 9), (36, 9), (37, 18), (16, 18)], ch[5])
    # Sunlit top fur highlights & tiger/sabertooth stripes
    for sx in (19, 24, 29, 34):
        c.line(sx, 10, sx - 2, 18, dw[2])
        c.line(sx + 1, 10, sx - 1, 18, fw[2])
        c.line(sx + 2, 11, sx + 1, 17, ch[6])
    # Shaggy fur fringe hanging over front log rail
    for fx in range(16, 38, 2):
        c.px(fx, 24, ch[5])
        c.px(fx + 1, 25, ch[3])

    # Rolled pale fur & stitched rawhide pillow on left head of bed (x=7..14, y=9..19)
    c.chamfer_rect(7, 9, 14, 19, 2, cr[2])
    c.chamfer_rect(8, 10, 13, 18, 1, cr[4])
    c.vline(9, 11, 17, cr[6])
    c.vline(11, 10, 18, ak[4])  # rawhide lacing seam
    for py in (11, 14, 17):
        c.px(11, py, cr[5])

    # Front horizontal cedar side-pole rail (y=21..24) where fur doesn't cover it
    for x in range(5, 43):
        if x < 15 or x > 38:
            c.px(x, 21, cd[4])
            c.px(x, 22, wd[4])
            c.px(x, 23, wd[2])
            if x % 5 == 0:
                c.px(x, 22, wd[1])

    # Four chunky notched log corner posts + sinew lashing knots
    for px0, py0 in ((3, 4), (41, 4), (3, 17), (41, 17)):
        c.rect(px0, py0, px0 + 3, py0 + 9, wd[1])
        c.rect(px0 + 1, py0 + 1, px0 + 2, py0 + 8, wd[3])
        c.vline(px0 + 1, py0 + 1, py0 + 7, cd[4])
        # Cut log top end-grain
        c.rect(px0 + 1, py0, px0 + 2, py0 + 1, cd[5])
        # Rawhide cross-lashing around joint
        c.hline(px0, px0 + 3, py0 + 4, ak[3])
        c.hline(px0, px0 + 3, py0 + 5, ak[5])

    c.outline_silhouette(dw[0], 2, 3, 45, 28)
    c.shadow_under(4, 44, 27, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-hut-tbl (3x2 = 48x32, Class B)
# Flat chiseled granite slab resting on twin notched cedar stumps with clay bowls.
# ---------------------------------------------------------------------------
def make_hut_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    fl = R["flagstone"]
    rt = R["rooftile"]
    rd = R["red"]
    cr = R["cream"]
    kr = R["kuro"]

    # Twin notched cedar tree-stump pedestals underneath (y=17..28)
    for sx in (8, 31):
        # flared roots
        c.poly([(sx - 2, 28), (sx + 10, 28), (sx + 8, 18), (sx, 18)], wd[1])
        c.rect(sx, 18, sx + 7, 27, wd[2])
        c.vline(sx + 1, 19, 27, cd[3])
        c.vline(sx + 2, 19, 27, wd[4])
        c.vline(sx + 4, 20, 27, wd[1])  # bark furrow
        c.vline(sx + 5, 19, 26, wd[3])
        c.px(sx - 1, 27, wd[3])
        c.px(sx + 9, 27, wd[2])

    # Chiseled thick granite slab tabletop
    # Front stone thickness elevation (y=16..20)
    c.poly([(4, 16), (43, 16), (44, 19), (41, 21), (6, 21), (3, 19)], st[1])
    c.poly([(5, 16), (42, 16), (42, 19), (40, 20), (7, 20), (4, 19)], fl[2])
    # Chiseled vertical stone facets along front rim
    for fx in range(6, 41, 4):
        c.vline(fx, 17, 19, st[3])
        c.vline(fx + 2, 17, 20, st[1])

    # 3/4 Top plane of granite slab (y=5..16)
    c.poly([(7, 5), (40, 5), (44, 10), (43, 16), (4, 16), (3, 10)], st[3])
    c.poly([(8, 6), (39, 6), (42, 10), (41, 15), (6, 15), (5, 10)], st[4])
    # Chipped bevel highlights on top-left edge & mineral speckles
    c.hline(8, 38, 6, st[6])
    c.line(8, 6, 5, 10, st[6])
    c.hline(6, 41, 15, fl[3])
    for mx, my, col in ((11, 9, st[5]), (16, 12, fl[2]), (23, 8, st[6]), (28, 13, fl[2]), (35, 9, st[5]), (38, 12, st[2])):
        c.px(mx, my, col)
        c.px(mx + 1, my, st[5] if col == fl[2] else fl[3])

    # Prop 1: Large ochre terracotta stew bowl on left-center (cx=15, cy=10)
    c.ellipse(15.0, 11.5, 4.5, 2.8, rt[1])
    c.ellipse(15.0, 10.5, 4.5, 2.5, rt[3])
    c.ellipse(15.0, 9.8, 3.3, 1.6, rd[2])  # berry/meat broth inside
    c.px(14, 9, rd[4])
    c.px(16, 10, rt[5])
    # Carved bone ladle handle sticking out
    c.line(17, 9, 21, 6, cr[5])
    c.px(21, 7, cr[3])

    # Prop 2: Small clay pigment/grain cup on right (cx=31, cy=10)
    c.ellipse(31.0, 11.0, 3.0, 2.0, rt[2])
    c.ellipse(31.0, 10.0, 2.8, 1.7, rt[4])
    c.ellipse(31.0, 9.6, 1.8, 1.0, cr[4])

    # Prop 3: Chipped obsidian table knife between bowls (x=23..26, y=11..14)
    c.line(23, 13, 25, 11, kr[1])
    c.px(24, 11, kr[5])
    c.line(25, 13, 27, 14, cd[4])

    c.outline_silhouette(st[0], 2, 4, 45, 29)
    c.shadow_under(6, 41, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-hut-stl (1x1 = 16x16, Class C)
# Compact bone-and-branch stool topped with stitched rawhide cushion.
# ---------------------------------------------------------------------------
def make_hut_stl() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    dw = R["darkwood"]
    wd = R["wood"]
    cr = R["cream"]
    ch = R["cha"]
    ak = R["aka"]

    # Three sturdy bone-and-branch legs (y=8..14)
    # Left bone leg
    c.line(4, 8, 3, 13, cr[2])
    c.line(5, 8, 4, 13, cr[4])
    c.px(3, 13, cr[5])  # knuckle joint foot
    # Right bone leg
    c.line(11, 8, 12, 13, cr[3])
    c.line(10, 8, 11, 13, cr[1])
    c.px(12, 13, cr[4])
    # Center-front wooden peg leg & horizontal branch stretcher
    c.vline(7, 9, 14, wd[2])
    c.vline(8, 9, 14, wd[4])
    c.hline(4, 11, 11, wd[3])
    # Sinew tie knots
    c.px(4, 11, ak[4])
    c.px(11, 11, ak[3])

    # Plump stitched rawhide seat cushion (3/4 top y=2..7, side skirt y=7..9)
    c.ellipse(7.5, 6.2, 5.2, 3.2, ch[2])
    c.ellipse(7.5, 5.2, 5.0, 2.8, ch[4])
    c.ellipse(7.2, 4.6, 3.8, 1.9, ch[5])
    c.hline(5, 9, 3, ch[6])
    # Visible pale sinew stitch dashes around cushion rim
    for sx, sy in ((4, 6), (6, 7), (9, 7), (11, 6), (5, 4), (10, 4)):
        c.px(sx, sy, cr[5])

    c.outline_silhouette(dw[0], 1, 1, 14, 14)
    c.shadow_under(3, 12, 14, 15, dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-hut-mat (3x2 = 48x32, Class B, decal: true)
# Flat woven cattail-reed floor mat with red ochre spiral weave.
# ---------------------------------------------------------------------------
def make_hut_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sw = R["straw"]
    yl = R["yellow"]
    rt = R["rooftile"]
    rd = R["red"]
    wd = R["wood"]

    cx, cy = 23.5, 15.5
    rx, ry = 20.0, 12.0

    # Flat ground-hugging 1px reed border rim (no tall vertical wall!)
    c.ellipse(cx, cy + 0.6, rx + 0.5, ry + 0.5, sw[0])
    c.ellipse(cx, cy, rx, ry, sw[2])
    c.ellipse(cx, cy, rx - 1.2, ry - 1.0, sw[3])

    # Woven cattail checker-twill texture + Archimedean red-ochre spiral weave
    for y in range(3, 29):
        for x in range(3, 45):
            dx = (x - cx) / (rx - 1.5)
            dy = (y - cy) / (ry - 1.2)
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Base cattail reed basketweave
                cell = ((x // 2) + (y // 2)) % 2
                if cell == 0:
                    col = sw[4] if (x % 2 == 0) else sw[3]
                else:
                    col = yl[3] if (y % 2 == 0) else sw[2]

                # Concentric braided border ring near outer edge
                r = math.sqrt(r2)
                if 0.80 <= r <= 0.90:
                    col = rt[3] if ((x + y) % 2 == 0) else rd[2]
                else:
                    # Red-ochre spiral band in center
                    ang = math.atan2(dy, dx)  # -pi..pi
                    turns = r * 2.6 - (ang / (2.0 * math.pi))
                    frac = turns - math.floor(turns)
                    if r < 0.72 and 0.18 <= frac <= 0.44:
                        col = rd[3] if ((x + y) % 2 == 0) else rt[4]
                    elif r < 0.14:
                        col = rd[4]
                c.px(x, y, col)

    # Short flat frayed reed fringe knots along left and right ends only
    for fy in range(10, 22, 2):
        dx_edge = int(round(math.sqrt(max(0.0, 1.0 - ((fy - cy) / ry) ** 2)) * rx))
        lx = int(round(cx - dx_edge))
        rx_pt = int(round(cx + dx_edge))
        c.hline(lx - 2, lx - 1, fy, sw[4])
        c.px(lx - 3, fy, sw[1])
        c.hline(rx_pt + 1, rx_pt + 2, fy, sw[3])
        c.px(rx_pt + 3, fy, wd[2])

    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-hut-rug (3x3 = 48x48, Class B, decal: true)
# Shaggy dark-brown mammoth pelt spread flat across earthen hut floor.
# ---------------------------------------------------------------------------
def make_hut_rug() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    cd = R["cedar"]

    # Flat splayed mammoth pelt silhouette (head/trunk top, 4 splayed leg flaps, tail bottom)
    body_pts = [
        (20, 4), (27, 4),          # head / crown flap
        (30, 8), (39, 6), (43, 10), (37, 16),  # front-right leg pelt
        (38, 23), (38, 29),
        (43, 36), (39, 41), (31, 37),          # rear-right leg pelt
        (26, 43), (24, 45), (21, 43),          # tail flap
        (16, 37), (8, 41), (4, 36),            # rear-left leg pelt
        (9, 29), (9, 23),
        (10, 16), (4, 10), (8, 6), (17, 8),    # front-left leg pelt
    ]
    # 1px flat hide ground edge
    c.poly([(x, y + 1) for (x, y) in body_pts], dw[0])
    c.poly(body_pts, dw[2])

    # Inner thick shaggy wool body
    inner_pts = [
        (21, 6), (26, 6),
        (29, 10), (38, 8), (40, 11), (35, 16),
        (36, 23), (36, 29),
        (40, 36), (38, 39), (30, 35),
        (25, 41), (22, 41),
        (17, 35), (9, 39), (7, 36),
        (11, 29), (11, 23),
        (12, 16), (7, 11), (9, 8), (18, 10),
    ]
    c.poly(inner_pts, wd[2])

    # Directional shaggy fur locks radiating outward from spine (zero flat noise!)
    for y in range(7, 41):
        for x in range(7, 41):
            if c.get_alpha(x, y) == 255:
                dist_spine = abs(x - 23.5)
                tuft = ((x * 3 + y * 5) % 11)
                if dist_spine < 2.0 and 10 <= y <= 38:
                    # Dark dorsal mammoth ridge along spine
                    c.px(x, y, dw[1] if (y % 2 == 0) else wd[1])
                elif dist_spine < 9.0:
                    if tuft in (0, 1):
                        c.px(x, y, ch[3])
                    elif tuft in (2, 3):
                        c.px(x, y, wd[3])
                    elif tuft == 4 and x < 24 and y < 26:
                        c.px(x, y, ch[4])
                else:
                    if tuft == 0:
                        c.px(x, y, wd[4])
                    elif tuft == 5:
                        c.px(x, y, dw[1])

    # Ragged shaggy fur tufts breaking outer contour cleanly
    tufts = [
        (6, 9), (5, 12), (9, 19), (8, 26), (5, 34), (11, 40),
        (41, 9), (42, 12), (38, 19), (39, 26), (42, 34), (36, 40),
        (22, 3), (25, 3), (24, 44),
    ]
    for tx, ty in tufts:
        c.px(tx, ty, wd[2])
        c.px(tx, ty + 1, dw[0])

    # Subtle tanned hide stitching repair patch on left shoulder
    c.line(15, 15, 18, 18, cd[4])
    for sx, sy in ((16, 15), (15, 16), (17, 16), (18, 17)):
        c.px(sx, sy, cd[5])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-hut-bsk (2x2 = 32x32, Class B)
# Plump coiled-reed storage basket bound with vine cords and stone lid.
# ---------------------------------------------------------------------------
def make_hut_bsk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    sw = R["straw"]
    yl = R["yellow"]
    md = R["midori"]
    st = R["stone"]
    cr = R["cream"]

    # Plump barrel-shaped coiled reed basket body (y=10..27)
    for y in range(10, 28):
        t = (y - 10) / 17.0
        bulge = math.sin(t * math.pi) * 2.8
        hw = int(round(7.5 + bulge))
        cx = 15.5
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        # Coiled horizontal reed ring shading (left lit, right shaded)
        is_groove = (y % 2 == 1)
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(hw, 1)
            if is_groove:
                col = sw[1] if nx > 0.2 else sw[2]
            else:
                if nx < -0.45:
                    col = sw[3]
                elif nx < 0.15:
                    col = sw[5] if y < 18 else sw[4]
                elif nx < 0.55:
                    col = yl[3]
                else:
                    col = sw[1]
                # Vertical coil stitch ticks
                if (x + (y // 2)) % 4 == 0 and abs(nx) < 0.75:
                    col = yl[2] if nx < 0 else sw[2]
            c.px(x, y, col)

    # Crisscrossed green-brown twisted vine binding cords around belly
    c.line(8, 14, 23, 24, md[2])
    c.line(8, 15, 23, 25, md[4])
    c.line(23, 14, 8, 24, md[2])
    c.line(23, 15, 8, 25, md[3])
    # Side vine carry loops
    for lx in (5, 26):
        c.vline(lx, 15, 19, md[3])
        c.px(lx, 14, md[4])

    # Chipped flat granite/slate disc lid on top in 3/4 view (cx=15.5, cy=9.5)
    c.ellipse(15.5, 10.5, 8.8, 3.8, st[1])
    c.ellipse(15.5, 9.5, 8.6, 3.5, st[3])
    c.ellipse(15.0, 9.0, 6.8, 2.5, st[4])
    c.hline(10, 19, 7, st[6])
    # Bone toggle handle lashed to center of stone lid
    c.hline(13, 18, 8, cr[5])
    c.hline(13, 18, 9, cr[3])
    c.vline(15, 7, 10, md[3])
    c.vline(16, 7, 10, md[4])

    c.outline_silhouette(dw[0], 3, 4, 28, 28)
    c.shadow_under(7, 24, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-hut-rck (2x3 = 32x48, Class A)
# Forked antler-and-cedar rack holding folded animal hides and shell necklaces.
# ---------------------------------------------------------------------------
def make_hut_rck() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["stone"]
    cr = R["cream"]
    ch = R["cha"]
    tl = R["teal"]
    rt = R["rooftile"]

    # Weighted cross-log & river-cobble base (y=38..44)
    c.line(7, 43, 24, 39, wd[2])
    c.line(7, 42, 24, 38, cd[4])
    c.line(8, 39, 23, 43, wd[1])
    c.line(8, 38, 23, 42, wd[3])
    # Cobble stones stabilizing post base
    for sx, sy, rx, ry in ((12, 41, 3.0, 2.0), (19, 42, 3.2, 2.0), (15, 43, 2.8, 1.8)):
        c.ellipse(sx, sy, rx, ry, st[2])
        c.ellipse(sx - 0.4, sy - 0.4, rx - 0.8, ry - 0.6, st[4])

    # Central upright debarked cedar pole (x=14..17, y=10..41)
    c.rect(14, 10, 17, 41, wd[1])
    c.vline(15, 10, 40, cd[4])
    c.vline(16, 10, 40, wd[3])
    # Forked wooden lower pegs
    c.line(14, 24, 8, 19, wd[2])
    c.line(14, 23, 8, 18, cd[4])
    c.line(17, 25, 24, 20, wd[2])
    c.line(17, 24, 24, 19, cd[3])

    # Spreading stag antler crown lashed to top of pole (y=3..14)
    # Left antler beam & tines
    c.thick_line(14, 12, 7, 7, 1, cr[3])
    c.line(7, 7, 5, 3, cr[5])
    c.line(9, 9, 8, 4, cr[5])
    c.line(11, 10, 11, 5, cr[4])
    # Right antler beam & tines
    c.thick_line(17, 12, 24, 7, 1, cr[2])
    c.line(24, 7, 26, 3, cr[5])
    c.line(22, 9, 23, 4, cr[4])
    c.line(20, 10, 20, 5, cr[5])
    # Sinew & ochre lashing knot at antler crown
    c.rect(13, 11, 18, 14, rt[3])
    c.hline(14, 17, 12, rt[5])

    # Heavy folded spotted animal hide draped over left peg/branch (x=5..15, y=17..33)
    c.poly([(6, 18), (14, 18), (15, 31), (11, 34), (6, 32)], ch[2])
    c.poly([(7, 19), (13, 19), (14, 30), (11, 33), (7, 31)], ch[5])
    c.vline(8, 19, 30, ch[6])
    # Fold crease & fur spots + creamy shearling collar trim
    c.vline(11, 20, 32, ch[3])
    c.hline(7, 13, 18, cr[5])
    for fx, fy in ((9, 22), (12, 25), (8, 28), (12, 29)):
        c.px(fx, fy, dw[1])
        c.px(fx + 1, fy, ch[3])

    # Dangling shell-and-fang necklaces hanging from right antler & peg (x=19..26, y=9..29)
    # Upper shell loop on antler
    for nx, ny, col in ((21, 11, rt[4]), (22, 13, tl[4]), (23, 15, cr[6]), (24, 13, tl[5]), (25, 10, rt[4])):
        c.px(nx, ny, col)
    # Longer turquoise river-shell & predator-fang necklace on lower right peg
    c.vline(21, 21, 27, rt[3])
    c.vline(24, 20, 27, rt[3])
    c.hline(22, 23, 28, rt[4])
    for by in (22, 25):
        c.px(21, by, tl[4])
        c.px(24, by, tl[5])
    c.vline(22, 29, 31, cr[5])  # hanging white fang pendant
    c.px(23, 29, cr[4])

    c.outline_silhouette(dw[0], 3, 2, 28, 45)
    c.shadow_under(7, 25, 44, 46, dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-hut-crg (2x2 = 32x32, Class B)
# A-frame birch branches suspending a soft fur-lined rawhide cradle.
# ---------------------------------------------------------------------------
def make_hut_crg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    cd = R["cedar"]
    wd = R["wood"]
    ch = R["cha"]
    cr = R["cream"]
    ak = R["aka"]
    rt = R["rooftile"]

    # Back A-frame legs (darker birch)
    c.line(8, 6, 4, 25, cd[2])
    c.line(8, 6, 12, 24, wd[2])
    c.line(23, 6, 19, 24, wd[2])
    c.line(23, 6, 27, 25, cd[2])

    # Top horizontal birch ridgepole (x=6..25, y=6..7)
    c.hline(6, 25, 6, cd[6])
    c.hline(6, 25, 7, cd[4])
    for bx in (10, 15, 20):
        c.px(bx, 6, dw[2])  # dark birch bark lenticels

    # Braided rawhide suspension ropes (x=10..11, 20..21)
    c.line(10, 8, 11, 14, ak[4])
    c.line(21, 8, 20, 14, ak[4])
    # Small bone rattle charm hanging from center of ridgepole
    c.vline(15, 8, 10, rt[4])
    c.px(15, 11, cr[6])
    c.px(16, 11, cr[4])

    # Suspended curved rawhide hammock cradle (x=8..23, y=13..24)
    c.ellipse(15.5, 18.5, 8.2, 5.2, ch[2])
    c.ellipse(15.5, 17.8, 7.8, 4.6, ch[4])
    # Fluffy ivory/cream fur lining visible inside top opening of cradle (3/4 top plane)
    c.ellipse(15.5, 15.8, 6.6, 2.8, cr[3])
    c.ellipse(15.5, 15.4, 5.6, 2.1, cr[5])
    for fx in range(10, 22, 2):
        c.px(fx, 14, cr[6])
        c.px(fx + 1, 18, cr[5])  # sinew lacing stitches along cradle rim
    # Warm ochre blanket tucked inside cradle
    c.ellipse(16.8, 16.0, 3.2, 1.5, rt[4])
    c.px(16, 15, rt[5])

    # Front A-frame pale birch legs (drawn in front of cradle ends)
    for top_x, foot_L, foot_R in ((8, 3, 12), (23, 19, 28)):
        c.line(top_x, 5, foot_L, 27, cd[5])
        c.line(top_x + 1, 5, foot_L + 1, 27, cd[3])
        c.line(top_x, 5, foot_R, 27, cd[4])
        c.line(top_x - 1, 5, foot_R - 1, 27, wd[3])
        # Birch bark lenticel marks
        for ly in (11, 17, 23):
            lx = int(round(top_x + (foot_L - top_x) * (ly - 5) / 22.0))
            c.px(lx, ly, dw[1])
        # Ochre rawhide lashing at apex
        c.rect(top_x - 1, 5, top_x + 1, 7, rt[3])
        c.px(top_x, 6, rt[5])

    c.outline_silhouette(dw[0], 1, 3, 30, 29)
    c.shadow_under(3, 28, 28, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-hut-shr (2x2 = 32x32, Class B)
# Low stone-and-antler alcove shelf holding ochre pebbles, fangs, and beeswax lamp.
# ---------------------------------------------------------------------------
def make_hut_shr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    st = R["stone"]
    fl = R["flagstone"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]
    rt = R["rooftile"]
    og = R["orange"]

    # Base plinth stone slab (y=23..27)
    c.chamfer_rect(4, 23, 27, 27, 1, st[1])
    c.chamfer_rect(5, 23, 26, 25, 1, st[3])
    c.hline(6, 25, 23, st[5])

    # Upright side slate pillars & recessed stone back wall (y=9..23)
    c.rect(7, 10, 24, 23, fl[1])
    c.rect(5, 10, 8, 23, st[2])
    c.vline(6, 11, 22, st[4])
    c.rect(23, 10, 26, 23, st[2])
    c.vline(24, 11, 22, st[3])

    # Mid-level altar shelf slab (3/4 top y=15..18, front rim y=19)
    c.rect(4, 15, 27, 19, st[2])
    c.rect(5, 15, 26, 17, st[4])
    c.hline(5, 26, 15, st[6])

    # Twin curved deer antlers framing alcove arch (y=3..14)
    c.thick_line(6, 11, 10, 5, 1, cr[3])
    c.line(10, 5, 14, 4, cr[5])
    c.line(8, 8, 6, 4, cr[5])
    c.thick_line(25, 11, 21, 5, 1, cr[2])
    c.line(21, 5, 17, 4, cr[5])
    c.line(23, 8, 25, 4, cr[4])
    # Red-ochre spiral keystone pebble mounted between antler tips
    c.ellipse(15.5, 7.5, 2.8, 2.8, st[3])
    c.px(15, 7, rd[4])
    c.px(16, 7, cr[6])
    c.px(15, 8, rd[3])

    # Shelf items on mid shelf (y=11..16):
    # 1) Left: Painted red-ochre clan pebbles
    c.ellipse(9.5, 14.5, 2.2, 1.6, rd[3])
    c.px(9, 14, rd[5])
    c.px(10, 14, cr[6])
    c.ellipse(12.5, 15.2, 1.5, 1.2, rt[4])

    # 2) Center: Trio of curved white predator fangs on rawhide pad
    c.hline(14, 18, 16, rt[2])
    for fx in (14, 16, 18):
        c.vline(fx, 13, 15, cr[5])
        c.px(fx, 12, cr[6])

    # 3) Right: Stone-cup beeswax lamp body
    c.ellipse(22.0, 15.0, 2.4, 1.5, st[1])
    c.ellipse(22.0, 14.2, 2.0, 1.1, yl[4])  # melted beeswax pool

    # Lower alcove offerings (y=20..23): stacked river stones & bone charm
    c.ellipse(12.0, 22.0, 2.5, 1.4, st[4])
    c.hline(17, 21, 22, cr[4])
    c.px(19, 21, rd[4])

    # Outline first, THEN draw glowing beeswax flame & warm highlights!
    c.outline_silhouette(st[0], 2, 2, 29, 29)
    c.shadow_under(4, 27, 28, 30, dw[0])

    # Glowing beeswax flame & warm halo highlights (drawn AFTER outlining)
    c.px(22, 13, og[3])
    c.px(22, 12, og[5])
    c.px(22, 11, rt[6])  # bright hot flame tip
    c.px(21, 12, og[4])
    c.px(23, 13, og[2])
    c.px(21, 14, yl[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-hut-thr", 3, 3, "Class A", make_hut_thr),
    ("ph-w01-hut-bed", 3, 2, "Class B", make_hut_bed),
    ("ph-w01-hut-tbl", 3, 2, "Class B", make_hut_tbl),
    ("ph-w01-hut-stl", 1, 1, "Class C", make_hut_stl),
    ("ph-w01-hut-mat", 3, 2, "Class B (decal)", make_hut_mat),
    ("ph-w01-hut-rug", 3, 3, "Class B (decal)", make_hut_rug),
    ("ph-w01-hut-bsk", 2, 2, "Class B", make_hut_bsk),
    ("ph-w01-hut-rck", 2, 3, "Class A", make_hut_rck),
    ("ph-w01-hut-crg", 2, 2, "Class B", make_hut_crg),
    ("ph-w01-hut-shr", 2, 2, "Class B", make_hut_shr),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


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
    cell_w, cell_h = 320, 356
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 19, 24, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Prehistoric Tribal Village - Batch ph01_b01 Chieftain Hut Furniture (4x QA | prehistoric.json)",
        fill=(240, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(34, 29, 36, 255),
            outline=(78, 66, 74, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 260
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (50, 44, 52, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(60, 53, 62, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 70, 82, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 70, 82, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 98, 104, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        # Strict check: 1x inset box must stay cleanly outside 4x sprite box
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(46, 40, 48, 255), outline=(118, 102, 108, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(182, 166, 160, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("ph01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
