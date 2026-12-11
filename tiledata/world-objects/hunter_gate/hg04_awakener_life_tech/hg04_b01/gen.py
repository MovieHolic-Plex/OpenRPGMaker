#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG04 batch hg04_b01.

World: hunter_gate / Category: hg04_awakener_life_tech / Batch: hg04_b01
Title: 헌터 개인실·장비 진열·스트리밍 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "hunter-gate.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            inset = max(0, cut - min(y - y0, y1 - y))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w04-rm-wpn — 64x48 (4x3, Class A)
# LED 조명 무기 진열 벽장 (Sleek glass-front illuminated wall case displaying blades & bows)
# ---------------------------------------------------------------------------
def make_rm_wpn() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    org = R["orange"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 60, 43, 46, kur[0])

    # 3/4 Cabinet Top Plane (x=3..60, y=3..10 — 8px visible sleek top!)
    c.rect(3, 3, 60, 10, kur[0])
    c.rect(4, 4, 59, 8, ibu[3])
    c.hline(4, 58, 4, ibu[5])
    c.hline(4, 59, 9, kur[3])

    # Main Illuminated Display Case Body (x=3..60, y=11..44)
    c.rect(3, 11, 60, 44, kur[0])
    # Brushed dark-alloy outer frame & center mullion (x=31..32)
    c.rect(4, 11, 5, 43, ibu[3])
    c.rect(58, 11, 59, 43, kur[2])
    c.rect(31, 11, 32, 36, ibu[2])

    # Twin Backlit Tactical Pegboard Bays (left x=6..30, right x=33..57, y=12..35)
    for bx0, bx1 in ((6, 30), (33, 57)):
        c.rect(bx0, 12, bx1, 35, gls[1])
        # Top under-cornice cyan LED light bar casting cool glow down pegboard!
        c.hline(bx0, bx1, 12, wht[6])
        c.hline(bx0, bx1, 13, gls[6])
        c.hline(bx0, bx1, 14, tel[4])
        # Pegboard grid dots
        for py in range(16, 34, 3):
            for px in range(bx0 + 2, bx1 - 1, 3):
                c.px(px, py, gls[2])

    # --- Left Bay Weapons: Hunter Mana Longsword + Twin Assassin Daggers ---
    # Horizontal longsword mounted across upper left bay (x=8..28, y=17..19)
    c.hline(8, 11, 18, org[4])    # gold hilt & guard
    c.vline(11, 16, 20, org[5])
    c.hline(12, 27, 18, stl[6])   # gleaming platinum blade
    c.hline(12, 26, 19, gls[5])   # mana edge
    # Twin crossed mana daggers below (x=10..26, y=23..32)
    c.line(11, 31, 23, 24, stl[5])
    c.line(11, 30, 22, 24, tel[5])
    c.line(10, 32, 12, 30, org[4])
    c.line(25, 31, 13, 24, stl[6])
    c.line(26, 32, 24, 30, org[4])

    # --- Right Bay Weapons: Recurve Tactical Hunter Bow + Glowing Arrow Quiver ---
    # Recurve bow arc (x=36..48, y=16..32)
    bow_pts = [(38, 17), (43, 19), (46, 24), (43, 29), (38, 31)]
    for i in range(len(bow_pts) - 1):
        c.line(bow_pts[i][0], bow_pts[i][1], bow_pts[i + 1][0], bow_pts[i + 1][1], stl[5])
    c.px(46, 24, tel[5])  # glowing mana riser grip
    c.vline(38, 17, 31, gls[5])  # taut mana bowstring
    # Vertical arrows mounted on right (x=51..55, y=17..32)
    for ax in (51, 53, 55):
        c.vline(ax, 18, 31, stl[4])
        c.px(ax, 17, wht[6])     # broadhead tip
        c.px(ax, 31, tel[5])     # cyan energy fletching

    # Tempered Glass Front Door Glints & Chrome Locks over both bays
    for gx, gy in [(8, 20), (14, 15), (36, 20), (42, 15)]:
        c.line(gx, gy + 5, gx + 5, gy, gls[5])
    c.vline(29, 22, 26, stl[5])  # left sliding glass pull
    c.vline(34, 22, 26, stl[5])  # right sliding glass pull

    # Lower Locked Tactical Drawer Plinth (x=4..59, y=37..43)
    c.hline(4, 59, 36, ibu[4])
    c.rect(6, 38, 29, 42, kur[2])
    c.rect(34, 38, 57, 42, kur[2])
    c.hline(15, 20, 40, stl[5])
    c.hline(43, 48, 40, stl[5])
    c.px(27, 40, tel[4])
    c.px(55, 40, tel[4])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w04-rm-dsk — 64x32 (4x2, Class B)
