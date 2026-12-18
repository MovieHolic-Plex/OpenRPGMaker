#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2,000 — c05_b02
(케이크·디저트·음료 쇼케이스 10종).

All colors strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0),
binary alpha 0/255 (av=0), 0 pure-black pixels, strict 3/4 orthographic perspective
matching harness-data/object-gate/view34-guide.png (Form-Class A & B).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def diag(self, x0: int, y0: int, length: int, c: tuple[int, int, int, int]) -> None:
        for i in range(length):
            self.set(x0 - i, y0 + i, c)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c05-showcase-cake-lg (3x2 = 48x32, Form-Class A)
#    Illuminated refrigerated glass bakery display case filled with
#    strawberry shortcake, chocolate tart, tiramisu, and cheesecake
# ---------------------------------------------------------------------------
def draw_showcase_cake_lg() -> None:
    c = Canvas(3, 2)  # 48x32
    kuro, steel, glass, cream, white = R["kuro"], R["steel"], R["glass"], R["cream"], R["white"]
    red, yellow, orange, wood, darkwood = R["red"], R["yellow"], R["orange"], R["wood"], R["darkwood"]
    pink, foliage, cha, teal, cedar, asph = R["pink"], R["foliage"], R["cha"], R["teal"], R["cedar"], R["asphalt"]

    # Ground contact shadow (bottom-right)
    c.hline(3, 46, 31, asph[0])
    c.vline(46, 6, 31, asph[0])
    c.vline(47, 25, 30, asph[1])

    # Outer vertical cabinet silhouette (strict 3/4 vertical left/right walls: x=1..45, y=2..30)
    c.rect(1, 2, 45, 30, kuro[1])

    # Class A Top Plane (y=2..8, 7px deep rectangular glass & brushed-brass/steel top)
    c.rect(2, 2, 44, 7, glass[5])
    c.hline(2, 44, 2, steel[4])
    c.hline(2, 44, 3, glass[6])
    # Top view hints of cake silhouettes seen dimly through top glass
    c.rect(5, 4, 11, 6, white[5])
    c.set(8, 5, red[4])
    c.rect(15, 4, 21, 6, glass[3])
    c.rect(25, 4, 32, 6, cream[4])
    c.rect(35, 4, 41, 6, yellow[4])
    # Diagonal specular streaks on top glass
    c.diag(14, 3, 4, white[6])
    c.diag(34, 3, 4, white[6])
    # Brass & steel top bezel + 1px front lip (y=8) + warm LED eave glow (y=9)
    c.vline(1, 2, 22, steel[1])
    c.vline(2, 2, 8, steel[5])
    c.vline(44, 2, 8, steel[3])
    c.vline(45, 2, 22, kuro[0])
    c.hline(1, 45, 2, steel[2])
    c.hline(2, 44, 7, yellow[4])
    c.hline(1, 45, 8, steel[5])   # 1px crisp front edge
    c.hline(2, 44, 9, yellow[5])  # warm upper LED rail inside eave

    # Illuminated Glass Chamber (y=10..22)
    c.rect(3, 10, 43, 22, cream[5])
    c.hline(3, 43, 10, cream[3])  # subtle upper eave interior depth
    c.hline(3, 43, 17, cream[3])  # under-shelf shadow for 3D pop
    # Subtle glass depth shading on left/right inner edges
    c.vline(3, 10, 22, glass[5])
    c.vline(43, 10, 22, glass[4])
    c.vline(2, 9, 22, steel[4])
    c.vline(44, 9, 22, steel[2])
    # Middle glass shelf (y=15) & lower deck (y=22)
    c.hline(3, 43, 15, glass[4])
    c.hline(3, 43, 16, white[5])
    c.hline(3, 43, 22, steel[4])

    # --- UPPER SHELF CAKES (y=10..15) ---
    # 1) Whole Strawberry Shortcake (x=5..12, y=10..14)
    c.rect(5, 11, 12, 14, white[6])
    c.hline(5, 12, 11, white[5])
    c.hline(5, 12, 13, red[4])     # strawberry cream middle layer
    c.hline(5, 12, 14, cream[6])
    for sx in (6, 8, 10, 11):
        c.set(sx, 10, red[3])
        c.set(sx, 11, red[4])
    c.set(9, 10, foliage[4])       # tiny mint leaf

    # 2) Rich Chocolate Ganache Tart (x=15..22, y=11..14)
    c.hline(15, 22, 14, cedar[4])  # tart crust base
    c.rect(15, 12, 22, 13, darkwood[1])
    c.hline(16, 21, 11, darkwood[2])
    c.set(17, 11, wood[5])         # mirror glaze shine
    c.set(19, 11, yellow[4])       # edible gold leaf
    c.set(20, 11, red[3])          # ruby raspberry

    # 3) Tiramisu Mascarpone Tray (x=25..33, y=11..14)
    c.rect(25, 11, 33, 14, cream[6])
    c.hline(25, 33, 11, cha[2])    # rich cocoa powder top
    for tx in (26, 28, 30, 32):
        c.set(tx, 10, cha[3])      # piped cocoa mascarpone peaks
    c.hline(25, 33, 13, wood[3])   # espresso-soaked savoiardi layer

    # 4) Golden Basque / NY Cheesecake (x=35..42, y=11..14)
    c.rect(35, 12, 42, 14, yellow[5])
    c.hline(35, 41, 11, orange[3]) # caramelized Basque top
    c.hline(36, 40, 10, orange[4])
    c.vline(42, 12, 14, orange[4])
    c.set(38, 12, cream[6])

    # --- LOWER SHELF CAKES (y=17..21) ---
    # 1) Pink Strawberry Roll & Slice (x=5..11)
    c.rect(5, 18, 11, 21, pink[4])
    c.hline(6, 10, 17, pink[5])
    c.rect(6, 19, 8, 20, white[6])  # cream swirl face
    c.set(7, 19, red[3])
    c.set(8, 17, red[3])

    # 2) Uji Matcha Gateau Squares (x=14..21)
    c.rect(14, 18, 21, 21, foliage[4])
    c.hline(14, 21, 18, foliage[5])
    c.hline(14, 21, 20, cream[6])
    c.set(16, 17, white[6])
    c.set(19, 17, white[6])

    # 3) Berry Mille-Feuille & Choux (x=24..32)
    c.rect(24, 18, 31, 21, cedar[5])
    c.hline(24, 31, 19, white[6])
    c.set(26, 17, red[3])
    c.set(29, 17, red[4])
    c.set(32, 21, kuro[1])         # tiny price card

    # 4) Mango & Berry Mini Domes (x=35..42)
    c.rect(35, 19, 38, 21, orange[4])
    c.hline(36, 37, 18, yellow[5])
    c.rect(39, 19, 42, 21, pink[3])
    c.hline(40, 41, 18, pink[5])
    c.set(12, 14, kuro[1])         # price tag
    c.set(23, 14, kuro[1])

    # Crisp diagonal glass highlights across front pane
    c.diag(14, 10, 4, white[6])
    c.diag(34, 10, 3, white[6])
    c.diag(23, 17, 3, white[6])

    # Refrigerated Base Plinth (y=23..30) — dark walnut/charcoal & brass trim
    c.hline(1, 45, 23, yellow[3])  # brass waist trim
    c.hline(2, 18, 23, yellow[4])
    c.rect(2, 24, 44, 29, kuro[2])
    # Warm dark wood / marble decorative front panels
    c.rect(3, 25, 16, 28, wood[2])
    c.hline(3, 16, 25, wood[3])
    c.rect(18, 25, 31, 28, wood[2])
    c.hline(18, 31, 25, wood[3])
    # Chiller vent louvres + cyan 3°C digital readout on right
    c.rect(33, 25, 43, 28, kuro[1])
    for vy in (25, 27):
        c.hline(34, 40, vy, steel[3])
    c.set(41, 26, teal[5])
    c.set(42, 26, teal[4])
    c.hline(1, 45, 30, kuro[0])

    c.save("mo2k-c05-showcase-cake-lg")


