#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c04_b07
(네일·뷰티 케어·그루밍 10종)
Locked 100% to fable-city.json, binary alpha (0 or 255), zero #000000.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append((r, g, b, 255))
        pal[name] = ramp
    return pal


P = load_palette()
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

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c04-nail-table-lamp (2x2 = 32x32, FormClass B)
#    Clean white manicure desk with padded wrist rest, UV gel curing lamp,
#    nail polish bottles, and sleek task light
# ---------------------------------------------------------------------------
def draw_nail_table_lamp() -> Path:
    c = Canvas(32, 32)
    W = P["white"]
    CW = P["coolwhite"]
    ST = P["steel"]
    PK = P["pink"]
    KN = P["kinari"]
    YL = P["yellow"]
    NV = P["navy"]
    BL = P["blue"]
    RD = P["red"]
    TL = P["teal"]
    OR = P["orange"]
    PV = P["pavement"]
    KR = P["kuro"]

    # Ground contact shadows under left drawer pedestal and right legs
    c.rect(3, 29, 13, 30, PV[1])
    c.rect(14, 28, 26, 29, PV[2])
    c.rect(26, 29, 29, 30, PV[1])

    # Knee-well recessed modesty panel & rear right leg (3/4 depth)
    c.rect(13, 16, 26, 24, CW[1])
    c.hline(13, 26, 16, CW[0])
    c.hline(13, 26, 24, PV[1])
    # Rear right leg (higher & darker)
    c.rect(24, 16, 25, 27, CW[2])
    c.vline(25, 16, 27, CW[0])

    # Left drawer pedestal (x=2..13, y=16..29)
    c.rect(2, 16, 13, 29, CW[0])
    c.rect(3, 16, 12, 28, W[4])
    c.vline(3, 16, 28, W[5])
    c.vline(12, 16, 28, CW[3])
    # 3 manicure drawers
    for dy in (17, 21, 25):
        c.rect(4, dy, 11, dy + 2, W[5])
        c.hline(4, 11, dy + 2, CW[3])
        c.hline(4, 11, dy + 3, CW[1])
        # Brushed gold drawer pull
        c.hline(6, 9, dy + 1, YL[4])
        c.set(6, dy + 1, YL[5])
    # Gold plinth trim at pedestal base
    c.hline(3, 12, 28, YL[3])
    c.set(3, 28, YL[4])

    # Front right leg (sleek white + gold foot ferrule, lower & brighter)
    c.rect(27, 16, 29, 29, CW[0])
    c.vline(28, 16, 27, W[5])
    c.vline(27, 16, 27, W[6])
    c.hline(27, 28, 28, YL[4])
    c.set(27, 29, YL[3])

    # Desk 3/4 rectangular top slab (7px deep: y=8..14, front lip y=15)
    c.rect(1, 7, 30, 15, CW[0])
    c.rect(2, 8, 29, 14, W[5])
    # Subtle top-left warm sheen on tabletop
    c.hline(2, 28, 8, W[6])
    c.vline(2, 8, 14, W[6])
    c.vline(29, 8, 14, CW[4])
    # Built-in manicure dust collector stainless grille behind wrist rest
    c.rect(13, 9, 18, 10, CW[3])
    for gx in (14, 16, 18):
        c.set(gx, 9, ST[3])
        c.set(gx - 1, 10, ST[3])
    # Crisp 1px front tabletop edge & under-eave shadow
    c.hline(2, 29, 14, CW[4])
    c.hline(2, 29, 15, W[6])
    c.set(29, 15, CW[3])
    c.hline(3, 28, 16, CW[1])

    # Padded blush-pink wrist rest bolster centered on desk (x=11..20, y=11..13)
    c.rect(11, 11, 20, 13, PK[2])
    c.hline(12, 19, 11, PK[5])
    c.hline(12, 19, 12, PK[4])
    c.hline(12, 19, 13, PK[2])
    c.set(11, 12, PK[3])
    c.set(20, 12, PK[1])
    c.hline(13, 17, 11, KN[5])  # plush top highlight
    c.hline(12, 20, 14, CW[3])  # bolster shadow on desk

    # UV Gel Nail Curing Lamp on left of desk (x=4..9, y=8..12)
    # Soft violet UV glow cast onto tabletop in front of dome opening
    c.hline(5, 8, 13, BL[5])
    c.set(6, 13, PK[4])
    # Dome shell
    c.rect(4, 9, 9, 12, CW[1])
    c.rect(5, 8, 8, 8, CW[1])
    c.rect(5, 9, 8, 11, W[5])
    c.hline(5, 7, 9, W[6])
    c.set(6, 8, PK[5])  # digital timer LED on dome top
    # Glowing arched UV hand opening facing front
    c.rect(5, 11, 8, 12, NV[2])
    c.hline(6, 7, 11, BL[4])
    c.hline(5, 8, 12, PK[4])
    c.set(6, 12, BL[5])

    # Nail polish bottles & tool dish on right of desk (x=22..28, y=6..13)
    # Small gold tool tray
    c.rect(22, 12, 27, 13, YL[2])
    c.hline(23, 26, 12, YL[5])
    # Bottle 1: Crimson red (x=22..23, y=7..10)
    c.vline(22, 6, 7, KR[1])
    c.rect(22, 8, 23, 10, RD[3])
    c.set(22, 8, RD[5])
    # Bottle 2: Pastel blush pink (x=25..26, y=6..9)
    c.vline(25, 5, 6, KR[1])
    c.rect(25, 7, 26, 9, PK[4])
    c.set(25, 7, PK[5])
    # Bottle 3: Mint teal (x=27..28, y=8..11)
    c.vline(27, 7, 8, YL[3])
    c.rect(27, 9, 28, 11, TL[4])
    c.set(27, 9, TL[5])

    # Sleek Class B slim arched task lamp rising from back-left (x=5..18, y=1..8)
    # Clamp base at back edge
    c.rect(5, 6, 7, 8, ST[2])
    c.set(6, 7, ST[5])
    # Slim vertical/angled chrome neck (1-2px Class B proportion)
    c.vline(6, 3, 6, ST[4])
    c.vline(5, 3, 6, ST[1])
    c.set(7, 2, ST[5])
    c.set(6, 2, ST[2])
    # Slim horizontal LED bar head hovering over work zone (x=7..18, y=1..3)
    c.hline(8, 18, 1, ST[2])
    c.hline(7, 18, 2, W[6])
    c.set(19, 2, ST[3])
    # Warm bright LED strip underside
    c.hline(9, 17, 3, P["cream"][6])
    c.set(8, 3, ST[3])
    c.set(18, 3, ST[3])

    return c.save("mo2k-c04-nail-table-lamp")


