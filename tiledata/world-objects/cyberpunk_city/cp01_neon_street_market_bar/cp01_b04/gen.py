#!/usr/bin/env python3
"""Strict 1-pass generator for cyberpunk_city / cp01_neon_street_market_bar / cp01_b04.

Generates 10 3/4 top-down 16-bit cyberpunk street objects locked to fable-city.json
(pv=0, av=0, pure_black=0) plus a 5x2 4x+1x preview contact sheet (preview_4x.png).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


def _load_ramps() -> tuple[dict[str, list[tuple[int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw["ramps"].items():
        cols = [_hex_to_rgb(x) for x in hexes]
        for c in cols:
            if c == (0, 0, 0):
                raise ValueError(f"Pure black found in ramp {name}")
            allowed.add(c)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = _load_ramps()
RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]


class Canvas:
    """Strict integer-grid binary-alpha pixel canvas locked to ALLOWED_RGB."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGB | None]] = [[None] * w for _ in range(h)]

    def set(self, x: int, y: int, c: RGB | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is not None and c not in ALLOWED_RGB:
                raise ValueError(f"Color {c} not in locked palette")
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGB | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def hline(self, x0: int, x1: int, y: int, c: RGB | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGB | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGB | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: RGB | None) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGB | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def outline_silhouette(self, c: RGB) -> None:
        """Add 4-connected exterior outline on transparent neighbors inside canvas."""
        pts: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is None:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny][nx] is not None:
                            pts.append((x, y))
                            break
        for x, y in pts:
            self.set(x, y, c)

    def save(self, path: Path) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat: list[RGBA] = []
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c is None:
                    flat.append((0, 0, 0, 0))
                else:
                    flat.append((c[0], c[1], c[2], 255))
        im.putdata(flat)
        im.save(path)
        return im


# Shorthand palette aliases (all 100% locked from fable-city.json)
OUT = R["kuro"][0]       # #14121f deep dark-indigo outline
OUT2 = R["navy"][0]      # #0e1030 deep cyber-navy outline
INK = R["ink"][0]        # #1a1226 dark plum-indigo
KURO = R["kuro"]         # 0..7 dark slate -> light slate
STEEL = R["steel"]       # 0..6 dark steel -> bright steel
KAW = R["kawara"]        # 0..7 cool blue-steel
IBU = R["ibushi"]        # 0..7 gunmetal titanium
ASPH = R["asphalt"]      # 0..5 dark asphalt
CW = R["coolwhite"]      # 0..5 chrome / cool LED white
WH = R["white"]          # 0..6 hot LED white
GL = R["glass"]          # 0..6 cyber cyan-blue glass
TEAL = R["teal"]         # 0..5 electric aqua-cyan
BLUE = R["blue"]         # 0..5 transit electric blue
NAVY = R["navy"]         # 0..5 deep screen navy
PINK = R["pink"]         # 0..5 neon magenta-pink
RED = R["red"]           # 0..5 crimson / warning red
ORG = R["orange"]        # 0..5 parcel orange / amber
YEL = R["yellow"]        # 0..5 hazard yellow / bright amber
GRN = R["green"]         # 0..5 neon status green
FOL = R["foliage"]       # 0..6 lime graffiti accent


