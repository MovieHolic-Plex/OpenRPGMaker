#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b01.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b01
Title: 폐병원 응급실·병실·수술실·영안실 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult hospital horror RPG top-down (distinct top plane + front vertical face, eerie cold clinical fluorescent/surgical light)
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
# 1. oz-w02-hos-bed — 32x48px (2x3, Class A)
# 시트 헝클어진 병원 철제 환자 침대·링거 — Wheeled steel hospital bed with
# rumpled sheet, bent rail, and tilting IV pole.
# ---------------------------------------------------------------------------
def make_hos_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    cha = R["cha"]
    tea = R["teal"]

    # Grounded contact shadows (bed frame + IV pole 5-star caster base)
    c.ellipse(12.0, 43.0, 10.2, 3.2, ink[0])
    c.ellipse(12.0, 43.0, 7.5, 2.0, kur[0])
    c.ellipse(26.0, 41.5, 4.8, 2.2, ink[0])

    # --- Tilting Chrome IV Pole on Right (x=19..30, y=2..43) ---
    # 5-leg caster star base (y=39..43)
    c.line(26, 40, 22, 42, ink[0])
    c.line(26, 40, 30, 42, ink[0])
    c.line(26, 40, 23, 39, stl[2])
    c.line(26, 40, 29, 39, stl[2])
    c.line(26, 39, 23, 41, ibu[5])
    c.line(26, 39, 29, 41, ibu[4])
    for wx, wy in ((22, 42), (30, 42), (26, 43)):
        c.px(wx, wy, kur[1])
        c.px(wx, wy - 1, ibu[5])
    c.rect(25, 38, 27, 40, stl[2])  # weighted collar

    # Tilting chrome pole (tilts slightly left from x=26 at bottom to x=23 at top)
    for y in range(4, 39):
        t = (38 - y) / 34.0
        px_x = int(round(26.0 - 3.0 * t))
        c.px(px_x - 1, y, ink[0])
        c.px(px_x, y, ibu[7] if y % 7 != 0 else stl[4])
        c.px(px_x + 1, y, stl[2])
    # Mid-height locking collar knob at y=22
    c.rect(23, 21, 26, 23, ink[0])
    c.px(24, 22, ibu[6])
    c.px(26, 22, kur[2])

    # Top double ram's-horn IV hooks (x=19..27, y=2..6)
    c.hline(19, 27, 3, ink[0])
    c.hline(20, 26, 4, ibu[6])
    c.px(19, 4, ibu[7])
    c.px(19, 5, stl[4])
    c.px(27, 4, ibu[6])
    c.px(27, 5, stl[3])
    c.px(23, 2, ibu[7])

    # Translucent hanging IV Saline Bag on left hook (x=18..22, y=6..15)
    c.rect(18, 6, 22, 13, ink[0])
    c.rect(19, 7, 21, 8, wht[5])     # air pocket at top of bag
    c.rect(19, 9, 21, 12, gls[5])    # cold saline solution
    c.px(19, 9, gls[6])              # fluorescent highlight
    c.px(20, 10, red[3])             # tiny medical dosage sticker
    c.px(20, 11, wht[6])
    # Drip chamber below bag
    c.rect(19, 14, 21, 16, ink[0])
    c.px(20, 14, wht[6])
    c.px(20, 15, gls[5])

    # --- Rear Tubular Steel Headboard (x=3..21, y=5..15) ---
    # Rear caster hints peeking under head frame
    c.rect(4, 15, 5, 17, kur[1])
    c.rect(19, 15, 20, 17, kur[1])

    # Outer arched chrome tubular frame
    c.rect(3, 6, 21, 15, ink[0])
    c.px(3, 6, None)
    c.px(21, 6, None)
    c.hline(4, 20, 5, ink[0])
    c.hline(4, 20, 6, ibu[7])        # bright cold fluorescent top-rail glare
    c.vline(4, 7, 14, ibu[6])
    c.vline(20, 7, 14, stl[4])
    # Recessed laminated clinical headboard panel (y=8..13)
    c.rect(5, 8, 19, 13, cwh[4])
    c.hline(5, 19, 8, stl[2])
    c.hline(6, 18, 10, tea[3])       # hospital ward color-code band
    c.hline(6, 18, 11, blu[3])

    # --- 3/4 Hospital Mattress & Rumpled Blood-Stained Sheet (x=3..21, y=12..34) ---
    # Outer mattress box border
    c.rect(3, 13, 21, 33, ink[0])
    # Exposed dark-blue vinyl waterproof hospital mattress at bottom-right corner (x=14..20, y=26..32)
    c.rect(14, 26, 20, 32, nav[2])
    c.rect(15, 27, 19, 31, blu[2])
    c.hline(15, 19, 27, blu[3])
    for mx in range(15, 20, 2):
        c.px(mx, 29, nav[1])         # quilted mattress dimples

    # Crooked tossed pillow at head of bed (x=5..15, y=11..17)
    c.rect(5, 11, 15, 17, ink[0])
    c.rect(6, 12, 14, 16, wht[5])
    c.hline(6, 13, 12, wht[6])       # top pillow highlight
    c.hline(6, 14, 16, cwh[2])       # pillow underside crease
    c.px(8, 14, cwh[3])              # head dent crease
    c.px(9, 14, cwh[2])
    # Dried crimson blood soak on right side of pillow
    c.rect(11, 13, 14, 15, mpl[2])
    c.px(12, 14, mpl[0])
    c.px(13, 13, red[2])
    c.px(10, 15, brk[3])

    # Main rumpled white bedsheet pulled diagonally across mattress (x=4..20, y=17..32)
    for y in range(17, 33):
        for x in range(4, 21):
            # Pull-away diagonal exposing blue vinyl mattress on bottom-right
            if x + (y - 25) * 1.1 >= 21.5 and y >= 25:
                continue
            # Diagonal rumpled cloth folds
            fold = (x * 2 + y * 3) % 7
            if fold in (0, 1):
                col = wht[6] if x <= 12 else wht[5]
            elif fold in (2, 3, 4):
                col = wht[4] if y <= 27 else cwh[3]
            else:
                col = cwh[2] if y >= 24 else cwh[3]
            c.px(x, y, col)

    # Sheet fold edge overlapping exposed blue vinyl mattress
    c.line(13, 32, 20, 25, cwh[1])
    c.line(12, 32, 20, 24, wht[6])

    # Horror struggle blood stain soaking center-right of sheet (x=10..17, y=20..26)
    c.ellipse(13.5, 23.0, 3.2, 2.4, brk[3])
    c.ellipse(13.5, 23.0, 2.2, 1.6, mpl[2])
    c.px(13, 23, mpl[0])
    c.px(14, 22, mpl[1])
    c.px(15, 24, red[2])
    c.px(11, 25, mpl[2])
    c.px(9, 21, red[3])              # stray arterial droplet

    # Dangling IV plastic tubing snaking from drip chamber onto bloody sheet
    c.line(20, 17, 19, 21, gls[5])
    c.line(19, 21, 16, 23, gls[4])
    c.px(15, 23, red[3])             # ripped cannula tip with blood backflow

    # Trailing sheet corner draped down over left side of bed (x=2..7, y=24..36)
    c.rect(2, 24, 6, 35, ink[0])
    c.rect(3, 24, 5, 34, wht[4])
    c.vline(3, 24, 33, wht[5])
    c.vline(5, 26, 34, cwh[2])
    c.px(4, 35, ink[0])
    c.px(4, 31, mpl[2])              # blood smear on dangling corner

    # --- Bent & Damaged Left Chrome Guard Rail (x=1..4, y=15..29) ---
    # Bent rail sagging diagonally outward on left
    c.line(3, 15, 1, 23, ink[0])
    c.line(3, 16, 2, 23, ibu[6])
    c.line(2, 23, 3, 28, ibu[4])
    c.px(3, 19, stl[3])              # bent middle stanchion
    c.px(2, 24, ink[0])

    # Right side guard rail (collapsed/lowered along mattress edge x=20..21, y=17..28)
    c.vline(21, 17, 29, ink[0])
    c.vline(20, 18, 28, ibu[5])

    # --- Front 3/4 Steel Footboard, Chart Clipboard & Front Casters (x=3..21, y=32..45) ---
    # Footboard top tubular chrome bar (y=32..33)
    c.rect(3, 32, 21, 40, ink[0])
    c.hline(4, 20, 32, ibu[7])
    c.hline(4, 20, 33, stl[4])
    # Vertical chrome corner legs extending down to casters (y=33..42)
    for lx in (4, 20):
        c.vline(lx - 1 if lx == 4 else lx + 1, 33, 42, ink[0])
        c.vline(lx, 33, 42, ibu[6] if lx == 4 else stl[4])

    # Front vertical laminated footboard panel (x=5..19, y=34..39)
    c.rect(5, 34, 19, 39, cwh[3])
    c.hline(5, 19, 34, cwh[5])
    c.hline(5, 19, 38, tea[2])       # teal hospital stripe matching headboard
    c.hline(5, 19, 39, stl[2])       # steel bed-frame crossbeam

    # Hanging Korean Patient Chart Clipboard on front footboard (x=10..15, y=33..39)
    c.rect(9, 33, 15, 39, ink[0])
    c.rect(10, 34, 14, 38, wht[5])
    c.hline(11, 13, 33, ibu[7])     # silver bulldog clip on rail
    c.hline(11, 13, 35, blu[3])      # patient header bar
    c.px(11, 37, stl[3])
    c.px(12, 37, stl[3])
    c.px(13, 37, red[3])             # urgent red triage stamp

    # Under-bed steel crank handle & cross-axle (y=40..42)
    c.hline(5, 19, 40, ink[0])
    c.rect(15, 40, 17, 42, stl[4])
    c.px(16, 42, ibu[6])             # folded crank knob

    # Front left & right hospital rubber swivel caster wheels (y=42..45)
    for wx in (4, 19):
        c.rect(wx - 1, 42, wx + 2, 45, ink[0])
        c.rect(wx, 42, wx + 1, 43, ibu[5])  # chrome fork
        c.rect(wx, 44, wx + 1, 45, kur[2])  # grey rubber hospital caster
        c.px(wx + 1, 43, red[3])            # red wheel-lock pedal

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-hos-op — 64x48px (4x3, Class A)
# 무영등 켜진 수술실 수술대·의료 카트 — Dimly illuminated steel operating
# table under an overhead surgical lamp and monitor.
# ---------------------------------------------------------------------------
def make_hos_op() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tea = R["teal"]
    fol = R["foliage"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    cha = R["cha"]
    mos = R["moss"]

    # --- Grounded Contact Shadows ---
    c.ellipse(8.0, 39.5, 6.2, 2.4, ink[0])     # vital-signs monitor stand
    c.ellipse(15.5, 36.5, 3.5, 1.8, ink[0])    # surgical lamp floor boom base
    c.ellipse(30.5, 41.5, 13.5, 3.8, ink[0])   # operating table hydraulic base
    c.ellipse(30.5, 41.5, 10.0, 2.5, kur[0])
    c.ellipse(54.0, 43.0, 7.5, 2.6, ink[0])    # Mayo surgical instrument cart

    # --- Rear-Left Boom Column for Overhead Surgical Lamp (x=14..17, y=4..37) ---
    c.rect(13, 34, 18, 37, ink[0])
    c.rect(14, 35, 17, 36, stl[3])
    for y in range(6, 35):
        c.px(14, y, ink[0])
        c.px(15, y, ibu[6])
        c.px(16, y, stl[3])
        c.px(17, y, ink[0])

    # --- Left Rolling Vital-Signs ECG Monitor Tower (x=2..13, y=13..40) ---
    # 4-caster rolling stand base (y=36..40)
    c.hline(3, 12, 38, ink[0])
    c.hline(4, 11, 37, stl[4])
    for wx, wy in ((3, 39), (12, 39), (7, 40)):
        c.px(wx, wy, kur[1])
        c.px(wx, wy - 1, ibu[5])
    # Stand pole & mid utility basket (y=25..37)
    for y in range(25, 38):
        c.px(7, y, ink[0])
        c.px(8, y, ibu[5])
        c.px(9, y, ink[0])
    c.rect(4, 29, 11, 33, ink[0])
    c.rect(5, 30, 10, 32, cwh[2])    # cable/defib basket
    c.px(6, 30, red[3])

    # Monitor CRT/LCD Unit (x=2..13, y=13..25)
    c.rect(2, 13, 13, 25, ink[0])
    # 3/4 Top housing plane (y=14..15)
    c.rect(3, 14, 12, 15, cwh[4])
    c.hline(3, 11, 14, wht[5])
    # Glowing red flatline alarm beacon on top-right of monitor (x=10..11, y=12..13)
    c.rect(10, 11, 12, 13, ink[0])
    c.px(11, 12, red[4])
    c.px(10, 12, red[3])
    # Front bezel & dark glass ECG screen (x=3..12, y=16..24)
    c.rect(3, 16, 12, 24, cwh[2])
    c.rect(4, 17, 11, 22, kur[0])
    # Glowing green erratic spike -> eerie flatline trace!
    c.px(4, 20, fol[5])
    c.px(5, 20, fol[5])
    c.px(6, 18, fol[6])              # last heartbeat spike
    c.px(7, 21, fol[5])
    c.hline(8, 11, 20, fol[6])       # flatline
    # Cyan SpO2 readout & red alarm LED on lower bezel
    c.hline(5, 7, 18, gls[5])
    c.px(10, 18, red[4])
    c.px(5, 23, fol[5])
    c.px(7, 23, red[4])
    c.px(10, 23, ibu[5])
    # Coiled ECG sensor wires looping toward operating table (x=11..18, y=23..28)
    c.line(11, 24, 15, 27, ink[0])
    c.line(12, 23, 16, 26, tea[3])
    c.px(15, 25, red[3])

    # --- Center Heavy Hydraulic Stainless-Steel Operating Table (x=13..46, y=18..43) ---
    # Heavy 3/4 stepped stainless-steel floor base plate (x=21..40, y=36..43)
    c.rect(21, 37, 40, 42, ink[0])
    c.px(21, 37, None)
    c.px(40, 37, None)
    # Top plane of base pedestal (y=37..39)
    c.rect(22, 37, 39, 39, stl[5])
    c.hline(23, 38, 37, ibu[7])      # brushed steel bevel highlight
    # Front vertical step of base pedestal (y=40..41)
    c.rect(22, 40, 39, 41, stl[2])
    c.hline(22, 39, 42, ink[0])
    # Red/black hydraulic foot-pump pedals on base front-left
    c.rect(23, 39, 25, 41, red[3])
    c.rect(36, 39, 38, 41, kur[2])

    # Telescoping hydraulic bellows column (x=27..34, y=29..37)
    c.rect(27, 29, 34, 37, ink[0])
    for y in range(30, 37):
        if y % 2 == 0:
            c.hline(28, 33, y, kur[3])
            c.px(29, y, stl[4])
        else:
            c.hline(28, 33, y, kur[1])

    # Under-table stainless steel chassis & accessory side rail (x=15..45, y=26..30)
    c.rect(15, 27, 44, 30, ink[0])
    c.hline(16, 43, 28, ibu[6])      # gleaming chrome accessory rail
    c.hline(16, 43, 29, stl[3])
    # Tilt handwheels under head section
    c.rect(19, 29, 21, 31, ink[0])
    c.px(20, 30, ibu[6])

    # 3/4 Articulated 3-Section Operating Tabletop (x=13..46, y=18..27)
    # Head section (x=13..19, y=19..26), Torso section (x=20..36, y=18..27), Split leg section (x=37..46, y=19..27)
    c.rect(13, 19, 19, 26, ink[0])
    c.rect(20, 18, 36, 27, ink[0])
    c.rect(37, 19, 46, 27, ink[0])

    # Head cushion (dark clinical teal, slightly angled)
    c.rect(14, 20, 18, 24, tea[2])
    c.hline(14, 18, 20, tea[3])
    c.hline(14, 18, 25, tea[1])      # cushion front thickness

    # Split leg cushions on right (x=38..45, y=20..26) with cold light falloff
    c.rect(38, 20, 45, 24, tea[2])
    c.hline(38, 45, 20, tea[3])
    c.hline(38, 45, 22, ink[0])      # split leg seam between left/right leg boards
    c.hline(38, 45, 25, tea[1])
    c.hline(38, 45, 26, stl[3])

    # Main torso cushion illuminated by cold overhead surgical lamp! (x=21..35, y=19..26)
    c.rect(21, 19, 35, 25, tea[3])
    # Eerie surgical spotlight pool across center of table & sterile surgical drape!
    c.rect(22, 19, 34, 24, tea[4])
    c.rect(24, 19, 32, 23, cwh[4])   # pale sterile surgical sheet under lamp glare
    c.rect(25, 20, 31, 22, wht[6])   # intense cold surgical light core!
    c.px(24, 20, gls[6])
    c.px(32, 21, gls[6])

    # Draped surgical sheet hanging down front of operating table (x=21..35, y=24..33)
    c.rect(21, 25, 34, 32, ink[0])
    for y in range(24, 32):
        for x in range(22, 34):
            if (x + y) % 3 == 0:
                col = tea[4] if y <= 26 else tea[3]
            else:
                col = tea[3] if y <= 27 else tea[2]
            c.px(x, y, col)
    c.px(22, 32, None)
    c.px(34, 32, None)

    # Dark coagulated blood pool & surgical horror splatter across illuminated drape!
    c.ellipse(28.5, 22.0, 3.6, 1.9, mpl[2])
    c.ellipse(28.5, 22.0, 2.2, 1.1, mpl[0])
    c.px(27, 21, red[3])             # wet crimson glint under surgical lamp
    c.px(30, 23, red[2])
    # Blood dripping down front surgical drape
    c.vline(27, 24, 30, mpl[1])
    c.vline(28, 24, 28, mpl[2])
    c.vline(30, 25, 31, mpl[1])
    c.px(27, 31, red[2])
    # Blood droplets on stainless hydraulic base below
    c.px(27, 38, mpl[2])
    c.px(28, 39, mpl[1])

    # Dangling dark leather wrist restraint strap hanging off front-left rail (x=17..19, y=26..34)
    c.vline(18, 26, 33, ink[0])
    c.vline(17, 26, 32, cha[2])
    c.px(17, 33, ibu[7])             # unbuckled metal clasp

    # --- Overhead Articulated Multi-Lens Surgical Lamp (무영등, x=15..41, y=1..13) ---
    # Double-jointed ceiling/boom suspension arm connecting rear post (15,6) to lamp yoke (30,4)
    c.line(15, 7, 22, 2, ink[0])
    c.line(15, 8, 22, 3, cwh[4])
    c.line(16, 8, 22, 4, stl[3])
    c.rect(21, 1, 24, 4, ink[0])     # elbow pivot joint
    c.rect(22, 2, 23, 3, ibu[6])
    c.line(24, 2, 30, 3, ink[0])
    c.line(24, 3, 30, 4, cwh[5])
    # C-yoke gimbal holding circular lamp head
    c.line(30, 3, 39, 6, ink[0])
    c.line(30, 4, 38, 6, stl[4])

    # Large 3/4 Elliptical Shadowless Surgical Lamp Dome (cx=29.5, cy=8.5, rx=9.2, ry=4.3)
    c.ellipse(29.5, 8.5, 9.5, 4.5, ink[0])
    # Upper sterile enamel/steel dome (y=5..8)
    c.ellipse(29.5, 7.8, 8.4, 3.2, cwh[3])
    c.ellipse(28.5, 7.0, 6.2, 2.0, cwh[5])
    c.hline(26, 31, 6, wht[6])
    # Illuminated lower surgical multi-reflector face (tilted toward operating table, y=8..11)
    c.ellipse(29.5, 9.4, 8.0, 2.6, gls[4])
    c.ellipse(29.5, 9.5, 6.8, 2.0, gls[6])
    # 5 dazzling multi-lens surgical LED pods + central sterile positioning handle!
    for lx, ly in ((24, 9), (27, 8), (32, 8), (35, 9), (26, 10), (33, 10)):
        c.px(lx, ly, wht[6])
    c.rect(29, 9, 30, 12, ink[0])    # central sterile grab handle projecting down
    c.vline(29, 9, 11, ibu[6])

    # --- Right-Front Stainless-Steel Mayo Surgical Instrument Cart (x=47..61, y=24..45) ---
    # 4 vertical tubular chrome legs (x=48, x=60 front; x=50, x=58 rear hints)
    for lx in (48, 60):
        c.vline(lx - 1 if lx == 48 else lx + 1, 26, 43, ink[0])
        c.vline(lx, 26, 43, ibu[6] if lx == 48 else stl[4])
        # Caster wheels at y=43..45
        c.rect(lx - 1, 43, lx + 1, 45, ink[0])
        c.px(lx, 44, kur[2])
        c.px(lx, 43, ibu[5])

    # Lower 3/4 stainless shelf (x=48..60, y=35..40)
    c.rect(48, 35, 60, 40, ink[0])
    c.rect(49, 36, 59, 38, stl[3])
    c.hline(49, 59, 39, stl[2])
    # Folded green sterile surgical pack & dark specimen jar on lower shelf
    c.rect(50, 34, 54, 37, ink[0])
    c.rect(51, 35, 53, 36, mos[4])
    c.hline(51, 53, 35, tea[4])
    c.rect(55, 33, 58, 37, ink[0])
    c.rect(56, 34, 57, 36, gls[3])
    c.px(56, 35, mpl[2])             # bloody tissue specimen in jar

    # Upper 3/4 rimmed stainless surgical tray (x=47..61, y=24..31)
    c.rect(47, 24, 61, 31, ink[0])
    # Top tray interior plane (y=25..28)
    c.rect(48, 25, 60, 28, stl[4])
    c.hline(48, 60, 24, ibu[7])      # bright back rim
    # Front tray lip (y=29..30)
    c.hline(48, 60, 29, ibu[6])
    c.hline(48, 60, 30, stl[2])

    # Glinting surgical scalpels, forceps & bloody kidney dish on upper tray!
    c.line(49, 26, 51, 28, wht[6])   # scalpel 1
    c.px(49, 26, red[3])             # bloody blade tip
    c.line(52, 26, 53, 28, ibu[7])   # forceps
    # Kidney dish with blood-soaked surgical gauze on right of tray (x=55..59, y=25..28)
    c.rect(55, 25, 59, 28, stl[1])
    c.rect(56, 26, 58, 27, mpl[2])
    c.px(57, 26, red[3])
    c.px(58, 26, wht[5])             # corner of bloody gauze

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-hos-morg — 64x48px (4x3, Class A)
# 영안실 스테인리스 시체 안치 냉장 서랍 — Cold brushed-steel morgue
# refrigeration wall with one tagged drawer pulled half open.
# ---------------------------------------------------------------------------
def make_hos_morg() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]

    # Grounded cold morgue base shadow + extended shadow under open cadaver drawer
    c.rect(3, 39, 60, 43, ink[0])
    c.px(3, 39, None)
    c.px(60, 39, None)
    c.ellipse(31.5, 44.5, 11.5, 2.8, ink[0])
    c.ellipse(31.5, 44.5, 8.5, 1.8, kur[0])

    # --- Main Brushed-Steel Morgue Refrigeration Bank (x=4..59, y=2..41) ---
    c.rect(4, 2, 59, 41, ink[0])

    # 1. 3/4 Top Refrigeration Header Deck (x=5..58, y=3..9)
    for y in range(3, 9):
        col = stl[5] if y <= 5 else stl[4]
        c.hline(5, 58, y, col)
    c.hline(5, 58, 3, ibu[6])        # top rear highlight
    c.hline(5, 58, 9, ibu[7])        # sharp 3/4 front overhang bevel!
    c.hline(5, 58, 10, stl[1])       # recessed shadow under top overhang

    # Top deck compressor louver vents (left & right) + central digital thermostat box
    for vx0 in (8, 43):
        c.rect(vx0, 4, vx0 + 12, 7, stl[2])
        for vy in (5, 7):
            c.hline(vx0 + 1, vx0 + 11, vy, ink[0])
    # Central digital cryostat control box (x=25..38, y=3..8)
    c.rect(25, 2, 38, 8, ink[0])
    c.rect(26, 3, 37, 4, ibu[6])     # 3/4 top of control box
    c.rect(26, 5, 37, 7, kur[1])     # dark front control readout
    c.hline(28, 32, 6, gls[6])       # eerie cold cyan "-04 C" digital glow
    c.px(35, 6, red[4])              # red warning LED

    # 2. Front Brushed-Stainless Chassis & Kickplate (x=5..58, y=11..40)
    for y in range(11, 39):
        for x in range(5, 58):
            # Subtle diagonal brushed-steel sheen across cold metal bank
            sheen = (x + y * 2) % 13
            if sheen in (0, 1):
                col = ibu[5]
            elif sheen in (2, 3, 4):
                col = stl[5]
            else:
                col = stl[4]
            c.px(x, y, col)
    # Recessed dark stainless kick-plinth at base (y=39..40)
    c.rect(5, 39, 58, 40, stl[1])
    c.hline(5, 58, 38, ink[0])

    # Helper for closed brushed-steel cadaver vault doors
    def draw_vault_door(x0: int, y0: int, x1: int, y1: int, ajar: bool = False, tag_red: bool = False) -> None:
        # Rubber cold-seal gasket border
        c.rect(x0, y0, x1, y1, ink[0])
        if ajar:
            # Slightly cracked open on left side revealing pitch-black cold vault slit + dried drip!
            c.vline(x0 + 1, y0 + 1, y1 - 1, ink[0])
            dx0 = x0 + 2
        else:
            dx0 = x0 + 1
        # Raised brushed stainless door leaf
        for dy in range(y0 + 1, y1):
            for dx in range(dx0, x1):
                diag = (dx - dx0) - (dy - y0)
                if -2 <= diag <= 1:
                    col = ibu[6]     # crisp diagonal cold-fluorescent steel reflection!
                elif diag < -2:
                    col = stl[5]
                else:
                    col = stl[3]
                c.px(dx, dy, col)
        # Bevel highlights & shadows on door leaf
        c.hline(dx0, x1 - 1, y0 + 1, ibu[7])
        c.vline(dx0, y0 + 1, y1 - 1, ibu[6])
        c.hline(dx0, x1 - 1, y1 - 1, stl[2])
        c.vline(x1 - 1, y0 + 1, y1 - 1, stl[2])

        # Numbered stainless ID card frame centered near top of door
        cx_m = (dx0 + x1) // 2
        c.rect(cx_m - 2, y0 + 2, cx_m + 2, y0 + 5, stl[1])
        c.rect(cx_m - 1, y0 + 3, cx_m + 1, y0 + 4, red[3] if tag_red else wht[5])

        # Heavy chrome cam-lock compression latch lever on right side
        hy = (y0 + y1) // 2
        c.rect(x1 - 4, hy - 1, x1 - 1, hy + 2, ink[0])
        c.hline(x1 - 3, x1 + 1, hy, ibu[7])
        c.px(x1 - 3, hy + 1, stl[3])

        # Cold frost condensation along bottom door seam
        c.px(dx0 + 1, y1 - 1, gls[5])
        c.px(dx0 + 2, y1 - 1, gls[6])

    # Upper Row Doors: #01 (left), #02 (center), #03 (right — slightly ajar with dark stain!)
    draw_vault_door(6, 12, 21, 23)
    draw_vault_door(24, 12, 39, 23)
    draw_vault_door(42, 12, 57, 23, ajar=True, tag_red=True)
    # Dark rusty blood seep below ajar upper-right vault #03
    c.vline(43, 23, 27, mpl[1])
    c.px(44, 24, mpl[2])

    # Lower Row Closed Doors: #04 (left), #06 (right)
    draw_vault_door(6, 25, 21, 37)
    draw_vault_door(42, 25, 57, 37)

    # --- 3. Center-Lower Vault #05 (x=24..39, y=25..37) — PULLED HALF OPEN IN 3/4! ---
    # Deep freezing vault cavity inside wall
    c.rect(24, 25, 39, 37, ink[0])
    c.rect(25, 26, 38, 33, gls[0])   # icy blue-black depth
    c.hline(25, 38, 26, gls[2])      # inner frost ceiling glint

    # Swung-open heavy insulated vault door leaf on left of cavity (x=18..24, y=25..39, foreshortened!)
    c.rect(18, 25, 24, 39, ink[0])
    c.rect(19, 26, 23, 38, stl[4])
    c.vline(19, 26, 38, ibu[7])      # outer thickness edge of open door
    c.vline(23, 26, 38, stl[2])      # inner gasket side
    c.rect(17, 31, 19, 33, ibu[6])   # protruding cam-lock latch on swung-out door

    # Telescoping stainless roller rails & pulled-out 3/4 Cadaver Tray (x=23..40, y=29..44)
    # Side roller rails extending forward from vault
    for rx in (23, 40):
        c.vline(rx, 30, 43, ink[0])
    c.vline(24, 30, 43, ibu[6])
    c.vline(39, 30, 43, stl[4])
    # Front lip & pull-bar handle of cadaver tray (y=42..44)
    c.rect(23, 42, 40, 44, ink[0])
    c.hline(24, 39, 42, ibu[7])
    c.hline(24, 39, 43, stl[3])
    c.rect(28, 43, 35, 45, ink[0])   # tray front pull handle
    c.hline(29, 34, 44, ibu[6])

    # Stainless tray bed floor visible around shroud (x=25..38, y=29..41)
    c.rect(25, 29, 38, 41, stl[2])

    # Rumpled cold white/grey morgue shroud draped over cadaver on tray (x=25..38, y=28..41)
    for y in range(28, 41):
        for x in range(26, 38):
            # Body ridge contour (two leg ridges side-by-side leading forward)
            on_left_leg = 27 <= x <= 30
            on_right_leg = 33 <= x <= 36
            if on_left_leg or on_right_leg:
                col = wht[5] if (x + y) % 4 != 0 else cwh[4]
                if x in (28, 34) and y <= 38:
                    col = wht[6]     # cold overhead light along shin ridges
            elif x in (31, 32):
                col = cwh[2]         # sunken fold valley between legs
            else:
                col = cwh[3]
            c.px(x, y, col)
    # Dark fluid soak stain through shroud at mid-left
    c.rect(27, 31, 29, 33, mpl[2])
    c.px(28, 32, mpl[1])

    # Pale icy-grey bare cadaver feet emerging from bottom of shroud at front of tray (y=38..41)
    # Left foot (x=28..30, y=38..41)
    c.rect(28, 38, 30, 41, ink[0])
    c.rect(28, 39, 29, 40, cwh[4])
    c.px(28, 38, gls[6])             # pale icy toes
    # Right foot (x=33..35, y=38..41) with toe-tag string!
    c.rect(33, 38, 35, 41, ink[0])
    c.rect(34, 39, 35, 40, cwh[4])
    c.px(34, 38, gls[6])

    # Iconic Yellow/Manila Korean Morgue Toe-Tag dangling over front-right of tray! (x=34..39, y=41..46)
    c.line(35, 40, 36, 42, wht[4])   # string tied to right big toe
    c.rect(34, 42, 39, 46, ink[0])
    c.rect(35, 43, 38, 45, cha[7])   # manila/yellow tag card
    c.px(35, 43, yel[5])
    c.px(37, 44, red[3])             # red coroner seal stamp

    # Eerie cold blue-white vapor / frost wisps spilling out of open drawer
    for fx, fy in ((22, 39), (21, 41), (41, 38), (42, 40), (25, 45)):
        c.px(fx, fy, gls[5])
    c.px(22, 40, gls[6])
    c.px(41, 39, gls[6])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-hos-gurn — 48x32px (3x2, Class A)
