#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC01 batch mc01_b07.

Slug: mc01_academic_labs_studios / Batch: mc01_b07
Title: 교내 방송국·동아리 미디어실 카메라·편집데스크 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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
# 1. mc-w01-med-dsk (4x2 = 64x32, Class B)
# Campus radio broadcast desk with twin articulated mic arms, soundboard sliders, and glowing ON-AIR light.
# ---------------------------------------------------------------------------
def make_med_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kr = R["kuro"]
    st = R["steel"]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    mp = R["maple"]
    gr = R["green"]
    yl = R["yellow"]
    gl = R["glass"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Perforated acoustic steel front modesty panel & twin studio cabinet pedestals (y=18..28)
    c.rect(5, 18, 58, 28, kr[1])
    # Left & right equipment rack pedestals
    c.rect(5, 18, 12, 28, kr[2])
    c.vline(5, 18, 28, st[4])
    c.hline(7, 10, 21, st[4])
    c.hline(7, 10, 25, st[4])
    c.rect(51, 18, 58, 28, kr[2])
    c.vline(58, 18, 28, kr[1])
    c.hline(53, 56, 21, st[3])
    c.hline(53, 56, 25, st[3])
    # Perforated acoustic center modesty grille (x=14..49, y=19..26)
    c.rect(14, 19, 49, 26, kr[2])
    for py in range(20, 26, 2):
        for px_g in range(16, 48, 3):
            c.px(px_g, py, kr[0])
    # Studio feet
    c.rect(5, 28, 8, 29, st[4])
    c.rect(55, 28, 58, 29, st[3])

    # Coiled DJ headphones hanging on front-left hook (x=13..16, y=18..24)
    c.vline(14, 18, 21, kr[3])
    c.ellipse(14.5, 22.5, 2.0, 2.0, kr[3])
    c.px(14, 22, st[5])

    # Wide 3/4 Curved Studio Console Top Plane with Oak Wrist-Rest Edge (x=3..60, y=8..17 -> 10px deep!)
    c.chamfer_rect(3, 8, 60, 17, 2, kr[3])
    c.chamfer_rect(4, 9, 59, 15, 2, kr[2])
    c.hline(5, 58, 8, st[4])
    # Warm oak padded front wrist-rest bullnose (y=16..17)
    c.hline(4, 59, 16, cd[4])
    c.hline(4, 59, 17, wd[2])

    # Sloped 16-Channel Broadcast Soundboard Mixer in Center (x=21..42, y=9..15)
    c.rect(21, 9, 42, 15, kr[1])
    c.frame(21, 9, 42, 15, st[3])
    # Top EQ knobs & VU level meter bridge
    for fx in range(23, 41, 2):
        c.px(fx, 10, st[5])
        # Slider fader track + white/colored fader cap
        c.vline(fx, 12, 14, kr[0])
        f_pos = 12 + (fx % 3)
        c.px(fx, f_pos, wh[6] if fx < 35 else rd[4])

    # Left & Right DJ cue laptops / script pads on console wings
    c.rect(8, 11, 15, 14, wh[5])   # radio show cue sheet
    c.hline(9, 14, 12, bl[3])
    c.rect(47, 10, 54, 14, kr[1])  # jingle cart touchpad
    c.rect(48, 11, 53, 13, bl[3])

    # Center-back raised ON-AIR turret beacon box (x=28..35, y=4..8)
    c.rect(28, 4, 35, 8, kr[2])
    c.hline(28, 35, 4, st[5])
    c.rect(29, 5, 34, 7, mp[2])

    # Twin Articulated Scissor Broadcast Mic Boom Arms (left: x=6..18, right: x=45..57)
    # Left boom arm
    c.rect(6, 9, 7, 10, st[4])          # desk clamp
    c.line(6, 9, 10, 3, st[5])          # lower scissor riser
    c.line(10, 3, 16, 7, st[6])         # upper boom arm
    c.px(10, 3, kr[2])                  # elbow joint knob
    c.rect(16, 7, 18, 10, kr[2])        # condenser mic + foam pop shield
    c.px(17, 7, st[5])

    # Right boom arm
    c.rect(56, 9, 57, 10, st[4])
    c.line(57, 9, 53, 3, st[4])
    c.line(53, 3, 47, 7, st[5])
    c.px(53, 3, kr[2])
    c.rect(45, 7, 47, 10, kr[2])
    c.px(46, 7, st[5])

    c.outline_silhouette(kr[0], 2, 2, 61, 30)
    c.shadow_under(6, 59, 29, 30, sh)

    # Bright glowing ON-AIR beacon, VU meters & jingle pads AFTER outline
    c.rect(29, 5, 34, 7, rd[3])
    c.hline(30, 33, 6, rd[5])
    c.px(31, 6, wh[6])
    # Mixer VU meters
    c.hline(24, 28, 11, gr[5])
    c.hline(29, 31, 11, yl[5])
    c.px(32, 11, rd[4])
    # Jingle pad glow
    c.px(49, 12, gl[6])
    c.px(51, 12, gr[5])
    c.px(52, 12, yl[5])

    return c


# ---------------------------------------------------------------------------
# 2. mc-w01-med-cam (2x3 = 32x48, Class B)
# Heavy studio broadcast video camera with teleprompter hood mounted on sturdy dolly tripod.
# ---------------------------------------------------------------------------
def make_med_cam() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    gl = R["glass"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rolling 3-wheel floor dolly spreader triangle (y=39..45)
    c.line(15, 41, 6, 43, kr[2])
    c.line(16, 41, 25, 43, kr[2])
    c.vline(15, 38, 41, kr[3])
    # Rear dolly wheel (x=15..16, y=37..39)
    c.rect(15, 37, 16, 39, kr[1])
    c.px(15, 37, st[4])
    # Front-left & front-right dolly caster wheels
    for wx in (5, 24):
        c.rect(wx, 42, wx + 2, 45, kr[1])
        c.hline(wx, wx + 2, 42, st[4])
        c.px(wx + 1, 44, st[3])

    # Heavy twin-tube broadcast tripod legs converging to fluid head (y=24..42)
    c.line(6, 41, 13, 25, kr[2])
    c.line(7, 41, 14, 25, st[3])
    c.line(24, 41, 18, 25, kr[2])
    c.line(23, 41, 17, 25, kr[3])
    c.vline(15, 25, 37, kr[1])
    c.vline(16, 25, 37, st[2])
    # Mid-level spreader brace
    c.hline(10, 21, 33, kr[2])

    # Fluid Pan-Tilt Head & Dual Pan-Bar Operator Handles extending back-right (y=21..27)
    c.rect(12, 21, 19, 25, kr[2])
    c.hline(12, 19, 21, st[4])
    c.line(19, 22, 26, 27, st[4])
    c.rect(25, 26, 27, 28, kr[1])  # rubber grip

    # Heavy ENG / Studio Box Camera Body in 3/4 Top-Down Aiming Front-Left (x=10..24, y=9..21)
    # 3/4 Top carry handle & hot-shoe rail (x=12..21, y=6..9)
    c.hline(12, 21, 6, kr[3])
    c.hline(12, 20, 6, st[4])
    c.vline(12, 6, 9, kr[2])
    c.vline(21, 6, 9, kr[2])
    # Top plane of studio camera housing (x=11..23, y=9..12)
    c.rect(11, 9, 23, 12, kr[4])
    c.hline(11, 23, 9, st[5])
    # Side & rear camera body + V-mount battery pack (x=11..25, y=12..20)
    c.rect(11, 12, 23, 20, kr[2])
    c.rect(23, 11, 25, 19, kr[1])  # V-mount battery
    c.px(24, 13, gr[4])            # battery charge LEDs
    # Side operator viewfinder monitor swung out on right (x=19..24, y=14..18)
    c.rect(15, 14, 20, 18, kr[1])
    c.rect(16, 15, 19, 17, bl[3])
    c.px(13, 18, st[5])            # iris/focus dial
    c.px(13, 16, rd[3])            # record button

    # Trapezoidal Teleprompter Beam-Splitter Hood & Below-Lens Prompt Monitor (x=3..11, y=9..22)
    c.poly([(3, 9), (11, 10), (11, 19), (3, 20)], kr[1])
    c.line(3, 9, 11, 10, kr[4])    # 3/4 hood top plane highlight
    # Angled 45-degree teleprompter beam-splitter glass inside hood (x=4..9, y=11..18)
    c.poly([(4, 11), (9, 12), (9, 17), (4, 18)], gl[2])
    c.line(5, 12, 8, 15, gl[5])
    c.px(7, 14, kr[0])             # camera lens element visible behind glass!
    c.px(7, 13, gl[6])
    # Flat horizontal prompt LCD tray below hood (x=4..11, y=20..21)
    c.rect(4, 20, 11, 21, st[3])
    c.hline(5, 10, 20, gl[5])

    c.outline_silhouette(kr[0], 2, 4, 28, 46)
    c.shadow_ellipse(16.0, 44.0, 11.5, 2.2, sh)

    # Bright red tally light on top of teleprompter/handle & timecode screen glow AFTER outline
    c.rect(12, 5, 14, 6, rd[4])
    c.px(13, 5, wh[6])
    c.hline(16, 18, 16, gl[6])

    return c


# ---------------------------------------------------------------------------
# 3. mc-w01-med-lgt (2x3 = 32x48, Class B)
# Tall photography studio softbox continuous LED light mounted on telescoping stand.
# ---------------------------------------------------------------------------
def make_med_lgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Splayed 3-leg C-stand / light tripod base (y=37..45)
    c.line(15, 38, 6, 44, kr[2])
    c.line(16, 38, 25, 44, kr[2])
    c.line(15, 38, 15, 45, st[3])
    c.line(15, 35, 9, 42, kr[3])   # tripod collar struts
    c.line(16, 35, 22, 42, kr[2])
    # Orange saddlebag sandbag draped over tripod base for stability (x=10..15, y=40..43)
    c.rect(10, 40, 14, 43, og[3])
    c.hline(10, 13, 40, og[4])

    # Telescoping chrome & matte-black vertical riser pole (x=15..16, y=21..39)
    c.vline(15, 21, 39, st[5])
    c.vline(16, 21, 39, kr[2])
    # Brass twist-lock riser collars
    for cy in (26, 32):
        c.hline(14, 17, cy, kr[2])
        c.px(17, cy, yl[4])

    # 3/4 Octagonal Studio Softbox Head (x=5..26, y=4..21)
    # Dark ripstop nylon rear/top 3/4 cowl hood (x=7..24, y=4..8)
    c.chamfer_rect(6, 4, 25, 10, 3, kr[3])
    c.hline(9, 22, 4, st[4])
    # Outer octagonal black softbox rim & silver reflective inner baffle (x=5..26, y=6..21)
    c.chamfer_rect(5, 6, 26, 21, 4, kr[2])
    c.chamfer_rect(7, 8, 24, 19, 3, st[5])
    # Luminous taut silk diffuser front panel (x=8..23, y=9..18)
    c.chamfer_rect(8, 9, 23, 18, 2, cr[5])
    c.chamfer_rect(10, 10, 21, 17, 2, wh[5])
    # Subtle softbox egg-crate grid seams
    c.vline(13, 9, 18, cr[4])
    c.vline(18, 9, 18, cr[4])
    c.hline(8, 23, 13, cr[4])

    c.outline_silhouette(kr[0], 4, 3, 27, 46)
    c.shadow_ellipse(16.0, 44.2, 10.5, 2.0, sh)

    # Radiant continuous LED hot-spot center glow AFTER outline
    c.rect(14, 11, 17, 15, wh[6])
    c.hline(11, 20, 12, wh[6])
    c.hline(12, 19, 15, cr[6])

    return c


# ---------------------------------------------------------------------------
# 4. mc-w01-med-grn (4x3 = 64x48, Class C)
# Wide bright-green studio chroma-key backdrop cloth stretched taut across an aluminum crossbar frame.
# ---------------------------------------------------------------------------
def make_med_grn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["steel"]
    kr = R["kuro"]
    gr = R["green"]
    fl = R["foliage"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Left & Right Heavy Aluminum Backdrop Support Tripods (left pole x=5..6, right pole x=57..58)
    for px_p in (5, 57):
        # Tripod splayed legs at bottom (y=37..44)
        c.line(px_p, 37, px_p - 3, 44, kr[2])
        c.line(px_p + 1, 37, px_p + 4, 44, kr[2])
        c.vline(px_p, 37, 45, kr[3])
        # Black/yellow weight sandbag on inner tripod leg
        sb_x = px_p + 1 if px_p < 32 else px_p - 3
        c.rect(sb_x, 41, sb_x + 2, 43, kr[2])
        c.px(sb_x + 1, 41, yl[4])
        # Vertical telescoping aluminum upright post (y=4..39)
        c.vline(px_p, 4, 39, st[5])
        c.vline(px_p + 1, 4, 39, kr[3])
        c.hline(px_p - 1, px_p + 2, 22, kr[2])  # locking knob

    # Top Horizontal Aluminum Crossbar Pole (x=4..59, y=4..5)
    c.hline(4, 59, 4, st[6])
    c.hline(4, 59, 5, st[3])
    # 4 Orange-tipped studio A-clamps gripping the muslin along crossbar
    for cx_c in (11, 24, 39, 52):
        c.rect(cx_c, 3, cx_c + 1, 6, kr[2])
        c.px(cx_c, 3, og[4])
        c.px(cx_c + 1, 6, og[4])

    # Taut Bright-Green Chroma-Key Muslin Cloth (vertical hang y=6..38 + 3/4 infinity-cove floor sweep y=39..44!)
    c.rect(8, 6, 55, 38, gr[3])
    # Top-left studio key-light gradient across vertical cloth
    c.rect(9, 7, 42, 26, gr[4])
    c.rect(11, 8, 28, 17, fl[5])
    # Subtle taut side tension creases near pole clamps & side grommets
    for cy_g in (12, 20, 28, 35):
        c.hline(7, 8, cy_g, st[4])   # side bungee ties
        c.hline(55, 56, cy_g, st[3])
    for vx in (9, 54):
        c.vline(vx, 7, 37, gr[2])
    c.line(8, 7, 13, 12, fl[6])
    c.line(55, 37, 49, 31, gr[2])

    # Cove transition crease (y=38..39) + 3/4 forward floor apron sweep (x=6..57, y=39..44)!
    c.hline(8, 55, 38, gr[2])
    c.poly([(8, 39), (55, 39), (57, 44), (6, 44)], gr[4])
    c.hline(8, 54, 40, fl[5])
    c.hline(7, 56, 43, fl[6])
    c.hline(6, 57, 44, gr[3])
    # Black gaffer-taped floor corners holding sweep flat
    c.rect(6, 43, 8, 44, kr[2])
    c.rect(55, 43, 57, 44, kr[2])

    # VFX Orange Tracking Marker Crosses (+) taped on chroma screen
    for tx, ty in ((15, 13), (48, 13), (15, 31), (48, 31), (31, 22)):
        c.hline(tx - 1, tx + 1, ty, og[4])
        c.vline(tx, ty - 1, ty + 1, og[4])
        c.px(tx, ty, wh[6])

    c.outline_silhouette(kr[0], 1, 2, 62, 46)
    c.shadow_under(3, 61, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w01-med-edt (3x2 = 48x32, Class B)
# Video editing desk with three monitors showing color timelines, studio speakers, and jog-wheel controller.
# ---------------------------------------------------------------------------
def make_med_edt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    cd = R["cedar"]
    wd = R["wood"]
    gl = R["glass"]
    bl = R["blue"]
    nv = R["navy"]
    gr = R["green"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Steel sled legs & dark GPU render workstation tower underneath right side (y=19..29)
    for lx in (5, 41):
        c.rect(lx, 19, lx + 1, 29, st[3])
        c.vline(lx, 19, 28, st[5])
    c.hline(7, 32, 24, kr[2])  # rear cable tray under desk
    # Render tower PC under right side (x=33..39, y=20..28)
    c.rect(33, 20, 39, 28, kr[1])
    c.vline(33, 20, 28, kr[3])
    c.hline(34, 38, 22, kr[3])

    # 3/4 Dark-Walnut & Slate Editing Desk Top Plane (x=3..44, y=12..18 -> 7px deep!)
    c.rect(3, 12, 44, 18, wd[2])
    c.rect(4, 12, 43, 16, wd[3])
    c.hline(3, 44, 12, cd[4])
    c.hline(3, 44, 17, cd[3])
    c.hline(3, 44, 18, kr[1])

    # Raised Monitor Shelf Bridge along rear of desk (x=4..43, y=9..12)
    c.rect(4, 9, 43, 12, kr[2])
    c.hline(4, 43, 9, kr[4])

    # Twin Studio Reference Speakers on outer edges (x=3..5 and x=42..44, y=5..10)
    for sx in (3, 42):
        c.rect(sx, 5, sx + 2, 10, kr[1])
        c.hline(sx, sx + 2, 5, kr[3])
        c.px(sx + 1, 8, yl[4])  # iconic yellow Kevlar woofer cone!
        c.px(sx + 1, 6, st[5])  # tweeter

    # Triple Wrap-Around NLE Editing Monitors (y=2..10):
    # Left monitor (angled: x=7..15, y=3..10) — Color Grading Scopes & Color Wheels
    c.rect(7, 3, 15, 9, kr[1])
    c.hline(7, 15, 3, kr[4])
    c.rect(8, 4, 14, 8, nv[1])
    c.px(9, 6, rd[4])
    c.px(11, 6, gr[4])
    c.px(13, 6, bl[4])

    # Center primary ultrawide monitor (x=17..30, y=2..9) — Multi-track Video Timeline!
    c.rect(17, 2, 30, 9, kr[1])
    c.hline(17, 30, 2, st[4])
    c.rect(18, 3, 29, 8, nv[0])
    # Upper preview window + right bin inside center monitor
    c.rect(19, 3, 24, 5, bl[3])
    c.rect(26, 3, 28, 5, kr[3])

    # Right monitor (angled: x=32..40, y=3..10) — Full-screen playback & audio meters
    c.rect(32, 3, 40, 9, kr[1])
    c.hline(32, 40, 3, kr[4])
    c.rect(33, 4, 39, 8, bl[2])
    c.rect(34, 5, 37, 7, og[3])

    # Foreground Desk Peripherals:
    # Color-coded shortcut keyboard (x=13..25, y=14..16)
    c.rect(13, 14, 25, 16, kr[1])
    c.hline(14, 17, 15, rd[3])
    c.hline(18, 21, 15, yl[4])
    c.hline(22, 24, 15, bl[4])
    # Colorist Jog-Shuttle / Trackball Control Panel (x=28..36, y=13..16)
    c.rect(28, 13, 36, 16, kr[2])
    c.rect(31, 14, 33, 15, st[5])  # silver jog wheel
    c.px(29, 14, rd[4])
    c.px(35, 14, bl[4])
    # Mouse on right pad (x=39..41, y=14..16)
    c.rect(38, 14, 41, 16, kr[1])
    c.px(39, 15, st[5])

    c.outline_silhouette(kr[0], 2, 1, 45, 30)
    c.shadow_under(5, 43, 29, 30, sh)

    # Crisp glowing NLE timeline clips, red playhead & tower LED AFTER outline
    c.hline(18, 23, 6, gl[5])
    c.hline(25, 29, 6, og[4])
    c.hline(19, 27, 7, gr[4])
    c.hline(18, 24, 8, pk[4])
    c.vline(23, 5, 8, rd[5])      # bright red timeline playhead
    c.vline(38, 5, 8, gr[5])      # right monitor audio meter
    c.px(35, 21, gl[6])           # render PC power LED

    return c


# ---------------------------------------------------------------------------
# 6. mc-w01-med-sgn (2x1 = 32x16, Class A, hang=True)
# Glowing crimson illuminated ON AIR broadcast warning sign box mounted above studio door.
# ---------------------------------------------------------------------------
def make_med_sgn() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    kr = R["kuro"]
    st = R["steel"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]

    # Wall-mount conduit brackets at top (NO ground shadow because hang=True!)
    c.rect(6, 1, 8, 2, st[4])
    c.rect(23, 1, 25, 2, st[4])

    # 3/4 Brushed-Steel & Charcoal Studio Lightbox Housing (x=2..29, y=2..14)
    # 2px top metal bevel (y=2..3)
    c.rect(2, 2, 29, 4, st[4])
    c.hline(3, 28, 2, st[6])
    # Front heavy bezel frame (y=4..14)
    c.rect(2, 4, 29, 14, kr[2])
    c.frame(2, 4, 29, 14, st[3])
    # Illuminated deep crimson diffuser glass (x=4..27, y=5..13)
    c.rect(4, 5, 27, 13, mp[2])
    c.rect(5, 6, 26, 12, rd[2])

    c.outline_silhouette(kr[0], 1, 0, 30, 15)

    # Radiant Neon Crimson Halo + Crisp 5px-tall "ON AIR" Pixel Glyphs AFTER outline!
    c.rect(5, 6, 26, 12, rd[3])
    c.hline(6, 25, 6, rd[4])

    # Letter glyphs at y=7..11:
    # 'O' (x=5..7)
    c.frame(5, 7, 7, 11, wh[6])
    c.px(6, 9, rd[3])
    # 'N' (x=9..11)
    c.vline(9, 7, 11, wh[6])
    c.vline(11, 7, 11, wh[6])
    c.px(10, 8, cr[6])
    c.px(10, 9, wh[6])
    # 'A' (x=15..17)
    c.vline(15, 8, 11, wh[6])
    c.vline(17, 8, 11, wh[6])
    c.px(16, 7, wh[6])
    c.px(16, 9, wh[6])
    # 'I' (x=19..20 -> crisp 1px stem + serifs at x=19..21? Let's fit A=15..17, I=19..21, R=23..25!)
    c.hline(19, 21, 7, wh[6])
    c.vline(20, 7, 11, wh[6])
    c.hline(19, 21, 11, cr[6])
    # 'R' (x=23..25)
    c.vline(23, 7, 11, wh[6])
    c.hline(23, 25, 7, wh[6])
    c.px(25, 8, wh[6])
    c.hline(23, 24, 9, wh[6])
    c.px(25, 10, cr[6])
    c.px(25, 11, wh[6])

    # Warm neon orange-pink edge bloom beside letters
    c.px(13, 9, og[5])

    return c


# ---------------------------------------------------------------------------
# 7. mc-w01-med-rck (2x3 = 32x48, Class B)
# Lockable glass-door media equipment cabinet storing camera lenses, boom poles, and hard cases.
# ---------------------------------------------------------------------------
def make_med_rck() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    gl = R["glass"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # 3/4 Dark-Steel Cabinet Roof Plane (x=4..27, y=4..9 -> 6px deep top plane!)
    c.rect(4, 4, 27, 9, kr[3])
    c.rect(5, 5, 26, 8, kr[4])
    c.hline(4, 27, 4, st[5])
    c.vline(4, 4, 9, st[4])
    # Yellow waterproof Pelican lens case resting on top-left of cabinet roof (x=6..15, y=2..7)
    c.rect(6, 2, 15, 7, yl[3])
    c.rect(7, 2, 14, 5, yl[4])
    c.hline(7, 14, 2, yl[5])
    c.px(9, 6, kr[1])   # black latches
    c.px(12, 6, kr[1])
    # Coiled black XLR cable loop on top-right of roof (x=18..24, y=5..7)
    c.ellipse(21.0, 6.2, 3.0, 1.4, kr[1])
    c.ellipse(21.0, 6.2, 1.6, 0.7, kr[4])

    # Main Steel Equipment Locker Body (x=4..27, y=9..44)
    c.rect(4, 9, 27, 44, kr[2])
    c.hline(4, 27, 9, st[4])
    c.vline(4, 9, 44, st[3])

    # Twin Glass-Door Equipment Bays (left: x=6..14, right: x=17..25, y=11..37)
    c.rect(6, 11, 25, 37, gl[0])  # deep interior behind glass

    # Shelf 1 (y=11..18): Prime & Telephoto Cinema Lenses standing upright
    for lx, lh, ring_c in ((7, 4, rd[4]), (10, 5, yl[4]), (13, 4, rd[4]), (18, 6, wh[5]), (22, 4, yl[4])):
        y0 = 18 - lh
        c.rect(lx, y0, lx + 1, 17, kr[2])
        c.hline(lx, lx + 1, y0 + 1, ring_c)  # red/gold L-series lens ring
        c.hline(lx, lx + 1, y0, gl[5])       # coated front glass element
    c.hline(6, 25, 18, st[3])

    # Shelf 2 (y=19..26): Broadcast Betacam / SSD Media Tape Cases + Shotgun Mic Blimp
    tape_cols = [bl[4], wh[5], rd[3], yl[4], bl[3]]
    for idx, tx in enumerate(range(7, 15, 2)):
        c.vline(tx, 20, 25, tape_cols[idx % len(tape_cols)])
        c.px(tx, 21, wh[6])
    # Grey furry shotgun mic blimp on right shelf
    c.rect(18, 22, 24, 24, ib[5])
    c.hline(19, 23, 21, ib[6])
    c.hline(6, 25, 26, st[3])

    # Shelf 3 / Tall Lower Bay (y=27..37): Orange & Charcoal Hard Cases + Telescoping Boom Pole
    c.rect(7, 30, 14, 36, og[3])
    c.hline(7, 14, 30, og[4])
    c.hline(9, 12, 33, kr[1])
    c.rect(17, 32, 22, 36, st[2])
    c.hline(17, 22, 32, st[4])
    # Tall carbon boom pole standing upright on far right (x=24, y=19..36)
    c.vline(24, 19, 36, kr[4])
    c.px(24, 23, og[4])

    # Center Steel Door Mullion (x=15..16), Lockable Chrome Key Handles & Tinted Glass Glare!
    c.rect(15, 11, 16, 37, kr[2])
    c.vline(15, 11, 37, st[3])
    c.vline(14, 22, 25, st[6])  # left lock handle
    c.vline(17, 22, 25, st[5])  # right lock handle
    # Diagonal glass reflection streaks across left & right panes
    c.line(7, 15, 11, 11, gl[5])
    c.line(7, 29, 13, 23, gl[4])
    c.line(18, 20, 23, 15, gl[5])

    # Bottom Steel Drawer (y=39..43) + Plinth Feet (y=44..45)
    c.rect(6, 39, 25, 43, kr[3])
    c.hline(6, 25, 39, st[4])
    c.hline(13, 18, 41, st[6])
    c.rect(4, 44, 7, 45, st[3])
    c.rect(24, 44, 27, 45, kr[1])

    c.outline_silhouette(kr[0], 3, 1, 28, 46)
    c.shadow_under(5, 29, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w01-med-chr (2x2 = 32x32, Class B)
# Classic wooden folding film director chair with taut dark-canvas back and seat.
# ---------------------------------------------------------------------------
def make_med_chr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    kr = R["kuro"]
    nv = R["navy"]
    yl = R["yellow"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Rear X-crossed wooden legs (3/4 recessed higher & darker: y=17..26)
    c.line(9, 17, 21, 26, wd[2])
    c.line(21, 17, 9, 26, wd[1])

    # Vertical wooden backrest posts (left x=7..8, right x=23..24, y=3..16)
    c.rect(7, 3, 8, 16, cd[4])
    c.vline(7, 3, 16, cd[5])
    c.rect(23, 3, 24, 16, cd[3])
    c.vline(23, 3, 16, cd[4])
    # Brass caps on post tops
    c.hline(7, 8, 3, yl[4])
    c.hline(23, 24, 3, yl[3])

    # Taut Dark-Canvas Backrest Sling wrapped around posts (x=7..24, y=5..11)
    c.rect(7, 5, 24, 11, kr[1])
    c.rect(8, 6, 23, 10, nv[1])
    c.hline(8, 22, 5, kr[3])
    # Crisp white "DIRECTOR" stencil bars across canvas back!
    for tx in (10, 12, 14, 16, 18, 20):
        c.hline(tx, tx, 8, wh[5])
        c.px(tx, 7, yl[5] if tx in (10, 20) else wh[6])

    # 3/4 Taut Dark-Canvas Seat Plane (x=8..23, y=14..18 -> 5px deep!)
    c.rect(8, 14, 23, 18, kr[2])
    c.rect(9, 14, 22, 17, nv[1])
    c.hline(8, 23, 14, kr[3])
    # Wooden seat side rails (left x=7..8, right x=23..24, y=15..18)
    c.rect(7, 15, 8, 18, cd[4])
    c.rect(23, 15, 24, 18, cd[3])

    # Flat 3/4 Wooden Armrests projecting forward (left x=6..8, right x=23..25, y=12..14)
    c.rect(6, 12, 8, 14, cd[5])
    c.hline(6, 8, 14, wd[3])
    c.rect(23, 12, 25, 14, cd[4])
    c.hline(23, 25, 14, wd[2])

    # Front X-Crossed Folding Beechwood Legs + Brass Hinge Pin & Footrest Bar (y=18..29)
    c.line(8, 18, 23, 29, cd[4])
    c.line(8, 19, 22, 29, wd[3])
    c.line(23, 18, 8, 29, cd[5])
    c.line(23, 19, 9, 29, cd[3])
    # Brass central pivot rivet at X-crossing (15..16, 23..24)
    c.px(15, 23, yl[5])
    c.px(16, 24, yl[4])
    # Wooden folding footrest bar across front (x=10..21, y=26)
    c.hline(10, 21, 26, cd[4])

    c.outline_silhouette(dw[0], 5, 2, 26, 30)
    c.shadow_under(7, 25, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w01-med-clb (2x1 = 32x16, Class A)
# Small rolling media prop table topped with a black-and-white film clapperboard and studio headphones.
# ---------------------------------------------------------------------------
def make_med_clb() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    yl = R["yellow"]
    bl = R["blue"]
    sh = R["asphalt"][0]

    # Short tubular steel rolling cart legs & mini caster wheels (y=9..14)
    for lx in (5, 25):
        c.vline(lx, 9, 12, st[4])
        c.vline(lx + 1, 9, 12, kr[2])
        c.rect(lx, 13, lx + 1, 14, kr[1])
        c.px(lx, 13, st[5])
    # Lower wire accessory shelf bar (x=6..25, y=11)
    c.hline(6, 25, 11, st[3])

    # 3/4 Matte-Slate Utility Prop Tabletop with Brushed-Aluminum Lip (x=3..28, y=4..9 -> 6px deep!)
    c.rect(3, 4, 28, 9, st[4])
    c.rect(4, 5, 27, 8, kr[2])
    c.hline(3, 28, 4, st[6])
    c.hline(3, 28, 9, st[3])

    # Left Prop: Iconic Black-and-White Film Clapperboard (x=5..16, y=1..8)
    # Slate body lying slightly tilted on tabletop (x=5..16, y=4..8)
    c.rect(5, 4, 16, 8, kr[1])
    c.hline(6, 15, 5, wh[5])   # white scene/take grid lines
    c.hline(6, 11, 7, wh[6])
    c.px(14, 7, yl[4])
    # Open hinged diagonal chevron clapper sticks raised at top! (x=5..16, y=1..3)
    for sx in range(5, 16):
        col = wh[6] if ((sx // 2) % 2 == 0) else kr[1]
        y_stick = 2 if sx < 11 else 1
        c.px(sx, y_stick, col)
        c.px(sx, 3, wh[6] if (((sx + 1) // 2) % 2 == 0) else kr[1])
    c.rect(5, 2, 6, 4, yl[4])  # brass/yellow hinge triangle on left

    # Right Prop: Studio Monitor Headphones & Gaffer Tape Roll (x=18..26, y=3..8)
    # Headband arc + twin padded earcups
    c.hline(20, 24, 3, kr[3])
    c.rect(19, 4, 20, 7, kr[1])
    c.px(19, 5, st[5])
    c.rect(24, 4, 25, 7, kr[1])
    c.px(25, 5, st[5])
    # Blue/yellow gaffer tape roll on corner
    c.rect(17, 6, 18, 7, bl[4])
    c.px(26, 7, yl[4])

    c.outline_silhouette(kr[0], 2, 0, 29, 15)
    c.shadow_under(5, 27, 14, 15, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w01-med-mon (3x2 = 48x32, Class B, hang=True)
# Wall-mounted broadcast control-room monitor displaying four live campus camera feeds.
# ---------------------------------------------------------------------------
def make_med_mon() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    gr = R["green"]
    fl = R["foliage"]
    cd = R["cedar"]
    br = R["brick"]
    rd = R["red"]
    yl = R["yellow"]
    pk = R["pink"]
    wh = R["white"]

    # Steel wall-mount tilt bracket ears at top (NO ground shadow because hang=True!)
    c.rect(10, 2, 13, 4, st[3])
    c.hline(10, 13, 2, st[5])
    c.rect(34, 2, 37, 4, st[3])
    c.hline(34, 37, 2, st[5])

    # 3/4 Top Bevel & Broadcast Monitor Bezel Chassis (x=3..44, y=4..28)
    c.hline(3, 44, 4, st[4])
    c.rect(3, 5, 44, 28, kr[1])
    c.frame(3, 5, 44, 28, kr[2])

    # Quad-Split 2x2 Multiview Display Area (x=5..42, y=6..25)
    # Crosshair multiview border lines (x=23..24, y=15..16)
    c.rect(5, 6, 42, 25, kr[0])

    # Quadrant 1 (Top-Left, x=5..22, y=6..14): CAM 1 — News Anchor Studio Feed
    c.rect(5, 6, 22, 14, nv[2])
    c.rect(6, 7, 13, 10, bl[4])      # studio graphic backdrop
    c.ellipse(16.0, 9.0, 1.8, 1.8, cd[5])  # anchor head silhouette
    c.rect(14, 11, 18, 13, nv[4])    # anchor shoulders
    c.hline(5, 22, 13, cd[4])        # news desk foreground bar

    # Quadrant 2 (Top-Right, x=25..42, y=6..14): CAM 2 — Campus Quad Exterior Feed
    c.rect(25, 6, 42, 10, bl[5])     # bright sky
    c.rect(25, 11, 42, 14, fl[4])    # quad lawn
    c.rect(34, 7, 41, 12, br[4])     # red-brick academic hall
    c.hline(34, 41, 7, kr[3])        # roof
    c.px(36, 9, wh[5])
    c.px(39, 9, wh[5])
    c.ellipse(29.0, 10.0, 2.8, 2.2, fl[5])  # campus tree crown

    # Quadrant 3 (Bottom-Left, x=5..22, y=17..25): CAM 3 — Tiered Lecture Hall Feed
    c.rect(5, 17, 22, 25, cd[2])
    c.rect(8, 18, 19, 21, gr[1])     # wide green chalkboard
    c.hline(8, 19, 21, st[5])
    c.hline(6, 21, 23, cd[4])        # tiered lecture desks
    c.hline(6, 21, 25, cd[5])

    # Quadrant 4 (Bottom-Right, x=25..42, y=17..25): CAM 4 — SMPTE Color Bars & Master Audio
    bars = [wh[5], yl[4], gl[5], gr[4], pk[3], rd[3], bl[3]]
    for b_idx, bcol in enumerate(bars):
        bx0 = 25 + b_idx * 2
        c.rect(bx0, 17, bx0 + 1, 22, bcol)
    # Audio dB level bars on far right (x=40..42)
    c.rect(39, 17, 42, 25, kr[1])
    c.hline(25, 38, 23, nv[1])
    c.hline(25, 38, 24, kr[1])

    c.outline_silhouette(kr[0], 2, 1, 45, 29)

    # Glowing Tally Borders, REC Indicators, Timecode & Audio Peak Meters AFTER outline
    # Red LIVE tally indicator on CAM 1 + top bezel tally bar
    c.frame(5, 6, 22, 14, rd[4])
    c.hline(11, 16, 5, rd[5])        # top red tally lamp
    c.px(7, 8, rd[5])                # REC dot
    c.px(8, 8, wh[6])
    # Green preview tally on CAM 2
    c.hline(31, 36, 5, gr[5])
    # Audio meters in Quadrant 4 + bottom bezel power LED
    c.vline(40, 19, 24, gr[5])
    c.px(40, 18, yl[5])
    c.vline(41, 20, 24, gr[4])
    # Master timecode readout digits "01:24:08"
    for tx in (26, 28, 31, 33, 36):
        c.px(tx, 24, wh[6])
    c.px(41, 27, gr[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w01-med-dsk", 4, 2, "Class B", make_med_dsk),
    ("mc-w01-med-cam", 2, 3, "Class B", make_med_cam),
    ("mc-w01-med-lgt", 2, 3, "Class B", make_med_lgt),
    ("mc-w01-med-grn", 4, 3, "Class C", make_med_grn),
    ("mc-w01-med-edt", 3, 2, "Class B", make_med_edt),
    ("mc-w01-med-sgn", 2, 1, "Class A (hang)", make_med_sgn),
    ("mc-w01-med-rck", 2, 3, "Class B", make_med_rck),
    ("mc-w01-med-chr", 2, 2, "Class B", make_med_chr),
    ("mc-w01-med-clb", 2, 1, "Class A", make_med_clb),
    ("mc-w01-med-mon", 3, 2, "Class B (hang)", make_med_mon),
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
    cell_w, cell_h = 368, 384
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 21, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC01 Modern Campus - Batch mc01_b07 Broadcast & Media Studio (4x QA | fable-city.json)",
        fill=(235, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 32, 44, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 248
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 60, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 138, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 43, 58, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 178, 200, 255))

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
            raise ValueError(f"{item_id}: objectgen_v2 verify failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc01_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
