#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c02_b09
(분리수거·주방 폐기물·저장 10종)
Locked palette: harness/object-gen-v2/palettes/fable-city.json
Strict 3/4 orthographic projection (Form-Class A & C), binary alpha, 0 pure black.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c02-recycle-bin-3way (2x2 -> 32x32, Class A)
# Clean matte-white 3-compartment recycling station with color-coded lids
# (plastic=blue, paper=amber-yellow, can=emerald-green) and icons + foot pedals
# ---------------------------------------------------------------------------
def gen_recycle_bin_3way() -> Path:
    c = Canvas(2, 2)
    W, CW, ST, KU = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    BL, YL, GR, PV = R["blue"], R["yellow"], R["green"], R["pavement"]

    # Ground contact shadow shifted down-right (top-left warm light)
    c.hline(3, 30, 30, PV[1])
    c.hline(4, 30, 31, PV[0])
    c.p(30, 29, PV[1])

    # Main station outer silhouette (x=1..29, y=4..29) — strict vertical sides!
    c.rect(2, 5, 28, 28, W[5])
    # Top outline & vertical side outlines (material-colored cool slate outline)
    c.hline(2, 28, 4, CW[0])
    c.vline(1, 5, 28, CW[0])
    c.vline(29, 5, 28, CW[0])
    c.hline(2, 28, 29, KU[1])

    # Rear hinge collar strip (y=5) across top plane
    c.hline(2, 28, 5, CW[3])
    for hx in (5, 7, 14, 16, 23, 25):
        c.p(hx, 5, ST[2])

    # Compartment X ranges:
    # Left (Plastic - Blue): x=2..9 (8px)
    # Divider 1: x=10
    # Center (Paper - Yellow): x=11..19 (9px)
    # Divider 2: x=20
    # Right (Can/Glass - Green): x=21..28 (8px)

    # Top plane: y=5..11 (7px deep 3/4 rectangular top plane!)
    # Dividers on top plane
    c.vline(10, 5, 11, CW[2])
    c.vline(20, 5, 11, CW[2])

    # Left lid: Blue (Plastic)
    c.rect(2, 6, 9, 10, BL[4])
    c.hline(2, 8, 6, BL[5])      # top-left warm sheen
    c.vline(2, 6, 9, BL[5])
    c.vline(9, 7, 10, BL[3])     # right lid bevel
    c.hline(4, 7, 9, BL[2])      # push-latch finger recess
    c.hline(4, 7, 8, BL[3])
    c.hline(2, 9, 11, BL[5])     # 1px crisp front lid edge

    # Center lid: Yellow/Amber (Paper)
    c.rect(11, 6, 19, 10, YL[4])
    c.hline(11, 17, 6, YL[5])
    c.vline(11, 6, 9, YL[5])
    c.vline(19, 7, 10, YL[3])
    c.hline(13, 17, 9, YL[2])    # push-latch finger recess
    c.hline(13, 17, 8, YL[3])
    c.hline(11, 19, 11, YL[5])   # 1px crisp front lid edge

    # Right lid: Emerald Green (Can)
    c.rect(21, 6, 28, 10, GR[4])
    c.hline(21, 26, 6, GR[5])
    c.vline(21, 6, 9, GR[5])
    c.vline(28, 7, 10, GR[3])
    c.hline(23, 26, 9, GR[2])    # push-latch finger recess
    c.hline(23, 26, 8, GR[3])
    c.hline(21, 28, 11, GR[5])   # 1px crisp front lid edge

    # 1px lid overhang eave shadow across y=12
    c.hline(2, 28, 12, CW[1])
    c.p(10, 12, CW[0])
    c.p(20, 12, CW[0])

    # Front vertical compartment faces (y=13..28)
    for x0, x1 in ((2, 9), (11, 19), (21, 28)):
        # Subtle left-lit matte white shading per bin door
        c.rect(x0, 13, x1, 28, W[5])
        c.vline(x0, 13, 28, W[6])         # left door highlight
        c.vline(x1, 13, 28, CW[4])        # right door soft shade
        c.hline(x0, x1, 25, CW[3])        # lower plinth seam

    # Vertical compartment seam lines
    c.vline(10, 13, 28, CW[1])
    c.vline(20, 13, 28, CW[1])

    # Color-coded icons on front doors (y=15..21)
    # 1) Left bin icon: PET bottle silhouette + blue header dot
    c.hline(4, 7, 14, BL[4])
    c.rect(5, 16, 6, 16, BL[3])   # cap
    c.rect(4, 17, 7, 21, BL[4])   # bottle body
    c.p(5, 18, W[6])              # label highlight
    c.p(6, 18, BL[5])
    c.vline(7, 17, 21, BL[2])

    # 2) Center bin icon: Folded paper / carton symbol
    c.hline(13, 17, 14, YL[4])
    c.rect(13, 16, 17, 21, YL[4])
    c.p(17, 16, W[5])             # dog-ear corner
    c.p(16, 17, YL[5])
    c.hline(14, 16, 18, YL[2])    # printed text lines
    c.hline(14, 16, 20, YL[2])

    # 3) Right bin icon: Aluminum beverage can with pull tab
    c.hline(23, 26, 14, GR[4])
    c.hline(23, 26, 16, ST[5])    # silver can top rim
    c.rect(23, 17, 26, 20, GR[4])
    c.vline(23, 17, 20, GR[5])
    c.vline(26, 17, 20, GR[2])
    c.hline(23, 26, 21, ST[4])    # silver bottom rim

    # Recessed foot pedal alcoves & color/chrome step pedals (y=26..28)
    for px0, px1, pcol in ((4, 7, BL[3]), (13, 17, YL[3]), (23, 26, GR[3])):
        c.rect(px0, 26, px1, 28, KU[1])
        c.hline(px0, px1, 27, ST[5])
        c.hline(px0, px1, 28, pcol)

    return c.save("mo2k-c02-recycle-bin-3way")


