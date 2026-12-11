#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b06.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b06
Title: 전통 시장·정육점·철물점·전파사 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban RPG top-down (distinct top plane + front face, moody overcast top-left light)
"""
from __future__ import annotations

import json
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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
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


# ---------------------------------------------------------------------------
# 1. oz-w01-mkt-hdw — 48x48px (3x3, Class A)
# 도끼·빠루·망치 걸린 철물점 공구 진열벽 — Hardware store pegboard stocked
# with crowbars, axes, flashlights, and chains.
# ---------------------------------------------------------------------------
def make_mkt_hdw() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]
    tel = R["teal"]
    wht = R["white"]
    gls = R["glass"]

    # Grounded contact shadow along base
    c.ellipse(23.5, 44.5, 22.0, 2.6, ink[0])
    c.hline(3, 44, 45, kur[0])

    # --- Top 3/4 Overhang Header Shelf & Stock (x=2..45, y=2..10) ---
    c.rect(2, 4, 45, 10, ink[0])
    # 3/4 Top plane of steel header rack (y=5..7)
    c.rect(3, 5, 44, 7, tel[2])
    c.hline(3, 44, 5, tel[4])
    c.vline(3, 5, 8, tel[3])
    # Header front lip (y=8..9) with faded Korean hardware sign strip
    c.hline(3, 44, 8, tel[1])
    c.hline(3, 44, 9, kur[1])
    c.rect(17, 7, 30, 9, blu[2])
    for sx in (19, 21, 24, 26, 28):
        c.px(sx, 8, wht[5])

    # Supplies stacked on top header shelf (y=1..6):
    # Left: Blue metal tool chest (x=5..13, y=2..6)
    c.rect(5, 2, 13, 6, ink[0])
    c.rect(6, 3, 12, 4, blu[4])
    c.rect(6, 5, 12, 5, blu[2])
    c.px(9, 4, stl[5])  # latch
    # Right-top: Coiled yellow poly rope & red WD-40 spray cans (x=33..43, y=1..6)
    c.ellipse(36.0, 4.0, 3.2, 2.2, ink[0])
    c.ellipse(36.0, 4.0, 2.3, 1.4, cha[7])
    c.px(36, 4, ink[1])
    for cx_can, can_col in ((40, red[3]), (42, blu[3])):
        c.rect(cx_can, 2, cx_can + 1, 6, ink[0])
        c.px(cx_can, 2, red[4])
        c.vline(cx_can, 3, 5, can_col)

    # --- Main Vertical Pegboard Wall & Angle-Iron Side Frames (x=3..44, y=10..33) ---
    c.rect(3, 10, 44, 33, ink[0])
    # Left & right slotted steel posts
    for px_post in (4, 43):
        c.vline(px_post, 10, 33, stl[2])
        for py in range(12, 33, 3):
            c.px(px_post, py, kur[0])
    # Perforated hardboard backing (x=5..42, y=11..32)
    c.rect(5, 11, 42, 32, yel[3])
    c.hline(5, 42, 11, yel[1])  # shadow cast by header overhang
    c.vline(5, 11, 32, yel[4])
    c.vline(42, 11, 32, yel[2])
    # Crisp perforated pegboard dot grid
    for py in range(13, 32, 3):
        for px_h in range(7, 41, 3):
            c.px(px_h, py, wod[2])

    # --- Hanging Survival & Hardware Tools on Peg Hooks ---
    # 1) Fire / Wood-splitting Axe on left (x=6..12, y=12..30)
    c.px(9, 12, stl[5])  # peg hook
    # Curved hickory wooden handle
    c.vline(9, 13, 29, ink[0])
    c.vline(10, 13, 29, cha[6])
    c.vline(11, 16, 28, cha[4])
    c.px(10, 29, cha[5])
    # Axe head (x=6..12, y=13..18): red painted poll + gleaming steel curved bit
    c.rect(6, 13, 12, 17, ink[0])
    c.rect(9, 14, 11, 16, red[3])
    c.px(10, 14, red[4])
    c.vline(7, 13, 17, stl[5])
    c.vline(6, 13, 17, stl[6])  # sharp beveled edge
    c.px(8, 15, stl[4])

    # 2) Heavy Red/Steel Hooked Crowbar (빠루, x=14..18, y=12..31)
    c.px(16, 12, stl[5])
    # Swan-neck curved claw top (x=14..18, y=13..16)
    c.hline(15, 17, 13, stl[5])
    c.px(14, 14, stl[6])
    c.px(14, 15, stl[4])
    c.px(18, 14, red[3])
    # Shaft (red painted middle, bare forged steel chisel bottom)
    for py in range(15, 28):
        c.px(16, py, ink[0])
        c.px(17, py, red[3] if py <= 25 else stl[4])
    c.px(17, 18, red[4])
    c.px(17, 28, stl[5])
    c.px(16, 29, stl[6])
    c.px(16, 30, stl[4])

    # 3) Claw Hammer (top-center, x=20..25, y=12..22) & Pipe Wrench (lower-center, y=23..31)
    # Claw hammer
    c.hline(20, 25, 13, stl[4])
    c.px(20, 14, stl[5])  # curved claw
    c.rect(23, 13, 25, 14, stl[5])  # striking face
    c.vline(22, 14, 21, cha[6])
    c.vline(23, 15, 21, kur[1])  # rubberized grip bottom
    # Heavy orange/steel pipe wrench below hammer
    c.rect(20, 23, 24, 25, stl[4])
    c.px(21, 24, ink[0])  # jaw gap
    c.vline(22, 25, 31, aka[4])
    c.vline(23, 25, 31, aka[2])

    # 4) Industrial Yellow/Black Flashlight (x=27..31, y=12..20) & Hand Saw (x=27..33, y=21..31)
    # Flashlight hanging vertically lens-up
    c.rect(27, 13, 31, 15, kur[1])
    c.hline(28, 30, 13, gls[6])  # reflector lens glint
    c.rect(28, 16, 30, 20, cha[7])
    c.vline(30, 16, 20, cha[5])
    c.px(29, 17, red[3])  # power switch
    # Hand saw below
    c.rect(28, 21, 31, 23, aka[5])  # D-grip orange handle
    c.px(29, 22, yel[3])  # finger hole
    for py in range(24, 32):
        c.px(28, py, stl[5])
        c.px(29, py, stl[4])
        c.px(30, py, stl[6] if py % 2 == 0 else yel[2])  # serrated teeth

    # 5) Heavy Galvanized Steel Chains hanging on right (x=34..41, y=12..31)
    for cx_ch, len_y in ((35, 30), (39, 28)):
        c.px(cx_ch, 12, red[4])  # red vinyl peg hook tip
        for py in range(13, len_y):
            if py % 3 == 1:
                c.px(cx_ch - 1, py, stl[4])
                c.px(cx_ch, py, ink[0])
                c.px(cx_ch + 1, py, stl[2])
            elif py % 3 == 2:
                c.px(cx_ch - 1, py, stl[5])
                c.px(cx_ch, py, ink[0])
                c.px(cx_ch + 1, py, stl[3])
            else:
                c.px(cx_ch, py, stl[5])
    # Looping chain connecting the two hooks
    c.hline(36, 38, 25, stl[4])
    c.px(37, 26, stl[5])

    # --- Lower 3/4 Hardware Parts Counter & Storage Bins (x=2..45, y=32..44) ---
    c.rect(2, 32, 45, 44, ink[0])
    # 3/4 Top divided parts tray plane (y=33..37)
    c.rect(3, 33, 44, 37, stl[3])
    c.hline(3, 44, 33, stl[5])
    # 4 open hardware bins on counter top
    bins = [
        (5, 13, stl[5], stl[2]),    # silver bolts & washers
        (15, 23, cha[6], cha[4]),   # brass screws / copper fittings
        (25, 33, blu[4], blu[2]),   # blue PVC tape rolls
        (35, 42, wht[5], red[3]),   # cotton work gloves (목장갑) with red wrist band
    ]
    for bx0, bx1, hi_c, lo_c in bins:
        c.rect(bx0, 34, bx1, 36, kur[1])
        for bx in range(bx0 + 1, bx1):
            c.px(bx, 35, hi_c if (bx % 2 == 0) else lo_c)
            c.px(bx, 36, lo_c)

    # Front vertical steel cabinet face with 3 drawers (y=38..43)
    c.rect(3, 38, 44, 43, tel[1])
    c.hline(3, 44, 38, stl[4])  # counter front edge rim
    for dx0, dx1 in ((5, 16), (18, 29), (31, 42)):
        c.rect(dx0, 39, dx1, 42, tel[2])
        c.hline(dx0, dx1, 39, tel[3])
        c.hline(dx0 + 4, dx1 - 4, 40, stl[5])  # chrome drawer pull
        c.px(dx0 + 1, 41, wht[4])  # small drawer index label
    # Rust smudge near bottom right corner
    c.px(41, 43, cha[3])
    c.px(42, 43, aka[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-mkt-meat — 48x32px (3x2, Class A)
# 정육점 유리 냉장 쇼케이스·도마 — Dimly lit butcher glass display counter
# beside a heavy stained chopping block.
# ---------------------------------------------------------------------------
def make_mkt_meat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    pnk = R["pink"]
    red = R["red"]
    mapl = R["maple"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    grn = R["green"]
    aka = R["aka"]

    # Grounded shadows under showcase & round chopping block
    c.ellipse(17.5, 28.0, 16.0, 2.5, ink[0])
    c.ellipse(39.0, 28.0, 7.2, 2.4, ink[0])

    # --- Left: Dimly Lit Refrigerated Butcher Glass Display Counter (x=2..32, y=4..28) ---
    c.rect(2, 4, 32, 28, ink[0])

    # 3/4 Top Stainless Steel Service Shelf (x=3..31, y=5..8)
    c.rect(3, 5, 31, 8, stl[5])
    c.hline(3, 31, 5, stl[6])
    c.vline(3, 5, 8, stl[6])
    c.hline(3, 31, 8, stl[3])

    # Small digital butcher scale & pink wrapping paper on top shelf
    # Scale on left-top (x=5..11, y=2..6)
    c.rect(5, 3, 11, 6, ink[0])
    c.rect(6, 4, 10, 5, crm[4])
    c.hline(6, 10, 3, stl[6])  # weighing platter
    c.px(7, 5, grn[4])         # glowing green LED weight digits
    c.px(8, 5, grn[5])
    # Stack of butcher wrapping sheets on right-top (x=22..29, y=5..7)
    c.rect(22, 5, 29, 7, pnk[5])
    c.hline(22, 29, 7, pnk[3])

    # --- Refrigerated Glass Showcase Cavity (x=3..31, y=9..19) ---
    # Deep cold dark interior
    c.rect(4, 9, 30, 18, gls[0])
    # Iconic Korean butcher pinkish-magenta fluorescent tube glow under top hood (y=9..10)
    c.hline(5, 29, 9, pnk[4])
    c.hline(7, 27, 10, pnk[2])
    c.px(12, 9, pnk[5])
    c.px(22, 9, pnk[5])

    # Slanted stainless meat trays inside showcase (y=13..18)
    # Tray 1 (left, x=5..12): Marbled pork belly strips (삼겹살)
    c.rect(5, 13, 12, 17, stl[3])
    for mx in range(6, 12):
        c.px(mx, 14, red[3] if mx % 2 == 0 else pnk[5])
        c.px(mx, 15, pnk[4] if mx % 2 == 0 else red[2])
        c.px(mx, 16, red[3])
    # Tray 2 (center, x=14..21): Rib cuts & blood-stained bone tips
    c.rect(14, 13, 21, 17, stl[3])
    c.rect(15, 14, 20, 16, red[2])
    c.px(16, 14, wht[5])  # rib bone ends
    c.px(18, 14, wht[5])
    c.px(20, 14, wht[5])
    c.hline(15, 19, 15, pnk[4])
    # Tray 3 (right, x=23..29): Dark aged beef / organ cuts + green plastic parsley garnish
    c.rect(23, 13, 29, 17, stl[3])
    c.rect(24, 14, 28, 16, mapl[2])
    c.px(25, 14, red[4])
    c.px(27, 15, red[3])
    c.px(13, 15, grn[3])  # green plastic grass divider between trays
    c.px(13, 16, grn[4])
    c.px(22, 15, grn[3])
    c.px(22, 16, grn[4])

    # Glass front framing & diagonal condensation/reflection streaks
    c.vline(3, 9, 19, stl[4])
    c.vline(31, 9, 19, stl[2])
    c.hline(3, 31, 19, stl[4])  # chrome lower glass rail
    # Diagonal specular glass glints
    c.line(7, 11, 10, 14, gls[5])
    c.line(8, 11, 11, 14, cwh[5])
    c.line(24, 11, 26, 13, gls[4])
    # Smudged dark blood handprint/streak inside right glass
    c.px(27, 12, red[1])
    c.px(27, 13, red[2])

    # --- Lower Compressor & Enamel Base Cabinet (x=3..31, y=20..27) ---
    c.rect(3, 20, 31, 27, crm[3])
    c.hline(3, 31, 20, crm[4])
    c.hline(3, 31, 27, stl[1])  # dark kickplate
    c.vline(31, 20, 27, crm[1])
    # Left dark compressor ventilation louvers (x=5..12, y=21..25)
    c.rect(5, 21, 12, 25, kur[1])
    for ly in (22, 24):
        c.hline(6, 11, ly, stl[2])
    # Power switch & thermostat dial (x=14..16, y=22..24)
    c.px(14, 22, red[4])
    c.px(16, 22, kur[1])
    # Red faded Korean butcher lettering plaque ("정육") on front right (x=19..28, y=21..25)
    c.rect(19, 21, 28, 25, wht[5])
    c.hline(20, 23, 22, red[3])
    c.hline(25, 27, 22, red[3])
    c.hline(20, 27, 24, red[2])
    # Rust & grime stains along lower seam
    c.px(13, 26, cha[3])
    c.px(18, 26, mapl[1])

    # --- Right: Heavy Blood-Stained Round Wooden Chopping Block & Cleaver (x=33..46, y=5..28) ---
    # Three stout wooden legs below drum (y=21..28)
    for lx, col_hi, col_lo in ((34, wod[4], wod[2]), (39, wod[3], wod[1]), (43, wod[2], wod[1])):
        c.rect(lx, 21, lx + 2, 28, ink[0])
        c.vline(lx + 1, 22, 27, col_hi)
        c.px(lx + 1, 27, col_lo)

    # Thick cylindrical cross-cut log body (x=33..45, y=12..22)
    for y in range(13, 22):
        c.px(33, y, ink[0])
        c.px(45, y, ink[0])
        for x in range(34, 45):
            if x <= 36:
                col = cha[5]
            elif x <= 39:
                col = cha[6]
            elif x <= 42:
                col = cha[4]
            else:
                col = cha[3]
            c.px(x, y, col)
    c.hline(34, 44, 22, ink[0])
    # Heavy rusted iron tension hoop wrapped around mid-block (y=17..18)
    c.hline(33, 45, 17, stl[2])
    c.hline(34, 44, 18, kur[1])
    c.px(36, 17, stl[4])
    c.px(41, 17, aka[3])  # rivet rust

    # 3/4 Elliptical End-Grain Wood Top Surface (cx=39.0, cy=12.5, rx=6.2, ry=3.0)
    c.ellipse(39.0, 12.5, 6.2, 3.0, ink[0])
    c.ellipse(39.0, 12.5, 5.2, 2.2, ced[5])
    c.ellipse_ring(39.0, 12.5, 3.8, 1.5, 2.2, 0.8, ced[3])
    # Deep soaked crimson blood stain in center chopping hollow & dripping down front
    c.ellipse(39.0, 12.5, 2.6, 1.1, red[1])
    c.px(38, 12, red[2])
    c.px(40, 13, mapl[2])
    c.vline(38, 15, 19, red[1])  # dried blood trickle down block front
    c.px(38, 16, red[2])

    # Heavy Rectangular Butcher Cleaver Embedded Upright in Block (x=37..43, y=5..12)
    c.rect(37, 6, 42, 11, ink[0])
    c.rect(38, 7, 41, 10, stl[5])
    c.hline(38, 41, 7, stl[6])   # top spine glint
    c.px(38, 8, kur[1])          # hanging hole in cleaver corner
    c.px(39, 10, red[2])         # blood on embedded blade edge
    # Wooden cleaver handle sticking out top-right (x=42..45, y=5..7)
    c.rect(42, 5, 45, 7, ink[0])
    c.hline(42, 44, 6, wod[5])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-mkt-veg — 48x32px (3x2, Class A)
# 시장 야채·배추·무 쌓인 파란 천막 좌판 — Traditional market vegetable stand
# piled with napa cabbages, radishes, and baskets.
# ---------------------------------------------------------------------------
def make_mkt_veg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]
    mid = R["midori"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    wod = R["wood"]
    red = R["red"]
    aka = R["aka"]
    con = R["concrete"]

    # Grounded contact shadow beneath stall legs & front basket
    c.ellipse(23.5, 27.8, 22.0, 2.8, ink[0])

    # --- Under-Stall Supports: Concrete Blocks & Wooden Crate Legs (y=23..28) ---
    for lx in (4, 21, 39):
        c.rect(lx, 23, lx + 4, 28, ink[0])
        c.rect(lx + 1, 24, lx + 3, 27, con[2])
        c.px(lx + 1, 25, con[4])
    # Slatted wooden pallet crate stored beneath stall center (x=10..20, y=24..27)
    c.rect(10, 24, 20, 27, ink[0])
    c.hline(11, 19, 25, cha[4])
    c.hline(11, 19, 26, wod[2])

    # --- Iconic Korean Blue Poly Tarp Draped Market Stall Deck (x=2..45, y=11..25) ---
    c.rect(2, 12, 45, 24, ink[0])
    # 3/4 Top slanted blue tarp table surface (y=13..19)
    c.rect(3, 13, 44, 19, blu[3])
    c.hline(3, 44, 13, blu[4])
    # Draped front blue tarp skirt with ruffled folds (y=20..24)
    for x in range(3, 45):
        wave = (x // 3) % 2
        bot = 24 if wave == 0 else 23
        for y in range(20, bot + 1):
            if y == 20:
                col = blu[4] if wave == 0 else blu[3]
            elif y == bot:
                col = ink[0]
            else:
                col = blu[2] if (x % 3 != 2) else blu[1]
            c.px(x, y, col)
    # Tarp corner grommets & white poly tie cord
    c.px(4, 21, wht[5])
    c.px(43, 21, wht[5])

    # --- Left Pile: Plump Korean Napa Cabbages (배추, x=3..20, y=5..19) ---
    def draw_cabbage(cx_cab: int, cy_cab: int, orient: int) -> None:
        # orient 0: root left-front, leafy crown right-back; orient 1: upright/angled
        c.ellipse(cx_cab, cy_cab, 4.8, 3.4, fol[0])
        c.ellipse(cx_cab, cy_cab, 3.9, 2.6, grn[3])
        # Ruffled outer green leaf ribs
        c.px(cx_cab + 1, cy_cab - 2, grn[4])
        c.px(cx_cab + 2, cy_cab - 1, grn[4])
        c.px(cx_cab + 2, cy_cab + 1, fol[3])
        if orient == 0:
            # Pale yellow-white crunchy stalk base facing front-left
            c.ellipse(cx_cab - 1.8, cy_cab + 0.4, 2.0, 1.6, yel[5])
            c.px(cx_cab - 2, cy_cab, wht[6])
            c.px(cx_cab - 1, cy_cab + 1, lwn[5])
        else:
            c.ellipse(cx_cab, cy_cab + 0.8, 2.0, 1.4, yel[5])
            c.px(cx_cab, cy_cab - 1, grn[5])
            c.px(cx_cab - 1, cy_cab, lwn[4])

    # Back row cabbages
    draw_cabbage(8, 9, 1)
    draw_cabbage(15, 9, 0)
    # Front row cabbages
    draw_cabbage(7, 15, 0)
    draw_cabbage(14, 15, 0)
    # Top pyramid cabbage
    draw_cabbage(11, 11, 0)

    # --- Center Pile: Shallow Red Tray Stacked with Korean White Radishes (무, x=19..33, y=6..19) ---
    # Red plastic market tray rim visible under radishes (x=19..32, y=13..19)
    c.rect(19, 13, 32, 19, red[0])
    c.rect(20, 14, 31, 18, red[3])
    c.hline(20, 31, 18, red[2])

    def draw_radish(rx: int, ry: int) -> None:
        # Plump white cylinder root (left) + pale green neck + leafy green tuft (right)
        c.rect(rx - 1, ry - 1, rx + 5, ry + 2, ink[0])
        # White root half
        c.rect(rx, ry, rx + 2, ry + 1, wht[6])
        c.hline(rx, rx + 2, ry + 1, cwh[4])
        # Pale green upper shoulder (무청 밑동)
        c.px(rx + 3, ry, mid[6])
        c.px(rx + 3, ry + 1, mid[5])
        # Leafy green radish greens tuft
        c.px(rx + 4, ry - 1, grn[4])
        c.px(rx + 4, ry, grn[3])
        c.px(rx + 5, ry, fol[3])
        c.px(rx + 5, ry + 1, grn[2])

    draw_radish(21, 9)
    draw_radish(25, 8)
    draw_radish(20, 13)
    draw_radish(25, 13)
    draw_radish(22, 11)

    # --- Right Cluster: Woven Bamboo Baskets of Red Peppers & Scallions (x=33..44, y=6..19) ---
    # Back basket with green scallions / garlic chives (x=34..43, y=6..13)
    c.ellipse(38.5, 10.5, 4.8, 2.8, wod[0])
    c.ellipse(38.5, 10.5, 3.9, 2.0, cha[5])
    # Scallion stalks sticking out diagonally
    for sx_off in range(35, 43):
        c.px(sx_off, 8, grn[4] if sx_off % 2 == 0 else fol[4])
        c.px(sx_off, 9, grn[3])
    c.hline(35, 37, 10, wht[6])  # white scallion roots

    # Front round woven bamboo basket overflowing with red chili peppers (고추 바구니, x=33..44, y=12..19)
    c.ellipse(38.5, 15.8, 5.5, 3.3, wod[0])
    c.ellipse(38.5, 15.8, 4.6, 2.5, cha[6])
    c.hline(35, 42, 17, cha[4])  # woven rim texture
    # Heap of glossy red chili peppers & a few green peppers
    for px_p, py_p, col_p in (
        (36, 14, red[4]), (37, 14, red[3]), (38, 13, red[4]), (39, 14, aka[4]),
        (40, 14, red[3]), (41, 15, red[4]), (36, 15, red[2]), (38, 15, red[5]),
        (40, 15, grn[4]), (37, 16, red[3]), (39, 16, red[2]),
    ):
        c.px(px_p, py_p, col_p)

    # Handwritten Cardboard Price Sign Stuck in Front Center ("2000", x=22..28, y=18..22)
    c.rect(22, 18, 28, 22, ink[0])
    c.rect(23, 19, 27, 21, cha[7])
    c.px(24, 20, red[3])
    c.px(26, 20, red[3])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-mkt-elec — 48x48px (3x3, Class A)
# 오래된 전파사 고장난 TV·라디오 선반 — Cluttered repair-shop shelf stacked
# with vintage radios, batteries, and tangled wires.
# ---------------------------------------------------------------------------
def make_mkt_elec() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    tel = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    wod = R["wood"]
    wht = R["white"]

    # Grounded contact shadow beneath rack & spilling wires
    c.ellipse(23.5, 44.5, 22.0, 2.8, ink[0])

    # --- 3-Tier Slotted Steel Angle-Iron Rack Frame (x=3..44, y=6..45) ---
    # Back vertical steel posts (x=6, x=41)
    for bx in (6, 41):
        c.vline(bx, 7, 43, stl[1])

    # Helper to draw a 3/4 shelf deck at given y_top
    def draw_shelf_deck(y_top: int) -> None:
        c.rect(3, y_top, 44, y_top + 4, ink[0])
        # 3/4 plywood/steel shelf surface (3px deep)
        c.rect(4, y_top + 1, 43, y_top + 2, wod[4])
        c.hline(4, 43, y_top + 1, wod[5])
        # Front slotted angle-iron crossbar (1px)
        c.hline(4, 43, y_top + 3, stl[3])
        for hx in range(6, 42, 4):
            c.px(hx, y_top + 3, kur[0])

    # Bottom shelf (y=40..44), Middle shelf (y=27..31), Top shelf (y=14..18)
    draw_shelf_deck(40)
    draw_shelf_deck(27)
    draw_shelf_deck(14)

    # --- Top Tier (y=1..15): Vintage Bulky CRT TV + Boombox Radio + Batteries ---
    # 1) CRT Television Set on top-left (x=5..22, y=3..15)
    # Rabbit-ear V-antenna above TV (y=1..3)
    c.line(12, 3, 9, 1, stl[4])
    c.line(14, 3, 18, 1, stl[5])
    c.px(9, 1, red[4])
    c.px(18, 1, red[4])
    # 3/4 TV cabinet housing
    c.rect(5, 3, 22, 15, ink[0])
    c.rect(6, 4, 21, 5, kur[4])   # 3/4 top plastic casing
    c.hline(6, 21, 4, kur[5])
    c.rect(6, 6, 21, 14, kur[2])  # front bezel
    # Curved dark glass CRT tube (x=7..17, y=7..13)
    c.rect(7, 7, 17, 13, gls[1])
    c.hline(8, 16, 7, gls[0])
    # Eerie faint standby scanline / reflection glint on CRT glass
    c.line(8, 8, 10, 10, gls[5])
    c.hline(10, 14, 10, tel[3])
    c.px(12, 10, tel[5])
    # Rotary VHF/UHF channel knobs & speaker grille on right of TV (x=18..20)
    c.px(19, 8, crm[5])
    c.px(19, 10, crm[4])
    c.px(19, 13, red[4])  # standby LED

    # 2) Vintage Silver Boombox Radio (x=24..35, y=6..15)
    c.line(26, 6, 33, 2, stl[5])  # telescoping whip antenna
    c.rect(24, 6, 35, 15, ink[0])
    c.hline(25, 34, 7, stl[5])    # top carry handle & top face
    c.rect(25, 8, 34, 14, stl[4])
    # Twin dark round speaker cones
    c.rect(25, 10, 27, 13, kur[1])
    c.px(26, 11, stl[2])
    c.rect(32, 10, 34, 13, kur[1])
    c.px(33, 11, stl[2])
    # Tuning dial scale & cassette deck center
    c.hline(28, 31, 9, yel[5])
    c.px(29, 9, red[4])
    c.rect(28, 11, 31, 13, kur[2])

    # 3) Heavy Dry-Cell Lantern Batteries on top-right (x=36..42, y=8..15)
    c.rect(36, 8, 42, 15, ink[0])
    c.rect(37, 9, 41, 10, red[4])   # red top cap
    c.px(38, 8, stl[6])             # spring terminal
    c.px(40, 8, stl[6])
    c.rect(37, 11, 41, 14, cha[7])  # yellow battery jacket
    c.hline(37, 41, 12, blu[3])

    # --- Middle Tier (y=18..28): Oscilloscope + Green PCB + Wood Radio ---
    # 1) Analog Oscilloscope / Diagnostic Meter (x=6..17, y=19..28)
    c.rect(6, 19, 17, 28, ink[0])
    c.hline(7, 16, 20, crm[4])
    c.rect(7, 21, 16, 27, crm[3])
    # Glowing green phosphor CRT scope grid (x=8..12, y=22..25)
    c.rect(8, 22, 12, 25, fol[1])
    c.px(8, 24, grn[4])
    c.px(9, 23, grn[5])
    c.px(10, 24, grn[5])
    c.px(11, 23, grn[4])
    c.px(12, 24, grn[4])
    # Scope dials & red/black probe jacks
    c.px(14, 22, kur[1])
    c.px(15, 22, kur[1])
    c.px(14, 25, red[4])
    c.px(15, 25, kur[0])

    # 2) Exposed Green PCB Circuit Board & Soldering Stand (x=18..29, y=21..28)
    c.rect(18, 22, 28, 28, ink[0])
    c.rect(19, 23, 27, 27, fol[3])
    c.px(20, 24, kur[1])   # IC chip
    c.px(21, 24, kur[1])
    c.px(24, 24, blu[4])   # electrolytic capacitor
    c.px(25, 25, cha[7])   # brass trace/heatsink
    c.px(22, 26, red[4])
    # Angled soldering pencil resting in stand (x=26..29, y=19..24)
    c.line(29, 19, 26, 23, aka[5])
    c.px(25, 24, stl[6])

    # 3) Vintage Walnut Tabletop Radio & Component Drawer Box (x=30..41, y=19..28)
    c.rect(30, 19, 41, 28, ink[0])
    c.hline(31, 40, 20, cha[5])
    c.rect(31, 21, 40, 27, cha[3])
    c.rect(32, 22, 36, 25, yel[4])  # woven speaker cloth
    for sx_g in (33, 35):
        c.vline(sx_g, 22, 25, cha[4])
    c.rect(37, 22, 39, 23, yel[5])  # glowing dial
    c.px(38, 25, crm[5])

    # --- Bottom Tier (y=31..41): Car Battery + Parts Box + Tangled Wire Coils ---
    # 1) Cardboard Spare Parts Box stuffed with tubes & cables (x=6..18, y=32..41)
    c.rect(6, 32, 18, 41, ink[0])
    c.rect(7, 33, 17, 35, wod[2])   # open box interior
    c.px(9, 33, gls[5])             # glass vacuum tube
    c.px(11, 33, red[4])
    c.px(14, 33, stl[5])
    c.px(15, 34, cha[7])
    c.rect(7, 36, 17, 40, cha[5])   # cardboard front
    c.hline(7, 17, 36, cha[6])
    c.hline(9, 15, 38, cha[3])

    # 2) Heavy Black Car/Backup Battery (x=20..30, y=33..41)
    c.rect(20, 33, 30, 41, ink[0])
    c.rect(21, 34, 29, 35, kur[3])
    c.px(22, 33, red[4])            # positive red terminal cap
    c.px(28, 33, blu[4])            # negative blue terminal cap
    c.rect(21, 36, 29, 40, kur[1])
    c.rect(23, 37, 27, 39, cha[7])  # yellow hazard label on battery
    c.px(25, 38, red[3])

    # 3) Coiled Copper & Insulated Wires on Bottom Right (x=31..41, y=33..41)
    c.ellipse_ring(36.0, 37.0, 4.5, 3.0, 1.8, 1.0, aka[4])
    c.ellipse_ring(36.0, 36.5, 3.8, 2.4, 1.8, 1.0, aka[6])
    c.px(33, 38, blu[4])
    c.px(39, 38, red[4])

    # --- Front Vertical Slotted Angle-Iron Posts & Spilling Tangled Wires ---
    for fx in (3, 43):
        c.vline(fx, 7, 45, ink[0])
        c.vline(fx + 1 if fx == 3 else fx - 1, 7, 45, stl[3])
        for hy in range(9, 45, 3):
            c.px(fx + 1 if fx == 3 else fx - 1, hy, stl[1])
        # Rubber floor foot
        c.rect(fx, 44, fx + 1 if fx == 3 else fx, 45, kur[1])

    # Tangled red/yellow/black jumper cables drooping over middle & bottom shelf lips!
    c.line(14, 26, 17, 31, red[4])
    c.line(17, 31, 19, 29, red[3])
    c.line(28, 39, 31, 45, kur[1])
    c.line(31, 45, 35, 44, cha[7])
    c.line(34, 40, 37, 45, blu[4])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-mkt-lock — 48x32px (3x2, Class A)
# 열쇠 복사기·자물쇠 진열 열쇠가게 작업대 — Compact locksmith bench with
# key-cutting machine and hanging brass key blanks.
# ---------------------------------------------------------------------------
def make_mkt_lock() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    tel = R["teal"]
    blu = R["blue"]
    cha = R["cha"]
    yel = R["yellow"]
    aka = R["aka"]
    red = R["red"]
    wod = R["wood"]
    ced = R["cedar"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded contact shadow beneath workbench
    c.ellipse(23.5, 28.0, 22.0, 2.6, ink[0])

    # --- Back-Right Key Display Board & Hanging Brass Key Blanks (x=23..44, y=2..14) ---
    c.rect(23, 2, 44, 14, ink[0])
    # Top mini sign header ("열쇠 · 도장", y=3..5)
    c.rect(24, 3, 43, 5, blu[3])
    c.hline(24, 43, 3, blu[4])
    for sx in (26, 28, 31, 35, 38, 40):
        c.px(sx, 4, cha[7] if sx < 33 else wht[6])
    c.px(33, 4, red[4])

    # Dark backing board with rows of gleaming brass & nickel key blanks (y=6..13)
    c.rect(24, 6, 43, 13, kur[1])
    # Upper row of hanging brass/silver key blanks
    for kx in range(25, 43, 3):
        is_brass = (kx % 2 == 1)
        hi = cha[7] if is_brass else stl[6]
        lo = cha[5] if is_brass else stl[4]
        c.px(kx, 7, hi)       # key bow (head)
        c.px(kx + 1, 7, lo)
        c.px(kx, 8, lo)
        c.px(kx, 9, hi)       # key blade
    # Lower row: Heavy brass & steel padlocks (자물쇠)
    for px_pad, body_hi, body_lo in ((26, cha[7], cha[5]), (31, cha[6], cha[4]), (36, stl[5], stl[3]), (40, red[4], red[2])):
        c.px(px_pad, 10, stl[5])          # shackle loop
        c.px(px_pad + 1, 10, stl[4])
        c.rect(px_pad, 11, px_pad + 1, 12, body_hi)
        c.px(px_pad + 1, 12, body_lo)

    # --- Main 3/4 Locksmith Workbench Top (x=2..45, y=12..19) ---
    c.rect(2, 12, 45, 19, ink[0])
    # Heavy oil-stained wooden tabletop (x=3..44, y=13..17)
    c.rect(3, 13, 44, 17, ced[4])
    c.hline(3, 44, 13, ced[5])
    c.vline(3, 13, 17, ced[5])
    c.hline(3, 44, 18, wod[2])  # thick front wood edge
    # Dark machine oil stain & glittering brass filings under cutter
    c.ellipse(14.0, 15.5, 6.0, 1.5, wod[2])
    c.px(12, 16, cha[7])
    c.px(15, 16, cha[7])
    c.px(17, 15, cha[6])

    # --- Front-Left Centerpiece: Electric Key-Cutting Machine (열쇠 복사기, x=5..21, y=5..16) ---
    # Base casting bolted to table (x=5..20, y=11..15)
    c.rect(5, 11, 20, 15, ink[0])
    c.rect(6, 12, 19, 14, tel[2])
    c.hline(6, 19, 12, tel[3])
    # Left electric motor housing cylinder (x=5..11, y=6..12)
    c.rect(5, 6, 11, 12, ink[0])
    c.rect(6, 7, 10, 8, tel[4])
    c.rect(6, 9, 10, 11, tel[3])
    c.px(7, 8, red[4])  # red toggle switch
    # Spinning grinding cutter wheel & safety hood in middle (x=11..14, y=5..11)
    c.rect(11, 5, 14, 11, ink[0])
    c.hline(12, 13, 6, aka[5])   # orange/red wheel guard cap
    c.vline(12, 7, 10, stl[6])   # gleaming rotary cutter disc
    c.vline(13, 7, 10, stl[4])
    # Dual brass key clamping vises & handwheel on right of machine (x=15..20, y=7..13)
    c.rect(15, 7, 19, 12, ink[0])
    c.rect(16, 8, 18, 10, stl[4])
    c.px(16, 9, cha[7])          # clamped brass master key
    c.px(18, 9, cha[7])          # clamped blank key
    # Right feed crank wheel (x=20..21, y=8..11)
    c.vline(20, 8, 11, kur[1])
    c.px(21, 9, stl[5])

    # Small red stamp-carving ink pad (인주) & brass lock cylinder on center bench (x=23..32, y=13..16)
    c.rect(24, 14, 27, 16, ink[0])
    c.rect(25, 14, 26, 15, red[4])  # vermilion stamp pad
    c.rect(29, 14, 32, 16, cha[6])  # brass mortise cylinder
    c.px(30, 15, kur[0])

    # --- Front Cabinet Body: Tool Drawers + Glass Lock Showcase + Sign (x=3..44, y=19..28) ---
    c.rect(3, 19, 44, 28, ink[0])
    c.rect(4, 20, 43, 27, blu[2])
    c.hline(4, 43, 27, kur[1])

    # Left bank of steel locksmith pin/part drawers (x=5..17, y=20..26)
    for dy in (20, 24):
        c.rect(5, dy, 17, dy + 2, stl[3])
        c.hline(5, 17, dy, stl[4])
        c.hline(9, 13, dy + 1, kur[1])  # handle

    # Center bold yellow/red "열쇠" plaque (x=19..27, y=20..26)
    c.rect(19, 20, 27, 26, cha[7])
    c.frame(19, 20, 27, 26, red[3])
    # Iconic key silhouette painted on yellow sign
    c.rect(21, 22, 22, 24, ink[0])
    c.hline(23, 25, 23, ink[0])
    c.px(25, 24, ink[0])

    # Right mini glass display window showing boxed door deadbolts (x=29..42, y=20..26)
    c.rect(29, 20, 42, 26, gls[1])
    c.frame(29, 20, 42, 26, stl[4])
    c.rect(31, 22, 34, 25, stl[5])   # silver digital doorlock / deadbolt sample
    c.px(32, 23, kur[1])
    c.rect(36, 22, 40, 25, cha[6])   # boxed brass lockset
    c.line(30, 21, 32, 23, gls[5])   # glass reflection

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-mkt-rice — 48x32px (3x2, Class A)
# 방앗간 쌀가마니·고춧가루 통 진열대 — Stacked grain sacks and red-lidded
# plastic pepper bins on wooden duckboards.
# ---------------------------------------------------------------------------
def make_mkt_rice() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    yel = R["yellow"]
    cha = R["cha"]
    strw = R["straw"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    mapl = R["maple"]
    grn = R["green"]
    stl = R["steel"]

    # Grounded contact shadow beneath wooden duckboard pallet
    c.ellipse(23.5, 28.0, 22.5, 2.8, ink[0])

    # --- Wooden Slatted Duckboard Pallet (나무 평상/파렛트, x=2..45, y=21..28) ---
    c.rect(2, 21, 45, 28, ink[0])
    # 3/4 Top wooden slats with dark gaps
    c.rect(3, 22, 44, 25, flw[4])
    c.hline(3, 44, 22, flw[5])
    for sy in (23, 25):
        for sx in range(4, 44, 6):
            c.px(sx, sy, wod[1])  # plank joint nail
    c.hline(4, 43, 24, wod[1])    # slat gap shadow
    # Front timber runner skirt & pallet feet openings (y=26..27)
    c.hline(3, 44, 26, flw[2])
    c.hline(3, 44, 27, wod[1])
    for gap_x in (10, 11, 12, 22, 23, 24, 34, 35, 36):
        c.px(gap_x, 27, ink[0])

    # --- Left Half: Stacked Grain/Rice Sacks & Open Rice Burlap Bag (x=3..26, y=5..24) ---
    # 1) Bottom horizontal plump woven poly/burlap rice sack (x=3..24, y=16..23)
    c.ellipse(13.5, 19.5, 10.5, 3.8, wod[0])
    c.ellipse(13.5, 19.5, 9.5, 2.9, yel[4])
    c.hline(6, 21, 18, yel[5])
    c.hline(6, 21, 21, yel[2])
    # Traditional green & red Korean rice sack printed band ("신동진쌀")
    c.hline(8, 19, 19, grn[3])
    c.hline(10, 17, 20, red[3])
    # Tied sack ears at left & right ends
    c.px(3, 19, yel[4])
    c.px(24, 19, yel[3])

    # 2) Second horizontal grain sack stacked behind/top-left (x=4..22, y=10..17)
    c.ellipse(13.0, 13.5, 9.0, 3.5, wod[0])
    c.ellipse(13.0, 13.5, 8.0, 2.6, cha[6])
    c.hline(7, 19, 12, cha[7])
    c.hline(9, 17, 14, grn[2])

    # 3) Upright Rolled-Cuff Burlap Sack Brimming with White Polished Rice (x=12..25, y=6..23)
    # Sack lower belly
    c.ellipse(18.5, 16.5, 6.5, 6.2, wod[0])
    for y in range(11, 22):
        for x in range(13, 25):
            dx = (x - 18.5) / 5.7
            dy = (y - 16.5) / 5.4
            if dx * dx + dy * dy <= 1.0:
                col = cha[6] if x <= 17 else (cha[5] if x <= 21 else cha[3])
                if (x + y) % 3 == 0 and y >= 14:
                    col = cha[4]  # burlap weave texture
                c.px(x, y, col)
    # Rolled-down burlap collar rim at top (cx=18.5, cy=10.5, rx=6.0, ry=2.8)
    c.ellipse(18.5, 10.5, 6.2, 2.9, wod[0])
    c.ellipse(18.5, 10.5, 5.3, 2.1, cha[7])
    # Mounded gleaming white rice grains inside open cuff (cx=18.5, cy=9.8)
    c.ellipse(18.5, 9.8, 4.4, 1.8, wht[5])
    c.ellipse(18.0, 9.3, 3.0, 1.2, wht[6])
    c.px(20, 10, crm[4])
    c.px(16, 10, crm[5])
    # Wooden square grain measure / metal scoop (되박/주걱) resting in rice mound (x=19..23, y=5..9)
    c.rect(19, 6, 22, 9, ink[0])
    c.rect(20, 7, 21, 8, stl[5])
    c.px(22, 5, ced[5])  # wooden scoop handle

    # --- Right Half: Red-Lidded Plastic Korean Gochugaru Pepper Bins (x=26..44, y=5..24) ---
    # 1) Tall cylindrical translucent-white mill bin with snap-on red lid (x=26..37, y=5..23)
    c.rect(26, 7, 37, 23, ink[0])
    for y in range(9, 23):
        for x in range(27, 37):
            # Translucent plastic drum: lower half shows deep crimson chili powder level inside!
            if y >= 13:
                col = red[3] if x <= 30 else (red[2] if x <= 34 else mapl[2])
                # Milky translucent plastic sheen overlay on left highlight
                if x in (28, 29):
                    col = red[4]
            else:
                col = crm[5] if x <= 30 else (crm[4] if x <= 34 else crm[2])
            c.px(x, y, col)
    # Snap-on bright red ribbed plastic lid in 3/4 view (x=26..37, y=5..9)
    c.ellipse(31.5, 7.2, 5.8, 2.3, red[0])
    c.ellipse(31.5, 7.2, 4.9, 1.6, red[4])
    c.hline(28, 33, 6, red[5])
    c.rect(30, 5, 33, 6, red[5])  # top molded lid grip handle
    # Taped white paper label on drum front ("태양초", x=29..34, y=14..18)
    c.rect(29, 14, 34, 18, wht[6])
    c.hline(30, 33, 15, red[3])
    c.hline(30, 32, 17, ink[1])

    # 2) Front-Right Open/Ajar Red Chili Powder Tub (x=35..44, y=11..24)
    c.rect(35, 12, 44, 24, ink[0])
    for y in range(14, 24):
        for x in range(36, 44):
            col = crm[4] if x <= 39 else crm[2]
            if y >= 16:
                col = mapl[4] if x <= 39 else mapl[2]
            c.px(x, y, col)
    # 3/4 Open red rim filled with vivid crimson gochugaru chili powder!
    c.ellipse(39.5, 13.0, 4.8, 2.2, red[0])
    c.ellipse(39.5, 13.0, 4.0, 1.5, red[4])
    c.ellipse(39.5, 13.0, 3.1, 1.1, mapl[4])
    c.px(38, 13, red[5])
    c.px(40, 12, stl[6])  # stainless scoop handle tip peeking out
    c.px(41, 11, stl[5])

    # Tiny spilled red chili powder & white rice specks on wooden duckboard
    c.px(35, 24, red[3])
    c.px(36, 25, mapl[4])
    c.px(19, 23, wht[6])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-mkt-cloth — 48x32px (3x2, Class A)
# 시장 의류·작업복·장화 걸린 천막 행거 — Market garment stall hung with
# padded work jackets and rubber rain boots below.
# ---------------------------------------------------------------------------
def make_mkt_cloth() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    brk = R["brick"]
    mos = R["moss"]
    mid = R["midori"]
    cha = R["cha"]
    aka = R["aka"]
    wod = R["wood"]

    # Grounded contact shadow under rolling rack & boot shelf
    c.ellipse(23.5, 28.0, 22.0, 2.6, ink[0])

    # --- Galvanized Steel Frame Uprights & Caster Feet (x=3..44, y=7..28) ---
    for px_pole in (4, 43):
        c.vline(px_pole, 7, 27, ink[0])
        c.vline(px_pole + 1 if px_pole == 4 else px_pole - 1, 7, 27, stl[4])
        # Small caster wheel at base
        c.rect(px_pole - 1, 27, px_pole + 1, 28, kur[1])
        c.px(px_pole, 27, stl[5])

    # --- Top 3/4 Striped Market Tarp Canopy Valence (x=2..45, y=2..8) ---
    c.rect(2, 2, 45, 8, ink[0])
    for x in range(3, 45):
        band = (x // 4) % 3
        if band == 0:
            c_top, c_lip = blu[4], blu[2]
        elif band == 1:
            c_top, c_lip = cwh[5], cwh[3]
        else:
            c_top, c_lip = red[4], red[2]
        # 3/4 Sloped awning top plane (y=3..5)
        c.px(x, 3, c_top)
        c.px(x, 4, c_top)
        c.px(x, 5, c_lip)
        # Scalloped front valence flap (y=6..7)
        c.px(x, 6, c_lip)
        if (x // 2) % 2 == 0:
            c.px(x, 7, c_lip)
        else:
            c.px(x, 7, ink[0])

    # Chrome horizontal garment crossbar (x=5..42, y=8..9)
    c.hline(5, 42, 8, ink[0])
    c.hline(5, 42, 9, stl[5])

    # --- 4 Hanging Padded Korean Market Work Jackets on Hangers (y=9..21) ---
    def draw_jacket(jx0: int, jx1: int, col_hi: RGBA, col_mid: RGBA, col_lo: RGBA, accent: RGBA | None = None, quilted: bool = False) -> None:
        mid_x = (jx0 + jx1) // 2
        c.px(mid_x, 9, stl[6])  # wire hanger hook
        c.rect(jx0, 10, jx1, 20, ink[0])
        # Shoulders & torso
        for y in range(11, 20):
            for x in range(jx0 + 1, jx1):
                if x <= jx0 + 2:
                    col = col_hi
                elif x == mid_x:
                    col = ink[1]  # front zipper seam
                elif x >= jx1 - 2:
                    col = col_lo
                else:
                    col = col_mid
                if quilted and (x + y) % 2 == 0 and x != mid_x:
                    col = col_hi if x < mid_x else col_lo
                c.px(x, y, col)
        # Collar
        c.hline(mid_x - 1, mid_x + 1, 10, kur[2])
        if accent is not None:
            c.hline(jx0 + 1, jx1 - 1, 14, accent)  # reflective or chest stripe

    # 1) Olive-green quilted liner jacket (깔깔이, x=6..14)
    draw_jacket(6, 14, mid[5], mid[4], mid[2], quilted=True)
    # 2) Navy-blue padded worker parka with silver reflective band (x=15..23)
    draw_jacket(15, 23, blu[3], nav[3], nav[1], accent=cwh[5])
    # 3) Burgundy/maroon fleece market vest/jumper (x=24..32)
    draw_jacket(24, 32, red[4], brk[4], brk[2], quilted=False)
    # 4) Hi-vis amber/orange utility rain jacket with reflective stripe (x=33..41)
    draw_jacket(33, 41, cha[7], aka[5], aka[3], accent=wht[6])

    # Price tag dangling from second jacket sleeve
    c.rect(19, 16, 20, 18, wht[6])
    c.px(19, 17, red[3])

    # --- Lower Shoe/Boot Display Shelf with Rubber Rain Boots & Work Gloves (x=5..42, y=22..28) ---
    c.rect(5, 23, 42, 27, ink[0])
    c.rect(6, 24, 41, 26, wod[4])
    c.hline(6, 41, 24, wod[5])

    # Pairs of glossy Korean rubber market boots (고무장화, y=20..26)
    def draw_boot_pair(bx: int, hi: RGBA, mid_c: RGBA, lo: RGBA) -> None:
        for off in (0, 3):
            x = bx + off
            c.rect(x, 20, x + 2, 26, ink[0])
            c.vline(x + 1, 21, 24, mid_c)
            c.px(x + 1, 21, hi)          # white/light cuff trim or glossy shaft highlight
            c.hline(x, x + 1, 25, hi)    # boot toe
            c.px(x + 2, 25, lo)

    # Black fishmonger boots (x=7..12)
    draw_boot_pair(7, kur[4], kur[2], kur[1])
    # Red market ajumma rubber boots (x=15..20)
    draw_boot_pair(15, red[4], red[3], red[1])
    # Blue rubber boots (x=23..28)
    draw_boot_pair(23, blu[4], blu[3], blu[1])

    # Bundle of white Korean cotton work gloves (목장갑, red wrist band!) on right of lower shelf (x=32..40, y=21..26)
    c.rect(32, 21, 40, 26, ink[0])
    c.rect(33, 22, 39, 25, wht[5])
    c.hline(33, 39, 22, wht[6])
    c.vline(38, 22, 25, red[4])  # iconic red elastic wrist hem of 목장갑!
    c.vline(39, 22, 25, red[3])
    c.hline(33, 39, 24, cha[6])  # yellow binding band

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-mkt-scale — 32x32px (2x2, Class A)
# 시장 빨간 바구니 달린 스프링 저울 — Hanging spring scale over a weathered
# stall counter with plastic bags.
# ---------------------------------------------------------------------------
def make_mkt_scale() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    wht = R["white"]
    blu = R["blue"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    gls = R["glass"]

    # Grounded contact shadow beneath weathered wooden stall counter
    c.ellipse(15.5, 28.0, 13.5, 2.6, ink[0])

    # --- Overhead Galvanized Steel Pipe Hanging Frame (x=4..25, y=2..19) ---
    # Left upright steel post rising out of counter back-left (x=5..6, y=2..19)
    c.rect(5, 2, 7, 19, ink[0])
    c.vline(6, 3, 18, stl[4])
    # Top horizontal pipe arm extending right (x=5..23, y=2..4)
    c.rect(5, 2, 23, 4, ink[0])
    c.hline(6, 22, 3, stl[5])
    # Corner gusset brace
    c.px(8, 5, stl[3])
    c.px(7, 6, stl[3])
    # Top S-hook at x=16, y=4..5
    c.px(16, 4, stl[6])
    c.px(16, 5, stl[4])

    # --- Classic Korean Round Dial Hanging Spring Scale (x=12..20, y=5..13) ---
    c.ellipse(16.0, 9.0, 4.4, 4.2, ink[0])
    c.ellipse(16.0, 9.0, 3.5, 3.3, tel[3])       # painted green-teal scale rim
    c.ellipse(16.0, 9.0, 2.5, 2.4, wht[6])       # white dial face
    # Dial tick dots & red weight needle pointing diagonally
    c.px(16, 7, kur[2])
    c.px(14, 9, kur[2])
    c.px(18, 9, kur[2])
    c.px(16, 9, red[3])
    c.px(17, 10, red[4])

    # Twin steel chains suspending the red weighing pan (y=13..16)
    c.line(15, 13, 12, 16, stl[4])
    c.line(17, 13, 20, 16, stl[5])

    # --- Lower Weathered Wooden Stall Counter (drawn before basket bottom overlap, x=3..28, y=18..28) ---
    c.rect(3, 18, 28, 28, ink[0])
    # 3/4 Top wooden plank surface (x=4..27, y=19..22)
    c.rect(4, 19, 27, 22, ced[4])
    c.hline(4, 27, 19, ced[5])
    c.vline(4, 19, 22, ced[5])
    c.hline(5, 26, 21, wod[2])  # plank seam
    # Front slatted wooden stall apron (x=4..27, y=23..27)
    c.rect(4, 23, 27, 27, wod[3])
    c.hline(4, 27, 23, ced[3])
    for vx in range(8, 26, 4):
        c.vline(vx, 24, 27, wod[1])
    # Damp market water stain along bottom edge
    c.hline(5, 26, 27, wod[1])
    c.px(14, 26, gls[2])

    # --- Hanging Bright Red Round Plastic Weighing Basket (빨간 저울 바구니, x=10..22, y=15..20) ---
    c.ellipse(16.0, 17.8, 6.0, 2.8, red[0])
    c.ellipse(16.0, 17.8, 5.1, 2.0, red[3])
    c.ellipse(16.0, 17.0, 4.6, 1.5, red[4])
    c.hline(12, 18, 16, red[5])
    # Small bundle of fresh produce / shellfish inside red scale pan
    c.ellipse(16.0, 16.5, 2.8, 1.1, cha[6])
    c.px(15, 16, grn[4])
    c.px(17, 16, wht[6])

    # --- Hanging Black & Blue Market Plastic Bags (비닐봉지 묶음) on Right Corner Hook (x=22..28, y=19..27) ---
    # Black plastic shopping bags hanging off front-right nail
    c.px(25, 20, stl[6])  # nail head
    c.rect(23, 21, 27, 27, ink[0])
    c.rect(24, 21, 26, 26, kur[2])
    c.vline(24, 22, 25, kur[3])  # glossy plastic crinkle sheen
    # Blue plastic bags layered slightly left on counter top (x=20..24, y=19..22)
    c.rect(20, 19, 23, 21, blu[4])
    c.px(21, 19, blu[5])

    # Small utility box-cutter knife on left counter (x=7..10, y=20..21)
    c.hline(7, 9, 20, cha[7])
    c.px(10, 20, stl[6])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-mkt-cart — 32x32px (2x2, Class A)
# 시장 짐 실은 파란 철제 핸드카트 — Folded-handle blue steel flatbed market
# trolley piled with duct tape and canned boxes.
# ---------------------------------------------------------------------------
def make_mkt_cart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    blu = R["blue"]
    cha = R["cha"]
    wod = R["wood"]
    red = R["red"]
    wht = R["white"]
    gls = R["glass"]

    # Grounded contact shadow beneath 4 caster wheels
    c.ellipse(16.0, 28.0, 13.0, 2.5, ink[0])

    # --- 4 Swivel Caster Wheels Under Flatbed (y=23..29) ---
    # Rear wheels (slightly higher/darker: x=9, x=24)
    for rwx in (9, 24):
        c.rect(rwx, 23, rwx + 2, 26, ink[0])
        c.px(rwx + 1, 24, stl[3])
        c.px(rwx + 1, 25, kur[2])
    # Front wheels (x=6..8, x=21..23, y=24..28)
    for fwx in (6, 21):
        c.rect(fwx, 24, fwx + 3, 28, ink[0])
        c.hline(fwx + 1, fwx + 2, 24, stl[4])  # steel swivel fork
        c.rect(fwx + 1, 25, fwx + 2, 27, kur[2])
        c.px(fwx + 1, 26, stl[5])              # axle bolt

    # --- Iconic Korean Blue Ribbed Steel Flatbed Platform (파란 구루마, x=3..28, y=18..24) ---
    c.rect(3, 18, 28, 24, ink[0])
    # 3/4 Top blue non-slip ribbed deck surface (x=4..27, y=19..21)
    c.rect(4, 19, 27, 21, blu[3])
    c.hline(4, 27, 19, blu[4])
    for rx in range(5, 27, 2):
        c.px(rx, 20, blu[4])
    # Grey rubber perimeter bumper strip around deck edge (y=22..23)
    c.hline(4, 27, 22, stl[4])
    c.hline(4, 27, 23, blu[1])
    c.px(4, 22, stl[5])

    # --- Cargo Piled on Flatbed: Canned-Food Cartons, Tin Cans & Duct Tape (x=8..27, y=7..20) ---
    # 1) Large lower corrugated canned-goods box (x=9..26, y=12..20)
    c.rect(9, 12, 26, 20, wod[0])
    # 3/4 Top flaps
    c.rect(10, 13, 25, 15, cha[6])
    c.hline(10, 25, 13, cha[7])
    # Front face of cardboard carton with red/white canned food band
    c.rect(10, 16, 25, 19, cha[5])
    c.rect(12, 17, 18, 18, wht[5])
    c.hline(13, 17, 17, red[3])
    # Silver duct-tape sealing strip across carton top & front!
    c.hline(10, 25, 14, stl[5])
    c.vline(19, 13, 19, stl[5])

    # 2) Upper smaller box + stacked silver tin cans (x=11..20, y=7..13)
    c.rect(11, 7, 19, 13, wod[0])
    c.rect(12, 8, 18, 9, cha[7])
    c.rect(12, 10, 18, 12, cha[5])
    c.hline(13, 17, 11, blu[3])

    # Stacked metal ration cans on upper-right of cargo (x=20..25, y=8..13)
    for cx_can in (20, 23):
        c.rect(cx_can, 8, cx_can + 2, 13, ink[0])
        c.px(cx_can + 1, 8, stl[6])    # shiny tin lid
        c.px(cx_can + 1, 9, red[4])    # red can label
        c.px(cx_can + 1, 10, wht[5])
        c.px(cx_can + 1, 11, stl[4])

    # Two thick silver duct-tape rolls resting on front-right cargo (x=20..25, y=13..16)
    c.ellipse(22.5, 14.5, 2.5, 1.6, ink[0])
    c.ellipse(22.5, 14.5, 1.8, 1.0, stl[5])
    c.px(22, 14, cha[4])  # cardboard tape core

    # --- Folded Tubular Steel Push-Handle Bar Resting Angled Over Left Side (x=3..14, y=9..21) ---
    # Hinge bracket on left edge of blue deck (x=4..6, y=18..20)
    c.rect(4, 18, 6, 20, kur[1])
    c.px(5, 19, stl[5])
    # Folded U-bar tubular steel rails sloping from left hinge over left cargo edge
    c.line(4, 18, 11, 11, ink[0])
    c.line(5, 18, 12, 11, stl[5])
    c.line(5, 15, 12, 8, ink[0])
    c.line(6, 15, 13, 8, stl[6])
    # Cross-handle bar connecting the folded rails (x=11..14, y=8..11)
    c.line(12, 8, 13, 11, stl[5])
    c.px(13, 9, kur[2])  # black foam grip center

    # Yellow/black elastic bungee cord strapping cargo down to flatbed hooks!
    c.line(11, 21, 16, 7, cha[7])
    c.line(16, 7, 24, 21, cha[7])
    c.px(13, 16, kur[1])
    c.px(20, 14, kur[1])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-mkt-wet — 48x16px (3x1, Class C, decal)
# 시장 통로 배수 트렌치·젖은 시멘트(바닥) — Walkable wet grey market aisle
# concrete with slotted iron drainage grate.
# ---------------------------------------------------------------------------
def make_mkt_wet() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    stl = R["steel"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    grn = R["green"]
    mos = R["moss"]

    # Flat walkable Class C decal: organic irregular wet cement patch (NO rectangle border, NO drop shadow)
    # Tapered ragged perimeter across 48x16
    row_spans = {
        1: (7, 40),
        2: (4, 43),
        3: (2, 45),
        4: (1, 46),
        5: (1, 46),
        6: (0, 47),
        7: (0, 47),
        8: (0, 47),
        9: (0, 47),
        10: (1, 46),
        11: (1, 46),
        12: (2, 45),
        13: (4, 43),
        14: (8, 39),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            # Organic edge cutouts so silhouette feels naturally worn into market floor
            if y == 1 and (x in (11, 12, 26, 27, 35)):
                continue
            if y == 14 and (x in (13, 14, 28, 29, 36)):
                continue
            if x in (x0, x1) and (x + y) % 3 == 0:
                continue
            # Damp overcast concrete texture
            dist_center = abs(y - 7.5)
            if dist_center <= 4.0:
                col = pav[1] if (x + y) % 4 != 0 else pav[2]
            else:
                col = pav[2] if (x * 3 + y) % 5 != 0 else con[2]
            c.px(x, y, col)

    # Hairline concrete cracks & damp mossy grit along curb edges
    c.line(8, 2, 11, 4, asp[1])
    c.line(35, 11, 39, 13, asp[1])
    c.px(14, 4, mos[2])
    c.px(15, 4, mos[1])
    c.px(32, 11, mos[2])

    # --- Standing Dark Rain/Wash-Water Puddle Lapping Across Center-Right (x=18..38, y=2..13) ---
    c.ellipse(28.0, 8.0, 10.5, 4.8, asp[0])
    c.ellipse(28.0, 8.0, 8.8, 3.8, gls[1])
    c.ellipse(27.0, 7.5, 5.5, 2.3, gls[2])

    # --- Sunken Cast-Iron Slotted Market Drainage Trench Grate (x=4..43, y=5..10) ---
    # Beveled concrete trench curb lip (y=4 and y=11)
    c.hline(4, 43, 4, pav[3])
    c.hline(4, 43, 11, pav[0])
    # Outer recessed steel angle channel (x=4..43, y=5..10)
    c.rect(4, 5, 43, 10, ink[0])
    c.hline(4, 43, 5, stl[2])
    c.hline(4, 43, 10, kur[1])
    # Section divider joints at x=17 and x=30 (3 cast-iron grate plates)
    for jx in (4, 17, 30, 43):
        c.vline(jx, 5, 10, stl[3])

    # Rhythmic vertical drainage slots & wet iron grate ribs inside each plate
    for gx in range(5, 43):
        if gx in (17, 30):
            continue
        in_puddle = 20 <= gx <= 36
        if gx % 2 == 1:
            # Dark drainage slot opening
            for gy in range(6, 10):
                c.px(gx, gy, gls[0] if in_puddle else ink[0])
            # Center longitudinal tie-bar across slots at y=8
            c.px(gx, 8, stl[1] if not in_puddle else gls[2])
        else:
            # Raised cast-iron grate bar
            bar_top = gls[3] if in_puddle else stl[3]
            bar_mid = stl[2] if in_puddle else stl[4]
            c.px(gx, 6, bar_top)
            c.px(gx, 7, bar_mid)
            c.px(gx, 8, stl[2])
            c.px(gx, 9, kur[2])

    # Rust oxidation spots around grate bolts & wet water specular glints
    for rx_bolt, ry_bolt in ((6, 5), (16, 10), (18, 5), (31, 5), (41, 10)):
        c.px(rx_bolt, ry_bolt, cha[4])
    c.px(19, 6, aka[3])

    # Crisp wet reflections on submerged grate & puddle surface
    c.hline(24, 27, 6, gls[5])
    c.px(29, 7, gls[6])
    c.hline(31, 33, 11, gls[4])
    c.px(23, 3, gls[4])

    # Tiny wet crushed green cabbage leaf scrap caught against grate edge (authentic market detail!)
    c.px(11, 9, grn[2])
    c.px(12, 9, grn[3])
    c.px(12, 10, grn[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-mkt-hdw", 3, 3, "Class A", make_mkt_hdw),
    ("oz-w01-mkt-meat", 3, 2, "Class A", make_mkt_meat),
    ("oz-w01-mkt-veg", 3, 2, "Class A", make_mkt_veg),
    ("oz-w01-mkt-elec", 3, 3, "Class A", make_mkt_elec),
    ("oz-w01-mkt-lock", 3, 2, "Class A", make_mkt_lock),
    ("oz-w01-mkt-rice", 3, 2, "Class A", make_mkt_rice),
    ("oz-w01-mkt-cloth", 3, 2, "Class A", make_mkt_cloth),
    ("oz-w01-mkt-scale", 2, 2, "Class A", make_mkt_scale),
    ("oz-w01-mkt-cart", 2, 2, "Class A", make_mkt_cart),
    ("oz-w01-mkt-wet", 3, 1, "Class C (decal)", make_mkt_wet),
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
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b06 Korean Traditional Market Props (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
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
