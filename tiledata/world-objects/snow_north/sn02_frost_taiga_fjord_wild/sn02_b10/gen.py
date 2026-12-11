#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b10.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b10
Title: 설원 바닥 발자국·썰매 자국·눈더미·얼음 균열 데칼 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down ground decals (decal=True for all 10 items)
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sn-w02-dec-fpt (3x2 = 48x32, Class B, decal=True)
# Crisp recessed boot footprints trailing across pure white powder snow.
# ---------------------------------------------------------------------------
def make_dec_fpt() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal
    wh = R["white"]
    cw = R["coolwhite"]

    # Alternating left/right boot steps trailing across powder snow
    steps = [
        (7, 23),
        (13, 17),
        (19, 22),
        (25, 15),
        (31, 20),
        (37, 13),
        (42, 17),
    ]
    for bx, by in steps:
        # Soft displaced powder snow halo around each boot impression
        c.ellipse(bx + 0.5, by + 0.5, 4.4, 2.8, wh[5])
        c.ellipse(bx + 1.0, by + 1.2, 3.8, 2.2, wh[6])
        # Boot heel (left) + sole (right) recessed cavity
        # North/top-left recessed shadow wall
        c.rect(bx - 2, by - 1, bx - 1, by, cw[1])
        c.rect(bx + 1, by - 1, bx + 3, by, cw[1])
        # Compressed snow sole floor
        c.rect(bx - 2, by + 1, bx - 1, by + 1, cw[3])
        c.rect(bx + 1, by + 1, bx + 3, by + 1, cw[3])
        c.px(bx, by, cw[2])  # arch bridge
        # Crisp sunlit south-east snow lip
        c.hline(bx - 2, bx + 3, by + 2, wh[6])
        c.px(bx + 4, by + 1, wh[6])

    return c


# ---------------------------------------------------------------------------
# 2. sn-w02-dec-paw (2x2 = 32x32, Class B, decal=True)
# Deep shadowed canine and bear paw prints pressed into snow.
# ---------------------------------------------------------------------------
def make_dec_paw() -> Canvas:
    c = Canvas(2, 2)  # 32x32, decal
    wh = R["white"]
    cw = R["coolwhite"]

    # 1) Large broad 5-toed bear paw print at lower-left (cx=11, cy=20)
    c.ellipse(11.0, 20.0, 7.2, 6.2, wh[5])
    c.ellipse(11.8, 21.0, 6.4, 5.2, wh[6])
    # Broad kidney-shaped bear heel/metacarpal pad
    c.ellipse(11.0, 21.8, 4.2, 2.5, cw[2])
    c.ellipse(10.8, 21.2, 3.8, 1.8, cw[1])
    c.hline(8, 14, 24, wh[6])
    # Five distinct bear toe pads + claw prick dots above
    bear_toes = [(6, 17), (8, 15), (11, 15), (14, 15), (16, 17)]
    for tx, ty in bear_toes:
        c.rect(tx, ty, tx + 1, ty + 1, cw[1])
        c.px(tx, ty + 1, cw[3])
        c.px(tx, ty - 2, cw[0])  # sharp claw tip mark

    # 2) Crisp 4-toed wolf paw print at upper-right (cx=22, cy=10)
    c.ellipse(22.0, 10.5, 5.5, 5.0, wh[5])
    c.ellipse(22.6, 11.2, 4.8, 4.2, wh[6])
    # Triangular wolf heel pad
    c.poly([(20, 13), (22, 10), (24, 13)], cw[1])
    c.hline(20, 24, 13, cw[3])
    c.hline(20, 24, 14, wh[6])
    # Four symmetric canine toe pads + claw pricks
    wolf_toes = [(18, 9), (20, 7), (23, 7), (25, 9)]
    for tx, ty in wolf_toes:
        c.rect(tx, ty, tx + 1, ty + 1, cw[1])
        c.px(tx + 1, ty + 1, cw[3])
        c.px(tx, ty - 1, cw[0])

    return c