# ---------------------------------------------------------------------------
# 2. mo2k-c02-food-waste-proc (1x2 -> 16x32, Class A)
# Sleek compact cream-and-silver kitchen food waste dehydrator with top lid
# ---------------------------------------------------------------------------
def gen_food_waste_proc() -> Path:
    c = Canvas(1, 2)
    CR, ST, KU, TL, GR, PV = R["cream"], R["steel"], R["kuro"], R["teal"], R["green"], R["pavement"]

    # Ground contact shadow
    c.hline(3, 14, 30, PV[1])
    c.hline(4, 13, 31, PV[0])

    # Strict vertical box silhouette: x=2..13 (12px wide), y=6..29
    c.hline(3, 12, 5, CR[0])
    c.vline(2, 6, 28, CR[0])
    c.vline(13, 6, 28, CR[0])
    c.hline(3, 12, 29, KU[1])

    # Class A 7px deep 3/4 top lid (y=6..12)
    c.rect(3, 6, 12, 11, CR[5])
    c.hline(3, 11, 6, CR[6])      # top-left rim light
    c.vline(3, 6, 11, CR[6])
    c.vline(12, 7, 11, CR[3])

    # Inner brushed-silver airtight dehydrator lid disc + twist lock bar (y=7..10, x=4..11)
    c.rect(5, 7, 10, 10, ST[5])
    c.vline(4, 8, 9, ST[5])
    c.vline(11, 8, 9, ST[3])
    c.hline(5, 9, 7, ST[6])       # metallic sheen
    # Twist-lock central handle bar on top lid
    c.hline(6, 9, 8, ST[3])
    c.hline(6, 9, 9, ST[6])

    # Crisp 1px front lid edge (y=12) + 1px eave shadow seam (y=13)
    c.hline(3, 12, 12, CR[6])
    c.p(12, 12, CR[4])
    c.hline(3, 12, 13, CR[1])

    # Brushed-silver upper smart control band (y=14..16)
    c.rect(3, 14, 12, 16, ST[4])
    c.vline(3, 14, 16, ST[6])
    c.vline(12, 14, 16, ST[2])
    # Dark OLED status window with glowing eco-dry LEDs
    c.rect(5, 14, 10, 15, KU[1])
    c.p(6, 15, TL[5])             # drying cyan LED
    c.p(8, 15, GR[5])             # eco-ready green LED
    c.p(9, 15, CR[6])
    c.hline(3, 12, 16, ST[2])

    # Warm cream vertical body front face (y=17..28)
    for y in range(17, 29):
        c.p(3, y, CR[6])
        c.p(4, y, CR[5])
        c.hline(5, 9, y, CR[4])
        c.p(10, y, CR[3])
        c.hline(11, 12, y, CR[2])

    # Subtle recessed bucket seam & silver brand emblem
    c.hline(6, 9, 19, ST[5])
    c.box_outline(4, 21, 11, 27, CR[2])
    c.hline(6, 9, 21, CR[1])      # finger pull pocket for inner bucket
    c.hline(6, 9, 22, CR[5])

    # Rubber feet
    c.p(3, 29, KU[0])
    c.p(12, 29, KU[0])

    return c.save("mo2k-c02-food-waste-proc")


# ---------------------------------------------------------------------------
# 3. mo2k-c02-trash-pedal-tall (1x2 -> 16x32, Class A)
# Tall matte-black step-on kitchen trash can with stainless foot pedal & crisp lid
# ---------------------------------------------------------------------------
def gen_trash_pedal_tall() -> Path:
    c = Canvas(1, 2)
    KU, ST, CW, PV = R["kuro"], R["steel"], R["coolwhite"], R["pavement"]

    # Ground contact shadow
    c.hline(3, 14, 30, PV[1])
    c.hline(4, 13, 31, PV[0])

    # Strict vertical matte-black silhouette: x=2..13, y=4..29
    c.hline(3, 12, 3, KU[0])
    c.vline(2, 4, 28, KU[0])
    c.vline(13, 4, 28, KU[0])
    c.hline(3, 12, 29, KU[0])

    # Rear damper hinge block (y=4)
    c.hline(5, 10, 4, ST[3])
    c.p(3, 4, KU[3])
    c.p(4, 4, KU[4])
    c.p(11, 4, KU[2])
    c.p(12, 4, KU[1])

    # Class A 6px deep matte-black + stainless-rim 3/4 top lid (y=5..10)
    c.rect(3, 5, 12, 9, KU[3])
    c.hline(3, 10, 5, KU[4])      # warm top-left matte sheen
    c.vline(3, 5, 9, KU[4])
    c.hline(4, 8, 6, KU[4])
    c.vline(12, 6, 9, KU[2])
    c.hline(5, 12, 9, KU[2])
    # Brushed stainless steel front lid trim edge (y=10)
    c.hline(3, 5, 10, ST[6])
    c.hline(6, 10, 10, ST[5])
    c.hline(11, 12, 10, ST[3])

    # 1px lid overhang eave shadow (y=11) + neat stainless bag-retainer collar (y=12)
    c.hline(3, 12, 11, KU[0])
    c.hline(3, 5, 12, ST[4])
    c.hline(6, 10, 12, ST[3])
    c.hline(11, 12, 12, ST[2])

    # Tall matte-black vertical front body (y=13..28) with cylindrical-corner specular sheen
    for y in range(13, 29):
        c.p(3, y, KU[2])
        c.p(4, y, KU[4])          # crisp vertical matte-black highlight column
        c.p(5, y, KU[3])
        c.hline(6, 9, y, KU[2])
        c.hline(10, 12, y, KU[1])

    # Tiny brushed-steel badge plate on upper front
    c.hline(7, 8, 15, ST[5])

    # Recessed foot-pedal pocket + gleaming stainless step pedal (y=26..29)
    c.rect(5, 26, 10, 29, KU[0])
    c.hline(5, 10, 27, ST[6])     # pedal top tread catch-light
    c.hline(5, 10, 28, ST[4])     # pedal front bevel
    c.p(6, 27, KU[2])             # non-slip rubber tread dots
    c.p(8, 27, KU[2])
    c.p(9, 27, KU[2])
    c.hline(5, 10, 29, KU[1])

    return c.save("mo2k-c02-trash-pedal-tall")


