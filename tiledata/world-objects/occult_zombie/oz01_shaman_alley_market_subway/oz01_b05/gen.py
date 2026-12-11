#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b05.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b05
Title: 포장마차·분식집·고깃집·호프집 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult / urban zombie apocalypse RPG top-down
             (distinct visible top plane + front vertical face, top-left lighting, dark colored outlines)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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


def draw_soju_bottle(c: Canvas, x: int, y_base: int, upright: bool = True) -> None:
    """Draw a miniature 3x6 iconic Korean green glass soju bottle."""
    grn = R["green"]
    wht = R["white"]
    ink = R["ink"]
    if upright:
        c.px(x + 1, y_base - 5, wht[5])  # white twist cap
        c.px(x + 1, y_base - 4, grn[2])  # bottleneck
        c.rect(x, y_base - 3, x + 2, y_base, grn[1])
        c.vline(x, y_base - 3, y_base - 1, grn[3])
        c.px(x, y_base - 3, grn[4])
        c.rect(x, y_base - 2, x + 1, y_base - 1, wht[5])  # white paper label
        c.px(x + 2, y_base, ink[0])
    else:
        # Horizontal tipped bottle (6x3)
        c.rect(x, y_base - 2, x + 3, y_base, grn[1])
        c.hline(x, x + 3, y_base - 2, grn[3])
        c.rect(x + 1, y_base - 1, x + 2, y_base - 1, wht[5])
        c.px(x + 4, y_base - 1, grn[2])
        c.px(x + 5, y_base - 1, wht[5])


def draw_red_plastic_stool(c: Canvas, cx: int, y_top: int, tipped: bool = False) -> None:
    """Classic Korean pojangmacha stackable red plastic stool in 3/4 view."""
    red = R["red"]
    mpl = R["maple"]
    ink = R["ink"]
    kur = R["kuro"]
    if not tipped:
        c.ellipse(cx + 3.0, y_top + 7.5, 4.2, 1.6, kur[0])
        # Four flared legs
        for lx in (cx, cx + 2, cx + 4, cx + 6):
            c.vline(lx, y_top + 2, y_top + 7, red[0] if lx >= cx + 4 else red[1])
            if lx in (cx, cx + 2):
                c.vline(lx, y_top + 3, y_top + 6, red[2])
        c.hline(cx + 1, cx + 5, y_top + 5, red[1])
        # Seat rim + top face with center finger hole
        c.rect(cx, y_top, cx + 6, y_top + 2, ink[0])
        c.rect(cx + 1, y_top, cx + 5, y_top + 1, red[3])
        c.hline(cx + 1, cx + 4, y_top, red[4])
        c.px(cx + 3, y_top + 1, ink[0])  # center grip hole
        c.hline(cx + 1, cx + 5, y_top + 2, mpl[2])
    else:
        # Knocked sideways red plastic stool
        c.ellipse(cx + 3.5, y_top + 6.5, 4.8, 1.8, kur[0])
        c.rect(cx, y_top + 1, cx + 2, y_top + 6, ink[0])
        c.vline(cx + 1, y_top + 2, y_top + 5, red[3])
        c.px(cx + 1, y_top + 2, red[4])
        for ly in (y_top + 1, y_top + 3, y_top + 5):
            c.hline(cx + 3, cx + 7, ly, red[2] if ly < y_top + 5 else red[0])
        c.vline(cx + 5, y_top + 1, y_top + 5, red[1])