# ---------------------------------------------------------------------------
# 2. mo2k-c04-nail-polish-wall (2x2 = 32x32, FormClass B)
#    Slim 4-row acrylic wall rack packed with rainbow pastel and crimson
#    nail polish bottles (Class B slim!)
# ---------------------------------------------------------------------------
def draw_nail_polish_wall() -> Path:
    c = Canvas(32, 32)
    W = P["white"]
    CW = P["coolwhite"]
    GL = P["glass"]
    KR = P["kuro"]
    YL = P["yellow"]
    PV = P["pavement"]

    # Subtle wall drop shadow behind/below wall-mounted acrylic rack
    c.vline(30, 4, 29, CW[1])
    c.hline(4, 30, 30, PV[2])

    # Outer clear-acrylic slim wall frame (x=2..29, y=2..29)
    # Class B SLIM 2px top acrylic bar (y=2..3) — not a thick cabinet roof!
    c.rect(2, 2, 29, 29, CW[0])
    c.hline(3, 28, 2, GL[6])
    c.hline(3, 28, 3, CW[4])
    # Acrylic side stiles with clear glass refraction glint
    c.vline(2, 2, 29, CW[1])
    c.vline(3, 3, 28, GL[6])
    c.vline(28, 3, 28, GL[5])
    c.vline(29, 2, 29, CW[0])

    # Frosted bright back panel inside frame
    c.rect(4, 4, 27, 28, W[5])
    c.hline(4, 27, 4, CW[3])

    # Rainbow bottle color palettes for 4 rows (8 bottles per row, 3px pitch)
    rows = [
        # Row 1 (y_shelf=9): Crimsons, reds, berries, corals
        (
            9,
            [
                (P["maple"][3], P["maple"][5], KR[1]),
                (P["red"][2], P["red"][4], KR[1]),
                (P["red"][3], P["red"][5], YL[3]),
                (P["aka"][3], P["aka"][5], KR[1]),
                (P["brick"][3], P["brick"][5], KR[1]),
                (P["orange"][3], P["orange"][5], YL[3]),
                (P["red"][4], P["orange"][5], KR[1]),
                (P["pink"][2], P["pink"][4], KR[1]),
            ],
        ),
        # Row 2 (y_shelf=15): Blushes, roses, peaches, warm golds
        (
            15,
            [
                (P["pink"][3], P["pink"][5], KR[1]),
                (P["pink"][4], P["white"][6], W[5]),
                (P["kinari"][2], P["kinari"][4], YL[3]),
                (P["kinari"][3], P["kinari"][5], KR[1]),
                (P["cream"][3], P["cream"][5], YL[3]),
                (P["yellow"][3], P["yellow"][5], KR[1]),
                (P["orange"][4], P["yellow"][5], W[5]),
                (P["rooftile"][4], P["rooftile"][6], KR[1]),
            ],
        ),
        # Row 3 (y_shelf=21): Mints, teals, sage, emerald
        (
            21,
            [
                (P["foliage"][3], P["foliage"][5], KR[1]),
                (P["green"][3], P["green"][5], W[5]),
                (P["green"][4], P["white"][6], KR[1]),
                (P["midori"][4], P["midori"][6], YL[3]),
                (P["teal"][2], P["teal"][4], KR[1]),
                (P["teal"][3], P["teal"][5], W[5]),
                (P["glass"][3], P["glass"][5], KR[1]),
                (P["glass"][4], P["glass"][6], YL[3]),
            ],
        ),
        # Row 4 (y_shelf=27): Blues, periwinkles, violets, French neutrals
        (
            27,
            [
                (P["blue"][2], P["blue"][4], KR[1]),
                (P["blue"][3], P["blue"][5], W[5]),
                (P["navy"][3], P["navy"][5], KR[1]),
                (P["navy"][4], P["pink"][4], YL[3]),
                (P["concrete"][2], P["concrete"][4], KR[1]),
                (P["stone"][3], P["stone"][5], KR[1]),
                (P["cha"][4], P["cha"][6], YL[3]),
                (P["white"][3], P["white"][6], KR[1]),
            ],
        ),
    ]

    for shelf_y, bottles in rows:
        # Subtle shadow on backboard behind bottles
        c.hline(4, 27, shelf_y - 4, W[4])
        for idx, (body_c, hi_c, cap_c) in enumerate(bottles):
            bx = 4 + idx * 3
            # Brush cap (1-2px centered at top)
            c.set(bx + 1, shelf_y - 5, cap_c)
            c.set(bx + 1, shelf_y - 4, cap_c)
            # Bottle body (2px wide x 3px tall, leaving 1px crisp spacing)
            c.rect(bx, shelf_y - 3, bx + 1, shelf_y - 1, body_c)
            c.set(bx, shelf_y - 3, hi_c)  # glossy glass shoulder glint
            c.set(bx, shelf_y - 2, hi_c)
            # Micro dark base line
            c.set(bx + 2, shelf_y - 2, W[3])

        # Clear acrylic front retaining lip across row
        c.hline(4, 27, shelf_y - 1, GL[6])  # acrylic lip top edge
        c.hline(4, 27, shelf_y, CW[3])      # shelf floor thickness
        if shelf_y + 1 <= 28:
            c.hline(4, 27, shelf_y + 1, CW[2])  # under-shelf cast shadow

    c.hline(3, 28, 28, GL[5])
    c.hline(2, 29, 29, CW[0])

    return c.save("mo2k-c04-nail-polish-wall")


