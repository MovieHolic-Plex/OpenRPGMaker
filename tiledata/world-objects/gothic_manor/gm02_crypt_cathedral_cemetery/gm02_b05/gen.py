#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM02 batch gm02_b05.

Slug: gm02_crypt_cathedral_cemetery / Batch: gm02_b05
Title: 공동묘지 연철 울타리·철문·묘지기 삽·손수레·안개등 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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
# 1. gm-w02-grd-gat (4x4 = 64x64, Class A)
# Imposing wrought-iron gothic graveyard double gate framed by stone pillars and lanterns.
# ---------------------------------------------------------------------------
def make_grd_gat() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    org = R["orange"]
    wh = R["white"]
    ch = R["cha"]
    ms = R["moss"]
    ink = kr[0]

    # Stone driveway threshold slab across center opening (x=13..50, y=55..59)
    c.rect(13, 55, 50, 59, fl[2])
    c.hline(13, 50, 55, st[4])

    # Left & Right Rusticated Ashlar Stone Gate Piers (x=3..13 and x=50..60, y=15..59)
    for px0, lit in ((3, True), (50, False)):
        c.rect(px0, 54, px0 + 10, 59, fl[1])
        c.hline(px0, px0 + 10, 54, st[4])
        c.rect(px0 + 1, 18, px0 + 9, 54, st[2] if lit else fl[2])
        c.vline(px0 + 1, 18, 54, st[5] if lit else st[3])
        c.vline(px0 + 9, 18, 54, fl[1] if lit else fl[0])
        for jy in range(24, 52, 7):
            c.hline(px0 + 2, px0 + 8, jy, fl[0])
        # 3/4 Stepped Pyramid Stone Cornice Cap (y=14..18)
        c.rect(px0, 15, px0 + 10, 18, st[4])
        c.hline(px0, px0 + 10, 15, st[5])
        c.poly([(px0 + 1, 15), (px0 + 5, 12), (px0 + 9, 15)], st[5] if lit else st[4])
        # Wrought-Iron Pier Lantern atop each stone pier (y=3..12)
        lx = px0 + 5
        c.vline(lx, 10, 12, kr[2])
        c.rect(lx - 2, 5, lx + 2, 10, kr[2])
        c.poly([(lx - 3, 5), (lx, 2), (lx + 3, 5)], kr[3])
        c.px(lx, 1, sl[5])
        # Glowing amber lantern glass inside iron frame
        c.rect(lx - 1, 6, lx + 1, 9, org[4])
        c.px(lx, 7, wh[6])
        c.px(lx, 8, org[5])

    # Moss spots on stone piers
    c.px(4, 52, ms[3])
    c.px(5, 53, ms[2])
    c.px(58, 53, ms[2])

    # Soaring Gothic Curved Wrought-Iron Double Gates (x=14..49, y=7..55)
    # Scrolled wrought-iron overthrow arch & central gothic cross spire (y=3..18)
    for x in range(14, 50):
        dist = abs(x - 31.5) / 17.5
        y_arch = int(round(8 + dist * dist * 12))
        c.px(x, y_arch, sl[4])
        c.px(x, y_arch + 1, kr[2])
        if x % 3 == 0:
            # Spear finials rising above curved gate rail!
            c.vline(x, y_arch - 3, y_arch - 1, kr[3])
            c.px(x, y_arch - 4, sl[6])

    # Central gate meeting stiles & tall Gothic Cross Finial (x=31..32, y=2..55)
    c.vline(31, 2, 55, sl[4])
    c.vline(32, 2, 55, kr[2])
    c.hline(29, 34, 4, sl[6])
    c.px(31, 2, wh[6])

    # Vertical Wrought-Iron Gate Pickets & Lower Dog-Bars
    for bx in range(16, 49, 3):
        if bx in (31, 32):
            continue
        dist = abs(bx - 31.5) / 17.5
        y_top = int(round(10 + dist * dist * 12))
        c.vline(bx, y_top, 54, kr[2])
        if bx % 6 == 1:
            c.vline(bx, y_top + 2, 48, sl[4])
    # Horizontal gate cross-rails & central brass lock box
    for hy in (24, 38, 52):
        c.hline(14, 49, hy, kr[2])
        c.hline(14, 49, hy - 1, sl[3])
    # Scrollwork circles in mid-band & brass lock escutcheon
    for sx in (22, 41):
        c.ellipse_ring(sx, 31, 3.0, 4.0, sl[4], steps=32)
    c.rect(30, 36, 33, 40, ch[5])
    c.px(31, 37, ch[7])

    c.outline_silhouette(ink)
    c.shadow_under(3, 60, 60, 61, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 2. gm-w02-grd-fen (4x2 = 64x32, Class B)
# Horizontal section of spiked black wrought-iron cemetery fence set in low stone wall.
# ---------------------------------------------------------------------------
def make_grd_fen() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    ms = R["moss"]
    ink = kr[0]

    # Low weathered stone dwarf wall: 3/4 flat coping top plane (y=18..21) + front ashlar face (y=22..28)
    c.rect(1, 18, 62, 21, st[4])
    c.hline(1, 62, 18, st[5])
    c.hline(1, 62, 21, st[2])
    c.rect(1, 22, 62, 28, fl[2])
    c.hline(1, 62, 28, fl[0])
    # Ashlar block joints & moss patches along stone base
    for jx in range(9, 60, 11):
        c.vline(jx, 22, 27, fl[0])
        c.vline(jx + 1, 22, 27, st[3])
    c.hline(2, 61, 25, fl[1])
    for mx in (6, 7, 24, 25, 47, 48, 49):
        c.px(mx, 26, ms[3])
        c.px(mx + 1, 27, ms[2])

    # Horizontal forged-iron fence rails (upper rail y=8, lower rail y=16)
    c.hline(1, 62, 8, sl[4])
    c.hline(1, 62, 9, kr[2])
    c.hline(1, 62, 16, kr[2])

    # Spiked Black Wrought-Iron Pickets (alternating tall fleur-de-lis spears & mid dog-bars)
    for i, px_pos in enumerate(range(3, 62, 4)):
        if i % 2 == 0:
            # Tall Gothic Spear Finial Picket (y=3..18)
            c.vline(px_pos, 4, 18, kr[2])
            c.vline(px_pos, 6, 15, sl[4])
            c.px(px_pos, 2, wh_tip := R["white"][5])
            c.px(px_pos, 3, sl[5])
            c.px(px_pos - 1, 5, sl[4])
            c.px(px_pos + 1, 5, kr[3])
        else:
            # Intermediate short spiked picket (y=6..18)
            c.vline(px_pos, 7, 18, kr[2])
            c.px(px_pos, 6, sl[5])

    # Thicker square wrought-iron intermediate stanchion posts at x=3 and x=59
    for sx in (3, 59):
        c.rect(sx - 1, 4, sx + 1, 19, kr[2])
        c.vline(sx - 1, 4, 19, sl[4])
        c.px(sx, 2, sl[6])
        c.hline(sx - 1, sx + 1, 3, sl[5])

    c.outline_silhouette(ink)
    c.shadow_under(1, 62, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 3. gm-w02-grd-lmp (2x4 = 32x64, Class A)
# Curved vintage Victorian wrought-iron graveyard gas lamp glowing pale blue-gold.
# ---------------------------------------------------------------------------
def make_grd_lmp() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    gl = R["glass"]
    org = R["orange"]
    wh = R["white"]
    ms = R["moss"]
    ink = kr[0]

    # Mossy stone curb & octagonal cast-iron pedestal base (x=7..17, y=49..60)
    c.rect(7, 57, 17, 60, st[2])
    c.hline(7, 17, 57, st[4])
    c.px(8, 58, ms[3])
    c.poly([(9, 57), (10, 49), (14, 49), (15, 57)], kr[2])
    c.vline(10, 49, 56, sl[4])
    c.hline(9, 15, 49, sl[5])

    # Tall fluted cast-iron lamppost shaft (x=11..13, y=10..49) + ladder crossbar (y=23)
    c.vline(11, 10, 49, sl[4])
    c.vline(12, 10, 49, kr[2])
    c.vline(13, 10, 49, kr[1])
    for ky in (36, 23, 14):
        c.hline(10, 14, ky, sl[5])
    # Traditional Victorian lamplighter ladder crossbar at y=23
    c.hline(7, 17, 23, sl[5])
    c.px(7, 22, wh[5])
    c.px(17, 22, sl[4])

    # Curved Swan-Neck Wrought-Iron Bracket sweeping over to x=22 (y=4..14)
    c.line(12, 10, 16, 5, sl[5])
    c.line(16, 5, 21, 5, sl[5])
    c.line(21, 5, 23, 11, kr[3])
    # Scroll brace under swan neck
    c.line(13, 15, 18, 9, kr[3])
    c.px(16, 11, sl[4])

    # 6-Sided Hanging Victorian Gas Lantern Housing (cx=22, y=11..25)
    # Pitched iron lantern hood & spire finial (y=10..14)
    c.px(22, 10, sl[6])
    c.poly([(18, 14), (22, 11), (26, 14)], kr[2])
    c.line(18, 14, 22, 11, sl[5])
    c.hline(17, 27, 14, sl[4])
    # Tapered glass pane cage glowing eerie pale blue-cyan & warm gold gas mantle!
    c.poly([(18, 15), (26, 15), (25, 22), (19, 22)], gl[4])
    c.rect(20, 16, 24, 21, gl[5])
    # Warm golden gas-mantle core glowing inside misty cyan glass
    c.rect(21, 17, 23, 20, org[4])
    c.rect(22, 17, 22, 19, org[5])
    c.px(22, 18, wh[6])
    # Iron corner mullions & bottom finial drop
    c.line(18, 15, 19, 22, kr[2])
    c.line(26, 15, 25, 22, kr[2])
    c.vline(22, 15, 22, kr[2])
    c.px(22, 18, wh[6])  # Bright mantle shine piercing center bar
    c.hline(19, 25, 23, kr[2])
    c.px(22, 24, sl[4])

    c.outline_silhouette(ink)
    c.shadow_under(7, 23, 61, 62, R["ink"][1])

    # Subtle misty pale-cyan gaslight halo dots in fog around lantern AFTER outlining!
    for hx, hy, hcol in ((16, 17, gl[4]), (16, 20, gl[3]), (28, 17, gl[4]), (28, 20, gl[3]), (22, 26, gl[4])):
        c.px(hx, hy, hcol)
    return c


# ---------------------------------------------------------------------------
# 4. gm-w02-grd-shv (2x2 = 32x32, Class B)
# Mud-stained gravedigger shovel and pickaxe leaned beside an oil storm lantern and bucket.
# ---------------------------------------------------------------------------
def make_grd_shv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    fw = R["floorwood"]
    so = R["soil"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    org = R["orange"]
    wh = R["white"]
    ink = kr[0]

    # 1) Iron-banded wooden gravedigger bucket on left (x=4..12, y=17..27)
    c.poly([(4, 19), (12, 19), (11, 27), (5, 27)], wd[2])
    c.vline(5, 19, 27, wd[4])
    c.hline(5, 11, 22, kr[2])  # Iron hoop band
    c.hline(5, 11, 26, kr[2])
    # 3/4 Oval bucket rim filled with dark wet grave mud
    c.ellipse(8.0, 18.5, 4.2, 1.8, sl[4])
    c.ellipse(8.0, 18.5, 3.0, 1.0, so[1])

    # 2) Mud-stained Gravedigger Iron Spade Shovel leaning diagonally (x=10..17, y=3..28)
    # D-grip ash wood handle at top-left (x=10..13, y=3..6)
    c.hline(10, 13, 3, fw[4])
    c.vline(10, 3, 5, fw[3])
    c.vline(13, 3, 5, wd[3])
    c.hline(10, 13, 5, wd[4])
    # Wooden shaft slanting down to steel spade blade (x=12..15, y=6..20)
    c.line(11, 6, 14, 19, fw[3])
    c.line(12, 6, 15, 19, wd[2])
    # Steel spade blade resting in mud clods (x=12..17, y=19..27)
    c.poly([(12, 19), (17, 19), (16, 26), (14, 28), (12, 26)], sl[4])
    c.vline(13, 20, 25, sl[6])
    # Mud stains splattered on lower shovel blade
    c.rect(13, 24, 16, 27, so[1])
    c.px(14, 23, so[2])

    # 3) Heavy Iron Pickaxe leaned behind/beside shovel (x=15..25, y=7..27)
    c.line(20, 8, 17, 27, fw[3])  # Pickaxe wooden haft
    c.line(21, 8, 18, 27, wd[2])
    # Curved forged-steel double pick head (x=15..25, y=7..11)
    c.line(15, 10, 20, 8, sl[5])
    c.line(20, 8, 25, 11, sl[4])
    c.line(16, 11, 24, 10, kr[2])
    c.px(20, 7, sl[6])

    # 4) Glowing Brass-and-Iron Oil Storm Lantern on right ground (x=21..27, y=17..28)
    c.rect(22, 26, 26, 28, kr[2])   # Oil fount base
    c.hline(22, 26, 26, ch[5])
    c.rect(22, 20, 26, 25, org[4])  # Glowing glass globe
    c.rect(23, 21, 25, 24, org[5])
    c.px(24, 22, wh[6])
    # Wire side guards & top cap + bail handle
    c.vline(21, 20, 26, kr[2])
    c.vline(27, 20, 26, kr[2])
    c.hline(22, 26, 19, ch[6])
    c.hline(23, 25, 17, sl[4])

    c.outline_silhouette(ink)
    c.shadow_under(5, 27, 29, 30, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 5. gm-w02-grd-bar (3x2 = 48x32, Class B)
# Weathered wooden graveyard wheelbarrow loaded with dark loam, rope, and iron spade.
# ---------------------------------------------------------------------------
def make_grd_bar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    so = R["soil"]
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    ink = kr[0]

    # Spoked Iron-Rimmed Wheel on right end (cx=39, cy=22, r=5)
    c.ellipse_ring(39.0, 22.0, 5.0, 5.0, sl[4], steps=48)
    c.ellipse_ring(39.0, 22.0, 4.0, 4.0, wd[3], steps=40)
    c.hline(35, 43, 22, wd[3])
    c.vline(39, 18, 26, wd[3])
    c.px(39, 22, sl[6])  # Iron axle hub

    # Wooden Handle Shafts extending left (x=4..38, y=18..21) & Wooden V-Support Legs (x=13..18, y=21..28)
    c.hline(4, 14, 16, fw[3])  # Rear left handle (3/4 offset!)
    c.hline(4, 38, 19, fw[4])  # Front handle & axle beam
    c.hline(4, 38, 20, dw[2])
    # Support leg struts under tray
    c.line(13, 20, 15, 28, wd[3])
    c.line(18, 20, 15, 28, dw[2])
    c.line(14, 20, 16, 28, dw[1])

    # Flared Weathered Plank Tray (3/4 top opening + planked front side x=11..35, y=10..21)
    c.poly([(11, 12), (35, 11), (33, 20), (14, 20)], wd[2])
    c.line(11, 12, 14, 20, wd[4])
    # Plank seams & iron corner straps on barrow side
    c.hline(13, 33, 15, dw[1])
    c.hline(14, 33, 18, dw[1])
    c.vline(14, 12, 20, kr[2])
    c.vline(32, 11, 20, kr[2])

    # Heaped Mound of Dark Graveyard Loam, Broken Headstone Shard, Coiled Rope & Spade atop tray!
    c.ellipse(23.5, 11.5, 10.5, 3.8, so[1])
    c.ellipse(23.0, 10.5, 8.2, 2.8, so[2])
    c.ellipse(22.0, 9.8, 5.5, 1.8, so[3])
    # Broken mossy grey-stone tombstone fragment protruding out of dirt mound (x=25..31, y=5..11)
    c.poly([(25, 11), (27, 5), (31, 6), (30, 11)], st[4])
    c.line(25, 11, 27, 5, st[5])
    c.px(28, 8, st[2])  # Chiseled cross remnant
    # Coiled hemp grave-lowering rope draped over front-left rim (x=14..19, y=10..15)
    c.ellipse_ring(16.5, 12.5, 2.2, 1.8, ch[6], steps=24)
    c.px(16, 14, ch[7])
    # Iron spade lying across top of dirt load (x=8..24, y=7..10)
    c.line(8, 8, 19, 9, fw[4])
    c.rect(19, 8, 23, 10, sl[5])

    c.outline_silhouette(ink)
    c.shadow_under(6, 43, 28, 29, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 6. gm-w02-grd-shd (3x3 = 48x48, Class A)
# Steep-roofed weathered dark-plank cemetery tool shed hung with wreaths and lantern.
# ---------------------------------------------------------------------------
def make_grd_shd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    rt = R["rooftile"]
    kr = R["kuro"]
    sl = R["steel"]
    fo = R["foliage"]
    rd = R["red"]
    org = R["orange"]
    wh = R["white"]
    ms = R["moss"]
    ink = kr[0]

    # Mossy stone foundation sill & wooden doorstep (y=40..44)
    c.rect(7, 40, 40, 44, st[2])
    c.hline(7, 40, 40, st[4])
    c.rect(17, 42, 29, 44, wd[3])
    c.px(9, 42, ms[3])
    c.px(38, 42, ms[2])

    # Weathered vertical dark-plank shed walls (x=8..39, y=17..40)
    c.rect(8, 17, 39, 40, dw[2])
    for px_pos in range(9, 39, 3):
        c.vline(px_pos, 17, 40, wd[2] if px_pos < 24 else dw[3])
        c.vline(px_pos + 2, 17, 40, dw[1])

    # Steep 3/4 Pitched Slate-Shingle Gothic Roof + Front Gable Bargeboards (y=3..20)
    # Visible 3/4 side/top slate roof slope behind/flanking central gable!
    c.poly([(5, 19), (12, 6), (35, 6), (42, 19)], rt[2])
    c.hline(12, 35, 6, rt[5])  # Slate ridge
    for sy in (9, 12, 15, 18):
        c.hline(7, 40, sy, rt[1])
    # Steep front Gothic timber gable (x=10..37, y=4..19)
    c.poly([(10, 19), (23.5, 4), (37, 19)], dw[3])
    c.line(10, 19, 23, 4, fw[3])
    c.line(11, 19, 23, 5, wd[4])
    c.line(24, 4, 37, 19, wd[2])
    # Wrought-iron spike finial at gable peak
    c.vline(23, 1, 4, sl[5])
    c.px(23, 1, wh[6])

    # Planked Gothic Shed Door with Heavy Rusted Iron Strap Hinges (x=18..28, y=21..41)
    c.rect(18, 21, 28, 41, wd[2])
    c.frame(18, 21, 28, 41, dw[0])
    c.vline(21, 22, 40, dw[2])
    c.vline(25, 22, 40, dw[2])
    # Iron strap hinges & latch ring
    c.hline(18, 24, 24, kr[2])
    c.hline(18, 24, 36, kr[2])
    c.px(27, 31, sl[5])

    # Dried Funeral Evergreen & Crimson-Rose Wreath hung on shed door (cx=23, cy=28)
    c.ellipse_ring(23.0, 28.0, 2.5, 2.5, fo[2], steps=24)
    c.px(22, 26, rd[3])
    c.px(25, 28, rd[4])
    c.px(23, 30, rd[2])
    # Second smaller dried wreath hung on left wall nail (cx=13, cy=27)
    c.ellipse_ring(13.0, 27.0, 2.0, 2.0, fo[1], steps=20)
    c.px(13, 25, R["maple"][2])

    # Glowing Amber Oil Lantern hanging on iron wall hook right of door (x=32..36, y=22..29)
    c.hline(31, 34, 22, kr[2])
    c.rect(33, 24, 35, 27, org[4])
    c.px(34, 25, wh[6])
    c.px(34, 26, org[5])
    c.hline(33, 35, 23, kr[2])
    c.hline(33, 35, 28, kr[2])

    c.outline_silhouette(ink)
    c.shadow_under(6, 41, 45, 46, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 7. gm-w02-grd-bnc (3x2 = 48x32, Class B)
# Cracked grey-stone curved graveyard bench dotted with fallen leaves and dark moss.
# ---------------------------------------------------------------------------
def make_grd_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    fl = R["flagstone"]
    ms = R["moss"]
    mp = R["maple"]
    ch = R["cha"]
    ink = R["kuro"][0]

    # Twin carved scrolled stone pedestal legs supporting the curved slab (x=9..14, x=33..38, y=16..27)
    for lx0 in (9, 33):
        c.rect(lx0 - 1, 25, lx0 + 5, 27, fl[1])
        c.hline(lx0 - 1, lx0 + 5, 25, st[4])
        c.rect(lx0, 17, lx0 + 4, 25, st[2])
        c.vline(lx0, 17, 25, st[4])
        c.vline(lx0 + 4, 17, 25, fl[0])

    # Gently Curved 3/4 Carved Grey-Stone Bench Seat Slab & Low Back Curbing (x=4..43, y=7..18)
    for x in range(4, 44):
        # Gentle concave garden-bench curve bowing 2px upward at outer ends
        dx = (x - 23.5) / 19.5
        curve = int(round((1.0 - dx * dx) * 2.5))
        y_top = 8 + curve
        y_bot = 14 + curve
        # Low carved stone back rim (2px)
        c.px(x, y_top - 1, st[6])
        c.px(x, y_top, st[3])
        # Broad 3/4 horizontal stone seat top plane
        c.vline(x, y_top + 1, y_bot, st[4] if x < 34 else st[3])
        c.px(x, y_top + 1, st[5])
        # Carved bullnose front apron thickness (3px)
        c.px(x, y_bot + 1, st[2])
        c.px(x, y_bot + 2, fl[1])

    # Weathering hairline crack splitting right half of stone seat
    c.line(30, 10, 32, 16, fl[0])
    c.px(33, 14, st[5])

    # Dark emerald moss patches along cracks & leg bases
    for mx, my in ((7, 13), (8, 14), (10, 25), (11, 26), (31, 15), (36, 26), (40, 12)):
        c.px(mx, my, ms[3])
        c.px(mx + 1, my, ms[2])

    # Scattered fallen crimson & russet autumn leaves across stone seat & ground
    leaves = [
        (14, 13, mp[3]), (16, 14, ch[5]), (22, 12, mp[2]),
        (25, 15, ch[6]), (35, 13, mp[3]), (19, 26, mp[2]), (29, 27, ch[5]),
    ]
    for lx, ly, lcol in leaves:
        c.px(lx, ly, lcol)
        c.px(lx + 1, ly, mp[1] if lcol == mp[3] else ch[4])

    c.outline_silhouette(ink)
    c.shadow_under(6, 41, 28, 29, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 8. gm-w02-grd-bel (2x3 = 32x48, Class A)
# Eerie Victorian graveyard safety-bell post wired with taut cord into earthen turf.
# ---------------------------------------------------------------------------
def make_grd_bel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    so = R["soil"]
    fo = R["foliage"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    wh = R["white"]
    ink = kr[0]

    # Earthen turf mound at base with post stone footing (left) & iron grave vent pipe (right)
    c.chamfer_rect(5, 38, 26, 44, 2, fo[1])
    c.ellipse(20.5, 41.0, 5.5, 2.5, so[2])
    c.ellipse(20.5, 41.0, 3.5, 1.5, so[1])
    # Stone post footing on left (x=7..13, y=39..43)
    c.rect(7, 39, 13, 43, st[2])
    c.hline(7, 13, 39, st[4])
    # Small forged-iron tube descending straight down into buried coffin below (x=21..23, y=36..41)
    c.rect(21, 36, 23, 41, kr[2])
    c.vline(21, 36, 41, sl[4])
    c.hline(20, 24, 36, sl[5])

    # Tall Wrought-Iron Safety-Bell Post & Scrolled Gallows Bracket (x=9..21, y=5..39)
    c.vline(9, 7, 39, sl[4])
    c.vline(10, 7, 39, kr[2])
    c.hline(8, 11, 26, sl[5])
    # Pointed Gothic iron weather-hood protecting the bell (x=11..23, y=4..10)
    c.poly([(11, 10), (17, 4), (23, 10)], kr[2])
    c.line(11, 10, 17, 4, sl[5])
    c.px(17, 2, wh[5])
    c.px(17, 3, sl[5])
    # Scroll brace under bell arm
    c.line(11, 15, 15, 10, kr[3])

    # Suspended Antique Bronze-Brass Alarm Bell & Clapper Lever (cx=17, y=11..19)
    c.poly([(14, 17), (15, 11), (19, 11), (20, 17)], ch[5])
    c.line(15, 11, 14, 17, ch[7])
    c.hline(13, 21, 17, ch[6])
    c.px(15, 13, wh[6])
    c.px(17, 18, ch[7])  # Bell clapper ball
    # Iron trip-lever arm extending to x=22, y=16
    c.line(19, 12, 22, 15, sl[5])

    # Taut Silver-Steel Tripwire Cord running straight down from bell lever into grave pipe!
    c.vline(22, 16, 35, sl[5])
    for wy in range(18, 35, 4):
        c.px(22, wy, wh[5])

    c.outline_silhouette(ink)
    c.shadow_under(5, 26, 45, 46, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 9. gm-w02-grd-pil (2x3 = 32x48, Class A)
# Square weathered granite fence corner pier topped with iron finial and hanging lantern.
# ---------------------------------------------------------------------------
def make_grd_pil() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    fl = R["flagstone"]
    kr = R["kuro"]
    sl = R["steel"]
    org = R["orange"]
    wh = R["white"]
    ms = R["moss"]
    ink = kr[0]

    # Stepped granite plinth base (x=5..20, y=39..44)
    c.rect(5, 40, 20, 44, fl[1])
    c.hline(5, 20, 40, st[4])

    # Square Weathered Granite Pier Shaft (x=6..19, y=15..40) with 3/4 shading & rusticated courses
    c.rect(6, 15, 15, 40, st[3])   # Front lit face
    c.rect(16, 15, 19, 40, fl[2])  # Right receding 3/4 side face
    c.vline(6, 15, 40, st[5])
    c.vline(19, 15, 40, fl[0])
    for jy in (21, 27, 33):
        c.hline(7, 18, jy, fl[0])
        c.hline(7, 15, jy + 1, st[4])
    # Recessed gothic panel on front face
    c.frame(9, 23, 13, 32, fl[1])

    # 3/4 Stepped Pyramid Stone Pier Cap (x=5..20, y=10..15)
    c.rect(5, 13, 20, 15, st[4])
    c.hline(5, 20, 13, st[5])
    c.poly([(6, 13), (12.5, 9), (19, 13)], st[4])
    c.line(6, 13, 12, 9, st[6])

    # Gothic Wrought-Iron Fleur-de-Lis Spire Finial crowning pier cap (cx=12..13, y=2..9)
    c.vline(12, 2, 9, sl[5])
    c.vline(13, 3, 9, kr[2])
    c.px(12, 2, wh[6])
    c.hline(10, 15, 6, sl[4])
    c.px(10, 5, sl[5])
    c.px(15, 5, kr[3])

    # Wrought-Iron Side Bracket & Hanging Amber Lantern on right side (x=19..27, y=18..31)
    c.hline(19, 25, 19, sl[4])
    c.line(19, 23, 23, 19, kr[2])
    c.px(25, 20, sl[5])
    # Hanging lantern cage (x=23..27, y=21..29)
    c.poly([(22, 23), (25, 21), (28, 23)], kr[2])
    c.rect(23, 24, 27, 28, kr[2])
    c.rect(24, 24, 26, 27, org[4])
    c.px(25, 25, wh[6])
    c.px(25, 26, org[5])
    c.px(25, 29, sl[4])

    # Moss streaks on granite pier
    for mx, my in ((7, 14), (8, 39), (9, 40), (17, 34)):
        c.px(mx, my, ms[3])
        c.px(mx, my + 1, ms[2])

    c.outline_silhouette(ink)
    c.shadow_under(5, 25, 45, 46, R["ink"][1])
    return c


# ---------------------------------------------------------------------------
# 10. gm-w02-grd-sgn (2x3 = 32x48, Class A)
# Ornate rusted wrought-iron graveyard plaque post leaning slightly in grass.
# ---------------------------------------------------------------------------
def make_grd_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    fo = R["foliage"]
    kr = R["kuro"]
    sl = R["steel"]
    ch = R["cha"]
    cw = R["coolwhite"]
    ink = kr[0]

    # Dark churchyard grass tuft & sunken mossy stone anchor block (x=7..24, y=38..44)
    c.chamfer_rect(7, 40, 24, 44, 2, fo[1])
    c.rect(11, 38, 19, 41, st[2])
    c.hline(11, 19, 38, st[4])

    # Slightly Leaning Forged-Iron Signpost Shaft (leaning 2px right from bottom x=15 to top x=17)
    c.line(15, 38, 17, 5, sl[4])
    c.line(16, 38, 18, 5, kr[2])
    # Rusted patina patches on iron post
    for ry, rx in ((33, 15), (29, 16), (8, 17)):
        c.px(rx, ry, ch[4])
    # Top iron spear finial
    c.px(17, 3, cw[5])
    c.px(17, 4, sl[5])
    c.hline(15, 19, 6, sl[4])

    # Ornate Arched Cast-Iron Cemetery Plaque tilted slightly right (x=6..26, y=11..25)
    # Scrolled iron support brackets beneath plaque
    c.line(11, 25, 16, 29, kr[3])
    c.line(21, 26, 16, 29, kr[2])

    # Plaque outer silver-rimmed iron frame + arched crest
    c.poly([(6, 13), (25, 14), (24, 25), (5, 24)], kr[2])
    c.poly([(11, 13), (16, 9), (21, 13)], kr[2])
    c.line(6, 13, 25, 14, sl[5])
    c.line(5, 24, 24, 25, sl[3])
    c.line(6, 13, 5, 24, sl[5])
    c.line(25, 14, 24, 25, kr[3])
    # Rust spots on lower plaque corner
    c.px(22, 23, ch[4])
    c.px(23, 24, ch[3])
    c.px(8, 14, ch[4])

    # Tiny silver cross emblem in plaque arch crest + weathered pale lettering lines
    c.vline(16, 10, 13, cw[5])
    c.hline(15, 17, 11, cw[5])
    c.hline(9, 22, 16, cw[4])
    c.hline(8, 21, 19, sl[5])
    c.hline(10, 19, 22, sl[4])

    # Foreground grass blades lapping base
    for gx in (9, 12, 18, 21, 23):
        c.vline(gx, 39, 42, fo[3] if gx % 2 == 1 else fo[2])

    c.outline_silhouette(ink)
    c.shadow_under(7, 24, 45, 46, R["ink"][1])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w02-grd-gat", 4, 4, "A", make_grd_gat),
    ("gm-w02-grd-fen", 4, 2, "B", make_grd_fen),
    ("gm-w02-grd-lmp", 2, 4, "A", make_grd_lmp),
    ("gm-w02-grd-shv", 2, 2, "B", make_grd_shv),
    ("gm-w02-grd-bar", 3, 2, "B", make_grd_bar),
    ("gm-w02-grd-shd", 3, 3, "A", make_grd_shd),
    ("gm-w02-grd-bnc", 3, 2, "B", make_grd_bnc),
    ("gm-w02-grd-bel", 2, 3, "A", make_grd_bel),
    ("gm-w02-grd-pil", 2, 3, "A", make_grd_pil),
    ("gm-w02-grd-sgn", 2, 3, "A", make_grd_sgn),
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
    cell_w, cell_h = 368, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM02 Gothic Manor - Batch gm02_b05 Wrought-Iron Cemetery Gate, Gas Lamp & Gravedigger Props (4x QA | gothic-manor.json)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 32, 45, 255),
            outline=(68, 78, 98, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 116, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 44, 58, 255), outline=(110, 122, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(234, 240, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(168, 180, 200, 255))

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

    verify_against_catalog("gm02_b05", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