# ---------------------------------------------------------------------------
# 2. mo2k-c05-showcase-macaron (2x2 = 32x32, Form-Class A)
#    Pastel-brass glass patisserie counter display packed with neatly aligned
#    rows of colorful pastel macarons and eclairs
# ---------------------------------------------------------------------------
def draw_showcase_macaron() -> None:
    c = Canvas(2, 2)  # 32x32
    yellow, glass, cream, kinari, white = R["yellow"], R["glass"], R["cream"], R["kinari"], R["white"]
    pink, teal, blue, orange, foliage = R["pink"], R["teal"], R["blue"], R["orange"], R["foliage"]
    darkwood, wood, cedar, cha, red, asph = R["darkwood"], R["wood"], R["cedar"], R["cha"], R["red"], R["asphalt"]

    # Contact shadow
    c.hline(3, 30, 31, asph[0])
    c.vline(30, 6, 31, asph[0])

    # Outer rectangular silhouette (x=1..29, y=2..30) — antique brass & blush cream
    c.rect(1, 2, 29, 30, cha[1])

    # Class A Top Plane (y=2..8, 7px deep brass-framed glass top)
    c.rect(2, 2, 28, 7, glass[5])
    c.hline(2, 28, 2, yellow[3])
    c.hline(2, 28, 3, glass[6])
    # Top view of pastel macaron rows underneath top glass
    c.rect(4, 4, 7, 6, pink[5])
    c.rect(9, 4, 12, 6, teal[5])
    c.rect(14, 4, 17, 6, yellow[5])
    c.rect(19, 4, 22, 6, blue[5])
    # Boutique ribboned sample box resting on top right corner (x=23..27, y=3..6)
    c.rect(23, 3, 27, 6, cream[6])
    c.hline(23, 27, 5, pink[4])
    c.set(25, 3, red[4])
    c.diag(12, 3, 4, white[6])
    # Brass outer frame & 1px crisp front edge (y=8)
    c.vline(1, 2, 21, yellow[1])
    c.vline(2, 2, 21, yellow[4])
    c.vline(28, 2, 21, yellow[3])
    c.vline(29, 2, 21, cha[0])
    c.hline(1, 29, 8, yellow[4])
    c.hline(2, 18, 8, yellow[5])
    c.hline(3, 27, 9, cream[6])  # warm LED eave highlight

    # Glass Display Chamber (y=10..21) — deep velvet-taupe patisserie tray liner so pastel macarons pop!
    c.rect(3, 10, 27, 21, kinari[2])
    c.rect(3, 10, 27, 14, cha[2])
    c.hline(3, 27, 15, yellow[4])  # brass middle shelf bar
    c.hline(3, 27, 16, kinari[1])  # under-shelf shadow
    c.hline(3, 27, 21, yellow[2])

    # --- UPPER TRAY: 5 Neatly Aligned Rows of Pastel Macarons (y=10..14) ---
    macaron_cols = [
        (4, pink[3], pink[5], white[6]),     # Rose raspberry
        (9, teal[3], teal[5], cream[6]),     # Pistachio mint
        (14, yellow[3], yellow[5], white[6]),# Citron lemon
        (19, blue[3], blue[5], pink[5]),     # Blueberry lavender
        (24, orange[3], orange[5], cream[5]) # Salted caramel
    ]
    for mx, dark_c, light_c, fill_c in macaron_cols:
        # Back macaron
        c.hline(mx, mx + 2, 10, light_c)
        c.hline(mx, mx + 2, 11, fill_c)
        # Front plump macaron
        c.hline(mx, mx + 2, 12, light_c)
        c.hline(mx, mx + 2, 13, fill_c)
        c.hline(mx, mx + 2, 14, dark_c)

    # --- LOWER TRAY: Glossy French Éclairs (y=16..20) ---
    eclairs = [
        (4, 8, darkwood[1], wood[5]),   # Dark chocolate éclair
        (10, 14, pink[3], white[6]),    # Rose strawberry éclair
        (16, 20, foliage[4], yellow[5]),# Pistachio éclair
        (22, 26, orange[3], cream[6]),  # Coffee caramel éclair
    ]
    for x0, x1, glaze_c, deco_c in eclairs:
        c.hline(x0, x1, 17, glaze_c)
        c.hline(x0, x1, 18, glaze_c)
        c.set(x0 + 1, 17, deco_c)
        c.set(x0 + 3, 17, deco_c)
        c.hline(x0, x1, 19, cedar[5])   # choux pastry base
        c.hline(x0, x1, 20, cedar[3])

    # Diagonal glass reflection
    c.diag(10, 10, 3, white[6])
    c.diag(22, 11, 3, white[6])

    # Lower Parisian Blush-Cream & Brass Cabinet Base (y=22..30)
    c.hline(1, 29, 22, yellow[3])
    c.rect(2, 23, 28, 29, kinari[4])
    c.hline(2, 28, 23, cream[6])
    # Twin recessed pastel panels with gold trim
    c.frame(4, 24, 14, 28, yellow[3])
    c.rect(5, 25, 13, 27, kinari[5])
    c.frame(16, 24, 26, 28, yellow[3])
    c.rect(17, 25, 25, 27, kinari[5])
    c.hline(1, 29, 30, cha[1])

    c.save("mo2k-c05-showcase-macaron")