# ==============================================================================
# 1. cp-w01-st-holo-b.png — 48x64 (3x4, Class A)
# Towering steel street pylon projecting a glowing cyan-pink holographic ad panel
# ==============================================================================
def gen_holo_b() -> Canvas:
    c = Canvas(48, 64)

    # --- Top Gantry Roof (3/4 visible horizontal top plane: y=2..8, x=4..43) ---
    c.rect(6, 2, 41, 2, OUT)
    c.rect(5, 3, 42, 3, KAW[5])
    c.rect(4, 4, 43, 8, KAW[3])
    c.hline(5, 42, 4, KAW[4])
    c.hline(5, 24, 5, KAW[4])
    c.vline(4, 3, 12, OUT)
    c.vline(43, 3, 12, OUT)
    # Front highlight bevel of gantry top plane
    c.hline(5, 42, 8, KAW[5])
    c.hline(6, 20, 8, CW[4])
    # Rooftop cooling vents & twin holo emitter pods
    for vx in (8, 10, 12, 14, 33, 35, 37, 39):
        c.vline(vx, 4, 6, KURO[1])
        c.set(vx + 1, 4, KAW[5])
    # Cyan & pink top capacitor pods + aviation red beacon
    c.rect(17, 4, 20, 6, KURO[1])
    c.rect(18, 4, 19, 5, GL[6])
    c.rect(27, 4, 30, 6, KURO[1])
    c.rect(28, 4, 29, 5, PINK[4])
    c.rect(22, 0, 25, 3, OUT)
    c.rect(23, 1, 24, 2, RED[4])
    c.set(23, 1, WH[6])

    # --- Gantry Front Fascia & Downward Emitter Lenses (y=9..12) ---
    c.rect(5, 9, 42, 11, KAW[1])
    c.hline(5, 42, 9, KAW[2])
    c.hline(4, 43, 12, OUT)
    for lx in (13, 18, 23, 24, 29, 34):
        c.set(lx, 11, GL[5])
        c.set(lx, 12, WH[6])
    for lx in (15, 32):
        c.set(lx, 11, PINK[4])
        c.set(lx, 12, PINK[5])

    # --- Twin Heavy Steel H-Beam Masts (y=13..47) ---
    for y in range(13, 48):
        # Left mast x=4..9
        c.set(4, y, OUT)
        c.set(5, y, STEEL[4])
        c.set(6, y, STEEL[3])
        c.set(7, y, KURO[2])
        c.set(8, y, KURO[1])
        c.set(9, y, OUT)
        # Right mast x=38..43
        c.set(38, y, OUT)
        c.set(39, y, STEEL[3])
        c.set(40, y, KURO[2])
        c.set(41, y, STEEL[2])
        c.set(42, y, KURO[1])
        c.set(43, y, OUT)
    # Bolted cross-clamps & side emitter brackets along masts
    for cy in (17, 25, 33, 41):
        c.rect(3, cy, 9, cy + 1, STEEL[2])
        c.hline(4, 8, cy, STEEL[5])
        c.set(3, cy, OUT)
        c.set(3, cy + 1, OUT)
        c.rect(38, cy, 44, cy + 1, STEEL[2])
        c.hline(39, 43, cy, STEEL[4])
        c.set(44, cy, OUT)
        c.set(44, cy + 1, OUT)
    # Braided orange power cable clamped to left mast (y=27..47)
    for y in range(27, 48):
        cx = 3 if y % 6 != 0 else 4
        c.set(cx, y, ORG[3] if y % 2 == 0 else ORG[4])
        if cx == 3:
            c.set(2, y, OUT)

    # --- Glowing Cyan-Pink Holographic Advertisement Panel (x=11..36, y=14..41) ---
    # Holo background matrix with crisp horizontal scanlines
    for y in range(14, 42):
        bg = GL[1] if (y % 2 == 0) else NAVY[1]
        c.hline(11, 36, y, bg)
    # Glowing neon double border (cyan top/left, magenta-pink bottom/right)
    c.hline(11, 35, 14, GL[6])
    c.vline(11, 14, 39, GL[6])
    c.hline(12, 36, 41, PINK[4])
    c.vline(36, 15, 41, PINK[4])
    c.set(11, 14, WH[6])
    c.set(36, 14, TEAL[5])
    c.set(11, 41, TEAL[5])
    c.set(36, 41, WH[6])
    # Horizontal laser projection beams connecting masts to holo screen
    for by in (16, 28, 39):
        c.set(10, by, GL[5])
        c.set(37, by, PINK[4] if by == 28 else GL[5])
    # Protruding glitch wisps (100% opaque pixel scanlines)
    c.hline(9, 12, 22, PINK[5])
    c.hline(35, 38, 31, GL[6])

    # Holo Artwork Left: Neon Synth-Drink Can / Cyber Capsule (x=13..21, y=17..36)
    c.rect(14, 17, 20, 18, CW[4])
    c.hline(15, 19, 17, WH[6])
    c.rect(13, 19, 21, 35, PINK[2])
    c.vline(14, 19, 35, PINK[4])
    c.vline(15, 19, 35, PINK[5])
    c.vline(20, 19, 35, PINK[1])
    c.hline(14, 20, 36, CW[3])
    # Electric cyan lightning bolt emblem on the holo can
    c.line(18, 21, 15, 27, GL[6])
    c.hline(15, 19, 27, WH[6])
    c.line(19, 27, 16, 33, GL[6])
    c.set(17, 24, WH[6])

    # Holo Artwork Right: Bold Pixel Cyber-Katakana Glyphs & Audio/Wave Bars (x=23..34)
    # Glyph 1 "ネ" inspired cyber rune (x=23..27, y=17..23)
    c.hline(23, 27, 18, GL[6])
    c.line(27, 18, 23, 22, GL[6])
    c.vline(25, 20, 24, WH[6])
    c.set(25, 17, WH[6])
    c.set(27, 22, TEAL[5])
    # Glyph 2 "オ" inspired cyber rune (x=29..34, y=17..23)
    c.hline(29, 34, 19, PINK[5])
    c.vline(32, 17, 24, WH[6])
    c.line(32, 20, 29, 23, PINK[4])
    c.set(34, 17, PINK[5])
    # Equalizer / synth circuit bars (y=26..32)
    bar_heights = [4, 6, 3, 5, 7, 4, 2, 5, 6, 3]
    for idx, bh in enumerate(bar_heights):
        bx = 24 + idx
        c.vline(bx, 33 - bh, 32, TEAL[4] if idx % 2 == 0 else GL[5])
        c.set(bx, 33 - bh, WH[6] if bh >= 6 else GL[6])
    # Bottom-Right Amber Promo Badge (x=23..34, y=35..39)
    c.rect(23, 35, 34, 39, ORG[3])
    c.hline(23, 34, 35, YEL[4])
    for px in (25, 27, 29, 30, 32):
        c.vline(px, 36, 38, YEL[5])
    c.set(26, 36, YEL[5])
    c.set(33, 38, WH[6])

    # --- Lower Projector Crossbar (x=10..37, y=43..46) ---
    c.rect(10, 43, 37, 46, KAW[2])
    c.hline(10, 37, 43, STEEL[4])
    c.hline(10, 37, 46, OUT)
    for lx in (13, 18, 23, 24, 29, 34):
        c.set(lx, 43, GL[6])
        c.set(lx, 44, TEAL[4])

    # --- Heavy 3/4 Street Foundation Plinth (y=47..63, x=2..45) ---
    # Visible 3/4 Top Deck of Plinth (y=47..53)
    c.hline(4, 43, 47, OUT)
    c.rect(3, 48, 44, 53, STEEL[3])
    c.hline(4, 43, 48, STEEL[4])
    c.rect(4, 49, 22, 52, STEEL[4])
    # Subtle cyan/pink holo reflection on plinth top deck
    c.hline(13, 24, 48, GL[4])
    c.hline(25, 34, 48, PINK[3])
    c.hline(15, 32, 49, GL[3])
    # Corner hazard chevron pads on top bevel (y=51..53)
    for hx in range(4, 11):
        c.vline(hx, 51, 52, YEL[4] if (hx % 2 == 0) else KURO[1])
    for hx in range(37, 44):
        c.vline(hx, 51, 52, YEL[4] if (hx % 2 == 1) else KURO[1])
    # Crisp front top-edge highlight of plinth
    c.hline(3, 44, 53, STEEL[5])
    c.hline(4, 24, 53, CW[4])

    # Front Vertical Apron of Plinth (y=54..63)
    c.rect(3, 54, 44, 62, KAW[1])
    c.hline(3, 44, 54, KAW[2])
    c.vline(2, 48, 62, OUT)
    c.vline(45, 48, 62, OUT)
    # Recessed maintenance access hatch (x=15..32, y=55..61)
    c.frame(15, 55, 32, 61, OUT)
    c.rect(16, 56, 31, 60, KURO[2])
    for vy in (57, 59):
        c.hline(18, 26, vy, OUT)
    c.set(29, 57, GRN[4])
    c.set(29, 59, ORG[4])
    # Side anchor bolts & bottom footing
    for bx in (6, 11, 36, 41):
        c.rect(bx, 57, bx + 1, 58, STEEL[4])
        c.set(bx + 1, 58, OUT)
    c.hline(2, 45, 63, OUT)
    for fx in range(4, 12):
        c.set(fx, 62, KURO[2])
    for fx in range(36, 44):
        c.set(fx, 62, KURO[2])

    return c