# ---------------------------------------------------------------------------
# 4. mo2k-c02-rice-bin-dispenser (1x1 -> 16x16, Class A)
# Compact cream countertop rice storage dispenser with clear grain window & cup
# ---------------------------------------------------------------------------
def gen_rice_bin_dispenser() -> Path:
    c = Canvas(1, 1)
    CR, CD, GL, W, OR, KU, PV = (
        R["cream"],
        R["cedar"],
        R["glass"],
        R["white"],
        R["orange"],
        R["kuro"],
        R["pavement"],
    )

    # Ground contact shadow
    c.hline(3, 14, 15, PV[1])
    c.p(14, 14, PV[1])

    # Strict vertical box: x=2..13, y=1..14
    c.hline(3, 12, 1, CR[0])
    c.vline(2, 2, 13, CR[0])
    c.vline(13, 2, 13, CR[0])
    c.hline(3, 12, 14, CR[0])

    # Class A 4px+1px = 5px deep 3/4 top lid (y=2..5)
    c.rect(3, 2, 12, 4, CR[5])
    c.hline(3, 11, 2, CR[6])
    c.vline(3, 2, 4, CR[6])
    c.vline(12, 3, 4, CR[4])
    # Warm cedar wood recessed top lid handle bar
    c.hline(6, 9, 3, CD[4])
    c.hline(6, 8, 3, CD[5])
    c.p(9, 3, CD[2])
    # Crisp 1px front lid lip (y=5) + 1px eave shadow (y=6)
    c.hline(3, 11, 5, CR[6])
    c.p(12, 5, CR[4])
    c.hline(3, 12, 6, CR[1])

    # Front vertical body (y=7..13)
    for y in range(7, 14):
        c.p(3, y, CR[6])
        c.hline(4, 10, y, CR[5])
        c.p(11, y, CR[4])
        c.p(12, y, CR[3])

    # Clear grain-level vertical window (x=4..8, y=7..11) showing white rice grains!
    c.box_outline(4, 7, 8, 11, CR[2])
    c.hline(5, 7, 7, GL[4])       # clear tinted glass headroom above rice
    c.p(5, 7, GL[6])              # glass glint
    # Rice grains inside window (y=8..10) with level tick mark
    c.p(5, 8, W[6])
    c.p(6, 8, CR[6])
    c.p(7, 8, W[5])
    c.p(5, 9, CR[6])
    c.p(6, 9, W[6])
    c.p(7, 9, CR[5])
    c.p(5, 10, W[6])
    c.p(6, 10, CR[5])
    c.p(7, 10, W[6])
    c.p(8, 9, GL[2])              # measurement scale tick

    # One-touch portion push button on right (x=10..11, y=8..9)
    c.rect(10, 8, 11, 9, OR[4])
    c.p(10, 8, OR[5])
    c.hline(10, 11, 10, CD[2])

    # Bottom dispenser drawer recess & clear measuring cup (x=4..11, y=12..13)
    c.rect(4, 12, 11, 13, CR[1])
    c.rect(6, 12, 9, 13, GL[6])   # clear measuring cup sitting in alcove
    c.hline(6, 8, 12, W[6])
    c.p(9, 13, GL[4])
    c.p(10, 12, GL[5])            # tiny cup handle

    return c.save("mo2k-c02-rice-bin-dispenser")


# ---------------------------------------------------------------------------
# 5. mo2k-c02-water-bottle-pack (2x1 -> 32x16, Class A)
# Shrink-wrapped 6-pack of clear blue 2L bottled water beside cardboard ramen box
# ---------------------------------------------------------------------------
def gen_water_bottle_pack() -> Path:
    c = Canvas(2, 1)
    GL, BL, PK, W, CD, WD, RD, YL, STW, PV = (
        R["glass"],
        R["blue"],
        R["pink"],
        R["white"],
        R["cedar"],
        R["wood"],
        R["red"],
        R["yellow"],
        R["straw"],
        R["pavement"],
    )

    # Ground shadow across both items
    c.hline(2, 30, 15, PV[1])
    c.p(30, 14, PV[1])

    # --- LEFT (x=1..14, y=2..14): 3x2 Shrink-wrapped 6-pack of 2L mineral water ---
    # Outer shrink-wrap outline (strict vertical sides x=1 and x=14)
    c.vline(1, 4, 13, GL[1])
    c.vline(14, 4, 13, GL[1])
    c.hline(2, 13, 14, GL[1])

    # 3 bottle columns: col0=(2..5), col1=(6..9), col2=(10..13)
    cols = [(2, 5), (6, 9), (10, 13)]
    # Back row of 3 bottles (y=2..4) -> forms back half of 5px 3/4 top!
    for bx0, bx1 in cols:
        c.hline(bx0, bx1, 2, GL[2])
        c.rect(bx0, 3, bx1, 4, GL[5])
        # Blue bottle cap centered on back bottle
        c.hline(bx0 + 1, bx0 + 2, 2, BL[4])
        c.p(bx0 + 1, 2, BL[5])

    # Front row of 3 bottles shoulders & caps (y=4..6) -> front half of 5px 3/4 top!
    for bx0, bx1 in cols:
        c.rect(bx0, 5, bx1, 6, GL[6])
        c.p(bx1, 6, GL[4])
        # Front bottle blue cap at y=4
        c.hline(bx0 + 1, bx0 + 2, 4, BL[3])
        c.p(bx0 + 1, 4, BL[5])

    # White plastic carry-tape strap across top middle (x=4..11, y=3)
    c.hline(4, 11, 3, W[6])

    # Front vertical bottle bodies wrapped in translucent film (y=7..13)
    for idx, (bx0, bx1) in enumerate(cols):
        for y in range(7, 14):
            c.p(bx0, y, GL[5])
            c.p(bx0 + 1, y, GL[6] if y % 2 == 0 else GL[5])  # ribbed PET bottle sheen
            c.p(bx0 + 2, y, GL[4])
            c.p(bx1, y, GL[2] if idx == 2 else GL[3])
        # Mineral water brand label band (y=9..11) — pink/blue Korean spring water vibe
        c.hline(bx0, bx1, 9, PK[4])
        c.hline(bx0, bx1 - 1, 10, W[6])
        c.p(bx1, 10, PK[3])
        c.hline(bx0, bx1, 11, BL[4])
    # Shrink-film specular diagonal glints
    c.p(2, 7, W[6])
    c.p(3, 8, W[6])
    c.p(8, 7, W[6])

    # --- RIGHT (x=16..29, y=3..14): Cardboard Korean Ramen Box (Class A 5px top) ---
    c.hline(17, 28, 3, WD[2])
    c.vline(16, 4, 13, WD[1])
    c.vline(29, 4, 13, WD[1])
    c.hline(17, 28, 14, WD[1])

    # 5px deep 3/4 cardboard top plane (y=4..7 + front crease y=7)
    c.rect(17, 4, 28, 7, CD[5])
    c.hline(17, 27, 4, CD[6])     # top-left lit cardboard edge
    c.vline(17, 4, 7, CD[6])
    c.vline(28, 5, 7, CD[4])
    # Packing tape strip running horizontally across center of box flaps (y=5..6)
    c.hline(17, 28, 5, STW[5])
    c.hline(22, 23, 4, WD[3])     # vertical flap seam under tape
    c.hline(22, 23, 7, WD[3])
    # Crisp 1px front cardboard edge (y=7) + 1px shadow line (y=8)
    c.hline(17, 27, 7, CD[6])
    c.hline(17, 28, 8, CD[2])

    # Front vertical cardboard face (y=9..13)
    c.rect(17, 9, 28, 13, CD[4])
    c.vline(17, 9, 13, CD[5])
    c.vline(28, 9, 13, CD[3])

    # Bold red spicy Korean ramen print graphic on front of carton!
    c.rect(18, 9, 25, 12, RD[3])
    c.hline(18, 24, 9, RD[4])
    # Mini white/gold ramen graphic & white Korean lettering blocks
    c.p(19, 10, W[6])
    c.p(20, 10, W[6])
    c.p(19, 11, YL[5])
    c.hline(22, 24, 10, YL[4])    # golden noodles
    c.hline(22, 24, 11, W[6])     # bowl rim
    # White shipping barcode sticker on bottom right
    c.rect(26, 11, 27, 12, W[6])
    c.p(27, 11, WD[1])

    return c.save("mo2k-c02-water-bottle-pack")