# ---------------------------------------------------------------------------
# 3. mo2k-c05-showcase-gelato (3x2 = 48x32, Form-Class A)
#    Curved-glass gelato freezer cabinet revealing 8 metal pans of vibrant
#    pistachio, strawberry, mango, and chocolate scoops
# ---------------------------------------------------------------------------
def draw_showcase_gelato() -> None:
    c = Canvas(3, 2)  # 48x32
    steel, glass, coolw, white, cream = R["steel"], R["glass"], R["coolwhite"], R["white"], R["cream"]
    foliage, pink, red, orange, yellow = R["foliage"], R["pink"], R["red"], R["orange"], R["yellow"]
    darkwood, wood, teal, blue, navy, cedar, asph = (
        R["darkwood"], R["wood"], R["teal"], R["blue"], R["navy"], R["cedar"], R["asphalt"]
    )

    # Contact shadow
    c.hline(3, 46, 31, asph[0])
    c.vline(46, 6, 31, asph[0])

    # Strict vertical side cheeks (x=1..45, y=3..30) — NO trapezoid!
    c.rect(1, 3, 45, 30, steel[1])

    # Class A Top Plane (y=2..8, 7px deep): rear stainless serving ledge + top glass canopy
    c.rect(2, 2, 44, 4, steel[5])
    c.hline(2, 44, 2, steel[3])
    c.hline(2, 44, 3, steel[6])
    # Waffle cone stack on top-left corner + scoop dipper cup on top-right
    c.rect(4, 1, 7, 3, orange[4])
    c.vline(4, 1, 3, cedar[5])
    c.vline(7, 1, 3, cedar[3])
    c.rect(40, 2, 42, 3, steel[2])
    c.set(41, 1, steel[6])  # scoop handle
    # Clear top curved-bend glass canopy (y=5..8)
    c.rect(2, 5, 44, 7, glass[5])
    c.hline(3, 43, 5, glass[6])
    c.hline(2, 44, 8, white[6])  # gleaming curved glass front bend bar!
    c.vline(1, 2, 21, steel[1])
    c.vline(2, 3, 21, coolw[5])
    c.vline(44, 3, 21, steel[3])
    c.vline(45, 2, 21, steel[0])

    # Chilled Stainless Gelato Well (y=9..21) — 8 Napoli Metal Pans (2x4 grid)
    c.rect(3, 9, 43, 21, steel[3])
    c.hline(3, 43, 9, glass[6])  # inner chill glow

    def draw_pan(x0: int, y0: int, base_c, hi_c, acc_c) -> None:
        # 8x5 stainless Napoli pan rim + mounded sculpted gelato wave
        c.frame(x0, y0, x0 + 8, y0 + 4, steel[2])
        c.hline(x0, x0 + 8, y0, steel[4])
        c.rect(x0 + 1, y0 + 1, x0 + 7, y0 + 3, base_c)
        # Fluffy sculpted gelato ridge peaking slightly at y0
        c.hline(x0 + 2, x0 + 6, y0, base_c)
        c.hline(x0 + 2, x0 + 5, y0 + 1, hi_c)
        c.set(x0 + 3, y0, hi_c)
        c.set(x0 + 5, y0 + 2, acc_c)
        c.set(x0 + 2, y0 + 3, acc_c)
        # Tiny white flavor tag on front-right corner
        c.set(x0 + 7, y0 + 3, white[6])

    # Back row (4 pans, y=10..14): Pistachio, Strawberry, Mango, Dark Chocolate
    draw_pan(4, 10, foliage[5], foliage[6], foliage[2])
    draw_pan(14, 10, pink[4], pink[5], red[3])
    draw_pan(24, 10, orange[4], yellow[5], orange[5])
    draw_pan(34, 10, darkwood[2], wood[4], darkwood[0])

    # Front row (4 pans, y=16..20): Mint Chip, Fior di Latte Vanilla, Blueberry, Amarena Cherry
    draw_pan(4, 16, teal[4], teal[5], darkwood[1])
    draw_pan(14, 16, cream[5], white[6], cream[6])
    draw_pan(24, 16, blue[4], blue[5], navy[2])
    draw_pan(34, 16, red[3], red[4], pink[5])

    # Subtle diagonal glass sheen over front window
    c.diag(13, 10, 4, white[6])
    c.diag(33, 11, 4, white[6])

    # Italian Gelateria Lower Freezer Cabinet (y=22..30) — Cream-White & Seafoam Mint Stripe
    c.hline(1, 45, 22, steel[4])
    c.rect(2, 23, 44, 29, coolw[5])
    c.hline(2, 44, 23, white[6])
    # Classic vintage seafoam-teal gelateria stripe + gold crest
    c.rect(3, 25, 33, 27, teal[4])
    c.hline(3, 33, 25, teal[5])
    c.hline(3, 33, 27, teal[2])
    c.rect(16, 25, 20, 27, yellow[4])
    c.set(18, 26, white[6])
    # Right compressor louvered grille
    c.rect(35, 24, 43, 28, steel[2])
    for gy in (25, 27):
        c.hline(36, 42, gy, steel[4])
    c.hline(1, 45, 30, steel[0])

    c.save("mo2k-c05-showcase-gelato")


# ---------------------------------------------------------------------------
# 4. mo2k-c05-showcase-sandwich (2x3 = 32x48, Form-Class A)
#    Tall open-front chilled café grab-and-go display stocked with
#    club sandwiches, fruit cups, bottled cold brew, and juice
# ---------------------------------------------------------------------------
def draw_showcase_sandwich() -> None:
    c = Canvas(2, 3)  # 32x48
    kuro, steel, glass, coolw, white = R["kuro"], R["steel"], R["glass"], R["coolwhite"], R["white"]
    cream, red, foliage, yellow, orange = R["cream"], R["red"], R["foliage"], R["yellow"], R["orange"]
    pink, darkwood, cedar, teal, asph = R["pink"], R["darkwood"], R["cedar"], R["teal"], R["asphalt"]

    # Contact shadow
    c.hline(4, 29, 47, asph[0])
    c.vline(29, 6, 47, asph[0])
    c.vline(30, 38, 46, asph[1])

    # Upright vertical matte-charcoal merchandiser body (x=2..28, y=2..46)
    c.rect(2, 2, 28, 46, kuro[1])

    # Class A Top Canopy Plane (y=2..8, 7px deep flat top hood)
    c.rect(3, 3, 27, 7, kuro[3])
    c.hline(3, 27, 3, kuro[4])
    # Top exhaust vent slots
    for vx in range(6, 25, 4):
        c.hline(vx, vx + 2, 5, kuro[1])
    c.hline(2, 28, 2, kuro[0])
    c.hline(2, 28, 8, steel[4])   # 1px crisp front edge
    c.hline(3, 27, 9, kuro[0])    # canopy overhang lip
    c.hline(4, 26, 10, yellow[5]) # warm LED air-curtain light bar!

    # Side glass cheek panels & chilled bright interior backwall (y=11..37)
    c.rect(4, 11, 26, 37, coolw[2])
    c.hline(4, 26, 12, steel[2])  # deep recessed top shelf shadow
    c.hline(4, 26, 20, steel[2])  # recessed shelf 2 shadow
    c.hline(4, 26, 29, steel[2])  # recessed shelf 3 shadow
    c.vline(3, 10, 38, glass[4])  # left side glass cheek
    c.vline(27, 10, 38, glass[3]) # right side glass cheek
    c.vline(2, 2, 46, kuro[0])
    c.vline(28, 2, 46, kuro[0])

    # --- SHELF 1 (y=11..18): Club Sandwiches in Clear Triangle Wedges ---
    c.hline(4, 26, 11, cream[6])
    for sx, fill_c in ((5, red[3]), (10, orange[4]), (16, pink[4]), (21, yellow[4])):
        # Upright kraft/clear triangle club sandwich box (4x6)
        c.rect(sx, 13, sx + 4, 17, cream[5])
        c.hline(sx, sx + 4, 13, cream[6])
        # Colorful diagonal club layers (lettuce + tomato/egg/ham)
        c.set(sx + 1, 14, foliage[5])
        c.set(sx + 2, 15, fill_c)
        c.set(sx + 3, 16, foliage[4])
        c.set(sx + 1, 16, fill_c)
        c.vline(sx, 13, 17, cedar[4])  # toasted crust edge
    c.hline(4, 26, 18, steel[5])       # shelf 1 front rail
    c.hline(4, 26, 19, kuro[2])

    # --- SHELF 2 (y=20..27): Fresh Green Salads & Jewel Fruit Cups ---
    # 2 Salad bowls on left (x=5..14)
    for bx in (5, 10):
        c.rect(bx, 23, bx + 4, 26, foliage[4])
        c.hline(bx, bx + 4, 22, glass[6])  # clear dome lid
        c.set(bx + 1, 24, foliage[6])
        c.set(bx + 3, 24, red[4])          # cherry tomato
        c.set(bx + 2, 25, cream[6])
    # 2 Tall fruit cups on right (x=16..25)
    for fx, c1, c2 in ((16, orange[4], red[3]), (21, yellow[5], foliage[5])):
        c.rect(fx, 22, fx + 3, 26, glass[5])
        c.hline(fx + 1, fx + 2, 21, white[6])  # dome cap
        c.rect(fx, 23, fx + 3, 26, c1)
        c.set(fx + 1, 24, c2)
        c.set(fx + 2, 25, red[4])
    c.hline(4, 26, 27, steel[5])       # shelf 2 front rail
    c.hline(4, 26, 28, kuro[2])

    # --- SHELF 3 (y=29..37): Bottled Cold Brew & Pressed Juices ---
    bottles = [
        (5, darkwood[1], cream[6], kuro[0]),   # Cold brew black
        (9, darkwood[2], cream[5], kuro[0]),   # Cold brew latte
        (13, orange[4], white[6], foliage[4]), # Cold-pressed orange
        (17, red[3], pink[5], red[1]),         # Berry hibiscus
        (21, foliage[5], white[6], foliage[2]),# Green detox juice
    ]
    for bx, body_c, lbl_c, cap_c in bottles:
        c.hline(bx + 1, bx + 2, 30, cap_c)     # bottle cap
        c.rect(bx, 31, bx + 3, 36, body_c)     # bottle body
        c.rect(bx + 1, 33, bx + 2, 34, lbl_c)  # minimalist café label
        c.set(bx, 32, white[5])                # glass bottle glint
    c.hline(4, 26, 37, steel[5])

    # Lower Chiller Base & Air-Curtain Return Grille (y=38..46)
    c.rect(3, 38, 27, 45, kuro[2])
    c.hline(3, 27, 38, steel[3])
    c.rect(5, 40, 25, 44, kuro[1])
    for gy in (40, 42, 44):
        c.hline(6, 21, gy, steel[2])
    c.set(23, 41, teal[5])  # digital chilled indicator
    c.set(24, 41, teal[4])
    c.hline(2, 28, 46, kuro[0])

    c.save("mo2k-c05-showcase-sandwich")


