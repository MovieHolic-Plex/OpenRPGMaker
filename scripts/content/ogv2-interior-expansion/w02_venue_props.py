#!/usr/bin/env python3
"""Pure 1-Pass Carbon Medium batch generator for 5 Modern City Interior Venue Props (Wave 02).

Generates into tiledata/modern-city/ogv2-interior-expansion/pieces/:
  1. mci-gondola-snacks.png      (32x32, 2x2 floor, up=16)
  2. mci-gondola-bento.png       (32x32, 2x2 floor, up=16)
  3. mci-whiskey-bar-counter.png (48x32, 3x1 floor, up=16)
  4. mci-jazz-turntable-rack.png (32x32, 2x1 wall,  up=16)
  5. mci-bedroom-bench.png       (32x16, 2x1 floor, up=0)

All pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json,
alpha in {0, 255}, zero #000000 pixels, material-toned outlines, 3/4 top-down geometry.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-interior-expansion" / "pieces"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = _load_ramps()


class Canvas:
    """Bounds-safe integer pixel canvas with locked RGBA colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mci-gondola-snacks.png (32x32, 2x2 floor, up=16)
#    Crisp-white & warm-slate 3/4 retail gondola stocked tightly with colorful
#    potato chip foil pouches, cup-noodle tubs, boxed biscuits & price tags.
# ---------------------------------------------------------------------------
def build_gondola_snacks() -> Path:
    c = Canvas(32, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    KR = R["kuro"]
    PV = R["pavement"]
    RD = R["red"]
    OR = R["orange"]
    YL = R["yellow"]
    GR = R["green"]
    PK = R["pink"]
    CH = R["cha"]
    CR = R["cream"]

    # Grounded contact shadow (y=30..31, top-left light -> right/bottom bias)
    c.hline(3, 30, 30, PV[0])
    c.hline(4, 29, 31, PV[0])
    c.rect(3, 30, 6, 31, KR[0])
    c.rect(14, 30, 17, 31, KR[0])
    c.rect(25, 30, 29, 31, KR[0])

    # Solid 3/4 Top Canopy (y=2..9, 8px canopy + y=1..2 aisle category header = 9px ~30% height)
    c.hline(4, 27, 2, ST[2])
    c.hline(3, 28, 3, W[2])
    c.hline(4, 27, 3, W[6])
    c.set(3, 3, ST[1])
    c.set(28, 3, ST[1])

    for y, fill in ((4, W[6]), (5, W[5]), (6, W[5]), (7, W[4])):
        c.hline(2, 29, y, fill)
        c.set(2, y, ST[2] if y < 6 else ST[1])
        c.set(29, y, ST[1] if y < 6 else ST[0])
        # Subtle top-left specular sheen & right-side falloff on white metal deck
        c.hline(3, 12, y, W[6] if y <= 5 else W[5])
        c.hline(23, 28, y, W[4] if y <= 5 else W[3])

    # Central double-sided gondola spine ridge + warm orange konbini aisle sign tab (y=1..5)
    c.hline(4, 27, 5, CW[2])
    c.hline(9, 22, 1, OR[1])
    c.hline(8, 23, 2, OR[4])
    c.set(8, 2, OR[1])
    c.set(23, 2, OR[1])
    c.hline(9, 22, 3, OR[3])
    # Mini crisp label glyphs on aisle sign ("SNACK")
    for gx in (10, 12, 14, 15, 17, 19, 21):
        c.set(gx, 2, W[6])
    c.hline(9, 22, 4, CW[2])

    # Front canopy fascia lip (y=8..9) — crisp white + warm slate & orange category stripe
    c.hline(2, 29, 8, W[6])
    c.set(2, 8, ST[1])
    c.set(29, 8, ST[0])
    c.hline(2, 29, 9, ST[2])
    c.set(2, 9, ST[1])
    c.set(29, 9, ST[0])
    c.hline(4, 9, 9, OR[4])
    c.hline(17, 22, 9, YL[4])

    # Gondola vertical body & recessed warm-slate pegboard (y=10..29)
    c.rect(2, 10, 29, 28, ST[1])
    # Perforated pegboard texture dots in recessed back
    for py in (11, 17, 24):
        for px in range(5, 27, 3):
            c.set(px, py, KR[1])

    # Crisp-white side cheek walls & center upright pillar
    for y in range(10, 29):
        # Left cheek (lit)
        c.set(1, y, ST[1])
        c.set(2, y, W[5] if y < 22 else W[4])
        c.set(3, y, W[3])
        # Center upright divider
        c.set(15, y, W[5])
        c.set(16, y, CW[1])
        # Right cheek (shaded)
        c.set(28, y, W[4] if y < 20 else W[3])
        c.set(29, y, CW[1])
        c.set(30, y, ST[0])

    def draw_shelf_lip(y: int, tags: list[tuple[int, tuple[int, int, int, int]]]) -> None:
        c.hline(3, 28, y, W[5])
        c.hline(20, 28, y, W[4])
        c.set(15, y, W[6])
        c.set(16, y, CW[2])
        for tx, tc in tags:
            c.set(tx, y, W[6])
            c.set(tx + 1, y, tc)

    # --- TIER 1 (y=10..14): Instant Cup-Noodle Tubs (left bay) & Boxed Biscuits (right bay) ---
    # 3 cup-noodle tubs on left bay (x=4..14): tapered white foam cups with foil lids & flavor bands
    cups = [
        (4, RD[4], RD[2], YL[5]),   # Classic red seafood/beef cup noodle
        (8, OR[4], OR[2], W[6]),    # Spicy curry/miso cup noodle
        (11, YL[4], OR[3], RD[3]),  # Golden chicken/cheese cup noodle
    ]
    for cx, band_hi, band_lo, dot in cups:
        c.hline(cx, cx + 2, 10, W[6])          # Foil lid rim
        c.set(cx + 1, 10, CR[5])               # Pull tab glint
        c.hline(cx, cx + 2, 11, band_hi)       # Label upper
        c.set(cx + 1, 11, dot)                 # Brand emblem
        c.set(cx + 2, 11, band_lo)             # Cylindrical shade
        c.hline(cx, cx + 2, 12, W[5])          # Lower white foam cup
        c.set(cx + 2, 12, W[3])
        c.hline(cx, cx + 2, 13, band_lo)       # Bottom stripe
        c.hline(cx, cx + 2, 14, W[4])
        c.set(cx + 2, 14, CW[1])

    # Right bay (x=17..27): Boxed biscuits (strawberry stick box, butter biscuit box, choco wafer box)
    # Strawberry Pocky box (x=17..19)
    c.rect(17, 10, 19, 14, PK[4])
    c.hline(17, 19, 10, PK[5])
    c.vline(19, 11, 14, PK[2])
    c.set(18, 12, W[6])
    c.set(18, 13, CH[4])
    # Butter cookie box (x=20..23)
    c.rect(20, 11, 23, 14, YL[4])
    c.hline(20, 23, 11, YL[5])
    c.vline(23, 11, 14, YL[2])
    c.set(21, 12, CH[5])
    c.set(22, 13, CH[4])
    # Matcha/Choco biscuit box (x=24..27)
    c.rect(24, 10, 27, 14, CH[4])
    c.hline(24, 27, 10, CR[5])
    c.vline(27, 11, 14, CH[2])
    c.hline(25, 26, 12, GR[4])
    c.set(25, 13, W[6])

    draw_shelf_lip(15, [(5, RD[4]), (9, YL[4]), (12, OR[4]), (18, PK[4]), (21, YL[4]), (25, GR[4])])

    # --- TIER 2 (y=16..21): Colorful Foil Potato Chip Pouches! ---
    def draw_chip_bag(bx: int, ramp: list[tuple[int, int, int, int]], emblem: tuple[int, int, int, int]) -> None:
        # Crinkled foil top crimp (y=16), puffy pillow body (y=17..20), bottom crimp (y=21)
        c.hline(bx, bx + 2, 16, ramp[4])
        c.set(bx + 2, 16, ramp[2])
        c.rect(bx, 17, bx + 2, 20, ramp[3])
        c.set(bx, 17, ramp[5])          # Foil specular highlight
        c.set(bx, 18, ramp[4])
        c.set(bx + 1, 18, emblem)       # Snack graphic / logo
        c.set(bx + 1, 19, W[6])
        c.vline(bx + 2, 17, 20, ramp[1])  # Shaded pouch curve
        c.hline(bx, bx + 2, 21, ramp[2])
        c.set(bx, 21, ramp[3])

    # Left bay: Red salted chips, Yellow classic potato, Green nori-salt chips
    draw_chip_bag(4, RD, YL[5])
    draw_chip_bag(8, YL, RD[4])
    draw_chip_bag(12, GR, W[6])
    # Fill tight gap between bags so shelf feels richly stocked
    c.vline(7, 17, 21, RD[1])
    c.vline(11, 17, 21, YL[1])

    # Right bay: Orange BBQ/cheddar chips, Pink shrimp crackers, Red-orange spicy nacho chips
    draw_chip_bag(17, OR, YL[5])
    draw_chip_bag(21, PK, RD[3])
    draw_chip_bag(25, YL, GR[4])
    c.vline(20, 17, 21, OR[1])
    c.vline(24, 17, 21, PK[1])

    draw_shelf_lip(22, [(4, YL[4]), (8, RD[4]), (12, YL[4]), (17, OR[4]), (21, W[5]), (25, RD[4])])

    # --- TIER 3 (y=23..27): Family-Size Snack Bags & Big Udon/Ramen Bowls ---
    # Left bay: Jumbo yellow potato bag (x=4..7), Jumbo red spicy chip bag (x=8..11), Green snack pack (x=12..14)
    c.rect(4, 23, 7, 27, YL[4])
    c.hline(4, 7, 23, YL[5])
    c.vline(7, 23, 27, YL[2])
    c.hline(5, 6, 25, RD[4])
    c.set(5, 24, W[6])

    c.rect(8, 23, 11, 27, RD[3])
    c.hline(8, 10, 23, RD[5])
    c.vline(11, 23, 27, RD[1])
    c.hline(9, 10, 25, YL[5])
    c.set(9, 26, OR[4])

    c.rect(12, 23, 14, 27, GR[3])
    c.hline(12, 13, 23, GR[5])
    c.vline(14, 23, 27, GR[1])
    c.set(13, 25, YL[5])

    # Right bay: Wide ramen bowl tubs stacked (x=17..21, x=22..27)
    # Stack 1 (x=17..21): 2 wide udon bowls
    c.hline(17, 21, 23, W[6])
    c.hline(17, 21, 24, OR[4])
    c.set(19, 24, W[6])
    c.hline(17, 21, 25, W[5])
    c.hline(17, 21, 26, OR[3])
    c.hline(18, 20, 27, W[4])
    # Stack 2 (x=22..27): Cracker multipack + curry noodle bowl
    c.rect(22, 23, 24, 27, CR[5])
    c.set(22, 23, W[6])
    c.set(23, 25, RD[4])
    c.vline(24, 23, 27, CR[2])
    c.rect(25, 23, 27, 27, OR[3])
    c.hline(25, 26, 23, YL[5])
    c.set(26, 25, W[6])
    c.vline(27, 23, 27, OR[1])

    # Bottom deck lip & warm dark-slate base kickplate (y=28..29)
    draw_shelf_lip(28, [(5, RD[4]), (9, YL[4]), (18, OR[4]), (24, YL[4])])
    c.hline(2, 29, 29, ST[1])
    c.set(2, 29, ST[0])
    c.set(29, 29, ST[0])
    c.hline(4, 14, 29, KR[2])
    c.hline(17, 27, 29, KR[2])

    return c.save("mci-gondola-snacks.png")


# ---------------------------------------------------------------------------
# 2. mci-gondola-bento.png (32x32, 2x2 floor, up=16)
#    Open-front illuminated refrigerated grab-and-go konbini showcase
#    (cool slate/white/ice-blue steel + warm LED bar, onigiri, bento, sandwiches, salads).
# ---------------------------------------------------------------------------
def build_gondola_bento() -> Path:
    c = Canvas(32, 32)
    W = R["white"]
    CW = R["coolwhite"]
    ST = R["steel"]
    TL = R["tile"]
    GL = R["glass"]
    KR = R["kuro"]
    PV = R["pavement"]
    RD = R["red"]
    OR = R["orange"]
    YL = R["yellow"]
    GR = R["green"]
    FL = R["foliage"]
    PK = R["pink"]
    CR = R["cream"]
    CH = R["cha"]
    BL = R["blue"]

    # Grounded contact shadow (y=30..31)
    c.hline(3, 30, 30, PV[0])
    c.hline(4, 29, 31, PV[0])
    c.rect(3, 30, 7, 31, KR[0])
    c.rect(24, 30, 28, 31, KR[0])

    # 3/4 Top Chiller Canopy & Condenser Roof (y=1..9 -> 9px = 30% height)
    c.hline(4, 27, 1, TL[1])
    c.hline(3, 28, 2, CW[4])
    c.set(3, 2, TL[1])
    c.set(28, 2, TL[1])

    for y, tone in ((3, CW[5]), (4, CW[4]), (5, CW[4]), (6, CW[3])):
        c.hline(2, 29, y, tone)
        c.set(2, y, TL[2])
        c.set(29, y, TL[1])
        c.hline(3, 10, y, CW[5] if y <= 4 else CW[4])

    # Top condenser ventilation grille inset on 3/4 roof (y=3..5, x=6..25)
    c.rect(6, 3, 25, 5, TL[3])
    c.hline(6, 25, 3, TL[2])
    for vx in range(7, 25, 2):
        c.vline(vx, 4, 5, TL[1])
        c.set(vx + 1, 4, CW[4])

    # Curved air-curtain hood fascia (y=7..8) + warm interior LED light strip (y=9)
    c.hline(2, 29, 7, CW[5])
    c.set(2, 7, TL[1])
    c.set(29, 7, TL[0])
    c.hline(2, 29, 8, GL[4])       # Ice-blue chilled konbini accent stripe
    c.hline(3, 14, 8, GL[5])
    c.set(2, 8, TL[1])
    c.set(29, 8, TL[0])

    # Warm interior LED light strip under canopy hood (y=9)
    c.hline(3, 28, 9, YL[5])
    for lx in range(5, 27, 3):
        c.set(lx, 9, CR[6])
        c.set(lx + 1, 9, YL[4])

    # Illuminated cool ice-blue stainless interior backplane (y=10..25)
    c.rect(3, 10, 28, 25, GL[2])
    # Subtle chilled air-curtain back wall gradient & vent perforations
    c.rect(4, 10, 27, 11, GL[3])
    c.rect(4, 15, 27, 16, GL[3])
    c.rect(4, 21, 27, 22, GL[3])

    # Cool slate/white/ice-blue insulated side cheek walls with glass insert (y=7..29)
    for y in range(8, 29):
        c.set(1, y, TL[1])
        c.set(2, y, CW[4] if y < 24 else TL[3])
        c.set(3, y, GL[5] if 10 <= y <= 24 else TL[2])
        c.set(28, y, GL[4] if 10 <= y <= 24 else TL[2])
        c.set(29, y, CW[2] if y < 24 else TL[2])
        c.set(30, y, TL[0])

    def chilled_rail(y: int) -> None:
        c.hline(4, 27, y, CW[5])
        c.hline(19, 27, y, GL[6])
        for tx, tc in ((5, GL[4]), (10, OR[4]), (15, GL[4]), (20, YL[4]), (24, GR[4])):
            c.set(tx, y, W[6])
            c.set(tx + 1, y, tc)

    # --- SHELF 1 (y=10..13, rail y=14): Triangular Nori Onigiri + Egg/Ham Sandwiches ---
    # 4 triangular nori onigiri (x=4..19)
    onigiri_specs = [
        (4, OR[4]),   # Salmon onigiri
        (8, RD[3]),   # Umeboshi plum onigiri
        (12, BL[4]),  # Tuna-mayo label onigiri
        (16, GR[4]),  # Kombu/wasabi onigiri
    ]
    for ox, dot in onigiri_specs:
        # Triangular peak at y=10..11, wider base y=12..13
        c.set(ox + 1, 10, W[6])
        c.hline(ox, ox + 2, 11, W[6])
        c.set(ox + 1, 11, dot)         # Top filling/label accent
        c.hline(ox, ox + 2, 12, KR[1]) # Dark roasted nori wrap
        c.set(ox, 12, W[5])            # Rice corner peeking left
        c.hline(ox, ox + 2, 13, KR[0])
        c.set(ox + 2, 13, W[4])        # Rice corner peeking right

    # 2 Packs of diagonal crustless konbini sandwiches (x=20..23 Egg Tamago, x=24..27 Ham & Lettuce)
    # Tamago egg sandwich pack
    c.rect(20, 10, 23, 13, CR[6])
    c.set(21, 11, YL[5])
    c.set(22, 12, YL[4])
    c.set(21, 12, YL[4])
    c.vline(23, 11, 13, CR[3])
    # Ham & lettuce sandwich pack
    c.rect(24, 10, 27, 13, W[6])
    c.set(25, 11, PK[4])
    c.set(26, 12, GR[4])
    c.set(25, 12, PK[3])
    c.vline(27, 11, 13, CW[3])

    chilled_rail(14)

    # --- SHELF 2 (y=15..19, rail y=20): 3 Colorful Boxed Bento Lunches ---
    # Warm under-shelf LED rim highlight at y=15
    c.hline(4, 27, 15, GL[4])
    # Bento 1 (x=4..11): Tonkatsu & Hinomaru Rice Bento (black tray tilted toward viewer)
    c.rect(4, 16, 10, 19, KR[1])
    c.rect(5, 16, 7, 18, W[6])     # White steamed rice compartment
    c.set(6, 17, RD[3])            # Red umeboshi plum in center!
    c.rect(8, 16, 9, 18, OR[4])    # Golden crispy tonkatsu cutlet
    c.set(9, 18, OR[2])
    c.set(8, 18, GR[4])            # Broccoli side

    # Bento 2 (x=12..19): Tricolor Salmon-Tamago-Soboro Bento
    c.rect(12, 16, 18, 19, RD[1])  # Lacquer red-black bento tray
    c.vline(13, 16, 18, OR[4])     # Grilled salmon flake strip
    c.vline(14, 16, 18, OR[5])
    c.vline(15, 16, 18, YL[5])     # Sweet tamago egg strip
    c.vline(16, 16, 18, YL[4])
    c.vline(17, 16, 18, GR[4])     # Seasoned greens strip

    # Bento 3 (x=20..27): Chilled Pasta / Yakisoba Bento
    c.rect(20, 16, 27, 19, KR[1])
    c.rect(21, 16, 26, 18, CH[6])  # Noodles
    c.hline(22, 24, 17, RD[4])     # Rich tomato/meat sauce dollop
    c.set(25, 16, FL[5])           # Basil/parsley garnish
    c.set(21, 18, CH[4])

    chilled_rail(20)

    # --- SHELF 3 (y=21..25): Chilled Salad Bowls & Deluxe Makunouchi Bento ---
    # 2 Clear chilled salad bowls (x=4..8, x=9..13)
    for sx, accent in ((4, RD[4]), (9, YL[5])):
        c.hline(sx + 1, sx + 3, 21, GL[6])   # Clear dome lid glint
        c.rect(sx, 22, sx + 4, 24, FL[5])    # Crisp salad greens
        c.set(sx + 1, 22, FL[6])
        c.set(sx + 2, 23, accent)            # Cherry tomato / sweet corn
        c.set(sx + 3, 23, FL[3])
        c.hline(sx + 1, sx + 3, 25, CW[4])   # Bowl base

    # 2 Deluxe bento boxes in lower chilled well (x=15..20, x=21..27)
    c.rect(15, 22, 20, 25, KR[1])
    c.rect(16, 22, 17, 24, W[6])
    c.set(18, 22, OR[4])
    c.set(19, 22, YL[4])
    c.set(18, 23, PK[4])
    c.set(19, 24, GR[4])

    c.rect(21, 22, 27, 25, KR[1])
    c.rect(22, 22, 24, 24, CR[5])  # Inari sushi / fried rice compartment
    c.rect(25, 22, 26, 24, OR[3])  # Karaage chicken
    c.set(25, 22, YL[5])           # Lemon wedge

    # Insulated front chiller bumper & lower compressor grille (y=26..29)
    c.hline(2, 29, 26, CW[5])
    c.hline(3, 28, 27, GL[4])
    c.rect(2, 28, 29, 29, TL[1])
    c.set(1, 28, TL[0])
    c.set(30, 28, TL[0])
    # Compressor intake vents + digital green temp display (4°C)
    for gx in range(4, 22, 2):
        c.set(gx, 28, KR[0])
        c.set(gx, 29, ST[1])
    c.rect(23, 28, 27, 29, KR[0])
    c.set(24, 28, GR[5])
    c.set(25, 28, GR[4])
    c.set(26, 28, GL[5])

    return c.save("mci-gondola-bento.png")


# ---------------------------------------------------------------------------
# 3. mci-whiskey-bar-counter.png (48x32, 3x1 floor, up=16)
#    Midnight Jazz & Whiskey Bar Counter matching mc-ogv2-cafe-espresso-bar
#    front silhouette height, with 3/4 polished mahogany top (30-40% height),
#    dark ribbed walnut front paneling, brass foot-rail, amber lamp, whiskey
#    rocks glasses on coasters, ice bucket & brass cocktail shaker.
# ---------------------------------------------------------------------------
def build_whiskey_bar_counter() -> Path:
    c = Canvas(48, 32)
    DW = R["darkwood"]
    WD = R["wood"]
    CD = R["cedar"]
    BR = R["brick"]
    YL = R["yellow"]
    OR = R["orange"]
    GL = R["glass"]
    ST = R["steel"]
    W = R["white"]
    CR = R["cream"]
    KR = R["kuro"]
    PV = R["pavement"]

    # Grounded floor contact shadow (y=30..31, matching 48x32 counter baseline)
    c.hline(3, 45, 30, DW[0])
    c.hline(4, 45, 31, PV[0])
    for fx in (5, 16, 31, 42):
        c.hline(fx - 1, fx + 1, 31, KR[0])

    # --- 3/4 Polished Warm Mahogany Countertop (y=9..17 -> 9px top slab = 39% of y=9..31 counter!) ---
    # Back raised bartender spill-rim (y=9)
    c.hline(4, 43, 9, DW[1])
    c.hline(5, 42, 10, WD[2])
    c.set(3, 10, DW[1])
    c.set(44, 10, DW[1])

    # Trapezoid 3/4 mahogany top plane (y=11..15)
    spans = {11: (2, 45), 12: (1, 46), 13: (1, 46), 14: (1, 46), 15: (1, 46)}
    for y, (x0, x1) in spans.items():
        base = WD[4] if y in (11, 12) else (WD[3] if y in (13, 14) else BR[2])
        c.hline(x0, x1, y, base)
        c.set(x0, y, DW[1])
        c.set(x1, y, DW[0])
        # Subtle warm mahogany woodgrain & diagonal top-left polish sheen
        for gx in range(x0 + 2, x1 - 2):
            if (gx + y * 2) % 11 in (0, 1, 2):
                c.set(gx, y, WD[5] if y <= 13 else WD[4])
            elif (gx - y) % 9 == 0:
                c.set(gx, y, BR[2] if y <= 13 else DW[4])

    # Warm amber lamp light pool reflected on polished mahogany surface (around x=5..13, y=11..14)
    for lx in range(5, 14):
        for ly in range(11, 15):
            if abs(lx - 9) + abs(ly - 13) <= 4:
                c.set(lx, ly, CD[4] if ly < 14 else WD[5])

    # Sculpted bullnose front mahogany edge (y=16..17, matching mc-ogv2-cafe-espresso-bar counter lip!)
    c.hline(1, 46, 16, CD[4])
    c.hline(2, 24, 16, CD[5])  # Top-left lit bullnose gleam
    c.set(1, 16, DW[1])
    c.set(46, 16, DW[0])
    c.hline(1, 46, 17, DW[2])  # Under-bullnose shadow groove
    c.set(1, 17, DW[0])
    c.set(46, 17, DW[0])

    # --- Dark Ribbed Walnut Front Paneling (y=18..28, matching espresso-bar silhouette!) ---
    c.rect(2, 18, 45, 28, DW[2])
    # Outer vertical walnut stiles (material outline DW[0], zero #000000!)
    c.vline(1, 18, 27, DW[0])
    c.vline(2, 18, 28, DW[3])
    c.vline(45, 18, 28, DW[1])
    c.vline(46, 18, 27, DW[0])

    # 3 Recessed ribbed bays separated by dark walnut pilasters (x=15..16, x=31..32)
    bays = [(4, 14), (17, 30), (33, 43)]
    for bx0, bx1 in bays:
        c.hline(bx0, bx1, 18, DW[1])  # Under-counter overhang shadow
        for rx in range(bx0, bx1 + 1):
            if (rx - bx0) % 2 == 0:
                # Lit walnut vertical rib
                c.vline(rx, 19, 26, WD[3] if rx < 28 else WD[2])
                c.set(rx, 19, WD[4] if rx < 24 else WD[3])
                c.set(rx, 27, DW[3])
            else:
                # Deep flute shadow groove
                c.vline(rx, 19, 27, DW[1])
                c.set(rx, 26, DW[0])

    # Walnut pilasters & warm brass accent studs
    for px in (3, 15, 16, 31, 32, 44):
        c.vline(px, 18, 28, DW[3] if px in (3, 15, 31) else DW[2])
    for sx in (3, 15, 31, 44):
        c.set(sx, 19, YL[3])

    # Recessed dark walnut plinth behind foot-rail (y=29)
    c.hline(3, 44, 29, DW[1])
    c.set(3, 29, DW[0])
    c.set(44, 29, DW[0])

    # --- Polished Brass Foot-Rail at Bottom (y=28..29) ---
    c.hline(3, 44, 28, YL[4])
    c.hline(4, 26, 28, YL[5])  # Bright brass specular sheen left-to-mid
    c.set(3, 28, YL[2])
    c.set(44, 28, YL[2])
    # Brass mounting brackets connecting rail to plinth
    for kx in (6, 16, 31, 41):
        c.set(kx, 27, YL[2])
        c.set(kx, 28, YL[5])
        c.set(kx, 29, OR[2])
        c.set(kx, 30, DW[0])

    # --- BAR TOP PROPS (y=4..15 — ZERO sushi/fish/bakery items!) ---
    # 1) Small Glowing Amber Jazz Bar Lamp (left, x=6..11, y=4..13)
    # Brass base on mahogany top
    c.hline(7, 10, 13, YL[2])
    c.hline(8, 9, 12, YL[4])
    # Brass stem + warm glowing bulb neck
    c.set(8, 11, YL[3])
    c.set(9, 11, OR[2])
    c.hline(8, 9, 10, YL[5])
    # Domed pleated amber shade (y=5..9)
    c.hline(7, 10, 5, OR[2])
    c.hline(6, 11, 6, OR[4])
    c.set(7, 6, YL[5])
    c.set(11, 6, OR[2])
    c.hline(6, 11, 7, OR[4])
    c.hline(7, 9, 7, YL[5])
    c.set(11, 7, OR[2])
    c.hline(5, 12, 8, OR[3])
    c.hline(6, 9, 8, YL[4])
    c.set(5, 8, OR[2])
    c.set(12, 8, OR[1])
    c.hline(6, 11, 9, YL[5])  # Warm glowing under-rim of shade

    # Helper: Coaster + Cut-Crystal Amber Whiskey Rocks Glass
    def draw_whiskey_glass(gx: int, gy: int) -> None:
        # Cork/leather coaster underneath (4px wide)
        c.hline(gx - 1, gx + 3, gy + 3, CD[3])
        c.set(gx - 1, gy + 3, DW[3])
        c.set(gx + 3, gy + 3, DW[2])
        # Crystal rim (gy)
        c.hline(gx, gx + 2, gy, GL[6])
        c.set(gx, gy, W[6])
        # Amber whiskey + ice cube glint (gy+1..gy+2)
        c.set(gx, gy + 1, YL[5])      # Ice cube highlight
        c.set(gx + 1, gy + 1, OR[4])  # Rich single-malt amber
        c.set(gx + 2, gy + 1, OR[2])  # Glass right edge
        c.set(gx, gy + 2, OR[4])
        c.set(gx + 1, gy + 2, OR[3])
        c.set(gx + 2, gy + 2, GL[4])  # Heavy crystal sham base

    # 2) Two Whiskey Rocks Glasses on Coasters (left-center, x=15..23)
    draw_whiskey_glass(15, 11)
    draw_whiskey_glass(20, 10)
    # Extra stacked spare coasters beside bartender well (x=24..25, y=13..14)
    c.hline(24, 25, 13, CD[5])
    c.hline(24, 25, 14, DW[3])

    # 3) Brushed Silver & Brass Ice Bucket with Sparkling Ice (x=27..32, y=6..13)
    c.hline(28, 31, 6, W[6])       # Ice cubes peeking out top
    c.set(30, 6, GL[5])
    c.hline(27, 32, 7, YL[4])      # Brass top rim
    c.set(27, 7, YL[5])
    c.set(32, 7, YL[2])
    for by in range(8, 13):
        c.set(27, by, ST[5])       # Left lit brushed steel
        c.set(28, by, ST[6] if by < 11 else ST[5])
        c.set(29, by, ST[4])
        c.set(30, by, ST[3])
        c.set(31, by, ST[2])
        c.set(32, by, ST[1])       # Right shaded steel outline
    # Brass side ring handles & base ring
    c.set(26, 9, YL[3])
    c.set(33, 9, YL[2])
    c.hline(28, 31, 13, YL[3])

    # 4) Polished Brass 3-Piece Cobbler Cocktail Shaker + Jigger (x=35..39, y=5..14)
    c.hline(36, 37, 5, YL[5])      # Shaker cap top
    c.hline(36, 37, 6, YL[3])
    c.hline(35, 38, 7, YL[4])      # Strainer shoulder
    c.set(35, 7, YL[5])
    c.set(38, 7, OR[2])
    for sy in range(8, 13):
        c.set(35, sy, YL[5] if sy <= 10 else YL[4])
        c.set(36, sy, YL[4])
        c.set(37, sy, OR[3] if sy == 10 else YL[3])
        c.set(38, sy, YL[1])
    c.hline(35, 38, 13, YL[2])     # Shaker base
    # Petite brass double-jigger measure at x=39, y=11..13
    c.set(39, 11, YL[5])
    c.set(39, 12, OR[2])
    c.set(39, 13, YL[4])

    # 5) Third Whiskey Rocks Glass on Coaster on right guest side (x=41..43, y=11..14)
    draw_whiskey_glass(41, 11)

    return c.save("mci-whiskey-bar-counter.png")


# ---------------------------------------------------------------------------
# 4. mci-jazz-turntable-rack.png (32x32, 2x1 wall, up=16)
#    Mid-century warm walnut record console with black-platter vinyl turntable
#    (tonearm + warm amber strobe), brushed-silver vintage hi-fi receiver,
#    compact bookshelf speaker, and lower cubbies packed with colorful LPs.
# ---------------------------------------------------------------------------
def build_jazz_turntable_rack() -> Path:
    c = Canvas(32, 32)
    DW = R["darkwood"]
    WD = R["wood"]
    CD = R["cedar"]
    ST = R["steel"]
    CW = R["coolwhite"]
    KR = R["kuro"]
    PV = R["pavement"]
    W = R["white"]
    CR = R["cream"]
    OR = R["orange"]
    YL = R["yellow"]
    RD = R["red"]
    BL = R["blue"]
    TL = R["teal"]
    GR = R["green"]
    MS = R["moss"]
    PK = R["pink"]

    # Grounded contact shadow (y=30..31)
    c.hline(2, 29, 30, PV[0])
    c.hline(3, 28, 31, PV[0])
    c.rect(2, 30, 5, 31, KR[0])
    c.rect(26, 30, 29, 31, KR[0])

    # --- Mid-Century Warm Walnut Console Cabinet (y=9..26 + tapered legs y=27..30) ---
    # 3/4 Top Walnut Plane (y=9..15 -> 7px deep top surface)
    c.hline(3, 28, 9, WD[1])
    c.hline(2, 29, 10, WD[4])
    c.set(2, 10, WD[1])
    c.set(29, 10, WD[0])
    for y in range(11, 15):
        c.hline(1, 30, y, WD[5] if y <= 12 else WD[4])
        c.set(1, y, WD[1])
        c.set(30, y, WD[0])
        for gx in range(3, 29, 5):
            c.set(gx, y, CD[4] if y <= 12 else WD[3])

    # Front top bevel edge (y=15) & shadow reveal (y=16)
    c.hline(1, 30, 15, CD[4])
    c.hline(2, 16, 15, CD[5])
    c.set(1, 15, WD[1])
    c.set(30, 15, WD[0])

    # Cabinet outer carcass & 3 LP storage cubbies (y=16..26)
    c.rect(1, 16, 30, 26, DW[1])
    # Outer vertical walnut cheek frames
    c.vline(1, 16, 26, WD[1])
    c.vline(2, 16, 26, WD[4])
    c.vline(29, 16, 26, WD[3])
    c.vline(30, 16, 26, WD[0])
    # Walnut cubby dividers at x=11 and x=20
    for dx in (11, 20):
        c.vline(dx, 16, 25, WD[4])
        c.set(dx, 16, WD[2])
    # Bottom walnut apron rail (y=26)
    c.hline(2, 29, 26, WD[4])
    c.hline(18, 29, 26, WD[3])
    c.hline(1, 30, 27, DW[1])
    c.set(1, 27, Alpha0 := (0, 0, 0, 0))
    c.set(30, 27, Alpha0)

    # Tapered mid-century walnut legs with brass ferrules (y=27..30)
    # Front-left leg (x=3..4) & recessed rear-left leg (x=6)
    c.vline(3, 27, 29, WD[4])
    c.vline(4, 27, 29, WD[2])
    c.set(3, 29, YL[4])   # Brass ferrule tip
    c.set(4, 29, YL[2])
    c.set(3, 30, DW[0])
    c.vline(6, 27, 29, DW[2])
    # Front-right leg (x=27..28) & recessed rear-right leg (x=25)
    c.vline(27, 27, 29, WD[3])
    c.vline(28, 27, 29, WD[1])
    c.set(27, 29, YL[3])  # Brass ferrule tip
    c.set(28, 29, YL[1])
    c.set(28, 30, DW[0])
    c.vline(25, 27, 29, DW[2])

    # --- Packed Colorful Upright Vinyl LP Record Sleeves in 3 Cubbies (y=17..25) ---
    # Each tuple: (x, top_y, spine_hi, spine_lo) — varied heights & slight forward pulls
    lp_spines = [
        # Left cubby (x=3..10): Blue Note & cool jazz sleeves
        (3, 17, BL[4], BL[2]),
        (4, 18, CR[5], CR[3]),
        (5, 17, OR[4], OR[2]),
        (6, 17, KR[3], KR[1]),
        (7, 18, TL[4], TL[2]),
        (8, 17, YL[4], YL[2]),
        (9, 17, RD[4], RD[2]),
        (10, 18, BL[5], BL[3]),
        # Middle cubby (x=12..19): Impulse / Verve / soul-jazz sleeves
        (12, 18, OR[5], OR[3]),
        (13, 17, KR[2], KR[0]),
        (14, 17, CR[6], CR[4]),
        (15, 17, RD[3], RD[1]),
        (16, 18, MS[4], MS[2]),
        (17, 17, BL[3], BL[1]),
        (18, 17, YL[5], YL[3]),
        (19, 18, PK[4], PK[2]),
        # Right cubby (x=21..28): Modal & Latin jazz sleeves
        (21, 17, TL[5], TL[3]),
        (22, 18, WD[5], WD[3]),
        (23, 17, RD[4], RD[2]),
        (24, 17, CR[5], CR[3]),
        (25, 18, BL[4], BL[2]),
        (26, 17, GR[4], GR[2]),
        (27, 17, OR[4], OR[2]),
        (28, 18, KR[3], KR[1]),
    ]
    for sx, ty, shi, slo in lp_spines:
        c.vline(sx, ty, 25, shi)
        c.set(sx, ty, W[5] if shi in (CR[5], CR[6], YL[5]) else shi)
        c.set(sx, 24, slo)
        c.set(sx, 25, slo)

    # --- TOP EQUIPMENT SUITE (y=3..14) ---
    # 1) Direct-Drive Vinyl Turntable (left, x=3..13, y=7..14)
    # Brushed silver/charcoal plinth in 3/4 view
    c.rect(3, 8, 13, 13, ST[4])
    c.hline(4, 13, 7, ST[5])
    c.set(3, 7, ST[2])
    c.hline(3, 13, 14, KR[1])      # Plinth front apron & vibration feet
    c.vline(13, 8, 13, ST[2])
    # Black vinyl LP platter (x=4..10, y=8..13) with groove sheen & center orange label
    c.hline(5, 9, 8, KR[1])
    c.rect(4, 9, 10, 12, KR[0])
    c.hline(5, 9, 13, KR[1])
    # Diagonal vinyl groove specular sheen
    c.set(5, 9, KR[4])
    c.set(6, 9, KR[3])
    c.set(8, 12, KR[3])
    c.set(9, 12, KR[4])
    # Center orange record label + silver spindle
    c.rect(6, 10, 8, 11, OR[4])
    c.set(7, 10, W[6])             # Center metal spindle
    # Silver S-shaped tonearm + headshell riding the record (x=11..12, y=8..12)
    c.set(12, 8, ST[6])            # Gimbal pivot
    c.set(12, 9, ST[6])
    c.set(12, 10, W[6])
    c.set(11, 11, W[6])            # Headshell angled onto LP groove
    c.set(10, 11, ST[5])
    # Glowing warm amber strobe illuminator at bottom-left corner of deck!
    c.set(4, 13, YL[5])
    c.set(3, 13, OR[4])

    # 2) Brushed-Silver Vintage Hi-Fi Stereo Receiver (center, x=15..23, y=7..14)
    # 3/4 Dark ventilated steel top cover (y=7..9)
    c.hline(16, 22, 7, KR[2])
    c.rect(15, 8, 23, 9, KR[3])
    for vx in (16, 18, 20, 22):
        c.set(vx, 8, KR[1])        # Top cooling vents
    # Brushed-silver aluminum front faceplate (y=10..13)
    c.rect(15, 10, 23, 13, ST[6])
    c.hline(15, 23, 13, ST[4])
    c.vline(23, 10, 13, ST[3])
    # Illuminated vintage tuning scale & amber VU meter (x=16..20, y=11..12)
    c.rect(16, 11, 20, 12, KR[1])
    c.set(16, 11, YL[5])           # Warm amber VU meter left
    c.set(17, 11, TL[4])           # Cyan-green FM stereo dial scale
    c.set(18, 11, TL[5])
    c.set(19, 11, OR[4])           # Red-orange tuning needle
    c.set(20, 11, TL[4])
    # Turned aluminum volume & tuning knobs (x=21..22)
    c.set(21, 11, W[6])
    c.set(21, 12, ST[3])
    c.set(22, 11, W[6])
    c.set(22, 12, ST[3])
    c.hline(15, 23, 14, KR[1])     # Receiver shadow base

    # 3) Compact Bookshelf Hi-Fi Monitor Speaker (right, x=24..29, y=4..13)
    # 3/4 Walnut speaker top plane (y=4..5)
    c.hline(25, 28, 4, WD[2])
    c.hline(24, 29, 5, CD[4])
    c.set(24, 5, WD[2])
    c.set(29, 5, WD[1])
    # Walnut front enclosure frame + dark acoustic baffle (y=6..13)
    c.rect(24, 6, 29, 13, WD[3])
    c.vline(24, 6, 13, WD[4])
    c.vline(29, 6, 13, WD[0])
    c.rect(25, 7, 28, 12, KR[1])
    # Silver dome tweeter (y=7..8)
    c.set(26, 7, ST[6])
    c.set(27, 7, ST[4])
    # Warm cream/kevlar woofer cone (y=9..12) with dark dust cap
    c.rect(25, 9, 28, 12, CR[4])
    c.set(25, 9, CR[5])
    c.set(28, 12, CR[2])
    c.set(26, 10, KR[0])
    c.set(27, 11, KR[1])

    return c.save("mci-jazz-turntable-rack.png")


# ---------------------------------------------------------------------------
# 5. mci-bedroom-bench.png (32x16, 2x1 floor, up=0)
#    Warm Oak Upholstered Foot-of-Bed Bench (matching mci-coffee-table 32x16
#    scale) with warm oak frame & tapered legs, cream/slate tufted fabric
#    cushion (3/4 top + front apron), and folded warm knit throw blanket.
# ---------------------------------------------------------------------------
def build_bedroom_bench() -> Path:
    c = Canvas(32, 16)
    WD = R["wood"]
    CD = R["cedar"]
    FW = R["floorwood"]
    CR = R["cream"]
    KN = R["kinari"]
    W = R["white"]
    CW = R["coolwhite"]
    STN = R["stone"]
    PV = R["pavement"]
    AK = R["aka"]
    OR = R["orange"]
    YL = R["yellow"]

    # Grounded contact shadow on floor (y=14..15)
    c.hline(4, 28, 14, PV[0])
    c.hline(3, 7, 15, STN[0])
    c.hline(25, 29, 15, STN[0])
    c.hline(7, 25, 15, PV[1])

    # --- 3/4 Upholstered Cream/Warm-Linen Tufted Seat Cushion (y=1..8) ---
    # Top surface: y=1..5 (5px top face = 36% of 14px bench height), front apron: y=6..8
    c.hline(5, 26, 1, STN[1])       # Soft dark-taupe fabric back outline (never #000000)
    c.hline(4, 27, 2, CR[6])
    c.set(4, 2, STN[1])
    c.set(27, 2, STN[1])

    for y, tone in ((3, CR[6]), (4, CR[5]), (5, KN[4])):
        c.hline(3, 28, y, tone)
        c.set(3, y, STN[2] if y == 3 else STN[1])
        c.set(28, y, STN[1])
        # Left top-lit fabric highlight
        c.hline(4, 10, y, W[5] if y == 3 else CR[6])

    # Subtle slate/taupe button-tufting dimples + soft linen creases on 3/4 top face
    for tx in (7, 12, 17):
        c.set(tx, 3, CW[2])         # Slate button tuft shadow
        c.set(tx + 1, 3, CR[3])
        c.set(tx, 4, W[6])          # Plump cushion highlight below tuft

    # Front rounded cushion apron & piping welt (y=6..8)
    c.hline(3, 28, 6, CR[5])        # Cushion front roll highlight
    c.hline(4, 15, 6, CR[6])
    c.set(3, 6, STN[1])
    c.set(28, 6, STN[1])

    c.hline(3, 28, 7, KN[3])        # Cushion front face mid-tone
    c.set(3, 7, STN[1])
    c.set(28, 7, STN[0])

    c.hline(3, 28, 8, CW[1])        # Subtle slate-piped lower cushion welt
    c.hline(4, 18, 8, KN[2])
    c.set(3, 8, STN[1])
    c.set(28, 8, STN[0])

    # --- Warm Oak Frame Rail, Lower Slat Stretcher & Tapered Legs (y=9..14) ---
    # Solid warm golden-oak seat frame apron (y=9..10)
    c.hline(3, 28, 9, CD[5])
    c.hline(16, 28, 9, CD[4])
    c.set(3, 9, WD[1])
    c.set(28, 9, WD[0])

    c.hline(3, 28, 10, FW[3])
    c.set(3, 10, WD[1])
    c.set(28, 10, WD[0])

    # Recessed rear oak legs (x=7, x=24, y=11..13) + airy lower oak stretcher rail (y=12)
    c.vline(7, 11, 13, WD[2])
    c.vline(24, 11, 13, WD[2])
    c.hline(6, 25, 12, CD[4])
    c.hline(6, 25, 13, WD[2])

    # Front tapered warm oak legs (left x=4..5, right x=26..27, y=11..14)
    for ly in range(11, 14):
        c.set(4, ly, CD[5] if ly < 13 else CD[4])
        c.set(5, ly, FW[3])
        c.set(3, ly, WD[1])
        c.set(26, ly, CD[4])
        c.set(27, ly, WD[3])
        c.set(28, ly, WD[0])
    # Tapered foot tips at y=14
    c.set(4, 14, YL[4])             # Warm brass/oak foot glide highlight
    c.set(5, 14, WD[1])
    c.set(26, 14, YL[3])
    c.set(27, 14, WD[0])

    # --- Neatly Folded Warm Knit Throw Blanket Draped Over Right Side (x=19..25, y=1..10) ---
    # Soft contact shadow cast leftward by folded blanket onto cushion & oak rail
    for sy in range(2, 9):
        c.set(19, sy, KN[1] if sy >= 6 else CR[3])
    c.set(19, 9, WD[3])

    # 3/4 Top folded knit throw plane (x=20..25, y=1..5) — warm terracotta-amber cable knit
    c.hline(20, 24, 1, AK[2])
    for y in range(2, 6):
        for x in range(20, 26):
            # Ribbed knit weave texture + woven cream stripe at x=21 & x=24
            if x == 25:
                c.set(x, y, AK[2])
            elif x in (21, 24):
                c.set(x, y, CR[5] if (x + y) % 2 == 0 else OR[5])
            else:
                c.set(x, y, AK[6] if (x + y) % 2 == 0 else AK[5])

    # Front vertical drape overhanging cushion apron & oak rail (x=20..25, y=6..9)
    for y in range(6, 10):
        for x in range(20, 26):
            if x == 25:
                c.set(x, y, AK[1])
            elif x in (21, 24):
                c.set(x, y, CR[4] if y < 8 else CR[3])
            else:
                c.set(x, y, AK[5] if y == 6 else (AK[4] if (x + y) % 2 == 0 else AK[3]))

    # Cozy knit fringe tassels hanging at y=10 (x=20..25)
    for fx in range(20, 26):
        c.set(fx, 10, CR[5] if fx % 2 == 0 else AK[2])

    return c.save("mci-bedroom-bench.png")


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    paths = [
        build_gondola_snacks(),
        build_gondola_bento(),
        build_whiskey_bar_counter(),
        build_jazz_turntable_rack(),
        build_bedroom_bench(),
    ]

    all_ok = True
    print(f"Verified against palette: {PALETTE_PATH} ({len(allowed)} locked RGB colors)")
    for p in paths:
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL {rep.errors}"
        print(
            f"[{status}] {rep.path.name:28s} "
            f"size={rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} "
            f"pv={rep.palette_violations} "
            f"av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} "
            f"dl={rep.oklab_dl_span:.2f} "
            f"adj={rep.adj_oklab_dl:.2f} "
            f"sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
