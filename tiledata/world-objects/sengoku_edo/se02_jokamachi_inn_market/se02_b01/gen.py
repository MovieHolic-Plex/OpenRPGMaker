#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se02_b01.

World: sengoku_edo / Category: se02_jokamachi_inn_market / Batch: se02_b01
Title: 에도 소바·스시·오뎅·단고 포장마차(야타이) (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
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

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_small_chochin(
    c: Canvas,
    cx: int,
    y_top: int,
    rx: int,
    h_body: int,
    *,
    with_kanji: bool = True,
) -> None:
    """Draw a glowing crimson paper chochin lantern with top/bottom lacquer collars."""
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]

    # Hanging cord & top urushi collar
    c.px(cx, y_top, cha[6])
    c.hline(cx - max(1, rx - 1), cx + max(1, rx - 1), y_top + 1, kur[1])
    c.px(cx - max(1, rx - 1), y_top + 1, kur[3])

    y0 = y_top + 2
    y1 = y0 + h_body - 1
    cy = 0.5 * (y0 + y1)
    ry = max(1.5, 0.5 * h_body)

    for y in range(y0, y1 + 1):
        ny = (y - cy) / ry
        span = int(round(rx * math.sqrt(max(0.15, 1.0 - 0.55 * ny * ny))))
        is_rib = ((y - y0) % 3 == 1)
        for x in range(cx - span, cx + span + 1):
            nx = (x - cx) / max(1.0, float(rx))
            dist = math.hypot(nx * 0.85, ny * 0.85)
            if x == cx - span or x == cx + span:
                col = mapl[1] if x > cx else red[1]
            elif is_rib:
                col = red[2] if dist > 0.55 else org[3]
            else:
                if dist < 0.34:
                    col = yel[5]
                elif dist < 0.58:
                    col = org[5] if x <= cx else org[4]
                elif dist < 0.82:
                    col = red[4] if x <= cx else red[3]
                else:
                    col = red[2]
            c.px(x, y, col)

    if with_kanji and h_body >= 7:
        ky = int(round(cy)) - 2
        c.px(cx, ky, kur[1])
        c.px(cx - 1, ky + 1, kur[1])
        c.px(cx, ky + 2, kur[0])
        c.px(cx + 1, ky + 3, kur[1])
        if h_body >= 10:
            c.px(cx, ky + 4, kur[1])

    # Bottom urushi collar & warm tassel
    c.hline(cx - max(1, rx - 1), cx + max(1, rx - 1), y1 + 1, kur[0])
    c.px(cx, y1 + 2, org[4])


def draw_cart_wheel(c: Canvas, cx: int, cy: int, r: int = 5) -> None:
    """Draw a spoked wooden Edo yatai cart wheel with iron tire rim."""
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    cha = R["cha"]

    # Outer iron-shod wooden rim
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if r - 1.35 <= d <= r + 0.35:
                if d >= r - 0.35:
                    c.px(x, y, kur[1] if y >= cy else kur[3])
                else:
                    c.px(x, y, ced[4] if (x <= cx and y <= cy) else wod[3])

    # Wooden spokes (cross + diagonals)
    for step in range(-r + 2, r - 1):
        c.px(cx + step, cy, ced[3])
        c.px(cx, cy + step, ced[4] if step < 0 else wod[3])
    for step in (-2, -1, 1, 2):
        if abs(step) < r - 1:
            c.px(cx + step, cy + step, wod[4])
            c.px(cx + step, cy - step, wod[3])

    # Central iron axle hub
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, dwd[1])
    c.px(cx, cy, cha[6])
    c.px(cx - 1, cy - 1, kur[4])