# ---------------------------------------------------------------------------
# 5. mo2k-c05-showcase-donut (2x2 = 32x32, Form-Class A)
#    Warm-lit wooden countertop glass pastry case displaying pink glazed
#    donuts, chocolate crullers, and crispy croffles
# ---------------------------------------------------------------------------
def draw_showcase_donut() -> None:
    c = Canvas(2, 2)  # 32x32
    wood, cedar, fwood, glass, cream = R["wood"], R["cedar"], R["floorwood"], R["glass"], R["cream"]
    pink, darkwood, yellow, orange, white = R["pink"], R["darkwood"], R["yellow"], R["orange"], R["white"]
    red, teal, steel, asph = R["red"], R["teal"], R["steel"], R["asphalt"]

    # Contact shadow
    c.hline(3, 30, 31, asph[0])
    c.vline(30, 6, 31, asph[0])

    # Outer warm oak silhouette (x=1..29, y=2..30)
    c.rect(1, 2, 29, 30, wood[1])

    # Class A Top Plane (y=2..8, 7px deep warm oak frame + top glass)
    c.rect(2, 2, 28, 7, glass[5])
    c.hline(2, 28, 2, cedar[3])
    c.hline(3, 27, 3, glass[6])
    # Top view hints of donuts underneath glass + wooden napkin box & tongs on right
    c.rect(5, 4, 9, 6, pink[5])
    c.rect(12, 4, 16, 6, glass[3])
    # Kraft napkin dispenser & tongs on top right (x=21..27, y=2..6)
    c.rect(21, 2, 26, 6, cedar[4])
    c.rect(22, 3, 25, 4, cream[6])  # popped napkin tissue
    c.hline(19, 20, 5, steel[5])    # pastry tongs
    c.diag(11, 3, 4, white[6])
    # Oak outer frame & 1px front lip (y=8)
    c.vline(1, 2, 21, wood[0])
    c.vline(2, 2, 21, cedar[4])
    c.vline(28, 2, 21, cedar[3])
    c.vline(29, 2, 21, wood[0])
    c.hline(1, 29, 8, cedar[5])
    c.hline(3, 27, 9, yellow[5])    # warm golden bakery light strip

    # Warm-Lit Glass Pastry Chamber (y=10..21) — rich toasted-oak tray backdrop so glazed donuts pop!
    c.rect(3, 10, 27, 21, cedar[2])
    c.hline(3, 27, 15, cedar[5])    # middle wooden tray shelf
    c.hline(3, 27, 16, wood[1])     # under-shelf shadow
    c.hline(3, 27, 21, wood[3])

    # --- UPPER SHELF: Plump Ring Donuts & Crullers (y=10..14) ---
    # 1) Pink Strawberry Glazed Donut with sprinkles (x=4..9, y=10..14)
    c.rect(5, 10, 8, 14, pink[3])
    c.rect(4, 11, 9, 13, pink[4])
    c.hline(5, 8, 10, pink[5])
    c.hline(5, 8, 14, cedar[4])     # golden fried dough bottom
    c.rect(6, 12, 7, 12, wood[1])   # crisp donut center hole!
    c.set(5, 11, white[6])          # sprinkle
    c.set(8, 11, yellow[5])         # sprinkle
    c.set(8, 13, teal[5])           # sprinkle

    # 2) Dark Chocolate French Cruller (x=12..17, y=10..14)
    c.rect(13, 10, 16, 14, darkwood[0])
    c.rect(12, 11, 17, 13, darkwood[1])
    c.set(13, 11, wood[5])          # fluted choux glaze ridge
    c.set(16, 11, wood[4])
    c.hline(13, 16, 14, cedar[5])
    c.rect(14, 12, 15, 12, cedar[2])# center hole!

    # 3) Honey-Lemon Glazed Ring Donut (x=20..25, y=10..14)
    c.rect(21, 10, 24, 14, yellow[4])
    c.rect(20, 11, 25, 13, yellow[5])
    c.hline(21, 24, 10, white[6])
    c.hline(21, 24, 14, cedar[4])
    c.rect(22, 12, 23, 12, wood[1]) # crisp center hole!
    c.set(21, 12, orange[4])

    # --- LOWER SHELF: Crispy Caramelized Croffles (y=16..20) ---
    # Waffle-grid checkered croffles
    for cx in (4, 12, 20):
        c.rect(cx, 17, cx + 6, 20, fwood[4])
        c.hline(cx + 1, cx + 5, 16, orange[4])
        # Waffle grid pockets
        for gx in (cx + 1, cx + 3, cx + 5):
            c.set(gx, 18, wood[2])
            c.set(gx + 1 if gx + 1 <= cx + 5 else cx + 2, 19, fwood[5])
    # Toppings on croffles: whipped cream + berry on middle, cinnamon sugar on right
    c.rect(14, 17, 16, 18, white[6])
    c.set(15, 16, red[3])
    c.hline(22, 24, 17, cream[6])

    # Glass diagonal shine
    c.diag(11, 10, 3, white[6])
    c.diag(25, 11, 3, white[6])

    # Lower Korean-Café Slatted Oak Tambour Base (y=22..30)
    c.hline(1, 29, 22, cedar[5])
    c.rect(2, 23, 28, 29, cedar[4])
    for sx in range(3, 28, 2):
        c.vline(sx, 23, 29, wood[3])
        if sx + 1 <= 27:
            c.vline(sx + 1, 23, 28, cedar[5])
    c.hline(1, 29, 30, wood[0])

    c.save("mo2k-c05-showcase-donut")


