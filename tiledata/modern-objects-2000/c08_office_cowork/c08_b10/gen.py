#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c08_b10.

Category: c08_office_cowork (오피스 공조·안전·보관·생활 소품 10종)
Palette:  harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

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

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c08-air-purifier-off (1x3 = 16x48, Class A)
# Tall sleek white commercial office air purifier tower with circular intake
# grille and glowing green air-quality ring
# ---------------------------------------------------------------------------
def gen_air_purifier() -> Path:
    c = Canvas(1, 3)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    KR = R["kuro"]
    GR = R["green"]
    GL = R["glass"]
    PV = R["pavement"]

    # Soft ground contact shadow (strictly under base, no side wall)
    c.hline(3, 12, 46, PV[1])
    c.hline(4, 11, 47, PV[2])

    # Plinth base (y=44..45, x=3..12)
    c.rect(3, 44, 12, 45, ST[2])
    c.hline(4, 10, 44, ST[4])
    c.set(3, 45, ST[1])
    c.set(12, 45, ST[1])

    # Strictly vertical Class A tower silhouette (x=2..13, y=2..43)
    # 3/4 Top plane (y=2..8, 7px deep)
    c.rect(2, 2, 13, 8, W[5])
    c.box_outline(2, 2, 13, 8, CW[0])
    c.set(2, 2, CLEAR)
    c.set(13, 2, CLEAR)
    c.set(3, 2, CW[0])
    c.set(12, 2, CW[0])
    c.hline(3, 11, 3, W[6])  # top-left lit rim

    # Recessed top exhaust grille + glowing green air-quality ring (y=3..7, x=4..11)
    ring_pts = [
        (5, 3), (6, 3), (7, 3), (8, 3), (9, 3), (10, 3),
        (4, 4), (11, 4),
        (4, 5), (11, 5),
        (4, 6), (11, 6),
        (5, 7), (6, 7), (7, 7), (8, 7), (9, 7), (10, 7),
    ]
    for rx, ry in ring_pts:
        c.set(rx, ry, GR[4] if (rx + ry) < 13 else GR[3])
    c.set(5, 3, GR[5])
    c.set(6, 3, GR[5])
    c.set(4, 4, GR[5])
    # Dark turbine vent center inside the glowing green ring
    c.rect(5, 4, 10, 6, KR[2])
    c.hline(6, 9, 5, ST[2])
    c.set(7, 4, ST[3])
    c.set(8, 6, ST[3])

    # Front lip highlight (y=8) & eave shadow (y=9)
    c.hline(3, 12, 8, W[6])
    c.set(2, 8, CW[0])
    c.set(13, 8, CW[0])
    c.hline(3, 12, 9, CW[2])
    c.set(2, 9, CW[0])
    c.set(13, 9, CW[0])

    # Front vertical body (y=10..43, x=2..13) with warm top-left cylindrical shading
    col_shades = {
        2: CW[0],   # left colored outline
        3: CW[4],
        4: W[6],    # left specular highlight band
        5: W[6],
        6: W[5],
        7: W[5],
        8: W[5],
        9: W[4],
        10: CW[3],
        11: CW[3],
        12: CW[2],  # right core shadow
        13: CW[0],  # right colored outline
    }
    for y in range(10, 44):
        for x, col in col_shades.items():
            c.set(x, y, col)
    c.hline(2, 13, 43, CW[0])
    c.hline(3, 12, 42, CW[2])

    # Upper PM2.5 digital display pill (y=12..16, x=5..10)
    c.rect(5, 12, 10, 16, KR[1])
    c.hline(5, 10, 16, CW[3])
    # Glowing green AQI bar + cyan "08" micro digits
    c.hline(6, 9, 13, GR[4])
    c.set(6, 13, GR[5])
    c.set(6, 15, GL[6])
    c.set(7, 15, GL[5])
    c.set(9, 15, GR[5])

    # Middle-upper circular intake medallion (y=19..28, x=4..11)
    for dy in range(-4, 5):
        for dx in range(-4, 4):
            dist2 = (dx + 0.5) ** 2 + (dy + 0.5) ** 2
            px_x = 8 + dx
            px_y = 24 + dy
            if 10.5 <= dist2 <= 16.5:
                c.set(px_x, px_y, CW[1] if dx >= 0 else CW[2])
            elif dist2 < 10.5:
                # Radial intake grille slots
                if (px_x + px_y) % 2 == 0:
                    c.set(px_x, px_y, ST[2] if dist2 > 3.5 else KR[2])
                else:
                    c.set(px_x, px_y, CW[3])
    # Center hub + green status halo
    c.rect(7, 23, 8, 24, W[5])
    c.set(7, 23, GR[4])
    c.set(8, 24, GR[3])

    # Lower micro-perforated 360 intake matrix (y=31..40, x=4..11)
    c.hline(4, 11, 30, CW[3])
    for y in range(31, 41):
        for x in range(4, 12):
            if y % 2 == 1 and (x + (y // 2)) % 2 == 0:
                c.set(x, y, CW[1] if x >= 9 else CW[2])
            elif y % 2 == 0 and (x + y) % 3 == 0:
                c.set(x, y, CW[3])

    return c.save("mo2k-c08-air-purifier-off")


# ---------------------------------------------------------------------------
# 2. mo2k-c08-ac-standing-off (2x3 = 32x48, Class A)
# Modern slim white commercial floor-standing air conditioner with twin
# louvers and subtle cyan temperature display
# ---------------------------------------------------------------------------
def gen_ac_standing() -> Path:
    c = Canvas(2, 3)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    KR = R["kuro"]
    GL = R["glass"]
    TL = R["teal"]
    PV = R["pavement"]

    # Ground shadow at base
    c.hline(4, 28, 46, PV[1])
    c.hline(5, 27, 47, PV[2])

    # Strictly vertical Class A cabinet (x=4..27, y=2..45)
    # 3/4 Top plane (y=2..8, 7px deep!)
    c.rect(4, 2, 27, 8, W[5])
    c.box_outline(4, 2, 27, 8, CW[0])
    c.hline(5, 25, 3, W[6])
    c.vline(5, 3, 7, W[6])
    # Subtle top inspection cover seam & rear vent slot on roof
    c.rect(8, 4, 23, 6, CW[4])
    c.hline(9, 22, 4, CW[2])
    c.hline(9, 22, 6, W[6])

    # Front lip (y=8) + 1px under-eave shadow (y=9)
    c.hline(5, 26, 8, W[6])
    c.hline(5, 26, 9, CW[2])
    c.set(4, 9, CW[0])
    c.set(27, 9, CW[0])

    # Front vertical cabinet (y=10..43, x=4..27)
    for y in range(10, 44):
        c.set(4, y, CW[0])
        c.set(5, y, W[6])
        c.set(6, y, W[6])
        for x in range(7, 23):
            c.set(x, y, W[5])
        c.set(23, y, W[4])
        c.set(24, y, CW[3])
        c.set(25, y, CW[3])
        c.set(26, y, CW[2])
        c.set(27, y, CW[0])

    # Subtle vertical panel seam framing the center face
    c.vline(7, 10, 42, CW[4])
    c.vline(24, 10, 42, CW[2])

    # Twin vertical airflow louvers (left x=8..14, right x=17..23, y=11..25)
    for lx0, lx1 in ((8, 14), (17, 23)):
        c.rect(lx0, 11, lx1, 25, KR[1])
        c.box_outline(lx0, 11, lx1, 25, CW[1])
        c.hline(lx0 + 1, lx1 - 1, 25, W[6])  # bottom inner specular catch
        # Vertical dual-vane blades + horizontal deflector ticks
        c.vline(lx0 + 2, 12, 24, CW[4])
        c.vline(lx0 + 3, 12, 24, W[6])
        c.vline(lx0 + 5, 12, 24, CW[3])
        for hy in (14, 17, 20, 23):
            c.hline(lx0 + 1, lx1 - 1, hy, ST[3])
            c.set(lx0 + 2, hy, GL[5])  # cool air shimmer accent

    # Center black-glass control strip with subtle cyan temperature display ("22°")
    c.rect(9, 27, 22, 33, KR[1])
    c.hline(9, 22, 26, CW[2])
    c.hline(9, 22, 34, W[6])
    # First digit '2' (x=10..12, y=28..32)
    c.hline(10, 12, 28, GL[6])
    c.set(12, 29, GL[6])
    c.hline(10, 12, 30, GL[5])
    c.set(10, 31, GL[6])
    c.hline(10, 12, 32, GL[5])
    # Second digit '2' (x=14..16, y=28..32)
    c.hline(14, 16, 28, GL[6])
    c.set(16, 29, GL[6])
    c.hline(14, 16, 30, GL[5])
    c.set(14, 31, GL[6])
    c.hline(14, 16, 32, GL[5])
    # Degree dot + cool mode LEDs
    c.set(18, 28, GL[6])
    c.set(20, 29, TL[5])
    c.set(21, 29, TL[4])
    c.set(20, 31, ST[4])
    c.set(21, 31, ST[4])

    # Lower return-air intake louvers (y=36..41, x=8..23)
    c.rect(8, 36, 23, 41, CW[3])
    for gy in (36, 38, 40):
        c.hline(8, 23, gy, ST[3])
        c.hline(9, 22, gy + 1, W[5])

    # Heavy commercial plinth base (y=43..45, x=4..27)
    c.rect(4, 43, 27, 45, ST[2])
    c.hline(5, 25, 43, ST[4])
    c.box_outline(4, 43, 27, 45, ST[1])
    c.hline(5, 26, 44, ST[2])

    return c.save("mo2k-c08-ac-standing-off")


# ---------------------------------------------------------------------------
# 3. mo2k-c08-clock-world-wall (3x1 = 48x16, Class B)
# Row of 3 crisp wall-mounted corporate world-time clocks labeled for
# Seoul, London, and New York
# ---------------------------------------------------------------------------
def _draw_tiny_label(c: Canvas, x0: int, y0: int, word: str, fg: tuple[int, int, int, int]) -> None:
    glyphs = {
        "S": ["111", "100", "010", "001", "111"],
        "E": ["111", "100", "110", "100", "111"],
        "L": ["100", "100", "100", "100", "111"],
        "D": ["110", "101", "101", "101", "110"],
        "N": ["101", "111", "111", "101", "101"],
        "Y": ["101", "101", "010", "010", "010"],
        "C": ["111", "100", "100", "100", "111"],
    }
    cx = x0
    for ch in word:
        pat = glyphs[ch]
        for dy, row in enumerate(pat):
            for dx, bit in enumerate(row):
                if bit == "1":
                    c.set(cx + dx, y0 + dy, fg)
        cx += 4


def gen_clock_world_wall() -> Path:
    c = Canvas(3, 1)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    KR = R["kuro"]
    RD = R["red"]
    NV = R["navy"]

    # Three wall-mounted clocks + city nameplates underneath
    # Centers at x = 8, 24, 40; clock y = 0..9 (10x10 round dial), plaque y = 10..15
    specs = [
        # (center_x, label, hand_pixels_dark, sec_pixel)
        (8, "SEL", [(8, 4), (8, 3), (8, 2), (9, 5), (10, 5)], (7, 6)),     # Seoul ~12:15
        (24, "LDN", [(24, 4), (24, 3), (23, 5), (22, 6)], (25, 3)),        # London ~03:00/07:00 offset
        (40, "NYC", [(40, 5), (39, 4), (38, 3), (41, 5), (42, 5)], (40, 7)),  # New York ~10:15
    ]

    for cx, label, hands, sec_pt in specs:
        # Balanced 12x10 round clock (bbox cx-6 .. cx+5, y=0..9) matching plaque width
        for y in range(0, 10):
            for x in range(cx - 6, cx + 6):
                dx = (x - (cx - 0.5)) * 0.92
                dy = (y - 4.5)
                r2 = dx * dx + dy * dy
                if r2 <= 23.5:
                    if r2 >= 14.5:
                        # Thin Class B 1-2px brushed-steel 3/4 bezel
                        if dy < -1.5 and dx < 1.5:
                            c.set(x, y, ST[5])  # top-left rim highlight
                        elif dy < 0:
                            c.set(x, y, ST[3])
                        else:
                            c.set(x, y, ST[1])  # bottom-right rim outline
                    else:
                        # Crisp white clock dial with subtle top bezel inner shadow
                        if dy < -2.3:
                            c.set(x, y, CW[3])
                        elif dx > 2.2 or dy > 2.4:
                            c.set(x, y, W[5])
                        else:
                            c.set(x, y, W[6])

        # Cardinal hour ticks (12, 3, 6, 9)
        c.set(cx, 1, CW[1])
        c.set(cx - 1, 1, CW[1])
        c.set(cx + 3, 4, CW[1])
        c.set(cx - 4, 4, CW[1])
        c.set(cx, 8, CW[1])

        # Hands + center pin + red second hand tip
        for hx, hy in hands:
            c.set(hx, hy, KR[1])
        c.set(cx, 5, KR[0])
        c.set(sec_pt[0], sec_pt[1], RD[3])

        # Corporate dark navy/charcoal city plaque (x = cx-6 .. cx+5, y = 10..15)
        px0, px1 = cx - 6, cx + 5
        c.rect(px0, 10, px1, 15, NV[0])
        c.hline(px0, px1, 10, ST[3])  # thin 1px top plaque rim
        _draw_tiny_label(c, px0 + 1, 11, label, W[6])

    return c.save("mo2k-c08-clock-world-wall")


# ---------------------------------------------------------------------------
# 4. mo2k-c08-aed-wall-cabinet (1x2 = 16x32, Class A)
# Green-and-white wall-mounted emergency AED defibrillator cabinet with
# heart-bolt icon and glass door
# ---------------------------------------------------------------------------
def gen_aed_wall_cabinet() -> Path:
    c = Canvas(1, 2)
    W = R["white"]
    CW = R["coolwhite"]
    GR = R["green"]
    GL = R["glass"]
    RD = R["red"]
    OR = R["orange"]
    YL = R["yellow"]
    ST = R["steel"]
    PV = R["pavement"]

    # Wall drop shadow under cabinet (y=29..30)
    c.hline(3, 13, 29, PV[2])
    c.hline(4, 12, 30, CW[2])

    # Strictly vertical Class A wall box (x=2..13, y=3..28)
    # Top alarm beacon dome sitting on top center (x=6..9, y=1..3)
    c.rect(6, 1, 9, 2, RD[3])
    c.set(6, 1, RD[5])
    c.set(7, 1, RD[4])
    c.set(9, 2, RD[1])

    # 3/4 Top plane (y=3..7, 5px deep parallel rectangle!)
    c.rect(2, 3, 13, 7, GR[3])
    c.box_outline(2, 3, 13, 7, GR[1])
    c.hline(3, 11, 4, GR[4])
    # Re-seat beacon base cleanly on roof
    c.hline(6, 9, 3, RD[2])
    c.set(7, 3, RD[4])

    # Front 1px top lip (y=8) + green emergency header band (y=9..12)
    c.hline(2, 13, 8, GR[5])
    c.set(2, 8, GR[1])
    c.set(13, 8, GR[1])
    c.rect(2, 9, 13, 12, GR[2])
    c.vline(2, 9, 12, GR[1])
    c.vline(13, 9, 12, GR[1])
    # Crisp white first-aid cross (+) + AED header markings (y=9..11)
    c.set(5, 9, W[6])
    c.hline(4, 6, 10, W[6])
    c.set(5, 11, W[6])
    c.hline(8, 11, 10, W[6])
    c.set(8, 11, GR[5])
    c.set(10, 11, GR[5])

    # White steel front door frame (y=13..28, x=2..13)
    c.rect(2, 13, 13, 28, W[5])
    c.box_outline(2, 13, 13, 28, CW[0])
    c.hline(3, 12, 13, CW[2])  # eave shadow under green header
    c.vline(3, 14, 27, W[6])
    c.vline(12, 14, 27, CW[3])

    # Chrome door handle on right frame (x=12, y=20..22)
    c.vline(12, 20, 22, ST[5])
    c.set(12, 22, ST[2])

    # Clear glass viewing window (x=4..11, y=15..26)
    c.rect(4, 15, 11, 26, GL[2])
    c.hline(4, 11, 15, CW[1])
    c.hline(4, 11, 26, W[6])

    # AED defibrillator unit inside glass (x=5..10, y=17..25)
    c.rect(5, 17, 10, 25, GR[3])
    c.hline(6, 9, 16, ST[4])  # top carry handle arch
    c.vline(5, 17, 25, GR[4])
    c.vline(10, 17, 25, GR[1])

    # Bold heart + lightning-bolt icon right in the center (x=5..10, y=18..24)
    heart_pts = [
        (6, 18), (9, 18),
        (5, 19), (6, 19), (7, 19), (8, 19), (9, 19), (10, 19),
        (5, 20), (6, 20), (7, 20), (8, 20), (9, 20), (10, 20),
        (6, 21), (7, 21), (8, 21), (9, 21),
        (7, 22), (8, 22),
    ]
    for hx, hy in heart_pts:
        c.set(hx, hy, W[6])
    # Vivid yellow/red lightning bolt zig-zag across heart
    c.set(8, 18, YL[5])
    c.set(7, 19, RD[3])
    c.set(8, 20, YL[5])
    c.set(7, 20, YL[4])
    c.set(7, 21, RD[3])
    c.set(7, 23, YL[5])

    # Diagonal glass specular glint across window
    c.set(4, 17, GL[6])
    c.set(5, 16, GL[6])
    c.set(10, 24, GL[5])
    c.set(11, 23, GL[5])

    return c.save("mo2k-c08-aed-wall-cabinet")


# ---------------------------------------------------------------------------
# 5. mo2k-c08-fire-ext-stand (1x2 = 16x32, Class C)
# Clean white office safety stand holding a bright crimson fire extinguisher
# and wall safety placard
# ---------------------------------------------------------------------------
def gen_fire_ext_stand() -> Path:
    c = Canvas(1, 2)
    W = R["white"]
    CW = R["coolwhite"]
    RD = R["red"]
    ST = R["steel"]
    KR = R["kuro"]
    YL = R["yellow"]
    OR = R["orange"]
    PV = R["pavement"]

    # 1) Wall safety placard at top (x=4..11, y=2..8)
    c.rect(4, 2, 11, 8, RD[3])
    c.box_outline(4, 2, 11, 8, RD[1])
    c.hline(5, 10, 3, W[6])
    # Mini white extinguisher/flame safety pictogram on placard
    c.vline(7, 4, 7, W[6])
    c.set(8, 4, W[6])
    c.set(9, 6, OR[5])
    c.set(9, 5, YL[5])
    c.hline(5, 10, 9, PV[3])  # tiny wall shadow below sign

    # 2) Soft ground contact shadow (y=29..30)
    c.hline(3, 13, 29, PV[1])
    c.hline(4, 12, 30, PV[2])

    # 3) Clean white office L-stand / cradle base (Class C open safety stand)
    # Upright slim white back-column (x=4..11, y=14..25)
    c.rect(4, 14, 11, 25, W[5])
    c.vline(3, 15, 27, CW[0])
    c.vline(12, 15, 27, CW[0])
    c.hline(4, 11, 14, W[6])
    c.vline(4, 15, 25, W[6])
    c.vline(11, 15, 25, CW[3])

    # 3/4 Base tray cradle (x=3..12, y=25..28)
    c.rect(3, 25, 12, 28, W[5])
    c.box_outline(3, 25, 12, 28, CW[0])
    c.hline(4, 11, 25, CW[3])  # inner tray recess
    c.hline(4, 11, 27, W[6])   # front rim lip highlight
    c.hline(4, 11, 28, CW[1])  # base bottom edge
    # Red safety stripe along front rim of white stand
    c.hline(5, 10, 26, RD[3])

    # 4) Bright crimson cylindrical fire extinguisher (x=5..10, y=11..26)
    # Brass/chrome valve head & squeeze handle (y=11..13)
    c.hline(7, 10, 11, ST[5])  # top lever handle
    c.set(10, 12, ST[3])
    c.rect(7, 12, 8, 13, ST[4])
    c.set(8, 12, YL[5])  # tiny pressure gauge dial

    # Rounded cylinder shoulder (y=14)
    c.hline(6, 9, 14, RD[3])
    c.set(6, 14, RD[5])
    c.set(9, 14, RD[2])

    # Cylinder main body (x=5..10, y=15..26)
    for y in range(15, 27):
        c.set(5, y, RD[2])
        c.set(6, y, RD[5])  # crisp cylindrical left highlight
        c.set(7, y, RD[4])
        c.set(8, y, RD[3])
        c.set(9, y, RD[2])
        c.set(10, y, RD[1])  # dark crimson right cylinder contour
    c.hline(6, 9, 26, RD[1])

    # Crisp white inspection instruction band on cylinder (y=19..21, x=6..9)
    c.rect(6, 19, 9, 21, W[6])
    c.set(9, 19, CW[3])
    c.set(9, 20, CW[3])
    c.set(9, 21, CW[3])
    c.hline(7, 8, 20, RD[3])

    # Black rubber discharge hose & horn clipped down left side (x=4..5, y=13..24)
    c.set(6, 13, KR[2])
    c.set(5, 13, KR[2])
    c.vline(4, 14, 22, KR[1])
    c.rect(4, 22, 5, 24, KR[0])  # flared horn nozzle

    return c.save("mo2k-c08-fire-ext-stand")


# ---------------------------------------------------------------------------
# 6. mo2k-c08-notice-board-off (2x2 = 32x32, Class B)
# Glass-enclosed corporate corridor bulletin board pinned with weekly
# cafeteria menus, club flyers, and memos
# ---------------------------------------------------------------------------
def gen_notice_board() -> Path:
    c = Canvas(2, 2)
    ST = R["steel"]
    CD = R["cedar"]
    CH = R["cha"]
    W = R["white"]
    CW = R["coolwhite"]
    GR = R["green"]
    BL = R["blue"]
    YL = R["yellow"]
    PK = R["pink"]
    OR = R["orange"]
    RD = R["red"]
    GL = R["glass"]
    TL = R["teal"]
    PV = R["pavement"]

    # Subtle corridor wall drop shadow (y=29, x=2..30)
    c.hline(2, 30, 29, PV[2])

    # Class B slim 2px brushed-aluminum 3/4 outer cabinet frame (x=1..30, y=3..28)
    c.rect(1, 3, 30, 28, ST[4])
    c.box_outline(1, 3, 30, 28, ST[1])
    # Slim 1-2px 3/4 top rim bevel (NOT a thick Class A brick roof!)
    c.hline(2, 29, 4, ST[6])
    c.vline(2, 4, 27, ST[5])
    c.vline(29, 5, 27, ST[3])
    c.hline(2, 29, 27, ST[5])

    # Warm corkboard interior (x=3..28, y=5..26)
    for y in range(5, 27):
        for x in range(3, 29):
            # Subtle woven cork grain
            tone = CD[4] if ((x * 3 + y * 5) % 4 != 0) else CD[3]
            if (x + y * 2) % 7 == 0:
                tone = CH[5]
            c.set(x, y, tone)
    # Inner top frame shadow on cork
    c.hline(3, 28, 5, CD[1])
    c.vline(3, 5, 26, CD[2])

    # ---- Left pane notices (x=4..14) ----
    # 1) Weekly Cafeteria Menu sheet (x=4..13, y=7..17)
    c.rect(4, 7, 13, 17, W[6])
    c.hline(4, 13, 18, CD[2])  # paper drop shadow
    c.rect(4, 7, 13, 9, GR[3])  # green "CAFETERIA MENU" header
    c.hline(5, 12, 8, GR[5])
    c.set(8, 7, RD[4])  # red pushpin
    # 5-day menu grid lines
    for my in (11, 13, 15):
        c.hline(5, 12, my, CW[2])
    c.vline(8, 10, 16, CW[3])
    c.set(6, 12, OR[4])
    c.set(10, 14, GR[4])

    # 2) Yellow & Pink sticky memos below menu (y=19..24)
    c.rect(4, 20, 8, 24, YL[5])
    c.hline(4, 8, 20, YL[4])
    c.hline(5, 7, 22, CD[4])
    c.hline(4, 8, 25, CD[2])

    c.rect(10, 19, 14, 24, PK[5])
    c.hline(10, 14, 19, PK[3])
    c.hline(11, 13, 21, PK[3])
    c.hline(11, 12, 23, PK[3])
    c.hline(10, 14, 25, CD[2])

    # ---- Right pane notices (x=17..28) ----
    # 3) Company Running/Hiking Club Flyer poster (x=18..23, y=7..16)
    c.rect(18, 7, 23, 16, BL[5])
    c.rect(18, 7, 23, 10, BL[3])
    c.set(20, 7, YL[5])  # yellow pushpin
    c.rect(19, 11, 22, 13, OR[4])  # graphic badge
    c.set(20, 12, YL[5])
    c.hline(19, 22, 15, BL[2])
    c.hline(18, 23, 17, CD[2])

    # 4) Teal wellness card (x=25..27, y=8..14)
    c.rect(25, 8, 27, 14, TL[5])
    c.hline(25, 27, 8, TL[3])
    c.hline(25, 27, 15, CD[2])

    # 5) Official HR Notice memo with red approval stamp (x=18..27, y=18..25)
    c.rect(18, 18, 27, 25, W[6])
    c.set(22, 18, BL[3])  # blue pin
    c.hline(19, 25, 20, CW[2])
    c.hline(19, 26, 22, CW[2])
    c.hline(19, 23, 24, CW[2])
    c.rect(25, 23, 26, 24, RD[3])  # red corporate seal stamp!

    # ---- Sliding glass door mullion, lock & diagonal glass reflections ----
    c.vline(15, 5, 26, ST[3])
    c.vline(16, 5, 26, ST[5])
    # Keyhole lock at bottom center of sliding glass
    c.rect(15, 24, 16, 25, ST[1])
    c.set(15, 24, ST[6])

    # Crisp diagonal glass sheen streaks across left & right glass panes
    for gx, gy in [
        (5, 10), (6, 9), (7, 8),
        (6, 12), (7, 11), (8, 10),
        (20, 10), (21, 9), (22, 8),
        (23, 21), (24, 20), (25, 19),
    ]:
        c.set(gx, gy, GL[6])

    return c.save("mo2k-c08-notice-board-off")


# ---------------------------------------------------------------------------
# 7. mo2k-c08-desk-vignette-cl (2x1 = 32x16, Class C)
# Overtime office desk clutter vignette: open laptop, tall stacks of stamped
# folders, energy drink can, and desk lamp
# ---------------------------------------------------------------------------
def gen_desk_vignette() -> Path:
    c = Canvas(2, 1)
    W = R["white"]
    CW = R["coolwhite"]
    CR = R["cream"]
    CD = R["cedar"]
    ST = R["steel"]
    KR = R["kuro"]
    GL = R["glass"]
    GR = R["green"]
    BL = R["blue"]
    RD = R["red"]
    YL = R["yellow"]
    PV = R["pavement"]

    # Soft tabletop/ground shadow beneath entire clutter cluster
    c.hline(2, 30, 14, PV[1])
    c.hline(3, 29, 15, PV[2])

    # 1) Tall stacks of stamped folders & A4 paperwork (left: x=1..9, y=3..13)
    # Bottom document stack
    c.rect(1, 7, 8, 13, W[5])
    c.box_outline(1, 7, 8, 13, CW[1])
    # Page-edge striations on front of stack (y=9..12)
    c.hline(2, 7, 9, W[6])
    c.hline(2, 7, 10, CW[3])
    c.hline(2, 7, 11, W[6])
    c.hline(2, 7, 12, CW[3])
    # Colored index tabs sticking out on right of stack
    c.set(9, 9, RD[3])
    c.set(9, 11, BL[4])

    # Upper manila folder & top stamped approval sheet (3/4 top plane y=3..7)
    c.rect(2, 3, 9, 8, CR[5])
    c.box_outline(2, 3, 9, 8, CD[2])
    c.rect(3, 4, 8, 7, W[6])  # top white approval document
    c.hline(4, 6, 5, CW[2])
    # Red urgent approval stamp on top sheet!
    c.rect(6, 5, 7, 6, RD[3])

    # 2) Open glowing laptop in 3/4 view (center: x=11..21, y=2..14)
    # Slim upper display lid (Class B/C thin 1px bezel, x=11..20, y=2..9)
    c.rect(11, 2, 20, 9, KR[1])
    c.hline(11, 20, 2, ST[4])  # 1px top aluminum lid edge
    # Glowing dark-mode analytics/code screen (x=12..19, y=3..8)
    c.rect(12, 3, 19, 8, GL[1])
    c.hline(13, 16, 4, GL[5])
    c.hline(13, 18, 5, GR[4])  # green terminal/chart line
    c.set(17, 4, YL[4])
    c.hline(13, 15, 7, GL[4])
    c.rect(17, 6, 18, 7, RD[4])  # overtime alert chart block

    # Foreshortened 3/4 aluminum keyboard deck (x=10..21, y=10..14)
    c.rect(10, 10, 21, 14, ST[5])
    c.box_outline(10, 10, 21, 14, ST[2])
    c.hline(11, 20, 13, ST[6])  # front palmrest bevel
    # Dark chiclet key matrix (x=12..19, y=10..11) + center trackpad (y=12)
    for kx in range(12, 20):
        c.set(kx, 10, KR[2] if kx % 2 == 0 else KR[1])
        c.set(kx, 11, KR[1] if kx % 2 == 0 else KR[2])
    c.rect(15, 12, 16, 13, ST[4])

    # 3) Tall slim energy drink can (x=22..24, y=8..14)
    c.hline(22, 24, 8, ST[6])  # silver pull-tab top ellipse
    c.rect(22, 9, 24, 13, BL[3])
    c.vline(22, 9, 13, BL[5])  # left specular can glint
    c.vline(24, 9, 13, BL[1])  # right cylinder shadow
    c.set(23, 10, YL[5])       # lightning energy logo!
    c.set(23, 11, GR[4])
    c.hline(22, 24, 14, ST[3])

    # 4) Articulated overtime LED desk lamp (far right: x=25..30, y=1..14)
    # Warm-lit yellow memo pad under lamp + weighted lamp base (x=25..30, y=11..14)
    c.rect(25, 11, 27, 13, YL[5])
    c.set(25, 12, YL[3])
    c.rect(27, 12, 30, 14, KR[2])
    c.hline(28, 29, 12, ST[4])
    c.hline(27, 30, 14, KR[0])
    # Connected slender articulated arm rising right then overhanging left
    c.vline(29, 4, 11, KR[2])
    c.vline(30, 5, 11, KR[1])
    c.set(29, 4, ST[4])
    c.set(28, 4, KR[2])
    c.set(28, 3, KR[2])
    c.set(27, 2, KR[2])
    # Sleek lamp head (x=24..28, y=1..3) casting warm overtime light downward
    c.rect(24, 1, 28, 2, KR[2])
    c.hline(25, 27, 1, ST[5])
    c.hline(24, 27, 3, YL[5])  # glowing warm LED strip!
    c.hline(25, 26, 4, CR[6])  # subtle light emitter bulb core

    return c.save("mo2k-c08-desk-vignette-cl")


# ---------------------------------------------------------------------------
# 8. mo2k-c08-cable-box-power (1x1 = 16x16, Class A)
# Compact matte-black tabletop/floor multi-device USB-C & AC power charging
# tower with subtle green power LED
# ---------------------------------------------------------------------------
def gen_cable_box_power() -> Path:
    c = Canvas(1, 1)
    KR = R["kuro"]
    ST = R["steel"]
    GR = R["green"]
    OR = R["orange"]
    GL = R["glass"]
    PV = R["pavement"]

    # Ground shadow at base (y=14..15)
    c.hline(3, 13, 14, PV[1])
    c.hline(4, 12, 15, PV[2])

    # Braided heavy AC power cord emerging from lower-left (x=1..3, y=12..13)
    c.set(2, 12, KR[2])
    c.set(1, 13, KR[1])
    c.set(2, 13, KR[0])

    # Strictly vertical Class A 1x1 charging tower (x=3..12, y=1..13)
    # 3/4 Top plane (y=1..5, 5px deep >=4px Class A 1x1 requirement!)
    c.rect(3, 1, 12, 5, KR[3])
    c.box_outline(3, 1, 12, 5, KR[1])
    c.hline(4, 10, 2, KR[4])
    # Top power switch + glowing green power LED on top plane
    c.rect(5, 3, 6, 4, ST[4])
    c.set(9, 3, GR[5])
    c.set(10, 3, GR[4])

    # Crisp 1px front top bevel lip (y=5) + front vertical face (y=6..13)
    c.hline(4, 11, 5, KR[5])
    c.rect(3, 6, 12, 13, KR[2])
    c.vline(3, 5, 13, KR[0])
    c.vline(12, 5, 13, KR[0])
    c.hline(3, 12, 13, KR[0])
    c.vline(4, 6, 12, KR[3])  # left matte bevel

    # Row of fast-charge USB-C (cyan) & PD USB-A (orange) ports (y=7)
    c.set(5, 7, OR[4])
    c.set(6, 7, KR[0])
    c.set(8, 7, GL[5])
    c.set(10, 7, GL[5])

    # Twin grounded AC outlet sockets on lower front face (y=9..11)
    for sx in (5, 9):
        c.rect(sx, 9, sx + 1, 11, KR[4])
        c.set(sx, 10, KR[0])
        c.set(sx + 1, 10, KR[0])

    # Subtle front status LED dot
    c.set(7, 12, GR[4])

    return c.save("mo2k-c08-cable-box-power")


# ---------------------------------------------------------------------------
# 9. mo2k-c08-plant-snake-off (1x2 = 16x32, Class C)
# Modern matte-terracotta cylindrical office floor planter holding upright
# sword-shaped green snake-plant leaves
# ---------------------------------------------------------------------------
def gen_plant_snake() -> Path:
    c = Canvas(1, 2)
    AK = R["aka"]
    BR = R["brick"]
    SL = R["soil"]
    FL = R["foliage"]
    GR = R["green"]
    YL = R["yellow"]
    PV = R["pavement"]

    # 1) Soft circular ground shadow (y=29..30, x=3..13)
    c.hline(3, 13, 29, PV[1])
    c.hline(4, 12, 30, PV[2])

    # 2) Matte-terracotta cylindrical planter (x=3..12, y=18..29)
    # 3/4 elliptical top mouth & soil bed (y=18..21)
    c.hline(4, 11, 18, AK[6])
    c.rect(3, 19, 12, 20, SL[1])
    c.hline(5, 10, 19, SL[0])
    c.set(3, 19, AK[6])
    c.set(12, 19, BR[3])
    c.set(3, 20, AK[5])
    c.set(12, 20, BR[2])
    c.hline(4, 11, 21, AK[7])  # bright front elliptical rim lip!

    # Cylindrical terracotta body (y=22..28, x=3..12)
    pot_cols = {
        3: BR[2],   # left colored outline
        4: AK[6],   # warm top-left highlight
        5: AK[6],
        6: AK[5],
        7: AK[5],
        8: AK[4],
        9: BR[4],
        10: BR[3],
        11: BR[2],  # right cylindrical core shadow
        12: BR[1],  # right colored outline
    }
    for y in range(22, 29):
        for x, col in pot_cols.items():
            c.set(x, y, col)
    # Rounded cylinder bottom edge (y=28..29)
    c.set(3, 28, CLEAR)
    c.set(12, 28, CLEAR)
    c.set(4, 28, BR[2])
    c.set(11, 28, BR[1])
    c.hline(5, 10, 29, BR[1])
    c.hline(5, 8, 28, AK[4])

    # 3) Upright sword-shaped Sansevieria (snake-plant) leaves (y=2..20)
    # Back darker sword blades first for layered 3D cluster depth
    # Back-left blade (x=4..5, y=6..19)
    for y in range(7, 20):
        c.set(4, y, FL[3])
        c.set(5, y, FL[2] if y % 3 else FL[1])
    c.set(4, 6, FL[5])

    # Back-right blade (x=10..11, y=5..19)
    for y in range(6, 20):
        c.set(10, y, FL[2] if y % 3 else GR[1])
        c.set(11, y, FL[4])
    c.set(11, 5, FL[5])

    # Outer-left short curving sword leaf (x=2..4, y=11..19)
    for y in range(12, 19):
        bx = 2 if y < 15 else 3
        c.set(bx, y, FL[6])      # variegated yellow-green margin
        c.set(bx + 1, y, FL[4])
    c.set(2, 11, YL[4])

    # Outer-right short sword leaf (x=11..13, y=10..19)
    for y in range(11, 19):
        bx = 12 if y < 15 else 11
        c.set(bx, y, FL[3])
        c.set(bx + 1, y, FL[5])
    c.set(13, 10, FL[6])

    # Center-tall hero sword blade (x=7..9, y=2..20) with variegated margins & dark bands
    c.set(8, 2, YL[4])
    c.set(7, 3, FL[6])
    c.set(8, 3, FL[5])
    for y in range(4, 21):
        c.set(7, y, FL[6] if y < 17 else FL[5])  # bright chartreuse edge
        c.set(8, y, FL[4] if (y % 3 != 0) else GR[2])  # banded snake-plant center
        c.set(9, y, FL[5] if y < 15 else FL[3])

    # Front-left medium sword blade overlapping front center (x=5..7, y=8..20)
    c.set(6, 8, YL[4])
    for y in range(9, 21):
        c.set(5, y, FL[6])
        c.set(6, y, FL[5] if (y % 3 != 1) else FL[3])

    return c.save("mo2k-c08-plant-snake-off")


# ---------------------------------------------------------------------------
# 10. mo2k-c08-moving-box-off (2x2 = 32x32, Class A)
# Stacked open cardboard office moving boxes overflowing with folders,
# a desk mug, keyboard, and small cactus
# ---------------------------------------------------------------------------
def gen_moving_box() -> Path:
    c = Canvas(2, 2)
    CD = R["cedar"]
    CH = R["cha"]
    CR = R["cream"]
    W = R["white"]
    CW = R["coolwhite"]
    BL = R["blue"]
    RD = R["red"]
    OR = R["orange"]
    KR = R["kuro"]
    ST = R["steel"]
    FL = R["foliage"]
    PK = R["pink"]
    AK = R["aka"]
    PV = R["pavement"]

    # Ground shadow beneath stacked boxes (y=30)
    c.hline(3, 29, 30, PV[1])
    c.hline(4, 28, 31, PV[2])

    # ---- Lower closed banker/moving box (Class A strictly vertical: x=2..29, y=19..29) ----
    c.rect(2, 19, 29, 29, CD[5])
    c.box_outline(2, 19, 29, 29, CH[2])
    # Overhanging banker-box lid rim (y=19..20) + shadow under lid (y=21)
    c.rect(2, 19, 29, 20, CD[6])
    c.box_outline(2, 19, 29, 20, CH[2])
    c.hline(3, 27, 19, CR[5])
    c.hline(3, 28, 21, CD[3])
    # Right-side planar shading (strictly vertical, zero protruding isometric wall)
    c.rect(23, 22, 28, 28, CD[4])
    c.vline(3, 22, 28, CD[6])
    # Die-cut dark carry handle slot (center x=14..18, y=23..24)
    c.rect(14, 23, 18, 24, CH[1])
    c.hline(14, 18, 25, CD[6])
    # White shipping / desk-number label on lower left (x=5..11, y=23..27)
    c.rect(5, 23, 11, 27, W[6])
    c.hline(6, 10, 24, RD[3])  # red "FRAGILE" header stripe
    c.hline(6, 9, 26, CW[2])
    # Packing tape strip on right
    c.rect(21, 20, 22, 26, CR[4])

    # ---- Upper open cardboard moving box (Class A strictly vertical: x=4..27, y=7..18) ----
    # 3/4 Open rectangular top mouth (y=7..13, 7px deep!)
    c.rect(4, 7, 27, 13, CH[2])  # dark open interior cavity
    c.box_outline(4, 7, 27, 13, CH[1])
    # Left & right open horizontal top rim flaps (strictly horizontal/vertical edges)
    c.hline(4, 27, 7, CR[5])
    c.vline(4, 7, 13, CD[6])
    c.vline(5, 8, 12, CD[5])
    c.vline(26, 8, 12, CD[4])
    c.vline(27, 7, 13, CH[2])

    # ---- Overflowing desk items inside the 3/4 open box mouth (y=2..12) ----
    # 1) Blue & manila file folders + white documents (left: x=6..11, y=4..12)
    c.rect(6, 5, 9, 12, BL[4])
    c.hline(6, 8, 4, BL[5])  # folder tab
    c.rect(8, 6, 11, 12, CR[5])
    c.rect(9, 5, 11, 11, W[6])
    c.set(10, 7, RD[3])

    # 2) Compact mechanical keyboard sticking upright out of center (x=12..17, y=2..12)
    c.rect(12, 2, 17, 12, KR[1])
    c.box_outline(12, 2, 17, 12, KR[0])
    c.vline(12, 2, 12, KR[3])  # aluminum left bezel edge
    # Realistic horizontal keycap rows + spacebar column + orange ESC key!
    for ky in (3, 5, 7, 9, 11):
        c.hline(13, 15, ky, ST[4])
        c.set(16, ky, ST[3])
    c.vline(16, 5, 9, CW[3])   # vertical spacebar key!
    c.set(13, 3, OR[4])        # orange artisan ESC key!

    # 3) Ceramic red desk coffee mug + pens (center-right: x=18..21, y=7..12)
    c.vline(19, 4, 7, BL[3])   # blue pen sticking out of mug
    c.vline(20, 5, 7, YL_PEN := R["yellow"][4])  # yellow pencil
    c.rect(18, 7, 21, 12, RD[3])
    c.hline(18, 21, 7, W[6])   # white ceramic rim
    c.vline(18, 8, 12, RD[4])  # mug highlight
    c.set(22, 9, RD[4])        # mug handle
    c.set(22, 10, RD[3])

    # 4) Small potted cactus on right side of box (x=23..25, y=4..12)
    # Terracotta mini pot (y=10..12)
    c.rect(23, 10, 25, 12, AK[5])
    c.hline(23, 25, 10, AK[6])
    # Plump ribbed green cactus + tiny pink flower bud on top!
    c.rect(23, 5, 25, 9, FL[4])
    c.vline(23, 6, 9, FL[6])
    c.vline(25, 6, 9, FL[2])
    c.set(22, 7, FL[5])  # little side cactus arm
    c.set(22, 6, FL[6])
    c.set(24, 4, PK[4])  # pink cactus blossom!
    c.set(24, 3, PK[5])

    # ---- Upper box front vertical face + folded-down front cardboard flap (y=13..18) ----
    # Front vertical box body (x=4..27, y=13..18)
    c.rect(4, 13, 27, 18, CD[5])
    c.box_outline(4, 13, 27, 18, CH[2])
    c.rect(22, 14, 26, 17, CD[4])
    # Crisp folded-over front cardboard flap overhanging front face (x=5..26, y=13..15)
    c.hline(5, 26, 13, CR[6])   # bright 1px front rim crease
    c.rect(5, 14, 26, 15, CD[6])
    c.vline(15, 13, 15, CH[3])  # center split between left & right front flaps!
    c.hline(5, 26, 16, CD[3])   # 1px cast shadow under folded front flaps

    return c.save("mo2k-c08-moving-box-off")


# ---------------------------------------------------------------------------
# Labeled 4x QA contact sheet -> preview_4x.png
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c08-air-purifier-off", "1x3 Class A", gen_air_purifier),
    ("mo2k-c08-ac-standing-off", "2x3 Class A", gen_ac_standing),
    ("mo2k-c08-clock-world-wall", "3x1 Class B", gen_clock_world_wall),
    ("mo2k-c08-aed-wall-cabinet", "1x2 Class A", gen_aed_wall_cabinet),
    ("mo2k-c08-fire-ext-stand", "1x2 Class C", gen_fire_ext_stand),
    ("mo2k-c08-notice-board-off", "2x2 Class B", gen_notice_board),
    ("mo2k-c08-desk-vignette-cl", "2x1 Class C", gen_desk_vignette),
    ("mo2k-c08-cable-box-power", "1x1 Class A", gen_cable_box_power),
    ("mo2k-c08-plant-snake-off", "1x2 Class C", gen_plant_snake),
    ("mo2k-c08-moving-box-off", "2x2 Class A", gen_moving_box),
]


def build_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 230
    cell_h = 256
    pad = 16
    header_h = 40
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 12),
        "Modern Objects 2000 - c08_b10 (Office HVAC, Safety, Storage & Clutter 10) [4x Nearest QA]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (pid, meta, p) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(46, 44, 62, 255),
            outline=(84, 82, 104, 255),
        )

        sp = Image.open(p).convert("RGBA")
        up = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)

        # Checkerboard behind sprite to make binary alpha & silhouette clear
        stage_x = cx0 + (cell_w - up.width) // 2
        stage_y = cy0 + 18 + (192 - up.height) // 2
        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (62, 60, 78, 255) if ((bx // 8 + by // 8) % 2 == 0) else (52, 50, 68, 255)
                draw.rectangle(
                    [stage_x + bx, stage_y + by, min(stage_x + bx + 7, stage_x + up.width - 1), min(stage_y + by + 7, stage_y + up.height - 1)],
                    fill=chk,
                )
        sheet.alpha_composite(up, (stage_x, stage_y))

        short = pid.replace("mo2k-c08-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 38), short, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 22), f"{sp.width}x{sp.height}px ({meta})", fill=(164, 172, 190, 255), font=font)

    out = HERE / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    rendered: list[tuple[str, str, Path]] = []
    for pid, meta, fn in ITEMS:
        out = fn()
        rendered.append((pid, meta, out))
        print(f"Wrote {out.relative_to(REPO_ROOT)}")
    sheet = build_preview_4x(rendered)
    print(f"Wrote {sheet.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
