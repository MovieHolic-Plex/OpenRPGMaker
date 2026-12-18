#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Wizarding World W02 batch w02_b06.

Slug: w02_diagon_hogsmeade_shops / Batch: w02_b06
Title: 마법 주점·여관 바카운터·오크통·식탁 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def get_a(self, x: int, y: int) -> int:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_butterbeer_mug(c: Canvas, x: int, y: int, handle_right: bool = True) -> None:
    """Draw a crisp 4x6 frosted glass butterbeer mug with pillowy cream foam at (x, y)."""
    whi = R["white"]
    cre = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    cha = R["cha"]

    # Overflowing white butterscotch foam head (y..y+1)
    c.hline(x, x + 2, y, whi[6])
    c.px(x + 3, y + 1, cre[5])
    c.hline(x, x + 2, y + 1, cre[6])
    c.px(x, y + 1, whi[6])

    # Frosted amber glass mug body (y+2..y+4)
    c.rect(x, y + 2, x + 3, y + 4, yel[4])
    c.vline(x, y + 2, y + 4, gls[6])      # frosted left glass highlight
    c.vline(x + 1, y + 2, y + 4, yel[5])  # golden effervescent core
    c.vline(x + 3, y + 2, y + 4, org[3])  # amber shaded right side
    c.hline(x, x + 3, y + 5, cha[2])      # heavy glass base

    # Glass mug side handle
    hx = x + 4 if handle_right else x - 1
    c.px(hx, y + 2, gls[5])
    c.px(hx, y + 3, gls[4])
    c.px(hx, y + 4, cha[3])


def draw_glow_bottle(
    c: Canvas,
    x: int,
    y: int,
    ramp: list[tuple[int, int, int, int]],
    tall: bool = True,
) -> None:
    """Draw a 3px-wide glowing tavern bottle with cork and glass glint."""
    ced = R["cedar"]
    whi = R["white"]
    hi = min(len(ramp) - 1, 5)
    mid = min(len(ramp) - 1, 4)
    lo = min(len(ramp) - 1, 2)
    dk = ramp[0]

    if tall:
        # Cork + narrow neck (y..y+2) + glowing body (y+3..y+6)
        c.px(x + 1, y, ced[5])
        c.px(x + 1, y + 1, ramp[mid])
        c.rect(x, y + 2, x + 2, y + 5, ramp[mid])
        c.vline(x, y + 2, y + 5, ramp[hi])
        c.px(x, y + 2, whi[6])
        c.vline(x + 2, y + 2, y + 5, ramp[lo])
        c.hline(x, x + 2, y + 6, dk)
    else:
        # Squat flask (6px tall: y..y+5)
        c.px(x + 1, y, ced[5])
        c.rect(x, y + 1, x + 2, y + 4, ramp[mid])
        c.vline(x, y + 1, y + 4, ramp[hi])
        c.px(x, y + 1, whi[6])
        c.vline(x + 2, y + 1, y + 4, ramp[lo])
        c.hline(x, x + 2, y + 5, dk)