# ---------------------------------------------------------------------------
# 6. mo2k-c05-showcase-tart (2x2 = 32x32, Form-Class A Cylinder)
#    Brass-trimmed cylindrical glass patisserie display showcasing glossy
#    strawberry, fig, and lemon meringue tarts
# ---------------------------------------------------------------------------
def draw_showcase_tart() -> None:
    c = Canvas(2, 2)  # 32x32
    yellow, glass, cream, white, steel = R["yellow"], R["glass"], R["cream"], R["white"], R["steel"]
    red, pink, maple, foliage, cedar = R["red"], R["pink"], R["maple"], R["foliage"], R["cedar"]
    orange, cha, kinari, asph = R["orange"], R["cha"], R["kinari"], R["asphalt"]

    # Elliptical ground contact shadow
    c.ellipse_fill(16.5, 29.0, 13.0, 2.3, asph[0])

    # Vertical cylinder outer walls (x=3..28, y=5..28) — strict 3/4 barrel/column grammar!
    # First fill cylindrical glass body (y=6..21) & cream-brass pedestal drum (y=21..29)
    c.rect(4, 6, 27, 21, cream[5])
    c.vline(3, 5, 28, cha[1])
    c.vline(28, 5, 28, cha[0])
    # Curved glass side tinting
    c.vline(4, 6, 21, glass[5])
    c.vline(5, 7, 21, glass[6])
    c.vline(26, 7, 21, glass[4])
    c.vline(27, 6, 21, yellow[2])

    # Central rotating brass/steel spindle
    c.vline(15, 9, 21, steel[4])
    c.vline(16, 9, 21, steel[2])

    # Upper & lower round glass turntables inside cylinder
    c.hline(5, 26, 15, glass[4])
    c.hline(7, 24, 16, white[5])
    c.hline(5, 26, 20, glass[4])

    # --- UPPER TURNTABLE TARTS (y=11..15) ---
    # Left: Glossy Ruby Strawberry Tart (x=6..13)
    c.hline(6, 13, 14, cedar[4])
    c.hline(7, 12, 13, red[3])
    c.hline(7, 12, 12, red[4])
    c.hline(8, 11, 11, red[3])
    c.set(9, 11, white[6])      # berry glaze glint
    c.set(10, 12, foliage[4])   # mint speck

    # Right: Fresh Purple-Rose Fig Tart (x=18..25)
    c.hline(18, 25, 14, cedar[4])
    c.hline(19, 24, 13, cream[6])
    c.rect(19, 11, 24, 12, maple[3])
    c.set(20, 11, pink[4])
    c.set(22, 11, pink[5])
    c.set(23, 12, maple[1])

    # --- LOWER TURNTABLE TARTS (y=16..20) ---
    # Left: Lemon Meringue Tart (x=6..13)
    c.hline(6, 13, 19, cedar[4])
    c.hline(7, 12, 18, yellow[4])
    c.hline(7, 12, 17, yellow[5])
    c.set(8, 16, white[6])      # toasted meringue peaks
    c.set(10, 16, orange[4])
    c.set(11, 16, white[6])

    # Right: Shine-Muscat Green Fruit Tart (x=18..25)
    c.hline(18, 25, 19, cedar[4])
    c.hline(19, 24, 18, foliage[4])
    c.hline(19, 24, 17, foliage[6])
    c.set(21, 16, foliage[5])
    c.set(20, 17, white[6])

    # Curved vertical glass reflection highlight (left-front cylinder highlight)
    c.vline(6, 9, 19, white[6])

    # --- TOP ELLIPSE CAP (y=2..9, 8px tall 3/4 ellipse — view34-guide OK column cap!) ---
    c.ellipse_fill(15.5, 5.5, 12.6, 3.6, cha[1])
    c.ellipse_fill(15.5, 5.5, 11.8, 3.0, yellow[3])
    c.ellipse_fill(15.5, 5.3, 10.6, 2.3, glass[5])
    c.ellipse_fill(14.5, 4.9, 8.2, 1.5, glass[6])
    # Front elliptical brass rim highlight
    c.hline(8, 23, 8, yellow[4])
    c.hline(10, 21, 8, yellow[5])
    c.diag(14, 4, 3, white[6])
    # Cute central antique-brass finial knob on top dome
    c.rect(15, 2, 16, 4, yellow[4])
    c.set(15, 2, yellow[5])
    c.set(16, 4, cha[2])

    # --- CYLINDRICAL PEDESTAL DRUM BASE (y=21..30) with curved barrel shading & elliptical bottom ---
    c.ellipse_fill(15.5, 27.8, 12.6, 2.5, cha[1])
    c.ellipse_fill(15.5, 27.3, 11.8, 2.1, cream[3])
    # Cylinder body horizontal barrel gradient (left-front lit -> right shaded)
    for x in range(4, 28):
        if x <= 7:
            col = cream[4]
        elif x <= 14:
            col = cream[6]
        elif x <= 19:
            col = cream[5]
        elif x <= 23:
            col = kinari[3]
        else:
            col = cream[2]
        c.vline(x, 22, 28, col)
    # Curved elliptical brass waist ring (y=21..22)
    c.hline(4, 27, 21, yellow[3])
    c.hline(7, 24, 22, yellow[4])
    c.hline(10, 18, 22, yellow[5])
    # Subtle vertical fluted grooves on cylinder base
    for fx in (8, 13, 18, 23):
        c.vline(fx, 23, 28, kinari[2])
    # Bottom elliptical brass trim
    c.hline(6, 25, 29, yellow[2])
    c.hline(9, 22, 29, yellow[3])
    c.hline(8, 23, 30, cha[1])

    c.save("mo2k-c05-showcase-tart")


# ---------------------------------------------------------------------------
# 7. mo2k-c05-display-caneles (2x2 = 32x32, Form-Class A)
#    Warm oak tiered bakery counter topped with wooden trays of caramelized
#    caneles, madeleines, and scones under cloches
# ---------------------------------------------------------------------------
def draw_display_caneles() -> None:
    c = Canvas(2, 2)  # 32x32
    wood, cedar, fwood, darkwood, cream = R["wood"], R["cedar"], R["floorwood"], R["darkwood"], R["cream"]
    glass, white, yellow, orange, red = R["glass"], R["white"], R["yellow"], R["orange"], R["red"]
    maple, asph = R["maple"], R["asphalt"]

    # Contact shadow
    c.hline(3, 30, 31, asph[0])
    c.vline(30, 10, 31, asph[0])

    # Solid Class A Warm Oak Bakery Counter (x=1..29, y=7..30)
    c.rect(1, 7, 29, 30, wood[1])

    # Rear Stepped Oak Riser Tier (x=2..28, y=5..11) + Lower Countertop (y=12..19)
    c.rect(2, 5, 28, 10, cedar[4])
    c.hline(2, 28, 4, wood[2])
    c.hline(2, 28, 5, cedar[5])
    c.hline(2, 28, 11, wood[2])   # riser step front shadow

    # --- REAR TIER LEFT: Glass Cloche Dome over Golden Scones (x=3..14, y=2..10) ---
    # Wooden round charger plate
    c.hline(4, 13, 10, wood[3])
    c.hline(4, 13, 9, cedar[6])
    # 3 crumbly buttermilk-cranberry scones inside dome
    c.rect(5, 6, 8, 8, cream[4])
    c.set(6, 6, cream[6])
    c.set(7, 7, red[3])
    c.rect(9, 6, 12, 8, cedar[5])
    c.set(10, 6, cream[5])
    c.set(11, 7, red[3])
    # Clear Glass Cloche Bell Dome outline + knob + glint
    c.hline(7, 10, 2, glass[6])
    c.Rect_knob = c.hline(8, 9, 1, white[6])
    c.set(5, 3, glass[5]); c.set(6, 3, glass[6]); c.set(11, 3, glass[5]); c.set(12, 3, glass[4])
    c.vline(4, 4, 8, glass[5])
    c.vline(13, 4, 8, glass[4])
    c.set(6, 4, white[6])         # curved dome specular highlight
    c.set(5, 5, white[6])

    # --- REAR TIER RIGHT: Walnut Tray of 6 Caramelized Canelés (x=16..27, y=5..10) ---
    c.rect(16, 5, 27, 10, darkwood[2])
    c.frame(16, 5, 27, 10, darkwood[1])
    for cx in (17, 20, 24):
        for cy in (5, 8):
            # Fluted dark caramelized Bordeaux canelé cylinder (2x2)
            c.rect(cx, cy, cx + 1, cy + 1, darkwood[1])
            c.set(cx, cy, fwood[4])     # glossy amber crown
            c.set(cx + 1, cy, maple[2])

    # --- FRONT COUNTER DECK (y=12..19, deep Class A 3/4 oak tabletop) ---
    c.rect(2, 12, 28, 18, cedar[5])
    c.hline(2, 28, 18, cedar[6])        # bright 1px front bevel
    c.hline(1, 29, 19, wood[3])         # tabletop lip
    c.hline(2, 28, 20, wood[0])         # 1px eave overhang shadow

    # Front-Left Tray: Plump Golden Shell Madeleines on Parchment (x=3..13, y=12..17)
    c.rect(3, 12, 13, 17, wood[2])
    c.rect(4, 13, 12, 16, cream[6])     # crisp white parchment sheet
    for mx in (5, 8, 10):
        c.set(mx, 13, orange[4]); c.set(mx + 1, 13, orange[2])
        c.set(mx, 15, yellow[4]); c.set(mx + 1, 15, orange[3])

    # Front-Right Tray: Golden Almond Financier Bricks + Brass Tongs (x=15..27, y=12..17)
    c.rect(15, 12, 24, 17, wood[2])
    for fx in (16, 20):
        c.rect(fx, 13, fx + 2, 14, fwood[4])
        c.set(fx + 1, 13, cream[6])     # toasted almond sliver
        c.rect(fx, 15, fx + 2, 16, fwood[3])
        c.set(fx + 1, 15, cream[6])
    # Brass tongs resting beside tray
    c.vline(26, 13, 17, yellow[4])
    c.vline(27, 14, 17, yellow[3])

    # Lower Warm-Oak Shaker Cabinet Doors (y=21..30)
    c.vline(1, 5, 30, wood[0])
    c.vline(29, 5, 30, wood[0])
    c.rect(2, 21, 28, 29, cedar[3])
    c.frame(3, 22, 14, 28, wood[2])
    c.rect(4, 23, 13, 27, cedar[4])
    c.frame(16, 22, 27, 28, wood[2])
    c.rect(17, 23, 26, 27, cedar[4])
    c.set(13, 25, yellow[4])            # brass door knobs
    c.set(17, 25, yellow[4])
    c.hline(1, 29, 30, wood[0])

    c.save("mo2k-c05-display-caneles")