# ---------------------------------------------------------------------------
# 6. mo2k-c02-storage-bins-stack (2x2 -> 32x32, Class A)
# Three stacked translucent-and-beige lidded plastic storage totes neatly labeled
# ---------------------------------------------------------------------------
def gen_storage_bins_stack() -> Path:
    c = Canvas(2, 2)
    CR, CW, GL, W, ST, OR, AK, TL, KU, PV = (
        R["cream"],
        R["coolwhite"],
        R["glass"],
        R["white"],
        R["steel"],
        R["orange"],
        R["aka"],
        R["tile"],
        R["kuro"],
        R["pavement"],
    )

    # Ground contact shadow
    c.hline(4, 29, 30, PV[1])
    c.hline(5, 29, 31, PV[0])

    # Top Tote Class A 6px deep molded beige 3/4 lid (x=3..28, y=3..8)
    c.hline(4, 27, 2, CR[1])
    c.rect(3, 3, 28, 8, CR[5])
    c.vline(2, 3, 9, CR[1])
    c.vline(29, 3, 9, CR[1])
    c.hline(3, 27, 3, CR[6])      # top-left bright rim
    c.vline(3, 3, 8, CR[6])
    c.vline(28, 4, 8, CR[3])
    # Molded recessed stacking tray inside top lid (x=5..26, y=4..7)
    c.box_outline(5, 4, 26, 7, CR[3])
    c.hline(6, 25, 4, CR[2])      # inner north drop shadow of recess
    c.rect(6, 5, 25, 6, CR[4])
    c.hline(6, 25, 7, CR[6])      # inner south catch-light of recess
    # Crisp 1px front lid lip (y=8..9)
    c.hline(3, 27, 8, CR[6])
    c.hline(3, 28, 9, CR[4])

    # Helper to draw each of the 3 stacked translucent polypropylene tote bodies
    # Strict vertical box walls x=3..28 (no taper/trapezoid!)
    tiers = [
        # (y_top_body, y_bot_body, hint_left, hint_right, tag_dot)
        (10, 15, AK[6], CR[4], OR[4]),   # Top tote: sauces / dry noodles
        (18, 22, TL[6], CW[3], TL[3]),   # Mid tote: bottled stock / cleaning refills
        (25, 29, CR[4], AK[6], R["green"][3]),  # Bot tote: grains / canned stock
    ]

    # Intermediate beige snap-lids between stacked totes:
    # Mid lid at y=16..17, Bot lid at y=23..24 (protruding 1px rim x=2..29)
    for ly in (16, 23):
        c.vline(2, ly, ly + 1, CR[1])
        c.vline(29, ly, ly + 1, CR[1])
        c.hline(3, 28, ly, CR[6])
        c.hline(3, 28, ly + 1, CR[4])
        c.p(28, ly, CR[4])
        c.p(28, ly + 1, CR[3])

    # Side buckle latches on all 3 lids (y=8..10, y=16..18, y=23..25)
    for ly in (8, 16, 23):
        # Left latch clip (x=2..4)
        c.rect(2, ly, 4, ly + 2, CR[2])
        c.p(3, ly + 1, CR[5])
        # Right latch clip (x=27..29)
        c.rect(27, ly, 29, ly + 2, CR[1])
        c.p(28, ly + 1, CR[3])

    for y0, y1, hcol1, hcol2, dot_col in tiers:
        # Vertical outer tote outlines
        c.vline(3, y0, y1, CW[1])
        c.vline(28, y0, y1, CW[0])
        # Frosted translucent plastic body
        c.rect(4, y0, 27, y1, CW[4])
        c.vline(4, y0, y1, W[6])          # frosted plastic specular left edge
        c.vline(5, y0, y1, CW[5])
        c.vline(26, y0, y1, CW[3])
        c.vline(27, y0, y1, CW[2])

        # Soft silhouettes of stored pantry items visible through frosted wall!
        c.rect(6, y0 + 1, 10, y1 - 1, hcol1)
        c.rect(21, y0 + 1, 25, y1 - 1, hcol2)
        # Re-apply frosted horizontal plastic rib lines over silhouettes
        c.hline(4, 27, y0, CW[2])         # 1px under-lid eave shadow!

        # Crisp white pantry index label sticker in center (x=12..19)
        ly0 = y0 + 1
        ly1 = min(y1 - 1, y0 + 3)
        c.rect(12, ly0, 19, ly1, W[6])
        c.p(13, ly0 + 1, dot_col)         # color-coded category dot
        c.hline(15, 18, ly0 + 1, ST[3])   # neat handwritten/printed text line

    # Bottom tote base line & mini low-profile rollers
    c.hline(3, 28, 29, CW[1])
    c.rect(5, 29, 6, 30, KU[1])
    c.rect(25, 29, 26, 30, KU[1])

    return c.save("mo2k-c02-storage-bins-stack")