# 응급실 이동식 환자 들것(스트레처) — Rolling ER gurney with dark stains and
# dangling restraint straps.
# ---------------------------------------------------------------------------
def make_hos_gurn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    nav = R["navy"]
    blu = R["blue"]
    tea = R["teal"]
    fol = R["foliage"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    cha = R["cha"]

    # Grounded elongated hospital gurney contact shadow
    c.ellipse(23.5, 27.5, 19.5, 3.0, ink[0])
    c.ellipse(23.5, 27.5, 14.5, 1.8, kur[0])

    # Rear caster wheels peeking behind undercarriage (y=23..26)
    for wx in (10, 36):
        c.rect(wx, 23, wx + 2, 26, ink[0])
        c.px(wx + 1, 24, stl[3])
        c.px(wx + 1, 25, kur[2])

    # Lower steel undercarriage base tray & emergency green oxygen bottle (x=11..36, y=21..25)
    c.rect(11, 22, 36, 25, ink[0])
    c.rect(12, 23, 35, 24, stl[3])
    # Horizontal green emergency O2 tank resting in lower tray (x=15..26, y=20..23)
    c.rect(15, 20, 27, 23, ink[0])
    c.rect(16, 21, 23, 22, fol[4])
    c.hline(16, 23, 21, fol[5])
    c.rect(24, 21, 25, 22, wht[5])   # Korean white O2 cylinder shoulder
    c.px(26, 21, cha[6])             # brass regulator valve

    # Collapsible tubular chrome X-scissor struts (x=9..38, y=15..24)
    c.line(10, 15, 36, 23, ink[0])
    c.line(10, 16, 35, 23, ibu[5])
    c.line(10, 23, 36, 15, ink[0])
    c.line(11, 23, 36, 16, ibu[6])
    # Center scissor pivot bolt
    c.rect(22, 18, 25, 20, ink[0])
    c.rect(23, 19, 24, 19, ibu[7])

    # Front left & right hospital swivel casters with red brake tabs (y=24..29)
    for wx in (7, 38):
        c.rect(wx, 24, wx + 3, 29, ink[0])
        c.rect(wx + 1, 24, wx + 2, 25, ibu[6])
        c.rect(wx + 1, 26, wx + 2, 28, kur[2])
        c.px(wx + 2, 25, red[3])

    # --- 3/4 Upper Stretcher Tubular Frame, Push Handles & Mattress (x=3..44, y=4..17) ---
    # Left & right tubular push handles + blue corner bumper pads
    c.rect(3, 8, 6, 14, ink[0])
    c.vline(4, 9, 13, ibu[6])
    c.rect(5, 12, 6, 14, blu[3])     # blue ER corner bumper
    c.rect(41, 10, 44, 15, ink[0])
    c.vline(43, 11, 14, ibu[5])
    c.rect(41, 13, 42, 15, blu[3])

    # Slightly raised/inclined backrest section on left (x=5..16, y=4..14)
    c.rect(5, 5, 16, 14, ink[0])
    c.px(5, 5, None)
    c.hline(6, 15, 4, ink[0])
    # Main flat stretcher mattress deck (x=15..42, y=7..15)
    c.rect(15, 7, 42, 15, ink[0])

    # Dark clinical navy-teal vinyl pad underneath (visible at head & foot ends)
    c.rect(6, 5, 15, 13, nav[2])
    c.hline(6, 15, 5, blu[3])
    c.rect(16, 8, 41, 13, nav[2])
    c.hline(35, 41, 8, tea[2])

    # Torn & rumpled white ER disposable sheet across middle/head (x=8..36, y=6..14)
    for y in range(6, 14):
        x_start = 8 if y <= 10 else 10
        x_end = 35 if (y % 2 == 0) else 34
        for x in range(x_start, x_end + 1):
            if y == 6 and x > 15:
                continue
            if y == 7 and x > 16 and x < 17:
                continue
            fold = (x * 3 + y * 2) % 6
            if fold in (0, 1):
                col = wht[6]
            elif fold in (2, 3):
                col = wht[4]
            else:
                col = cwh[3]
            c.px(x, y, col)

    # Heavy dark coagulated blood pool & frantic smear across ER sheet (x=14..30, y=8..13)
    c.ellipse(21.5, 10.5, 6.2, 2.2, brk[2])
    c.ellipse(20.5, 10.5, 4.5, 1.7, mpl[2])
    c.ellipse(20.0, 10.5, 2.5, 1.1, mpl[0])
    c.px(18, 10, red[3])
    c.px(23, 11, red[2])
    c.px(27, 9, mpl[2])
    c.px(29, 11, red[3])
    c.px(12, 7, mpl[2])              # blood smear on raised headrest

    # Steel stretcher deck front skirt & lowered chrome side guard rail (x=6..41, y=14..17)
    c.hline(6, 41, 14, stl[3])
    c.hline(6, 41, 15, ink[0])
    # Chrome collapsible side rail along front (x=11..36, y=13..17)
    c.hline(11, 36, 13, ibu[7])
    c.hline(11, 36, 16, ibu[5])
    for rx in (11, 19, 28, 36):
        c.vline(rx, 13, 16, ibu[6])

    # --- Two Dangling Dark Buckle Restraint Straps Hanging Loose Over Front! ---
    for sx in (16, 30):
        c.vline(sx - 1, 13, 24, ink[0])
        c.vline(sx + 1, 13, 24, ink[0])
        for sy in range(13, 24):
            c.px(sx, sy, kur[2] if sy % 3 != 0 else cha[2])
        # Glinting silver metal restraint buckle dangling at bottom tip
        c.rect(sx - 1, 24, sx + 1, 26, ink[0])
        c.px(sx, 25, ibu[7])
        c.px(sx, 24, wht[6])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-hos-whlc — 32x32px (2x2, Class A)
# 복도에 버려진 접이식 낡은 휠체어 — Creaky chrome-and-navy hospital
# wheelchair abandoned crookedly in a corridor.
# ---------------------------------------------------------------------------
def make_hos_whlc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    nav = R["navy"]
    blu = R["blue"]
    wht = R["white"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]

    # Grounded crooked corridor shadow (angled 3/4 front-right)
    c.ellipse(16.0, 26.5, 11.5, 3.6, ink[0])
    c.ellipse(15.5, 26.5, 8.0, 2.2, kur[0])

    # --- 1. Far-Side (Back-Right) Large Spoked Wheel (cx=20.5, cy=16.5, rx=4.5, ry=5.5) ---
    c.ellipse_ring(20.5, 16.5, 4.8, 5.8, 3.2, 4.1, ink[0])
    c.ellipse_ring(20.5, 16.5, 4.2, 5.2, 3.4, 4.3, kur[2])  # rubber tire
    # Subtle rear spokes
    c.line(18, 13, 23, 20, stl[3])
    c.line(18, 20, 23, 13, stl[3])
    c.vline(20, 12, 21, stl[3])
    c.rect(20, 16, 21, 17, ibu[5])

    # --- 2. Chrome Push Handles & Angled Navy Vinyl Backrest (x=4..19, y=3..17) ---
    # Rear push handles jutting top-left (black rubber grips)
    c.rect(13, 3, 16, 5, ink[0])
    c.hline(14, 15, 4, kur[3])
    c.rect(4, 5, 7, 7, ink[0])
    c.hline(5, 6, 6, kur[3])

    # Chrome vertical backrest canes
    c.vline(17, 4, 15, ink[0])
    c.vline(16, 4, 15, ibu[6])
    c.vline(7, 6, 17, ink[0])
    c.vline(8, 6, 17, ibu[7])

    # Angled 3/4 Navy Vinyl Backrest Sling (parallelogram rising left-to-right from x=8..16)
    for x in range(9, 16):
        y_top = 6 - (x - 9) // 3
        y_bot = y_top + 9
        c.px(x, y_top - 1, ink[0])
        for y in range(y_top, y_bot + 1):
            col = nav[3] if y <= y_top + 2 else (nav[2] if x <= 13 else nav[1])
            c.px(x, y, col)
    # Faded white Korean hospital ward stencil ("병동") on navy backrest
    c.hline(11, 14, 8, wht[4])
    c.px(12, 7, wht[4])
    c.px(12, 9, wht[3])
    # Dried dark blood smear on upper-right corner of backrest
    c.rect(14, 5, 15, 7, mpl[1])
    c.px(14, 6, red[2])

    # Far-side (right) padded navy armrest & chrome front post (x=16..24, y=9..19)
    c.line(16, 9, 23, 11, ink[0])
    c.line(16, 10, 23, 12, nav[4])
    c.vline(23, 12, 19, ibu[5])
    c.vline(24, 12, 19, ink[0])

    # --- 3. 3/4 Sagging Navy Vinyl Sling Seat (x=9..23, y=13..19) ---
    for y in range(13, 20):
        x0 = 9 + max(0, y - 16)
        x1 = 22 - max(0, 15 - y)
        for x in range(x0, x1 + 1):
            if y == 13 or y == 19 or x == x0 or x == x1:
                c.px(x, y, ink[0])
            else:
                # Slight fold sag down middle of seat + blood stain
                if 15 <= x <= 18 and 15 <= y <= 17:
                    col = mpl[1] if (x + y) % 2 == 0 else mpl[2]
                elif y <= 15:
                    col = nav[4] if x <= 14 else nav[3]
                else:
                    col = nav[2] if x >= 15 else nav[3]
                c.px(x, y, col)

    # Folding chrome X-brace under seat & crooked front footrest rigging (x=15..28, y=18..29)
    c.line(14, 19, 22, 23, stl[4])
    c.line(14, 23, 22, 19, ibu[5])

    # Far-right footrest paddle & small front caster wheel (x=22..28, y=19..26)
    c.line(23, 18, 26, 22, ibu[5])
    c.rect(23, 21, 28, 23, ink[0])
    c.hline(24, 27, 22, stl[4])      # right metal footplate
    # Right small front caster wheel
    c.rect(22, 23, 25, 26, ink[0])
    c.rect(23, 24, 24, 25, kur[2])
    c.px(23, 23, ibu[5])

    # Near-left padded armrest & bent front rigging + crooked footrest (x=8..21, y=11..29)
    c.line(8, 11, 16, 13, ink[0])
    c.line(8, 12, 16, 14, blu[3])    # lit navy-blue armrest pad top
    c.line(8, 13, 16, 15, nav[1])
    c.vline(16, 14, 24, ink[0])
    c.vline(15, 14, 24, ibu[7])      # gleaming chrome front post

    # Near-front footrest bent slightly askew + near front swivel caster (x=15..22, y=23..29)
    c.rect(17, 23, 22, 26, ink[0])
    c.rect(18, 24, 21, 25, stl[5])   # near metal footplate
    c.px(19, 24, cha[4])             # spot of rust on footplate
    c.rect(15, 25, 18, 29, ink[0])   # near front swivel caster
    c.rect(16, 26, 17, 28, kur[2])
    c.px(16, 25, ibu[6])

    # --- 4. Near-Side (Foreground Left) Large Spoked Hospital Wheel (cx=10.0, cy=20.5, rx=5.6, ry=6.6) ---
    # Crisp thin spokes first so rim & hub sit cleanly on top
    for sx, sy in ((10, 15), (10, 26), (5, 20), (15, 21), (6, 16), (14, 25), (6, 24), (14, 16)):
        c.line(10, 20, sx, sy, stl[4])
    # Outer dark rubber tire ring
    c.ellipse_ring(10.0, 20.5, 5.8, 6.8, 4.1, 5.0, ink[0])
    c.ellipse_ring(10.0, 20.5, 5.1, 6.0, 4.2, 5.1, kur[2])
    # Bright chrome hand-push rim just inside tire
    c.ellipse_ring(10.0, 20.5, 4.2, 5.1, 3.3, 4.1, ibu[6])
    c.px(7, 16, wht[6])              # top-left cold fluorescent chrome glint!
    c.px(8, 15, wht[6])
    # Central chrome axle hub
    c.rect(9, 19, 11, 22, ink[0])
    c.rect(9, 20, 10, 21, ibu[7])
    c.px(9, 20, wht[6])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-hos-cab — 48x48px (3x3, Class A)
# 약탈된 병원 유리 약품·주사기 캐비닛 — Smashed white metal hospital medicine
# cabinet with scattered pill bottles and gauze.
# ---------------------------------------------------------------------------
def make_hos_cab() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    blu = R["blue"]
    fol = R["foliage"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    yel = R["yellow"]

    # Grounded cabinet base shadow
    c.ellipse(23.5, 41.0, 19.0, 3.0, ink[0])
    c.rect(7, 39, 40, 42, ink[0])

    # --- Main White Enamel Steel Medicine Cabinet Body (x=7..40, y=4..41) ---
    c.rect(7, 4, 40, 40, ink[0])

    # 1. 3/4 Top Plane (x=8..39, y=5..8) + Supply Box Sitting on Top
    c.rect(8, 5, 39, 7, cwh[4])
    c.hline(8, 39, 5, cwh[5])
    c.hline(8, 39, 8, wht[6])        # crisp front top-lip highlight

    # Cardboard medical carton & loose bottle on cabinet top (x=10..20, y=1..6)
    c.rect(10, 1, 20, 6, ink[0])
    c.rect(11, 2, 19, 3, cha[7])     # 3/4 box top
    c.rect(11, 4, 19, 5, cha[5])     # box front
    c.rect(13, 3, 17, 5, wht[5])     # white medical cross sticker
    c.px(15, 4, fol[4])
    c.hline(14, 16, 4, fol[4])
    # Small amber reagent bottle on top-right (x=33..36, y=2..6)
    c.rect(33, 2, 36, 6, ink[0])
    c.rect(34, 3, 35, 5, cha[6])
    c.hline(34, 35, 2, wht[6])

    # 2. Upper Double-Door Glass Pharmacy Section (x=8..39, y=9..27)
    # Outer white steel stiles
    c.vline(8, 9, 39, wht[5])
    c.vline(39, 9, 39, cwh[2])

    # Dark recessed interior pharmacy shelves (x=10..37, y=10..26)
    c.rect(10, 10, 37, 26, stl[0])
    for sy in (16, 22):
        c.hline(10, 37, sy, cwh[3])  # white steel interior shelves
        c.hline(10, 37, sy + 1, ink[0])

    # Remaining looted medicine bottles, vial boxes & bloody drip inside shelves:
    # Top shelf (y=11..15)
    c.rect(12, 12, 14, 15, cha[6])   # amber bottle
    c.hline(12, 14, 11, wht[6])
    c.rect(16, 13, 19, 15, blu[4])   # blue ampoule box
    c.hline(16, 18, 14, wht[5])
    c.rect(27, 12, 30, 15, wht[5])   # first-aid gauze box
    c.px(28, 13, red[3])
    c.rect(32, 11, 35, 15, cha[5])
    c.hline(33, 34, 11, wht[5])

    # Middle shelf (y=18..21)
    c.rect(11, 19, 14, 21, cha[6])   # knocked-over amber bottle
    c.px(15, 20, wht[6])
    c.rect(18, 18, 20, 21, gls[5])   # clear saline vial
    c.px(19, 17, blu[3])
    c.vline(17, 16, 19, mpl[2])      # blood stain on shelf lip
    c.rect(28, 18, 33, 21, blu[3])   # syringe carton
    c.hline(29, 32, 19, wht[5])

    # Bottom shelf of upper cabinet (y=23..26)
    c.rect(13, 24, 18, 26, ibu[5])   # stainless kidney tray
    c.rect(26, 23, 29, 26, cha[6])
    c.rect(31, 24, 36, 26, wht[4])

    # --- Left Glass Door (x=9..23, y=9..27) — SMASHED OPEN! ---
    c.frame(9, 9, 23, 27, wht[4])
    c.frame(10, 10, 22, 26, cwh[3])
    c.vline(9, 9, 27, wht[6])        # lit left door stile
    c.vline(23, 9, 27, ink[0])       # center door gap
    # Jagged shattered cyan-white glass shards clinging around inside of broken frame!
    for gx, gy in (
        (11, 11), (12, 11), (13, 11), (11, 12), (12, 12), (11, 13),
        (20, 11), (21, 11), (21, 12), (20, 12), (21, 14),
        (11, 23), (11, 24), (11, 25), (12, 25), (13, 25), (14, 25),
        (19, 25), (20, 25), (21, 25), (21, 24), (20, 24), (21, 22),
    ):
        c.px(gx, gy, gls[5] if (gx + gy) % 2 == 0 else gls[6])
    for wx, wy in ((13, 11), (12, 13), (20, 12), (14, 25), (20, 24)):
        c.px(wx, wy, wht[6])         # razor-sharp glass fracture edges!
    # Chrome door latch on left door
    c.rect(21, 17, 22, 19, ibu[6])

    # --- Right Glass Door (x=24..38, y=9..28) — WRENCHED CROOKED & CRACKED! ---
    # Sagging 1px lower on left corner from forced prying
    c.frame(24, 10, 38, 28, wht[4])
    c.frame(25, 11, 37, 27, cwh[2])
    # Semi-translucent cold glass tint over right compartment (x=26..36, y=12..26)
    for gy in range(12, 27):
        for gx in range(26, 37):
            # Blend shelf silhouettes dimly behind cold blue cabinet glass
            if gy in (16, 22):
                col = gls[4]
            elif (28 <= gx <= 34) and (gy in (13, 14, 19, 20, 24, 25)):
                col = gls[3]
            else:
                col = gls[2] if gx <= 31 else gls[1]
            c.px(gx, gy, col)
    # Diagonal spiderweb fracture lines across cracked right glass pane
    c.line(26, 18, 35, 12, gls[6])
    c.line(26, 18, 34, 24, gls[5])
    c.line(29, 16, 36, 17, wht[6])
    c.px(26, 18, wht[6])             # impact point near forced latch!
    # Red/white Korean "극약 / 마약류" warning sticker on upper right glass (x=29..34, y=13..15)
    c.rect(29, 13, 34, 15, wht[5])
    c.hline(30, 33, 14, red[3])
    # Bloody hand-smear dragged down cracked right glass & white frame (x=26..31, y=20..27)
    c.rect(27, 21, 30, 24, mpl[2])
    c.px(28, 22, mpl[0])
    c.px(29, 20, red[2])
    c.vline(27, 25, 27, mpl[1])
    c.vline(29, 25, 28, mpl[2])
    c.rect(25, 18, 26, 20, ibu[5])   # bent chrome handle

    # 3. Lower Drawers & Steel Cupboard Section (x=8..39, y=28..40)
    c.hline(8, 39, 28, ink[0])
    # Right drawer closed (x=24..38, y=29..32)
    c.rect(24, 29, 38, 32, cwh[3])
    c.hline(24, 38, 29, wht[5])
    c.hline(29, 33, 31, stl[2])      # recessed chrome pull
    c.hline(29, 33, 30, ibu[6])

    # Left drawer PULLED OPEN 3px in 3/4 view (x=8..23, y=29..34) with unrolled bloody gauze spilling out!
    c.rect(8, 29, 23, 34, ink[0])
    c.rect(9, 29, 22, 30, stl[2])    # open drawer dark cavity
    c.rect(9, 31, 22, 33, wht[4])    # pulled-out drawer front face
    c.hline(9, 22, 31, wht[6])
    c.hline(14, 17, 32, ibu[5])

    # Lower double steel cupboard doors (y=34..39)
    c.rect(9, 35, 22, 39, cwh[2])
    c.vline(23, 34, 39, ink[0])
    c.rect(24, 34, 38, 39, cwh[3])
    c.px(21, 36, ibu[6])
    c.px(25, 36, ibu[6])
    # Chipped enamel & rust spot near bottom-right corner
    c.rect(36, 38, 38, 39, cha[3])
    c.px(37, 38, cha[4])

    # Trailing white gauze ribbon spilling out of open left drawer down to floor (x=11..15, y=30..42)
    c.vline(12, 30, 38, wht[6])
    c.vline(13, 30, 40, wht[4])
    c.line(13, 40, 16, 42, wht[5])
    c.px(12, 36, red[3])
    c.px(13, 37, mpl[2])

    # Short steel cabinet corner feet (y=40..42)
    c.rect(8, 40, 10, 42, ink[0])
    c.px(9, 41, stl[4])
    c.rect(37, 40, 39, 42, ink[0])
    c.px(38, 41, stl[3])

    # --- 4. Scattered Floor Debris: Broken Glass, Pill Bottles, Capsules & Syringe (y=41..46) ---
    # Glinting broken glass shards on floor below smashed left door (x=9..23, y=42..45)
    for sx, sy, scol in (
        (10, 43, gls[6]), (11, 43, wht[6]), (14, 44, gls[5]), (18, 42, wht[6]),
        (19, 43, gls[6]), (21, 44, gls[5]), (22, 43, gls[4]),
    ):
        c.px(sx, sy, scol)

    # Toppled amber prescription pill bottle (x=24..29, y=42..45) + spilled capsules!
    c.rect(24, 42, 29, 45, ink[0])
    c.rect(25, 43, 27, 44, cha[6])
    c.px(25, 43, yel[4])
    c.vline(28, 43, 44, wht[6])      # popped white bottle neck/rim
    # Scattered tiny white/red/blue pills across floor (x=29..36, y=43..46)
    c.px(30, 44, wht[6])
    c.px(31, 44, red[4])             # red/white capsule
    c.px(33, 45, blu[4])
    c.px(34, 45, wht[6])             # blue/white capsule
    c.px(31, 42, pnk[4])
    c.px(28, 46, wht[6])

    # Unrolled white gauze roll on right (x=36..42, y=42..45)
    c.rect(37, 42, 41, 45, ink[0])
    c.rect(38, 43, 40, 44, wht[5])
    c.px(38, 43, wht[6])
    c.hline(35, 37, 44, wht[4])

    # Discarded disposable syringe on left floor (x=4..9, y=43..44)
    c.hline(5, 8, 44, gls[5])
    c.px(4, 44, red[3])              # plunger tab
    c.px(9, 44, ibu[7])              # needle glint

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-hos-desk — 64x32px (4x2, Class A)
# 간호사 스테이션 원형 안내 데스크 — Cluttered clinical nurse counter piled
# with patient charts, flickering monitor, and phone.
# ---------------------------------------------------------------------------
def make_hos_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    tea = R["teal"]
    mos = R["moss"]
    fol = R["foliage"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]

    def arc_offset(x: int) -> int:
        """Smooth semi-circular bow forward (+0 at ends x=4,59; +5 at center x=31..32)."""
        t = max(0.0, min(1.0, (x - 4) / 55.0))
        return int(round(5.0 * math.sin(math.pi * t)))

    # --- 1. Grounded Curved Base Contact Shadow & Inner Recessed Nurse Worktop ---
    for x in range(3, 61):
        ao = arc_offset(min(59, max(4, x)))
        y_bot = 23 + ao
        c.px(x, y_bot + 1, ink[0])
        if 6 <= x <= 57:
            c.px(x, y_bot + 2, kur[0])

    # Inner recessed nurse desk work surface behind the curved front counter (x=6..57, y=6..15)
    c.rect(6, 5, 57, 15, ink[0])
    for y in range(6, 15):
        c.hline(7, 56, y, cwh[2] if y <= 10 else stl[3])
    c.hline(7, 56, 6, cwh[4])        # rear inner edge highlight

    # Left & right curved wing end-walls closing the semi-circular counter (x=4..6, x=57..59)
    c.rect(4, 7, 7, 23, ink[0])
    c.rect(5, 8, 6, 22, cwh[4])
    c.rect(56, 7, 59, 23, ink[0])
    c.rect(57, 8, 58, 22, cwh[1])

    # --- 2. Sweeping Curved Front Facade + 3/4 Raised Reception Transaction Ledge ---
    for x in range(4, 60):
        ao = arc_offset(x)
        ledge_top = 9 + ao
        ledge_bot = 12 + ao
        wall_top = 13 + ao
        wall_bot = 23 + ao

        # 3/4 Raised Curved Countertop Ledge (4px deep top plane + 1px front lip)
        c.px(x, ledge_top - 1, ink[0])
        for ly in range(ledge_top, ledge_bot):
            if ly == ledge_top:
                col = wht[6] if x <= 42 else wht[5]
            else:
                col = wht[5] if x <= 38 else cwh[4]
            c.px(x, ly, col)
        c.px(x, ledge_bot, cwh[3])       # front bevel thickness of counter ledge
        c.px(x, ledge_bot + 1, ink[0])   # sharp shadow line under overhanging ledge!

        # Curved Vertical Front Laminate Panel + Clinical Teal Bumper Band + Steel Kickplate
        is_seam = x in (14, 24, 39, 49)
        for wy in range(wall_top + 1, wall_bot + 1):
            rel = wy - wall_top
            if wy >= wall_bot - 1:
                # Recessed stainless kickplate plinth
                col = stl[2] if x <= 35 else stl[1]
            elif 4 <= rel <= 6:
                # Iconic pale-teal/hospital-green clinical bumper band!
                if is_seam:
                    col = tea[1]
                elif rel == 4:
                    col = tea[4] if x <= 40 else mos[4]
                else:
                    col = tea[3] if x <= 38 else tea[2]
            else:
                # Smooth top-left cylinder shading across white hospital laminate
                if is_seam:
                    col = cwh[1]
                elif x <= 18:
                    col = wht[5]
                elif x <= 36:
                    col = cwh[4]
                elif x <= 48:
                    col = cwh[3]
                else:
                    col = cwh[2]
            c.px(x, wy, col)
        c.px(x, wall_bot + 1, ink[0])

    # Center-front Hospital Nurse Station Sign Plaque ("+ 간호사실", x=26..37, y=19..24)
    c.rect(26, 19, 37, 24, ink[0])
    c.rect(27, 20, 36, 23, wht[6])
    # Tiny green medical cross on left of plaque
    c.px(29, 21, fol[4])
    c.px(28, 22, fol[4])
    c.px(29, 22, fol[4])
    c.px(30, 22, fol[4])
    c.px(29, 23, fol[4])
    # Crisp pixel text strokes on right of plaque
    c.hline(32, 35, 21, tea[1])
    c.hline(32, 34, 22, stl[3])

    # Horror bloody handprint & drag streak smeared down right-front counter curve (x=45..51, y=16..24)
    c.rect(46, 16, 49, 19, mpl[2])
    c.px(47, 17, mpl[0])
    c.px(48, 16, red[2])
    c.vline(46, 20, 23, mpl[1])
    c.vline(48, 20, 24, mpl[2])
    c.vline(50, 18, 22, mpl[1])

    # --- 3. Cluttered Clinical Props on Nurse Counter & Recessed Desk ---
    # A. Left: Stacked blue/navy Korean patient chart binders & spilled forms (x=8..21, y=5..15)
    # Upright chart rack on inner desk (x=8..14, y=4..10)
    c.rect(8, 4, 14, 10, ink[0])
    c.vline(9, 5, 9, blu[3])
    c.vline(10, 5, 9, wht[5])        # white spine label
    c.vline(11, 5, 9, nav[3])
    c.vline(12, 5, 9, blu[4])
    c.vline(13, 5, 9, wht[5])
    # Stacked flat chart folders & scattered triage sheets on raised front-left ledge (x=13..22, y=10..15)
    c.rect(13, 10, 19, 14, ink[0])
    c.rect(14, 11, 18, 13, blu[3])
    c.hline(15, 17, 12, wht[6])
    # Loose white medical chart paper askew next to stack
    c.rect(19, 12, 23, 15, cwh[1])
    c.rect(20, 12, 22, 14, wht[6])
    c.px(21, 13, red[3])

    # B. Center: Flickering LCD Clinical Monitor & Keyboard (x=25..37, y=2..14)
    # Keyboard on inner recessed desk (x=27..35, y=11..12)
    c.rect(27, 10, 35, 12, stl[2])
    c.hline(28, 34, 11, wht[4])
    # Monitor stand & angled 3/4 LCD monitor housing (x=25..36, y=2..11)
    c.rect(29, 9, 32, 11, kur[2])
    c.rect(25, 2, 36, 9, ink[0])
    c.hline(26, 35, 2, kur[4])       # 3/4 top bezel edge
    # Eerie glowing cold cyan-blue hospital ward screen with flickering static & red emergency alert!
    c.rect(26, 3, 35, 8, gls[2])
    c.rect(27, 4, 34, 7, gls[5])
    c.hline(27, 34, 5, wht[6])       # horizontal CRT/LCD flicker glitch bar!
    c.rect(31, 4, 34, 6, red[3])     # blinking red quarantine alert box
    c.px(32, 5, wht[6])
    c.px(35, 8, fol[6])              # power LED

    # C. Center-Right: Multi-Line Hospital Phone with Knocked-Off Receiver Dangling! (x=39..46, y=10..24)
    c.rect(39, 10, 45, 15, ink[0])
    c.rect(40, 11, 44, 14, kur[3])
    c.px(41, 12, wht[5])             # keypad buttons
    c.px(43, 12, wht[5])
    c.px(40, 11, red[4])             # blinking red hold/emergency line LED!
    # Coiled phone cord & off-hook receiver dangling down front of curved counter!
    c.vline(42, 15, 19, ink[0])
    c.px(43, 17, kur[1])
    c.rect(41, 19, 45, 23, ink[0])   # dangling handset
    c.rect(42, 20, 44, 22, kur[2])
    c.px(42, 20, kur[4])

    # D. Far-Right: Pump Bottle of Blue Hand Sanitizer & Spilled Coffee Cup (x=49..56, y=7..14)
    # Blue hand-sanitizer bottle (x=50..53, y=7..12)
    c.rect(50, 8, 53, 12, ink[0])
    c.rect(51, 9, 52, 11, gls[5])
    c.px(51, 10, blu[4])
    c.hline(51, 53, 7, wht[6])       # white pump nozzle
    # Toppled paper cup on right ledge (x=53..56, y=11..13)
    c.rect(53, 11, 56, 13, wht[5])
    c.px(52, 12, cha[2])             # spilled dark coffee spot

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-hos-curt — 48x32px (3x2, Class A)
# 반쯤 젖혀진 병실 이동식 커튼 파티션 — Wheeled pale-green clinical privacy
# screen on chrome tubing.
# ---------------------------------------------------------------------------
def make_hos_curt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    mos = R["moss"]
    mid = R["midori"]
    tea = R["teal"]
    mpl = R["maple"]
    red = R["red"]
    brk = R["brick"]

    # 4 hinge/end vertical post X positions in 3/4 zig-zag fold:
    # Post 0: (6, y+2) forward-left
    # Post 1: (18, y)  back-left hinge
    # Post 2: (31, y+2) forward-right hinge
    # Post 3: (42, y)  back-right open end
    posts = [(6, 2), (18, 0), (31, 2), (42, 0)]

    # --- 1. Grounded 3/4 Transverse T-Bar Chrome Caster Legs (y=23..30) ---
    for px_x, dy in posts:
        by = 25 + dy
        # Grounded elliptical shadow under each T-bar foot
        c.ellipse(float(px_x), float(by + 2), 4.2, 1.6, ink[0])
        # 3/4 diagonal transverse T-bar extending back-left to front-right
        c.line(px_x - 3, by, px_x + 3, by + 2, ink[0])
        c.line(px_x - 2, by, px_x + 2, by + 1, ibu[6])
        # Rear & front tiny hospital caster wheels on each T-leg
        for wx, wy in ((px_x - 3, by + 1), (px_x + 3, by + 3)):
            c.rect(wx, wy - 1, wx + 1, wy, ink[0])
            c.px(wx, wy, kur[2])
            c.px(wx, wy - 1, ibu[5])

    # Helper to interpolate top/bottom rail Y across each angled panel
    def panel_y(x: int, x0: int, dy0: int, x1: int, dy1: int) -> tuple[int, int]:
        t = (x - x0) / max(1, x1 - x0)
        off = int(round(dy0 + (dy1 - dy0) * t))
        return 2 + off, 23 + off

    # --- 2. Panel 1 (Left Wing, x=6..18): Stretched Pleated Pale-Green Curtain ---
    for x in range(7, 18):
        yt, yb = panel_y(x, 6, 2, 18, 0)
        # Top & bottom chrome horizontal rails
        c.px(x, yt, ink[0])
        c.px(x, yt + 1, ibu[6])
        c.px(x, yb - 1, ibu[5])
        c.px(x, yb, ink[0])
        # Curtain grommet rings gap at yt+2
        c.px(x, yt + 2, ibu[7] if x % 2 == 1 else mos[4])
        # Pleated pale-green hospital curtain fabric (yt+3 .. yb-2)
        pleat = (x - 7) % 4
        for y in range(yt + 3, yb - 1):
            if y == yt + 3 or y == yb - 2:
                col = mos[2]
            elif pleat == 0:
                col = mos[5]         # bright pale-mint pleat crest (#adc8b5)
            elif pleat == 1:
                col = mid[6]         # soft clinical sage (#a8c49a)
            elif pleat == 2:
                col = mos[4]         # mid hospital green (#88a893)
            else:
                col = mos[3]         # deep pleat valley (#688674)
            c.px(x, y, col)

    # --- 3. Panel 2 (Center Wing, x=18..31): Full Curtain + Upper Mesh + Horror Blood Splatter! ---
    for x in range(19, 31):
        yt, yb = panel_y(x, 18, 0, 31, 2)
        c.px(x, yt, ink[0])
        c.px(x, yt + 1, ibu[7])
        c.px(x, yb - 1, ibu[5])
        c.px(x, yb, ink[0])
        c.px(x, yt + 2, ibu[6] if x % 2 == 0 else mos[4])

        pleat = (x - 19) % 4
        for y in range(yt + 3, yb - 1):
            if y == yt + 3 or y == yb - 2:
                col = mos[2]
            elif yt + 4 <= y <= yt + 6:
                # Classic Korean hospital ward upper white nylon ventilation mesh band!
                col = cwh[4] if (x + y) % 2 == 0 else mos[3]
            else:
                if pleat == 0:
                    col = mos[5]
                elif pleat == 1:
                    col = mos[4]
                elif pleat == 2:
                    col = mid[5]
                else:
                    col = mos[3]
            c.px(x, y, col)

    # Chilling dark coagulated blood splatter & hand smear soaked into Panel 2 curtain (x=21..28, y=11..21)
    c.ellipse(24.5, 15.5, 2.8, 3.2, brk[2])
    c.ellipse(24.5, 15.0, 1.8, 2.2, mpl[2])
    c.px(24, 14, mpl[0])
    c.px(25, 15, mpl[1])
    c.px(23, 13, red[2])
    c.vline(24, 18, 21, mpl[1])      # blood drip running down pleat valley
    c.vline(26, 17, 20, mpl[2])
    c.px(28, 13, red[3])             # high arterial droplet

    # --- 4. Panel 3 (Right Wing, x=31..42): HALF-DRAWN / PULLED BACK OPEN FRAME! ---
    for x in range(32, 42):
        yt, yb = panel_y(x, 31, 2, 42, 0)
        # Bare gleaming chrome top rail & bottom rail extending all the way across!
        c.px(x, yt, ink[0])
        c.px(x, yt + 1, ibu[7])
        c.px(x, yt + 2, ink[0] if x >= 37 else mos[2])
        # Sliding silver curtain rings visible along the bare open right half of top bar (x=37..41)!
        if x >= 37 and x % 2 == 1:
            c.px(x, yt + 1, wht[6])
            c.px(x, yt + 2, ibu[5])
        c.px(x, yb - 1, ibu[5])
        c.px(x, yb, ink[0])

        # Gathered/bunched pale-green curtain fabric cinched tightly on left side (x=32..36),
        # leaving x=37..41 completely OPEN transparent gap inside the chrome frame!
        if x <= 36:
            for y in range(yt + 3, yb - 1):
                # Cinched hourglass waist at y=13..15
                if 13 <= y <= 15 and x == 36:
                    continue
                dense = (x + y) % 3
                if 13 <= y <= 14:
                    # White/teal tie-back cinch strap wrapping bunched curtain
                    col = wht[5] if y == 13 else tea[3]
                elif dense == 0:
                    col = mos[5]
                elif dense == 1:
                    col = mos[3]
                else:
                    col = mid[5]
                c.px(x, y, col)
            # Crisp dark fabric outline on right edge of gathered curtain
            edge_x = 35 if 13 <= 14 else 36
            for y in range(yt + 3, yb - 1):
                if 13 <= y <= 15:
                    c.px(35, y, mos[1])
                elif x == 36:
                    c.px(36, y, mos[1])

    # --- 5. Vertical Chrome Tubing Posts & Swivel Hinges at All 4 Panel Junctions ---
    for idx, (px_x, dy) in enumerate(posts):
        yt = 2 + dy
        yb = 25 + dy
        c.vline(px_x - 1, yt, yb, ink[0])
        c.vline(px_x, yt, yb, ibu[7] if idx in (0, 2) else ibu[5])
        if idx == 3:
            c.vline(px_x + 1, yt, yb, ink[0])
        else:
            c.px(px_x, yt, wht[6])   # chrome acorn cap glint on post tops!
            # Hinge knuckles between panels
            if idx in (1, 2):
                c.px(px_x, yt + 6, kur[2])
                c.px(px_x, yb - 5, kur[2])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-hos-bio — 32x32px (2x2, Class A)
# 의료 폐기물 노란 전용 박스·산소통 — Sealed yellow biohazard sharps
# container beside twin green medical oxygen cylinders.
# ---------------------------------------------------------------------------
def make_hos_bio() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    cwh = R["coolwhite"]
    gls = R["glass"]
    fol = R["foliage"]
    grn = R["green"]
    tea = R["teal"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    mpl = R["maple"]
    blu = R["blue"]

    # Grounded contact shadow under biohazard box & twin oxygen cylinders
    c.ellipse(16.0, 27.5, 13.5, 3.0, ink[0])
    c.ellipse(15.5, 27.5, 10.0, 1.8, kur[0])

    # --- 1. Twin Green Medical Oxygen Cylinders on Back-Right (x=15..29, y=2..28) ---
    def draw_o2_cylinder(x0: int, top_y: int, bot_y: int) -> None:
        # x0..x0+6 (width 7px incl outline)
        # Brass/chrome top regulator valve & circular pressure gauge (top_y .. top_y+3)
        cx_v = x0 + 3
        c.rect(cx_v - 1, top_y, cx_v + 2, top_y + 3, ink[0])
        c.px(cx_v, top_y + 1, ibu[7])        # chrome T-valve spindle
        c.px(cx_v, top_y + 2, cha[7])        # brass regulator neck
        # Round pressure dial gauge projecting right
        c.rect(cx_v + 1, top_y, cx_v + 3, top_y + 2, ink[0])
        c.px(cx_v + 2, top_y + 1, wht[6])    # white dial face with red needle hint

        # Rounded White Shoulder Dome (Korean medical O2 standard: white shoulder + green body!)
        sh_y = top_y + 4
        c.hline(x0 + 1, x0 + 5, sh_y - 1, ink[0])
        for y in range(sh_y, sh_y + 4):
            c.px(x0, y, ink[0])
            c.px(x0 + 6, y, ink[0])
            c.px(x0 + 1, y, wht[5])
            c.px(x0 + 2, y, wht[6])          # bright specular shoulder highlight
            c.px(x0 + 3, y, cwh[4])
            c.px(x0 + 4, y, cwh[3])
            c.px(x0 + 5, y, cwh[1])

        # Cylindrical Medical-Green Steel Body (sh_y+4 .. bot_y)
        for y in range(sh_y + 4, bot_y + 1):
            c.px(x0, y, ink[0])
            c.px(x0 + 6, y, ink[0])
            c.px(x0 + 1, y, fol[4])
            c.px(x0 + 2, y, fol[6] if y <= sh_y + 9 else grn[4])  # glossy vertical highlight
            c.px(x0 + 3, y, fol[4])
            c.px(x0 + 4, y, fol[3])
            c.px(x0 + 5, y, fol[1])          # cylinder core shadow
        c.hline(x0 + 1, x0 + 5, bot_y + 1, ink[0])

        # Medical O2 blue/white diamond hazard decal on upper chest
        c.px(x0 + 3, sh_y + 5, wht[6])
        c.px(x0 + 4, sh_y + 5, blu[4])
        c.px(x0 + 3, sh_y + 6, red[3])

    # Back-left oxygen cylinder (x=15..21, y=2..25)
    draw_o2_cylinder(15, 2, 25)
    # Front-right oxygen cylinder staggered 1px forward (x=22..28, y=3..26)
    draw_o2_cylinder(22, 3, 26)

    # Steel twin-cylinder wall/floor safety collar & chain strap (x=15..28, y=16..18)
    c.hline(15, 28, 16, ink[0])
    for x in range(16, 28):
        c.px(x, 17, ibu[6] if x % 2 == 0 else stl[3])
    c.hline(15, 28, 18, ink[0])

    # Coiled clear medical oxygen cannula tubing hanging off right cylinder gauge (x=27..30, y=6..21)
    c.line(27, 6, 29, 12, gls[5])
    c.line(29, 12, 28, 19, tea[4])
    c.px(29, 15, gls[6])

    # --- 2. Front-Left Glowing Yellow Korean Biohazard Medical Waste Box (x=3..18, y=11..28) ---
    # ("의료폐기물 전용용기" — square/tapered yellow polypropylene container with snap lid!)
    # 3/4 Snap-On Yellow Lid Top Plane (x=3..18, y=11..15)
    c.rect(3, 11, 18, 16, ink[0])
    c.px(3, 11, None)
    c.px(18, 11, None)
    c.rect(4, 12, 17, 14, yel[4])
    c.hline(5, 16, 12, yel[5])       # bright glowing pale-yellow top highlight
    c.hline(4, 14, 15, cha[7])       # front overhanging snap-lid rim
    c.hline(15, 17, 15, cha[6])      # right side snap-lid rim

    # Circular red/dark sharps safety drop-cap in center of lid top plane (x=8..13, y=12..14)
    c.rect(8, 12, 13, 14, red[1])
    c.rect(9, 13, 12, 13, red[4])
    c.px(10, 12, wht[6])             # tiny white safety cap tab

    # Container Body: Front Lit Vertical Face (x=4..14, y=17..27) + Right 3/4 Side Face (x=15..17, y=16..26)
    c.rect(4, 16, 17, 27, ink[0])
    c.px(17, 27, None)
    # Front yellow face (x=5..13, y=17..26)
    for y in range(17, 27):
        for x in range(5, 14):
            if x == 5:
                col = yel[5]         # left lit vertical bevel
            elif y <= 19:
                col = cha[7]         # glowing warm yellow (#e8c890)
            else:
                col = cha[7] if x <= 10 else cha[6]
            c.px(x, y, col)
    # 3/4 Vertical corner ridge at x=14 + receding right side face (x=15..16, y=17..25)
    c.vline(14, 17, 26, cha[5])
    for y in range(17, 26):
        c.px(15, y, cha[5])
        c.px(16, y, cha[4])
    c.px(17, 26, ink[0])

    # Unmistakable Crimson/Dark Biohazard Trefoil Emblem & Warning Label on Front Face (x=6..12, y=18..25)
    # Crisp 3-lobe biohazard pixel icon (center at x=9, y=21)
    c.px(9, 19, red[2])              # top lobe
    c.px(8, 20, red[3])
    c.px(10, 20, red[3])
    c.px(9, 21, ink[0])              # central void ring
    c.px(7, 21, red[2])              # bottom-left lobe
    c.px(7, 22, red[3])
    c.px(8, 22, red[2])
    c.px(11, 21, red[2])             # bottom-right lobe
    c.px(11, 22, red[3])
    c.px(10, 22, red[2])
    # Korean "의료폐기물" red/black warning stripe below symbol (y=24..25)
    c.hline(6, 12, 24, red[2])
    c.hline(7, 11, 25, kur[1])

    # Horror detail: dark dried blood streak down front-left corner of yellow box
    c.vline(6, 17, 20, mpl[2])
    c.px(6, 17, mpl[1])

    # Discarded bloody swab & red-capped insulin syringe on floor right in front of cylinders (x=19..25, y=27..29)
    c.hline(20, 23, 28, gls[6])
    c.px(19, 28, red[4])             # orange-red safety cap
    c.px(24, 28, ibu[7])             # needle tip
    c.px(21, 29, mpl[2])             # blood drop

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-hos-drag — 48x32px (3x2, Class C, decal)
# 병원 복도 끌린 자국·깨진 바이알(바닥) — Walkable scuffed pale-green
# linoleum hospital floor with dark smear and spilled pills.
# ---------------------------------------------------------------------------
def make_hos_drag() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    wht = R["white"]
    gls = R["glass"]
    mos = R["moss"]
    mid = R["midori"]
    red = R["red"]
    mpl = R["maple"]
    brk = R["brick"]
    blu = R["blue"]
    pnk = R["pink"]
    cha = R["cha"]
    yel = R["yellow"]

    # Class C flat walkable floor decal: NO cast shadow, organic irregular wobbled boundary!
    cx, cy = 23.5, 15.5
    rx, ry = 21.0, 12.8
    for y in range(2, 30):
        for x in range(2, 46):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            wobble = 0.08 * math.sin(x * 0.65 + y * 0.4) + 0.06 * math.cos(x * 0.35 - y * 0.85)
            dist = dx * dx + dy * dy + wobble
            if dist <= 1.0:
                if dist >= 0.87:
                    # Soft scuffed dithered hospital linoleum edge (no harsh black border)
                    if (x + y) % 2 == 0:
                        c.px(x, y, mos[3])
                    else:
                        c.px(x, y, mid[3])
                else:
                    # 12x10 pale-green clinical PVC/linoleum hospital floor tiles!
                    is_grout_x = (x % 12 == 0)
                    is_grout_y = (y % 10 == 0)
                    if is_grout_x or is_grout_y:
                        col = mos[2]
                    elif (x % 12 == 1) or (y % 10 == 1):
                        col = mos[5]  # subtle waxed tile bevel highlight (#adc8b5)
                    else:
                        # Clinical terrazzo/vinyl speckle across pale sage-mint floor
                        sp = (x * 19 + y * 37) % 13
                        if sp == 0:
                            col = mid[7]  # pale clinical mint fleck (#d0dcb8)
                        elif sp in (1, 2):
                            col = mos[5]
                        elif sp in (3, 4):
                            col = mos[3]
                        else:
                            col = mos[4]  # classic hospital corridor pale green (#88a893)
                    c.px(x, y, col)

    # --- Black Rubber Gurney / Wheelchair Tire Scuff Marks Across Left Tiles ---
    c.line(5, 19, 14, 23, kur[3])
    c.line(6, 20, 12, 23, mos[2])
    c.line(18, 6, 25, 8, stl[3])

    # --- Horror Focal Point 1: Dark Bloody Body-Drag Smear & 4 Clawed Finger Streaks (x=6..36, y=8..25) ---
    # Coagulated dark crimson puddle where victim collapsed on left (x=7..16, y=10..17)
    c.ellipse(11.5, 13.5, 4.5, 2.8, brk[2])
    c.ellipse(11.5, 13.5, 3.3, 2.0, mpl[1])
    c.ellipse(11.0, 13.5, 1.8, 1.1, mpl[0])
    c.px(10, 12, red[3])             # wet red specular glint on flat blood puddle
    c.px(13, 14, red[2])

    # Wide smeared body-drag streaks pulled diagonally down-right across corridor (x=13..34, y=12..23)
    for step in range(21):
        sx = 13 + step
        sy = int(round(13.0 + step * 0.42))
        if step <= 13:
            c.px(sx, sy - 1, brk[2])
            c.px(sx, sy, mpl[1] if step <= 7 else mpl[2])
            c.px(sx, sy + 1, mpl[2] if step <= 9 else brk[3])
        else:
            # Fading dry drag streaks toward right
            if step % 2 == 0:
                c.px(sx, sy, mpl[2])
            c.px(sx, sy + 1, brk[3])
        if step in (3, 8, 12):
            c.px(sx, sy + 2, brk[2])

    # Four desperate parallel bloody fingertip scratch trails at x=16..24, y=18..22!
    for f_idx, fy_off in enumerate((0, 2)):
        c.line(16, 17 + fy_off, 23, 20 + fy_off, mpl[2] if f_idx == 0 else brk[2])
        c.px(16, 17 + fy_off, mpl[0])  # bloody fingertip start

    # Stray arterial splatter droplets
    for bx, by in ((7, 9), (15, 9), (19, 12), (26, 23)):
        c.px(bx, by, red[2] if (bx + by) % 2 == 0 else mpl[2])

    # --- Horror Focal Point 2: Shattered Glass Sedative Vial & Wet Serum Spill (x=26..37, y=7..14) ---
    # Flat translucent cyan-blue liquid serum puddle on linoleum
    c.ellipse(31.5, 10.5, 4.2, 2.3, gls[3])
    c.ellipse(31.0, 10.2, 2.6, 1.4, gls[4])
    c.hline(30, 32, 9, gls[6])       # wet fluorescent reflection on spilled serum
    # Broken glass vial neck with blue flip-off medical crimp cap (x=27..30, y=9..11)
    c.rect(27, 9, 28, 11, blu[3])    # blue vial cap
    c.px(27, 9, blu[5])
    c.rect(29, 9, 31, 11, gls[6])    # jagged broken glass vial barrel
    c.px(31, 9, wht[6])
    c.px(30, 11, wht[6])
    # Scattered tiny razor glass splinters around puddle
    for gx, gy in ((34, 9), (35, 11), (33, 13), (28, 13)):
        c.px(gx, gy, wht[6] if gx % 2 == 0 else gls[6])

    # --- Horror Focal Point 3: Spilled Pill Bottle, Capsules & Snapped Patient Wristband ---
    # Knocked-over small amber prescription bottle at bottom-right (x=35..39, y=19..22)
    c.rect(35, 19, 38, 21, cha[5])
    c.hline(35, 37, 19, cha[7])
    c.px(36, 20, yel[5])             # tiny label
    c.vline(39, 19, 21, wht[5])      # open bottle mouth

    # Scattered colorful medical capsules & white tablets across linoleum (x=28..42, y=15..25)
    c.px(40, 22, red[4])
    c.px(41, 22, wht[6])             # red/white capsule
    c.px(38, 24, blu[4])
    c.px(39, 24, wht[6])             # blue/white capsule
    c.px(33, 22, wht[6])             # white tablet
    c.px(31, 24, pnk[4])             # pink tablet
    c.px(41, 18, wht[6])
    c.px(36, 16, blu[4])

    # Snapped pale-blue hospital patient ID wristband dropped at bottom-left (x=11..16, y=22..25)
    c.hline(12, 15, 23, blu[4])
    c.px(11, 24, blu[3])
    c.px(16, 24, blu[3])
    c.hline(13, 14, 23, wht[6])      # white patient barcode tag

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-hos-bed", 2, 3, "Class A", make_hos_bed),
    ("oz-w02-hos-op", 4, 3, "Class A", make_hos_op),
    ("oz-w02-hos-morg", 4, 3, "Class A", make_hos_morg),
    ("oz-w02-hos-gurn", 3, 2, "Class A", make_hos_gurn),
    ("oz-w02-hos-whlc", 2, 2, "Class A", make_hos_whlc),
    ("oz-w02-hos-cab", 3, 3, "Class A", make_hos_cab),
    ("oz-w02-hos-desk", 4, 2, "Class A", make_hos_desk),
    ("oz-w02-hos-curt", 3, 2, "Class A", make_hos_curt),
    ("oz-w02-hos-bio", 2, 2, "Class A", make_hos_bio),
    ("oz-w02-hos-drag", 3, 2, "Class C (decal)", make_hos_drag),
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
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b01 Abandoned Hospital Props (4x QA + 1x | occult-zombie.json)",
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

        short_id = item_id.replace("oz-w02-", "")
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