# ---------------------------------------------------------------------------
# 8. mo2k-c05-fridge-bottled-cf (2x3 = 32x48, Form-Class A)
#    Matte-black glass-door café beverage cooler filled with neat rows of
#    milk tea bottles, sparkling water, and oat milk
# ---------------------------------------------------------------------------
def draw_fridge_bottled_cf() -> None:
    c = Canvas(2, 3)  # 32x48
    kuro, steel, glass, coolw, white = R["kuro"], R["steel"], R["glass"], R["coolwhite"], R["white"]
    cream, kinari, cedar, foliage, midori = R["cream"], R["kinari"], R["cedar"], R["foliage"], R["midori"]
    green, yellow, blue, straw, pink = R["green"], R["yellow"], R["blue"], R["straw"], R["pink"]
    orange, red, teal, cha, asph = R["orange"], R["red"], R["teal"], R["cha"], R["asphalt"]

    # Contact shadow
    c.hline(4, 29, 47, asph[0])
    c.vline(29, 6, 47, asph[0])
    c.vline(30, 38, 46, asph[1])

    # Sleek vertical matte-black steel cooler cabinet (x=2..28, y=2..46)
    c.rect(2, 2, 28, 46, kuro[1])

    # Class A Top Plane (y=2..8, 7px deep matte steel roof)
    c.rect(3, 3, 27, 7, kuro[3])
    c.hline(3, 27, 3, kuro[4])
    c.rect(5, 4, 13, 6, kuro[2])  # top condenser panel seam
    c.hline(2, 28, 2, kuro[0])
    c.hline(2, 28, 8, kuro[5])    # crisp 1px front bevel
    c.vline(2, 2, 46, kuro[0])
    c.vline(28, 2, 46, kuro[0])

    # Illuminated Café Lightbox Header (y=9..12)
    c.rect(4, 9, 26, 11, cream[5])
    c.hline(5, 25, 10, cream[6])
    # Tiny pixel tea-leaf & bottle emblem centered on lightbox
    c.rect(13, 9, 14, 11, cha[3])
    c.set(16, 10, foliage[4]); c.set(17, 9, foliage[3])
    c.hline(3, 27, 12, kuro[0])

    # Hinged Glass Door Frame (y=13..39)
    c.frame(3, 13, 27, 39, kuro[2])
    c.rect(5, 14, 25, 38, glass[4])
    c.vline(5, 14, 38, glass[6])  # bright interior LED strip on left

    # --- SHELF 1 (y=14..19): Chubby Milk Tea Apothecary Bottles ---
    milkteas = [
        (6, cedar[5], kinari[4]),   # Royal Assam milk tea
        (11, kinari[4], cream[5]),  # Earl Grey milk tea
        (16, midori[5], foliage[5]),# Uji Matcha milk tea
        (21, pink[4], pink[5]),     # Strawberry milk
    ]
    for mx, b_dark, b_light in milkteas:
        c.hline(mx + 1, mx + 2, 14, kuro[0])  # black bottle cap
        c.rect(mx, 15, mx + 3, 18, b_light)
        c.vline(mx + 3, 15, 18, b_dark)
        c.rect(mx + 1, 16, mx + 2, 17, white[6])  # square boutique label
    c.hline(5, 25, 19, steel[4])

    # --- SHELF 2 (y=20..25): Sparkling Mineral Water & Craft Lemon Ades ---
    sparklers = [
        (6, green[3], green[5], white[6]),   # Perrier-style emerald bottle
        (11, green[2], green[4], yellow[5]), # Lime sparkling glass
        (16, glass[3], glass[6], blue[4]),   # Mineral sparkling
        (21, yellow[4], yellow[5], white[6]),# Yuzu lemon fizz
    ]
    for sx, s_dark, s_light, lbl in sparklers:
        c.set(sx + 1, 20, steel[5])
        c.rect(sx, 21, sx + 3, 24, s_light)
        c.vline(sx + 3, 21, 24, s_dark)
        c.hline(sx + 1, sx + 2, 23, lbl)
    c.hline(5, 25, 25, steel[4])

    # --- SHELF 3 (y=26..32): Barista Oat Milk Cartons ---
    cartons = [
        (6, coolw[4], blue[4]),    # Original Barista Oat
        (11, cream[4], straw[3]),  # Deluxe Oat Barista
        (16, kinari[3], cha[3]),   # Cacao Oat Milk
        (21, coolw[5], teal[4]),   # Almond / Soy Barista
    ]
    for ox, c_body, band_c in cartons:
        c.set(ox + 1, 26, white[6])          # screw spout cap
        c.hline(ox, ox + 3, 27, white[5])    # carton gable top
        c.rect(ox, 28, ox + 3, 31, c_body)
        c.hline(ox, ox + 3, 29, band_c)      # bold Oatly graphic band
    c.hline(5, 25, 32, steel[4])

    # --- SHELF 4 (y=33..38): Nitro Cold Brew & Craft Soda Cans ---
    for cx, can_c, stripe_c in (
        (6, kuro[1], yellow[4]),
        (10, kuro[2], cream[5]),
        (14, orange[4], white[6]),
        (18, red[3], cream[6]),
        (22, teal[3], white[6]),
    ):
        c.hline(cx, cx + 2, 34, steel[5])
        c.rect(cx, 35, cx + 2, 37, can_c)
        c.hline(cx, cx + 2, 36, stripe_c)
    c.hline(5, 25, 38, steel[3])

    # Diagonal glass door reflection + vertical brushed-steel handle (x=26)
    c.diag(14, 15, 5, white[6])
    c.diag(20, 27, 4, white[6])
    c.vline(26, 21, 31, steel[5])
    c.set(26, 21, white[6])
    c.set(3, 16, steel[3])  # door hinges on left
    c.set(3, 36, steel[3])

    # Bottom Louvered Compressor Kickplate (y=40..46)
    c.rect(3, 40, 27, 45, kuro[1])
    for ly in (41, 43, 45):
        c.hline(5, 22, ly, kuro[3])
    c.set(24, 42, green[4])  # power indicator LED
    c.hline(2, 28, 46, kuro[0])

    c.save("mo2k-c05-fridge-bottled-cf")