# ==============================================================================
# 2. cp-w01-st-kiosk.png — 32x48 (2x3, Class A)
# Curved brushed-metal city terminal with glowing transit map and holo top banner
# ==============================================================================
def gen_kiosk() -> Canvas:
    c = Canvas(32, 48)

    # --- Floating Holo Top Banner (x=4..27, y=1..9) ---
    c.rect(5, 1, 26, 9, TEAL[0])
    for y in (3, 5, 7):
        c.hline(5, 26, y, GL[1])
    c.hline(5, 26, 1, GL[6])
    c.hline(5, 26, 9, TEAL[4])
    c.vline(4, 2, 8, GL[6])
    c.vline(27, 2, 8, PINK[4])
    c.set(5, 1, WH[6])
    c.set(26, 1, PINK[5])
    # "[i] METRO" pixel icon & glyphs inside holo banner
    c.rect(7, 3, 10, 7, GL[4])
    c.set(8, 4, WH[6])
    c.vline(8, 6, 7, WH[6])
    for gx in (13, 15, 17, 20, 22, 24):
        c.vline(gx, 4, 7, WH[6] if gx < 19 else PINK[5])
    c.hline(13, 17, 4, GL[6])
    c.hline(20, 24, 5, PINK[4])

    # Emitter pins mounting holo banner to curved hood
    c.vline(10, 10, 11, CW[4])
    c.vline(21, 10, 11, CW[3])
    c.set(9, 10, OUT)
    c.set(11, 10, OUT)
    c.set(20, 10, OUT)
    c.set(22, 10, OUT)

    # --- Curved Brushed-Metal Terminal Body (x=4..27, y=11..46) ---
    # 3/4 Curved Top Hood Plane (y=11..18)
    c.hline(7, 24, 11, OUT)
    c.hline(6, 25, 12, CW[4])
    c.set(5, 12, OUT)
    c.set(26, 12, OUT)
    c.rect(5, 13, 26, 18, STEEL[4])
    c.rect(5, 13, 16, 17, STEEL[5])
    c.rect(7, 13, 13, 16, CW[4])
    c.vline(25, 13, 17, STEEL[3])
    c.vline(26, 13, 17, STEEL[2])
    # Antenna / GPS sensor puck on top plane
    c.rect(14, 14, 17, 15, KURO[1])
    c.hline(15, 16, 14, TEAL[5])
    # Crisp front overhang lip of curved top hood
    c.hline(5, 26, 18, CW[5])
    c.hline(19, 26, 18, STEEL[5])

    # Outer side walls of brushed terminal (y=13..44)
    c.vline(4, 13, 44, OUT)
    c.vline(27, 13, 44, OUT)
    for y in range(19, 34):
        c.set(5, y, IBU[5])
        c.set(6, y, IBU[4])
        c.set(25, y, IBU[3])
        c.set(26, y, IBU[2])

    # --- Recessed Glowing Transit Map Touchscreen (x=7..24, y=19..32) ---
    c.frame(7, 19, 24, 32, OUT)
    c.rect(8, 20, 23, 31, NAVY[0])
    # Subtle urban grid & cyber river on map
    for gx in (11, 15, 19):
        c.vline(gx, 20, 31, NAVY[1])
    for gy in (23, 27, 30):
        c.hline(8, 23, gy, NAVY[1])
    c.line(8, 29, 23, 21, GL[2])
    # Cyan Trunk Transit Line
    c.hline(9, 18, 25, GL[6])
    c.vline(18, 21, 25, GL[6])
    c.hline(18, 22, 21, TEAL[5])
    # Magenta Loop Line
    c.frame(11, 22, 20, 29, PINK[4])
    # Amber Express Diagonal
    c.line(9, 21, 21, 30, ORG[4])
    # Station transfer dots & "YOU ARE HERE" marker
    for sx, sy in ((11, 25), (18, 25), (20, 22), (11, 29)):
        c.set(sx, sy, WH[6])
    c.set(15, 25, YEL[5])
    c.set(15, 24, RED[4])

    # --- 3/4 Sloped Control Shelf (y=33..36, x=5..26) ---
    c.rect(5, 33, 26, 35, STEEL[4])
    c.hline(5, 18, 33, STEEL[5])
    c.hline(5, 26, 36, CW[4])
    # Glowing cyan NFC tap pad, trackball & ticket slot
    c.rect(7, 34, 10, 35, TEAL[4])
    c.set(8, 34, GL[6])
    c.rect(13, 34, 16, 35, KURO[2])
    c.set(14, 34, CW[5])
    c.hline(19, 23, 35, OUT)
    c.set(24, 34, ORG[4])

    # --- Brushed-Metal Lower Pedestal & Plinth (y=37..47) ---
    for y in range(37, 44):
        for x in range(5, 27):
            col = IBU[4] if x < 12 else (IBU[3] if x < 21 else IBU[2])
            if x in (9, 16, 22):
                col = KURO[2]
            c.set(x, y, col)
    # Cyber-orange transit stripe across pedestal
    c.hline(5, 26, 39, ORG[4])
    c.hline(5, 15, 39, ORG[5])
    c.hline(5, 26, 40, ORG[3])
    # Speaker / vent louvers
    c.hline(11, 14, 42, OUT)
    c.hline(17, 20, 42, OUT)

    # 3/4 Grounded Floor Plinth (x=3..28, y=44..47)
    c.set(3, 44, OUT)
    c.set(28, 44, OUT)
    c.hline(4, 27, 44, STEEL[4])
    c.rect(3, 45, 28, 46, KURO[1])
    c.vline(3, 45, 46, OUT)
    c.vline(28, 45, 46, OUT)
    c.set(6, 45, STEEL[4])
    c.set(25, 45, STEEL[3])
    c.hline(3, 28, 47, OUT)

    return c


# ==============================================================================
# 3. cp-w01-st-lamp.png — 16x48 (1x3, Class A)
# Sleek dark-steel streetlamp arching with crisp white-cyan LED bar and cables
# ==============================================================================
def gen_lamp() -> Canvas:
    c = Canvas(16, 48)

    # --- Arching Cantilever Hood (3/4 visible top plane: y=1..6, x=2..14) ---
    c.hline(4, 12, 1, OUT)
    c.hline(3, 13, 2, KAW[5])
    c.set(2, 2, OUT)
    c.set(14, 2, OUT)
    c.rect(2, 3, 14, 6, KAW[3])
    c.hline(3, 11, 3, KAW[5])
    c.hline(3, 13, 4, KAW[4])
    c.vline(1, 3, 9, OUT)
    c.vline(15, 3, 8, OUT)
    # Photocell sensor node & cooling fins on top plane
    c.set(7, 3, TEAL[4])
    c.set(8, 3, GL[6])
    for rx in (10, 12):
        c.vline(rx, 3, 5, KURO[1])
    # Front highlight bevel of hood
    c.hline(4, 14, 6, KAW[5])

    # --- Crisp White-Cyan LED Luminaire Bar (y=7..9, x=5..14) ---
    c.rect(5, 7, 14, 8, WH[6])
    c.hline(6, 14, 7, CW[5])
    c.set(5, 7, GL[6])
    c.set(14, 8, GL[6])
    c.hline(5, 14, 9, GL[5])
    c.hline(7, 13, 9, GL[6])
    c.set(15, 9, OUT)
    c.hline(6, 14, 10, TEAL[3])

    # --- Sleek Dark-Steel Vertical Mast (x=2..6, y=7..37) ---
    for y in range(7, 38):
        c.set(2, y, OUT)
        c.set(3, y, KAW[4])
        c.set(4, y, KAW[2])
        c.set(5, y, KURO[1])
        c.set(6, y, OUT)
    # Arch inner gusset transition (y=7..12, x=5..8)
    c.rect(5, 7, 7, 10, KAW[2])
    c.set(7, 11, OUT)
    c.set(8, 10, OUT)
    # Embedded narrow cyan status LED strip along mast
    for y in range(13, 21):
        c.set(4, y, GL[6] if y < 17 else GL[5])
    for y in range(25, 32):
        c.set(4, y, TEAL[4])

    # --- Tensioned / Slack Cyber Power Cables under Arch (y=10..22) ---
    cable1 = [(12, 10), (12, 12), (11, 14), (10, 16), (9, 18), (8, 20), (7, 21)]
    cable2 = [(9, 10), (9, 12), (8, 14), (7, 16), (7, 17)]
    for cx, cy in cable1:
        c.set(cx, cy, KURO[1])
        if c.get(cx + 1, cy) is None:
            c.set(cx + 1, cy, KAW[2])
    for cx, cy in cable2:
        c.set(cx, cy, STEEL[2])
    # Tiny amber warning cable tag
    c.rect(10, 14, 11, 15, ORG[4])
    c.set(10, 14, YEL[5])

    # Reinforced mast collar clamps (y=21..23, y=32..34)
    for cy in (21, 32):
        c.rect(1, cy, 7, cy + 2, KAW[2])
        c.hline(2, 6, cy, STEEL[5])
        c.vline(1, cy, cy + 2, OUT)
        c.vline(7, cy, cy + 2, OUT)

    # --- 3/4 Stepped Street Transformer Base (x=1..10, y=38..47) ---
    # Top bevel of base (y=38..40)
    c.hline(2, 9, 38, OUT)
    c.rect(2, 39, 9, 40, STEEL[4])
    c.hline(2, 7, 39, STEEL[5])
    c.vline(1, 39, 46, OUT)
    c.vline(10, 39, 46, OUT)
    # Front transformer box (y=41..44)
    c.rect(2, 41, 9, 44, KAW[1])
    c.hline(2, 9, 41, KAW[2])
    for hx in range(2, 10):
        c.set(hx, 43, YEL[4] if (hx % 2 == 0) else KURO[1])
    c.set(7, 41, PINK[4])
    # Wide bolted floor flange (y=45..47)
    c.rect(1, 45, 10, 46, STEEL[3])
    c.set(0, 45, OUT)
    c.set(0, 46, OUT)
    c.set(11, 45, OUT)
    c.set(11, 46, OUT)
    c.set(2, 45, STEEL[5])
    c.set(9, 45, STEEL[4])
    c.hline(0, 11, 47, OUT)

    return c