# ---------------------------------------------------------------------------
# 3. sn-w02-dec-sld (4x2 = 64x32, Class B, decal=True)
# Twin parallel grooved runner tracks carved smoothly through snowfield.
# ---------------------------------------------------------------------------
def make_dec_sld() -> Canvas:
    c = Canvas(4, 2)  # 64x32, decal
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]

    # Gentle S-curve twin sled runner tracks across x=3..60
    for x in range(3, 61):
        t = (x - 3) / 57.0
        curve = int(3.0 * math.sin(2.0 * math.pi * t * 0.85))
        y_top_runner = 9 + curve
        y_bot_runner = 20 + curve

        for ry in (y_top_runner, y_bot_runner):
            # Displaced snow shoulder above & below each runner groove
            c.px(x, ry - 2, wh[5])
            c.px(x, ry - 1, cw[1])  # recessed north inner shadow wall
            c.px(x, ry, gl[5] if x % 3 != 0 else cw[3])  # slick compressed icy runner floor
            c.px(x, ry + 1, cw[4])
            c.px(x, ry + 2, wh[6])  # sunlit south snow ridge
            c.px(x, ry + 3, wh[5])

    # Subtle puller/dog boot scuffs between the two runner grooves
    for sx in range(10, 55, 9):
        t = (sx - 3) / 57.0
        mid_y = 15 + int(3.0 * math.sin(2.0 * math.pi * t * 0.85)) + ((sx // 9) % 2 - 1)
        c.rect(sx, mid_y, sx + 2, mid_y + 1, cw[3])
        c.px(sx, mid_y, cw[2])
        c.hline(sx, sx + 2, mid_y + 2, wh[6])

    return c


# ---------------------------------------------------------------------------
# 4. sn-w02-dec-drf (3x2 = 48x32, Class B, decal=True)
# Sculpted wind-rippled white snowdrift with cool pale-blue underside shadow.
# ---------------------------------------------------------------------------
def make_dec_drf() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal
    wh = R["white"]
    cw = R["coolwhite"]

    # Leeward cool pale-blue underside shadow apron (south-east side of wind cornice)
    c.ellipse(25.0, 18.5, 18.5, 7.5, cw[3])
    c.ellipse(25.5, 19.2, 16.0, 6.2, cw[2])
    c.ellipse(26.5, 20.5, 17.5, 5.5, cw[4])

    # Windward sunlit sculpted snowdrift dome (north-west facing top-left light)
    c.ellipse(22.5, 14.2, 18.5, 7.5, wh[5])
    c.ellipse(21.0, 12.8, 15.5, 5.8, wh[6])

    # Sweeping sharp wind-carved sastrugi cornice crest & delicate wind ripples
    for x in range(6, 42):
        t = (x - 6) / 35.0
        crest_y = 16 - int(3.2 * math.sin(math.pi * t)) + int(1.0 * math.sin(t * 7.0))
        c.px(x, crest_y, wh[6])
        c.px(x, crest_y - 1, wh[6])
        c.px(x, crest_y + 1, cw[2])
        c.px(x, crest_y + 2, cw[3])
        # Upper delicate wind-ripple wave lines across sunlit slope
        if 10 <= x <= 36:
            rip_y = crest_y - 4
            if rip_y >= 6:
                c.px(x, rip_y, cw[4])
                c.px(x, rip_y - 1, wh[6])

    return c


# ---------------------------------------------------------------------------
# 5. sn-w02-dec-crk (3x2 = 48x32, Class B, decal=True)
# Crisp white star-shaped fracture network across clear blue lake ice.
# ---------------------------------------------------------------------------
def make_dec_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Translucent clear-blue lake ice glaze pad with frosted border
    c.ellipse(23.5, 15.5, 19.2, 9.8, cw[4])
    c.ellipse(23.5, 15.5, 18.0, 8.8, gl[4])
    c.ellipse(23.5, 15.5, 15.5, 7.4, gl[3])
    c.ellipse(24.5, 16.0, 11.5, 5.4, bl[3])

    # Central impact star point at (22, 15) + 8 jagged radiating fracture rays
    cx, cy = 22, 15
    rays = [
        [(22, 15), (16, 11), (9, 9)],
        [(22, 15), (20, 10), (18, 7)],
        [(22, 15), (28, 11), (35, 9)],
        [(22, 15), (31, 15), (40, 15)],
        [(22, 15), (29, 19), (37, 21)],
        [(22, 15), (23, 20), (25, 23)],
        [(22, 15), (16, 19), (10, 22)],
        [(22, 15), (13, 15), (6, 16)],
    ]
    # Subsurface dark-blue refraction shadow offset +1px below white cracks
    for pts in rays:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1, gl[1])
    # Concentric spiderweb ring fractures connecting adjacent rays
    ring1 = [(16, 11), (20, 10), (28, 11), (31, 15), (29, 19), (23, 20), (16, 19), (13, 15)]
    for i in range(len(ring1)):
        p1 = ring1[i]
        p2 = ring1[(i + 1) % len(ring1)]
        c.line(p1[0], p1[1], p2[0], p2[1], gl[6])

    # Crisp white primary star fracture lines & shattered impact core
    for pts in rays:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], wh[6] if i == 0 else gl[6])
    c.ellipse(cx, cy, 2.0, 1.4, wh[6])

    return c


