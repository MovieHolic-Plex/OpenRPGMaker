#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c11_b09 — 경비실·방재실·재난대피·민방위 기물 10종

100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
Strict Form-Class A/B/C physical-depth 3/4 orthographic projection.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c or P["asphalt"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = sc


# ---------------------------------------------------------------------------
# 1. mo2k-c11-guard-booth-sm (3x3 = 48x48, Class A)
# Compact blue-and-white security guard booth with sliding service window,
# small desk monitor, and roof strobe lamp
# ---------------------------------------------------------------------------
def make_guard_booth_sm() -> Image.Image:
    c = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    gl = P["glass"]
    rd = P["red"]
    yl = P["yellow"]
    cd = P["cedar"]
    kr = P["kuro"]
    tl = P["teal"]

    # Ground projection shadow (bottom-right)
    c.rect(7, 45, 44, 46, P["asphalt"][1])
    c.rect(42, 17, 44, 46, P["asphalt"][1])

    # Class A Roof Slab (7px deep horizontal top deck y=5..11 + 1px front lip y=12 + fascia y=13..15)
    c.box(4, 5, 43, 12, nv[1], cw[4])
    # Top-left warm roof lighting gradient & panel seams
    c.hline(5, 42, 6, cw[5])
    c.hline(5, 36, 7, cw[5])
    c.rect(5, 9, 42, 11, cw[3])
    # Recessed roof sheet seam lines & HVAC roof hatch on left
    for sx in (15, 32):
        c.vline(sx, 6, 11, cw[2])
    c.box(7, 7, 13, 10, st[2], st[4])
    c.hline(8, 12, 8, st[5])
    # Roof perimeter blue trim border
    c.hline(4, 43, 5, nv[1])
    c.vline(4, 5, 15, nv[1])
    c.vline(43, 5, 15, nv[0])
    # Crisp 1px front roof cornice lip
    c.hline(5, 42, 12, wh[6])
    c.set(42, 12, cw[3])

    # Roof Strobe Beacon (dual red/blue emergency beacon on center-right of roof deck)
    c.rect(22, 6, 27, 8, st[2])
    c.hline(23, 26, 7, st[4])
    # Left red dome, right blue dome
    c.rect(22, 3, 24, 6, rd[3])
    c.set(22, 2, rd[2])
    c.set(23, 2, rd[4])
    c.set(23, 4, rd[5])
    c.set(23, 3, wh[6])
    c.rect(25, 3, 27, 6, bl[3])
    c.set(25, 2, bl[4])
    c.set(26, 2, bl[2])
    c.set(26, 4, bl[5])
    c.set(25, 3, wh[6])

    # Blue Roof Fascia Header (y=13..15) with crisp white [경비실] sign plaque
    c.rect(4, 13, 43, 15, bl[2])
    c.hline(5, 41, 13, bl[4])
    c.vline(4, 13, 15, nv[1])
    c.vline(43, 13, 15, nv[0])
    # Center sign badge
    c.rect(16, 13, 31, 15, nv[1])
    for px in (18, 19, 21, 23, 24, 26, 28, 29):
        c.set(px, 14, wh[6])
    c.set(14, 14, yl[4])
    c.set(33, 14, yl[4])

    # 1px Under-eave shadow (y=16)
    c.hline(5, 42, 16, nv[0])

    # Strictly Vertical Booth Body (x=6..41, y=17..44)
    c.rect(6, 17, 41, 44, cw[4])
    c.vline(6, 17, 44, nv[1])
    c.vline(41, 17, 44, nv[0])
    # Left lit corner column vs right shaded corner column
    c.rect(7, 17, 8, 42, cw[5])
    c.rect(39, 17, 40, 42, cw[2])

    # Sliding Service Window Frame (x=9..38, y=18..30)
    c.box(9, 18, 38, 30, st[2], gl[1])
    # Interior guard room details visible through window
    # Back wall inside booth
    c.rect(10, 19, 37, 25, nv[1])
    c.rect(11, 19, 16, 23, cw[2])  # notice/schedule board on back wall
    c.set(12, 20, rd[4])
    c.set(14, 20, bl[4])
    c.hline(12, 15, 22, st[3])
    # Warm interior ceiling lamp glow
    c.hline(21, 27, 19, yl[5])
    c.hline(22, 26, 20, yl[3])
    # Guard desk inside (y=27..29)
    c.rect(10, 27, 37, 29, cd[3])
    c.hline(10, 37, 27, cd[5])
    # Small desk CCTV monitor on left of interior desk
    c.rect(12, 22, 19, 26, kr[1])
    c.rect(13, 23, 18, 25, tl[3])
    c.set(14, 23, tl[5])
    c.set(17, 24, yl[4])
    c.rect(15, 26, 16, 27, kr[2])
    # Guard logbook & coffee cup & intercom phone on right
    c.rect(28, 26, 32, 28, wh[5])
    c.hline(29, 31, 27, bl[3])
    c.rect(34, 25, 36, 27, rd[3])
    c.set(35, 25, wh[6])

    # Window Mullions (3 panes: fixed left, sliding center-right sash)
    c.vline(19, 19, 29, st[4])
    c.vline(20, 19, 29, st[1])
    c.vline(29, 19, 29, cw[5])
    c.vline(30, 19, 29, st[2])
    # Sliding latch handle
    c.vline(28, 23, 25, st[5])
    # Crisp diagonal glass specular reflections
    for d in range(5):
        c.set(11 + d, 24 - d, gl[5])
        c.set(12 + d, 24 - d, gl[6])
        c.set(22 + d, 25 - d, gl[5])
        c.set(32 + (d % 3), 23 - (d % 3), gl[4])

    # Protruding Stainless Service Sill Counter (x=8..39, y=31..32)
    c.hline(8, 39, 31, st[6])
    c.hline(8, 39, 32, st[3])
    c.set(8, 31, st[4])
    c.set(39, 31, st[2])
    c.hline(8, 39, 33, cw[1])  # under-sill shadow

    # Lower Blue-and-White Insulated Skirt Panels (y=34..42)
    c.rect(7, 34, 40, 36, cw[4])
    c.hline(7, 38, 34, cw[5])
    # Royal-blue signature horizontal band (y=37..41)
    c.rect(7, 37, 40, 41, bl[3])
    c.hline(7, 39, 37, bl[4])
    c.hline(7, 40, 41, bl[1])
    c.rect(39, 37, 40, 41, bl[2])
    # Vertical panel seam grooves
    for vx in (15, 24, 32):
        c.vline(vx, 34, 36, cw[2])
        c.vline(vx, 37, 41, bl[2])
    # Yellow/red corner safety reflector strips
    for ry in (38, 40):
        c.set(7, ry, yl[4])
        c.set(8, ry, yl[5])
        c.set(39, ry, yl[4])
    c.set(7, 39, rd[3])
    c.set(8, 39, rd[4])
    c.set(39, 39, rd[3])

    # Heavy Steel Base Plinth (y=42..44)
    c.rect(6, 42, 41, 44, st[2])
    c.hline(7, 40, 42, st[4])
    c.hline(6, 41, 44, kr[1])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c11-cctv-bms-console (4x3 = 64x48, Class B)
# Building control-room steel fire-alarm annunciator panel & 4-way CCTV
# security desk glowing red/green indicator lamps
# ---------------------------------------------------------------------------
def make_cctv_bms_console() -> Image.Image:
    c = Canvas(64, 48)
    st = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gl = P["glass"]
    or_ = P["orange"]

    # Ground shadow
    c.rect(5, 45, 61, 46, P["asphalt"][1])
    c.rect(59, 29, 61, 46, P["asphalt"][1])

    # --- LEFT: Tall Steel Fire-Alarm Annunciator Panel (x=3..23, y=5..44) ---
    # Class A/B 6px flat rectangular top deck (y=5..10) + 1px front lip (y=11)
    c.box(3, 5, 23, 11, kr[1], ib[5])
    c.hline(4, 22, 6, ib[6])
    c.rect(4, 9, 22, 10, ib[4])
    c.hline(4, 22, 11, st[6])
    # Top red fire strobe dome on annunciator cabinet
    c.rect(11, 2, 15, 5, rd[3])
    c.hline(12, 14, 2, rd[4])
    c.set(12, 3, wh[6])
    c.set(13, 3, rd[5])
    c.hline(11, 15, 6, st[2])

    # Vertical cabinet front (y=12..44)
    c.box(3, 12, 23, 44, kr[1], ib[3])
    c.hline(4, 22, 12, kr[0])  # 1px under-eave shadow
    c.vline(4, 13, 43, ib[5])
    c.vline(22, 13, 43, ib[2])

    # Red fire-alarm header strip (y=13..15)
    c.rect(5, 13, 21, 15, rd[2])
    c.hline(5, 21, 13, rd[3])
    for px in (7, 9, 12, 14, 15, 18, 19):
        c.set(px, 14, wh[6])

    # Dark LED zone matrix display (x=5..21, y=17..26)
    c.box(5, 17, 21, 26, kr[0], kr[1])
    # Glowing green normal zones & red/amber fire alarm zones
    led_rows = [
        (gr[5], gr[4], gr[5], rd[5], gr[4]),
        (gr[4], gr[5], yl[4], rd[4], gr[5]),
        (gr[5], gr[4], gr[4], gr[5], gr[4]),
    ]
    for ri, row in enumerate(led_rows):
        yy = 19 + ri * 2
        for ci, col in enumerate(row):
            xx = 7 + ci * 3
            c.set(xx, yy, col)
            c.set(xx + 1, yy, gr[2] if col in (gr[4], gr[5]) else rd[2])

    # Emergency red handset & digital readout & toggle switches (y=28..35)
    # Red emergency telephone handset on left recess
    c.rect(5, 28, 9, 35, kr[1])
    c.vline(7, 29, 34, rd[3])
    c.rect(6, 29, 8, 30, rd[4])
    c.rect(6, 33, 8, 34, rd[4])
    # Control sub-panel on right
    c.rect(11, 28, 21, 35, st[4])
    c.rect(12, 29, 17, 31, kr[1])
    c.set(13, 30, tl[5])
    c.set(15, 30, tl[4])
    c.set(19, 29, rd[4])
    c.set(19, 31, gr[5])
    for sx in (12, 14, 16, 18, 20):
        c.set(sx, 33, kr[1])
        c.set(sx, 34, st[6])

    # Lower steel double access doors (y=36..43)
    c.box(5, 36, 12, 43, ib[1], ib[3])
    c.box(14, 36, 21, 43, ib[1], ib[3])
    c.vline(11, 38, 40, st[5])
    c.vline(15, 38, 40, st[5])
    for ly in (38, 40, 42):
        c.hline(6, 9, ly, ib[2])
        c.hline(17, 20, ly, ib[2])

    # --- RIGHT: 4-Way CCTV Security BMS Console Desk (x=24..59, y=8..44) ---
    # Class B Upper 2x2 Flat LCD Monitor Wall (x=26..57, y=7..24) — slim 1-2px bezel!
    c.box(26, 7, 57, 24, kr[0], kr[1])
    c.hline(27, 56, 7, kr[3])  # 1px top bezel highlight (NO thick 5px CRT forehead!)
    c.vline(41, 8, 23, kr[0])
    c.vline(42, 8, 23, kr[2])
    c.hline(27, 56, 15, kr[0])
    c.hline(27, 56, 16, kr[2])

    # Screen 1 (Top-Left x=28..40, y=9..14): Parking lot feed
    c.rect(28, 9, 40, 14, P["tarmac"][1])
    c.hline(28, 40, 9, st[3])
    c.vline(32, 11, 14, yl[4])
    c.vline(37, 11, 14, yl[4])
    c.rect(33, 11, 36, 13, bl[4])  # parked blue car
    c.set(34, 11, gl[6])
    c.set(29, 10, gr[5])  # live REC dot

    # Screen 2 (Top-Right x=43..55, y=9..14): Lobby corridor feed
    c.rect(43, 9, 55, 14, gl[1])
    c.rect(43, 12, 55, 14, P["cream"][3])
    c.rect(47, 9, 51, 12, gl[4])
    c.vline(49, 9, 12, cw[5])
    c.set(44, 10, gr[5])

    # Screen 3 (Bottom-Left x=28..40, y=17..22): Night IR gate camera
    c.rect(28, 17, 40, 22, tl[0])
    c.hline(29, 39, 20, yl[4])  # boom bar in feed
    c.set(31, 20, kr[1])
    c.set(35, 20, kr[1])
    c.rect(29, 18, 30, 21, tl[3])
    c.set(29, 18, yl[5])

    # Screen 4 (Bottom-Right x=43..55, y=17..22): BMS building telemetry bars
    c.rect(43, 17, 55, 22, nv[0])
    c.vline(45, 19, 21, gr[4])
    c.vline(47, 18, 21, gr[5])
    c.vline(49, 20, 21, yl[4])
    c.vline(51, 18, 21, rd[4])
    c.hline(44, 54, 22, bl[3])
    c.set(54, 18, rd[5])

    # Dual slim monitor mounting pillars (y=25..26)
    c.rect(33, 25, 36, 26, kr[2])
    c.rect(48, 25, 51, 26, kr[2])

    # Class B Deep 3/4 Console Desk Worktop (7px deep y=27..33 + 1px front lip y=34)
    c.box(24, 27, 59, 34, kr[1], cw[4])
    c.hline(25, 58, 27, cw[5])
    # Raised angled BMS indicator button strip along rear of desk (y=27..29)
    c.rect(25, 27, 58, 29, ib[2])
    for bx, bcol in ((27, gr[5]), (29, gr[4]), (31, yl[4]), (38, gr[5]), (40, rd[5]), (45, bl[4]), (47, gr[5]), (54, or_[4])):
        c.set(bx, 28, bcol)
    # Worktop surface (y=30..33)
    c.rect(25, 30, 58, 33, cw[4])
    c.hline(25, 50, 30, cw[5])
    # Full keyboard in center (x=34..45, y=31..32)
    c.rect(34, 31, 45, 32, kr[1])
    for kx in range(35, 45, 2):
        c.set(kx, 31, st[4])
        c.set(kx, 32, st[3])
    # PTZ CCTV Joystick controller on right (x=48..52, y=30..32)
    c.rect(48, 31, 52, 32, kr[1])
    c.set(50, 29, yl[4])
    c.set(50, 30, st[5])
    # Open logbook / clipboard on left (x=26..31, y=30..32)
    c.rect(26, 30, 31, 32, wh[6])
    c.hline(27, 30, 31, bl[3])
    # Coffee mug on far right
    c.rect(55, 30, 56, 32, rd[3])
    c.set(55, 30, wh[6])

    # 1px crisp front desk edge (y=34) + 1px overhang shadow (y=35)
    c.hline(25, 58, 34, cw[5])
    c.hline(25, 58, 35, kr[0])

    # Lower Steel Desk Pedestals & Central Knee Well (y=36..44)
    # Left DVR/NVR server rack bay (x=25..36)
    c.box(25, 36, 36, 44, kr[1], ib[2])
    for ry in (38, 40, 42):
        c.hline(27, 34, ry, kr[0])
        c.set(27, ry, gr[5])
        c.set(29, ry, bl[4])
    # Center recessed knee well (x=37..47, y=36..43)
    c.rect(37, 36, 47, 43, kr[0])
    c.rect(38, 38, 46, 43, kr[1])
    # Right 3-drawer cabinet pedestal (x=48..58, y=36..44)
    c.box(48, 36, 58, 44, kr[1], ib[3])
    c.hline(49, 57, 39, ib[1])
    c.hline(49, 57, 42, ib[1])
    c.hline(52, 54, 37, st[5])
    c.hline(52, 54, 40, st[5])
    c.hline(52, 54, 43, st[5])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c11-parking-boom-gate (4x2 = 64x32, Class C)
# Yellow-and-black striped motorized parking-lot barrier gate arm beside
# a grey license-plate payment bollard
# ---------------------------------------------------------------------------
def make_parking_boom_gate() -> Image.Image:
    c = Canvas(64, 32)
    yl = P["yellow"]
    or_ = P["orange"]
    kr = P["kuro"]
    st = P["steel"]
    cn = P["concrete"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    bl = P["blue"]
    wh = P["white"]

    # Ground shadow under concrete island + projected horizontal boom shadow on road!
    c.rect(3, 29, 28, 30, P["asphalt"][1])
    # Projected boom arm shadow directly on tarmac below (Class C depth cue)
    c.rect(27, 27, 61, 28, P["asphalt"][1])
    c.rect(55, 28, 59, 29, P["asphalt"][1])

    # Concrete Traffic Island Curb Base (x=2..27, y=24..28)
    # 3px 3/4 flat island top (y=24..26) + 2px front curb face (y=27..28)
    c.box(2, 24, 27, 28, kr[1], cn[4])
    c.hline(3, 26, 25, cn[5])
    # Hazard yellow/dark curb stripes along front curb face (y=27)
    for cx in range(3, 27):
        c.set(cx, 27, yl[4] if (cx // 3) % 2 == 0 else kr[1])

    # --- LEFT: Grey LPR Camera & Payment Bollard (x=4..13, y=6..25) ---
    # 4px flat 3/4 top cap (y=6..9) + 1px front rim (y=10)
    c.box(4, 6, 13, 10, kr[1], st[4])
    c.hline(5, 12, 7, st[6])
    c.hline(5, 12, 10, st[5])
    # Vertical steel bollard body (y=11..25)
    c.box(4, 11, 13, 25, kr[1], st[3])
    c.vline(5, 11, 24, st[5])
    c.vline(12, 11, 24, st[2])
    # Dark glass LPR camera & LED display faceplate (x=6..11, y=12..19)
    c.rect(6, 12, 11, 19, kr[0])
    # LPR Camera lens + white LED flash ring
    c.rect(7, 13, 10, 15, kr[2])
    c.set(8, 14, gl[5])
    c.set(9, 14, gl[3])
    c.set(7, 13, wh[6])
    # Glowing LED plate readout
    c.set(7, 17, tl[5])
    c.set(8, 17, tl[4])
    c.set(10, 17, yl[4])
    # Card tap pad & ticket mouth (y=20..23)
    c.rect(6, 20, 11, 22, bl[2])
    c.set(7, 21, gr[5])
    c.hline(8, 10, 21, wh[5])
    c.hline(5, 12, 25, kr[1])

    # --- CENTER-LEFT: Motorized Boom Gate Pillar (x=16..25, y=4..25) ---
    # 5px flat 3/4 top hood (y=4..8) in vivid orange-yellow + 1px lip (y=9)
    c.box(16, 4, 25, 9, kr[1], or_[3])
    c.hline(17, 24, 5, yl[4])
    c.hline(17, 23, 6, or_[4])
    c.hline(17, 24, 9, yl[5])
    # Small amber LED beacon on top of gate pillar
    c.rect(20, 2, 22, 4, yl[4])
    c.set(20, 2, wh[6])
    c.set(21, 3, or_[4])

    # Lower yellow motorized housing (y=10..25) with iconic blue [P] parking sign badge
    c.box(16, 10, 25, 25, kr[1], yl[3])
    c.hline(17, 24, 10, yl[1])  # under-hood shadow
    c.vline(17, 11, 24, yl[5])
    c.vline(24, 11, 24, yl[2])
    # Iconic Royal-Blue [P] Parking Emblem on front of yellow gate pillar (x=18..23, y=18..23)
    c.box(18, 18, 23, 23, nv_p := P["navy"][1], bl[3])
    c.vline(19, 19, 22, wh[6])
    c.set(20, 19, wh[6])
    c.set(21, 19, wh[6])
    c.set(21, 20, wh[6])
    c.set(20, 21, wh[6])

    # --- EXTENDING RIGHT: Class C Slender Striped Boom Barrier Arm (x=21..61, y=12..16) ---
    # Circular motorized pivot hub overlapping pillar (x=19..24, y=11..17)
    c.box(19, 11, 24, 17, kr[0], kr[2])
    c.rect(20, 12, 23, 16, st[3])
    c.rect(21, 13, 22, 15, st[5])

    # Slender 4px horizontal aluminum boom arm (x=25..61, y=12..15)
    c.hline(25, 61, 12, kr[1])
    c.hline(25, 61, 16, kr[0])
    c.vline(61, 12, 16, rd[2])
    for bx in range(25, 61):
        # Diagonal chevron yellow / dark-kuro stripes
        is_yellow_top = ((bx - 25) // 4) % 2 == 0
        is_yellow_bot = ((bx - 24) // 4) % 2 == 0
        c.set(bx, 13, yl[5] if is_yellow_top else kr[2])
        c.set(bx, 14, yl[4] if is_yellow_top else kr[1])
        c.set(bx, 15, yl[3] if is_yellow_bot else kr[0])
    # Glowing red safety LED dots spaced along the boom arm
    for lx in (29, 37, 45, 53, 59):
        c.set(lx, 14, rd[5])
    # Red rubber end cap tip (x=60..61)
    c.vline(60, 13, 15, rd[4])

    # Slender silver support rest fork near far right end (x=56..57, y=17..28)
    c.vline(56, 17, 28, st[4])
    c.vline(57, 17, 28, kr[1])
    c.rect(55, 27, 58, 28, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c11-emergency-shelter (2x3 = 32x48, Class A)
# Bright yellow-and-green subway/civic civil-defense locker glass cabinet
# packed with gas masks, flashlights, and megaphone
# ---------------------------------------------------------------------------
def make_emergency_shelter() -> Image.Image:
    c = Canvas(32, 48)
    yl = P["yellow"]
    gr = P["green"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    kr = P["kuro"]
    ms = P["moss"]

    # Ground shadow
    c.rect(5, 45, 29, 46, P["asphalt"][1])
    c.rect(28, 9, 29, 46, P["asphalt"][1])

    # Class A 6px Flat Rectangular Top Deck (x=3..27, y=3..8) + 1px front lip (y=9)
    c.box(3, 3, 27, 9, yl[0], yl[4])
    c.hline(4, 26, 4, yl[5])
    c.hline(4, 22, 5, yl[5])
    c.rect(4, 7, 26, 8, yl[3])
    # Green emergency strobe/status bar on roof deck
    c.rect(12, 4, 18, 6, gr[2])
    c.hline(13, 17, 5, gr[5])
    c.set(14, 5, wh[6])
    # 1px crisp front roof lip (y=9) & 1px under-eave shadow (y=10)
    c.hline(4, 26, 9, yl[5])
    c.hline(4, 26, 10, yl[0])

    # Strictly Vertical Cabinet Body (x=3..27, y=10..44)
    c.vline(3, 10, 44, yl[0])
    c.vline(27, 10, 44, yl[0])
    c.vline(4, 11, 43, yl[5])
    c.vline(26, 11, 43, yl[2])

    # Civil-Defense Green Header Banner (y=11..16)
    c.rect(4, 11, 26, 16, gr[2])
    c.hline(4, 26, 11, gr[4])
    c.hline(4, 26, 16, gr[0])
    # Civil-defense yellow circle + orange triangle badge on left (x=6..9, y=12..15)
    c.rect(6, 12, 9, 15, yl[4])
    c.set(7, 13, or_[3])
    c.set(8, 14, or_[3])
    c.set(7, 14, or_[3])
    # Crisp white pixel lettering [비상구호] (x=11..24, y=13..14)
    for px in (11, 12, 14, 16, 17, 19, 20, 22, 24):
        c.set(px, 13, wh[6])
    for px in (11, 14, 16, 19, 22, 23, 24):
        c.set(px, 14, wh[5])

    # Twin Glass Showcase Frame (x=5..25, y=17..39)
    c.box(5, 17, 25, 39, yl[1], gl[0])

    # Shelf 1 (Top y=18..23): 4 Gas Masks (방독면 — twin dark eye lenses + filter snout canister)
    c.hline(6, 24, 24, st[4])
    for gx in (6, 11, 16, 20):
        c.rect(gx, 19, gx + 3, 22, ms[4])
        c.hline(gx, gx + 3, 19, st[5])  # hood crown
        c.set(gx, 20, kr[1])      # left goggle lens
        c.set(gx + 2, 20, kr[1])  # right goggle lens
        c.rect(gx + 1, 22, gx + 2, 23, st[2])  # round filter canister snout
        c.set(gx + 3, 23, rd[4])  # red seal tag

    # Shelf 2 (Middle y=25..31): Emergency Flashlights (left) + Tapered Bullhorn Megaphone (right)
    c.hline(6, 24, 31, st[4])
    # 3 bright yellow/red LED flashlights standing/racked on left
    for fx in (7, 10, 13):
        c.vline(fx, 26, 30, yl[4])
        c.set(fx, 26, wh[6])  # glowing lens head
        c.set(fx, 28, rd[3])  # red switch band
    # Tapered Red & White Bullhorn Megaphone on right (x=17..23, y=25..30)
    c.set(17, 27, rd[3])             # mouthpiece
    c.vline(18, 27, 28, wh[5])       # narrow throat
    c.vline(19, 26, 28, wh[6])       # mid cone
    c.vline(20, 26, 29, wh[6])       # wide cone
    c.vline(21, 25, 29, wh[5])       # wider flare
    c.vline(22, 25, 29, rd[3])       # crimson bell rim
    c.vline(23, 25, 29, rd[4])       # bell highlight rim
    c.vline(19, 29, 30, rd[2])       # pistol handle grip

    # Shelf 3 (Bottom y=32..38): First-Aid Box + Emergency Water + Silver Blankets
    # First-aid white box with red cross (x=6..12, y=33..38)
    c.rect(6, 34, 12, 38, wh[5])
    c.hline(6, 12, 34, wh[6])
    c.set(9, 35, rd[3])
    c.hline(8, 10, 36, rd[3])
    c.set(9, 37, rd[3])
    # Bottled water & thermal blankets on right (x=16..24, y=33..38)
    for wx in (17, 19):
        c.vline(wx, 34, 38, gl[5])
        c.set(wx, 33, bl[4])
    c.rect(21, 34, 24, 38, st[5])
    c.hline(21, 24, 35, yl[4])

    # Center Vertical Glass Door Astragal & Chrome Latch + Glass Glints
    c.vline(15, 18, 38, yl[3])
    c.vline(14, 27, 29, st[5])
    c.vline(16, 27, 29, st[4])
    for d in range(4):
        c.set(7 + d, 22 - d, gl[5])
        c.set(18 + d, 23 - d, gl[5])
        c.set(8 + d, 36 - d, gl[4])

    # Lower Yellow Base Kickplate with Green/Yellow Hazard Chevron (y=40..44)
    c.rect(4, 40, 26, 43, yl[3])
    c.hline(4, 25, 40, yl[4])
    for hx in range(5, 26):
        c.set(hx, 42, gr[3] if (hx // 2) % 2 == 0 else yl[4])
    c.hline(3, 27, 44, kr[1])

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c11-sandbag-flood-st (3x2 = 48x32, Class A)
# Stacked beige flood-barrier sandbags beside a compact yellow municipal
# emergency water-pump box
# ---------------------------------------------------------------------------
def make_sandbag_flood_st() -> Image.Image:
    c = Canvas(48, 32)
    cr = P["cream"]
    sw = P["straw"]
    wd = P["wood"]
    yl = P["yellow"]
    bl = P["blue"]
    rd = P["red"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]

    # Ground shadow
    c.rect(3, 29, 46, 30, P["asphalt"][1])
    c.rect(44, 13, 46, 30, P["asphalt"][1])

    # Helper to draw one organic plump 3/4 burlap sandbag (pillowy top + soft crease + tied neck ear)
    def draw_sack(x0: int, y0: int, w: int, h: int, tie_right: bool = True, blue_band: bool = False, warm: bool = False) -> None:
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        top_hi = cr[5] if not warm else cr[6]
        top_mid = cr[4] if not warm else sw[4]
        belly = cr[3] if not warm else sw[3]
        crease = sw[1]
        # Pillowy rounded silhouette (soft dark burlap crease, not harsh black grid)
        c.hline(x0 + 1, x1 - 1, y0, sw[1])
        c.hline(x0 + 1, x1 - 1, y1, sw[0])
        c.vline(x0, y0 + 1, y1 - 1, sw[1])
        c.vline(x1, y0 + 1, y1 - 1, sw[0])
        # Broad lit 3/4 top pillow plane
        c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + h // 2, top_mid)
        c.hline(x0 + 2, x1 - 2, y0 + 1, top_hi)
        if h >= 6:
            c.hline(x0 + 2, x1 - 3, y0 + 2, top_hi)
        # Lower front curved belly + shaded underside
        c.rect(x0 + 1, y0 + h // 2 + 1, x1 - 1, y1 - 1, belly)
        c.hline(x0 + 2, x1 - 2, y1 - 1, sw[2])
        # Woven burlap texture & pinch dimples
        c.set(x0 + 3, y0 + 2, belly)
        c.set(x1 - 3, y0 + h // 2, crease)
        if blue_band:
            c.vline(x0 + w // 2, y0 + 1, y1 - 1, bl[3])
            c.set(x0 + w // 2, y0 + 1, bl[5])
        # Pinched twine neck & flared sack ear
        if tie_right:
            c.vline(x1 - 1, y0 + 1, y1 - 1, wd[2])
            c.set(x1, y0 + 1, TRANSPARENT if c.get(x1, y0 + 1) == sw[0] else c.get(x1, y0 + 1))
            c.set(x1, y0 + h // 2, cr[4])
            c.set(x1, y0 + h // 2 + 1, sw[2])
        else:
            c.vline(x0 + 1, y0 + 1, y1 - 1, wd[2])
            c.set(x0, y0 + h // 2, cr[4])
            c.set(x0, y0 + h // 2 + 1, sw[2])

    # --- LEFT: Stacked Beige Flood-Barrier Sandbag Mound (x=2..30, y=6..29) ---
    # Wooden drainage pallet base (x=2..30, y=26..29)
    c.rect(2, 26, 30, 29, wd[1])
    c.hline(3, 29, 26, wd[4])
    c.hline(3, 29, 27, wd[3])
    for hole_x in (6, 7, 15, 16, 24, 25):
        c.set(hole_x, 28, kr[0])

    # Bottom course (3 plump sacks, y=20..26)
    draw_sack(2, 20, 10, 7, tie_right=True, warm=False)
    draw_sack(11, 20, 10, 7, tie_right=False, blue_band=True)
    draw_sack(20, 20, 10, 7, tie_right=True, warm=True)

    # Middle staggered course (3 sacks, y=15..21)
    draw_sack(3, 15, 10, 6, tie_right=False, warm=True)
    draw_sack(12, 15, 10, 6, tie_right=True)
    draw_sack(21, 15, 9, 6, tie_right=False)

    # Class A Top 3/4 Layer (broad 9px deep top surface y=7..15 showing 2x2 plump sacks in 3/4 depth!)
    draw_sack(4, 7, 12, 6, tie_right=True, warm=False)
    draw_sack(16, 7, 12, 6, tie_right=False, warm=True)
    draw_sack(3, 10, 13, 6, tie_right=True, blue_band=True)
    draw_sack(16, 10, 12, 6, tie_right=False, warm=False)
    # Outer dark silhouette contour cleanup around left/top of sandbag pile
    c.vline(2, 21, 25, sw[0])
    c.hline(5, 14, 7, sw[0])
    c.hline(17, 26, 7, sw[0])

    # --- RIGHT: Compact Yellow Municipal Emergency Water-Pump Box (x=31..44, y=8..29) ---
    # Carry handle arch on top (x=35..40, y=6..8)
    c.hline(35, 40, 6, kr[1])
    c.set(35, 7, st[4])
    c.set(40, 7, kr[1])

    # Class A 6px Flat Rectangular Top Lid (x=31..44, y=8..13) + 1px front lip (y=14)
    c.box(31, 8, 44, 14, yl[0], yl[4])
    c.hline(32, 43, 9, yl[5])
    c.hline(32, 40, 10, yl[5])
    c.rect(32, 12, 43, 13, yl[3])
    c.hline(32, 43, 14, yl[5])  # crisp 1px front edge

    # Vertical Yellow Pump Housing Body (x=31..44, y=15..28)
    c.box(31, 15, 44, 28, yl[0], yl[3])
    c.hline(32, 43, 15, yl[1])  # under-lid shadow
    c.vline(32, 16, 27, yl[4])
    c.vline(43, 16, 27, yl[2])

    # Pressure gauge dial + red start switch + dark intake grille
    c.rect(33, 17, 35, 19, wh[6])
    c.set(34, 18, rd[3])
    c.set(37, 17, rd[4])
    c.set(37, 19, P["green"][4])
    # Coiled blue flat discharge hose & silver coupling mounted on front-right (x=38..43, y=18..25)
    c.box(38, 18, 43, 25, bl[1], bl[3])
    c.hline(39, 42, 19, bl[5])
    c.vline(39, 20, 24, bl[4])
    c.rect(40, 21, 41, 22, st[5])  # aluminum camlock nozzle
    # Dark louver vents on lower left
    for ly in (22, 24, 26):
        c.hline(33, 36, ly, kr[1])
    # Rubber base feet
    c.rect(32, 28, 34, 29, kr[1])
    c.rect(41, 28, 43, 29, kr[1])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c11-snow-salt-bin (2x2 = 32x32, Class A)
# Iconic bright-yellow Korean sidewalk winter de-icing salt storage chest
# with red label and leaning snow shovel
# ---------------------------------------------------------------------------
def make_snow_salt_bin() -> Image.Image:
    c = Canvas(32, 32)
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    cd = P["cedar"]

    # Ground shadow & small white de-icing salt granules at base
    c.rect(4, 29, 30, 30, P["asphalt"][1])
    c.rect(28, 18, 30, 30, P["asphalt"][1])
    c.set(3, 29, cw[5])
    c.set(5, 30, wh[6])

    # --- LEFT/CENTER: Iconic Korean Yellow De-Icing Salt Chest (x=2..23, y=6..28) ---
    # Class A 7px Molded Ribbed Top Lid (y=6..12) + 1px thick front rim (y=13)
    c.box(2, 6, 23, 13, yl[0], yl[4])
    c.hline(3, 22, 7, yl[5])
    # Molded structural lid ridges (3 raised ribs)
    for rx in (5, 11, 17):
        c.rect(rx, 8, rx + 2, 11, yl[5])
        c.vline(rx + 3, 8, 11, yl[3])
    c.hline(3, 22, 13, yl[5])  # 1px front lid lip

    # Vertical Chest Body (x=3..22, y=14..27, strictly vertical walls!)
    c.box(3, 14, 22, 27, yl[0], yl[3])
    c.hline(4, 21, 14, yl[1])  # 1px under-lid shadow
    c.vline(4, 15, 26, yl[4])
    c.vline(21, 15, 26, yl[2])

    # Center stainless padlock hasp (x=12..13, y=13..16)
    c.rect(12, 13, 13, 15, st[5])
    c.set(12, 16, st[2])
    c.set(13, 16, yl[1])

    # Bold Red Label Plate [제설함] (x=6..19, y=17..22)
    c.box(6, 17, 19, 22, rd[1], rd[3])
    c.hline(7, 18, 18, rd[4])
    # Crisp white pixel characters inside red label
    for px in (8, 9, 12, 13, 16, 17):
        c.set(px, 19, wh[6])
    for px in (8, 10, 12, 15, 17):
        c.set(px, 20, wh[5])

    # Red-and-white reflective safety tape band near bottom (y=25)
    for tx in range(5, 21):
        c.set(tx, 25, rd[4] if (tx // 2) % 2 == 0 else wh[6])

    # Skid feet at bottom (y=28..29)
    c.rect(4, 28, 7, 29, kr[1])
    c.rect(18, 28, 21, 29, kr[1])

    # --- RIGHT: Leaning Orange-Blade Snow Shovel (x=23..29, y=3..29) ---
    # Red D-handle grip at top (x=25..28, y=3..6)
    c.box(25, 3, 28, 6, rd[1], rd[3])
    c.hline(25, 27, 3, rd[4])
    c.rect(26, 4, 27, 5, kr[1])
    # Wooden shovel shaft (x=26..27, y=7..18)
    c.vline(26, 7, 18, cd[5])
    c.vline(27, 7, 18, cd[2])
    # Wide bright-orange ribbed snow scoop blade at bottom (x=23..29, y=19..29)
    c.box(23, 19, 29, 29, or_[0], or_[2])
    c.hline(24, 28, 19, or_[4])
    c.vline(23, 19, 27, or_[4])
    c.vline(25, 20, 27, or_[3])
    c.vline(27, 20, 27, or_[3])
    # Galvanized steel scraping wear edge at very bottom of scoop
    c.hline(24, 28, 28, st[5])
    c.hline(23, 29, 29, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c11-parcel-locker-ap (3x3 = 48x48, Class A)
# Modern orange-and-white smart community parcel locker bank with center
# touchscreen terminal and varied package doors
# ---------------------------------------------------------------------------
def make_parcel_locker_ap() -> Image.Image:
    c = Canvas(48, 48)
    or_ = P["orange"]
    cw = P["coolwhite"]
    wh = P["white"]
    ib = P["ibushi"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    gr = P["green"]
    rd = P["red"]
    yl = P["yellow"]
    cd = P["cedar"]

    # Ground shadow
    c.rect(5, 45, 46, 46, P["asphalt"][1])
    c.rect(44, 10, 46, 46, P["asphalt"][1])

    # Class A 6px Flat Rectangular Roof Canopy (x=3..44, y=4..9) + 1px front edge (y=10)
    c.box(3, 4, 44, 10, kr[1], ib[4])
    c.hline(4, 43, 5, ib[5])
    c.hline(4, 36, 6, ib[5])
    c.rect(4, 8, 43, 9, ib[3])
    c.hline(4, 43, 10, ib[6])

    # Vibrant Orange Canopy Header Fascia (y=11..13) with mini dome CCTV + downlights
    c.rect(3, 11, 44, 13, or_[3])
    c.hline(4, 42, 11, or_[4])
    c.vline(3, 11, 13, or_[0])
    c.vline(44, 11, 13, or_[0])
    # Center white dome security camera
    c.rect(23, 11, 25, 13, wh[6])
    c.set(24, 12, kr[1])
    # Warm canopy LED downlight spots & white header text dots
    for lx in (9, 16, 31, 38):
        c.set(lx, 13, yl[5])
    for tx in (11, 13, 14, 33, 35, 36):
        c.set(tx, 12, wh[6])

    # 1px Under-canopy shadow (y=14)
    c.hline(4, 43, 14, kr[1])

    # Strictly Vertical Main Locker Bank Body (x=4..43, y=15..44)
    c.box(4, 15, 43, 44, kr[1], cw[2])

    # Helper for individual smart locker door
    def door(x0: int, y0: int, x1: int, y1: int, orange_door: bool = False) -> None:
        if orange_door:
            c.rect(x0, y0, x1, y1, or_[3])
            c.hline(x0, x1 - 1, y0, or_[4])
            c.vline(x0, y0, y1 - 1, or_[4])
            c.hline(x0, x1, y1, or_[1])
            c.vline(x1, y0, y1, or_[1])
            c.set(x1 - 2, (y0 + y1) // 2, wh[5])
        else:
            c.rect(x0, y0, x1, y1, cw[4])
            c.hline(x0, x1 - 1, y0, wh[6])
            c.vline(x0, y0, y1 - 1, cw[5])
            c.hline(x0, x1, y1, cw[2])
            c.vline(x1, y0, y1, cw[2])
            # Tiny status LED & slot number tag
            c.set(x0 + 1, y0 + 1, cw[1])
            c.set(x1 - 2, (y0 + y1) // 2, st[3])

    # Column 1 (Left x=5..17): 3 small + 1 medium + 1 large white doors
    door(5, 15, 17, 19)
    door(5, 20, 17, 24)
    door(5, 25, 17, 29)
    door(5, 30, 17, 35)
    door(5, 36, 17, 42)
    c.set(15, 22, gr[5])
    c.set(15, 32, rd[4])

    # Column 2 (Center Kiosk Bay x=18..29): Signature Orange Smart Terminal + Lower Door
    c.rect(18, 15, 29, 34, or_[3])
    c.vline(18, 15, 34, or_[4])
    c.vline(29, 15, 34, or_[1])
    # Brand emblem strip at top of center bay (y=16..17)
    for px in (20, 21, 23, 25, 26, 27):
        c.set(px, 16, wh[6])
    # Recessed glowing Touchscreen Terminal (x=20..27, y=19..26)
    c.box(19, 18, 28, 27, kr[0], kr[1])
    c.rect(20, 19, 27, 25, gl[5])
    c.hline(20, 27, 19, gl[6])
    c.rect(21, 21, 23, 23, or_[4])  # UI parcel button
    c.rect(25, 21, 26, 23, wh[6])
    # Barcode/QR scanner & PIN pad (y=28..32)
    c.rect(20, 29, 23, 31, kr[0])
    c.set(21, 30, rd[5])  # red laser scan line
    c.set(22, 30, rd[4])
    c.rect(25, 29, 27, 32, st[4])
    c.set(26, 30, kr[1])
    # Center lower orange parcel locker door (y=35..42)
    door(18, 35, 29, 42, orange_door=True)

    # Column 3 (Right x=30..42): 2 small + 1 AJAR door showing parcel box + 1 large door
    door(30, 15, 42, 19)
    door(30, 20, 42, 24)
    # Ajar compartment (y=25..33): dark interior holding a kraft cardboard delivery box!
    c.rect(30, 25, 42, 33, kr[0])
    c.rect(31, 26, 38, 32, kr[1])
    # Cardboard parcel box sitting inside
    c.rect(32, 28, 37, 32, cd[4])
    c.hline(32, 37, 28, cd[5])
    c.rect(34, 29, 35, 30, wh[6])  # shipping label
    # Slightly swung-open white locker door leaf on right edge (x=38..42)
    c.rect(38, 25, 42, 33, cw[5])
    c.vline(38, 25, 33, wh[6])
    c.set(39, 29, gr[5])
    # Large bottom door
    door(30, 34, 42, 42)

    # Dark steel leveling plinth base (y=43..44)
    c.rect(4, 43, 43, 44, ib[1])
    c.hline(5, 42, 43, ib[2])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c11-apt-intercom-box (3x2 = 48x32, Class A)
# Brushed-aluminum apartment entrance numbered mailbox cluster beside
# a glowing keypad video intercom panel
# ---------------------------------------------------------------------------
def make_apt_intercom_box() -> Image.Image:
    c = Canvas(48, 32)
    st = P["steel"]
    ib = P["ibushi"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    bl = P["blue"]
    gl = P["glass"]
    gr = P["green"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground contact shadow
    c.rect(5, 29, 46, 30, P["asphalt"][1])
    c.rect(44, 9, 46, 30, P["asphalt"][1])

    # Class A 6px Flat Rectangular Architectural Stone/Steel Top Ledge (x=3..44, y=3..8) + 1px rim (y=9)
    c.box(3, 3, 44, 9, kr[1], ib[5])
    c.hline(4, 43, 4, ib[6])
    c.hline(4, 35, 5, ib[6])
    c.rect(4, 7, 43, 8, ib[4])
    c.hline(4, 43, 9, cw[5])  # 1px crisp front coping lip

    # Vertical Wall Housing Body (x=3..44, y=10..28, strictly vertical outer silhouette)
    c.box(3, 10, 44, 28, kr[1], ib[3])
    c.hline(4, 43, 10, kr[0])  # 1px under-coping shadow
    c.vline(4, 11, 27, ib[5])
    c.vline(43, 11, 27, ib[2])

    # --- LEFT: 4x3 Brushed-Aluminum Apartment Mailbox Cluster (x=5..32, y=11..25) ---
    c.box(5, 11, 32, 25, st[1], st[2])
    # 4 columns x 3 rows of brushed steel mail units
    col_xs = [(6, 11), (13, 18), (20, 25), (27, 31)]
    row_ys = [(12, 15), (17, 20), (22, 24)]
    for ri, (y0, y1) in enumerate(row_ys):
        for ci, (x0, x1) in enumerate(col_xs):
            c.rect(x0, y0, x1, y1, st[4])
            c.hline(x0, x1, y0, st[6])
            # Horizontal mail drop slit
            c.hline(x0 + 1, x1 - 1, y0 + 1, st[1])
            # Blue unit number badge & keyhole
            c.set(x0, y1, bl[3])
            c.set(x1, y1, kr[1])

    # Storytelling mail peeking out of 2 slots (white letter & yellow/red notice)
    c.rect(14, 13, 16, 14, wh[6])
    c.set(28, 18, yl[5])
    c.set(29, 18, rd[4])

    # --- RIGHT: Sleek Glowing Keypad Video Intercom Panel (x=34..42, y=11..25) ---
    c.box(34, 11, 42, 25, st[4], kr[0])
    # Top pinhole camera + white LED ring (y=12..13)
    c.set(38, 12, gl[6])
    c.set(37, 12, st[4])
    c.set(39, 12, wh[6])
    # Glowing cyan/blue video LCD screen (x=35..41, y=14..17)
    c.rect(35, 14, 41, 17, gl[4])
    c.hline(35, 41, 14, gl[6])
    c.rect(37, 15, 39, 16, cw[5])
    # Illuminated 3x3 backlit blue/white keypad matrix (y=19..22)
    for ky in (19, 21):
        for kx in (36, 38, 40):
            c.set(kx, ky, bl[5])
    for kx in (36, 38, 40):
        c.set(kx, 20, cw[5])
    # Glowing green RFID card reader bar at bottom (y=23..24)
    c.hline(36, 40, 23, gr[4])
    c.set(38, 24, gr[5])

    # Base granite plinth (y=26..28)
    c.rect(4, 26, 43, 27, ib[4])
    c.hline(4, 43, 26, ib[5])
    c.hline(3, 44, 28, kr[1])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c11-siren-pole-civic (1x4 = 16x64, Class C)
# Tall galvanized municipal emergency warning speaker pole topped with
# 4 directional horn sirens and solar panel
# ---------------------------------------------------------------------------
def make_siren_pole_civic() -> Image.Image:
    c = Canvas(16, 64)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    cn = P["concrete"]

    # Projected ground shadow at bottom-right
    c.rect(5, 61, 14, 62, P["asphalt"][1])
    c.rect(11, 58, 14, 61, P["asphalt"][1])

    # Cylindrical Galvanized Pole Shaft (x=6..9, y=12..56, 4px cylinder shading)
    for py in range(12, 57):
        c.set(6, py, st[2])
        c.set(7, py, st[5])
        c.set(8, py, st[4])
        c.set(9, py, kr[1])

    # Top Red Aviation/Emergency Warning Beacon at peak (x=7..8, y=1..3)
    c.rect(7, 1, 8, 3, rd[4])
    c.set(7, 1, wh[6])
    c.set(8, 2, rd[5])
    c.hline(6, 9, 4, st[3])

    # --- 4-Way Directional Civil-Defense Horn Speaker Cluster (y=4..15) ---
    # Back-upper horn bell (x=6..9, y=4..7)
    c.rect(6, 4, 9, 6, cw[4])
    c.hline(6, 9, 4, wh[6])
    # Left-facing flared trumpet horn (throat x=5 -> flared bell x=1..2, y=5..12)
    c.vline(5, 8, 9, st[3])          # 2px throat
    c.vline(4, 7, 10, cw[4])         # 4px mid cone
    c.vline(3, 6, 11, cw[5])         # 6px flare
    c.vline(2, 5, 12, kr[1])         # 8px dark horn mouth
    c.vline(1, 6, 11, st[1])         # outer bell rim
    c.set(3, 6, wh[6])
    c.set(2, 8, st[5])               # acoustic driver bullet
    # Right-facing flared trumpet horn (throat x=10 -> flared bell x=13..14, y=5..12)
    c.vline(10, 8, 9, st[3])         # 2px throat
    c.vline(11, 7, 10, cw[4])        # 4px mid cone
    c.vline(12, 6, 11, cw[3])        # 6px flare
    c.vline(13, 5, 12, kr[1])        # 8px dark horn mouth
    c.vline(14, 6, 11, kr[0])        # outer bell rim
    c.set(12, 6, cw[5])
    c.set(13, 8, st[4])              # acoustic driver bullet
    # Front-facing horn bell (x=5..10, y=10..15) — clear 3/4 elliptical acoustic mouth
    c.box(5, 10, 10, 15, st[1], kr[1])
    c.hline(6, 9, 10, wh[6])
    c.rect(7, 12, 8, 13, st[5])      # central acoustic phase plug

    # Mounting collar under horns
    c.hline(5, 10, 16, st[2])

    # --- Angled Photovoltaic Solar Panel (x=2..13, y=18..25) ---
    # Class C slim 1px aluminum frame enclosing deep blue solar cells
    c.box(2, 18, 13, 25, st[2], nv[1])
    c.hline(2, 12, 18, st[6])
    c.vline(2, 18, 24, st[5])
    # Blue solar cells + silver busbar grid + diagonal sky glint
    c.rect(3, 19, 12, 24, bl[2])
    c.vline(6, 19, 24, bl[4])
    c.vline(9, 19, 24, bl[4])
    c.hline(3, 12, 21, st[5])
    c.set(4, 19, bl[5])
    c.set(5, 20, bl[5])
    c.set(11, 23, nv[1])
    # Bracket collar
    c.hline(6, 9, 26, kr[1])

    # --- Municipal Control & Battery Enclosure Mid-Pole (x=4..11, y=33..43) ---
    # 3px 3/4 top weather hood (y=33..35)
    c.box(4, 33, 11, 35, st[2], cw[5])
    c.hline(5, 10, 34, wh[6])
    # Front box door (y=36..43)
    c.box(4, 36, 11, 43, st[1], cw[3])
    c.vline(5, 36, 42, cw[5])
    # Green/yellow civil-defense emblem sticker & green power LED
    c.rect(6, 38, 8, 40, yl[4])
    c.set(7, 39, gr[3])
    c.set(9, 37, gr[5])

    # Yellow-and-dark high-visibility reflective bands on lower pole (y=47..53)
    for hy in range(47, 54):
        if hy % 2 == 1:
            c.set(6, hy, yl[3])
            c.set(7, hy, yl[5])
            c.set(8, hy, yl[4])
            c.set(9, hy, yl[1])
        else:
            c.set(6, hy, kr[1])
            c.set(7, hy, kr[2])
            c.set(8, hy, kr[1])
            c.set(9, hy, kr[0])

    # Bolted Steel Flange + 3/4 Concrete Pedestal Base (x=3..12, y=56..61)
    c.rect(5, 55, 10, 56, st[3])
    c.set(5, 56, kr[1])
    c.set(10, 56, kr[1])
    # Concrete base block (3px 3/4 top y=57..59 + 2px front y=60..61)
    c.box(3, 57, 12, 61, kr[1], cn[3])
    c.rect(4, 58, 11, 59, cn[5])
    c.set(4, 58, st[2])
    c.set(11, 58, st[2])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c11-defib-kiosk-pub (1x3 = 16x48, Class A)
# Freestanding bright green-and-white public emergency AED station with
# red panic-call button and blue roof strobe
# ---------------------------------------------------------------------------
def make_defib_kiosk_pub() -> Image.Image:
    c = Canvas(16, 48)
    gr = P["green"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    bl = P["blue"]
    yl = P["yellow"]
    st = P["steel"]
    gl = P["glass"]
    bl = P["blue"]
    kr = P["kuro"]

    # Ground shadow
    c.rect(4, 45, 14, 46, P["asphalt"][1])
    c.rect(13, 11, 14, 46, P["asphalt"][1])

    # Blue Roof Strobe Lamp at top center (x=6..9, y=1..4)
    c.rect(6, 2, 9, 4, bl[3])
    c.hline(7, 8, 1, bl[4])
    c.set(7, 2, wh[6])
    c.set(8, 3, bl[5])
    c.hline(6, 9, 5, st[4])

    # Class A 5px Flat Rectangular Roof Deck (x=2..13, y=5..9) + 1px front lip (y=10)
    c.box(2, 5, 13, 10, gr[0], gr[4])
    c.hline(3, 12, 6, gr[5])
    c.rect(3, 8, 12, 9, gr[3])
    c.hline(3, 12, 10, gr[5])  # crisp 1px front roof edge

    # Strictly Vertical Freestanding Kiosk Body (x=2..13, y=11..44)
    c.vline(2, 11, 44, gr[0])
    c.vline(13, 11, 44, kr[1])
    c.hline(3, 12, 11, gr[0])  # 1px under-eave shadow

    # Bright Green AED Header Sign (y=12..17) with crisp symmetrical 5x4 white heart + lightning icon
    c.rect(3, 12, 12, 17, gr[3])
    c.vline(3, 12, 17, gr[4])
    c.vline(12, 12, 17, gr[2])
    # Crisp 5px wide white heart emblem (x=5..9, y=13..16)
    c.set(6, 13, wh[6])
    c.set(8, 13, wh[6])
    c.hline(5, 9, 14, wh[6])
    c.hline(6, 8, 15, wh[6])
    c.set(7, 16, wh[6])
    c.set(7, 14, rd[4])  # red pulse spark inside heart

    # White Kiosk Middle Body (y=18..38)
    c.rect(3, 18, 12, 38, cw[4])
    c.vline(3, 18, 38, wh[6])
    c.vline(12, 18, 38, cw[2])

    # Clear Glass AED Compartment (x=4..11, y=19..29)
    c.box(4, 19, 11, 29, st[2], gl[1])
    # Bright Orange-Red Portable AED Unit inside window (x=5..10, y=22..27)
    c.hline(6, 9, 21, kr[2])  # carry handle
    c.rect(5, 22, 10, 27, or_[4])
    c.hline(5, 10, 22, or_[5])
    c.rect(7, 24, 8, 25, wh[6])  # white cross/heart pad icon
    c.set(6, 23, gr[5])  # ready green status LED
    # Diagonal glass reflection
    c.set(5, 21, gl[6])
    c.set(6, 20, gl[6])
    c.set(10, 27, gl[4])

    # Red Emergency Panic-Call Intercom Sub-panel (x=4..11, y=31..37)
    c.box(4, 31, 11, 37, cw[2], cw[5])
    # Yellow hazard ring + glowing red SOS push button (x=6..9, y=32..35)
    c.rect(6, 32, 9, 35, yl[4])
    c.rect(7, 33, 8, 34, rd[4])
    c.set(7, 33, rd[5])
    # Speaker pinhole grille dots
    c.set(5, 36, st[2])
    c.set(7, 36, st[2])
    c.set(9, 36, st[2])

    # Green Lower Base Skirt & Bolted Steel Plinth (y=39..44)
    c.rect(3, 39, 12, 42, gr[3])
    c.hline(3, 11, 39, gr[4])
    c.vline(12, 39, 42, gr[1])
    c.rect(2, 43, 13, 44, st[2])
    c.hline(3, 12, 43, st[4])
    c.hline(2, 13, 44, kr[1])

    return c.img


SPRITES = [
    ("mo2k-c11-guard-booth-sm", "3x3 Class A", make_guard_booth_sm),
    ("mo2k-c11-cctv-bms-console", "4x3 Class B", make_cctv_bms_console),
    ("mo2k-c11-parking-boom-gate", "4x2 Class C", make_parking_boom_gate),
    ("mo2k-c11-emergency-shelter", "2x3 Class A", make_emergency_shelter),
    ("mo2k-c11-sandbag-flood-st", "3x2 Class A", make_sandbag_flood_st),
    ("mo2k-c11-snow-salt-bin", "2x2 Class A", make_snow_salt_bin),
    ("mo2k-c11-parcel-locker-ap", "3x3 Class A", make_parcel_locker_ap),
    ("mo2k-c11-apt-intercom-box", "3x2 Class A", make_apt_intercom_box),
    ("mo2k-c11-siren-pole-civic", "1x4 Class C", make_siren_pole_civic),
    ("mo2k-c11-defib-kiosk-pub", "1x3 Class A", make_defib_kiosk_pub),
]


def verify_image(name: str, img: Image.Image) -> None:
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r,g,b)} at ({x},{y})"


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 310
    pad = 20
    header_h = 48
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (32, 30, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c11_b09 (Guard / BMS / Civil Defense / Parcel / AED) - 4x QA Contact Sheet (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        # Card background (checkerboard neutral mid-tone to inspect silhouette + shadow)
        draw.rectangle([cx + 6, cy + 6, cx + cell_w - 6, cy + cell_h - 6], fill=(58, 56, 72, 255), outline=(100, 104, 116, 255))
        stage_x0, stage_y0 = cx + 16, cy + 16
        stage_x1, stage_y1 = cx + cell_w - 16, cy + cell_h - 54
        for ty in range(stage_y0, stage_y1, 16):
            for tx in range(stage_x0, stage_x1, 16):
                c_bg = (76, 74, 90, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (67, 65, 81, 255)
                draw.rectangle([tx, ty, min(tx + 15, stage_x1), min(ty + 15, stage_y1)], fill=c_bg)

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        ox = (stage_x0 + stage_x1 - up.width) // 2
        oy = (stage_y0 + stage_y1 - up.height) // 2
        sheet.alpha_composite(up, (ox, oy))

        # 1x thumbnail in top-right corner of card
        sheet.alpha_composite(img, (stage_x1 - img.width - 6, stage_y0 + 6))

        label1 = f"{idx + 1}. {sid}"
        label2 = f"{img.width}x{img.height}px ({meta})"
        draw.text((cx + 16, stage_y1 + 8), label1, fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 16, stage_y1 + 24), label2, fill=(164, 172, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, fn in SPRITES:
        img = fn()
        verify_image(sid, img)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, meta, img))
        print(f"Wrote {out_path.name} ({img.width}x{img.height}, {meta})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