# ---------------------------------------------------------------------------
# 1. oz-w01-fud-poja — 64x48px (4x3, Class A)
# 주황색 비닐 천막 한국 포장마차 — Classic glowing orange-tarp Korean street
# pojangmacha stall with steaming fishcake pot.
# ---------------------------------------------------------------------------
def make_fud_poja() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    aka = R["aka"]
    mpl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]
    wht = R["white"]
    crm = R["cream"]
    grn = R["green"]

    # Ground contact shadow beneath tent cart & LPG tank
    c.ellipse(32.5, 43.0, 29.0, 3.8, kur[0])
    c.rect(6, 41, 58, 44, ink[0])

    # --- Side LPG Gas Cylinder (x=2..7, y=27..42) chained to cart frame ---
    c.ellipse(4.5, 42.5, 3.2, 1.4, kur[0])
    c.rect(2, 29, 7, 42, ink[0])
    c.rect(3, 27, 6, 29, ink[0])
    c.px(4, 26, stl[4])  # brass/steel valve
    c.px(5, 26, mpl[4])  # red pressure cap
    for y in range(30, 42):
        c.px(3, y, stl[4])
        c.px(4, y, stl[5])
        c.px(5, y, stl[3])
        c.px(6, y, stl[1])
    c.hline(3, 6, 35, kur[1])  # welded tank seam + chain
    # Orange gas hose leading into burner under counter
    c.line(6, 27, 9, 31, aka[5])

    # --- 3/4 Sloped Glowing Orange-Tarp Canopy Roof (y=2..18, x=5..59) ---
    # Ridge bar at y=2..3 (x=13..51), flaring down to eaves at y=17 (x=5..59)
    for y in range(2, 18):
        t = (y - 2) / 15.0
        half_span = int(round(19 + t * 8))
        x_l = 32 - half_span
        x_r = 32 + half_span
        c.hline(x_l - 1, x_r + 1, y, ink[0])
        for x in range(x_l, x_r + 1):
            # Radial warm tungsten glow from central interior bulb (cx=28, cy=14)
            dist_glow = math.hypot((x - 27) * 0.75, (y - 13) * 1.1)
            # Tarp rib seams every 9px fanning slightly outward
            rel_x = (x - 32) / max(1.0, 0.72 + 0.28 * t)
            rib = abs((rel_x + 36) % 9.0 - 4.5) < 0.58
            if y == 2:
                col = aka[6] if x < 42 else aka[5]
            elif rib:
                col = mpl[2] if dist_glow > 11 else aka[3]
            elif dist_glow < 5.5:
                col = cha[7] if (x + y) % 2 == 0 else aka[7]
            elif dist_glow < 10.5:
                col = aka[6] if x <= 38 else aka[5]
            elif dist_glow < 16.5:
                col = aka[5] if x <= 36 else aka[4]
            else:
                col = mpl[4] if x <= 32 else mpl[3]
            # Subtle rain/soot grime near lower corners
            if y >= 15 and (x < x_l + 4 or x > x_r - 4):
                col = mpl[2]
            c.px(x, y, col)

    # Central steel ridge pole seam highlight
    c.hline(14, 49, 3, aka[7])
    c.hline(16, 44, 4, cha[6])

    # --- Front Striped Vinyl Eaves Valence Skirt (y=18..21, x=5..59) ---
    c.rect(5, 18, 59, 21, ink[0])
    for x in range(6, 59):
        stripe = ((x - 6) // 4) % 2 == 0
        for y in range(18, 21):
            if y == 18:
                c.px(x, y, aka[6] if stripe else cha[7])
            elif y == 19:
                c.px(x, y, aka[5] if stripe else aka[6])
            else:
                c.px(x, y, mpl[3] if stripe else aka[4])
        # Scalloped bottom fringe + torn flap at x=47..50
        if 47 <= x <= 49:
            c.px(x, 21, None)
        elif (x // 2) % 2 == 0:
            c.px(x, 21, mpl[2])

    # --- Stall Interior & Half-Rolled Clear PVC Curtain Window (y=21..28, x=7..57) ---
    c.rect(7, 21, 57, 28, ink[0])
    # Left & center open serving window (x=8..37): warm glowing pojangmacha interior
    for y in range(21, 28):
        for x in range(8, 38):
            d_bulb = math.hypot(x - 23, y - 22)
            if d_bulb < 2.2:
                c.px(x, y, yel[5])  # bare tungsten bulb
            elif d_bulb < 5.5:
                c.px(x, y, cha[7])
            elif d_bulb < 10.5:
                c.px(x, y, aka[5])
            else:
                c.px(x, y, aka[2] if y < 25 else mpl[1])
    # Bulb cord & interior hanging menu/utensil silhouette
    c.px(23, 21, kur[1])
    # Hanging wooden menu tags inside back wall (x=11..17, y=22..25)
    for mx in (11, 14, 17):
        c.rect(mx, 22, mx + 1, 25, cha[6])
        c.px(mx, 23, aka[1])
    # Rolled-up clear vinyl curtain bundle tied along x=8..37, y=21
    c.hline(8, 37, 21, gls[4])
    c.px(15, 21, aka[5])
    c.px(29, 21, aka[5])

    # Right side (x=38..56, y=21..28): closed clear vinyl wind-curtain with warm inner tint & condensation
    c.vline(38, 21, 28, aka[3])  # tarp mullion strap
    for y in range(21, 28):
        for x in range(39, 57):
            # Clear PVC sheet over dim warm interior shelves
            if (x + y == 64) or (x + y == 65) or (x + y == 71):
                c.px(x, y, gls[5])  # diagonal plastic sheen
            elif y == 24:
                c.px(x, y, gls[3])  # welded vinyl seam
            elif x < 46:
                c.px(x, y, aka[4] if y < 25 else gls[2])
            else:
                c.px(x, y, gls[2] if y < 25 else gls[1])
    # Grey duct-tape patch repairing a tear on the clear vinyl window
    c.line(48, 23, 52, 25, stl[4])
    c.line(52, 23, 48, 25, stl[5])

    # Left & right vertical orange tarp corner pillars (x=7..8 and x=56..57)
    for y in range(21, 30):
        c.px(7, y, ink[0])
        c.px(8, y, aka[4])
        c.px(56, y, mpl[3])
        c.px(57, y, ink[0])

    # --- 3/4 Stainless Steel Cooking Counter Deck (y=27..33, x=6..58) ---
    c.rect(6, 27, 58, 33, ink[0])
    c.rect(7, 28, 57, 31, stl[4])
    c.hline(7, 57, 28, stl[6])
    c.hline(7, 57, 32, stl[2])

    # 1) Left Vat (x=9..23, y=27..31): Steaming Odeng (Fishcake) Broth Pot!
    c.rect(9, 27, 23, 31, kur[1])
    c.rect(10, 28, 22, 30, cha[5])  # golden dashi broth
    c.vline(16, 28, 30, stl[3])  # vat divider bar
    c.hline(10, 22, 28, cha[6])
    # Wooden fishcake skewers sticking up out of the vat
    for sx in (11, 13, 15, 18, 20, 21):
        c.px(sx, 27, yel[5])
        c.px(sx, 28, org[4])
        if sx % 2 == 1:
            c.px(sx, 26, cha[7])
    # Rising white pixel steam wisps over the fishcake pot!
    for stx, sty in ((12, 24), (13, 23), (12, 22), (17, 25), (18, 23), (17, 22), (21, 24), (20, 23)):
        c.px(stx, sty, wht[5] if sty % 2 == 0 else gls[6])

    # 2) Center Griddle (x=25..40, y=27..31): Red Spicy Tteokbokki Iron Pan
    c.rect(25, 27, 40, 31, kur[0])
    c.rect(26, 28, 39, 30, mpl[3])
    for tx, ty in ((27, 28), (30, 29), (33, 28), (36, 29), (38, 28)):
        c.px(tx, ty, mpl[5])  # glossy red gochujang bubble
        c.px(tx + 1, ty, crm[5])  # white cylindrical rice cake (떡)
    c.px(32, 30, red[3])
    c.px(35, 28, yel[5])  # boiled egg half

    # 3) Right Prep & Soju/Cup Section (x=42..56, y=26..31)
    # Stack of white paper broth cups
    c.rect(43, 26, 45, 30, wht[4])
    c.hline(43, 45, 26, wht[6])
    # Two green soju bottles on counter
    draw_soju_bottle(c, 48, 30, upright=True)
    draw_soju_bottle(c, 52, 30, upright=True)

    # --- Lower Orange Tarp Cart Skirt & Steel Push-Cart Wheels (y=33..42, x=7..57) ---
    c.rect(7, 33, 57, 42, ink[0])
    for y in range(34, 42):
        for x in range(8, 57):
            fold = ((x - 8) % 7)
            if y == 34:
                col = mpl[2]  # shadow under stainless counter lip
            elif fold == 0:
                col = mpl[1]
            elif fold in (1, 2):
                col = aka[4] if y < 39 else aka[3]
            elif fold in (3, 4):
                col = aka[3] if y < 40 else mpl[3]
            else:
                col = mpl[3] if y < 39 else mpl[2]
            # Mud/alley splatter along bottom hem
            if y == 41 and (x * 7) % 5 < 2:
                col = mpl[1]
            c.px(x, y, col)

    # Heavy steel cart wheels peeking underneath skirt (left x=11..15, right x=49..53)
    for wx in (11, 49):
        c.rect(wx, 40, wx + 4, 44, ink[0])
        c.rect(wx + 1, 41, wx + 3, 43, kur[2])
        c.px(wx + 2, 42, stl[4])  # axle hub

    # --- Foreground Red Plastic Pojangmacha Stools & Tipped Bottle ---
    draw_red_plastic_stool(c, 18, 38, tipped=False)
    draw_red_plastic_stool(c, 39, 39, tipped=True)
    draw_soju_bottle(c, 28, 44, upright=False)

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-fud-drk — 48x32px (3x2, Class A)
# 드럼통 고깃집 원형 숯불 테이블·의자 — Round stainless Korean BBQ drum table
# with recessed grill, tongs, and green bottles.
# ---------------------------------------------------------------------------
def make_fud_drk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    aka = R["aka"]
    mpl = R["maple"]
    org = R["orange"]
    wht = R["white"]
    blu = R["blue"]
    nav = R["navy"]

    # Ground contact shadows for central drum + left/right drum stools
    c.ellipse(23.5, 27.5, 11.5, 3.2, kur[0])
    c.ellipse(7.0, 25.5, 5.5, 2.2, kur[0])
    c.ellipse(40.5, 26.0, 5.5, 2.2, kur[0])

    # --- Left & Right Round Drum-Can Stools (수납형 드럼통 의자) ---
    for sx, sy, is_right in ((2, 13, False), (36, 14, True)):
        # Ribbed painted blue/dark-steel drum body (width 10, y=sy+3..sy+12)
        c.rect(sx, sy + 3, sx + 9, sy + 12, ink[0])
        for y in range(sy + 4, sy + 12):
            rib = y in (sy + 6, sy + 9)
            for dx in range(1, 9):
                if dx in (1, 2):
                    col = nav[3] if not rib else blu[4]
                elif dx in (3, 4, 5):
                    col = nav[2] if not rib else nav[3]
                else:
                    col = nav[1] if not rib else nav[2]
                c.px(sx + dx, y, col)
        c.hline(sx + 1, sx + 8, sy + 12, ink[0])
        # Black padded vinyl round seat cushion lid (3/4 ellipse)
        c.ellipse(sx + 4.5, sy + 2.5, 5.0, 2.5, ink[0])
        c.ellipse(sx + 4.5, sy + 2.2, 4.0, 1.8, kur[2])
        c.hline(sx + 2, sx + 6, sy + 1, kur[4])
        c.px(sx + 3, sy + 1, kur[5])

    # --- Central Ribbed Steel Oil-Drum Table Base (x=15..32, y=14..28) ---
    c.rect(15, 14, 32, 27, ink[0])
    c.ellipse(23.5, 26.8, 8.6, 2.3, ink[0])
    for y in range(15, 28):
        is_rib_hi = y in (19, 23)
        is_rib_lo = y in (20, 24)
        for x in range(16, 32):
            if y == 27 and (x < 18 or x > 29):
                continue
            nx = (x - 16) / 15.0  # 0..1 across cylinder
            if nx < 0.15:
                idx = 2
            elif nx < 0.38:
                idx = 4
            elif nx < 0.58:
                idx = 3
            elif nx < 0.80:
                idx = 2
            else:
                idx = 1
            if is_rib_hi:
                idx = min(6, idx + 1)
            elif is_rib_lo:
                idx = max(0, idx - 1)
            # Shadow directly beneath overhanging stainless tabletop
            if y <= 16:
                idx = max(0, idx - 2)
            c.px(x, y, stl[idx])

    # --- Broad 3/4 Round Polished Stainless Tabletop (cx=23.5, cy=10.0, rx=13.0, ry=7.2) ---
    cx, cy, rx, ry = 23.5, 10.0, 13.0, 7.0
    # Outer dark rim + 2px thick front stainless bevel skirt
    c.ellipse(cx, cy + 1.5, rx, ry, ink[0])
    for y in range(3, 19):
        for x in range(10, 38):
            dx_top = (x - cx) / (rx - 0.8)
            dy_top = (y - cy) / (ry - 0.8)
            in_top = (dx_top * dx_top + dy_top * dy_top) <= 1.0

            dx_lip = (x - cx) / (rx - 0.8)
            dy_lip = (y - (cy + 1.4)) / (ry - 0.8)
            in_lip = (dx_lip * dx_lip + dy_lip * dy_lip) <= 1.0

            if in_top:
                # Brushed diagonal metallic stainless sheen
                sheen = (x * 0.65 + y * 1.1)
                if 16.5 <= sheen <= 20.5:
                    col = ibu[7]
                elif 13.5 <= sheen <= 24.5:
                    col = stl[6]
                elif x < 25 and y < 11:
                    col = stl[5]
                else:
                    col = stl[4]
                c.px(x, y, col)
            elif in_lip and y > cy:
                # Front 2px stainless rim thickness
                col = stl[5] if x < 21 else (stl[3] if x < 28 else stl[2])
                c.px(x, y, col)

    # Clean 1px outer outline around tabletop
    for y in range(2, 19):
        for x in range(9, 39):
            if c.get_alpha(x, y) == 0:
                for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 2 <= y + oy <= 17 and 10 <= x + ox <= 37 and c.get_alpha(x + ox, y + oy) == 255:
                        # Avoid outlining into the drum base below
                        if y <= 14 or (x < 15 or x > 32):
                            c.px(x, y, ink[0])
                        break
    # Front bottom outline of tabletop lip overlapping drum cylinder
    for x in range(14, 34):
        lip_y = int(round(cy + 1.4 + (ry - 0.4) * math.sqrt(max(0.0, 1.0 - ((x - cx) / rx) ** 2))))
        c.px(x, lip_y, ink[0])

    # --- Recessed Center Charcoal BBQ Grill Pit (숯불 석쇠 불판, cx=23.5, cy=9.8) ---
    c.ellipse(23.5, 9.8, 5.8, 3.4, kur[0])
    c.ellipse(23.5, 9.8, 4.8, 2.6, kur[1])
    # Glowing red-orange charcoal embers under wire mesh grate
    for gx in range(19, 29):
        for gy in range(8, 13):
            if ((gx - 23.5) / 4.5) ** 2 + ((gy - 9.8) / 2.3) ** 2 <= 1.0:
                if (gx + gy) % 2 == 0:
                    c.px(gx, gy, stl[4])  # wire mesh crosshatch
                else:
                    c.px(gx, gy, mpl[4] if (gx * gy) % 3 != 0 else aka[6])
    # Sizzling samgyeopsal pork belly strips on the grill
    c.hline(21, 23, 9, org[4])
    c.px(22, 9, org[5])
    c.hline(23, 25, 10, aka[5])
    c.px(24, 10, org[4])

    # Stainless BBQ tongs (집게) resting diagonally across grill rim (x=17..22, y=11..13)
    c.line(17, 13, 21, 11, ibu[6])
    c.line(18, 13, 22, 11, stl[3])
    c.px(17, 13, wht[6])

    # --- Tabletop Props: Two Green Soju Bottles, Ssamjang Dish & Steel Cup ---
    draw_soju_bottle(c, 31, 10, upright=True)
    draw_soju_bottle(c, 28, 8, upright=True)
    # Small white garlic/ssamjang saucer (left side x=14..16, y=8..9)
    c.rect(14, 8, 16, 9, wht[5])
    c.px(15, 8, aka[4])  # dollop of red ssamjang
    # Small stainless water/soju cup
    c.rect(15, 11, 16, 12, stl[6])
    c.px(16, 12, stl[2])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-fud-bun — 48x32px (3x2, Class A)
# 떡볶이 철판·어묵통 분식집 조리대 — Street snack bar stainless counter
# with red tteokbokki pan and skewered broth vat.
# ---------------------------------------------------------------------------
def make_fud_bun() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    wht = R["white"]
    crm = R["cream"]
    wod = R["wood"]

    # Ground contact shadow beneath counter legs & body
    c.ellipse(23.5, 28.2, 22.0, 2.8, kur[0])
    c.rect(4, 27, 43, 29, ink[0])

    # --- Main 3/4 Boxy Stainless Street-Snack Counter (x=3..44, y=5..28) ---
    c.rect(3, 5, 44, 28, ink[0])

    # Short heavy-duty stainless feet at corners (x=4..6, x=41..43, y=26..29)
    for fx in (4, 41):
        c.rect(fx, 26, fx + 2, 29, ink[0])
        c.px(fx + 1, 27, stl[4])
        c.px(fx + 1, 28, stl[2])

    # Front vertical stainless body + classic red acrylic bunsik signboard apron (y=16..27)
    for y in range(16, 27):
        for x in range(4, 44):
            if y == 16:
                c.px(x, y, stl[1])  # under-lip shadow
            elif x in (4, 5, 42, 43) or y == 26:
                # Brushed stainless corner posts & bottom rail
                c.px(x, y, stl[4] if x < 24 else stl[2])
            else:
                # Warm red-orange street-food front panel (x=6..41, y=17..25)
                if y == 17:
                    col = aka[5]
                elif y == 25:
                    col = mpl[1]
                else:
                    col = mpl[3] if (x + y) % 11 != 0 else mpl[2]
                # Weathered grease streak near right bottom
                if x >= 34 and y >= 22 and (x + y) % 2 == 0:
                    col = mpl[2]
                c.px(x, y, col)

    # Bold white pixel Hangul-inspired menu blocks ("떡 · 순 · 튀") on red front apron (y=19..23)
    for bx in (10, 21, 32):
        c.rect(bx, 19, bx + 4, 23, wht[5])
        c.px(bx + 1, 20, mpl[3])
        c.px(bx + 3, 22, mpl[3])
        c.hline(bx, bx + 4, 19, wht[6])
    c.px(17, 21, yel[5])
    c.px(28, 21, yel[5])

    # --- 3/4 Top Stainless Cooking Deck (x=4..43, y=6..15) ---
    c.rect(4, 6, 43, 15, stl[4])
    c.hline(4, 43, 6, stl[6])
    c.hline(4, 43, 15, ibu[6])  # front rolled stainless counter edge
    c.vline(4, 6, 15, stl[5])
    c.vline(43, 6, 15, stl[2])

    # 1) Left Wide Tteokbokki Iron Flat-Pan (떡볶이 철판, x=6..22, y=7..13)
    c.rect(6, 7, 22, 13, kur[1])
    c.hline(6, 22, 7, stl[2])
    c.rect(7, 8, 21, 12, mpl[3])
    # Simmering spicy crimson gochujang sauce, white rice cakes, fishcake triangles & egg
    for rx, ry in ((8, 9), (11, 8), (13, 11), (16, 9), (19, 10), (9, 11)):
        c.px(rx, ry, crm[6])      # glossy rice cake (떡)
        c.px(rx + 1, ry, aka[6])  # sauce-glazed tip
    for sx, sy in ((10, 10), (14, 9), (18, 11), (20, 8)):
        c.px(sx, sy, mpl[5])      # bright red sauce sheen
    c.rect(15, 11, 16, 12, yel[5])  # hard-boiled egg
    c.px(12, 10, red[4])

    # 2) Center Skewered Odeng Broth Vat (어묵통, x=24..33, y=7..13)
    c.rect(24, 7, 33, 13, kur[1])
    c.rect(25, 8, 32, 12, cha[5])
    c.vline(28, 8, 12, stl[3])  # inner broth compartment divider
    c.hline(25, 32, 8, cha[6])
    # Wooden odeng skewers fanning out from broth compartments
    for ox, oy in ((25, 6), (26, 7), (27, 6), (29, 6), (30, 7), (31, 6), (32, 7)):
        c.px(ox, oy, yel[5])
        c.px(ox, oy + 1, org[4])
    # Steam wisps rising above broth vat
    c.px(26, 4, wht[5])
    c.px(27, 3, wht[6])
    c.px(30, 4, wht[5])

    # 3) Right Wire Cooling Tray with Fried Twigim & Sundae (튀김·순대 채반, x=35..42, y=6..13)
    c.rect(35, 7, 42, 13, stl[2])
    for gx in range(36, 42):
        for gy in range(8, 13):
            c.px(gx, gy, stl[5] if (gx + gy) % 2 == 0 else stl[3])
    # Pile of golden tempura (튀김) & dark sundae blood sausage slices
    for tx, ty in ((36, 8), (37, 8), (38, 9), (37, 9), (39, 8), (40, 9)):
        c.px(tx, ty, cha[6] if (tx + ty) % 2 == 0 else yel[4])
    for sx, sy in ((36, 11), (37, 11), (38, 11), (39, 12), (40, 11)):
        c.px(sx, sy, wod[1] if sx % 2 == 0 else wod[2])

    # Front ledge paper-cup stack & soy-sauce brush pot (x=21..24, x=33..35, y=12..14)
    c.rect(22, 12, 23, 14, wht[5])
    c.px(22, 12, wht[6])
    c.rect(33, 12, 34, 14, kur[1])  # dark soy-sauce pot
    c.px(34, 11, cha[6])            # brush handle

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-fud-crate — 32x32px (2x2, Class A)
# 초록 소주병·맥주병 짝 쌓인 플라스틱 박스 — Stacked yellow and blue plastic
# beverage crates full of green glass bottles.
# ---------------------------------------------------------------------------
def make_fud_crate() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    wht = R["white"]
    wod = R["wood"]

    # Ground contact shadow beneath crates + loose bottle
    c.ellipse(15.5, 27.5, 13.8, 3.0, kur[0])
    c.rect(3, 26, 28, 28, ink[0])

    # --- Bottom-Left Blue Plastic Soju Crate (x=2..18, y=15..27) ---
    c.rect(2, 15, 18, 27, ink[0])
    for y in range(16, 27):
        for x in range(3, 18):
            # Molded vertical corner & middle ribs
            if x in (3, 4, 10, 16, 17) or y in (16, 26):
                col = blu[3] if x < 12 else blu[2]
            else:
                col = blu[2] if x < 12 else blu[1]
            c.px(x, y, col)
    # Side oval hand-grip cutout revealing green bottles inside
    c.rect(7, 19, 13, 21, ink[0])
    c.px(8, 20, grn[2])
    c.px(10, 20, grn[3])
    c.px(12, 20, grn[1])

    # --- Top-Left Stacked Yellow Plastic Crate Full of Green Soju Bottles (x=3..19, y=3..16) ---
    c.rect(3, 3, 19, 16, ink[0])
    # 3/4 Open Grid Top Face (y=4..9, x=4..18)
    c.rect(4, 4, 18, 9, kur[1])
    c.hline(4, 18, 4, yel[4])
    c.vline(4, 4, 9, yel[4])
    c.vline(18, 4, 9, cha[5])
    # Plastic divider grid lines
    for gx in (8, 11, 14):
        c.vline(gx, 4, 9, cha[5])
    c.hline(4, 18, 7, cha[5])
    # Packed 4x2 visible green glass soju bottle shoulders & white caps sticking up!
    bottle_slots_top = [(5, 5), (9, 5), (12, 5), (15, 5), (5, 8), (9, 8), (15, 8)]  # (12,8) empty slot!
    for bx, by in bottle_slots_top:
        c.rect(bx, by - 1, bx + 1, by, grn[3])
        c.px(bx, by - 2, wht[6])  # white twist cap protruding 1px above rim
        c.px(bx + 1, by - 1, grn[4])

    # Front vertical molded yellow plastic wall (y=10..15, x=4..18)
    for y in range(10, 16):
        for x in range(4, 18):
            if y == 10:
                col = yel[5]
            elif x in (4, 5, 11, 17):
                col = cha[6] if x < 14 else cha[5]
            else:
                col = cha[5] if y < 14 else cha[4]
            c.px(x, y, col)
    # Slotted handhold in yellow crate showing green glass inside
    c.rect(8, 12, 14, 13, ink[0])
    c.px(9, 12, grn[3])
    c.px(11, 12, grn[4])
    c.px(13, 12, grn[2])

    # --- Front-Right Adjacent Blue Plastic Crate with Mixed Beer & Soju Bottles (x=14..29, y=12..27) ---
    c.rect(14, 12, 29, 27, ink[0])
    # 3/4 Open Grid Top Face (y=13..18, x=15..28)
    c.rect(15, 13, 28, 18, kur[0])
    c.hline(15, 28, 13, blu[5])
    c.vline(15, 13, 18, blu[4])
    c.vline(28, 13, 18, blu[2])
    for gx in (19, 22, 25):
        c.vline(gx, 13, 18, blu[3])
    c.hline(15, 28, 16, blu[3])
    # Mixed brown beer bottles & green soju bottles inside crate
    mixed_slots = [
        (16, 14, True), (20, 14, False), (23, 14, False), (26, 14, True),
        (16, 17, False), (20, 17, True), (26, 17, True),
    ]
    for bx, by, is_soju in mixed_slots:
        if is_soju:
            c.rect(bx, by - 1, bx + 1, by, grn[3])
            c.px(bx, by - 2, wht[5])
            c.px(bx + 1, by - 1, grn[4])
        else:
            # Brown glass 500ml beer bottle with gold crown cap
            c.rect(bx, by - 1, bx + 1, by, wod[3])
            c.px(bx, by - 2, cha[7])
            c.px(bx + 1, by - 1, cha[5])

    # Front vertical molded blue wall (y=19..26, x=15..28)
    for y in range(19, 27):
        for x in range(15, 28):
            if y == 19:
                col = blu[4]
            elif x in (15, 16, 21, 27, 28):
                col = blu[3] if x < 24 else nav[2]
            else:
                col = blu[2] if x < 23 else nav[1]
            c.px(x, y, col)
    # Handhold slot + faded white brewery stencil mark
    c.rect(19, 21, 24, 22, ink[0])
    c.px(20, 21, wod[3])
    c.px(22, 21, grn[3])
    c.hline(18, 20, 24, wht[4])
    c.hline(23, 25, 24, wht[3])

    # --- Loose Rolled Green Soju Bottle on Pavement in Front (x=6..11, y=27..29) ---
    draw_soju_bottle(c, 6, 29, upright=False)

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-fud-menu — 48x32px (3x2, Class A)
# 식당 벽면 세로 나무·아크릴 메뉴판 — Classic weathered Korean diner wall
# menu board with hand-lettered price columns.
# ---------------------------------------------------------------------------
def make_fud_menu() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    crm = R["cream"]
    wht = R["white"]
    yel = R["yellow"]
    mpl = R["maple"]
    red = R["red"]
    blu = R["blue"]
    stl = R["steel"]

    # Ground/wall contact drop shadow below thick wooden menu frame
    c.rect(4, 27, 44, 29, kur[0])
    c.hline(5, 43, 28, ink[0])

    # --- 3/4 Box-Framed Timber Diner Menu Board (x=3..44, y=3..27) ---
    c.rect(3, 3, 44, 27, dwd[0])

    # Visible 3/4 Top Timber Molding Ledge (y=3..5, x=4..43)
    c.hline(4, 43, 3, dwd[0])
    c.hline(4, 43, 4, flw[4])
    c.hline(4, 43, 5, flw[2])
    # Two steel wall-mounting L-brackets at top
    for mx in (11, 36):
        c.rect(mx, 2, mx + 2, 4, ink[0])
        c.px(mx + 1, 3, stl[5])

    # Outer Front Wooden Frame Borders (y=6..26)
    c.rect(4, 6, 43, 26, wod[3])
    c.vline(4, 6, 26, flw[3])
    c.vline(43, 6, 26, wod[1])
    c.hline(4, 43, 26, dwd[2])

    # Recessed Dark Backing Board (x=6..41, y=7..25)
    c.rect(6, 7, 41, 25, dwd[1])
    c.hline(6, 41, 7, dwd[0])

    # Top Center Red Acrylic Header Plaque ("차림표", x=18..29, y=7..9)
    c.rect(18, 7, 29, 9, mpl[3])
    c.hline(18, 29, 7, mpl[4])
    for hx in (20, 23, 26):
        c.px(hx, 8, crm[6])
        c.px(hx + 1, 8, crm[5])

    # --- 7 Hanging Vertical Wooden & White-Acrylic Menu Slats (x=7..40, y=10..24) ---
    # Each slat is 4px wide with 1px dark gap; slat #5 (index 5) hangs crooked by +1px!
    slat_specs = [
        (7, "wood", False, False),
        (12, "acrylic", True, False),
        (17, "wood", False, False),
        (22, "acrylic", False, False),
        (27, "wood", True, False),
        (32, "acrylic", False, True),   # crooked & blood/grease-splattered slat
        (37, "wood", False, False),
    ]
    for sx, kind, taped_price, crooked in slat_specs:
        y0 = 11 if crooked else 10
        y1 = 25 if crooked else 24
        # Hanging nail pin at top of slat
        c.px(sx + 1, y0 - 1, stl[4])
        for y in range(y0, y1 + 1):
            for dx in range(4):
                x = sx + dx
                if kind == "wood":
                    col = ced[5] if dx == 0 else (ced[4] if dx < 3 else ced[3])
                    if (y + sx) % 5 == 0:
                        col = flw[3]  # subtle woodgrain
                else:
                    col = crm[6] if dx == 0 else (crm[5] if dx < 3 else crm[4])
                    if y >= y1 - 2:
                        col = yel[4]  # smoke/nicotine yellowing at bottom
                c.px(x, y, col)

        # Crisp hand-lettered vertical Korean dish name strokes (upper 2/3 of slat)
        for ly in range(y0 + 1, y0 + 9, 2):
            c.px(sx + 1, ly, dwd[0])
            c.px(sx + 2, ly, ink[1] if (ly + sx) % 3 == 0 else dwd[1])
            if (ly + sx) % 4 == 1:
                c.px(sx + 1, ly + 1, dwd[2])

        # Bottom 1/3 Price Column (red digits or taped-over price hike sticker!)
        if taped_price:
            c.rect(sx + 1, y1 - 3, sx + 2, y1 - 1, yel[5])
            c.px(sx + 1, y1 - 2, mpl[4])
            c.px(sx + 2, y1 - 1, mpl[3])
        else:
            c.px(sx + 1, y1 - 3, mpl[4])
            c.px(sx + 2, y1 - 2, mpl[3])
            c.px(sx + 1, y1 - 1, mpl[4])

    # Occult/Zombie crisis detail: diagonal dark crimson splatter across slats 5..6 & "품절" blue tape note
    for bx, by in ((31, 16), (32, 17), (33, 17), (33, 18), (34, 19), (35, 19), (34, 21)):
        c.px(bx, by, red[1] if (bx + by) % 2 == 0 else mpl[2])
    # Small blue-taped yellow notice note on lower-left frame corner (x=5..9, y=21..25)
    c.rect(5, 21, 9, 25, yel[5])
    c.hline(5, 9, 21, blu[4])  # blue masking tape strip
    c.px(6, 23, dwd[1])
    c.px(8, 23, dwd[1])
    c.px(7, 24, mpl[3])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-fud-frid — 48x48px (3x3, Class A)
# 업소용 대형 스테인리스 주방 냉장고 — Double-door brushed stainless commercial
# restaurant fridge with magnetic notes.
# ---------------------------------------------------------------------------
def make_fud_frid() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wod = R["wood"]
    yel = R["yellow"]
    pnk = R["pink"]
    blu = R["blue"]
    red = R["red"]
    grn = R["green"]
    wht = R["white"]
    mpl = R["maple"]
    sol = R["soil"]

    # Ground contact shadow around four commercial leveling legs
    c.ellipse(23.5, 44.5, 19.5, 2.8, kur[0])
    c.rect(7, 43, 40, 45, ink[0])

    # Four heavy stainless steel legs (y=41..45)
    for lx in (8, 37):
        c.rect(lx, 41, lx + 2, 45, ink[0])
        c.vline(lx + 1, 41, 44, stl[4])
        c.px(lx + 1, 44, stl[2])

    # --- Main 3/4 Tall Commercial 4-Door Stainless Cabinet (x=6..41, y=2..42) ---
    c.rect(6, 2, 41, 42, ink[0])

    # 1) Visible 3/4 Top Plane + Compressor Housing & Cluttered Kitchen Box (y=3..9)
    c.rect(7, 3, 40, 9, stl[4])
    c.hline(7, 40, 3, stl[5])
    c.hline(7, 40, 9, ibu[6])  # front upper bevel highlight
    # Top-mounted compressor louver box (x=9..27, y=2..7)
    c.rect(9, 2, 27, 7, ink[0])
    c.rect(10, 3, 26, 4, stl[5])
    c.rect(10, 5, 26, 6, stl[3])
    for vx in range(12, 25, 3):
        c.px(vx, 5, kur[0])
        c.px(vx + 1, 5, kur[1])
    # Cardboard supply carton stored on top-right of fridge (x=29..38, y=2..7)
    c.rect(29, 2, 38, 7, ink[0])
    c.rect(30, 3, 37, 4, cha[6])  # box top
    c.hline(30, 37, 3, cha[7])
    c.vline(33, 3, 4, yel[4])     # packing tape seam
    c.rect(30, 5, 37, 6, cha[4])  # box front face

    # 2) Upper Control & Louver Fascia Panel (y=10..13, x=7..40)
    c.rect(7, 10, 40, 13, stl[3])
    c.hline(7, 40, 10, stl[5])
    c.hline(7, 40, 13, kur[1])
    # Vent louver slots on left half of fascia (x=9..21)
    for lx in range(9, 21, 3):
        c.hline(lx, lx + 1, 11, kur[0])
        c.hline(lx, lx + 1, 12, stl[1])
    # Digital temperature controller display bezel (x=24..30, y=11..12)
    c.rect(24, 11, 30, 12, kur[0])
    c.px(25, 11, grn[4])  # glowing "-02" green LED digits
    c.px(26, 11, grn[5])
    c.px(28, 11, red[4])  # compressor warning indicator
    # Blue commercial brand badge on right (x=34..38, y=11)
    c.hline(34, 38, 11, blu[3])
    c.px(35, 11, wht[5])

    # 3) 2x2 Split Brushed-Stainless Doors (y=14..41, x=7..40)
    # Door quadrants: TL(8..22, 15..26), TR(25..39, 15..26), BL(8..22, 29..40), BR(25..39, 29..40)
    c.rect(7, 14, 40, 41, stl[2])  # outer frame & mullion bars
    # Dark rubber gasket seams around each of the 4 doors
    for dx0, dx1 in ((8, 22), (25, 39)):
        for dy0, dy1 in ((15, 26), (29, 40)):
            c.frame(dx0 - 1, dy0 - 1, dx1 + 1, dy1 + 1, kur[1])
            for y in range(dy0, dy1 + 1):
                for x in range(dx0, dx1 + 1):
                    # Crisp diagonal brushed-stainless metallic sheen
                    diag = (x * 0.8 + y * 0.7)
                    if 24.0 <= diag <= 27.5 or 39.0 <= diag <= 42.0:
                        col = ibu[7]
                    elif 20.5 <= diag <= 31.0 or 36.0 <= diag <= 45.5:
                        col = stl[5]
                    elif x == dx0 or y == dy0:
                        col = stl[6]
                    elif x == dx1 or y == dy1:
                        col = stl[3]
                    else:
                        col = stl[4]
                    c.px(x, y, col)

    # Center horizontal & vertical stainless mullion highlights
    c.hline(7, 40, 27, stl[4])
    c.vline(23, 14, 41, stl[4])
    c.vline(24, 14, 41, stl[3])

    # Recessed vertical pocket door handles near center mullion
    for hy0, hy1 in ((19, 24), (31, 36)):
        # Left door handle (x=20..21)
        c.rect(20, hy0, 21, hy1, kur[0])
        c.vline(21, hy0, hy1, stl[2])
        c.vline(19, hy0, hy1, ibu[6])
        # Right door handle (x=26..27)
        c.rect(26, hy0, 27, hy1, kur[0])
        c.vline(27, hy0, hy1, stl[2])
        c.vline(25, hy0, hy1, ibu[6])

    # --- Magnetic Notes, Inventory Checklist & Grime/Rust Patina ---
    # White inventory clipboard sheet on top-left door (x=10..15, y=17..22)
    c.rect(10, 17, 15, 22, wht[5])
    c.hline(10, 15, 17, wht[6])
    c.px(12, 17, red[3])  # red button magnet
    for ly in (19, 21):
        c.hline(11, 14, ly, stl[3])

    # Yellow sticky memo on top-right door (x=29..32, y=17..20)
    c.rect(29, 17, 32, 20, yel[5])
    c.px(30, 17, blu[3])  # blue magnet
    c.hline(30, 31, 19, wod[2])

    # Pink delivery/phone note tilted below it (x=33..36, y=21..24)
    c.rect(33, 21, 36, 24, pnk[4])
    c.px(34, 21, grn[3])  # green magnet
    c.hline(34, 35, 23, red[2])

    # Subtle dark rust/blood smudge near bottom-right door seal (x=26..30, y=38..40)
    c.px(27, 39, mpl[2])
    c.px(28, 39, sol[1])
    c.px(28, 40, mpl[1])
    c.px(29, 40, sol[2])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-fud-hood — 32x48px (2x3, Class A)
# 고깃집 천장 자바라 연기 흡입 환기통 — Hanging accordion-flex metallic
# Korean BBQ exhaust duct pipe.
# ---------------------------------------------------------------------------
def make_fud_hood() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wht = R["white"]
    sol = R["soil"]

    # Ground contact / projection shadow directly beneath hanging hood bell
    c.ellipse(15.5, 45.0, 7.2, 1.8, kur[0])
    c.hline(11, 20, 45, ink[0])

    # --- 1) Ceiling Mounting Flange & Rigid Galvanized Upper Duct Collar (y=1..10) ---
    c.ellipse(15.5, 4.0, 7.2, 2.8, ink[0])
    c.ellipse(15.5, 3.8, 6.2, 2.0, stl[3])
    c.hline(11, 19, 3, stl[5])
    # Ceiling anchor bolts
    for bx in (11, 15, 20):
        c.px(bx, 4, kur[1])
        c.px(bx, 3, wht[5])

    # Upper rigid galvanized sleeve (x=12..19, y=5..10)
    c.rect(12, 5, 19, 10, ink[0])
    for y in range(5, 11):
        c.px(13, y, stl[4])
        c.px(14, y, stl[6])
        c.px(15, y, stl[5])
        c.px(16, y, stl[3])
        c.px(17, y, stl[2])
        c.px(18, y, stl[1])
    # Upper hose clamp band at y=10
    c.hline(11, 20, 10, kur[1])
    c.hline(12, 18, 10, ibu[6])

    # --- 2) Flexible Corrugated Accordion Bellows Pipe (자바라 주름관, y=11..28) ---
    for y in range(11, 29):
        # Slight natural S-sway (shifts +1px around y=18..23)
        sway = 1 if 17 <= y <= 23 else 0
        ring_phase = (y - 11) % 3  # 0: flared ridge highlight, 1: outer crest, 2: pinched dark valley
        x0 = (10 if ring_phase in (0, 1) else 11) + sway
        x1 = (20 if ring_phase in (0, 1) else 19) + sway
        c.px(x0, y, ink[0])
        c.px(x1, y, ink[0])
        # Lower pleats accumulate warm golden-brown BBQ smoke grease patina!
        greasy = y >= 22
        for x in range(x0 + 1, x1):
            nx = (x - (x0 + 1)) / max(1.0, (x1 - x0 - 2))
            if ring_phase == 0:
                if nx < 0.35:
                    col = wht[5] if not greasy else cha[7]
                elif nx < 0.7:
                    col = ibu[6] if not greasy else cha[6]
                else:
                    col = stl[3] if not greasy else cha[4]
            elif ring_phase == 1:
                if nx < 0.25:
                    col = stl[4] if not greasy else cha[5]
                elif nx < 0.65:
                    col = stl[5] if not greasy else cha[6]
                else:
                    col = stl[2] if not greasy else cha[3]
            else:
                col = kur[1] if nx >= 0.5 else (stl[1] if not greasy else cha[2])
            c.px(x, y, col)

    # --- 3) Lower Telescopic Copper/Brushed-Metal Draw Tube & Damper Knob (y=29..35) ---
    c.rect(12, 29, 19, 35, ink[0])
    for y in range(29, 35):
        c.px(13, y, cha[5])
        c.px(14, y, cha[7])
        c.px(15, y, cha[6])
        c.px(16, y, cha[4])
        c.px(17, y, cha[3])
        c.px(18, y, sol[1])
    # Side airflow damper key & hanging grease-collector wire clip (x=20..22, y=31..33)
    c.rect(20, 31, 22, 33, ink[0])
    c.px(21, 32, kur[3])
    c.px(20, 32, stl[5])

    # --- 4) Flared Conical BBQ Smoke Intake Hood Funnel (흡입구 갓, y=35..42, x=6..25) ---
    for y in range(35, 40):
        spread = (y - 34) * 1.4
        x_l = int(round(12 - spread))
        x_r = int(round(19 + spread))
        c.hline(x_l - 1, x_r + 1, y, ink[0])
        for x in range(x_l, x_r + 1):
            nx = (x - x_l) / max(1.0, x_r - x_l)
            if nx < 0.22:
                col = cha[5]
            elif nx < 0.45:
                col = cha[7] if y < 39 else wht[5]
            elif nx < 0.72:
                col = cha[4] if y < 39 else stl[4]
            else:
                col = cha[2]
            c.px(x, y, col)

    # 3/4 Open Bottom Mouth Rim + Dark Soot-Coated Underside Cavity (y=39..42, x=6..25)
    c.ellipse(15.5, 40.2, 9.8, 2.4, ink[0])
    c.ellipse(15.5, 40.0, 8.8, 1.7, stl[4])
    c.ellipse(15.5, 40.3, 7.6, 1.2, kur[0])  # dark smoky intake opening
    c.hline(9, 16, 39, ibu[7])  # crisp front-left rolled metallic rim highlight
    # Pull-down grab handle loop attached to front-right rim (x=21..24, y=41..43)
    c.rect(21, 41, 23, 43, ink[0])
    c.px(22, 42, stl[5])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-fud-tab — 48x32px (3x2, Class A)
# 호프집 원목 4인 테이블·생맥주잔 — Scuffed dark pub table with overturned
# beer mugs, peanut bowl, and stools.
# ---------------------------------------------------------------------------
def make_fud_tab() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    brk = R["brick"]
    cha = R["cha"]
    yel = R["yellow"]
    gls = R["glass"]
    wht = R["white"]
    red = R["red"]

    # Ground contact shadow beneath 4-person table & four pub stools
    c.ellipse(23.5, 26.8, 16.5, 3.2, kur[0])
    c.ellipse(6.0, 25.8, 4.8, 2.0, kur[0])
    c.ellipse(41.5, 27.0, 5.2, 2.2, kur[0])

    # --- Two Back Stools Peeking Behind Table (x=13..19 and x=28..34, y=3..8) ---
    for bsx in (13, 28):
        c.rect(bsx, 3, bsx + 6, 8, dwd[0])
        c.rect(bsx + 1, 4, bsx + 5, 6, brk[3])  # burgundy vinyl pub cushion
        c.hline(bsx + 1, bsx + 4, 4, brk[4])

    # --- Left Upright Wooden Hof Stool (x=2..9, y=15..26) ---
    c.rect(2, 18, 3, 26, dwd[0])
    c.rect(8, 18, 9, 26, dwd[0])
    c.vline(3, 19, 25, wod[2])
    c.vline(8, 19, 25, dwd[2])
    c.hline(3, 8, 22, dwd[2])  # stretcher rung
    c.rect(2, 15, 9, 18, dwd[0])
    c.rect(3, 15, 8, 17, brk[3])
    c.hline(3, 7, 15, brk[4])

    # --- Right Tipped/Askew Wooden Pub Stool (x=37..45, y=17..28) ---
    c.rect(37, 18, 40, 27, dwd[0])  # sideways burgundy cushion top facing left
    c.vline(38, 19, 26, brk[3])
    c.vline(39, 19, 26, brk[2])
    for ly in (19, 22, 26):
        c.hline(40, 45, ly, dwd[0])
        c.hline(41, 44, ly, wod[3] if ly < 26 else dwd[2])
    c.vline(43, 19, 26, dwd[2])

    # --- Main Rectangular 4-Person Scuffed Walnut Hof Table (x=9..38, y=7..27) ---
    # Four dark-wood legs (front legs y=17..27, inner back legs y=17..23)
    for lx in (10, 35):
        c.rect(lx, 17, lx + 2, 27, dwd[0])
        c.vline(lx + 1, 18, 26, wod[2] if lx == 10 else dwd[2])
    for blx in (14, 31):
        c.rect(blx, 17, blx + 2, 23, dwd[0])
        c.vline(blx + 1, 18, 22, dwd[1])

    # Front & side wooden apron skirt (x=10..37, y=16..18)
    c.rect(10, 16, 37, 18, dwd[0])
    c.hline(11, 36, 17, dwd[2])

    # Broad 3/4 Plank Tabletop (x=9..38, y=7..16)
    c.rect(9, 7, 38, 16, dwd[0])
    for y in range(8, 15):
        plank_seam = y in (10, 13)
        for x in range(10, 38):
            if plank_seam:
                col = dwd[1]
            elif x == 10 or y == 8:
                col = flw[3]  # top-left bevel highlight
            else:
                col = wod[3] if (x + y * 3) % 7 != 0 else flw[2]
            # Pale scuffed varnish scratch marks
            if (y == 9 and 18 <= x <= 21) or (y == 12 and 31 <= x <= 34):
                col = ced[4]
            c.px(x, y, col)
    # Front 1px thick tabletop edge bevel at y=15
    c.hline(10, 37, 15, wod[2])

    # --- Tabletop Props: Upright 500cc Draft Beer Mug, Overturned Mug + Spill, Peanut Bowl ---
    # 1) Upright frosty 500cc glass beer mug (생맥주잔, x=13..16, y=6..11)
    c.rect(13, 6, 15, 11, ink[0])
    c.hline(13, 15, 6, wht[6])     # creamy white foam head
    c.hline(13, 15, 7, wht[5])
    c.rect(13, 8, 15, 10, cha[6])  # golden draft lager
    c.vline(13, 8, 10, cha[7])
    c.px(16, 8, gls[5])            # glass mug C-handle
    c.px(16, 9, gls[4])

    # 2) Overturned glass beer mug (x=21..25, y=10..12) + golden beer puddle dripping off front edge!
    c.rect(21, 10, 25, 12, gls[4])
    c.hline(21, 25, 10, gls[6])
    c.hline(21, 25, 12, gls[2])
    c.px(22, 9, gls[5])  # handle on top of fallen mug
    # Spilled golden beer puddle across planks (x=25..30, y=11..15) + drip at y=16..18
    for px_s, py_s in (
        (26, 11), (27, 11), (25, 12), (26, 12), (27, 12), (28, 12),
        (26, 13), (27, 13), (28, 13), (29, 13), (27, 14), (28, 14), (28, 15),
    ):
        c.px(px_s, py_s, cha[6] if (px_s + py_s) % 2 == 0 else yel[4])
    c.px(26, 11, wht[5])  # foam fleck
    c.vline(28, 16, 18, cha[5])  # beer dripping off front apron

    # 3) Red melamine snack bowl of roasted peanuts (기본 땅콩 안주, x=31..35, y=8..10)
    c.rect(31, 8, 35, 10, ink[0])
    c.hline(32, 34, 10, red[2])
    c.px(32, 8, cha[7])
    c.px(33, 8, yel[5])
    c.px(34, 8, cha[6])
    c.hline(32, 34, 9, red[3])

    # Crumpled white paper napkin near front-left corner (x=17..19, y=13..14)
    c.px(17, 13, wht[5])
    c.px(18, 13, wht[6])
    c.px(18, 14, wht[3])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-fud-sign — 32x48px (2x3, Class A)
# 풍선 에어간판·입간판 쓰러진 잔해 — Weathered lighted Korean street A-frame
# signboard flickering dimly.
# ---------------------------------------------------------------------------
def make_fud_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    con = R["concrete"]

    # Ground contact shadow beneath toppled blower base, deflated air-tube & A-frame signboard
    c.ellipse(15.5, 43.5, 13.5, 3.2, kur[0])
    c.rect(4, 41, 27, 45, ink[0])

    # --- 1) Slumped/Deflated Korean Yellow-Orange Air-Balloon Sign & Round Blower Base (left/back) ---
    # Heavy round steel/black electric blower drum base (x=3..14, y=33..44)
    c.rect(3, 34, 14, 43, ink[0])
    c.ellipse(8.5, 34.5, 5.5, 2.2, ink[0])
    c.ellipse(8.5, 34.5, 4.5, 1.5, kur[3])
    for y in range(36, 43):
        rib = y in (38, 41)
        for x in range(4, 14):
            if x < 7:
                col = stl[3] if not rib else stl[4]
            elif x < 11:
                col = kur[2] if not rib else stl[2]
            else:
                col = kur[1]
            c.px(x, y, col)
    # Deflated crumpled yellow-orange nylon air-banner fabric slumped across base (x=3..14, y=18..35)
    for y in range(18, 35):
        fold_shift = int(round(1.5 * math.sin(y * 0.6)))
        x0 = max(2, 4 + fold_shift)
        x1 = min(15, 12 + fold_shift)
        c.hline(x0 - 1, x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            crease = (y % 4 == 0)
            if crease:
                col = aka[3]
            elif x < x0 + 3:
                col = cha[7] if y < 27 else aka[6]
            else:
                col = aka[5] if y < 28 else mpl[4]
            c.px(x, y, col)
        # Bold red/dark Korean sign strokes printed on collapsed nylon fabric
        if y in (21, 22, 25, 26, 30):
            c.px(x0 + 2, y, mpl[2])
            c.px(x0 + 4, y, kur[0])

    # --- 2) Weathered Lighted Korean Street A-Frame Signboard (입간판, x=10..28, y=5..43) ---
    # Back support leg of A-frame peeking behind left/right (x=9..12, y=16..39)
    c.line(12, 10, 8, 40, ink[0])
    c.line(13, 10, 9, 40, stl[2])

    # Bent steel caster feet at bottom of A-frame (x=11..14 and x=24..27, y=40..45)
    for fx in (12, 25):
        c.rect(fx, 40, fx + 2, 45, ink[0])
        c.px(fx + 1, 41, stl[4])
        c.px(fx + 1, 44, kur[3])

    # Tilted/weathered 3/4 rectangular brushed-aluminum light-box body (x=11..28, y=5..40)
    c.rect(11, 5, 28, 40, ink[0])
    # Top 3/4 thickness bevel of light-box (y=5..7)
    c.hline(12, 27, 6, ibu[6])
    c.hline(12, 27, 7, stl[4])
    # Left 3/4 side depth edge of light-box (x=12..13) & front aluminum frame border (x=14..27)
    c.vline(12, 6, 39, stl[5])
    c.vline(13, 7, 39, stl[3])
    c.frame(14, 8, 27, 39, stl[3])
    c.vline(14, 8, 39, ibu[6])

    # Inner Acrylic Backlit Panel (x=15..26, y=9..38) — half flickering dimly, bottom half cracked & dead!
    for y in range(9, 39):
        for x in range(15, 27):
            if 9 <= y <= 13:
                # Top red/blue Korean hof/pocha header banner ("생맥주 · 포차")
                col = red[3] if x < 23 else blu[3]
                if y == 10 and x < 21:
                    col = red[4]
            elif 14 <= y <= 25:
                # Upper half: dimly flickering fluorescent tube glow behind dirty milky acrylic
                d_tube = abs(x - 20.0) + abs(y - 19.5) * 0.55
                if d_tube < 3.2:
                    col = wht[6] if (x + y) % 2 == 0 else yel[5]
                elif d_tube < 6.0:
                    col = gls[6] if y % 2 == 0 else cwh[4]
                else:
                    col = cwh[2]
            else:
                # Lower half (y=26..38): burnt-out dead fluorescent zone with grime
                col = con[2] if (x + y) % 5 != 0 else con[1]
                if x >= 23 or y >= 35:
                    col = con[1]
            c.px(x, y, col)

    # White pixel lettering on header + vertical red/dark menu lettering inside backlit panel
    for hx in (16, 19, 24):
        c.rect(hx, 10, hx + 1, 12, wht[6])
    for ly in (16, 19, 22):
        c.hline(17, 21, ly, mpl[3])
        c.hline(23, 24, ly, blu[2])
    for ly in (29, 32, 35):
        c.hline(17, 22, ly, kur[2])  # dim unlit text in dead lower half

    # Jagged diagonal smash crack across the acrylic face (from impact!)
    c.line(15, 23, 25, 31, ink[0])
    c.line(21, 27, 26, 25, ink[0])
    c.line(16, 23, 24, 30, wht[5])  # sharp acrylic crack edge glint
    # Small shattered acrylic triangle hole revealing dark interior wiring at (22..24, 28..30)
    c.rect(22, 28, 24, 30, kur[0])
    c.px(23, 29, red[3])  # exposed red wire

    # Tangled black power cord snaking along ground in front (x=14..24, y=42..45)
    for cx_p, cy_p in ((14, 42), (15, 43), (16, 44), (17, 44), (18, 43), (19, 43), (20, 44), (21, 45), (22, 45)):
        c.px(cx_p, cy_p, kur[1])
    c.px(23, 45, stl[5])  # unplugged 2-prong metal plug tip!

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-fud-spill — 32x32px (2x2, Class C, decal)
# 식당 바닥 쏟아진 국물·깨진 접시(바닥) — Walkable scuffed linoleum diner
# floor with spilled soup stain and porcelain shards.
# ---------------------------------------------------------------------------
def make_fud_spill() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    sol = R["soil"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    grn = R["green"]
    stl = R["steel"]

    # Class C walkable floor decal: flat scuffed Korean diner wood-pattern linoleum (장판)
    # with irregular worn/peeled transparent outer margin (zero raised 3D extrusion or drop shadow).
    for y in range(1, 31):
        for x in range(1, 31):
            # Organic frayed linoleum patch boundary (transparent outer corners & jagged edge)
            dx = (x - 15.5) / 14.8
            dy = (y - 15.5) / 14.8
            edge_jitter = 0.08 * math.sin(x * 0.9 + y * 0.5) + 0.06 * math.cos(x * 0.4 - y * 1.1)
            r_norm = max(abs(dx), abs(dy)) * 0.72 + math.hypot(dx, dy) * 0.34 + edge_jitter
            if r_norm > 0.98:
                continue
            if r_norm > 0.92:
                c.px(x, y, sol[1])  # flat worn linoleum seam edge
                continue

            # Classic yellowish-ochre Korean diner linoleum (노란 장판) with 8px faux-parquet tile grid & boot scuffs
            grid_seam = (x % 8 == 0) or (y % 8 == 0)
            tile_alt = ((x // 8) + (y // 8)) % 2 == 0
            scuff = ((x * 13 + y * 7) % 19 == 0) or (y == x - 4 and 10 <= x <= 18)
            if grid_seam:
                col = sol[2]
            elif scuff:
                col = sol[1] if (x + y) % 2 == 0 else flw[1]
            elif tile_alt:
                col = cha[6] if (y % 3 != 0) else yel[3]
            else:
                col = yel[3] if (x % 3 != 0) else ced[4]
            c.px(x, y, col)

    # --- Spilled Spicy Red Korean Broth Puddle (쏟아진 김치찌개·떡볶이 국물, flat glossy stain) ---
    # Multi-lobed organic liquid puddle across center (x=6..25, y=8..24)
    lobes = [
        (14.5, 15.5, 6.8, 4.8),
        (19.5, 17.5, 4.8, 3.6),
        (10.0, 13.5, 3.6, 2.8),
        (23.5, 14.0, 2.2, 1.6),  # splash droplet lobe
        (8.0, 20.5, 2.0, 1.5),   # secondary splash droplet
    ]
    for y in range(6, 26):
        for x in range(5, 27):
            # Evaluate liquid field strength
            field = 0.0
            for lx, ly, rx, ry in lobes:
                d2 = ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2
                if d2 < 1.35:
                    field = max(field, 1.35 - d2)
            if field <= 0.35:
                continue
            if field < 0.52:
                # Thin dried dark-orange oily chili rim on linoleum
                c.px(x, y, mpl[2] if (x + y) % 2 == 0 else aka[3])
            elif field < 0.88:
                c.px(x, y, mpl[3] if (x * 3 + y) % 4 != 0 else red[2])
            else:
                c.px(x, y, mpl[4])

    # Wet specular broth highlights & floating chopped green scallion flecks (파 건더기)
    for hx, hy in ((12, 13), (13, 13), (18, 16), (19, 16)):
        c.px(hx, hy, aka[6])
    for gx, gy in ((15, 15), (17, 18), (11, 15)):
        c.px(gx, gy, grn[3])
    # Tiny stray chili droplets
    c.px(25, 11, mpl[3])
    c.px(6, 17, mpl[3])
    c.px(16, 23, mpl[2])

    # --- Shattered White & Blue-Rimmed Porcelain Dish Shards (깨진 사기그릇 조각) ---
    # Larger crescent bowl rim half lying near top-left of puddle (x=8..13, y=8..12)
    bowl_half = [
        (9, 8, wht[6]), (10, 8, wht[6]), (11, 8, blu[3]), (12, 9, wht[5]),
        (8, 9, blu[3]), (9, 9, wht[5]), (10, 9, crm[4]), (11, 9, wht[5]),
        (8, 10, wht[6]), (9, 10, crm[3]), (12, 10, blu[3]),
        (9, 11, ink[1]), (10, 11, ink[1]), (11, 11, sol[1]),
    ]
    for px_b, py_b, col_b in bowl_half:
        c.px(px_b, py_b, col_b)

    # Sharp triangular porcelain shards scattered in & around the soup stain
    shards = [
        [(20, 11, wht[6]), (21, 11, blu[3]), (20, 12, crm[4]), (21, 12, ink[1])],
        [(21, 19, wht[6]), (22, 19, wht[5]), (23, 20, blu[3]), (22, 20, crm[4]), (21, 20, ink[1])],
        [(13, 19, wht[6]), (14, 19, crm[5]), (14, 20, mpl[3])],
        [(16, 13, wht[6]), (17, 13, crm[4])],
        [(24, 17, wht[5]), (25, 17, crm[3])],
        [(10, 22, wht[6]), (11, 22, blu[4]), (10, 23, crm[3])],
    ]
    for sh in shards:
        for sx, sy, scol in sh:
            c.px(sx, sy, scol)

    # Dropped Korean flat stainless steel spoon (수저) lying diagonally near bottom-right (x=17..23, y=22..25)
    c.line(18, 23, 23, 25, stl[5])
    c.line(18, 24, 22, 25, stl[2])
    c.rect(16, 22, 17, 23, stl[6])  # oval spoon bowl
    c.px(16, 23, stl[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-fud-poja", 4, 3, "Class A", make_fud_poja),
    ("oz-w01-fud-drk", 3, 2, "Class A", make_fud_drk),
    ("oz-w01-fud-bun", 3, 2, "Class A", make_fud_bun),
    ("oz-w01-fud-crate", 2, 2, "Class A", make_fud_crate),
    ("oz-w01-fud-menu", 3, 2, "Class A", make_fud_menu),
    ("oz-w01-fud-frid", 3, 3, "Class A", make_fud_frid),
    ("oz-w01-fud-hood", 2, 3, "Class A", make_fud_hood),
    ("oz-w01-fud-tab", 3, 2, "Class A", make_fud_tab),
    ("oz-w01-fud-sign", 2, 3, "Class A", make_fud_sign),
    ("oz-w01-fud-spill", 2, 2, "Class C (decal)", make_fud_spill),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b05 Pojangmacha, Bunsik, BBQ & Hof (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(64, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 58, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