# 헌터 방송·게이밍 데스크 (Modern dark desk with curved dual monitors, mic arm & cyan LED)
# ---------------------------------------------------------------------------
def make_rm_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    pnk = R["pink"]
    wht = R["white"]

    # Ground contact shadow under legs & PC tower
    c.shadow_under(5, 60, 28, 30, kur[0])

    # Sturdy A-frame Steel Legs on left + RGB Tempered-Glass Gaming PC Tower under right!
    # Left leg assembly (x=6..11, y=19..29)
    c.rect(6, 19, 9, 29, kur[1])
    c.vline(7, 19, 28, ibu[3])
    c.rect(5, 28, 11, 29, kur[2])
    # Under-desk cable modesty tray (x=14..42, y=19..22)
    c.rect(14, 19, 42, 21, kur[1])

    # Right Under-Desk RGB Glass PC Tower (x=46..57, y=18..29)
    c.rect(46, 18, 57, 29, kur[0])
    c.rect(47, 19, 56, 28, kur[2])
    # Tempered glass side/front window showing glowing cyan AIO cooler & violet GPU
    c.rect(48, 20, 53, 27, gls[1])
    c.ellipse(50, 23, 2, 2, tel[5])
    c.px(50, 23, wht[6])
    c.hline(49, 52, 25, pnk[4])
    c.vline(55, 20, 27, tel[4])  # front mesh LED strip

    # Broad 3/4 Matte-Carbon Streaming Desktop Plane (x=3..60, y=10..18 — 9px visible top!)
    c.chamfer_rect(3, 10, 60, 18, 2, kur[0])
    c.chamfer_rect(4, 11, 59, 16, 1, kur[3])
    c.hline(5, 58, 11, ibu[4])
    # Front bevel with signature Cyan RGB LED Underglow Strip!
    c.hline(4, 59, 17, tel[5])
    c.hline(8, 55, 18, gls[5])

    # XXL Dark Mousepad + Backlit Mechanical Keyboard + Gaming Mouse on Desktop (y=12..16)
    c.rect(15, 12, 46, 16, kur[1])
    c.frame(15, 12, 46, 16, tel[3])
    # Compact 75% mechanical keyboard (x=19..34, y=13..15)
    c.rect(19, 13, 34, 15, kur[0])
    for kx in range(20, 34, 2):
        c.px(kx, 14, gls[6] if kx % 4 == 0 else tel[4])
    # Wireless ergonomic mouse (x=39..41, y=13..15)
    c.rect(39, 13, 41, 15, ibu[4])
    c.px(40, 14, tel[5])

    # Curved Dual Monitors Mounted on VESA Arm (y=2..12)
    # Central monitor stand post
    c.rect(29, 9, 32, 12, kur[1])
    # Left angled widescreen monitor (Raid Stream / OBS + Live Chat, x=11..29, y=2..10)
    c.rect(11, 2, 29, 10, kur[0])
    c.rect(12, 3, 28, 9, gls[2])
    c.rect(13, 4, 22, 8, blu[3])    # dungeon raid feed
    c.px(16, 6, gls[6])
    c.px(17, 5, wht[6])
    c.rect(24, 4, 27, 8, kur[1])    # stream chat column
    for cy_line in (5, 7):
        c.hline(25, 26, cy_line, tel[5])

    # Right angled widescreen monitor (Gate Radar & Status HUD, x=31..49, y=2..10)
    c.rect(31, 2, 49, 10, kur[0])
    c.rect(32, 3, 48, 9, gls[1])
    c.ellipse(38, 6, 3, 2, tel[4])  # gate radar ring
    c.px(38, 6, wht[6])
    c.hline(43, 47, 5, tel[5])
    c.hline(43, 46, 7, pnk[4])

    # Articulated Broadcast Boom Mic Arm on Left + Key Ring-Light on Right!
    c.line(6, 13, 4, 7, ibu[4])
    c.line(4, 7, 10, 5, ibu[5])
    c.rect(9, 5, 11, 8, kur[1])     # condenser mic capsule
    c.px(10, 6, stl[5])

    # Mini streamer ring light on right stalk (x=52..57, y=3..12)
    c.vline(55, 8, 12, ibu[3])
    c.ellipse_ring(55, 5, 3, 2.5, wht[6], steps=24)
    c.ellipse_ring(55, 5, 2, 1.5, gls[6], steps=16)

    return c


