#!/usr/bin/env python3
"""
Modern Objects 2000 - Batch c10_b08
동물병원·수의클리닉·산부인과·신생아실 10종 (Vet Clinic, OB/GYN, Neonatal Nursery, Therapy & Optical)
Blank-slate 1-Pass Carbon Medium (gemini-4-carbon) pixel-art generator.
100% locked to fable-city.json (pv=0, av=0, #000000=0px), strict Form-Class A/C 3/4 orthographic rules.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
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

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def three_side_top(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        """Outlines back (y0), left (x0), and right (x1) without putting a dark trench at front (y1)."""
        self.hline(x0, x1, y0, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def shadow_band(self, x0: int, y0: int, x1: int, y1: int, dark: bool = False) -> None:
        c = R["pavement"][0] if dark else R["pavement"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c10-vet-exam-table (3x2 = 48x32, Class A)
# Brushed stainless veterinary examination table with built-in scale mat,
# treat jar, stethoscope, and paw chart
# ---------------------------------------------------------------------------
def gen_vet_exam_table() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    bl = R["blue"]
    tl = R["teal"]
    pk = R["pink"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    nv = R["navy"]

    # Ground contact shadow
    c.shadow_band(3, 29, 36, 30)
    c.shadow_band(37, 28, 46, 30)

    # --- Bolted Chrome Chart Pole & Framed Paw-Anatomy Chart (right: x=35..46) ---
    # Horizontal stainless clamp bracket bolting chart pole to exam table frame
    c.rect(35, 15, 40, 16, st[4])
    c.hline(35, 40, 15, st[6])
    # Vertical chrome stand pole
    c.vline(40, 12, 28, st[5])
    c.vline(41, 12, 28, st[2])
    c.rect(38, 27, 44, 29, st[3])
    c.hline(39, 43, 27, st[5])
    c.box_outline(38, 27, 44, 29, st[0])

    # Framed Paw Anatomy Chart (x=35..46, y=1..12)
    c.rect(35, 1, 46, 12, st[1])
    c.rect(36, 2, 45, 11, wh[6])
    c.hline(36, 45, 2, bl[3])      # clinical blue header
    c.set(37, 2, wh[6])
    # Crisp 4-toe pink paw print diagram on left of chart
    c.rect(38, 8, 40, 9, pk[3])    # main metacarpal pad
    c.set(39, 7, pk[4])
    c.set(37, 6, pk[3])            # toe 1
    c.set(38, 5, pk[3])            # toe 2
    c.set(40, 5, pk[3])            # toe 3
    c.set(41, 6, pk[3])            # toe 4
    # Clinical callout lines on right of chart
    c.hline(43, 44, 5, bl[4])
    c.hline(43, 44, 7, tl[3])
    c.hline(42, 44, 9, cw[2])
    c.hline(37, 41, 10, cw[3])

    # --- Main Brushed Stainless Exam Table (x=2..35, y=8..29, Class A) ---
    # Strictly vertical outer left/right edges (x=2, x=35)
    # 8px deep 3/4 rectangular top plane: y=8..15
    c.rect(2, 8, 35, 15, st[5])
    c.three_side_top(2, 8, 35, 15, st[1])
    c.hline(3, 34, 9, st[6])
    c.vline(3, 9, 15, st[6])
    # Brushed diagonal metallic sheen across stainless surface
    for d in (1, 9, 18, 25):
        for k in range(6):
            sx, sy = 3 + d + k, 9 + k
            if 3 <= sx <= 34 and 9 <= sy <= 14:
                c.set(sx, sy, wh[5] if k % 2 == 0 else st[6])

    # Built-in non-slip dark rubber digital scale mat (x=5..22, y=9..14)
    c.rect(5, 9, 22, 14, ku[2])
    c.box_outline(5, 9, 22, 14, ku[1])
    c.hline(6, 21, 10, ku[3])
    for gx in range(7, 17, 3):
        for gy in (11, 13):
            c.set(gx, gy, ku[4])
    # Tiny teal paw icon + embedded LCD readout on scale mat
    c.set(8, 12, tl[3])
    c.rect(17, 11, 21, 13, ku[0])
    c.set(18, 12, tl[5])
    c.set(19, 12, tl[4])
    c.set(20, 12, tl[5])

    # Crisp 1px gleaming stainless front bevel (y=16) + front apron (y=17) + eave shadow (y=18)
    c.hline(2, 35, 16, wh[6])
    c.set(2, 16, st[1])
    c.set(35, 16, st[1])
    c.hline(2, 35, 17, st[4])
    c.set(2, 17, st[0])
    c.set(35, 17, st[0])
    c.hline(3, 34, 18, st[1])

    # Left Under-Table Pedestal Drawer Cabinet (x=3..18, y=19..29)
    c.rect(3, 19, 18, 28, cw[4])
    c.box_outline(3, 19, 18, 28, st[1])
    c.vline(4, 19, 27, wh[5])
    c.vline(17, 19, 27, cw[3])
    # Two drawers: y=19..23, y=24..28
    c.hline(4, 17, 23, cw[2])
    c.hline(4, 17, 24, wh[5])
    # Recessed chrome handles
    c.hline(10, 14, 21, st[2])
    c.hline(10, 14, 22, wh[6])
    c.hline(10, 14, 26, st[2])
    c.hline(10, 14, 27, wh[6])
    # Teal veterinary cross emblem on top drawer left
    c.set(6, 20, tl[3])
    c.hline(5, 7, 21, tl[3])
    c.set(6, 22, tl[3])
    # Cabinet rubber feet
    c.rect(4, 28, 6, 29, ku[1])
    c.rect(15, 28, 17, 29, ku[1])

    # Right Under-Table Open Stainless Frame & Supply Shelf (x=19..34, y=19..29)
    c.vline(29, 19, 26, st[2])
    c.vline(30, 19, 26, st[1])
    # Lower stainless supply shelf (x=19..33, y=24..26)
    c.rect(19, 24, 33, 25, st[4])
    c.hline(19, 33, 24, st[5])
    c.hline(19, 33, 26, st[2])
    # Antiseptic spray bottle & gauze roll on lower shelf
    c.rect(21, 20, 23, 24, wh[5])
    c.hline(21, 23, 22, tl[3])
    c.set(22, 19, tl[4])
    c.rect(25, 21, 28, 24, wh[6])
    c.hline(25, 28, 23, bl[4])
    # Front right tubular stainless leg (x=32..34, y=18..29)
    c.vline(32, 18, 28, st[1])
    c.vline(33, 18, 28, st[6])
    c.vline(34, 18, 28, st[2])
    c.rect(32, 28, 34, 29, ku[1])

    # --- Tabletop Storytelling Props ---
    # 1) Coiled Stethoscope on tabletop (x=23..28, y=10..14)
    c.hline(24, 27, 10, nv[2])
    c.set(23, 11, nv[2])
    c.set(28, 11, nv[1])
    c.hline(24, 26, 12, nv[3])
    c.rect(26, 12, 27, 13, wh[6])  # gleaming silver chestpiece
    c.set(27, 13, st[4])
    c.set(24, 13, st[6])           # earpieces
    c.set(25, 14, st[5])

    # 2) Glass Dog-Treat Jar filled with golden biscuits (x=29..33, y=4..12)
    c.rect(29, 4, 33, 5, tl[3])    # pastel teal lid
    c.hline(30, 32, 4, tl[5])
    c.set(31, 3, tl[4])
    c.rect(29, 6, 33, 12, gl[4])
    c.box_outline(29, 6, 33, 12, gl[2])
    c.rect(30, 8, 32, 11, yl[3])
    c.set(30, 8, yl[5])
    c.set(32, 9, og[4])
    c.set(31, 10, yl[4])
    c.vline(30, 6, 10, wh[6])

    return c.save("mo2k-c10-vet-exam-table")


# ---------------------------------------------------------------------------
# 2. mo2k-c10-vet-kennel-bank (3x3 = 48x48, Class A)
# Clean stainless-and-white 4-bay veterinary recovery kennel stack lined with
# cozy pastel blankets and water bowls
# ---------------------------------------------------------------------------
def gen_vet_kennel_bank() -> Path:
    c = Canvas(48, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    pk = R["pink"]
    tl = R["teal"]
    bl = R["blue"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]

    # Ground contact shadow
    c.shadow_band(3, 45, 46, 47)

    # Outer cabinet strictly vertical silhouette: x=2..45, y=3..45
    # 7px deep 3/4 rectangular top plane: y=3..9
    c.rect(2, 3, 45, 9, cw[4])
    c.three_side_top(2, 3, 45, 9, st[1])
    c.hline(3, 44, 4, cw[5])
    c.vline(3, 4, 9, cw[5])
    c.vline(23, 4, 9, cw[3])
    c.vline(24, 4, 9, wh[5])

    # Soft folded pastel towel stack on top-left (x=5..12, y=1..6) with material-matched outlines
    c.rect(5, 4, 12, 6, tl[4])
    c.hline(5, 12, 6, tl[2])
    c.vline(5, 4, 6, tl[2])
    c.vline(12, 4, 6, tl[2])
    c.rect(5, 1, 12, 3, pk[4])
    c.hline(6, 11, 1, pk[5])
    c.hline(5, 12, 3, pk[3])
    c.vline(5, 1, 3, pk[2])
    c.vline(12, 1, 3, pk[2])

    # Small vet medicine caddy on top-right (x=35..42, y=1..6)
    c.rect(35, 4, 42, 6, cw[5])
    c.box_outline(35, 4, 42, 6, cw[1])
    c.rect(36, 1, 38, 4, bl[4])
    c.vline(36, 1, 3, bl[5])
    c.set(37, 0, wh[6])
    c.rect(39, 2, 41, 4, og[4])
    c.set(40, 1, wh[6])

    # Crisp 1px top front cornice highlight (y=10) + eave shadow (y=11)
    c.hline(2, 45, 10, wh[6])
    c.set(2, 10, st[1])
    c.set(45, 10, st[1])
    c.hline(2, 45, 11, st[2])

    # Front stainless-and-white frame body (x=2..45, y=12..45)
    c.rect(2, 12, 45, 45, cw[4])
    c.box_outline(2, 12, 45, 45, st[0])
    c.vline(3, 12, 42, wh[5])
    c.vline(44, 12, 42, cw[3])
    c.rect(23, 12, 24, 42, st[5])
    c.rect(3, 27, 44, 29, cw[4])
    c.hline(3, 44, 27, wh[6])
    c.hline(3, 44, 29, st[2])

    # Base stainless kickplate & lockable casters (y=43..45)
    c.rect(2, 43, 45, 45, st[3])
    c.hline(3, 44, 43, st[5])
    c.box_outline(2, 43, 45, 45, st[0])
    for wx in (5, 21, 25, 41):
        c.rect(wx, 45, wx + 2, 46, ku[1])
        c.set(wx + 1, 45, st[5])

    bays = [
        (4, 13, 22, 26, pk, pk[4], False),
        (25, 13, 43, 26, tl, tl[4], True),
        (4, 30, 22, 42, bl, bl[4], True),
        (25, 30, 43, 42, cr, yl[4], False),
    ]
    for bx0, by0, bx1, by1, br, card_col, has_toy in bays:
        c.rect(bx0, by0, bx1, by1, st[1])
        c.rect(bx0 + 1, by0 + 2, bx1 - 1, by1 - 4, st[2])
        fy0 = by1 - 4
        c.rect(bx0 + 1, fy0, bx1 - 1, by1 - 1, cw[3])
        # Cozy folded pastel recovery blanket with pillow bolster & fold crease
        c.rect(bx0 + 2, fy0, bx0 + 12, by1 - 1, br[4])
        c.hline(bx0 + 2, bx0 + 11, fy0, br[5])
        c.hline(bx0 + 4, bx0 + 11, fy0 + 2, br[3])
        c.hline(bx0 + 2, bx0 + 12, by1 - 1, br[2])
        c.rect(bx0 + 2, fy0 - 1, bx0 + 5, fy0 + 1, br[5])
        if has_toy:
            c.rect(bx0 + 9, fy0 - 1, bx0 + 10, fy0, yl[4] if br != cr else pk[4])

        # Clip-on stainless water bowl filled with sky-blue water
        wx0 = bx1 - 5
        c.rect(wx0, fy0, wx0 + 3, fy0 + 2, st[5])
        c.hline(wx0 + 1, wx0 + 2, fy0, bl[4])
        c.set(wx0 + 1, fy0, bl[5])
        c.hline(wx0, wx0 + 3, fy0 + 2, st[2])

        # Stainless cage door frame & vertical grille bars
        c.box_outline(bx0, by0, bx1, by1, st[3])
        c.hline(bx0, bx1, by0, st[1])
        for gx in range(bx0 + 3, bx1, 3):
            for gy in range(by0 + 1, by1):
                if bx0 + 7 <= gx <= bx0 + 11 and by0 + 5 <= gy <= by0 + 8:
                    continue
                c.set(gx, gy, st[5] if gy < by1 - 2 else st[4])
                if gy == by0 + 2:
                    c.set(gx, gy, wh[5])

        # Center stainless door latch plate
        lx0, ly0 = bx0 + 7, by0 + 5
        c.rect(lx0, ly0, lx0 + 4, ly0 + 3, st[5])
        c.box_outline(lx0, ly0, lx0 + 4, ly0 + 3, st[1])
        c.hline(lx0 + 1, lx0 + 3, ly0 + 1, wh[6])

        # Patient ID chart card clipped on top-left of cage
        c.rect(bx0 + 2, by0 + 1, bx0 + 5, by0 + 3, wh[6])
        c.hline(bx0 + 2, bx0 + 5, by0 + 1, card_col)

    return c.save("mo2k-c10-vet-kennel-bank")


# ---------------------------------------------------------------------------
# 3. mo2k-c10-vet-groom-tub (3x2 = 48x32, Class A)
# Elevated stainless pet clinic bathing tub with handheld shower sprayer,
# pet shampoos, and rubber ramp
# ---------------------------------------------------------------------------
def gen_vet_groom_tub() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    wh = R["white"]
    ku = R["kuro"]
    tl = R["teal"]
    pk = R["pink"]
    bl = R["blue"]
    gl = R["glass"]

    # Ground contact shadow
    c.shadow_band(3, 29, 46, 31)

    # --- Splashback Stainless Ledge & Pet Shampoos (x=2..34, y=4..6) ---
    c.rect(2, 4, 34, 6, st[5])
    c.three_side_top(2, 4, 34, 6, st[1])
    c.hline(3, 33, 5, wh[5])

    # 3 Colorful Pet Shampoo Pump Bottles on splashback ledge (left: x=5..15)
    c.rect(5, 1, 7, 5, pk[4])
    c.vline(5, 1, 4, pk[5])
    c.hline(5, 7, 3, wh[6])        # label band
    c.set(6, 0, wh[6])

    c.rect(9, 1, 11, 5, tl[4])
    c.vline(9, 1, 4, tl[5])
    c.hline(9, 11, 3, wh[6])
    c.set(10, 0, wh[6])

    c.rect(13, 2, 15, 5, bl[4])
    c.vline(13, 2, 4, bl[5])
    c.set(14, 1, wh[6])

    # Chrome Mixer Faucet & Coiled Handheld Shower Sprayer (x=18..31)
    c.rect(18, 3, 22, 5, st[6])
    c.set(17, 4, bl[4])
    c.set(23, 4, pk[3])
    c.vline(20, 1, 4, wh[6])
    c.hline(20, 22, 1, wh[6])
    c.set(22, 2, st[5])
    c.set(22, 3, gl[6])            # water drop
    # Handheld sprayer wand on chrome cradle + flexible metal hose loop
    c.rect(28, 1, 30, 4, tl[3])
    c.vline(28, 1, 3, tl[5])
    c.set(29, 0, wh[6])
    c.vline(27, 4, 9, st[5])
    c.hline(24, 27, 10, st[5])
    c.vline(24, 6, 9, st[6])

    # --- Open 3/4 Rectangular Stainless Tub Basin (x=2..34, y=7..15, 9px deep!) ---
    c.rect(2, 7, 34, 15, st[5])
    c.vline(2, 7, 15, st[1])
    c.vline(34, 7, 15, st[1])
    c.hline(3, 33, 7, st[3])       # subtle seam below splashback ledge
    c.vline(3, 7, 14, st[6])
    c.vline(33, 7, 14, st[4])

    # Recessed inner basin cavity (x=4..32, y=8..13)
    c.rect(4, 8, 32, 10, st[3])    # inner stainless back wall visible in 3/4
    c.hline(4, 32, 8, st[2])
    # Basin floor with teal non-slip bath mat & fluffy soap suds!
    c.rect(4, 11, 32, 13, tl[2])
    for mx in range(6, 31, 3):
        c.set(mx, 12, tl[3])
    for bx, by in [(7, 11), (8, 10), (9, 11), (10, 12), (13, 11), (14, 12), (15, 11), (16, 12)]:
        c.set(bx, by, wh[6] if (bx + by) % 2 == 0 else gl[6])
    c.set(20, 12, st[1])

    # Crisp 1px front rim highlight (y=15) + eave shadow (y=16)
    c.hline(2, 34, 15, wh[6])
    c.set(2, 15, st[1])
    c.set(34, 15, st[1])
    c.hline(3, 33, 16, st[2])

    # --- Front Vertical Stainless Tub Apron (x=2..34, y=17..24) ---
    c.rect(2, 17, 34, 24, st[4])
    c.box_outline(2, 17, 34, 24, st[0])
    c.vline(3, 17, 23, st[5])
    for k in range(5):
        c.set(6 + k, 18 + k, st[5])
        c.set(7 + k, 18 + k, st[6])
    # Cute subtle paw emblem stamped on left apron
    c.rect(14, 20, 15, 21, st[3])
    c.set(13, 19, st[3])
    c.set(16, 19, st[3])
    # Watertight walk-in pet door seam on right half (x=21..32, y=17..23)
    c.box_outline(21, 17, 32, 23, st[2])
    c.hline(22, 31, 18, st[5])
    c.rect(22, 19, 23, 21, wh[5])

    # Elevated Stainless Legs & Plumbing Drain U-Trap (y=25..29)
    for lx in (3, 31):
        c.vline(lx, 25, 29, st[1])
        c.vline(lx + 1, 25, 29, st[5])
        c.vline(lx + 2, 25, 29, st[2])
        c.hline(lx, lx + 2, 29, ku[1])
    c.rect(7, 25, 8, 27, st[1])
    c.rect(27, 25, 28, 27, st[1])
    c.rect(16, 25, 18, 27, st[3])
    c.hline(17, 20, 27, st[2])

    # --- Stepped Stainless-Trimmed Non-Slip Rubber Walk-Up Ramp (x=35..46, y=15..29) ---
    # Upper step landing (x=35..41, y=15..29): 5px deep stainless-framed rubber top y=15..19
    c.rect(35, 15, 41, 19, st[4])
    c.three_side_top(35, 15, 41, 19, st[1])
    c.rect(36, 16, 40, 19, ku[2])
    c.hline(36, 40, 17, ku[4])
    c.set(38, 18, tl[3])
    c.hline(35, 41, 20, wh[5])     # gleaming stainless step nose
    c.set(35, 20, st[1])
    c.set(41, 20, st[1])
    c.rect(35, 21, 41, 29, st[3])
    c.box_outline(35, 21, 41, 29, st[0])

    # Lower wide step (x=38..46, y=21..29): 5px deep stainless-framed rubber top y=21..25
    c.rect(38, 21, 46, 25, st[5])
    c.three_side_top(38, 21, 46, 25, st[1])
    c.rect(39, 22, 45, 25, ku[2])
    c.hline(39, 45, 23, ku[4])     # crisp ribbed rubber anti-slip treads
    c.hline(40, 44, 24, tl[3])     # teal safety grip strip
    c.hline(38, 46, 26, wh[6])     # crisp 1px front stainless nose
    c.set(38, 26, st[1])
    c.set(46, 26, st[1])
    c.rect(38, 27, 46, 29, st[3])
    c.box_outline(38, 27, 46, 29, st[0])

    return c.save("mo2k-c10-vet-groom-tub")


# ---------------------------------------------------------------------------
# 4. mo2k-c10-vet-rx-food-shf (2x3 = 32x48, Class A)
# Clean veterinary clinic display shelf neatly stocked with white-and-blue
# clinical prescription pet diet bags
# ---------------------------------------------------------------------------
def gen_vet_rx_food_shf() -> Path:
    c = Canvas(32, 48)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]

    # Ground contact shadow
    c.shadow_band(3, 45, 30, 47)

    # Strictly vertical outer gondola shelf body: x=2..29, y=2..45
    # 7px deep 3/4 rectangular top cap (y=2..8)
    c.rect(2, 2, 29, 8, cw[4])
    c.three_side_top(2, 2, 29, 8, cw[0])
    c.hline(3, 28, 3, cw[5])
    c.vline(3, 3, 8, cw[5])

    # Clinical Blue Header Fascia (y=9..11)
    c.rect(2, 9, 29, 11, bl[3])
    c.hline(3, 28, 9, bl[5])
    c.vline(2, 9, 11, nv[1])
    c.vline(29, 9, 11, nv[1])
    # White vet cross + clinical Rx stripe
    c.set(6, 10, wh[6])
    c.set(5, 10, wh[6])
    c.set(7, 10, wh[6])
    c.set(6, 9, wh[6])
    c.set(6, 11, wh[6])
    c.hline(10, 18, 10, wh[6])
    c.hline(21, 26, 10, bl[5])

    # Main vertical frame & deep back wall cavity (y=12..45)
    c.rect(2, 12, 29, 45, cw[4])
    c.box_outline(2, 12, 29, 45, cw[0])
    c.vline(3, 12, 44, wh[5])
    c.vline(28, 12, 44, cw[3])

    for sy0, sy1 in [(12, 21), (23, 32), (34, 43)]:
        c.rect(4, sy0, 27, sy1, cw[0])
        c.rect(4, sy0 + 2, 27, sy1, cw[1])
        c.hline(4, 27, sy0, nv[0])

    for ly in (21, 32):
        c.hline(3, 28, ly, wh[6])
        c.hline(3, 28, ly + 1, bl[4])
        for px in (7, 15, 22):
            c.hline(px, px + 2, ly + 1, wh[5])

    c.hline(3, 28, 43, wh[6])
    c.rect(3, 44, 28, 45, cw[2])
    c.box_outline(2, 43, 29, 45, cw[0])

    def draw_rx_bag(x0: int, y0: int, w: int, h: int, stripe_col: tuple[int, int, int, int], badge_col: tuple[int, int, int, int]) -> None:
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        # Pillowed pouch top crimp + 3D side gusset shading
        c.hline(x0 + 1, x1 - 1, y0, wh[6])
        c.rect(x0, y0 + 1, x1, y1, wh[5])
        c.vline(x0, y0 + 1, y1, wh[6])
        c.vline(x1, y0 + 1, y1, cw[2])
        c.hline(x0 + 1, x1 - 1, y1, cw[3])
        # Clinical blue header band + formula badge + kibble dot
        c.rect(x0, y0 + 2, x1, y0 + 3, stripe_col)
        c.set(x0 + 1, y0 + 2, wh[6])
        c.set(x1, y0 + 2, nv[2])
        if h >= 8:
            c.rect(x0 + 1, y0 + 5, x0 + 2, y0 + 6, badge_col)
            c.set(x1 - 1, y0 + 6, yl[3])

    # Shelf 1: 3 feline/small-breed Rx formula bags
    draw_rx_bag(5, 13, 6, 8, bl[3], rd[3])
    draw_rx_bag(13, 13, 6, 8, bl[4], tl[3])
    draw_rx_bag(21, 13, 6, 8, nv[3], og[4])

    # Shelf 2: 2 medium Rx diet bags + 2 clinical supplement jars
    draw_rx_bag(5, 24, 7, 8, bl[3], bl[5])
    draw_rx_bag(13, 24, 7, 8, tl[3], yl[4])
    c.rect(21, 26, 23, 31, wh[6])
    c.vline(23, 26, 31, cw[3])
    c.hline(21, 23, 28, bl[3])
    c.hline(21, 23, 25, bl[4])
    c.rect(24, 27, 26, 31, wh[5])
    c.vline(26, 27, 31, cw[2])
    c.hline(24, 26, 29, tl[3])
    c.hline(24, 26, 26, tl[4])

    # Shelf 3: 2 large canine Rx sacks + stacked Rx wet-food tins
    draw_rx_bag(5, 34, 8, 9, bl[2], rd[4])
    draw_rx_bag(14, 34, 7, 9, bl[3], tl[4])
    for cy in (37, 40):
        c.rect(22, cy, 26, cy + 2, wh[5])
        c.hline(22, 26, cy, st[6])
        c.hline(22, 26, cy + 1, bl[3])
        c.set(24, cy + 1, wh[6])
        c.vline(26, cy, cy + 2, cw[2])

    return c.save("mo2k-c10-vet-rx-food-shf")


# ---------------------------------------------------------------------------
# 5. mo2k-c10-baby-incubator (2x2 = 32x32, Class A)
# Clear domed neonatal intensive-care infant incubator with warm soft glow,
# circular hand ports, and wheeled base
# ---------------------------------------------------------------------------
def gen_baby_incubator() -> Path:
    c = Canvas(32, 32)
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    st = R["steel"]
    ku = R["kuro"]
    cr = R["cream"]
    kn = R["kinari"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    og = R["orange"]
    bl = R["blue"]

    # Ground contact shadow
    c.shadow_band(4, 29, 28, 31)

    # --- Upper Clear Acrylic Domed Neonatal Hood (x=4..27, y=2..15, Class A) ---
    # 6px deep 3/4 rectangular domed acrylic top canopy: y=2..7
    c.rect(4, 2, 27, 7, gl[4])
    c.three_side_top(4, 2, 27, 7, gl[2])
    c.hline(5, 26, 2, gl[6])
    c.hline(5, 26, 3, wh[6])
    # Warm soft neonatal radiant glow inside top canopy
    c.rect(7, 4, 24, 7, cr[4])
    c.rect(9, 5, 22, 7, yl[5])
    c.hline(6, 9, 4, wh[6])
    c.hline(22, 25, 4, gl[6])

    # Clear front acrylic chamber wall (x=4..27, y=8..15)
    c.rect(4, 8, 27, 15, cr[5])
    c.vline(4, 8, 15, gl[2])
    c.vline(27, 8, 15, gl[2])
    c.hline(5, 26, 8, wh[6])       # gleaming front corner bevel of acrylic dome
    c.vline(5, 9, 14, gl[6])
    c.vline(26, 9, 14, gl[4])

    # Warm padded infant mattress & tiny peaceful swaddled newborn inside
    c.rect(6, 13, 25, 15, wh[5])
    c.hline(6, 25, 15, tl[4])
    # Tiny swaddled baby nestled peacefully in center-left
    c.rect(9, 11, 11, 13, kn[4])
    c.set(10, 11, kn[5])
    c.rect(12, 11, 21, 13, pk[5])
    c.hline(13, 20, 11, wh[6])
    c.hline(12, 21, 13, pk[4])

    # Two Crisp Circular Iris Hand-Access Ports on front acrylic wall (x=7..11 & x=19..23, y=9..13)
    for px in (7, 19):
        # Distinct circular bezel ring with outer glass contrast so ports read unmistakably
        c.hline(px + 1, px + 3, 9, cw[1])
        c.hline(px + 1, px + 3, 13, cw[1])
        c.vline(px, 10, 12, cw[1])
        c.vline(px + 4, 10, 12, cw[1])
        # Inner white iris gasket ring + translucent aqua port center
        c.rect(px + 1, 10, px + 3, 12, wh[6])
        c.set(px + 2, 11, gl[5])

    # --- Clinical Incubator Main Console Deck (x=3..28, y=16..22, Class A) ---
    c.hline(3, 28, 16, wh[6])
    c.set(3, 16, cw[0])
    c.set(28, 16, cw[0])
    c.rect(3, 17, 28, 22, cw[4])
    c.box_outline(3, 17, 28, 22, cw[0])
    c.vline(4, 17, 21, wh[5])
    c.hline(4, 27, 17, tl[4])
    # Digital temperature & SpO2 control module (x=7..16, y=18..21)
    c.rect(7, 18, 16, 21, ku[1])
    c.set(8, 19, og[5])
    c.set(9, 19, og[5])
    c.set(11, 19, tl[5])
    c.set(12, 19, tl[5])
    c.set(14, 20, yl[4])
    # Humidity reservoir window & control buttons on right
    c.rect(19, 18, 22, 20, gl[5])
    c.hline(19, 22, 20, bl[4])
    c.set(24, 19, tl[3])
    c.set(26, 19, pk[3])

    # --- Wheeled Pedestal Cabinet & Medical Caster Base (x=5..26, y=23..30) ---
    c.hline(6, 25, 23, cw[1])
    c.rect(8, 24, 23, 27, cw[3])
    c.box_outline(8, 24, 23, 27, cw[0])
    c.vline(9, 24, 26, cw[5])
    c.hline(13, 18, 25, st[4])
    c.rect(5, 27, 26, 28, cw[4])
    c.hline(5, 26, 27, wh[5])
    c.box_outline(5, 27, 26, 28, st[1])
    for wx in (6, 23):
        c.rect(wx, 29, wx + 2, 30, ku[2])
        c.set(wx + 1, 29, wh[5])

    return c.save("mo2k-c10-baby-incubator")


# ---------------------------------------------------------------------------
# 6. mo2k-c10-baby-bassinet-row (3x2 = 48x32, Class C)
# Pair of clear acrylic rolling hospital newborn nursery bassinets lined with
# soft pink & sky-blue swaddle blankets
# ---------------------------------------------------------------------------
def gen_baby_bassinet_row() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    ku = R["kuro"]
    pk = R["pink"]
    bl = R["blue"]
    kn = R["kinari"]

    def draw_bassinet(x0: int, swaddle: list[tuple[int, int, int, int]], card_col: tuple[int, int, int, int]) -> None:
        x1 = x0 + 20

        # Ground shadow beneath open rolling frame
        c.shadow_band(x0 + 1, 28, x1, 30)

        # --- Class C Slender Tubular Chrome Rolling Stand (y=13..30) ---
        # Back legs (2px higher & darker steel[2] for 3/4 Class C depth offset!)
        c.vline(x0 + 4, 15, 26, st[2])
        c.vline(x1 - 4, 15, 26, st[2])
        c.rect(x0 + 3, 26, x0 + 5, 27, ku[2])
        c.rect(x1 - 5, 26, x1 - 3, 27, ku[2])

        # Open lower wire supply shelf (x0+3 .. x1-3, y=22..23)
        c.hline(x0 + 3, x1 - 3, 22, st[3])
        c.hline(x0 + 2, x1 - 2, 23, st[5])
        # Folded diapers & pastel wipes pack on lower wire shelf
        c.rect(x0 + 5, 19, x0 + 10, 22, wh[5])
        c.hline(x0 + 5, x0 + 10, 19, wh[6])
        c.hline(x0 + 5, x0 + 10, 21, cw[3])
        c.rect(x0 + 12, 20, x0 + 16, 22, swaddle[4])
        c.hline(x0 + 13, x0 + 15, 20, wh[6])

        # Front tubular chrome legs (lower & brighter steel[6] + dark steel[1] edge)
        for lx in (x0 + 2, x1 - 3):
            c.vline(lx, 15, 28, st[1])
            c.vline(lx + 1, 15, 28, st[6])
        for wx in (x0 + 1, x1 - 3):
            c.rect(wx, 28, wx + 2, 30, ku[1])
            c.set(wx + 1, 29, st[5])

        # Slender chrome cradle ring collar supporting the clear acrylic tub (y=13..15)
        c.rect(x0 + 1, 13, x1 - 1, 14, st[5])
        c.hline(x0 + 1, x1 - 1, 13, wh[5])
        c.hline(x0 + 1, x1 - 1, 15, st[2])
        c.set(x0 + 1, 14, st[1])
        c.set(x1 - 1, 14, st[1])

        # --- Clear Curved Acrylic Newborn Bassinet Tub (x0..x1, y=4..12) ---
        # 6px deep 3/4 open top rim (y=4..9) showing clear acrylic wall thickness
        c.rect(x0 + 1, 4, x1 - 1, 9, gl[5])
        c.hline(x0 + 2, x1 - 2, 4, wh[6])
        c.vline(x0, 5, 11, gl[3])
        c.vline(x1, 5, 11, gl[3])
        c.vline(x0 + 1, 5, 11, gl[6])
        c.vline(x1 - 1, 5, 11, gl[4])

        # White nursery mattress & soft pastel swaddle blanket inside clear tub
        c.rect(x0 + 2, 5, x1 - 2, 8, gl[6])    # clear inner back acrylic wall
        c.rect(x0 + 3, 6, x1 - 3, 11, wh[6])   # white newborn pad
        # Sleeping baby head on tiny white pillow at left
        c.rect(x0 + 5, 6, x0 + 7, 8, kn[4])
        c.set(x0 + 6, 6, kn[5])
        c.set(x0 + 6, 7, pk[4])                # tiny rosy cheek
        # Cozy pastel swaddle blanket (pink on left bassinet, sky-blue on right)
        c.rect(x0 + 8, 6, x1 - 3, 11, swaddle[4])
        c.hline(x0 + 8, x1 - 3, 6, swaddle[5])
        c.set(x0 + 10, 7, wh[6])               # cute polka dot on swaddle
        c.set(x0 + 14, 8, wh[6])

        # Front transparent curved acrylic tub lip & translucent front wall (y=9..12)
        c.hline(x0 + 1, x1 - 1, 9, wh[6])
        for tx in range(x0 + 2, x1 - 1):
            c.set(tx, 10, swaddle[5] if tx >= x0 + 8 else gl[6])
            c.set(tx, 11, gl[5] if tx % 4 == 0 else (swaddle[3] if tx >= x0 + 8 else cw[4]))
            c.set(tx, 12, gl[4])
        c.hline(x0 + 2, x1 - 2, 12, gl[3])

        # Hospital newborn ID card clipped to front right of acrylic rim
        c.rect(x0 + 13, 9, x0 + 17, 11, wh[6])
        c.hline(x0 + 13, x0 + 17, 9, card_col)
        c.set(x0 + 15, 10, card_col)

    draw_bassinet(2, pk, pk[3])
    draw_bassinet(25, bl, bl[3])

    return c.save("mo2k-c10-baby-bassinet-row")


# ---------------------------------------------------------------------------
# 7. mo2k-c10-counseling-sofa (3x2 = 48x32, Class A)
# Warm reassuring therapy-office cream linen couch paired with tissue box,
# indoor ficus, and small wood coffee table
# ---------------------------------------------------------------------------
def gen_counseling_sofa() -> Path:
    c = Canvas(48, 32)
    cr = R["cream"]
    kn = R["kinari"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fl = R["foliage"]
    md = R["midori"]
    tl = R["teal"]
    wh = R["white"]
    sl = R["soil"]
    og = R["orange"]

    # Ground contact shadows
    c.shadow_band(2, 28, 11, 30)
    c.shadow_band(13, 24, 46, 27)
    c.shadow_band(19, 29, 40, 31)

    # --- 1) Warm Cream Linen 2-Seat Therapy Couch (x=12..46, y=3..26, Class A) ---
    # 5px deep backrest 3/4 rectangular top plane: y=3..7 (soft upholstery transition, NO dark trench at y=7!)
    c.rect(13, 3, 45, 7, cr[5])
    c.three_side_top(13, 3, 45, 7, cr[1])
    c.hline(14, 44, 4, cr[6])
    c.vline(29, 4, 7, cr[3])
    # Soft bright linen piping seam at y=8 + front cushioned backrest y=9..14
    c.hline(13, 45, 8, wh[5])
    c.set(13, 8, cr[1])
    c.set(45, 8, cr[1])
    c.set(29, 8, cr[4])
    c.rect(13, 9, 45, 14, cr[4])
    c.vline(13, 9, 14, cr[1])
    c.vline(45, 9, 14, cr[1])
    c.vline(29, 9, 14, cr[2])
    for tx in (23, 35):
        c.set(tx, 11, cr[2])
        c.set(tx, 12, cr[5])

    # Deep 3/4 seat cushion top plane: x=16..42, y=14..18 (5px deep!)
    c.rect(16, 14, 42, 18, cr[5])
    c.hline(16, 42, 14, cr[3])
    c.vline(29, 14, 18, cr[3])

    # Cozy Accent Throw Pillows
    c.rect(16, 10, 21, 15, md[5])
    c.box_outline(16, 10, 21, 15, md[2])
    c.hline(17, 20, 11, md[6])

    c.rect(37, 10, 42, 15, kn[3])
    c.box_outline(37, 10, 42, 15, kn[0])
    c.hline(38, 41, 11, kn[4])
    c.hline(38, 41, 13, og[4])

    # Left & Right Padded Armrests (5px flat top y=10..14 + plush front y=15..22)
    for ax0 in (12, 43):
        ax1 = ax0 + 3
        c.rect(ax0, 10, ax1, 14, cr[5])
        c.three_side_top(ax0, 10, ax1, 14, cr[1])
        c.hline(ax0 + 1, ax1 - 1, 11, cr[6])
        c.hline(ax0, ax1, 15, wh[5])
        c.set(ax0, 15, cr[1])
        c.set(ax1, 15, cr[1])
        c.rect(ax0, 16, ax1, 22, cr[3])
        c.vline(ax0, 16, 22, cr[0])
        c.vline(ax1, 16, 22, cr[0])
        c.hline(ax0, ax1, 22, cr[1])
        c.vline(ax0 + 1, 16, 21, cr[4])

    # Seat Front Roll & Oak Base Frame (x=16..42, y=19..24)
    c.hline(16, 42, 19, cr[6])
    c.rect(16, 20, 42, 22, cr[3])
    c.vline(29, 19, 22, cr[2])
    c.hline(12, 46, 23, cd[4])
    c.hline(12, 46, 24, wd[2])
    for lx in (13, 44):
        c.rect(lx, 25, lx + 1, 26, wd[2])

    # --- 2) Foreground Small Warm Oak Coffee Table (x=19..39, y=20..30, Class A) ---
    c.rect(19, 20, 39, 24, cd[5])
    c.three_side_top(19, 20, 39, 24, wd[2])
    c.hline(20, 38, 21, cd[6])
    c.hline(21, 37, 23, cd[4])
    c.hline(19, 39, 25, cd[3])
    c.hline(20, 38, 26, dw[1])
    for lx in (20, 37):
        c.vline(lx, 26, 30, wd[3])
        c.vline(lx + 1, 26, 30, dw[1])
    c.vline(22, 26, 28, dw[2])
    c.vline(35, 26, 28, dw[2])

    # Reassuring Tissue Box on coffee table (x=23..29, y=16..22)
    c.rect(23, 19, 29, 22, tl[4])
    c.box_outline(23, 19, 29, 22, tl[1])
    c.hline(24, 28, 19, tl[5])
    c.rect(25, 17, 27, 19, wh[5])
    c.set(26, 16, wh[6])
    c.set(25, 17, wh[6])

    # Warm Ceramic Tea Mug on wooden coaster (x=33..36, y=19..22)
    c.hline(33, 36, 22, wd[3])
    c.rect(33, 19, 35, 21, wh[5])
    c.hline(33, 35, 19, wh[6])
    c.set(34, 19, og[3])
    c.set(36, 20, wh[4])

    # --- 3) Lush Clustered Indoor Potted Ficus Tree (left: x=1..11, y=3..29) ---
    c.rect(3, 21, 9, 23, sl[1])
    c.hline(3, 9, 20, kn[4])
    c.hline(3, 9, 23, kn[5])
    c.vline(2, 21, 22, kn[3])
    c.vline(10, 21, 22, kn[2])
    c.rect(3, 24, 9, 28, kn[3])
    c.vline(3, 24, 28, kn[4])
    c.vline(9, 24, 28, kn[1])
    c.hline(3, 9, 29, kn[0])

    c.vline(6, 15, 22, wd[3])
    c.vline(7, 16, 22, wd[1])
    c.set(5, 17, wd[4])
    c.set(8, 18, wd[2])

    clusters = [
        (3, 11, 6, 15, 1),
        (6, 12, 10, 16, 0),
        (1, 7, 6, 12, 2),
        (6, 7, 11, 12, 1),
        (3, 3, 9, 8, 2),
    ]
    for cx0, cy0, cx1, cy1, boost in clusters:
        for fy in range(cy0, cy1 + 1):
            for fx in range(cx0, cx1 + 1):
                if (fx in (cx0, cx1)) and (fy in (cy0, cy1)):
                    continue
                lit = (cx1 - fx) + (cy1 - fy) + boost
                if lit >= 6:
                    col = fl[6]
                elif lit >= 4:
                    col = fl[5]
                elif lit >= 3:
                    col = fl[4]
                elif lit >= 2:
                    col = fl[3]
                else:
                    col = fl[2]
                c.set(fx, fy, col)
    for px, py in [(5, 8), (6, 9), (4, 12), (7, 12), (8, 10), (3, 10)]:
        c.set(px, py, fl[1])

    return c.save("mo2k-c10-counseling-sofa")


# ---------------------------------------------------------------------------
# 8. mo2k-c10-counselor-chair (2x2 = 32x32, Class A)
# Cozy sage-green upholstered therapist armchair beside a wooden side table
# with clipboard, hourglass, and teacup
# ---------------------------------------------------------------------------
def gen_counselor_chair() -> Path:
    c = Canvas(32, 32)
    md = R["midori"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    st = R["steel"]
    cw = R["coolwhite"]

    # Ground contact shadows
    c.shadow_band(2, 28, 19, 30)
    c.shadow_band(19, 28, 31, 30)

    # --- 1) Cozy Sage-Green Upholstered Therapist Armchair (x=1..18, y=4..29, Class A) ---
    # 5px deep backrest 3/4 rectangular top plane: x=2..17, y=4..8 (soft transition, NO dark trench at y=8!)
    c.rect(2, 4, 17, 8, md[5])
    c.three_side_top(2, 4, 17, 8, md[1])
    c.hline(3, 16, 5, md[6])
    c.hline(2, 17, 9, md[7])
    c.set(2, 9, md[1])
    c.set(17, 9, md[1])

    # Front tufted backrest (x=2..17, y=10..15)
    c.rect(2, 10, 17, 15, md[4])
    c.vline(2, 10, 15, md[1])
    c.vline(17, 10, 15, md[1])
    c.set(7, 11, md[2])
    c.set(12, 11, md[2])
    c.set(7, 12, md[6])
    c.set(12, 12, md[6])

    # Warm cream lumbar pillow nestled against backrest (x=5..14, y=13..16)
    c.rect(5, 13, 14, 16, cr[5])
    c.hline(6, 13, 13, cr[6])
    c.hline(5, 14, 16, cr[3])

    # Deep 3/4 seat cushion top plane: x=5..14, y=16..20 (5px deep!)
    c.rect(5, 16, 14, 20, md[5])
    c.hline(5, 14, 16, md[3])

    # Left & Right Padded Sage Armrests (x=1..4 & x=15..18): 5px flat top y=12..16 + front y=17..24
    for ax0 in (1, 15):
        ax1 = ax0 + 3
        c.rect(ax0, 12, ax1, 16, md[5])
        c.three_side_top(ax0, 12, ax1, 16, md[1])
        c.hline(ax0 + 1, ax1 - 1, 13, md[6])
        c.hline(ax0, ax1, 17, md[7])
        c.set(ax0, 17, md[1])
        c.set(ax1, 17, md[1])
        c.rect(ax0, 18, ax1, 24, md[3])
        c.vline(ax0, 18, 24, md[0])
        c.vline(ax1, 18, 24, md[0])
        c.hline(ax0, ax1, 24, md[1])
        c.vline(ax0 + 1, 18, 23, md[4])

    # Seat Front Apron & Oak Base Trim (y=21..25) + Tapered Wooden Legs (y=26..29)
    c.hline(5, 14, 21, md[6])
    c.rect(5, 22, 14, 24, md[3])
    c.hline(1, 18, 25, cd[4])
    for lx in (2, 16):
        c.vline(lx, 26, 29, wd[3])
        c.vline(lx + 1, 26, 29, dw[1])
    c.vline(4, 26, 27, dw[2])
    c.vline(14, 26, 27, dw[2])

    # --- 2) Wooden Side Table (x=19..30, y=13..29, Class A) ---
    # 6px deep flat rectangular oak tabletop: y=13..18
    c.rect(19, 13, 30, 18, cd[5])
    c.three_side_top(19, 13, 30, 18, wd[1])
    c.hline(20, 29, 14, cd[6])
    c.hline(19, 30, 19, cd[3])
    c.hline(19, 30, 20, dw[1])
    c.rect(19, 21, 30, 24, cd[4])
    c.box_outline(19, 21, 30, 24, wd[1])
    c.set(24, 22, yl[4])           # brass drawer knob
    c.rect(20, 26, 29, 27, cd[3])
    for lx in (19, 29):
        c.vline(lx, 24, 29, wd[3])
        c.vline(lx + 1, 24, 29, dw[1])

    # --- Side Table Storytelling Props (well-spaced) ---
    # 1) Therapist Clipboard with counseling notes (x=20..24, y=14..17)
    c.rect(20, 14, 24, 17, wd[4])
    c.rect(21, 15, 23, 17, wh[6])
    c.set(22, 14, st[6])
    c.hline(21, 23, 16, cw[2])

    # 2) Porcelain Teacup on Saucer (x=20..23, y=10..12)
    c.hline(20, 23, 12, wh[4])
    c.rect(21, 10, 23, 11, wh[6])
    c.set(22, 10, og[3])

    # 3) Brass & Glass Session Hourglass (x=26..29, y=8..14)
    c.hline(26, 29, 8, yl[4])
    c.hline(26, 29, 14, yl[3])
    c.rect(27, 9, 28, 10, gl[6])
    c.set(27, 10, og[4])
    c.set(27, 11, gl[5])
    c.rect(27, 12, 28, 13, og[4])
    c.set(28, 12, gl[6])

    return c.save("mo2k-c10-counselor-chair")


# ---------------------------------------------------------------------------
# 9. mo2k-c10-optician-lens-tb (2x2 = 32x32, Class A)
# Optical clinic wooden fitting desk displaying an open velvet trial-lens
# case, mirror, and frame trays
# ---------------------------------------------------------------------------
def gen_optician_lens_tb() -> Path:
    c = Canvas(32, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    mp = R["maple"]
    nv = R["navy"]
    yl = R["yellow"]
    ku = R["kuro"]

    # Ground contact shadow
    c.shadow_band(3, 29, 30, 31)

    # --- Main Optical Fitting Desk (x=2..29, y=10..29, Class A) ---
    # 8px deep flat rectangular warm oak tabletop: y=10..17
    c.rect(2, 10, 29, 17, cd[5])
    c.three_side_top(2, 10, 29, 17, wd[1])
    c.hline(3, 28, 11, cd[6])
    c.vline(3, 11, 17, cd[6])

    # Crisp 1px front tabletop edge (y=18) + 1px under-lip eave shadow (y=19)
    c.hline(2, 29, 18, wh[5])
    c.set(2, 18, wd[1])
    c.set(29, 18, wd[1])
    c.hline(2, 29, 19, dw[1])

    # Left Desk Side Panel & recessed kneehole (x=2..16, y=20..29)
    c.rect(2, 20, 4, 29, cd[4])
    c.box_outline(2, 20, 4, 29, wd[1])
    c.vline(3, 20, 28, cd[5])
    c.rect(5, 20, 16, 26, dw[2])
    c.hline(5, 16, 20, dw[0])

    # Tucked Optician Round Swivel Stool inside kneehole (x=7..14, y=22..29, 4px elliptical cushion!)
    c.hline(8, 13, 22, nv[4])
    c.rect(7, 23, 14, 24, nv[3])
    c.hline(8, 13, 23, nv[5])
    c.hline(8, 13, 25, nv[1])
    c.vline(10, 26, 28, st[5])     # chrome gas-lift column
    c.vline(11, 26, 28, st[2])
    c.hline(8, 13, 28, st[4])      # caster star base
    c.set(8, 29, ku[1])
    c.set(13, 29, ku[1])

    # Right 2-Drawer Clinical White-and-Oak Storage Pedestal (x=17..29, y=20..29)
    c.rect(17, 20, 29, 29, cd[4])
    c.box_outline(17, 20, 29, 29, wd[1])
    c.rect(18, 21, 28, 24, cw[5])
    c.hline(18, 28, 24, cw[2])
    c.hline(21, 25, 22, st[4])
    c.rect(18, 25, 28, 28, cw[4])
    c.hline(18, 28, 25, wh[6])
    c.hline(21, 25, 26, st[4])

    # --- Desktop Storytelling Props ---
    # 1) Iconic Open Velvet Optical Trial-Lens Case (left: x=4..16, y=3..16)
    c.rect(4, 3, 16, 8, dw[2])
    c.box_outline(4, 3, 16, 8, dw[0])
    c.hline(5, 15, 3, wd[4])
    c.rect(5, 4, 15, 7, mp[2])
    c.rect(8, 5, 12, 6, wh[5])
    c.set(6, 8, yl[4])
    c.set(14, 8, yl[4])

    c.rect(4, 9, 16, 16, mp[1])
    c.box_outline(4, 9, 16, 16, dw[1])
    for lx in (6, 8, 10, 12, 14):
        c.set(lx, 10, st[6])
        c.set(lx, 11, gl[6])
        c.set(lx, 13, yl[4])
        c.set(lx, 14, gl[5])
    c.hline(8, 12, 15, st[6])
    c.set(8, 15, wh[6])
    c.set(12, 15, wh[6])

    # 2) Upright Chrome Tabletop Fitting Mirror (x=18..22, y=2..11)
    c.rect(18, 2, 22, 8, gl[5])
    c.box_outline(18, 2, 22, 8, st[4])
    c.set(19, 3, wh[6])
    c.set(20, 4, wh[6])
    c.set(21, 5, gl[6])
    c.vline(20, 9, 11, st[5])
    c.hline(19, 21, 11, st[6])

    # 3) White Eyeglass Frame Display Tray (x=22..28, y=11..16)
    c.rect(22, 11, 28, 16, wh[6])
    c.box_outline(22, 11, 28, 16, cw[2])
    c.set(23, 12, nv[1])
    c.set(24, 12, gl[5])
    c.set(25, 12, nv[1])
    c.set(26, 12, gl[5])
    c.set(27, 12, nv[1])

    c.set(23, 14, mp[3])
    c.set(24, 14, gl[5])
    c.set(25, 14, mp[3])
    c.set(26, 14, gl[5])
    c.set(27, 14, mp[3])

    return c.save("mo2k-c10-optician-lens-tb")


# ---------------------------------------------------------------------------
# 10. mo2k-c10-pet-scale-floor (2x1 = 32x16, Class A)
# Low flat stainless-and-rubber veterinary walk-on dog weight scale with
# small digital wall readout
# ---------------------------------------------------------------------------
def gen_pet_scale_floor() -> Path:
    c = Canvas(32, 16)
    st = R["steel"]
    wh = R["white"]
    ku = R["kuro"]
    tl = R["teal"]
    bl = R["blue"]

    # Ground contact shadow
    c.shadow_band(3, 14, 30, 15)

    # --- Small Digital Wall/Bracket Readout Unit at back-right (x=17..27, y=0..5) ---
    c.rect(17, 0, 27, 4, st[5])
    c.box_outline(17, 0, 27, 4, st[1])
    c.hline(18, 26, 0, wh[5])
    c.rect(18, 1, 24, 3, ku[0])
    c.set(19, 2, tl[5])
    c.set(20, 2, tl[4])
    c.set(22, 2, tl[5])
    c.set(23, 2, tl[5])
    c.set(25, 2, bl[4])            # blue tare/hold button
    c.vline(22, 4, 5, st[5])
    c.vline(23, 4, 5, st[1])

    # --- Low Walk-On Veterinary Scale Platform (x=2..29, y=5..14, Class A) ---
    # 7px deep flat rectangular 3/4 top plane: y=5..11
    c.rect(2, 5, 29, 11, st[5])
    c.three_side_top(2, 5, 29, 11, st[1])
    c.hline(3, 28, 5, st[6])
    c.vline(3, 6, 11, st[6])
    # Brushed stainless corner sheen
    c.set(4, 5, wh[5])
    c.set(5, 5, wh[5])
    c.set(27, 11, st[6])

    # Recessed non-slip ribbed rubber mat on top plane (x=4..27, y=6..10)
    c.rect(4, 6, 27, 10, ku[2])
    c.hline(4, 27, 6, ku[1])
    for gx in range(6, 26, 2):
        c.set(gx, 7, ku[3])
        c.set(gx, 9, ku[3])
    # Two cute teal paw-target decals for dogs to step onto
    for px in (9, 20):
        c.rect(px, 8, px + 1, 9, tl[4])
        c.set(px - 1, 7, tl[3])
        c.set(px + 2, 7, tl[3])

    # Crisp 1px gleaming stainless front bevel edge (y=12)
    c.hline(2, 29, 12, wh[6])
    c.set(2, 12, st[1])
    c.set(29, 12, st[1])

    # 2px Front Vertical Stainless Scale Apron & Rubber Leveling Feet (y=13..14)
    c.hline(2, 29, 13, st[3])
    c.set(2, 13, st[0])
    c.set(29, 13, st[0])
    c.hline(13, 18, 13, st[5])
    c.hline(3, 28, 14, st[1])
    c.rect(3, 14, 5, 14, ku[0])
    c.rect(26, 14, 28, 14, ku[0])

    return c.save("mo2k-c10-pet-scale-floor")


# ---------------------------------------------------------------------------
# Labeled 4x QA Contact Sheet Generator -> preview_4x.png
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c10-vet-exam-table", "3x2 Class A", gen_vet_exam_table),
    ("mo2k-c10-vet-kennel-bank", "3x3 Class A", gen_vet_kennel_bank),
    ("mo2k-c10-vet-groom-tub", "3x2 Class A", gen_vet_groom_tub),
    ("mo2k-c10-vet-rx-food-shf", "2x3 Class A", gen_vet_rx_food_shf),
    ("mo2k-c10-baby-incubator", "2x2 Class A", gen_baby_incubator),
    ("mo2k-c10-baby-bassinet-row", "3x2 Class C", gen_baby_bassinet_row),
    ("mo2k-c10-counseling-sofa", "3x2 Class A", gen_counseling_sofa),
    ("mo2k-c10-counselor-chair", "2x2 Class A", gen_counselor_chair),
    ("mo2k-c10-optician-lens-tb", "2x2 Class A", gen_optician_lens_tb),
    ("mo2k-c10-pet-scale-floor", "2x1 Class A", gen_pet_scale_floor),
]


def build_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 248
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c10_b08 (Vet Clinic / OB-GYN / Nursery / Therapy / Optical) 4x QA Sheet [fable-city locked]",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, meta, png_path) in enumerate(paths):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 4, cy + cell_h - 4], fill=(44, 47, 62, 255), outline=(76, 82, 104, 255))

        sp = Image.open(png_path).convert("RGBA")
        up = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)

        stage_w = cell_w - 24
        stage_h = cell_h - 54
        sx = cx + 12 + (stage_w - up.width) // 2
        sy = cy + 12 + (stage_h - up.height) // 2

        for ty in range(0, up.height, 8):
            for tx in range(0, up.width, 8):
                chk = (58, 62, 78, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (50, 54, 68, 255)
                draw.rectangle([sx + tx, sy + ty, min(sx + tx + 7, sx + up.width - 1), min(sy + ty + 7, sy + up.height - 1)], fill=chk)

        sheet.alpha_composite(up, (sx, sy))

        short = item_id.replace("mo2k-c10-", "")
        draw.text((cx + 12, cy + cell_h - 36), short, fill=(242, 238, 234, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 20), f"{meta} ({sp.width}x{sp.height}px)", fill=(164, 220, 192, 255), font=font)

    out = HERE / "preview_4x.png"
    sheet.save(out, "PNG")
    return out


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        p = fn()
        generated.append((item_id, meta, p))
        print(f"Generated {p.relative_to(ROOT)}")
    preview = build_preview_4x(generated)
    print(f"Generated {preview.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