# ==============================================================================
# 4. cp-w01-st-phone.png — 32x48 (2x3, Class A)
# Weathered plexiglass street comm-booth with glowing video handset and stickers
# ==============================================================================
def gen_phone() -> Canvas:
    c = Canvas(32, 48)

    # --- Rooftop Neon "COMM" Lightbox (x=7..24, y=1..5) ---
    c.frame(7, 1, 24, 5, OUT)
    c.hline(8, 23, 1, STEEL[4])
    c.rect(8, 2, 23, 4, PINK[1])
    # Glowing pixel glyphs in sign
    for gx in (9, 10, 13, 15, 17, 19, 22):
        c.vline(gx, 2, 4, PINK[5] if gx < 18 else GL[6])
    c.set(10, 3, PINK[1])
    c.set(14, 2, WH[6])
    c.set(14, 4, PINK[5])
    c.set(18, 2, WH[6])
    c.set(21, 3, GL[6])

    # --- 3/4 Booth Roof Canopy (visible top plane: y=5..9, x=2..29) ---
    c.hline(3, 28, 5, OUT)
    c.rect(3, 6, 28, 9, KAW[3])
    c.rect(4, 6, 18, 8, KAW[4])
    # Weathered grime patches on roof
    c.rect(19, 7, 23, 8, IBU[2])
    c.set(8, 7, IBU[3])
    c.hline(3, 28, 9, KAW[5])
    # Overhang fascia & interior ceiling LED glow (y=10..11)
    c.rect(3, 10, 28, 11, KAW[1])
    c.hline(6, 25, 11, GL[6])
    c.hline(10, 21, 11, WH[5])
    c.vline(2, 6, 11, OUT)
    c.vline(29, 6, 11, OUT)

    # --- Booth Structural Pillars & Interior Comm Bay (y=12..42) ---
    for y in range(12, 43):
        # Left front steel pillar x=3..5
        c.set(3, y, OUT)
        c.set(4, y, KAW[4])
        c.set(5, y, KAW[2])
        # Right corner mullion x=22 & right back pillar x=26..28
        c.set(22, y, KAW[2])
        c.set(26, y, KAW[3])
        c.set(27, y, KAW[1])
        c.set(28, y, OUT)

    # Interior dark back panel (x=6..21, y=12..31) & right plexiglass pane (x=23..25)
    c.rect(6, 12, 21, 31, KURO[1])
    c.rect(23, 12, 25, 41, GL[2])
    c.vline(23, 12, 30, GL[3])

    # --- Glowing Video Screen inside Booth (x=10..20, y=14..23) ---
    c.frame(10, 14, 20, 23, OUT)
    c.rect(11, 15, 19, 22, GL[2])
    for sy in (16, 18, 20):
        c.hline(11, 19, sy, GL[3])
    # Caller pixel avatar silhouette + live pink call bar
    c.rect(14, 16, 16, 18, GL[6])
    c.set(15, 16, WH[6])
    c.rect(13, 19, 17, 21, TEAL[4])
    c.hline(11, 19, 22, PINK[4])

    # --- Glowing Amber Video Handset & Armored Cord (x=6..9, y=16..30) ---
    c.rect(6, 16, 9, 24, KURO[2])
    c.rect(7, 17, 8, 23, ORG[4])
    c.set(7, 17, YEL[5])
    c.set(7, 23, ORG[5])
    # Coiled metal cord hanging below handset
    for cy, cx in ((25, 7), (26, 8), (27, 7), (28, 8), (29, 9), (28, 10)):
        c.set(cx, cy, STEEL[4])

    # --- Interior Cred-Chip Keypad & Angled Shelf (x=10..20, y=25..30) ---
    c.rect(10, 25, 20, 28, KURO[2])
    for kx in (12, 14, 16):
        for ky in (26, 27):
            c.set(kx, ky, TEAL[4])
    c.rect(18, 26, 19, 27, YEL[4])
    c.hline(6, 21, 29, STEEL[4])
    c.hline(6, 21, 30, STEEL[2])

    # --- Horizontal Mid-Rail & Lower Weathered Plexiglass (y=31..41) ---
    c.hline(4, 27, 31, KAW[4])
    c.hline(4, 27, 32, OUT)
    c.rect(6, 33, 21, 41, GL[1])
    for y in range(33, 42):
        for x in range(6, 22):
            if (x + y) % 5 == 0:
                c.set(x, y, ASPH[2])

    # Diagonal specular plexiglass glare streaks
    c.line(23, 16, 25, 14, GL[5])
    c.line(23, 29, 25, 27, GL[5])
    c.line(7, 38, 10, 35, GL[4])
    c.line(18, 14, 20, 12, GL[6])

    # --- Graffiti Stickers slapped on Plexiglass ---
    # 1) Hot-pink punk tag on mid-right glass (x=17..21, y=27..30)
    c.rect(17, 27, 21, 30, PINK[4])
    c.hline(17, 20, 27, PINK[5])
    c.set(18, 28, INK)
    c.set(20, 29, WH[5])
    # 2) Lime-green sticker on lower-left glass (x=7..11, y=34..37)
    c.rect(7, 34, 11, 37, FOL[5])
    c.hline(7, 10, 34, FOL[6])
    c.line(8, 36, 10, 35, GRN[1])
    # 3) Yellow hazard/smiley decal on side glass (x=23..25, y=21..24)
    c.rect(23, 21, 25, 24, YEL[4])
    c.set(23, 21, YEL[5])
    c.set(24, 23, ORG[2])
    # 4) Peeling white barcode flyer on lower glass (x=14..19, y=36..39)
    c.rect(14, 36, 19, 39, WH[4])
    c.set(19, 36, GL[1])  # peeled corner
    for bx in (15, 17):
        c.vline(bx, 37, 38, KURO[2])

    # --- 3/4 Booth Grated Floor Sill & Base Plinth (x=2..29, y=42..47) ---
    c.hline(6, 25, 42, STEEL[3])
    for gx in range(7, 25, 2):
        c.set(gx, 43, KURO[1])
        c.set(gx + 1, 43, STEEL[2])
    c.hline(3, 28, 44, KAW[4])
    c.rect(3, 45, 28, 46, KAW[1])
    c.vline(2, 44, 46, OUT)
    c.vline(29, 44, 46, OUT)
    c.hline(2, 29, 47, OUT)

    return c