# ---------------------------------------------------------------------------
# 7. mo2k-c02-wire-shelf-pantry (2x3 -> 32x48, Class C)
# Open chrome steel wire utility rack holding pots, paper towels, canned goods,
# glass jars, and bottled water — true open Class C frame with rear/front posts!
# ---------------------------------------------------------------------------
def gen_wire_shelf_pantry() -> Path:
    c = Canvas(2, 3)
    ST, KU, W, CW, BL, RD, YL, GR, GL, CD, WD, OR, FO, PV = (
        R["steel"],
        R["kuro"],
        R["white"],
        R["coolwhite"],
        R["blue"],
        R["red"],
        R["yellow"],
        R["green"],
        R["glass"],
        R["cedar"],
        R["wood"],
        R["orange"],
        R["foliage"],
        R["pavement"],
    )

    # Ground shadow bars under back & front feet + soft rack cast shadow
    c.hline(3, 29, 43, PV[2])
    c.hline(3, 29, 46, PV[1])
    c.hline(4, 29, 47, PV[0])

    # --- 1) Rear chrome posts (inset visually by y-depth offset: y=2..43) ---
    # Placed at x=4..5 and x=26..27 in darker shaded steel so open depth reads instantly!
    for rx in (4, 26):
        c.vline(rx, 2, 43, ST[1])
        c.vline(rx + 1, 2, 43, ST[3])
        c.hline(rx, rx + 1, 43, KU[1])    # rear rubber leveling feet

    # Shelf Y decks (4 chrome wire shelves):
    # Each wire shelf has 4px 3/4 wire deck (y_back..y_front-1) + 2px front chrome wire truss!
    shelf_ys = [7, 18, 29, 40]

    # Draw rear horizontal shelf wire rails & side wire ribs first
    for sy in shelf_ys:
        c.hline(3, 28, sy - 3, ST[2])     # back wire rail (3px higher = 3/4 shelf depth)
        c.rect(3, sy - 2, 28, sy - 1, ST[4])  # wire grid deck plane
        # Open wire slots (every 3px dark steel wire line so deck reads as chrome wire!)
        for wx in range(4, 28, 2):
            c.p(wx, sy - 2, ST[5])

    # --- 2) Stocked Pantry Goods on Each Open Shelf! ---

    # [SHELF 4 — TOP (deck y=4..7): Enameled Stockpot + Jumbo 4-Roll Paper Towel Pack]
    # Left (x=6..14, y=1..6): Orange-red enameled Dutch oven / stockpot with elliptical lid
    c.hline(8, 12, 1, OR[2])
    c.hline(7, 13, 2, OR[5])              # elliptical lid top
    c.hline(7, 13, 3, OR[4])
    c.hline(9, 11, 1, ST[6])              # chrome lid knob
    c.rect(7, 4, 13, 6, RD[3])            # pot cylinder body
    c.vline(7, 4, 6, OR[4])               # left pot highlight
    c.vline(13, 4, 6, RD[1])              # right pot shadow
    c.vline(6, 3, 6, RD[1])
    c.vline(14, 3, 6, RD[1])
    c.p(5, 4, KU[1])                      # left loop handle
    c.p(15, 4, KU[1])                     # right loop handle

    # Right (x=17..26, y=0..6): Shrink-wrapped jumbo paper towel rolls (2x2 pack)
    c.box_outline(17, 1, 26, 6, CW[1])
    c.rect(18, 1, 25, 6, W[5])
    # Two visible front paper towel roll tops (elliptical cores!)
    c.hline(18, 21, 1, W[6])
    c.hline(22, 25, 1, W[6])
    c.p(19, 2, CW[2])                     # left cardboard roll core
    c.p(24, 2, CW[2])                     # right cardboard roll core
    c.vline(21, 2, 6, CW[3])              # seam between rolls
    # Blue printed wrapper band across lower half of paper towels
    c.rect(18, 4, 25, 5, BL[4])
    c.hline(19, 21, 4, W[6])
    c.p(23, 5, BL[5])

    # [SHELF 3 — UPPER-MID (deck y=15..18): Canned Goods Collection]
    # Stack of tomato cans (x=6..9, y=11..17)
    for cy in (11, 14):
        c.hline(6, 9, cy, ST[5])          # tin can top rim
        c.rect(6, cy + 1, 9, cy + 2, RD[3])
        c.p(6, cy + 1, RD[4])
        c.p(7, cy + 1, W[6])              # white label spot
        c.vline(9, cy + 1, cy + 2, RD[1])
    # Sweet corn yellow cans (x=11..14, y=12..17)
    c.hline(11, 14, 12, ST[6])
    c.rect(11, 13, 14, 17, YL[4])
    c.vline(11, 13, 17, YL[5])
    c.hline(12, 13, 15, GR[3])            # green corn husk stripe
    c.vline(14, 13, 17, YL[2])
    # Blue tuna / spam rectangular tin stack (x=16..20, y=13..17)
    c.hline(16, 20, 13, ST[5])
    c.rect(16, 14, 20, 15, BL[3])
    c.p(17, 14, YL[4])
    c.hline(16, 20, 16, ST[5])
    c.rect(16, 17, 20, 17, BL[4])
    # Green olive / pickle tin can (x=22..25, y=12..17)
    c.hline(22, 25, 12, ST[5])
    c.rect(22, 13, 25, 17, GR[3])
    c.vline(22, 13, 17, GR[4])
    c.p(23, 15, W[6])
    c.vline(25, 13, 17, GR[1])

    # [SHELF 2 — LOWER-MID (deck y=26..29): Glass Pasta Jars, Olive Oil & Cereal Box]
    # Left: Kraft cereal / pancake mix box (x=6..11, y=21..28)
    c.box_outline(6, 21, 11, 28, WD[2])
    c.hline(7, 10, 21, CD[6])             # 3/4 box top
    c.rect(7, 22, 10, 28, CD[5])
    c.rect(7, 23, 10, 25, OR[4])          # orange banner
    c.hline(8, 9, 24, W[6])
    # Center: Two clear glass canister jars with cork lids (x=13..16 & x=17..20)
    c.hline(14, 15, 22, WD[4])            # cork stopper 1
    c.rect(13, 23, 16, 28, GL[5])
    c.rect(14, 24, 15, 28, YL[4])         # golden spaghetti inside
    c.vline(13, 23, 28, W[6])
    c.hline(18, 19, 23, WD[4])            # cork stopper 2
    c.rect(17, 24, 20, 28, GL[5])
    c.rect(18, 25, 19, 28, RD[3])         # red dried chili / beans inside
    c.vline(17, 24, 28, GL[6])
    # Right: Dark green glass olive oil bottle (x=22..25, y=21..28)
    c.p(23, 21, YL[4])                    # gold cap
    c.vline(23, 22, 23, FO[3])
    c.rect(22, 24, 25, 28, FO[3])
    c.vline(22, 24, 28, FO[5])
    c.rect(23, 25, 24, 26, R["cream"][6]) # cream oil label
    c.vline(25, 24, 28, FO[1])

    # [SHELF 1 — BOTTOM (deck y=37..40): Bottled Water 6-Pack + Woven Storage Basket]
    # Left (x=6..15, y=32..39): 2L Bottled water pack
    for bx in (6, 9, 12):
        c.p(bx + 1, 32, BL[4])            # blue bottle cap
        c.rect(bx, 33, bx + 2, 39, GL[5])
        c.vline(bx, 33, 39, GL[6])
        c.hline(bx, bx + 2, 36, W[6])     # water label
        c.vline(bx + 2, 33, 39, GL[3])
    # Right (x=17..25, y=33..39): Neat cream/rattan pantry basket bin
    c.box_outline(17, 33, 25, 39, WD[2])
    c.hline(18, 24, 33, R["cream"][6])
    c.rect(18, 34, 24, 38, CD[5])
    for wy in (35, 37):
        for wx in range(18, 25, 2):
            c.p(wx, wy, CD[3])            # woven texture
    c.hline(20, 22, 35, KU[2])            # handgrip slot

    # --- 3) Front Chrome Wire Shelf Trusses & Front Round Chrome Posts ---
    for sy in shelf_ys:
        # 2px open zig-zag chrome wire truss beam across front edge (x=3..28, y=sy..sy+1)
        c.hline(3, 28, sy, ST[6])         # bright top chrome wire
        c.hline(3, 28, sy + 1, ST[2])     # lower wire rail shadow
        for wx in range(4, 28, 2):
            c.p(wx, sy + 1, ST[5])        # zig-zag chrome wire brace glint!

    # Front left (x=2..3) and front right (x=28..29) round chrome steel posts (y=4..46)
    for fx in (2, 28):
        c.vline(fx, 4, 45, ST[1])         # outer dark steel contour
        c.vline(fx + 1, 4, 45, ST[5])     # round chrome cylinder highlight
        for sy in shelf_ys:
            c.hline(fx, fx + 1, sy, ST[6])      # chrome collar sleeve
            c.hline(fx, fx + 1, sy + 1, KU[2])  # black plastic slip-sleeve ring
        # Top dome cap & bottom rubber leveling foot
        c.hline(fx, fx + 1, 3, ST[6])
        c.hline(fx, fx + 1, 46, KU[1])

    return c.save("mo2k-c02-wire-shelf-pantry")


