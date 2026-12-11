#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl01_b06.

World: wasteland_ruins / Wave: wl01_scrap_town_bunker / Batch: wl01_b06
Title: 폐허 병동·야전 의무실 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left lighting)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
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
        c_vline = self.vline
        c_vline(x0, y0, y1, col)
        c_vline(x1, y0, y1, col)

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


# ---------------------------------------------------------------------------
# 1. wl-w01-med-cot — 48x32px (3x2, Class B)
# 야전 수술용 철제 침대 — Rust-stained field hospital cot with stained canvas mattress.
# ---------------------------------------------------------------------------
def make_med_cot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    kin = R["kinari"]
    yel = R["yellow"]
    brk = R["brick"]
    mpl = R["maple"]
    mos = R["moss"]
    wod = R["wood"]

    # Ground contact shadow under tubular legs & bedpan underneath
    c.ellipse(23.5, 28.5, 21.5, 2.3, ink[0])
    c.hline(5, 42, 29, kur[0])

    # Back headboard & footboard tubular white-enamel steel arch tops (x=5..8, x=40..43)
    c.rect(5, 4, 8, 25, kur[0])
    c.vline(6, 5, 24, cwh[4])
    c.rect(40, 7, 43, 25, kur[0])
    c.vline(41, 8, 24, cwh[3])

    # Small stainless surgical kidney dish / bedpan stowed on floor beneath cot (x=20..27, y=25..28)
    c.rect(20, 25, 27, 28, kur[0])
    c.rect(21, 26, 26, 27, stl[4])
    c.hline(21, 25, 26, stl[6])

    # --- 3/4 Stained Canvas Field Hospital Mattress Plane (x=6..41, y=11..20) ---
    c.rect(6, 11, 41, 20, kur[0])
    c.rect(7, 12, 40, 19, yel[4])
    c.hline(7, 40, 12, yel[5])
    # Canvas grommet lacing holes along top/bottom rail edges
    for gx in range(9, 39, 4):
        c.px(gx, 12, stl[3])
        c.px(gx, 19, stl[2])

    # Thin stained triage pillow at head (left: x=8..14, y=12..18)
    c.rect(8, 12, 14, 18, kur[0])
    c.rect(9, 13, 13, 17, kin[4])
    c.hline(9, 12, 13, kin[5])
    c.px(11, 15, yel[3])

    # Dried blood / rust surgical stain & crumpled gauze pad near center of canvas mattress (x=19..28, y=14..18)
    c.rect(20, 14, 26, 17, brk[3])
    c.rect(21, 15, 24, 16, mpl[2])
    c.px(19, 16, brk[4])
    c.rect(26, 14, 28, 16, kin[5])  # white gauze compress beside stain

    # Folded olive-drab field wool blanket draped across foot end (right: x=33..40, y=12..21)
    c.rect(33, 12, 40, 21, kur[0])
    c.rect(34, 12, 39, 20, mos[2])
    c.vline(34, 12, 20, mos[4])
    c.hline(34, 39, 12, mos[4])

    # --- Front Chipped White-Enamel & Rusted Steel Cot Side Rail + Folding Scissor/Post Legs (y=20..29) ---
    c.rect(4, 20, 43, 23, kur[0])
    c.hline(5, 42, 21, cwh[4])
    c.hline(5, 42, 22, stl[3])
    # Rust patches on chipped white-enamel frame
    c.hline(16, 21, 21, wod[3])
    c.hline(28, 31, 22, wod[3])

    # Front-Left Headboard Arch Post & Front-Right Footboard Post touching ground (x=4..6, x=41..43)
    for fx, y_top in ((4, 7), (41, 10)):
        c.rect(fx, y_top, fx + 2, 29, kur[0])
        c.vline(fx + 1, y_top + 1, 28, cwh[5] if fx == 4 else cwh[3])
        c.vline(fx + 1, 25, 28, wod[3])  # rusted bottom leg tips
    # Hanging paper patient triage chart clipped to right footboard (x=41..44, y=14..19)
    c.rect(41, 14, 44, 19, kur[0])
    c.rect(42, 15, 43, 18, kin[4])
    c.px(42, 16, mpl[3])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w01-med-ivp — 16x48px (1x3, Class A)
