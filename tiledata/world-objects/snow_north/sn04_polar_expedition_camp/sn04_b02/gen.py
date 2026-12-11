#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN04 batch sn04_b02.

Slug: sn04_polar_expedition_camp / Batch: sn04_b02
Title: 개썰매·순록 썰매·스키·설피·얼음 도끼 거치대 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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
# 1. sn-w04-veh-dog (4x2 = 64x32, Class B)
# Curved-bow birch dog sled lashed with rawhide, carrying red gear bag and rear handlebar.
# ---------------------------------------------------------------------------
def make_veh_dog() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ch = R["cha"]
    yl = R["yellow"]
    wd = R["wood"]
    dw = R["darkwood"]
    rd = R["red"]
    mp = R["maple"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Back birch runner (y=21, curving up at bow x=48..58 -> y=13)
    c.hline(5, 48, 21, wd[3])
    c.line(48, 21, 56, 17, wd[3])
    c.line(56, 17, 58, 13, ch[4])
    # Back runner stanchions
    for sx in (14, 24, 34, 44):
        c.vline(sx, 14, 21, wd[2])

    # Rear musher handlebar arch (back upright x=11, front upright x=9, hoop y=4..7)
    c.line(12, 5, 14, 21, wd[3])
    c.line(9, 6, 11, 26, ch[5])
    c.line(10, 6, 12, 26, ch[6])
    # Leather-wrapped top handlebar grip & steel snow-brake claw between runners
    c.hline(9, 13, 5, dw[2])
    c.hline(10, 12, 4, dw[3])
    c.line(8, 22, 6, 26, st[3])
    c.px(6, 27, st[5])

    # Slatted 3/4 birch basket bed (x=12..50, y=13..20)
    c.poly([(13, 13), (49, 13), (47, 19), (11, 19)], ch[5])
    for sy in (14, 16, 18):
        c.hline(12, 48, sy, yl[4] if sy == 14 else ch[6])
    # Curved steam-bent brush-bow hoop at front (x=47..59, y=12..24)
    c.thick_line(49, 13, 59, 17, 0.9, ch[6])
    c.thick_line(59, 17, 48, 25, 0.9, ch[5])
    c.px(59, 16, yl[5])

    # Plump crimson expedition gear bag lashed inside sled basket (x=15..45, y=8..18)
    c.chamfer_rect(15, 9, 45, 18, 2, mp[2])
    c.chamfer_rect(16, 8, 44, 17, 2, rd[3])
    c.chamfer_rect(17, 8, 42, 14, 2, rd[4])
    c.hline(19, 39, 9, rd[5])
    # Rolled cream sleeping pad strapped on top-left of bag (x=16..26, y=6..10)
    c.chamfer_rect(16, 6, 26, 10, 1, yl[4])
    c.hline(17, 25, 6, yl[5])
    # Crisscross rawhide tie-down lashings over cargo bag
    for lx in (20, 28, 36, 42):
        c.line(lx - 2, 8, lx + 2, 18, yl[4])
        c.line(lx + 2, 8, lx - 2, 18, ch[5])

    # Front birch runner & vertical stanchions (y=25..26, steel runner shoe at y=27)
    for sx in (12, 22, 32, 42):
        c.vline(sx, 18, 25, ch[5])
        c.px(sx, 19, dw[2])  # rawhide lashing knot
        c.px(sx, 25, dw[2])
    # Top side-rail of sled basket
    c.hline(11, 48, 18, ch[6])
    c.hline(11, 48, 19, wd[3])
    # Front runner blade + steel shoe + rear musher footboard (x=4..11)
    c.hline(4, 48, 25, ch[6])
    c.hline(4, 47, 26, ch[4])
    c.hline(5, 46, 27, st[4])
    # Coiled rawhide tow-bridle at bow + snow spray under runner
    c.ellipse(55.5, 22.0, 2.5, 1.8, yl[4])
    c.hline(44, 51, 27, wh[5])
    c.hline(6, 12, 27, cw[4])

    c.outline_silhouette(ik[0], 2, 2, 61, 29)
    c.shadow_under(6, 52, 28, 29, cw[0])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w04-veh-rnd (4x2 = 64x32, Class B)
# Ornate crimson-painted Nordic sleigh with curled runners, fur seat, and brass bells.
# ---------------------------------------------------------------------------
def make_veh_rnd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ik = R["ink"]

    # Ornate curled iron-and-wood runners (back y=22, front y=26, front spiral scroll x=49..59)
    c.hline(8, 49, 22, wd[2])
    for sx in (16, 30, 44):
        c.vline(sx, 19, 25, wd[2])
        c.vline(sx + 1, 19, 25, ch[5])

    # Sculpted Nordic crimson sleigh body (x=9..52, y=6..22)
    # High curved backrest on left (x=8..20, y=5..19) + swept swan-neck bow on right (x=42..53, y=8..20)
    body_pts = [
        (8, 7), (15, 5), (21, 11), (41, 11), (48, 7), (53, 10),
        (50, 20), (43, 22), (14, 22), (9, 17),
    ]
    c.poly(body_pts, mp[2])
    inner_pts = [
        (9, 8), (15, 6), (21, 12), (41, 12), (48, 8), (51, 10),
        (49, 19), (42, 21), (15, 21), (10, 16),
    ]
    c.poly(inner_pts, rd[3])

    # Fluffy reindeer-fur pelts draped generously across the interior bench & over side rim
    c.ellipse(27.5, 11.5, 11.5, 3.8, ch[5])
    c.ellipse(26.5, 11.0, 9.5, 3.0, wh[5])
    c.hline(18, 34, 10, wh[6])
    # Shaggy fur overhang skirt over front sleigh gunwale (x=21..35, y=12..16)
    for fx in range(21, 36):
        fh = 15 + (fx % 2)
        c.vline(fx, 12, fh, wh[5] if (fx % 3 != 0) else cw[3])
        c.px(fx, 12, wh[6])

    # Painted golden Nordic folk scrollwork & trim rails along crimson side panel
    c.line(10, 8, 15, 6, og[4])
    c.hline(21, 41, 12, og[4])
    c.line(41, 12, 48, 8, og[5])
    c.hline(16, 42, 20, og[3])
    # Gold rosemaling flourishes on side panel
    for gx in (15, 25, 33, 41):
        c.px(gx, 17, og[5])
        c.px(gx + 1, 16, yl[5])
        c.px(gx + 2, 17, og[4])

    # Front runner blade with tight swan-scroll curl at bow (x=7..59)
    c.hline(7, 50, 26, ch[5])
    c.hline(7, 49, 27, st[4])
    # Curled scroll at front (cx=55, cy=18)
    c.thick_line(50, 26, 58, 20, 0.9, ch[5])
    c.thick_line(58, 20, 57, 13, 0.9, ch[6])
    c.ellipse_ring(55.0, 15.5, 2.6, 2.4, og[4], steps=24)
    c.px(55, 15, yl[5])
    # Rear runner curl tip
    c.line(7, 26, 5, 23, ch[5])
    c.px(5, 22, og[4])

    # String of gleaming brass sleigh bells along bow strap (x=45..54)
    for bx, by in ((46, 13), (49, 15), (52, 17)):
        c.rect(bx, by, bx + 1, by + 1, og[4])
        c.px(bx, by, yl[5])

    c.outline_silhouette(ik[0], 3, 3, 61, 29)
    c.shadow_under(8, 51, 28, 29, cw[0])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w04-veh-crg (4x3 = 64x48, Class B)
# Heavy wide-runner expedition freight sled piled with strapped supply crates and oil drums.
# ---------------------------------------------------------------------------
def make_veh_crg() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    nv = R["navy"]
    rd = R["red"]
    ms = R["moss"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Heavy wide timber freight runners & steel gusset brackets (y=32..42)
    # Back wide runner
    c.rect(7, 34, 52, 36, wd[2])
    c.line(52, 35, 58, 30, wd[3])
    # Heavy slatted freight platform deck (x=8..53, y=26..34)
    c.poly([(10, 26), (53, 26), (50, 33), (7, 33)], cd[4])
    c.hline(7, 50, 33, wd[3])
    c.hline(7, 50, 34, wd[1])

    # Cargo 1: Two stacked expedition wooden crates on left/center (x=10..33, y=13..31)
    # Large bottom crate (x=10..32, y=17..31)
    c.rect(10, 17, 32, 31, ch[4])
    c.rect(10, 17, 32, 21, ch[6])  # 3/4 top face
    c.hline(10, 32, 17, yl[5])
    c.frame(10, 21, 32, 31, wd[2])
    c.line(11, 22, 31, 30, wd[3])  # diagonal crate brace
    # Iron corner plates & dark stencil bands
    for cx_p in (10, 31):
        c.rect(cx_p, 21, cx_p + 1, 22, kr[2])
        c.rect(cx_p, 30, cx_p + 1, 31, kr[2])
    c.hline(14, 22, 25, kr[2])

    #Cargo 2: Two upright ribbed steel oil/kerosene drums on right (x=33..50, y=11..31)
    # Back crimson fuel drum (x=41..50, y=10..28)
    c.rect(41, 12, 50, 28, rd[2])
    c.rect(42, 12, 47, 28, rd[3])
    c.vline(43, 12, 28, rd[4])
    c.ellipse(45.5, 12.0, 4.5, 1.8, rd[4])
    c.hline(41, 50, 17, rd[1])
    c.hline(41, 50, 23, rd[1])
    # Front navy kerosene drum (x=33..43, y=13..31)
    c.rect(33, 15, 43, 31, nv[2])
    c.rect(34, 15, 40, 31, nv[3])
    c.vline(35, 15, 31, nv[4])
    c.ellipse(38.0, 15.0, 5.0, 2.0, nv[4])
    c.hline(33, 43, 20, nv[5])  # steel rolling hoop
    c.hline(33, 43, 26, nv[5])
    # Fresh snow cap on drum tops
    c.ellipse(37.5, 14.5, 3.5, 1.2, wh[6])
    c.ellipse(45.5, 11.5, 3.0, 1.0, wh[5])

    # Cargo 3: Folded olive-green tarpaulin bundle perched atop left crate (x=13..31, y=7..18)
    c.chamfer_rect(13, 8, 31, 18, 2, ms[2])
    c.chamfer_rect(14, 7, 30, 16, 2, ms[3])
    c.chamfer_rect(15, 7, 28, 12, 2, ms[4])
    c.hline(16, 26, 8, wh[5])  # snow dust on tarp ridge

    # Heavy hemp cargo tie-down ropes cinching entire load to sled deck
    for rx in (17, 26, 38):
        c.vline(rx, 8 if rx < 32 else 14, 33, yl[4])
        c.vline(rx + 1, 8 if rx < 32 else 14, 33, ch[4])
    c.line(13, 15, 49, 25, yl[4])

    # Front heavy wide timber runner + bolted steel brackets + towing chain (y=35..42)
    for bx in (12, 24, 36, 47):
        c.rect(bx, 34, bx + 2, 39, st[3])
        c.px(bx + 1, 36, st[5])
    c.rect(6, 39, 51, 41, ch[5])
    c.hline(6, 51, 39, ch[6])
    c.hline(6, 50, 42, st[4])
    # Heavy curved freight runner prow (x=50..58, y=32..41) + iron tow-chain
    c.thick_line(50, 40, 58, 33, 1.2, ch[5])
    c.line(51, 41, 59, 34, st[4])
    for cx_c, cy_c in ((55, 36), (57, 37), (59, 38), (60, 39)):
        c.px(cx_c, cy_c, kr[3])
    # Snow piled against runner prow
    c.hline(46, 54, 42, wh[6])
    c.hline(8, 16, 42, cw[4])

    c.outline_silhouette(ik[0], 3, 5, 62, 44)
    c.shadow_under(7, 53, 43, 44, cw[0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w04-veh-ski (2x3 = 32x48, Class A)
# Timber rack holding three pairs of curved ash Nordic skis and leather-basket poles.
# ---------------------------------------------------------------------------
def make_veh_ski() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    dw = R["darkwood"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Packed snow mound & timber A-frame ski rack base (x=3..28, y=22..44)
    c.ellipse(15.5, 41.5, 12.5, 3.8, cw[3])
    c.ellipse(15.5, 40.8, 11.5, 3.2, wh[5])

    # Back rack legs & lower timber trough (y=37..41)
    c.rect(5, 37, 25, 40, wd[2])
    c.hline(5, 25, 37, cd[4])
    c.line(6, 22, 4, 41, wd[3])
    c.line(24, 22, 26, 41, wd[2])
    # Notched horizontal crossbar rail at y=22..24 (back half before skis)
    c.rect(4, 22, 26, 24, wd[2])

    # Three pairs of tall curved Nordic skis standing upright (x=7..10, 13..16, 19..22, y=4..39)
    ski_specs = [
        (7, sw[5], sw[3], rd[4]),   # Pair 1: pale ash with red tip stripe
        (13, ch[6], ch[4], yl[5]),  # Pair 2: oiled birch with gold crest
        (19, rd[4], rd[2], wh[6]),  # Pair 3: crimson expedition racing skis
    ]
    for sx, c_hi, c_sh, c_acc in ski_specs:
        # Left ski of pair + right ski slightly offset
        c.vline(sx, 7, 39, c_hi)
        c.vline(sx + 1, 7, 39, c_sh)
        c.vline(sx + 2, 8, 39, c_hi)
        c.vline(sx + 3, 8, 39, wd[2])
        # Curved upturned Nordic ski tips at top (y=4..7)
        c.px(sx + 1, 6, c_hi)
        c.px(sx + 1, 5, c_acc)
        c.px(sx + 2, 4, c_hi)
        c.px(sx + 3, 6, c_hi)
        c.px(sx + 3, 5, c_acc)
        # Decorative stripe band below tip
        c.hline(sx, sx + 3, 10, c_acc)
        # Leather Kandahar toe-strap bindings at mid-height (y=26..28)
        c.rect(sx, 26, sx + 3, 28, dw[2])
        c.px(sx + 1, 27, st[5])

    # Front clamping rail of timber ski rack crossing in front of skis (y=21..22)
    c.hline(4, 26, 21, cd[5])
    c.hline(4, 26, 22, wd[3])
    # Front rack posts
    c.vline(5, 20, 41, cd[4])
    c.vline(25, 20, 41, wd[3])

    # Pair of bamboo/ash ski poles with round leather snow-baskets leaning at right (x=24..28, y=10..42)
    c.line(25, 11, 27, 41, yl[4])
    c.line(23, 12, 25, 41, ch[5])
    # Leather wrist straps at top handles
    c.rect(24, 10, 26, 12, dw[2])
    c.rect(22, 11, 24, 13, dw[3])
    # Circular rawhide snow-basket rings near pole tips (y=36..38)
    c.ellipse_ring(26.5, 37.0, 2.2, 1.3, ch[4], steps=18)
    c.ellipse_ring(24.5, 37.5, 2.0, 1.2, dw[2], steps=18)
    c.px(27, 42, st[5])
    c.px(25, 42, st[4])

    c.outline_silhouette(ik[0], 1, 2, 30, 45)
    c.shadow_under(5, 27, 43, 44, cw[0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w04-veh-shw (2x2 = 32x32, Class B)
# Low snowbank frame leaning traditional tear-drop rawhide snowshoes and crampon boots.
# ---------------------------------------------------------------------------
def make_veh_shw() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ch = R["cha"]
    yl = R["yellow"]
    wd = R["wood"]
    dw = R["darkwood"]
    rd = R["red"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Packed snowbank & low spruce leaning rail (x=3..28, y=16..28)
    c.ellipse(15.5, 24.5, 13.0, 4.2, cw[3])
    c.ellipse(15.5, 23.5, 12.2, 3.6, wh[5])
    c.hline(7, 22, 21, wh[6])
    # Low timber rest log behind snowshoes
    c.rect(4, 17, 25, 19, wd[3])
    c.hline(4, 25, 17, ch[5])

    # Helper to draw a teardrop rawhide snowshoe centered at (cx, top_y)
    def draw_snowshoe(cx_s: int, ty: int, bright: bool) -> None:
        rim_hi = ch[6] if bright else ch[5]
        rim_sh = ch[4] if bright else wd[3]
        # Woven rawhide mesh interior (ellipse x=cx-4..cx+4, y=ty+2..ty+15)
        for y in range(ty + 1, ty + 16):
            for x in range(cx_s - 4, cx_s + 5):
                dx = (x - cx_s) / 4.2
                dy = (y - (ty + 8.0)) / 7.0
                if dx * dx + dy * dy <= 0.88:
                    col = yl[4] if ((x + y) % 2 == 0) else ch[4]
                    c.px(x, y, col)
        # Bent-ash outer teardrop frame + pointed tail at bottom
        c.ellipse_ring(float(cx_s), ty + 8.0, 4.3, 7.0, rim_sh, steps=40)
        for y in range(ty + 2, ty + 14):
            c.px(cx_s - 4 if ty + 4 <= y <= ty + 12 else cx_s - 3, y, rim_hi)
        # Wooden crossbars & dark leather boot harness across middle
        c.hline(cx_s - 3, cx_s + 3, ty + 5, rim_hi)
        c.hline(cx_s - 3, cx_s + 3, ty + 11, rim_sh)
        c.rect(cx_s - 2, ty + 7, cx_s + 2, ty + 9, dw[2])
        # Traditional red wool pom-pom tufts on frame edge
        c.px(cx_s - 4, ty + 6, rd[4])
        c.px(cx_s + 4, ty + 6, rd[3])
        # Pointed lashed tail stem at bottom
        c.vline(cx_s, ty + 15, ty + 19, rim_hi)
        c.vline(cx_s + 1, ty + 15, ty + 19, rim_sh)
        c.px(cx_s, ty + 17, rd[3])

    # Back-right snowshoe & front-left snowshoe
    draw_snowshoe(15, 5, False)
    draw_snowshoe(9, 4, True)

    # Pair of heavy mountaineering boots with spiky steel crampons at right (x=19..28, y=16..26)
    # Back boot
    c.rect(23, 16, 26, 23, dw[2])
    c.hline(23, 26, 16, wh[4])
    c.rect(23, 22, 28, 24, dw[1])
    c.hline(23, 28, 24, st[4])
    # Front boot
    c.rect(19, 17, 22, 25, ch[3])
    c.vline(19, 18, 24, ch[5])
    c.hline(19, 22, 17, wh[6])  # shearling cuff
    c.rect(19, 23, 25, 25, dw[2])
    # Steel crampon frame & sharp front-points
    c.hline(19, 25, 25, st[5])
    for sx in (19, 21, 23, 25):
        c.px(sx, 26, st[6])
    c.px(26, 24, st[6])  # front ice-climbing spike

    c.outline_silhouette(ik[0], 1, 2, 30, 29)
    c.shadow_under(5, 27, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w04-veh-axe (2x2 = 32x32, Class B)
# Wooden camp stand displaying steel ice axes, coiled climbing rope, and iron pitons.
# ---------------------------------------------------------------------------
def make_veh_axe() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    sw = R["straw"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Sturdy timber tool stand: thick base block (x=4..27, y=20..26) + upright crossbar (y=11..13)
    c.chamfer_rect(4, 20, 27, 26, 1, wd[2])
    c.chamfer_rect(5, 20, 26, 23, 1, cd[4])
    c.hline(6, 25, 20, cd[5])
    # Side posts & upper notched tool rail
    c.rect(5, 10, 7, 24, wd[3])
    c.vline(5, 10, 23, cd[4])
    c.rect(24, 10, 26, 24, wd[2])
    c.rect(5, 11, 26, 13, wd[3])
    c.hline(5, 26, 11, cd[5])

    # Three forged-steel polar mountaineering ice axes (x=9, 14, 19, y=4..24)
    for idx, ax in enumerate((9, 14, 18)):
        ty = 4 + (idx % 2)
        # Straight ash wood shaft + steel bottom ferrule spike
        c.vline(ax, ty + 2, 23, ch[6])
        c.vline(ax + 1, ty + 2, 23, ch[4])
        c.px(ax, 24, st[5])
        # Forged steel head: flat adze on left, curved serrated pick on right
        c.hline(ax - 2, ax + 4, ty + 1, st[5])
        c.hline(ax - 2, ax + 3, ty + 2, st[3])
        c.px(ax - 2, ty + 2, st[6])  # adze blade edge
        c.px(ax + 4, ty + 2, st[4])  # curved pick tip
        c.px(ax + 5, ty + 3, st[5])
        c.px(ax, ty, st[6])
        # Red wrist-leash loop on middle axe
        if idx == 1:
            c.px(ax + 2, 15, rd[4])
            c.px(ax + 2, 16, rd[3])

    # Thick braided hemp alpine climbing rope coiled on right peg (x=20..28, y=10..22)
    c.ellipse(24.0, 16.5, 4.0, 5.5, sw[2])
    c.ellipse(24.0, 16.2, 3.4, 4.8, yl[4])
    c.ellipse(24.0, 16.2, 1.5, 2.5, wd[2])  # hollow center of coil
    # Rope strand twists & crimson whipping collar
    for ry in range(12, 21, 2):
        c.px(21, ry, yl[5])
        c.px(27, ry, sw[3])
    c.hline(21, 23, 15, rd[4])

    # Cluster of forged iron pitons & snap-ring hanging at front-left (x=6..12, y=14..19)
    c.px(7, 14, st[5])
    c.vline(6, 15, 18, kr[3])
    c.vline(8, 15, 19, st[4])
    c.px(6, 15, st[6])
    c.px(8, 15, st[6])

    # Fresh snow dust on base corners
    c.hline(4, 7, 26, wh[5])
    c.hline(23, 27, 26, cw[4])

    c.outline_silhouette(ik[0], 2, 2, 30, 28)
    c.shadow_under(5, 26, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w04-veh-kay (4x2 = 64x32, Class B)
# Sleek stretched-hide polar kayak resting on snow trestles with double-bladed paddle.
# ---------------------------------------------------------------------------
def make_veh_kay() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ch = R["cha"]
    yl = R["yellow"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Two snow-anchored wooden X-trestles supporting the kayak (x=16..21 and x=42..47, y=17..27)
    for tx in (18, 44):
        c.ellipse(float(tx), 26.5, 4.5, 1.8, cw[3])
        c.ellipse(float(tx), 26.0, 3.8, 1.3, wh[5])
        c.line(tx - 3, 17, tx + 3, 26, wd[3])
        c.line(tx + 3, 17, tx - 3, 26, cd[4])
        c.px(tx, 21, ch[6])

    # Sleek stretched-sealskin Inuit kayak hull (x=3..60, y=8..21)
    for x in range(3, 61):
        # Normalized hull position u in [-1..1]
        u = (x - 31.5) / 28.5
        # Tapering half-height & gentle sheer curve (upturned bow at right x=55..60 & stern at left)
        sheer = -3.8 * (u ** 4) - (1.2 * u if u > 0 else -0.6 * u)
        half_h = max(0.8, 4.6 * (1.0 - u * u) ** 0.65)
        cy = 15.2 + sheer
        y_top = int(round(cy - half_h))
        y_mid = int(round(cy))
        y_bot = int(round(cy + half_h * 0.85))
        for y in range(y_top, y_bot + 1):
            if y < y_mid:
                # 3/4 slanted top deck of stretched oiled hide
                col = yl[4] if (y == y_top and abs(u) < 0.85) else ch[6]
            elif y == y_mid:
                # Stitched longitudinal gunwale/chine seam
                col = wd[2] if (x % 2 == 0) else ch[4]
            else:
                # Shaded lower kayak hull
                col = ch[4] if y == y_mid + 1 else ch[2]
            c.px(x, y, col)

    # Center hide ridge seam along fore & aft decks + rawhide deck straps with bone toggles
    c.line(8, 13, 24, 13, ch[4])
    c.line(39, 13, 55, 11, ch[4])
    for dx in (16, 21, 42, 47):
        c.vline(dx, 11, 16, dw[2])
        c.px(dx + 1, 13, wh[6])  # carved bone toggle / harpoon rest

    # Bone tip caps on pointed bow & stern
    c.px(3, 11, wh[6])
    c.px(60, 9, wh[6])
    c.px(59, 10, yl[5])

    # Circular bentwood cockpit coaming ring in center (cx=31.5, cy=14.0, rx=5.5, ry=2.6)
    c.ellipse(31.5, 14.2, 5.6, 2.7, wd[2])
    c.ellipse(31.5, 13.8, 5.2, 2.3, ch[7])
    c.ellipse(31.5, 14.0, 3.8, 1.5, ik[1])

    # Long double-bladed spruce & bone-tipped paddle resting diagonally across front (x=11..52, y=20..25)
    c.line(12, 24, 51, 21, cd[5])
    c.line(12, 25, 51, 22, wd[3])
    # Left paddle blade (x=9..17, y=23..26)
    c.poly([(9, 24), (17, 23), (17, 26), (9, 26)], ch[6])
    c.vline(9, 24, 26, wh[6])  # bone blade edge guard
    c.px(19, 24, wh[5])  # drip ring
    # Right paddle blade (x=45..54, y=20..23)
    c.poly([(45, 21), (54, 20), (54, 23), (45, 23)], ch[6])
    c.vline(54, 20, 23, wh[6])
    c.px(43, 22, wh[5])

    c.outline_silhouette(ik[0], 1, 6, 62, 29)
    c.shadow_under(11, 51, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w04-veh-hrn (2x2 = 32x32, Class B)
# Driven timber post hung with braided sled-dog harnesses, gangline, and feeding bowls.
# ---------------------------------------------------------------------------
def make_veh_hrn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    st = R["steel"]
    ak = R["aka"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Trampled snow base around dog tether post
    c.ellipse(15.5, 24.5, 12.5, 4.2, cw[3])
    c.ellipse(15.5, 23.8, 11.5, 3.5, wh[5])

    # Stout driven spruce tether post (x=12..16, y=4..24) + horizontal side pegs
    c.rect(12, 5, 16, 24, wd[3])
    c.vline(12, 5, 23, cd[4])
    c.vline(13, 5, 23, cd[5])
    c.vline(16, 5, 23, wd[1])
    # Fresh snow cap atop post + wooden side pegs at y=9
    c.ellipse(14.0, 5.0, 2.6, 1.2, wh[6])
    c.hline(9, 19, 9, cd[4])
    c.hline(9, 19, 10, wd[2])
    # Iron tether ring bolted to post front
    c.px(14, 13, st[5])
    c.px(14, 14, st[3])

    # Left peg: Crimson-padded leather X-back sled-dog harness hanging down (x=6..12, y=9..21)
    c.thick_line(10, 9, 7, 16, 0.9, ch[5])
    c.thick_line(10, 9, 11, 18, 0.9, ch[4])
    # Padded crimson wool neck collar loops
    c.ellipse_ring(9.0, 13.5, 2.2, 2.8, rd[4], steps=20)
    c.line(7, 16, 11, 20, rd[3])
    c.line(11, 16, 7, 20, ch[5])
    c.px(9, 11, og[5])  # brass D-ring

    # Right peg: Coiled braided hemp gangline & second harness strap (x=16..23, y=9..20)
    c.ellipse(19.5, 14.5, 3.0, 4.2, ch[4])
    c.ellipse(19.5, 14.2, 2.4, 3.5, yl[4])
    c.ellipse(19.5, 14.2, 1.0, 1.8, wd[2])
    c.px(18, 11, og[4])  # brass snap hook
    c.line(17, 17, 13, 23, yl[3])  # lead line trailing to snow

    # Two tin dog-feeding bowls sitting in snow at base (left empty/snowy, right filled with pemmican meat)
    # Left tin bowl (x=5..11, y=22..25)
    c.chamfer_rect(5, 22, 11, 25, 1, st[3])
    c.hline(6, 10, 22, st[5])
    c.hline(7, 9, 23, wh[6])
    # Right tin bowl with red-brown pemmican chunks (x=18..26, y=21..26)
    c.chamfer_rect(18, 22, 26, 26, 1, st[3])
    c.hline(19, 25, 22, st[6])
    c.ellipse(22.0, 22.0, 2.8, 1.2, ak[3])
    c.px(21, 21, ak[5])
    c.px(23, 22, ak[4])

    c.outline_silhouette(ik[0], 2, 2, 29, 29)
    c.shadow_under(6, 26, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w04-veh-tob (3x2 = 48x32, Class B)
# Flat steam-curled birch toboggan strapped with bundled tent canvas and rope.
# ---------------------------------------------------------------------------
def make_veh_tob() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    yl = R["yellow"]
    wd = R["wood"]
    cr = R["cream"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Flat multi-slat birch toboggan bed in 3/4 view (x=5..37, y=18..26)
    c.poly([(7, 18), (37, 18), (35, 26), (4, 26)], ch[5])
    # Individual birch slats & side cleats
    for sy in (19, 21, 23, 25):
        c.hline(5, 36, sy, yl[4] if sy in (19, 23) else ch[6])
    c.hline(4, 35, 26, wd[3])
    for cx_b in (9, 18, 27, 34):
        c.line(cx_b, 18, cx_b - 2, 26, wd[3])

    # Signature wide steam-curled birch J-hood curling up & back at right bow (x=34..43, y=8..25)
    # Back edge of hood -> front edge of hood
    hood_pts = [
        (36, 18), (40, 15), (41, 10), (38, 8),
        (36, 9), (39, 11), (38, 15), (34, 25),
        (37, 25), (42, 19), (43, 12), (40, 8),
    ]
    c.poly(hood_pts, ch[5])
    # Crisp curved birch slats over the J-hood curl
    c.thick_line(35, 25, 42, 18, 1.2, ch[6])
    c.thick_line(42, 18, 42, 11, 1.2, yl[4])
    c.thick_line(42, 11, 38, 8, 1.1, yl[5])
    c.thick_line(38, 8, 35, 11, 0.9, ch[4])
    # Side rawhide stay-cords holding the J-curl tension
    c.line(35, 11, 31, 18, wd[2])
    c.line(37, 9, 33, 18, yl[3])

    # Bundled cream-and-red expedition tent canvas & poles strapped atop toboggan (x=7..33, y=10..22)
    # Protruding wooden tent pole tips at rear left (x=4..9, y=13..16)
    c.hline(3, 9, 13, ch[6])
    c.hline(4, 9, 15, wd[3])
    # Rolled heavy canvas bundle
    c.chamfer_rect(8, 11, 33, 22, 2, cr[3])
    c.chamfer_rect(9, 10, 32, 20, 2, cr[5])
    c.hline(10, 30, 11, cr[6])
    # Red expedition stripe band & leather end-cap on rolled tent
    c.rect(25, 10, 29, 21, rd[3])
    c.vline(26, 10, 20, rd[4])
    c.vline(29, 11, 21, mp[2])
    # Diamond-hitch hemp lashing & coiled tow-rope atop bundle
    for lx in (13, 19, 24):
        c.line(lx - 1, 10, lx + 1, 22, yl[4])
        c.line(lx + 1, 10, lx - 1, 22, ch[4])
    c.ellipse(16.5, 14.0, 3.2, 1.6, yl[4])
    c.px(16, 13, yl[5])

    # Snow spray under curved bow
    c.hline(34, 40, 26, wh[6])
    c.hline(6, 13, 27, cw[4])

    c.outline_silhouette(ik[0], 1, 6, 45, 29)
    c.shadow_under(5, 39, 27, 28, cw[0])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w04-veh-rpr (3x2 = 48x32, Class B)
# Sawhorse bench holding an inverted sled runner, wax tins, and woodworking rasps.
# ---------------------------------------------------------------------------
def make_veh_rpr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Two sturdy splayed wooden sawhorses (left x=9..15, right x=32..38, y=15..27)
    for hx in (12, 35):
        c.line(hx - 2, 16, hx - 4, 27, cd[4])
        c.line(hx - 1, 16, hx - 3, 27, wd[3])
        c.line(hx + 1, 16, hx + 3, 27, cd[4])
        c.line(hx + 2, 16, hx + 4, 27, wd[2])
        c.hline(hx - 3, hx + 3, 22, wd[3])  # sawhorse stretcher bar
        # Snow patches at feet
        c.hline(hx - 5, hx - 2, 27, wh[5])
        c.hline(hx + 2, hx + 5, 27, cw[4])

    # Thick plank workbench top bridging the two sawhorses (x=6..41, y=13..18)
    c.poly([(8, 13), (41, 13), (39, 18), (6, 18)], cd[4])
    c.hline(8, 41, 13, cd[6])
    c.hline(7, 40, 15, wd[3])  # plank seam
    c.hline(6, 39, 18, wd[2])
    c.hline(6, 39, 19, wd[1])

    # Wood shavings scattered on snow beneath bench (x=19..28, y=25..27)
    for sx, sy in ((20, 26), (22, 25), (24, 27), (26, 26), (28, 25)):
        c.px(sx, sy, yl[5])
        c.px(sx + 1, sy, ch[6])

    # Long inverted birch sled runner clamped upside-down on top of bench (x=4..43, y=5..14)
    # Main straight inverted runner body (x=12..43, y=9..12) + upturned curved tip on left (x=4..12, y=5..11)
    c.rect(12, 10, 43, 12, ch[5])
    # Gleaming waxed steel/birch runner sole facing upward!
    c.hline(12, 43, 9, st[6])
    c.hline(12, 43, 10, yl[5])
    # Curved upturned bow tip inverted on left (curling down-left or up-left smoothly)
    c.thick_line(12, 10, 6, 7, 1.1, ch[6])
    c.thick_line(6, 7, 4, 10, 1.0, ch[5])
    c.line(12, 9, 6, 6, st[6])
    # Iron C-clamps locking the runner to the workbench (x=15, x=33)
    for cx_c in (15, 33):
        c.rect(cx_c, 9, cx_c + 1, 15, kr[3])
        c.px(cx_c, 8, st[5])

    # Wax tins & woodworking tools arranged along front edge of workbench (y=13..18)
    # 1) Open crimson runner-wax tin + small brass warming pot (x=19..26, y=13..17)
    c.rect(19, 14, 22, 17, rd[3])
    c.hline(19, 22, 14, yl[5])  # yellow beeswax cake inside tin
    # Small brass wax-melting burner beside tin (x=24..26, y=14..17)
    c.rect(24, 15, 26, 17, og[3])
    c.px(25, 15, og[4])

    # 2) Steel woodworking rasp & wooden block plane on right (x=28..38, y=13..17)
    c.line(28, 17, 32, 13, st[4])  # steel rasp blade
    c.px(28, 17, ch[4])  # wooden rasp handle
    c.rect(35, 13, 38, 16, ch[6])  # wooden hand plane
    c.px(36, 12, st[5])  # plane iron blade

    c.outline_silhouette(ik[0], 2, 4, 45, 29)
    c.shadow_under(7, 40, 28, 29, cw[0])

    # AFTER outlining: tiny warm spirit-burner flame melting runner wax!
    c.px(25, 13, og[5])
    c.px(25, 14, yl[5])
    return c


# ---------------------------------------------------------------------------
# Batch registry & strict QA verification
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w04-veh-dog", 4, 2, "Class B", make_veh_dog),
    ("sn-w04-veh-rnd", 4, 2, "Class B", make_veh_rnd),
    ("sn-w04-veh-crg", 4, 3, "Class B", make_veh_crg),
    ("sn-w04-veh-ski", 2, 3, "Class A", make_veh_ski),
    ("sn-w04-veh-shw", 2, 2, "Class B", make_veh_shw),
    ("sn-w04-veh-axe", 2, 2, "Class B", make_veh_axe),
    ("sn-w04-veh-kay", 4, 2, "Class B", make_veh_kay),
    ("sn-w04-veh-hrn", 2, 2, "Class B", make_veh_hrn),
    ("sn-w04-veh-tob", 3, 2, "Class B", make_veh_tob),
    ("sn-w04-veh-rpr", 3, 2, "Class B", make_veh_rpr),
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
    cell_w, cell_h = 336, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN04 Polar Expedition Camp - Batch sn04_b02 Dog Sleds, Skis & Ice Gear (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 54, 255),
            outline=(68, 88, 114, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 252
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 72, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 92, 120, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 92, 120, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(106, 132, 162, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 48, 68, 255), outline=(112, 140, 172, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 175, 194, 255))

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

    verify_against_catalog("sn04_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
