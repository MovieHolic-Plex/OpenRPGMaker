#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 — Batch c12_b05
(공항 체크인·수하물·탑승구·보안검색 10종).

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Alpha: binary {0, 255} only, zero #000000 pixels.
Perspective: Strict 3/4 top-down orthographic (Form-Class A/B/C physical depth).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0) / 2.0 + 0.35)
        ry = max(0.5, (y1 - y0) / 2.0 + 0.35)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[x, y] = c

    def rounded_rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int], r: int = 1) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = 0
                if x < x0 + r:
                    dx = (x0 + r) - x
                elif x > x1 - r:
                    dx = x - (x1 - r)
                dy = 0
                if y < y0 + r:
                    dy = (y0 + r) - y
                elif y > y1 - r:
                    dy = y - (y1 - r)
                if dx + dy <= r:
                    self.set(x, y, c)

    def glyph_3x5(self, x: int, y: int, ch: str, c: tuple[int, int, int, int]) -> int:
        font = {
            "0": ["111", "101", "101", "101", "111"],
            "1": ["010", "110", "010", "010", "111"],
            "2": ["111", "001", "111", "100", "111"],
            "3": ["111", "001", "011", "001", "111"],
            "4": ["101", "101", "111", "001", "001"],
            "5": ["111", "100", "111", "001", "111"],
            "6": ["111", "100", "111", "101", "111"],
            "7": ["111", "001", "010", "010", "010"],
            "8": ["111", "101", "111", "101", "111"],
            "9": ["111", "101", "111", "001", "111"],
            "A": ["010", "101", "111", "101", "101"],
            "B": ["110", "101", "110", "101", "110"],
            "C": ["111", "100", "100", "100", "111"],
            "D": ["110", "101", "101", "101", "110"],
            "E": ["111", "100", "110", "100", "111"],
            "F": ["111", "100", "110", "100", "100"],
            "G": ["111", "100", "101", "101", "111"],
            "H": ["101", "101", "111", "101", "101"],
            "I": ["111", "010", "010", "010", "111"],
            "K": ["101", "101", "110", "101", "101"],
            "L": ["100", "100", "100", "100", "111"],
            "P": ["111", "101", "111", "100", "100"],
            "R": ["110", "101", "110", "101", "101"],
            "S": ["111", "100", "111", "001", "111"],
            "T": ["111", "010", "010", "010", "010"],
        }
        pat = font.get(ch.upper())
        if not pat:
            return 0
        for ry, row in enumerate(pat):
            for rx, bit in enumerate(row):
                if bit == "1":
                    self.set(x + rx, y + ry, c)
        return len(pat[0])

    def text_3x5(self, x: int, y: int, s: str, c: tuple[int, int, int, int], gap: int = 1) -> None:
        cx = x
        for ch in s:
            if ch == " ":
                cx += 2
            else:
                w = self.glyph_3x5(cx, y, ch, c)
                cx += w + gap

    def save(self, path: Path) -> None:
        self.im.save(path, format="PNG")