# ---------------------------------------------------------------------------
# 3. hg-w04-rm-arm — 32x48 (2x3, Class A)
# 개인 방어구 스탠드 (Minimalist chrome gear stand holding hunter combat jacket & helm)
# ---------------------------------------------------------------------------
def make_rm_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(6, 27, 42, 45, kur[0])

    # Weighted 3/4 Brushed-Chrome Octagonal Stand Base + Post (y=34..44)
    c.ellipse(16, 41, 9, 3.5, kur[0])
    c.ellipse(16, 40.5, 8, 3.0, stl[4])
    c.ellipse(16, 40.5, 6, 2.0, ibu[2])
    c.hline(12, 20, 42, tel[4])  # subtle cyan status strip on stand base
    # Chrome center post visible below jacket hem (x=15..17, y=32..40)
    c.vline(15, 32, 40, stl[6])
    c.vline(16, 32, 40, stl[4])
    c.vline(17, 32, 40, kur[2])

    # Sleek Armored Hunter Combat Jacket / Trench Vest on Stand (x=6..25, y=15..34)
    # Armored titanium shoulder pauldrons (3/4 top planes!)
    c.chamfer_rect(5, 15, 12, 20, 2, kur[0])
    c.rect(6, 16, 11, 18, stl[5])
    c.chamfer_rect(19, 15, 26, 20, 2, kur[0])
    c.rect(20, 16, 25, 18, stl[3])

    # Tailored deep-navy & charcoal combat coat torso + sleeves
    c.rect(8, 17, 23, 33, kur[0])
    c.rect(9, 18, 22, 32, nav[2])
    c.rect(9, 18, 14, 32, nav[3])  # top-left lit lapel side
    # Hanging armored sleeves flanking torso
    c.rect(6, 20, 8, 30, nav[3])
    c.vline(5, 20, 30, kur[0])
    c.rect(23, 20, 25, 30, nav[1])
    c.vline(26, 20, 30, kur[0])

    # Plated chest rig & glowing cyan mana-core reactor clasp in center chest
    c.rect(11, 19, 20, 25, kur[2])
    c.hline(12, 19, 19, stl[4])
    c.rect(15, 21, 16, 23, gls[6])
    c.px(15, 21, wht[6])

    # Tactical utility belt with gold buckle & gear pouches (y=27..29)
    c.hline(9, 22, 27, kur[1])
    c.hline(9, 22, 28, kur[2])
    c.rect(15, 27, 16, 28, org[4])
    c.rect(10, 27, 12, 29, ibu[3])
    c.rect(19, 27, 21, 29, ibu[2])

    # Tactical Visor Hunter Helmet perched atop Stand (x=10..21, y=4..14)
    c.chamfer_rect(10, 4, 21, 14, 3, kur[0])
    c.chamfer_rect(11, 5, 20, 9, 2, stl[5])   # sunlit 3/4 helmet dome top!
    c.hline(13, 18, 5, wht[6])
    c.rect(11, 9, 20, 13, ibu[3])
    # Glowing cyan T/V tactical HUD visor across helmet front
    c.hline(12, 19, 10, gls[6])
    c.hline(13, 18, 11, tel[4])
    c.px(13, 10, wht[6])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w04-rm-frg — 32x32 (2x2, Class C)