# ---------------------------------------------------------------------------
# 3. mo2k-c04-led-mask-stand (1x1 = 16x16, FormClass C)
#    Futuristic matte-white home LED light-therapy face mask resting on a
#    glowing gold display stand
# ---------------------------------------------------------------------------
def draw_led_mask_stand() -> Path:
    c = Canvas(16, 16)
    W = P["white"]
    CW = P["coolwhite"]
    YL = P["yellow"]
    PK = P["pink"]
    RD = P["red"]
    OR = P["orange"]
    KR = P["kuro"]
    PV = P["pavement"]

    # Ground shadow
    c.hline(4, 11, 15, PV[1])
    c.set(3, 14, PV[2])
    c.set(12, 14, PV[2])

    # Elliptical brushed-gold display stand base (y=12..14)
    c.hline(4, 11, 14, YL[1])
    c.hline(3, 12, 13, YL[3])
    c.hline(4, 11, 12, YL[4])
    c.hline(5, 9, 12, YL[5])
    # Glowing gold/amber indicator ring on stand base
    c.hline(6, 9, 13, OR[4])
    c.set(7, 13, YL[5])

    # Gold neck cradle stem + glowing red/pink LED therapy inner reflection
    c.rect(7, 10, 8, 11, YL[3])
    c.set(7, 11, YL[5])
    c.set(5, 10, RD[4])
    c.set(6, 11, PK[4])
    c.set(9, 11, PK[4])
    c.set(10, 10, RD[3])

    # Futuristic K-beauty contoured matte-white face shield (x=3..12, y=1..10)
    # Soft outer contour + glowing pink/red LED rim aura at temples & jawline
    c.hline(5, 10, 1, CW[1])
    c.set(4, 2, CW[1])
    c.set(11, 2, CW[0])
    c.vline(3, 3, 7, CW[1])
    c.vline(12, 3, 7, CW[0])
    c.set(3, 6, PK[4])   # temple LED edge glow
    c.set(12, 6, RD[3])
    c.set(4, 8, PK[3])
    c.set(11, 8, RD[3])
    c.set(5, 9, PK[4])
    c.set(10, 9, RD[4])
    c.hline(6, 9, 10, PK[4])

    # Smooth sculpted pearlescent white shell (top-left warm light -> lower-right cool shade)
    c.hline(5, 10, 2, W[6])
    c.rect(4, 3, 11, 7, W[5])
    c.rect(5, 8, 10, 8, W[5])
    c.hline(6, 9, 9, W[4])
    # Forehead & left cheek specular dome highlight
    c.rect(5, 2, 8, 4, W[6])
    c.vline(4, 3, 7, W[6])
    # Right side contoured 3D shading + rose-gold center forehead accent
    c.vline(11, 3, 7, CW[3])
    c.vline(10, 6, 8, CW[4])
    c.set(7, 3, YL[4])  # tiny luxury gold brand crest on forehead

    # Sleek horizontal K-beauty tinted eye-shield visors (wide 3x1 slits, non-skull!)
    c.hline(4, 6, 5, KR[1])
    c.hline(9, 11, 5, KR[1])
    # Rose-pink LED therapy glow line under eye-visors
    c.hline(5, 6, 6, PK[4])
    c.hline(9, 10, 6, PK[4])

    # Sculpted 3D nose bridge & delicate glowing therapy mouth slit
    c.vline(7, 5, 7, W[6])
    c.vline(8, 5, 7, CW[4])
    c.hline(7, 8, 8, PK[4])

    return c.save("mo2k-c04-led-mask-stand")