# ==============================================================================
# 5. cp-w01-st-mail.png — 48x48 (3x3, Class A)
# Bank of modular orange-and-grey automated parcel lockers with glowing keypad
# ==============================================================================
def gen_mail() -> Canvas:
    c = Canvas(48, 48)

    # --- 3/4 Top Roof Deck with Drone Drop Hatch (y=3..14, x=2..45) ---
    c.hline(4, 43, 3, OUT)
    c.rect(3, 4, 44, 5, STEEL[4])
    c.set(3, 4, OUT)
    c.set(44, 4, OUT)
    c.rect(3, 5, 44, 14, STEEL[4])
    c.rect(4, 5, 17, 13, STEEL[5])
    c.vline(15, 4, 13, STEEL[2])
    c.vline(32, 4, 13, STEEL[2])
    c.vline(2, 5, 46, OUT)
    c.vline(45, 5, 46, OUT)
    # Crisp front top-edge highlight bevel at y=14
    c.hline(3, 44, 14, CW[4])
    c.hline(3, 22, 14, CW[5])

    # Central Drone Landing & Drop Chute Pad on Roof (x=17..30, y=5..12)
    c.frame(17, 5, 30, 12, OUT)
    c.rect(18, 6, 29, 11, ASPH[1])
    c.hline(18, 29, 8, OUT)  # split hatch doors
    # Hazard chevron ticks around drone pad
    for hx in range(19, 29, 2):
        c.set(hx, 5, YEL[4])
        c.set(hx + 1, 5, ORG[3])
        c.set(hx, 12, ORG[4])
        c.set(hx + 1, 12, KURO[1])
    # Pixel "H" landing mark + 4 glowing cyan corner beacons
    c.vline(22, 7, 10, CW[4])
    c.vline(25, 7, 10, CW[4])
    c.hline(22, 25, 9, CW[4])
    for bx, by in ((17, 5), (30, 5), (17, 12), (30, 12)):
        c.set(bx, by, GL[6])

    # --- Front Bank of Modular Orange & Grey Parcel Lockers (y=15..43) ---
    c.rect(3, 15, 44, 43, KURO[1])
    # Top brand header strip
    c.hline(3, 44, 15, ORG[5])
    c.hline(3, 44, 16, ORG[3])
    c.hline(3, 44, 17, OUT)

    def draw_door(x0: int, y0: int, x1: int, y1: int, orange: bool, led: RGB) -> None:
        if orange:
            fill, hi, sh = ORG[3], ORG[4], ORG[1]
            c.rect(x0, y0, x1, y1, fill)
            c.hline(x0, x1 - 1, y0, ORG[5])
            c.vline(x0, y0, y1 - 1, hi)
        else:
            fill, hi, sh = IBU[3], IBU[5], IBU[1]
            c.rect(x0, y0, x1, y1, fill)
            c.hline(x0, x1 - 1, y0, hi)
            c.vline(x0, y0, y1 - 1, IBU[4])
        c.hline(x0 + 1, x1, y1, sh)
        c.vline(x1, y0 + 1, y1, sh)
        # Latch & occupancy LED
        my = (y0 + y1) // 2
        c.set(x1 - 1, my, OUT)
        c.set(x1 - 1, y0 + 1, led)

    # Col 1 (x=4..12): 4 stacked small orange parcel doors
    draw_door(4, 18, 12, 22, True, GRN[4])
    draw_door(4, 24, 12, 28, True, RED[4])
    draw_door(4, 30, 12, 35, True, GRN[4])
    draw_door(4, 37, 12, 42, True, ORG[5])

    # Col 2 (x=14..21): 2 medium grey doors + 1 tall orange door with barcode
    draw_door(14, 18, 21, 24, False, GRN[4])
    draw_door(14, 26, 21, 32, False, GL[5])
    draw_door(14, 34, 21, 42, True, RED[4])
    c.rect(15, 36, 18, 37, WH[5])  # shipping label sticker

    # Col 3 (x=23..32): Central Smart Kiosk Terminal + lower grey locker
    c.rect(23, 18, 32, 32, KURO[0])
    c.frame(23, 18, 32, 32, STEEL[2])
    c.hline(25, 30, 18, GL[6])  # overhead kiosk light
    # Glowing cyan touchscreen (x=24..31, y=20..25)
    c.rect(24, 20, 31, 25, GL[3])
    c.hline(24, 31, 20, GL[5])
    c.rect(25, 21, 27, 23, WH[6])  # parcel icon
    c.hline(29, 30, 21, GL[6])
    c.hline(29, 30, 23, PINK[4])
    # Backlit keypad & magenta QR laser slot (y=27..31)
    for kx in (25, 27, 29):
        c.set(kx, 27, TEAL[5])
        c.set(kx, 29, YEL[4])
    c.hline(25, 30, 31, PINK[5])
    # Lower door under kiosk
    draw_door(23, 34, 32, 42, False, GRN[4])

    # Col 4 (x=34..43): 1 large orange drone-cargo door + 1 large grey armored door
    draw_door(34, 18, 43, 29, True, TEAL[5])
    # Drone-parcel stencil icon on large orange door
    c.rect(36, 22, 39, 25, ORG[5])
    c.hline(35, 40, 21, WH[5])
    draw_door(34, 31, 43, 42, False, ORG[4])
    # Hazard chevron sticker on bottom right door
    for hx in range(35, 42):
        c.set(hx, 40, YEL[4] if (hx % 2 == 0) else KURO[1])

    # --- Heavy Plinth Base & Leveling Feet (y=44..47) ---
    c.hline(3, 44, 44, OUT)
    c.rect(3, 45, 44, 46, KURO[2])
    for lx in (8, 18, 28, 38):
        c.set(lx, 45, GL[5])
    c.hline(2, 45, 47, OUT)

    return c


# ==============================================================================
# 6. cp-w01-st-bench.png — 48x16 (3x1, Class A)
# Perforated metal cyberpunk street bench with cyan LED under-strip
# ==============================================================================
def gen_bench() -> Canvas:
    c = Canvas(48, 16)

    # --- Sculpted Low Brushed-Chrome Backrest Rail (x=2..45, y=1..4) ---
    c.hline(3, 44, 1, OUT)
    c.hline(3, 44, 2, CW[5])
    c.hline(3, 22, 2, WH[5])
    c.hline(3, 44, 3, STEEL[4])
    c.set(2, 2, OUT)
    c.set(2, 3, OUT)
    c.set(45, 2, OUT)
    c.set(45, 3, OUT)
    # Recessed gap between backrest rail and seat plane (y=4)
    c.hline(3, 44, 4, OUT)
    for sx in (4, 5, 16, 17, 30, 31, 42, 43):
        c.set(sx, 2, STEEL[5])
        c.set(sx, 3, KAW[3])
        c.set(sx, 4, KAW[2])

    # --- 3/4 Perforated Stainless Seat Deck (x=1..46, y=5..10) ---
    c.vline(1, 5, 11, OUT)
    c.vline(46, 5, 11, OUT)
    # Heavy cast dark-steel end frames (x=2..4 and x=43..45)
    c.rect(2, 5, 4, 10, KAW[3])
    c.vline(2, 5, 9, KAW[5])
    c.rect(43, 5, 45, 10, KAW[2])
    c.vline(43, 5, 9, KAW[4])

    # Three perforated stainless seating bays: (5..15), (18..29), (32..42)
    bays = ((5, 15), (18, 29), (32, 42))
    for bx0, bx1 in bays:
        c.rect(bx0, 5, bx1, 9, STEEL[5])
        c.hline(bx0, bx1, 5, CW[3])
        c.hline(bx0, bx1, 9, CW[4])
        # Perforated metal dot matrix
        for py in (6, 8):
            for px in range(bx0 + 1, bx1, 2):
                c.set(px, py, KURO[1])
                if px + 1 < bx1:
                    c.set(px + 1, py, STEEL[4])
        for px in range(bx0 + 2, bx1, 2):
            c.set(px, 7, STEEL[2])

    # Anti-sleep brushed chrome center armrests (x=16..17, x=30..31)
    for ax in (16, 30):
        c.rect(ax, 5, ax + 1, 10, CW[4])
        c.vline(ax, 5, 9, WH[5])
        c.vline(ax + 1, 5, 9, STEEL[3])

    # Crisp rolled front lip of seat plane (y=10)
    c.hline(2, 45, 10, CW[5])
    for ax in (2, 3, 4, 43, 44, 45):
        c.set(ax, 10, KAW[4])

    # --- Glowing Cyan LED Under-Strip & Pedestal Legs (y=11..15) ---
    c.hline(2, 45, 11, GL[2])
    for lx in range(5, 43):
        c.set(lx, 11, WH[6] if (lx % 6 in (2, 3)) else (GL[6] if lx % 2 == 0 else TEAL[5]))
    # Cyan under-chassis glow rim at y=12
    c.hline(8, 21, 12, TEAL[2])
    c.hline(26, 39, 12, TEAL[2])
    c.hline(8, 21, 13, OUT2)
    c.hline(26, 39, 13, OUT2)

    # Three heavy dark-steel support legs: left (3..7), center (22..25), right (40..44)
    for lx0, lx1 in ((3, 7), (22, 25), (40, 44)):
        c.rect(lx0, 11, lx1, 14, KAW[2])
        c.vline(lx0, 11, 14, OUT)
        c.vline(lx1, 11, 14, OUT)
        if lx1 - lx0 >= 3:
            c.vline(lx0 + 1, 12, 14, KAW[4])
            c.set(lx0 + 2, 12, GL[4])  # cyan reflection on leg
        c.hline(lx0, lx1, 15, OUT)

    return c