# ---------------------------------------------------------------------------
# 1. wz-w02-pub-bar-cnt (4x2 = 64x32, Class A)
# Warm dark-oak tavern bar counter fitted with brass butterbeer taps and
# frosted mugs.
# ---------------------------------------------------------------------------
def make_pub_bar_cnt() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    cwh = R["coolwhite"]
    aka = R["aka"]
    stl = R["steel"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.rect(4, 29, 62, 30, asp[0])
    c.hline(6, 61, 31, asp[1])

    # Main lower oak cabinet mass (x=3..60, y=16..29) + wider plinth base
    c.rect(3, 16, 60, 28, dkw[0])
    c.rect(2, 26, 61, 29, dkw[0])
    c.hline(3, 60, 28, dkw[2])

    # Overhanging 3/4 Polished Dark-Oak Bar Countertop (x=1..62, y=7..16 -> 9px top plane!)
    c.rect(1, 7, 62, 16, dkw[0])
    c.hline(2, 61, 7, dkw[2])          # rear back-rail lip
    c.rect(2, 8, 61, 14, flw[3])       # rich warm varnished oak top plane
    c.hline(2, 61, 8, ced[5])          # sunlit rear top edge
    c.hline(2, 61, 10, flw[2])         # subtle plank seam 1
    c.hline(2, 61, 12, flw[2])         # subtle plank seam 2
    # Warm polished wood sheen streaks across bar top
    for sx, sy in [(5, 9), (14, 9), (18, 11), (40, 9), (47, 11), (57, 9)]:
        c.hline(sx, sx + 3, sy, ced[5])
    # Sculpted rounded bullnose customer rail along front lip (y=14..15)
    c.hline(2, 61, 14, ced[6])         # bright top-left specular wood highlight
    c.hline(2, 61, 15, wod[4])         # lower curve of bullnose
    c.hline(2, 61, 16, dkw[0])         # 1px deep overhang shadow onto front panels

    # Recessed brass & steel drip tray centered under taps (x=21..38, y=10..13)
    c.rect(21, 10, 38, 13, kur[1])
    c.rect(22, 11, 37, 12, stl[3])
    c.hline(22, 37, 10, yel[3])        # brass rim bezel
    for gx in range(23, 37, 2):
        c.px(gx, 11, kur[0])
        c.px(gx, 12, stl[5])

    # --- Ornate Triple Brass Butterbeer Draft Tap Tower (x=23..36, y=1..10) ---
    # Brass mounting plinth & horizontal manifold bridge
    c.rect(24, 8, 35, 10, cha[1])
    c.hline(25, 34, 9, yel[4])
    c.rect(25, 6, 26, 9, yel[3])       # left brass riser column
    c.rect(33, 6, 34, 9, org[3])       # right brass riser column
    c.rect(24, 5, 35, 7, org[3])       # brass cross-pipe manifold
    c.hline(24, 35, 5, yel[5])         # bright brass top sheen

    # 3 Distinct Draft Pull Handles (breaking upper silhouette cleanly at y=1..4!)
    # Tap 1 (Left x=25): Dark turned oak handle with brass ferrule
    c.vline(25, 1, 4, wod[4])
    c.px(25, 1, yel[5])
    c.px(26, 2, dkw[1])
    # Tap 2 (Center x=29..30): Tall ivory-cream porcelain Butterbeer master pull
    c.rect(29, 1, 30, 4, cre[6])
    c.px(30, 2, cre[4])
    c.px(30, 3, cre[4])
    c.hline(29, 30, 0, yel[4])         # tiny golden finial tip at y=0
    # Tap 3 (Right x=34): Crimson enamel Firewhisky/Red-Currant Rum tap handle
    c.vline(34, 1, 4, aka[5])
    c.px(34, 1, yel[5])
    c.px(35, 2, aka[2])

    # 3 Curved Brass Tap Spouts projecting forward over drip tray + golden drops
    for tx in (25, 29, 34):
        c.px(tx, 7, yel[4])
        c.px(tx, 8, yel[5])
        c.px(tx, 9, org[4])
    c.px(29, 10, yel[5])               # fresh golden butterbeer drop

    # --- Bar Countertop Props ---
    # Left: Brass service bell (x=6..9, y=9..12)
    c.hline(6, 9, 12, kur[1])
    c.rect(7, 10, 8, 11, yel[4])
    c.px(7, 10, yel[5])
    c.px(7, 9, stl[5])

    # Left-center: Folded white bartender towel draped over bullnose edge (x=12..16, y=12..19)
    c.rect(12, 12, 16, 14, whi[6])
    c.hline(12, 16, 13, cwh[4])
    c.rect(12, 15, 16, 18, whi[5])
    c.vline(16, 15, 18, cwh[2])
    c.hline(13, 15, 17, aka[4])        # woven red bistro stripe on bar towel
    c.hline(12, 16, 19, dkw[0])

    # Right: Pair of frothy frosted butterbeer mugs + coaster stack
    c.hline(43, 47, 13, ced[2])        # cork coaster 1
    draw_butterbeer_mug(c, 43, 7, handle_right=True)
    c.hline(50, 54, 14, ced[2])        # cork coaster 2
    draw_butterbeer_mug(c, 50, 8, handle_right=True)
    # Small neat stack of square coasters & wooden napkin caddy (x=56..59, y=9..13)
    c.rect(56, 9, 59, 13, dkw[2])
    c.rect(57, 9, 58, 11, cre[6])
    c.hline(56, 59, 12, ced[4])

    # --- Front Carved Oak Wainscoting Elevation (y=17..27) ---
    c.rect(4, 17, 59, 26, wod[2])
    # 5 Fluted vertical oak pilaster stiles with under-counter corbels
    for px0 in (4, 17, 31, 45, 58):
        c.rect(px0, 17, px0 + 1, 26, wod[3])
        c.vline(px0, 17, 25, ced[3])
        c.px(px0, 17, ced[4])          # corbel top highlight

    # 4 Fielded dark-oak recessed panels
    for bx0, bx1 in ((7, 15), (20, 29), (34, 43), (48, 56)):
        if bx0 == 7:
            # Avoid overwriting draped towel at x=12..16, y=17..19 -> draw panel first, restore towel
            pass
        c.frame(bx0, 18, bx1, 24, dkw[1])
        c.rect(bx0 + 1, 19, bx1 - 1, 23, wod[3])
        c.hline(bx0 + 1, bx1 - 1, 19, ced[3])
        c.vline(bx0 + 1, 19, 23, ced[3])
        c.hline(bx0 + 1, bx1 - 1, 23, dkw[2])

    # Re-stamp draped towel bottom over panel 1 cleanly
    c.rect(12, 15, 16, 18, whi[5])
    c.vline(12, 15, 18, whi[6])
    c.vline(16, 15, 18, cwh[2])
    c.hline(13, 15, 17, aka[4])
    c.hline(12, 16, 19, dkw[0])

    # Gleaming Brass Customer Footrail across lower plinth (x=2..61, y=26..28)
    c.hline(3, 60, 26, yel[5])
    c.hline(3, 60, 27, org[3])
    for fx in (8, 22, 41, 55):
        c.rect(fx, 26, fx + 1, 28, kur[1])
        c.px(fx, 26, yel[4])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w02-pub-back-bar (4x3 = 64x48, Class A)
# Tall carved tavern back-bar shelving lined with glowing bottles, pewter
# tankards, and mirror.
# ---------------------------------------------------------------------------
def make_pub_back_bar() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    aka = R["aka"]
    grn = R["green"]
    mid = R["midori"]
    blu = R["blue"]
    tel = R["teal"]
    pnk = R["pink"]
    gls = R["glass"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cre = R["cream"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]

    # Ground contact shadow (notched around bracket feet)
    c.rect(4, 45, 62, 46, asp[0])
    c.hline(6, 61, 47, asp[1])

    # --- Stepped Carved Pediment Crown (x=22..41, y=1..5) ---
    c.rect(24, 2, 39, 5, dkw[0])
    c.rect(28, 1, 35, 3, dkw[0])
    c.rect(25, 3, 38, 5, wod[4])
    c.hline(29, 34, 2, ced[5])
    c.hline(31, 32, 1, yel[5])         # gilded crest finial

    # --- Upper Hutch 3/4 Cornice Top Plane (x=3..60, y=4..9 -> 5px deep top!) ---
    c.rect(3, 4, 60, 9, dkw[0])
    c.rect(4, 5, 59, 7, wod[4])        # flat 3/4 oak cabinet top
    c.hline(4, 59, 5, ced[4])
    c.hline(25, 38, 4, ced[5])         # raised center pediment step
    c.hline(4, 59, 8, ced[5])          # moulded front cornice lip
    c.hline(4, 59, 9, dkw[0])          # cornice overhang shadow

    # --- Upper Back-Bar Shelving & Mirror Hutch (x=4..59, y=10..28) ---
    c.rect(4, 10, 59, 28, dkw[0])
    c.rect(5, 10, 58, 27, dkw[1])      # recessed dark oak back wall

    # 4 Turned Oak Columns dividing into 3 bays (x=4..6, 19..21, 42..44, 57..59)
    for cx0 in (4, 19, 42, 57):
        c.rect(cx0, 10, cx0 + 2, 27, dkw[1])
        c.vline(cx0, 10, 27, ced[4])
        c.vline(cx0 + 1, 10, 27, wod[3])
        c.hline(cx0, cx0 + 2, 10, yel[4])  # brass capital ring
        c.hline(cx0, cx0 + 2, 27, yel[3])  # brass base ring

    # Left & Right Bay Middle Shelves (y=18..19: 2px 3/4 shelf thickness)
    for sx0, sx1 in ((7, 18), (45, 56)):
        c.hline(sx0, sx1, 18, ced[4])
        c.hline(sx0, sx1, 19, wod[2])

    # Left Bay Upper Tier (x=7..18, y=11..17): 3 Gleaming Pewter Tankards
    for tx in (8, 12, 16):
        c.rect(tx, 13, tx + 1, 17, stl[4])
        c.vline(tx, 13, 17, ibu[7])
        c.hline(tx, tx + 1, 12, stl[5])
        c.px(tx + 2, 14, stl[3])       # tankard handle
        c.px(tx + 2, 15, stl[3])

    # Left Bay Lower Tier (x=7..18, y=20..27): 3 Glowing Wizard Liquor Bottles
    draw_glow_bottle(c, 8, 21, grn, tall=True)
    draw_glow_bottle(c, 12, 21, red, tall=True)
    draw_glow_bottle(c, 15, 22, yel, tall=False)

    # Center Bay (x=22..41, y=10..27): Arched Beveled Tavern Mirror + Front Bottles
    c.rect(22, 11, 41, 27, wod[3])
    c.hline(24, 39, 10, ced[4])        # arched mirror crown
    c.frame(23, 11, 40, 26, yel[3])    # antique brass inner bead
    c.rect(24, 12, 39, 25, gls[2])     # deep reflective mirror glass
    c.rect(25, 13, 38, 20, gls[3])
    # Crisp diagonal mirror reflection streaks & warm candle bounce
    for d in range(7):
        c.px(26 + d, 13 + d, gls[5])
        c.px(27 + d, 13 + d, cwh[5])
    for d in range(5):
        c.px(33 + d, 14 + d, gls[5])
    c.hline(25, 38, 23, yel[2])        # warm ambient golden bar glow in mirror

    # Silhouette bottles standing along mirror sill (y=20..27)
    draw_glow_bottle(c, 25, 21, blu, tall=True)
    draw_glow_bottle(c, 29, 22, org, tall=False)
    draw_glow_bottle(c, 33, 21, pnk, tall=True)
    draw_glow_bottle(c, 37, 22, tel, tall=False)

    # Right Bay Upper Tier (x=45..56, y=11..17): Mini Oak Spirit Cask + Pewter Goblet
    # Horizontal mini cask on chocks (x=46..52, y=12..17)
    c.rect(46, 12, 52, 16, wod[4])
    c.hline(47, 51, 12, ced[5])
    c.hline(46, 52, 16, dkw[2])
    c.vline(47, 12, 16, kur[3])        # iron hoop 1
    c.vline(51, 12, 16, kur[3])        # iron hoop 2
    c.px(49, 15, yel[5])               # tiny brass tap
    c.px(47, 17, dkw[2])
    c.px(51, 17, dkw[2])
    # Pewter goblet at x=54..55
    c.rect(54, 13, 55, 15, ibu[6])
    c.px(54, 16, stl[3])
    c.hline(54, 55, 17, ibu[5])

    # Right Bay Lower Tier (x=45..56, y=20..27): 3 Glowing Bottles
    draw_glow_bottle(c, 46, 21, org, tall=True)
    draw_glow_bottle(c, 50, 22, mid, tall=False)
    draw_glow_bottle(c, 53, 21, aka, tall=True)

    # --- Stepped-Forward Lower Credenza Service Counter (x=2..61, y=28..45) ---
    # 6px deep 3/4 oak counter ledge (y=28..33)
    c.rect(2, 28, 61, 34, dkw[0])
    c.rect(3, 28, 60, 32, flw[3])
    c.hline(3, 60, 28, ced[4])
    c.hline(3, 60, 30, flw[4])
    c.hline(3, 60, 33, ced[6])         # bright front bullnose lip
    c.hline(3, 60, 34, dkw[0])         # under-counter overhang shadow

    # Small props resting on service ledge
    # Left: stacked clean frosted glasses (x=9..12, y=27..31)
    c.rect(9, 28, 10, 31, gls[5])
    c.px(9, 28, cwh[5])
    c.rect(11, 29, 12, 31, gls[4])
    # Center: polished brass serving tray (x=27..36, y=30..32)
    c.rect(27, 30, 36, 32, org[3])
    c.hline(28, 35, 31, yel[5])
    # Right: warm glowing tavern candle in holder (x=49..51, y=26..31)
    c.hline(49, 51, 31, yel[4])
    c.vline(50, 28, 30, cre[6])
    c.px(50, 26, yel[5])
    c.px(50, 27, org[4])

    # Lower Credenza Carved Cabinet Doors & Drawers (x=3..60, y=35..43)
    c.rect(3, 35, 60, 43, dkw[0])
    c.rect(4, 35, 59, 42, wod[2])
    for dx0, dx1 in ((6, 17), (19, 30), (33, 44), (46, 57)):
        # Upper utility drawer face (y=35..37)
        c.rect(dx0, 35, dx1, 36, wod[3])
        c.hline(dx0, dx1, 35, ced[3])
        c.px((dx0 + dx1) // 2, 36, yel[5])  # brass drawer pull
        # Lower cabinet door panel (y=38..42)
        c.frame(dx0, 38, dx1, 42, dkw[1])
        c.rect(dx0 + 1, 39, dx1 - 1, 41, wod[3])
        c.hline(dx0 + 1, dx1 - 1, 39, ced[3])

    # Carved Oak Bracket Feet with open floor clearance between feet (y=43..45)
    for fx0, fx1 in ((3, 8), (28, 35), (55, 60)):
        c.rect(fx0, 43, fx1, 45, dkw[0])
        c.hline(fx0 + 1, fx1 - 1, 43, ced[3])
        c.hline(fx0 + 1, fx1 - 1, 44, wod[2])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w02-pub-keg-rack (3x2 = 48x32, Class A)
# Heavy timber cradle holding stacked iron-hooped oak butterbeer barrels with
# brass spigots.
# ---------------------------------------------------------------------------
def _draw_oak_keg_34(
    c: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    y_head_cy: float,
    rx_head: float,
    ry_head: float,
    show_full_top: bool,
) -> None:
    """Render one horizontal 3/4 oak butterbeer barrel with iron hoops & brass spigot."""
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    red = R["red"]

    cx = (x0 + x1) / 2.0
    y_head_top = int(y_head_cy - ry_head)

    if show_full_top:
        # 3/4 Rounded cylindrical barrel-back staves receding up-back (y_top..y_head_top+2)
        for ry in range(y_top, y_head_top + 3):
            t = (ry - y_top) / max(1, (y_head_top + 2 - y_top))
            inset = 3 if ry == y_top else (1 if ry == y_top + 1 else 0)
            lx, rx = x0 + inset, x1 - inset
            c.px(lx, ry, dkw[0])
            c.px(rx, ry, dkw[0])
            for bx in range(lx + 1, rx):
                # Cylindrical top-left lighting across curved barrel staves
                rel = (bx - lx) / max(1, (rx - lx))
                if rel < 0.35:
                    col = ced[5] if t < 0.6 else flw[4]
                elif rel < 0.7:
                    col = ced[4] if t < 0.5 else wod[4]
                else:
                    col = wod[3] if t < 0.5 else wod[2]
                c.px(bx, ry, col)
            # Stave plank grooves running front-to-back
            for gx in (lx + 3, int(cx), rx - 3):
                if lx < gx < rx:
                    c.px(gx, ry, wod[2] if gx < cx else dkw[2])

        # Iron rear barrel hoop curving across upper cylinder
        hoop_y = y_top + 2
        c.hline(x0 + 1, x1 - 1, hoop_y, kur[3])
        c.hline(x0 + 2, int(cx), hoop_y, stl[4])
        # Wooden bung stopper on top center
        c.rect(int(cx) - 1, y_top, int(cx), y_top + 1, cre[4])
        c.px(int(cx) - 1, y_top, cre[6])
    else:
        # Lower barrel upper shoulder peeking beneath upper cradle beam
        for ry in range(y_top, y_head_top + 2):
            c.hline(x0 + 1, x1 - 1, ry, wod[2])
            c.hline(x0 + 2, int(cx), ry, wod[3])

    # Outer dark contour & iron chine hoop framing the circular front barrel head
    c.ellipse(cx, y_head_cy, rx_head + 0.8, ry_head + 0.7, dkw[0])
    c.ellipse(cx, y_head_cy, rx_head, ry_head, kur[2])
    # Top-left metallic sheen on iron chine ring
    c.ellipse(cx - 0.4, y_head_cy - 0.3, rx_head - 0.3, ry_head - 0.3, stl[3])
    c.ellipse(cx + 0.3, y_head_cy + 0.3, rx_head - 0.5, ry_head - 0.5, kur[1])

    # Recessed oak front head planks
    c.ellipse(cx, y_head_cy + 0.2, rx_head - 1.3, ry_head - 1.2, wod[3])
    c.ellipse(cx - 0.5, y_head_cy + 0.4, rx_head - 2.0, ry_head - 1.6, ced[4])
    # Vertical plank seams on barrel head + inner top chine shadow
    icx = int(cx)
    iy0 = int(y_head_cy - ry_head + 2)
    iy1 = int(y_head_cy + ry_head - 2)
    for sx in (icx - 3, icx, icx + 3):
        c.vline(sx, iy0, iy1, wod[2])
    c.hline(icx - 3, icx + 3, iy0, dkw[1])

    # Cream parchment Butterbeer cellar seal label on upper barrel head
    c.rect(icx - 2, int(y_head_cy) - 2, icx + 2, int(y_head_cy) - 1, cre[5])
    c.px(icx - 2, int(y_head_cy) - 2, cre[6])
    c.px(icx + 1, int(y_head_cy) - 1, red[4])  # tiny red wax stamp

    # Projecting Polished Brass Spigot Tap at lower center of head
    sy = int(y_head_cy) + 1
    c.rect(icx - 1, sy, icx + 1, sy + 2, org[3])
    c.hline(icx - 1, icx + 1, sy, yel[5])      # brass T-valve handle
    c.px(icx, sy + 1, yel[4])
    c.px(icx, sy + 2, yel[5])                  # projecting brass nozzle
    c.px(icx, sy + 3, dkw[1])


def make_pub_keg_rack() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    cre = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(6, 45, 31, asp[1])

    # --- Heavy Notched Timber Cradle Frame (lower skids, uprights, saddle beams) ---
    # Bottom horizontal oak skid beams (x=2..44, y=26..29)
    c.rect(2, 26, 44, 29, dkw[0])
    c.hline(3, 43, 26, ced[4])
    c.hline(3, 43, 27, wod[3])
    c.hline(3, 43, 28, dkw[2])

    # Vertical heavy timber cradle posts (left x=2..4, center x=22..24, right x=42..44)
    for px0 in (2, 22, 42):
        c.rect(px0, 11, px0 + 2, 29, dkw[0])
        c.vline(px0 + 1, 12, 28, ced[3] if px0 < 42 else wod[3])
        c.px(px0 + 1, 12, ced[5])
        # Iron corner strap bolts
        c.hline(px0, px0 + 2, 15, kur[3])
        c.px(px0 + 1, 15, stl[5])
        c.hline(px0, px0 + 2, 27, kur[3])

    # Lower tier barrels (2 plump oak butterbeer barrels nestled between posts: x=5..21 & x=25..41)
    _draw_oak_keg_34(c, 5, 21, y_top=15, y_head_cy=22.5, rx_head=7.2, ry_head=4.6, show_full_top=False)
    _draw_oak_keg_34(c, 25, 41, y_top=15, y_head_cy=22.5, rx_head=7.2, ry_head=4.6, show_full_top=False)

    # Middle Notched Oak Saddle Crossbeam supporting upper tier (x=2..44, y=13..16)
    c.rect(3, 14, 43, 16, dkw[0])
    c.hline(3, 43, 14, ced[4])
    c.hline(3, 43, 15, wod[3])

    # Upper tier barrels (2 full 3/4 barrels with prominent sunlit curved stave tops! y=2..15)
    _draw_oak_keg_34(c, 5, 21, y_top=2, y_head_cy=10.2, rx_head=7.0, ry_head=4.3, show_full_top=True)
    _draw_oak_keg_34(c, 25, 41, y_top=2, y_head_cy=10.2, rx_head=7.0, ry_head=4.3, show_full_top=True)

    # Tiny wooden/iron drip pan under left lower tap catching frothy butterbeer drops (x=11..15, y=28..30)
    c.rect(11, 28, 15, 30, kur[1])
    c.hline(12, 14, 29, yel[4])
    c.px(13, 28, cre[6])

    # Frothy tasting mug resting on a low wooden block beside right post (x=42..46, y=23..29)
    draw_butterbeer_mug(c, 42, 23, handle_right=True)

    return c


# ---------------------------------------------------------------------------
# 4. wz-w02-pub-booth (3x2 = 48x32, Class A)
# High-backed oak tavern booth table set with foamy mugs, candle, and hearty
# stew bowls.
# ---------------------------------------------------------------------------
def make_pub_booth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    aka = R["aka"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    fol = R["foliage"]
    stl = R["steel"]
    asp = R["asphalt"]

    # Ground contact shadow under booth settles & table trestle
    c.rect(3, 28, 46, 30, asp[0])

    # --- Left High-Backed Oak Settle Bench (x=2..13, y=2..28) ---
    # Tall winged oak backrest (x=2..6, y=3..28) + carved post finial (y=2)
    c.rect(2, 3, 6, 28, dkw[0])
    c.rect(3, 2, 5, 3, dkw[0])
    c.px(4, 2, ced[5])                 # carved top finial
    # 4px 3/4 top cap rail of backrest (y=3..6)
    c.rect(3, 3, 5, 6, ced[4])
    c.hline(3, 5, 6, ced[6])
    # Winged oak side panel (y=7..27)
    c.rect(3, 7, 5, 27, wod[3])
    c.vline(3, 7, 27, ced[4])
    c.vline(4, 9, 24, dkw[2])          # recessed panel groove
    # Crimson tufted velvet/leather seat projecting right (x=6..13, y=14..27)
    c.rect(6, 14, 13, 28, dkw[0])
    c.rect(6, 15, 12, 20, aka[4])      # 6px 3/4 padded seat cushion top
    c.hline(6, 12, 15, aka[5])
    c.hline(6, 12, 20, red[4])         # plump cushion front roll
    c.px(8, 17, aka[1])                # button tuft 1
    c.px(11, 17, aka[1])               # button tuft 2
    # Oak seat apron & bench leg (y=21..27)
    c.rect(6, 21, 12, 24, wod[3])
    c.hline(6, 12, 21, ced[3])
    c.rect(10, 24, 12, 28, dkw[1])
    c.vline(11, 24, 27, wod[3])

    # --- Right High-Backed Oak Settle Bench (x=34..45, y=2..28) ---
    c.rect(41, 3, 45, 28, dkw[0])
    c.rect(42, 2, 44, 3, dkw[0])
    c.px(43, 2, ced[5])
    # 4px 3/4 top cap rail (y=3..6)
    c.rect(42, 3, 44, 6, ced[4])
    c.hline(42, 44, 6, ced[5])
    # Winged oak side panel (y=7..27)
    c.rect(42, 7, 44, 27, wod[2])
    c.vline(42, 7, 27, ced[3])
    c.vline(43, 9, 24, dkw[1])
    # Crimson tufted seat projecting left (x=34..41, y=14..27)
    c.rect(34, 14, 41, 28, dkw[0])
    c.rect(35, 15, 41, 20, aka[3])
    c.hline(35, 41, 15, aka[5])
    c.hline(35, 41, 20, aka[4])
    c.px(36, 17, aka[1])
    c.px(39, 17, aka[1])
    c.rect(35, 21, 41, 24, wod[2])
    c.hline(35, 41, 21, ced[3])
    c.rect(35, 24, 37, 28, dkw[1])
    c.vline(36, 24, 27, wod[2])

    # --- Central Heavy Oak Booth Dining Table (x=11..36, y=9..29) ---
    # Trestle legs & low stretcher bar (drawn before tabletop overhang)
    c.rect(14, 21, 17, 29, dkw[0])
    c.vline(15, 22, 28, wod[4])
    c.vline(16, 22, 28, wod[2])
    c.rect(30, 21, 33, 29, dkw[0])
    c.vline(31, 22, 28, wod[3])
    c.vline(32, 22, 28, dkw[2])
    c.rect(17, 25, 30, 27, dkw[1])
    c.hline(17, 30, 25, wod[3])

    # 11px deep 3/4 Plank Tabletop (x=11..36, y=9..21)
    c.rect(11, 9, 36, 21, dkw[0])
    c.rect(12, 10, 35, 18, flw[3])
    c.hline(12, 35, 10, ced[5])        # sunlit rear bevel
    c.vline(12, 10, 18, ced[5])        # sunlit left bevel
    c.hline(12, 35, 13, wod[2])        # plank groove 1
    c.hline(12, 35, 16, wod[2])        # plank groove 2
    c.hline(12, 35, 19, ced[6])        # crisp front tabletop edge
    c.hline(12, 35, 20, wod[3])        # front tabletop apron

    # --- Cozy Tavern Feast Set on Tabletop ---
    # 1) Dripping Tallow Candle in Brass Holder at rear-center (x=22..25, y=5..12)
    c.hline(22, 25, 12, yel[4])
    c.rect(23, 8, 24, 11, cre[6])
    c.px(24, 10, cre[4])
    c.px(23, 5, yel[5])                # bright candle flame tip
    c.px(23, 6, yel[5])
    c.px(24, 6, org[4])
    c.px(23, 7, org[5])

    # 2) Left Hearty Beef & Pumpkin Stew Bowl (x=14..19, y=13..17) + silver spoon
    c.rect(14, 14, 19, 17, dkw[1])
    c.rect(14, 13, 19, 15, cha[6])     # ceramic bowl rim
    c.rect(15, 14, 18, 15, org[4])     # rich simmering stew
    c.px(16, 14, aka[4])               # braised meat chunk
    c.px(17, 14, fol[5])               # parsley garnish
    c.hline(15, 18, 16, cha[4])        # rounded bowl front
    c.px(20, 16, stl[5])               # spoon handle

    # 3) Right Hearty Stew Bowl (x=27..32, y=10..14) + Crusty Bread Roll
    c.rect(27, 11, 32, 14, dkw[1])
    c.rect(27, 10, 32, 12, cha[6])
    c.rect(28, 11, 31, 12, org[4])
    c.px(29, 11, yel[4])
    c.px(30, 11, fol[5])
    c.hline(28, 31, 13, cha[4])
    # Golden crusty bread roll on wooden trencher (x=24..26, y=15..17)
    c.rect(24, 15, 26, 17, ced[5])
    c.px(24, 15, cre[6])
    c.px(26, 17, wod[3])

    # 4) Two Foamy Butterbeer Mugs (back-left x=15..18, y=7..12 & front-right x=30..33, y=13..18)
    draw_butterbeer_mug(c, 15, 7, handle_right=False)
    draw_butterbeer_mug(c, 30, 13, handle_right=True)

    return c


# ---------------------------------------------------------------------------
# 5. wz-w02-pub-round-tb (2x2 = 32x32, Class A)
# Barrel-base round pub table surrounded by two wooden stools with spilled
# foam and cards.
# ---------------------------------------------------------------------------
def _draw_pub_stool(c: Canvas, cx: float, cy: float, leg_bot: int) -> None:
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]

    icx = int(cx)
    icy = int(cy)
    # 3 splayed dark-oak legs + horizontal rung
    for lx, col in ((icx - 3, wod[3]), (icx, dkw[2]), (icx + 3, wod[2])):
        c.vline(lx, icy + 2, leg_bot, dkw[0])
        c.vline(lx, icy + 2, leg_bot - 1, col)
    c.hline(icx - 2, icx + 2, leg_bot - 3, dkw[2])

    # Round 3/4 turned wood seat (2px front rim + 5px flat top ellipse)
    c.ellipse(cx, cy + 1.2, 4.0, 2.5, dkw[0])
    c.ellipse(cx, cy + 0.6, 3.6, 2.1, wod[2])
    c.ellipse(cx, cy, 3.5, 2.0, ced[4])
    c.hline(icx - 2, icx + 1, icy - 1, ced[5])


def make_pub_round_tb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    cre = R["cream"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Soft ground contact shadow under barrel & both stools
    c.ellipse(16.0, 27.5, 13.5, 2.8, asp[0])

    # 1) Back-Right Wooden Stool (tucked slightly behind right side of table)
    _draw_pub_stool(c, cx=26.5, cy=15.5, leg_bot=26)

    # 2) Central Stout Iron-Hooped Oak Barrel Table Base (x=10..21, y=16..28)
    for ry in range(16, 29):
        bulge = 0 if ry in (16, 28) else 1
        lx, rx = 11 - bulge, 20 + bulge
        c.px(lx, ry, dkw[0])
        c.px(rx, ry, dkw[0])
        for bx in range(lx + 1, rx):
            if bx <= 13:
                col = ced[4]
            elif bx <= 17:
                col = wod[3]
            else:
                col = wod[2]
            c.px(bx, ry, col)
        # Vertical stave seams
        c.px(14, ry, wod[2])
        c.px(18, ry, dkw[2])
    c.hline(11, 20, 28, dkw[0])

    # Two dark-iron barrel hoops around base (y=20..21 and y=25..26)
    for hy in (20, 25):
        c.hline(10, 21, hy, kur[3])
        c.hline(11, 15, hy, stl[4])
        c.hline(10, 21, hy + 1, kur[1])

    # 3) Round 3/4 Oak Plank Tabletop (cx=15.5, cy=11.5, rx=9.6, ry=5.5 -> 11px deep top plane!)
    # Lower rim thickness first
    c.ellipse(15.5, 13.0, 9.8, 5.7, dkw[0])
    c.ellipse(15.5, 12.4, 9.2, 5.3, wod[2])
    # Sunlit flat oak plank top plane
    c.ellipse(15.5, 11.4, 9.1, 5.1, flw[3])
    c.ellipse(15.0, 11.0, 8.0, 4.3, ced[4])
    # Plank seams clipped inside tabletop
    for py in (9, 12, 14):
        for px_i in range(8, 24):
            dx = (px_i - 15.5) / 8.5
            dy = (py - 11.4) / 4.6
            if dx * dx + dy * dy <= 0.92:
                c.px(px_i, py, wod[2])
    # Crisp top-left wood bevel highlight
    for hx, hy in [(10, 8), (11, 7), (12, 7), (13, 7), (14, 7), (15, 7), (8, 10), (9, 9)]:
        c.px(hx, hy, ced[6])

    # --- Tabletop Props: Frothy Mug, Spilled Foam Puddle & Wizard Playing Cards ---
    # Frothy butterbeer mug on upper-left of round table (x=10..13, y=5..10)
    draw_butterbeer_mug(c, 10, 5, handle_right=False)

    # Spilled creamy foam puddle beside mug + drip over front table lip!
    for fx, fy, fc in [
        (13, 11, whi[6]), (14, 11, cre[6]), (15, 11, cre[5]),
        (12, 12, cre[6]), (13, 12, whi[6]), (14, 12, cre[5]), (15, 13, cre[6]),
        (14, 16, whi[6]), (14, 17, cre[5]),  # cute foam drip on table rim
    ]:
        c.px(fx, fy, fc)

    # Scattered wizard playing cards (Exploding Snap hand) on right of tabletop (x=17..22, y=9..14)
    # Card 1 (x=17..19, y=9..11)
    c.rect(17, 9, 19, 11, whi[6])
    c.px(18, 10, red[4])
    # Card 2 (x=20..22, y=10..12)
    c.rect(20, 10, 22, 12, cre[6])
    c.px(21, 11, blu[3])
    # Card 3 (x=17..19, y=13..14)
    c.rect(17, 13, 19, 14, whi[6])
    c.px(18, 13, yel[4])

    # 4) Front-Left Wooden Stool (overlapping front-left foreground for 3/4 depth)
    _draw_pub_stool(c, cx=5.0, cy=18.5, leg_bot=29)

    return c


# ---------------------------------------------------------------------------
# 6. wz-w02-pub-hearth (3x3 = 48x48, Class A)
# Rustic cobblestone tavern hearth with blazing fire and iron pot simmering
# on a crane.
# ---------------------------------------------------------------------------
def _draw_cobble(c: Canvas, x0: int, y0: int, w: int, h: int, tone: int = 0) -> None:
    """Sculpt a rounded 3D cobblestone with top-left highlight and mortar rim."""
    stn = R["stone"]
    flg = R["flagstone"]
    ramp = stn if tone % 2 == 0 else flg
    hi = min(len(ramp) - 1, 5)
    mid = min(len(ramp) - 1, 3 + (tone % 2))
    lo = min(len(ramp) - 1, 2)

    c.rect(x0, y0, x0 + w - 1, y0 + h - 1, ramp[mid])
    c.hline(x0, x0 + w - 2, y0, ramp[hi])
    c.vline(x0, y0, y0 + h - 2, ramp[hi])
    c.hline(x0 + 1, x0 + w - 1, y0 + h - 1, ramp[lo])


def make_pub_hearth() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    flg = R["flagstone"]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    cre = R["cream"]
    grn = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 45, 46, 46, asp[0])
    c.hline(6, 45, 47, asp[1])

    # --- 1) Stepped Upper Cobblestone Chimney Breast (x=10..37, y=2..14) ---
    c.rect(9, 2, 38, 7, stn[0])
    # 4px deep 3/4 stone chimney cap plane (y=3..6)
    c.rect(10, 3, 37, 5, stn[5])
    c.hline(10, 37, 6, stn[6])         # crisp front cap edge
    c.rect(10, 7, 37, 14, stn[1])      # dark mortar base
    c.hline(11, 36, 7, stn[0])         # cap overhang shadow
    for cx0, cy0, cw, ch, tn in [
        (11, 8, 6, 3, 0), (18, 8, 7, 3, 1), (26, 8, 5, 3, 0), (32, 8, 5, 3, 1),
        (11, 12, 4, 2, 1), (16, 12, 6, 2, 0), (23, 12, 7, 2, 1), (31, 12, 6, 2, 0),
    ]:
        _draw_cobble(c, cx0, cy0, cw, ch, tn)

    # --- 2) Heavy Hewn Oak Mantelpiece Shelf (x=2..45, y=14..20) ---
    # 5px deep 3/4 flat oak mantel top (y=14..18) + 2px timber beam face (y=19..20)
    c.rect(2, 14, 45, 20, dkw[0])
    c.rect(3, 15, 44, 17, flw[3])
    c.hline(3, 44, 15, ced[5])
    c.hline(3, 44, 18, ced[6])         # front mantel bevel
    c.hline(3, 44, 19, wod[3])         # hewn beam face
    c.hline(3, 44, 20, dkw[2])
    for gx in (10, 21, 34):
        c.px(gx, 19, dkw[1])           # timber age checks

    # Props on Oak Mantelpiece (breaking upper-left & upper-right silhouettes!)
    # Left: Brass candlestick with glowing flame (x=5..7, y=8..15)
    c.hline(5, 7, 15, yel[4])
    c.vline(6, 11, 14, cre[6])
    c.px(6, 9, yel[5])
    c.px(6, 10, org[4])
    # Center: Round pewter tavern charger plate leaning against chimney (x=21..26, y=10..15)
    c.ellipse(23.5, 12.8, 3.0, 2.5, stl[2])
    c.ellipse(23.5, 12.8, 2.2, 1.8, ibu[6])
    c.px(22, 11, ibu[7])
    # Right: Green glass bottle & brass tankard (x=38..43, y=9..15)
    draw_glow_bottle(c, 38, 9, grn, tall=True)
    c.rect(42, 12, 43, 15, yel[4])
    c.px(42, 12, yel[5])

    # --- 3) Wide Cobblestone Hearth Body & Keystoned Arch (x=3..44, y=21..40) ---
    c.rect(3, 21, 44, 40, stn[0])
    c.rect(4, 21, 43, 39, stn[1])      # mortar bed

    # Stone corbel brackets under mantel ends
    c.rect(4, 21, 8, 22, stn[4])
    c.rect(39, 21, 43, 22, stn[3])

    # Left & Right Cobblestone Piers
    pier_cobbles = [
        # Left pier (x=4..11)
        (4, 23, 4, 3, 0), (9, 23, 3, 3, 1),
        (4, 27, 5, 3, 1), (10, 27, 2, 3, 0),
        (4, 31, 3, 3, 0), (8, 31, 4, 3, 1),
        (4, 35, 5, 4, 1), (10, 35, 2, 4, 0),
        # Right pier (x=36..43)
        (36, 23, 3, 3, 1), (40, 23, 4, 3, 0),
        (36, 27, 2, 3, 0), (39, 27, 5, 3, 1),
        (36, 31, 4, 3, 1), (41, 31, 3, 3, 0),
        (36, 35, 3, 4, 0), (40, 35, 4, 4, 1),
        # Upper arch spandrel stones (y=21..25)
        (12, 21, 5, 3, 0), (18, 21, 3, 3, 1), (27, 21, 3, 3, 1), (31, 21, 5, 3, 0),
    ]
    for cx0, cy0, cw, ch, tn in pier_cobbles:
        _draw_cobble(c, cx0, cy0, cw, ch, tn)

    # Central prominent stone arch Keystone (x=22..25, y=21..25)
    c.rect(22, 21, 25, 25, stn[5])
    c.vline(22, 21, 24, stn[6])
    c.hline(22, 25, 25, stn[2])

    # Warm orange firelight bounce along inner stone arch jambs (x=12 & x=35)
    c.vline(12, 26, 39, cha[5])
    c.vline(35, 26, 39, cha[4])
    c.hline(14, 21, 24, stn[4])
    c.hline(26, 33, 24, stn[3])

    # --- 4) Recessed Sooty Firebox, Swinging Crane & Simmering Cauldron (x=13..34, y=25..39) ---
    c.rect(13, 25, 34, 39, kur[0])
    c.rect(14, 26, 33, 38, dkw[0])
    # Faint soot-stained firebrick mortar lines on back wall
    for fy in (28, 31, 34):
        c.hline(15, 32, fy, kur[1])

    # Forged iron swinging hearth crane anchored to left jamb (x=13..25, y=26..31)
    c.vline(13, 26, 32, kur[3])
    c.hline(13, 25, 26, stl[4])        # horizontal crane arm
    c.hline(13, 25, 27, kur[2])
    c.px(15, 28, kur[3])               # diagonal brace
    c.px(14, 29, kur[3])
    c.vline(24, 27, 29, stl[5])        # iron pot-hook

    # Blazing Hearth Logs, Glowing Coals & Flickering Flames (x=15..32, y=35..39)
    c.rect(16, 38, 31, 39, dkw[2])     # charred oak logs
    for ex in (18, 21, 24, 27, 29):
        c.px(ex, 39, red[4])           # glowing crimson embers
    # Iron andirons at sides (x=15 & x=32)
    c.vline(15, 36, 39, kur[3])
    c.vline(32, 36, 39, kur[3])
    # Flickering flames licking upward around cauldron bottom
    for fx, fy, fc in [
        (18, 37, red[4]), (19, 36, org[4]), (20, 37, yel[5]), (21, 38, org[5]),
        (23, 37, yel[5]), (24, 38, cre[6]), (25, 37, yel[5]), (26, 38, org[5]),
        (28, 36, org[4]), (29, 37, red[4]), (27, 37, yel[4]), (22, 38, yel[5]),
    ]:
        c.px(fx, fy, fc)

    # Round-Bellied Cast-Iron Stew Cauldron suspended over fire (x=19..29, y=29..36)
    c.hline(21, 27, 29, stl[3])        # arched iron bail handle
    c.px(20, 30, stl[3])
    c.px(28, 30, kur[3])
    # Cauldron 3/4 wide lip & simmering golden stew surface (y=30..32)
    c.rect(19, 30, 29, 31, kur[3])
    c.hline(20, 28, 30, stl[4])
    c.hline(20, 28, 31, org[4])        # simmering stew inside rim!
    c.px(22, 31, yel[5])
    c.px(25, 31, org[5])
    c.px(27, 31, yel[4])
    # Fragrant steam wisps rising above pot
    c.px(22, 28, cre[5])
    c.px(26, 28, cre[4])
    # Plump cast-iron pot belly (y=32..36) with warm orange under-glow
    c.rect(19, 32, 29, 35, kur[2])
    c.rect(20, 32, 28, 36, kur[1])
    c.vline(20, 32, 34, kur[4])        # top-left metallic pot sheen
    c.px(21, 33, stl[4])
    c.hline(21, 27, 36, org[3])        # firelight reflected on cauldron bottom

    # --- 5) Raised 3/4 Flagstone Hearth Apron Slab (x=2..45, y=40..45) ---
    c.rect(2, 40, 45, 45, stn[0])
    c.rect(3, 40, 44, 42, flg[3])      # 3px flat flagstone hearth top
    # Warm golden firelight pool cast forward onto center hearthstones
    c.rect(15, 40, 32, 42, cha[6])
    c.rect(19, 40, 28, 41, cre[4])
    c.hline(3, 44, 43, stn[6])         # crisp front hearthstone lip
    c.hline(3, 44, 44, stn[3])         # front riser face
    for jx in (12, 24, 35):
        c.vline(jx, 40, 44, stn[1])

    # Small neat stack of split firewood logs resting on right hearth corner (x=37..44, y=37..42)
    for lx, ly in [(38, 40), (41, 40), (39, 38)]:
        c.rect(lx, ly, lx + 3, ly + 1, wod[3])
        c.rect(lx, ly, lx + 1, ly + 1, ced[5])  # sunlit cut log end-grain
        c.px(lx, ly, cre[5])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w02-pub-dartboard (2x2 = 32x32, Class A, hang=True)
# Tavern wall dartboard paired with a chalk daily-specials menu board.
# Mounts cleanly on wall (zero ground shadow).
# ---------------------------------------------------------------------------
def make_pub_dartboard() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    kur = R["kuro"]
    kaw = R["kawara"]
    cre = R["cream"]
    whi = R["white"]
    red = R["red"]
    aka = R["aka"]
    grn = R["green"]
    mid = R["midori"]
    yel = R["yellow"]
    blu = R["blue"]
    pnk = R["pink"]

    # --- Left: Arched Oak-Mounted Tavern Bristle Dartboard (x=1..15, y=5..26) ---
    # Arched dark-oak backboard with 2px 3/4 top wood rim (y=5..6)
    c.rect(3, 5, 13, 7, dkw[0])
    c.rect(1, 7, 15, 25, dkw[0])
    c.hline(4, 12, 5, ced[5])          # 3/4 top arch thickness
    c.hline(2, 14, 6, ced[4])
    c.rect(2, 7, 14, 24, wod[3])
    c.vline(2, 7, 24, ced[4])          # top-left lit wood edge
    c.hline(2, 15, 25, dkw[0])         # crisp wall-contact bottom rim

    # Circular Bristle Dartboard (cx=8.0, cy=13.5, r=5.6 -> x=2..14, y=8..19)
    cx, cy = 8.0, 13.5
    for py in range(8, 20):
        for px_i in range(2, 15):
            dx = px_i - cx
            dy = py - cy
            dist2 = dx * dx + dy * dy
            if dist2 <= 32.0:
                if dist2 >= 23.0:
                    # Outer number ring
                    col = kur[1]
                elif dist2 >= 16.0:
                    # Double ring (red / green alternating quadrants)
                    col = red[4] if ((px_i + py) % 3 == 0) else grn[3]
                else:
                    # Radial bristle wedges (cream vs dark charcoal)
                    sector = (1 if dx >= 0 else 0) + (2 if dy >= 0 else 0) + (1 if abs(dx) > abs(dy) else 0)
                    col = cre[5] if (sector % 2 == 0) else kur[2]
                c.px(px_i, py, col)

    # Outer green bull & center crimson bullseye at (8, 14)
    c.rect(7, 13, 9, 15, grn[4])
    c.px(8, 14, red[5])

    # Two Feathered Brass Darts stuck into the board (projecting up-left in 3/4!)
    # Dart 1: Bullseye hit!
    c.px(7, 13, yel[5])                # brass dart barrel
    c.px(6, 12, red[5])                # crimson flight feather
    c.px(5, 12, red[4])
    c.px(6, 11, red[4])
    # Dart 2: Upper triple-20 hit!
    c.px(8, 10, yel[5])
    c.px(7, 9, blu[4])
    c.px(7, 8, whi[6])

    # Small slate/brass score strip below dartboard (x=4..12, y=21..23)
    c.rect(4, 21, 12, 23, kur[1])
    c.hline(4, 12, 21, yel[3])
    c.px(5, 22, whi[5])
    c.px(7, 22, whi[5])
    c.px(10, 22, yel[4])

    # --- Right: Oak-Framed Daily Specials Chalk Menu Board (x=16..30, y=2..29) ---
    # Brass wall-mounting rings at top (x=19 & x=27, y=2..3)
    c.px(19, 2, yel[5])
    c.px(19, 3, dkw[1])
    c.px(27, 2, yel[4])
    c.px(27, 3, dkw[1])

    # Molded oak menu frame (x=16..30, y=4..28) with 2px 3/4 top edge
    c.rect(16, 4, 30, 28, dkw[0])
    c.hline(17, 29, 4, ced[5])         # 3/4 top frame plane
    c.hline(17, 29, 5, ced[4])
    c.vline(17, 5, 26, ced[4])         # sunlit left frame stile
    c.vline(29, 5, 26, wod[2])         # shaded right frame stile

    # Dark slate chalkboard face (x=18..28, y=6..25)
    c.rect(18, 6, 28, 25, kur[1])
    c.rect(19, 7, 27, 24, kaw[0])

    # Golden chalk header ("SPECIALS")
    c.hline(20, 26, 7, yel[5])
    c.px(22, 7, yel[3])
    c.px(24, 7, yel[3])
    c.hline(19, 27, 8, kaw[2])

    # Cute chalk-drawn frothy mug icon (x=19..20, y=10..12) + price line
    c.hline(19, 20, 10, whi[6])
    c.rect(19, 11, 20, 12, yel[4])
    c.hline(22, 25, 11, cre[5])
    c.px(27, 11, yel[5])

    # Asymmetric chalk daily stew/pie menu entries (y=14, 17, 20, 23)
    c.hline(19, 24, 14, whi[6])
    c.px(21, 14, kaw[0])
    c.px(27, 14, yel[4])

    c.hline(19, 25, 17, pnk[4])
    c.px(23, 17, kaw[0])
    c.px(27, 17, yel[4])

    c.hline(19, 23, 20, mid[6])
    c.px(27, 20, yel[4])

    c.hline(19, 25, 23, cre[5])
    c.px(22, 23, kaw[0])
    c.px(27, 23, yel[4])

    # Projecting 3/4 Bottom Oak Chalk Tray Ledge (x=16..30, y=26..29)
    c.hline(16, 30, 26, ced[5])
    c.hline(16, 30, 27, wod[3])
    c.hline(16, 30, 28, dkw[1])
    c.hline(17, 30, 29, dkw[0])
    # Chalk sticks & felt eraser resting on tray
    c.hline(19, 21, 25, whi[6])        # white chalk stick
    c.hline(23, 24, 25, yel[5])        # yellow chalk
    c.rect(26, 25, 27, 25, aka[4])     # mini felt duster

    return c


# ---------------------------------------------------------------------------
# 8. wz-w02-pub-inn-desk (3x2 = 48x32, Class A)
# Cozy innkeeper check-in desk with guestbook, brass key rack, and warm oil
# lamp.
# ---------------------------------------------------------------------------
def make_pub_inn_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    mid = R["midori"]
    grn = R["green"]
    aka = R["aka"]
    red = R["red"]
    blu = R["blue"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]
    whi = R["white"]
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(6, 45, 31, asp[1])

    # --- 1) Main Oak Check-In Counter Desk Body (x=2..45, y=10..29) ---
    # Lower cabinet mass & notched bracket feet
    c.rect(3, 19, 44, 27, dkw[0])
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(fx0, 27, fx1, 29, dkw[0])
        c.hline(fx0 + 1, fx1 - 1, 27, ced[3])
        c.hline(fx0 + 1, fx1 - 1, 28, wod[2])

    # 9px deep 3/4 Polished Oak Desk Top Plane (x=2..45, y=10..18)
    c.rect(2, 10, 45, 19, dkw[0])
    c.rect(3, 11, 44, 17, flw[3])
    c.hline(3, 44, 11, ced[5])
    c.vline(3, 11, 17, ced[5])
    # Warm golden lamp glow pool on right oak tabletop
    c.rect(35, 12, 43, 17, ced[5])
    c.hline(3, 44, 18, ced[6])         # bullnose front rail highlight
    c.hline(3, 44, 19, dkw[0])         # under-lip overhang shadow

    # Recessed forest-green felt writing blotter pad (x=18..34, y=12..17)
    c.rect(18, 12, 34, 17, grn[0])
    c.rect(19, 13, 33, 16, mid[3])

    # --- 2) Elevated Rear-Left Brass Room-Key Rack Riser (x=4..18, y=2..12) ---
    c.rect(4, 2, 18, 12, dkw[0])
    # 3px 3/4 top moulded oak cap (y=2..4)
    c.rect(5, 2, 17, 3, ced[4])
    c.hline(5, 17, 4, ced[6])
    # Recessed dark-oak key pegboard (x=5..17, y=5..11)
    c.rect(5, 5, 17, 11, dkw[1])
    c.vline(5, 5, 11, wod[3])
    c.vline(17, 5, 11, wod[2])
    # Row 1 & Row 2 of numbered brass hooks & dangling golden room keys!
    # Row 1 (y=5..7): hooks at x=7, 10, 13 (empty=checked-in!), 15
    for kx, fob in ((7, red[4]), (10, grn[4]), (15, blu[4])):
        c.px(kx, 5, yel[5])            # brass hook & key bow
        c.px(kx, 6, yel[4])            # golden key shaft
        c.px(kx + 1, 6, fob)           # colored room tag fob
    c.px(13, 5, yel[3])                # empty brass hook
    # Row 2 (y=8..10): 4 hanging brass keys
    for kx, fob in ((7, aka[5]), (10, yel[4]), (13, red[4]), (15, grn[4])):
        c.px(kx, 8, yel[5])
        c.px(kx, 9, yel[4])
        c.px(kx, 10, fob)

    # --- 3) Desk Props: Guestbook, Feather Quill, Bell & Warm Oil Lamp ---
    # Brass call bell (x=15..16, y=14..16)
    c.hline(15, 16, 16, kur[1])
    c.hline(15, 16, 15, yel[5])
    c.px(15, 14, yel[4])

    # Open Leather-Bound Inn Guestbook on green blotter (x=20..31, y=11..16)
    c.rect(20, 11, 31, 16, aka[2])     # burgundy leather cover edge
    c.rect(21, 11, 25, 15, cre[6])     # left parchment page
    c.rect(26, 11, 30, 15, whi[6])     # right parchment page
    c.vline(25, 11, 15, cre[3])        # center spine crease
    # Tiny ink guest signature lines
    c.hline(22, 24, 12, ink[1])
    c.hline(22, 23, 14, ink[2])
    c.hline(27, 29, 12, ink[1])
    c.hline(27, 28, 14, ink[2])
    # Red silk bookmark ribbon hanging over front of counter!
    c.vline(26, 16, 19, red[4])

    # Inkpot & Tall White Feather Quill (x=32..36, y=6..14)
    c.rect(32, 12, 33, 14, kur[2])
    c.px(32, 12, yel[4])               # brass inkwell rim
    for qx, qy, qc in [
        (33, 11, yel[5]), (34, 10, whi[6]), (34, 9, whi[6]),
        (35, 8, whi[6]), (35, 7, cre[6]), (36, 6, whi[6]), (35, 9, cre[5]),
    ]:
        c.px(qx, qy, qc)

    # Warm Glowing Brass & Glass Oil Lamp on right (x=37..42, y=3..15)
    c.rect(37, 13, 42, 15, org[3])     # brass lamp base
    c.hline(38, 41, 14, yel[5])
    c.rect(38, 11, 41, 12, yel[4])     # brass oil font reservoir
    # Bulging amber glass lamp chimney with bright flame core (y=5..10)
    c.rect(38, 6, 41, 10, org[4])
    c.rect(39, 5, 40, 10, yel[5])
    c.rect(39, 7, 40, 9, cre[6])       # white-hot oil flame core
    c.hline(39, 40, 3, yel[4])         # brass chimney crown finial
    c.hline(39, 40, 4, org[3])

    # --- 4) Carved Front Oak Elevation (x=4..43, y=20..26) ---
    c.rect(4, 20, 43, 26, wod[2])
    for px0 in (4, 16, 30, 42):
        c.rect(px0, 20, px0 + 1, 26, wod[3])
        c.vline(px0, 20, 26, ced[4])
    for bx0, bx1 in ((7, 14), (19, 28), (33, 40)):
        c.frame(bx0, 21, bx1, 25, dkw[1])
        c.rect(bx0 + 1, 22, bx1 - 1, 24, wod[3])
        c.hline(bx0 + 1, bx1 - 1, 22, ced[3])
    # Golden crossed-key inn emblem on center panel
    c.rect(23, 22, 24, 24, yel[4])
    c.px(23, 22, yel[5])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w02-pub-signpost (2x2 = 32x32, Class A, hang=True)
# Wrought-iron exterior tavern bracket hanging a painted wooden three-brooms
# signboard. Mounts cleanly on left wall edge (zero ground shadow).
# ---------------------------------------------------------------------------
def make_pub_signpost() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stl = R["steel"]
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mid = R["midori"]
    strw = R["straw"]
    yel = R["yellow"]
    org = R["orange"]
    cre = R["cream"]

    # --- 1) Vertical Forged Wrought-Iron Wall Mounting Plate on Left (x=1..3, y=3..26) ---
    c.rect(1, 3, 3, 26, kur[1])
    c.vline(1, 4, 25, stl[3])          # top-left metallic edge highlight
    c.px(3, 3, kur[3])                 # upper scroll flare
    c.px(3, 26, kur[3])                # lower scroll flare
    for by in (5, 14, 24):
        c.px(2, by, stl[5])            # iron mounting bolt heads

    # --- 2) Ornate Scrolled Wrought-Iron Bracket Arm (x=4..30, y=3..16) ---
    # Main horizontal iron support bar (y=6..7: 3/4 top sheen on y=6 + dark bar y=7)
    c.hline(4, 29, 6, stl[4])
    c.hline(4, 29, 7, kur[1])
    # Curled wrought-iron finial spiral at outer tip (x=28..30, y=4..8)
    for sx, sy, sc in [
        (29, 5, stl[4]), (30, 5, kur[2]), (30, 6, kur[2]),
        (30, 7, kur[1]), (29, 8, kur[2]), (28, 8, kur[3]), (28, 4, stl[3]),
    ]:
        c.px(sx, sy, sc)

    # Upper decorative S-scroll flourish above support bar (x=6..24, y=3..5)
    for sx, sy, sc in [
        (6, 5, kur[2]), (7, 4, stl[3]), (8, 3, stl[4]), (9, 3, stl[4]),
        (10, 4, kur[2]), (11, 5, kur[2]), (15, 5, kur[2]), (16, 4, stl[3]),
        (17, 3, stl[4]), (18, 3, kur[3]), (19, 4, kur[2]), (20, 5, kur[2]),
    ]:
        c.px(sx, sy, sc)

    # Lower diagonal wrought-iron knee-brace & inner C-volute (x=4..10, y=8..15)
    for d in range(7):
        c.px(4 + d, 14 - d, kur[1])
        c.px(4 + d, 13 - d, stl[3])
    c.px(5, 10, kur[3])
    c.px(6, 10, kur[3])
    c.px(6, 11, kur[2])

    # Two brass/iron hanging chain links (x=11 and x=24, y=8..10)
    for cx_link in (11, 24):
        c.px(cx_link, 8, stl[4])
        c.px(cx_link, 9, yel[5])
        c.px(cx_link, 10, org[3])

    # --- 3) Hanging Scalloped Wooden "Three Broomsticks" Signboard (x=7..28, y=10..29) ---
    # Non-rectangular stepped arched top + scalloped pendant bottom silhouette!
    c.rect(11, 10, 24, 11, dkw[0])
    c.rect(8, 11, 27, 27, dkw[0])
    c.rect(7, 13, 28, 25, dkw[0])
    c.rect(11, 27, 24, 28, dkw[0])
    c.rect(16, 28, 19, 29, dkw[0])     # carved bottom pendant drop finial

    # 2px 3/4 Sunlit Oak Top Rim & Carved Golden-Oak Frame
    c.hline(12, 23, 10, ced[5])
    c.hline(9, 26, 11, ced[5])
    c.rect(8, 12, 27, 26, wod[3])
    c.vline(8, 12, 25, ced[4])
    c.hline(12, 23, 27, wod[2])
    c.hline(17, 18, 28, ced[4])

    # Gilded brass inner fillet + deep forest-green painted tavern sign field (x=9..26, y=13..25)
    c.frame(9, 12, 26, 25, yel[3])
    c.rect(10, 13, 25, 24, mid[0])
    c.rect(11, 13, 24, 18, mid[1])

    # Iconic Painted "Three Broomsticks" Tavern Emblem (3 upright golden brooms at x=12, 17, 22)
    for bx in (12, 17, 22):
        # Polished cedar broomstick shaft (y=14..19)
        c.vline(bx, 14, 19, ced[5])
        c.px(bx, 14, ced[6])
        # Golden brass binding band (y=20)
        c.hline(bx - 1, bx + 1, 20, yel[5])
        # Flared golden straw bristle tail (y=21..24)
        c.rect(bx - 1, 21, bx + 1, 23, strw[4])
        c.vline(bx - 1, 21, 23, strw[5])
        c.px(bx, 22, wod[3])           # bristle texture groove
        c.hline(bx - 1, bx + 1, 24, strw[3])

    # Tiny warm golden lantern-star glints between broom handles
    c.px(15, 15, cre[6])
    c.px(20, 15, yel[5])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w02-pub-crate-bt (2x2 = 32x32, Class A)
# Weathered wooden delivery crates packed with empty green glass butterbeer
# bottles.
# ---------------------------------------------------------------------------
def _draw_crate_bottle_neck(c: Canvas, x: int, y_lip: int) -> None:
    """Draw a 2px-wide empty green glass butterbeer bottle neck poking out of a crate cell."""
    grn = R["green"]
    fol = R["foliage"]
    whi = R["white"]
    cre = R["cream"]

    c.px(x, y_lip, whi[6])             # crisp glass mouth glint
    c.px(x + 1, y_lip, grn[4])
    c.px(x, y_lip + 1, grn[4])
    c.px(x + 1, y_lip + 1, grn[2])
    c.px(x, y_lip + 2, cre[5])         # paper neck ring
    c.px(x + 1, y_lip + 2, fol[2])
    c.rect(x, y_lip + 3, x + 1, y_lip + 4, grn[2])


def make_pub_crate_bt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    grn = R["green"]
    mid = R["midori"]
    fol = R["foliage"]
    cre = R["cream"]
    whi = R["white"]
    yel = R["yellow"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 28, 30, 30, asp[0])

    # --- 1) Lower Wide Weathered Slatted Delivery Crate (x=2..23, y=14..28) ---
    c.rect(2, 14, 23, 28, dkw[0])

    # Exposed right 3/4 open top compartment of lower crate (x=17..22, y=14..18)
    c.rect(17, 15, 22, 18, dkw[1])
    c.hline(17, 22, 14, ced[4])
    c.vline(22, 14, 18, wod[3])
    c.hline(18, 22, 18, ced[5])        # front rim of lower crate
    # 2 green bottles poking out of exposed right cells of lower crate!
    _draw_crate_bottle_neck(c, 19, 12)
    _draw_crate_bottle_neck(c, 21, 14)

    # Slatted weathered wooden front face of lower crate (x=3..22, y=19..27)
    for sy0, sy1, col_hi, col_mid in (
        (19, 20, ced[4], wod[3]),
        (22, 23, wod[4], stn[3]),
        (25, 27, ced[3], wod[2]),
    ):
        c.rect(3, sy0, 22, sy1, col_mid)
        c.hline(3, 18, sy0, col_hi)
    # Dark 1px slat gaps at y=21 & y=24 revealing green bottle glass inside!
    for gy in (21, 24):
        c.hline(3, 22, gy, dkw[1])
        for gx in (6, 11, 16, 20):
            c.px(gx, gy, grn[2])
    # Recessed hand-hold slot in middle slat
    c.rect(10, 22, 14, 23, dkw[1])

    # Vertical corner battens & riveted iron corner straps on lower crate
    c.vline(3, 19, 27, ced[4])
    c.vline(22, 19, 27, wod[2])
    for cy_iron in (19, 27):
        c.hline(2, 4, cy_iron, kur[3])
        c.px(3, cy_iron, stl[4])
        c.hline(21, 23, cy_iron, kur[2])

    # --- 2) Upper Offset Stacked Bottle Crate (x=3..18, y=4..18) ---
    c.rect(3, 7, 18, 18, dkw[0])
    # 6px deep 3/4 Open Top Rim & Partitioned Cell Grid (x=3..18, y=7..12)
    c.rect(4, 8, 17, 11, dkw[1])
    c.hline(4, 17, 7, ced[4])          # rear rim
    c.vline(4, 7, 12, ced[5])          # left rim
    c.vline(17, 7, 12, wod[3])         # right rim
    # Wooden cell dividers (3x2 grid)
    c.vline(8, 8, 11, wod[3])
    c.vline(13, 8, 11, wod[3])
    c.hline(4, 17, 9, wod[2])

    # 6 Empty Emerald-Green Glass Butterbeer Bottles packed in upper crate (breaking top silhouette!)
    # Back row (y_lip=4..5)
    _draw_crate_bottle_neck(c, 5, 4)
    _draw_crate_bottle_neck(c, 10, 5)
    _draw_crate_bottle_neck(c, 15, 4)
    # Front row (y_lip=6..7)
    _draw_crate_bottle_neck(c, 6, 6)
    _draw_crate_bottle_neck(c, 11, 7)
    _draw_crate_bottle_neck(c, 14, 6)

    # Re-affirm crisp sunlit front crate top lip in front of bottle bases (y=12)
    c.hline(4, 17, 12, ced[5])

    # Upper crate slatted front face (y=13..17)
    c.hline(4, 17, 13, wod[4])
    c.hline(4, 17, 14, ced[3])
    c.hline(4, 17, 15, dkw[1])         # slat gap
    c.px(6, 15, grn[3])
    c.px(11, 15, grn[3])
    c.px(15, 15, grn[2])
    c.hline(4, 17, 16, wod[3])
    c.hline(4, 17, 17, wod[2])
    # Iron corner straps on upper crate
    for cy_iron in (12, 17):
        c.hline(3, 4, cy_iron, kur[3])
        c.hline(17, 18, cy_iron, kur[2])
    c.hline(3, 18, 18, dkw[0])         # 1px contact shadow onto lower crate

    # --- 3) Two Loose Empty Green Glass Butterbeer Bottles Beside Crate (x=24..29, y=17..29) ---
    # Bottle A (taller emerald bottle at x=24..26, y=17..28)
    c.px(25, 17, whi[6])
    c.vline(25, 18, 20, grn[3])
    c.rect(24, 21, 26, 27, grn[2])
    c.vline(24, 21, 27, grn[4])        # sunlit left glass highlight
    c.vline(26, 21, 27, fol[1])        # dark right glass shade
    c.hline(24, 25, 24, cre[5])        # weathered parchment butterbeer label
    c.px(25, 25, yel[4])
    c.hline(24, 26, 28, grn[0])

    # Bottle B (slightly offset front-right bottle at x=27..29, y=19..29)
    c.px(28, 19, mid[7])
    c.vline(28, 20, 22, mid[4])
    c.rect(27, 23, 29, 28, mid[3])
    c.vline(27, 23, 28, mid[5])
    c.vline(29, 23, 28, mid[1])
    c.px(28, 26, cre[4])
    c.hline(27, 29, 29, mid[0])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w02-pub-bar-cnt", 4, 2, "Class A", make_pub_bar_cnt),
    ("wz-w02-pub-back-bar", 4, 3, "Class A", make_pub_back_bar),
    ("wz-w02-pub-keg-rack", 3, 2, "Class A", make_pub_keg_rack),
    ("wz-w02-pub-booth", 3, 2, "Class A", make_pub_booth),
    ("wz-w02-pub-round-tb", 2, 2, "Class A", make_pub_round_tb),
    ("wz-w02-pub-hearth", 3, 3, "Class A", make_pub_hearth),
    ("wz-w02-pub-dartboard", 2, 2, "Class A (hang)", make_pub_dartboard),
    ("wz-w02-pub-inn-desk", 3, 2, "Class A", make_pub_inn_desk),
    ("wz-w02-pub-signpost", 2, 2, "Class A (hang)", make_pub_signpost),
    ("wz-w02-pub-crate-bt", 2, 2, "Class A", make_pub_crate_bt),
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
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W02 Diagon Alley & Hogsmeade Shops - Batch w02_b06 Pub, Inn, Bar, Kegs & Hearth (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        # Checkerboard stage sized to 4x sprite (clear of bottom footer & 1x inset)
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        # 16px tile grid lines (at 4x = 64px)
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        # Labels
        short_id = item_id.replace("wz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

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