# ---------------------------------------------------------------------------
# 4. mo2k-c04-makeup-trolley-pro (1x2 = 16x32, FormClass A)
#    Rolling aluminum-trimmed black cosmetic train case open on top showing
#    eyeshadow palettes and brushes
# ---------------------------------------------------------------------------
def draw_makeup_trolley_pro() -> Path:
    c = Canvas(16, 32)
    KR = P["kuro"]
    AS = P["asphalt"]
    ST = P["steel"]
    PK = P["pink"]
    OR = P["orange"]
    YL = P["yellow"]
    RD = P["red"]
    TL = P["teal"]
    CR = P["cream"]
    WD = P["wood"]
    PV = P["pavement"]
    W = P["white"]

    # Ground contact shadow
    c.hline(2, 13, 30, PV[0])
    c.hline(3, 12, 31, PV[1])

    # 4 caster wheels at bottom (y=28..30)
    for wx in (3, 11):
        c.rect(wx, 28, wx + 1, 30, KR[0])
        c.set(wx, 29, ST[4])

    # Telescoping pull handle rising at back (x=5..10, y=1..5)
    c.hline(5, 10, 1, KR[0])
    c.hline(5, 10, 2, KR[2])
    c.hline(6, 9, 1, KR[3])  # ergonomic rubber grip highlight
    c.vline(5, 3, 5, ST[5])
    c.vline(10, 3, 5, ST[3])

    # Open top cosmetic compartment & cantilevered palette tray (y=5..11 — 7px deep 3/4 top!)
    c.rect(2, 5, 13, 11, KR[0])
    # Brushed aluminum top rim
    c.hline(3, 12, 5, ST[5])
    c.vline(2, 5, 11, ST[5])
    c.vline(13, 5, 11, ST[3])
    c.set(2, 5, ST[6])
    c.set(13, 5, ST[5])

    # Interior dark velvet organizer tray (x=3..12, y=6..10)
    c.rect(3, 6, 12, 10, KR[1])
    # Left half: vibrant 3x2 eyeshadow palette pans
    c.set(3, 7, PK[4])
    c.set(4, 7, PK[5])
    c.set(5, 7, OR[4])
    c.set(6, 7, YL[4])
    c.set(7, 7, RD[4])
    c.set(3, 9, RD[3])
    c.set(4, 9, CR[5])
    c.set(5, 9, TL[4])
    c.set(6, 9, P["blue"][4])
    c.set(7, 9, YL[5])
    c.hline(3, 7, 8, KR[2])  # palette divider grid

    # Right half: upright pro makeup brushes poking above rim (x=9..12, y=3..10)
    # Fluffy powder brush 1
    c.rect(9, 3, 10, 4, PK[5])
    c.set(9, 3, W[6])
    c.vline(9, 5, 9, KR[2])
    c.set(9, 6, ST[5])  # silver ferrule
    # Angled contour brush 2
    c.rect(11, 4, 12, 5, CR[5])
    c.set(11, 4, W[6])
    c.vline(11, 6, 9, WD[4])
    c.set(11, 7, YL[4])  # brass ferrule

    # Aluminum front lip of open top tray + 1px under-eave shadow
    c.hline(2, 13, 11, ST[6])
    c.set(13, 11, ST[4])
    c.hline(3, 12, 12, KR[0])

    # Main rolling train-case lower body (x=2..13, y=13..28)
    c.rect(2, 13, 13, 28, KR[0])
    # Matte-black diamond-textured ABS case panels
    c.rect(3, 13, 12, 27, KR[1])
    for ty in range(14, 27, 2):
        for tx in range(3 + (ty % 4 == 0), 12, 2):
            c.set(tx, ty, AS[2])
            if tx < 7:
                c.set(tx, ty, KR[2])

    # Brushed-aluminum vertical extrusions & horizontal tier divider
    c.vline(2, 12, 28, ST[5])
    c.vline(13, 12, 28, ST[3])
    c.hline(2, 13, 20, ST[5])
    c.hline(3, 12, 21, KR[0])
    c.hline(2, 13, 28, ST[4])

    # Reinforced shiny silver corner brackets
    for cy in (12, 20, 27):
        c.rect(2, cy, 3, cy + 1, ST[6])
        c.rect(12, cy, 13, cy + 1, ST[4])

    # Twin chrome flip-latches on upper & lower case sections
    for lx in (5, 10):
        c.rect(lx, 14, lx, 16, ST[6])
        c.set(lx, 16, ST[3])
        c.rect(lx, 22, lx, 23, ST[5])
    # Center brand badge plate
    c.hline(7, 8, 17, YL[4])

    return c.save("mo2k-c04-makeup-trolley-pro")


# ---------------------------------------------------------------------------
# 5. mo2k-c04-wax-warmer-cart (1x2 = 16x32, FormClass C)
#    Rolling 3-tier white aesthetician cart holding wax warmer pot,
#    cotton jars, and pastel lotion bottles
# ---------------------------------------------------------------------------
def draw_wax_warmer_cart() -> Path:
    c = Canvas(16, 32)
    W = P["white"]
    CW = P["coolwhite"]
    ST = P["steel"]
    PK = P["pink"]
    YL = P["yellow"]
    TL = P["teal"]
    GL = P["glass"]
    CD = P["cedar"]
    KR = P["kuro"]
    GR = P["green"]
    CR = P["cream"]
    PV = P["pavement"]

    # Ground contact shadow (airy open-frame Class C shadow)
    c.hline(3, 12, 30, PV[1])
    c.set(2, 29, PV[2])
    c.set(13, 29, PV[2])

    # 4 swivel caster wheels (rear slightly higher/darker, front lower)
    c.rect(4, 27, 4, 28, KR[2])
    c.rect(11, 27, 11, 28, KR[2])
    c.rect(2, 28, 3, 30, KR[1])
    c.set(2, 29, ST[4])
    c.rect(12, 28, 13, 30, KR[0])
    c.set(12, 29, ST[3])

    # Open-frame Class C rear tubular posts (x=4, x=11 — darker for depth, transparent air between!)
    c.vline(4, 8, 25, CW[2])
    c.vline(11, 8, 25, CW[1])

    # --- Tier 3 Bottom Tray (y=25..27) ---
    c.rect(2, 25, 13, 27, CW[1])
    c.hline(3, 12, 25, CW[4])
    c.hline(3, 12, 26, W[6])  # tray front lip
    # Folded fluffy white & cream spa towels on bottom tray (leaving airy gap above at y=20..21!)
    c.rect(4, 22, 8, 25, W[5])
    c.hline(4, 8, 22, W[6])
    c.hline(4, 8, 24, CR[5])
    # Blue sanitizer bottle on right
    c.rect(10, 22, 11, 25, P["blue"][4])
    c.set(10, 22, P["blue"][5])
    c.set(10, 21, W[6])

    # --- Tier 2 Middle Tray (y=17..19) ---
    c.rect(2, 17, 13, 19, CW[1])
    c.hline(3, 12, 17, CW[4])
    c.hline(3, 12, 18, W[6])
    # Clear glass cotton-pad canister (x=4..6, y=13..17 — leaving airy gap at y=11!)
    c.rect(4, 13, 6, 17, GL[4])
    c.vline(5, 14, 16, W[6])  # stacked white cotton rounds visible inside
    c.vline(4, 13, 16, GL[6])
    c.hline(4, 6, 12, ST[5])  # chrome jar lid
    # Pastel blush lotion pump bottle (x=7..8, y=13..17)
    c.rect(7, 13, 8, 17, PK[4])
    c.vline(7, 13, 16, PK[5])
    c.set(7, 12, W[6])
    c.set(8, 12, W[5])
    # Mint after-wax soothing gel (x=10..11, y=13..17)
    c.rect(10, 13, 11, 17, TL[4])
    c.set(10, 13, TL[5])
    c.set(10, 12, W[5])

    # --- Tier 1 Top Tray (y=8..10) ---
    c.rect(2, 8, 13, 10, CW[1])
    c.hline(3, 12, 8, W[5])
    c.hline(3, 12, 9, W[6])
    # Top side push-handles curving at x=2 and x=13 (y=6..7)
    c.set(2, 7, W[6])
    c.set(2, 6, CW[4])
    c.set(13, 7, CW[3])
    c.set(13, 6, CW[2])

    # Electric Wax Warmer Pot on top tray (x=4..9, y=3..8) — distinct two-tone charcoal & blush pot!
    # Wooden waxing spatula dipping into melted rose-honey wax
    c.set(9, 1, CD[5])
    c.set(8, 2, CD[4])
    # Dark warmer collar & glowing melted rose-gold wax pool (elliptical 3/4 top)
    c.hline(5, 8, 3, KR[1])
    c.hline(4, 9, 4, KR[1])
    c.hline(5, 8, 4, PK[4])
    c.set(6, 4, YL[5])       # warm glossy melted wax highlight
    c.set(7, 4, PK[5])
    # Cylindrical blush-trimmed charcoal/white warmer pot housing (stands out from tray!)
    c.hline(4, 9, 5, PK[4])  # blush-pink upper collar band
    c.set(4, 5, PK[5])
    c.rect(4, 6, 9, 8, KR[2])
    c.vline(4, 6, 8, KR[3])
    c.vline(9, 6, 8, KR[0])
    c.set(6, 7, W[6])        # temperature dial indicator
    c.set(8, 7, GR[5])       # glowing green heater LED
    # Golden pre-wax oil bottle beside warmer (x=10..11, y=5..8)
    c.rect(10, 5, 11, 8, YL[4])
    c.set(10, 5, YL[5])
    c.set(10, 4, KR[1])

    # Front tubular posts continuous along left & right (x=2, x=13)
    c.vline(2, 8, 27, W[6])
    c.vline(1, 8, 27, CW[0])
    c.vline(13, 8, 27, CW[4])
    c.vline(14, 8, 27, CW[0])

    return c.save("mo2k-c04-wax-warmer-cart")


