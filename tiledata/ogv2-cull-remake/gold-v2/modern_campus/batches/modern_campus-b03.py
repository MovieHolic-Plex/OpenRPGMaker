#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for modern_campus-b03 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (strictly locked, binary alpha, no #000000).
Every item is individually hand-crafted pixel-by-pixel with authentic 3/4 orthographic depth
and non-boxy silhouettes — zero shared box templates.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_campus-b03_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            v = h.lstrip("#")
            r, g, b = int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    """Tiny direct-pixel canvas (binary alpha only, zero anti-aliasing)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, format="PNG")


def draw_scale_height(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """1. mc-in-pb-scale-height (16x32): Infirmary height & weight scale."""
    c = Canvas(16, 32)
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    rd = P["red"]
    tl = P["teal"]
    gl = P["glass"]
    asph = P["asphalt"]

    # --- Top Digital Display Head (y=1..7, x=4..11) ---
    c.hline(5, 10, 1, st[2])
    c.hline(5, 10, 2, wh[5])
    c.set(5, 2, wh[6])
    c.set(4, 2, st[2])
    c.set(11, 2, st[1])
    for y in range(3, 8):
        c.set(4, y, st[2] if y < 6 else st[1])
        c.set(11, y, st[0])
    c.hline(5, 10, 3, wh[3])
    c.hline(5, 10, 7, st[1])
    # Recessed dark LCD readout window (x=5..10, y=4..6)
    for y in range(4, 7):
        c.hline(5, 10, y, gl[0])
    c.set(6, 5, tl[5])
    c.set(7, 5, tl[4])
    c.set(8, 5, gl[2])
    c.set(9, 5, tl[5])
    c.set(10, 4, rd[4])  # power indicator LED

    # --- Vertical Graduated Column (y=8..21, x=6..9) ---
    for y in range(8, 22):
        c.set(6, y, st[2])
        c.set(7, y, wh[5] if y % 2 == 1 else st[4])
        c.set(8, y, wh[3])
        c.set(9, y, st[1])
    for y in (9, 13, 17, 20):
        c.set(7, y, ku[2])
        c.set(8, y, st[3])

    # --- Protruding Red Height-Measuring Slider Arm (y=10..12, x=5..14) ---
    c.set(5, 10, rd[2])
    c.set(5, 11, rd[3])
    c.set(5, 12, rd[1])
    c.hline(6, 9, 10, rd[4])
    c.hline(6, 9, 11, rd[3])
    c.hline(6, 9, 12, rd[1])
    c.hline(10, 13, 10, rd[4])
    c.set(10, 10, rd[5])
    c.set(14, 10, rd[2])
    c.hline(10, 13, 11, rd[2])
    c.set(14, 11, rd[0])
    c.hline(10, 12, 12, ku[1])

    # --- Wide Stable 3/4 Weighing Platform Base (y=20..30, x=1..14) ---
    c.hline(2, 5, 20, wh[1])
    c.hline(10, 13, 20, wh[1])
    for y in range(21, 28):
        c.set(1, y, wh[1] if y < 25 else st[2])
        c.set(14, y, st[1])

    # 7px-deep 3/4 clinical white enamel top plane (y=21..27, x=2..13)
    for y in range(21, 27):
        for x in range(2, 14):
            c.set(x, y, wh[5] if (x + y) < 29 else wh[4])
    c.hline(2, 5, 21, wh[6])
    c.hline(10, 13, 21, wh[5])
    c.vline(2, 21, 26, wh[6])
    # Pole mounting collar seated cleanly at back-center (x=6..9, y=21..22)
    c.set(6, 21, st[2])
    c.set(7, 21, st[5])
    c.set(8, 21, st[4])
    c.set(9, 21, st[1])
    c.hline(6, 9, 22, st[2])
    c.set(10, 22, wh[2])  # subtle collar cast shadow on white deck

    # Dark non-slip rubber footpad mat (x=3..12, y=23..26)
    for y in range(23, 27):
        for x in range(3, 13):
            c.set(x, y, asph[2])
    # Subtle dual shoe-pad ribs & center divider
    for y in (24, 25):
        c.set(4, y, asph[1])
        c.set(5, y, st[3])
        c.set(10, y, asph[1])
        c.set(11, y, st[3])
    c.vline(7, 23, 26, asph[3])
    c.vline(8, 23, 26, asph[1])

    # Front 1px bright bevel (y=27) + 2px front enamel skirt (y=28..29)
    c.hline(2, 13, 27, wh[6])
    c.set(12, 27, wh[4])
    c.set(13, 27, wh[3])
    c.hline(2, 13, 28, wh[2])
    c.set(2, 28, wh[3])
    c.set(13, 28, wh[0])
    c.hline(2, 13, 29, wh[0])
    c.set(1, 28, st[2])
    c.set(14, 28, st[0])
    # Rubber corner feet & lower-right contact shadow (y=30)
    c.set(2, 29, ku[1])
    c.set(13, 29, ku[0])
    c.set(14, 29, ku[0])
    c.hline(2, 14, 30, ku[0])
    return c


def draw_chair_s(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """2. mc-in-sc-chair-s (16x16): Tubular steel & wood school chair facing South."""
    c = Canvas(16, 16)
    ch = P["cha"]
    st = P["steel"]
    ku = P["kuro"]

    # --- Curved Plywood Backrest at North (y=1..4, x=3..12) ---
    c.hline(4, 11, 1, ch[2])
    c.set(4, 1, ch[3])
    for y in (2, 3):
        c.set(3, y, ch[2])
        c.set(12, y, ch[1])
        for x in range(4, 12):
            c.set(x, y, ch[6] if (y == 2 and x < 10) else ch[5])
    c.set(7, 3, ch[4])
    c.set(8, 3, ch[4])
    c.set(5, 3, st[3])
    c.set(10, 3, st[2])
    c.hline(4, 11, 4, ch[2])

    # Vertical steel backrest posts (y=5, x=4..5 and x=10..11)
    c.set(4, 5, st[2])
    c.set(5, 5, st[5])
    c.set(10, 5, st[4])
    c.set(11, 5, st[1])

    # --- 3/4 Plywood Seat (y=6..10, x=3..12) ---
    c.hline(4, 11, 6, ch[3])
    c.set(5, 6, st[3])
    c.set(10, 6, st[2])
    for y in (7, 8, 9):
        c.set(3, y, ch[2])
        c.set(12, y, ch[1])
        for x in range(4, 12):
            if y == 7:
                c.set(x, y, ch[6] if x < 9 else ch[5])
            elif y == 8:
                c.set(x, y, ch[5] if x not in (7, 8) else ch[4])
            else:
                c.set(x, y, ch[7] if x < 9 else ch[6])
    c.set(3, 10, ch[1])
    c.hline(4, 11, 10, ch[3])
    c.set(10, 10, ch[2])
    c.set(11, 10, ch[2])
    c.set(12, 10, ch[1])

    # --- Open Tubular Steel Legs with 3/4 Depth Offset (y=11..15) ---
    # Under-seat frame bar & recessed back legs (x=5, x=10 ending at y=13)
    c.hline(5, 10, 11, st[1])
    c.set(5, 12, st[2])
    c.set(5, 13, ku[0])
    c.set(6, 13, ku[0])
    c.set(10, 12, st[1])
    c.set(10, 13, ku[0])
    # Front outer tubular steel legs (x=3..4 and x=11..12 reaching y=14)
    for y in (11, 12, 13):
        c.set(3, y, st[2])
        c.set(4, y, st[5] if y < 13 else st[4])
        c.set(11, y, st[4] if y < 13 else st[3])
        c.set(12, y, st[1])
    # Rubber ferrules & separated contact shadow pads (keeps open negative space between legs!)
    c.set(3, 14, ku[1])
    c.set(4, 14, ku[0])
    c.set(5, 14, ku[0])
    c.set(4, 15, ku[0])
    c.set(5, 15, ku[0])

    c.set(11, 14, ku[1])
    c.set(12, 14, ku[0])
    c.set(13, 14, ku[0])
    c.set(11, 15, ku[0])
    c.set(12, 15, ku[0])
    c.set(13, 15, ku[0])
    return c


def draw_desk_n(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """3. mc-in-sc-desk-n (16x16): Student desk & North-facing chair combo."""
    c = Canvas(16, 16)
    ch = P["cha"]
    so = P["soil"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    bl = P["blue"]
    rd = P["red"]

    # --- North Student Desk (y=0..11, x=1..14) ---
    c.hline(2, 13, 0, ch[2])
    for y in range(1, 6):
        c.set(1, y, ch[2])
        c.set(14, y, ch[1])
        for x in range(2, 14):
            if y == 1:
                c.set(x, y, ch[7] if x < 10 else ch[6])
            elif y == 5:
                c.set(x, y, ch[6])
            else:
                c.set(x, y, ch[6] if x < 8 else ch[5])
    # Crisp wood-grain streak on left side of desktop
    c.hline(3, 6, 3, ch[4])
    c.set(4, 2, ch[7])

    # Textbook + pencil on desktop (x=8..12, y=1..4)
    c.vline(8, 1, 4, bl[2])
    for y in range(1, 5):
        c.hline(9, 12, y, bl[4] if y < 4 else wh[5])
    c.hline(9, 11, 2, wh[6])
    c.set(11, 3, rd[3])
    c.set(5, 2, rd[4])
    c.set(5, 3, ch[7])
    c.set(5, 4, ku[2])

    # Front desk wood edge (y=6) + steel book-box apron (y=7) + side bag hook
    c.set(1, 6, ch[1])
    c.hline(2, 13, 6, ch[3])
    c.set(14, 6, st[4])  # schoolbag hook
    c.set(2, 7, st[3])
    c.hline(3, 12, 7, st[1])
    c.set(13, 7, st[2])

    # Thin outer steel desk legs (x=2 and x=13, y=8..11)
    for y in range(8, 12):
        c.set(2, y, st[4] if y < 11 else ku[1])
        c.set(13, y, st[2] if y < 11 else ku[0])
    c.set(2, 12, ku[0])
    c.set(13, 12, ku[0])

    # --- Tucked Chair Facing North (y=8..15, x=3..12) ---
    # Visible wooden seat tucked partway under desk (y=8, x=4..11) + shadow crease (y=9)
    c.hline(4, 11, 8, ch[5])
    c.set(4, 8, ch[6])
    c.hline(4, 11, 9, ch[1])  # crisp separation crease before backrest rises!

    # Darker wooden backrest seen from behind at South (y=10..12, x=3..12)
    c.set(3, 10, ch[2])
    c.hline(4, 11, 10, ch[5])  # top rim of dark backrest
    c.set(12, 10, ch[1])
    for y in (11, 12):
        c.set(3, y, ch[1])
        c.set(12, y, ch[0])
        for x in range(4, 12):
            c.set(x, y, so[2] if x < 9 else ch[2])
        # Steel vertical backrest support brackets
        c.set(5, y, st[4] if y == 11 else st[3])
        c.set(10, y, st[3] if y == 11 else st[2])

    # Open tubular steel chair legs & individual leg contact shadows (y=13..15)
    c.set(4, 13, st[4])
    c.set(5, 13, st[2])
    c.hline(6, 9, 13, ch[1])
    c.set(10, 13, st[2])
    c.set(11, 13, st[3])

    c.set(4, 14, st[3])
    c.set(5, 14, ku[1])
    c.set(10, 14, ku[1])
    c.set(11, 14, st[2])

    c.set(4, 15, ku[0])
    c.set(5, 15, ku[0])
    c.set(11, 15, ku[0])
    c.set(12, 15, ku[0])
    return c


def draw_lab_stool(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """4. mc-in-sc-lab-stool (16x16): Round wooden science-lab stool."""
    c = Canvas(16, 16)
    ch = P["cha"]
    ea = P["earth"]
    ku = P["kuro"]

    # --- Turned Round Elliptical Wooden Seat (y=2..8, x=2..13) ---
    # Distinct bright outer chamfered rim ("위에서 보이는 둥근 좌판(밝은 테)") + smooth turned center
    c.hline(5, 10, 2, ch[2])
    # y=3
    c.set(3, 3, ch[2])
    c.set(4, 3, ch[3])
    c.hline(5, 10, 3, ch[7])
    c.set(11, 3, ch[3])
    c.set(12, 3, ch[1])
    # y=4
    c.set(2, 4, ch[2])
    c.set(3, 4, ch[7])
    c.set(4, 4, ch[7])
    c.hline(5, 10, 4, ch[6])
    c.set(7, 4, ea[4])
    c.set(8, 4, ea[4])
    c.set(11, 4, ch[6])
    c.set(12, 4, ch[5])
    c.set(13, 4, ch[1])
    # y=5
    c.set(2, 5, ch[2])
    c.set(3, 5, ch[7])
    c.hline(4, 11, 5, ch[5])
    c.set(6, 5, ch[6])
    c.set(7, 5, ch[4])  # subtle wood grain swirl, not a hole
    c.set(8, 5, ch[5])
    c.set(12, 5, ch[6])
    c.set(13, 5, ch[1])
    # y=6 (bright front rim of circular top)
    c.set(3, 6, ch[2])
    c.set(4, 6, ch[6])
    c.hline(5, 10, 6, ch[7])
    c.set(10, 6, ch[6])
    c.set(11, 6, ch[6])
    c.set(12, 6, ch[1])
    # y=7 (3/4 front curved thickness of round seat)
    c.set(3, 7, ch[1])
    c.set(4, 7, ch[3])
    c.hline(5, 10, 7, ch[4])
    c.set(9, 7, ch[3])
    c.set(10, 7, ch[3])
    c.set(11, 7, ch[2])
    c.set(12, 7, ch[1])
    # y=8 (bottom shadow lip of seat)
    c.hline(5, 10, 8, ch[1])

    # --- Four Splayed Wooden Legs + Stretcher Ring/Crossbars (y=8..15) ---
    # Two recessed back legs (x=6, x=9, y=9..13)
    for y in range(9, 14):
        c.set(6, y, ch[2] if y < 13 else ku[0])
        c.set(9, y, ch[1] if y < 13 else ku[0])

    # Two splayed front legs (x=4..5 -> x=3..4, x=10..11 -> x=11..12)
    for y in range(8, 15):
        lx = 4 if y < 12 else 3
        rx = 11 if y < 12 else 12
        c.set(lx, y, ch[2])
        c.set(lx + 1, y, ch[5] if y < 13 else ch[4])
        c.set(rx - 1, y, ch[4] if y < 13 else ch[3])
        c.set(rx, y, ch[1])

    # Horizontal stretcher crossbar ring connecting all 4 legs (y=11..12)
    c.hline(5, 10, 11, ch[5])
    c.set(9, 11, ch[4])
    c.set(10, 11, ch[3])
    c.hline(5, 10, 12, ch[2])

    # Crisp separated leg caps & floor shadows (open floor between front feet!)
    c.set(3, 14, ku[1])
    c.set(4, 14, ku[0])
    c.set(3, 15, ku[0])
    c.set(4, 15, ku[0])
    c.set(5, 15, ku[0])

    c.set(11, 14, ku[1])
    c.set(12, 14, ku[0])
    c.set(11, 15, ku[0])
    c.set(12, 15, ku[0])
    c.set(13, 15, ku[0])
    return c


def draw_lib_counter(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """5. mc-in-sc-lib-counter (16x16): Library circulation counter with navy fluted front."""
    c = Canvas(16, 16)
    ch = P["cha"]
    nv = P["navy"]
    wh = P["white"]
    rd = P["red"]
    tl = P["teal"]
    st = P["steel"]
    ku = P["kuro"]

    # --- 6px-Deep Warm Wood Countertop (y=1..6, x=0..15) ---
    c.hline(0, 15, 1, ch[2])
    for y in range(2, 6):
        for x in range(0, 16):
            if y == 2:
                c.set(x, y, ch[7] if x < 10 else ch[6])
            else:
                c.set(x, y, ch[6] if (x + y) % 7 != 0 else ch[5])
        c.set(0, y, ch[4])
        c.set(15, y, ch[3])

    # Open Loan Ledger (대출 장부) resting ON the wood top (x=2..7, y=3..5, leaving y=2 wood visible behind!)
    c.hline(2, 4, 3, wh[6])  # left page
    c.hline(2, 4, 4, wh[5])
    c.set(3, 4, st[3])       # ink entry lines
    c.vline(5, 3, 4, wh[2])  # center binding gutter
    c.hline(6, 7, 3, wh[5])  # right page
    c.hline(6, 7, 4, wh[4])
    c.hline(2, 7, 5, nv[1])  # dark hardcover rim beneath pages
    c.set(5, 5, rd[3])       # red bookmark ribbon

    # Stacked Returned Books on right (x=10..13, y=1..4)
    c.hline(10, 13, 3, tl[3])
    c.hline(10, 13, 4, wh[5])
    c.set(10, 4, tl[1])
    c.hline(10, 12, 1, rd[2])
    c.hline(10, 12, 2, rd[4])
    c.set(13, 2, wh[6])

    # Front overhanging bullnose lip of wooden countertop (y=6)
    c.hline(0, 15, 6, ch[7])
    c.set(0, 6, ch[5])
    c.hline(11, 15, 6, ch[6])
    c.set(15, 6, ch[4])

    # --- 1px Eave Shadow (y=7) ---
    c.hline(0, 15, 7, nv[0])

    # --- Navy Front Panel with Vertical Fluting/Grooves (y=8..13, x=0..15) ---
    for y in range(8, 14):
        for x in range(0, 16):
            if x in (0, 15):
                c.set(x, y, nv[1])
            elif x in (4, 8, 12):
                c.set(x, y, nv[0] if y < 12 else nv[1])
            elif x in (1, 5, 9, 13):
                c.set(x, y, nv[4] if y < 11 else nv[3])
            else:
                c.set(x, y, nv[3] if y < 12 else nv[2])
    c.hline(1, 14, 13, nv[1])
    c.hline(0, 15, 14, ku[1])
    c.set(0, 14, ku[0])
    c.set(15, 14, ku[0])
    c.hline(0, 15, 15, ku[0])
    return c


def draw_podium(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """6. mc-in-sc-podium (16x16): Raised wooden classroom podium (horizontally seamless)."""
    c = Canvas(16, 16)
    fw = P["floorwood"]
    ea = P["earth"]
    ch = P["cha"]
    ku = P["kuro"]

    c.hline(0, 15, 0, fw[2])

    # 9px-Deep Walkable Wooden Plank Platform Top (y=1..9, low-contrast calm wood)
    for y in range(1, 10):
        for x in range(0, 16):
            c.set(x, y, ea[4])
    c.hline(0, 15, 1, ea[5])
    c.hline(0, 15, 3, fw[3])
    c.hline(0, 15, 4, ea[5])
    c.hline(0, 15, 6, fw[3])
    c.hline(0, 15, 7, ea[5])
    c.hline(0, 15, 9, fw[3])

    # Staggered vertical plank-butt joints + countersunk nail pegs
    c.vline(6, 1, 3, fw[3])
    c.set(5, 2, fw[2])
    c.set(7, 2, ea[5])

    c.vline(13, 4, 6, fw[3])
    c.set(12, 5, fw[2])
    c.set(14, 5, ea[5])

    c.vline(3, 7, 9, fw[3])
    c.set(2, 8, fw[2])
    c.set(4, 8, ea[5])

    # Soft natural wood grain flecks
    c.hline(9, 12, 2, fw[4])
    c.hline(2, 6, 5, fw[4])
    c.hline(8, 11, 8, fw[4])

    # Stepped Bullnose Front Lip (y=10)
    c.hline(0, 15, 10, ch[6])
    for x in (3, 11):
        c.set(x, 10, ea[5])

    # Dark Front Riser / 챌판 (y=11..14)
    c.hline(0, 15, 11, ch[1])
    c.hline(0, 15, 12, ch[3])
    c.hline(0, 15, 13, ch[2])
    for x in (0, 8):
        c.set(x, 12, ch[2])
        c.set(x, 13, ch[1])
        c.set(x + 1, 12, ch[4])
    c.hline(0, 15, 14, ch[1])
    c.hline(0, 15, 15, ku[0])
    return c


def draw_staff_chair_n(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """7. mc-in-sc-staff-chair-n (16x16): Navy fabric swivel office chair facing North."""
    c = Canvas(16, 16)
    nv = P["navy"]
    st = P["steel"]
    ku = P["kuro"]

    # --- Peek of Navy Seat Cushion Extending North (y=1..4, x=4..11) ---
    c.hline(5, 10, 1, nv[1])
    c.set(4, 2, nv[2])
    c.hline(5, 10, 2, nv[4])
    c.set(9, 2, nv[3])
    c.set(10, 2, nv[3])
    c.set(11, 2, nv[1])
    c.set(3, 3, nv[2])
    c.hline(4, 11, 3, nv[2])
    c.set(12, 3, nv[1])

    # Molded Curved Side Armrests (x=2..3, x=12..13, y=3..6)
    c.set(2, 3, ku[3])
    c.set(3, 3, ku[5])
    c.set(2, 4, ku[4])
    c.set(3, 4, ku[2])
    c.set(2, 5, ku[2])
    c.set(3, 5, ku[1])

    c.set(12, 3, ku[4])
    c.set(13, 3, ku[2])
    c.set(12, 4, ku[3])
    c.set(13, 4, ku[1])
    c.set(12, 5, ku[1])
    c.set(13, 5, ku[0])

    # --- Sculpted Ergonomic Backrest Rear Face at South (y=3..10, x=4..11) ---
    c.hline(5, 10, 3, nv[1])  # separation behind top of backrest
    c.set(4, 4, nv[2])
    c.hline(5, 10, 4, nv[5])  # lit top crown of navy fabric backrest
    c.set(9, 4, nv[4])
    c.set(10, 4, nv[4])
    c.set(11, 4, nv[1])

    for y in range(5, 10):
        c.set(4, y, nv[2] if y < 8 else nv[1])
        c.set(11, y, nv[0])
        for x in range(5, 11):
            c.set(x, y, nv[3] if x < 8 else nv[2])
    # Sleek dark T-spine support bracket on lower-center of backrest (y=6..10)
    c.hline(6, 9, 6, ku[2])
    for y in range(7, 11):
        c.set(7, y, ku[4] if y < 9 else ku[3])
        c.set(8, y, ku[1])
    c.hline(5, 10, 9, nv[1])
    c.set(7, 9, ku[3])
    c.set(8, 9, ku[1])
    c.hline(6, 9, 10, ku[1])
    c.set(7, 10, ku[3])

    # --- Brushed Steel/Charcoal Pneumatic Column & 5-Star Caster Base (y=11..15) ---
    c.set(7, 11, st[5])
    c.set(8, 11, ku[2])
    c.set(7, 12, st[4])
    c.set(8, 12, ku[3])

    # 5 radiating star-base arms with clear top metallic/polymer sheen
    # Upper-left & upper-right arms (x=4..6, x=9..11 at y=12)
    c.set(4, 12, st[3])
    c.set(5, 12, st[4])
    c.set(6, 12, ku[3])
    c.set(9, 12, ku[3])
    c.set(10, 12, st[3])
    c.set(11, 12, ku[2])

    # Lower-left, center-south, and lower-right arms (y=13)
    c.set(3, 13, st[4])
    c.set(4, 13, st[5])
    c.set(5, 13, ku[3])
    c.set(7, 13, st[4])
    c.set(8, 13, ku[2])
    c.set(10, 13, ku[3])
    c.set(11, 13, st[3])
    c.set(12, 13, ku[2])

    # 5 dual-wheel casters at the 5 star tips
    for wx, wy in ((4, 13), (11, 13)):
        pass  # tips at (4,12)->wheel(4,13), Wait: keep upper wheels at x=3? No, x=4,y=13 conflicts with front-left arm!
    # Separate upper-back wheels (x=4,y=12 -> wheel at x=4,y=13? Put upper arms at x=5,10 y=12 and wheels at x=4,11 y=12..13, lower arms to x=3,12 y=13..14!)
    c.set(4, 12, ku[1])   # back-left wheel
    c.set(11, 12, ku[0])  # back-right wheel
    c.set(3, 14, ku[1])   # front-left wheel
    c.set(2, 14, st[2])
    c.set(7, 14, st[2])   # front-center wheel hub
    c.set(8, 14, ku[0])
    c.set(12, 14, st[2])  # front-right wheel hub
    c.set(13, 14, ku[0])

    # Crisp caster contact shadows on y=15
    for sx in (3, 4, 7, 8, 12, 13):
        c.set(sx, 15, ku[0])
    return c


def draw_staff_chair_s(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """8. mc-in-sc-staff-chair-s (16x16): Navy fabric swivel office chair facing South."""
    c = Canvas(16, 16)
    nv = P["navy"]
    st = P["steel"]
    ku = P["kuro"]

    # --- Plush Ergonomic Navy Backrest at North (y=1..6, x=4..11) ---
    c.hline(5, 10, 1, nv[1])
    c.set(4, 2, nv[2])
    c.hline(5, 10, 2, nv[5])
    c.set(9, 2, nv[4])
    c.set(10, 2, nv[4])
    c.set(11, 2, nv[0])

    for y in (3, 4, 5):
        c.set(4, y, nv[2])
        c.set(11, y, nv[0])
        for x in range(5, 11):
            if y == 4:
                c.set(x, y, nv[3] if x < 8 else nv[2])
            else:
                c.set(x, y, nv[4] if x < 9 else nv[3])

    # Ergonomic hourglass waist tuck between backrest & seat (y=6, x=5..10)
    c.hline(5, 10, 6, nv[1])

    # --- Curved Loop Armrests (x=2..3 and x=12..13, y=5..9) ---
    c.set(2, 5, ku[3])
    c.set(3, 5, ku[5])
    c.set(2, 6, ku[4])
    c.set(3, 6, ku[2])
    c.vline(2, 7, 9, ku[2])

    c.set(12, 5, ku[4])
    c.set(13, 5, ku[2])
    c.set(12, 6, ku[3])
    c.set(13, 6, ku[1])
    c.vline(13, 7, 9, ku[0])

    # --- 3/4 Padded Navy Seat Cushion (y=7..10, x=3..12) ---
    for y in (7, 8, 9):
        c.set(3, y, nv[2] if y < 9 else nv[1])
        c.set(12, y, nv[0])
        for x in range(4, 12):
            if y == 7:
                c.set(x, y, nv[4] if x < 9 else nv[3])
            elif y == 8:
                c.set(x, y, nv[5] if x < 8 else nv[4])
            else:
                c.set(x, y, nv[3] if x < 9 else nv[2])
    c.hline(4, 11, 10, ku[1])

    # --- Brushed Steel/Charcoal Pneumatic Post & 5-Star Caster Base (y=11..15) ---
    c.set(7, 11, st[5])
    c.set(8, 11, ku[2])
    c.set(7, 12, st[4])
    c.set(8, 12, ku[3])

    # 5 radiating star-base arms with crisp sheen matching staff-chair-n
    c.set(4, 12, ku[1])   # back-left wheel
    c.set(5, 12, st[4])
    c.set(6, 12, ku[3])
    c.set(9, 12, ku[3])
    c.set(10, 12, st[3])
    c.set(11, 12, ku[0])  # back-right wheel

    c.set(3, 13, st[4])
    c.set(4, 13, st[5])
    c.set(5, 13, ku[3])
    c.set(7, 13, st[4])
    c.set(8, 13, ku[2])
    c.set(10, 13, ku[3])
    c.set(11, 13, st[3])
    c.set(12, 13, ku[2])

    c.set(2, 14, st[2])   # front-left wheel
    c.set(3, 14, ku[1])
    c.set(7, 14, st[2])   # front-center wheel
    c.set(8, 14, ku[0])
    c.set(12, 14, st[2])  # front-right wheel
    c.set(13, 14, ku[0])

    for sx in (3, 4, 7, 8, 12, 13):
        c.set(sx, 15, ku[0])
    return c


def draw_sunoko(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """9. mc-in-sc-sunoko (16x16): Genkan wooden duckboard — 4 horizontal slats, 3 dark gaps."""
    c = Canvas(16, 16)
    ea = P["earth"]
    fw = P["floorwood"]
    dw = P["darkwood"]

    # Horizontally seamless (x=0..15) walkable wooden duckboard with 4 distinct horizontal slats,
    # 3 continuous dark gaps, 3/4 front plank thickness, and 2 protruding support skid ends.
    c.hline(0, 15, 0, fw[1])

    slat_rows = [(1, 2), (4, 5), (7, 8), (10, 11)]
    gap_rows = [3, 6, 9]

    for idx, (y_top, y_bot) in enumerate(slat_rows):
        for x in range(0, 16):
            top_col = ea[5] if (x + idx * 3) % 7 != 0 else fw[4]
            bot_col = ea[4] if (x + idx * 5) % 6 != 0 else fw[3]
            c.set(x, y_top, top_col)
            c.set(x, y_bot, bot_col)
        # Subtle peg dots over the two support battens (x=3, x=12)
        c.set(3, y_bot, fw[2])
        c.set(12, y_bot, fw[2])

    for gy in gap_rows:
        for x in range(0, 16):
            # Continuous dark gap between slats, barely hinting at underside batten in dw[2] vs dw[1]
            c.set(x, gy, dw[2] if x in (3, 4, 11, 12) else dw[1])

    # 3/4 vertical front edge thickness of the 4th slat (y=12)
    for x in range(0, 16):
        c.set(x, 12, ea[2] if x % 5 != 0 else fw[2])

    # Underside recess + 2 protruding support skid ends at x=3..4 and x=11..12 (y=13..14)
    c.hline(0, 15, 13, dw[1])
    c.hline(0, 15, 14, dw[0])
    for bx in (3, 11):
        c.set(bx, 13, ea[3])
        c.set(bx + 1, 13, fw[2])
        c.set(bx, 14, fw[1])
        c.set(bx + 1, 14, dw[2])
    for x in (2, 3, 4, 5, 10, 11, 12, 13):
        c.set(x, 15, dw[0])
    return c


def draw_teacher_desk(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """10. mc-in-sc-teacher-desk (16x16): Teacher's lectern desk with attendance book & chalk box."""
    c = Canvas(16, 16)
    ch = P["cha"]
    gr = P["green"]
    wh = P["white"]
    orng = P["orange"]
    pk = P["pink"]
    ku = P["kuro"]

    # --- Cantilevered Bright Wood Desktop (y=1..6, x=1..14 — 6px deep Class A top) ---
    c.hline(2, 13, 1, ch[2])
    for y in range(2, 6):
        c.set(1, y, ch[2])
        c.set(14, y, ch[1])
        for x in range(2, 14):
            if y == 2:
                c.set(x, y, ch[7] if x < 10 else ch[6])
            else:
                c.set(x, y, ch[6] if x < 11 else ch[5])
    c.set(8, 4, ch[5])
    c.set(9, 4, ch[5])

    # Attendance Book / Binder (출석부) resting on left of desktop (x=3..7, y=3..5, leaving y=2 wood margin!)
    c.hline(3, 7, 3, gr[3])
    c.hline(3, 7, 4, gr[2])
    c.set(3, 3, gr[1])
    c.set(3, 4, gr[1])
    c.set(5, 3, wh[6])  # white label strip on cover
    c.set(6, 3, wh[5])
    c.hline(4, 7, 5, wh[5])  # page block bottom edge
    c.set(3, 5, gr[0])

    # Open Chalk Box (분필 상자) on right (x=10..12, y=2..4)
    c.hline(10, 12, 2, orng[3])
    c.set(10, 3, wh[6])
    c.set(11, 3, pk[4])
    c.set(12, 3, wh[5])
    c.hline(10, 12, 4, orng[4])
    c.set(12, 4, orng[2])

    # Front overhanging lip of desktop (y=6, x=1..14)
    c.set(1, 6, ch[3])
    c.hline(2, 13, 6, ch[7])
    c.set(11, 6, ch[6])
    c.set(12, 6, ch[6])
    c.set(13, 6, ch[5])
    c.set(14, 6, ch[2])

    # --- 1px Eave Shadow under Overhang (y=7, x=2..13 — stepped 1px inward!) ---
    c.hline(2, 13, 7, ch[1])

    # --- Enclosed Wooden Front Panel with Center Vertical Groove (y=8..13, x=2..13) ---
    for y in range(8, 14):
        c.set(2, y, ch[2])
        c.set(13, y, ch[1])
        c.set(3, y, ch[6] if y < 12 else ch[5])
        c.set(12, y, ch[4] if y < 12 else ch[3])
        for x in range(4, 7):
            c.set(x, y, ch[5] if y < 12 else ch[4])
        # Center vertical groove ("가운데 세로 홈" at x=7..8)
        c.set(7, y, ch[1] if y < 13 else ch[0])
        c.set(8, y, ch[6] if y < 12 else ch[5])
        for x in range(9, 12):
            c.set(x, y, ch[4] if y < 12 else ch[3])

    c.hline(3, 12, 13, ch[3])
    c.set(7, 13, ch[1])
    c.hline(2, 13, 14, ch[1])
    c.set(3, 14, ch[2])
    c.set(12, 14, ch[0])

    c.hline(3, 14, 15, ku[0])
    c.set(14, 14, ku[0])
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    P = load_palette()

    builders = {
        "mc-in-pb-scale-height": draw_scale_height,
        "mc-in-sc-chair-s": draw_chair_s,
        "mc-in-sc-desk-n": draw_desk_n,
        "mc-in-sc-lab-stool": draw_lab_stool,
        "mc-in-sc-lib-counter": draw_lib_counter,
        "mc-in-sc-podium": draw_podium,
        "mc-in-sc-staff-chair-n": draw_staff_chair_n,
        "mc-in-sc-staff-chair-s": draw_staff_chair_s,
        "mc-in-sc-sunoko": draw_sunoko,
        "mc-in-sc-teacher-desk": draw_teacher_desk,
    }

    for item_id, fn in builders.items():
        canvas = fn(P)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