# ---------------------------------------------------------------------------
# 9. mo2k-c05-showcase-bingsu (2x2 = 32x32, Form-Class B)
#    Compact café shaved-ice bingsu machine beside chilled bowls of red bean,
#    mango cubes, condensed milk, and mochi
# ---------------------------------------------------------------------------
def draw_showcase_bingsu() -> None:
    c = Canvas(2, 2)  # 32x32
    coolw, steel, glass, white, blue = R["coolwhite"], R["steel"], R["glass"], R["white"], R["blue"]
    yellow, orange, red, maple, cream = R["yellow"], R["orange"], R["red"], R["maple"], R["cream"]
    wood, cedar, straw, teal, foliage, asph = (
        R["wood"], R["cedar"], R["straw"], R["teal"], R["foliage"], R["asphalt"]
    )

    # Contact shadow
    c.hline(3, 30, 31, asph[0])
    c.vline(30, 14, 31, asph[0])

    # Class A Lower Prep Counter Base (x=1..29, y=12..30)
    c.rect(1, 12, 29, 30, steel[1])
    # Deep 3/4 stainless & white countertop (y=12..18, 7px deep)
    c.rect(2, 12, 28, 18, coolw[5])
    c.hline(2, 28, 12, steel[4])
    c.hline(2, 28, 18, white[6])    # 1px crisp front edge
    c.hline(1, 29, 19, steel[3])    # counter lip
    c.hline(2, 28, 20, steel[1])    # overhang shadow

    # --- LEFT (x=3..12, y=2..17): Compact Korean Snow-Bingsu Shaved-Ice Machine ---
    # Machine top cap (4px 3/4 lid, y=2..5)
    c.rect(3, 2, 12, 11, steel[2])
    c.rect(4, 2, 11, 4, blue[4])
    c.hline(4, 11, 2, blue[5])
    c.hline(3, 12, 5, white[6])     # crisp machine head lip
    # Upper snow-drum housing (y=6..10)
    c.rect(4, 6, 11, 10, coolw[5])
    c.vline(4, 6, 10, white[6])
    c.rect(5, 7, 8, 9, glass[4])    # chilled blue coolant roller window
    c.set(6, 7, glass[6])
    c.set(10, 7, teal[5])           # green start button
    c.set(10, 9, red[4])            # stop button
    # Support column at back + machine base tray (y=11..16)
    c.rect(4, 11, 6, 16, coolw[3])
    c.hline(4, 11, 17, steel[3])
    # Fluffy white shaved milk-snow mountain falling into golden Korean brass bowl (유기그릇)!
    c.hline(7, 9, 11, white[6])
    c.hline(6, 10, 12, white[6])
    c.hline(5, 11, 13, white[6])
    c.set(8, 12, cream[6])
    # Golden brass bingsu bowl (x=5..11, y=14..16) + tiny brass spoon handle
    c.rect(5, 14, 11, 15, yellow[4])
    c.hline(6, 10, 16, yellow[2])
    c.set(6, 14, yellow[5])
    c.set(11, 12, yellow[3])        # brass bingsu spoon handle sticking out!

    # --- RIGHT (x=14..28, y=8..17): Chilled Topping Bar (Class B slim acrylic sneeze guard) ---
    # Recessed chilled stainless ice well (x=14..24, y=11..17)
    c.rect(14, 11, 24, 17, steel[2])
    c.rect(15, 12, 23, 16, glass[6])  # crushed ice bed
    # 4 vibrant topping bowls (2x2 grid):
    # 1) Sweet Red Bean / 단팥 (top-left, x=15..18, y=11..13)
    c.rect(15, 11, 18, 13, maple[2])
    c.set(16, 11, maple[4])
    # 2) Golden Mango Cubes (top-right, x=20..23, y=11..13)
    c.rect(20, 11, 23, 13, orange[4])
    c.hline(20, 22, 11, yellow[5])
    # 3) Chewy Injeolmi & White Mochi (bottom-left, x=15..18, y=14..16)
    c.rect(15, 14, 18, 16, cream[6])
    c.set(16, 15, straw[4])
    c.set(17, 14, white[6])
    # 4) Strawberry Berry Compote (bottom-right, x=20..23, y=14..16)
    c.rect(20, 14, 23, 16, red[3])
    c.set(21, 14, red[4])
    c.set(22, 14, foliage[4])

    # Class B Slim Clear Acrylic Sneeze-Guard Canopy above toppings (y=8..10, 1-2px slim glass!)
    c.hline(14, 24, 8, glass[5])
    c.hline(15, 23, 9, white[6])      # slim glass highlight bar
    c.vline(14, 8, 12, glass[4])
    c.vline(24, 8, 12, glass[4])

    # White porcelain Condensed Milk (연유) mini pitcher on right (x=25..27, y=13..17)
    c.rect(25, 14, 27, 17, white[6])
    c.vline(27, 14, 17, coolw[4])
    c.hline(25, 26, 13, cream[5])     # spout filled with condensed milk

    # Lower Korean Café White & Oak Cabinet Front (y=21..30)
    c.vline(1, 12, 30, steel[1])
    c.vline(29, 12, 30, steel[0])
    c.rect(2, 21, 28, 29, coolw[3])
    # Oak trim band & twin framed shaker doors
    c.hline(2, 28, 21, cedar[4])
    c.frame(3, 23, 14, 28, coolw[2])
    c.rect(4, 24, 13, 27, coolw[5])
    c.frame(16, 23, 27, 28, coolw[2])
    c.rect(17, 24, 26, 27, coolw[5])
    c.vline(15, 22, 29, steel[2])
    c.set(12, 25, steel[2])
    c.set(18, 25, steel[2])
    c.hline(1, 29, 30, steel[1])

    c.save("mo2k-c05-showcase-bingsu")