# 포션·음료 미니 냉장고 (Glass-door mini fridge stocked with glowing blue recovery drinks)
# ---------------------------------------------------------------------------
def make_rm_frg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(6, 27, 27, 30, kur[0])

    # 3/4 Brushed Dark-Alloy Top Plane (x=6..25, y=4..11 — 8px visible top!)
    c.chamfer_rect(6, 4, 25, 11, 1, kur[0])
    c.rect(7, 5, 24, 9, ibu[4])
    c.hline(7, 23, 5, stl[5])
    c.hline(7, 24, 10, ibu[2])

    # Small empty mana energy can resting on top-left of fridge roof for lively 3/4 read
    c.rect(9, 2, 11, 6, kur[0])
    c.rect(9, 3, 10, 5, blu[4])
    c.px(9, 2, wht[6])

    # Front Glass-Door Mini-Fridge Elevation (x=6..25, y=11..28)
    c.rect(6, 11, 25, 28, kur[0])
    c.rect(7, 12, 24, 27, kur[2])
    # Recessed Chrome Handle on left & Thermostat LED on top-right bezel
    c.vline(8, 15, 23, stl[5])
    c.px(23, 12, tel[5])

    # Illuminated Glass Showcase Window (x=10..23, y=13..25)
    c.rect(10, 13, 23, 25, gls[1])
    c.hline(10, 23, 13, gls[5])  # top interior LED bar
    c.hline(10, 23, 19, stl[4])  # wire middle shelf

    # Top Shelf: 4 Glowing Blue/Cyan Mana Recovery Potion Flasks (y=14..18)
    for bx, col_hi, col_lo in [(11, gls[6], blu[4]), (14, tel[5], tel[3]), (17, gls[6], blu[4]), (20, red[4], red[2])]:
        c.rect(bx, 15, bx + 1, 18, col_lo)
        c.px(bx, 16, col_hi)
        c.px(bx, 14, wht[5])  # silver cap

    # Bottom Shelf: Tall Mana Energy Cans (y=20..25)
    for cx0, c_hi, c_lo in [(11, tel[5], blu[3]), (14, gls[6], blu[4]), (17, tel[5], tel[3]), (20, gls[6], blu[3])]:
        c.rect(cx0, 21, cx0 + 1, 25, c_lo)
        c.px(cx0, 22, c_hi)
        c.px(cx0, 21, stl[6])

    # Crisp diagonal glass reflection streak + rubber leveling feet
    c.line(11, 23, 16, 15, wht[6])
    c.rect(7, 28, 9, 29, kur[1])
    c.rect(22, 28, 24, 29, kur[1])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w04-rm-shf — 48x48 (3x3, Class A)
