#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c12_b03 — KTX·기차역 대합실·승차권·플랫폼 10종

Locked Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0px)
Perspective: Form-Class A/B/C physical-depth 3/4 top-down orthographic (no isometric side walls, no trapezoids).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
        rounded: bool = False,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        if rounded:
            self.hline(x0 + 1, x1 - 1, y0, outline)
            self.hline(x0 + 1, x1 - 1, y1, outline)
            self.vline(x0, y0 + 1, y1 - 1, outline)
            self.vline(x1, y0 + 1, y1 - 1, outline)
        else:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def shadow_bar(self, x0: int, y0: int, x1: int, y1: int, dark: tuple[int, int, int, int], soft: tuple[int, int, int, int] | None = None) -> None:
        """Opaque ground shadow placed only on currently transparent pixels."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    is_edge = (x == x0 or x == x1 or y == y1)
                    self.px[x, y] = (soft if (soft and is_edge) else dark)

    def mini_text(self, x: int, y: int, text: str, col: tuple[int, int, int, int], shadow: tuple[int, int, int, int] | None = None) -> int:
        """Crisp 3x5 pixel bitmap font for station signage."""
        glyphs = {
            "A": ["010", "101", "111", "101", "101"],
            "B": ["110", "101", "110", "101", "110"],
            "C": ["011", "100", "100", "100", "011"],
            "D": ["110", "101", "101", "101", "110"],
            "E": ["111", "100", "110", "100", "111"],
            "F": ["111", "100", "110", "100", "100"],
            "G": ["011", "100", "101", "101", "011"],
            "H": ["101", "101", "111", "101", "101"],
            "I": ["111", "010", "010", "010", "111"],
            "K": ["101", "101", "110", "101", "101"],
            "L": ["100", "100", "100", "100", "111"],
            "M": ["101", "111", "111", "101", "101"],
            "N": ["101", "111", "111", "111", "101"],
            "O": ["111", "101", "101", "101", "111"],
            "P": ["110", "101", "110", "100", "100"],
            "Q": ["010", "101", "101", "011", "001"],
            "R": ["110", "101", "110", "101", "101"],
            "S": ["011", "100", "010", "001", "110"],
            "T": ["111", "010", "010", "010", "010"],
            "U": ["101", "101", "101", "101", "111"],
            "W": ["101", "101", "111", "111", "101"],
            "X": ["101", "101", "010", "101", "101"],
            "0": ["111", "101", "101", "101", "111"],
            "1": ["010", "110", "010", "010", "111"],
            "2": ["111", "001", "111", "100", "111"],
            "3": ["111", "001", "011", "001", "111"],
            "4": ["101", "101", "111", "001", "001"],
            "5": ["111", "100", "111", "001", "111"],
            "6": ["111", "100", "111", "101", "111"],
            "7": ["111", "001", "001", "010", "010"],
            "8": ["111", "101", "111", "101", "111"],
            "9": ["111", "101", "111", "001", "111"],
            ":": ["0", "1", "0", "1", "0"],
            "-": ["00", "00", "11", "00", "00"],
            " ": ["00", "00", "00", "00", "00"],
        }
        cx = x
        for ch in text:
            pat = glyphs.get(ch.upper(), glyphs[" "])
            gw = len(pat[0])
            for ry, row in enumerate(pat):
                for rx, bit in enumerate(row):
                    if bit == "1":
                        if shadow is not None:
                            self.set(cx + rx, y + ry + 1, shadow)
                        self.set(cx + rx, y + ry, col)
            cx += gw + 1
        return cx


# ==============================================================================
# 1. mo2k-c12-rail-depart-board (4x3 = 64x48, Class B)
# Grand dark train-station departure board glowing crisp amber/green KTX train
# numbers, destinations, platforms, and times
# ==============================================================================
def gen_rail_depart_board() -> Image.Image:
    c = Canvas(64, 48)
    st = R["steel"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    or_ = R["orange"]
    gr = R["green"]
    rd = R["red"]
    wh = R["white"]
    pv = R["pavement"]

    # Ground contact shadows under twin concourse support pedestals
    c.shadow_bar(7, 45, 21, 47, pv[0], pv[1])
    c.shadow_bar(45, 45, 59, 47, pv[0], pv[1])
    c.shadow_bar(18, 45, 48, 46, pv[1], None)

    # Twin heavy concourse support pillars & 3/4 plinth bases (Class B base depth)
    for px0 in (9, 47):
        # Vertical cylinder steel column (y=38..42)
        c.vline(px0, 38, 42, st[0])
        c.vline(px0 + 1, 38, 42, st[3])
        c.vline(px0 + 2, 38, 42, st[5])
        c.vline(px0 + 3, 38, 42, st[4])
        c.vline(px0 + 4, 38, 42, st[2])
        c.vline(px0 + 5, 38, 42, st[1])
        c.vline(px0 + 6, 38, 42, st[0])
        # 3/4 stone & steel plinth base (y=42..46)
        c.hline(px0 - 1, px0 + 7, 42, st[1])
        c.hline(px0 - 1, px0 + 7, 43, st[4])  # top plane
        c.hline(px0 - 1, px0 + 7, 44, st[5])  # front lip highlight
        c.hline(px0 - 1, px0 + 7, 45, st[2])  # front skirt
        c.hline(px0 - 1, px0 + 7, 46, st[0])
        c.vline(px0 - 2, 43, 45, st[0])
        c.vline(px0 + 8, 43, 45, st[0])
        # Anchor bolts
        c.set(px0, 43, st[6])
        c.set(px0 + 6, 43, st[6])

    # Main architectural LED board housing: strictly vertical outer walls x=2..61, y=2..38
    # Slim Class B metallic 3/4 top housing cap (4px top + 1px front rim)
    c.hline(3, 60, 1, st[0])
    c.rect(3, 2, 60, 4, st[4])
    c.hline(3, 44, 2, st[5])  # top-left lighting
    c.hline(45, 60, 4, st[3])
    # Top mounting brackets
    for bx in (12, 50):
        c.rect(bx, 1, bx + 3, 3, st[2])
        c.hline(bx, bx + 3, 2, st[5])
    c.hline(3, 60, 5, st[6])  # crisp 1px front edge
    c.hline(3, 60, 6, kr[0])  # overhang shadow

    # Strictly vertical left & right outer brushed-steel mullions
    c.vline(2, 2, 37, st[0])
    c.vline(3, 6, 37, st[4])
    c.vline(4, 6, 37, st[2])
    c.vline(59, 6, 37, st[3])
    c.vline(60, 6, 37, st[1])
    c.vline(61, 2, 37, st[0])

    # Royal-Blue KTX Concourse Header Fascia (x=5..58, y=7..12)
    c.rect(5, 7, 58, 12, bl[2])
    c.hline(5, 58, 7, bl[3])
    c.hline(5, 58, 12, nv[1])
    # Left KTX fast-train emblem pill (x=6..18)
    c.rect(6, 8, 18, 11, wh[6])
    c.set(6, 8, bl[2])
    c.set(18, 11, bl[2])
    # Crisp KTX blue/red speed wing mark inside white pill
    c.hline(7, 11, 9, bl[2])
    c.hline(12, 16, 9, nv[1])
    c.hline(8, 13, 10, rd[3])
    c.hline(14, 17, 10, bl[3])
    # Center header label ("DEPART") cleanly separated at x=21..44
    c.mini_text(21, 8, "DEPART", wh[6], nv[0])
    # Right digital live station clock inside dark pill (14:30)
    c.rect(46, 8, 57, 11, kr[0])
    for dx, pat in [
        (47, [(0, 0), (0, 1), (0, 2)]),
        (49, [(0, 0), (0, 1), (1, 1), (1, 0), (1, 2)]),
        (52, [(0, 0), (0, 2)]),
        (54, [(0, 0), (1, 0), (1, 1), (0, 2), (1, 2)]),
    ]:
        for ox, oy in pat:
            c.set(dx + ox, 9 + oy, yl[5])

    # Recessed Dark Matrix Screen Cavity (x=5..58, y=13..36)
    c.rect(5, 13, 58, 36, kr[0])
    # Column header micro-bar (y=13..14)
    c.rect(5, 13, 58, 14, kr[1])
    # Column separator hairlines: Train(6..15) | Time(17..25) | Dest(27..42) | Status(44..51) | Track(53..57)
    for cx_div in (16, 26, 43, 52):
        c.vline(cx_div, 13, 33, kr[1])
        c.set(cx_div, 13, st[2])
    # Header subtle cyan/white column ticks
    for hx0, hx1 in ((7, 13), (18, 24), (28, 38), (45, 50), (54, 57)):
        c.hline(hx0, hx1, 13, bl[4])

    # 5 Crisp Glowing Train Departure Rows (each 3px tall + 1px dark row divider)
    rows = [
        # (y, badge_col, badge_hi, time_col, dest_pattern, status_col, plat_col)
        (15, bl[3], bl[5], yl[5], [1,1,1,0,1,1,0,1,1,1,0,1,1], gr[4], yl[5]),  # KTX 103 BUSAN BOARD 04
        (19, bl[3], bl[5], yl[4], [1,1,0,1,1,1,1,0,1,1,0,1,0], gr[3], yl[4]),  # KTX 215 DONGDAEGU ONTIME 07
        (23, rd[2], rd[4], yl[4], [1,1,1,0,1,1,1,0,1,1,0,0,0], gr[3], yl[4]),  # SRT 309 MOKPO ONTIME 02
        (27, bl[3], bl[5], yl[4], [1,1,0,1,1,0,1,1,1,0,1,1,1], or_[4], yl[4]), # KTX 041 GANGNEUNG WAIT 09
        (31, or_[2], or_[4], yl[4], [1,1,1,1,0,1,1,0,1,1,0,0,0], rd[4], or_[4]),# ITX 118 DAEJEON DELAY 11
    ]
    for idx, (ry, b_dark, b_hi, t_col, dest_bits, st_col, p_col) in enumerate(rows):
        if idx > 0:
            c.hline(6, 57, ry - 1, kr[1])
        # Train type colored pill + train number dots
        c.rect(6, ry, 10, ry + 1, b_dark)
        c.hline(6, 9, ry, b_hi)
        c.set(12, ry, wh[5])
        c.set(13, ry + 1, wh[4])
        c.set(14, ry, wh[5])
        c.set(14, ry + 1, wh[5])
        # Departure time HH:MM (17..25)
        c.set(18, ry, t_col)
        c.set(18, ry + 1, t_col)
        c.set(20, ry, t_col)
        c.set(20, ry + 1, or_[4])
        c.set(21, ry, kr[2])  # colon dim
        c.set(21, ry + 1, t_col)
        c.set(23, ry, t_col)
        c.set(23, ry + 1, t_col)
        c.set(24, ry, t_col)
        # Destination LED Hangul/Latin pixel clusters (28..41)
        for bi, bit in enumerate(dest_bits):
            if bit:
                c.set(28 + bi, ry, yl[5] if idx == 0 else yl[4])
                c.set(28 + bi, ry + 1, or_[4] if (bi % 3 == 0) else yl[3])
        # Status LED indicator pill (44..51)
        c.hline(45, 50, ry, st_col)
        c.hline(45, 49, ry + 1, gr[5] if st_col == gr[4] else st_col)
        if idx == 0:
            c.set(44, ry, gr[5])  # active boarding blink dot
        # Platform number box (53..57)
        c.rect(54, ry, 57, ry + 1, kr[1])
        c.set(55, ry, p_col)
        c.set(55, ry + 1, p_col)
        c.set(56, ry, p_col)

    # Bottom amber notice ticker strip (y=34..36)
    c.hline(5, 58, 34, nv[1])
    c.rect(5, 35, 58, 36, nv[0])
    for tx in range(7, 56, 3):
        if tx % 6 != 0:
            c.set(tx, 35, or_[4])
            c.set(tx + 1, 35, yl[4])

    # Bottom metallic frame sill (y=37..38)
    c.hline(3, 60, 37, st[5])
    c.hline(2, 61, 38, st[0])
    return c.im


# ==============================================================================
# 2. mo2k-c12-rail-ticket-booth (4x3 = 64x48, Class B)
# Clean royal-blue and white railway station ticket counter with glass window,
# dual slim monitors, and 'TICKETS' header
# ==============================================================================
def gen_rail_ticket_booth() -> Image.Image:
    c = Canvas(64, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    gl = R["glass"]
    kr = R["kuro"]
    yl = R["yellow"]
    or_ = R["orange"]
    gr = R["green"]
    pv = R["pavement"]

    # Ground contact shadow (right & bottom)
    c.shadow_bar(4, 46, 62, 47, pv[0], pv[1])
    c.shadow_bar(61, 35, 62, 46, pv[1], None)

    # Strictly vertical outer booth walls x=2..60, y=2..45
    # 1) Overhead 3/4 Canopy Roof Plane (y=2..6: 5px deep Class B canopy top!)
    c.hline(3, 59, 1, nv[1])
    c.rect(3, 2, 59, 5, cw[4])
    c.hline(3, 45, 2, cw[5])  # top-left highlight
    c.hline(3, 59, 5, wh[5])
    # Recessed roof HVAC / lighting trim strip on roof top
    c.rect(8, 3, 54, 4, cw[3])
    c.hline(8, 54, 3, cw[2])
    c.hline(3, 59, 6, wh[6])  # 1px crisp front canopy edge
    c.hline(3, 59, 7, nv[0])  # 1px canopy eave shadow

    # Vertical outer royal-blue & white framing pilasters
    c.vline(2, 2, 45, nv[0])
    c.vline(60, 2, 45, nv[0])

    # 2) Royal-Blue 'TICKETS' Illuminated Fascia Header (y=8..15)
    c.rect(3, 8, 59, 15, bl[2])
    c.hline(3, 59, 8, bl[3])
    c.hline(3, 59, 15, nv[1])
    # Left KTX speed-nose badge (x=5..13, y=9..14)
    c.rect(5, 9, 13, 14, wh[6])
    c.rect(6, 10, 11, 13, bl[3])
    c.hline(7, 10, 10, gl[6])  # train cab windshield
    c.hline(6, 12, 12, or_[4]) # speed stripe
    # Illuminated dark-navy sign recess + crisp white 'TICKETS' lettering
    c.rect(16, 9, 49, 14, nv[1])
    c.hline(16, 49, 9, bl[1])
    c.mini_text(20, 10, "TICKETS", wh[6])
    # Right counter status badge (1 - 2 OPEN)
    c.rect(51, 9, 57, 14, nv[0])
    c.set(52, 10, gr[4])
    c.set(52, 11, gr[5])
    c.hline(54, 56, 10, yl[5])
    c.hline(54, 56, 12, yl[4])

    # 3) Glass Teller Window Zone (y=16..30) with Dual Bays & Dual Slim Monitors
    # Left, Center, Right brushed-aluminum mullions
    c.rect(3, 16, 5, 30, cw[4])
    c.vline(5, 16, 30, cw[2])
    c.rect(30, 16, 32, 30, cw[4])
    c.vline(30, 16, 30, cw[5])
    c.vline(32, 16, 30, cw[2])
    c.rect(57, 16, 59, 30, cw[3])
    c.vline(57, 16, 30, cw[4])

    # Two teller glass bays: Left (x=6..29), Right (x=33..56)
    for bi, bx0 in enumerate((6, 33)):
        bx1 = bx0 + 23
        # Interior back backdrop (deep cool station office tone)
        c.rect(bx0, 16, bx1, 30, gl[1])
        c.hline(bx0, bx1, 16, gl[0])
        # Subtle back wall timetable poster / shelf inside booth
        c.rect(bx0 + 2, 18, bx0 + 7, 23, gl[2])
        c.hline(bx0 + 3, bx0 + 6, 19, bl[4])
        c.hline(bx0 + 3, bx0 + 6, 21, gl[5])

        # Window number LED indicator at top-left of bay
        c.rect(bx0 + 1, 17, bx0 + 4, 19, kr[0])
        c.set(bx0 + 2, 18, gr[5] if bi == 0 else yl[5])
        c.set(bx0 + 3, 18, gr[4] if bi == 0 else yl[4])

        # Slim Class B LCD Monitor (1px bezel, zero thick brick cap!) facing customer/teller
        mx0 = bx0 + 13
        c.rect(mx0, 20, mx0 + 8, 26, kr[1])      # 1px slim dark bezel
        c.hline(mx0, mx0 + 8, 20, st[4])          # 1px slim top edge
        c.rect(mx0 + 1, 21, mx0 + 7, 25, gl[5])  # glowing timetable screen
        c.hline(mx0 + 1, mx0 + 7, 21, bl[3])     # UI top bar
        c.hline(mx0 + 2, mx0 + 5, 23, wh[6])     # seat map rows
        c.hline(mx0 + 2, mx0 + 6, 24, gr[4])
        c.rect(mx0 + 3, 27, mx0 + 5, 29, st[3])  # slim monitor stand neck

        # Circular brushed-steel glass intercom speaker grille (center of glass)
        ix, iy = bx0 + 9, 23
        c.rect(ix - 1, iy - 1, ix + 1, iy + 1, st[4])
        c.set(ix - 1, iy - 1, st[5])
        c.set(ix, iy, kr[1])

        # Semi-circular ticket/voice pass-through opening at bottom of glass (y=28..30)
        c.rect(bx0 + 7, 28, bx0 + 12, 30, kr[1])
        c.hline(bx0 + 8, bx0 + 11, 28, st[5])

        # Crisp diagonal glass reflection streak (subtle, non-X)
        c.line(bx0 + 3, 27, bx0 + 8, 22, gl[4])
        c.line(bx0 + 4, 27, bx0 + 8, 23, gl[6])

    # 4) Deep 3/4 Customer Counter Ledge (y=31..36: 5px top + 1px front lip, strictly flush x=2..60!)
    c.rect(3, 31, 59, 34, cw[5])
    c.hline(3, 59, 31, cw[3])  # glass-meets-counter seam
    c.hline(3, 48, 32, wh[6])
    # Recessed stainless cash/ticket trays + blue KTX ticket + PIN pad at each window
    for bx0 in (6, 33):
        # Stainless pass-through tray
        c.rect(bx0 + 6, 31, bx0 + 13, 33, st[3])
        c.hline(bx0 + 7, bx0 + 12, 32, st[2])
        # Crisp printed KTX ticket stub sitting on tray/counter
        c.rect(bx0 + 8, 32, bx0 + 11, 33, wh[6])
        c.set(bx0 + 8, 32, bl[4])
        # IC Card / PIN terminal
        c.rect(bx0 + 15, 32, bx0 + 18, 34, kr[1])
        c.set(bx0 + 16, 32, gl[5])
        c.set(bx0 + 17, 33, gr[4])

    c.hline(3, 59, 35, wh[6])  # 1px crisp front counter bullnose lip
    c.hline(3, 59, 36, cw[1])  # 1px under-counter eave shadow

    # 5) Clean White & Royal-Blue Counter Front Skirt (y=37..45)
    c.rect(3, 37, 59, 43, cw[4])
    c.hline(3, 45, 37, cw[5])
    # Vertical architectural panel seams
    c.vline(31, 37, 43, cw[2])
    c.vline(32, 37, 43, cw[5])
    # Iconic Korail/KTX Royal-Blue & Orange accent stripe band (y=39..41)
    c.rect(3, 39, 59, 41, bl[2])
    c.hline(3, 59, 39, bl[3])
    c.hline(3, 59, 41, or_[4])
    # Recessed stainless toe-kick base (y=44..45)
    c.hline(3, 59, 44, st[2])
    c.hline(2, 60, 45, st[0])
    return c.im


# ==============================================================================
# 3. mo2k-c12-rail-kiosk-ktx (2x3 = 32x48, Class B)
# Sleek navy-blue high-speed rail self-ticketing kiosk with bright touch screen,
# QR reader, and ticket dispenser
# ==============================================================================
def gen_rail_kiosk_ktx() -> Image.Image:
    c = Canvas(32, 48)
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    kr = R["kuro"]
    or_ = R["orange"]
    yl = R["yellow"]
    gr = R["green"]
    rd = R["red"]
    pv = R["pavement"]

    # Ground contact shadow
    c.shadow_bar(6, 45, 28, 47, pv[0], pv[1])
    c.shadow_bar(27, 37, 28, 45, pv[1], None)

    # Strictly vertical outer body silhouette: x=5..26, y=3..45
    c.vline(5, 3, 45, nv[0])
    c.vline(26, 3, 45, nv[0])
    c.hline(6, 25, 2, nv[0])

    # 1) Class B Top Hood Plane (5px 3/4 top surface y=3..7 + 1px front rim y=7)
    c.rect(6, 3, 25, 6, nv[3])
    c.hline(6, 20, 3, nv[4])  # top-left light
    c.rect(8, 4, 23, 5, bl[2])
    c.hline(6, 25, 7, bl[4])  # crisp 1px front rim
    c.hline(6, 25, 8, nv[0])  # hood overhang shadow

    # Left & right vertical silver/blue bevel side trims
    c.vline(6, 9, 43, bl[3])
    c.vline(7, 9, 30, cw[4])
    c.vline(24, 9, 30, cw[2])
    c.vline(25, 9, 43, nv[1])

    # 2) Illuminated KTX Header Marquee (x=8..23, y=9..14)
    c.rect(8, 9, 23, 14, nv[2])
    c.hline(8, 23, 9, bl[3])
    c.mini_text(9, 10, "KTX", wh[6])
    # Speed orange chevron dot on right
    c.set(21, 10, or_[4])
    c.set(22, 11, yl[5])
    c.set(21, 12, rd[4])

    # 3) Recessed Bright Touch-Screen Display (x=8..23, y=15..27) — 1px slim bezel!
    c.rect(8, 15, 23, 27, kr[0])
    c.rect(9, 16, 22, 26, wh[6])
    # Screen UI: Blue route header bar
    c.rect(9, 16, 22, 18, bl[3])
    c.hline(10, 15, 17, wh[6])
    c.set(20, 17, yl[5])
    # Left & right route destination touch buttons
    c.rect(10, 20, 15, 22, bl[4])
    c.hline(11, 14, 21, wh[6])
    c.rect(16, 20, 21, 22, cw[3])
    c.hline(17, 20, 21, nv[2])
    # Bottom train time row + bright green ISSUE button
    c.hline(10, 15, 24, nv[2])
    c.hline(10, 14, 25, or_[4])
    c.rect(17, 24, 21, 25, gr[4])
    c.hline(18, 20, 24, gr[5])
    # Subtle screen reflection highlight
    c.set(10, 19, gl[6])
    c.set(11, 19, wh[6])

    # 4) Stepped 3/4 Service Shelf (y=28..32: QR reader, emerging ticket, IC card slot)
    c.rect(7, 28, 24, 31, st[4])
    c.hline(7, 21, 28, st[5])
    c.hline(7, 24, 32, st[6])  # front lip of operational shelf
    c.hline(7, 24, 33, nv[0])  # under-shelf shadow

    # Left: Glowing QR / Barcode Scanner Window (x=8..11, y=29..31)
    c.rect(8, 29, 11, 31, kr[0])
    c.set(9, 30, rd[4])
    c.set(10, 30, or_[5])

    # Center: Ticket Dispenser Slot + Crisp White/Blue KTX Ticket Stub! (x=13..18)
    c.hline(13, 18, 29, kr[0])
    c.rect(14, 30, 17, 32, wh[6])  # ticket sticking out!
    c.hline(14, 17, 30, bl[4])

    # Right: Contactless / IC Credit Card Reader (x=20..23, y=29..31)
    c.rect(20, 29, 23, 31, nv[1])
    c.hline(21, 22, 30, kr[0])
    c.set(22, 29, gr[5])  # green ready LED

    # 5) Lower Navy Cabinet Body (y=34..43)
    c.rect(7, 34, 24, 42, nv[2])
    c.vline(7, 34, 42, nv[3])
    c.vline(24, 34, 42, nv[1])
    # Recessed lower maintenance door & receipt bin
    c.box_outline(9, 35, 22, 41, nv[1], nv[2])
    c.hline(10, 21, 35, nv[3])
    # Receipt chute at top-left of lower panel + keyhole on right
    c.rect(11, 36, 15, 37, kr[1])
    c.set(20, 38, st[5])
    # KTX vertical corporate accent ribbon
    c.vline(17, 36, 40, bl[4])
    c.vline(18, 36, 40, or_[4])

    # Brushed-steel floor plinth (y=43..45)
    c.hline(6, 25, 43, st[4])
    c.hline(6, 25, 44, st[2])
    c.hline(5, 26, 45, st[0])
    return c.im


# ==============================================================================
# 4. mo2k-c12-rail-wait-bench4 (4x2 = 64x32, Class A)
# Warm oak-and-steel railway concourse 4-seat waiting bench with middle charging
# table and coffee cup
# Strictly Class A: vertical outer silhouette, 6px parallel rectangular top plane,
# 1px front edge, 2px eave shadow, zero protruding side walls!
# ==============================================================================
def gen_rail_wait_bench4() -> Image.Image:
    c = Canvas(64, 32)
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    gr = R["green"]
    gl = R["glass"]
    or_ = R["orange"]
    pv = R["pavement"]

    # Ground contact shadow (x=3..62, y=28..30)
    c.shadow_bar(3, 28, 62, 30, pv[0], pv[1])

    # Back support legs (darker, slightly higher depth offset y=23..27)
    for lx in (7, 23, 39, 55):
        c.rect(lx, 23, lx + 1, 27, st[1])
        c.vline(lx - 1, 23, 27, st[0])

    # Under-seat heavy steel cross-beam (x=4..59, y=22..23)
    c.rect(4, 22, 59, 23, st[1])
    c.hline(4, 59, 23, st[0])

    # 4 Seat Ranges: Seat1(6..15), Seat2(17..26), [Table 27..36], Seat3(37..46), Seat4(48..57)
    seat_ranges = [(6, 15), (17, 26), (37, 46), (48, 57)]
    cr = R["cream"]

    # 1) Warm Oak Backrests for the 4 seats (y=4..14)
    # 3px 3/4 top edge (y=4..6) + deeper warm-shaded vertical slatted oak front (y=7..14)
    for sx0, sx1 in seat_ranges:
        c.hline(sx0, sx1, 3, wd[1])
        c.rect(sx0, 4, sx1, 5, cd[5])
        c.hline(sx0, sx0 + (sx1 - sx0) // 2, 4, cd[6])
        c.hline(sx0, sx1, 6, cd[6])  # front edge of top rail
        # Vertical slatted front face (shaded one step deeper than horizontal seat top so 3/4 break pops!)
        c.rect(sx0, 7, sx1, 13, cd[3])
        c.hline(sx0, sx1, 7, wd[2])
        c.hline(sx0, sx1, 9, wd[1])   # slat groove 1
        c.hline(sx0, sx1, 10, cd[4])  # slat 2 top highlight
        c.hline(sx0, sx1, 12, wd[1])  # slat groove 2
        c.hline(sx0, sx1, 13, cd[3])
        c.hline(sx0, sx1, 14, wd[0])  # crisp ambient occlusion crease where backrest meets horizontal seat!
        # Subtle wood grain flecks
        c.set(sx0 + 3, 8, fw[3])
        c.set(sx0 + 7, 11, cd[4])
        # Outer dark wood outline on seat backrest edges
        c.vline(sx0 - 1, 4, 14, wd[1])
        c.vline(sx1 + 1, 4, 14, wd[1])

    # Steel divider spine posts between Seat 1|2 (x=16) and Seat 3|4 (x=47)
    for dx in (16, 47):
        c.vline(dx, 4, 21, st[2])
        c.set(dx, 4, st[4])
        c.set(dx, 15, st[5])
        c.set(dx, 20, st[5])

    # Center Low Brushed-Steel Charging Hub Backstop (x=27..36, y=10..14)
    c.hline(27, 36, 9, st[0])
    c.rect(27, 10, 36, 11, st[4])
    c.hline(27, 36, 11, st[5])
    c.rect(27, 12, 36, 14, st[2])
    c.hline(27, 36, 14, kr[0])
    # Twin glowing USB/AC power outlet ports
    c.set(28, 13, gr[5])
    c.set(29, 13, kr[0])
    c.set(35, 13, gr[4])

    # 2) Class A Full 6px Parallel Rectangular Top Plane (y=15..20) + 1px Front Lip (y=20) + 2px Skirt/Eave (y=21..22)
    # Bright sun-lit Warm Oak Seats Horizontal Top Plane
    for sx0, sx1 in seat_ranges:
        c.rect(sx0, 15, sx1, 19, cd[5])
        c.hline(sx0, sx1, 16, cd[6])
        c.hline(sx0, sx1, 17, cd[4])  # subtle horizontal seat slat seam
        c.hline(sx0, sx1, 18, cd[5])
        c.hline(sx0, sx1, 19, cd[6])
        c.hline(sx0, sx1, 20, cr[5])  # 1px crisp bright front bullnose edge!
        c.hline(sx0, sx1, 21, cd[2])  # front plank thickness
        c.hline(sx0, sx1, 22, wd[0])  # under-seat eave shadow
        # Subtle oak grain
        c.set(sx0 + 2, 16, fw[4])
        c.set(sx0 + 6, 18, cd[6])

    # Middle Integrated Charcoal-and-Steel Charging Table Top (x=27..36, y=15..22)
    c.rect(27, 15, 36, 19, kr[2])
    c.hline(27, 36, 15, st[3])
    c.hline(27, 36, 20, st[5])  # crisp metallic front lip of table
    c.hline(27, 36, 21, kr[1])
    c.hline(27, 36, 22, kr[0])
    # Smartphone charging on left side of middle table (x=28..30, y=16..19)
    c.rect(28, 16, 30, 19, kr[0])
    c.rect(28, 17, 29, 18, gl[5])  # glowing cyan phone screen

    # Takeaway Coffee Cup with White Dome Lid & Kraft Sleeve on Middle Table (x=32..35, y=11..18)
    c.hline(32, 35, 11, wh[6])  # white lid top
    c.hline(31, 35, 12, wh[5])  # wider lid rim
    c.set(34, 11, kr[1])        # sip hole
    c.rect(32, 13, 35, 17, wh[6])
    c.rect(32, 14, 35, 16, cd[3])  # warm roasted-coffee kraft sleeve
    c.vline(35, 13, 17, wd[2])     # cup right shading
    c.hline(32, 35, 18, kr[0])     # cup contact shadow on table

    # 3) Strictly Vertical 4px-Wide Outer Brushed-Steel Armrests & Front Legs (x=2..5 and x=58..61)
    # Zero protruding side walls — outer x=2 and x=61 are straight vertical lines!
    for ax0, is_left in ((2, True), (58, False)):
        c.vline(ax0, 11, 28, st[0])
        c.vline(ax0 + 3, 11, 28, st[0])
        # 5px 3/4 top armrest cap (y=11..15)
        c.hline(ax0, ax0 + 3, 10, st[0])
        c.rect(ax0 + 1, 11, ax0 + 2, 14, st[4])
        c.vline(ax0 + 1, 11, 14, st[5])
        c.hline(ax0 + 1, ax0 + 2, 15, st[6])  # front highlight of armrest
        # Vertical steel leg column down to floor plate (y=16..28)
        c.vline(ax0 + 1, 16, 27, st[5])
        c.vline(ax0 + 2, 16, 27, st[3])
        c.hline(ax0, ax0 + 3, 27, st[5])      # bolted foot flange
        c.hline(ax0, ax0 + 3, 28, st[0])

    # Inner front steel support legs flanking the center table (x=24..26 and x=37..39, y=23..28)
    for lx in (24, 37):
        c.vline(lx, 23, 28, st[0])
        c.vline(lx + 1, 23, 27, st[4])
        c.vline(lx + 2, 23, 28, st[1])
        c.hline(lx, lx + 2, 27, st[5])
        c.hline(lx, lx + 2, 28, st[0])

    return c.im


# ==============================================================================
# 5. mo2k-c12-rail-platform-sgn (3x3 = 48x48, Class C)
# Classic blue-and-white standing railway platform station-name signboard
# displaying current and neighboring stops
# ==============================================================================
def gen_rail_platform_sgn() -> Image.Image:
    c = Canvas(48, 48)
    st = R["steel"]
    nv = R["navy"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    or_ = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Crisp Class C ground contact shadows for twin standing posts + overhead board shadow bar
    c.shadow_bar(5, 44, 15, 46, pv[0], pv[1])
    c.shadow_bar(37, 44, 46, 46, pv[0], pv[1])
    c.shadow_bar(12, 45, 40, 46, pv[1], None)

    # Twin cylindrical brushed-steel vertical posts (x=6..9 and x=38..41, y=4..45)
    for px0 in (6, 38):
        # Rounded post cap (y=3..4)
        c.hline(px0 + 1, px0 + 2, 3, st[0])
        c.set(px0 + 1, 4, st[5])
        c.set(px0 + 2, 4, st[4])
        c.set(px0, 4, st[0])
        c.set(px0 + 3, 4, st[0])
        # Cylindrical shaft (y=5..42)
        c.vline(px0, 5, 42, st[0])
        c.vline(px0 + 1, 5, 42, st[5])
        c.vline(px0 + 2, 5, 42, st[3])
        c.vline(px0 + 3, 5, 42, st[1])
        # Bolted base flange (y=42..45)
        c.hline(px0 - 1, px0 + 4, 42, st[1])
        c.hline(px0 - 1, px0 + 4, 43, st[5])
        c.hline(px0 - 1, px0 + 4, 44, st[2])
        c.hline(px0 - 1, px0 + 4, 45, st[0])
        c.vline(px0 - 2, 43, 44, st[0])
        c.vline(px0 + 5, 43, 44, st[0])

    # Main Platform Station Signboard (x=3..44, y=6..26) — slim Class C 2px top metallic bezel
    c.hline(4, 43, 6, st[0])
    c.hline(4, 43, 7, st[5])   # 3/4 slim top rim
    c.hline(4, 34, 7, st[6])   # top-left highlight
    c.hline(4, 43, 8, nv[1])
    c.vline(3, 7, 25, nv[0])
    c.vline(44, 7, 25, nv[0])

    # Upper Pure-White Illuminated Station Name Field (x=4..43, y=9..18)
    c.rect(4, 9, 43, 18, wh[6])
    c.hline(4, 43, 9, cw[4])   # subtle inner bezel shadow
    c.vline(43, 9, 18, cw[4])

    # Top-left & top-right Track Number Badges ("3" and "4")
    c.rect(5, 10, 9, 14, bl[2])
    c.hline(6, 8, 11, wh[6])
    c.set(8, 12, wh[6])
    c.hline(6, 8, 13, wh[6])

    c.rect(38, 10, 42, 14, bl[2])
    c.set(39, 11, wh[6])
    c.set(39, 12, wh[6])
    c.hline(39, 41, 12, wh[6])
    c.vline(41, 11, 13, wh[6])

    # Bold Center Station Name "SEOUL" + Hangul/Romanized sub-dots
    c.mini_text(14, 10, "SEOUL", nv[1])
    c.hline(17, 30, 16, bl[3])
    for sx in (19, 22, 25, 28):
        c.set(sx, 17, nv[2])

    # Korail Red/Orange Thin Accent Pin-Stripe (y=19)
    c.hline(4, 21, 19, rd[3])
    c.hline(22, 43, 19, or_[4])

    # Lower Royal-Blue Neighboring Stops & Directional Arrow Band (x=4..43, y=20..25)
    c.rect(4, 20, 43, 25, bl[2])
    c.hline(4, 43, 25, nv[1])

    # Left Arrow "<--" (prev stop: YONGSAN)
    c.hline(6, 10, 22, wh[6])
    c.set(7, 21, wh[6])
    c.set(7, 23, wh[6])
    c.set(6, 22, wh[6])
    # Prev stop pixel text blocks
    for nx in (12, 14, 16, 18):
        c.set(nx, 22, wh[5])
        c.set(nx, 23, cw[4])

    # Center Current-Station Node Circle (x=22..25, y=21..24)
    c.rect(22, 21, 25, 24, wh[6])
    c.rect(23, 22, 24, 23, or_[4])

    # Next stop pixel text blocks + Right Arrow "-->"
    for nx in (28, 30, 32, 34):
        c.set(nx, 22, wh[5])
        c.set(nx, 23, cw[4])
    c.hline(37, 41, 22, wh[6])
    c.set(40, 21, wh[6])
    c.set(40, 23, wh[6])

    # Bottom frame rim (y=26)
    c.hline(4, 43, 26, nv[0])

    # Secondary Hanging Car-Boarding / Timetable Plaque between posts (x=14..33, y=29..35)
    c.vline(17, 27, 28, st[2])
    c.vline(30, 27, 28, st[2])
    c.box_outline(14, 29, 33, 35, nv[1], wh[5])
    c.rect(15, 30, 20, 34, bl[3])  # "CAR 5" blue badge
    c.mini_text(16, 30, "5", yl[5])
    c.hline(22, 31, 31, nv[2])
    c.hline(22, 29, 33, or_[4])

    return c.im


# ==============================================================================
# 6. mo2k-c12-rail-ekiben-cart (3x2 = 48x32, Class C)
# Wheeled railway platform ekiben & snack trolley neatly stacked with colorful
# bento boxes, bottled green tea, and coffee
# ==============================================================================
def gen_rail_ekiben_cart() -> Image.Image:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    cd = R["cedar"]
    cr = R["cream"]
    wd = R["wood"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    gr = R["green"]
    pk = R["pink"]
    kr = R["kuro"]
    pv = R["pavement"]

    # Crisp ground contact shadow under wheeled trolley
    c.shadow_bar(6, 28, 43, 30, pv[0], pv[1])

    # Rear caster wheels (depth-offset 1px higher & darker: x=10..12, x=34..36, y=24..27)
    for wx in (10, 34):
        c.rect(wx, 25, wx + 2, 27, kr[1])
        c.set(wx + 1, 25, st[3])

    # Rear tubular steel corner posts (visible through open mid-tier: x=9, x=37)
    c.vline(9, 15, 22, st[2])
    c.vline(37, 15, 22, st[2])

    # Left & Right Tubular Chrome Push-Handles (Class C open frame!)
    # Left bumper loop (x=4..6, y=10..17)
    c.hline(4, 6, 10, st[5])
    c.vline(4, 11, 16, st[4])
    c.hline(4, 6, 17, st[2])
    # Right tall ergonomic push-handle with warm red grip (x=41..44, y=7..17)
    c.hline(40, 43, 8, st[5])
    c.vline(43, 8, 15, rd[3])   # red rubber push grip
    c.vline(44, 8, 15, rd[1])
    c.set(43, 9, rd[4])
    c.hline(40, 43, 16, st[3])

    # Lower Shelf Tray (x=7..40, y=19..24) + Snacks/Drinks inside
    c.rect(8, 19, 39, 22, st[3])
    c.hline(8, 39, 19, st[2])
    # Stocked lower shelf items:
    # Left: Orange & yellow snack bags (x=10..17, y=17..21)
    c.rect(10, 17, 13, 21, or_[4])
    c.hline(10, 13, 17, yl[5])
    c.rect(14, 18, 17, 21, yl[4])
    c.set(15, 19, rd[3])
    # Middle: Pink sweet-bun / strawberry milk boxes (x=19..26, y=18..21)
    c.rect(19, 18, 22, 21, pk[4])
    c.hline(19, 22, 18, wh[6])
    c.rect(23, 18, 26, 21, cr[5])
    c.hline(23, 26, 19, rd[3])
    # Right: Mineral water 6-pack (x=28..36, y=17..21)
    for bx in (28, 31, 34):
        c.rect(bx, 18, bx + 1, 21, bl[4])
        c.set(bx, 17, wh[6])
    # Lower shelf front chrome guard rail & rim (y=22..24)
    c.hline(7, 40, 22, st[5])
    c.hline(7, 40, 23, st[3])
    c.hline(7, 40, 24, st[0])

    # Upper Display Tray Base & Nostalgic Royal-Blue 'EKIBEN' Skirt (x=6..40, y=9..16)
    c.rect(7, 9, 39, 12, cr[5])   # clean cream tray liner
    c.hline(7, 39, 9, st[4])     # rear tray rim

    # --- Delicious Cargo Stacked on Upper Tray (y=3..12) ---
    # 1) Left (x=8..20): Two neat stacks of traditional wooden Ekiben Bento Boxes (1px gap at x=14)!
    # Stack A (x=8..13, 2 boxes high: y=5..12) — Crimson salmon/beef obi wrapper
    c.box_outline(8, 5, 13, 9, wd[1], cr[5])    # top bento wooden lid (3/4 top!)
    c.rect(9, 6, 12, 8, cd[6])
    c.vline(10, 5, 12, rd[3])                   # crimson obi belly-band!
    c.vline(11, 5, 12, rd[4])
    c.set(10, 6, yl[5])                         # gold seal dot
    c.hline(8, 13, 10, cd[4])                   # lower stacked bento front
    c.hline(8, 13, 11, cd[5])
    c.hline(8, 13, 12, wd[2])

    # Stack B (x=15..20, y=6..12) — Golden-yellow & green bamboo-leaf bento
    c.box_outline(15, 6, 20, 10, wd[1], cr[6])
    c.rect(16, 7, 19, 9, cr[5])
    c.vline(17, 6, 12, gr[4])                   # green bamboo obi band
    c.vline(18, 6, 12, yl[4])
    c.hline(15, 20, 11, cd[4])
    c.hline(15, 20, 12, wd[2])

    # 2) Center (x=22..30): Row of 4 chilled PET tea bottles (Green Tea & Barley Tea)
    bottles = [
        (22, gr[3], gr[5], gr[5]),  # green tea 1
        (24, gr[2], gr[4], gr[5]),  # green tea 2
        (27, gr[3], gr[5], wh[6]),  # jasmine tea
        (29, or_[3], or_[4], yl[4]),# roasted barley/oolong tea
    ]
    for bx, b_dark, b_mid, cap_c in bottles:
        c.set(bx, 5, cap_c)
        c.set(bx + 1, 5, cap_c)
        c.rect(bx, 6, bx + 1, 12, b_mid)
        c.vline(bx + 1, 6, 12, b_dark)
        c.hline(bx, bx + 1, 8, wh[6])  # crisp bottle label band
        c.set(bx, 9, cap_c)

    # 3) Right (x=32..38): Stainless Thermal Hot-Coffee Airpot + Paper Cup Stack
    # Airpot cylinder (x=32..36, y=3..12)
    c.hline(33, 35, 3, kr[1])   # pump button top
    c.rect(32, 4, 36, 5, kr[2]) # black lid collar
    c.set(31, 5, kr[1])         # pour spout pointing left
    c.vline(32, 6, 12, st[4])
    c.vline(33, 6, 12, st[6])   # specular cylinder highlight
    c.vline(34, 6, 12, st[4])
    c.vline(35, 6, 12, st[2])
    c.vline(36, 6, 12, st[0])
    c.hline(33, 35, 8, or_[4])  # orange hot-coffee band
    # Stack of white paper cups (x=37..38, y=7..12)
    c.rect(37, 7, 38, 12, wh[6])
    c.hline(37, 38, 9, cw[3])
    c.hline(37, 38, 11, cw[3])

    # Upper Tray Front Rim & Royal-Blue Trolley Apron (y=12..16)
    c.hline(6, 40, 12, st[6])   # crisp 1px front chrome tray rim
    c.rect(7, 13, 39, 15, bl[2])
    c.hline(7, 39, 13, bl[3])
    # Cream/gold decorative pinstripe & center bento crest on blue apron
    c.hline(9, 37, 14, wh[6])
    c.rect(20, 13, 26, 15, or_[4])
    c.rect(21, 14, 25, 14, wh[6])
    c.hline(6, 40, 16, nv[0])

    # Front tubular corner posts (x=6..7 and x=39..40, y=9..25)
    for px0 in (6, 39):
        c.vline(px0, 9, 25, st[0])
        c.vline(px0 + 1, 9, 25, st[5])

    # Front swivel caster wheels (x=7..10 and x=37..40, y=25..29)
    for wx in (7, 37):
        c.hline(wx + 1, wx + 2, 25, st[5])  # chrome caster fork
        c.rect(wx, 26, wx + 3, 29, kr[0])
        c.rect(wx + 1, 26, wx + 2, 28, kr[2])
        c.set(wx + 1, 27, st[5])            # wheel axle bolt

    return c.im


# ==============================================================================
# 7. mo2k-c12-rail-luggage-rack (3x3 = 48x48, Class C)
# Two-tier brushed-steel railway baggage rack loaded with colorful hardshell
# suitcases and travel duffels
# Strict 3/4 Orthographic: strictly vertical posts, horizontal front/back top
# rails (zero isometric diagonal side walls!), open shelves, crisp shadow.
# ==============================================================================
def gen_rail_luggage_rack() -> Image.Image:
    c = Canvas(48, 48)
    st = R["steel"]
    nv = R["navy"]
    bl = R["blue"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]
    pv = R["pavement"]

    # Ground contact shadow
    c.shadow_bar(4, 44, 45, 46, pv[0], pv[1])

    # Rear vertical posts (depth-offset slightly inward x=7, x=40, darker steel)
    c.vline(7, 3, 42, st[2])
    c.vline(8, 3, 42, st[1])
    c.vline(39, 3, 42, st[1])
    c.vline(40, 3, 42, st[2])

    # Rear top horizontal safety rail (y=3..4) & rear shelf bars
    c.hline(6, 41, 3, st[1])
    c.hline(6, 41, 4, st[3])
    c.hline(6, 41, 20, st[2])  # mid-shelf back rail
    c.hline(6, 41, 37, st[2])  # lower-shelf back rail

    # --- UPPER TIER CARGO (y=9..22, sitting on y=21..24 shelf) ---
    # 1) Left (x=8..18, y=9..22): Mustard-Yellow Ribbed Hardshell Cabin Suitcase
    # Telescopic handle on top
    c.hline(11, 15, 8, kr[1])
    c.vline(11, 8, 9, st[4])
    c.vline(15, 8, 9, st[4])
    # 3/4 top plane of suitcase (y=10..12) + front ribbed body (y=13..22)
    c.box_outline(8, 10, 18, 22, yl[0], yl[4])
    c.rect(9, 11, 17, 12, yl[5])   # 3/4 top face
    c.hline(9, 17, 13, yl[5])      # front upper bevel
    # Vertical polycarbonate ribs
    for rx in (10, 13, 16):
        c.vline(rx, 14, 21, yl[3])
        c.vline(rx + 1, 14, 21, yl[5])
    # Dark corner guards + white rail luggage tag
    c.set(9, 11, kr[1])
    c.set(17, 11, kr[1])
    c.rect(15, 14, 16, 16, wh[6])
    c.set(15, 15, rd[3])

    # 2) Middle (x=20..30, y=12..22): Teal Canvas Travel Duffel with Leather Straps
    c.box_outline(20, 13, 30, 22, tl[0], tl[3], rounded=True)
    c.rect(21, 14, 29, 16, tl[4])  # rounded 3/4 top of duffel
    c.hline(22, 28, 14, tl[5])
    c.hline(21, 29, 21, tl[2])
    # Twin tan-leather wrap straps & brass buckles + top handle arc
    c.hline(23, 27, 12, cd[4])
    for sx in (22, 28):
        c.vline(sx, 14, 21, cd[4])
        c.set(sx, 17, yl[5])       # brass buckle

    # 3) Right (x=32..40, y=11..22): Cream & Cedar Vintage Travel Case
    c.box_outline(32, 11, 40, 22, wd[1], cr[5])
    c.rect(33, 12, 39, 13, cr[6])  # 3/4 top plane
    c.hline(34, 38, 10, wd[2])     # leather handle
    c.vline(34, 12, 21, cd[3])     # vertical leather belt
    c.vline(38, 12, 21, cd[3])
    c.rect(35, 15, 37, 16, bl[3])  # blue travel sticker

    # Upper Slatted Brushed-Steel Shelf (x=5..42, y=22..24)
    c.hline(5, 42, 22, st[4])
    c.hline(5, 42, 23, st[6])  # bright front tubular bar
    c.hline(5, 42, 24, st[1])

    # --- LOWER TIER CARGO (y=25..39, sitting on y=39..41 shelf, 1px air gaps at x=18 and x=30!) ---
    # 1) Left (x=7..17, y=25..39): Large Royal-Navy Hardshell Checked Suitcase
    c.box_outline(7, 25, 17, 39, nv[0], nv[3])
    c.rect(8, 26, 16, 28, nv[4])   # 3px 3/4 top face
    c.hline(11, 13, 26, kr[1])     # top carry grip
    c.hline(8, 16, 29, bl[4])      # front lip highlight
    for rx in (9, 12, 15):
        c.vline(rx, 30, 38, nv[2])
        if rx + 1 <= 16:
            c.vline(rx + 1, 30, 38, bl[3])
    # White KTX baggage barcode tag
    c.rect(14, 30, 15, 33, wh[6])
    c.set(14, 31, bl[3])

    # 2) Center (x=19..29, y=26..39): Crimson-Red Hardshell Rolling Suitcase
    c.box_outline(19, 26, 29, 39, rd[0], rd[3])
    c.rect(20, 27, 28, 29, rd[4])  # 3px 3/4 top face
    c.hline(23, 25, 27, kr[1])
    c.hline(20, 28, 30, rd[5])     # front top edge
    c.vline(24, 31, 38, st[5])     # center silver zipper seam
    # Travel stickers (yellow & cyan)
    c.rect(21, 32, 22, 33, yl[5])
    c.rect(26, 34, 27, 35, bl[5])

    # 3) Right (x=31..40, y=27..39): Brushed-Aluminum Ribbed Trunk Case
    c.box_outline(31, 27, 40, 39, st[0], st[4])
    c.rect(32, 28, 39, 29, st[5])  # 3/4 top face
    c.hline(32, 39, 30, st[6])
    for ry in (32, 34, 36):
        c.hline(32, 39, ry, st[3])
        c.hline(32, 39, ry + 1, st[5])
    # Dark corner bumpers + navy strap
    c.set(32, 28, kr[1])
    c.set(39, 28, kr[1])
    c.vline(35, 28, 38, nv[2])

    # Lower Heavy-Duty Brushed-Steel Shelf (x=5..42, y=39..41)
    c.hline(5, 42, 39, st[4])
    c.hline(5, 42, 40, st[6])
    c.hline(5, 42, 41, st[1])

    # Front Vertical Tubular Steel Posts (strictly vertical x=4..6 and x=41..43, y=5..45)
    for px0 in (4, 41):
        c.vline(px0, 5, 44, st[0])
        c.vline(px0 + 1, 5, 44, st[5])
        c.vline(px0 + 2, 5, 44, st[2])
        # Rubberized leveling foot (y=44..45)
        c.hline(px0, px0 + 2, 44, kr[2])
        c.hline(px0, px0 + 2, 45, kr[0])

    # Front Top Horizontal Frame Rail & Blue 'BAGGAGE' Sign Plate (y=5..8)
    c.hline(4, 43, 5, st[0])
    c.hline(5, 42, 6, st[6])
    c.hline(5, 42, 7, st[3])
    # Center blue-and-white luggage icon plaque (x=17..30, y=4..8)
    c.box_outline(17, 4, 30, 8, nv[0], bl[2])
    c.hline(18, 29, 5, bl[3])
    # Tiny white suitcase icon + dots
    c.rect(19, 5, 22, 7, wh[6])
    c.set(20, 6, bl[2])
    c.hline(24, 28, 6, wh[6])

    return c.im


# ==============================================================================
# 8. mo2k-c12-rail-buffer-stop (3x2 = 48x32, Class C)
# Heavy industrial red-and-white striped steel railway end-of-track buffer stop
# with red warning lantern
# ==============================================================================
def gen_rail_buffer_stop() -> Image.Image:
    c = Canvas(48, 32)
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    or_ = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    wd = R["wood"]
    sn = R["stone"]
    pv = R["pavement"]

    # Ground contact shadow & terminal crushed stone ballast bed (x=4..44, y=20..30)
    c.shadow_bar(5, 29, 44, 30, pv[0], pv[1])
    # Ballast gravel silhouette (clustered stones, non-noisy)
    c.rect(6, 22, 41, 28, pv[2])
    c.hline(7, 40, 21, pv[3])
    c.hline(7, 40, 29, pv[0])
    for gx, gy, gc in [
        (8, 23, sn[3]), (9, 23, sn[4]), (18, 24, pv[3]), (19, 24, sn[3]),
        (27, 23, sn[4]), (28, 23, sn[3]), (38, 25, pv[3]), (22, 27, pv[1]),
        (16, 27, sn[3]), (30, 27, pv[1]),
    ]:
        c.set(gx, gy, gc)

    # Heavy Timber Railway Sleepers/Ties across track end (y=23..24 and y=27..28)
    for sy in (23, 27):
        c.rect(7, sy, 40, sy + 1, wd[2])
        c.hline(7, 38, sy, wd[3])
        c.vline(6, sy, sy + 1, wd[0])
        c.vline(41, sy, sy + 1, wd[0])

    # Twin Heavy Steel Running Rails terminating into the buffer frame (x=12..14 and x=33..35, y=19..29)
    for rx in (12, 33):
        c.vline(rx, 19, 29, st[1])
        c.vline(rx + 1, 19, 29, st[5])  # shiny rail crown!
        c.vline(rx + 2, 19, 29, st[2])
        # Rail tie plates
        for sy in (23, 27):
            c.set(rx - 1, sy, kr[1])
            c.set(rx + 3, sy, kr[1])

    # Rear Heavy Steel A-Frame Bracing Struts anchored behind buffer beam (y=8..14)
    for sx in (11, 22, 33):
        # Concrete/steel rear anchor block (y=8..11)
        c.rect(sx, 8, sx + 3, 10, sn[4])
        c.hline(sx, sx + 3, 8, sn[5])
        c.box_outline(sx - 1, 8, sx + 4, 11, st[0], None)
        # Bracing steel girder connecting forward to main buffer beam (y=10..13)
        c.rect(sx, 10, sx + 3, 13, st[2])
        c.vline(sx + 1, 10, 13, st[4])

    # Center Mounted Red End-of-Track Warning Lantern Box (x=20..27, y=2..12)
    c.hline(21, 26, 2, kr[0])
    c.rect(21, 3, 26, 4, st[4])     # 3/4 lantern hood top
    c.hline(21, 25, 3, st[5])
    c.box_outline(20, 4, 27, 11, kr[0], kr[1])
    c.hline(21, 26, 5, kr[2])       # visor brow
    # Glowing crimson circular warning lens!
    c.rect(22, 6, 25, 9, rd[3])
    c.rect(23, 7, 24, 8, rd[5])
    c.set(23, 7, yl[5])             # intense hot filament core!
    c.set(22, 6, rd[4])

    # Main Wide Red-and-White Striped Steel Buffer Beam (x=4..43, y=12..19)
    # 3px 3/4 top steel flange (y=12..14) + 5px red/white striped vertical beam face (y=15..19)
    c.hline(5, 42, 11, st[0])
    c.vline(4, 12, 19, st[0])
    c.vline(43, 12, 19, st[0])

    # Alternating 4px Red & White high-visibility industrial stripes across top & front face!
    for x in range(5, 43):
        stripe_idx = ((x - 5) // 4) % 2
        is_red = (stripe_idx == 0)
        # 3/4 top flange (y=12..13) + 1px crisp front edge (y=14)
        c.set(x, 12, rd[3] if is_red else cw[4])
        c.set(x, 13, rd[4] if is_red else wh[5])
        c.set(x, 14, rd[5] if is_red else wh[6])  # crisp 1px front edge
        # Front vertical channel plate (y=15..18)
        c.set(x, 15, rd[2] if is_red else cw[3])
        c.set(x, 16, rd[3] if is_red else wh[5])
        c.set(x, 17, rd[3] if is_red else wh[5])
        c.set(x, 18, rd[1] if is_red else cw[2])
    c.hline(5, 42, 19, kr[0])  # underside shadow of main beam

    # Rivet bolts at left/right ends of buffer beam
    for rx in (6, 41):
        c.set(rx, 16, st[5])
        c.set(rx, 18, st[2])

    # Twin Heavy Cylindrical Hydraulic Buffer Plungers & Round Impact Pads (x=10..16 and x=31..37, y=17..24)
    for bx in (10, 31):
        # Cast-steel mounting socket & chrome hydraulic piston shaft (y=17..20)
        c.rect(bx + 1, 17, bx + 5, 18, kr[1])
        c.hline(bx + 2, bx + 4, 17, st[3])
        c.rect(bx + 2, 19, bx + 4, 20, st[5])  # shiny piston ram
        c.set(bx + 2, 19, st[6])
        # Heavy convex dark-steel circular buffer impact plate (x=bx..bx+6, y=20..24)
        c.hline(bx + 1, bx + 5, 20, kr[0])
        c.rect(bx + 1, 21, bx + 5, 23, kr[2])
        c.vline(bx, 21, 23, kr[0])
        c.vline(bx + 6, 21, 23, kr[0])
        c.hline(bx + 2, bx + 4, 21, st[4])     # top highlight of round buffer disc
        c.set(bx + 2, 22, st[3])
        c.hline(bx + 1, bx + 5, 24, kr[0])

    return c.im


# ==============================================================================
# 9. mo2k-c12-rail-clock-grand (2x2 = 32x32, Class C)
# Iconic Swiss-rail inspired grand central station double-faced white clock with
# bold black hands and red lollipop second hand
# ==============================================================================
def gen_rail_clock_grand() -> Image.Image:
    c = Canvas(32, 32)
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    rd = R["red"]
    or_ = R["orange"]
    bl = R["blue"]
    nv = R["navy"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Crisp Class C ground contact shadow
    c.shadow_bar(9, 28, 25, 30, pv[0], pv[1])

    # Architectural Concourse Meeting-Point Pedestal Base & Neck (y=21..29)
    # Neck collar & small royal-blue KTX/Station brass crest (y=21..24)
    c.rect(13, 21, 18, 24, st[2])
    c.vline(13, 21, 24, kr[0])
    c.vline(14, 21, 24, st[5])
    c.vline(18, 21, 24, kr[0])
    c.rect(15, 22, 16, 23, bl[3])
    c.set(15, 22, yl[5])

    # Stepped 3/4 Cylindrical/Octagonal Cast-Steel Concourse Plinth (y=25..29)
    c.hline(11, 20, 25, kr[0])
    c.hline(11, 20, 26, st[4])   # upper step 3/4 top
    c.hline(12, 17, 26, st[5])
    c.hline(9, 22, 27, st[5])    # wide lower plinth 3/4 top lip
    c.hline(9, 22, 28, st[2])    # front vertical bevel
    c.hline(9, 22, 29, kr[0])
    c.vline(8, 27, 28, kr[0])
    c.vline(23, 27, 28, kr[0])

    # Double-Faced Brushed-Stainless Clock Drum (3/4 cylinder depth shifted top-right!)
    # Pixel-centered circle sampling for ultra-smooth Swiss railway dial bezel
    cx, cy = 15.0, 11.5
    # 1) Back-face / 3/4 cylindrical stainless drum depth (shifted +1.7x, -0.9y)
    for y in range(1, 23):
        for x in range(4, 28):
            dx_b = (x + 0.5) - (cx + 1.7)
            dy_b = (y + 0.5) - (cy - 0.9)
            db = math.hypot(dx_b, dy_b)
            if db <= 9.3:
                if db >= 8.3:
                    c.set(x, y, kr[0])
                elif x < cx:
                    c.set(x, y, st[5])
                else:
                    c.set(x, y, st[2])

    # Top ornamental finial ring / lug on drum (x=14..16, y=1..2)
    c.hline(14, 16, 1, st[0])
    c.set(15, 2, st[6])

    # 2) Front Brushed-Steel Bezel & Illuminated Crisp White Swiss-Rail Dial
    for y in range(1, 23):
        for x in range(4, 27):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - cy
            d = math.hypot(dx, dy)
            if d <= 9.2:
                if d >= 8.15:
                    c.set(x, y, st[0] if (dx + dy < 0) else kr[0])
                elif d >= 7.1:
                    if dx + dy < -3:
                        c.set(x, y, st[6])
                    elif dx + dy < 3:
                        c.set(x, y, st[4])
                    else:
                        c.set(x, y, st[2])
                else:
                    if d >= 6.2 and (dx < 0 and dy < 0):
                        c.set(x, y, cw[4])
                    elif dx + dy > 5:
                        c.set(x, y, cr[6])
                    else:
                        c.set(x, y, wh[6])

    # 3) Iconic Swiss SBB Railway Dial Chapter Marks (bold dark ink #14121f, ZERO #000000!)
    # 12, 3, 6, 9 bold 2px markers
    c.vline(15, 5, 6, kr[0])   # 12 o'clock
    c.vline(15, 17, 18, kr[0]) # 6 o'clock
    c.hline(9, 10, 12, kr[0])  # 9 o'clock
    c.hline(20, 21, 12, kr[0]) # 3 o'clock
    # Intermediate hour markers (1, 2, 4, 5, 7, 8, 10, 11)
    for tx, ty in [(18, 6), (20, 9), (20, 15), (18, 17), (12, 17), (10, 15), (10, 9), (12, 6)]:
        c.set(tx, ty, kr[2])

    # 4) Bold Dark-Ink Baton Hands (10:10 classic smiling layout)
    # Hour hand pointing to 10 o'clock
    c.line(15, 12, 11, 9, kr[0])
    c.set(12, 10, kr[1])
    # Minute hand pointing to 2 o'clock
    c.line(15, 12, 19, 8, kr[0])
    c.set(18, 9, kr[0])

    # 5) Iconic Red Mondaine Lollipop Second Hand (pointing down-right ~4:30 / 23 sec)
    c.line(14, 11, 18, 15, rd[3])
    # 2x2 glowing red lollipop circle tip!
    c.rect(17, 14, 18, 15, rd[3])
    c.set(17, 14, rd[4])
    c.set(15, 12, rd[3])  # center red cap pin

    return c.im


# ==============================================================================
# 10. mo2k-c12-rail-crossing-gt (3x3 = 48x48, Class C)
# Classic yellow-and-black striped railroad crossing boom barrier with X
# crossbuck sign and twin flashing crimson lights
# ==============================================================================
def gen_rail_crossing_gt() -> Image.Image:
    c = Canvas(48, 48)
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    cn = R["concrete"]
    pv = R["pavement"]

    # Crisp Class C ground contact shadows: main mast base, boom cast shadow on ground, right catch post
    c.shadow_bar(7, 44, 20, 46, pv[0], pv[1])
    c.shadow_bar(19, 45, 42, 46, pv[1], None)  # cast ground shadow of boom arm!
    c.shadow_bar(40, 44, 46, 46, pv[0], pv[1])

    # --- RIGHT CATCH-CRADLE POST (x=41..44, y=31..45) ---
    # Y-fork rest cradle catching the end of the lowered striped boom arm
    c.vline(41, 31, 35, st[4])
    c.vline(44, 31, 35, st[3])
    c.hline(41, 44, 35, st[5])
    # Slim vertical yellow-and-dark post down to concrete foot (y=36..43)
    for py in range(36, 43):
        band_y = ((py - 36) // 2) % 2 == 0
        c.set(42, py, yl[4] if band_y else kr[1])
        c.set(43, py, yl[3] if band_y else kr[0])
    c.rect(40, 43, 45, 44, cn[4])
    c.hline(40, 45, 43, cn[5])
    c.hline(40, 45, 45, cn[1])

    # --- MAIN LEFT CROSSING SIGNAL MAST (x=12..15, y=2..45) ---
    # Top silver warning bell gong dome (x=12..15, y=2..4)
    c.hline(13, 14, 2, st[0])
    c.rect(12, 3, 15, 4, st[5])
    c.set(12, 3, st[6])
    c.set(15, 4, st[2])

    # Mast shaft with yellow & dark-ink hazard stripes (y=5..41)
    for py in range(5, 42):
        is_yl = ((py // 3) % 2 == 0)
        c.set(12, py, kr[0])
        c.set(13, py, yl[5] if is_yl else kr[2])
        c.set(14, py, yl[3] if is_yl else kr[1])
        c.set(15, py, kr[0])

    # Main Concrete & Steel Base Pedestal (x=8..19, y=41..45) — 3/4 top plane!
    c.hline(9, 18, 41, cn[1])
    c.rect(9, 42, 18, 43, cn[5])  # 3/4 concrete top
    c.hline(9, 18, 44, cn[3])     # front bevel
    c.hline(8, 19, 45, cn[0])
    c.vline(8, 42, 44, cn[0])
    c.vline(19, 42, 44, cn[0])
    # Yellow steel base collar
    c.rect(11, 40, 16, 42, yl[4])
    c.hline(11, 16, 40, yl[5])

    # 1) Classic X Crossbuck Sign (x=7..20, y=4..15) — razor-sharp 45-degree diagonal planks!
    # Pass A: 1px dark outline shell around both diagonal planks
    for y in range(4, 16):
        for x in range(7, 21):
            d1 = abs((x - 13.5) - (y - 9.5))
            d2 = abs((x - 13.5) + (y - 9.5))
            rad = max(abs(x - 13.5), abs(y - 9.5))
            if rad <= 5.6 and min(d1, d2) <= 1.85:
                c.set(x, y, kr[0])
    # Pass B: crisp white plank interior with crimson-red chevron tips
    for y in range(5, 15):
        for x in range(8, 20):
            d1 = abs((x - 13.5) - (y - 9.5))
            d2 = abs((x - 13.5) + (y - 9.5))
            rad = max(abs(x - 13.5), abs(y - 9.5))
            if rad <= 4.8 and min(d1, d2) <= 0.95:
                is_tip = rad >= 3.2
                c.set(x, y, (rd[4] if y < 10 else rd[3]) if is_tip else wh[6])
    # Center bolt of X crossbuck
    c.rect(13, 9, 14, 10, st[5])

    # 2) Twin Flashing Crimson Signal Lights on Horizontal Crossarm (x=4..23, y=17..23)
    c.hline(6, 21, 19, kr[1])  # horizontal signal bracket arm
    c.hline(6, 21, 20, kr[0])

    # Left Signal Lamp (x=5..11, y=16..22) — ACTIVE BRIGHT FLASHING CRIMSON!
    c.hline(6, 10, 16, kr[0])      # top visor hood
    c.rect(5, 17, 11, 22, kr[0])   # dark circular target backplate
    c.set(5, 17, None)
    c.set(11, 17, None)
    c.set(5, 22, None)
    c.set(11, 22, None)
    c.rect(6, 18, 10, 21, rd[3])
    c.rect(7, 19, 9, 20, rd[5])
    c.set(8, 19, yl[5])            # dazzling flash core!
    c.set(7, 18, or_[5])

    # Right Signal Lamp (x=16..22, y=16..22) — ALTERNATING DEEP RUBY PHASE
    c.hline(17, 21, 16, kr[0])
    c.rect(16, 17, 22, 22, kr[0])
    c.set(16, 17, None)
    c.set(22, 17, None)
    c.set(16, 22, None)
    c.set(22, 22, None)
    c.rect(17, 18, 21, 21, rd[1])
    c.rect(18, 19, 20, 20, rd[2])
    c.set(18, 19, rd[3])

    # Train-Direction Arrow LED Box on mast (x=10..17, y=24..27)
    c.box_outline(10, 24, 17, 27, kr[0], kr[1])
    # Glowing amber arrow pointing right "-->"
    c.hline(12, 15, 25, or_[5])
    c.set(14, 24, or_[4])
    c.set(14, 26, or_[4])
    c.set(15, 25, yl[5])

    # 3) Motorized Boom Gate Housing (x=10..18, y=29..36) & Left Heavy Counterweight (x=3..9, y=31..36)
    # Counterweight arm & heavy cast-iron yellow/dark weight block on left
    c.rect(3, 31, 8, 36, kr[1])
    c.box_outline(3, 31, 8, 36, kr[0], None)
    c.rect(4, 32, 7, 33, yl[4])    # 3/4 top highlight on counterweight
    c.hline(4, 7, 34, kr[2])
    c.rect(8, 32, 10, 34, st[3])   # counterweight neck bar

    # Motor Gear Housing Box (3px 3/4 yellow top + striped front!)
    c.box_outline(10, 29, 18, 36, yl[0], yl[4])
    c.rect(11, 30, 17, 31, yl[5])  # 3/4 top cap
    c.hline(11, 17, 32, yl[5])     # front upper edge
    c.line(11, 35, 13, 33, kr[1])  # hazard diagonal accent on motor box
    c.line(14, 35, 16, 33, kr[1])

    # 4) Long Horizontal Yellow-and-Dark-Ink Striped Boom Barrier Arm (x=15..45, y=32..34)
    # Plus slim hanging red/white folding warning rods underneath (y=35..38)
    c.hline(16, 45, 31, kr[0])
    c.hline(16, 45, 35, kr[0])
    for bx in range(16, 46):
        is_yl = (((bx - 16) // 4) % 2 == 0)
        c.set(bx, 32, yl[5] if is_yl else kr[2])  # top sun-lit cylinder edge of boom bar
        c.set(bx, 33, yl[4] if is_yl else kr[1])  # mid bar
        c.set(bx, 34, yl[2] if is_yl else kr[0])  # bottom shaded edge
    c.vline(45, 32, 34, rd[4])  # red safety end-cap tip

    # Main pivot hub bolt at x=15..16, y=32..34
    c.rect(14, 32, 16, 34, st[5])
    c.set(15, 33, st[2])

    # Classic hanging red-and-white safety skirt rods & glowing red boom reflectors (x=21..39)
    for rx in (22, 27, 32, 37):
        c.set(rx, 33, rd[4])       # red reflector stud on boom
        c.set(rx, 36, wh[6])       # slim hanging warning rod (open air between rods!)
        c.set(rx, 37, rd[3])
        c.set(rx, 38, wh[5])
    c.hline(22, 37, 38, rd[3])     # thin bottom tie wire connecting hanging skirt rods

    return c.im


SPRITES: list[tuple[str, int, int, str, callable]] = [
    ("mo2k-c12-rail-depart-board", 64, 48, "B", gen_rail_depart_board),
    ("mo2k-c12-rail-ticket-booth", 64, 48, "B", gen_rail_ticket_booth),
    ("mo2k-c12-rail-kiosk-ktx", 32, 48, "B", gen_rail_kiosk_ktx),
    ("mo2k-c12-rail-wait-bench4", 64, 32, "A", gen_rail_wait_bench4),
    ("mo2k-c12-rail-platform-sgn", 48, 48, "C", gen_rail_platform_sgn),
    ("mo2k-c12-rail-ekiben-cart", 48, 32, "C", gen_rail_ekiben_cart),
    ("mo2k-c12-rail-luggage-rack", 48, 48, "C", gen_rail_luggage_rack),
    ("mo2k-c12-rail-buffer-stop", 48, 32, "C", gen_rail_buffer_stop),
    ("mo2k-c12-rail-clock-grand", 32, 32, "C", gen_rail_clock_grand),
    ("mo2k-c12-rail-crossing-gt", 48, 48, "C", gen_rail_crossing_gt),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    """Render a clean labeled 4x nearest-neighbor QA contact sheet (5 cols x 2 rows)."""
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 -- c12_b03 (KTX / Train Station Concourse & Platform 10) [4x QA | fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, w, h, fcls, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card background (neutral mid-grey checkerboard inside sprite box to inspect silhouettes & shadows)
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(42, 44, 58, 255), outline=(72, 76, 96, 255))

        up = im.resize((w * 4, h * 4), resample=Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 22 + (196 - up.height) // 2

        # Subtle 16px*4 = 64px tile grid behind sprite
        for ty in range(0, up.height, 32):
            for tx in range(0, up.width, 32):
                chk = (58, 60, 76, 255) if ((tx // 32 + ty // 32) % 2 == 0) else (50, 52, 66, 255)
                draw.rectangle([sx + tx, sy + ty, sx + min(tx + 31, up.width - 1), sy + min(ty + 31, up.height - 1)], fill=chk)
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(96, 102, 124, 255))

        sheet.alpha_composite(up, (sx, sy))

        short_id = sid.replace("mo2k-c12-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 36), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + cell_h - 21),
            f"{w}x{h}px ({w // 16}x{h // 16}T)  Class {fcls}",
            fill=(160, 192, 224, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = {c[:3] for ramp in R.values() for c in ramp}

    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, w, h, fcls, fn in SPRITES:
        im = fn()
        assert im.size == (w, h), f"{sid}: expected {(w, h)}, got {im.size}"
        px = im.load()
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                assert a in (0, 255), f"{sid}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{sid}: pure black at ({x},{y})"
                    assert (r, g, b) in allowed, f"{sid}: palette violation {(r, g, b)} at ({x},{y})"
        out_p = PIECES_DIR / f"{sid}.png"
        im.save(out_p)
        rendered.append((sid, w, h, fcls, im))
        print(f"Generated {out_p.name} ({w}x{h}, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Wrote 4x QA contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