# ==============================================================================
# 7. cp-w01-st-trash.png — 32x32 (2x2, Class A)
# Dual-bin chrome cyber waste unit with status LEDs and holographic recycle icon
# ==============================================================================
def gen_trash() -> Canvas:
    c = Canvas(32, 32)

    # --- Floating Holographic Recycle Icon above Center Seam (x=11..20, y=0..6) ---
    c.rect(12, 1, 19, 5, GRN[0])
    # Top vertex + triangular neon green/cyan recycle loop
    c.hline(14, 17, 1, GRN[5])
    c.set(15, 1, WH[6])
    c.line(12, 4, 14, 2, TEAL[5])
    c.line(17, 2, 19, 4, GRN[5])
    c.hline(13, 18, 5, GL[6])
    c.set(12, 4, WH[6])
    c.set(19, 4, WH[6])
    # Tight dark outline around floating holo emblem
    for hx in range(13, 19):
        if c.get(hx, 0) is None:
            c.set(hx, 0, OUT2)
        if c.get(hx, 6) is None:
            c.set(hx, 6, OUT2)
    for hy in range(1, 6):
        c.set(11, hy, OUT2)
        c.set(20, hy, OUT2)

    # --- Dual-Bin 3/4 Sloped Chrome Top Hoods (x=2..29, y=7..14) ---
    c.hline(4, 27, 7, OUT)
    c.set(3, 8, OUT)
    c.set(28, 8, OUT)
    c.vline(2, 9, 30, OUT)
    c.vline(29, 9, 30, OUT)

    # Left Hood (x=3..14) & Right Hood (x=17..28), center chassis seam x=15..16
    c.rect(3, 8, 28, 13, STEEL[4])
    c.vline(15, 8, 28, OUT)
    c.vline(16, 8, 28, KURO[2])

    for x0, x1, trim_hi, trim_lo in ((3, 14, ORG[5], ORG[3]), (17, 28, GL[6], TEAL[4])):
        c.rect(x0, 8, x0 + 5, 12, CW[4])
        c.hline(x0 + 1, x1 - 1, 8, CW[5])
        # Solar compactor cell strip at back of top plane
        c.rect(x0 + 2, 9, x1 - 2, 9, NAVY[1])
        # Recessed dark waste drop-chute flap
        c.rect(x0 + 2, 11, x1 - 2, 12, OUT)
        c.hline(x0 + 3, x1 - 3, 11, KURO[2])
        # Color-coded front rim bevel (y=13..14)
        c.hline(x0, x1, 13, trim_hi)
        c.hline(x0, x1, 14, trim_lo)

    # --- Brushed Chrome Front Body, Status LEDs & Icons (y=15..28) ---
    for x0, x1 in ((3, 14), (17, 28)):
        for y in range(15, 28):
            for x in range(x0, x1 + 1):
                dx = x - x0
                if dx <= 1:
                    col = STEEL[4]
                elif dx <= 4:
                    col = CW[4]
                elif dx <= 8:
                    col = STEEL[4]
                else:
                    col = STEEL[2]
                c.set(x, y, col)
        c.hline(x0, x1, 15, OUT)

    # Glowing Status LED Bars (y=16..17)
    c.rect(5, 16, 12, 17, OUT)
    for lx, col in ((6, YEL[5]), (7, YEL[5]), (8, ORG[5]), (9, ORG[4]), (10, RED[4])):
        c.set(lx, 16, col)
    c.rect(19, 16, 26, 17, OUT)
    for lx, col in ((20, WH[6]), (21, GRN[5]), (22, GRN[5]), (23, TEAL[4]), (24, GL[5])):
        c.set(lx, 16, col)

    # Front Graphic Panels (y=19..25)
    # Left: Amber compactor trash emblem
    c.rect(5, 19, 12, 25, KURO[1])
    c.hline(7, 10, 20, ORG[5])
    c.rect(7, 21, 10, 24, ORG[4])
    c.vline(8, 21, 23, KURO[1])
    # Right: Glowing cyan/green recycle arrows emblem
    c.rect(19, 19, 26, 25, KURO[1])
    c.hline(21, 24, 20, GRN[5])
    c.vline(20, 21, 23, TEAL[5])
    c.vline(25, 21, 23, GRN[4])
    c.hline(21, 24, 24, GL[6])
    c.set(22, 20, WH[6])

    # --- Heavy Dark-Steel Bumper Plinth (y=28..31) ---
    c.hline(3, 28, 28, OUT)
    c.rect(3, 29, 28, 30, KAW[1])
    c.hline(4, 13, 29, KAW[3])
    c.hline(18, 27, 29, KAW[3])
    c.hline(2, 29, 31, OUT)

    return c