# ---------------------------------------------------------------------------
# 8. mo2k-c02-compost-caddy (1x1 -> 16x16, Class A)
# Small mint-green ceramic countertop compost bin with charcoal-filter lid & wire handle
# ---------------------------------------------------------------------------
def gen_compost_caddy() -> Path:
    c = Canvas(1, 1)
    TL, MD, ST, KU, CR, CD, FO, W, PV = (
        R["teal"],
        R["midori"],
        R["steel"],
        R["kuro"],
        R["cream"],
        R["cedar"],
        R["foliage"],
        R["white"],
        R["pavement"],
    )

    # Ground contact shadow
    c.hline(4, 13, 15, PV[1])
    c.p(13, 14, PV[1])

    # Cylindrical Class A crock -> 5px tall elliptical top lid (y=2..6, x=3..12)!
    # Outer lid ellipse outline
    c.hline(5, 10, 1, TL[1])
    c.hline(4, 11, 2, TL[5])
    c.p(3, 3, TL[1])
    c.p(12, 3, TL[1])
    c.p(3, 4, TL[1])
    c.p(12, 4, TL[1])
    c.p(3, 5, TL[1])
    c.p(12, 5, TL[1])

    # Fill elliptical glazed mint lid surface (y=2..5)
    c.rect(4, 3, 11, 5, TL[4])
    c.hline(4, 9, 3, TL[5])       # warm top-left ceramic sheen
    c.p(4, 4, TL[5])
    c.p(5, 2, W[6])               # glossy ceramic highlight dot
    c.hline(5, 10, 5, TL[3])      # inner recessed lid groove
    c.hline(5, 10, 6, TL[5])      # front lower curve of elliptical lid rim
    c.p(4, 6, TL[3])
    c.p(11, 6, TL[2])

    # Center turned wooden/chrome lid knob + subtle charcoal-filter vents (no eye-pair look!)
    c.hline(7, 8, 2, CD[5])       # warm wooden knob top
    c.p(7, 2, CD[6])
    c.hline(7, 8, 3, CD[3])       # knob base
    c.p(7, 4, KU[2])              # single centered charcoal filter vent slot
    c.p(8, 4, TL[2])

    # 1px under-lid overhang shadow (y=7)
    c.hline(4, 11, 7, TL[1])

    # Cylindrical mint-green ceramic body (y=8..13, x=3..12) — strict vertical sides!
    for y in range(8, 14):
        c.p(3, y, TL[0])          # dark teal outline
        c.p(4, y, TL[5])          # left ceramic gloss highlight
        c.p(5, y, TL[5] if y < 11 else TL[4])
        c.hline(6, 9, y, TL[4])
        c.p(10, y, TL[3])
        c.p(11, y, TL[2])
        c.p(12, y, TL[0])         # right dark teal outline

    c.p(4, 9, W[6])               # glazed porcelain specular glint
    # Molded ceramic rib ring around upper crock collar
    c.hline(5, 10, 8, TL[5])
    c.p(10, 8, TL[3])
    # Bottom curved ceramic base (y=14)
    c.hline(4, 11, 14, TL[0])
    c.hline(5, 9, 13, TL[3])

    # Chrome wire bail handle lugs (x=2 & x=13) + wire bail with wood roller grip
    c.p(2, 8, ST[6])
    c.p(2, 9, ST[4])
    c.p(13, 8, ST[4])
    c.p(13, 9, ST[2])

    # Vintage cream ceramic plaque on front center (x=6..9, y=9..11) with green sprout!
    c.rect(6, 9, 9, 11, CR[6])
    c.p(9, 11, CR[4])
    c.p(7, 10, FO[5])             # fresh green leaf sprout
    c.p(8, 9, FO[5])
    c.p(8, 10, FO[3])

    # Warm wood handle grip resting neatly below badge on wire bail (y=12)
    c.p(3, 10, ST[5])
    c.p(4, 11, ST[5])
    c.p(5, 12, ST[5])
    c.hline(6, 9, 12, CD[5])      # wooden carry roller
    c.p(9, 12, CD[3])
    c.p(10, 12, ST[4])
    c.p(11, 11, ST[3])
    c.p(12, 10, ST[2])

    return c.save("mo2k-c02-compost-caddy")