# 링거 수액 거치대 — Metal IV drip pole holding hanging saline pouch and rubber tube.
# ---------------------------------------------------------------------------
def make_med_ivp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    red = R["red"]
    cha = R["cha"]
    wod = R["wood"]

    # Ground contact shadow under 4-legged caster base
    c.ellipse(7.5, 44.5, 6.5, 2.2, ink[0])

    # 3/4 Four-Pronged Wheeled Spider Base (x=1..14, y=39..46)
    c.line(7, 40, 2, 43, kur[0])
    c.line(8, 40, 13, 43, kur[0])
    c.line(7, 41, 3, 44, stl[4])
    c.line(8, 41, 12, 44, stl[3])
    c.line(7, 40, 4, 39, stl[2])  # back-left leg
    c.line(8, 40, 11, 39, stl[2])  # back-right leg
    # 4 tiny black caster wheels
    for wx, wy in ((2, 44), (13, 44), (4, 40), (11, 40)):
        c.rect(wx, wy, wx + 1, wy + 1, kur[0])
        c.px(wx, wy, stl[3])

    # Central Vertical Telescoping Chrome/Rusted IV Pole (x=7..8, y=4..42)
    c.rect(6, 5, 9, 41, kur[0])
    c.vline(7, 5, 41, stl[6])  # bright chrome left highlight
    c.vline(8, 5, 41, stl[3])
    # Rust collar & brass height-locking thumbscrew knob at mid-pole (y=24..26)
    c.rect(6, 24, 10, 26, kur[0])
    c.px(7, 25, wod[3])
    c.px(9, 25, cha[6])

    # Twin Curved Ram-Horn Top Hooks (x=2..13, y=2..6)
    c.hline(3, 12, 3, kur[0])
    c.hline(4, 11, 4, stl[5])
    c.px(2, 4, stl[5])
    c.px(2, 5, kur[0])
    c.px(13, 4, stl[4])
    c.px(13, 5, kur[0])

    # Left Hanging Translucent Saline IV Bag (x=1..6, y=6..16)
    c.rect(1, 6, 6, 16, kur[0])
    c.rect(2, 7, 5, 9, cwh[4])  # air pocket at top of pouch
    c.rect(2, 10, 5, 15, gls[5])  # pale cyan saline fluid
    c.vline(2, 8, 15, cwh[5])  # plastic specular glint
    c.hline(3, 4, 11, red[3])  # medical dosage label stripe
    # Drip chamber below saline bag (x=3, y=16..18)
    c.rect(3, 16, 4, 18, cwh[5])

    # Right Hanging Small Amber/Blood Plasma Vial Pouch (x=10..14, y=7..14)
    c.rect(10, 7, 14, 14, kur[0])
    c.rect(11, 8, 13, 13, red[3])
    c.vline(11, 8, 12, red[4])
    c.px(12, 8, cwh[4])

    # Flexible Rubber IV Drip Tube looping down around pole (y=18..33)
    c.line(3, 19, 5, 29, gls[4])
    c.line(5, 29, 9, 32, gls[3])
    c.line(9, 32, 11, 27, gls[4])
    c.px(11, 26, cha[6])  # roller clamp on coiled IV line

    return c