# ==============================================================================
# 8. cp-w01-st-hydr.png — 16x32 (1x2, Class A)
# Chunky yellow-steel industrial hydrant beside an armored cable junction box
# ==============================================================================
def gen_hydr() -> Canvas:
    c = Canvas(16, 32)

    # --- Right/Rear: Armored Street Cable Junction Box (x=9..15, y=7..30) ---
    # Short telemetry antenna
    c.vline(13, 6, 8, STEEL[4])
    c.set(13, 5, GL[6])
    # 3/4 Top Lid of Junction Box (y=9..13, x=9..14)
    c.hline(9, 14, 9, OUT)
    c.rect(9, 10, 14, 12, KAW[4])
    c.hline(9, 12, 10, KAW[5])
    c.set(13, 11, GRN[5])  # telemetry LED on lid
    c.hline(9, 14, 13, CW[3])
    c.vline(15, 10, 29, OUT)
    # Armored Front Door (y=14..25, x=9..14)
    c.rect(9, 14, 14, 25, KAW[2])
    c.vline(14, 14, 25, KAW[1])
    c.hline(9, 14, 14, OUT)
    c.set(10, 15, PINK[4])
    # High-voltage amber warning decal
    c.rect(11, 17, 13, 20, YEL[4])
    c.set(12, 17, YEL[5])
    c.set(12, 19, ORG[2])
    # Armored conduit cables descending into street (y=26..30)
    c.hline(9, 14, 25, OUT)
    for cx in (10, 11, 13, 14):
        for cy in range(26, 30):
            c.set(cx, cy, STEEL[3] if (cy % 2 == 0) else KURO[1])
    c.vline(12, 26, 29, OUT)
    c.hline(9, 15, 30, OUT)

    # --- Left/Front: Chunky Yellow-Steel Industrial Hydrant (x=0..9, y=4..31) ---
    # Top pentagon valve nut (x=4..5, y=4..5)
    c.rect(3, 4, 6, 5, OUT)
    c.hline(4, 5, 5, STEEL[5])
    # 3/4 Yellow Bonnet Dome (y=6..10, x=2..7)
    c.hline(2, 7, 6, OUT)
    c.rect(2, 7, 7, 9, YEL[4])
    c.rect(2, 7, 4, 8, YEL[5])
    c.vline(7, 7, 9, ORG[3])
    c.vline(1, 7, 13, OUT)
    c.vline(8, 7, 27, OUT)
    # Bolted bonnet flange collar (y=10..11, x=1..8)
    c.hline(1, 8, 10, YEL[5])
    c.hline(5, 8, 10, YEL[3])
    c.hline(1, 8, 11, ORG[2])
    c.set(0, 10, OUT)
    c.set(0, 11, OUT)

    # Chunky Yellow Hydrant Barrel (y=12..27, x=2..7)
    for y in range(12, 28):
        c.set(1, y, OUT)
        c.set(2, y, YEL[5] if y < 20 else YEL[4])
        c.set(3, y, YEL[4])
        c.set(4, y, YEL[3])
        c.set(5, y, YEL[3])
        c.set(6, y, ORG[3])
        c.set(7, y, YEL[1])

    # Left Side Hose Nozzle Cap (x=0..1, y=14..17)
    c.rect(0, 14, 1, 17, OUT)
    c.vline(1, 15, 16, STEEL[4])

    # Prominent Front 3/4 Steamer Valve Nozzle (x=3..6, y=14..18)
    c.frame(3, 14, 6, 18, OUT)
    c.rect(4, 15, 5, 17, STEEL[4])
    c.set(4, 15, CW[5])
    c.set(5, 17, STEEL[2])
    # Safety chain loop (y=19..20)
    c.set(3, 19, STEEL[3])
    c.set(4, 20, STEEL[4])
    c.set(6, 19, STEEL[2])

    # Black/yellow hazard chevron band around lower barrel (y=23..24)
    for hx in range(2, 8):
        c.set(hx, 23, KURO[1] if (hx % 2 == 0) else YEL[4])
        c.set(hx, 24, YEL[4] if (hx % 2 == 0) else KURO[1])
    # Armored conduit bridge connecting hydrant to junction box (x=8..9, y=25..27)
    c.rect(8, 25, 9, 27, STEEL[3])
    c.hline(8, 9, 25, STEEL[5])
    c.hline(8, 9, 28, OUT)

    # Bolted Dark-Steel Base Flange (x=1..8, y=28..31)
    c.hline(1, 8, 28, STEEL[4])
    c.rect(1, 29, 8, 30, KURO[2])
    c.set(2, 29, STEEL[5])
    c.set(7, 29, STEEL[4])
    c.vline(0, 28, 30, OUT)
    c.vline(9, 28, 30, OUT)
    c.hline(0, 9, 31, OUT)

    return c


# ==============================================================================
# 9. cp-w01-st-bolld.png — 48x16 (3x1, Class A)
# Three heavy retractable traffic bollards topped with glowing amber rings
# ==============================================================================
def gen_bolld() -> Canvas:
    c = Canvas(48, 16)

    centers = (8, 24, 40)
    accents = (GL[6], GRN[5], PINK[4])

    for cx, sensor_col in zip(centers, accents):
        # --- Recessed Pavement Sleeve Socket (y=11..15, x=cx-5..cx+5) ---
        c.hline(cx - 4, cx + 4, 11, STEEL[3])
        c.rect(cx - 5, 12, cx + 5, 14, ASPH[1])
        c.vline(cx - 5, 12, 14, OUT)
        c.vline(cx + 5, 12, 14, OUT)
        c.set(cx - 5, 11, OUT)
        c.set(cx + 5, 11, OUT)
        # Warm amber glow reflection on the sunken socket collar
        c.hline(cx - 3, cx + 3, 14, ORG[2])
        c.set(cx - 4, 13, STEEL[4])
        c.set(cx + 4, 13, sensor_col)
        c.hline(cx - 4, cx + 4, 15, OUT)

        # --- Heavy Cylindrical Retractable Bollard Post (x=cx-4..cx+4, y=1..13) ---
        # 3/4 Elliptical Flat Titanium Top Cap (y=1..4)
        c.hline(cx - 2, cx + 2, 1, OUT)
        c.set(cx - 3, 2, OUT)
        c.set(cx + 3, 2, OUT)
        c.hline(cx - 2, cx + 2, 2, IBU[6])
        c.rect(cx - 3, 3, cx + 3, 4, IBU[4])
        c.hline(cx - 3, cx, 3, IBU[5])
        c.set(cx, 3, KURO[2])  # center hydraulic bolt
        c.hline(cx - 3, cx + 3, 4, CW[4])

        # Outer vertical outline of cylinder (y=3..13)
        c.vline(cx - 4, 3, 13, OUT)
        c.vline(cx + 4, 3, 13, OUT)

        # Glowing Amber Warning LED Ring (y=5..6)
        c.hline(cx - 3, cx + 3, 5, ORG[5])
        c.hline(cx - 3, cx + 3, 6, ORG[4])
        c.rect(cx - 2, 5, cx, 6, YEL[5])
        c.set(cx - 1, 5, WH[6])  # hot amber-white core
        c.vline(cx + 3, 5, 6, ORG[3])
        # Thin protective dark-steel guard strut on right-front
        c.vline(cx + 1, 5, 6, KURO[1])

        # Armored Steel Barrel (y=7..13)
        for y in range(7, 14):
            c.set(cx - 3, y, STEEL[4])
            c.set(cx - 2, y, STEEL[5])
            c.set(cx - 1, y, STEEL[3])
            c.set(cx, y, STEEL[3])
            c.set(cx + 1, y, STEEL[2])
            c.set(cx + 2, y, KURO[2])
            c.set(cx + 3, y, KURO[1])

        c.hline(cx - 3, cx + 3, 7, OUT)
        # Diagonal yellow/dark hazard chevron band (y=9..10)
        for dx in range(-3, 4):
            c.set(cx + dx, 9, YEL[4] if (dx % 2 == 0) else KURO[1])
            c.set(cx + dx, 10, KURO[1] if (dx % 2 == 0) else ORG[4])
        c.hline(cx - 3, cx + 3, 13, OUT)

    return c


