#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH04 batch ph04_b04.

Slug: ph04_megalith_ice_age_camp / Batch: ph04_b04
Title: 태고 운석 크레이터·고대 정령석·성수 웅덩이·부족 축제 장식 (10)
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


def add_fern_sprig(c: Canvas, cx: int, cy: int, scale: int = 3) -> None:
    fol = R["foliage"]
    grn = R["green"]
    dirs = [(-1, -1), (1, -1), (-2, 0), (2, 0), (0, -2)]
    c.px(cx, cy, fol[2])
    for idx, (dx, dy) in enumerate(dirs):
        for s in range(1, scale + 1):
            px_x = cx + (dx * s) // 2
            px_y = cy + (dy * s) // 2
            c.px(px_x, px_y, grn[4] if (s == scale and idx < 2) else fol[4 if s > 1 else 3])


# ---------------------------------------------------------------------------
# 1. ph-w04-mys-met (4x3 = 64x48, Class B)
# Scorched basalt impact pit cradling a dark pitted meteoric iron core glowing softly teal.
# ---------------------------------------------------------------------------
def make_mys_met() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    st = R["stone"]
    tl = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    ink = R["ink"]

    # Ground contact shadow around shattered crater rim
    c.shadow_ellipse(32.5, 30.0, 28.5, 14.5, ink[0])

    # Jagged scorched basalt impact crater rim & terraced bowl (cx=32, cy=25, rx=27.5, ry=16.5)
    cx, cy = 32.0, 25.0
    for y in range(6, 43):
        for x in range(3, 61):
            dx = (x - cx) / 27.5
            dy = (y - cy) / 16.0
            ang = math.atan2(dy, dx)
            # Jagged ejecta radial modulation on outer crater skirt!
            jag = 0.08 * math.sin(ang * 9.0) + 0.05 * math.cos(ang * 5.0)
            d = math.hypot(dx, dy)
            if d <= 1.0 + jag:
                g = (x * 17 + y * 29) % 11
                if d > 0.78 + jag * 0.5:
                    # Raised upturned basalt ejecta rim (3/4 top rim & outer slope)
                    if dy < -0.15 and dx < 0.35:
                        col = kr[4] if g < 6 else st[3]
                    elif dy > 0.35:
                        col = kr[2] if g < 7 else asp[1]
                    else:
                        col = kr[3] if g < 7 else asp[2]
                elif d > 0.58:
                    # Inner terraced scorched crater slope
                    # North inner cliff shows steep 3/4 drop; south shows sunlit/teal-lit inner lip
                    if dy < 0:
                        col = kr[0] if g < 6 else kr[1]
                    else:
                        col = kr[2] if g < 6 else tl[0]
                elif d > 0.38:
                    # Vitrified impact floor bathed in soft teal glow around meteorite!
                    col = tl[1] if (d < 0.46 or g < 4) else tl[0]
                else:
                    col = tl[2]
                c.px(x, y, col)

    # Upturned jagged basalt boulders around crater rim for strong 3/4 physical elevation
    rim_rocks = [
        (13, 15, 4.0, 2.6), (23, 11, 4.5, 2.5), (41, 11, 4.5, 2.5), (50, 16, 4.0, 2.6),
        (9, 27, 4.2, 3.0), (54, 27, 4.2, 3.0),
        (17, 36, 4.8, 2.8), (31, 39, 5.2, 2.8), (46, 36, 4.8, 2.8),
    ]
    for rx_c, ry_c, rx_r, ry_r in rim_rocks:
        c.ellipse(rx_c, ry_c, rx_r, ry_r, kr[0])
        c.ellipse(rx_c, ry_c - 0.4, rx_r - 0.6, ry_r - 0.5, kr[3] if rx_c < 38 else kr[2])
        c.hline(int(rx_c - 2), int(rx_c + 1), int(ry_c - ry_r + 1), kr[5] if ry_c < 25 else tl[2])

    # Central pitted dark meteoric iron core resting in the crater pit (cx=32, cy=23, rx=9.5, ry=7.2)
    for y in range(15, 32):
        for x in range(22, 43):
            dx = (x - 32.0) / 9.5
            dy = (y - 22.8) / 7.2
            wob = 0.07 * math.sin(x * 1.1 + y * 0.8)
            if dx * dx + dy * dy <= 0.96 + wob:
                light = -dx * 0.6 - dy * 0.6
                if light > 0.38:
                    col = stl[5]
                elif light > 0.05:
                    col = stl[3]
                elif light > -0.35:
                    col = stl[2]
                else:
                    col = stl[1]
                c.px(x, y, col)

    # Authentic regmaglypt thumbprint pits on the iron meteorite surface
    for px_p, py_p in ((27, 20), (34, 19), (29, 25), (36, 24), (32, 27)):
        c.rect(px_p, py_p, px_p + 1, py_p + 1, stl[0])
        c.px(px_p + 1, py_p + 1, stl[4])

    c.outline_opaque(kr[0], 0, 0, 63, 44)

    # Glowing teal-cyan meteoric veins, crater fissures, & floating energy motes AFTER outlining!
    # Branched glowing veins inside the iron meteorite core
    c.line(26, 22, 31, 22, tl[4])
    c.line(31, 22, 36, 19, tl[4])
    c.line(31, 22, 34, 27, tl[3])
    c.line(31, 22, 28, 27, tl[3])
    c.px(31, 22, gls[6])
    c.px(32, 22, tl[5])
    c.px(30, 22, tl[5])
    c.px(34, 20, tl[5])
    c.px(33, 25, fol[5])
    # Metallic specular glint on top-left shoulder of iron core
    c.hline(26, 28, 18, stl[6])
    c.px(25, 19, stl[5])

    # Soft teal radial fissure lines in crater floor around core + floating cyan motes
    c.line(18, 24, 22, 24, tl[3])
    c.line(42, 24, 46, 25, tl[3])
    c.line(31, 30, 31, 33, tl[3])
    for mx, my, mcol in ((24, 14, tl[5]), (39, 13, gls[6]), (20, 20, tl[4]), (43, 19, fol[5])):
        c.px(mx, my, mcol)

    return c