# 라이선스·트로피 벽선반 (Floating dark shelves displaying hunter license & monster horns)
# ---------------------------------------------------------------------------
def make_rm_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dw = R["darkwood"]
    wod = R["wood"]
    ibu = R["ibushi"]
    org = R["orange"]
    cha = R["cha"]
    brk = R["brick"]
    crm = R["cream"]
    wht = R["white"]
    blu = R["blue"]
    tel = R["teal"]
    gls = R["glass"]

    # Architectural Matte-Slate Wall Backing Board (x=4..43, y=4..43) so wall unit stands cleanly anywhere
    c.shadow_under(5, 44, 43, 45, kur[0])
    c.rect(4, 4, 43, 43, kur[0])
    c.rect(5, 5, 42, 42, kur[2])
    # Vertical architectural acoustic slat grooves on backing panel
    for sx in range(8, 41, 4):
        c.vline(sx, 5, 42, kur[1])
    # Top 3/4 bevel of wall mount panel
    c.hline(5, 42, 5, ibu[4])

    # --- Upper 3/4 Floating Dark-Walnut Shelf (x=6..41, y=17..21) ---
    c.rect(6, 17, 41, 21, dw[0])
    c.rect(7, 17, 40, 19, wod[3])   # visible 3/4 shelf top surface
    c.hline(7, 40, 20, dw[2])       # front shelf edge
    c.hline(8, 39, 21, tel[4])      # recessed cyan under-shelf LED strip!

    # Upper Left Prop: Gold-Framed Official S-Rank Hunter License Plaque (x=9..23, y=7..17)
    c.rect(9, 7, 23, 17, org[2])
    c.frame(9, 7, 23, 17, org[4])
    c.px(9, 7, cha[7])
    c.rect(11, 9, 21, 15, wht[5])
    # ID portrait & glowing blue S-Rank association seal inside license
    c.rect(12, 10, 14, 13, blu[3])
    c.px(13, 11, wht[6])
    c.hline(16, 20, 10, kur[3])
    c.hline(16, 19, 12, blu[4])
    c.rect(18, 13, 20, 14, org[4])

    # Upper Right Prop: Gleaming Golden Raid MVP Trophy Chalice (x=29..37, y=7..17)
    c.rect(31, 15, 35, 17, kur[1])
    c.hline(32, 34, 16, org[4])
    c.vline(33, 12, 15, org[4])
    c.rect(30, 7, 36, 11, org[4])
    c.vline(31, 7, 10, cha[7])
    c.px(29, 8, org[3])
    c.px(37, 8, org[3])
    c.px(33, 9, gls[6])

    # --- Lower 3/4 Floating Dark-Walnut Shelf (x=6..41, y=34..38) ---
    c.rect(6, 34, 41, 38, dw[0])
    c.rect(7, 34, 40, 36, wod[3])
    c.hline(7, 40, 37, dw[2])
    c.hline(8, 39, 38, tel[3])

    # Lower Left Prop: Mounted Boss Monster Curved Horn Trophy (x=9..24, y=23..35)
    c.rect(11, 32, 22, 35, dw[1])
    c.hline(12, 21, 33, org[4])
    # Sweeping ridged violet-ivory wyvern/demon horn
    horn_pts = [(13, 32), (14, 29), (16, 26), (19, 24), (22, 23)]
    for idx, (hx, hy) in enumerate(horn_pts):
        thick = max(1, 3 - idx // 2)
        c.rect(hx, hy, hx + thick, hy + thick, brk[2] if idx < 2 else crm[4])
        c.px(hx, hy, crm[5] if idx >= 2 else brk[4])
    c.px(23, 22, wht[6])

    # Lower Right Prop: Sealed Glass Mana-Core Specimen Cylinder (x=29..37, y=24..35)
    c.rect(29, 24, 37, 35, kur[1])
    c.rect(30, 26, 36, 33, gls[2])
    c.hline(30, 36, 25, stl := R["steel"][4])
    c.hline(30, 36, 34, stl)
    # Floating radiant cyan monster mana crystal inside jar
    c.rect(32, 28, 34, 31, tel[5])
    c.px(33, 29, wht[6])
    c.vline(30, 27, 32, gls[6])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w04-rm-bed — 48x48 (3x3, Class A)
# 모던 프레임 싱글 침대 (Sleek low dark-frame apartment bed with crisp navy-and-white duvet)
# ---------------------------------------------------------------------------
def make_rm_bed() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    dw = R["darkwood"]
    ibu = R["ibushi"]
    nav = R["navy"]
    blu = R["blue"]
    wht = R["white"]
    cwh = R["coolwhite"]
    tel = R["teal"]

    # Ground contact shadow + subtle under-bed ambient cyan LED glow
    c.shadow_under(7, 42, 42, 45, kur[0])

    # Tall Modern Upholstered & Dark-Frame Headboard at North (x=6..41, y=3..16)
    c.rect(6, 3, 41, 16, kur[0])
    c.rect(7, 4, 40, 6, ibu[4])     # 3/4 headboard top ledge (3px deep!)
    c.hline(7, 39, 4, ibu[5])
    c.hline(8, 39, 7, tel[4])       # sleek recessed cyan ambient strip across headboard
    # Upholstered charcoal headboard cushions
    c.rect(8, 8, 23, 14, kur[2])
    c.rect(24, 8, 39, 14, kur[2])
    c.vline(23, 8, 14, kur[1])
    c.hline(9, 22, 9, kur[3])
    c.hline(25, 38, 9, kur[3])

    # 3/4 Mattress & Bedding Top Plane (x=7..40, y=13..37) + Low Platform Frame (x=5..42, y=35..43)
    c.rect(5, 14, 42, 43, kur[0])
    # Side walnut/charcoal platform rails framing mattress
    c.rect(6, 15, 7, 41, dw[3])
    c.rect(40, 15, 41, 41, dw[1])

    # Upper White Fitted Sheet Zone + Plump Twin Hotel Pillows (x=8..39, y=13..21)
    c.rect(8, 13, 39, 20, cwh[4])
    # Left & Right Plump Pillows (x=10..22, x=25..37, y=11..17)
    for px0, px1 in ((10, 22), (25, 37)):
        c.chamfer_rect(px0, 11, px1, 17, 2, cwh[1])
        c.chamfer_rect(px0 + 1, 12, px1 - 1, 16, 1, wht[5])
        c.hline(px0 + 2, px1 - 2, 12, wht[6])
        c.hline(px0 + 2, px1 - 2, 16, cwh[3])

    # Crisp Folded White Top-Sheet Collar Band (y=19..21)
    c.rect(8, 19, 39, 21, wht[6])
    c.hline(8, 39, 21, cwh[3])

    # Tailored Deep-Navy Quilted Duvet (3/4 Top Plane y=22..35 + Front Overhang y=36..38)
    for y in range(22, 36):
        for x in range(8, 40):
            # Subtle top-left lighting + quilted channel seams
            if y in (26, 31) or x in (18, 29):
                col = nav[1]
            elif x < 24 and y < 30:
                col = nav[4] if (x + y) % 5 != 0 else blu[3]
            elif x < 33:
                col = nav[3]
            else:
                col = nav[2]
            c.px(x, y, col)

    # Front rounded mattress/duvet overhang + low modern platform footboard (y=36..42)
    c.hline(8, 39, 36, nav[4])
    c.hline(8, 39, 37, nav[2])
    c.hline(8, 39, 38, nav[0])
    c.rect(6, 39, 41, 42, kur[2])
    c.hline(7, 40, 39, ibu[3])
    c.hline(12, 35, 43, tel[3])  # subtle floor nightlight strip

    return c


# ---------------------------------------------------------------------------
# 7. hg-w04-rm-wrd — 48x48 (3x3, Class A)
# 전술 장비 슬라이딩 옷장 (Modern dark-wood and frosted-glass wardrobe closet)
# ---------------------------------------------------------------------------
def make_rm_wrd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    org = R["orange"]

    # Ground contact shadow
    c.shadow_under(5, 44, 43, 46, kur[0])

    # 3/4 Dark-Walnut Wardrobe Roof Plane (x=4..43, y=4..12 — 9px visible top!)
    c.rect(4, 4, 43, 12, dw[0])
    c.rect(5, 5, 42, 10, dw[4])
    c.hline(5, 41, 5, wod[4])
    c.hline(5, 42, 11, dw[2])

    # Hard-Shell Tactical Pelican Gear Case stored on top of wardrobe roof (x=9..26, y=2..9)
    c.rect(9, 2, 26, 9, kur[0])
    c.rect(10, 3, 25, 6, ibu[3])
    c.hline(10, 24, 3, ibu[5])
    c.rect(10, 7, 25, 8, kur[2])
    c.px(13, 7, org[4])  # orange tactical latches
    c.px(22, 7, org[4])

    # Wardrobe Front Elevation Frame (x=4..43, y=12..44)
    c.rect(4, 12, 43, 44, dw[0])
    c.rect(5, 13, 6, 43, dw[3])
    c.rect(41, 13, 42, 43, dw[1])
    c.hline(5, 42, 13, ibu[3])   # upper brushed-aluminum sliding rail track
    c.hline(5, 42, 42, ibu[2])   # lower sliding rail track
    c.hline(5, 42, 43, dw[2])

    # Left Sliding Door: Rich Horizontal-Grain Dark Walnut Panel (x=7..23, y=14..41)
    for y in range(14, 42):
        for x in range(7, 24):
            if y in (23, 32):
                col = dw[1]  # architectural horizontal trim line
            elif x <= 14:
                col = dw[4] if (y + x) % 6 != 0 else wod[3]
            else:
                col = dw[3] if (y % 4 != 0) else dw[2]
            c.px(x, y, col)
    # Sleek vertical recessed chrome handle on left door
    c.vline(21, 24, 31, stl[5])
    c.vline(22, 24, 31, kur[1])

    # Door overlap shadow seam down center (x=24)
    c.vline(24, 14, 41, kur[0])

    # Right Sliding Door: Aluminum-Framed Frosted Blue-Tint Glass (x=25..40, y=14..41)
    c.rect(25, 14, 40, 41, ibu[3])
    c.rect(27, 16, 38, 39, gls[3])
    # Subtle silhouettes of hanging hunter coats visible behind frosted glass!
    c.hline(28, 37, 18, gls[2])  # closet rod
    for hx, coat_col in [(29, gls[1]), (32, gls[2]), (35, gls[1])]:
        c.rect(hx, 20, hx + 2, 33, coat_col)
    # Frosted satin diagonal sheen Bands across glass
    c.line(28, 25, 35, 18, gls[5])
    c.line(28, 26, 36, 18, cwh[4])
    c.line(30, 36, 37, 29, gls[5])
    # Right door vertical chrome pull
    c.vline(26, 24, 31, stl[6])

    return c


# ---------------------------------------------------------------------------
# 8. hg-w04-rm-gym — 48x32 (3x2, Class B)
# 홈트레이닝 덤벨·철봉 랙 (Compact bedroom workout rack with iron dumbbells & kettlebells)
# ---------------------------------------------------------------------------
def make_rm_gym() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    blu = R["blue"]
    tel = R["teal"]
    org = R["orange"]
    nav = R["navy"]

    # Rubber gym floor mat pad under rack + contact shadow (x=3..45, y=24..30)
    c.shadow_under(4, 45, 28, 30, kur[0])
    c.chamfer_rect(3, 23, 44, 29, 2, kur[1])
    c.chamfer_rect(4, 24, 43, 28, 1, kur[2])

    # Heavy Matte-Steel A-Frame Dumbbell Rack Uprights (left x=6..9, right x=32..35, y=6..28)
    for lx in (6, 32):
        c.rect(lx, 7, lx + 3, 27, kur[0])
        c.vline(lx + 1, 8, 26, ibu[4])
        c.rect(lx - 1, 26, lx + 4, 28, kur[0])
        c.hline(lx, lx + 3, 27, stl[3])

    # Upper 3/4 Angled Dumbbell Tray (x=6..35, y=8..13)
    c.rect(6, 9, 35, 13, kur[0])
    c.hline(7, 34, 10, ibu[3])
    c.hline(7, 34, 12, stl[4])

    # 3 Pairs of Graduated Hex Iron-and-Chrome Dumbbells on Upper Tray!
    for dx, head_h in [(10, 4), (18, 5), (27, 6)]:
        y_top = 11 - head_h // 2
        y_bot = y_top + head_h
        # Left hex weight head + chrome grip + right hex weight head (oriented in 3/4 depth)
        c.rect(dx, y_top, dx + 2, y_bot, kur[0])
        c.rect(dx, y_top + 1, dx + 1, y_bot - 1, ibu[3])
        c.rect(dx + 2, y_top + 1, dx + 4, y_top + 2, stl[6])  # gleaming knurled chrome bar
        c.rect(dx + 4, y_top, dx + 6, y_bot, kur[0])
        c.px(dx + 4, y_top + 1, ibu[4])

    # Lower Shelf Tray + 3 Competition Kettlebells with Color-Coded Weight Rings (y=17..26)
    c.rect(7, 21, 34, 24, kur[0])
    c.hline(8, 33, 22, ibu[2])
    kettle_specs = [(11, tel[4]), (19, blu[4]), (27, org[4])]
    for kx, band_col in kettle_specs:
        # Iron handle hoop
        c.frame(kx + 1, 16, kx + 4, 19, ibu[4])
        # Spherical cast-iron kettlebell body
        c.ellipse(kx + 2.5, 21, 3, 3, kur[0])
        c.ellipse(kx + 2.2, 20.8, 2.2, 2.2, ibu[2])
        c.hline(kx + 1, kx + 4, 20, band_col)  # weight class color stripe
        c.px(kx + 1, 19, stl[5])

    # Rolled Navy Yoga / Recovery Foam Mat standing upright beside rack on right (x=38..43, y=11..27)
    c.rect(38, 11, 43, 27, nav[0])
    c.rect(39, 12, 42, 26, nav[3])
    c.vline(39, 12, 26, nav[4])
    c.ellipse(40.5, 11.5, 2.5, 1.2, nav[5])  # spiral rolled top face
    c.px(40, 11, nav[1])
    c.hline(38, 43, 19, kur[1])  # elastic carry strap

    return c


# ---------------------------------------------------------------------------
# 9. hg-w04-rm-lmp — 16x48 (1x3, Class A)
# 네온 링 무드 스탠드 램프 (Minimalist floor lamp with glowing soft cyan halo ring)
# ---------------------------------------------------------------------------
def make_rm_lmp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(4, 13, 43, 45, kur[0])

    # Weighted 3/4 Brushed-Steel Disc Base (cx=8, cy=42, rx=5, ry=2.5)
    c.ellipse(8, 42, 5.2, 2.6, kur[0])
    c.ellipse(8, 41.5, 4.4, 2.0, ibu[4])
    c.hline(6, 10, 41, gls[5])  # cyan halo reflection on brushed steel base

    # Slender Minimalist Matte-Alloy Vertical Stem (x=7..8, y=19..41)
    c.vline(7, 19, 41, ibu[4])
    c.vline(8, 19, 41, kur[1])
    # Inline smart dimmer touch module on stem
    c.rect(7, 29, 8, 31, stl[5])
    c.px(7, 30, tel[5])

    # Glowing Cyan Halo Ring Head (center=(8, 11), rx=6, ry=7 — clear hollow center!)
    for y in range(3, 20):
        for x in range(1, 15):
            dx = (x - 7.5) / 6.0
            dy = (y - 11.0) / 7.2
            r = math.sqrt(dx * dx + dy * dy)
            if 0.56 <= r <= 1.04:
                if r > 0.92:
                    # Outer brushed dark-metal housing / cyan aura edge
                    col = blu[3] if x < 8 else kur[2]
                elif r < 0.68:
                    # Inner glowing diffuser rim
                    col = tel[5]
                else:
                    # Brilliant cyan-white LED ring core!
                    col = wht[6] if (x + y) % 2 == 0 else gls[6]
                c.px(x, y, col)

    # Stem cradle joint at bottom of halo ring
    c.rect(6, 18, 9, 19, ibu[3])
    c.px(7, 18, gls[6])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w04-rm-rug — 48x32 (3x2, Class D, decal=True)
# 모던 기하학 침실 러그 (Flat sleek charcoal-and-cyan geometric bedroom rug decal)
# ---------------------------------------------------------------------------
def make_rm_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    pav = R["pavement"]
    til = R["tile"]
    gls = R["glass"]

    # Flat walkable low-contrast woven rug (x=3..44, y=3..28) — ZERO drop shadow!
    c.rect(3, 3, 44, 28, tar[0])
    c.rect(4, 4, 43, 27, tar[2])

    # Short woven rug fringe tassels on left (x=2) and right (x=45) edges
    for fy in range(4, 28, 2):
        c.px(2, fy, pav[3])
        c.px(45, fy, pav[2])

    # Calm modern geometric chevron & rectangular border weave
    c.frame(6, 6, 41, 25, til[3])
    c.frame(7, 7, 40, 24, tar[1])

    # Subtle woven pile texture + sleek geometric cyan-slate chevrons inside field (x=8..39, y=8..23)
    for y in range(8, 24):
        for x in range(8, 40):
            # Subtle 2px woven twill texture
            base = tar[2] if ((x // 2 + y) % 2 == 0) else tar[3]
            # Twin symmetric modern chevrons pointing inward toward center diamond
            dy = abs(y - 15)
            if abs((x - 12) - dy) <= 1 or abs((35 - x) - dy) <= 1:
                col = til[4]
            elif abs(x - 23.5) + dy * 1.3 <= 5.2:
                if abs(x - 23.5) + dy * 1.3 >= 3.6:
                    col = gls[4]  # muted cyan geometric diamond line
                else:
                    col = til[2]
            else:
                col = base
            c.px(x, y, col)

    # Four subtle cyan corner accent stitches
    for cx0, cy0 in [(6, 6), (40, 6), (6, 24), (40, 24)]:
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, gls[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w04-rm-wpn", 4, 3, "Class A", make_rm_wpn),
    ("hg-w04-rm-dsk", 4, 2, "Class B", make_rm_dsk),
    ("hg-w04-rm-arm", 2, 3, "Class A", make_rm_arm),
    ("hg-w04-rm-frg", 2, 2, "Class C", make_rm_frg),
    ("hg-w04-rm-shf", 3, 3, "Class A", make_rm_shf),
    ("hg-w04-rm-bed", 3, 3, "Class A", make_rm_bed),
    ("hg-w04-rm-wrd", 3, 3, "Class A", make_rm_wrd),
    ("hg-w04-rm-gym", 3, 2, "Class B", make_rm_gym),
    ("hg-w04-rm-lmp", 1, 3, "Class A", make_rm_lmp),
    ("hg-w04-rm-rug", 3, 2, "Class D (decal)", make_rm_rug),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG04 Awakener Life & Tech - Batch hg04_b01 Hunter Bedroom, Gear Showcase & Stream Desk (4x QA + 1x)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 36), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 20),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) colors={rep.unique_colors}")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