# ---------------------------------------------------------------------------
# 6. mo2k-c04-shaving-stand-lux (1x1 = 16x16, FormClass C)
#    Chrome shaving stand holding safety razor, badger brush, and
#    ceramic lather bowl
# ---------------------------------------------------------------------------
def draw_shaving_stand_lux() -> Path:
    c = Canvas(16, 16)
    ST = P["steel"]
    W = P["white"]
    WD = P["wood"]
    CD = P["cedar"]
    STN = P["stone"]
    TL = P["tile"]
    YL = P["yellow"]
    PV = P["pavement"]

    # Ground shadow
    c.hline(2, 14, 15, PV[1])

    # Weighted chrome oval stand base on left-center (x=2..10, y=12..14)
    c.hline(3, 9, 14, ST[0])
    c.hline(2, 10, 13, ST[3])
    c.hline(3, 9, 12, ST[5])
    c.hline(4, 7, 12, ST[6])

    # Central chrome vertical column & top twin-prong cradle fork (x=5..6)
    c.vline(5, 2, 12, ST[5])
    c.vline(6, 2, 12, ST[2])
    c.set(5, 1, W[6])         # chrome finial ball
    c.set(6, 1, ST[4])
    c.hline(2, 10, 2, ST[6])  # horizontal twin-fork cradle arm
    c.hline(2, 10, 3, ST[3])

    # Left prong: Classic double-edge chrome safety razor (x=1..4, y=3..11)
    c.rect(1, 4, 4, 5, ST[6])  # polished chrome T-bar razor head
    c.hline(1, 4, 5, ST[3])
    c.set(1, 4, W[6])
    # Turned dark walnut & chrome razor handle hanging down
    c.vline(2, 6, 10, WD[5])
    c.vline(3, 6, 10, WD[2])
    c.hline(2, 3, 11, ST[5])   # chrome pommel cap

    # Right prong: Badger-hair shaving brush hanging bristles-down (x=8..11, y=1..7)
    # Turned cedar & brass brush handle gripped in fork
    c.rect(9, 1, 10, 2, CD[5])
    c.set(10, 2, CD[3])
    c.hline(9, 10, 3, YL[4])   # brass collar ring
    # Flared two-tone silver-tip badger bristle knot (y=4..7, clear 2px gap above bowl!)
    c.hline(9, 10, 4, STN[2])
    c.hline(8, 11, 5, STN[3])
    c.hline(8, 11, 6, STN[5])
    c.hline(8, 11, 7, W[5])
    c.set(8, 6, W[5])
    c.set(11, 7, STN[4])

    # Ceramic lather bowl with whipped white shave foam at lower-right (x=9..14, y=9..14)
    # Crisp air gap at y=8 separates brush tuft from bowl lather!
    c.hline(10, 13, 9, W[6])
    c.set(12, 8, W[6])         # tiny whipped foam peak on far right
    c.hline(10, 13, 10, W[5])
    c.set(10, 10, W[6])
    # Glossy navy-blue ceramic bowl (3/4 rim + rounded belly)
    c.hline(9, 14, 11, TL[5])
    c.rect(9, 12, 14, 13, TL[3])
    c.set(10, 12, TL[6])      # ceramic specular highlight
    c.vline(9, 11, 13, TL[1])
    c.vline(14, 11, 13, TL[0])
    c.hline(10, 13, 14, TL[0])

    return c.save("mo2k-c04-shaving-stand-lux")