# ==============================================================================
# 10. cp-w01-st-grate.png — 32x32 (2x2, Class C, decal=true)
# Walkable heavy steel sidewalk steam grate with faint glowing subterranean vents
# ==============================================================================
def gen_grate() -> Canvas:
    c = Canvas(32, 32)

    # --- Flush Walkable Cast-Steel Perimeter Frame (32x32 with 1px chamfered corners) ---
    c.rect(1, 0, 30, 31, OUT)
    c.rect(0, 1, 31, 30, OUT)
    c.rect(1, 1, 30, 30, STEEL[3])
    # Top & left lit curb bevel, bottom & right shaded curb bevel
    c.hline(2, 29, 1, STEEL[4])
    c.vline(1, 2, 29, STEEL[4])
    c.hline(2, 29, 30, STEEL[2])
    c.vline(30, 2, 29, STEEL[2])
    # Worn yellow safety paint ticks on top-left & bottom-right curb rims
    for wx in (6, 7, 9, 10):
        c.set(wx, 1, YEL[4])
        c.set(wx, 2, ORG[3])
    for wx in (21, 22, 24, 25):
        c.set(wx, 29, YEL[3])
        c.set(wx, 30, ORG[2])
    # 4 corner sunken hex anchor bolts
    for bx, by in ((2, 2), (28, 2), (2, 28), (28, 28)):
        c.rect(bx, by, bx + 1, by + 1, KURO[1])
        c.set(bx, by, STEEL[5])

    # Inner recessed drop-lip around shaft (x=3..28, y=3..28)
    c.rect(3, 3, 28, 28, OUT)

    # --- Subterranean Glowing Shaft Interior (4 quadrants) ---
    quads = ((4, 14, 4, 14), (17, 27, 4, 14), (4, 14, 17, 27), (17, 27, 17, 27))
    for qx0, qx1, qy0, qy1 in quads:
        for y in range(qy0, qy1 + 1):
            for x in range(qx0, qx1 + 1):
                # Deep shaft darkness with faint localized subterranean glows
                d_warm = abs(x - 9) + abs(y - 22)
                d_cool = abs(x - 22) + abs(y - 9)
                if d_warm <= 2:
                    col = ORG[3] if d_warm == 0 else ORG[2]
                elif d_warm <= 5:
                    col = RED[1] if (x + y) % 2 == 0 else ORG[0]
                elif d_cool <= 2:
                    col = TEAL[4] if d_cool == 0 else GL[3]
                elif d_cool <= 5:
                    col = GL[1] if (x + y) % 2 == 0 else TEAL[0]
                else:
                    col = OUT2 if (x + y) % 3 == 0 else OUT
                c.set(x, y, col)

        # Vertical tie-rods beneath main grate bars
        mid_x = (qx0 + qx1) // 2
        c.vline(mid_x, qy0, qy1, KURO[2])
        c.vline(qx0 + 2, qy0, qy1, KURO[1])
        c.vline(qx1 - 2, qy0, qy1, KURO[1])

        # Crisp heavy horizontal steel grate bars every 3px (y = qy0+1, qy0+4, qy0+7, qy0+10)
        for gy in range(qy0 + 1, qy1 + 1, 3):
            for gx in range(qx0, qx1 + 1):
                # Slight top-left specular variation across flat walkable bars
                bar_col = STEEL[4] if (gx < mid_x + 2) else STEEL[3]
                if gx in (qx0, qx1):
                    bar_col = STEEL[2]
                c.set(gx, gy, bar_col)

    # --- Central Structural Cross-Girder (x=15..16, y=15..16) ---
    c.rect(3, 15, 28, 16, STEEL[3])
    c.rect(15, 3, 16, 28, STEEL[3])
    c.hline(3, 28, 15, STEEL[4])
    c.vline(15, 3, 28, STEEL[4])
    c.rect(15, 15, 16, 16, STEEL[5])
    c.set(16, 16, KURO[2])

    # --- Subtle Wispy Rising Steam (strictly opaque pixel dither curls, walkable clarity) ---
    steam_pts = [
        # Lower-left warm vent steam curl
        (8, 23, CW[2]), (9, 22, CW[4]), (10, 22, CW[3]),
        (10, 20, CW[4]), (11, 19, WH[5]), (9, 19, GL[5]),
        (11, 17, CW[3]), (12, 16, CW[2]),
        # Upper-right cool vent steam curl
        (21, 12, CW[2]), (22, 11, CW[4]), (23, 10, GL[6]),
        (22, 9, WH[5]), (24, 8, CW[3]), (23, 6, CW[2]),
    ]
    for sx, sy, scol in steam_pts:
        c.set(sx, sy, scol)

    return c


ITEMS: list[tuple[str, int, int, callable]] = [
    ("cp-w01-st-holo-b.png", 48, 64, gen_holo_b),
    ("cp-w01-st-kiosk.png", 32, 48, gen_kiosk),
    ("cp-w01-st-lamp.png", 16, 48, gen_lamp),
    ("cp-w01-st-phone.png", 32, 48, gen_phone),
    ("cp-w01-st-mail.png", 48, 48, gen_mail),
    ("cp-w01-st-bench.png", 48, 16, gen_bench),
    ("cp-w01-st-trash.png", 32, 32, gen_trash),
    ("cp-w01-st-hydr.png", 16, 32, gen_hydr),
    ("cp-w01-st-bolld.png", 48, 16, gen_bolld),
    ("cp-w01-st-grate.png", 32, 32, gen_grate),
]


def build_preview_4x(rendered: list[tuple[str, Image.Image]], out_path: Path) -> None:
    """Build 5x2 contact sheet with 4x NEAREST main view + 1x inset box."""
    cols, rows = 5, 2
    cell_w, cell_h = 248, 310
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, im) in enumerate(rendered):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        w, h = im.size

        # Card background with subtle checkerboard stage
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(32, 30, 48, 255),
            outline=(65, 66, 87, 255),
        )
        for cy in range(y0 + 26, y0 + cell_h - 8, 16):
            for cx in range(x0 + 8, x0 + cell_w - 8, 16):
                if ((cx // 16) + (cy // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, x0 + cell_w - 8), min(cy + 15, y0 + cell_h - 8)],
                        fill=(38, 36, 56, 255),
                    )

        stem = fname[:-4]
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {stem} ({w}x{h})", fill=(221, 226, 232, 255))

        # 4x NEAREST scaled sprite centered in stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 26 + ((cell_h - 34) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right corner of cell stage
        inset_w, inset_h = max(w + 8, 28), max(h + 8, 28)
        ix0 = x0 + cell_w - 10 - inset_w
        iy0 = y0 + 28
        draw.rectangle(
            [ix0, iy0, ix0 + inset_w, iy0 + inset_h],
            fill=(20, 18, 31, 255),
            outline=(108, 188, 160, 255),
        )
        sheet.alpha_composite(im, (ix0 + (inset_w - w) // 2, iy0 + (inset_h - h) // 2))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []
    for fname, exp_w, exp_h, fn in ITEMS:
        cv = fn()
        if (cv.w, cv.h) != (exp_w, exp_h):
            raise AssertionError(f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}")
        out_file = PIECES_DIR / fname
        im = cv.save(out_file)
        rendered.append((fname, im))
        print(f"Generated {out_file.relative_to(REPO_ROOT)} ({exp_w}x{exp_h})")

    build_preview_4x(rendered, PREVIEW_PATH)
    print(f"Generated {PREVIEW_PATH.relative_to(REPO_ROOT)} (5x2 4x+1x sheet)")


if __name__ == "__main__":
    main()