# ---------------------------------------------------------------------------
# 10. mo2k-c05-display-giftbox (2x3 = 32x48, Form-Class A)
#     Boutique cream-and-gold bakery shelving displaying ribbon-tied pastel
#     cookie tins, drip-bag boxes, and tumblers
# ---------------------------------------------------------------------------
def draw_display_giftbox() -> None:
    c = Canvas(2, 3)  # 32x48
    cream, kinari, yellow, white, coolw = R["cream"], R["kinari"], R["yellow"], R["white"], R["coolwhite"]
    pink, teal, blue, red, navy = R["pink"], R["teal"], R["blue"], R["red"], R["navy"]
    brick, green, midori, cedar, steel, cha, asph = (
        R["brick"], R["green"], R["midori"], R["cedar"], R["steel"], R["cha"], R["asphalt"]
    )

    # Contact shadow
    c.hline(4, 29, 47, asph[0])
    c.vline(29, 6, 47, asph[0])
    c.vline(30, 38, 46, asph[1])

    # Boutique Ivory-Cream & Antique-Gold Vertical Hutch (x=2..28, y=2..46)
    c.rect(2, 2, 28, 46, kinari[0])

    # Class A Top Cornice Plane (y=2..8, 7px deep 3/4 rectangular top!)
    c.rect(3, 3, 27, 7, cream[5])
    c.hline(3, 27, 3, yellow[3])
    c.hline(4, 26, 4, cream[6])
    c.hline(2, 28, 2, cha[1])
    c.hline(2, 28, 8, yellow[4])   # crisp 1px brass-trimmed front cornice edge
    c.hline(4, 20, 8, yellow[5])
    c.hline(3, 27, 9, cream[3])    # cornice frieze & eave step

    # Vertical Cream Pilasters on Left & Right + Warm Recessed Alcove (y=10..36)
    c.rect(3, 10, 4, 45, cream[5])
    c.rect(26, 10, 27, 45, cream[4])
    c.rect(5, 10, 25, 36, kinari[1])  # deep warm rose-taupe boutique backwall
    c.hline(5, 25, 10, yellow[5])     # soft warm shelf downlight

    # --- SHELF 1 (y=11..17): Ribbon-Tied Pastel Cookie Tins ---
    # 1) Blush-Pink Round Cookie Tin with Crimson & White Satin Bow (x=6..10, y=12..17)
    c.rect(6, 13, 10, 17, pink[4])
    c.hline(6, 10, 12, pink[5])
    c.vline(8, 12, 17, red[3])        # vertical ribbon
    c.hline(6, 10, 15, red[3])        # horizontal ribbon
    c.set(7, 12, white[6]); c.set(9, 12, white[6]); c.set(8, 12, red[4])  # bow!

    # 2) Mint-Teal Square Sablé Tin with Gold Ribbon Bow (x=12..17, y=12..17)
    c.rect(12, 12, 17, 17, teal[4])
    c.hline(12, 17, 12, teal[5])
    c.vline(14, 12, 17, yellow[4])
    c.hline(12, 17, 14, yellow[4])
    c.set(13, 11, yellow[5]); c.set(15, 11, yellow[5])  # gold bow ears!

    # 3) Stacked Butter-Yellow & Lavender Petite Cookie Tins (x=19..24, y=11..17)
    c.rect(19, 15, 24, 17, yellow[4])
    c.hline(19, 24, 14, yellow[5])
    c.rect(20, 12, 23, 13, blue[4])
    c.hline(20, 23, 11, blue[5])
    c.set(21, 11, white[6]); c.set(22, 11, pink[5])

    c.hline(5, 25, 18, cream[6])      # shelf 1 deck
    c.hline(5, 25, 19, yellow[3])     # brass shelf edge

    # --- SHELF 2 (y=20..26): Specialty Drip-Bag Coffee Gift Boxes ---
    # 1) Royal Navy & Gold Foil Box (x=6..11, y=20..26)
    c.rect(6, 20, 11, 26, navy[2])
    c.vline(6, 20, 26, navy[3])
    c.rect(7, 22, 10, 24, yellow[4])  # gold foil crest label
    c.set(8, 23, cream[6])

    # 2) Terracotta-Rose Signature Drip Box (x=13..18, y=21..26)
    c.rect(13, 21, 18, 26, brick[5])
    c.rect(14, 22, 17, 24, cream[6])
    c.hline(13, 18, 25, yellow[4])

    # 3) Ivory Kraft Gift Box with Forest-Green Ribbon (x=20..24, y=20..26)
    c.rect(20, 20, 24, 26, cream[5])
    c.vline(22, 20, 26, green[3])
    c.hline(20, 24, 23, green[3])
    c.set(21, 20, green[4]); c.set(23, 20, green[4])

    c.hline(5, 25, 27, cream[6])      # shelf 2 deck
    c.hline(5, 25, 28, yellow[3])     # brass shelf edge

    # --- SHELF 3 (y=29..35): Pastel Café Tumblers & Boutique Gift Bag ---
    # 3 Insulated Café Tumblers (pink, sage-matcha, cream-white)
    for tx, body_c, lid_c in (
        (6, pink[5], cedar[4]),
        (10, midori[5], steel[5]),
        (14, coolw[5], cedar[4]),
    ):
        c.hline(tx, tx + 2, 30, lid_c)
        c.rect(tx, 31, tx + 2, 35, body_c)
        c.vline(tx, 31, 35, white[6])

    # Boutique Cream Gift Shopping Bag with Gold Cord Handles & Pink Tissue (x=18..24, y=29..35)
    c.set(20, 29, yellow[3]); c.set(22, 29, yellow[3])  # cord handles
    c.hline(19, 23, 30, pink[4])                        # tissue paper peek
    c.rect(18, 31, 24, 35, cream[6])
    c.vline(24, 31, 35, cream[3])
    c.set(21, 33, yellow[4])                            # gold foil shop seal

    c.hline(5, 25, 36, cream[6])
    c.hline(3, 27, 37, yellow[3])

    # Lower Closed Ivory Shaker Drawers (y=38..46)
    c.rect(3, 38, 27, 45, cream[4])
    c.frame(4, 39, 14, 44, kinari[2])
    c.rect(5, 40, 13, 43, cream[5])
    c.set(9, 41, yellow[4])           # brass drawer pull
    c.frame(16, 39, 26, 44, kinari[2])
    c.rect(17, 40, 25, 43, cream[5])
    c.set(21, 41, yellow[4])          # brass drawer pull
    c.hline(2, 28, 46, cha[1])

    c.save("mo2k-c05-display-giftbox")


def render_preview_4x() -> Path:
    """Render a crisp 4x visual QA contact sheet at c05_b02/preview_4x.png."""
    items = [
        "mo2k-c05-showcase-cake-lg",
        "mo2k-c05-showcase-macaron",
        "mo2k-c05-showcase-gelato",
        "mo2k-c05-showcase-sandwich",
        "mo2k-c05-showcase-donut",
        "mo2k-c05-showcase-tart",
        "mo2k-c05-display-caneles",
        "mo2k-c05-fridge-bottled-cf",
        "mo2k-c05-showcase-bingsu",
        "mo2k-c05-display-giftbox",
    ]
    scale = 4
    cols = 5
    cell_w = 56 * scale
    cell_h = 56 * scale
    pad = 16
    sheet = Image.new(
        "RGBA",
        (cols * cell_w + pad * 2, 2 * cell_h + pad * 2),
        (46, 44, 58, 255),
    )
    for idx, name in enumerate(items):
        im = Image.open(OUT_DIR / f"{name}.png").convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w + (cell_w - up.width) // 2
        cy = pad + row * cell_h + (cell_h - up.height) // 2
        sheet.alpha_composite(up, (cx, cy))
    out_sheet = Path(__file__).resolve().parent / "preview_4x.png"
    sheet.save(out_sheet)
    return out_sheet


def main() -> None:
    draw_showcase_cake_lg()
    draw_showcase_macaron()
    draw_showcase_gelato()
    draw_showcase_sandwich()
    draw_showcase_donut()
    draw_showcase_tart()
    draw_display_caneles()
    draw_fridge_bottled_cf()
    draw_showcase_bingsu()
    draw_display_giftbox()
    sheet = render_preview_4x()
    print(f"Generated 10 sprites in {OUT_DIR} and {sheet}")


if __name__ == "__main__":
    main()
