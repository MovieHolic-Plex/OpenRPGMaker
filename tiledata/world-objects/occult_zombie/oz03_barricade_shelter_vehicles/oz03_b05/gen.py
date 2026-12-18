#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz03_b05.

World: occult_zombie / Wave: oz03_barricade_shelter_vehicles / Batch: oz03_b05
Title: 주유소·정비소·편의 휴게소 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban/highway RPG top-down (distinct top plane + front face, moody night/overcast top-left light)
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
# 1. oz-w03-gas-pump — 48x48px (3x3, Class A)
# 전원 끊긴 주유소 셀프 주유기 2연대 — Weathered red-and-white gas pump island
# with dangling nozzles and dark price LCD.
# ---------------------------------------------------------------------------
def make_gas_pump() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    crm = R["cream"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    yel = R["yellow"]

    # Grounded island contact shadow (y=44..47)
    c.ellipse(23.5, 44.5, 22.0, 2.6, ink[0])
    c.rect(4, 44, 43, 46, kur[0])
    c.hline(5, 42, 46, ink[0])

    # Concrete pump island curb (3/4 top deck y=37..41, front vertical curb y=42..45)
    c.rect(2, 38, 45, 44, ink[0])
    c.hline(4, 43, 37, ink[0])
    c.hline(4, 43, 45, ink[0])
    # Top concrete deck plane
    c.hline(4, 43, 38, con[4])
    c.rect(3, 39, 44, 40, con[3])
    c.hline(3, 44, 41, con[2])
    # Oil stains on concrete island deck
    c.rect(21, 39, 25, 40, pav[1])
    c.px(13, 40, pav[1])
    c.px(35, 39, pav[2])

    # Front curb face with chipped yellow-and-black hazard paint stripes
    for x in range(3, 45):
        stripe = ((x + 1) // 3) % 2 == 0
        if 4 <= x <= 43:
            c.px(x, 42, cha[6] if stripe else kur[2])
            c.px(x, 43, cha[5] if stripe else kur[1])
            c.px(x, 44, pav[2] if (x % 7 == 0) else (cha[3] if stripe else kur[0]))
        else:
            c.px(x, 42, con[2])
            c.px(x, 43, pav[2])
            c.px(x, 44, pav[1])

    def draw_dispenser(x0: int, is_left: bool) -> None:
        # Dispenser footprint x0..x0+16 (width 17), y=4..39
        x1 = x0 + 16
        # Outer dark outline
        c.rect(x0, 5, x1, 39, ink[0])
        c.hline(x0 + 1, x1 - 1, 4, ink[0])

        # 3/4 Top canopy cap plane (y=5..8)
        c.hline(x0 + 1, x1 - 1, 5, mpl[5])
        c.hline(x0 + 1, x1 - 1, 6, mpl[4])
        c.hline(x0 + 1, x1 - 1, 7, mpl[3])
        c.hline(x0 + 1, x1 - 1, 8, mpl[1])
        # Weathering / soot on canopy roof
        c.px(x0 + 3, 5, wht[5])
        c.px(x0 + 4, 5, mpl[5])
        c.px(x1 - 3, 6, mpl[2])
        c.px(x1 - 2, 7, cha[2])

        # Upper brand header fascia (y=9..12)
        c.rect(x0 + 1, 9, x1 - 1, 12, mpl[3])
        c.hline(x0 + 1, x1 - 1, 9, mpl[4])
        # White & orange Korean self-pump header stripe ("셀프")
        c.rect(x0 + 2, 10, x1 - 2, 11, wht[5])
        c.rect(x0 + 2, 10, x0 + 5, 11, cha[6])
        c.px(x0 + 7, 10, mpl[3])
        c.px(x0 + 9, 10, mpl[3])
        c.px(x0 + 11, 10, blu[3])
        c.px(x0 + 13, 10, blu[3])
        c.hline(x0 + 1, x1 - 1, 13, ink[0])

        # Main upper instrument housing (y=14..26): coolwhite sides + recessed dark steel bay
        c.rect(x0 + 1, 14, x1 - 1, 26, cwh[3])
        c.vline(x0 + 1, 14, 26, cwh[4])  # left highlight
        c.vline(x1 - 1, 14, 26, cwh[1])  # right shade

        # Recessed LCD & meter bezel (x0+3..x1-3, y=15..25)
        c.rect(x0 + 2, 15, x1 - 2, 25, stl[1])
        c.hline(x0 + 2, x1 - 2, 15, ink[0])
        # Dead dark price & liter LCD window (y=16..20)
        c.rect(x0 + 3, 16, x1 - 3, 20, gls[0])
        c.px(x0 + 4, 17, gls[2])  # dim glass reflection
        c.px(x0 + 5, 17, gls[1])
        if is_left:
            # Diagonal crack on LCD screen + faint ghost segment
            c.px(x0 + 7, 17, gls[3])
            c.px(x0 + 8, 18, gls[4])
            c.px(x0 + 9, 19, gls[2])
            c.px(x0 + 11, 18, red[1])
        else:
            # Taped "고장 / OUT" paper note stuck across right pump screen
            c.rect(x0 + 5, 17, x0 + 11, 20, crm[4])
            c.px(x0 + 5, 17, cha[5])  # masking tape corner
            c.px(x0 + 11, 17, cha[5])
            c.px(x0 + 7, 18, red[3])
            c.px(x0 + 9, 18, red[3])
            c.px(x0 + 8, 19, red[2])

        # Card reader, keypad & grade selector buttons (y=21..24)
        c.rect(x0 + 3, 22, x0 + 6, 24, stl[3])  # keypad
        c.px(x0 + 4, 23, stl[5])
        c.px(x0 + 5, 23, stl[5])
        c.rect(x0 + 8, 22, x0 + 10, 23, blu[3])  # card slot
        c.px(x0 + 9, 24, red[2])  # dead status LED
        # Grade nozzle boots on right side of bay
        c.rect(x1 - 4, 21, x1 - 3, 24, cha[6])  # yellow gasoline boot
        c.rect(x0 + 3, 21, x0 + 4, 21, tel[3])  # diesel accent

        c.hline(x0 + 1, x1 - 1, 26, stl[2])
        c.hline(x0 + 1, x1 - 1, 27, ink[0])

        # Lower cabinet door (y=28..38): weathered white upper + red lower skirt
        c.rect(x0 + 1, 28, x1 - 1, 32, cwh[3])
        c.vline(x0 + 1, 28, 32, cwh[4])
        c.vline(x1 - 1, 28, 32, cwh[1])
        c.hline(x0 + 2, x1 - 2, 32, cwh[2])
        # Red lower skirt (y=33..38)
        c.rect(x0 + 1, 33, x1 - 1, 38, mpl[3])
        c.vline(x0 + 1, 33, 38, mpl[4])
        c.vline(x1 - 1, 33, 38, mpl[1])
        c.hline(x0 + 2, x1 - 2, 38, mpl[1])
        # Cabinet seam, keyhole & louver slits
        c.frame(x0 + 3, 29, x1 - 3, 37, mpl[1] if not is_left else stl[2])
        c.px(x1 - 4, 31, stl[1])  # lock
        c.hline(x0 + 5, x1 - 5, 35, mpl[1])
        c.hline(x0 + 5, x1 - 5, 36, mpl[2])
        # Rust & grime streaks
        c.px(x0 + 4, 32, cha[3])
        c.px(x0 + 4, 33, cha[2])
        c.px(x1 - 3, 37, cha[1])

        # Pump base mounting plinth on island (y=39)
        c.hline(x0, x1, 39, kur[1])
        c.px(x0 + 1, 39, stl[2])
        c.px(x1 - 1, 39, ink[0])

    # Left and Right self-serve dispensers
    draw_dispenser(5, True)
    draw_dispenser(26, False)

    # Central steel conduit post / trash & fire-extinguisher box between pumps (x=22..25, y=24..39)
    c.rect(22, 24, 25, 39, ink[0])
    c.rect(23, 25, 24, 38, stl[2])
    c.vline(23, 25, 30, stl[4])
    c.rect(23, 31, 24, 37, red[2])  # small red fire extinguisher box highlight
    c.px(23, 32, wht[4])

    # Left hose looped safely in side holster (x=2..5, y=16..34)
    c.vline(4, 17, 23, stl[3])  # side nozzle cradle
    c.px(4, 18, cha[6])  # yellow nozzle handle holstered
    c.px(3, 19, cha[5])
    c.vline(2, 20, 31, kur[1])
    c.vline(3, 30, 33, kur[0])
    c.vline(4, 26, 32, ink[0])

    # Center dangling hose from left pump (x=21..25) dropping onto island & floor with spilled fuel!
    c.line(21, 18, 23, 27, ink[0])
    c.line(23, 27, 22, 39, kur[1])
    c.line(22, 39, 18, 43, ink[0])
    # Dropped metal trigger nozzle lying at bottom-center (x=15..20, y=41..44)
    c.rect(16, 42, 19, 43, red[3])  # red rubber nozzle guard
    c.px(17, 42, red[4])
    c.px(15, 43, stl[5])  # aluminum spout tip
    c.px(14, 43, stl[4])
    c.px(13, 44, tel[3])  # tiny iridescent fuel drip

    # Right pump loose black hose dangling off right side (x=42..46, y=16..42)
    c.px(43, 17, stl[4])
    c.vline(44, 18, 31, ink[0])
    c.vline(45, 23, 36, kur[1])
    c.line(45, 36, 42, 41, ink[0])
    # Dangling green/blue diesel nozzle hanging low near right curb
    c.rect(41, 40, 42, 42, tel[3])
    c.px(41, 43, stl[5])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w03-gas-sign — 32x64px (2x4, Class A)
# 불 꺼진 주유소 유가 전광판 토템 — Tall illuminated gas-station price pylon
# with flickering half-lit red digits.
# ---------------------------------------------------------------------------
def make_gas_sign() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    kaw = R["kawara"]
    cwh = R["coolwhite"]
    wht = R["white"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    blu = R["blue"]
    tel = R["teal"]
    mos = R["moss"]
    org = R["orange"]

    # Grounded elliptical shadow (y=58..62)
    c.ellipse(15.5, 59.5, 13.0, 3.0, ink[0])
    c.ellipse(15.5, 59.5, 10.0, 2.0, kur[0])

    # Concrete plinth base (x=5..26, y=52..60) with 3/4 top ledge
    c.rect(5, 53, 26, 59, ink[0])
    c.hline(6, 25, 52, ink[0])
    c.hline(7, 24, 60, ink[0])
    # Top 3/4 concrete ledge (y=53..54)
    c.hline(6, 25, 53, con[4])
    c.hline(6, 25, 54, con[3])
    # Front vertical concrete plinth face (y=55..59)
    for y in range(55, 60):
        for x in range(6, 26):
            sh = con[3] if x < 12 else (con[2] if x < 20 else pav[1])
            c.px(x, y, sh)
    # Anchor bolt plates & creeping moss on base
    c.px(8, 54, stl[1])
    c.px(23, 54, stl[1])
    c.rect(21, 57, 24, 59, mos[2])
    c.px(22, 58, mos[3])
    c.px(7, 58, cha[2])

    # Main Pylon Monolith Frame (x=6..25, y=3..53)
    c.rect(6, 4, 25, 52, ink[0])
    c.hline(7, 24, 3, ink[0])

    # 3/4 Top beveled aluminum/red pylon cap (y=4..7)
    c.hline(7, 24, 4, mpl[5])
    c.hline(7, 24, 5, mpl[4])
    c.hline(7, 24, 6, mpl[2])
    c.hline(7, 24, 7, ink[0])
    c.px(8, 4, wht[5])  # top-left sky glint

    # Vertical side structural extrusions (left lit x=7..8, right shaded x=23..24)
    for y in range(8, 52):
        c.px(7, y, kaw[4])
        c.px(8, y, kaw[3])
        c.px(23, y, kaw[2])
        c.px(24, y, kaw[1])

    # Upper Brand Lightbox (x=9..22, y=8..18)
    c.rect(9, 8, 22, 18, cwh[4])
    c.hline(9, 22, 8, wht[5])
    c.vline(22, 8, 18, cwh[2])
    # Shattered top-right corner of acrylic sign exposing dark LED ballast inside
    c.rect(18, 8, 22, 12, kur[0])
    c.px(19, 9, stl[3])
    c.px(20, 10, stl[2])
    c.line(17, 8, 22, 13, cwh[1])  # jagged acrylic fracture edge
    # Red & orange gas-flame emblem on left-center of sign
    c.ellipse(14.0, 13.0, 3.2, 3.2, mpl[3])
    c.ellipse(13.8, 12.6, 2.0, 2.2, cha[6])
    c.px(14, 12, cha[7])
    c.hline(10, 20, 17, blu[3])  # corporate blue underline bar
    c.hline(7, 24, 19, ink[0])

    # Dark LED Price Board Recessed Housing (x=9..22, y=20..43)
    c.rect(9, 20, 22, 43, stl[1])

    def draw_led_row(y0: int, tag_col: RGBA, digits: list[str]) -> None:
        # Row height 7px: y0..y0+6
        c.rect(9, y0, 11, y0 + 5, tag_col)  # Fuel grade color badge (휘발유/경유/LPG)
        c.px(10, y0 + 1, wht[4])
        c.px(10, y0 + 3, wht[3])
        # Dark LED matrix window (x=12..21, y=y0..y0+5)
        c.rect(12, y0, 21, y0 + 5, ink[0])
        c.hline(9, 22, y0 + 6, kaw[1])

        # 4 tiny 2x4 pixel 7-segment style digit slots at x=13, 15, 17, 19 (or 3 digits)
        xs = [13, 16, 19]
        for dx, mode in zip(xs, digits):
            if mode == "bright_1":
                c.vline(dx + 1, y0 + 1, y0 + 4, red[4])
                c.px(dx + 1, y0 + 2, red[5])
            elif mode == "bright_7":
                c.hline(dx, dx + 1, y0 + 1, red[5])
                c.vline(dx + 1, y0 + 1, y0 + 4, red[4])
            elif mode == "flicker_8":
                c.rect(dx, y0 + 1, dx + 1, y0 + 4, red[3])
                c.px(dx, y0 + 2, red[1])
                c.px(dx + 1, y0 + 1, red[5])
            elif mode == "half_5":
                c.hline(dx, dx + 1, y0 + 1, red[3])
                c.px(dx, y0 + 2, red[2])
                c.px(dx + 1, y0 + 3, red[4])
                c.px(dx, y0 + 4, red[1])
            elif mode == "dim_9":
                c.rect(dx, y0 + 1, dx + 1, y0 + 2, red[2])
                c.px(dx + 1, y0 + 3, red[1])
                c.px(dx + 1, y0 + 4, org[4])  # sparking short-circuit pixel!
            elif mode == "dead":
                c.vline(dx + 1, y0 + 1, y0 + 4, kur[1])

    # Row 1: Gasoline (red tag, flickering "1 7 8")
    draw_led_row(20, mpl[3], ["bright_1", "bright_7", "flicker_8"])
    # Row 2: Diesel (teal/blue tag, half-dead "dead 5 9")
    draw_led_row(28, tel[3], ["dead", "half_5", "dim_9"])
    # Row 3: Kerosene/LPG (amber tag, completely dead dark panel with crack)
    draw_led_row(36, cha[5], ["dead", "dead", "dead"])
    c.line(13, 37, 20, 41, stl[2])  # cracked glass across bottom row

    c.hline(7, 24, 43, ink[0])

    # Lower Service Panel & Open Junction Hatch (y=44..52)
    c.rect(9, 44, 22, 51, kaw[2])
    c.frame(10, 45, 21, 50, stl[1])
    # Slightly ajar service cover with dangling red/black wires
    c.rect(15, 46, 20, 49, kur[0])
    c.line(17, 47, 19, 53, red[3])  # dangling red live wire
    c.line(16, 47, 15, 52, ink[0])  # dangling black cable
    # Small yellow high-voltage triangle sticker on left door
    c.rect(11, 46, 13, 48, cha[6])
    c.px(12, 47, ink[0])
    # Rust streaks down onto plinth
    c.vline(10, 49, 52, cha[2])
    c.px(20, 51, cha[2])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w03-gas-tank — 32x32px (2x2, Class A)
# 비상 연료통·휘발유 빨간 제리캔 뭉치 — Cluster of red steel gasoline jerrycans
# beside a hand-crank fuel transfer hose.
# ---------------------------------------------------------------------------
def make_gas_tank() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    tar = R["tarmac"]
    stl = R["steel"]
    mpl = R["maple"]
    red = R["red"]
    brk = R["brick"]
    cha = R["cha"]
    wht = R["white"]
    tel = R["teal"]

    # Grounded dark oil stain & contact shadow (y=24..30)
    c.ellipse(15.5, 26.5, 13.5, 3.8, tar[0])
    c.ellipse(15.0, 27.0, 12.0, 2.8, ink[0])
    c.px(27, 28, tel[2])  # tiny spilled fuel sheen near hose nozzle
    c.px(28, 28, cha[5])

    # --- 1) Rear-Left Tall Weathered Crimson/Rust Jerrycan (x=3..13, y=5..24) ---
    c.rect(3, 6, 13, 24, ink[0])
    c.hline(4, 12, 5, ink[0])
    # 3/4 Top plane + triple carry handle (y=6..9)
    c.rect(4, 6, 12, 8, brk[4])
    c.hline(5, 11, 6, brk[5])
    c.hline(6, 10, 7, ink[0])  # handle cutout gap
    c.rect(4, 8, 5, 9, cha[6])  # brass/yellow spout cap on left
    # Front body (y=10..23)
    c.rect(4, 10, 12, 23, brk[3])
    c.vline(4, 10, 23, brk[4])
    c.vline(12, 10, 23, brk[1])
    # Stamped X rib
    c.line(5, 12, 10, 21, brk[1])
    c.line(10, 12, 5, 21, brk[4])

    # --- 2) Right Jerrycan Fitted with Hand-Crank Rotary Transfer Pump (x=15..26, y=8..27) ---
    c.rect(15, 9, 26, 26, ink[0])
    c.hline(16, 25, 8, ink[0])
    # 3/4 Top plane (y=9..12)
    c.rect(16, 9, 25, 12, mpl[4])
    c.hline(17, 24, 9, mpl[5])
    c.hline(16, 25, 12, ink[0])
    # Front vertical face (y=13..25)
    for y in range(13, 26):
        for x in range(16, 26):
            col = mpl[4] if x <= 17 else (mpl[3] if x <= 22 else mpl[1])
            c.px(x, y, col)
    # Recessed X-stiffener stamping on right jerrycan
    c.frame(17, 14, 24, 24, mpl[2])
    c.line(18, 15, 23, 23, mpl[1])
    c.line(23, 15, 18, 23, mpl[4])
    c.px(20, 19, mpl[5])  # center stamp boss

    # Vertical Hand-Crank Rotary Fuel Pump mounted into right can neck (x=18..25, y=1..11)
    c.vline(19, 3, 10, ink[0])
    c.vline(20, 2, 10, stl[5])  # standpipe riser
    c.vline(21, 3, 10, stl[2])
    # Round cast-iron rotary pump housing (x=18..23, y=3..7)
    c.ellipse(20.5, 5.0, 2.8, 2.6, ink[0])
    c.ellipse(20.5, 5.0, 1.9, 1.8, stl[3])
    c.px(20, 4, stl[5])
    # Hand crank arm & red wooden knob extending left-upward (x=15..19, y=2..5)
    c.line(19, 5, 16, 2, stl[5])
    c.rect(14, 1, 16, 2, cha[6])
    c.px(14, 2, cha[4])

    # Curved black rubber transfer hose arching from pump outlet (x=22,y=3) down right side (x=26..30, y=4..28)
    c.line(22, 3, 26, 4, stl[4])  # metal gooseneck outlet
    c.line(26, 4, 29, 10, ink[0])
    c.vline(29, 10, 22, kur[1])
    c.vline(28, 12, 24, ink[0])
    c.line(29, 22, 27, 27, kur[1])
    # Metal fuel nozzle resting on ground at bottom-right (x=25..28, y=26..28)
    c.px(27, 27, stl[5])
    c.px(26, 28, stl[6])

    # --- 3) Foreground Hero Bright-Red 20L Jerrycan (x=6..18, y=11..29) ---
    c.rect(6, 12, 18, 28, ink[0])
    c.hline(7, 17, 11, ink[0])
    c.hline(7, 17, 29, ink[0])
    # 3/4 Top plane with triple-bar handle & yellow screw cap (y=12..15)
    c.rect(7, 12, 17, 15, red[3])
    c.hline(8, 16, 12, red[4])
    c.hline(10, 15, 13, ink[0])  # handle slot
    c.hline(10, 15, 14, red[4])  # center grip bar
    # Screw filler cap on top-left corner of front can
    c.rect(7, 13, 9, 15, cha[6])
    c.px(8, 13, cha[7])
    c.hline(7, 17, 16, ink[0])

    # Front face of hero jerrycan (y=17..28)
    for y in range(17, 29):
        for x in range(7, 18):
            col = red[4] if x <= 8 else (red[3] if x <= 14 else mpl[2])
            c.px(x, y, col)
    # Embossed X-ribbed reinforcement & yellow hazard diamond sticker
    c.frame(8, 18, 16, 27, mpl[2])
    c.line(9, 19, 15, 26, mpl[1])
    c.line(15, 19, 9, 26, red[4])
    # Yellow/white flammable warning diamond in center
    c.rect(11, 21, 13, 23, cha[6])
    c.px(12, 21, red[3])  # flame tip inside sticker
    c.px(12, 22, wht[5])
    # Scuffs & rust along bottom rim
    c.px(8, 27, stl[4])
    c.px(15, 28, cha[2])
    c.px(16, 27, cha[1])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w03-gas-air — 32x32px (2x2, Class A)
# 주유소 타이어 공기주입기·진공청소기 — Coin-operated forecourt air-and-vacuum
# station with coiled black hose.
# ---------------------------------------------------------------------------
def make_gas_air() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    stl = R["steel"]
    blu = R["blue"]
    tel = R["teal"]
    wht = R["white"]
    cwh = R["coolwhite"]
    red = R["red"]
    cha = R["cha"]

    # Grounded contact shadow & concrete equipment pad (y=25..30)
    c.ellipse(15.5, 28.0, 14.0, 2.5, ink[0])
    c.rect(3, 25, 28, 28, ink[0])
    c.hline(4, 27, 25, con[4])
    c.hline(4, 27, 26, con[3])
    c.hline(4, 27, 27, pav[2])
    c.hline(4, 27, 28, pav[1])

    # --- Left Unit: Stainless & Blue Coin Vacuum Cleaner Cabinet (x=4..15, y=4..26) ---
    c.rect(4, 5, 15, 26, ink[0])
    c.hline(5, 14, 4, ink[0])
    # Domed blue 3/4 top hood (y=5..8)
    c.hline(5, 14, 5, blu[5])
    c.hline(5, 14, 6, blu[4])
    c.hline(5, 14, 7, blu[3])
    c.hline(5, 14, 8, ink[0])
    c.px(6, 5, wht[5])

    # Brushed stainless body (y=9..25)
    for y in range(9, 26):
        c.px(5, y, stl[4])
        c.px(6, y, stl[6])  # brushed highlight
        c.px(7, y, stl[5])
        c.px(8, y, stl[4])
        c.px(9, y, stl[4])
        c.px(10, y, stl[3])
        c.px(11, y, stl[3])
        c.px(12, y, stl[2])
        c.px(13, y, stl[2])
        c.px(14, y, stl[1])

    # Blue corporate band & coin panel on vacuum (y=10..15)
    c.rect(6, 10, 13, 12, blu[3])
    c.hline(6, 12, 10, blu[4])
    c.px(7, 11, wht[5])
    c.px(9, 11, wht[4])
    # Coin acceptor & red dead LED (y=14..16)
    c.rect(10, 14, 13, 16, kur[1])
    c.px(11, 15, red[3])
    c.px(12, 15, stl[4])
    # Lower dust drum latch seam & louver (y=18..24)
    c.hline(5, 14, 18, ink[0])
    c.px(9, 17, stl[6])  # latch clip
    c.hline(7, 12, 22, stl[1])
    c.hline(7, 12, 24, stl[1])
    c.px(8, 25, cha[2])  # rust drip

    # Thick ribbed black vacuum hose coiled on left side bracket (x=1..5, y=13..25)
    c.px(4, 14, stl[4])
    for y in range(15, 25):
        c.px(2, y, kur[2] if y % 2 == 0 else ink[0])
        c.px(3, y, ink[0] if y % 2 == 0 else kur[1])
    c.px(1, 18, ink[0])
    c.px(1, 19, kur[1])
    c.px(1, 20, ink[0])
    c.rect(2, 24, 4, 26, blu[3])  # flat blue plastic crevice nozzle tip

    # --- Right Unit: Tire Air Inflator Pedestal (x=17..27, y=7..26) ---
    c.rect(17, 8, 27, 26, ink[0])
    c.hline(18, 26, 7, ink[0])
    # 3/4 Top teal-blue cap (y=8..10)
    c.hline(18, 26, 8, tel[4])
    c.hline(18, 26, 9, tel[3])
    c.hline(18, 26, 10, ink[0])
    # Upper gauge housing (y=11..18)
    c.rect(18, 11, 26, 18, cwh[3])
    c.vline(18, 11, 18, cwh[4])
    c.vline(26, 11, 18, cwh[1])
    # Round analog pressure dial face (x=19..24, y=12..16)
    c.rect(19, 12, 24, 16, ink[0])
    c.rect(20, 12, 23, 16, wht[5])
    c.rect(19, 13, 24, 15, wht[5])
    c.px(21, 14, red[3])  # red gauge needle
    c.px(22, 13, red[4])
    c.px(20, 15, stl[3])
    # Buttons (+/-) & lower teal pedestal skirt (y=19..25)
    c.px(20, 17, cha[6])
    c.px(22, 17, tel[4])
    c.hline(18, 26, 18, ink[0])
    for y in range(19, 26):
        c.px(18, y, tel[4])
        c.rect(19, y, 24, y, tel[3] if y < 23 else tel[2])
        c.px(25, y, tel[1])
        c.px(26, y, tel[1])
    c.px(22, 24, cha[2])

    # Coiled thin black air hose hanging on right hook (x=27..30, y=14..25)
    c.px(27, 15, stl[5])  # hose hook
    c.ellipse_ring(28.5, 19.5, 2.2, 4.2, 0.8, 2.4, ink[0])
    c.vline(29, 16, 22, kur[2])
    c.px(28, 24, cha[6])  # brass tire valve chuck dangling at bottom
    c.px(28, 25, cha[7])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w03-gas-wash — 48x32px (3x2, Class A)
# 자동차 정비소 낡은 타이어·공구 선반 — Garage metal rack stacked with black
# tires, motor oil jugs, and jumper cables.
# ---------------------------------------------------------------------------
def make_gas_wash() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    stl = R["steel"]
    kaw = R["kawara"]
    cha = R["cha"]
    mpl = R["maple"]
    red = R["red"]
    blu = R["blue"]
    tel = R["teal"]
    wht = R["white"]

    # Grounded contact shadow across 48px rack base (y=27..30)
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(5, 43, 30, ink[0])
    c.ellipse(7.0, 28.5, 5.5, 2.0, ink[0])

    # --- Heavy Steel Garage Rack Frame (x=5..44, y=2..28) ---
    # Rear depth frame top bar (y=2..4)
    c.hline(7, 44, 2, ink[0])
    c.hline(7, 44, 3, kaw[3])
    # 3/4 Top shelf deck (y=4..6)
    c.rect(5, 4, 43, 6, kaw[4])
    c.hline(5, 43, 4, stl[4])
    c.hline(5, 43, 6, ink[0])

    # Back dark interior wall/shadow inside rack bays (y=7..26)
    c.rect(6, 7, 42, 26, kur[0])

    # Vertical angle-iron posts: back-left(7), front-left(5), center divider(28), front-right(43)
    for px_x in (5, 28, 43):
        c.vline(px_x, 4, 28, ink[0])
        if px_x < 43:
            c.vline(px_x + 1, 5, 28, kaw[4])
        else:
            c.vline(px_x - 1, 5, 28, kaw[3])

    # Mid horizontal shelf beam (y=16..17) & bottom rail (y=26..27)
    for sy in (16, 26):
        c.hline(5, 43, sy, stl[4])
        c.hline(5, 43, sy + 1, ink[0])

    # --- Left Bay (x=7..27): Stacked Vertical Rubber Car Tires (2 rows x 4 tires) ---
    def draw_wedged_tire(tx: int, ty_top: int, ty_bot: int) -> None:
        # Chunky 4px-wide angled black rubber tire tread sitting vertically in rack
        c.rect(tx, ty_top, tx + 4, ty_bot, ink[0])
        for y in range(ty_top + 1, ty_bot):
            tread = (y % 2 == 0)
            c.px(tx + 1, y, kur[3] if y < ty_top + 4 else kur[2])
            c.px(tx + 2, y, asp[3] if tread else kur[1])
            c.px(tx + 3, y, kur[2] if tread else kur[0])
        # Top rounded shoulder highlight
        c.hline(tx + 1, tx + 3, ty_top, kur[4])

    for i, tx in enumerate([7, 12, 17, 22]):
        draw_wedged_tire(tx, 7, 15)
        draw_wedged_tire(tx, 18, 25)

    # Extra loose spare wheel leaning against front-left post showing alloy rim! (x=2..11, y=17..29)
    c.ellipse(6.5, 23.5, 4.8, 5.5, ink[0])
    c.ellipse(6.5, 23.5, 3.8, 4.5, kur[2])
    c.ellipse(6.2, 23.2, 3.2, 3.8, kur[1])
    # Silver 5-spoke steel wheel hub in center
    c.ellipse(6.5, 23.5, 2.1, 2.5, stl[4])
    c.px(6, 22, stl[6])
    c.px(5, 23, stl[5])
    c.px(7, 24, stl[2])
    c.px(6, 23, ink[0])  # center axle nut

    # --- Right Bay Upper Shelf (x=30..41, y=7..15): Motor Oil & Coolant Jugs ---
    # 1) Yellow 4L synthetic oil jug (x=30..33, y=9..15)
    c.rect(30, 9, 33, 15, ink[0])
    c.rect(31, 10, 32, 14, cha[6])
    c.px(31, 10, cha[7])
    c.px(31, 8, red[3])  # red cap
    c.px(32, 12, ink[0])  # label dot
    # 2) Blue antifreeze/washer jug (x=34..37, y=8..15)
    c.rect(34, 8, 37, 15, ink[0])
    c.rect(35, 9, 36, 14, blu[4])
    c.px(35, 9, blu[5])
    c.px(35, 11, wht[5])  # white label
    c.px(36, 7, wht[4])  # cap
    # 3) Red ATF fluid bottle + spray can (x=38..41, y=10..15)
    c.rect(38, 10, 40, 15, mpl[3])
    c.px(39, 10, mpl[5])
    c.vline(41, 11, 15, tel[4])  # WD-style aerosol can
    c.px(41, 10, red[4])

    # --- Right Bay Lower Shelf (x=30..41, y=18..25): Red Mechanic Toolbox & Jumper Cables ---
    # Red steel toolbox (x=30..37, y=20..25)
    c.rect(30, 20, 37, 25, ink[0])
    c.hline(31, 36, 20, mpl[5])  # 3/4 top lid
    c.rect(31, 21, 36, 24, mpl[3])
    c.px(32, 22, stl[5])  # chrome latch
    c.px(35, 22, stl[5])
    c.hline(32, 35, 19, stl[4])  # top handle

    # Tangled red & black jumper cables hanging off right shelf corner onto floor (x=37..45, y=21..29)
    c.line(38, 21, 41, 27, red[4])
    c.line(39, 22, 43, 28, red[3])
    c.line(37, 22, 40, 28, ink[0])
    c.line(40, 21, 44, 26, kur[2])
    # Copper/brass alligator clamps at cable ends
    c.px(41, 28, cha[7])
    c.px(44, 28, cha[6])
    c.px(45, 27, stl[5])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w03-gas-lift — 48x32px (3x2, Class A)
# 차량 정비 잭·오일팬·스패너 작업대 — Oil-streaked service station bench with
# hydraulic floor jack and battery charger.
# ---------------------------------------------------------------------------
def make_gas_lift() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    kaw = R["kawara"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    blu = R["blue"]
    wht = R["white"]
    tar = R["tarmac"]

    # Grounded contact shadow under workbench & floor jack (y=26..30)
    c.rect(3, 27, 32, 29, kur[0])
    c.hline(4, 31, 29, ink[0])
    c.ellipse(39.0, 27.5, 7.0, 2.5, ink[0])
    c.ellipse(25.0, 28.5, 4.5, 1.5, tar[0])

    # --- Service Station Workbench (x=2..32, y=5..28) ---
    c.rect(2, 6, 32, 27, ink[0])
    c.hline(3, 31, 5, ink[0])

    # 3/4 Top oil-stained hardwood & steel work surface (y=6..11, x=3..31)
    for y in range(6, 12):
        for x in range(3, 32):
            base = ced[4] if y <= 7 else (ced[3] if y <= 9 else ced[2])
            if (x + y * 3) % 11 == 0:
                base = ced[5]
            c.px(x, y, base)
    # Dark grease & motor oil blotch on tabletop
    c.ellipse(15.5, 9.0, 3.2, 1.6, cha[1])
    c.ellipse(15.5, 9.0, 1.8, 1.0, kur[0])
    c.hline(3, 31, 12, ink[0])

    # Blue cast-iron bench vise clamped to top-left corner (x=4..9, y=3..9)
    c.rect(4, 4, 8, 8, ink[0])
    c.rect(5, 4, 7, 7, blu[3])
    c.px(5, 4, blu[5])
    c.hline(4, 8, 5, stl[5])  # steel jaws
    c.vline(3, 5, 8, stl[4])  # vise lead screw handle

    # Chrome spanners/wrenches scattered across center tabletop (x=11..20, y=7..10)
    c.line(11, 7, 15, 10, stl[6])
    c.px(11, 7, stl[4])
    c.px(15, 10, stl[5])
    c.line(18, 10, 21, 7, stl[5])
    c.px(19, 9, red[3])  # red-handled screwdriver

    # Portable 12V Battery Charger sitting on right end of bench (x=23..30, y=3..10)
    c.rect(23, 3, 30, 10, ink[0])
    c.hline(24, 29, 3, cha[7])  # 3/4 yellow top
    c.hline(24, 29, 4, cha[6])
    c.rect(24, 5, 29, 9, cha[5])
    c.rect(25, 6, 27, 7, wht[5])  # white ammeter gauge
    c.px(26, 6, red[3])
    c.px(28, 8, red[4])  # power switch

    # Front Cabinet & Open Lower Bay of Workbench (y=13..27)
    # Left tool drawer stack (x=3..16, y=13..26)
    c.rect(3, 13, 16, 26, kaw[2])
    c.vline(3, 13, 26, kaw[4])
    for dy in (14, 18, 22):
        c.rect(5, dy, 15, dy + 2, mpl[3])  # red mechanic tool drawers
        c.hline(8, 12, dy + 1, stl[5])  # aluminum drawer pull
    # Middle drawer slightly pulled open with red shop rag hanging out
    c.px(13, 20, red[4])
    c.px(13, 21, red[3])
    c.px(14, 21, red[2])

    # Right open leg bay (x=17..31, y=13..26)
    c.vline(17, 13, 27, ink[0])
    c.rect(18, 13, 30, 25, kur[0])  # dark under-bench recess
    c.vline(31, 13, 27, kaw[3])
    c.hline(18, 30, 23, kaw[2])  # lower shelf crossbar
    # Round black waste-oil drain pan sitting under/in front of right bay (x=19..28, y=21..27)
    c.ellipse(23.5, 24.5, 4.8, 2.5, ink[0])
    c.ellipse(23.5, 24.2, 3.8, 1.8, kur[2])
    c.ellipse(23.5, 24.3, 3.0, 1.2, ink[0])  # glossy black waste oil surface
    c.px(22, 24, cha[3])  # amber oil reflection glint
    c.px(24, 24, stl[4])

    # --- Foreground Right: Red Hydraulic Floor Jack (x=32..46, y=3..29) ---
    # Long diagonal steel pump handle rising to top-right (x=40..46, y=2..21)
    c.line(40, 21, 45, 3, ink[0])
    c.line(39, 21, 44, 3, stl[5])
    c.line(40, 20, 45, 4, stl[3])
    # Black T-grip at top of handle
    c.hline(43, 46, 2, ink[0])
    c.hline(43, 46, 3, kur[2])

    # Heavy red steel wheeled jack chassis angled in 3/4 view (x=32..43, y=19..27)
    c.rect(32, 21, 42, 26, ink[0])
    c.hline(34, 41, 20, ink[0])
    # Red side cheeks & top lift arm
    c.rect(33, 22, 41, 25, mpl[3])
    c.hline(34, 40, 21, mpl[5])
    # Silver hydraulic lifting arm & round saddle pad (x=33..37, y=19..22)
    c.rect(34, 19, 38, 21, stl[4])
    c.ellipse(34.5, 19.5, 2.0, 1.2, stl[6])  # lifting saddle dish
    c.px(34, 19, stl[3])
    # Four steel caster wheels at corners
    for wx, wy in ((33, 26), (37, 27), (41, 26)):
        c.rect(wx, wy, wx + 1, wy + 1, ink[0])
        c.px(wx, wy, stl[5])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w03-gas-ice — 32x32px (2x2, Class A)
# 주유소 야외 파란 얼음·생수 냉장 박스 — Weathered outdoor metal ice chest
# stamped with faded blue lettering.
# ---------------------------------------------------------------------------
def make_gas_ice() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    tar = R["tarmac"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    blu = R["blue"]
    gls = R["glass"]
    cha = R["cha"]

    # Grounded shadow + meltwater damp puddle on right-front (y=25..30)
    c.ellipse(15.0, 27.5, 13.5, 2.8, ink[0])
    c.ellipse(23.5, 28.5, 6.0, 1.8, tar[0])
    c.px(24, 29, gls[3])  # wet meltwater sheen
    c.px(25, 29, gls[4])

    # --- Main Outdoor Insulated Ice Chest Merchandiser (x=2..24, y=6..28) ---
    c.rect(2, 7, 24, 27, ink[0])
    c.hline(3, 23, 6, ink[0])
    c.hline(3, 23, 28, ink[0])

    # Slanted 3/4 Top Lid Assembly (y=7..13, x=3..23)
    c.rect(3, 7, 23, 13, stl[4])
    c.hline(3, 23, 7, stl[6])
    # Two blue insulated flip-doors inside stainless top frame
    c.rect(4, 8, 12, 12, blu[3])
    c.hline(4, 12, 8, blu[4])
    c.rect(14, 8, 22, 12, blu[3])
    c.hline(14, 22, 8, blu[4])
    c.vline(13, 8, 12, kur[1])  # center rubber gasket divider
    # Chrome door handles
    c.hline(7, 9, 11, stl[6])
    c.hline(17, 19, 11, stl[6])
    c.hline(3, 23, 13, ink[0])

    # 6-pack shrink-wrapped bottled water bundle resting on top-left lid (x=4..10, y=3..10)
    c.rect(4, 4, 10, 9, ink[0])
    c.rect(5, 5, 9, 8, gls[5])
    # Individual blue bottle caps peeking at top (y=4)
    for bx in (5, 7, 9):
        c.px(bx, 4, blu[4])
        c.px(bx, 6, wht[5])  # plastic wrap specular highlight
        c.px(bx, 7, gls[3])
    c.hline(5, 9, 8, blu[3])  # blue brand band around shrink-wrap

    # Front White-Painted Steel Cabinet Body (y=14..27, x=3..23)
    for y in range(14, 28):
        for x in range(3, 24):
            col = wht[5] if x <= 4 else (cwh[4] if x <= 19 else cwh[2])
            if y >= 26:
                col = cwh[2] if x < 18 else cwh[1]
            c.px(x, y, col)

    # Padlock hasp at top center (x=12..14, y=13..16)
    c.vline(13, 13, 15, stl[5])
    c.rect(12, 15, 14, 16, cha[6])  # brass padlock
    c.px(13, 15, cha[7])

    # Faded Blue Block Lettering "ICE" + icy wave graphic across front (x=5..18, y=17..23)
    # 'I' (x=6, y=18..22)
    c.vline(6, 18, 22, blu[3])
    c.px(6, 19, blu[4])
    # 'C' (x=8..10, y=18..22)
    c.hline(8, 10, 18, blu[3])
    c.vline(8, 18, 22, blu[3])
    c.hline(8, 10, 22, blu[4])
    # 'E' (x=12..14, y=18..22)
    c.vline(12, 18, 22, blu[3])
    c.hline(12, 14, 18, blu[3])
    c.hline(12, 13, 20, blu[4])
    c.hline(12, 14, 22, blu[3])
    # Blue ice-wave stripe underneath (y=24)
    c.hline(5, 16, 24, gls[4])
    c.px(7, 23, gls[5])
    c.px(11, 23, gls[5])

    # Compressor louver grill on bottom-right of cabinet (x=18..22, y=20..26)
    c.rect(18, 20, 22, 26, cwh[2])
    for ly in (21, 23, 25):
        c.hline(19, 21, ly, stl[1])

    # Rust chips & grime streaks along bottom seam
    c.px(4, 26, cha[3])
    c.px(5, 27, cha[2])
    c.px(14, 27, cha[2])
    c.px(15, 26, cha[3])

    # --- Extra Blue Plastic Crate with 2L Water Bottles Beside Chest (x=24..30, y=17..28) ---
    c.rect(24, 19, 30, 27, ink[0])
    # Two tall 2L PET bottles sticking up from crate (y=15..20)
    for bx in (25, 28):
        c.rect(bx, 16, bx + 1, 20, gls[4])
        c.px(bx, 17, wht[5])
        c.px(bx, 15, blu[4])  # cap
    # Blue crate body (y=20..26)
    c.rect(25, 20, 29, 26, blu[3])
    c.hline(25, 29, 20, blu[5])
    c.px(26, 22, ink[0])  # crate lattice holes
    c.px(28, 22, ink[0])
    c.px(26, 24, ink[0])
    c.px(28, 24, ink[0])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w03-gas-trash — 16x32px (1x2, Class A)
# 주유소 기둥 옆 스테인리스 쓰레기통·유리닦이 — Forecourt waste bin fitted with
# squeegee bucket and paper-towel dispenser.
# ---------------------------------------------------------------------------
def make_gas_trash() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    gls = R["glass"]
    red = R["red"]
    cha = R["cha"]

    # Grounded contact shadow (y=28..30, x=1..14)
    c.ellipse(7.5, 28.8, 6.5, 1.8, ink[0])
    c.hline(2, 13, 28, kur[0])

    # --- Brushed Stainless Forecourt Waste & Towel Tower (x=2..11, y=3..28) ---
    c.rect(2, 4, 11, 28, ink[0])
    c.hline(3, 10, 3, ink[0])

    # 3/4 Top domed stainless cap & paper-towel dispenser box (y=4..11)
    c.hline(3, 10, 4, stl[6])
    c.hline(3, 10, 5, stl[5])
    c.rect(3, 6, 10, 10, stl[4])
    c.vline(3, 6, 10, stl[5])
    c.vline(10, 6, 10, stl[2])
    # Paper towel slot with white folded paper towel tongue hanging out (y=7..10)
    c.hline(5, 8, 7, ink[0])
    c.rect(6, 8, 8, 10, wht[6])
    c.px(6, 10, cwh[3])
    c.hline(3, 10, 11, ink[0])

    # Dark recessed trash swing-chute opening (y=12..15) with overflowing cup/wrapper
    c.rect(3, 12, 10, 15, stl[3])
    c.rect(4, 12, 9, 15, kur[0])
    c.px(5, 14, wht[5])  # crushed paper cup inside chute
    c.px(6, 14, red[3])
    c.hline(3, 10, 16, ink[0])

    # Lower Brushed Stainless Waste Bin Body (y=17..27)
    for y in range(17, 28):
        c.px(3, y, stl[4])
        c.px(4, y, stl[6])  # specular cylinder highlight
        c.px(5, y, stl[5])
        c.px(6, y, stl[4])
        c.px(7, y, stl[3])
        c.px(8, y, stl[3])
        c.px(9, y, stl[2])
        c.px(10, y, stl[1])
    # Blue trash icon decal on front (x=5..8, y=19..22)
    c.rect(5, 19, 8, 22, blu[3])
    c.px(6, 20, wht[5])
    c.px(7, 21, wht[4])
    # Recessed stainless rib near base & rust stain
    c.hline(3, 10, 25, stl[2])
    c.px(4, 25, stl[4])
    c.px(8, 27, cha[2])

    # --- Side-Mounted Blue Squeegee Bucket & Long Windshield Squeegee (x=10..14, y=2..24) ---
    # Squeegee T-head sticking up above bin on right (x=11..14, y=2..6)
    c.hline(11, 14, 2, ink[0])
    c.hline(11, 14, 3, kur[2])  # black rubber blade
    c.rect(11, 4, 14, 5, red[3])  # red mesh sponge head
    c.px(12, 4, red[4])
    # Aluminum squeegee pole dipping into bucket (x=12, y=6..15)
    c.vline(12, 6, 15, stl[5])
    c.vline(13, 6, 14, ink[0])

    # Blue plastic side water bucket (x=10..14, y=14..23)
    c.rect(10, 14, 14, 23, ink[0])
    # Soapy blue washer fluid visible on 3/4 bucket top (y=15)
    c.hline(11, 13, 15, gls[5])
    c.px(11, 15, wht[5])
    # Blue bucket front & shaded right wall (y=16..22)
    for y in range(16, 23):
        c.px(11, y, blu[4])
        c.px(12, y, blu[3])
        c.px(13, y, blu[2])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w03-gas-bar — 48x16px (3x1, Class A)
# 노란 철제 주유기 충돌 방지 가드봉 — Bent yellow-and-black steel U-shaped
# safety bollard protecting pump islands.
# ---------------------------------------------------------------------------
def make_gas_bar() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    yel = R["yellow"]
    mpl = R["maple"]

    # Grounded contact shadow connecting left & right base plates (y=13..15)
    c.hline(4, 43, 14, kur[0])
    c.ellipse(7.5, 13.5, 5.0, 1.8, ink[0])
    c.ellipse(40.5, 13.5, 5.0, 1.8, ink[0])

    # Bolted Steel Floor Base Flanges at Left (x=4..11) & Right (x=36..43)
    for bx in (4, 36):
        c.rect(bx, 11, bx + 7, 14, ink[0])
        c.hline(bx + 1, bx + 6, 12, stl[4])
        c.hline(bx + 1, bx + 6, 13, stl[2])
        # Corner anchor bolts
        c.px(bx + 1, 12, stl[6])
        c.px(bx + 6, 12, stl[5])

    # Heavy Tubular U-Shaped Crash Bollard with slight collision dent around x=27..34
    def bar_top_y(x: int) -> int:
        # Slight downward dent on right-center from car bumper impact
        if 27 <= x <= 33:
            return 3
        if x in (26, 34):
            return 2
        return 1

    # Vertical tubular legs: left leg (x=5..10, y=3..12), right leg (x=37..42, y=3..12)
    for lx in (5, 37):
        for y in range(3, 13):
            stripe_black = ((y // 2) % 2 == 1)
            c.px(lx, y, ink[0])
            if stripe_black:
                c.px(lx + 1, y, kur[2])
                c.px(lx + 2, y, kur[1])
                c.px(lx + 3, y, kur[0])
                c.px(lx + 4, y, ink[0])
            else:
                c.px(lx + 1, y, cha[7])
                c.px(lx + 2, y, cha[6])
                c.px(lx + 3, y, cha[5])
                c.px(lx + 4, y, cha[3])
            c.px(lx + 5, y, ink[0])

    # Horizontal top U-pipe spanning x=6..41 with rounded elbow shoulders
    for x in range(6, 42):
        ty = bar_top_y(x)
        # Diagonal black-and-yellow hazard stripes along pipe
        is_black = (((x + ty) // 4) % 2 == 1)
        c.px(x, ty, ink[0])
        c.px(x, ty + 5, ink[0])
        if is_black:
            c.px(x, ty + 1, kur[3])  # top specular along black band
            c.px(x, ty + 2, kur[1])
            c.px(x, ty + 3, kur[0])
            c.px(x, ty + 4, ink[0])
        else:
            c.px(x, ty + 1, yel[5])  # bright 3/4 top rim highlight
            c.px(x, ty + 2, cha[6])
            c.px(x, ty + 3, cha[5])
            c.px(x, ty + 4, cha[3])

    # Clean up outer rounded elbows at left (x=5..7) & right (x=40..42)
    c.px(5, 1, None)
    c.px(5, 2, ink[0])
    c.px(6, 2, cha[7])
    c.px(42, 1, None)
    c.px(42, 2, ink[0])
    c.px(41, 2, cha[5])
    # Smooth inner U-arch corner transitions
    c.px(10, 6, ink[0])
    c.px(10, 7, ink[0])
    c.px(37, 6, ink[0])
    c.px(37, 7, ink[0])

    # Vehicle impact battle damage on dented zone (x=27..33): scraped bare steel & red car paint transfer
    c.hline(28, 32, 4, stl[5])
    c.px(29, 4, stl[6])
    c.px(30, 5, mpl[4])  # red bumper paint transfer streak
    c.px(31, 5, mpl[3])
    c.px(27, 6, cha[2])  # rust chip
    c.px(33, 5, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w03-gas-spill — 48x32px (3x2, Class C, decal)
# 무지개빛 휘발유 유출 얼룩(바닥) — Walkable stained gas-station concrete
# with glistening rainbow fuel spill.
# ---------------------------------------------------------------------------
def make_gas_spill() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    pav = R["pavement"]
    tar = R["tarmac"]
    asp = R["asphalt"]
    nav = R["navy"]
    kaw = R["kawara"]
    tel = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    cha = R["cha"]
    pnk = R["pink"]
    red = R["red"]
    cwh = R["coolwhite"]

    # Organic walkable concrete stain + petroleum puddle using multi-lobe distance field
    lobes = [
        (21.0, 16.0, 15.5, 9.5),
        (31.5, 14.5, 10.5, 7.5),
        (13.0, 19.0, 9.0, 6.2),
        (27.0, 21.0, 9.5, 5.8),
        (37.0, 18.5, 6.5, 4.5),
    ]

    for y in range(2, 30):
        for x in range(2, 46):
            # Compute smooth metaball-like field value
            field = 0.0
            for cx, cy, rx, ry in lobes:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 < 2.2:
                    field += max(0.0, 1.0 - d2) ** 2

            # Deterministic micro-roughness for weathered concrete pores
            jitter = ((x * 17 + y * 31) ^ (x * 7)) % 13 / 100.0
            val = field + jitter

            if val < 0.16:
                continue
            elif val < 0.25:
                # Outer damp fuel-soaked concrete ring
                c.px(x, y, pav[2] if (x + y) % 2 == 0 else tar[2])
            elif val < 0.36:
                # Darker wet oil-stained concrete border
                c.px(x, y, tar[0] if (x * 3 + y) % 3 != 0 else asp[1])
            else:
                # Liquid petroleum pool core with swirling thin-film rainbow interference!
                # Swirl coordinate wave
                swirl = math.sin(x * 0.34 + y * 0.48) + 0.65 * math.cos(x * 0.22 - y * 0.62)
                band = (val * 3.4 + swirl * 0.9) % 2.6

                if val < 0.46:
                    c.px(x, y, kur[0] if (x + y) % 2 == 0 else ink[0])
                elif band < 0.42:
                    c.px(x, y, nav[1])
                elif band < 0.78:
                    c.px(x, y, nav[3] if (x + y) % 2 == 0 else kaw[3])
                elif band < 1.12:
                    c.px(x, y, tel[3] if x % 2 == 0 else gls[4])
                elif band < 1.42:
                    c.px(x, y, fol[4])
                elif band < 1.76:
                    c.px(x, y, cha[6] if (x + y) % 2 == 0 else cha[5])
                elif band < 2.12:
                    c.px(x, y, pnk[3] if y % 2 == 0 else red[3])
                else:
                    c.px(x, y, ink[0])

    # Crisp wet specular highlight glints along top-left ridges of the liquid sheen
    for gx, gy, gcol in [
        (17, 12, gls[6]),
        (18, 12, cwh[5]),
        (28, 11, gls[5]),
        (29, 11, gls[6]),
        (13, 17, gls[5]),
        (33, 17, pnk[4]),
        (24, 19, cha[7]),
    ]:
        c.px(gx, gy, gcol)

    # Subtle diagonal tire tread track rolling across bottom-left damp edge
    for step in range(8):
        tx = 6 + step * 2
        ty = 21 + (step // 2)
        if c.get_alpha(tx, ty) == 255:
            c.px(tx, ty, asp[0])
            c.px(tx + 1, ty, tar[1])

    # Small satellite fuel splash droplets on concrete around main spill
    c.rect(5, 11, 6, 12, tar[0])
    c.px(6, 11, tel[2])
    c.rect(41, 11, 42, 12, tar[0])
    c.px(41, 12, nav[2])
    c.rect(39, 24, 41, 25, pav[1])
    c.px(40, 24, tar[0])
    c.px(10, 26, pav[1])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w03-gas-pump", 3, 3, "Class A", make_gas_pump),
    ("oz-w03-gas-sign", 2, 4, "Class A", make_gas_sign),
    ("oz-w03-gas-tank", 2, 2, "Class A", make_gas_tank),
    ("oz-w03-gas-air", 2, 2, "Class A", make_gas_air),
    ("oz-w03-gas-wash", 3, 2, "Class A", make_gas_wash),
    ("oz-w03-gas-lift", 3, 2, "Class A", make_gas_lift),
    ("oz-w03-gas-ice", 2, 2, "Class A", make_gas_ice),
    ("oz-w03-gas-trash", 1, 2, "Class A", make_gas_trash),
    ("oz-w03-gas-bar", 3, 1, "Class A", make_gas_bar),
    ("oz-w03-gas-spill", 3, 2, "Class C (decal)", make_gas_spill),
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
        "Occult Zombie oz03_barricade_shelter_vehicles - Batch oz03_b05 Gas Station & Garage (4x QA + 1x | occult-zombie.json)",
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

        short_id = item_id.replace("oz-w03-", "")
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