# ---------------------------------------------------------------------------
# 6. sn-w02-dec-ndl (2x2 = 32x32, Class B, decal=True)
# Scatter of dark-green spruce needles and brown pine cones resting on snow.
# ---------------------------------------------------------------------------
def make_dec_ndl() -> Canvas:
    c = Canvas(2, 2)  # 32x32, decal
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    fo = R["foliage"]
    md = R["midori"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Soft irregular snow cushions so pine cones & needles sit naturally on snow ground
    c.ellipse(14.5, 16.5, 11.0, 8.2, wh[5])
    c.ellipse(19.5, 18.0, 8.5, 6.8, cw[4])
    c.ellipse(13.0, 15.0, 8.5, 6.0, wh[6])

    # Fallen dark-green spruce needle twigs & scattered single needles
    sprigs = [
        (7, 13, 11, 11, fo[2]),
        (9, 12, 8, 9, fo[3]),
        (17, 12, 22, 10, fo[1]),
        (19, 11, 21, 14, md[3]),
        (13, 21, 18, 23, fo[2]),
        (15, 22, 13, 24, fo[3]),
        (22, 15, 26, 17, md[2]),
        (7, 19, 10, 18, fo[2]),
        (15, 16, 17, 15, fo[3]),
    ]
    for x0, y0, x1, y1, ncol in sprigs:
        c.line(x0, y0, x1, y1, ncol)

    # Three detailed 3/4 scaled brown spruce/pine cones resting on snow
    cones = [
        (11, 15, 3.0, 2.1),
        (20, 19, 3.2, 2.2),
        (15, 10, 2.3, 1.7),
    ]
    for cx, cy, rx, ry in cones:
        # Cool snow contact shadow under cone
        c.ellipse(cx + 0.8, cy + 1.0, rx, ry, cw[2])
        # Scaled brown pine cone body
        c.ellipse(cx, cy, rx, ry, dw[2])
        c.ellipse(cx - 0.3, cy - 0.3, rx * 0.8, ry * 0.8, ch[4])
        # Individual cone scales + tiny snow speck on top
        c.px(int(cx - 1), int(cy), ch[6])
        c.px(int(cx + 1), int(cy - 1), ch[5])
        c.px(int(cx), int(cy + 1), wd[2])
        c.px(int(cx - 1), int(cy - 1), wh[6])

    return c


# ---------------------------------------------------------------------------
# 7. sn-w02-dec-frs (2x2 = 32x32, Class B, decal=True)
# Delicate crystalline cyan-white hoarfrost bloom over dark stone.
# ---------------------------------------------------------------------------
def make_dec_frs() -> Canvas:
    c = Canvas(2, 2)  # 32x32, decal
    st = R["stone"]
    pv = R["pavement"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Flat dark fjord slate stone patch exposed on ground (x=4..27, y=6..25)
    c.poly([(9, 7), (22, 6), (27, 12), (26, 21), (19, 25), (9, 24), (4, 18), (5, 11)], pv[1])
    c.poly([(10, 8), (21, 7), (25, 12), (24, 20), (18, 23), (10, 22), (6, 17), (7, 11)], st[1])
    # Subtle natural stone cleavage seam
    c.line(8, 16, 23, 13, pv[0])

    # Delicate 6-rayed dendritic cyan-white hoarfrost crystal fern blooming from (15, 15)
    cx, cy = 15, 15
    # Outer cyan frost halo tips
    fronds = [
        (15, 8),
        (22, 11),
        (22, 19),
        (15, 22),
        (8, 19),
        (8, 11),
    ]
    for fx, fy in fronds:
        c.line(cx, cy, fx, fy, gl[5])
        # Feathery side crystal barbs branching off each main ray
        mx = (cx + fx) // 2
        my = (cy + fy) // 2
        c.px(mx - 1, my, gl[6])
        c.px(mx + 1, my, gl[6])
        c.px(mx, my - 1, cw[5])
        c.px(mx, my + 1, cw[5])
        c.px(fx, fy, gl[6])

    # Bright crystalline white frost star core
    c.hline(cx - 3, cx + 3, cy, wh[5])
    c.vline(cx, cy - 3, cy + 3, wh[5])
    c.ellipse(cx, cy, 1.6, 1.6, wh[6])
    # Secondary frost crystal rosettes near stone edges
    for rx, ry in ((21, 15), (10, 15), (17, 10)):
        c.px(rx, ry, wh[6])
        c.px(rx - 1, ry, gl[5])
        c.px(rx + 1, ry, gl[5])

    return c


# ---------------------------------------------------------------------------
# 8. sn-w02-dec-mel (3x2 = 48x32, Class B, decal=True)
# Thawed dark-earth and wet-pebble patch breaking through melting snow edge.
# ---------------------------------------------------------------------------
def make_dec_mel() -> Canvas:
    c = Canvas(3, 2)  # 48x32, decal
    sl = R["soil"]
    ea = R["earth"]
    st = R["stone"]
    ms = R["moss"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Outer melting scalloped snow rim
    c.ellipse(23.5, 16.0, 19.5, 9.8, wh[5])
    c.ellipse(16.0, 14.5, 12.0, 7.5, wh[6])
    c.ellipse(31.5, 17.2, 12.0, 7.2, wh[5])

    # Translucent wet slushy snow transition collar
    c.ellipse(23.5, 16.2, 16.8, 8.0, cw[4])
    c.ellipse(16.5, 15.0, 10.0, 5.8, cw[3])
    c.ellipse(31.0, 17.2, 9.8, 5.6, gl[4])

    # Exposed thawed dark boreal mud & earth core
    c.ellipse(23.5, 16.5, 14.5, 6.6, sl[1])
    c.ellipse(23.5, 16.8, 12.5, 5.4, sl[2])
    c.ellipse(21.5, 16.5, 8.5, 3.8, ea[0])
    # North recessed snow-melt undercut shadow (1px top edge inside thaw hole)
    for x in range(11, 37):
        for y in range(9, 15):
            if tuple(c.buf[y, x]) == sl[1] and tuple(c.buf[y - 1, x]) in (cw[3], cw[4], gl[4]):
                c.px(x, y, sl[0])

    # Wet glistening river pebbles & hardy tundra moss tuft emerging in thawed earth
    pebbles = [
        (16, 16, 2.2, 1.5),
        (24, 18, 2.5, 1.6),
        (30, 16, 2.0, 1.4),
        (20, 14, 1.6, 1.2),
    ]
    for px_p, py_p, rx_p, ry_p in pebbles:
        c.ellipse(px_p, py_p, rx_p, ry_p, st[2])
        c.px(px_p - 1, py_p, st[4])
        c.px(px_p - 1, py_p - 1, wh[6])  # wet specular glint!

    # Tiny green moss sprout
    c.rect(26, 14, 28, 15, ms[2])
    c.px(27, 14, ms[4])

    return c


# ---------------------------------------------------------------------------
# 9. sn-w02-dec-ang (2x2 = 32x32, Class B, decal=True)
# Playful recessed snow-angel imprint pressed into soft winter powder.
# ---------------------------------------------------------------------------
def make_dec_ang() -> Canvas:
    c = Canvas(2, 2)  # 32x32, decal
    wh = R["white"]
    cw = R["coolwhite"]

    # Soft bed of fresh winter powder snow (x=3..28, y=3..28)
    c.ellipse(15.5, 15.5, 12.5, 11.8, wh[5])
    c.ellipse(14.5, 14.5, 10.5, 10.0, wh[6])

    # Recessed snow-angel silhouette centered at (15.5, 15.5):
    # 1) Sweeping left & right angel wing fans (x=5..13 and x=18..26, y=9..18)
    c.poly([(13, 12), (6, 8), (5, 14), (7, 18), (13, 15)], cw[3])
    c.poly([(18, 12), (25, 8), (26, 14), (24, 18), (18, 15)], cw[3])
    # North/upper recessed wing shadow walls
    c.line(13, 12, 6, 8, cw[1])
    c.line(6, 8, 5, 13, cw[1])
    c.line(18, 12, 25, 8, cw[1])
    # Sunlit south wing snow ridges
    c.line(6, 18, 13, 16, wh[6])
    c.line(18, 16, 25, 18, wh[6])

    # 2) Round head impression at top (cx=15.5, cy=7.5)
    c.ellipse(15.5, 7.5, 2.4, 2.2, cw[3])
    c.hline(14, 17, 6, cw[1])
    c.hline(14, 17, 10, wh[6])

    # 3) Torso & flared snow-skirt / leg-sweep triangle (x=10..21, y=11..25)
    c.poly([(14, 11), (17, 11), (21, 24), (10, 24)], cw[3])
    c.vline(14, 11, 17, cw[2])
    c.line(14, 15, 10, 24, cw[1])
    c.line(16, 18, 15, 24, wh[5])  # ridge between two leg sweeps
    # Crisp bright displaced snow ridge along bottom hem
    c.hline(10, 21, 25, wh[6])
    c.hline(11, 20, 26, wh[6])

    return c


# ---------------------------------------------------------------------------
# 10. sn-w02-dec-bld (2x2 = 32x32, Class B, decal=True)
# Snapped feathered arrow and scuff marks pressed into snow.
# ---------------------------------------------------------------------------
def make_dec_bld() -> Canvas:
    c = Canvas(2, 2)  # 32x32, decal
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mt = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Scuffed & trampled snow patch (x=4..27, y=7..26)
    c.ellipse(16.0, 17.5, 11.5, 8.2, wh[5])
    c.ellipse(15.0, 16.8, 9.8, 6.8, wh[6])

    # Recessed struggle/hoof scuff gouges in snow
    for gx0, gy0, gx1, gy1 in ((8, 17, 14, 19), (14, 21, 21, 22), (11, 14, 16, 15)):
        c.line(gx0, gy0, gx1, gy1, cw[2])
        c.line(gx0, gy0 + 1, gx1, gy1 + 1, cw[3])
        c.line(gx0 + 1, gy0 + 2, gx1 + 1, gy1 + 2, wh[6])

    # Subtle crimson hunting trail spatter drops pressed into snow
    for bx, by, bcol in ((13, 18, rd[3]), (15, 19, mp[3]), (16, 18, rd[4]), (19, 21, mp[4]), (11, 20, rd[2])):
        c.px(bx, by, bcol)

    # Snapped wooden arrow — rear fletched half sticking obliquely out of snow ((14,17) -> (7,9))
    c.line(14, 17, 7, 9, wd[2])
    c.line(14, 16, 7, 8, cd[5])
    # Jagged pale splintered break at (14,17)
    c.px(15, 17, R["yellow"][4])
    # Red-and-white striped feather fletching near nock ((7,8)..(9,11))
    c.line(7, 8, 9, 7, rd[4])
    c.line(8, 9, 10, 8, wh[6])
    c.line(7, 9, 6, 11, rd[3])
    c.line(8, 10, 7, 12, wh[5])

    # Snapped front half of arrow lying on snow with forged steel broadhead ((17,16) -> (25,18))
    c.line(17, 17, 23, 18, cw[2])  # contact shadow on snow
    c.line(17, 16, 23, 17, cd[4])
    c.px(17, 16, R["yellow"][4])  # matching snapped wood end
    # Barbed steel broadhead half-tucked in snow at (23..26, 16..18)
    c.poly([(23, 16), (26, 17), (23, 18)], mt[3])
    c.px(24, 16, mt[5])
    c.px(23, 18, dw[1])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-dec-fpt", 3, 2, "Class B (decal)", make_dec_fpt),
    ("sn-w02-dec-paw", 2, 2, "Class B (decal)", make_dec_paw),
    ("sn-w02-dec-sld", 4, 2, "Class B (decal)", make_dec_sld),
    ("sn-w02-dec-drf", 3, 2, "Class B (decal)", make_dec_drf),
    ("sn-w02-dec-crk", 3, 2, "Class B (decal)", make_dec_crk),
    ("sn-w02-dec-ndl", 2, 2, "Class B (decal)", make_dec_ndl),
    ("sn-w02-dec-frs", 2, 2, "Class B (decal)", make_dec_frs),
    ("sn-w02-dec-mel", 3, 2, "Class B (decal)", make_dec_mel),
    ("sn-w02-dec-ang", 2, 2, "Class B (decal)", make_dec_ang),
    ("sn-w02-dec-bld", 2, 2, "Class B (decal)", make_dec_bld),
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
    cell_w, cell_h = 368, 456
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b10 Snow Footprints, Sled Tracks & Ice Decals (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 50, 255),
            outline=(66, 86, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 14
        stage_zone_h = 336
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 136, 166, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(112, 142, 174, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(231, 243, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 184, 206, 255))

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

    verify_against_catalog("sn02_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
