#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c10_hospital_clinic — Batch c10_b03 (수술실·응급실·의료영상(MRI·CT) 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Perspective: Strict 3/4 top-down orthographic (Form-Class A/B/C physical depth)
Alpha: Binary only (0 or 255), zero pure black (#000000)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.01)
                dy = (y - cy) / max(ry, 0.01)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c10-mri-scanner-lg (4x3 = 64x48, Class A)
# Sleek futuristic white circular-bore hospital MRI/CT diagnostic scanner ring
# with sliding padded patient table and cyan accent LED
# ---------------------------------------------------------------------------
def build_mri_scanner_lg() -> Canvas:
    c = Canvas(64, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    kr = P["kuro"]
    nv = P["navy"]
    gr = P["green"]

    # Ground contact shadow beneath gantry & forward bed pedestal
    c.ellipse_fill(32.5, 35.5, 25, 3.8, kr[1])
    c.rect(24, 38, 43, 46, kr[1])

    # --- MRI Gantry Ring (strictly vertical outer sides x=8..55, Class A) ---
    cx = 31.5
    arch_shrink = {
        2: 12,
        3: 9,
        4: 7,
        5: 5,
        6: 4,
        7: 3,
        8: 2,
        9: 1,
        10: 1,
    }
    for y in range(2, 35):
        shrink = arch_shrink.get(y, 0)
        x0 = 8 + shrink
        x1 = 55 - shrink

        for x in range(x0, x1 + 1):
            is_border = (x == x0 or x == x1 or y == 2)
            nx = (x - cx) / 24.0
            if is_border:
                c.set(x, y, cw[0] if y < 23 else st[1])
            elif y <= 8:
                # 7px deep 3/4 Top Crown Deck of the thick MRI gantry housing
                if y == 3:
                    c.set(x, y, wh[6] if nx < 0.25 else wh[5])
                elif y < 8:
                    if nx < -0.35:
                        c.set(x, y, wh[6])
                    elif nx < 0.30:
                        c.set(x, y, wh[5])
                    else:
                        c.set(x, y, cw[4])
                else:
                    # Front lip of 3/4 crown deck (y=8)
                    c.set(x, y, wh[6] if nx < 0.40 else cw[5])
            elif y == 9:
                # 1px eave shadow under top deck
                c.set(x, y, cw[2] if nx < 0.1 else cw[1])
            else:
                # Front vertical fascia of MRI gantry
                if x == x0 + 1:
                    c.set(x, y, wh[6] if y < 26 else wh[5])
                elif x == x1 - 1:
                    c.set(x, y, cw[1])
                elif nx < -0.45:
                    c.set(x, y, wh[6] if y < 22 else wh[5])
                elif nx < 0.28:
                    c.set(x, y, wh[5] if y < 27 else cw[4])
                elif nx < 0.68:
                    c.set(x, y, cw[4] if y < 27 else cw[3])
                else:
                    c.set(x, y, cw[2])

    # Top deck recessed helium-cooling louvers & central cyan status bar
    for lx in range(23, 41, 2):
        c.set(lx, 5, cw[2])
        c.set(lx, 6, st[3])
    c.hline(26, 37, 8, gl[5])
    c.hline(28, 35, 8, gl[6])

    # Sculpted side acoustic seams & cyan side accent strips on front cheeks
    for sx in (11, 52):
        c.vline(sx, 13, 31, cw[2] if sx < 30 else cw[1])
    c.vline(10, 16, 26, gl[5])
    c.vline(53, 16, 26, tl[3])
    c.hline(9, 17, 23, cw[2])
    c.hline(46, 54, 23, cw[1])

    # Heavy gantry floor plinth (x=9..54, y=33..36)
    c.rect(9, 33, 54, 35, st[3])
    c.hline(10, 53, 33, st[4])
    c.hline(10, 35, 34, st[4])
    c.frame(9, 33, 54, 36, st[1])

    # Glowing Cyan LED Halo Ring + Deep 3/4 Circular Bore (center = 31.5, 20.5)
    bcx, bcy = 31.5, 20.5
    for y in range(8, 33):
        for x in range(18, 46):
            dist = math.hypot(x - bcx, (y - bcy) * 1.05)
            if 10.9 <= dist <= 12.3:
                c.set(x, y, cw[2] if (x + y) < 52 else cw[1])
            elif 9.3 <= dist < 10.9:
                # Futuristic glowing cyan accent LED halo
                if x < bcx + 2 and y < bcy + 2:
                    c.set(x, y, gl[6])
                elif y < bcy + 5:
                    c.set(x, y, gl[5])
                else:
                    c.set(x, y, tl[3])
            elif 7.8 <= dist < 9.3:
                c.set(x, y, cw[3] if x > bcx else cw[1])
            elif dist < 7.8:
                # Deep 3/4 interior bore tunnel ceiling & curved inner rings
                depth_y = y - (bcy - 7.8)
                if dist > 6.7:
                    c.set(x, y, st[1])
                elif depth_y < 4.0:
                    c.set(x, y, nv[0])
                elif depth_y < 7.5:
                    c.set(x, y, gl[0])
                else:
                    c.set(x, y, gl[1])

    # Bore interior alignment laser hairlines & inner tunnel rib
    c.hline(26, 37, 16, gl[2])
    c.vline(31, 13, 20, tl[4])
    c.hline(27, 36, 17, tl[4])
    c.set(31, 17, gl[6])

    # Twin side operator touchscreen pads on gantry cheeks (x=13..16, x=47..50, y=16..21)
    for px0 in (13, 47):
        c.rect(px0, 16, px0 + 3, 21, st[1])
        c.rect(px0 + 1, 17, px0 + 2, 19, gl[1])
        c.set(px0 + 1, 17, gl[6])
        c.set(px0 + 2, 18, tl[4])
        c.set(px0 + 1, 20, gr[4])
        c.set(px0 + 2, 20, wh[5])

    # --- Sliding Patient Table emerging orthogonally forward (x=23..40, y=21..45) ---
    # Strictly vertical parallel rails (NO trapezoid!)
    c.rect(23, 23, 40, 38, wh[5])
    c.vline(23, 23, 38, cw[1])
    c.vline(40, 23, 38, cw[0])
    c.vline(24, 23, 37, wh[6])
    c.vline(39, 23, 37, cw[3])

    # Sterile padded teal mattress top deck (x=25..38, y=22..36 -> 15px visible 3/4 top!)
    c.rect(25, 22, 38, 36, tl[3])
    c.rect(26, 23, 35, 35, tl[4])
    c.vline(25, 22, 36, tl[2])
    c.vline(38, 22, 36, tl[1])

    # Iconic MRI Head-Coil Cage & rounded pillow tucked into bore mouth (x=26..37, y=20..25)
    c.rect(27, 20, 36, 25, wh[5])
    c.set(27, 20, TRANSPARENT)
    c.set(36, 20, TRANSPARENT)
    c.hline(28, 35, 20, cw[2])
    # Head-coil rib arches over pillow
    c.rect(28, 21, 35, 24, tl[4])
    c.rect(29, 21, 34, 24, wh[6])
    c.hline(27, 36, 22, cw[4])
    c.hline(27, 36, 24, wh[6])
    c.vline(27, 21, 25, cw[1])
    c.vline(36, 21, 25, cw[1])

    # Wide sterile positioning strap across mid-mattress
    c.hline(25, 38, 30, wh[5])
    c.hline(26, 36, 30, wh[6])
    c.hline(26, 37, 31, cw[3])

    # Front mattress lip & table nose bevel (y=36..39)
    c.hline(25, 38, 36, tl[5])
    c.hline(24, 39, 37, wh[6])
    c.hline(24, 39, 38, cw[2])
    c.hline(23, 40, 39, st[1])

    # Front vertical motorized table pedestal (x=24..39, y=40..45)
    c.rect(24, 40, 39, 44, cw[4])
    c.rect(25, 40, 33, 44, wh[5])
    c.vline(24, 40, 45, cw[0])
    c.vline(39, 40, 45, st[1])
    c.rect(28, 41, 35, 43, st[3])
    c.hline(29, 34, 41, gl[5])
    c.hline(29, 34, 43, st[4])
    c.hline(24, 39, 45, st[1])

    # Dual foot-control switch pedal on floor beside table (x=18..21, y=43..45)
    c.rect(18, 43, 21, 45, st[2])
    c.set(19, 44, gl[5])
    c.set(20, 44, P["yellow"][4])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c10-operating-table (3x3 = 48x48, Class A)
# Sterile articulated stainless-and-teal surgical operating table
# lit from above by a glowing multi-lens surgical shadowless lamp
# ---------------------------------------------------------------------------
def build_operating_table() -> Canvas:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    gl = P["glass"]
    yl = P["yellow"]
    cr = P["cream"]
    rd = P["red"]
    gr = P["green"]
    kr = P["kuro"]

    # --- Overhead Shadowless Surgical Lamp & Suspension Boom (y=0..15) ---
    # Ceiling drop column at top-right (x=37..40, y=0..6)
    c.rect(37, 0, 40, 6, st[3])
    c.vline(37, 0, 6, st[1])
    c.vline(38, 0, 6, wh[6])
    c.vline(40, 0, 6, st[0])
    # Horizontal articulated boom arm extending left to lamp yoke (x=22..38, y=3..5)
    c.rect(22, 3, 38, 5, st[4])
    c.hline(22, 38, 3, wh[6])
    c.hline(22, 38, 5, st[1])
    # Pivot joint knuckle
    c.rect(36, 2, 40, 6, st[2])
    c.rect(37, 3, 39, 5, st[5])
    c.set(37, 3, wh[6])
    # Lamp yoke stem
    c.rect(22, 4, 24, 7, st[3])
    c.vline(22, 4, 7, wh[6])

    # Multi-lens Shadowless Lamp Head (3/4 ellipse dome at cx=23, cy=10.5, rx=12.5, ry=4.5)
    c.ellipse_fill(23, 10.5, 12.4, 4.6, st[1])
    c.ellipse_fill(23, 9.7, 11.4, 3.6, cw[4])
    c.ellipse_fill(21.5, 9.0, 8.6, 2.5, wh[5])
    c.hline(17, 26, 7, wh[6])
    # Glowing multi-lens lower surgical array (visible 3/4 underside y=10..14)
    c.ellipse_fill(23, 11.7, 10.8, 3.0, gl[6])
    c.ellipse_fill(23, 11.7, 9.5, 2.4, cr[6])
    for lx, ly in ((14, 11), (18, 10), (23, 10), (28, 10), (31, 11), (19, 13), (27, 13)):
        c.rect(lx, ly, lx + 1, ly + 1, wh[6])
        c.set(lx, ly, yl[5])
    # Central sterile teal positioning handle
    c.rect(22, 12, 24, 15, tl[3])
    c.vline(22, 12, 15, tl[5])
    c.vline(24, 12, 15, tl[1])

    # --- Floor Contact Shadow under Operating Table Base ---
    c.rect(11, 41, 40, 46, kr[1])
    c.rect(7, 43, 41, 45, kr[1])

    # --- Heavy Stainless Hydraulic T-Base & Telescoping Column (y=31..45) ---
    c.rect(10, 39, 37, 43, st[4])
    c.hline(10, 37, 39, st[2])
    c.hline(11, 36, 40, st[5])
    c.hline(11, 26, 41, wh[6])
    c.hline(10, 37, 43, st[5])
    c.hline(10, 37, 44, st[2])
    c.hline(10, 37, 45, st[0])
    c.vline(10, 39, 45, st[1])
    c.vline(37, 39, 45, st[0])
    # Floor lock/unlock pedals
    c.rect(12, 42, 14, 44, rd[3])
    c.set(12, 42, rd[4])
    c.rect(33, 42, 35, 44, gr[3])
    c.set(33, 42, gr[4])

    # Central Telescoping Stainless Column (x=18..29, y=31..41)
    c.rect(18, 31, 29, 41, st[3])
    c.vline(18, 31, 41, st[1])
    c.vline(29, 31, 41, st[0])
    c.rect(19, 31, 22, 40, st[5])
    c.vline(20, 31, 40, wh[6])
    c.rect(26, 31, 28, 40, st[2])
    for cy_rib in (33, 36, 39):
        c.hline(18, 29, cy_rib, st[1])
        c.hline(19, 25, cy_rib + 1, st[5])

    # Under-table articulated steel chassis beam & hand remote pendant
    c.rect(8, 30, 39, 32, st[2])
    c.hline(9, 38, 31, st[4])
    c.vline(15, 30, 33, kr[2])
    c.rect(14, 33, 16, 37, kr[1])
    c.set(15, 34, tl[5])
    c.set(15, 35, yl[4])

    # --- Strictly Orthographic Class A Surgical Table Top (x=4..43, y=19..30) ---
    # 9px deep 3/4 sterile teal articulated mattress pads (y=19..27):
    segments = [(4, 11), (12, 25), (26, 33), (34, 43)]
    for sx0, sx1 in segments:
        c.rect(sx0, 19, sx1, 27, tl[3])
        c.hline(sx0, sx1, 19, tl[1])
        c.vline(sx0, 19, 27, tl[1])
        c.vline(sx1, 19, 27, tl[0])
        for y in range(20, 27):
            for x in range(sx0 + 1, sx1):
                dist_lamp = math.hypot((x - 22.5) * 0.75, (y - 22.5) * 1.3)
                if dist_lamp < 3.6:
                    c.set(x, y, gl[6])
                elif dist_lamp < 7.5:
                    c.set(x, y, tl[5])
                elif dist_lamp < 12.5:
                    c.set(x, y, tl[4])
                else:
                    c.set(x, y, tl[3] if y < 26 else tl[2])
        # Front 1px bright cushion bevel lip (y=27)
        c.hline(sx0 + 1, sx1 - 1, 27, tl[5] if sx0 < 30 else tl[4])

    # Molded gel head-ring pad on left headrest (x=6..9, y=21..25)
    c.frame(6, 21, 9, 25, tl[4])
    c.rect(7, 22, 8, 24, tl[2])
    # Split dual leg-pad seam on right segment (x=35..42, y=23)
    c.hline(35, 42, 23, tl[1])
    c.hline(35, 42, 24, tl[4])

    # Stainless Tabletop Perimeter & Chrome Accessory Side Rail (y=28..30)
    c.hline(4, 43, 28, st[1])
    c.rect(4, 29, 43, 30, st[4])
    c.hline(5, 42, 29, wh[6])
    c.hline(4, 43, 30, st[2])
    c.vline(4, 28, 30, st[1])
    c.vline(43, 28, 30, st[0])
    for cx_clamp in (10, 21, 31, 39):
        c.rect(cx_clamp, 28, cx_clamp + 1, 30, st[2])
        c.set(cx_clamp, 29, st[6])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c10-anesthesia-mach (2x3 = 32x48, Class B)
# Hospital surgical anesthesia workstation with twin gas flowmeters,
# slim vital monitor, breathing bellows, and drawers
# ---------------------------------------------------------------------------
def build_anesthesia_mach() -> Canvas:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    bl = P["blue"]
    yl = P["yellow"]
    pk = P["pink"]
    rd = P["red"]
    kr = P["kuro"]
    nv = P["navy"]

    # Ground contact shadow
    c.rect(6, 43, 29, 46, kr[1])

    # --- Upper Back Module: Twin Gas Flowmeters & Vaporizers (x=6..18, y=4..20) ---
    c.rect(6, 4, 18, 20, cw[4])
    c.frame(6, 4, 18, 20, cw[0])
    # 4px 3/4 upper shelf cap (y=4..7)
    c.rect(7, 5, 17, 7, wh[5])
    c.hline(7, 15, 5, wh[6])
    c.hline(7, 17, 7, wh[6])
    c.hline(7, 17, 8, cw[2])

    # Twin backlit glass flowmeter tubes (x=7..12, y=9..15)
    c.rect(7, 9, 12, 15, nv[0])
    c.vline(8, 10, 14, gl[3])
    c.set(8, 11, gr[5])   # O2 float
    c.vline(10, 10, 14, bl[3])
    c.set(10, 12, bl[5])  # N2O float
    c.vline(11, 10, 14, gl[4])
    c.set(11, 11, yl[5])  # Air float
    # Precision rotary gas knobs below flowmeters
    c.set(8, 17, wh[6])
    c.set(10, 17, bl[4])
    c.set(12, 17, yl[4])

    # Color-coded Anesthetic Vaporizers (Sevoflurane yellow + Isoflurane purple-pink)
    c.rect(14, 10, 15, 17, yl[4])
    c.set(14, 10, yl[5])
    c.hline(14, 15, 14, st[3])
    c.rect(16, 10, 17, 17, pk[3])
    c.set(16, 10, pk[4])
    c.hline(16, 17, 14, st[3])

    # --- Clear Ascending Breathing Bellows & CO2 Absorber on Left (x=2..6, y=10..27) ---
    # Clear bellows dome (y=10..19)
    c.rect(2, 10, 6, 19, gl[2])
    c.frame(2, 10, 6, 19, gl[4])
    c.vline(3, 11, 18, gl[6])
    for by in (12, 14, 16):
        c.hline(3, 5, by, tl[4])
        c.hline(3, 5, by + 1, tl[2])
    # Manifold & white soda-lime CO2 absorber canister below bellows (y=19..26)
    c.rect(2, 19, 5, 21, st[3])
    c.frame(2, 19, 5, 21, st[1])
    c.rect(2, 22, 5, 26, wh[5])
    c.frame(2, 22, 5, 26, cw[1])
    c.rect(3, 23, 4, 25, cw[4])

    # --- Class B Slim Flat LCD Vital/Ventilator Monitor (x=18..30, y=3..15) ---
    # Physically slim 1px top bezel! NO 5px CRT block!
    c.rect(22, 15, 24, 20, st[3])
    c.vline(22, 15, 20, st[5])
    c.vline(24, 15, 20, st[1])
    c.rect(18, 3, 30, 15, kr[2])
    c.hline(18, 30, 3, st[5])
    c.rect(19, 4, 29, 14, nv[0])
    # Continuous connected green ECG trace (y=5..8)
    ecg_y = [7, 7, 5, 8, 7, 7, 6, 7]
    for i, yy in enumerate(ecg_y):
        c.set(19 + i, yy, gr[5])
    c.set(21, 6, gr[4])
    # Continuous cyan capnography / airway pressure square-wave trace (y=10..12)
    cap_y = [12, 10, 10, 10, 12, 12, 10, 10]
    for i, yy in enumerate(cap_y):
        c.set(19 + i, yy, gl[6])
    c.set(20, 11, tl[4])
    c.set(23, 11, tl[4])
    c.set(25, 11, tl[4])
    # Right numeric vital readouts column (x=28)
    c.hline(28, 28, 5, gr[5])
    c.hline(28, 28, 9, yl[4])
    c.hline(28, 28, 12, gl[6])

    # --- Lower Workstation Cart (Class B deep 6px 3/4 top deck: x=5..27, y=20..43) ---
    c.rect(5, 20, 27, 42, cw[4])
    c.vline(5, 20, 42, cw[0])
    c.vline(27, 20, 42, st[1])

    # 6px deep 3/4 Stainless & White Writing Worktop (y=20..25)
    c.hline(5, 27, 20, cw[1])
    c.rect(6, 21, 26, 24, wh[5])
    c.rect(6, 21, 18, 23, wh[6])
    c.rect(19, 21, 25, 23, st[4])
    c.hline(20, 24, 22, st[6])
    c.set(9, 22, st[3])
    c.set(12, 22, tl[4])
    c.hline(6, 26, 25, wh[6])
    c.hline(6, 26, 26, cw[1])

    # Sub-header bar with cylinder pressure gauges & O2 flush button (y=27..29)
    c.rect(6, 27, 26, 29, st[3])
    c.set(8, 28, wh[6])
    c.set(11, 28, wh[6])
    c.set(15, 28, gr[4])
    c.set(24, 28, rd[3])

    # 3 stacked clinical drawers (y=30..33, y=34..37, y=38..41)
    for dy0 in (30, 34, 38):
        c.rect(6, dy0, 26, dy0 + 2, wh[5])
        c.vline(25, dy0, dy0 + 2, cw[3])
        c.hline(6, 26, dy0 + 3, cw[2])
        c.hline(12, 20, dy0 + 1, tl[3])
        c.hline(13, 19, dy0 + 1, tl[4])

    # Bottom bumper & 4 locking casters (y=42..45)
    c.hline(5, 27, 42, st[2])
    for cx_wheel in (7, 24):
        c.rect(cx_wheel, 43, cx_wheel + 2, 45, kr[2])
        c.set(cx_wheel, 43, st[4])
        c.set(cx_wheel + 1, 45, kr[0])

    # Corrugated breathing circuit hose & green reservoir bag on left (x=1..4, y=26..39)
    c.vline(2, 26, 33, gl[5])
    c.vline(3, 26, 34, gl[4])
    for hy in range(27, 34, 2):
        c.set(2, hy, tl[3])
    c.rect(1, 34, 4, 38, tl[3])
    c.vline(2, 34, 38, tl[4])
    c.set(2, 39, tl[1])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c10-crash-cart-er (2x2 = 32x32, Class A)
# Iconic bright-crimson emergency medical crash cart topped with
# a biphasic defibrillator monitor and defibrillator paddles
# ---------------------------------------------------------------------------
def build_crash_cart_er() -> Canvas:
    c = Canvas(32, 32)
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gr = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]

    # Ground contact shadow
    c.rect(5, 28, 29, 30, kr[1])

    # Compact telescoping IV pole stub rising behind cart on right (x=25, y=1..9)
    c.vline(25, 2, 9, st[5])
    c.hline(24, 26, 2, wh[6])

    # --- Main Crimson Crash Cart Body (x=4..26, y=8..27, strictly vertical Class A!) ---
    c.rect(4, 8, 26, 27, rd[3])
    c.vline(4, 8, 27, rd[0])
    c.vline(26, 8, 27, rd[0])

    # 6px deep 3/4 Top Recessed Stainless Tray Deck (y=8..13)
    c.hline(4, 26, 8, rd[1])
    c.rect(5, 9, 25, 12, cw[4])
    c.rect(5, 9, 17, 11, wh[5])
    # Molded crimson corner bumpers framing the 3/4 top deck
    for bx in (4, 25):
        c.rect(bx, 8, bx + 1, 9, rd[2])
        c.rect(bx, 12, bx + 1, 13, rd[4] if bx == 4 else rd[2])
    # Crisp 1px front tray lip (y=13) + 1px dark crimson eave shadow (y=14)
    c.hline(6, 24, 13, wh[6])
    c.hline(5, 25, 14, rd[0])

    # --- Biphasic Defibrillator Monitor & Paddles on Top Deck (y=1..11) ---
    c.rect(6, 1, 18, 10, cw[4])
    c.frame(6, 1, 18, 10, st[1])
    c.rect(7, 2, 17, 3, wh[6])  # 3/4 top surface of defibrillator
    c.hline(10, 14, 1, kr[2])   # molded top carry handle
    # Dark biphasic ECG screen (x=7..13, y=4..9)
    c.rect(7, 4, 13, 9, kr[0])
    c.set(8, 7, gr[4])
    c.set(9, 7, gr[5])
    c.set(10, 5, gr[5])
    c.set(10, 6, gr[5])
    c.set(11, 8, gr[4])
    c.set(12, 7, gr[5])
    # Rotary joule selector & orange SHOCK button (x=14..17, y=4..9)
    c.rect(14, 4, 17, 9, wh[5])
    c.set(15, 5, yl[4])
    c.set(16, 5, rd[3])
    c.rect(15, 7, 16, 8, or_[3])
    c.set(15, 7, or_[4])

    # Docked Twin External Defibrillator Paddles + Coiled Cord (x=19..24, y=4..11)
    c.rect(20, 5, 24, 10, st[4])
    c.frame(20, 5, 24, 10, st[1])
    c.rect(20, 4, 21, 8, rd[3])
    c.set(20, 4, rd[4])
    c.rect(23, 4, 24, 8, rd[3])
    c.set(23, 4, rd[4])
    c.set(19, 8, kr[1])
    c.set(19, 9, kr[2])

    # --- Front Crimson Emergency Drawers (y=15..26) ---
    drawer_rows = [(15, 17), (18, 20), (21, 26)]
    for idx, (dy0, dy1) in enumerate(drawer_rows):
        for y in range(dy0, dy1 + 1):
            for x in range(5, 26):
                if x <= 6:
                    c.set(x, y, rd[4])
                elif x >= 24:
                    c.set(x, y, rd[2])
                else:
                    c.set(x, y, rd[3])
        if idx < 2:
            # Centered silver drawer pull handle (x=11..19)
            c.hline(11, 19, dy0 + 1, st[5])
            c.hline(12, 17, dy0 + 1, wh[6])
            c.hline(5, 25, dy1, mp[1])
        else:
            # Lower deep cabinet drawer with silver pull & bold white emergency cross
            c.hline(11, 19, dy0, st[5])
            c.hline(12, 17, dy0, wh[6])

    # Yellow breakaway tamper seal tag on airway drawer
    c.vline(22, 15, 17, yl[4])
    c.set(22, 15, yl[5])

    # Crisp White Medical Cross Emblem on lower front (center x=15, y=22..26)
    c.rect(13, 22, 17, 26, wh[6])
    c.vline(15, 23, 25, rd[3])
    c.hline(14, 16, 24, rd[3])

    # Side-mounted yellow CPR spine-board on right (x=27..28, y=11..25)
    c.rect(27, 11, 28, 25, yl[4])
    c.vline(28, 11, 25, yl[2])
    c.vline(27, 11, 20, yl[5])

    # Dark corner bumpers & 4 locking casters (y=27..30)
    c.hline(4, 26, 27, kr[2])
    c.rect(4, 26, 5, 27, kr[1])
    c.rect(25, 26, 26, 27, kr[1])
    for wx in (6, 23):
        c.rect(wx, 28, wx + 2, 30, kr[2])
        c.set(wx, 28, st[4])
        c.set(wx + 2, 29, rd[3])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c10-surgical-tray-st (2x2 = 32x32, Class C)
# Rolling chrome surgical Mayo stand draped with sterile teal cloth
# neatly laying out scalpels, clamps, and gauze
# ---------------------------------------------------------------------------
def build_surgical_tray_st() -> Canvas:
    c = Canvas(32, 32)
    tl = P["teal"]
    md = P["midori"]
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    rd = P["red"]
    kr = P["kuro"]

    # Projected floor shadow directly beneath elevated Mayo tray (Class C!)
    c.rect(6, 26, 28, 30, kr[1])

    # --- Slender Chrome Single-Post Mayo Frame & Offset Casters (Class C, y=16..30) ---
    # Rear stabilizer leg (higher & darker: y=24..25, x=8..25)
    c.hline(8, 25, 24, st[3])
    c.hline(8, 25, 25, st[1])
    c.rect(24, 25, 25, 26, kr[2])
    c.set(24, 25, st[4])

    # Left vertical telescoping chrome post (x=6..8, y=16..28)
    c.vline(6, 16, 28, st[5])
    c.vline(7, 16, 28, wh[6])
    c.vline(8, 16, 28, st[2])
    # Height lock knob at y=20..21
    c.rect(5, 20, 8, 21, kr[2])
    c.set(5, 20, st[4])

    # Front U-base rail (lower & brighter: y=28..29, x=6..26)
    c.hline(6, 26, 28, wh[6])
    c.hline(6, 26, 29, st[2])
    c.vline(6, 24, 28, st[4])
    for wx in (6, 25):
        c.rect(wx, 29, wx + 1, 30, kr[2])
        c.set(wx, 29, st[5])

    # --- Upper Sterile Teal-Draped Mayo Tray (x=3..28, y=4..16) ---
    c.rect(3, 4, 28, 15, tl[2])
    c.hline(3, 28, 4, tl[1])
    c.vline(3, 4, 15, tl[1])
    c.vline(28, 4, 15, md[0])

    # Rich medium-teal sterile surgical cloth plane (x=4..27, y=5..13) so bright steel pops!
    c.rect(4, 5, 27, 13, tl[3])
    c.hline(4, 26, 5, tl[4])
    c.vline(4, 5, 13, tl[4])
    # Front rim crease highlight (y=13) + 2px pleated cloth drape overhang (y=14..16)
    c.hline(4, 27, 13, tl[4])
    c.hline(4, 15, 13, tl[5])
    c.hline(4, 27, 14, tl[2])
    c.hline(4, 27, 15, tl[1])
    # Graceful draped corner pleats
    for px_fold in (5, 11, 18, 24):
        c.set(px_fold, 14, tl[3])
        c.set(px_fold, 15, tl[2])
    c.hline(4, 27, 16, md[0])
    c.set(3, 16, tl[1])
    c.set(28, 16, md[0])

    # --- Neatly Laid Out Gleaming Surgical Instruments (y=6..12) ---
    # 1) Three surgical scalpels (#10, #11, #15) on left (x=6, 8, 10)
    for sx in (6, 8, 10):
        c.vline(sx, 6, 8, wh[6])       # razor-sharp sterile blade
        c.vline(sx, 9, 11, st[5])      # stainless handle
        c.vline(sx + 1, 7, 11, tl[1])  # crisp 1px drop shadow on teal cloth

    # 2) Gold-ring tungsten-carbide needle holder & Kelly hemostat clamp (x=13..19)
    # Clamp 1 (x=13..15)
    c.vline(14, 6, 9, wh[6])
    c.set(13, 10, yl[5])
    c.set(15, 10, yl[5])
    c.set(13, 11, yl[3])
    c.set(15, 11, yl[3])
    c.set(14, 11, tl[1])
    # Clamp 2 / Metzenbaum scissors (x=17..19)
    c.vline(18, 6, 9, wh[6])
    c.set(17, 10, st[6])
    c.set(19, 10, st[6])
    c.set(17, 11, st[3])
    c.set(19, 11, st[3])
    c.set(18, 11, tl[1])

    # 3) Stainless suture dish + folded white sterile gauze squares on right (x=21..26)
    c.rect(21, 6, 26, 8, st[5])
    c.hline(21, 25, 6, wh[6])
    c.rect(22, 7, 25, 7, st[2])
    c.hline(22, 26, 9, tl[1])
    # Sterile white 4x4 gauze stack + antiseptic sponge (y=10..12)
    c.rect(21, 10, 23, 12, wh[6])
    c.hline(21, 23, 12, cw[4])
    c.rect(24, 10, 26, 12, wh[5])
    c.set(25, 11, rd[3])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c10-xray-c-arm-unit (2x3 = 32x48, Class C)
# Curved white-and-charcoal hospital mobile C-arm fluoroscopy X-ray machine
# on lockable heavy casters
# ---------------------------------------------------------------------------
def build_xray_c_arm_unit() -> Canvas:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    tl = P["teal"]
    gl = P["glass"]
    rd = P["red"]

    # Ground contact shadow beneath C-arm & wheeled fork base
    c.rect(9, 43, 30, 46, kr[1])
    c.rect(5, 44, 14, 46, kr[1])

    # --- Hand-tuned Pixel-Clean Curved Orbital C-Arm Spine (Left: x=2..14, y=6..33) ---
    # Each row specifies (x_outer, x_inner) for a super smooth 4px-thick C-arc
    arc_spans = {
        6: (8, 12),
        7: (6, 10),
        8: (5, 9),
        9: (4, 8),
        10: (4, 7),
        11: (3, 6),
        12: (3, 6),
        13: (2, 5),
        14: (2, 5),
        15: (2, 5),
        16: (2, 5),
        17: (2, 5),
        18: (2, 5),
        19: (2, 5),
        20: (2, 5),
        21: (2, 5),
        22: (2, 5),
        23: (2, 5),
        24: (2, 5),
        25: (3, 6),
        26: (3, 6),
        27: (4, 7),
        28: (4, 8),
        29: (5, 9),
        30: (6, 10),
        31: (8, 12),
    }
    for y, (ax0, ax1) in arc_spans.items():
        for x in range(ax0, ax1 + 1):
            if x == ax0:
                c.set(x, y, cw[0])
            elif x == ax1:
                c.set(x, y, kr[2])  # charcoal inner orbital slide track
            elif x == ax0 + 1:
                c.set(x, y, wh[6] if y < 23 else wh[5])
            else:
                c.set(x, y, cw[4] if y < 24 else cw[3])

    # Top Flat-Panel Detector / Image Intensifier Head (x=9..18, y=2..10)
    c.rect(9, 2, 18, 9, cw[4])
    c.frame(9, 2, 18, 9, cw[0])
    c.rect(10, 3, 17, 5, wh[6])  # 3/4 upper detector surface
    c.hline(10, 17, 6, wh[5])
    # Charcoal lower sensor grid + green/cyan laser aiming crosshair dot
    c.rect(10, 8, 17, 10, kr[2])
    c.hline(10, 17, 10, kr[0])
    c.set(13, 10, tl[5])
    c.set(16, 4, yl[4])
    # Positioning handle loop on right side of detector
    c.hline(18, 20, 6, st[4])
    c.vline(20, 6, 8, st[2])

    # Bottom X-Ray Tube Generator Tank directly aligned below (x=9..18, y=27..35)
    # Central gap y=11..26, x=6..18 stays 100% open transparent space!
    c.rect(11, 27, 16, 29, st[4])
    c.hline(11, 16, 27, wh[6])
    c.vline(11, 27, 29, st[1])
    c.vline(16, 27, 29, st[1])
    c.rect(9, 29, 18, 35, kr[2])
    c.frame(9, 29, 18, 35, kr[0])
    c.rect(10, 30, 17, 33, wh[5])
    c.vline(17, 30, 33, cw[3])
    c.set(13, 31, yl[4])  # radiation trefoil badge

    # --- Orbital Support Gimbal & Right Telescopic Column (x=5..28, y=15..39) ---
    # Horizontal cross-arm linking C-spine to column gimbal (x=5..19, y=18..21)
    c.rect(6, 18, 19, 21, kr[2])
    c.hline(6, 18, 18, st[4])
    c.hline(6, 18, 21, kr[0])

    # Motorized Column Control Head (x=19..28, y=15..24 -> 4px 3/4 control deck)
    c.rect(19, 15, 28, 24, cw[4])
    c.frame(19, 15, 28, 24, cw[0])
    c.rect(20, 16, 27, 19, wh[5])
    c.hline(20, 25, 16, wh[6])
    c.rect(21, 17, 24, 18, gl[1])
    c.set(22, 17, gl[6])
    c.set(23, 18, tl[4])
    c.set(26, 17, yl[4])
    c.set(26, 16, rd[3])  # E-stop mushroom switch
    c.rect(28, 18, 29, 22, kr[2])
    c.set(28, 18, st[4])

    # Vertical Telescopic Support Column (x=21..26, y=24..39)
    c.rect(21, 24, 26, 39, cw[4])
    c.vline(21, 24, 39, cw[0])
    c.vline(22, 24, 39, wh[6])
    c.vline(23, 24, 39, wh[5])
    c.vline(26, 24, 39, st[1])
    # Coiled high-voltage umbilical cable
    c.set(19, 25, kr[1])
    c.set(20, 26, kr[2])
    c.set(19, 27, kr[1])

    # --- Low Outrigger Forked Mobile Base with Front/Rear Depth Offset (y=38..45) ---
    c.rect(13, 38, 22, 39, st[3])
    c.hline(13, 22, 40, st[1])
    c.rect(13, 40, 14, 41, kr[2])

    c.rect(10, 41, 28, 43, cw[4])
    c.hline(10, 27, 41, wh[6])
    c.hline(10, 28, 43, st[1])
    c.vline(10, 41, 43, cw[1])
    c.vline(28, 41, 43, st[1])
    for wx in (11, 25):
        c.rect(wx, 43, wx + 2, 45, kr[2])
        c.set(wx, 43, st[5])
        c.set(wx + 2, 44, rd[3])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c10-scrub-sink-or (3x2 = 48x32, Class A)
# Deep two-bay brushed stainless surgical scrub basin with tall gooseneck
# sensor faucets and betadine soap dispensers
# ---------------------------------------------------------------------------
def build_scrub_sink_or() -> Canvas:
    c = Canvas(48, 32)
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    tl = P["teal"]
    or_ = P["orange"]
    rd = P["red"]
    kr = P["kuro"]

    # Ground contact shadow
    c.rect(5, 29, 45, 31, kr[1])

    # --- Main Stainless Scrub Sink Body (x=3..44, y=4..29, strictly vertical Class A!) ---
    c.rect(3, 4, 44, 11, st[4])
    c.hline(3, 44, 4, st[1])
    c.vline(3, 4, 26, st[1])
    c.vline(44, 4, 26, st[0])
    # 3px 3/4 top cap of backsplash wall (y=5..7)
    c.hline(4, 43, 5, wh[6])
    c.hline(4, 43, 6, st[5])
    c.hline(4, 43, 7, st[2])
    c.rect(4, 8, 43, 10, st[4])
    c.hline(4, 43, 10, st[2])

    # --- Deep Two-Bay 3/4 Basin Top Deck (y=11..19 -> 8px deep 3/4 top!) ---
    c.rect(4, 11, 43, 18, st[5])
    c.vline(4, 11, 18, wh[6])
    c.rect(23, 11, 24, 17, st[5])
    c.vline(23, 11, 17, wh[6])

    for bx0, bx1 in ((6, 21), (26, 41)):
        c.frame(bx0, 12, bx1, 17, st[1])
        c.rect(bx0 + 1, 13, bx1 - 1, 14, st[2])
        c.vline(bx0 + 1, 13, 16, st[1])
        c.vline(bx1 - 1, 13, 16, st[3])
        c.rect(bx0 + 2, 15, bx1 - 2, 16, st[4])
        c.hline(bx0 + 4, bx1 - 4, 16, gl[5])
        mx = (bx0 + bx1) // 2
        c.rect(mx - 1, 15, mx, 16, kr[1])

    # 1px Crisp Front Bullnose Lip (y=18) + 1px Eave Shadow (y=19)
    c.hline(4, 43, 18, wh[6])
    c.hline(36, 43, 18, st[6])
    c.hline(4, 43, 19, st[1])

    # --- Tall Arched Chrome Gooseneck Sensor Faucets & Betadine Dispensers ---
    for fx in (14, 33):
        c.rect(fx - 1, 8, fx + 1, 11, st[2])
        c.set(fx, 9, rd[4])  # IR sensor eye
        c.vline(fx, 2, 8, st[5])
        c.vline(fx - 1, 2, 7, wh[6])
        c.hline(fx, fx + 2, 1, wh[6])
        c.hline(fx, fx + 2, 2, st[4])
        c.rect(fx + 2, 2, fx + 3, 5, st[5])
        c.set(fx + 2, 5, wh[6])
        # Running sterile water stream & splash highlight
        c.set(fx + 2, 7, gl[6])
        c.set(fx + 2, 9, gl[5])
        c.set(fx + 2, 11, gl[6])
        c.set(fx + 2, 14, wh[6])

    # Betadine amber dispenser (left), Chlorhexidine teal dispenser (center), Scrub brush box (right)
    c.rect(7, 3, 10, 9, wh[5])
    c.frame(7, 3, 10, 9, st[1])
    c.rect(8, 5, 9, 8, or_[3])
    c.set(8, 5, or_[4])

    c.rect(22, 3, 25, 9, wh[5])
    c.frame(22, 3, 25, 9, st[1])
    c.rect(23, 5, 24, 8, tl[4])
    c.set(23, 5, tl[5])

    c.rect(38, 2, 42, 9, cw[4])
    c.frame(38, 2, 42, 9, st[1])
    c.hline(39, 41, 3, wh[6])
    c.rect(39, 5, 41, 7, gl[5])
    c.hline(39, 41, 8, tl[3])

    # --- Smooth Brushed-Stainless Basin Front Apron & Knee-Push Paddles (y=20..26) ---
    for y in range(20, 26):
        for x in range(4, 44):
            band = x + y
            if x <= 6 or band in (30, 31, 32, 48, 49):
                c.set(x, y, st[5])
            elif band in (33, 50):
                c.set(x, y, st[6])
            elif x >= 40 or y == 25:
                c.set(x, y, st[3])
            else:
                c.set(x, y, st[4])
    c.vline(23, 20, 25, st[3])  # subtle center bay seam
    c.hline(3, 44, 26, st[1])

    # Two ergonomic knee-operated water paddles (x=11..16, x=31..36)
    for kx0 in (11, 31):
        c.rect(kx0, 21, kx0 + 5, 24, st[2])
        c.rect(kx0 + 1, 22, kx0 + 4, 23, st[5])
        c.hline(kx0 + 1, kx0 + 3, 22, wh[6])

    # Recessed Stainless Plumbing Shroud Pedestal (x=8..39, y=27..29)
    c.rect(8, 27, 39, 28, st[2])
    c.hline(9, 26, 27, st[3])
    c.hline(8, 39, 29, st[0])
    c.vline(8, 27, 29, st[1])
    c.vline(39, 27, 29, st[0])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c10-blood-bank-frz (2x3 = 32x48, Class A)
# White-and-red-trim medical blood-bank refrigerator displaying neatly
# racked crimson blood-plasma bags and temp LED
# ---------------------------------------------------------------------------
def build_blood_bank_frz() -> Canvas:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    rd = P["red"]
    mp = P["maple"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    yl = P["yellow"]
    kr = P["kuro"]

    # Ground contact shadow
    c.rect(6, 44, 29, 46, kr[1])

    # --- Upright Blood-Bank Refrigerator Body (x=4..27, y=2..45, Class A!) ---
    c.rect(4, 2, 27, 44, cw[4])
    c.vline(4, 2, 44, cw[0])
    c.vline(27, 2, 44, st[1])

    # 7px deep 3/4 Flat Top Roof Deck (y=2..8)
    c.hline(4, 27, 2, cw[0])
    c.rect(5, 3, 26, 7, wh[5])
    c.rect(5, 3, 18, 6, wh[6])
    for vx in range(17, 25, 2):
        c.set(vx, 4, cw[2])
        c.set(vx, 5, st[3])
    c.hline(5, 26, 8, wh[6])
    c.hline(5, 26, 9, cw[1])

    # --- Red-Trim Header Fascia & +4°C Digital Controller (y=10..15) ---
    c.rect(5, 10, 26, 14, rd[3])
    c.vline(5, 10, 14, rd[4])
    c.vline(26, 10, 14, rd[1])
    c.hline(5, 26, 15, mp[1])

    # White medical cross emblem on left (x=7..11, y=11..13)
    c.rect(7, 11, 11, 13, wh[6])
    c.vline(9, 11, 13, rd[3])
    c.hline(8, 10, 12, rd[3])

    # Digital temperature LED panel on right (x=15..24, y=11..13)
    c.rect(15, 11, 24, 13, kr[0])
    c.set(16, 12, gr[5])
    c.set(18, 12, tl[5])
    c.set(19, 12, tl[5])
    c.set(21, 12, gl[6])
    c.set(23, 12, gr[4])

    # --- Insulated Glass Door & Racked Blood/Plasma Bags (y=16..40) ---
    c.rect(5, 16, 26, 40, wh[5])
    c.vline(5, 16, 40, wh[6])
    c.vline(25, 16, 40, cw[3])
    c.vline(26, 16, 40, cw[2])
    c.hline(5, 26, 40, cw[2])

    # Chilled glass chamber window (x=8..24, y=17..39)
    c.rect(8, 17, 24, 39, gl[1])
    c.frame(8, 17, 24, 39, st[2])
    c.hline(9, 23, 18, gl[4])
    c.vline(9, 18, 38, gl[2])

    # 3 shelves of crimson Whole Blood / RBC pouches + 1 shelf of golden Plasma pouches
    for sy in (23, 28, 33):
        c.hline(9, 23, sy, st[5])
        for bx in (10, 14, 18):
            # Blood pouch (3px wide x 4px tall) with top port & white barcode label
            c.set(bx + 1, sy - 4, gl[5])
            c.rect(bx, sy - 3, bx + 2, sy - 1, rd[2])
            c.hline(bx, bx + 2, sy - 3, rd[3])
            c.set(bx, sy - 3, rd[4])
            c.hline(bx, bx + 1, sy - 2, wh[6])
        # Slim 2px blood pouch on right end (x=21..22)
        c.rect(21, sy - 3, 22, sy - 1, rd[2])
        c.set(21, sy - 3, rd[4])
        c.set(21, sy - 2, wh[5])

    # Bottom shelf (y=38): Golden-amber Fresh Frozen Plasma (FFP) bags
    c.hline(9, 23, 38, st[5])
    for bx in (10, 14, 18):
        c.rect(bx, 35, bx + 2, 37, yl[3])
        c.hline(bx, bx + 1, 35, yl[5])
        c.set(bx + 1, 36, wh[6])
    c.rect(21, 35, 22, 37, yl[3])
    c.set(21, 35, yl[4])

    # Subtle diagonal specular glass glint
    c.set(10, 20, gl[6])
    c.set(11, 19, gl[6])
    c.set(20, 30, gl[5])
    c.set(21, 29, gl[5])

    # Ergonomic vertical silver grab handle + key lock on left door stile (x=6..7)
    c.vline(6, 24, 33, wh[6])
    c.vline(7, 24, 33, st[3])
    c.set(6, 24, st[4])
    c.set(6, 33, st[4])
    c.set(6, 19, kr[2])

    # Lower compressor louver grille & levelling feet (y=41..45)
    c.rect(5, 41, 26, 43, cw[3])
    for ly in (41, 43):
        c.hline(7, 19, ly, st[2])
    c.rect(22, 42, 24, 42, rd[3])
    c.hline(4, 27, 44, st[1])
    c.rect(6, 44, 8, 45, kr[2])
    c.rect(23, 44, 25, 45, kr[2])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c10-autoclave-steril (2x2 = 32x32, Class A)
# Heavy brushed-steel hospital autoclave sterilizer chamber with pressure dial,
# digital cycle panel, and wrapped instrument packs
# ---------------------------------------------------------------------------
def build_autoclave_steril() -> Canvas:
    c = Canvas(32, 32)
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    tl = P["teal"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]

    # Ground contact shadow
    c.rect(5, 28, 30, 30, kr[1])

    # --- Heavy Boxy Brushed-Steel Sterilizer Body (x=3..28, y=4..29, Class A!) ---
    c.rect(3, 4, 28, 28, st[4])
    c.vline(3, 4, 28, st[1])
    c.vline(28, 4, 28, st[0])

    # 6px deep 3/4 Brushed-Steel Top Deck (y=4..9)
    c.hline(3, 28, 4, st[1])
    c.rect(4, 5, 27, 8, st[5])
    c.rect(4, 5, 17, 7, cw[5])
    c.hline(4, 15, 5, wh[6])
    c.hline(4, 27, 9, wh[6])
    c.hline(21, 27, 9, st[6])
    c.hline(4, 27, 10, st[1])

    # Top Deck Details:
    # 1) Brass/steel steam pressure relief valve on rear-left (x=6..10, y=2..6)
    c.rect(7, 2, 9, 6, st[3])
    c.vline(7, 2, 6, st[6])
    c.rect(6, 2, 10, 3, yl[3])
    c.hline(6, 9, 2, yl[5])
    # 2) Stacked sterile blue/teal CSR-wrapped instrument packs with autoclave tape (x=14..25, y=2..7)
    c.rect(14, 5, 25, 7, bl[3])
    c.hline(14, 24, 5, bl[4])
    c.frame(14, 5, 25, 7, bl[1])
    c.rect(15, 2, 24, 5, tl[4])
    c.hline(16, 23, 3, tl[5])
    c.frame(15, 2, 24, 5, tl[1])
    c.vline(18, 2, 5, wh[6])
    c.set(18, 3, kr[2])
    c.vline(21, 2, 5, wh[6])
    c.set(21, 4, kr[2])

    # --- Front Brushed-Steel Fascia (y=11..27) ---
    for y in range(11, 27):
        for x in range(4, 28):
            if x < 6:
                c.set(x, y, st[5])
            elif x > 25:
                c.set(x, y, st[3])
            else:
                c.set(x, y, st[4])

    # Hand-tuned Pixel-Perfect 13x13 Circular Pressure Vault Door (center x=12, y=19)
    circle_spans = {
        13: (9, 15),
        14: (8, 16),
        15: (7, 17),
        16: (6, 18),
        17: (6, 18),
        18: (6, 18),
        19: (6, 18),
        20: (6, 18),
        21: (6, 18),
        22: (6, 18),
        23: (7, 17),
        24: (8, 16),
        25: (9, 15),
    }
    for y, (cx0, cx1) in circle_spans.items():
        for x in range(cx0, cx1 + 1):
            is_rim = (x == cx0 or x == cx1 or y in (13, 25) or (y in (14, 24) and x in (cx0 + 1, cx1 - 1)))
            if is_rim:
                c.set(x, y, kr[1])
            elif x <= cx0 + 2 and y <= 18:
                c.set(x, y, wh[6] if (x + y) < 25 else st[5])
            elif x >= cx1 - 1 or y >= 23:
                c.set(x, y, st[3])
            else:
                c.set(x, y, st[4])

    # Heavy left vault hinges (x=5..6, y=15..16 and y=22..23)
    for hy in (15, 22):
        c.rect(5, hy, 6, hy + 1, st[2])
        c.set(5, hy, st[6])

    # Central radial locking hub + 4 wheel spokes + orange heat-insulated safety lever
    c.rect(10, 17, 14, 21, st[2])
    c.hline(10, 14, 19, kr[1])
    c.vline(12, 17, 21, kr[1])
    c.rect(11, 18, 13, 20, kr[2])
    c.set(12, 19, wh[6])
    c.rect(14, 18, 18, 19, or_[3])
    c.hline(14, 17, 18, or_[4])

    # Right Control Panel Console (x=20..26, y=12..25)
    c.rect(20, 12, 26, 25, kr[1])
    c.frame(20, 12, 26, 25, st[1])
    # Round analog pressure dial (x=21..25, y=13..16)
    c.rect(21, 13, 25, 16, wh[6])
    c.set(21, 13, kr[1])
    c.set(25, 13, kr[1])
    c.set(21, 16, kr[1])
    c.set(25, 16, kr[1])
    c.set(23, 15, rd[3])
    c.set(24, 14, rd[3])
    # Glowing cyan/green digital cycle timer LCD (y=18..20)
    c.rect(21, 18, 25, 20, kr[0])
    c.set(21, 19, tl[5])
    c.set(22, 19, gl[6])
    c.set(24, 19, gr[5])
    # Status LEDs & cycle paper log strip (y=22..24)
    c.set(21, 22, gr[4])
    c.set(23, 22, yl[4])
    c.set(25, 22, rd[3])
    c.rect(21, 23, 25, 24, wh[5])
    c.hline(22, 24, 24, cw[3])

    # Heavy recessed plinth & rubber feet (y=27..29)
    c.hline(3, 28, 27, st[2])
    c.hline(3, 28, 28, kr[1])
    c.rect(5, 28, 7, 29, kr[2])
    c.rect(24, 28, 26, 29, kr[2])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c10-biohazard-bin-er (2x2 = 32x32, Class A)
# Pair of bright yellow medical biohazard foot-pedal waste box and
# red sharps-disposal container on clinical stand
# ---------------------------------------------------------------------------
def build_biohazard_bin_er() -> Canvas:
    c = Canvas(32, 32)
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]

    # Ground contact shadows for both units
    c.rect(3, 28, 17, 30, kr[1])
    c.rect(19, 28, 30, 30, kr[1])

    # =======================================================================
    # LEFT UNIT: Bright Yellow Medical Biohazard Foot-Pedal Bin (x=2..16, y=6..29)
    # =======================================================================
    c.rect(2, 6, 16, 28, yl[3])
    c.vline(2, 6, 28, yl[0])
    c.vline(16, 6, 28, yl[0])

    # 6px deep 3/4 Hinged Yellow Lid Top (y=6..11)
    c.hline(2, 16, 6, yl[1])
    c.rect(3, 7, 15, 10, yl[4])
    c.rect(3, 7, 10, 9, yl[5])
    c.hline(5, 13, 7, kr[2])   # rear damper hinge
    c.hline(7, 11, 9, yl[3])   # molded lid recess
    c.hline(3, 15, 11, yl[5])  # 1px crisp front lid lip
    c.hline(3, 15, 12, or_[1]) # 1px warm overhang shadow

    # Front Yellow Polymer Body (y=13..27)
    for y in range(13, 28):
        for x in range(3, 16):
            if x <= 4:
                c.set(x, y, yl[5] if y < 20 else yl[4])
            elif x >= 14:
                c.set(x, y, yl[2])
            else:
                c.set(x, y, yl[4] if y < 23 else yl[3])

    # Bold Direct-Printed Dark Biohazard Trefoil + Orange/Red Warning Stripe (x=5..13, y=15..23)
    # Symmetrical 3-lobe biohazard symbol printed straight on yellow hazard body!
    c.hline(8, 10, 15, kr[0])
    c.set(7, 16, kr[0])
    c.set(9, 16, yl[5])
    c.set(11, 16, kr[0])
    c.set(9, 17, or_[3])  # trefoil core
    c.set(6, 18, kr[0])
    c.set(8, 18, kr[0])
    c.set(10, 18, kr[0])
    c.set(12, 18, kr[0])
    c.set(6, 19, kr[0])
    c.set(7, 20, kr[0])
    c.set(12, 19, kr[0])
    c.set(11, 20, kr[0])
    c.set(9, 19, kr[0])
    # Red-and-white BIOHAZARD warning band below symbol (y=22..23)
    c.hline(5, 13, 22, rd[3])
    c.hline(6, 12, 23, kr[1])

    # Bottom rim & recessed stainless foot-operated step pedal (y=26..29)
    c.hline(2, 16, 28, yl[0])
    c.rect(6, 26, 12, 29, kr[1])
    c.rect(7, 27, 11, 28, st[4])
    c.hline(7, 10, 27, wh[6])

    # =======================================================================
    # RIGHT UNIT: Crimson Sharps-Disposal Box on Clinical Stand (x=18..29, y=4..29)
    # =======================================================================
    # 4px deep 3/4 rectangular stainless baseplate & pole stand (y=21..29)
    c.rect(19, 25, 29, 28, st[4])
    c.hline(19, 29, 25, st[2])
    c.hline(20, 28, 26, st[5])
    c.hline(20, 25, 26, wh[6])
    c.hline(19, 29, 28, st[2])
    c.hline(19, 29, 29, st[0])
    c.vline(19, 25, 29, st[1])
    c.vline(29, 25, 29, st[0])
    c.rect(23, 21, 25, 26, st[3])
    c.vline(23, 21, 26, wh[6])
    c.vline(25, 21, 26, st[1])

    # Mounted Bright Crimson Sharps Container (x=18..29, y=4..21, Class A!)
    c.rect(18, 4, 29, 21, rd[3])
    c.vline(18, 4, 21, rd[0])
    c.vline(29, 4, 21, rd[0])

    # 5px deep 3/4 Translucent-White Safety Drop-Hood Top (y=4..8)
    c.hline(18, 29, 4, cw[1])
    c.rect(19, 5, 28, 7, wh[5])
    c.hline(19, 25, 5, wh[6])
    c.hline(21, 26, 6, kr[1])  # needle-drop safety slot
    c.set(22, 6, rd[2])
    c.hline(19, 28, 8, wh[6])
    c.hline(19, 28, 9, rd[0])

    # Crimson Front Body (y=10..20)
    for y in range(10, 21):
        for x in range(19, 29):
            if x <= 20:
                c.set(x, y, rd[4])
            elif x >= 27:
                c.set(x, y, rd[2])
            else:
                c.set(x, y, rd[3])
    c.hline(18, 29, 21, rd[0])

    # Crisp White Sharps Hazard Label & Fill-Line Window (x=20..27, y=12..18)
    c.rect(20, 12, 27, 18, wh[6])
    c.hline(20, 27, 13, yl[4])
    c.set(22, 15, rd[3])
    c.set(21, 16, rd[3])
    c.set(23, 16, rd[3])
    c.set(22, 17, kr[1])
    c.vline(25, 15, 17, cw[3])
    c.set(25, 16, yl[4])

    return c


SPRITES = [
    ("mo2k-c10-mri-scanner-lg", "4x3 Class A | MRI/CT Scanner", build_mri_scanner_lg),
    ("mo2k-c10-operating-table", "3x3 Class A | Operating Table", build_operating_table),
    ("mo2k-c10-anesthesia-mach", "2x3 Class B | Anesthesia Mach", build_anesthesia_mach),
    ("mo2k-c10-crash-cart-er", "2x2 Class A | ER Crash Cart", build_crash_cart_er),
    ("mo2k-c10-surgical-tray-st", "2x2 Class C | Mayo Stand", build_surgical_tray_st),
    ("mo2k-c10-xray-c-arm-unit", "2x3 Class C | C-Arm X-Ray", build_xray_c_arm_unit),
    ("mo2k-c10-scrub-sink-or", "3x2 Class A | OR Scrub Sink", build_scrub_sink_or),
    ("mo2k-c10-blood-bank-frz", "2x3 Class A | Blood Bank Frz", build_blood_bank_frz),
    ("mo2k-c10-autoclave-steril", "2x2 Class A | Autoclave", build_autoclave_steril),
    ("mo2k-c10-biohazard-bin-er", "2x2 Class A | Biohazard & Sharps", build_biohazard_bin_er),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 64 * scale + 36
    cell_h = 48 * scale + 56
    pad = 20
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + 34 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 38, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 12),
        "Modern Objects 2000 - c10_b03 (OR / ER / MRI-CT, 10 sprites) | 4x QA Sheet | fable-city locked",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, label, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + 34 + row * cell_h

        card_w = cell_w - 12
        card_h = cell_h - 12
        draw.rectangle([ox, oy, ox + card_w, oy + card_h], fill=(46, 52, 66, 255), outline=(84, 94, 114, 255))

        up = img.resize((img.width * scale, img.height * scale), resample=Image.NEAREST)
        sx = ox + (card_w - up.width) // 2
        sy = oy + 12 + (48 * scale - up.height) // 2

        for gy in range(0, up.height, 16 * scale):
            for gx in range(0, up.width, 16 * scale):
                chk = (56, 62, 78, 255) if ((gx // (16 * scale) + gy // (16 * scale)) % 2 == 0) else (50, 56, 70, 255)
                draw.rectangle([sx + gx, sy + gy, sx + gx + 16 * scale - 1, sy + gy + 16 * scale - 1], fill=chk)

        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(112, 136, 160, 255))

        short_id = sid.replace("mo2k-c10-", "")
        draw.text((ox + 8, oy + card_h - 32), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((ox + 8, oy + card_h - 18), label, fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH, format="PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, label, fn in SPRITES:
        canvas = fn()
        out_path = PIECES_DIR / f"{sid}.png"
        canvas.save(out_path)
        rendered.append((sid, label, canvas.img))
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")
    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