# ---------------------------------------------------------------------------
# 1. se-w02-fud-soba (4x3 = 64x48, Class A)
# 남색 노렌 달린 에도 소바 목재 포장마차
# Classic wheeled wooden Edo soba noodle yatai stall with indigo noren and steaming pot.
# ---------------------------------------------------------------------------
def make_fud_soba() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    strw = R["straw"]

    # Ground contact shadow under wheeled cart
    c.rect(7, 44, 57, 46, asp[0])
    c.hline(10, 54, 47, asp[1])

    # Left wooden push/pull shafts (hikibo) extending out at x=1..8, y=31..35
    c.hline(1, 8, 30, dwd[1])
    c.hline(1, 8, 31, ced[5])
    c.hline(1, 8, 32, wod[3])
    c.hline(2, 8, 34, ced[4])
    c.hline(2, 8, 35, dwd[2])
    c.vline(1, 30, 32, cha[6])  # brass shaft cap
    c.vline(2, 34, 35, cha[5])

    # --- 1) 3/4 Sloped Weathered Cedar Plank Roof (x=5..58, y=2..13) ---
    # Ridge beam at top (y=2..3)
    c.hline(8, 55, 2, dwd[1])
    c.hline(7, 56, 3, ced[5])
    c.hline(7, 56, 4, flw[4])
    for ry in range(5, 12):
        inset = max(0, (10 - ry) // 3)
        x0, x1 = 6 + inset, 57 - inset
        base = ced[5] if ry < 8 else (ced[4] if ry < 10 else ced[3])
        c.hline(x0, x1, ry, base)
        # Vertical cedar shingle/batten seams in 3/4 perspective
        for sx in range(x0 + 3, x1 - 1, 5):
            c.px(sx, ry, wod[3] if ry >= 8 else ced[3])
            if sx + 1 < x1 and ry < 9:
                c.px(sx + 1, ry, ced[6] if sx < 34 else ced[5])
        c.px(x0, ry, dwd[1])
        c.px(x1, ry, dwd[0])

    # Front eaves fascia & sunlit timber lip (y=12..13)
    c.hline(5, 58, 12, ced[6])
    c.hline(5, 58, 13, dwd[2])
    c.px(5, 12, dwd[1])
    c.px(58, 12, dwd[1])

    # Interior shadowed ceiling & corner support posts (x=8..55, y=14..24)
    c.rect(8, 14, 55, 24, dwd[0])
    # Corner timber posts
    for px0 in (8, 54):
        c.vline(px0, 14, 25, dwd[2])
        c.vline(px0 + 1, 14, 25, ced[3] if px0 == 8 else dwd[1])

    # --- 2) Split 5-Panel Indigo Soba Noren Curtain (x=10..52, y=14..22) ---
    c.hline(10, 53, 14, cha[6])  # bamboo noren rod
    panels = [(11, 18), (20, 27), (29, 36), (38, 45), (47, 52)]
    for idx, (nx0, nx1) in enumerate(panels):
        for ny in range(15, 23):
            for nx in range(nx0, nx1 + 1):
                if nx == nx0:
                    col = blu[2] if ny < 20 else nav[2]
                elif nx == nx1:
                    col = nav[0]
                elif ny == 15:
                    col = blu[3] if idx < 3 else nav[3]
                elif ny == 22:
                    col = nav[1]
                else:
                    col = nav[2] if (nx + ny) % 5 != 0 else nav[3]
                c.px(nx, ny, col)
        # Crisp white dyed calligraphy / soba crest on each panel
        cx_p = (nx0 + nx1) // 2
        if idx == 0:
            # Wave/crest circle
            c.frame(cx_p - 1, 17, cx_p + 1, 19, whi[5])
        elif idx == 1:
            # 'そ' stroke
            c.hline(cx_p - 1, cx_p + 1, 16, whi[6])
            c.px(cx_p, 17, whi[5])
            c.hline(cx_p - 1, cx_p + 1, 18, whi[6])
            c.px(cx_p, 19, crm[5])
            c.px(cx_p + 1, 20, whi[5])
        elif idx == 2:
            # 'ば' stroke
            c.vline(cx_p - 1, 16, 20, whi[6])
            c.hline(cx_p, cx_p + 1, 17, whi[5])
            c.px(cx_p + 1, 19, whi[6])
            c.px(cx_p, 20, crm[5])
        elif idx == 3:
            # '二八' (Nihachi soba) strokes
            c.hline(cx_p - 1, cx_p + 1, 17, whi[5])
            c.hline(cx_p - 2, cx_p + 2, 19, whi[6])
        else:
            c.vline(cx_p, 17, 20, whi[5])
            c.px(cx_p - 1, 18, crm[4])

    # Hanging glowing red chochin lantern on right eave (cx=58, y=14..26)
    draw_small_chochin(c, 58, 14, rx=3, h_body=9, with_kanji=True)

    # --- 3) Clear 3/4 Cedar Counter Top Plane (x=6..55, y=24..32) ---
    c.rect(6, 24, 55, 32, ced[4])
    c.hline(6, 55, 24, dwd[2])
    c.hline(7, 54, 25, ced[5])
    # Wood plank grain along counter top
    for cy in (27, 29, 31):
        for cx in range(8, 54, 4):
            c.px(cx, cy, ced[5] if cy < 30 else flw[4])
    # Front counter bullnose edge (y=32..33)
    c.hline(6, 55, 32, ced[6])
    c.hline(6, 55, 33, wod[2])
    c.vline(6, 24, 33, dwd[1])
    c.vline(55, 24, 33, dwd[1])

    # (A) Left Steaming Soba Cauldron & Kamado Ring (x=10..23, y=23..31)
    c.ellipse(16.5, 28.0, 6.0, 3.6, kur[1])
    c.ellipse(16.5, 27.5, 5.2, 3.0, stl[2])
    c.ellipse(16.5, 27.5, 4.2, 2.2, crm[5])  # rolling boiling soba water
    c.px(15, 27, whi[6])
    c.px(17, 28, strw[4])  # soba noodles swirling
    c.px(18, 27, whi[5])
    # Half-resting thick cedar釜蓋 (kamabuta) pot lid on right half of pot
    c.rect(17, 25, 21, 29, ced[5])
    c.vline(19, 25, 29, dwd[3])  # lid handle bar
    c.px(19, 26, ced[6])
    # Delicate rising white steam wisps curling over noren (no alpha blending — crisp pixel wisps)
    for sx, sy, sc in (
        (14, 24, whi[6]), (15, 23, cwh[5]), (14, 21, whi[6]),
        (16, 22, whi[5]), (17, 20, cwh[4]), (15, 19, whi[6]),
        (13, 22, cwh[4]),
    ):
        c.px(sx, sy, sc)

    # (B) Center Stacked Vermilion Seiro Steamer Trays & Soba Bowls (x=25..42, y=23..31)
    # 3-tier square vermilion-and-black lacquer soba seiro stack (x=25..31, y=23..30)
    for tier, ty in enumerate((27, 25, 23)):
        c.rect(25, ty, 31, ty + 2, red[3])
        c.hline(25, 31, ty, red[4] if tier == 2 else kur[1])
        c.px(25, ty + 1, kur[1])
        c.px(31, ty + 1, red[1])
    # Buckwheat soba noodles visible on top seiro mat
    c.rect(26, 23, 30, 24, strw[3])
    c.px(27, 23, strw[4])
    c.px(29, 24, yel[3])

    # Two porcelain soba bowls ready to serve (x=34..38, x=39..43, y=26..30)
    for bx in (34, 40):
        c.rect(bx, 27, bx + 4, 30, whi[5])
        c.hline(bx, bx + 4, 27, blu[3])
        c.rect(bx + 1, 27, bx + 3, 28, strw[3])  # soba + broth
        c.px(bx + 2, 27, red[4])  # kamaboko / chili garnish
        c.px(bx + 1, 30, blu[2])

    # (C) Right Brown Glazed Tsuyu Broth Jar & Chopstick Stand (x=46..53, y=23..30)
    c.rect(46, 25, 49, 30, cha[3])
    c.hline(46, 49, 24, cha[5])
    c.px(47, 26, cha[6])  # ceramic specular highlight
    c.vline(49, 25, 30, cha[1])
    # Cedar chopstick box with upright bamboo chopsticks
    c.rect(51, 26, 53, 30, dwd[2])
    c.px(51, 24, yel[5])
    c.px(52, 23, yel[4])
    c.px(53, 24, ced[6])

    # --- 4) Lower Stall Cedar Front Apron & Spoked Cart Wheels (y=34..46) ---
    c.rect(8, 34, 53, 42, ced[2])
    c.frame(8, 34, 53, 42, dwd[1])
    # Vertical cedar wainscot planks & central brass-trimmed sliding storage door
    for vx in range(11, 52, 4):
        c.vline(vx, 35, 41, wod[2])
        c.vline(vx + 1, 35, 41, ced[3])
    c.frame(23, 35, 38, 41, dwd[2])
    c.hline(24, 37, 38, dwd[1])
    c.px(30, 38, cha[6])  # brass finger pull
    # Heavy lower chassis axle beam
    c.hline(7, 54, 42, dwd[1])
    c.hline(7, 54, 43, wod[2])

    # Two classic spoked wooden yatai wheels in foreground (cx=18, cx=44, cy=41)
    draw_cart_wheel(c, 18, 41, r=5)
    draw_cart_wheel(c, 44, 41, r=5)

    return c


# ---------------------------------------------------------------------------
# 2. se-w02-fud-sush (4x3 = 64x48, Class A)
# 신선한 생선·초밥 진열 에도 스시 야타이
# Timber Edo nigiri sushi street stall with cedar counter, woven basket, and red lantern.
# ---------------------------------------------------------------------------
def make_fud_sush() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    kaw = R["kawara"]
    nav = R["navy"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    red = R["red"]
    pnk = R["pink"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    fol = R["foliage"]
    til = R["tile"]

    # Ground contact shadow
    c.rect(6, 44, 59, 46, asp[0])
    c.hline(9, 56, 47, asp[1])

    # --- 1) Sloped Kawara-Tile & Hinoki Eaves Awning (x=7..59, y=2..13) ---
    c.hline(10, 56, 2, kaw[1])
    c.hline(9, 57, 3, kaw[4])
    for ry in range(4, 12):
        x0 = 8 if ry < 8 else 7
        x1 = 58 if ry < 8 else 59
        shade = kaw[4] if ry < 7 else (kaw[3] if ry < 10 else kaw[2])
        c.hline(x0, x1, ry, shade)
        # Rounded kawara roof tile ribs every 4px
        for tx in range(x0 + 2, x1 - 1, 4):
            c.px(tx, ry, kaw[1])
            if tx + 1 < x1:
                c.px(tx + 1, ry, kaw[5] if ry < 8 else kaw[4])
        c.px(x0, ry, kaw[0])
        c.px(x1, ry, kaw[0])
    # Warm golden-cedar fascia beam under roof tiles (y=12..13)
    c.hline(7, 59, 12, ced[6])
    c.hline(7, 59, 13, flw[3])

    # Left overhanging glowing red lantern ("すし" Edomae lantern, cx=5, y=13..26)
    c.hline(4, 9, 12, dwd[2])
    draw_small_chochin(c, 5, 13, rx=3, h_body=10, with_kanji=True)

    # Interior stall recess & stout hinoki corner pillars (x=10..57, y=14..22)
    c.rect(10, 14, 57, 22, dwd[0])
    for px0 in (10, 56):
        c.vline(px0, 14, 23, ced[4])
        c.vline(px0 + 1, 14, 23, wod[2])

    # --- 2) Crisp White & Crimson-Crest Edomae Sushi Noren (x=13..54, y=14..20) ---
    panels = [(13, 21), (24, 32), (35, 43), (46, 54)]
    for idx, (nx0, nx1) in enumerate(panels):
        for ny in range(14, 21):
            for nx in range(nx0, nx1 + 1):
                if nx == nx0:
                    col = whi[6]
                elif nx == nx1:
                    col = crm[3]
                elif ny == 20:
                    col = nav[2]  # classic indigo bottom hem band
                else:
                    col = whi[5] if (nx + ny) % 4 != 0 else crm[5]
                c.px(nx, ny, col)
        cx_p = (nx0 + nx1) // 2
        # Crimson shop crest / sumi sushi characters
        if idx in (0, 3):
            c.frame(cx_p - 1, 16, cx_p + 1, 18, red[3])
            c.px(cx_p, 17, red[2])
        elif idx == 1:
            c.hline(cx_p - 1, cx_p + 1, 15, kur[1])
            c.vline(cx_p, 15, 18, kur[0])
            c.px(cx_p - 1, 17, kur[1])
        else:
            c.vline(cx_p - 1, 15, 18, kur[0])
            c.px(cx_p, 18, kur[1])
            c.px(cx_p + 1, 17, kur[1])

    # --- 3) Wide Polished Hinoki Cedar Sushi Counter Top Plane (x=8..58, y=22..33) ---
    c.rect(8, 22, 58, 33, ced[5])
    c.hline(8, 58, 22, dwd[2])
    c.hline(9, 57, 23, ced[6])
    for cy in (25, 28, 31):
        for cx in range(10, 56, 5):
            c.px(cx, cy, ced[6] if cy < 29 else ced[4])
    # Thick hinoki front edge bevel (y=32..33)
    c.hline(8, 58, 32, ced[6])
    c.hline(8, 58, 33, flw[3])
    c.vline(8, 22, 33, dwd[2])
    c.vline(58, 22, 33, dwd[1])

    # (A) Slanted Cedar & Glass Neta/Nigiri Showcase Box (x=11..36, y=23..30)
    c.rect(11, 23, 36, 30, flw[2])
    c.frame(11, 23, 36, 30, dwd[2])
    # Fresh green bamboo sasa leaves lining the display tray
    c.rect(12, 24, 35, 29, fol[2])
    for lx in range(13, 35, 3):
        c.px(lx, 24, fol[4])
        c.px(lx + 1, 29, fol[3])

    # Row 1 (y=25..26) & Row 2 (y=27..28): vibrant pairs of Edomae nigiri sushi!
    # Maguro red tuna, Tai pink sea bream, Tamago golden egg, Kohada silver shad, Ebi shrimp
    nigiri_specs = [
        (13, red[3], red[4]),       # Maguro akami
        (17, red[4], pnk[4]),       # Chutoro
        (21, pnk[4], whi[6]),       # Tai sea bream
        (25, yel[5], org[4]),       # Tamago-yaki (with nori band)
        (29, cwh[5], til[4]),       # Silver Kohada
        (32, org[4], red[4]),       # Boiled Ebi shrimp
    ]
    for sx, top_c, hi_c in nigiri_specs:
        # Upper piece (y=24..26)
        c.hline(sx, sx + 2, 25, top_c)
        c.px(sx + 1, 25, hi_c)
        c.hline(sx, sx + 2, 26, whi[6])  # shari rice underneath
        # Lower piece (y=27..29)
        c.hline(sx, sx + 2, 28, top_c)
        c.px(sx, 28, hi_c)
        c.hline(sx, sx + 2, 29, whi[5])
        if top_c == yel[5]:
            c.px(sx + 1, 25, kur[1])  # nori strip on tamago
            c.px(sx + 1, 28, kur[1])

    # Black-lacquer sushi geta serving platter in front-left (x=14..23, y=30..31)
    c.rect(14, 30, 23, 31, kur[1])
    c.px(16, 30, red[4])
    c.px(17, 30, whi[6])
    c.px(19, 30, yel[5])
    c.px(21, 30, pnk[4])
    # Small dark shoyu pot + pickled ginger dish (x=25..31, y=30..31)
    c.rect(26, 30, 27, 31, kur[2])
    c.px(26, 30, red[3])
    c.rect(29, 30, 31, 31, pnk[4])

    # (B) Copper-Hooped Cedar Sushi-Oke Rice Tub (x=39..46, y=23..30)
    c.ellipse(42.5, 27.5, 3.6, 2.6, flw[3])
    c.ellipse(42.5, 26.2, 3.6, 2.2, ced[5])
    c.ellipse(42.5, 26.0, 2.6, 1.4, whi[6])  # fluffy vinegared shari rice
    c.px(42, 26, crm[5])
    c.hline(40, 45, 28, org[4])  # gleaming copper hoop band
    c.hline(40, 45, 29, cha[4])

    # (C) Woven Bamboo Seafood Basket on Right (x=48..56, y=24..31)
    c.rect(48, 25, 56, 30, cha[4])
    c.frame(48, 25, 56, 30, cha[6])
    for by in range(26, 30):
        for bx in range(49, 56):
            c.px(bx, by, yel[4] if (bx + by) % 2 == 0 else cha[5])
    # Fresh silver fish & red snapper tail peeking over ice/leaves in basket
    c.hline(49, 55, 25, fol[3])
    c.hline(50, 53, 24, cwh[5])
    c.px(54, 24, red[4])
    c.px(51, 25, til[4])

    # --- 4) Front Wooden Koshi Latticework Skirt & Timber Skids (y=34..45) ---
    c.rect(9, 34, 57, 43, dwd[1])
    c.frame(9, 34, 57, 43, dwd[3])
    # Warm lantern-lit vertical cedar lattice bars across center panel (x=14..52)
    for lx in range(12, 55):
        if lx % 2 == 0:
            c.vline(lx, 35, 42, ced[3] if lx < 42 else ced[2])
        else:
            # Subtle warm interior glow behind center lattice
            glow = org[2] if 24 <= lx <= 42 else dwd[0]
            c.vline(lx, 35, 42, glow)
            if 26 <= lx <= 40:
                c.px(lx, 38, org[3])
    c.hline(10, 56, 38, dwd[3])  # middle horizontal lattice rail
    # Sturdy corner pillar feet (y=43..45)
    c.rect(9, 43, 13, 45, dwd[2])
    c.rect(31, 43, 35, 45, dwd[2])
    c.rect(53, 43, 57, 45, dwd[2])

    return c


# ---------------------------------------------------------------------------
# 3. se-w02-fud-oden (3x2 = 48x32, Class A)
# 김 피어오르는 네모 솥 오뎅·사케 포장마차
# Cozy wooden street oden cart simmering skewers in divided broth pot beside sake flasks.
# ---------------------------------------------------------------------------
def make_fud_oden() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    con = R["concrete"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]

    # Ground contact shadow
    c.rect(4, 29, 43, 30, asp[0])
    c.hline(6, 41, 31, asp[1])

    # --- 1) Broad 3/4 Cedar Counter Top Plane (x=3..44, y=5..19) ---
    c.rect(3, 5, 44, 19, ced[4])
    c.frame(3, 5, 44, 19, dwd[2])
    c.hline(4, 43, 6, ced[6])
    c.vline(4, 6, 18, ced[5])
    # Front counter overhang lip (y=18..19)
    c.hline(3, 44, 18, ced[6])
    c.hline(3, 44, 19, flw[2])

    # --- 2) Divided Copper Oden Simmering Pot (x=6..29, y=6..17) ---
    # Hammered copper outer rim
    c.rect(6, 6, 29, 17, cha[4])
    c.frame(6, 6, 29, 17, org[4])
    c.hline(6, 28, 6, org[5])
    c.vline(6, 6, 16, org[5])
    # Rich amber soy-dashi broth interior (x=7..28, y=7..16)
    c.rect(7, 7, 28, 16, cha[2])
    for by in range(7, 17):
        for bx in range(7, 29):
            if (bx + by) % 4 == 0:
                c.px(bx, by, cha[3])

    # Wooden cross-dividers partitioning pot into 4 compartments + sake-warmer corner
    c.vline(17, 7, 16, ced[5])
    c.hline(7, 28, 11, ced[5])
    c.px(17, 11, ced[6])

    # Compartment TL (x=8..16, y=7..10): Pale simmered Daikon rounds & boiled egg
    c.rect(9, 8, 11, 10, yel[4])
    c.px(10, 9, crm[5])
    c.rect(13, 8, 15, 10, whi[6])
    c.px(14, 9, crm[5])

    # Compartment TR (x=18..28, y=7..10): Skewered triangular grey Konnyaku + copper Chirori sake warmer
    c.px(19, 8, con[4])
    c.hline(19, 21, 9, con[3])
    c.hline(18, 21, 10, con[2])
    c.px(18, 7, yel[5])  # bamboo skewer tip
    # Gleaming copper chirori sake-warming jug immersed in hot dashi (x=24..27, y=6..10)
    c.rect(24, 7, 27, 10, org[4])
    c.hline(24, 27, 6, org[5])
    c.px(25, 7, yel[5])
    c.px(26, 8, cha[3])

    # Compartment BL (x=8..16, y=12..16): Golden Chikuwa tube & Atsuage fried tofu skewers
    c.hline(9, 12, 13, org[4])
    c.hline(9, 12, 14, cha[6])
    c.px(8, 12, yel[5])  # skewer tip
    c.rect(13, 13, 15, 15, org[3])
    c.px(14, 14, cha[6])
    c.px(16, 12, yel[5])

    # Compartment BR (x=18..28, y=12..16): Kinchaku mochi pouch & hanpen fishcake skewers
    c.rect(19, 13, 21, 15, cha[6])
    c.px(20, 12, fol_tie := R["midori"][5])  # kanpyo gourd tie
    c.rect(23, 13, 26, 15, crm[6])
    c.px(24, 14, whi[6])
    c.px(27, 12, yel[5])

    # Rising white steam wisps above the simmering oden pot (y=1..5)
    for sx, sy, sc in (
        (11, 4, whi[6]), (12, 3, cwh[5]), (11, 1, whi[5]),
        (19, 4, whi[6]), (20, 2, cwh[5]), (19, 1, cwh[4]),
        (25, 4, whi[5]), (15, 3, whi[6]),
    ):
        c.px(sx, sy, sc)

    # --- 3) Right Counter Sake Flasks, Cups, Mustard & Tabletop Lantern (x=31..43) ---
    # Two white porcelain tokkuri sake flasks with blue neck bands
    for fx, fy in ((31, 8), (35, 10)):
        c.px(fx + 1, fy, whi[6])
        c.hline(fx, fx + 2, fy + 1, blu[3])
        c.rect(fx, fy + 2, fx + 2, fy + 4, whi[5])
        c.px(fx, fy + 2, whi[6])
    # Small ochoko cups & bright yellow karashi mustard dish
    c.rect(31, 15, 32, 16, whi[6])
    c.rect(34, 16, 35, 17, crm[5])
    c.rect(38, 15, 40, 17, whi[5])
    c.px(39, 16, yel[5])  # karashi mustard dab

    # Cozy tabletop crimson lantern on right corner (cx=40, y=2..12)
    c.rect(38, 12, 42, 13, dwd[2])
    draw_small_chochin(c, 40, 2, rx=2, h_body=8, with_kanji=False)

    # --- 4) Front Wooden Cart Skirt, Indigo Apron Banner & Small Wheels (y=20..30) ---
    c.rect(4, 20, 43, 27, ced[2])
    c.frame(4, 20, 43, 27, dwd[1])
    for vx in range(7, 41, 4):
        c.vline(vx, 21, 26, wod[2])

    # Indigo half-apron banner across front ("おでん" mon crest, x=9..29, y=20..25)
    c.rect(9, 20, 29, 25, nav[2])
    c.hline(9, 29, 20, nav[3])
    c.hline(9, 29, 25, nav[0])
    c.vline(15, 20, 25, nav[1])
    c.vline(23, 20, 25, nav[1])
    # Crisp white calligraphy marks on the 3 apron tabs
    c.frame(11, 22, 13, 24, whi[5])
    c.hline(18, 20, 22, whi[6])
    c.vline(19, 22, 24, whi[5])
    c.px(26, 22, whi[6])
    c.hline(25, 27, 24, whi[5])

    # Small dark-wood caster wheels beneath corners (x=7..10, x=37..40, y=27..29)
    for wx in (7, 37):
        c.rect(wx, 27, wx + 3, 29, kur[1])
        c.hline(wx + 1, wx + 2, 28, ced[4])
        c.px(wx + 1, 28, cha[6])

    return c


# ---------------------------------------------------------------------------
# 4. se-w02-fud-dang (3x2 = 48x32, Class A)
# 삼색 경단(당고)·녹차 찻집 좌판
# Red-cloth covered roadside teahouse counter stacked with skewered sweet dango dumplings.
# ---------------------------------------------------------------------------
def make_fud_dang() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    whi = R["white"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    mid = R["midori"]
    grn = R["green"]
    brk = R["brick"]

    # Ground contact shadow
    c.rect(4, 29, 43, 30, asp[0])
    c.hline(7, 40, 31, asp[1])

    # Exposed dark-cedar chaya table legs beneath the vermilion cloth (y=25..29)
    for lx in (6, 22, 39):
        c.rect(lx, 25, lx + 2, 29, dwd[2])
        c.vline(lx, 25, 29, ced[3])
    c.hline(8, 39, 27, dwd[1])  # low wooden stretcher rail

    # --- 1) Vermilion Felt (Mosen) Draped Counter Top & Front Skirt (x=3..44, y=6..25) ---
    # Top 3/4 horizontal plane (y=6..18)
    c.rect(3, 6, 44, 18, red[2])
    c.hline(4, 43, 6, red[4])
    c.vline(3, 7, 18, red[4])
    c.vline(44, 7, 18, mapl[1])
    for ty in range(7, 18):
        for tx in range(4, 44):
            if (tx + ty * 2) % 7 == 0:
                c.px(tx, ty, red[3] if tx < 30 else mapl[3])
    # Sunlit front table fold crease (y=18..19)
    c.hline(3, 44, 18, red[4])
    c.hline(3, 44, 19, red[3])

    # Hanging front crimson felt cloth skirt (y=20..25)
    c.rect(3, 20, 44, 25, red[1])
    for fx in (9, 18, 29, 38):
        c.vline(fx, 20, 24, mapl[1])      # vertical drape fold shadow
        c.vline(fx + 1, 20, 24, red[2])   # fold highlight
    # Gold-and-kuro woven trim along bottom skirt hem (y=24..25)
    c.hline(3, 44, 24, cha[6])
    c.hline(3, 44, 25, mapl[0])
    # White dyed chaya blossom mon crest on front center skirt (cx=23..25, y=21..23)
    c.px(24, 21, whi[6])
    c.px(23, 22, whi[5])
    c.px(25, 22, whi[5])
    c.px(24, 23, crm[5])

    # --- 2) Left Sanshoku (3-Color) Dango Pyramid Platter (x=5..18, y=7..16) ---
    # Glossy black-lacquer raised display tray
    c.rect(5, 8, 18, 16, kur[1])
    c.frame(5, 8, 18, 16, kur[3])
    c.hline(6, 17, 15, cha[5])  # gold maki-e front rim line
    # Crisp white washi paper liner
    c.rect(7, 9, 16, 14, crm[5])

    # Stacked Sanshoku Dango skewers (blossom pink, snow white, matcha green on bamboo sticks!)
    for sy in (9, 11, 13):
        c.px(7, sy, pnk[4])
        c.px(8, sy, pnk[5])
        c.px(9, sy, whi[6])
        c.px(10, sy, crm[5])
        c.px(11, sy, mid[5])
        c.px(12, sy, grn[4])
        c.hline(13, 15, sy, yel[4])  # bamboo skewer handle
    # Upper pyramid top skewer resting centered at y=8,10,12
    for sy in (8, 10, 12):
        c.px(8, sy, pnk[5])
        c.px(10, sy, whi[6])
        c.px(12, sy, grn[5])
        c.hline(13, 14, sy, yel[5])

    # --- 3) Center Mitarashi Sweet Soy-Glazed Dango & Sauce Pot (x=20..30, y=8..16) ---
    c.rect(20, 9, 29, 16, ced[5])
    c.frame(20, 9, 29, 16, dwd[2])
    # Glossy amber soy-glazed mitarashi dango skewers
    for sy in (10, 12, 14):
        c.px(21, sy, org[4])
        c.px(22, sy, yel[5])  # glossy tare highlight
        c.px(23, sy, cha[5])
        c.px(24, sy, org[4])
        c.px(25, sy, cha[5])
        c.hline(26, 28, sy, yel[4])
    # Small dark ceramic tare glaze pot + brush at rear (x=21..24, y=5..8)
    c.rect(21, 5, 24, 8, cha[2])
    c.hline(21, 24, 5, cha[5])
    c.px(23, 4, ced[6])  # bamboo basting brush handle

    # --- 4) Right Cast-Iron Tea Kettle (Chagama) & Matcha Cups (x=31..42, y=3..17) ---
    # Earthenware furo brazier base (x=32..38, y=9..13) with glowing charcoal ember
    c.ellipse(35.0, 11.5, 3.3, 2.0, brk[2])
    c.hline(34, 36, 12, org[4])
    c.px(35, 12, yel[5])
    # Rounded cast-iron chagama kettle sitting atop brazier (x=32..38, y=5..10)
    c.ellipse(35.0, 8.0, 3.2, 2.5, kur[2])
    c.ellipse(34.5, 7.2, 2.2, 1.5, kur[4])
    c.rect(34, 5, 36, 6, cha[5])  # bronze lid
    c.px(35, 4, cha[7])           # lid knob
    # Arching iron kettle handle & tiny steam wisp
    c.hline(33, 37, 3, kur[1])
    c.px(32, 4, kur[1])
    c.px(38, 4, kur[1])
    c.px(30, 5, whi[6])
    c.px(29, 3, cwh[5])

    # Two celadon green teacups on right foreground (x=33..42, y=14..17)
    for cx0, cy0 in ((33, 14), (38, 13)):
        c.rect(cx0, cy0, cx0 + 3, cy0 + 2, mid[5])
        c.hline(cx0 + 1, cx0 + 2, cy0, grn[4])  # bright green sencha/matcha
        c.px(cx0, cy0, mid[6])

    return c


# ---------------------------------------------------------------------------
# 5. se-w02-fud-temp (3x2 = 48x32, Class A)
# 가마솥 튀김(덴푸라) 기름 솥 노점
# Wooden street fryer stall with copper oil pan, drained tempura tray, and bamboo screen.
# ---------------------------------------------------------------------------
def make_fud_temp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stn = R["stone"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    grn = R["green"]

    # Ground contact shadow
    c.rect(4, 29, 43, 30, asp[0])
    c.hline(6, 41, 31, asp[1])

    # --- 1) Rear Woven Bamboo Oil-Splatter Screen (x=4..24, y=2..7) ---
    c.rect(4, 2, 24, 7, cha[5])
    c.frame(4, 2, 24, 7, dwd[2])
    for sy in range(3, 7):
        for sx in range(5, 24):
            c.px(sx, sy, yel[4] if (sx + sy) % 2 == 0 else cha[5])
    c.vline(14, 2, 7, dwd[2])  # center bamboo post

    # --- 2) 3/4 Timber Counter & Clay Kamado Hearth Top Plane (x=3..44, y=7..19) ---
    c.rect(3, 7, 44, 19, ced[4])
    c.frame(3, 7, 44, 19, dwd[2])
    c.hline(4, 43, 8, ced[5])
    c.hline(3, 44, 18, ced[6])
    c.hline(3, 44, 19, flw[2])

    # (A) Left Plastered Clay Kamado & Hammered Copper Oil Pan (x=5..22, y=7..17)
    c.rect(5, 8, 22, 17, stn[3])
    c.frame(5, 8, 22, 17, stn[1])
    c.hline(6, 21, 8, stn[5])
    # Round hammered copper tempura frying pan (agemono-nabe)
    c.ellipse(13.5, 12.5, 6.4, 4.0, cha[4])
    c.ellipse(13.5, 12.2, 6.0, 3.6, org[4])
    # Bubbling golden sesame oil inside copper pan
    c.ellipse(13.5, 12.5, 4.8, 2.7, org[5])
    c.ellipse(13.5, 12.5, 3.8, 2.0, yel[4])
    # Sizzling shrimp tempura & white crisp oil bubbles!
    c.px(11, 12, whi[6])
    c.px(12, 12, yel[5])
    c.px(13, 11, red[4])   # shrimp tail frying
    c.px(15, 13, whi[6])
    c.px(14, 13, yel[5])
    c.px(16, 12, red[4])
    # Long bamboo cooking chopsticks (saibashi) resting across copper rim
    c.line(17, 8, 22, 15, ced[6])
    c.line(18, 8, 23, 15, yel[4])

    # (B) Center Paper-Lined Drained Tempura Tray (x=24..35, y=8..17)
    c.rect(24, 8, 35, 17, dwd[2])
    c.rect(25, 9, 34, 16, whi[6])  # white tenshi oil-blotting paper
    c.px(25, 16, crm[4])
    c.px(34, 9, crm[4])
    # Pile of crispy golden ebi shrimp tempura (red tails!) & green shiso leaf tempura
    # Ebi 1 & 2
    c.hline(26, 29, 10, yel[5])
    c.hline(26, 29, 11, org[4])
    c.px(25, 10, red[4])
    c.hline(27, 30, 13, yel[4])
    c.hline(27, 30, 14, org[5])
    c.px(26, 14, red[3])
    # Crispy green shiso / vegetable tempura on right of tray
    c.rect(31, 10, 33, 12, grn[4])
    c.px(32, 11, yel[4])
    c.rect(31, 13, 33, 15, org[4])
    c.px(32, 14, yel[5])

    # (C) Right Ceramic Batter Bowl & Tentsuyu Dipping Pot (x=37..42, y=8..17)
    # White bowl with golden-pale tempura flour batter
    c.ellipse(39.5, 10.5, 2.5, 2.0, whi[5])
    c.ellipse(39.5, 10.5, 1.6, 1.1, yel[5])
    # Dark glazed tentsuyu sauce pot & small grated daikon dish
    c.rect(37, 14, 39, 17, kur[2])
    c.px(38, 14, kur[4])
    c.rect(40, 14, 42, 16, crm[5])
    c.px(41, 15, whi[6])  # grated daikon oroshi mound

    # --- 3) Front Stall Face: Glowing Kamado Firebox & Stacked Firewood (y=20..28) ---
    # Left clay kamado front wall (x=4..22, y=20..28)
    c.rect(4, 20, 22, 28, stn[3])
    c.frame(4, 20, 22, 28, stn[1])
    c.hline(5, 21, 20, stn[4])
    # Arched firebox opening with glowing red-orange charcoal embers (x=10..16, y=22..28)
    c.rect(10, 23, 16, 28, kur[0])
    c.hline(11, 15, 22, kur[0])
    c.hline(11, 15, 26, red[2])
    c.hline(11, 15, 27, org[4])
    c.px(12, 27, yel[5])
    c.px(14, 26, org[5])

    # Right cedar cabinet & neat firewood cubby (x=23..43, y=20..28)
    c.rect(23, 20, 43, 28, ced[2])
    c.frame(23, 20, 43, 28, dwd[1])
    # Open firewood storage recess (x=25..41, y=22..27) packed with split log ends
    c.rect(25, 22, 41, 27, dwd[0])
    log_centers = [(27, 26), (30, 26), (33, 26), (36, 26), (39, 26), (28, 24), (31, 24), (35, 24), (38, 24)]
    for lx, ly in log_centers:
        c.rect(lx - 1, ly - 1, lx + 1, ly, wod[3])
        c.px(lx, ly - 1, cha[6])
        c.px(lx - 1, ly, cha[5])

    return c


# ---------------------------------------------------------------------------
# 6. se-w02-fud-bnch (3x2 = 48x32, Class A)
# 붉은 천(모센) 덮은 찻집 야외 나무 벤치
# Iconic vermilion-cloth draped Japanese teahouse bench set with two green ceramic teacups.
# ---------------------------------------------------------------------------
def make_fud_bnch() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]
    whi = R["white"]
    pnk = R["pink"]

    # Ground contact shadow beneath bench legs
    c.rect(4, 27, 43, 29, asp[0])
    c.hline(7, 40, 30, asp[1])

    # --- 1) Sturdy Dark-Cedar Bench Legs & Cross-Stretchers (y=22..28) ---
    for lx in (5, 17, 29, 40):
        c.rect(lx, 22, lx + 2, 28, dwd[2])
        c.vline(lx, 22, 28, ced[3])
        c.vline(lx + 2, 22, 28, dwd[0])
    # Horizontal timber stretcher bar connecting legs
    c.hline(7, 40, 25, dwd[2])
    c.hline(7, 40, 26, dwd[1])

    # Exposed dark-cedar end-rails peeking 2px at left & right bench ends (x=3..4, x=43..44, y=9..18)
    for ex0 in (3, 43):
        c.rect(ex0, 9, ex0 + 1, 18, dwd[2])
        c.px(ex0, 9, ced[4])
        c.hline(ex0, ex0 + 1, 17, ced[5])
        c.hline(ex0, ex0 + 1, 18, dwd[1])

    # --- 2) Iconic Vermilion Felt (Mosen) Draped Bench Seat & Front Skirt (x=5..42, y=8..23) ---
    # 3/4 Seat top plane (y=8..17)
    c.rect(5, 8, 42, 17, red[2])
    c.hline(5, 42, 8, red[4])
    c.vline(5, 8, 17, red[4])
    c.vline(42, 8, 17, mapl[2])
    for sy in range(9, 17):
        for sx in range(6, 42):
            if (sx + sy * 3) % 8 == 0:
                c.px(sx, sy, red[3] if sx < 28 else mapl[3])
    # Crisp sunlit front bench edge (y=17..18)
    c.hline(5, 42, 17, red[4])
    c.hline(5, 42, 18, red[3])

    # Hanging front felt skirt (y=19..23) with corner pleats & golden-black border hem
    c.rect(5, 19, 42, 23, red[1])
    for px_f in (12, 24, 35):
        c.vline(px_f, 19, 22, mapl[1])
        c.vline(px_f + 1, 19, 22, red[2])
    c.hline(5, 42, 22, cha[6])
    c.hline(5, 42, 23, kur[1])

    # --- 3) Lacquered Tea Tray with Two Green Ceramic Teacups & Wagashi Dish (x=14..29, y=9..16) ---
    c.rect(14, 9, 29, 16, kur[1])
    c.frame(14, 9, 29, 16, kur[3])
    c.hline(15, 28, 15, cha[5])
    # Left & Center Celadon Yunomi Teacups filled with green tea
    for tx, ty in ((16, 11), (20, 10)):
        c.rect(tx, ty, tx + 2, ty + 3, mid[5])
        c.px(tx + 1, ty, grn[4])
        c.px(tx, ty + 1, mid[6])
        c.px(tx + 2, ty + 3, mid[3])
    # Small white sweet dish with pink & white sakura mochi / dango on right of tray
    c.rect(24, 11, 27, 14, whi[5])
    c.px(25, 12, pnk[4])
    c.px(26, 12, whi[6])
    c.px(25, 13, mid[5])

    # --- 4) Round Woven Straw Cushion (Enza) on Left Seat & Folding Fan on Right ---
    # Woven straw enza seat pad on left (x=7..12, y=10..15)
    c.ellipse(9.5, 12.5, 2.8, 2.2, cha[5])
    c.ellipse(9.5, 12.5, 1.8, 1.3, yel[4])
    c.px(9, 12, yel[5])

    # Partially open painted paper folding fan (sensu) resting casually on right (x=33..39, y=10..15)
    c.line(34, 14, 38, 10, whi[6])
    c.line(34, 14, 39, 12, whi[5])
    c.line(34, 14, 38, 14, yel[5])
    c.px(37, 11, red[4])  # red sun motif on fan
    c.px(34, 14, dwd[2])  # bamboo fan pivot

    return c


# ---------------------------------------------------------------------------
# 7. se-w02-fud-umbr (3x3 = 48x48, Class A)
# 붉은 대형 노다테가사(야외 차 양산)·찻상
# Grand crimson oiled-paper garden parasol shading a low wooden bench and sweet tray.
# ---------------------------------------------------------------------------
def make_fud_umbr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    crm = R["cream"]
    pnk = R["pink"]
    mid = R["midori"]
    grn = R["green"]

    # Broad cool parasol shadow on ground + bench shadow (x=6..41, y=42..46)
    c.ellipse(23.5, 43.5, 17.5, 3.2, asp[0])
    c.hline(10, 37, 46, asp[1])

    # --- 1) Shaded Low Wooden Chaya Bench & Sweet Tray Below Parasol (x=8..39, y=31..43) ---
    # Bench legs
    for lx in (10, 36):
        c.rect(lx, 38, lx + 2, 43, dwd[2])
        c.vline(lx, 38, 43, ced[3])
    c.hline(12, 36, 40, dwd[1])

    # Low cedar bench/tea-table top plane (x=8..39, y=31..38)
    c.rect(8, 31, 39, 38, ced[3])
    c.frame(8, 31, 39, 38, dwd[2])
    c.hline(9, 38, 32, ced[5])
    # Slatted plank lines across cedar bench
    c.hline(9, 38, 34, wod[2])
    c.hline(9, 38, 36, wod[2])
    c.hline(8, 39, 37, ced[4])
    # Crimson felt table runner across center-left & right of pole
    c.rect(10, 31, 21, 39, red[2])
    c.hline(10, 21, 31, red[3])
    c.hline(10, 21, 39, cha[6])

    # Black-lacquer sweet tray on left (x=11..19, y=32..36) with wagashi & dango
    c.rect(11, 32, 19, 36, kur[1])
    c.frame(11, 32, 19, 36, kur[3])
    c.px(13, 33, pnk[4])
    c.px(14, 33, whi[6])
    c.px(15, 33, mid[5])
    c.px(13, 34, yel[5])
    c.px(17, 34, org[4])

    # Celadon green teapot & two teacups on right side of bench (x=27..37, y=32..36)
    c.rect(28, 32, 31, 35, mid[4])  # kyusu teapot
    c.px(29, 32, mid[6])
    c.px(27, 33, dwd[2])            # side handle
    c.rect(33, 33, 34, 35, mid[5])
    c.px(33, 33, grn[4])
    c.rect(36, 32, 37, 34, mid[5])
    c.px(36, 32, grn[4])

    # --- 2) Heavy Carved Granite Parasol Anchor Block & Bamboo Pole (x=20..27, y=24..45) ---
    c.rect(20, 40, 27, 45, stn[2])
    c.hline(20, 27, 40, stn[4])
    c.vline(20, 40, 44, stn[3])
    c.hline(20, 27, 45, stn[0])
    # Thick dark-lacquered bamboo center pole rising cleanly into canopy
    c.vline(23, 24, 42, ced[4])
    c.vline(24, 24, 42, dwd[2])
    for ny in (28, 33, 38):
        c.hline(23, 24, ny, cha[6])  # bamboo node rings
    # Under-canopy bamboo rib struts visible just under rear rim (y=24..27)
    c.line(23, 27, 17, 24, wod[3])
    c.line(24, 27, 30, 24, dwd[2])

    # --- 3) Grand 3/4 Crimson Oiled-Paper Nodategasa Canopy (cx=23.5, cy=13.5, rx=20.5, ry=11.2) ---
    cx_u, cy_u = 23.5, 13.5
    rx_u, ry_u = 20.5, 11.2
    ax_u, ay_u = 23.5, 9.5  # 3/4 foreshortened apex shifted slightly north

    # Precompute 16 radiating bamboo rib angles from apex
    rib_angles = [i * (2.0 * math.pi / 16.0) for i in range(16)]

    for y in range(2, 26):
        for x in range(2, 46):
            dx_e = (x - cx_u) / rx_u
            dy_e = (y - cy_u) / ry_u
            r_ell = math.hypot(dx_e, dy_e)
            if r_ell > 1.02:
                continue

            # Angle around apex for radiating ribs & subtle scalloped paper edge
            ang = math.atan2((y - ay_u) * 1.35, x - ax_u)
            min_adiff = min(abs((ang - ra + math.pi) % (2.0 * math.pi) - math.pi) for ra in rib_angles)
            scallop = 1.0 - 0.035 * abs(math.sin(ang * 8.0))
            if r_ell > scallop:
                continue

            # Distance from apex for white decorative janome (bullseye) inner ring
            d_apex = math.hypot((x - ax_u) / 18.0, (y - ay_u) / 11.0)
            # Top-left directional lighting score
            light = -0.62 * dx_e - 0.78 * dy_e

            is_perimeter = (r_ell >= scallop - 0.055)
            is_rib = (min_adiff < 0.068 and d_apex > 0.14)

            if is_perimeter:
                col = red[3] if light > 0.15 else mapl[0]
            elif 0.24 <= d_apex <= 0.33:
                # Classic white-washi inner bullseye band on nodategasa!
                if is_rib:
                    col = crm[3]
                else:
                    col = whi[6] if light > 0.0 else crm[4]
            elif is_rib:
                col = red[3] if light > 0.2 else mapl[1]
            else:
                if light > 0.48:
                    col = red[5] if d_apex < 0.55 else red[4]
                elif light > 0.16:
                    col = red[4]
                elif light > -0.18:
                    col = red[3]
                elif light > -0.50:
                    col = red[2]
                else:
                    col = mapl[2] if r_ell < 0.85 else red[1]
            c.px(x, y, col)

    # Central black-lacquer & brass parasol finial cap (rokuro) at apex (x=22..25, y=8..10)
    c.rect(22, 8, 25, 10, kur[1])
    c.rect(23, 8, 24, 9, cha[6])
    c.px(23, 8, yel[5])

    return c


# ---------------------------------------------------------------------------
# 8. se-w02-fud-lnt (1x3 = 16x48, Class A)
# 노점 앞 '소바·주' 붉은 조친(제등) 스탠드
# Slender wooden pole hanging a warm glowing crimson paper chochin lantern.
# ---------------------------------------------------------------------------
def make_fud_lnt() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]

    # Ground contact shadow (x=2..14, y=45..47)
    c.rect(2, 45, 14, 46, asp[0])
    c.hline(4, 13, 47, asp[1])

    # --- 1) Weighted Cross-Timber Base & Ballast Stones (x=2..14, y=39..45) ---
    # Rear cross-foot
    c.rect(5, 39, 14, 41, dwd[2])
    c.hline(6, 13, 39, ced[3])
    # River-stone ballast weights resting on base crossbars
    c.rect(5, 40, 8, 42, stn[3])
    c.px(6, 40, stn[5])
    c.px(8, 42, stn[1])
    # Front horizontal timber sleeper foot
    c.rect(2, 42, 14, 44, dwd[1])
    c.hline(2, 14, 42, ced[4])
    c.hline(3, 13, 43, wod[3])

    # Diagonal mortised wooden knee brace at base of pole
    c.line(8, 42, 11, 37, ced[3])
    c.line(9, 42, 11, 38, dwd[2])

    # --- 2) Tall Cedar Post, Top Gallows Arm & Rain-Hood Shingle Rooflet (y=2..43) ---
    # Main vertical cedar post on right (x=11..13, y=5..43)
    c.vline(11, 5, 43, ced[4])
    c.vline(12, 5, 43, wod[3])
    c.vline(13, 5, 43, dwd[1])

    # Horizontal hanger arm & small diagonal bracket (y=6..10)
    c.hline(3, 12, 6, ced[4])
    c.hline(3, 12, 7, dwd[2])
    c.line(9, 7, 11, 10, wod[3])

    # Little pitched cedar shingle rain-hood rooflet sheltering the lantern (x=1..14, y=2..6)
    c.hline(5, 11, 2, dwd[1])
    c.hline(3, 13, 3, ced[5])
    c.hline(2, 14, 4, ced[4])
    c.hline(1, 14, 5, dwd[2])
    for sx in (4, 7, 10, 13):
        c.px(sx, 4, wod[2])

    # --- 3) Tall Glowing Crimson Paper Chochin Lantern ('소바·주', x=2..10, y=8..31) ---
    # Brass hook & top black-lacquer collar
    c.px(6, 8, cha[6])
    c.hline(4, 8, 9, kur[2])
    c.hline(3, 9, 10, kur[0])

    # Tall oval/cylindrical glowing crimson paper body (y=11..28, cx=6)
    for y in range(11, 29):
        span = 3 if y in (11, 28) else 4
        is_rib = ((y - 11) % 3 == 1)
        ny = abs(y - 19.5) / 9.0
        for x in range(6 - span, 6 + span + 1):
            nx = abs(x - 6) / 4.0
            dist = math.hypot(nx * 0.85, ny * 0.75)
            if x == 6 - span or x == 6 + span:
                col = red[2] if x < 6 else mapl[1]
            elif is_rib:
                col = org[3] if dist < 0.55 else red[2]
            else:
                if dist < 0.36:
                    col = yel[5]
                elif dist < 0.62:
                    col = org[5] if x <= 6 else org[4]
                elif dist < 0.85:
                    col = red[4] if x <= 6 else red[3]
                else:
                    col = red[2]
            c.px(x, y, col)

    # Crisp vertical sumi brush calligraphy ('そば' / '酒') on bright glowing center (x=5..7, y=13..25)
    for kx, ky in (
        (5, 13), (6, 13), (7, 13),
        (6, 14), (5, 15), (6, 15), (7, 15),
        (6, 16), (7, 17),
        # Lower character ('酒')
        (5, 20), (7, 20), (6, 20),
        (5, 21), (7, 21),
        (5, 22), (6, 22), (7, 22),
        (5, 23), (7, 23),
        (5, 24), (6, 24), (7, 24),
    ):
        c.px(kx, ky, kur[0] if kx == 6 else kur[1])

    # Bottom black-lacquer collar & crimson-gold tassel (y=29..32)
    c.hline(3, 9, 29, kur[1])
    c.hline(4, 8, 30, kur[0])
    c.px(6, 31, cha[6])
    c.px(6, 32, red[3])

    return c


# ---------------------------------------------------------------------------
# 9. se-w02-fud-sign (2x2 = 32x32, Class A)
# 글씨 적힌 목재 입간판·메뉴 팻말 걸이
# Weathered cedar A-frame street signboard displaying brush-written dish prices.
# ---------------------------------------------------------------------------
def make_fud_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    crm = R["cream"]
    red = R["red"]
    yel = R["yellow"]
    cha = R["cha"]

    # Ground contact shadow under front legs & rear A-frame leg
    c.rect(4, 28, 25, 29, asp[0])
    c.rect(24, 25, 29, 27, asp[0])
    c.hline(6, 23, 30, asp[1])

    # --- 1) Rear Angled 3/4 A-Frame Support Leg & Side Brace (x=23..28, y=6..26) ---
    for step in range(20):
        rx = 23 + (step // 4)
        ry = 6 + step
        c.px(rx, ry, wod[3])
        c.px(rx + 1, ry, dwd[1])
    # Iron/wood side spreader bar linking front frame to rear A-frame leg
    c.hline(23, 27, 19, dwd[2])
    c.px(25, 19, cha[6])

    # --- 2) Pitched Dark-Cedar Rain-Cap Rooflet at Top (x=4..25, y=2..6) ---
    c.hline(6, 23, 2, dwd[1])
    c.hline(5, 24, 3, ced[5])
    c.hline(4, 25, 4, flw[3])
    c.hline(4, 25, 5, dwd[2])
    # Brass corner ridge plates
    c.px(5, 3, cha[6])
    c.px(24, 3, cha[5])

    # --- 3) Weathered Cedar Front Frame & Legs (x=5..23, y=6..28) ---
    # Side stiles extending down as sturdy legs to y=28
    for sx0, hi_c in ((5, ced[4]), (22, ced[3])):
        c.vline(sx0, 6, 28, hi_c)
        c.vline(sx0 + 1, 6, 28, dwd[2])
    # Top, middle & bottom horizontal frame rails
    c.hline(7, 21, 6, ced[4])
    c.hline(7, 21, 13, ced[4])
    c.hline(7, 21, 14, dwd[2])
    c.hline(7, 21, 24, ced[4])
    c.hline(7, 21, 25, dwd[2])

    # --- 4) Upper Hinoki Shop Title Plaque (x=7..21, y=7..12) ---
    c.rect(7, 7, 21, 12, ced[6])
    c.hline(7, 21, 7, yel[4])
    c.vline(21, 7, 12, ced[4])
    # Bold sumi brush shop title strokes + vermilion hanko stamp
    for bx, by in (
        (9, 8), (10, 8), (9, 9), (10, 10), (9, 11),
        (13, 8), (14, 8), (15, 8), (14, 9), (13, 10), (15, 10), (14, 11),
        (17, 8), (18, 9), (17, 10),
    ):
        c.px(bx, by, kur[0])
    # Tiny red square shop hanko seal in bottom-right of title board
    c.rect(19, 10, 20, 11, red[3])

    # --- 5) Lower Recessed Backing with 4 Hanging Menu & Price Plaques (x=7..21, y=15..23) ---
    c.rect(7, 15, 21, 23, dwd[0])
    # 4 vertical wooden kifuda menu strips (3 pale hinoki + 1 crimson special plaque)
    plaques = [
        (8, 10, crm[5], ced[5]),
        (11, 13, ced[6], ced[4]),
        (15, 17, crm[5], ced[5]),
        (18, 20, red[3], red[2]),  # today's special vermilion plaque!
    ]
    for px0, px1, hi_p, sh_p in plaques:
        c.px(px0 + 1, 15, cha[6])  # brass hanging pin
        for py in range(16, 23):
            c.px(px0, py, hi_p)
            c.px(px0 + 1, py, hi_p if py < 20 else sh_p)
            c.px(px1, py, sh_p)
        # Brush-written dish name & numeral price marks down center column
        ink_c = crm[6] if hi_p == red[3] else kur[1]
        c.px(px0 + 1, 17, ink_c)
        c.px(px0 + 1, 18, ink_c)
        c.px(px0 + 1, 20, ink_c)
        c.px(px0 + 1, 21, ink_c)

    return c


# ---------------------------------------------------------------------------
# 10. se-w02-fud-pave (3x2 = 48x32, Class C, decal: true)
# 상가 골목 젖은 돌포장·배수 석판(바닥)
# Walkable damp Edo merchant-alley granite paving slabs with recessed drainage seam.
# ---------------------------------------------------------------------------
def make_fud_pave() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    # Strictly calm walkable palette band (OKLab L ~36.8..54.4 -> dL span ~17.6 < 20.0, low adj_dl)
    pav = R["pavement"]
    flg = R["flagstone"]
    con = R["concrete"]
    stn = R["stone"]
    til = R["tile"]
    mos = R["moss"]

    c_joint = pav[1]   # #37404b (dark damp mortar / gutter shadow)
    c_sh2 = flg[1]     # #3d444e (recessed stone shadow)
    c_sh1 = con[1]     # #49525e (lower damp granite)
    c_mid1 = pav[2]    # #505965 (mid wet slate)
    c_mid2 = flg[2]    # #575f68 (standard granite slab)
    c_lit1 = stn[2]    # #5e6772 (top-left lit slab)
    c_lit2 = con[2]    # #666f7b (soft wet highlight)
    c_wet = til[3]     # #546a88 (cool rainwater reflection sheen)
    c_moss = mos[2]    # #486556 (subtle alley moss in damp seams)

    # Organic staggered irregular outer silhouette mask so decal blends onto street floor
    def in_decal(x: int, y: int) -> bool:
        if y < 1 or y > 30 or x < 1 or x > 46:
            return False
        # Stepped natural slab corners & staggered side stone ends
        if y == 1 and (x < 4 or x > 43 or 19 <= x <= 21):
            return False
        if y == 30 and (x < 3 or x > 44 or 28 <= x <= 30):
            return False
        if x == 1 and not (8 <= y <= 17 or 24 <= y <= 28):
            return False
        if x == 2 and (y < 3 or y > 29):
            return False
        if x == 46 and not (3 <= y <= 10 or 19 <= y <= 27):
            return False
        if x == 45 and (y < 2 or y > 29):
            return False
        return True

    # Base granite fill
    for y in range(32):
        for x in range(48):
            if in_decal(x, y):
                c.px(x, y, c_mid2)

    # Define cut-granite Edo ishidatami courses:
    # Course A: y=1..9, Course B: y=10..18, Drainage Seam/Gutter: y=19..23, Course C: y=24..30
    courses = [
        (1, 9, [1, 13, 24, 36, 46]),
        (10, 18, [1, 9, 20, 31, 41, 46]),
        (24, 30, [1, 12, 25, 37, 46]),
    ]

    for y0, y1, x_splits in courses:
        # Horizontal mortar seam at bottom of upper courses
        for idx_s in range(len(x_splits) - 1):
            xa = x_splits[idx_s]
            xb = x_splits[idx_s + 1]
            # Deterministic slab tone variation
            slab_tone = c_mid2 if (idx_s + y0) % 2 == 0 else c_mid1
            for y in range(y0, y1 + 1):
                for x in range(xa, xb + 1):
                    if not in_decal(x, y):
                        continue
                    if y == y0 and y0 > 1:
                        col = c_lit1 if x < xb - 1 else c_mid2
                    elif y == y1 and y1 < 30:
                        col = c_sh2 if (x + y) % 5 != 0 else c_moss
                    elif x == xa and xa > 1:
                        col = c_lit1 if y < y1 else c_mid2
                    elif x == xb and xb < 46:
                        col = c_sh2
                    else:
                        # Subtle granite grain + damp rainwater puddle sheen
                        hval = (x * 7 + y * 13 + idx_s * 5) % 19
                        if hval == 0:
                            col = c_lit2 if y <= (y0 + y1) // 2 else c_lit1
                        elif hval in (1, 2):
                            col = c_lit1
                        elif hval in (3, 4):
                            col = c_sh1
                        else:
                            col = slab_tone
                    c.px(x, y, col)

    # Damp rainwater sheen patches across middle slabs (gentle cool slate-blue reflection)
    puddle_patches = [
        (12, 13, 5.0, 2.2),
        (34, 6, 4.5, 1.8),
        (29, 27, 4.8, 1.8),
    ]
    for pcx, pcy, prx, pry in puddle_patches:
        for y in range(int(pcy - pry - 1), int(pcy + pry + 2)):
            for x in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                if not in_decal(x, y):
                    continue
                d = math.hypot((x - pcx) / prx, (y - pcy) / pry)
                if d <= 0.65:
                    c.px(x, y, c_wet)
                elif d <= 1.0:
                    c.px(x, y, c_mid1)

    # --- Recessed Horizontal Stone Drainage Channel & Slotted Stone Grate (y=19..23) ---
    for x in range(1, 47):
        if not in_decal(x, 21):
            continue
        # Top stepped stone curb lip (y=19)
        if in_decal(x, 19):
            c.px(x, 19, c_sh1)
        # Recessed dark drainage seam & slotted stone grate bars (y=20..22)
        is_slot = (x % 4 == 2 and 4 <= x <= 43)
        if in_decal(x, 20):
            c.px(x, 20, c_joint if is_slot else c_sh2)
        if in_decal(x, 21):
            if is_slot:
                c.px(x, 21, c_joint)
            elif x % 4 == 0:
                c.px(x, 21, c_wet)  # damp sheen along gutter stone bar
            else:
                c.px(x, 21, c_mid1)
        if in_decal(x, 22):
            c.px(x, 22, c_joint if is_slot else c_sh1)
        # Sun-catching south stone curb edge (y=23)
        if in_decal(x, 23):
            c.px(x, 23, c_moss if x in (8, 9, 27, 39) else c_lit1)

    # Soften outer perimeter pixels slightly so decal sits flush on ground
    for y in range(32):
        for x in range(48):
            if not in_decal(x, y):
                continue
            if not (in_decal(x - 1, y) and in_decal(x + 1, y) and in_decal(x, y - 1) and in_decal(x, y + 1)):
                c.px(x, y, c_sh1 if (x > 24 or y > 16) else c_mid1)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w02-fud-soba", 4, 3, "Class A", make_fud_soba),
    ("se-w02-fud-sush", 4, 3, "Class A", make_fud_sush),
    ("se-w02-fud-oden", 3, 2, "Class A", make_fud_oden),
    ("se-w02-fud-dang", 3, 2, "Class A", make_fud_dang),
    ("se-w02-fud-temp", 3, 2, "Class A", make_fud_temp),
    ("se-w02-fud-bnch", 3, 2, "Class A", make_fud_bnch),
    ("se-w02-fud-umbr", 3, 3, "Class A", make_fud_umbr),
    ("se-w02-fud-lnt", 1, 3, "Class A", make_fud_lnt),
    ("se-w02-fud-sign", 2, 2, "Class A", make_fud_sign),
    ("se-w02-fud-pave", 3, 2, "Class C (decal)", make_fud_pave),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se02_jokamachi_inn_market - Batch se02_b01 Edo Street Food Yatai (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 54, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(108, 96, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 40, 54, 255),
            outline=(104, 94, 118, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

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
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