# ---------------------------------------------------------------------------
# 2. ph-w04-mys-spr (3x4 = 48x64, Class A)
# Ancient moss-draped monolith carved with a serene glowing emerald spirit visage.
# ---------------------------------------------------------------------------
def make_mys_spr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    ms = R["moss"]
    md = R["midori"]
    tl = R["teal"]
    cr = R["cream"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 57.5, 16.5, 4.2, ink[0])

    # Ancient chiseled forest monolith (x=11..36, y=5..57)
    # 1) 3/4 Asymmetric mossy top plane: y=5..12 (8px deep top crown!)
    for y in range(5, 13):
        ins_l = 3 if y == 5 else (2 if y == 6 else (1 if y in (7, 12) else 0))
        ins_r = 4 if y == 5 else (2 if y in (6, 7) else (1 if y == 12 else 0))
        for x in range(11 + ins_l, 36 - ins_r + 1):
            if y in (5, 12):
                col = st[6] if x < 27 else st[5]
            else:
                col = st[5] if x < 26 else st[4]
            c.px(x, y, col)

    # 2) Front granite body tapering wider toward rooted base: y=13..57
    for y in range(13, 58):
        widen = 1 if y >= 42 else (2 if y >= 51 else 0)
        nl = 1 if y in (21, 22, 37) else 0
        nr = 1 if y in (26, 27, 44) else 0
        lx = 11 - widen + nl
        rx = 36 + widen - nr
        for x in range(lx, rx + 1):
            rel = (x - lx) / max(1, rx - lx)
            g = (x * 17 + y * 29) % 11
            if rel < 0.22:
                col = st[5] if g < 4 else st[4]
            elif rel < 0.72:
                col = st[3] if g < 7 else fl[2]
            else:
                col = st[2] if g < 5 else st[1]
            c.px(x, y, col)

    # Deeply recessed carved facial contours of the ancient forest spirit (x=15..32, y=19..46)
    # Carved brow overhang shadow (y=23..24), nose bridge (x=23..24, y=25..34), cheek grooves & leaf-beard scrolls!
    c.hline(15, 32, 23, st[1])
    c.hline(16, 31, 22, st[5])  # sunlit carved brow ridge
    # Sculpted stone nose bridge
    for y in range(25, 35):
        c.px(22, y, st[4])
        c.px(23, y, st[5])
        c.px(24, y, st[3])
        c.px(25, y, st[1])
    c.hline(22, 25, 35, st[1])  # under-nose shadow
    # Serene carved stone mouth & flowing leaf-scroll beard grooves (y=38..47)
    c.hline(20, 27, 39, st[1])
    c.hline(21, 26, 40, st[4])
    for dx_b in (-5, -3, 0, 3, 5):
        c.vline(24 + dx_b, 42, 47 - abs(dx_b) // 2, st[1])

    # Thick plush emerald moss blanket draping over top-left & right shoulders (y=5..24)
    moss_clusters = [
        (16, 8, 4), (22, 7, 4), (31, 9, 3),
        (13, 14, 3), (12, 19, 2), (34, 14, 3),
        (13, 53, 4), (34, 54, 4), (24, 55, 3),
    ]
    for mx, my, mr in moss_clusters:
        for dy in range(-mr, mr + 1):
            for dx in range(-mr, mr + 1):
                if dx * dx + dy * dy <= mr * mr + 1 and c.get_alpha(mx + dx, my + dy) == 255:
                    if dy < 0 and dx <= 0:
                        col = grn[4] if (dx + dy) % 2 == 0 else fol[4]
                    elif dy > 0:
                        col = fol[1] if (dx + dy) % 2 == 0 else ms[1]
                    else:
                        col = fol[3] if (dx * 3 + dy) % 2 == 0 else md[4]
                    c.px(mx + dx, my + dy, col)

    # Jungle fern sprigs & base boulders around foot of monolith
    add_fern_sprig(c, 9, 55, 3)
    add_fern_sprig(c, 38, 55, 3)

    c.outline_opaque(st[0], 0, 0, 47, 59)

    # Serene GLOWING EMERALD SPIRIT VISAGE & floating forest wisps AFTER outlining!
    # 1) Glowing spiral third-eye rune on forehead (cx=23..24, cy=18..20)
    c.rect(23, 18, 24, 20, fol[5])
    c.px(23, 19, fol[6])
    c.px(22, 19, fol[4])
    c.px(25, 19, fol[4])
    c.px(23, 17, tl[4])

    # 2) Serene glowing emerald almond spirit eyes (left x=16..20, right x=27..31, y=26..28)
    for ex0 in (16, 27):
        c.hline(ex0, ex0 + 4, 27, fol[5])
        c.hline(ex0 + 1, ex0 + 3, 26, fol[4])
        c.hline(ex0 + 1, ex0 + 3, 28, tl[4])
        c.px(ex0 + 2, 27, fol[6])  # luminous jade pupil core!
        c.px(ex0 + 1, 27, grn[5])

    # 3) Faintly glowing emerald cheek & beard rune lines + tiny cream cap mushrooms at base
    c.line(16, 31, 18, 35, fol[4])
    c.line(31, 31, 29, 35, fol[4])
    c.hline(21, 26, 39, fol[5])
    c.px(23, 43, fol[4])
    c.px(24, 44, fol[5])
    # Tiny pale forest mushrooms at mossy foot
    c.px(16, 56, cr[5])
    c.px(16, 57, cr[3])
    c.px(31, 56, cr[5])
    # Floating emerald spirit motes
    for wx, wy, wcol in ((8, 24, fol[6]), (39, 20, grn[5]), (9, 39, fol[5]), (39, 34, tl[5])):
        c.px(wx, wy, wcol)

    return c


# ---------------------------------------------------------------------------
# 3. ph-w04-mys-fnt (3x3 = 48x48, Class B)
# Ringed pale-stone sacred basin holding shimmering luminous cyan spring water.
# ---------------------------------------------------------------------------
def make_mys_fnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cr = R["cream"]
    st = R["stone"]
    gls = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    fol = R["foliage"]
    grn = R["green"]
    ms = R["moss"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 31.0, 21.0, 12.5, ink[0])

    # Outer pale-limestone & mossy boulder ring (cx=24, cy=26, rx=20.0, ry=14.0)
    cx, cy = 24.0, 26.0
    for y in range(10, 42):
        for x in range(4, 45):
            dx = (x - cx) / 20.0
            dy = (y - cy) / 14.0
            d = math.hypot(dx, dy)
            if d <= 1.0:
                g = (x * 13 + y * 19) % 9
                if y >= 37:
                    # Front 3/4 vertical stone curb elevation of the basin
                    col = cr[2] if dx < 0.2 else st[2]
                elif dx + dy < -0.15:
                    col = cr[5] if g < 5 else cr[4]
                else:
                    col = cr[4] if g < 5 else cr[3]
                c.px(x, y, col)

    # Ring of individual sculpted pale limestone rim stones around the basin perimeter
    for i in range(14):
        ang = 2.0 * math.pi * i / 14.0
        bx = cx + 16.8 * math.cos(ang)
        by = cy - 1.0 + 11.2 * math.sin(ang)
        c.ellipse(bx, by, 3.6, 2.5, cr[1])
        c.ellipse(bx - 0.3, by - 0.3, 2.9, 1.9, cr[5] if math.cos(ang) + math.sin(ang) < 0.3 else cr[3])

    # Raised mossy springhead source boulder at back-center (x=18..29, y=5..15)
    c.ellipse(24.0, 10.5, 6.2, 4.8, cr[2])
    c.ellipse(23.5, 9.5, 5.2, 3.8, cr[5])
    # Lush moss & fern clusters around springhead and lower rim
    for mx, my in ((18, 10), (29, 10), (8, 20), (39, 32)):
        c.ellipse(mx, my, 2.8, 2.0, fol[3])
        c.px(mx - 1, my - 1, grn[4])
        c.px(mx + 1, my, ms[3])

    # Recessed inner stone wall + shimmering luminous cyan sacred spring water (cx=24, cy=25.5, rx=14.2, ry=9.0)
    for y in range(15, 36):
        for x in range(9, 39):
            dx = (x - 24.0) / 14.2
            dy = (y - 25.5) / 9.0
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if dy < -0.68:
                    # 3/4 Visible inner back limestone wall above waterline!
                    col = cr[2] if dy < -0.82 else tl[1]
                elif d > 0.84:
                    col = gls[2] if (x + y) % 2 == 0 else tl[2]
                elif d > 0.56:
                    col = gls[4] if (y % 2 == 0) else tl[3]
                elif d > 0.28:
                    col = gls[5] if (x + y) % 3 != 0 else tl[4]
                else:
                    col = gls[6]
                c.px(x, y, col)

    c.outline_opaque(cr[0], 0, 0, 47, 43)

    # Trickling cyan springhead waterfall, water ripples, & 4-point starlight reflections AFTER outlining!
    # Springhead trickle feeding into back of pool (x=23..25, y=10..18)
    c.vline(23, 10, 18, gls[5])
    c.vline(24, 10, 18, wh[6])
    c.hline(22, 26, 18, gls[6])  # splash ripple ring at base of trickle

    # Horizontal pixel water ripples
    c.hline(15, 20, 23, gls[6])
    c.hline(27, 33, 28, gls[6])
    c.hline(18, 25, 31, tl[5])

    # Crisp starlight reflections sparkling on the sacred water surface!
    for sx, sy in ((21, 25), (29, 23)):
        c.px(sx, sy, wh[6])
        c.px(sx - 1, sy, gls[6])
        c.px(sx + 1, sy, gls[6])
        c.px(sx, sy - 1, gls[6])
        c.px(sx, sy + 1, gls[6])
    c.px(16, 27, wh[6])
    c.px(32, 26, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w04-mys-tre (4x5 = 64x80, Class A)
# Sacred gnarled ancient tree with clustered emerald foliage hung with red leather charms and totems.
# STRICT RULE: Clustered multi-lobed organic foliage (ZERO smooth circular/oval lollipop blobs!)
# ---------------------------------------------------------------------------
def make_mys_tre() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    md = R["midori"]
    ms = R["moss"]
    red = R["red"]
    mp = R["maple"]
    cr = R["cream"]
    sw = R["straw"]
    org = R["orange"]
    st = R["stone"]
    ink = R["ink"]

    # 1) 2-stage opaque ground contact shadow under wide canopy & roots (y=68..77)
    c.shadow_ellipse(32.5, 72.5, 25.5, 5.2, ink[1])
    c.shadow_ellipse(32.5, 72.5, 19.5, 3.8, ink[0])

    # Mossy shrine stones nestled around root flare
    c.ellipse(15.0, 71.0, 3.8, 2.2, st[2])
    c.hline(13, 16, 70, ms[3])
    c.ellipse(49.0, 71.0, 3.8, 2.2, st[2])
    c.hline(47, 50, 70, ms[3])

    # 2) Massive gnarled ancient trunk, flaring buttress roots, & 3 primary limbs (y=30..74)
    # Sweeping gnarled surface roots (5 distinct buttresses gripping the earth!)
    roots = [
        [(26, 60), (21, 66), (14, 71), (10, 73)],
        [(28, 62), (24, 69), (20, 74)],
        [(31, 63), (31, 70), (30, 75)],
        [(35, 62), (39, 69), (43, 74)],
        [(37, 60), (43, 66), (50, 71), (53, 73)],
    ]
    for idx_rt, rpts in enumerate(roots):
        is_left = idx_rt <= 2
        for i in range(len(rpts) - 1):
            x0, y0 = rpts[i]
            x1, y1 = rpts[i + 1]
            c.line(x0 - 1, y0, x1 - 1, y1, cd[5] if is_left else wd[4])
            c.line(x0, y0, x1, y1, wd[4] if is_left else wd[3])
            c.line(x0 + 1, y0, x1 + 1, y1, wd[2] if is_left else dw[1])

    # Main gnarled furrowed trunk shaft (x=24..39, y=38..66)
    for y in range(38, 67):
        flare = max(0, (y - 54) // 2)
        crook = -1 if 44 <= y <= 52 else 0
        lx = 25 - flare + crook
        rx = 38 + flare + crook
        for x in range(lx, rx + 1):
            rel = (x - lx) / max(1, rx - lx)
            bark_ridge = ((x + (y // 3)) % 4 == 0)
            if rel < 0.22:
                col = cd[5] if not bark_ridge else cd[4]
            elif rel < 0.52:
                col = wd[4] if not bark_ridge else wd[2]
            elif rel < 0.78:
                col = wd[3] if not bark_ridge else dw[2]
            else:
                col = dw[1]
            c.px(x, y, col)

    # Dark hollow spirit-shrine cavity in lower trunk (x=29..34, y=56..63)
    c.ellipse(31.5, 59.5, 2.8, 3.8, dw[0])
    # Moss patches creeping up root crotch
    c.px(26, 64, ms[3])
    c.px(27, 65, md[4])
    c.px(36, 65, ms[2])

    # Primary forked boughs spreading outward into the multi-lobed canopy (visible through canopy gaps!)
    boughs = [
        # Left lower sacred bough
        [(26, 44), (19, 39), (12, 36)],
        # Upper-left main bough
        [(28, 39), (23, 30), (18, 22)],
        # Center-top crown bough
        [(31, 38), (31, 26), (32, 18)],
        # Right lower sacred bough
        [(37, 44), (45, 39), (52, 36)],
        # Upper-right main bough
        [(35, 39), (41, 30), (46, 23)],
    ]
    for idx_b, bpts in enumerate(boughs):
        for i in range(len(bpts) - 1):
            x0, y0 = bpts[i]
            x1, y1 = bpts[i + 1]
            c.line(x0, y0 - 1, x1, y1 - 1, cd[4] if idx_b < 3 else wd[4])
            c.line(x0, y0, x1, y1, wd[3])
            c.line(x0, y0 + 1, x1, y1 + 1, dw[1])

    # 3) CLUSTERED MULTI-LOBED ORGANIC EMERALD CANOPY (9 distinct irregular leaf sub-crowns, NEVER a single oval!)
    def paint_leaf_lobe(cx_l: float, cy_l: float, rx_l: float, ry_l: float, tier: int, seed: int) -> None:
        """Sculpt an irregular scalloped pixel leaf-cluster lobe with 2-4px internal leaf pockets."""
        # Carve dark underside base of this sub-crown first so lobes separate cleanly!
        for y in range(max(2, int(cy_l - ry_l - 2)), min(52, int(cy_l + ry_l + 3))):
            for x in range(max(2, int(cx_l - rx_l - 2)), min(61, int(cx_l + rx_l + 3))):
                dx = (x - cx_l) / rx_l
                dy = (y - cy_l) / ry_l
                ang = math.atan2(dy, dx)
                # Scalloped 2-4px leaf clump bumps around perimeter (breaks any smooth geometric curve!)
                bump = (
                    0.14 * math.sin(ang * 5.0 + seed * 1.7)
                    + 0.09 * math.cos(ang * 8.0 - seed * 0.9)
                    + 0.05 * (((x // 2) * 7 + (y // 2) * 13 + seed) % 3 - 1)
                )
                d = math.hypot(dx, dy)
                if d <= 1.0 + bump:
                    # 2x3 pixel micro-leaf cluster texture inside the lobe
                    cl = (((x + seed) // 2) * 11 + ((y + seed) // 2) * 17) % 7
                    light = -dx * 0.50 - dy * 0.65 + (0.12 if tier == 2 else (-0.18 if tier == 0 else 0.0))
                    if dy > 0.58:
                        col = fol[0] if cl < 3 else fol[1]
                    elif light > 0.42:
                        col = grn[5] if cl == 0 else (fol[5] if cl < 4 else grn[4])
                    elif light > 0.10:
                        col = fol[4] if cl < 4 else (grn[3] if cl < 6 else md[5])
                    elif light > -0.24:
                        col = fol[3] if cl < 5 else fol[2]
                    else:
                        col = fol[1] if cl < 5 else fol[0]
                    c.px(x, y, col)

    # Back/lower shadow sub-crowns (tier=0) — leaving central bough crotch semi-open!
    paint_leaf_lobe(12.5, 31.5, 8.5, 6.5, tier=0, seed=1)
    paint_leaf_lobe(51.5, 32.0, 8.5, 6.5, tier=0, seed=2)
    paint_leaf_lobe(23.5, 35.0, 7.5, 5.2, tier=0, seed=3)
    paint_leaf_lobe(40.5, 35.5, 7.5, 5.2, tier=0, seed=4)

    # Mid-height distinct wing & shoulder sub-crowns (tier=1)
    paint_leaf_lobe(15.5, 22.0, 9.5, 7.0, tier=1, seed=5)
    paint_leaf_lobe(47.5, 23.0, 9.5, 7.0, tier=1, seed=6)
    paint_leaf_lobe(32.0, 26.5, 10.0, 6.8, tier=1, seed=7)

    # Upper sunlit multi-peaked crown lobes (tier=2 — asymmetric twin/triple summit, NOT a round ball!)
    paint_leaf_lobe(24.5, 13.0, 9.5, 7.2, tier=2, seed=8)
    paint_leaf_lobe(38.5, 14.5, 8.8, 6.8, tier=2, seed=9)
    paint_leaf_lobe(30.5, 9.5, 7.5, 5.5, tier=2, seed=10)

    # Deep bough-separation shadow pockets & peek-through branch glimpses inside canopy
    for px_s, py_s in ((22, 27), (23, 28), (40, 28), (41, 29), (31, 19), (32, 20)):
        c.px(px_s, py_s, fol[0])
        c.px(px_s + 1, py_s, fol[1])
    # Crisp 2-3px sunlit leaf-tuft highlights on top-left crests of individual lobes
    tufts = [(20, 7), (27, 5), (12, 16), (19, 11), (35, 9), (26, 21), (8, 27), (44, 17)]
    for tx, ty in tufts:
        c.px(tx, ty, grn[5])
        c.px(tx + 1, ty, fol[6])
        c.px(tx, ty + 1, fol[5])

    # Outline canopy in deep forest-pine (`fol[0]`) and trunk/roots in `dw[0]`
    c.outline_opaque(dw[0], 9, 37, 55, 76)
    c.outline_opaque(fol[0], 2, 2, 61, 41)

    # 4) Sacred red-leather charms, feathers, braided trunk rope, & bone totems AFTER outlining!
    # Braided red-ochre & golden-straw sacred belt tied twice around the ancient trunk (y=50..52)
    for x in range(25, 39):
        c.px(x, 50, sw[5] if x % 2 == 0 else sw[4])
        c.px(x, 51, red[4] if x < 34 else red[3])
        c.px(x, 52, red[2] if x % 2 == 0 else sw[3])
    # Glowing amber offering ember inside the trunk shrine hollow (x=31..32, y=60..61)
    c.px(31, 60, org[5])
    c.px(32, 60, org[4])
    c.px(31, 61, red[4])

    # 6 Hanging red-leather feather charms & bleached bone totems dangling from the multi-lobed boughs!
    charms = [
        (10, 37, "feather"),
        (16, 35, "bone"),
        (22, 40, "feather"),
        (41, 40, "bone"),
        (48, 36, "feather"),
        (54, 38, "bone"),
    ]
    for cx_c, cy_c, kind in charms:
        c.vline(cx_c, cy_c, cy_c + 2, sw[4])  # sinew hanging cord
        if kind == "feather":
            # Crimson leather & scarlet feather charm
            c.vline(cx_c, cy_c + 3, cy_c + 7, red[4])
            c.px(cx_c - 1, cy_c + 4, red[5])
            c.px(cx_c - 1, cy_c + 5, mp[4])
            c.px(cx_c + 1, cy_c + 5, red[3])
            c.px(cx_c, cy_c + 8, cr[5])  # ivory bead tip
        else:
            # Bleached bone/fang totem with red knot
            c.px(cx_c, cy_c + 2, red[4])
            c.vline(cx_c, cy_c + 3, cy_c + 6, cr[6])
            c.px(cx_c - 1, cy_c + 4, cr[5])
            c.px(cx_c + 1, cy_c + 4, cr[4])
            c.px(cx_c, cy_c + 7, red[4])

    # Small crimson ritual ribbons tied inside the upper-mid canopy boughs
    for rx_r, ry_r in ((19, 25), (33, 29), (44, 26)):
        c.px(rx_r, ry_r, red[4])
        c.px(rx_r, ry_r + 1, red[5])
        c.px(rx_r + 1, ry_r + 1, red[3])

    # Wild fern tufts at base
    add_fern_sprig(c, 19, 73, 2)
    add_fern_sprig(c, 45, 73, 2)

    return c


# ---------------------------------------------------------------------------
# 5. ph-w04-mys-bnf (3x3 = 48x48, Class B)
# Towering stacked-log festival bonfire roaring with warm orange-gold flames and sparks.
# ---------------------------------------------------------------------------
def make_mys_bnf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    aka = R["aka"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    red = R["red"]
    org = R["orange"]
    rt = R["rooftile"]
    cr = R["cream"]
    kr = R["kuro"]
    ink = R["ink"]

    # Ground contact shadow beneath stone fire ring
    c.shadow_ellipse(24.5, 38.5, 20.5, 6.5, ink[0])

    # Outer festival hearth ring of heavy boulders (cx=24, cy=36, rx=18.5, ry=6.2)
    c.ellipse(24.0, 36.0, 18.5, 6.2, kr[1])
    c.ellipse(24.0, 35.8, 15.0, 4.6, red[1])
    c.ellipse(24.0, 35.8, 11.5, 3.4, red[3])  # glowing bed of festival coals!

    # Back stone ring boulders (firelit warm inner edges!)
    for bx, by in ((9, 34), (15, 31), (24, 30), (33, 31), (39, 34)):
        c.ellipse(bx, by, 3.6, 2.2, kr[0])
        c.ellipse(bx, by - 0.3, 3.0, 1.7, aka[4] if 13 <= bx <= 35 else st[3])

    # Stacked cribbed & conical tipi-piled heavy logs (x=11..37, y=20..38)
    # Bottom horizontal cribbed logs (y=32..37)
    c.rect(12, 33, 36, 36, dw[2])
    c.hline(12, 36, 33, wd[3])
    # Circular log end-grains at crib corners
    for lx_e, ly_e in ((12, 34), (35, 34), (14, 36), (33, 36)):
        c.rect(lx_e, ly_e, lx_e + 1, ly_e + 1, aka[5])
    # Leaning conical pyramid of thick split bonfire logs converging toward (24, 19)
    log_leaners = [
        (13, 35, 22, 21), (16, 37, 23, 20), (20, 38, 24, 20),
        (28, 38, 24, 20), (32, 37, 25, 20), (35, 35, 26, 21),
    ]
    for x0, y0, x1, y1 in log_leaners:
        c.line(x0 - 1, y0, x1 - 1, y1, wd[3] if x0 < 24 else dw[2])
        c.line(x0, y0, x1, y1, dw[1])

    # Front foreground hearth ring boulders (y=38..42)
    for bx, by in ((11, 38), (17, 40), (24, 41), (31, 40), (37, 38)):
        c.ellipse(bx, by, 3.6, 2.2, kr[0])
        c.ellipse(bx, by - 0.3, 3.0, 1.7, st[3])
        c.hline(bx - 1, bx + 1, by - 1, aka[5])  # warm firelight rim on inner top of front rocks!

    c.outline_opaque(kr[0], 0, 26, 47, 44)

    # Towering roaring festival flames, glowing log cracks, & rising sparks drawn AFTER outlining!
    # Glowing ember cracks across the stacked logs
    for gx, gy in ((18, 32), (21, 34), (24, 35), (27, 34), (30, 32), (22, 29), (26, 29)):
        c.px(gx, gy, red[4])
        c.px(gx, gy - 1, org[4])

    # Outer deep-crimson & burnt-orange roaring flame envelope (y=6..33)
    for y in range(7, 34):
        prog = (33.0 - y) / 26.0  # 0 at base -> 1 at apex
        # Multi-tongued flame silhouette (central tall spire + left & right licking tongues!)
        base_hw = 10.5 * (1.0 - prog * 0.82)
        wave = 1.6 * math.sin(y * 0.65)
        lx = int(round(24.0 - base_hw + (wave * 0.5 if y < 22 else 0)))
        rx = int(round(24.0 + base_hw + (wave * 0.4 if y < 24 else 0)))
        for x in range(lx, rx + 1):
            dist = abs(x - (24.0 + wave * 0.3)) / max(1.0, base_hw)
            if dist > 0.82:
                col = red[2] if y < 14 else red[3]
            elif dist > 0.58:
                col = red[4] if y < 12 else org[3]
            elif dist > 0.34:
                col = org[4] if y < 11 else org[5]
            elif dist > 0.16:
                col = rt[6]
            else:
                col = cr[6] if y >= 15 else rt[6]
            c.px(x, y, col)

    # Secondary distinct side flame tongues licking upward on left (x=14..18, y=14..26) & right (x=30..34, y=13..25)
    for side_x, top_y in ((15, 15), (16, 13), (32, 13), (33, 16)):
        c.vline(side_x, top_y, 25, org[4] if side_x in (16, 32) else red[4])
        c.px(side_x, top_y - 1, red[3])
    c.vline(24, 4, 8, org[5])
    c.px(24, 3, red[4])

    # Lively festival sparks & embers spiraling into the night sky!
    sparks = [
        (13, 10, org[4]), (17, 6, org[5]), (21, 3, rt[6]), (27, 4, org[5]),
        (31, 8, rt[6]), (35, 11, red[4]), (11, 18, red[4]), (37, 17, org[4]),
    ]
    for sx, sy, scol in sparks:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 6. ph-w04-mys-fod (4x2 = 64x32, Class B)
# Long flat banquet boulder heaped with roasted haunches, giant gourds, and berry bowls.
# ---------------------------------------------------------------------------
def make_mys_fod() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    md = R["midori"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    mp = R["maple"]
    fw = R["floorwood"]
    yl = R["yellow"]
    cr = R["cream"]
    sw = R["straw"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(32.0, 26.5, 28.5, 3.8, ink[0])

    # Long flat granite banquet boulder (x=3..60, y=9..26)
    # 1) 3/4 Broad flat stone tabletop: y=9..18 (10px deep!)
    for y in range(9, 19):
        ins = 3 if y == 9 else (2 if y in (10, 18) else (1 if y in (11, 17) else 0))
        for x in range(3 + ins, 60 - ins + 1):
            if y in (9, 18) and x < 48:
                col = st[5]
            else:
                col = st[4] if (x + y) % 5 != 0 else fl[3]
            c.px(x, y, col)

    # 2) Chiseled rugged front boulder wall: y=19..26
    for y in range(19, 27):
        ins = 2 if y == 26 else (1 if y >= 24 else 0)
        for x in range(4 + ins, 59 - ins + 1):
            g = (x * 17 + y * 23) % 9
            if y == 19:
                col = st[2]
            elif x < 14:
                col = st[4] if g < 5 else st[3]
            elif x > 49:
                col = st[1]
            else:
                col = st[3] if g < 6 else fl[2]
            c.px(x, y, col)

    # Broad emerald banana/fern platter leaves lining the stone tabletop (y=10..18)
    for lx_c in (14, 30, 47):
        c.ellipse(lx_c, 14.5, 8.0, 3.5, fol[3])
        c.ellipse(lx_c - 0.5, 14.0, 6.5, 2.5, grn[3])
        # Leaf tips draping slightly over front edge at y=18..19
        c.hline(lx_c - 3, lx_c + 2, 18, grn[4])
        c.hline(lx_c - 2, lx_c + 1, 19, fol[2])

    # Feast Item 1 (Left, x=8..19, y=7..15): Carved stone bowl heaped with crimson berries & golden tubers!
    c.ellipse(13.0, 13.0, 4.5, 2.6, st[2])
    c.ellipse(13.0, 11.5, 3.8, 2.4, mp[2])
    for bx, by, bcol in (
        (11, 10, red[4]), (13, 9, red[5]), (15, 10, mp[4]),
        (12, 11, mp[5]), (14, 11, red[4]), (13, 12, red[3]),
    ):
        c.px(bx, by, bcol)
    # Roasted golden roots beside berry bowl (x=17..20, y=12..15)
    c.ellipse(18.5, 14.0, 2.2, 1.5, yl[4])
    c.px(18, 13, yl[5])

    # Feast Item 2 (Centerpiece, x=21..40, y=5..16): Giant glazed roasted boar/beast haunch with bone shank!
    c.ellipse(31.5, 11.0, 7.5, 4.8, cha[3])
    c.ellipse(31.0, 10.2, 6.4, 3.9, aka[4])
    c.ellipse(29.8, 9.2, 4.6, 2.6, cha[6])
    c.hline(28, 32, 7, cha[7])  # crispy golden-glazed roast highlight!
    # Diagonal grill/sear marks across roast haunch
    c.line(27, 8, 29, 13, cha[2])
    c.line(31, 8, 33, 13, cha[2])
    c.line(35, 9, 36, 13, cha[2])

    # Feast Item 3 (Right, x=41..56, y=6..16): Giant ribbed harvest gourds & amber squash!
    # Tall green bottle-gourd (x=43..49, y=6..15)
    c.ellipse(46.0, 12.5, 3.5, 3.0, md[3])
    c.ellipse(45.6, 12.0, 2.5, 2.2, md[5])
    c.ellipse(46.0, 8.8, 2.2, 2.0, md[4])
    c.px(45, 8, md[6])
    # Golden-orange ribbed pumpkin/gourd in front-right (x=49..56, y=9..16)
    c.ellipse(52.5, 13.0, 3.6, 2.8, fw[3])
    c.ellipse(52.0, 12.5, 2.6, 2.0, fw[5])
    c.vline(52, 10, 15, fw[2])  # gourd rib crease

    c.outline_opaque(kr[0], 0, 0, 63, 28)

    # Protruding white roast bone shank, gourd stems, & festive ochre dots on stone front AFTER outlining!
    # Bleached roast bone sticking out left of centerpiece haunch (x=20..24, y=10..12)
    c.hline(21, 24, 11, cr[6])
    c.px(20, 10, cr[6])
    c.px(20, 12, cr[5])
    # Curly vine stem on bottle gourd + ivory drinking horn at front-center (x=37..42, y=14..17)
    c.px(46, 6, sw[4])
    c.px(47, 5, fol[4])
    c.line(38, 16, 42, 14, cr[5])
    c.px(38, 15, cr[6])

    # Festive red-ochre & white-clay celebration dots painted along front of banquet boulder
    for fx in range(12, 53, 6):
        c.px(fx, 22, red[4])
        c.px(fx + 3, 22, cr[5])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w04-mys-arc (4x3 = 64x48, Class A)
# Festive lashed sapling archway wound with emerald ferns, crimson flowers, and hanging gourds.
# ---------------------------------------------------------------------------
def make_mys_arc() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    fol = R["foliage"]
    grn = R["green"]
    md = R["midori"]
    red = R["red"]
    pnk = R["pink"]
    fw = R["floorwood"]
    yl = R["yellow"]
    sw = R["straw"]
    cr = R["cream"]
    ink = R["ink"]

    # Ground shadows under left & right arch footings (leaving central path x=19..44 open!)
    c.shadow_ellipse(11.5, 43.0, 8.0, 3.0, ink[0])
    c.shadow_ellipse(52.5, 43.0, 8.0, 3.0, ink[0])

    # Bundled sapling upright pillars on left (x=8..15, y=13..43) & right (x=48..55, y=13..43)
    for px0 in (8, 48):
        for y in range(13, 44):
            c.px(px0, y, cd[5])
            c.px(px0 + 1, y, cd[4])
            c.px(px0 + 2, y, wd[3])
            c.px(px0 + 3, y, dw[2])
            c.px(px0 + 4, y, cd[5])
            c.px(px0 + 5, y, wd[4])
            c.px(px0 + 6, y, wd[2])
        # Diagonal sapling knee-braces into upper arch corners (y=15..24)
        if px0 == 8:
            c.line(14, 24, 22, 15, cd[4])
            c.line(15, 24, 23, 15, wd[3])
        else:
            c.line(49, 24, 41, 15, cd[4])
            c.line(48, 24, 40, 15, wd[3])
        # Mossy stone footing boulders around pillar bases (y=39..43)
        c.ellipse(px0 + 3.0, 42.0, 6.0, 2.5, st[2])
        c.ellipse(px0 + 2.5, 41.2, 5.0, 1.8, st[4])

    # Sweeping arched sapling & woven-branch harvest lintel (x=5..58, y=4..17)
    for x in range(5, 59):
        nx = (x - 31.5) / 26.5
        arch_y = int(round(5.0 + nx * nx * 6.5))
        # 3/4 Top woven-branch & fern crown (5px thick) + front sapling arch beam (4px)
        for dy in range(9):
            y = arch_y + dy
            cl = ((x // 2) * 11 + dy * 7) % 7
            if dy <= 4:
                col = grn[4] if (dy <= 1 and cl < 3) else (fol[4] if cl < 5 else fol[2])
            elif dy <= 6:
                col = cd[5] if dy == 5 else wd[3]
            else:
                col = fol[2] if cl < 4 else dw[2]
            c.px(x, y, col)

    # Spiraling emerald fern & vine garlands wrapping down both upright pillars!
    for px0 in (8, 48):
        for gy in range(16, 40, 5):
            c.ellipse(px0 + 3.0, gy, 4.8, 2.2, fol[3])
            c.hline(px0, px0 + 5, gy - 1, grn[4])
        add_fern_sprig(c, px0 - 1 if px0 == 8 else px0 + 7, 40, 2)

    # 3 Hanging golden-amber harvest bottle-gourds dangling under the arch brow!
    for gx, gy in ((20, 16), (32, 14), (43, 16)):
        c.vline(gx, gy - 2, gy, sw[4])
        c.ellipse(gx, gy + 3.0, 2.2, 2.4, fw[4])
        c.px(gx - 1, gy + 2, fw[5])
        c.rect(gx, gy + 1, gx, gy + 1, fw[5])

    c.outline_opaque(dw[0], 0, 0, 63, 45)

    # Crimson & pink harvest blossoms, yellow centers, & straw festival ribbons AFTER outlining!
    blossoms = [
        (14, 11, red[4]), (21, 8, pnk[4]), (28, 6, red[5]), (35, 6, pnk[4]),
        (42, 8, red[4]), (49, 11, pnk[5]),
        (11, 21, red[4]), (12, 31, pnk[4]), (51, 21, pnk[4]), (50, 31, red[5]),
    ]
    for bx, by, bcol in blossoms:
        c.px(bx, by, yl[5])      # bright pollen center
        c.px(bx - 1, by, bcol)
        c.px(bx + 1, by, bcol)
        c.px(bx, by - 1, bcol)
        c.px(bx, by + 1, red[3])

    # Fluttering golden-straw & bone harvest chimes next to central gourd
    c.vline(28, 14, 19, sw[5])
    c.px(28, 20, cr[6])
    c.vline(36, 14, 19, sw[5])
    c.px(36, 20, cr[6])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w04-mys-drm (3x2 = 48x32, Class B)
# Row of three graduated hide-topped hollow log drums painted with white spiral dots.
# ---------------------------------------------------------------------------
def make_mys_drm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cha = R["cha"]
    cr = R["cream"]
    sw = R["straw"]
    red = R["red"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 26.5, 20.5, 3.5, ink[0])

    # Low notched cedar cradle rails linking the 3 graduated drums (x=5..43, y=24..26)
    c.rect(5, 24, 43, 26, wd[3])
    c.hline(5, 42, 24, cd[4])

    # Three graduated hide-topped hollow log drums (Left: Large, Center: Medium, Right: Small)
    drum_specs = [
        (11.5, 6.2, 8.0, 25),   # Bass drum: x≈5..18, top y≈5..11
        (25.0, 5.2, 10.5, 25),  # Tenor drum: x≈20..30, top y≈8..13
        (36.5, 4.5, 13.0, 25),  # High bongo log drum: x≈32..41, top y≈11..15
    ]
    for cx_d, rx_d, y_head, y_bot in drum_specs:
        lx = int(round(cx_d - rx_d))
        rx = int(round(cx_d + rx_d))
        # Carved wooden barrel body (slightly barrel-curved!)
        for y in range(int(y_head), y_bot + 1):
            bulge = 1 if (y_head + 4 <= y <= y_bot - 4 and rx_d >= 5.0) else 0
            for x in range(lx - bulge, rx + bulge + 1):
                rel = (x - (lx - bulge)) / max(1, (rx + bulge) - (lx - bulge))
                if rel < 0.24:
                    col = fw[3] if y < y_bot - 2 else wd[3]
                elif rel < 0.68:
                    col = wd[3] if (x + y) % 5 != 0 else dw[3]
                else:
                    col = dw[2] if rel < 0.88 else dw[1]
                c.px(x, y, col)
            # Carved wooden foot groove near bottom (y=23)
            if y == y_bot - 2:
                c.hline(lx, rx, y, dw[1])

        # 3/4 Elliptical taut rawhide drumhead on top!
        ry_d = max(2.2, rx_d * 0.46)
        c.ellipse(cx_d, y_head + 0.8, rx_d + 0.3, ry_d + 0.4, cha[3])  # stretched hide collar
        c.ellipse(cx_d, y_head, rx_d - 0.3, ry_d, sw[5])
        c.ellipse(cx_d - 0.5, y_head - 0.2, rx_d - 1.3, max(1.0, ry_d - 0.6), cr[5])

        # Zigzag rawhide tension lacing along the upper collar just below drumhead
        y_lace = int(round(y_head + ry_d + 1))
        for x in range(lx, rx + 1):
            c.px(x, y_lace + (x % 2), sw[4] if x < cx_d + 2 else sw[3])

    c.outline_opaque(dw[0], 0, 0, 47, 28)

    # Painted white-clay spiral dots, ochre bands, & bone drumsticks AFTER outlining!
    # Drum 1 (Large): white clay spiral + radial dots + red ochre lower band
    hx1 = 11
    for px_s, py_s in ((hx1, 18), (hx1 + 1, 18), (hx1 + 1, 17), (hx1, 16), (hx1 - 1, 17), (hx1 - 1, 19), (hx1 + 1, 19)):
        c.px(px_s, py_s, cr[6])
    c.px(hx1 - 3, 18, cr[5])
    c.px(hx1 + 3, 18, cr[5])
    c.hline(7, 16, 22, red[3])

    # Drum 2 (Medium): white clay concentric dot ring + red center dot
    hx2 = 25
    c.px(hx2, 19, red[4])
    for dx_d, dy_d in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1)):
        c.px(hx2 + dx_d, 19 + dy_d, cr[6])

    # Drum 3 (Small): white clay dotted chevron
    hx3 = 36
    for dx_d in (-2, -1, 0, 1, 2):
        c.px(hx3 + dx_d, 20 - abs(dx_d) // 2, cr[6])
    c.hline(33, 39, 22, red[3])

    # Pair of bone/leather-tipped tribal drumsticks resting across tenor & small drumheads!
    c.line(22, 9, 29, 11, fw[4])
    c.px(22, 9, cr[6])   # padded hide/bone mallet head 1
    c.line(33, 14, 40, 12, fw[5])
    c.px(34, 14, cr[6])  # padded hide/bone mallet head 2

    return c


# ---------------------------------------------------------------------------
# 9. ph-w04-mys-egg (3x3 = 48x48, Class A)
# Mossy stone pedestal cradling a monumental shimmering golden-amber speckled egg.
# ---------------------------------------------------------------------------
def make_mys_egg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    ms = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    sw = R["straw"]
    yl = R["yellow"]
    org = R["orange"]
    rt = R["rooftile"]
    fw = R["floorwood"]
    aka = R["aka"]
    red = R["red"]
    cr = R["cream"]
    ink = R["ink"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 42.5, 18.0, 3.8, ink[0])

    # Stepped mossy stone pedestal shrine (x=7..40, y=28..43)
    # Lower broad plinth (x=7..40, y=37..43)
    c.rect(7, 37, 40, 39, st[5])  # 3/4 plinth step top
    c.rect(7, 40, 40, 43, st[3])
    c.rect(32, 40, 40, 43, st[2])
    # Mid carved altar block (x=10..37, y=29..37)
    c.rect(10, 29, 37, 31, st[4])
    c.rect(10, 32, 37, 37, st[3])
    c.rect(30, 32, 37, 37, st[1])
    # Lush moss cushions & fern sprigs clinging to pedestal steps
    for mx, my in ((10, 39), (12, 38), (36, 39), (35, 32), (12, 32)):
        c.ellipse(mx, my, 2.5, 1.5, ms[3])
        c.px(mx - 1, my - 1, grn[4])
    add_fern_sprig(c, 8, 41, 2)
    add_fern_sprig(c, 39, 41, 2)

    # Woven golden-straw & emerald-fern nest cushion atop pedestal (cx=23.5, cy=28.5, rx=12.5, ry=4.0)
    for y in range(25, 33):
        for x in range(11, 37):
            dx = (x - 23.5) / 12.5
            dy = (y - 28.5) / 4.0
            if dx * dx + dy * dy <= 1.0:
                weave = (x * 7 + y * 13) % 5
                if weave == 0:
                    col = fol[4] if dy < 0 else fol[2]
                else:
                    col = yl[4] if (dx < 0.2 and dy < 0.3) else (sw[4] if weave < 3 else sw[2])
                c.px(x, y, col)

    # Monumental golden-amber prehistoric dinosaur egg (y=5..29, cx=23.5)
    for y in range(5, 30):
        u = (y - 17.2) / 12.8  # -0.95 at rounded top dome -> +0.92 nestled inside nest
        if abs(u) >= 1.0:
            continue
        # Classic Cartesian ovoid: smooth rounded poles sqrt(1-u^2) * (1 + 0.24*u) wider in lower belly!
        rx = 9.4 * math.sqrt(max(0.0, 1.0 - u * u)) * (1.0 + 0.24 * u)
        if rx < 1.0:
            continue
        lx = int(round(23.5 - rx))
        rx_i = int(round(23.5 + rx))
        for x in range(lx, rx_i + 1):
            nx = (x - 23.5) / max(1.0, rx)
            ny = u * 0.9
            # Spheroidal top-left lighting (-0.55, -0.55)
            light = -(nx + 0.38) * 0.65 - (ny + 0.32) * 0.55 + 0.35
            if light > 0.72:
                col = rt[6]
            elif light > 0.46:
                col = org[5]
            elif light > 0.18:
                col = org[4]
            elif light > -0.12:
                col = org[3]
            elif light > -0.40:
                col = fw[3]
            else:
                col = org[1]
            c.px(x, y, col)

    # Foreground straw & fern wisps overlapping the lower rim of the egg (y=27..30) so it sits snugly INSIDE the nest!
    for nx_w in range(14, 34):
        if (nx_w % 2 == 0) or (nx_w in (15, 31)):
            c.px(nx_w, 29, yl[5] if nx_w < 25 else sw[4])
            c.px(nx_w, 28, sw[5] if nx_w % 4 == 0 else (fol[4] if nx_w % 3 == 0 else yl[4]))
        if nx_w in (16, 20, 25, 29):
            c.px(nx_w, 27, fol[4] if nx_w in (16, 29) else yl[5])

    c.outline_opaque(kr[0], 5, 25, 42, 44)
    c.outline_opaque(org[0], 11, 3, 36, 28)

    # Gleaming golden-ivory specular highlight, dinosaur eggshell speckles, & aura motes AFTER outlining!
    # Specular highlight following tapered upper-left egg curve (x=19..22, y=8..14)
    c.vline(21, 8, 10, cr[6])
    c.vline(20, 10, 13, cr[6])
    c.px(22, 9, rt[6])
    c.px(19, 15, cr[6])

    # Prehistoric speckled dinosaur-egg shell spots (amber-brown & bright gold speckles)
    speckles = [
        (24, 9, org[3]), (25, 10, org[3]),
        (27, 14, fw[2]), (28, 14, fw[2]), (27, 15, org[2]),
        (17, 19, org[3]), (18, 20, org[3]),
        (23, 18, org[2]), (24, 18, org[3]), (23, 19, org[3]),
        (29, 21, org[1]), (30, 22, org[1]),
        (21, 24, fw[2]), (26, 25, org[2]),
    ]
    for sx, sy, scol in speckles:
        c.px(sx, sy, scol)

    # Carved red-ochre solar dots on stone pedestal front + shimmering golden motes around egg!
    for px_d in (17, 23, 24, 30):
        c.px(px_d, 34, red[4] if px_d in (23, 24) else aka[5])
    for mx, my, mcol in ((11, 11, rt[6]), (35, 9, org[5]), (10, 20, org[5]), (36, 19, rt[6])):
        c.px(mx, my, mcol)

    return c


# ---------------------------------------------------------------------------
# 10. ph-w04-mys-prt (4x4 = 64x64, Class A)
# Circular ancient carved stone ring overgrown with ferns and shimmering faintly cyan inside.
# ---------------------------------------------------------------------------
def make_mys_prt() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    ms = R["moss"]
    md = R["midori"]
    gls = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    cr = R["cream"]
    ink = R["ink"]

    # Ground contact shadow beneath wide stepped stone plinth
    c.shadow_ellipse(32.0, 57.5, 26.5, 4.5, ink[0])

    # Stepped mossy stone threshold platform anchoring the ancient ring (x=8..55, y=46..58)
    # 1) 3/4 Top stone platform plane: y=46..52 (7px deep!)
    for y in range(46, 53):
        ins = 3 if y == 46 else (2 if y == 47 else (1 if y in (48, 52) else 0))
        for x in range(8 + ins, 55 - ins + 1):
            if y in (46, 52) and x < 44:
                col = st[5]
            elif 22 <= x <= 41:
                # Subtle cyan portal reflection cast onto the stone threshold step!
                col = tl[3] if y >= 50 else st[4]
            else:
                col = st[4] if x < 42 else fl[3]
            c.px(x, y, col)
    # 2) Front kerb stone wall: y=53..58
    for y in range(53, 59):
        for x in range(9, 55):
            if x in (20, 32, 43):
                col = st[1]  # block joints
            elif x < 20:
                col = st[3]
            elif x < 44:
                col = st[3] if y < 56 else st[2]
            else:
                col = st[1]
            c.px(x, y, col)

    # Monumental segmented circular carved stone ring (cx=31.5, cy=27.5, r_out=23.5, r_in=14.0)
    cx, cy = 31.5, 27.5
    # First: Shimmering ancient cyan time-veil filling the inner portal aperture (r <= 14.2)
    for y in range(12, 44):
        for x in range(16, 48):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r <= 14.3:
                ang = math.atan2(dy, dx)
                swirl = math.sin(r * 0.85 - ang * 2.0)
                if r > 12.2:
                    col = tl[1] if swirl < 0 else gls[2]
                elif r > 9.2:
                    col = gls[3] if swirl < 0.2 else tl[3]
                elif r > 5.8:
                    col = tl[4] if swirl > -0.2 else gls[4]
                elif r > 2.6:
                    col = gls[5] if (x + y) % 2 == 0 else tl[5]
                else:
                    col = gls[6]
                c.px(x, y, col)

    # Second: Carved 12-voussoir megalithic stone ring with true 3/4 depth!
    # Outer top thickness shelf & inner bottom arch sill thickness both catch top-left 3/4 sunlight!
    for y in range(3, 51):
        for x in range(7, 57):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            # 3/4 Rear depth offset ring (shifted (0, -2.5) behind front face)
            r_back = math.hypot(dx, dy + 2.5)
            in_front = 14.0 <= r <= 23.2
            in_top_34 = (14.0 <= r_back <= 23.2) and (dy < 0) and not in_front
            in_sill_34 = (r > 14.0) and (r_back <= 14.0) and (dy > 4.0)

            if in_top_34 or in_sill_34:
                # 3/4 Top stone thickness shelf (at crown & lower inner sill!)
                c.px(x, y, st[6] if dx < 8 else st[5])
            elif in_front:
                ang = math.atan2(dy, dx)
                seg_f = ((ang + math.pi) / (2.0 * math.pi)) * 12.0
                is_joint = abs(seg_f - round(seg_f)) < 0.045
                g = (x * 17 + y * 23) % 11
                if is_joint:
                    col = st[1]
                elif r < 15.3:
                    # Inner ring bevel illuminated by cyan time-portal glow!
                    col = tl[4] if (dx > 0 and dy > 0) else gls[5]
                elif dx + dy < -6.0:
                    col = st[5] if g < 7 else st[4]
                elif dx + dy < 10.0:
                    col = st[3] if g < 7 else fl[3]
                else:
                    col = st[2] if g < 6 else st[1]
                c.px(x, y, col)

    # Lush emerald fern fronds & thick moss cushions overgrowing top-left, right shoulder, & base!
    overgrowth = [
        (17, 10, 4), (24, 6, 3), (46, 13, 4),
        (11, 26, 3), (51, 31, 3),
        (14, 48, 4), (49, 49, 4),
    ]
    for ox, oy, orad in overgrowth:
        for dy in range(-orad, orad + 1):
            for dx in range(-orad, orad + 1):
                if dx * dx + dy * dy <= orad * orad + 1 and c.get_alpha(ox + dx, oy + dy) == 255:
                    if dy < 0 and dx <= 0:
                        col = grn[4] if (dx + dy) % 2 == 0 else fol[5]
                    elif dy > 0:
                        col = fol[1] if (dx + dy) % 2 == 0 else ms[2]
                    else:
                        col = fol[3] if (dx * 3 + dy) % 2 == 0 else md[4]
                    c.px(ox + dx, oy + dy, col)
    # Trailing moss vines hanging slightly into top of portal aperture
    for vx, vh in ((27, 3), (28, 2), (35, 3)):
        for dy in range(vh):
            c.px(vx, 14 + dy, fol[4] if dy == 0 else fol[2])
    add_fern_sprig(c, 11, 53, 3)
    add_fern_sprig(c, 52, 53, 3)

    c.outline_opaque(kr[0], 0, 0, 63, 60)

    # Glowing cyan time-runes on the 12 ring voussoirs & starlight time-sparkles inside veil AFTER outlining!
    for i in range(12):
        ang = 2.0 * math.pi * (i + 0.5) / 12.0
        rx_r = int(round(cx + 18.6 * math.cos(ang)))
        ry_r = int(round(cy + 18.6 * math.sin(ang)))
        # Skip runes covered by heavy moss patches so moss clearly overlaps stone!
        if i not in (7, 8):
            c.px(rx_r, ry_r, gls[6])
            c.px(rx_r + 1, ry_r, tl[4])
            c.px(rx_r, ry_r + 1, cr[5])

    # Luminous 4-point time-star in portal heart & shimmering cyan motes
    c.px(31, 27, wh[6])
    c.px(32, 27, wh[6])
    c.hline(29, 34, 28, gls[6])
    c.vline(31, 25, 30, gls[6])
    for sx, sy in ((25, 22), (38, 23), (24, 32), (37, 33), (31, 19), (32, 36)):
        c.px(sx, sy, wh[6] if (sx + sy) % 2 == 0 else gls[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w04-mys-met", 4, 3, "Class B", make_mys_met),
    ("ph-w04-mys-spr", 3, 4, "Class A", make_mys_spr),
    ("ph-w04-mys-fnt", 3, 3, "Class B", make_mys_fnt),
    ("ph-w04-mys-tre", 4, 5, "Class A", make_mys_tre),
    ("ph-w04-mys-bnf", 3, 3, "Class B", make_mys_bnf),
    ("ph-w04-mys-fod", 4, 2, "Class B", make_mys_fod),
    ("ph-w04-mys-arc", 4, 3, "Class A", make_mys_arc),
    ("ph-w04-mys-drm", 3, 2, "Class B", make_mys_drm),
    ("ph-w04-mys-egg", 3, 3, "Class A", make_mys_egg),
    ("ph-w04-mys-prt", 4, 4, "Class A", make_mys_prt),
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
    stage_box_h = max(260, max_sp4_h + 16)
    footer_h = max(84, max_sp_h + 26)
    cell_w = 328
    cell_h = 16 + stage_box_h + footer_h
    hdr_h = 36

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "PH04 Megalith & Ice-Age Camp - Batch ph04_b04 Meteorite Crater, Sacred Tree, Bonfire & Festival (4x QA | prehistoric.json)",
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
        text_y = y0 + 18 + stage_box_h
        draw.text((x0 + 12, text_y), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, text_y + 18), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(152, 168, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: (it["w"], it["h"]) for it in cat["batches"]["ph04_b04"]["items"]}
    if len(ITEMS) != 10 or {it[0] for it in ITEMS} != set(cat_items.keys()):
        raise ValueError("ITEMS mismatch against catalog.json ph04_b04")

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