# ---------------------------------------------------------------------------
# 7. mo2k-c04-uv-sterilizer-box (1x1 = 16x16, FormClass A)
#    Compact white spa UV sanitizer box glowing soft violet through
#    tinted front door
# ---------------------------------------------------------------------------
def draw_uv_sterilizer_box() -> Path:
    c = Canvas(16, 16)
    W = P["white"]
    CW = P["coolwhite"]
    NV = P["navy"]
    BL = P["blue"]
    PK = P["pink"]
    ST = P["steel"]
    KR = P["kuro"]
    GL = P["glass"]
    PV = P["pavement"]

    # Ground shadow & rubber feet
    c.hline(2, 14, 15, PV[1])
    c.set(3, 14, KR[1])
    c.set(12, 14, KR[1])

    # Outer appliance cabinet silhouette (x=1..14, y=2..14)
    c.rect(1, 2, 14, 14, CW[0])

    # Class A 5px deep 3/4 rectangular top surface (y=2..6)
    c.rect(2, 2, 13, 6, W[5])
    c.hline(2, 13, 2, CW[3])
    c.hline(2, 12, 3, W[6])
    c.vline(2, 3, 6, W[6])
    c.vline(13, 3, 6, CW[4])
    # Top recessed lid seam / UV badge hint
    c.hline(4, 9, 4, CW[4])
    # Crisp 1px front bevel edge at y=6 + under-lip line
    c.hline(2, 13, 6, W[6])
    c.set(13, 6, CW[4])

    # Front vertical cabinet face (y=7..13)
    c.rect(2, 7, 13, 13, CW[4])
    c.vline(2, 7, 13, W[5])
    c.vline(13, 7, 13, CW[2])
    c.hline(2, 13, 7, CW[2])

    # Tinted front door UV viewing window (x=3..10, y=8..12)
    c.rect(3, 8, 10, 12, NV[1])
    # Glowing soft violet-lavender UV chamber inside!
    c.rect(4, 9, 9, 11, NV[4])
    c.hline(4, 8, 9, PK[4])     # violet-pink upper UV tube glow
    c.set(5, 9, PK[5])
    c.set(7, 9, BL[5])
    c.hline(4, 9, 10, NV[5])
    c.set(8, 10, PK[3])
    # Inner stainless wire rack + sterilized tool silhouette (scissors/tweezers)
    c.hline(4, 9, 11, ST[5])
    c.set(5, 10, KR[1])
    c.set(6, 10, ST[6])
    c.set(8, 10, KR[1])
    # Glass diagonal reflection glint on window
    c.set(4, 8, NV[3])
    c.set(3, 9, NV[3])

    # Right control touch panel (x=11..12, y=8..12)
    c.rect(11, 8, 12, 12, KR[1])
    c.set(11, 9, GL[6])   # glowing cyan power indicator
    c.set(12, 9, PK[5])   # UV active violet dot
    c.set(11, 11, W[5])   # timer touch key

    return c.save("mo2k-c04-uv-sterilizer-box")


# ---------------------------------------------------------------------------
# 8. mo2k-c04-eye-lash-bed (2x2 = 32x32, FormClass A)
#    Plush blush-pink velvet lash-extension lounge recliner chair with
#    arched ring-light beside it
# ---------------------------------------------------------------------------
def draw_eye_lash_bed() -> Path:
    c = Canvas(32, 32)
    PK = P["pink"]
    KN = P["kinari"]
    W = P["white"]
    CW = P["coolwhite"]
    YL = P["yellow"]
    CR = P["cream"]
    PV = P["pavement"]

    # Ground contact shadows under gold recliner pedestal & lamp base
    c.hline(7, 25, 29, PV[1])
    c.hline(9, 23, 30, PV[0])
    c.rect(24, 22, 29, 24, PV[2])

    # --- Arched Salon Ring-Light Floor Lamp at back-right curving over head ---
    # Weighted round gold lamp base tucked behind recliner (x=25..28, y=21..23)
    c.rect(25, 21, 28, 22, YL[3])
    c.hline(25, 27, 21, YL[5])
    # Slim gold & white arched pole rising behind chair and curving over headrest
    c.vline(27, 7, 20, W[5])
    c.vline(28, 8, 20, CW[1])
    c.vline(27, 15, 20, YL[4])  # lower brushed-gold pole section
    c.hline(12, 24, 1, CW[1])
    c.hline(11, 25, 2, W[6])
    c.set(25, 3, W[5])
    c.set(26, 4, W[5])
    c.set(26, 5, CW[3])
    c.set(27, 6, CW[3])
    c.set(26, 2, CW[1])
    c.set(27, 3, CW[1])
    # Glowing 3/4 elliptical LED ring-light head hovering above lash pillow (x=5..14, y=2..6)
    c.hline(6, 13, 2, CW[1])
    c.hline(5, 14, 3, W[6])
    c.hline(5, 14, 5, CR[6])
    c.hline(6, 13, 6, YL[5])
    c.set(4, 4, W[6])
    c.set(15, 4, W[5])
    c.set(5, 4, CR[6])
    c.set(14, 4, CR[6])
    # Hollow center opening of ring-light!
    c.hline(7, 12, 4, PV[2])

    # --- Sleek Brushed-Gold Pedestal Base under Recliner (x=8..23, y=26..29) ---
    c.rect(9, 27, 22, 28, YL[2])
    c.hline(9, 22, 27, YL[4])
    c.hline(10, 18, 28, YL[5])
    c.hline(9, 22, 29, YL[0])
    c.rect(12, 25, 13, 26, YL[3])
    c.rect(19, 25, 20, 26, YL[3])

    # --- Back Velvet Armrest peeking behind lounge seat (3/4 depth) ---
    c.hline(10, 19, 11, PK[0])
    c.hline(10, 19, 12, PK[4])
    c.hline(10, 19, 13, PK[3])

    # --- Unified Flowing S-Curve Blush-Pink Velvet Lash Lounge Bed (FormClass A) ---
    # S-curve top & bottom profile per column x=3..28 (no boxy internal black grid!)
    # Left = inclined headrest/backrest (x=3..10), mid = deep seat valley (x=11..18),
    # right-mid = ergonomic knee bolster hump (x=19..23), far-right = cushioned footrest (x=24..28)
    s_profile: dict[int, tuple[int, int, int]] = {
        # x: (y_top_outline, y_front_lip, y_bottom_outline)
        3:  (10, 16, 21),
        4:  (9,  16, 22),
        5:  (9,  17, 22),
        6:  (9,  17, 23),
        7:  (10, 17, 23),
        8:  (10, 18, 24),
        9:  (11, 18, 24),
        10: (12, 19, 25),
        11: (13, 19, 25),
        12: (13, 20, 25),
        13: (14, 20, 25),
        14: (14, 20, 25),
        15: (14, 20, 25),
        16: (14, 20, 25),
        17: (13, 20, 25),
        18: (13, 19, 25),
        19: (12, 19, 24),
        20: (12, 18, 24),
        21: (12, 18, 24),
        22: (12, 18, 24),
        23: (13, 19, 24),
        24: (13, 19, 25),
        25: (14, 20, 25),
        26: (14, 20, 25),
        27: (15, 20, 24),
        28: (16, 20, 23),
    }

    # Left & right end outlines
    c.vline(2, 11, 20, PK[0])
    c.vline(29, 17, 22, PK[0])

    for x, (yt, ylip, yb) in s_profile.items():
        # Continuous outer dark-berry velvet contour
        c.set(x, yt, PK[0])
        c.set(x, yb, PK[0])
        # Broad 6-8px 3/4 plush velvet top surface (yt+1 .. ylip-1)
        for y in range(yt + 1, ylip):
            c.set(x, y, PK[4])
        # Top-edge warm velvet sheen
        c.set(x, yt + 1, PK[5])
        # Plush channel-tufting rib seams every 3px across top cushion (soft PK[3], NOT black!)
        if x in (7, 10, 13, 16, 19, 22, 25):
            for y in range(yt + 2, ylip):
                c.set(x, y, PK[3])
        elif x in (6, 9, 12, 15, 18, 21, 24):
            c.set(x, yt + 2, PK[5])

        # Crisp front velvet piping lip along S-curve (ylip)
        c.set(x, ylip, KN[5] if x < 21 else PK[5])
        # Plump front vertical upholstery skirt (ylip+1 .. yb-1)
        for y in range(ylip + 1, yb):
            c.set(x, y, PK[2] if y < yb - 1 else PK[1])

    # Sculpted Curved Front Velvet Armrest Scroll along midsection (x=9..19, y=18..23)
    c.hline(10, 18, 17, PK[2])   # soft shadow where armrest meets seat cushion
    c.hline(10, 18, 18, KN[5])   # plush rolled armrest top highlight
    c.hline(9, 19, 19, PK[4])
    c.rect(10, 20, 18, 22, PK[3])
    c.hline(10, 18, 23, PK[1])
    c.set(9, 20, PK[2])
    c.set(19, 20, PK[1])
    # Gold button accents on rolled armrest
    c.set(11, 21, YL[5])
    c.set(17, 21, YL[4])

    # Plump U-shaped cream memory-foam lash pillow on headrest (x=4..8, y=10..15)
    c.rect(4, 11, 8, 15, KN[4])
    c.rect(4, 11, 7, 14, KN[5])
    c.hline(4, 7, 11, W[6])
    c.rect(6, 12, 7, 13, KN[2])  # cozy head-cradle hollow

    # Cozy cream throw blanket runner draped neatly over footrest (x=23..26)
    for bx in range(23, 26):
        yt, ylip, yb = s_profile[bx]
        for y in range(yt + 1, ylip):
            c.set(bx, y, KN[5] if bx == 23 else KN[4])
        c.set(bx, ylip, W[6])
        for y in range(ylip + 1, yb - 1):
            c.set(bx, y, KN[3])

    return c.save("mo2k-c04-eye-lash-bed")


