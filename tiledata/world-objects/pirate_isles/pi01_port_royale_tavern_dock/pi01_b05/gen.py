#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI01 batch pi01_b05.

Slug: pi01_port_royale_tavern_dock / Batch: pi01_b05
Title: 항구 대장간·화약고 대포·포탄·화승총·커틀러스 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "pirate-isles.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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
# 1. pi-w01-arm-can (3x2 = 48x32, formClass B)
# Heavy gleaming bronze naval cannon mounted on stepped oak wheeled gun carriage with breeching rope.
# ---------------------------------------------------------------------------
def make_arm_can() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rt = R["rooftile"]
    yl = R["yellow"]
    sw = R["straw"]
    kr = R["kuro"]
    st = R["steel"]
    tl = R["teal"]

    # Rear oak gun-carriage cheek & rear truck wheels peeking in 3/4 depth (y=11..24)
    c.ellipse(17, 21, 2.8, 2.8, dw[2])
    c.ellipse(34, 21, 2.8, 2.8, dw[2])
    c.poly([(13, 12), (26, 12), (35, 18), (13, 18)], wd[2])

    # Gleaming 12-pounder cast-bronze naval cannon barrel pointing left (x=3..41, y=5..15)
    for x in range(4, 39):
        # Tapered bronze barrel profile: thicker breech (right) -> narrower chase (left) + muzzle swell
        if x <= 6:
            r_half = 4  # flared muzzle tulip swell
        elif x <= 14:
            r_half = 2
        elif x <= 26:
            r_half = 3
        else:
            r_half = 4  # heavy breech chamber
        cy_b = 10 + (x - 4) // 16
        for dy in range(-r_half, r_half + 1):
            y = cy_b + dy
            if dy == -r_half:
                col = rt[6] if x % 9 != 0 else yl[5]
            elif dy < 0:
                col = rt[5]
            elif dy == 0:
                col = ch[6]
            elif dy < r_half:
                col = ch[4]
            else:
                col = ch[2]
            c.px(x, y, col)

    # Astragal reinforcing bronze rings & subtle sea-verdigris patina flecks
    for rx_ring in (6, 15, 26, 37):
        cy_r = 10 + (rx_ring - 4) // 16
        c.vline(rx_ring, cy_r - 3, cy_r + 3, rt[6])
        c.px(rx_ring + 1, cy_r + 2, tl[3])
    # Dark bore mouth at muzzle (left x=3..4) + round cascabel knob at breech (right x=39..41)
    c.ellipse(4, 10, 1.4, 3.2, ch[4])
    c.rect(3, 9, 4, 11, kr[0])
    c.ellipse(40, 12, 1.8, 1.8, rt[5])
    c.px(36, 7, kr[1])  # touchhole vent

    # Foreground stepped oak naval gun carriage cheek (x=11..38, y=13..24)
    c.poly([(11, 13), (23, 13), (23, 15), (29, 15), (29, 17), (36, 17), (37, 23), (11, 23)], wd[4])
    c.hline(11, 23, 13, cd[5])
    c.hline(23, 29, 15, cd[5])
    c.hline(29, 36, 17, cd[4])
    c.hline(11, 37, 23, dw[2])
    # Forged-iron trunnion capsquare strap & carriage bolts
    c.rect(20, 12, 23, 14, kr[2])
    c.px(21, 12, st[5])
    for bx, by in ((13, 16), (13, 21), (25, 19), (33, 20)):
        c.px(bx, by, st[4])

    # Foreground twin wooden truck wheels with iron axle linchpins (cx=15, cy=25 and cx=33, cy=25)
    for wx in (15, 33):
        c.ellipse(wx, 25, 3.3, 3.3, wd[3])
        c.ellipse(wx, 25, 2.3, 2.3, cd[4])
        c.rect(wx - 1, 24, wx, 25, kr[2])
        c.px(wx, 25, st[5])

    # Thick golden hemp breeching hawser looping from cascabel down to deck ringbolt (x=35..44, y=12..27)
    c.line(41, 13, 44, 21, yl[4])
    c.line(44, 21, 38, 26, sw[4])
    c.line(38, 26, 23, 25, sw[3])
    c.rect(42, 25, 44, 27, st[3])  # iron deck ringbolt

    c.shadow_under(11, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(15, 8, R["white"][6])
    c.px_if_opaque(26, 8, yl[5])
    c.px_if_opaque(40, 11, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w01-arm-blt (2x2 = 32x32, formClass B)
# Square oak shot-garland frame stacked with a tidy pyramid of dark cast-iron cannonballs.
# ---------------------------------------------------------------------------
def make_arm_blt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    st = R["steel"]

    # 3/4 Square iron-cornered oak shot-garland tray frame (x=4..27, y=18..28)
    c.poly([(7, 18), (24, 18), (27, 23), (4, 23)], cd[4])
    c.hline(7, 24, 18, cd[5])
    c.rect(4, 24, 27, 27, wd[3])
    c.hline(4, 27, 24, wd[4])
    c.hline(4, 27, 27, dw[2])
    # Forged iron corner straps & side carry rings
    for bx in (4, 5, 26, 27):
        c.vline(bx, 24, 27, kr[2])
    c.px(5, 25, st[4])
    c.px(26, 25, st[4])

    def draw_ball(cx: float, cy: float, r: float) -> None:
        c.ellipse(cx, cy, r, r, kr[1])
        c.ellipse(cx - 0.5, cy - 0.5, r * 0.78, r * 0.78, kr[3])
        c.ellipse(cx - 1.0, cy - 1.0, r * 0.45, r * 0.45, st[3])
        c.px(int(round(cx - r * 0.38)), int(round(cy - r * 0.38)), st[5])

    # Back base row of 3 cast-iron cannonballs
    for bx in (10.5, 15.5, 20.5):
        draw_ball(bx, 17.0, 3.2)

    # Foreground base row of 3 cast-iron cannonballs
    for fx in (9.5, 15.5, 21.5):
        draw_ball(fx, 20.5, 3.4)

    # Middle tier of 2/3 cannonballs
    draw_ball(12.5, 14.0, 3.3)
    draw_ball(18.5, 14.0, 3.3)
    draw_ball(15.5, 15.5, 3.4)

    # Top apex cannonball crowning the pyramid
    draw_ball(15.5, 9.8, 3.4)

    c.shadow_under(4, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(14, 8, st[6])
    c.px_if_opaque(8, 19, st[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w01-arm-pwd (2x2 = 32x32, formClass B)
# Wooden powder-magazine rack holding crimson-banded black-powder kegs and coiled slow-match fuse.
# ---------------------------------------------------------------------------
def make_arm_pwd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    rt = R["rooftile"]
    yl = R["yellow"]
    og = R["orange"]
    sw = R["straw"]
    cr = R["cream"]

    # Timber magazine cradle rack on floor (x=4..26, y=21..28)
    c.rect(4, 24, 26, 27, wd[3])
    c.hline(4, 26, 24, cd[4])
    c.rect(6, 21, 8, 28, wd[4])
    c.rect(22, 21, 24, 28, wd[3])

    def draw_powder_keg(cx: int, cy: int) -> None:
        # Dark-stained charcoal-oak barrel belly with vivid crimson warning band & spark-proof copper hoops
        for y in range(cy - 6, cy + 3):
            c.hline(cx - 4, cx + 4, y, kr[2])
            c.px(cx - 4, y, kr[3])
            c.px(cx + 4, y, kr[1])
        # Crimson danger band & copper hoop across upper belly
        c.hline(cx - 4, cx + 4, cy - 4, rd[3])
        c.hline(cx - 4, cx + 4, cy - 3, mp[3])
        c.hline(cx - 4, cx + 4, cy - 5, rt[5])  # copper non-sparking hoop!
        # Circular 3/4 front powder-keg head with crimson rim & pale danger emblem
        c.ellipse(cx, cy + 1, 4.6, 4.4, rd[3])
        c.ellipse(cx, cy + 1, 3.6, 3.4, kr[2])
        # Painted white/gold flame-or-skull hazard mark in center of keg head
        c.rect(cx - 1, cy, cx + 1, cy + 1, cr[5])
        c.px(cx, cy - 1, og[4])
        c.px(cx, cy + 2, rt[5])  # copper bung plug

    # Bottom two black-powder kegs + top pyramid powder keg
    draw_powder_keg(10, 19)
    draw_powder_keg(20, 19)
    draw_powder_keg(15, 10)

    # Coiled slow-match hemp fuse cord at front-right with glowing smoldering tip! (x=20..28, y=23..28)
    c.ellipse(24.0, 26.0, 3.5, 2.0, sw[3])
    c.ellipse_ring(24.0, 26.0, 2.5, 1.3, sw[5], 20)
    c.px(27, 26, rd[4])
    c.px(28, 26, og[5])

    c.shadow_under(4, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(28, 26, yl[5])
    c.px_if_opaque(27, 26, og[5])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w01-arm-swd (2x2 = 32x32, formClass B)
# Oak ship-armory weapon rack bristling with curved steel cutlasses, boarding pikes, and brass hilts.
# ---------------------------------------------------------------------------
def make_arm_swd() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    st = R["steel"]
    rt = R["rooftile"]
    yl = R["yellow"]
    wh = R["white"]

    # Free-standing 3/4 oak ship-armory rack uprights, upper notched rail & lower base trough (x=4..27, y=7..28)
    c.poly([(6, 23), (25, 23), (27, 25), (4, 25)], wd[4])
    c.rect(4, 26, 27, 28, dw[2])
    c.hline(4, 27, 26, wd[3])
    # Side A-frame uprights
    c.rect(5, 8, 7, 26, wd[4])
    c.vline(5, 8, 26, cd[5])
    c.rect(24, 8, 26, 26, wd[3])
    c.vline(24, 8, 26, cd[4])
    # Upper notched crossbar rail
    c.hline(6, 25, 11, cd[5])
    c.hline(6, 25, 12, wd[3])

    # Four curved steel pirate cutlasses resting blade-down or hilt-up in slots (x=8, 12, 16, 20)
    for idx_s, sx in enumerate((9, 13, 17, 20)):
        # Gleaming curved single-edged steel cutlass blade (y=12..24, slight curve at tip)
        for by in range(11, 25):
            curve = 1 if by >= 21 else 0
            c.px(sx + curve, by, st[5] if idx_s % 2 == 0 else st[6])
            c.px(sx + 1 + curve, by, st[3])
        # Solid brass basket-hilt guard & dark leather grip above crossbar (y=5..10)
        c.vline(sx, 6, 9, dw[3])       # leather grip
        c.rect(sx - 1, 8, sx, 10, rt[5])  # curved brass D-guard basket!
        c.px(sx - 1, 9, yl[5])
        c.px(sx, 5, rt[6])             # brass pommel cap

    # Two tall ash-shafted boarding pikes standing in right-hand slots (x=22, 24, y=2..25)
    for px_p, tip_y in ((23, 2), (25, 3)):
        c.vline(px_p, tip_y + 4, 25, cd[4])
        # Forged steel leaf spearhead & crossbar lug
        c.vline(px_p, tip_y, tip_y + 3, st[5])
        c.hline(px_p - 1, px_p + 1, tip_y + 3, st[4])

    # Front rail of lower oak butt-trough securing blade tips (y=24..25)
    c.hline(5, 26, 24, cd[5])

    c.shadow_under(4, 27, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(9, 14, wh[6])
    c.px_if_opaque(17, 15, wh[6])
    c.px_if_opaque(23, 3, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w01-arm-gun (3x2 = 48x32, formClass B)
# Polished dark-wood armory rack displaying long flintlock muskets, blunderbusses, and brass-butt pistols.
# ---------------------------------------------------------------------------
def make_arm_gun() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    ch = R["cha"]
    mp = R["maple"]
    fl = R["foliage"]
    st = R["steel"]
    ib = R["ibushi"]
    rt = R["rooftile"]
    yl = R["yellow"]
    cr = R["cream"]

    # 3/4 Polished dark-mahogany armory cabinet frame & emerald-baize display backboard (x=4..43, y=4..28)
    c.poly([(6, 4), (41, 4), (43, 6), (4, 6)], ch[4])
    c.hline(6, 41, 4, ch[6])
    c.rect(4, 7, 43, 22, mp[2])
    c.rect(7, 8, 40, 21, fl[1])  # dark green armory baize backing
    c.vline(4, 7, 28, ch[5])
    c.vline(43, 7, 28, dw[1])

    # 1) Upper rack tier: Long flintlock sea-service musket (x=9..38, y=9..12)
    c.poly([(9, 10), (15, 9), (15, 12), (9, 12)], ch[5])  # walnut buttstock
    c.vline(9, 10, 12, rt[5])  # brass buttplate
    c.hline(15, 27, 10, ch[4])  # wooden fore-stock
    c.hline(15, 38, 9, st[5])   # gleaming long steel musket barrel
    c.px(17, 8, st[6])          # flintlock hammer cock
    c.px(21, 9, rt[5])          # brass barrel bands
    c.px(26, 9, rt[5])

    # 2) Middle rack tier: Flared-muzzle brass-barreled pirate blunderbuss! (x=10..33, y=14..17)
    c.poly([(10, 15), (16, 14), (16, 17), (10, 17)], mp[4])
    c.hline(16, 29, 15, rt[5])  # solid brass barrel
    c.hline(16, 26, 16, ch[4])
    # Iconic flared trumpet blunderbuss muzzle on right (x=29..32, y=13..17)
    c.poly([(29, 14), (32, 13), (32, 17), (29, 16)], rt[6])
    c.px(18, 13, st[5])         # flintlock pan

    # 3) Right rack hook: Pair of brass-butt flintlock sea pistols (x=34..40, y=12..20)
    c.line(35, 13, 39, 13, ib[6])
    c.line(34, 15, 36, 13, ch[5])
    c.px(34, 15, rt[6])  # brass skull-crusher butt cap

    c.line(35, 18, 39, 18, ib[5])
    c.line(34, 20, 36, 18, ch[5])
    c.px(34, 20, rt[6])

    # Lower 3/4 ammunition & cartridge-box drawer chest (x=4..43, y=22..28)
    c.hline(4, 43, 22, ch[5])
    c.rect(4, 23, 43, 28, ch[3])
    for dx0 in (7, 20, 32):
        c.rect(dx0, 24, dx0 + 8, 27, mp[2])
        c.frame(dx0, 24, dx0 + 8, 27, ch[4])
        c.hline(dx0 + 3, dx0 + 5, 25, rt[5])
    # Curved ivory-and-brass powder horn resting on center ledge (x=20..26, y=19..21)
    c.line(20, 20, 25, 21, cr[5])
    c.px(20, 19, cr[6])
    c.px(26, 21, rt[5])

    c.shadow_under(4, 43, 29, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(23, 9, R["white"][6])
    c.px_if_opaque(31, 14, yl[5])
    c.px_if_opaque(34, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w01-arm-frg (3x2 = 48x32, formClass B)
# Stone-and-brick coastal smithy forge glowing hot orange coals with leather bellows and tongs.
# ---------------------------------------------------------------------------
def make_arm_frg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    st_r = R["stone"]
    br = R["brick"]
    kr = R["kuro"]
    stl = R["steel"]
    ch = R["cha"]
    mp = R["maple"]
    dw = R["darkwood"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]

    # Left: Double-chamber wooden & pleated-leather smithy bellows on timber frame (x=3..17, y=9..27)
    c.rect(5, 21, 13, 27, dw[2])  # bellows support stand
    # Pleated crimson-brown leather bellows chambers
    c.poly([(4, 15), (12, 12), (16, 16), (12, 21), (4, 19)], mp[2])
    c.hline(6, 13, 15, dw[1])  # accordion pleat crease
    c.hline(6, 14, 18, dw[1])
    # Carved oak top & bottom bellows paddles + brass studs + brass tuyere nozzle
    c.poly([(4, 14), (12, 11), (16, 15), (7, 16)], ch[5])
    c.line(4, 14, 12, 11, ch[6])
    c.rect(15, 15, 18, 17, rt[5])  # brass blast-pipe feeding forge
    # Overhead iron & wood bellows pump handle lever (x=4..15, y=8..11)
    c.line(4, 8, 14, 11, stl[4])
    c.rect(3, 7, 5, 9, ch[6])

    # Right & Center: Cut-stone & red-brick coastal smithy forge hearth (x=17..43, y=3..28)
    # Sheet-iron forge smoke hood suspended at top-right (x=21..41, y=3..10)
    c.poly([(25, 3), (37, 3), (41, 9), (21, 9)], kr[3])
    c.hline(25, 37, 3, stl[4])
    c.hline(21, 41, 9, stl[3])
    for rx_riv in range(23, 40, 4):
        c.px(rx_riv, 8, stl[5])

    # 3/4 Raised stone-and-brick forge hearth table (x=17..43, y=12..28)
    c.poly([(19, 12), (41, 12), (43, 18), (17, 18)], st_r[4])
    c.hline(19, 41, 12, st_r[5])
    # Brick & ashlar front elevation with dark coal storage arch underneath
    c.rect(17, 19, 43, 28, br[3])
    for by in (21, 24, 27):
        c.hline(17, 43, by, br[1])
    c.vline(17, 19, 28, st_r[4])
    c.vline(43, 19, 28, st_r[2])
    # Arched coal bunker opening under hearth (x=25..35, y=22..28)
    c.rect(25, 23, 35, 28, kr[0])
    c.hline(26, 34, 22, st_r[3])
    c.ellipse(30, 27, 3.5, 1.5, kr[2])  # unburned coal pile

    # Blazing charcoal & incandescent orange-gold forge coal pit on 3/4 hearth top (x=21..39, y=13..17)
    c.ellipse(30.0, 15.2, 8.5, 2.5, kr[1])
    c.ellipse(30.0, 15.2, 6.8, 2.0, rd[3])
    c.ellipse(30.0, 15.0, 5.2, 1.5, og[4])
    c.ellipse(29.5, 15.0, 3.2, 1.0, yl[4])

    # Long iron blacksmith tongs gripping a white/orange-hot cutlass blade blank in the coals!
    c.line(29, 15, 35, 14, og[5])  # glowing hot steel blade blank
    c.line(35, 14, 44, 16, stl[4])  # iron tongs handles extending right
    c.line(35, 15, 44, 17, kr[3])

    c.shadow_under(5, 43, 29, 29, st_r[1])
    c.outline_silhouette(ink)

    # Post-outline incandescent white-hot forge heart!
    c.px_if_opaque(29, 15, R["white"][6])
    c.px_if_opaque(30, 15, R["white"][6])
    c.px_if_opaque(28, 15, yl[5])
    c.px_if_opaque(31, 15, yl[5])
    c.px_if_opaque(32, 14, og[5])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w01-arm-anv (2x2 = 32x32, formClass B)
# Heavy horned iron blacksmith anvil bolted to a banded oak stump beside quenching water tub.
# ---------------------------------------------------------------------------
def make_arm_anv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    og = R["orange"]

    # Banded oak tree-stump anvil block on left/center (x=5..18, y=15..28)
    c.ellipse(11.5, 16.0, 6.2, 2.2, cd[5])  # pale cut end-grain stump top
    for y in range(17, 28):
        flare = 1 if y >= 26 else 0
        c.hline(6 - flare, 17 + flare, y, wd[3])
        c.px(6 - flare, y, wd[4])
        c.px(9, y, dw[2])   # bark furrow
        c.px(13, y, wd[4])
        c.px(17 + flare, y, dw[1])
    # Forged-iron stump hoop band at y=20
    c.hline(6, 17, 20, kr[2])
    c.hline(7, 11, 20, st[4])

    # Heavy horned forged-iron London-pattern blacksmith anvil (x=3..20, y=8..16)
    # Conical pointed beak horn extending left (x=3..8, y=9..12)
    c.poly([(3, 10), (8, 9), (8, 12)], st[4])
    c.line(3, 10, 8, 9, st[6])
    # Flat polished steel working face & heel step on right (x=8..20, y=8..10)
    c.poly([(8, 8), (19, 8), (20, 10), (8, 10)], st[5])
    c.hline(8, 19, 8, st[6])
    c.px(17, 9, kr[0])  # square hardy tool hole
    # Waisted cast-iron anvil body & splayed bolted feet (x=7..17, y=11..16)
    c.rect(9, 11, 15, 14, kr[3])
    c.vline(10, 11, 14, st[3])
    c.rect(7, 15, 17, 16, kr[2])
    c.px(8, 15, st[4])
    c.px(16, 15, st[4])

    # Blacksmith's cross-peen hammer resting atop anvil face (x=11..17, y=4..8)
    c.rect(11, 6, 14, 8, kr[3])
    c.hline(11, 14, 6, st[5])
    c.line(13, 6, 17, 3, ch[5])  # ash hammer handle

    # Right side: Iron-hooped oak slack-tub brimming with quenching water + hot iron bar (x=19..28, y=16..28)
    for y in range(18, 28):
        c.hline(20, 28, y, ch[4])
        c.px(20, y, ch[5])
        c.px(24, y, wd[3])
        c.px(28, y, dw[2])
    c.hline(20, 28, 20, kr[2])
    c.hline(20, 28, 25, kr[2])
    # Cool blue-teal quenching water surface inside oak tub
    c.ellipse(24.0, 17.5, 4.2, 1.8, wd[4])
    c.ellipse(24.0, 17.5, 3.3, 1.2, gl[4])
    c.px(23, 17, gl[6])
    # Newly quenched iron bar sticking out of tub with faint warm tip
    c.line(25, 17, 27, 12, kr[3])
    c.px(24, 17, og[4])

    c.shadow_under(5, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(10, 8, R["white"][6])
    c.px_if_opaque(23, 17, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w01-arm-mor (2x2 = 32x32, formClass B)
# Squat angled brass siege mortar mounted on heavy bolted timber fortress bed.
# ---------------------------------------------------------------------------
def make_arm_mor() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rt = R["rooftile"]
    yl = R["yellow"]
    kr = R["kuro"]
    st = R["steel"]

    # Massive bolted oak fortress mortar bed (x=4..27, y=18..27)
    c.poly([(6, 18), (25, 18), (27, 22), (4, 22)], cd[4])
    c.hline(6, 25, 18, cd[5])
    c.rect(4, 23, 27, 27, wd[3])
    c.hline(4, 27, 23, wd[4])
    c.hline(4, 27, 27, dw[2])
    # Heavy forged-iron bed straps, bolts & end manoeuvring rings
    for sx in (7, 15, 23):
        c.vline(sx, 19, 27, kr[2])
        c.px(sx, 24, st[5])
    c.rect(3, 24, 4, 26, st[4])
    c.rect(27, 24, 28, 26, kr[3])

    # Wooden elevation quoin bolster wedged under mortar barrel (x=9..14, y=16..20)
    c.poly([(9, 16), (14, 16), (14, 20), (9, 20)], ch[5])

    # Squat thick-walled gleaming brass coastal siege mortar angled 45° upper-left (x=7..22, y=5..20)
    # Main cylindrical brass mortar body
    mortar_poly = [(11, 5), (17, 11), (22, 17), (17, 21), (11, 16), (7, 10)]
    c.poly(mortar_poly, ch[5])
    # Upper-left sunlit brass highlights & reinforcing rings along mortar body
    c.poly([(11, 5), (15, 9), (12, 13), (7, 10)], rt[5])
    c.line(11, 6, 19, 15, rt[6])
    c.line(13, 16, 19, 11, rt[6])  # heavy brass trunnion bolster band

    # Forged-iron trunnion capsquare clamping mortar pivot to timber bed (x=15..19, y=16..21)
    c.rect(16, 16, 19, 21, kr[2])
    c.vline(16, 16, 21, st[4])

    # Wide flared brass muzzle lip & deep dark bore mouth facing upper-left (cx=9.5, cy=8.0)
    c.ellipse(9.5, 8.0, 3.8, 3.2, rt[6])
    c.ellipse(9.5, 8.2, 2.5, 2.0, kr[0])
    c.px(8, 7, kr[2])

    # Two heavy cast-iron mortar bomb shells resting beside bed at front-right (x=21..28, y=23..28)
    for bx, by in ((22, 26), (26, 26)):
        c.ellipse(bx, by, 2.2, 2.2, kr[1])
        c.px(bx - 1, by - 1, st[5])
        c.px(bx, by - 2, rt[5])  # brass fuse plug lug on bomb shell!

    c.shadow_under(4, 28, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(12, 6, R["white"][6])
    c.px_if_opaque(14, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w01-arm-trp (2x2 = 32x32, formClass B)
# Open ironbound deck chest packed with four-prong grappling hooks, chains, and boarding axes.
# ---------------------------------------------------------------------------
def make_arm_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    kr = R["kuro"]
    st = R["steel"]
    sw = R["straw"]
    yl = R["yellow"]

    # Tilted-back open iron-strapped oak lid at rear (x=5..26, y=4..12)
    c.poly([(6, 4), (25, 4), (26, 9), (5, 9)], wd[4])
    c.hline(6, 25, 4, cd[5])
    for sx in (6, 15, 24):
        c.vline(sx, 4, 11, kr[2])
    # Dark interior well of open deck chest (x=6..25, y=9..16)
    c.rect(6, 9, 25, 16, dw[0])

    # Packed boarding gear bristling out of chest interior:
    # 1) Coiled golden boarding rope & iron chain inside center well
    c.ellipse(15.5, 14.0, 4.5, 2.0, sw[4])
    c.ellipse(15.5, 13.5, 3.0, 1.3, yl[4])

    # 2) Forged steel four-prong grappling hook clawing over front-left lip! (x=7..15, y=7..19)
    c.vline(11, 7, 16, st[5])       # central grapple shank
    c.ellipse_ring(11, 7, 1.5, 1.5, st[5], 12)
    # Four curved barbed steel flukes
    c.line(11, 14, 7, 11, st[5])
    c.px(7, 12, st[6])
    c.line(11, 14, 15, 11, st[4])
    c.px(15, 12, st[5])
    c.line(11, 15, 9, 18, st[6])    # prong hooking forward over chest rim!
    c.line(11, 15, 13, 18, st[4])

    # 3) Crescent-bladed pirate boarding axe leaning out on right (x=18..25, y=6..16)
    c.line(19, 15, 22, 6, ch[5])    # ash axe haft
    c.poly([(21, 7), (25, 6), (25, 11), (21, 9)], st[5])  # broad steel axe blade
    c.vline(25, 6, 11, st[6])
    c.line(21, 8, 19, 8, st[4])     # rear boarding spike!

    # Heavy ironbound oak deck chest front box (x=5..26, y=16..27)
    c.rect(5, 16, 26, 27, wd[3])
    c.hline(5, 26, 16, cd[4])
    c.hline(5, 26, 21, dw[2])
    # Re-draw foreground grapple prong & draped iron chain hanging down over front chest wall!
    c.line(11, 15, 9, 19, st[6])
    c.px(8, 18, st[5])
    for cy_ch in range(16, 25, 2):
        cx_ch = 7 if (cy_ch // 2) % 2 == 0 else 8
        c.rect(cx_ch, cy_ch, cx_ch + 1, cy_ch + 1, st[4])
    # Iron chest corner straps & center iron hasp
    for sx in (5, 6, 25, 26):
        c.vline(sx, 16, 27, kr[2])
    c.rect(15, 17, 17, 21, st[4])
    c.px(16, 19, kr[1])

    c.shadow_under(5, 26, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(25, 7, R["white"][6])
    c.px_if_opaque(9, 18, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w01-arm-trgt (2x3 = 32x48, formClass B)
# Wooden-framed straw pistol target riddled with scorched shot holes on tripod legs.
# ---------------------------------------------------------------------------
def make_arm_trgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    yl = R["yellow"]
    rd = R["red"]
    cr = R["cream"]
    kr = R["kuro"]
    ap = R["asphalt"]
    st = R["steel"]

    # Rear third wooden tripod easel prop leg (x=15..18, y=26..40)
    c.line(15, 22, 18, 40, wd[2])
    c.line(16, 22, 19, 40, dw[2])

    # Front splayed twin timber tripod legs & horizontal target support ledge (y=5..44)
    c.rect(14, 3, 17, 7, cd[4])  # top easel mast apex
    c.line(12, 28, 7, 44, cd[5])
    c.line(13, 28, 8, 44, wd[4])
    c.line(19, 28, 24, 44, cd[4])
    c.line(18, 28, 23, 44, wd[3])
    # Horizontal timber crossbar cradle holding round target at y=29..31
    c.rect(5, 29, 26, 31, wd[4])
    c.hline(5, 26, 29, cd[5])
    c.px(8, 30, st[4])
    c.px(23, 30, st[4])

    # Circular oak-framed braided-straw pistol target (cx=15.5, cy=18.0, r=10.2)
    cx, cy = 15.5, 18.0
    c.ellipse(cx, cy, 10.4, 10.4, wd[3])   # weathered oak outer hoop frame
    c.ellipse_ring(cx, cy, 10.0, 10.0, cd[4], 64)
    c.ellipse(cx, cy, 9.0, 9.0, sw[4])     # braided golden straw face

    # Concentric straw coil texture + crimson outer target ring
    c.ellipse_ring(cx, cy, 7.5, 7.5, sw[3], 56)
    c.ellipse_ring(cx, cy, 6.2, 6.2, rd[3], 48)
    c.ellipse_ring(cx, cy, 5.5, 5.5, rd[2], 44)
    c.ellipse(cx, cy, 4.4, 4.4, yl[4])

    # Painted charcoal-and-cream pirate skull silhouette & crimson bullseye in target center!
    c.ellipse(cx, cy - 0.5, 3.0, 2.8, kr[2])
    c.rect(14, 16, 17, 18, cr[5])   # skull cranium
    c.rect(15, 19, 16, 20, cr[4])   # skull jaw teeth
    c.px(14, 17, kr[1])             # left eye socket
    c.px(17, 17, kr[1])             # right eye socket
    c.px(15, 17, rd[4])             # crimson forehead bullseye mark!

    # Five scorched black-powder musket-ball shot holes with frayed straw wisps!
    shot_holes = [(16, 17), (13, 14), (19, 16), (12, 21), (18, 22)]
    for hx, hy in shot_holes:
        c.px(hx, hy, kr[0])
        c.px(hx + 1, hy, ap[1])     # powder burn smudge
        c.px(hx - 1, hy - 1, yl[5])  # frayed straw splinter

    # Two spent lead musket balls & torn paper wadding on ground beneath target
    c.px(12, 43, st[4])
    c.px(16, 42, cr[4])
    c.px(20, 43, st[3])

    c.shadow_under(6, 10, 44, 45, R["stone"][1])
    c.shadow_under(21, 25, 44, 45, R["stone"][1])
    c.shadow_under(16, 20, 40, 41, R["stone"][1])
    c.outline_silhouette(ink)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w01-arm-can", 3, 2, "Class B", make_arm_can),
    ("pi-w01-arm-blt", 2, 2, "Class B", make_arm_blt),
    ("pi-w01-arm-pwd", 2, 2, "Class B", make_arm_pwd),
    ("pi-w01-arm-swd", 2, 2, "Class B", make_arm_swd),
    ("pi-w01-arm-gun", 3, 2, "Class B", make_arm_gun),
    ("pi-w01-arm-frg", 3, 2, "Class B", make_arm_frg),
    ("pi-w01-arm-anv", 2, 2, "Class B", make_arm_anv),
    ("pi-w01-arm-mor", 2, 2, "Class B", make_arm_mor),
    ("pi-w01-arm-trp", 2, 2, "Class B", make_arm_trp),
    ("pi-w01-arm-trgt", 2, 3, "Class B", make_arm_trgt),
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
    cell_w, cell_h = 320, 360
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (13, 23, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI01 Port Royale Tavern & Dock - Batch pi01_b05 Naval Cannons, Armory & Smithy (4x QA | pirate-isles.json)",
        fill=(235, 232, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 244
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 49, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 62, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 86, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 86, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 60, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(240, 235, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(163, 174, 186, 255))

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

    verify_against_catalog("pi01_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