# ---------------------------------------------------------------------------
# 9. mo2k-c02-cooler-box-home (2x1 -> 32x16, Class A)
# Sturdy sage-and-white hard-shell insulated cooler box with heavy latches & handle
# ---------------------------------------------------------------------------
def gen_cooler_box_home() -> Path:
    c = Canvas(2, 1)
    MD, W, CW, KU, ST, CR, PV = (
        R["midori"],
        R["white"],
        R["coolwhite"],
        R["kuro"],
        R["steel"],
        R["cream"],
        R["pavement"],
    )

    # Ground contact shadow
    c.hline(3, 30, 15, PV[1])
    c.p(30, 14, PV[1])

    # Strict vertical box walls: x=2..29, y=2..14
    # --- White hard-shell insulated lid: 6px deep 3/4 top (y=2..7) ---
    c.hline(3, 28, 2, CW[1])
    c.vline(2, 3, 7, CW[1])
    c.vline(29, 3, 7, CW[1])
    c.rect(3, 3, 28, 6, W[5])
    c.hline(3, 27, 3, W[6])       # bright top-left lid edge
    c.vline(3, 3, 6, W[6])
    c.vline(28, 4, 6, CW[3])

    # Molded top lid detail: recessed ruler ridge on left + 2 round cup holders on right!
    c.hline(6, 17, 4, CW[3])
    c.hline(6, 17, 5, W[6])
    # Two molded circular drink cup recesses (x=20..22 and x=24..26, y=4..5)
    for cx in (20, 24):
        c.rect(cx, 4, cx + 2, 5, CW[3])
        c.p(cx + 1, 5, CW[5])

    # Crisp 1px front white lid bevel (y=7) + 1px under-lid seam shadow (y=8)
    c.hline(3, 27, 7, W[6])
    c.p(28, 7, CW[4])
    c.hline(3, 28, 8, MD[1])

    # --- Sturdy sage-green insulated body (y=9..14, x=2..29) ---
    c.vline(2, 8, 13, MD[0])
    c.vline(29, 8, 13, MD[0])
    c.hline(3, 28, 14, MD[0])

    for y in range(9, 14):
        c.p(3, y, MD[6])          # warm left corner highlight
        c.p(4, y, MD[5])
        c.hline(5, 25, y, MD[4])  # rich matte sage-green front wall
        c.hline(26, 27, y, MD[3])
        c.p(28, y, MD[2])

    # Molded horizontal armor rib near base
    c.hline(4, 27, 13, MD[3])

    # Two heavy-duty matte-black rubber T-latches bridging lid & body (x=7..8 & x=23..24)
    for lx in (7, 23):
        c.rect(lx, 7, lx + 1, 11, KU[1])
        c.p(lx, 7, KU[3])
        c.hline(lx, lx + 1, 10, KU[3])   # T-bar pull grip

    # Brand badge plate in center (x=13..18, y=10..11)
    c.rect(13, 10, 18, 11, CR[6])
    c.hline(14, 17, 11, MD[2])
    c.p(15, 10, MD[1])
    c.p(16, 10, MD[1])

    # White drain plug cap on lower right
    c.p(26, 12, W[6])

    # Side molded folding bail handles (x=1 & x=30, y=9..11)
    c.vline(1, 9, 11, CW[3])
    c.p(1, 9, W[6])
    c.vline(30, 9, 11, CW[1])
    c.p(30, 9, CW[4])

    return c.save("mo2k-c02-cooler-box-home")


# ---------------------------------------------------------------------------
# 10. mo2k-c02-grocery-tote-cart (1x2 -> 16x32, Class C)
# Foldable charcoal rolling grocery crate cart filled with fresh green scallions,
# milk carton, and fresh golden baguette!
# ---------------------------------------------------------------------------
def gen_grocery_tote_cart() -> Path:
    c = Canvas(1, 2)
    KU, ST, FO, GR, W, CW, BL, CD, OR, YL, RD, PV = (
        R["kuro"],
        R["steel"],
        R["foliage"],
        R["green"],
        R["white"],
        R["coolwhite"],
        R["blue"],
        R["cedar"],
        R["orange"],
        R["yellow"],
        R["red"],
        R["pavement"],
    )

    # Ground shadow under wheels & chassis
    c.hline(3, 13, 30, PV[1])
    c.hline(4, 13, 31, PV[0])

    # --- 1) Telescopic Twin-Bar Pull Handle at Rear (y=2..14) ---
    # Ergonomic horizontal top grip bar (x=4..11, y=2..3)
    c.hline(5, 10, 2, KU[3])
    c.hline(4, 11, 3, KU[1])
    c.p(5, 2, KU[4])
    c.hline(7, 8, 2, OR[4])       # orange push-button height release!
    # Twin vertical brushed-aluminum telescopic poles (x=5 & x=10, y=4..14)
    c.vline(5, 4, 14, ST[5])
    c.vline(10, 4, 14, ST[3])
    c.hline(5, 10, 8, KU[2])      # mid cross-brace bar

    # --- 2) Overflowing Groceries Rising Out of Open 3/4 Crate Top (y=6..17) ---
    # A) Left (x=1..6, y=6..16): Fresh Korean Green Scallions (대파)!
    # White scallion root stalks inside crate
    c.vline(3, 13, 16, W[6])
    c.vline(4, 12, 16, CW[5])
    # Splayed vibrant green scallion blades arcing out top-left
    c.p(2, 12, GR[4])
    c.p(2, 11, FO[5])
    c.p(1, 10, FO[6])
    c.p(1, 9, FO[5])
    c.p(3, 12, FO[5])
    c.vline(3, 8, 11, FO[6])
    c.p(2, 7, FO[5])
    c.p(4, 11, FO[4])
    c.vline(4, 7, 10, FO[5])
    c.p(5, 6, FO[6])
    c.p(5, 9, GR[3])
    c.p(6, 10, FO[3])

    # B) Center (x=6..9, y=9..16): Fresh 1L Gable-Top Milk Carton (우유팩)!
    c.hline(6, 9, 9, W[6])        # top sealed fin of gable carton
    c.hline(6, 9, 10, BL[5])      # pitched blue gable roof
    c.hline(6, 9, 11, BL[4])
    c.rect(6, 12, 9, 16, W[6])    # white milk carton body
    c.vline(9, 12, 16, CW[4])     # right carton side shade
    c.hline(6, 8, 14, BL[4])      # blue milk brand stripe

    # C) Right (x=10..14, y=7..16): Golden Crusty Baguette in Kraft Bag!
    # Baguette tip & scored golden crust sticking up at slight angle
    c.hline(11, 12, 7, YL[4])
    c.rect(10, 8, 13, 12, OR[4])
    c.vline(10, 8, 12, YL[4])     # warm crust highlight
    c.vline(13, 8, 12, CD[3])     # toasted right crust shade
    c.p(11, 8, R["cream"][6])     # diagonal baker's score slash 1
    c.p(12, 9, R["cream"][5])
    c.p(11, 10, R["cream"][6])    # diagonal baker's score slash 2
    c.p(12, 11, R["cream"][5])
    # Brown kraft paper sleeve below (y=13..16)
    c.rect(10, 13, 13, 16, CD[5])
    c.vline(13, 13, 16, CD[3])
    c.hline(10, 13, 13, CD[6])    # crinkled top paper edge

    # --- 3) Foldable Charcoal Rolling Crate Body (x=2..13, y=14..27) ---
    # 3/4 Open Crate Rim: side rails descending from back (y=14) to front rim bar (y=17)
    # Strict vertical outer crate silhouette x=2..13!
    c.vline(2, 14, 27, KU[0])
    c.vline(13, 14, 27, KU[0])
    c.vline(3, 14, 16, KU[4])     # left 3/4 side top rim rail
    c.vline(12, 14, 16, KU[2])    # right 3/4 side top rim rail

    # Front horizontal crate top rim bar (y=17) with yellow corner slide-locks!
    c.hline(3, 12, 17, KU[4])
    c.p(3, 17, YL[4])             # left yellow folding lock slider
    c.p(12, 17, YL[3])            # right yellow folding lock slider
    c.hline(3, 12, 18, KU[0])     # 1px under-rim overhang shadow

    # Crate vertical front wall (y=19..27) with ventilated crate slots
    c.rect(3, 19, 12, 27, KU[2])
    c.vline(3, 19, 27, KU[3])     # left matte edge light
    c.vline(12, 19, 27, KU[1])    # right edge shade
    c.hline(3, 12, 27, KU[0])

    # Center ergonomic handhold cutout at y=19
    c.hline(6, 9, 19, KU[0])

    # Ventilated crate lattice slots (x=4..11, y=21..25) showing groceries peeking inside!
    for sx, peek_a, peek_b in ((4, W[5], FO[4]), (7, W[5], RD[3]), (10, CD[5], CD[4])):
        c.vline(sx, 21, 22, peek_a)
        c.vline(sx + 1, 21, 22, KU[0])
        c.vline(sx, 24, 25, peek_b)
        c.vline(sx + 1, 24, 25, KU[0])

    # --- 4) Class C Rolling Caster Wheels with Front/Back Depth Offset (y=27..30) ---
    # Rear wheels slightly higher & darker (x=4, x=11 at y=28)
    c.p(4, 28, KU[0])
    c.p(11, 28, KU[0])
    # Front swivel caster wheels (x=2..3 and x=12..13, y=28..30)
    for wx in (2, 12):
        c.rect(wx, 28, wx + 1, 30, KU[0])
        c.p(wx, 28, ST[4])        # caster fork bracket
        c.p(wx + 1, 29, ST[5])    # wheel axle hub

    return c.save("mo2k-c02-grocery-tote-cart")