# ---------------------------------------------------------------------------
# 9. mo2k-c04-paraffin-bath (1x1 = 16x16, FormClass A)
#    Compact pastel-white electric paraffin wax hand-care bath unit with
#    glowing temp dial
# ---------------------------------------------------------------------------
def draw_paraffin_bath() -> Path:
    c = Canvas(16, 16)
    W = P["white"]
    CW = P["coolwhite"]
    PK = P["pink"]
    KN = P["kinari"]
    KR = P["kuro"]
    TL = P["teal"]
    OR = P["orange"]
    PV = P["pavement"]

    # Ground contact shadow
    c.hline(3, 13, 15, PV[1])
    c.set(2, 14, PV[2])
    c.set(13, 14, PV[2])

    # Rounded-oval appliance body outline (x=1..14, y=2..14)
    c.hline(4, 11, 2, CW[0])
    c.hline(2, 13, 3, CW[0])
    c.rect(1, 4, 14, 12, CW[0])
    c.hline(2, 13, 13, CW[0])
    c.hline(3, 12, 14, CW[0])

    # Class A 6px deep 3/4 oval top rim & warm melted paraffin wax basin (y=3..8)
    c.hline(4, 11, 3, W[6])
    c.rect(2, 4, 13, 8, W[5])
    c.vline(2, 4, 8, W[6])
    c.vline(13, 4, 8, CW[3])
    c.hline(3, 12, 8, W[6])  # bright front collar rim

    # Inner melted peach-pink paraffin wax bath oval (x=4..11, y=4..7)
    c.rect(4, 4, 11, 7, PK[2])
    c.rect(4, 5, 11, 7, PK[4])
    c.hline(5, 10, 5, PK[5])
    c.hline(5, 8, 6, KN[5])  # warm glossy liquid wax surface sheen
    c.set(6, 5, W[6])

    # Pastel-pink decorative trim ring around waist (y=9)
    c.hline(2, 13, 9, PK[4])
    c.set(2, 9, PK[5])
    c.set(13, 9, PK[2])

    # Curved matte-white lower housing front (y=10..13)
    c.rect(2, 10, 13, 12, W[5])
    c.hline(3, 12, 13, CW[3])
    c.vline(2, 10, 12, W[6])
    c.vline(3, 10, 12, W[6])
    c.vline(12, 10, 12, CW[4])
    c.vline(13, 10, 12, CW[2])

    # Dark digital oval temp dial bezel on front (x=5..10, y=10..12)
    c.rect(5, 10, 10, 12, KR[1])
    c.set(6, 11, TL[5])  # glowing mint-green ready LED
    c.set(7, 11, OR[4])  # glowing warm temp digit
    c.set(8, 11, OR[5])
    c.set(9, 11, W[5])   # dial button

    return c.save("mo2k-c04-paraffin-bath")