def draw_shadow_bar(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    cv.rounded_rect(x0, y0, x1, y1, P["kuro"][1], r=1)
    cv.hline(x0 + 1, x1 - 1, y0, P["kuro"][0])


def draw_up_arrow(cv: Canvas, cx: int, cy: int, hi: tuple[int, int, int, int], lo: tuple[int, int, int, int]) -> None:
    """Crisp 3x3 upward lane entry arrow (^ + stem)."""
    cv.set(cx, cy - 1, hi)
    cv.hline(cx - 1, cx + 1, cy, hi)
    cv.set(cx, cy + 1, lo)


# ---------------------------------------------------------------------------
# 1. mo2k-c12-airport-checkin (64x48, Form-Class B)
# Sleek white-and-sky-blue airport airline check-in counter with baggage
# weighing belt, hardshell suitcase, and flight screen
# ---------------------------------------------------------------------------
def gen_airport_checkin() -> Canvas:
    cv = Canvas(64, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    yl = P["yellow"]
    gn = P["green"]
    rd = P["red"]
    mp = P["maple"]
    asph = P["asphalt"]

    # Ground shadow (shifted bottom-right)
    draw_shadow_bar(cv, 4, 43, 61, 45)

    # --- Back Airline Flight Screen Totem (Form-Class B: 1-2px slim top bezel) ---
    cv.rect(10, 14, 12, 20, st[3])
    cv.vline(10, 14, 20, st[5])
    cv.rect(28, 14, 30, 20, st[3])
    cv.vline(28, 14, 20, st[5])

    # Slim overhead screen cabinet (x=5..35, y=2..14)
    cv.rounded_rect(5, 2, 35, 14, kr[1], r=1)
    cv.hline(6, 34, 2, st[5])       # 1px slim metallic top edge
    cv.hline(6, 34, 3, bl[4])       # 1px sky-blue top trim
    cv.rect(6, 4, 34, 13, nv[0])    # dark LED panel
    # Sky-blue airline banner left block + airplane icon
    cv.rect(7, 5, 14, 12, bl[3])
    cv.hline(7, 14, 5, bl[4])
    cv.hline(8, 13, 8, wh[6])
    cv.vline(11, 6, 10, wh[6])
    cv.set(9, 7, wh[6])
    cv.set(9, 9, wh[6])
    # Flight info text pixels on dark screen
    cv.hline(16, 22, 5, yl[5])      # Flight code KE 901
    cv.hline(24, 28, 5, wh[6])
    cv.hline(16, 26, 8, gl[6])      # Destination
    cv.rect(16, 10, 25, 11, gn[4])  # Green CHECK-IN OPEN pill
    cv.hline(17, 24, 10, gn[5])
    cv.rect(29, 8, 33, 11, bl[2])   # Economy/Prestige badge
    cv.hline(30, 32, 9, yl[4])

    # --- Check-in Counter Desk (Left half x=3..37, y=18..43) ---
    cv.rounded_rect(3, 18, 37, 43, cw[0], r=1)
    # 3/4 Top Plane (7px deep: y=18..24) — distinct upward-facing bright coolwhite + crisp white front lip!
    cv.hline(4, 36, 18, cw[3])      # Back edge border
    cv.rect(4, 19, 36, 23, cw[5])   # Bright upward-facing top surface
    cv.rect(26, 19, 36, 23, cw[4])  # Subtle right top falloff
    cv.vline(4, 19, 23, wh[6])
    cv.hline(4, 36, 24, wh[6])      # 1px gleaming front counter lip
    cv.hline(4, 36, 25, cw[1])      # 1px under-lip eave shadow

    # Agent items on counter top:
    # 1) Slim LCD agent monitor facing agent (Form-Class B: 1px slim top edge)
    cv.rect(14, 13, 24, 19, kr[1])
    cv.hline(15, 23, 13, st[5])     # 1px slim top edge
    cv.rect(15, 14, 23, 18, kr[3])
    cv.hline(17, 21, 16, bl[4])
    cv.rect(18, 18, 20, 21, st[4])
    cv.hline(17, 21, 21, st[2])
    # 2) Passport & boarding pass reader + papers
    cv.rect(27, 20, 33, 22, kr[2])
    cv.hline(28, 32, 21, P["teal"][5])
    cv.rect(7, 20, 11, 22, wh[6])
    cv.hline(7, 9, 20, bl[4])
    cv.rect(6, 21, 8, 23, nv[2])

    # Front Vertical Facade (y=26..43) — shaded one step deeper than top plane for crisp 3/4 separation!
    cv.rect(4, 26, 36, 30, bl[3])
    cv.hline(4, 36, 26, bl[4])
    cv.vline(4, 26, 30, bl[5])
    cv.vline(36, 26, 30, bl[2])
    # Crisp white wing emblem in center of blue band
    cv.hline(16, 23, 28, wh[6])
    cv.hline(18, 25, 27, wh[6])
    cv.hline(15, 20, 29, gl[6])

    # Lower crisp architectural white front panels (cw[4] left, cw[3] right)
    cv.rect(4, 31, 36, 40, cw[3])
    cv.rect(4, 31, 19, 40, cw[4])   # Left-lit panel (darker than cw[5] top!)
    cv.vline(20, 31, 40, cw[2])     # Architectural seam
    cv.hline(4, 19, 31, cw[5])
    cv.hline(4, 36, 40, cw[1])
    # Recessed brushed-steel kickplate (y=41..43)
    cv.rect(4, 41, 36, 42, st[2])
    cv.hline(5, 20, 41, st[3])
    cv.hline(4, 36, 43, st[0])

    # --- Baggage Weighing Scale & Conveyor Belt (Right half x=38..60, y=26..43) ---
    # Digital weight readout pole at back-right (x=54..56, y=15..26)
    cv.rect(54, 15, 56, 26, st[3])
    cv.vline(54, 15, 26, st[5])
    # Slim digital weight display head (x=49..60, y=7..15, Form-Class B: 1px slim top bezel)
    cv.rounded_rect(49, 7, 60, 15, kr[1], r=1)
    cv.hline(50, 59, 7, st[5])
    cv.rect(50, 8, 59, 14, kr[0])
    # Crisp 3x5 '23' kg glowing green digits!
    cv.text_3x5(51, 9, "23", gn[5], gap=1)

    # Scale platform & belt housing (x=38..60, y=26..43)
    cv.rect(38, 26, 60, 43, st[1])
    # 3/4 Top Plane of conveyor bed (10px deep: y=26..35)
    cv.hline(38, 60, 26, st[5])
    cv.hline(38, 60, 27, st[3])
    cv.rect(39, 28, 59, 34, asph[1])
    for rx in range(40, 59, 3):
        cv.vline(rx, 28, 34, asph[2])
        cv.set(rx, 28, asph[3])
    cv.hline(38, 60, 35, st[6])
    # Front vertical base of scale (y=36..43)
    cv.rect(39, 36, 59, 41, st[3])
    cv.rect(39, 36, 48, 41, st[4])
    for sx in range(39, 59):
        c_s = yl[4] if ((sx // 2) % 2 == 0) else kr[1]
        cv.set(sx, 37, c_s)
        cv.set(sx, 38, yl[3] if ((sx + 1) // 2) % 2 == 0 else kr[1])
    cv.rect(39, 42, 59, 43, st[0])

    # --- Upright Crimson Hardshell Rolling Suitcase on Scale Belt (x=40..51, y=9..33) ---
    cv.vline(44, 9, 13, st[4])
    cv.vline(48, 9, 13, st[2])
    cv.hline(44, 48, 9, kr[2])
    cv.hline(44, 47, 8, kr[3])
    cv.rect(41, 32, 52, 33, asph[0])
    cv.rect(41, 31, 42, 32, kr[1])
    cv.rect(49, 31, 50, 32, kr[1])
    # Suitcase body (x=40..51, y=13..30) — bright 4px 3/4 top cap vs shaded front shell!
    cv.rounded_rect(40, 13, 51, 30, mp[1], r=1)
    cv.rect(41, 13, 50, 16, rd[4])
    cv.hline(41, 49, 13, rd[5])
    cv.hline(41, 50, 15, rd[3])      # Zipper seam across top
    cv.hline(41, 50, 16, rd[5])      # Crisp 1px front top ridge!
    # Front molded polycarbonate shell (y=17..29)
    cv.rect(41, 17, 50, 29, rd[2])
    cv.rect(41, 17, 45, 29, rd[3])
    for ry in (19, 22, 25, 28):
        cv.hline(41, 45, ry, rd[4])
        cv.hline(46, 50, ry, mp[3])
    # White & sky-blue airline barcode bag-tag hanging from top handle
    cv.rect(47, 15, 49, 20, wh[6])
    cv.hline(47, 49, 17, bl[4])
    cv.set(48, 19, kr[2])

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c12-airport-self-ksk (48x48, Form-Class B)
# Pair of streamlined navy-and-white airport self-check-in & bag-tag printing
# kiosks with glowing boarding-pass screens
# ---------------------------------------------------------------------------
def gen_airport_self_ksk() -> Canvas:
    cv = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    gn = P["green"]
    yl = P["yellow"]
    orng = P["orange"]
    tl = P["teal"]

    for idx, x0 in enumerate((4, 26)):
        x1 = x0 + 17
        draw_shadow_bar(cv, x0, 43, x1 + 1, 45)

        # Base stainless footplate (y=41..43)
        cv.rect(x0, 41, x1, 43, st[1])
        cv.rect(x0 + 1, 41, x1 - 1, 42, st[4])
        cv.hline(x0 + 1, x0 + 9, 41, st[5])

        # --- Upper Slim Display Head (Form-Class B: 1-2px slim top cap, y=4..22) ---
        led_hi = gl[6] if idx == 0 else gn[5]
        led_lo = gl[4] if idx == 0 else gn[3]
        cv.rect(x0 + 2, 4, x1 - 2, 5, led_lo)
        cv.hline(x0 + 3, x1 - 3, 4, led_hi)

        cv.rounded_rect(x0 + 1, 6, x1 - 1, 22, nv[0], r=1)
        cv.hline(x0 + 2, x1 - 2, 6, st[5])   # 1px slim top bezel
        cv.vline(x0 + 1, 7, 21, nv[2])
        cv.vline(x0 + 2, 7, 21, nv[1])
        cv.vline(x1 - 1, 7, 21, nv[0])

        # Glowing boarding-pass UI screen (x0+3..x1-3, y=8..20)
        cv.rect(x0 + 3, 8, x1 - 3, 20, cw[5])
        cv.rect(x0 + 3, 8, x1 - 3, 10, bl[3])
        cv.hline(x0 + 4, x0 + 8, 9, wh[6])
        cv.set(x1 - 4, 9, yl[5])
        if idx == 0:
            cv.rect(x0 + 4, 12, x0 + 9, 17, gl[5])
            cv.hline(x0 + 5, x0 + 8, 14, wh[6])
            cv.vline(x0 + 7, 13, 15, wh[6])
            cv.hline(x0 + 11, x1 - 4, 12, nv[2])
            cv.hline(x0 + 11, x1 - 4, 14, bl[4])
            cv.rect(x0 + 9, 18, x1 - 4, 19, orng[4])
        else:
            cv.rect(x0 + 4, 12, x1 - 4, 16, wh[6])
            cv.rect(x0 + 5, 13, x0 + 7, 15, nv[1])
            cv.set(x0 + 6, 14, wh[6])
            cv.hline(x0 + 9, x1 - 5, 13, bl[3])
            cv.hline(x0 + 9, x1 - 5, 15, gn[4])
            cv.rect(x0 + 5, 18, x1 - 5, 19, gn[4])

        # --- Lower Protruding Printer/Scanner Shelf & Pedestal (y=22..41) ---
        # 5px deep 3/4 horizontal service deck top (y=22..26) + 1px white front lip (y=27)
        cv.rect(x0, 22, x1, 41, nv[0])
        cv.rect(x0 + 1, 22, x1 - 1, 26, cw[5])
        cv.hline(x0 + 1, x1 - 1, 22, cw[2])
        cv.hline(x0 + 1, x1 - 1, 27, wh[6])     # Bright 1px front shelf lip
        cv.hline(x0 + 1, x1 - 1, 28, cw[1])     # Eave shadow under shelf

        # NFC pad on left + Passport optical glass scanner bed on right
        cv.rect(x0 + 2, 23, x0 + 6, 25, bl[2])
        cv.hline(x0 + 3, x0 + 5, 24, gl[5])
        cv.rect(x0 + 9, 23, x1 - 2, 26, kr[1])
        cv.rect(x0 + 10, 24, x1 - 3, 25, tl[5])
        cv.set(x0 + 8, 24, P["red"][4])

        # Upper white printer vertical fascia (y=29..34) — cw[3..4] shaded deeper than cw[5] shelf top!
        cv.rect(x0 + 1, 29, x1 - 1, 34, cw[3])
        cv.rect(x0 + 1, 29, x0 + 8, 34, cw[4])
        # Boarding pass dispenser slot (left) + sticking-out ticket
        cv.hline(x0 + 2, x0 + 7, 30, kr[1])
        cv.rect(x0 + 3, 31, x0 + 6, 33, wh[6])
        cv.hline(x0 + 3, x0 + 6, 31, bl[4])
        # Bag-tag ribbon printer slot (right) + long hanging luggage tag strip!
        cv.hline(x0 + 9, x1 - 2, 30, kr[1])
        tag_len = 37 if idx == 1 else 35
        cv.rect(x0 + 11, 31, x0 + 14, tag_len, wh[6])
        cv.hline(x0 + 11, x0 + 14, 32, yl[4])
        cv.set(x0 + 12, 34, kr[1])
        cv.set(x0 + 13, 34, kr[2])
        if idx == 1:
            cv.hline(x0 + 11, x0 + 14, 36, gn[4])

        # Lower streamlined navy pedestal skirt (y=35..40)
        cv.rect(x0 + 1, 35, x1 - 1, 40, nv[2])
        cv.rect(x0 + 1, 35, x0 + 8, 40, nv[3])
        cv.hline(x0 + 1, x1 - 1, 35, bl[4])
        cv.rect(x0 + 7, 37, x0 + 10, 39, nv[4])

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c12-airport-fids-brd (64x48, Form-Class B)
# High-tech dark airport flight information display wall glowing crisp
# yellow/cyan flight codes, gates, and 'BOARDING'
# ---------------------------------------------------------------------------
def gen_airport_fids_brd() -> Canvas:
    cv = Canvas(64, 48)
    st = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    yl = P["yellow"]
    gn = P["green"]
    orng = P["orange"]
    rd = P["red"]
    cw = P["coolwhite"]
    wh = P["white"]

    draw_shadow_bar(cv, 3, 44, 61, 46)

    # --- Lower Architectural Plinth Base (Form-Class B: 5px 3/4 ledge y=36..40 + front y=41..44) ---
    cv.rounded_rect(3, 36, 60, 44, kr[0], r=1)
    cv.rect(4, 36, 59, 39, st[4])
    cv.rect(4, 36, 34, 39, st[5])
    cv.hline(4, 59, 40, st[6])      # 1px front edge highlight
    cv.rect(4, 41, 59, 43, kr[2])
    cv.rect(4, 41, 30, 43, kr[3])
    cv.hline(6, 57, 41, gl[4])      # Recessed cyan ambient LED strip
    for sx in (18, 32, 46):
        cv.vline(sx, 42, 43, kr[1])

    # --- Slim High-Tech Display Monolith Wall (x=4..59, y=3..36, Form-Class B: 2px slim top cap) ---
    cv.rect(4, 3, 59, 36, kr[1])
    cv.hline(5, 58, 3, st[6])
    cv.hline(5, 58, 4, st[4])
    cv.vline(4, 4, 36, st[4])
    cv.vline(5, 5, 36, st[5])
    cv.vline(58, 5, 36, st[3])
    cv.vline(59, 4, 36, st[1])

    # Top 'FLIGHTS' Blue Header Bar (x=6..57, y=5..11)
    cv.rect(6, 5, 57, 11, bl[1])
    cv.hline(6, 57, 5, bl[3])
    # Yellow takeoff airplane icon on left (x=8..13, y=7..10)
    cv.hline(8, 13, 8, yl[5])
    cv.hline(10, 12, 7, yl[5])
    cv.set(11, 6, yl[5])
    cv.set(9, 9, yl[4])
    # Real legible 3x5 pixel lettering: "FLIGHTS" (x=16..42, y=6..10)
    cv.text_3x5(16, 6, "FLIGHTS", wh[6], gap=1)
    # Digital Clock pill on right (x=46..56, y=6..10)
    cv.rect(46, 6, 56, 10, kr[0])
    cv.hline(47, 48, 7, gl[6])
    cv.hline(47, 48, 9, gl[5])
    cv.set(50, 7, yl[5])
    cv.set(50, 9, yl[5])
    cv.hline(52, 55, 7, gl[6])
    cv.hline(53, 55, 9, gl[5])

    # Main FIDS Matrix Screen (x=6..57, y=12..35)
    cv.rect(6, 12, 57, 35, nv[0])
    # Column header micro-bar (y=12..13)
    cv.rect(6, 12, 57, 13, kr[2])
    for cx0, cx1 in ((7, 12), (15, 23), (26, 37), (40, 44), (47, 56)):
        cv.hline(cx0, cx1, 12, gl[4])

    flights = [
        (15, bl[4], True, "boarding"),
        (19, rd[4], False, "ontime"),
        (23, P["teal"][4], True, "boarding"),
        (27, yl[4], False, "final"),
        (31, bl[5], False, "ontime"),
        (34, gn[4], False, "ontime"),
    ]
    for idx, (ry, badge_c, gate_hi, status) in enumerate(flights):
        row_h = 1 if ry == 34 else 2
        if idx % 2 == 1:
            cv.rect(6, ry - 1, 57, min(35, ry + row_h), kr[1])
        # Col 1: Time
        cv.rect(7, ry, 8, min(35, ry + 1), cw[5])
        cv.set(9, ry, cw[3])
        cv.rect(10, ry, 12, min(35, ry + 1), cw[5])
        # Col 2: Airline color square + Yellow flight code
        cv.rect(15, ry, 16, min(35, ry + 1), badge_c)
        cv.hline(18, 20, ry, yl[5])
        if ry + 1 <= 35:
            cv.hline(18, 23, ry + 1, yl[4])
        cv.set(22, ry, yl[5])
        # Col 3: Cyan destination
        dest_len = 9 if idx % 2 == 0 else 7
        cv.hline(26, 26 + dest_len, ry, gl[6])
        if ry + 1 <= 35:
            cv.hline(26, 26 + dest_len - 2, ry + 1, gl[5])
            cv.set(32, ry + 1, nv[0])
        cv.set(28, ry, nv[0])
        # Col 4: Bold yellow Gate code
        gc = yl[5] if gate_hi else yl[4]
        cv.rect(40, ry, 41, min(35, ry + 1), gc)
        cv.rect(43, ry, 44, min(35, ry + 1), gc)
        # Col 5: Status pill
        if status == "boarding":
            cv.rect(47, ry, 56, min(35, ry + 1), gn[3])
            cv.hline(48, 55, ry, gn[5])
            cv.set(50, ry, gn[2])
        elif status == "final":
            cv.rect(47, ry, 55, min(35, ry + 1), orng[3])
            cv.hline(48, 54, ry, orng[5])
        else:
            cv.hline(47, 54, ry, gl[5])
            if ry + 1 <= 35:
                cv.hline(47, 52, ry + 1, gl[4])

    # Ultra-thin multi-panel LCD wall bezel seams
    cv.vline(24, 12, 35, kr[0])
    cv.vline(38, 12, 35, kr[0])
    cv.hline(5, 58, 36, kr[0])

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c12-airport-security (64x32, Form-Class B)
# Airport security screening conveyor belt with grey plastic tray bins,
# X-ray scanner tunnel, and color scan monitor
# ---------------------------------------------------------------------------
def gen_airport_security() -> Canvas:
    cv = Canvas(64, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    kr = P["kuro"]
    asph = P["asphalt"]
    pv = P["pavement"]
    bl = P["blue"]
    gl = P["glass"]
    gn = P["green"]
    rd = P["red"]
    yl = P["yellow"]
    orng = P["orange"]
    tl = P["teal"]

    draw_shadow_bar(cv, 3, 28, 61, 30)

    # --- Operator Color X-Ray Scan Monitor behind right exit belt (Form-Class B: 1px slim bezel) ---
    cv.rect(51, 11, 53, 16, st[3])
    cv.vline(51, 11, 16, st[5])
    cv.rounded_rect(46, 2, 59, 11, kr[1], r=1)
    cv.hline(47, 58, 2, st[5])       # 1px slim top bezel
    cv.rect(47, 3, 58, 10, kr[0])
    # False-color TSA X-ray suitcase silhouette (orange organic outline + cyan laptop + green bottle)
    cv.frame(49, 4, 56, 9, orng[4])
    cv.set(52, 3, orng[3])
    cv.set(53, 3, orng[3])
    cv.rect(50, 5, 52, 8, bl[4])
    cv.set(51, 6, gl[6])
    cv.rect(54, 5, 55, 8, gn[4])
    cv.set(54, 6, yl[5])

    # --- Conveyor Belt Table (Left entry x=2..22, Right exit x=44..61, y=15..28) ---
    for lx in (4, 17, 47, 57):
        cv.rect(lx, 24, lx + 2, 28, st[2])
        cv.vline(lx, 24, 28, st[4])
        cv.hline(lx, lx + 2, 28, kr[1])

    for bx0, bx1 in ((2, 22), (44, 61)):
        cv.rect(bx0, 15, bx1, 24, st[1])
        cv.hline(bx0, bx1, 15, st[5])
        cv.rect(bx0 + 1, 16, bx1 - 1, 20, asph[1])
        for rx in range(bx0 + 1, bx1 - 1, 2):
            cv.vline(rx, 16, 20, st[3] if (rx % 4 == 1) else asph[2])
        cv.hline(bx0, bx1, 21, st[6])
        cv.rect(bx0, 22, bx1, 23, st[4])
        cv.hline(bx0, bx1, 24, st[1])

    # --- Grey Plastic Tray Bins on Conveyor (3/4 view) ---
    cv.rect(4, 13, 14, 20, pv[2])
    cv.frame(4, 13, 14, 18, pv[5])
    cv.hline(4, 14, 19, pv[3])
    cv.rect(5, 14, 13, 17, pv[3])
    cv.rect(6, 14, 10, 17, bl[4])
    cv.hline(6, 9, 14, gl[6])
    cv.rect(11, 15, 12, 17, P["cedar"][3])

    cv.rect(16, 14, 22, 19, pv[4])
    cv.rect(17, 15, 22, 18, pv[2])
    cv.rect(18, 15, 21, 17, rd[3])

    cv.rect(48, 13, 58, 20, pv[2])
    cv.frame(48, 13, 58, 18, pv[5])
    cv.hline(48, 58, 19, pv[3])
    cv.rect(49, 14, 57, 17, pv[3])
    cv.rect(50, 13, 55, 17, tl[3])
    cv.hline(51, 54, 13, tl[4])
    cv.set(53, 15, yl[4])

    # --- Central X-Ray Scanner Tunnel Housing (x=21..44, y=4..29) ---
    cv.rect(24, 1, 25, 2, rd[4])
    cv.rect(24, 3, 25, 4, gn[5])

    cv.rounded_rect(21, 5, 44, 29, cw[0], r=1)
    # 3/4 Top Plane of X-ray tunnel (7px deep: y=5..11) — bright upward surface + gleaming white lip!
    cv.rect(22, 5, 43, 10, cw[5])
    cv.hline(22, 43, 5, cw[3])
    cv.vline(22, 6, 10, wh[6])
    cv.frame(27, 6, 38, 9, cw[3])
    cv.rect(30, 7, 33, 8, yl[4])
    cv.hline(22, 43, 11, wh[6])      # Crisp 1px front top ridge!
    cv.hline(22, 43, 12, bl[3])      # Sky-blue brand trim band
    cv.hline(22, 34, 12, bl[4])

    # Lead-rubber dark curtain strips on left/right mouths (x=21..23 & x=42..44, y=13..21)
    for mx in (21, 22, 23):
        cv.vline(mx, 13, 21, kr[0] if mx != 22 else kr[2])
    for mx in (42, 43, 44):
        cv.vline(mx, 13, 21, kr[0] if mx != 43 else kr[2])

    # Front Cabinet Facade (x=24..41, y=13..26) — shaded cw[3..4] deeper than cw[5] top!
    cv.rect(24, 13, 41, 26, cw[3])
    cv.rect(24, 13, 33, 26, cw[4])
    cv.vline(33, 13, 26, cw[2])
    # Red E-stop button + green LED + yellow X-ray warning label
    cv.rect(26, 15, 27, 16, yl[4])
    cv.set(26, 15, rd[4])
    cv.set(29, 15, gn[4])
    cv.rect(36, 15, 39, 17, yl[4])
    cv.set(37, 16, kr[1])
    for ly in (21, 23, 25):
        cv.hline(26, 31, ly, st[2])
        cv.hline(35, 39, ly, st[2])
    cv.rect(22, 27, 43, 28, kr[2])
    cv.hline(22, 43, 29, kr[0])

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c12-airport-bodyscan (32x48, Form-Class C)
# Futuristic circular blue-and-glass millimeter-wave airport full-body
# security scanner portal with floor footprints
# ---------------------------------------------------------------------------
def gen_airport_bodyscan() -> Canvas:
    cv = Canvas(32, 48)
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    gn = P["green"]

    cv.ellipse_fill(3, 37, 29, 46, kr[1])

    # --- Circular Floor Platform Disc (x=3..28, y=35..45) ---
    cv.ellipse_fill(3, 36, 28, 45, st[2])
    cv.ellipse_fill(3, 35, 28, 43, bl[3])
    cv.ellipse_fill(4, 36, 27, 42, kr[1])
    cv.ellipse_fill(5, 36, 26, 41, nv[0])
    # Two distinct yellow shoe footprints (forefoot + 1px arch gap + heel!)
    # Left shoe print (x=11..13, y=37..41)
    cv.rect(11, 37, 13, 39, yl[5])
    cv.hline(11, 13, 39, yl[4])
    cv.rect(11, 41, 12, 41, yl[4])
    # Right shoe print (x=18..20, y=37..41)
    cv.rect(18, 37, 20, 39, yl[5])
    cv.hline(18, 20, 39, yl[4])
    cv.rect(19, 41, 20, 41, yl[4])
    # Center cyan scan alignment cross-ticks
    cv.set(15, 36, gl[5])
    cv.set(16, 41, gl[5])

    # --- Left & Right Curved Scanner Columns & Tempered Glass Portals ---
    # Left curved antenna column (x=4..10, y=9..40)
    cv.rect(4, 9, 10, 40, bl[1])
    cv.rect(4, 9, 6, 39, cw[4])
    cv.vline(4, 9, 39, cw[2])
    cv.vline(5, 9, 39, wh[6])
    cv.rect(7, 10, 9, 38, bl[3])
    cv.vline(8, 12, 36, gl[5])
    for sy in range(14, 36, 4):
        cv.set(8, sy, gl[6])
    # Left curved tempered glass shield edge (x=10..11, y=11..37)
    cv.vline(10, 11, 37, gl[3])
    cv.vline(11, 12, 36, gl[2])
    for gy in (14, 15, 22, 23, 30, 31):
        cv.set(10, gy, gl[6])
        cv.set(11, gy + 1, gl[5])

    # Right curved antenna column (x=21..27, y=9..40)
    cv.rect(21, 9, 27, 40, bl[1])
    cv.rect(22, 10, 24, 38, bl[2])
    cv.vline(23, 12, 36, gl[4])
    for sy in range(14, 36, 4):
        cv.set(23, sy, gl[6])
    cv.rect(25, 9, 27, 39, cw[3])
    cv.vline(25, 9, 39, cw[4])
    cv.vline(27, 9, 39, cw[0])
    # Right curved tempered glass shield edge (x=20..21, y=11..37)
    cv.vline(21, 11, 37, gl[3])
    cv.vline(20, 12, 36, gl[2])
    for gy in (16, 17, 24, 25, 32, 33):
        cv.set(21, gy, gl[6])
        cv.set(20, gy + 1, gl[5])

    # Rear inner upper ring shadow
    cv.rect(11, 12, 20, 13, nv[1])

    # --- Top Circular/Elliptical Canopy Ring (x=3..28, y=3..12, 8px 3/4 ellipse top!) ---
    cv.ellipse_fill(3, 5, 28, 12, bl[1])
    cv.ellipse_fill(3, 4, 28, 11, bl[3])
    cv.ellipse_fill(3, 3, 28, 9, cw[4])
    cv.ellipse_fill(4, 3, 24, 8, cw[5])
    cv.hline(9, 20, 3, wh[6])
    cv.ellipse_fill(8, 4, 23, 8, st[2])
    cv.ellipse_fill(9, 5, 22, 7, nv[1])
    cv.hline(12, 19, 6, gl[5])
    # Central glowing green 'CLEAR' status display on front canopy rim
    cv.rect(12, 10, 19, 11, kr[0])
    cv.hline(13, 18, 10, gn[5])
    cv.hline(14, 17, 11, gn[4])

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c12-passport-egate (48x32, Form-Class C)
# Sleek brushed-steel biometric airport e-passport immigration gate with
# glowing passport scanner, camera post, and glass doors
# ---------------------------------------------------------------------------
def gen_passport_egate() -> Canvas:
    cv = Canvas(48, 32)
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    tl = P["teal"]
    gn = P["green"]
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]

    draw_shadow_bar(cv, 4, 28, 17, 30)
    draw_shadow_bar(cv, 30, 28, 44, 30)
    cv.rect(17, 27, 30, 28, P["pavement"][1])

    # --- Tempered-Glass Swing Barrier Doors in Center Lane (x=17..30, y=13..26) ---
    for gx0, gx1 in ((17, 22), (25, 30)):
        cv.rect(gx0, 14, gx1, 26, gl[3])
        cv.hline(gx0, gx1, 13, tl[5])
        cv.hline(gx0, gx1, 26, gl[2])
        cv.set(gx0 + 1, 16, gl[6])
        cv.set(gx0 + 2, 15, gl[6])
        cv.set(gx0 + 2, 21, gl[5])
        cv.set(gx0 + 3, 20, gl[6])
        cv.set(gx0 + 4, 19, gl[5])
    cv.rect(16, 16, 17, 17, st[5])
    cv.rect(16, 23, 17, 24, st[4])
    cv.rect(30, 16, 31, 17, st[5])
    cv.rect(30, 23, 31, 24, st[4])

    # --- Left & Right Brushed-Steel Barrier Pedestals (x=4..16 and x=31..43, y=11..29) ---
    for idx, x0 in enumerate((4, 31)):
        x1 = x0 + 12
        cv.rounded_rect(x0, 11, x1, 29, st[0], r=1)
        # 6px deep 3/4 Top Plane (y=11..16)
        cv.rect(x0 + 1, 11, x1 - 1, 16, st[5])
        cv.hline(x0 + 2, x1 - 2, 11, st[6])
        cv.rect(x0 + 2, 12, x1 - 2, 15, kr[1])
        cv.hline(x0 + 1, x1 - 1, 16, st[6])

        if idx == 1:
            # Right Pedestal: Glowing Biometric E-Passport & Fingerprint Scanner Bed!
            cv.rect(x0 + 3, 12, x1 - 3, 15, tl[4])
            cv.hline(x0 + 4, x1 - 4, 12, gl[6])
            cv.rect(x0 + 4, 13, x0 + 6, 15, wh[6])  # Open passport booklet on glass
            cv.set(x0 + 5, 14, bl[4])
        else:
            cv.hline(x0 + 4, x1 - 4, 14, bl[4])

        # Front Vertical Brushed-Steel Cabinet Body (y=17..28)
        cv.rect(x0 + 1, 17, x1 - 1, 27, st[4])
        cv.rect(x0 + 1, 17, x0 + 6, 27, st[5])
        cv.rect(x1 - 3, 17, x1 - 1, 27, st[3])
        cv.hline(x0 + 1, x1 - 1, 17, st[2])
        # Front dark LED indicator window with upward walk-in arrow (↑)
        cv.rect(x0 + 3, 19, x1 - 3, 24, kr[0])
        cx = (x0 + x1) // 2
        cv.set(cx, 20, gn[5])
        cv.hline(cx - 1, cx + 1, 21, gn[5])
        cv.set(cx - 2, 22, gn[3])
        cv.set(cx, 22, gn[5])
        cv.set(cx + 2, 22, gn[3])
        cv.set(cx, 23, gn[4])
        cv.rect(x0 + 1, 28, x1 - 1, 28, kr[2])

    # --- Tall Biometric Face-Recognition Camera Post on Right Pedestal (x=34..40, y=1..11) ---
    cv.rect(36, 9, 38, 12, st[3])
    cv.vline(36, 9, 12, st[6])
    # Sleek vertical biometric camera & mini-display totem (Form-Class B/C: 1px slim top bezel)
    cv.rounded_rect(34, 1, 40, 9, st[2], r=1)
    cv.hline(35, 39, 1, st[6])       # 1px slim brushed chrome cap
    cv.rect(35, 2, 39, 8, kr[0])     # Glossy black biometric sensor face
    # Single optical camera lens with cyan ring at top (y=2..4)
    cv.rect(36, 2, 38, 4, bl[3])
    cv.set(37, 3, wh[6])             # Lens specular dot
    # Lower mini biometric portrait feedback screen + green verified indicator (y=5..8)
    cv.rect(36, 5, 38, 7, gl[5])
    cv.set(37, 6, cw[5])
    cv.hline(35, 39, 8, gn[5])       # Glowing green face-match bar

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c12-boarding-gate-d (64x48, Form-Class B)
# Modern airport departure boarding gate podium topped with bold illuminated
# 'GATE 14' display and boarding scanner
# ---------------------------------------------------------------------------
def gen_boarding_gate_d() -> Canvas:
    cv = Canvas(64, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    yl = P["yellow"]
    gn = P["green"]
    tl = P["teal"]

    draw_shadow_bar(cv, 5, 43, 42, 45)
    draw_shadow_bar(cv, 45, 43, 59, 45)

    # --- Overhead Illuminated 'GATE 14' Sign Totem (x=6..40, y=2..21, Form-Class B: 1-2px slim top cap) ---
    cv.rect(10, 17, 12, 22, st[3])
    cv.vline(10, 17, 22, st[5])
    cv.rect(34, 17, 36, 22, st[3])
    cv.vline(34, 17, 22, st[5])

    cv.rounded_rect(6, 2, 40, 17, kr[1], r=1)
    cv.hline(7, 39, 2, st[6])        # 1px slim brushed aluminum top edge
    cv.hline(7, 39, 3, bl[4])        # 1px sky-blue accent line
    cv.rect(7, 4, 39, 16, nv[0])

    # Left 'GATE 14' block (x=8..23, y=5..15)
    cv.rect(8, 5, 23, 15, nv[1])
    # Mini sky-blue 'GATE' 4-letter micro-band (y=5..6)
    for lx in (9, 13, 17, 20):
        cv.rect(lx, 5, lx + 1, 6, bl[5])
    # Bold illuminated yellow '14' numerals (7px tall: y=8..14!)
    cv.vline(12, 8, 14, yl[5])
    cv.vline(11, 8, 14, yl[4])
    cv.set(10, 9, yl[4])
    cv.hline(10, 13, 14, yl[5])
    cv.vline(16, 8, 11, yl[5])
    cv.vline(17, 8, 11, yl[4])
    cv.hline(16, 21, 11, yl[5])
    cv.vline(19, 8, 14, yl[5])
    cv.vline(20, 8, 14, yl[4])

    # Right Flight & Boarding Display Sub-screen (x=25..38, y=5..15)
    cv.rect(25, 5, 38, 15, kr[0])
    cv.hline(26, 30, 6, yl[5])
    cv.hline(32, 36, 6, wh[6])
    cv.hline(26, 35, 9, gl[6])
    cv.hline(26, 32, 10, gl[4])
    cv.rect(26, 12, 37, 14, gn[3])
    cv.hline(27, 36, 13, gn[5])

    # --- Main Departure Gate Podium Counter (x=5..41, y=20..43) ---
    cv.rounded_rect(5, 20, 41, 43, cw[0], r=1)
    # 7px deep 3/4 Top Plane (y=20..26) — bright upward surface + gleaming white lip!
    cv.hline(6, 40, 20, cw[3])
    cv.rect(6, 21, 40, 25, cw[5])
    cv.vline(6, 21, 25, wh[6])
    cv.rect(30, 21, 40, 25, cw[4])
    cv.hline(6, 40, 26, wh[6])       # Crisp 1px front lip
    cv.hline(6, 40, 27, bl[4])       # Sky-blue accent reveal strip

    # Twin slim agent monitors facing inward (x=11..19 and x=22..30, y=16..22)
    for mx0 in (11, 22):
        cv.rect(mx0, 16, mx0 + 8, 21, kr[1])
        cv.hline(mx0 + 1, mx0 + 7, 16, st[5])
        cv.rect(mx0 + 1, 17, mx0 + 7, 20, kr[3])
        cv.rect(mx0 + 3, 21, mx0 + 5, 23, st[4])
    # Gooseneck PA announcement microphone (x=35..37, y=16..23)
    cv.rect(35, 22, 37, 23, kr[2])
    cv.vline(36, 18, 21, kr[2])
    cv.set(35, 17, kr[1])
    cv.rect(34, 16, 35, 17, st[4])
    cv.rect(7, 22, 9, 24, wh[6])
    cv.set(7, 22, bl[4])

    # Front Vertical Facade of Podium (y=28..43) — shaded cw[3..4] deeper than cw[5] top!
    cv.rect(6, 28, 40, 40, cw[3])
    cv.rect(6, 28, 22, 40, cw[4])
    # Central Navy & Sky-Blue Airline Emblem Panel (x=16..30, y=29..39)
    cv.rect(16, 29, 30, 39, nv[2])
    cv.vline(16, 29, 39, bl[5])
    cv.vline(30, 29, 39, bl[4])
    cv.hline(20, 26, 34, wh[6])
    cv.hline(21, 27, 33, gl[6])
    cv.hline(19, 24, 35, bl[5])
    cv.hline(6, 40, 40, cw[1])
    cv.rect(6, 41, 40, 42, st[2])
    cv.hline(7, 22, 41, st[3])
    cv.hline(6, 40, 43, st[0])

    # --- Passenger Boarding-Pass QR Scanner Pedestal (Right side x=45..58, y=22..43) ---
    cv.rounded_rect(45, 22, 58, 43, nv[0], r=1)
    # 6px deep 3/4 Top Plane (y=22..27)
    cv.rect(46, 22, 57, 26, st[5])
    cv.hline(46, 57, 22, st[6])
    cv.rect(48, 23, 55, 25, kr[1])
    cv.rect(49, 23, 54, 25, tl[5])
    cv.hline(50, 53, 24, gl[6])
    cv.set(51, 23, P["red"][4])      # Optical QR laser dot
    cv.hline(46, 57, 27, st[6])
    # Front body (cw[3..4] upper + navy column + glowing green ↑ arrow badge)
    cv.rect(46, 28, 57, 33, cw[4])
    cv.rect(52, 28, 57, 33, cw[3])
    cv.hline(48, 55, 29, kr[1])
    cv.rect(46, 34, 57, 40, nv[2])
    cv.rect(46, 34, 51, 40, nv[3])
    cv.hline(46, 57, 34, bl[4])
    cv.rect(49, 36, 54, 39, kr[0])
    draw_up_arrow(cv, 51, 37, gn[5], gn[4])
    cv.rect(46, 41, 57, 42, st[3])
    cv.hline(46, 51, 41, st[5])

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c12-baggage-carousel (80x48, Form-Class A)
# Sloped dark-rubber airport baggage claim carousel conveyor carrying
# colorful suitcases, backpack, and golf bag
# ---------------------------------------------------------------------------
def gen_baggage_carousel() -> Canvas:
    cv = Canvas(80, 48)
    st = P["steel"]
    kr = P["kuro"]
    asph = P["asphalt"]
    yl = P["yellow"]
    rd = P["red"]
    mp = P["maple"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gn = P["green"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    cd = P["cedar"]

    cv.rounded_rect(4, 43, 77, 46, kr[0], r=4)

    # --- Main Carousel Stadium Body (x=3..76, y=9..44, strictly vertical left/right outer edges!) ---
    cv.rounded_rect(3, 9, 76, 44, st[0], r=4)
    cv.rounded_rect(4, 9, 75, 35, st[4], r=3)
    cv.hline(7, 72, 9, st[6])

    # Continuous dark-rubber sloped slat conveyor loop (x=5..74, y=11..33)
    cv.rounded_rect(5, 11, 74, 33, asph[1], r=3)
    for sx in range(7, 73, 4):
        cv.vline(sx, 11, 18, asph[2])
        cv.vline(sx + 1, 12, 17, asph[3])
        cv.vline(sx, 25, 33, asph[2])
        cv.vline(sx + 1, 26, 32, asph[3])
    for sy in range(14, 31, 3):
        cv.hline(6, 15, sy, asph[2])
        cv.hline(64, 73, sy, asph[2])
        cv.hline(7, 13, sy + 1, asph[3])

    # Central Raised Brushed-Steel Island Spine (x=16..63, y=18..24)
    cv.rounded_rect(16, 18, 63, 24, st[1], r=2)
    cv.rounded_rect(17, 18, 62, 23, st[4], r=1)
    cv.hline(18, 61, 18, st[6])
    cv.hline(18, 61, 23, st[5])
    for ix in range(22, 60, 8):
        cv.vline(ix, 19, 22, st[3])

    # Central Baggage-Chute Dispenser Hood (x=33..46, y=5..22, Form-Class A: 5px 3/4 top!)
    cv.rounded_rect(33, 5, 46, 22, st[1], r=1)
    cv.rect(34, 5, 45, 9, st[5])
    cv.hline(34, 45, 5, st[6])
    cv.hline(34, 45, 10, st[6])
    # Clean balanced '03' LED header strip + green beacon dot (y=11..13)
    cv.rect(34, 11, 45, 13, kr[0])
    cv.set(35, 12, gn[5])
    cv.rect(38, 11, 39, 13, yl[5])
    cv.rect(41, 11, 42, 13, yl[5])
    cv.set(44, 12, gn[5])
    # Even dark lead/rubber strip chute mouth (y=14..21)
    cv.rect(35, 14, 44, 21, kr[0])
    for cx in (36, 38, 41, 43):
        cv.vline(cx, 14, 21, kr[2])

    # Bright 2px Front Stainless Bumper Rail Lip (y=34..35)
    cv.hline(6, 73, 34, st[6])
    cv.hline(5, 74, 35, st[5])

    # Front Vertical Stainless Skirt & Rubber Kick-Bumper (y=36..44)
    cv.hline(5, 74, 36, st[1])
    for sx in range(5, 75):
        cv.set(sx, 37, yl[4] if ((sx // 3) % 2 == 0) else kr[1])
    cv.rect(5, 38, 74, 41, st[3])
    cv.rect(5, 38, 42, 41, st[4])
    cv.hline(6, 50, 38, st[5])
    for px in (18, 32, 47, 61):
        cv.vline(px, 38, 41, st[2])
    cv.rect(5, 42, 74, 43, kr[2])
    cv.hline(6, 73, 44, kr[0])

    # --- 5 Colorful Pieces of Luggage Riding on the Carousel ---
    # 1) Crimson Red Hardshell Suitcase (back-left x=16..26, y=7..17)
    cv.rect(17, 16, 27, 17, asph[0])
    cv.rounded_rect(16, 7, 26, 16, mp[1], r=1)
    cv.rect(17, 7, 25, 11, rd[4])
    cv.hline(17, 24, 7, rd[5])
    cv.hline(19, 23, 9, rd[5])
    cv.hline(17, 25, 12, rd[5])
    cv.rect(17, 13, 25, 15, rd[3])
    cv.hline(17, 25, 14, kr[1])
    cv.rect(26, 10, 27, 12, kr[2])
    cv.rect(20, 8, 21, 9, wh[6])

    # 2) Sky-Blue Cabin Suitcase (back-right x=53..63, y=8..17)
    cv.rect(54, 16, 64, 17, asph[0])
    cv.rounded_rect(53, 8, 63, 16, bl[1], r=1)
    cv.rect(54, 8, 62, 12, bl[4])
    cv.hline(54, 61, 8, bl[5])
    cv.hline(55, 61, 10, bl[5])
    cv.rect(54, 13, 62, 15, bl[3])
    cv.hline(54, 62, 14, nv[1])
    cv.rect(51, 11, 52, 13, wh[6])

    # 3) Bright Yellow Hardshell Suitcase (front-left x=10..23, y=22..33)
    cv.rect(11, 32, 24, 33, asph[0])
    cv.rounded_rect(10, 22, 23, 32, yl[1], r=1)
    cv.rect(11, 22, 22, 27, yl[4])
    cv.hline(11, 21, 22, yl[5])
    cv.hline(12, 21, 24, yl[5])
    cv.hline(12, 21, 26, yl[5])
    cv.rect(11, 28, 22, 31, yl[3])
    cv.hline(11, 22, 29, kr[1])
    cv.rect(15, 29, 18, 30, kr[2])
    cv.rect(23, 25, 25, 27, st[4])
    cv.rect(13, 23, 14, 24, gl[6])
    cv.rect(19, 25, 21, 26, wh[6])

    # 4) Teal Hiking Backpack (front-center x=33..43, y=21..33)
    cv.rect(34, 32, 44, 33, asph[0])
    cv.hline(37, 39, 21, cd[3])       # Top grab loop
    cv.rounded_rect(33, 22, 43, 32, tl[0], r=1)
    cv.rect(34, 22, 42, 27, tl[4])
    cv.hline(35, 41, 22, tl[5])
    cv.rect(34, 28, 42, 31, tl[2])
    cv.rect(35, 28, 41, 30, tl[3])
    cv.rect(32, 26, 33, 30, tl[2])    # Side mesh bottle pocket
    cv.rect(43, 26, 44, 30, tl[1])
    cv.vline(36, 24, 30, cd[4])
    cv.vline(40, 24, 30, cd[4])
    cv.set(36, 27, yl[5])
    cv.set(40, 27, yl[5])

    # 5) Long Navy & White Golf Club Bag (front-right x=49..69, y=22..32)
    cv.rect(50, 31, 70, 33, asph[0])
    cv.rounded_rect(49, 23, 64, 31, nv[0], r=1)
    cv.rect(50, 23, 63, 27, nv[3])
    cv.hline(51, 62, 24, nv[4])
    cv.rect(50, 28, 63, 30, nv[2])
    for gx in (53, 54, 59, 60):
        cv.vline(gx, 23, 30, cw[5])
        cv.set(gx, 24, wh[6])
    # Open padded collar on right with gleaming silver driver & iron club heads peeking out!
    cv.rounded_rect(64, 23, 66, 30, kr[1], r=1)
    cv.hline(66, 68, 24, st[5])       # Club shaft 1 + silver driver head
    cv.rect(68, 23, 69, 25, st[6])
    cv.hline(66, 67, 27, st[4])       # Iron club head 2
    cv.rect(67, 27, 68, 28, st[6])
    cv.hline(55, 58, 22, rd[4])       # Red padded carry handle / bag tag

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c12-luggage-trolley (32x32, Form-Class C)
# Gleaming chrome airport luggage push-cart stacked with navy, crimson,
# and yellow hardshell rolling suitcases
# ---------------------------------------------------------------------------
def gen_luggage_trolley() -> Canvas:
    cv = Canvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    wh = P["white"]
    gl = P["glass"]

    draw_shadow_bar(cv, 3, 28, 28, 30)

    # --- Depth-Offset Swivel Caster Wheels ---
    cv.rect(9, 25, 11, 27, kr[2])     # Back caster (higher/darker)
    cv.set(10, 25, st[3])
    cv.rect(6, 25, 7, 26, st[5])      # Front-left chrome fork + wheel
    cv.rect(5, 27, 7, 29, kr[1])
    cv.set(6, 28, st[5])
    cv.rect(22, 25, 23, 26, st[5])    # Front-right chrome fork + wheel
    cv.rect(21, 27, 23, 29, kr[1])
    cv.set(22, 28, st[5])

    # --- Gleaming Chrome Tubular Cart Chassis & Front Luggage Stop Arch (x=3..26, y=19..25) ---
    # Front upright chrome luggage-retaining nose loop (x=4..5, y=19..24)
    cv.vline(4, 19, 24, st[6])
    cv.set(5, 19, st[5])
    cv.rect(3, 23, 4, 25, kr[1])      # Rubber front bumper cap
    cv.set(3, 23, kr[3])
    # 3/4 horizontal chrome grate tray & lower support strut
    cv.hline(5, 25, 22, st[4])
    cv.hline(5, 25, 24, st[6])        # Gleaming lower chrome frame tube
    cv.hline(5, 25, 25, st[3])
    for gx in range(7, 23, 3):
        cv.set(gx, 23, st[4])

    # --- Upright Chrome Push-Handle Mast & Wire Basket (Right x=21..28, y=4..24) ---
    cv.vline(23, 5, 22, st[3])        # Rear handle upright (depth-offset)
    cv.vline(25, 5, 24, st[6])        # Front gleaming chrome handle mast
    cv.vline(26, 5, 24, st[3])
    # Curved push-grip & blue airport 'CART' brake bar at top
    cv.rect(23, 4, 27, 6, bl[3])
    cv.hline(23, 26, 4, bl[5])
    cv.rect(27, 5, 28, 8, kr[2])
    # Chrome wire handbag basket on upper mast (x=21..24, y=9..13)
    cv.frame(21, 9, 24, 13, st[4])
    cv.hline(21, 24, 9, st[6])

    # --- 3 Stacked Hardshell Suitcases ---
    # 1) Bottom Large Navy Hardshell Suitcase (x=5..22, y=16..23)
    cv.rounded_rect(5, 16, 22, 23, nv[0], r=1)
    cv.rect(6, 16, 21, 18, nv[4])     # 3px 3/4 top face
    cv.hline(6, 20, 16, nv[5])
    cv.rect(6, 19, 21, 22, nv[2])     # Front shell
    cv.rect(6, 19, 14, 22, nv[3])
    cv.hline(6, 21, 20, kr[1])
    cv.rect(12, 20, 15, 21, kr[2])
    cv.set(6, 19, st[5])
    cv.set(21, 19, st[4])
    cv.rect(18, 20, 19, 22, wh[6])

    # 2) Middle Medium Crimson Hardshell Suitcase (x=6..20, y=10..15)
    cv.rounded_rect(6, 10, 20, 15, mp[1], r=1)
    cv.rect(7, 10, 19, 11, rd[4])
    cv.hline(7, 18, 10, rd[5])
    cv.rect(7, 12, 19, 14, rd[3])
    cv.hline(7, 15, 12, rd[4])
    cv.hline(7, 19, 13, mp[2])
    cv.rect(12, 13, 14, 14, kr[1])
    cv.set(9, 12, gl[6])

    # 3) Top Compact Yellow Cabin Case (x=8..18, y=5..9)
    cv.rounded_rect(8, 5, 18, 9, yl[1], r=1)
    cv.rect(9, 5, 17, 6, yl[5])
    cv.rect(9, 7, 17, 8, yl[4])
    cv.hline(9, 17, 8, yl[3])
    cv.hline(12, 14, 4, kr[2])
    cv.set(15, 7, bl[4])

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c12-airport-seating4 (64x32, Form-Class A)
# Sleek charcoal-leather and chrome airport gate beam seating row with
# integrated USB charging side table
# ---------------------------------------------------------------------------
def gen_airport_seating4() -> Canvas:
    cv = Canvas(64, 32)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gn = P["green"]
    cd = P["cedar"]

    draw_shadow_bar(cv, 3, 28, 61, 30)

    # --- Cast-Chrome T-Legs with 3/4 Back-to-Front Foot Depth (x=8, 29, 53) ---
    for lx in (8, 29, 53):
        cv.rect(lx - 1, 26, lx + 3, 27, st[2])
        cv.rect(lx, 24, lx + 2, 28, st[4])
        cv.vline(lx, 24, 28, st[6])
        cv.rect(lx - 1, 28, lx + 3, 29, st[5])
        cv.hline(lx - 1, lx + 1, 28, st[6])
        cv.hline(lx - 1, lx + 3, 29, st[2])

    # --- Heavy Horizontal Tandem Support Steel Beam (x=4..60, y=24..25) ---
    cv.rect(4, 24, 60, 25, st[2])
    cv.hline(4, 60, 24, st[4])

    # --- 4 Ergonomic Charcoal-Leather Seats (x=4..13, 15..24, 26..35, 37..46 — 10px wide each) ---
    seat_xs = [4, 15, 26, 37]
    for sx in seat_xs:
        sx1 = sx + 9

        # Backrest (y=4..15)
        cv.rounded_rect(sx, 4, sx1, 15, kr[0], r=1)
        cv.hline(sx + 1, sx1 - 1, 4, st[6])      # Chrome headrest bar
        cv.rect(sx + 1, 5, sx1 - 1, 6, kr[5])    # 3/4 backrest top cushion thickness
        cv.rect(sx + 1, 7, sx1 - 1, 14, kr[3])
        cv.rect(sx + 1, 7, sx + 4, 14, kr[4])    # Left-lit leather sheen
        cv.hline(sx + 2, sx1 - 2, 11, kr[2])     # Stitch crease
        cv.hline(sx + 1, sx1 - 1, 15, kr[1])

        # Seat Cushion (y=16..23) — 5px 3/4 horizontal top plane (y=16..20) + 1px front lip (y=21) + 2px front apron (y=22..23)
        cv.rect(sx, 16, sx1, 23, kr[0])
        cv.rect(sx + 1, 16, sx1 - 1, 20, kr[4])
        cv.rect(sx + 1, 16, sx + 5, 19, kr[5])
        cv.hline(sx + 2, sx1 - 2, 18, kr[3])
        cv.hline(sx + 1, sx1 - 1, 21, kr[6])     # Crisp 1px front seat ridge!
        cv.rect(sx + 1, 22, sx1 - 1, 23, kr[2])
        cv.hline(sx + 1, sx1 - 1, 23, kr[1])

    # Sculpted Chrome Armrest Dividers (x=3, 14, 25, 36, 47, y=13..23)
    for ax in (3, 14, 25, 36, 47):
        cv.vline(ax, 13, 23, st[5])
        cv.set(ax, 13, st[6])
        cv.set(ax, 14, st[6])
        cv.set(ax, 23, st[2])

    # --- Integrated Brushed-Steel & Laminate USB Charging Side Table (x=48..60, y=15..23, 13px wide!) ---
    # Strict Form-Class A: 6px deep 3/4 rectangular table top (y=15..20) + 1px bright lip (y=21) + 2px front edge (y=22..23)
    cv.rounded_rect(48, 15, 60, 23, st[1], r=1)
    cv.rect(49, 15, 59, 20, cw[4])
    cv.rect(49, 15, 54, 20, cw[5])
    cv.hline(49, 59, 15, st[5])
    cv.hline(49, 59, 21, wh[6])      # Crisp 1px front table edge
    cv.rect(49, 22, 59, 23, st[3])   # 2px brushed steel front skirt

    # Recessed dark USB-C / AC charging module on left of table (x=50..54, y=16..19)
    cv.rect(50, 16, 54, 19, kr[1])
    cv.set(51, 17, gn[5])            # Green power indicator
    cv.set(53, 17, gl[6])            # Glowing cyan USB-C port 1
    cv.set(53, 18, gl[5])            # Glowing cyan USB-C port 2
    # Takeaway airport coffee cup with tan kraft sleeve on right of table (x=56..58, y=14..19)
    cv.rect(56, 15, 58, 19, wh[6])
    cv.hline(56, 58, 14, cw[5])      # White sip lid
    cv.hline(56, 58, 17, cd[4])      # Tan coffee sleeve
    cv.set(58, 18, cw[3])

    return cv


# ---------------------------------------------------------------------------
# Batch Orchestration & 4x Labeled QA Contact Sheet
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c12-airport-checkin", "4x3 (64x48) Class B", "Airport Check-In & Scale", gen_airport_checkin),
    ("mo2k-c12-airport-self-ksk", "3x3 (48x48) Class B", "Twin Self Check-In Kiosks", gen_airport_self_ksk),
    ("mo2k-c12-airport-fids-brd", "4x3 (64x48) Class B", "FIDS Departures Wall", gen_airport_fids_brd),
    ("mo2k-c12-airport-security", "4x2 (64x32) Class B", "X-Ray Security Line", gen_airport_security),
    ("mo2k-c12-airport-bodyscan", "2x3 (32x48) Class C", "Circular Body Scanner", gen_airport_bodyscan),
    ("mo2k-c12-passport-egate", "3x2 (48x32) Class C", "Biometric E-Passport Gate", gen_passport_egate),
    ("mo2k-c12-boarding-gate-d", "4x3 (64x48) Class B", "Boarding Gate 14 Podium", gen_boarding_gate_d),
    ("mo2k-c12-baggage-carousel", "5x3 (80x48) Class A", "Baggage Claim Carousel", gen_baggage_carousel),
    ("mo2k-c12-luggage-trolley", "2x2 (32x32) Class C", "Chrome Luggage Trolley", gen_luggage_trolley),
    ("mo2k-c12-airport-seating4", "4x2 (64x32) Class A", "4-Seat Gate Beam + USB", gen_airport_seating4),
]


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    cell_w = 380
    cell_h = 260
    pad = 20
    header_h = 48
    sheet_w = pad * 2 + cols * cell_w + (cols - 1) * 16
    sheet_h = header_h + pad * 2 + rows * cell_h + (rows - 1) * 16

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 30, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c12_b05 (Airport Check-in, Security, Gate & Baggage 10) [4x QA]",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, meta, title, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * (cell_w + 16)
        cy = header_h + pad + row * (cell_h + 16)

        draw.rounded_rectangle([cx, cy, cx + cell_w, cy + cell_h], radius=8, fill=(42, 44, 62, 255), outline=(84, 90, 114, 255))
        draw.text((cx + 12, cy + 8), f"{idx + 1}. {item_id}", fill=(248, 236, 160, 255), font=font)
        draw.text((cx + 12, cy + 24), f"{title}  |  {meta}", fill=(184, 200, 208, 255), font=font)

        up_w, up_h = im.width * scale, im.height * scale
        bx = cx + (cell_w - up_w) // 2
        by = cy + 50 + (cell_h - 60 - up_h) // 2

        for ty in range(0, up_h, 16 * scale):
            for tx in range(0, up_w, 16 * scale):
                even = ((tx // (16 * scale)) + (ty // (16 * scale))) % 2 == 0
                bg = (118, 112, 132, 255) if even else (106, 100, 120, 255)
                draw.rectangle(
                    [bx + tx, by + ty, min(bx + up_w, bx + tx + 16 * scale) - 1, min(by + up_h, by + ty + 16 * scale) - 1],
                    fill=bg,
                )

        up = im.resize((up_w, up_h), resample=Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (bx, by))
        draw.rectangle([bx - 1, by - 1, bx + up_w, by + up_h], outline=(196, 224, 228, 255))

    sheet.save(PREVIEW_PATH, format="PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = {rgb[:3] for cols in P.values() for rgb in cols}
    rendered: list[tuple[str, str, str, Image.Image]] = []

    for item_id, meta, title, fn in ITEMS:
        cv = fn()
        for y in range(cv.h):
            for x in range(cv.w):
                r, g, b, a = cv.px[x, y]
                assert a in (0, 255), f"{item_id}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at ({x},{y})"
                    assert (r, g, b) in allowed, f"{item_id}: off-palette {(r,g,b)} at ({x},{y})"
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        rendered.append((item_id, meta, title, cv.im))
        print(f"Wrote {out_path.name} ({cv.w}x{cv.h})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