# ---------------------------------------------------------------------------
# 4x Visual Inspection Sheet Generator
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c02-recycle-bin-3way", "3구 가정용 분리수거함", 2, 2, "A"),
    ("mo2k-c02-food-waste-proc", "가정용 음식물처리기", 1, 2, "A"),
    ("mo2k-c02-trash-pedal-tall", "페달형 대형 주방 휴지통", 1, 2, "A"),
    ("mo2k-c02-rice-bin-dispenser", "계량형 쌀통 수납함", 1, 1, "A"),
    ("mo2k-c02-water-bottle-pack", "생수 2L 묶음 & 음료 박스", 2, 1, "A"),
    ("mo2k-c02-storage-bins-stack", "다용도실 리빙박스 3단", 2, 2, "A"),
    ("mo2k-c02-wire-shelf-pantry", "4단 메탈 크롬 팬트리 랙", 2, 3, "C"),
    ("mo2k-c02-compost-caddy", "미니 음식물 캐디 통", 1, 1, "A"),
    ("mo2k-c02-cooler-box-home", "캠핑·장보기 아이스박스", 2, 1, "A"),
    ("mo2k-c02-grocery-tote-cart", "접이식 장보기 카트", 1, 2, "C"),
]


def build_preview_4x() -> Path:
    cols = 5
    rows = 2
    card_w = 200
    card_h = 260
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2,000 -- c02_b09 (Recycle / Kitchen Waste / Pantry Storage) -- 4x & 1x QA",
        fill=(235, 238, 245, 255),
        font=font,
    )

    for idx, (item_id, _ko, tw, th, fclass) in enumerate(ITEMS):
        r = idx // cols
        col = idx % cols
        cx = pad + col * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        # Card background
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(44, 47, 60, 255), outline=(72, 78, 96, 255))

        # Checkerboard stage area for 4x sprite
        stage_x0, stage_y0 = cx + 10, cy + 10
        stage_w, stage_h = card_w - 20, 200
        cs = 8
        for sy in range(stage_y0, stage_y0 + stage_h, cs):
            for sx in range(stage_x0, stage_x0 + stage_w, cs):
                chk = ((sx - stage_x0) // cs + (sy - stage_y0) // cs) % 2 == 0
                bg = (58, 62, 76, 255) if chk else (50, 54, 68, 255)
                draw.rectangle([sx, sy, min(sx + cs - 1, stage_x0 + stage_w), min(sy + cs - 1, stage_y0 + stage_h)], fill=bg)

        sprite = Image.open(PIECES_DIR / f"{item_id}.png").convert("RGBA")
        sp4 = sprite.resize((sprite.width * 4, sprite.height * 4), Image.NEAREST)

        # Center 4x sprite inside stage
        ox = stage_x0 + (stage_w - sp4.width) // 2
        oy = stage_y0 + (stage_h - sp4.height) // 2
        sheet.alpha_composite(sp4, (ox, oy))

        # Also paste 1x sprite in top-right corner of stage for true 1x readability check
        draw.rectangle(
            [stage_x0 + stage_w - sprite.width - 8, stage_y0 + 4, stage_x0 + stage_w - 4, stage_y0 + sprite.height + 8],
            fill=(36, 39, 50, 255),
            outline=(90, 96, 116, 255),
        )
        sheet.alpha_composite(sprite, (stage_x0 + stage_w - sprite.width - 6, stage_y0 + 6))

        # Labels
        short_id = item_id.replace("mo2k-c02-", "")
        draw.text((cx + 10, cy + 218), short_id, fill=(240, 242, 248, 255), font=font)
        draw.text(
            (cx + 10, cy + 236),
            f"{tw}x{th} ({tw*16}x{th*16}px) | Class {fclass}",
            fill=(165, 195, 230, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_recycle_bin_3way,
        gen_food_waste_proc,
        gen_trash_pedal_tall,
        gen_rice_bin_dispenser,
        gen_water_bottle_pack,
        gen_storage_bins_stack,
        gen_wire_shelf_pantry,
        gen_compost_caddy,
        gen_cooler_box_home,
        gen_grocery_tote_cart,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated: {out.name}")
    prev = build_preview_4x()
    print(f"Preview:   {prev}")


if __name__ == "__main__":
    main()