# ---------------------------------------------------------------------------
# 10. mo2k-c04-spa-candle-stones (1x1 = 16x16, FormClass C)
#     Zen spa vignette of stacked smooth black river stones, glowing ivory
#     pillar candle, and pink orchid bloom
# ---------------------------------------------------------------------------
def draw_spa_candle_stones() -> Path:
    c = Canvas(16, 16)
    KR = P["kuro"]
    ST = P["steel"]
    CR = P["cream"]
    YL = P["yellow"]
    OR = P["orange"]
    PK = P["pink"]
    W = P["white"]
    FL = P["foliage"]
    WD = P["wood"]
    PV = P["pavement"]

    # Ground shadow & low dark-wood zen tray base (x=1..14, y=12..14)
    c.hline(2, 14, 15, PV[0])
    c.rect(1, 13, 14, 14, WD[0])
    c.hline(2, 13, 12, WD[3])
    c.hline(2, 13, 13, WD[2])
    c.set(2, 12, WD[4])

    # --- Glowing Ivory Pillar Candle at back-right (x=8..12, y=1..12) ---
    # Warm candle flame (x=10, y=1..3)
    c.set(10, 1, OR[4])
    c.set(10, 2, YL[5])
    c.set(9, 2, OR[5])
    c.set(10, 3, W[6])
    c.set(10, 4, WD[1])  # tiny dark wick
    # 3/4 elliptical candle wax pool top (y=4..5)
    c.hline(8, 12, 4, CR[5])
    c.set(10, 4, WD[1])
    c.hline(8, 12, 5, CR[6])
    # Cylindrical ivory candle body (y=6..11)
    c.rect(8, 6, 12, 11, CR[4])
    c.vline(8, 5, 11, CR[6])
    c.vline(9, 6, 11, CR[5])
    c.vline(12, 5, 11, CR[2])

    # --- Stacked Smooth Black River Stones Cairn on left (x=2..8, y=6..13) ---
    # Bottom large smooth basalt river stone (x=2..8, y=10..13)
    c.hline(3, 7, 10, KR[3])
    c.rect(2, 11, 8, 12, KR[2])
    c.hline(3, 7, 13, KR[0])
    c.set(2, 12, KR[0])
    c.set(8, 11, KR[1])
    c.set(8, 12, KR[0])
    c.hline(3, 5, 11, KR[4])  # satin stone sheen
    c.set(4, 10, ST[4])

    # Middle balanced river pebble (x=3..7, y=8..9)
    c.hline(4, 6, 8, KR[3])
    c.hline(3, 7, 9, KR[1])
    c.set(4, 8, ST[4])
    c.set(3, 9, KR[3])
    c.set(7, 9, KR[0])

    # Top zen pebble (x=4..6, y=6..7)
    c.hline(4, 6, 6, KR[3])
    c.hline(4, 6, 7, KR[1])
    c.set(4, 6, ST[5])

    # --- Fresh Green Leaf & Pink Phalaenopsis Orchid Bloom at front-right (x=9..14, y=8..13) ---
    # Tropical green leaf tuck
    c.set(13, 11, FL[4])
    c.set(14, 11, FL[3])
    c.set(12, 12, FL[5])
    c.set(13, 12, FL[3])
    c.set(14, 12, FL[2])

    # 5-petal pink butterfly orchid blossom (x=9..13, y=8..12)
    c.set(10, 8, PK[4])
    c.set(11, 8, PK[5])
    c.set(12, 8, PK[4])
    c.hline(9, 13, 9, PK[5])
    c.set(9, 9, PK[4])
    c.set(13, 9, PK[3])
    c.hline(9, 13, 10, PK[4])
    c.set(10, 11, PK[3])
    c.set(12, 11, PK[3])
    c.set(9, 11, PK[2])
    c.set(11, 12, PK[2])
    # White & golden orchid labellum heart
    c.set(11, 9, W[6])
    c.set(11, 10, YL[5])

    return c.save("mo2k-c04-spa-candle-stones")


def render_preview_4x(paths: list[Path]) -> Path:
    scale = 4
    pad = 16
    cols = 5
    cell_w = 32 * scale + 28
    cell_h = 32 * scale + 36
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h), (42, 40, 56, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h
        # Subtle checker card background to verify clean edges & alpha
        card_w = 32 * scale + 16
        card_h = 32 * scale + 16
        for cy in range(0, card_h, 8):
            for cx in range(0, card_w, 8):
                bg = (58, 56, 72, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle([ox + cx, oy + cy, ox + cx + 7, oy + cy + 7], fill=bg)
        spr = Image.open(p).convert("RGBA")
        up = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)
        sx = ox + (card_w - up.width) // 2
        sy = oy + (card_h - up.height) // 2
        sheet.alpha_composite(up, (sx, sy))
        label = p.stem.replace("mo2k-c04-", "")
        draw.text((ox + 2, oy + card_h + 4), f"{label} ({spr.width}x{spr.height})", fill=(238, 242, 242, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        draw_nail_table_lamp,
        draw_nail_polish_wall,
        draw_led_mask_stand,
        draw_makeup_trolley_pro,
        draw_wax_warmer_cart,
        draw_shaving_stand_lux,
        draw_uv_sterilizer_box,
        draw_eye_lash_bed,
        draw_paraffin_bath,
        draw_spa_candle_stones,
    ]
    paths = [fn() for fn in builders]
    prev = render_preview_4x(paths)
    print(f"Generated {len(paths)} pieces in {PIECES_DIR}")
    print(f"Rendered 4x preview -> {prev}")


if __name__ == "__main__":
    main()
