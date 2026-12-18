#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b09.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b09
Title: 해변 조선공·어부 오두막 가구·그물건조대·소금통 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respects decal=true on pi-w01-fsh-pdl)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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
# 1. pi-w01-fsh-rck (3x2 = 48x32, formClass B)
# Driftwood A-frame fish-drying rack hung with rows of salted split cod and silver mackerel.
# ---------------------------------------------------------------------------
def make_fsh_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    rw = R["straw"]
    cr = R["cream"]
    yl = R["yellow"]
    st = R["steel"]
    nv = R["navy"]

    # Rear legs of left & right driftwood A-frames (3/4 depth)
    c.line(7, 5, 11, 25, wd[2])
    c.line(40, 5, 44, 25, wd[2])

    # Upper & lower horizontal driftwood drying poles (y=6..7 and y=16..17)
    c.rect(5, 6, 42, 7, cd[4])
    c.hline(5, 42, 6, cd[5])
    c.rect(4, 16, 43, 17, cd[3])
    c.hline(4, 43, 16, cd[4])

    # Upper row: Salted split butterfly cod fillets (golden-ivory salted flesh)
    for fx in (11, 18, 25, 32, 37):
        c.px(fx, 8, rw[4])  # Twine loop
        c.poly([(fx, 8), (fx - 2, 13), (fx + 2, 13)], cr[4])
        c.vline(fx - 1, 9, 13, cr[5])
        c.vline(fx, 10, 13, yl[3])  # Salted spine crease
        c.px(fx - 1, 14, cr[3])
        c.px(fx + 1, 14, cr[3])

    # Lower row: Hanging whole blue-silver mackerels
    for mx in (10, 16, 22, 28, 34):
        c.px(mx, 18, rw[4])
        c.rect(mx - 1, 19, mx + 1, 24, st[4])
        c.vline(mx - 1, 19, 24, st[5])
        c.vline(mx + 1, 19, 24, nv[3])
        # Forked fish tail dangling at y=25..26
        c.px(mx - 1, 25, nv[2])
        c.px(mx + 1, 25, st[4])

    # Front legs of left & right driftwood A-frames + hemp rope lashings
    c.line(7, 4, 3, 28, cd[5])
    c.line(8, 4, 4, 28, cd[3])
    c.line(40, 4, 36, 28, cd[4])
    c.line(41, 4, 37, 28, wd[3])
    # Rope lashings at top apices
    c.rect(6, 5, 8, 7, rw[4])
    c.rect(39, 5, 41, 7, rw[4])

    c.shadow_under(3, 12, 28, 29, R["stone"][1])
    c.shadow_under(36, 44, 28, 29, R["stone"][1])
    c.shadow_under(11, 35, 28, 28, R["stone"][1])
    c.outline_silhouette(wd[0])
    c.px_if_opaque(15, 20, R["white"][6])
    c.px_if_opaque(27, 20, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-fsh-trp (2x2 = 32x32, formClass B)
# Cluster of woven wooden-slat lobster pots tangled with damp kelp and cork marker buoys.
# ---------------------------------------------------------------------------
def make_fsh_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    rw = R["straw"]
    fl = R["foliage"]
    rd = R["red"]
    cr = R["cream"]

    def draw_lobster_pot(x0: int, y0: int, w: int, h: int) -> None:
        # Half-barrel D-arch slatted wooden lobster trap
        c.rect(x0, y0 + 2, x0 + w, y0 + h, dw[1])
        c.hline(x0 + 1, x0 + w - 1, y0, cd[5])
        c.hline(x0, x0 + w, y0 + 1, cd[4])
        # Horizontal wooden lath slats
        for sy in range(y0 + 2, y0 + h, 2):
            c.hline(x0, x0 + w, sy, rw[3] if sy > y0 + 4 else cd[4])
        # Curved willow rib hoops
        for rx_h in (x0, x0 + w // 2, x0 + w):
            c.vline(rx_h, y0 + 1, y0 + h, wd[3])
            c.px(rx_h, y0 + 1, cd[5])
        # Dark netted funnel entry eye on front end
        c.rect(x0 + 2, y0 + 4, x0 + 4, y0 + h - 2, dw[0])
        c.px(x0 + 2, y0 + 4, rw[4])

    # Bottom-left & bottom-right lobster pots
    draw_lobster_pot(3, 16, 12, 11)
    draw_lobster_pot(16, 17, 12, 11)
    # Upper stacked lobster pot
    draw_lobster_pot(9, 6, 13, 10)

    # Draped wet emerald sea-kelp ribbons across traps
    c.line(11, 7, 13, 14, fl[3])
    c.line(12, 8, 15, 17, fl[4])
    c.line(21, 16, 24, 24, fl[2])
    c.px(23, 21, fl[4])

    # Twin red-and-white painted cork marker buoys on coiled line at front-left/right
    for bx, by in ((6, 14), (25, 15)):
        c.ellipse(bx, by, 2.2, 1.8, rd[3])
        c.hline(bx - 1, bx + 1, by, cr[5])
        c.px(bx - 1, by - 1, rd[4])
    c.line(7, 15, 9, 17, rw[4])

    c.shadow_under(3, 28, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-fsh-tub (2x2 = 32x32, formClass B)
# Wide iron-hooped oak seawater tub brimming with live crabs, clams, and splashing water.
# ---------------------------------------------------------------------------
def make_fsh_tub() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["steel"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    og = R["orange"]
    kn = R["kinari"]

    # Wide squat oak stave seawater tub body (cx=15.5, y=10..27)
    for y in range(11, 28):
        rx = 11.2 - (y - 11) * 0.08
        xl = int(round(15.5 - rx))
        xr = int(round(15.5 + rx))
        for x in range(xl, xr + 1):
            if (x - 5) % 4 == 0:
                col = dw[2]
            elif x < 12:
                col = fw[4]
            elif x < 19:
                col = fw[3]
            else:
                col = wd[2]
            c.px(x, y, col)

    # Twin riveted dark-iron hoops & rope ear handles
    for hy in (16, 23):
        c.rect(5, hy, 26, hy + 1, st[2])
        c.px(8, hy, st[4])
        c.px(16, hy, st[4])
        c.px(23, hy, st[1])
    c.rect(3, 14, 4, 17, R["straw"][4])
    c.rect(27, 14, 28, 17, R["straw"][3])

    # 3/4 Top oak rim & brimming turquoise seawater surface (cy=10.5, rx=11, ry=4.5)
    c.ellipse(15.5, 10.5, 11.2, 4.6, cd[5])
    c.ellipse(15.5, 10.8, 9.6, 3.5, tl[3])
    c.ellipse(14.5, 10.5, 7.0, 2.4, tl[4])
    c.hline(10, 17, 10, gl[5])

    # Live crimson-orange harbor crabs with raised claws + pale clams inside tub water
    # Crab 1 (left-front)
    c.ellipse(11, 11, 2.2, 1.5, rd[3])
    c.px(10, 10, rd[4])
    c.px(9, 8, rd[4])   # Raised left pincer
    c.px(13, 8, og[4])  # Raised right pincer
    # Crab 2 (right-rear)
    c.ellipse(20, 10, 2.0, 1.4, og[3])
    c.px(19, 8, rd[4])
    c.px(22, 8, rd[3])
    # Pale clams peeking in center-right
    c.rect(15, 12, 17, 13, kn[5])

    # Splash droplets spilling over front lip
    c.px(14, 15, gl[5])
    c.px(15, 17, gl[6])

    c.shadow_under(5, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(12, 9, R["white"][6])
    c.px_if_opaque(18, 11, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-fsh-smk (2x3 = 32x48, formClass B)
# Tall timber seaside fish smokehouse cabinet venting pale wisps from its iron chimney flue.
# ---------------------------------------------------------------------------
def make_fsh_smk() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    sn = R["stone"]
    st = R["steel"]
    kr = R["kuro"]
    og = R["orange"]
    yl = R["yellow"]
    cw = R["coolwhite"]

    # Stone firebox hearth foundation (x=6..25, y=38..44) with glowing ember draft slot
    c.rect(6, 38, 25, 44, sn[3])
    c.hline(6, 25, 38, sn[4])
    for sx in (11, 17, 21):
        c.vline(sx, 39, 43, sn[2])
    c.rect(13, 41, 18, 43, kr[1])
    c.hline(14, 17, 42, og[4])

    # Tall smoke-darkened timber cabinet walls (x=7..24, y=15..37)
    c.rect(7, 15, 24, 37, wd[3])
    c.vline(7, 15, 37, cd[4])
    c.vline(24, 15, 37, dw[2])
    for vx in range(10, 23, 3):
        c.vline(vx, 16, 37, dw[2])

    # Front plank smokehouse door with forged iron strap hinges & wooden turn-bar latch
    c.frame(10, 18, 21, 36, fw[3])
    c.hline(9, 14, 21, kr[2])   # Upper iron strap hinge
    c.hline(9, 14, 33, kr[2])   # Lower iron strap hinge
    c.px(11, 21, st[4])
    c.px(11, 33, st[4])
    c.rect(19, 26, 22, 27, cd[5])  # Wooden latch bar
    # Carved/painted smoked golden kipper fish emblem on door
    c.ellipse(16, 26, 2.2, 1.2, og[3])
    c.px(14, 26, yl[4])

    # Sloped 3/4 driftwood-plank shed roof (x=4..27, y=10..15)
    c.poly([(6, 10), (25, 10), (27, 15), (4, 15)], fw[3])
    c.hline(6, 25, 10, cd[5])
    c.hline(5, 26, 12, wd[2])
    c.hline(4, 27, 15, dw[2])

    # Dark cast-iron chimney flue pipe + drifting pale smoke wisps (x=19..24, y=2..11)
    c.rect(19, 6, 22, 11, kr[2])
    c.vline(19, 6, 11, st[4])
    c.hline(18, 23, 6, st[3])

    c.shadow_under(6, 25, 45, 45, sn[1])
    c.outline_silhouette(dw[0])

    # Post-outline live smoke-wood ember glint & clean drifting pale smoke puffs above flue
    c.px_if_opaque(15, 42, yl[5])
    c.rect(20, 3, 22, 4, cw[4])
    c.rect(22, 1, 24, 2, cw[5])
    c.px(21, 3, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-fsh-buo (2x2 = 32x32, formClass B)
# Pile of weathered red-and-white striped wooden harbor buoys and netted green glass fishing floats.
# ---------------------------------------------------------------------------
def make_fsh_buo() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    rw = R["straw"]
    wd = R["wood"]
    rd = R["red"]
    cr = R["cream"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    st = R["steel"]

    # Base bed of tangled tarred fishing net & golden rope on dock (x=4..27, y=22..28)
    c.ellipse(16, 25, 11, 3.2, rw[2])
    for nx in range(6, 26, 3):
        c.line(nx, 23, nx + 2, 27, rw[4])

    # Back-left tall conical red-and-white painted wooden channel buoy (x=5..14, y=6..24)
    c.ellipse(9.5, 16, 4.2, 7.5, rd[3])
    c.rect(6, 13, 13, 18, cr[5])
    c.vline(7, 11, 20, cr[6])
    c.hline(7, 12, 11, rd[4])
    c.hline(7, 12, 20, rd[2])
    c.ellipse_ring(9.5, 7, 1.5, 1.5, st[4], 14)  # Top iron mooring ring

    # Front-left leaning red-and-white wooden torpedo buoy (x=4..14, y=20..27)
    c.ellipse(9, 24, 5.0, 2.8, rd[3])
    c.rect(8, 22, 10, 26, cr[5])
    c.px(7, 23, rd[4])

    # Three netted sea-green & turquoise blown-glass fishing floats on right (x=13..27, y=10..27)
    floats = [
        (18, 14, 4.2, tl),   # Upper turquoise glass sphere
        (23, 21, 4.4, fl),   # Front-right emerald glass sphere
        (15, 22, 3.8, gl),   # Center-front sea-blue glass sphere
    ]
    for fx, fy, fr, framp in floats:
        c.ellipse(fx, fy, fr, fr, framp[3])
        c.ellipse(fx - 1, fy - 1, fr * 0.65, fr * 0.65, framp[4])
        # Knotted hemp net diamond mesh wrapping glass sphere
        c.line(int(fx - fr + 1), int(fy), int(fx), int(fy + fr - 1), rw[3])
        c.line(int(fx), int(fy - fr + 1), int(fx + fr - 1), int(fy), rw[3])
        c.line(int(fx - fr + 1), int(fy), int(fx), int(fy - fr + 1), rw[4])

    c.shadow_under(4, 27, 29, 29, R["stone"][1])
    c.outline_silhouette(wd[0])

    # Post-outline blown-glass specular highlights
    c.px_if_opaque(16, 12, R["white"][6])
    c.px_if_opaque(21, 19, R["white"][6])
    c.px_if_opaque(14, 20, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-fsh-oar (2x3 = 32x48, formClass B)
# Leaning timber dockside rack holding wooden rowboat oars, iron harpoons, and bamboo fishing rods.
# ---------------------------------------------------------------------------
def make_fsh_oar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    rw = R["straw"]
    st = R["steel"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]

    # Dockside timber rack trough box at bottom (x=4..27, y=38..44) + side A-posts (y=18..43)
    c.poly([(6, 37), (25, 37), (27, 40), (4, 40)], dw[1])
    c.rect(4, 40, 27, 44, wd[3])
    c.hline(4, 27, 40, cd[4])
    c.rect(5, 18, 7, 39, wd[3])
    c.vline(5, 18, 39, cd[4])
    c.rect(24, 18, 26, 39, wd[3])
    # Rear crossbar behind leaning gear
    c.hline(6, 25, 19, wd[2])

    # Left: Two wide-bladed wooden rowboat oars (blades up for classic harbor silhouette, x=7..13, y=5..39)
    for ox, tip_col in ((8, rd[3]), (12, bl[3])):
        c.vline(ox, 15, 39, cd[4])
        c.rect(ox - 1, 5, ox + 1, 14, fw[4])
        c.vline(ox - 1, 5, 14, cd[5])
        c.hline(ox - 1, ox + 1, 6, tip_col)
        c.hline(ox - 1, ox + 1, 7, tip_col)

    # Center: Two barbed forged-iron whaling/turtle harpoons on dark ash shafts (x=15..19, y=3..39)
    for hx, hy_tip in ((16, 4), (19, 6)):
        c.vline(hx, hy_tip + 6, 39, dw[3])
        c.vline(hx, hy_tip, hy_tip + 5, st[5])
        # Barbed harpoon flukes
        c.px(hx - 1, hy_tip + 2, st[4])
        c.px(hx + 1, hy_tip + 2, st[3])
        # Coiled hemp retrieval line bound around shaft
        c.rect(hx - 1, 24, hx + 1, 26, rw[4])

    # Right: Slender golden bamboo fishing rods with dangling line & red/white bobber (x=21..26, y=3..39)
    c.line(22, 39, 23, 3, rw[5])
    c.line(23, 39, 25, 6, yl[3])
    # Fine fishing line & red-and-white float bobber hanging from rod tip
    c.vline(26, 7, 15, R["coolwhite"][3])
    c.px(26, 16, rd[4])
    c.px(26, 17, R["white"][6])

    # Front notched keeper rail across y=21 holding tools inside rack
    c.hline(5, 26, 21, cd[5])
    c.hline(5, 26, 22, wd[3])

    c.shadow_under(4, 27, 45, 45, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(16, 4, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-fsh-slt (2x2 = 32x32, formClass B)
# Weathered wooden coastal handcart heaped high with sparkling white sea-salt crystals and scoop.
# ---------------------------------------------------------------------------
def make_fsh_slt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]

    # Partial rear wheel peeking behind cart
    c.ellipse_ring(16, 20, 4.5, 4.0, wd[2], 28)

    # Glistening Conical Mound of Coarse Solar Sea-Salt Crystals (x=5..23, y=5..16)
    for dy in range(11):
        y = 15 - dy
        xl = 5 + int(dy * 0.75)
        xr = 23 - int(dy * 0.85)
        for x in range(xl, xr + 1):
            # Sunlit top-left pure white salt facets, cool blue-grey shadow on right slope
            if x < (xl + xr) // 2 - 1 or dy >= 8:
                col = wh[6] if ((x + y) % 3 != 0) else wh[5]
            elif x <= (xl + xr) // 2 + 2:
                col = cw[5] if ((x * 3 + y) % 2 == 0) else wh[5]
            else:
                col = cw[3] if ((x + y) % 2 == 0) else cw[4]
            c.px(x, y, col)

    # Carved dark-wood salt scoop stuck into right slope of salt mound (x=18..23, y=6..11)
    c.poly([(18, 9), (21, 7), (22, 10), (19, 11)], wd[4])
    c.line(21, 8, 24, 6, cd[5])

    # 3/4 Weathered driftwood handcart trough & twin push handles (x=3..29, y=13..20)
    c.poly([(3, 15), (24, 15), (26, 13), (5, 13)], cd[4])
    c.rect(3, 16, 25, 19, wd[3])
    c.hline(3, 25, 16, cd[5])
    for rx_rib in (7, 13, 19):
        c.vline(rx_rib, 16, 19, dw[2])
    # Projecting push handles on right
    c.line(25, 15, 29, 13, wd[3])
    c.line(25, 18, 29, 16, cd[4])

    # Left wooden prop leg (x=5..6, y=20..28)
    c.rect(5, 20, 6, 28, wd[3])

    # Foreground spoked wooden wheel with iron rim (cx=15, cy=23, r=5)
    c.ellipse(15, 23, 5.0, 5.0, st[2])
    c.ellipse(15, 23, 3.8, 3.8, wd[4])
    c.ellipse(15, 23, 2.4, 2.4, dw[1])
    c.hline(12, 18, 23, cd[4])
    c.vline(15, 20, 26, cd[4])
    c.px(15, 23, st[4])

    c.shadow_under(5, 24, 29, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(12, 7, wh[6])
    c.px_if_opaque(10, 10, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-fsh-shl (2x2 = 32x32, formClass B)
# Woven reed coastal baskets overflowing with iridescent mother-of-pearl oyster shells.
# ---------------------------------------------------------------------------
def make_fsh_shl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    rw = R["straw"]
    cd = R["cedar"]
    dw = R["darkwood"]
    kn = R["kinari"]
    pk = R["pink"]
    tl = R["teal"]
    wh = R["white"]

    def draw_shell_basket(cx: int, cy: int, rx: int, ry_body: int) -> None:
        # Woven golden-reed cylindrical basket
        c.ellipse(cx, cy + ry_body, rx, 2.5, cd[2])
        c.rect(cx - rx, cy, cx + rx, cy + ry_body, rw[3])
        for wy in range(cy + 1, cy + ry_body, 2):
            for wx in range(cx - rx + 1, cx + rx, 2):
                c.px(wx, wy, rw[4] if wx < cx else cd[3])
        c.ellipse(cx, cy, rx + 0.5, 2.8, rw[4])
        c.ellipse(cx, cy, rx - 1.0, 1.8, dw[2])

        # Fan-shaped iridescent mother-of-pearl shells heaped inside
        shell_offsets = [(-rx + 3, -1, pk[4], tl[4]), (0, -2, kn[5], pk[5]), (rx - 3, -1, tl[4], kn[5]), (-1, 0, kn[4], wh[6])]
        for dx, dy, c_main, c_iri in shell_offsets:
            sx, sy = cx + dx, cy + dy
            c.ellipse(sx, sy, 2.4, 1.8, c_main)
            c.px(sx - 1, sy - 1, c_iri)
            c.px(sx, sy, wh[6])

    # Back-left large reed basket brimming with pearl shells
    draw_shell_basket(11, 12, 6, 8)
    # Front-right medium reed basket brimming with pearl shells
    draw_shell_basket(21, 18, 6, 7)

    # Spilled open iridescent pearl oyster shell resting on dock at front-left (x=5..13, y=22..27)
    c.ellipse(9, 25, 3.8, 2.2, kn[4])
    c.ellipse(9, 25, 2.5, 1.4, pk[4])
    c.px(8, 24, tl[5])
    c.px(9, 25, wh[6])  # Loose gleaming pearl

    c.shadow_under(5, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(dw[0])
    c.px_if_opaque(9, 25, wh[6])
    c.px_if_opaque(11, 10, wh[6])
    c.px_if_opaque(21, 16, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-fsh-bnc (3x1 = 48x16, formClass A)
# Sun-bleached driftwood coastal bench lashed together with hemp rope.
# ---------------------------------------------------------------------------
def make_fsh_bnc() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    rw = R["straw"]

    # Stout driftwood stump legs (left, center, right: y=9..13)
    for lx in (6, 22, 38):
        c.rect(lx, 9, lx + 3, 13, wd[3])
        c.vline(lx, 9, 13, cd[4])
        c.vline(lx + 3, 9, 13, dw[2])

    # 3/4 Sun-bleached split-driftwood seat planks (top plane y=3..8, thick front bark edge y=9)
    # Rear driftwood plank (y=3..5)
    c.poly([(5, 3), (42, 3), (43, 5), (4, 5)], cd[5])
    c.hline(6, 41, 3, cd[6])
    # Natural split seam gap line at y=6
    c.hline(4, 43, 6, wd[2])
    # Front driftwood plank (y=6..8) + front face (y=9..10)
    c.poly([(4, 6), (43, 6), (44, 8), (3, 8)], cd[4])
    c.hline(4, 43, 7, cd[5])
    c.rect(4, 9, 43, 10, wd[3])
    # Driftwood grain knots
    c.px(15, 4, wd[3])
    c.px(31, 7, wd[3])

    # Golden hemp rope criss-cross lashings binding ends of driftwood planks (x=6..9 and x=38..41)
    for rx0 in (6, 38):
        c.vline(rx0, 3, 10, rw[4])
        c.vline(rx0 + 2, 3, 10, rw[3])
        c.line(rx0, 4, rx0 + 2, 8, rw[5])

    c.shadow_under(5, 42, 14, 14, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-fsh-pdl (2x2 = 32x32, formClass B, decal=true)
# Flat damp driftwood-dock puddle scattered with green kelp strands and tiny white shells.
# ---------------------------------------------------------------------------
def make_fsh_pdl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    ms = R["moss"]
    kn = R["kinari"]
    pk = R["pink"]

    # Flat damp dock puddle decal (decal=true): ZERO vertical wall, ZERO drop shadow!
    # Organic multi-lobed seawater puddle built from overlapping ellipses (outer damp rim -> shallow teal/glass water)
    lobes = [
        (14.5, 16.0, 9.5, 6.2),
        (21.0, 14.0, 6.0, 4.5),
        (10.0, 19.5, 5.5, 3.8),
        (19.5, 20.5, 5.5, 3.5),
    ]
    # 1) Damp dark wet-timber perimeter ring
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx, ly, rx + 1.0, ry + 0.9, gl[1])
    # 2) Deep puddle body
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx, ly, rx, ry, gl[3])
    # 3) Translucent turquoise shallow inner water
    for lx, ly, rx, ry in lobes:
        c.ellipse(lx - 0.5, ly - 0.3, rx * 0.72, ry * 0.68, tl[3])
    # 4) Sky reflection highlights on upper-left water surface
    c.hline(10, 15, 13, gl[5])
    c.hline(11, 13, 12, gl[6])
    c.hline(19, 22, 12, gl[5])

    # Small satellite splash droplets around puddle
    c.ellipse(5, 13, 1.6, 1.1, gl[2])
    c.px(5, 13, gl[4])
    c.ellipse(26, 23, 1.8, 1.2, gl[2])
    c.px(26, 23, tl[3])

    # Wet emerald & olive sea-kelp fronds meandering across puddle & damp edge
    kelp_pts_1 = [(7, 17), (9, 16), (11, 17), (13, 16), (15, 17), (17, 19), (19, 19)]
    for idx_k, (kx, ky) in enumerate(kelp_pts_1):
        c.px(kx, ky, fl[3] if idx_k % 2 == 0 else fl[2])
        c.px(kx, ky + 1, fl[1])
    # Kelp air-bladder bulbs
    c.px(11, 16, ms[4])
    c.px(16, 18, ms[4])

    kelp_pts_2 = [(18, 14), (20, 15), (22, 15), (24, 16), (25, 17)]
    for kx, ky in kelp_pts_2:
        c.px(kx, ky, ms[3])
        c.px(kx - 1, ky + 1, fl[2])

    # Tiny white & pink beach shells scattered along puddle rim
    c.rect(8, 21, 9, 22, kn[5])
    c.px(8, 21, R["white"][6])
    c.rect(22, 19, 23, 20, pk[4])
    c.px(22, 19, pk[5])
    c.px(15, 11, kn[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-fsh-rck", 3, 2, "formClass B", make_fsh_rck),
    ("pi-w01-fsh-trp", 2, 2, "formClass B", make_fsh_trp),
    ("pi-w01-fsh-tub", 2, 2, "formClass B", make_fsh_tub),
    ("pi-w01-fsh-smk", 2, 3, "formClass B", make_fsh_smk),
    ("pi-w01-fsh-buo", 2, 2, "formClass B", make_fsh_buo),
    ("pi-w01-fsh-oar", 2, 3, "formClass B", make_fsh_oar),
    ("pi-w01-fsh-slt", 2, 2, "formClass B", make_fsh_slt),
    ("pi-w01-fsh-shl", 2, 2, "formClass B", make_fsh_shl),
    ("pi-w01-fsh-bnc", 3, 1, "formClass A", make_fsh_bnc),
    ("pi-w01-fsh-pdl", 2, 2, "formClass B (decal)", make_fsh_pdl),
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
    cols, rows = 5, 2
    cell_w, cell_h = 336, 424
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (19, 25, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b09 Fisherman Hut, Racks & Traps (4x QA | pirate-isles.json)",
        fill=(238, 232, 218, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 37, 50, 255),
            outline=(68, 82, 102, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 65, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 88, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 88, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(102, 118, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 48, 62, 255), outline=(112, 128, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 236, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 180, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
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

    verify_against_catalog("pi01_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
