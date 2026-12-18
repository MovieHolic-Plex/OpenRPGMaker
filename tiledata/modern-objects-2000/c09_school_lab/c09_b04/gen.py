#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 - Batch c09_b04
(과학실·화학 실험실·생물실 10종)

100% locked to harness/object-gen-v2/palettes/fable-city.json:
- palette_violations = 0
- alpha_violations = 0 (binary alpha 0 or 255)
- pure_black (#000000) = 0
- Strict Form-Class A/B/C 3/4 orthographic perspective (zero side faces, zero trapezoids)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


class Canvas:
    """Pixel-exact RGBA canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        ix0 = int(cx - rx - 1)
        ix1 = int(cx + rx + 2)
        iy0 = int(cy - ry - 1)
        iy1 = int(cy + ry + 2)
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def save(self, path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        self.img.save(path)


# ---------------------------------------------------------------------------
# 1. mo2k-c09-chem-lab-bench (4x2 = 64x32, Class A)
# Heavy black-epoxy school chemistry lab bench fitted with brass gas taps,
# glassware flasks, blue/amber beakers, and burner
# ---------------------------------------------------------------------------
def make_chem_lab_bench() -> Canvas:
    c = Canvas(64, 32)
    ku = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    or_ = P["orange"]
    ye = P["yellow"]
    gr = P["green"]
    te = P["teal"]
    rd = P["red"]
    wd = P["cedar"]
    pv = P["pavement"]

    # Ground contact shadow
    c.hline(3, 62, 31, pv[0])
    c.set(62, 30, pv[0])

    # Strictly vertical Class A outer cabinet silhouette: x=2..61, y=10..30
    c.rect(2, 19, 61, 30, cw[3])
    c.vline(2, 10, 30, ku[0])
    c.vline(61, 10, 30, ku[0])
    c.hline(2, 61, 30, ku[1])       # dark chemical-resistant rubber kickplate
    c.hline(3, 60, 29, ku[2])

    # Eave shadow directly under black-epoxy overhang
    c.hline(3, 60, 19, st[1])
    c.hline(3, 60, 20, cw[2])

    # Left double cabinet bay (x=4..22, y=21..28)
    c.rect(4, 21, 22, 28, cw[4])
    c.box_outline(4, 21, 22, 28, cw[1])
    c.vline(13, 21, 28, cw[1])
    c.vline(5, 22, 27, cw[5])
    c.vline(14, 22, 27, cw[5])
    c.vline(11, 23, 25, st[3])
    c.vline(15, 23, 25, st[3])
    c.set(11, 23, st[5])
    c.set(15, 23, st[5])

    # Center utility drawers bay (x=24..39, y=21..28)
    c.rect(24, 21, 39, 28, cw[3])
    c.box_outline(24, 21, 39, 28, cw[1])
    c.hline(24, 39, 24, cw[1])
    c.hline(25, 38, 22, cw[5])
    c.hline(25, 38, 25, cw[4])
    c.hline(30, 33, 23, st[3])
    c.hline(30, 33, 26, st[3])
    # Chemical safety tags
    c.rect(6, 22, 8, 23, bl[3])
    c.rect(55, 22, 57, 23, ye[3])

    # Right double cabinet bay (x=41..59, y=21..28)
    c.rect(41, 21, 59, 28, cw[4])
    c.box_outline(41, 21, 59, 28, cw[1])
    c.vline(50, 21, 28, cw[1])
    c.vline(42, 22, 27, cw[5])
    c.vline(51, 22, 27, cw[5])
    c.vline(48, 23, 25, st[3])
    c.vline(52, 23, 25, st[3])
    c.set(48, 23, st[5])
    c.set(52, 23, st[5])

    # Class A Heavy Black-Epoxy Top Deck (7px deep: y=10..16, front bevel y=17, slab lip y=18)
    c.hline(2, 61, 10, ku[0])
    c.rect(3, 11, 60, 16, ku[2])
    c.hline(3, 60, 11, ku[4])       # crisp rear epoxy rim sheen so deck pops cleanly
    c.vline(3, 11, 16, ku[4])       # left rim sheen
    c.vline(60, 11, 16, ku[1])      # right rim shade
    c.rect(5, 12, 23, 14, ku[3])    # subtle top-left satin sheen
    c.hline(3, 60, 17, ku[5])       # crisp 1px front bevel highlight
    c.hline(3, 42, 17, ku[6])
    c.hline(2, 61, 18, ku[1])       # thick front epoxy slab lip

    # Recessed dark lab sink basin in back-center (x=27..35, y=11..15)
    c.rect(27, 11, 35, 14, ku[0])
    c.rect(28, 12, 34, 14, ku[1])
    c.hline(27, 35, 15, ku[4])
    # Gooseneck chrome lab water tap behind sink (x=31..33, y=6..11)
    c.vline(31, 6, 11, st[5])
    c.vline(32, 6, 11, st[2])
    c.hline(32, 33, 5, st[6])
    c.set(34, 6, st[4])
    c.set(34, 7, gl[6])             # tiny water drop glint

    # Two twin brass gas taps (x=17 and x=43)
    for gx in (17, 43):
        c.rect(gx, 12, gx + 1, 13, ye[1])
        c.vline(gx, 9, 12, ye[4])
        c.vline(gx + 1, 9, 12, or_[2])
        c.set(gx - 1, 10, ye[4])
        c.set(gx + 2, 10, ye[3])
        c.set(gx, 8, ye[5])

    # --- Prop 1 (Left, x=5..14): Ring stand + Bunsen burner + boiling round flask ---
    c.rect(5, 14, 13, 15, st[2])
    c.vline(6, 2, 15, st[4])
    c.vline(7, 2, 14, st[1])
    # Bunsen burner under gauze (x=9..12, y=12..15)
    c.hline(8, 12, 15, st[4])
    c.vline(10, 12, 14, ye[4])
    c.vline(11, 12, 14, or_[2])
    # Glowing blue-orange flame at y=10..11
    c.set(10, 11, gl[6])
    c.set(11, 11, gl[5])
    c.set(9, 10, gl[5])
    c.set(10, 10, ye[5])
    c.set(11, 10, or_[4])
    # Wire gauze shelf at y=9
    c.hline(7, 14, 9, st[5])
    # Round-bottom boiling flask with cyan-blue liquid (x=8..13, y=2..8)
    c.hline(10, 11, 1, wh[6])
    c.rect(10, 2, 11, 4, gl[5])
    c.hline(9, 12, 5, gl[5])
    c.rect(8, 6, 13, 8, bl[3])
    c.rect(9, 6, 12, 7, bl[4])
    c.hline(9, 12, 5, gl[6])
    c.set(9, 6, wh[6])
    c.set(11, 7, gl[6])

    # --- Prop 2 (Center-Left, x=20..25): Glowing Green Erlenmeyer Conical Flask ---
    c.hline(22, 23, 5, wh[6])
    c.rect(22, 6, 23, 8, gl[5])
    c.rect(21, 9, 24, 11, gl[4])
    c.rect(20, 12, 25, 15, gr[3])
    c.rect(21, 12, 24, 14, gr[4])
    c.hline(21, 24, 11, gr[5])      # bright glowing green meniscus
    c.set(21, 9, wh[6])
    c.set(21, 13, wh[6])
    c.hline(20, 25, 16, ku[0])

    # --- Prop 3 (Center-Right, x=37..50): Cobalt-Blue & Warm-Amber Graduated Beakers ---
    # Tall Blue Beaker (x=37..41, y=7..15)
    c.hline(37, 41, 7, wh[6])
    c.rect(37, 8, 41, 15, gl[2])
    c.rect(38, 10, 40, 14, bl[4])
    c.hline(38, 40, 10, bl[5])
    c.vline(37, 8, 14, gl[5])
    c.set(39, 11, wh[6])
    c.set(39, 13, wh[6])
    c.hline(37, 41, 16, ku[0])

    # Amber Reagent Bottle / Beaker (x=46..50, y=9..15)
    c.hline(47, 49, 8, rd[4])       # red screw cap
    c.rect(46, 9, 50, 15, or_[2])
    c.rect(47, 10, 49, 14, or_[4])
    c.rect(47, 11, 49, 12, wh[6])   # crisp white chemical label
    c.vline(46, 9, 14, ye[4])
    c.hline(46, 50, 16, ku[0])

    # --- Prop 4 (Right, x=52..59): Wooden Test-Tube Rack with 4 colorful tubes ---
    c.hline(52, 59, 11, wd[5])
    c.hline(52, 59, 15, wd[4])
    c.vline(52, 11, 15, wd[3])
    c.vline(59, 11, 15, wd[2])
    for idx, tc in enumerate((rd[4], bl[4], ye[4], te[4])):
        tx = 53 + idx * 2
        if tx <= 58:
            c.set(tx, 7, wh[6])
            c.set(tx, 8, gl[5])
            c.vline(tx, 9, 14, tc)

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c09-fume-hood-lab (3x3 = 48x48, Class A)
# White-and-charcoal laboratory chemical fume hood with glowing interior
# sash window, bubbling green flask, and gauge panel
# ---------------------------------------------------------------------------
def make_fume_hood_lab() -> Canvas:
    c = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    gl = P["glass"]
    gr = P["green"]
    te = P["teal"]
    ye = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground shadow
    c.hline(3, 46, 47, pv[0])
    c.vline(46, 44, 47, pv[0])

    # Strictly vertical Class A outer housing: x=2..45, y=3..46
    # Class A Top Deck (6px deep: y=3..8)
    c.hline(2, 45, 3, cw[1])
    c.rect(3, 4, 44, 8, cw[4])
    c.hline(3, 44, 4, cw[5])
    c.rect(4, 5, 20, 7, cw[5])
    c.hline(2, 45, 9, wh[6])        # crisp 1px front roof edge
    c.hline(2, 45, 10, cw[2])       # eave transition

    # Cylindrical exhaust duct collar rising from center of top deck (y=1..6, ellipse >=4px)
    c.rect(20, 2, 27, 6, st[2])
    c.vline(20, 2, 6, st[4])
    c.vline(21, 2, 6, st[5])
    c.vline(27, 2, 6, st[1])
    c.hline(20, 27, 6, st[1])       # collar seam on roof deck
    c.ellipse_fill(23.5, 2.2, 3.8, 1.8, st[5])
    c.ellipse_fill(23.5, 2.2, 2.6, 1.0, ku[1])

    # Main vertical cabinet walls
    c.rect(2, 10, 45, 46, cw[3])
    c.vline(2, 3, 46, cw[0])
    c.vline(45, 3, 46, st[1])

    # Upper Header / Gauge & Airflow Control Panel (y=11..15)
    c.rect(4, 11, 43, 15, cw[4])
    c.hline(4, 43, 15, cw[1])
    # Digital airflow LCD module (x=6..17, y=12..14)
    c.rect(6, 12, 17, 14, ku[1])
    c.rect(7, 13, 11, 13, gr[4])
    c.set(13, 13, gr[5])
    c.set(15, 13, ye[4])
    # Two round dial pressure gauges (x=21..24 and x=27..30)
    for dx in (21, 27):
        c.rect(dx, 12, dx + 3, 14, st[2])
        c.rect(dx + 1, 12, dx + 2, 14, wh[6])
        c.set(dx + 1, 13, rd[3])
    # Rocker switches on right (x=35..42)
    c.rect(35, 12, 36, 14, bl[3])
    c.rect(38, 12, 39, 14, or_[3])
    c.rect(41, 12, 42, 14, gr[3])

    # Side pilasters framing the fume chamber (x=3..6 and x=41..44, y=16..32)
    c.rect(3, 16, 6, 32, cw[4])
    c.vline(4, 16, 32, cw[5])
    c.vline(6, 16, 32, cw[1])
    c.rect(41, 16, 44, 32, cw[3])
    c.vline(41, 16, 32, cw[1])

    # Glowing Interior Fume Chamber (x=7..40, y=16..31)
    # Upper part behind glass sash (y=18..25) gets deep blue-slate glass tint `gl[1]`,
    # Lower open hand-access gap under sash (y=28..31) gets charcoal interior `ku[2]`!
    c.rect(7, 16, 40, 25, gl[1])
    c.rect(7, 28, 40, 31, ku[2])
    # Top fluorescent chamber light strip!
    c.hline(8, 39, 16, wh[6])
    c.hline(8, 39, 17, gl[6])
    # Back baffle exhaust slots visible through glass
    c.hline(10, 37, 20, gl[0])
    c.hline(10, 37, 23, gl[0])
    # Interior charcoal work deck inside chamber (y=29..31)
    c.rect(7, 29, 40, 31, ku[3])
    c.hline(7, 40, 29, ku[4])

    # Interior apparatus 1: Hotplate stirrer + Bubbling Glowing Green Flask (x=16..24)
    c.rect(16, 29, 24, 30, cw[4])
    c.set(18, 29, rd[4])
    c.set(22, 29, gr[4])
    # Large bubbling green Erlenmeyer flask (x=17..23, y=20..28)
    c.hline(19, 21, 20, wh[6])
    c.rect(19, 21, 21, 22, gl[5])
    c.rect(18, 23, 22, 24, gr[4])
    c.rect(17, 25, 23, 28, gr[3])
    c.rect(18, 25, 22, 27, gr[5])
    c.set(19, 25, wh[6])
    c.set(21, 24, wh[6])
    # Rising green vapor bubbles above flask!
    c.set(20, 19, gr[5])
    c.set(18, 18, te[5])
    c.set(22, 18, gr[5])

    # Interior apparatus 2: Amber reagent bottle on left (x=10..13, y=24..29)
    c.rect(11, 23, 12, 24, rd[4])
    c.rect(10, 25, 13, 29, or_[2])
    c.vline(10, 25, 28, or_[4])
    c.rect(11, 26, 12, 27, wh[5])

    # Interior apparatus 3: Blue condenser flask & clamp stand on right (x=29..36)
    c.vline(35, 19, 29, st[4])
    c.hline(32, 36, 29, st[2])
    c.hline(31, 35, 23, st[4])
    c.rect(29, 22, 32, 24, gl[5])
    c.rect(28, 25, 33, 28, bl[4])
    c.hline(29, 32, 25, gl[6])
    c.set(29, 26, wh[6])

    # Sliding Tempered Glass Sash Window Frame & Rail (x=7..40, y=16..27)
    c.vline(7, 16, 26, st[4])
    c.vline(40, 16, 26, st[3])
    c.hline(7, 40, 26, st[5])       # stainless sash bottom rail
    c.hline(7, 40, 27, ku[1])       # caution bar backing
    for sx in range(9, 39, 4):
        c.set(sx, 27, ye[4])
        c.set(sx + 1, 27, ye[4])
    c.hline(20, 27, 26, wh[6])      # center sash pull handle
    # Crisp diagonal glass reflection streaks on sash pane (y=18..24)
    for d in range(5):
        c.set(9 + d, 19 + d, gl[6])
        c.set(10 + d, 19 + d, gl[5])
        c.set(32 + d, 18 + d, gl[6])

    # Protruding Charcoal Epoxy Airfoil Sill Lip (y=32..34)
    c.hline(2, 45, 32, ku[5])
    c.hline(2, 45, 33, ku[2])
    c.hline(3, 44, 34, ku[0])

    # Lower Acid/Solvent Safety Base Cabinet (y=35..46)
    c.rect(4, 35, 43, 44, cw[3])
    c.box_outline(4, 35, 23, 44, cw[1])
    c.box_outline(24, 35, 43, 44, cw[1])
    c.rect(5, 36, 22, 43, cw[4])
    c.rect(25, 36, 42, 43, cw[4])
    c.hline(5, 22, 36, cw[5])
    c.hline(25, 42, 36, cw[5])
    c.vline(21, 38, 41, st[2])
    c.vline(26, 38, 41, st[2])
    # Safety warning badges on lower doors
    c.rect(11, 38, 15, 41, ye[4])
    c.box_outline(11, 38, 15, 41, or_[2])
    c.set(13, 39, rd[3])
    c.rect(32, 38, 36, 41, bl[4])
    c.box_outline(32, 38, 36, 41, bl[1])
    c.hline(33, 35, 39, wh[6])

    # Dark base plinth (y=45..46)
    c.rect(2, 45, 45, 46, ku[1])
    c.hline(3, 44, 45, ku[2])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c09-reagent-cabinet (2x3 = 32x48, Class A)
# Tall safety reagent storage cabinet behind glass doors lined with
# amber/blue chemical bottles and hazard diamonds
# ---------------------------------------------------------------------------
def make_reagent_cabinet() -> Canvas:
    c = Canvas(32, 48)
    tl = P["tile"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    gl = P["glass"]
    or_ = P["orange"]
    ye = P["yellow"]
    bl = P["blue"]
    gr = P["green"]
    rd = P["red"]
    te = P["teal"]
    pv = P["pavement"]

    # Ground shadow
    c.hline(3, 30, 47, pv[0])
    c.vline(30, 44, 47, pv[0])

    # Strictly vertical Class A outer cabinet silhouette: x=2..29, y=2..46
    # Class A Top Deck (6px deep: y=2..7, front edge y=8, eave y=9)
    c.hline(2, 29, 2, tl[1])
    c.rect(3, 3, 28, 7, tl[4])
    c.box_outline(4, 3, 27, 7, tl[5])
    # Small yellow MSDS safety binder & exhaust port cap on top deck
    c.rect(6, 3, 11, 5, ye[4])
    c.hline(6, 11, 6, or_[2])
    c.rect(21, 3, 25, 5, st[4])
    c.hline(21, 25, 3, st[6])

    c.hline(2, 29, 8, tl[6])        # crisp 1px top front edge
    c.hline(2, 29, 9, tl[1])        # eave shadow

    # Main steel cabinet body
    c.rect(2, 10, 29, 46, tl[3])
    c.vline(2, 2, 46, tl[0])
    c.vline(29, 2, 46, tl[0])

    # Upper Glass-Door Display Section (y=10..33)
    for gx0, gx1 in ((4, 14), (17, 27)):
        c.rect(gx0, 11, gx1, 32, gl[0])
        c.box_outline(gx0, 11, gx1, 32, tl[1])

    # 3 interior steel shelves at y=17, 24, 31
    for sy in (17, 24, 31):
        c.hline(5, 13, sy, st[4])
        c.hline(18, 26, sy, st[4])

    # Shelf 1 (y=12..16): Amber & Cobalt reagent bottles
    for bx in (5, 10):
        c.hline(bx + 1, bx + 2, 12, ku[4])
        c.rect(bx, 13, bx + 3, 16, or_[2])
        c.vline(bx, 13, 16, or_[4])
        c.rect(bx + 1, 14, bx + 2, 15, wh[5])
    for bx in (18, 23):
        c.hline(bx + 1, bx + 2, 12, wh[5])
        c.rect(bx, 13, bx + 3, 16, bl[2])
        c.vline(bx, 13, 16, bl[4])
        c.rect(bx + 1, 14, bx + 2, 15, wh[6])

    # Shelf 2 (y=19..23): White HDPE acid jugs, green & amber bottles
    c.hline(6, 7, 19, rd[4])
    c.rect(5, 20, 8, 23, cw[4])
    c.vline(5, 20, 23, wh[6])
    c.set(6, 21, rd[3])
    c.set(11, 19, ku[4])
    c.rect(10, 20, 13, 23, te[2])
    c.vline(10, 20, 23, te[4])
    c.set(11, 21, wh[6])

    c.set(19, 19, bl[4])
    c.rect(18, 20, 21, 23, or_[2])
    c.vline(18, 20, 23, or_[4])
    c.set(19, 21, wh[5])
    c.hline(24, 25, 19, ye[4])
    c.rect(23, 20, 26, 23, bl[2])
    c.vline(23, 20, 23, bl[4])
    c.set(24, 21, ye[4])

    # Shelf 3 (y=26..30): Larger solvent jugs & amber jars
    c.hline(6, 8, 26, rd[3])
    c.rect(5, 27, 9, 30, or_[1])
    c.vline(5, 27, 30, or_[3])
    c.rect(6, 28, 8, 29, ye[4])
    c.rect(11, 27, 13, 30, bl[3])
    c.set(12, 26, wh[6])

    c.hline(19, 21, 26, bl[4])
    c.rect(18, 27, 22, 30, cw[4])
    c.vline(18, 27, 30, wh[6])
    c.rect(19, 28, 21, 29, bl[3])
    c.rect(24, 27, 26, 30, gr[2])
    c.vline(24, 27, 30, gr[4])
    c.set(25, 26, ku[4])

    # Crisp diagonal glass highlights across both panes
    for d in range(4):
        c.set(6 + d, 13 + d, gl[6])
        c.set(19 + d, 20 + d, gl[6])

    # Center mullion chrome lock & handles (x=15..16)
    c.vline(15, 10, 33, tl[4])
    c.vline(16, 10, 33, tl[2])
    c.vline(14, 20, 23, st[5])
    c.vline(17, 20, 23, st[5])

    # Horizontal divider waist rail (y=33..34)
    c.hline(3, 28, 33, tl[5])
    c.hline(3, 28, 34, tl[1])

    # Lower Solid Safety Doors with Hazard Diamonds (y=35..44)
    c.rect(4, 35, 14, 44, tl[3])
    c.box_outline(4, 35, 14, 44, tl[1])
    c.hline(5, 13, 35, tl[4])
    c.rect(17, 35, 27, 44, tl[3])
    c.box_outline(17, 35, 27, 44, tl[1])
    c.hline(18, 26, 35, tl[4])
    # Lower door handles
    c.vline(13, 38, 40, st[5])
    c.vline(18, 38, 40, st[5])

    # NFPA 4-Color Hazard Diamond on Left Door (center x=8..9, y=39)
    c.rect(8, 37, 9, 38, rd[4])
    c.rect(6, 39, 7, 40, bl[4])
    c.rect(10, 39, 11, 40, ye[4])
    c.rect(8, 41, 9, 42, wh[6])

    # Yellow Hazard Warning Triangle on Right Door (x=20..24, y=37..40)
    c.set(22, 37, ye[5])
    c.hline(21, 23, 38, ye[4])
    c.hline(20, 24, 39, ye[4])
    c.hline(20, 24, 40, or_[3])
    c.vline(22, 38, 39, ku[0])

    # Dark base plinth (y=45..46)
    c.rect(2, 45, 29, 46, ku[1])
    c.hline(3, 28, 45, tl[1])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c09-microscope-bench (3x2 = 48x32, Class A)
# Clean laboratory bench holding twin brass-and-white optical microscopes,
# petri dishes, specimen jars, and lab notebook
# ---------------------------------------------------------------------------
def make_microscope_bench() -> Canvas:
    c = Canvas(48, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    cd = P["cedar"]
    wd = P["wood"]
    ye = P["yellow"]
    gl = P["glass"]
    gr = P["green"]
    pk = P["pink"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadow
    c.hline(3, 46, 31, pv[0])
    c.set(46, 30, pv[0])

    # Strictly vertical Class A biology bench silhouette: x=2..45, y=11..30
    c.rect(2, 19, 45, 30, cd[4])
    c.vline(2, 11, 30, wd[1])
    c.vline(45, 11, 30, wd[0])

    # Center kneehole recess (x=17..30, y=21..30)
    c.rect(17, 21, 30, 29, wd[1])
    c.hline(17, 30, 21, wd[0])
    c.hline(17, 30, 30, pv[0])

    # Left drawer pedestal (x=3..16, y=20..30)
    c.rect(4, 21, 15, 28, cd[4])
    c.box_outline(4, 21, 15, 28, wd[2])
    c.hline(4, 15, 24, wd[2])
    c.hline(5, 14, 22, cd[5])
    c.hline(5, 14, 25, cd[5])
    c.hline(8, 11, 23, st[4])
    c.hline(8, 11, 26, st[4])
    c.rect(2, 29, 16, 30, ku[1])

    # Right drawer pedestal (x=31..44, y=20..30)
    c.rect(32, 21, 43, 28, cd[4])
    c.box_outline(32, 21, 43, 28, wd[2])
    c.hline(32, 43, 24, wd[2])
    c.hline(33, 42, 22, cd[5])
    c.hline(33, 42, 25, cd[5])
    c.hline(36, 39, 23, st[4])
    c.hline(36, 39, 26, st[4])
    c.rect(31, 29, 45, 30, ku[1])

    # Eave shadow under benchtop
    c.hline(3, 44, 19, wd[1])
    c.hline(3, 44, 20, cd[2])

    # Class A Clean White Laminate Lab Benchtop (6px deep: y=11..16, front edge y=17, bumper y=18)
    c.hline(2, 45, 11, st[2])
    c.rect(3, 12, 44, 16, cw[4])
    c.hline(3, 44, 12, cw[5])
    c.hline(2, 45, 17, wh[6])       # bright front top bevel
    c.hline(2, 45, 18, ku[2])       # dark protective PVC edge bumper

    # --- Twin Brass-and-White Optical Microscopes (x=6..13 and x=19..26) ---
    for mx in (6, 19):
        # Heavy dark charcoal/steel horseshoe base so microscope pops crisply on white deck!
        c.hline(mx, mx + 6, 15, ku[1])
        c.hline(mx, mx + 5, 14, ku[3])
        c.set(mx + 3, 14, gl[6])    # bottom LED condenser lens!
        # Curved pearl-white C-arm rising on left/back (mx..mx+1, y=6..13)
        c.vline(mx, 7, 13, cw[2])
        c.vline(mx + 1, 6, 13, wh[6])
        c.set(mx + 2, 6, wh[6])
        # Brass coarse/fine focus knob on C-arm
        c.set(mx, 11, ye[4])
        c.set(mx + 1, 11, ye[5])
        # Black mechanical stage + glowing glass specimen slide (y=10..11)
        c.hline(mx + 1, mx + 6, 10, ku[1])
        c.hline(mx + 2, mx + 5, 9, gl[6])
        c.set(mx + 3, 9, pk[4])     # stained pink bio slide!
        # Brass revolving objective turret (y=7..8)
        c.rect(mx + 2, 7, mx + 4, 8, ye[4])
        c.set(mx + 4, 8, ye[2])
        # Angled white head + twin brass/black binocular eyepieces (y=3..6)
        c.rect(mx + 2, 5, mx + 4, 6, wh[6])
        c.set(mx + 3, 4, ye[4])
        c.set(mx + 4, 4, ye[3])
        c.set(mx + 4, 3, ku[1])
        c.set(mx + 5, 3, ye[5])

    # --- Petri Dishes with Agar Cultures (x=28..33, y=13..16) ---
    c.rect(28, 13, 30, 14, pk[4])
    c.set(28, 13, wh[6])
    c.hline(28, 30, 15, cw[2])
    c.rect(31, 14, 33, 15, gr[4])
    c.set(31, 14, wh[6])

    # --- Open Biology Lab Notebook (x=34..42, y=12..16) ---
    c.rect(34, 12, 41, 15, bl[2])
    c.rect(35, 12, 37, 14, wh[6])
    c.rect(38, 12, 40, 14, wh[5])
    c.set(36, 13, gr[4])
    c.hline(38, 39, 13, cw[2])

    # --- Preserved Bio Specimen Jar at Back-Right (x=37..42, y=4..11) ---
    c.hline(38, 41, 4, ku[1])
    c.hline(38, 41, 5, st[4])
    c.rect(37, 6, 42, 11, gl[4])
    c.vline(37, 6, 11, gl[6])
    c.vline(42, 6, 11, gl[2])
    c.vline(39, 7, 10, gr[3])
    c.set(40, 8, gr[4])
    c.set(38, 9, gr[5])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c09-skeleton-stand (1x3 = 16x48, Class C)
# Iconic school biology-room full-height cream anatomical skeleton model
# suspended on a rolling chrome stand
# ---------------------------------------------------------------------------
def make_skeleton_stand() -> Canvas:
    c = Canvas(16, 48)
    cr = P["cream"]
    wh = P["white"]
    ik = P["ink"]
    st = P["steel"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Soft ground contact shadow ellipse at bottom (y=45..47)
    c.hline(3, 13, 45, pv[1])
    c.hline(4, 12, 46, pv[1])
    c.hline(5, 11, 47, pv[0])

    # Rolling 5-caster chrome stand base (Class C depth offset: back casters y=43, front casters y=46)
    c.hline(4, 11, 42, st[2])
    c.set(3, 43, ku[1])
    c.set(12, 43, ku[1])
    c.rect(7, 41, 8, 44, st[3])
    c.set(5, 44, st[4])
    c.set(4, 45, st[5])
    c.set(4, 46, ku[1])
    c.set(10, 44, st[4])
    c.set(11, 45, st[3])
    c.set(11, 46, ku[1])
    c.set(8, 45, st[5])
    c.set(8, 46, ku[1])

    # Vertical darker steel support pole behind skeleton + top chrome suspension hook
    c.vline(8, 2, 41, st[1])
    c.vline(7, 1, 3, st[5])
    c.set(8, 1, st[4])

    # --- Anatomical Skeleton (x=2..13, y=3..41) ---
    # Rounded Cranium (x=5..10, y=3..7) tapering to jaw (x=6..9, y=8..10)
    c.hline(6, 9, 3, cr[6])
    c.rect(5, 4, 10, 6, cr[5])
    c.vline(5, 4, 6, cr[6])
    c.vline(10, 4, 6, cr[3])
    c.hline(5, 10, 7, cr[4])
    # Dark eye orbits & nasal aperture
    c.set(6, 6, ik[1])
    c.set(9, 6, ik[1])
    c.set(7, 7, ik[2])
    c.set(8, 7, cr[3])
    # Teeth & mandible (x=6..9, y=8..10)
    c.hline(6, 9, 8, wh[6])
    c.hline(6, 9, 9, cr[4])
    c.set(9, 9, cr[2])
    c.hline(7, 8, 10, cr[4])

    # Cervical vertebrae (y=11)
    c.set(7, 11, cr[4])
    c.set(8, 11, cr[2])

    # Clavicles & shoulder joints (y=12, x=3..12)
    c.hline(3, 12, 12, cr[5])
    c.set(3, 12, cr[6])
    c.set(12, 12, cr[3])

    # Curved Ribcage & Sternum (y=13..20)
    c.vline(7, 13, 22, cr[4])
    c.vline(8, 13, 22, cr[2])
    # Upper ribs (x=5..10, y=13)
    c.hline(5, 10, 13, cr[5])
    c.set(5, 13, cr[6])
    c.set(6, 14, ik[1])
    c.set(9, 14, ik[1])
    # Mid wider ribs (x=4..11, y=15, 17)
    for ry in (15, 17):
        c.hline(4, 11, ry, cr[5])
        c.set(4, ry, cr[6])
        c.set(11, ry, cr[3])
        c.hline(5, 6, ry + 1, ik[1])
        c.hline(9, 10, ry + 1, ik[1])
    # Lower floating ribs tapering inward (x=5..10, y=19)
    c.hline(5, 10, 19, cr[4])
    c.set(5, 19, cr[5])
    c.set(10, 19, cr[2])
    # Bright sternum bone down center chest
    c.vline(7, 13, 18, cr[6])

    # Hanging Arms (Left x=2..3, Right x=12..13, y=13..28)
    c.vline(3, 13, 19, cr[5])
    c.set(3, 20, cr[3])
    c.vline(3, 21, 26, cr[5])
    c.set(2, 27, cr[4])
    c.set(3, 28, cr[5])

    c.vline(12, 13, 19, cr[4])
    c.set(12, 20, cr[2])
    c.vline(12, 21, 26, cr[3])
    c.set(12, 28, cr[4])
    c.set(13, 27, cr[3])

    # Lumbar spine (y=20..22)
    c.set(7, 21, cr[5])
    c.set(8, 21, cr[2])
    c.set(7, 22, cr[4])
    c.set(8, 22, cr[2])

    # Pelvis / Butterfly Iliac Crest (x=4..11, y=23..26)
    c.hline(5, 10, 23, cr[5])
    c.rect(4, 24, 11, 25, cr[4])
    c.set(4, 24, cr[6])
    c.set(5, 24, cr[6])
    c.set(11, 25, cr[2])
    c.set(6, 25, ik[1])
    c.set(9, 25, ik[1])
    c.hline(7, 8, 26, cr[3])

    # Legs with clean gap between left leg (x=5..6) and right leg (x=9..10)
    c.vline(5, 27, 33, cr[5])
    c.vline(6, 27, 33, cr[3])
    c.vline(9, 27, 33, cr[4])
    c.vline(10, 27, 33, cr[2])
    # Knee patella joints (y=34)
    c.set(5, 34, cr[6])
    c.set(6, 34, cr[2])
    c.set(9, 34, cr[5])
    c.set(10, 34, cr[2])
    # Lower legs (y=35..39)
    c.vline(5, 35, 39, cr[5])
    c.vline(6, 35, 39, cr[3])
    c.vline(9, 35, 39, cr[4])
    c.vline(10, 35, 39, cr[2])
    # Skeletal feet (y=40..41)
    c.hline(4, 6, 40, cr[5])
    c.set(4, 41, cr[6])
    c.hline(9, 11, 40, cr[4])
    c.set(11, 41, cr[3])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c09-torso-anatomy (2x2 = 32x32, Class A)
# Lab side cabinet displaying a colorful removable-organ human torso model
# alongside preserved botanical glass jars
# ---------------------------------------------------------------------------
def make_torso_anatomy() -> Canvas:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    kn = P["kinari"]
    pk = P["pink"]
    rd = P["red"]
    br = P["brick"]
    or_ = P["orange"]
    ye = P["yellow"]
    bl = P["blue"]
    gl = P["glass"]
    fl = P["foliage"]
    gr = P["green"]
    pv = P["pavement"]

    # Ground shadow
    c.hline(3, 30, 31, pv[0])
    c.set(30, 30, pv[0])

    # Strictly vertical Class A specimen side cabinet: x=2..29, y=15..30
    c.hline(2, 29, 15, wd[2])
    c.rect(3, 16, 28, 19, cd[5])
    c.hline(3, 28, 16, cd[6])
    c.hline(2, 29, 20, cd[6])
    c.hline(2, 29, 21, wd[2])

    # Lower cabinet body with sliding glass specimen doors (y=22..30)
    c.rect(2, 22, 29, 29, cd[3])
    c.vline(2, 15, 30, wd[1])
    c.vline(29, 15, 30, wd[0])
    c.rect(4, 23, 14, 28, gl[1])
    c.rect(17, 23, 27, 28, gl[1])
    c.box_outline(4, 22, 15, 28, wd[1])
    c.box_outline(16, 22, 27, 28, wd[1])
    # Mini jars inside lower glass cabinet
    c.rect(6, 25, 8, 27, or_[3])
    c.set(7, 24, wh[5])
    c.rect(10, 25, 12, 27, gr[3])
    c.set(11, 24, wh[5])
    c.rect(19, 25, 21, 27, bl[3])
    c.set(20, 24, wh[5])
    c.rect(23, 25, 25, 27, ye[3])
    c.set(24, 24, wh[5])
    c.set(5, 23, gl[5])
    c.set(6, 24, gl[5])
    c.set(18, 23, gl[5])
    c.set(19, 24, gl[5])
    c.rect(2, 29, 29, 30, wd[0])

    # --- Prop 1 (Left, x=5..15, y=1..18): Removable-Organ Human Torso Model ---
    c.rect(5, 17, 15, 18, bl[3])
    c.hline(5, 15, 17, wh[6])
    c.vline(10, 16, 17, st[4])

    # Head & half-exposed brain (x=8..12, y=1..5)
    c.hline(9, 11, 1, kn[5])
    c.rect(8, 2, 10, 4, kn[4])
    c.set(8, 2, kn[5])
    c.rect(11, 2, 12, 4, pk[4])     # exposed brain hemisphere
    c.set(12, 3, rd[3])
    c.set(9, 3, wd[1])
    c.hline(9, 11, 5, kn[3])
    c.set(10, 6, rd[3])             # exposed neck muscle / trachea
    c.set(9, 6, kn[4])
    c.set(11, 6, kn[2])

    # Torso shoulders & opened chest/abdomen cavity (x=5..15, y=7..16)
    c.rect(5, 7, 15, 16, kn[3])
    c.vline(5, 7, 11, kn[5])
    c.vline(15, 7, 11, kn[1])
    c.rect(7, 7, 13, 15, rd[1])
    # Pink Lungs (y=7..10)
    c.rect(7, 7, 9, 10, pk[4])
    c.set(7, 7, pk[5])
    c.rect(11, 7, 13, 10, pk[3])
    c.set(11, 7, pk[4])
    # Heart & major vessels (x=9..10, y=8..10)
    c.rect(9, 9, 10, 10, rd[4])
    c.set(10, 8, bl[4])
    # Liver (x=7..10, y=11..12) & Stomach (x=11..13, y=11..12)
    c.rect(7, 11, 10, 12, br[3])
    c.set(8, 11, br[4])
    c.rect(11, 11, 13, 12, ye[4])
    c.set(11, 12, or_[3])
    # Coiled Intestines (x=7..13, y=13..15)
    c.rect(7, 13, 13, 15, pk[3])
    c.rect(8, 13, 12, 14, or_[4])
    c.set(9, 14, pk[5])
    c.set(11, 13, pk[5])

    # --- Prop 2 (Right, x=18..27): Two Preserved Botanical Glass Jars ---
    # Tall Botanical Fern Specimen Jar (x=18..22, y=6..17)
    c.hline(19, 21, 6, ku[2])
    c.hline(18, 22, 7, st[4])
    c.rect(18, 8, 22, 17, gl[4])
    c.vline(18, 8, 17, gl[6])
    c.vline(22, 8, 17, gl[2])
    c.hline(18, 22, 18, wd[2])
    c.vline(20, 9, 15, fl[3])
    c.set(19, 10, fl[5])
    c.set(21, 11, fl[4])
    c.set(19, 12, fl[5])
    c.set(21, 13, fl[4])
    c.hline(19, 21, 16, wh[6])      # specimen ID label at bottom of jar

    # Shorter Preserved Red Flower/Fungi Jar (x=23..27, y=10..18)
    c.hline(24, 26, 10, ye[3])
    c.rect(23, 11, 27, 18, gl[3])
    c.vline(23, 11, 18, gl[6])
    c.vline(27, 11, 18, gl[1])
    c.vline(25, 14, 16, fl[4])
    c.rect(24, 12, 26, 14, rd[4])
    c.set(24, 12, or_[4])
    c.set(25, 13, wh[6])
    c.hline(24, 26, 17, wh[5])      # specimen ID label

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c09-periodic-table (3x2 = 48x32, Class B)
# Crisp color-coded wall-mounted Periodic Table of Elements educational chart
# in clean aluminum frame
# ---------------------------------------------------------------------------
def make_periodic_table() -> Canvas:
    c = Canvas(48, 32)
    st = P["steel"]
    wh = P["white"]
    cw = P["coolwhite"]
    ku = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    ye = P["yellow"]
    gr = P["green"]
    te = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    md = P["midori"]
    sw = P["straw"]
    tl = P["tile"]
    pv = P["pavement"]

    # Subtle wall drop shadow
    c.hline(3, 46, 29, pv[1])
    c.vline(46, 4, 29, pv[1])

    # Top wall-hanging rings
    c.set(8, 2, st[4])
    c.set(39, 2, st[4])

    # Class B Slim Brushed-Aluminum Wall Frame (x=2..45, y=3..28)
    c.rect(2, 3, 45, 28, st[4])
    c.hline(2, 45, 3, st[6])
    c.vline(2, 3, 28, st[5])
    c.vline(45, 3, 28, st[2])
    c.hline(2, 45, 28, st[1])
    c.box_outline(3, 4, 44, 27, st[2])

    # Crisp White Educational Chart Canvas (x=4..43, y=5..26)
    c.rect(4, 5, 43, 26, wh[6])
    c.hline(4, 43, 5, cw[3])
    c.vline(4, 5, 26, cw[4])

    # Chart Header Title & Sample Element Key Legend in Upper Valley
    c.hline(13, 30, 6, nv[2])
    c.hline(16, 27, 7, cw[2])
    c.rect(14, 9, 17, 12, bl[5])
    c.box_outline(14, 9, 17, 12, nv[2])
    c.set(15, 10, wh[6])
    c.hline(19, 25, 9, cw[2])
    c.hline(19, 24, 11, cw[2])

    def elem(col: int, row: int, hi: tuple[int, int, int, int], lo: tuple[int, int, int, int]) -> None:
        ex = 6 + col * 2
        ey = 7 + row * 2
        c.set(ex, ey, hi)
        c.set(ex + 1, ey, lo)
        c.set(ex, ey + 1, lo)
        c.set(ex + 1, ey + 1, lo)

    # Period 1: H (col 0) & He (col 17)
    elem(0, 0, gr[5], gr[4])
    elem(17, 0, pk[5], pk[4])

    # Groups 1 & 2 (s-block)
    for r in range(1, 7):
        elem(0, r, rd[4], rd[3])
        elem(1, r, or_[5], or_[4])

    # Groups 3..12 (d-block Transition Metals)
    for r in range(3, 7):
        for col in range(2, 12):
            elem(col, r, bl[5], bl[4] if (col + r) % 2 == 0 else bl[3])

    # Groups 13..18 (p-block)
    for r in range(1, 7):
        for col in range(12, 18):
            rel = col - 12
            if col == 17:
                elem(col, r, pk[5], pk[3] if r % 2 else pk[4])
            elif col == 16:
                elem(col, r, ye[5], ye[3] if r % 2 else ye[4])
            elif rel > r - 1:
                elem(col, r, gr[5], gr[4])
            elif rel == r - 1 or (rel == r - 2 and r >= 4):
                elem(col, r, te[5], te[4])
            else:
                elem(col, r, cw[5], tl[5])

    # Detached f-block: Lanthanides (y=22..23) & Actinides (y=24..25)
    for c_idx in range(14):
        fx = 10 + c_idx * 2
        c.set(fx, 22, md[6])
        c.set(fx + 1, 22, md[5])
        c.set(fx, 23, md[5])
        c.set(fx + 1, 23, md[4] if c_idx % 2 else md[5])

        c.set(fx, 24, sw[5])
        c.set(fx + 1, 24, sw[4])
        c.set(fx, 25, sw[4])
        c.set(fx + 1, 25, sw[3] if c_idx % 2 else sw[4])

    c.set(8, 22, cw[2])
    c.set(8, 24, cw[2])

    # Bottom Aluminum Marker Tray Ledge (x=6..41, y=27..28)
    c.hline(6, 41, 27, st[6])
    c.hline(6, 41, 28, st[3])
    c.hline(12, 16, 27, rd[4])
    c.hline(20, 24, 27, bl[4])
    c.hline(29, 37, 27, ku[2])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c09-eyewash-shower (1x3 = 16x48, Class C)
# Bright yellow-and-green laboratory safety emergency drench shower and
# eyewash bowl pole
# ---------------------------------------------------------------------------
def make_eyewash_shower() -> Canvas:
    c = Canvas(16, 48)
    ye = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    st = P["steel"]
    wh = P["white"]
    ku = P["kuro"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadow around floor flange
    c.hline(3, 13, 46, pv[1])
    c.hline(4, 12, 47, pv[0])
    c.hline(4, 12, 45, pv[1])

    # Bolted Yellow Floor Flange Base (x=4..12, y=43..45)
    c.hline(5, 11, 43, ye[5])
    c.hline(4, 12, 44, ye[3])
    c.hline(4, 12, 45, or_[2])
    c.set(5, 44, st[5])
    c.set(11, 44, st[3])

    # Vertical Safety-Yellow Galvanized Standpipe (x=7..9, y=3..43)
    c.vline(7, 3, 43, ye[5])
    c.vline(8, 3, 43, ye[3])
    c.vline(9, 3, 43, or_[2])
    for cy in (13, 34, 40):
        c.hline(7, 9, cy, ye[4])
        c.set(9, cy, or_[1])

    # Top Overhanging Shower Arm (y=2..4)
    c.hline(4, 8, 2, ye[5])
    c.hline(3, 9, 3, ye[3])
    c.set(4, 4, ye[4])
    c.set(5, 4, or_[2])

    # Flared Emerald-Green Emergency Drench Showerhead Bell (x=1..8, y=5..9)
    c.hline(3, 6, 5, gr[5])
    c.hline(2, 7, 6, gr[4])
    c.set(2, 6, gr[5])
    c.hline(1, 8, 7, gr[3])
    c.set(1, 7, gr[5])
    c.set(2, 7, gr[4])
    c.set(8, 7, gr[1])
    c.hline(1, 8, 8, gr[1])
    c.hline(2, 7, 8, st[4])
    c.set(3, 8, ku[2])
    c.set(5, 8, ku[2])
    c.hline(2, 7, 9, gr[1])

    # Chrome Pull-Rod & Triangular Emergency Pull Handle on Right (x=10..14, y=4..17)
    c.hline(9, 12, 4, st[4])
    c.set(10, 4, gr[4])
    c.vline(12, 5, 13, st[5])
    c.set(12, 14, st[6])
    c.set(11, 15, st[5])
    c.set(13, 15, st[4])
    c.set(10, 16, st[5])
    c.set(14, 16, st[3])
    c.hline(10, 14, 17, st[4])

    # Green & White Safety Sign Plaque on Pole (x=5..11, y=16..21)
    c.rect(5, 16, 11, 21, gr[3])
    c.box_outline(5, 16, 11, 21, wh[6])
    c.vline(8, 17, 20, wh[6])       # crisp white safety cross emblem!
    c.hline(7, 9, 18, wh[6])

    # Mid-Height Round Eyewash Basin Bowl (x=2..12, y=24..30)
    c.hline(4, 10, 24, ye[5])
    c.hline(2, 12, 25, ye[4])
    c.hline(3, 11, 25, ku[2])
    c.hline(2, 12, 26, ye[4])
    c.hline(3, 11, 26, st[3])
    # Twin green/cyan spray nozzles inside bowl
    c.set(5, 25, gr[5])
    c.set(5, 26, gl[6])
    c.set(9, 25, gr[5])
    c.set(9, 26, gl[6])
    # Front curved yellow exterior of bowl
    c.hline(2, 12, 27, ye[5])
    c.hline(2, 12, 28, ye[4])
    c.set(2, 28, ye[5])
    c.set(12, 28, or_[2])
    c.hline(3, 11, 29, ye[3])
    c.set(11, 29, or_[2])
    c.hline(5, 9, 30, or_[2])

    # Green "PUSH" Hand Flag Paddle on Right of Bowl (x=13..14, y=26..28)
    c.rect(13, 26, 14, 28, gr[4])
    c.set(13, 26, gr[5])
    c.set(12, 27, st[4])

    # Chrome P-trap drain pipe under bowl
    c.vline(6, 31, 33, st[5])
    c.hline(6, 7, 33, st[3])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c09-centrifuge-incu (2x2 = 32x32, Class A)
# University bio-lab counter equipped with a white tabletop centrifuge,
# digital incubator oven, and pipette rack
# ---------------------------------------------------------------------------
def make_centrifuge_incu() -> Canvas:
    c = Canvas(32, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    tl = P["tile"]
    ku = P["kuro"]
    bl = P["blue"]
    gl = P["glass"]
    or_ = P["orange"]
    ye = P["yellow"]
    gr = P["green"]
    rd = P["red"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground shadow
    c.hline(2, 30, 31, pv[0])
    c.set(30, 30, pv[0])

    # Strictly vertical Class A bio-lab counter: x=1..30, y=15..30
    c.hline(1, 30, 15, st[2])
    c.rect(2, 16, 29, 19, cw[4])
    c.hline(2, 29, 16, cw[5])
    c.hline(1, 30, 20, wh[6])
    c.hline(1, 30, 21, st[2])

    # Lower steel & white bio-lab cabinet (y=22..30)
    c.rect(1, 22, 30, 29, cw[3])
    c.vline(1, 15, 30, st[1])
    c.vline(30, 15, 30, st[0])
    c.rect(3, 22, 14, 28, cw[4])
    c.box_outline(3, 22, 14, 28, cw[1])
    c.hline(4, 13, 23, wh[5])
    c.rect(17, 22, 28, 28, cw[4])
    c.box_outline(17, 22, 28, 28, cw[1])
    c.hline(18, 27, 23, wh[5])
    c.hline(4, 13, 22, tl[4])
    c.hline(18, 27, 22, tl[4])
    c.vline(12, 24, 26, st[3])
    c.vline(19, 24, 26, st[3])
    c.rect(1, 29, 30, 30, ku[1])

    # --- Appliance 1 (Left, x=2..11, y=8..18): White Tabletop Micro-Centrifuge ---
    c.rect(2, 11, 11, 17, cw[4])
    c.vline(2, 11, 17, wh[6])
    c.vline(11, 11, 17, cw[1])
    c.hline(2, 11, 18, st[2])
    c.rect(3, 9, 10, 12, wh[6])
    # Circular translucent blue domed rotor lid (x=4..9, y=8..11)
    c.hline(5, 8, 8, bl[5])
    c.rect(4, 9, 9, 11, bl[4])
    c.hline(5, 8, 9, bl[5])
    c.set(5, 9, gl[6])
    c.hline(6, 7, 10, ku[2])        # inner rotor spindle hub
    # Dark front digital RPM control panel (x=3..10, y=14..16)
    c.rect(3, 14, 10, 16, ku[1])
    c.hline(4, 7, 15, gl[6])
    c.set(9, 15, gr[4])

    # --- Center Prop (x=12..16, y=10..19): Micropipette Stand & Pink Tube Box ---
    c.vline(14, 11, 17, bl[3])
    c.hline(13, 16, 17, bl[2])
    c.hline(12, 16, 11, bl[4])
    c.set(13, 10, bl[5])
    c.vline(13, 11, 15, wh[6])
    c.set(15, 10, or_[4])
    c.vline(15, 11, 15, wh[5])
    # Tiny Eppendorf microtube rack in foreground (x=12..15, y=18..19)
    c.rect(12, 18, 15, 19, pk[4])
    c.set(12, 18, ye[5])
    c.set(14, 18, wh[6])

    # --- Appliance 2 (Right, x=17..29, y=2..18): Digital Bio-Incubator Oven ---
    c.hline(17, 29, 2, cw[1])
    c.rect(18, 3, 28, 5, cw[5])
    c.hline(18, 28, 3, wh[6])
    c.hline(17, 29, 6, wh[6])
    c.rect(17, 7, 29, 17, cw[3])
    c.vline(17, 2, 18, cw[1])
    c.vline(29, 2, 18, st[1])
    c.hline(17, 29, 18, ku[1])

    # Top digital 37.0C LED header (y=7..9)
    c.rect(18, 7, 28, 9, ku[2])
    c.hline(19, 22, 8, rd[4])
    c.set(24, 8, gr[4])
    c.set(27, 8, or_[4])

    # Insulated door with warm glowing amber glass chamber window (x=18..28, y=10..17)
    c.rect(18, 10, 28, 17, cw[4])
    c.box_outline(18, 10, 28, 17, cw[1])
    c.rect(20, 11, 26, 16, or_[2])
    c.rect(21, 11, 25, 15, or_[4])
    c.hline(20, 26, 13, st[4])
    c.hline(20, 26, 15, st[4])
    c.hline(21, 22, 12, ye[5])
    c.hline(24, 25, 12, pk[5])
    c.rect(22, 14, 24, 14, ye[5])
    c.set(20, 11, wh[6])
    c.vline(27, 12, 15, st[2])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c09-lab-stool-pair (2x2 = 32x32, Class C)
# Pair of classic round steel-and-oak science lab stools beside a hook
# holding a crisp white lab coat and goggles
# ---------------------------------------------------------------------------
def make_lab_stool_pair() -> Canvas:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    rd = P["red"]
    pv = P["pavement"]

    def draw_stool(sx: int, sy: int) -> None:
        c.hline(sx + 1, sx + 8, sy + 14, pv[1])
        c.hline(sx + 2, sx + 7, sy + 15, pv[0])

        # Back tubular legs (darker, ending 2px higher for Class C 3/4 depth)
        c.vline(sx + 2, sy + 5, sy + 12, st[2])
        c.set(sx + 2, sy + 12, ku[1])
        c.vline(sx + 6, sy + 5, sy + 12, st[1])
        c.set(sx + 6, sy + 12, ku[1])

        # Circular steel footrest ring
        c.hline(sx + 1, sx + 7, sy + 9, st[3])
        c.hline(sx + 2, sx + 6, sy + 10, st[4])

        # Front tubular legs (brighter, reaching y+14)
        c.vline(sx + 1, sy + 5, sy + 13, st[4])
        c.set(sx + 1, sy + 14, ku[1])
        c.vline(sx + 7, sy + 5, sy + 13, st[3])
        c.set(sx + 7, sy + 14, ku[1])

        # Round Warm-Oak Seat (4px elliptical top + 1px wood rim)
        c.hline(sx + 2, sx + 6, sy, cd[6])
        c.hline(sx + 1, sx + 7, sy + 1, cd[5])
        c.set(sx + 1, sy + 1, cd[6])
        c.hline(sx + 1, sx + 7, sy + 2, cd[4])
        c.set(sx + 2, sy + 2, cd[5])
        c.set(sx + 4, sy + 1, cd[4])
        c.hline(sx + 2, sx + 6, sy + 3, cd[3])
        c.hline(sx + 1, sx + 7, sy + 4, wd[2])
        c.hline(sx + 2, sx + 6, sy + 4, wd[3])

    # Stool 1 (back-left, x=1..9, y=12..27) & Stool 2 (front-center, x=10..18, y=15..30)
    draw_stool(1, 12)
    draw_stool(10, 15)

    # --- Right Side (x=20..30, y=1..31): Standing Lab Coat & Goggles Rack ---
    c.hline(22, 30, 30, pv[1])
    c.hline(23, 29, 31, pv[0])

    # Weighted round steel stand base (x=22..29, y=28..30)
    c.hline(24, 27, 28, st[5])
    c.hline(22, 29, 29, st[4])
    c.set(22, 29, st[5])
    c.set(29, 29, st[2])
    c.hline(23, 28, 30, st[2])

    # Vertical chrome coat pole (x=25..26, y=1..28)
    c.vline(25, 1, 28, st[5])
    c.vline(26, 1, 28, st[2])
    c.set(23, 2, st[5])
    c.set(24, 3, st[4])
    c.set(28, 2, st[4])
    c.set(27, 3, st[3])

    # Safety Goggles hanging on top hook (x=22..28, y=3..5)
    c.hline(23, 27, 3, bl[3])
    c.rect(22, 4, 24, 5, gl[5])
    c.set(22, 4, wh[6])
    c.set(25, 4, bl[3])
    c.rect(26, 4, 28, 5, gl[4])
    c.set(26, 4, gl[6])

    # Tailored White Lab Coat draped on wooden/chrome hanger (x=20..30, y=6..24)
    c.hline(23, 27, 6, wd[4])       # wooden coat hanger bar under collar
    # Sloped shoulders & notched lapels (y=7..10)
    c.hline(22, 28, 7, wh[6])
    c.set(25, 7, ku[2])             # inner dark V-neck opening!
    c.set(25, 8, ku[3])
    c.rect(21, 8, 24, 10, wh[6])    # left shoulder & lapel
    c.rect(26, 8, 29, 10, wh[5])    # right shoulder & lapel
    c.set(24, 9, cw[3])             # lapel notch left
    c.set(26, 9, cw[2])             # lapel notch right

    # Main tailored coat torso (x=22..28, y=10..23)
    c.rect(22, 10, 28, 23, wh[5])
    # Distinct hanging left sleeve (x=20..21, y=9..19, top-left lit)
    c.vline(20, 10, 18, wh[6])
    c.vline(21, 9, 18, wh[5])
    c.vline(22, 11, 18, cw[3])      # sleeve-torso seam fold
    c.hline(20, 21, 19, cw[3])      # left cuff
    # Distinct hanging right sleeve (x=29..30, y=9..19, shaded)
    c.vline(28, 11, 18, cw[3])      # right sleeve-torso seam
    c.vline(29, 9, 18, cw[4])
    c.vline(30, 10, 18, cw[2])
    c.hline(29, 30, 19, cw[1])      # right cuff

    # Center button placket (x=25, y=9..23)
    c.vline(25, 9, 23, cw[3])
    c.set(25, 11, cw[1])
    c.set(25, 14, cw[1])
    c.set(25, 17, cw[1])

    # Chest pocket with tiny blue & red pens (x=26..27, y=11..13)
    c.set(26, 11, bl[4])
    c.set(27, 11, rd[4])
    c.rect(26, 12, 27, 13, cw[4])

    # Lower coat flare & center vent split at bottom hem (y=20..24)
    c.vline(23, 14, 23, wh[6])
    c.vline(27, 14, 23, cw[4])
    c.hline(22, 24, 24, cw[3])
    c.hline(26, 28, 24, cw[2])

    return c


SPRITES = [
    ("mo2k-c09-chem-lab-bench", "4x2 Class A", make_chem_lab_bench),
    ("mo2k-c09-fume-hood-lab", "3x3 Class A", make_fume_hood_lab),
    ("mo2k-c09-reagent-cabinet", "2x3 Class A", make_reagent_cabinet),
    ("mo2k-c09-microscope-bench", "3x2 Class A", make_microscope_bench),
    ("mo2k-c09-skeleton-stand", "1x3 Class C", make_skeleton_stand),
    ("mo2k-c09-torso-anatomy", "2x2 Class A", make_torso_anatomy),
    ("mo2k-c09-periodic-table", "3x2 Class B", make_periodic_table),
    ("mo2k-c09-eyewash-shower", "1x3 Class C", make_eyewash_shower),
    ("mo2k-c09-centrifuge-incu", "2x2 Class A", make_centrifuge_incu),
    ("mo2k-c09-lab-stool-pair", "2x2 Class C", make_lab_stool_pair),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 4
    rows = 3
    cell_w = 300
    cell_h = 250
    pad = 20
    header_h = 48
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c09_b04 (Science / Chemistry / Biology Lab 10) @ 4x QA",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        draw.rectangle(
            [cx0 + 6, cy0 + 6, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(48, 50, 66, 255),
            outline=(88, 92, 114, 255),
            width=1,
        )

        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 18 + (cell_h - 66 - up.height) // 2

        chk = 8
        for yy in range(0, up.height, chk):
            for xx in range(0, up.width, chk):
                c_bg = (64, 68, 86, 255) if ((xx // chk) + (yy // chk)) % 2 == 0 else (56, 59, 76, 255)
                draw.rectangle(
                    [sx + xx, sy + yy, min(sx + xx + chk - 1, sx + up.width - 1), min(sy + yy + chk - 1, sy + up.height - 1)],
                    fill=c_bg,
                )

        sheet.alpha_composite(up, (sx, sy))

        label1 = sid.replace("mo2k-c09-", "")
        label2 = f"{meta} ({img.width}x{img.height}px)"
        draw.text((cx0 + 14, cy0 + cell_h - 42), label1, fill=(242, 238, 234, 255), font=font)
        draw.text((cx0 + 14, cy0 + cell_h - 26), label2, fill=(168, 196, 216, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, fn in SPRITES:
        canvas = fn()
        out_path = PIECES_DIR / f"{sid}.png"
        canvas.save(out_path)
        rendered.append((sid, meta, canvas.img))
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(rendered)
    print(f"Wrote 4x preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