# ---------------------------------------------------------------------------
# 3. wl-w01-med-aut — 48x32px (3x2, Class B)
# 고압 멸균기 탁자 — Steel cart holding a boxy autoclave sterilizer and forceps tray.
# ---------------------------------------------------------------------------
def make_med_aut() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    ibu = R["ibushi"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    grn = R["green"]
    gls = R["glass"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.0, 2.3, ink[0])
    c.hline(5, 42, 29, kur[0])

    # --- 3/4 Rolling Stainless Utility Cart (x=4..43, y=13..29) ---
    # Push handle bar on left (x=2..5, y=13..18)
    c.rect(2, 13, 5, 17, kur[0])
    c.vline(3, 14, 16, stl[5])
    # Lower Cart Shelf holding blue sterile cloth packs & glass bottle (x=6..41, y=22..26)
    c.rect(6, 22, 41, 26, kur[0])
    c.hline(7, 40, 24, stl[4])
    c.hline(7, 40, 25, stl[2])
    # Blue wrapped sterile surgical packs on lower shelf
    c.rect(9, 20, 18, 23, gls[3])
    c.hline(10, 17, 20, gls[5])
    c.rect(21, 20, 29, 23, gls[2])
    c.rect(33, 19, 37, 23, cha[5])  # disinfectant jug

    # Upper 3/4 Steel Cart Tabletop Plane (x=5..42, y=13..19)
    c.rect(5, 13, 42, 19, kur[0])
    c.rect(6, 14, 41, 17, stl[4])
    c.hline(6, 41, 14, stl[6])
    c.hline(5, 42, 18, stl[5])  # crisp front cart lip
    c.hline(5, 42, 19, kur[0])

    # 4 Corner Tubular Cart Legs & Caster Wheels (x=5..7, x=40..42, y=18..29)
    for lx in (5, 40):
        c.rect(lx, 18, lx + 2, 29, kur[0])
        c.vline(lx + 1, 19, 26, stl[5] if lx == 5 else stl[3])
        c.rect(lx, 27, lx + 2, 29, kur[1])  # caster wheel

    # --- 1) Boxy High-Pressure Steam Autoclave Sterilizer on Left-Center (x=7..27, y=2..16) ---
    # Top brass steam safety relief valve & pressure gauge (x=12..23, y=1..4)
    c.rect(12, 1, 15, 4, kur[0])
    c.px(13, 2, cwh[5])  # round pressure dial
    c.px(14, 2, red[3])
    c.rect(20, 2, 22, 4, cha[6])  # brass steam whistle valve

    # 3/4 Top Plane of Autoclave Casing (x=7..27, y=3..7)
    c.rect(7, 3, 27, 7, kur[0])
    c.rect(8, 4, 26, 6, cwh[4])
    c.hline(8, 26, 4, cwh[5])
    c.hline(8, 26, 6, cwh[5])

    # Front Face of Autoclave with Heavy Circular Pressure Door & Locking Wheel (x=7..27, y=7..16)
    c.rect(7, 7, 27, 16, kur[0])
    c.rect(8, 8, 26, 15, cwh[2])
    c.vline(8, 8, 15, cwh[4])
    # Circular cast-steel pressure chamber door on left of front face (cx=14.5, cy=11.5)
    c.ellipse(14.5, 11.5, 4.2, 3.8, kur[0])
    c.ellipse(14.5, 11.5, 3.2, 2.8, ibu[4])
    c.hline(13, 16, 11, aka[5])  # red/copper central spin-lock bar
    c.vline(14, 10, 13, aka[6])
    # Right control bezel on autoclave (status lamps, timer knob & copper steam coil)
    c.rect(20, 9, 25, 14, kur[0])
    c.px(21, 10, grn[5])
    c.px(23, 10, red[4])
    c.rect(21, 12, 22, 13, cha[6])
    c.vline(26, 9, 14, cha[5])  # external copper steam pipe
    c.px(25, 14, wod[3])

    # --- 2) Stainless Surgical Instrument Tray with Forceps & Scalpel on Right (x=29..41, y=10..17) ---
    c.rect(29, 11, 41, 17, kur[0])
    c.rect(30, 12, 40, 16, stl[5])
    c.rect(31, 13, 39, 15, stl[2])  # recessed sterile tray well
    # Glinting steel surgical forceps/scissors & red-handled scalpel laid across tray!
    c.line(32, 15, 36, 12, cwh[5])
    c.line(33, 15, 35, 12, stl[6])
    c.hline(36, 38, 14, cwh[5])
    c.px(38, 14, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w01-med-frg — 32x48px (2x3, Class A)
# 약품 냉장 보관함 — Chipped white medical fridge with padlock and warning sticker.
# ---------------------------------------------------------------------------
def make_med_frg() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    red = R["red"]
    cha = R["cha"]
    grn = R["green"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(15.5, 45.0, 13.0, 2.2, ink[0])
    c.rect(5, 43, 26, 45, kur[0])

    # --- Top Compressor Condenser Box sitting on Fridge Roof (x=8..23, y=2..6) ---
    c.rect(8, 2, 23, 6, kur[0])
    c.rect(9, 3, 22, 5, stl[3])
    c.hline(9, 22, 3, stl[5])
    for vx in range(11, 19, 2):
        c.vline(vx, 4, 5, kur[1])
    c.px(20, 4, grn[4])  # temp status LED

    # --- Main Tall Chipped White Medical Refrigerator (x=5..26, y=5..44) ---
    # 1) 3/4 Top Plane (x=5..26, y=5..10)
    c.rect(5, 5, 26, 10, kur[0])
    c.rect(6, 6, 25, 9, wht[5])
    c.hline(6, 25, 6, wht[6])
    c.vline(6, 6, 9, wht[6])
    c.rect(22, 7, 25, 9, wod[3])  # chipped top-right rust corner
    c.hline(5, 26, 10, wht[6])
    c.hline(5, 26, 11, kur[0])

    # 2) Front Vertical Fridge Body & Insulated Door (x=5..26, y=12..44)
    c.rect(5, 12, 26, 44, kur[0])
    c.rect(6, 12, 25, 40, cwh[3])
    c.vline(6, 12, 40, wht[5])
    # Bottom dark compressor grille skirt (y=40..43)
    c.rect(6, 40, 25, 43, kur[1])
    for gy in (41, 42):
        c.hline(8, 23, gy, stl[2] if gy == 41 else kur[0])

    # Insulated Door Seam (x=7..24, y=13..39) + Right Hinges
    c.frame(7, 13, 24, 39, cwh[1])
    c.rect(8, 14, 23, 38, wht[4])
    c.vline(8, 14, 38, wht[5])
    c.rect(24, 15, 25, 17, stl[4])
    c.rect(24, 34, 25, 36, stl[4])

    # Double-Pane Glass Vaccine Inspection Window in Upper Door (x=10..21, y=16..26)
    c.rect(10, 16, 21, 26, kur[0])
    c.rect(11, 17, 20, 25, gls[1])
    c.hline(11, 20, 21, stl[4])  # interior wire shelf
    # Glowing cyan/green & red vaccine vials lined up inside cold interior!
    for vx, vcol in ((12, gls[5]), (14, gls[5]), (16, grn[4]), (18, red[4])):
        c.vline(vx, 18, 20, vcol)
        c.px(vx, 18, wht[6])
    for vx, vcol in ((12, grn[4]), (15, gls[4]), (18, gls[5])):
        c.vline(vx, 22, 24, vcol)
    # Diagonal frost reflection across glass window
    c.line(11, 19, 14, 16, gls[6])

    # Heavy Bolted Steel Hasp & Gleaming Brass Padlock on Left Edge of Door (x=5..10, y=26..31)
    c.rect(5, 26, 10, 28, kur[0])
    c.hline(6, 9, 27, stl[5])  # steel hasp strap
    # Hanging brass padlock (x=6..9, y=28..31)
    c.rect(6, 28, 9, 31, kur[0])
    c.rect(7, 29, 8, 30, cha[6])
    c.px(7, 28, stl[5])  # padlock shackle

    # Red Cross Emblem & Yellow Bio/Cold Warning Sticker on Lower Door (y=28..36)
    # Yellow warning triangle/diamond sticker (x=12..16, y=29..33)
    c.rect(12, 29, 16, 33, kur[0])
    c.rect(13, 30, 15, 32, cha[6])
    c.px(14, 31, kur[0])
    # Red cross sticker (x=18..22, y=29..33)
    c.vline(20, 29, 33, red[3])
    c.hline(18, 22, 31, red[3])

    # Chipped White Enamel & Rust Streaks along lower door corners
    c.rect(8, 36, 12, 38, wod[3])
    c.px(10, 35, cha[3])
    c.rect(20, 37, 23, 38, wod[2])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w01-med-dec — 48x48px (3x3, Class A)
# 방사능 제염 샤워 게이트 — Yellow industrial decontamination frame with side spray nozzles.
# ---------------------------------------------------------------------------
def make_med_dec() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    gls = R["glass"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(23.5, 45.0, 22.0, 2.3, ink[0])
    c.rect(4, 43, 43, 45, kur[0])

    # --- 3/4 Slotted Steel Drainage Grate Threshold Platform at Base (x=4..43, y=36..44) ---
    c.rect(4, 36, 43, 44, kur[0])
    # 3/4 Top Grate Floor (x=5..42, y=37..41)
    c.rect(5, 37, 42, 41, stl[2])
    for gx in range(7, 41, 3):
        c.vline(gx, 38, 40, ink[0])  # drainage slots
        c.vline(gx + 1, 38, 40, stl[4])
    # Front Hazard-Striped Platform Curb (y=42..43)
    for hx in range(5, 43):
        stripe = (hx // 3) % 2 == 0
        c.px(hx, 42, cha[6] if stripe else kur[1])
        c.px(hx, 43, cha[4] if stripe else kur[0])

    # --- Walk-Through 3/4 Yellow Industrial Decontamination Portal Arch (x=6..41, y=3..41) ---
    # Rear depth frame shadow pillars giving 3/4 portal depth (x=10..12, x=35..37, y=8..37)
    for rx in (10, 35):
        c.rect(rx, 8, rx + 2, 37, kur[0])
        c.vline(rx + 1, 9, 36, cha[3])
    c.hline(11, 36, 8, kur[0])
    c.hline(11, 36, 9, cha[4])

    # Overhead Header Beam (3/4 Top Plane y=3..6 + Front Hazard Beam y=7..10, x=6..41)
    c.rect(6, 3, 41, 10, kur[0])
    c.rect(7, 4, 40, 6, cha[6])
    c.hline(7, 40, 4, cha[7])  # bright top plane catchlight
    c.rect(7, 7, 40, 9, cha[5])
    # Center radiation/warning beacon dome & pressure gauge on top header (x=21..26, y=1..6)
    c.rect(22, 1, 25, 4, kur[0])
    c.rect(23, 2, 24, 3, red[4])  # red strobe beacon
    # Hazard black diagonal stripes on header corners
    for sx in (8, 11, 35, 38):
        c.line(sx, 7, sx + 1, 9, kur[0])

    # Left & Right Heavy Yellow Front Upright Columns (x=6..10, x=37..41, y=10..41)
    for cx0, lit in ((6, True), (37, False)):
        c.rect(cx0, 10, cx0 + 4, 41, kur[0])
        c.rect(cx0 + 1, 10, cx0 + 3, 40, cha[5] if lit else cha[4])
        c.vline(cx0 + 1, 10, 40, cha[7] if lit else cha[5])
        # Black chevron hazard band mid-column (y=24..29)
        for hy in range(24, 30, 2):
            c.hline(cx0 + 1, cx0 + 3, hy, kur[0])
        # Rust wear near base
        c.rect(cx0 + 1, 37, cx0 + 3, 40, wod[3])

    # --- Galvanized / Copper Spray Manifolds & Brass Mist Nozzles Inside Portal Arch ---
    # Overhead shower bar & 3 downward nozzles (y=10..13, x=15..32)
    c.hline(13, 34, 11, stl[5])
    for nx in (17, 23, 30):
        c.rect(nx, 11, nx + 1, 13, cha[6])
        c.px(nx, 14, gls[6])  # fine mist droplet

    # Left & Right Vertical Side Spray Pipes + 3 Inward-Pointing Brass Nozzles each!
    c.vline(12, 12, 36, stl[5])
    c.vline(35, 12, 36, stl[4])
    for ny in (16, 23, 30):
        # Left nozzle pointing right + mist glint
        c.hline(12, 14, ny, cha[6])
        c.px(14, ny, aka[6])
        c.px(16, ny, gls[5])
        # Right nozzle pointing left + mist glint
        c.hline(33, 35, ny, cha[6])
        c.px(33, ny, aka[6])
        c.px(31, ny, gls[5])

    # External Red Emergency Water Valve Wheel & Supply Tank Pipe on Left Outer Column (x=2..6, y=18..36)
    c.vline(4, 21, 36, kur[0])
    c.vline(5, 21, 36, stl[4])
    c.rect(2, 18, 5, 22, kur[0])
    c.rect(3, 19, 4, 21, red[4])  # red handwheel

    return c


# ---------------------------------------------------------------------------
# 6. wl-w01-med-str — 48x32px (3x2, Class B)
# 바퀴 달린 들것 카트 — Foldable canvas-and-steel ambulance gurney with straps.
# ---------------------------------------------------------------------------
def make_med_str() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    asp = R["asphalt"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    org = R["orange"]
    kin = R["kinari"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.0, 2.3, ink[0])
    c.hline(6, 41, 29, kur[0])

    # --- Collapsible X-Frame Scissor Steel Legs & 4 Caster Wheels (x=8..39, y=17..29) ---
    # Back X-brace legs (darker steel for 3/4 depth)
    c.line(12, 17, 34, 26, kur[1])
    c.line(34, 17, 12, 26, kur[1])
    # Front X-brace tubular aluminum/steel scissor legs
    c.line(10, 17, 36, 27, kur[0])
    c.line(11, 17, 37, 27, stl[4])
    c.line(36, 17, 10, 27, kur[0])
    c.line(37, 17, 11, 27, stl[5])
    c.rect(22, 21, 25, 23, cha[5])  # central scissor pivot pin

    # Lower horizontal stabilizer bar & 4 rubber caster wheels (y=26..29)
    c.hline(10, 37, 26, stl[3])
    for wx in (9, 36):
        c.rect(wx, 26, wx + 3, 29, kur[0])
        c.rect(wx + 1, 27, wx + 2, 28, asp[3])
        c.px(wx + 1, 27, stl[5])

    # --- 3/4 Foldable Ambulance Litter Frame & Orange-Canvas Stretcher Bed (x=2..45, y=8..18) ---
    # Protruding left & right pole carry handles with red rubber grips (x=2..6, x=41..45)
    for hx0, y_h in ((2, 11), (2, 16), (41, 11), (41, 16)):
        c.rect(hx0, y_h, hx0 + 4, y_h + 2, kur[0])
        c.hline(hx0 + 1, hx0 + 3, y_h + 1, red[3] if hx0 in (2, 41) else stl[4])

    # 3/4 Stretcher Deck (x=6..41, y=9..18)
    c.rect(6, 9, 41, 18, kur[0])
    # Slightly raised inclined backrest head section on left (x=7..15, y=8..16)
    c.rect(6, 7, 15, 16, kur[0])
    c.rect(7, 8, 14, 15, aka[5])
    c.hline(7, 14, 8, aka[6])
    # White triage head pad on incline
    c.rect(8, 9, 13, 14, kin[4])
    c.hline(8, 12, 9, kin[5])

    # Main Taut Weathered Emergency-Orange Canvas Litter Surface (x=15..40, y=10..16)
    c.rect(15, 10, 40, 16, aka[5])
    c.hline(15, 40, 10, aka[6])
    c.hline(15, 40, 15, org[2])  # worn stained canvas crease
    c.rect(24, 12, 28, 14, wod[3])  # dried blood/dirt smudge

    # Two Heavy Black/Grey Nylon Patient Restraint Straps with Metal Quick-Release Buckles!
    for sx in (19, 31):
        c.rect(sx, 9, sx + 2, 18, kur[0])
        c.vline(sx + 1, 10, 17, asp[4])
        c.rect(sx, 12, sx + 2, 14, stl[6])  # gleaming steel buckle in center

    # Front aluminum stretcher side pole rail (x=6..41, y=16..18)
    c.hline(6, 41, 16, stl[6])
    c.hline(6, 41, 17, stl[3])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w01-med-bio — 32x32px (2x2, Class C)
# 바이오해저드 폐기물 드럼 — Sealed yellow-and-rust biohazard drum with hazard trefoil.
# ---------------------------------------------------------------------------
def make_med_bio() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    red = R["red"]
    wod = R["wood"]
    wht = R["white"]

    # Ground contact shadow
    c.ellipse(16.0, 28.5, 13.0, 2.4, ink[0])

    # --- Main 3/4 Cylindrical 55-Gallon Yellow Biohazard Steel Drum (x=4..22, y=3..28) ---
    c.rect(4, 5, 22, 28, kur[0])
    # Cylindrical vertical shading (top-left light on left rib, shadow on right)
    for x in range(5, 22):
        rel = (x - 5) / 16.0
        if rel < 0.18:
            col = cha[5]
        elif rel < 0.42:
            col = cha[7]
        elif rel < 0.72:
            col = cha[6]
        elif rel < 0.88:
            col = cha[4]
        else:
            col = cha[3]
        c.vline(x, 6, 27, col)

    # Rolled Horizontal Drum Stiffener Ribs (y=12..13 & y=21..22)
    for ry in (12, 21):
        c.hline(4, 22, ry, cha[7])
        c.hline(5, 21, ry + 1, cha[3])

    # 3/4 Elliptical Clamped Steel Lid Ring on Top of Drum (cx=13.0, cy=5.5)
    c.ellipse(13.0, 5.5, 9.2, 2.6, kur[0])
    c.ellipse(13.0, 5.5, 8.2, 1.9, stl[5])  # galvanized locking ring
    c.ellipse(13.0, 5.5, 7.0, 1.3, cha[5])  # yellow recessed drum lid
    c.rect(9, 5, 10, 6, red[4])  # red bung seal plug
    c.rect(17, 6, 19, 7, stl[6])  # ring lever bolt clamp

    # Bold Stenciled Biohazard Trefoil Emblem on Center Drum Band (cx=13, cy=17)
    c.rect(10, 14, 16, 20, cha[6])
    # 3 dark/red trefoil crescents around central core pixel (13, 17)
    c.px(13, 15, kur[0])
    c.px(12, 15, red[2])
    c.px(14, 15, red[2])
    c.px(11, 18, kur[0])
    c.px(11, 19, red[2])
    c.px(15, 18, kur[0])
    c.px(15, 19, red[2])
    c.px(12, 17, kur[0])
    c.px(14, 17, kur[0])
    c.px(13, 18, kur[0])
    c.px(13, 17, cha[7])  # center negative-space ring hole

    # Heavy Rust Patches & Corrosion along lower rim of yellow drum
    c.rect(5, 24, 10, 27, wod[3])
    c.px(7, 23, cha[3])
    c.rect(17, 25, 21, 27, wod[2])
    c.hline(6, 20, 28, kur[0])

    # --- Companion Red Medical Sharps Disposal Bin beside Drum on Right (x=21..28, y=16..28) ---
    c.rect(21, 16, 28, 28, kur[0])
    c.rect(22, 16, 27, 18, wht[5])  # white flip-top sharps lid
    c.px(24, 17, kur[0])  # needle drop slot
    c.rect(22, 19, 27, 27, red[3])
    c.vline(22, 19, 27, red[4])
    c.rect(24, 22, 25, 24, cha[7])  # tiny yellow hazard label

    return c


# ---------------------------------------------------------------------------
# 8. wl-w01-med-dsk — 48x32px (3x2, Class B)
# 야전 의무관 진료 책상 — Cluttered steel desk with desk lamp, syringe tin, and ledger.
# ---------------------------------------------------------------------------
def make_med_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mos = R["moss"]
    wht = R["white"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    gls = R["glass"]
    wod = R["wood"]

    # Ground contact shadow
    c.ellipse(23.5, 28.5, 21.5, 2.3, ink[0])
    c.rect(4, 27, 43, 29, kur[0])

    # --- 3/4 Dented Olive-Steel Field Medic Desk (x=3..44, y=10..29) ---
    # 3/4 Top Desktop Plane (x=3..44, y=10..18)
    c.rect(3, 10, 44, 18, kur[0])
    c.rect(4, 11, 43, 17, stl[3])
    c.hline(4, 43, 11, stl[5])
    c.vline(4, 11, 17, stl[5])
    c.hline(4, 43, 17, stl[4])  # crisp 3/4 front desk lip
    c.hline(3, 44, 18, kur[0])

    # Front Kneehole, Left Steel Legs & Right 2-Drawer Medic Pedestal (y=19..29)
    c.rect(5, 19, 29, 27, ink[0])
    # Left tubular steel desk legs (x=4..6 and inner back leg x=9..10)
    c.rect(4, 19, 6, 29, kur[0])
    c.vline(5, 19, 28, mos[3])
    c.rect(9, 20, 10, 26, kur[1])
    # Center slim pencil drawer under desktop (x=8..28, y=19..21)
    c.rect(8, 19, 28, 21, mos[2])
    c.hline(16, 19, 20, stl[5])

    # Right Pedestal Cabinet with Stenciled White Circle + Red Cross Emblem! (x=29..43, y=19..29)
    c.rect(29, 19, 43, 29, kur[0])
    c.rect(30, 19, 42, 28, mos[2])
    c.vline(30, 19, 28, mos[3])
    c.hline(30, 42, 23, kur[0])  # drawer divider
    # Stenciled red cross badge on lower front panel (cx=36, cy=25)
    c.rect(34, 24, 38, 27, wht[4])
    c.vline(36, 24, 27, red[3])
    c.hline(35, 37, 25, red[3])
    c.hline(35, 37, 21, stl[5])  # upper drawer handle
    c.rect(40, 26, 42, 28, wod[3])  # rust corner

    # --- Cluttered Triage Props on 3/4 Desktop Plane ---
    # 1) Articulated Brass/Green Gooseneck Desk Lamp on Back-Left casting warm glow (x=6..15, y=2..14)
    c.rect(6, 12, 10, 14, kur[0])  # weighted lamp base
    c.hline(7, 9, 13, mos[4])
    c.line(7, 12, 6, 5, cha[5])  # gooseneck arm rising
    c.line(6, 5, 10, 3, cha[6])  # arm arching forward
    # Bell lampshade tilted down-right (x=10..15, y=3..7)
    c.rect(10, 3, 15, 7, kur[0])
    c.rect(11, 4, 14, 5, mos[4])
    c.hline(11, 14, 6, cha[7])  # glowing warm bulb underside!
    # Warm light pool on desk under lamp
    c.rect(11, 12, 22, 16, stl[4])

    # 2) Open Paper Triage Ledger with Red Cross Stamp & Handwritten Lines in Center (x=14..26, y=11..16)
    c.rect(14, 11, 26, 16, kur[0])
    c.rect(15, 12, 19, 15, yel[5])  # left page
    c.rect(21, 12, 25, 15, yel[4])  # right page
    c.vline(20, 12, 15, wod[2])  # spine crease
    c.hline(16, 18, 13, kur[2])
    c.hline(16, 18, 14, red[3])
    c.hline(22, 24, 13, kur[2])
    c.px(23, 14, red[3])

    # 3) Open Hinged Stainless Syringe & Ampoule Sterilization Tin on Right (x=28..37, y=10..16)
    c.rect(28, 9, 37, 12, kur[0])  # flipped-open lid behind tin
    c.rect(29, 10, 36, 11, cwh[4])
    c.rect(28, 12, 37, 16, kur[0])  # open tin tray
    c.rect(29, 13, 36, 15, stl[2])
    # Glass syringe & blue ampoules glinting inside tin
    c.hline(30, 34, 14, cwh[5])
    c.px(35, 14, gls[5])
    c.px(31, 13, gls[5])

    # 4) Amber Antiseptic Bottle on Far-Right Corner (x=39..42, y=9..15)
    c.rect(39, 10, 42, 15, kur[0])
    c.px(40, 9, wht[5])
    c.rect(40, 11, 41, 14, cha[5])
    c.px(40, 12, wht[5])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w01-med-scr — 48x48px (3x3, Class A)
# 천막 병실 가림막 — Folding hospital privacy screen with yellowing cloth panels.
# ---------------------------------------------------------------------------
def make_med_scr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    yel = R["yellow"]
    kin = R["kinari"]
    crm = R["cream"]
    red = R["red"]
    brk = R["brick"]
    cha = R["cha"]
    wod = R["wood"]

    # Zig-zag ground contact shadow matching the 3 hinged folding leaves
    c.ellipse(23.5, 44.0, 21.0, 2.5, ink[0])
    c.line(5, 44, 18, 40, kur[0])
    c.line(18, 40, 30, 44, kur[0])
    c.line(30, 44, 42, 40, kur[0])

    # Helper to draw one 3/4 angled tubular steel frame + taut yellowed cloth curtain leaf
    # y_left_top -> y_right_top creates unmistakable 3/4 zig-zag folding depth!
    def draw_panel(x0: int, x1: int, y_lt: int, y_rt: int, lit: bool, patch_mode: int) -> None:
        w = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / w
            yt = int(round(y_lt + t * (y_rt - y_lt)))
            yb = yt + 31  # panel height 31px (frame), caster legs below

            # Top & bottom white-enamel tubular steel frame bars
            c.px(x, yt, kur[0])
            c.px(x, yt + 1, cwh[5] if lit else cwh[3])
            c.px(x, yt + 2, kur[0])

            c.px(x, yb - 2, kur[0])
            c.px(x, yb - 1, cwh[4] if lit else stl[3])
            c.px(x, yb, kur[0])

            # Yellowed hospital cotton curtain stretched inside frame (yt+4 .. yb-4)
            # 1px air gap with tie loops at top & bottom (yt+3 and yb-3)
            if (x - x0) % 3 == 1:
                c.px(x, yt + 3, kin[4])
                c.px(x, yb - 3, kin[3])

            if x0 + 1 <= x <= x1 - 1:
                # Vertical cloth pleat shading
                pleat = (x - x0) % 4
                if lit:
                    ccol = yel[5] if pleat == 1 else (yel[4] if pleat != 3 else yel[3])
                else:
                    ccol = yel[3] if pleat == 1 else (yel[2] if pleat != 3 else kin[1])
                c.vline(x, yt + 4, yb - 4, ccol)
                c.px(x, yt + 4, crm[5] if lit else kin[3])
                c.px(x, yb - 4, kur[1])

        # Vertical steel hinge tubes on left & right of leaf
        for vx, vy_top in ((x0, y_lt), (x1, y_rt)):
            c.vline(vx, vy_top, vy_top + 35, kur[0])

        # Panel-specific wasteland clinic weathering details:
        mid_x = (x0 + x1) // 2
        mid_yt = (y_lt + y_rt) // 2
        if patch_mode == 0:
            # Left leaf: sewn off-white cloth patch & rust stain near lower corner
            c.rect(x0 + 3, mid_yt + 16, x0 + 8, mid_yt + 21, kin[2])
            c.rect(x0 + 4, mid_yt + 17, x0 + 7, mid_yt + 20, crm[4])
            c.vline(x0 + 3, mid_yt + 22, mid_yt + 26, cha[4])
        elif patch_mode == 1:
            # Center leaf (recessed/angled): faded red medical cross stenciled in center!
            c.vline(mid_x, mid_yt + 11, mid_yt + 17, brk[4])
            c.vline(mid_x + 1, mid_yt + 11, mid_yt + 17, red[3])
            c.hline(mid_x - 2, mid_x + 3, mid_yt + 14, brk[4])
            c.hline(mid_x - 1, mid_x + 2, mid_yt + 13, red[3])
        else:
            # Right leaf (lit): dried rust/iodine splatter & safety-pinned tear
            c.rect(mid_x - 2, mid_yt + 9, mid_x + 2, mid_yt + 13, cha[5])
            c.px(mid_x, mid_yt + 11, wod[3])
            c.hline(mid_x - 1, mid_x + 2, mid_yt + 20, stl[5])

    # Three Folding Zig-Zag Panels:
    # Panel 1 (Left: x=5..18, forward-left y=8 -> back-hinge y=4, bright lit)
    draw_panel(5, 18, 8, 4, lit=True, patch_mode=0)
    # Panel 2 (Center: x=18..30, back-hinge y=4 -> forward-hinge y=9, angled shadow)
    draw_panel(18, 30, 4, 9, lit=False, patch_mode=1)
    # Panel 3 (Right: x=30..42, forward-hinge y=9 -> back-right y=5, bright lit)
    draw_panel(30, 42, 9, 5, lit=True, patch_mode=2)

    # Vertical tubular steel posts, hinge knuckles & 4 splayed wheeled caster feet!
    for px0, y_top in ((5, 8), (18, 4), (30, 9), (42, 5)):
        c.rect(px0, y_top, px0 + 1, y_top + 35, kur[0])
        c.vline(px0, y_top + 1, y_top + 33, cwh[5] if px0 in (5, 30) else stl[4])
        # Brass hinge collars between panels
        if px0 in (18, 30):
            c.rect(px0, y_top + 8, px0 + 1, y_top + 9, cha[5])
            c.rect(px0, y_top + 24, px0 + 1, y_top + 25, cha[5])
        # Splayed T-foot & tiny caster wheels at base of post
        yb_foot = y_top + 34
        c.hline(px0 - 2, px0 + 3, yb_foot, kur[0])
        c.hline(px0 - 1, px0 + 2, yb_foot, stl[4])
        c.px(px0 - 2, yb_foot + 1, kur[0])
        c.px(px0 + 3, yb_foot + 1, kur[0])

    return c


def self_w_lim() -> int:
    return 48


# Fix small helper reference cleanly without unused method
Canvas.w_lim = lambda self: self.w  # type: ignore[attr-defined]


# ---------------------------------------------------------------------------
# 10. wl-w01-med-til — 48x32px (3x2, Class D, decal: true)
# 금이 간 병동 타일 바닥 — Cracked dirty clinic floor tiles decal.
# ---------------------------------------------------------------------------
def make_med_til() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    con = R["concrete"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    mos = R["moss"]
    til = R["tile"]
    brk = R["brick"]
    cha = R["cha"]
    wod = R["wood"]

    # Flat broken clinic linoleum/ceramic tile patch decal (organic broken tile edges, zero 3D box elevation)
    # 6px x 6px institutional clinic checkerboard grid across x=3..44, y=2..29, with missing broken corner tiles!
    missing_tiles = {(0, 0), (6, 0), (0, 4), (5, 4), (6, 4)}
    for ty_idx in range(5):  # y = 2 + ty_idx * 5 (5 rows of 5px-tall foreshortened 3/4 floor tiles)
        y0 = 3 + ty_idx * 5
        y1 = y0 + 4
        for tx_idx in range(7):  # x = 3 + tx_idx * 6 (7 cols of 6px-wide tiles)
            if (tx_idx, ty_idx) in missing_tiles:
                continue
            x0 = 3 + tx_idx * 6
            x1 = x0 + 5
            is_green_tile = (tx_idx + ty_idx) % 2 == 1

            # Grout border around each flat clinic tile
            c.rect(x0, y0, x1, y1, con[1])
            if is_green_tile:
                # Institutional pale mint/slate hospital tile
                c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, mos[3])
                c.hline(x0 + 1, x1 - 2, y0 + 1, mos[4])
            else:
                # Dirty off-white clinic tile
                c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, crm[4])
                c.hline(x0 + 1, x1 - 2, y0 + 1, cwh[4])

    # Exposed dark cracked concrete subfloor hole where a center-right tile popped out (tx=4, ty=2 -> x=27..32, y=13..17)
    c.rect(27, 13, 32, 17, kur[1])
    c.rect(28, 14, 31, 16, con[0])
    c.px(29, 15, con[2])

    # Jagged Structural Floor Crack branching diagonally across the clinic tiles
    c.line(10, 6, 18, 13, kur[1])
    c.line(18, 13, 27, 15, kur[0])
    c.line(18, 13, 15, 22, kur[1])
    c.px(19, 12, crm[5])  # subtle chipped edge glint beside crack

    # Dried Rust / Antiseptic / Blood Smudge & Boot Scuff Marks on Tiles
    c.rect(11, 18, 15, 21, brk[3])
    c.px(13, 19, brk[2])
    c.rect(34, 9, 38, 11, cha[4])  # yellowed iodine spill stain
    c.px(36, 10, wod[3])
    c.hline(21, 24, 9, til[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 5x2 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w01-med-cot", 3, 2, "Class B", make_med_cot),
    ("wl-w01-med-ivp", 1, 3, "Class A", make_med_ivp),
    ("wl-w01-med-aut", 3, 2, "Class B", make_med_aut),
    ("wl-w01-med-frg", 2, 3, "Class A", make_med_frg),
    ("wl-w01-med-dec", 3, 3, "Class A", make_med_dec),
    ("wl-w01-med-str", 3, 2, "Class B", make_med_str),
    ("wl-w01-med-bio", 2, 2, "Class C", make_med_bio),
    ("wl-w01-med-dsk", 3, 2, "Class B", make_med_dsk),
    ("wl-w01-med-scr", 3, 3, "Class A", make_med_scr),
    ("wl-w01-med-til", 3, 2, "Class D (decal)", make_med_til),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 23, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl01_scrap_town_bunker - Batch wl01_b06 Field Clinic & Ruined Ward (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(66, 76, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 174, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
