#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b11_phone_meter.

Generates 6 Gold-standard 3/4 top-down RPG objects (16x32, 1x2) for `modern-city`:
  1. mc-ogv2-prop-phone-a.png (16x32, 1x2) - Iconic Japanese NTT emerald-green/silver glass phone booth
  2. mc-ogv2-prop-phone-b.png (16x32, 1x2) - Open-hood sidewalk pedestal payphone stand
  3. mc-ogv2-prop-phone-c.png (16x32, 1x2) - Modern gray-and-cyan urban glass telephone box
  4. mc-ogv2-prop-meter-a.png (16x32, 1x2) - Japanese curbside parking ticket meter with blue P-sign plate
  5. mc-ogv2-prop-meter-b.png (16x32, 1x2) - Classic single-head rounded-dome urban parking meter
  6. mc-ogv2-prop-meter-c.png (16x32, 1x2) - Modern solar-powered Tokyo coin-parking pay kiosk/meter

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-phone-a.png (16x32, 1x2)
#    Iconic Japanese NTT emerald-green/silver glass public phone booth
# =============================================================================
def gen_phone_a() -> Path:
    c = Canvas(16, 32)
    steel, kuro = R["steel"], R["kuro"]
    grn, teal, glass = R["green"], R["teal"], R["glass"]
    white, cw, pav = R["white"], R["coolwhite"], R["pavement"]

    # --- 3/4 Brushed-Aluminum Roof Cap (x=2..13, y=2..8; 7px top deck) ---
    c.hline(3, 7, 2, steel[2])
    c.hline(8, 12, 2, steel[1])

    for y in range(3, 8):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, steel[3] if y < 6 else steel[4])
            elif x == 13:
                c.set(x, y, steel[1] if y < 6 else steel[0])
            else:
                if x + y <= 9:
                    col = cw[4] if (x + y <= 7) else steel[6]
                elif x <= 9:
                    col = steel[5]
                else:
                    col = steel[4]
                c.set(x, y, col)

    # Raised center aluminum roof ventilator cap (x=5..10, y=4..6)
    c.hline(5, 8, 4, cw[5])
    c.hline(9, 10, 4, steel[5])
    c.set(5, 5, steel[6])
    c.hline(6, 9, 5, steel[4])
    c.set(10, 5, steel[2])
    c.hline(5, 9, 6, steel[3])
    c.set(10, 6, steel[1])

    # Crisp sunlit front roof lip (y=8)
    c.set(2, 8, steel[3])
    c.hline(3, 7, 8, cw[5])
    c.hline(8, 10, 8, steel[6])
    c.hline(11, 12, 8, steel[4])
    c.set(13, 8, steel[1])

    # --- Iconic NTT Emerald-Green Fascia Sign Band (x=2..13, y=9..11) ---
    c.set(2, 9, grn[1])
    c.hline(3, 6, 9, grn[4])
    c.hline(7, 10, 9, grn[3])
    c.hline(11, 12, 9, grn[2])
    c.set(13, 9, grn[0])

    # Backlit white/emerald nameplate strip at y=10
    fascia_row = [
        grn[1], grn[5], white[6], grn[4], white[6], cw[4],
        white[6], grn[3], white[5], cw[3], grn[2], grn[0],
    ]
    for dx, col in enumerate(fascia_row):
        c.set(2 + dx, 10, col)

    # Under-eave fascia shadow & door track (y=11)
    c.set(2, 11, steel[1])
    c.hline(3, 7, 11, grn[1])
    c.hline(8, 12, 11, grn[0])
    c.set(13, 11, steel[0])

    # --- Brushed-Aluminum Mullion Frame & Clear Glass Cabin (x=2..13, y=12..26) ---
    for y in range(12, 27):
        # Left structural aluminum stile (x=2..3)
        c.set(2, y, steel[1])
        c.set(3, y, cw[4] if y <= 14 else (steel[5] if y <= 19 else steel[4]))
        # Right structural aluminum stile (x=12..13)
        c.set(12, y, steel[3] if y <= 19 else steel[2])
        c.set(13, y, steel[0])

    # Upper glass interior backdrop (x=4..11, y=12..19)
    c.rect(4, 12, 11, 18, glass[2])
    c.hline(4, 11, 12, glass[1])
    c.rect(10, 15, 11, 18, teal[1])

    # Diagonal sky reflections on upper glass
    for gx, gy, gc in [
        (4, 14, glass[5]), (5, 13, glass[6]), (6, 12, cw[5]), (4, 13, glass[4]),
        (10, 13, glass[5]), (11, 12, glass[4]),
    ]:
        c.set(gx, gy, gc)

    # Iconic bright-green NTT payphone unit & dark handset inside (x=5..9, y=13..18)
    c.hline(6, 8, 13, grn[5])
    c.set(9, 13, grn[3])
    # Green chassis + display/card slot + silver keypad
    c.set(6, 14, grn[4]); c.set(7, 14, teal[5]);  c.set(8, 14, white[6]); c.set(9, 14, grn[2])
    c.set(6, 15, grn[4]); c.set(7, 15, steel[6]); c.set(8, 15, steel[5]); c.set(9, 15, grn[2])
    c.set(6, 16, grn[3]); c.set(7, 16, steel[5]); c.set(8, 16, steel[4]); c.set(9, 16, grn[1])
    c.set(6, 17, grn[3]); c.set(7, 17, kuro[1]);  c.set(8, 17, grn[4]);   c.set(9, 17, grn[1])
    c.hline(7, 8, 18, grn[1])
    # Handset on left hook + coiled cord
    c.set(5, 14, kuro[3])
    c.set(5, 15, kuro[1])
    c.set(5, 16, kuro[1])
    c.set(5, 17, kuro[2])
    c.set(5, 18, kuro[0])
    c.set(6, 18, kuro[1])

    # Interior stainless steel directory shelf (y=19, x=4..11)
    c.hline(4, 7, 19, steel[5])
    c.hline(8, 11, 19, steel[4])

    # Horizontal aluminum door mid-rail (y=20) + vertical pull handle (x=10, y=18..21)
    c.hline(3, 6, 20, steel[6])
    c.hline(7, 9, 20, steel[5])
    c.hline(11, 12, 20, steel[3])
    for hy in range(18, 22):
        c.set(10, hy, cw[5] if hy < 21 else steel[5])

    # Lower glass pane (x=4..11, y=21..26): pedestal stand, 3/4 booth floor & specular streak
    c.rect(4, 21, 6, 24, glass[2])
    c.rect(9, 21, 11, 24, glass[1])
    c.vline(7, 21, 25, steel[3])
    c.vline(8, 21, 25, kuro[2])
    # 3/4 interior booth floor visible at bottom of glass
    c.hline(4, 6, 25, pav[3])
    c.hline(9, 11, 25, pav[2])
    c.hline(4, 7, 26, pav[2])
    c.hline(8, 11, 26, glass[1])
    # Crisp diagonal lower glass reflection
    for gx, gy, gc in [(4, 24, glass[5]), (5, 23, glass[6]), (6, 22, glass[5]), (5, 24, glass[4])]:
        c.set(gx, gy, gc)

    # --- Brushed Stainless Kickplate & Grounded Threshold (x=2..13, y=27..29) ---
    c.set(2, 27, steel[1])
    c.hline(3, 5, 27, cw[4])
    c.hline(6, 9, 27, steel[5])
    c.hline(10, 11, 27, steel[4])
    c.set(12, 27, steel[2])
    c.set(13, 27, steel[0])

    c.set(2, 28, steel[1])
    c.hline(3, 6, 28, steel[4])
    c.hline(7, 10, 28, steel[3])
    c.hline(11, 12, 28, steel[2])
    c.set(13, 28, steel[0])

    c.hline(2, 5, 29, kuro[1])
    c.hline(6, 12, 29, steel[0])
    c.set(13, 29, kuro[0])

    # --- Grounded Bottom-Right Shadow ---
    for y in range(25, 30):
        c.shadow(14, y, inner=(y >= 27))
        if y >= 27:
            c.shadow(15, y, inner=False)
    for x in range(3, 16):
        if x <= 14:
            c.shadow(x, 30, inner=(4 <= x <= 13))
        if 4 <= x <= 14:
            c.shadow(x, 31, inner=False)

    return c.save("mc-ogv2-prop-phone-a.png")


# =============================================================================
# 2. mc-ogv2-prop-phone-b.png (16x32, 1x2)
#    Open-hood sidewalk pedestal payphone stand
# =============================================================================
def gen_phone_b() -> Path:
    c = Canvas(16, 32)
    tile, navy, blue = R["tile"], R["navy"], R["blue"]
    grn, teal, red = R["green"], R["teal"], R["red"]
    steel, kuro, glass = R["steel"], R["kuro"], R["glass"]
    white, cw = R["white"], R["coolwhite"]

    # --- 3/4 Curved Dark-Blue / Slate Rain Hood (x=2..13, y=4..10; 7px top hood) ---
    c.hline(4, 7, 4, tile[1])
    c.hline(8, 11, 4, navy[1])

    c.set(3, 5, tile[2])
    c.hline(4, 6, 5, tile[5])
    c.hline(7, 9, 5, tile[4])
    c.hline(10, 11, 5, tile[2])
    c.set(12, 5, navy[0])

    c.set(2, 6, tile[1])
    c.set(3, 6, tile[5])
    c.hline(4, 6, 6, tile[6])
    c.hline(7, 8, 6, tile[5])
    c.hline(9, 11, 6, tile[3])
    c.set(12, 6, tile[1])
    c.set(13, 6, navy[0])

    c.set(2, 7, tile[1])
    c.hline(3, 4, 7, tile[4])
    c.hline(5, 7, 7, tile[5])
    c.hline(8, 9, 7, tile[4])
    c.hline(10, 11, 7, tile[2])
    c.set(12, 7, navy[1])
    c.set(13, 7, navy[0])

    c.set(2, 8, navy[1])
    c.hline(3, 5, 8, tile[4])
    c.hline(6, 8, 8, navy[4])
    c.hline(9, 10, 8, tile[3])
    c.hline(11, 12, 8, navy[2])
    c.set(13, 8, navy[0])

    # Hood fascia band with blue/white TEL badge (y=9)
    c.set(2, 9, navy[1])
    c.hline(3, 4, 9, navy[3])
    c.hline(5, 10, 9, blue[3])
    c.set(6, 9, white[6])
    c.set(8, 9, white[5])
    c.set(9, 9, cw[4])
    c.hline(11, 12, 9, navy[2])
    c.set(13, 9, navy[0])

    # Front visor lip (y=10)
    c.set(2, 10, navy[1])
    c.hline(3, 6, 10, tile[5])
    c.hline(7, 10, 10, tile[4])
    c.hline(11, 12, 10, tile[2])
    c.set(13, 10, navy[0])

    # --- Open-Front Acoustic Side Cheek Shields & Interior (x=2..13, y=11..18) ---
    for y in range(11, 19):
        # Left cheek wing (x=2..3) with small oval peep glass
        c.set(2, y, navy[1] if y <= 15 else tile[0])
        if y in (14, 15):
            c.set(3, y, glass[5] if y == 14 else glass[4])
        else:
            c.set(3, y, tile[4] if y <= 13 else tile[3])

        # Right cheek wing (x=12..13)
        if y in (14, 15):
            c.set(12, y, glass[3])
        else:
            c.set(12, y, tile[2] if y <= 13 else tile[1])
        c.set(13, y, navy[0])

    # Shadowed acoustic hood interior backplate (x=4..11, y=11..18)
    c.rect(4, 11, 11, 18, kuro[1])
    c.hline(4, 11, 11, navy[0])
    c.vline(11, 12, 18, kuro[0])

    # Bright Emerald-Green Retro Japanese Card-Phone Unit (x=4..10, y=12..18)
    # 3/4 green top bezel of phone
    c.set(5, 12, kuro[3])
    c.hline(6, 8, 12, grn[5])
    c.hline(9, 10, 12, grn[4])
    # y=13: Handset earpiece + LCD screen
    c.set(4, 13, kuro[2]); c.set(5, 13, kuro[3])
    c.set(6, 13, grn[4]);  c.set(7, 13, teal[5]); c.set(8, 13, grn[5]); c.set(9, 13, teal[4]); c.set(10, 13, grn[2])
    # y=14: Handset grip + red emergency button + silver keypad
    c.set(4, 14, kuro[1]); c.set(5, 14, grn[2])
    c.set(6, 14, red[4]);  c.set(7, 14, steel[6]); c.set(8, 14, steel[5]); c.set(9, 14, grn[4]); c.set(10, 14, grn[2])
    # y=15: Handset grip + silver keypad + glowing white telephone-card slot
    c.set(4, 15, kuro[1]); c.set(5, 15, grn[3])
    c.set(6, 15, grn[4]);  c.set(7, 15, steel[5]); c.set(8, 15, steel[4]); c.set(9, 15, white[6]); c.set(10, 15, grn[5])
    # y=16: Handset mouthpiece + lower keypad + coin slot
    c.set(4, 16, kuro[2]); c.set(5, 16, kuro[1])
    c.set(6, 16, grn[3]);  c.set(7, 16, steel[4]); c.set(8, 16, steel[3]); c.set(9, 16, steel[5]); c.set(10, 16, grn[2])
    # y=17..18: Coiled cord + coin return pocket
    c.set(5, 17, kuro[0]); c.set(6, 17, grn[3]); c.set(7, 17, grn[2]); c.set(8, 17, kuro[0]); c.set(9, 17, steel[3]); c.set(10, 17, grn[1])
    c.set(5, 18, kuro[1]); c.set(6, 18, grn[2]); c.hline(7, 9, 18, grn[1]); c.set(10, 18, grn[0])

    # --- Protruding 3/4 Brushed-Steel Shelf Ledge (x=2..13, y=19..20) ---
    c.set(2, 19, steel[2])
    c.hline(3, 6, 19, cw[5])
    c.hline(7, 9, 19, steel[6])
    c.hline(10, 11, 19, steel[5])
    c.set(12, 19, steel[3])
    c.set(13, 19, kuro[1])

    c.set(2, 20, kuro[1])
    c.hline(3, 6, 20, steel[3])
    c.hline(7, 10, 20, steel[2])
    c.hline(11, 12, 20, steel[1])
    c.set(13, 20, kuro[0])

    # --- Slim Galvanized Pedestal Post (x=6..9, y=21..26) & Bolted Base (x=4..11, y=27..29) ---
    # Tapered under-shelf neck bracket (y=21)
    c.set(5, 21, kuro[1])
    c.hline(6, 7, 21, steel[2])
    c.hline(8, 9, 21, steel[1])
    c.set(10, 21, kuro[0])

    for y in range(22, 27):
        c.set(6, y, steel[2])
        c.set(7, y, cw[4] if y in (23, 24) else steel[5])
        c.set(8, y, steel[3])
        c.set(9, y, kuro[0])

    # Bolted sidewalk base plate (x=4..11, y=27..29)
    c.set(4, 27, steel[2])
    c.set(5, 27, cw[4])
    c.hline(6, 7, 27, steel[5])
    c.hline(8, 9, 27, steel[4])
    c.set(10, 27, steel[5])
    c.set(11, 27, steel[1])

    c.set(4, 28, steel[1])
    c.hline(5, 7, 28, steel[3])
    c.hline(8, 9, 28, steel[2])
    c.set(10, 28, steel[1])
    c.set(11, 28, kuro[0])

    c.hline(4, 6, 29, kuro[1])
    c.hline(7, 11, 29, kuro[0])

    # --- Grounded Bottom-Right Shadow ---
    for y in range(27, 30):
        c.shadow(12, y, inner=(y >= 28))
        if y >= 28:
            c.shadow(13, y, inner=False)
    for x in range(5, 14):
        c.shadow(x, 30, inner=(5 <= x <= 12))
        if 6 <= x <= 12:
            c.shadow(x, 31, inner=False)

    return c.save("mc-ogv2-prop-phone-b.png")


# =============================================================================
# 3. mc-ogv2-prop-phone-c.png (16x32, 1x2)
#    Modern gray-and-cyan urban glass telephone box
# =============================================================================
def gen_phone_c() -> Path:
    c = Canvas(16, 32)
    kuro, steel = R["kuro"], R["steel"]
    glass, teal = R["glass"], R["teal"]
    white, cw = R["white"], R["coolwhite"]

    # --- 3/4 Contemporary Dark-Charcoal Roof + Illuminated Skylight Cap (x=2..13, y=2..8) ---
    c.hline(2, 7, 2, kuro[2])
    c.hline(8, 12, 2, kuro[1])
    c.set(13, 2, kuro[0])

    c.set(2, 3, kuro[3])
    c.hline(3, 7, 3, kuro[5])
    c.hline(8, 11, 3, kuro[4])
    c.set(12, 3, kuro[2])
    c.set(13, 3, kuro[0])

    for y in range(4, 7):
        c.set(2, y, kuro[2])
        c.set(3, y, kuro[4])
        c.set(12, y, kuro[2])
        c.set(13, y, kuro[0])

    # Recessed glowing cyan-white skylight panel on 3/4 roof deck (x=4..11, y=4..6)
    c.set(4, 4, glass[4]); c.hline(5, 7, 4, glass[6]); c.hline(8, 10, 4, glass[5]); c.set(11, 4, glass[3])
    c.set(4, 5, glass[5]); c.hline(5, 6, 5, white[6]); c.hline(7, 8, 5, cw[5]);     c.hline(9, 10, 5, glass[5]); c.set(11, 5, glass[4])
    c.hline(4, 5, 6, glass[4]); c.hline(6, 8, 6, glass[5]); c.hline(9, 10, 6, glass[4]); c.set(11, 6, glass[3])

    c.set(2, 7, kuro[2])
    c.hline(3, 7, 7, kuro[4])
    c.hline(8, 11, 7, kuro[3])
    c.set(12, 7, kuro[1])
    c.set(13, 7, kuro[0])

    # Cantilevered charcoal cornice lip (y=8)
    c.set(2, 8, kuro[2])
    c.hline(3, 6, 8, kuro[5])
    c.hline(7, 10, 8, kuro[4])
    c.hline(11, 12, 8, kuro[2])
    c.set(13, 8, kuro[0])

    # --- Illuminated Cyan-White LED Top Sign Cap (x=2..13, y=9..11) ---
    c.set(2, 9, kuro[1])
    c.set(3, 9, glass[6])
    c.hline(4, 6, 9, white[6])
    c.set(7, 9, teal[5])
    c.hline(8, 10, 9, white[6])
    c.set(11, 9, glass[5])
    c.set(12, 9, glass[4])
    c.set(13, 9, kuro[0])

    c.set(2, 10, kuro[1])
    c.set(3, 10, glass[5])
    c.hline(4, 5, 10, cw[5])
    c.hline(6, 7, 10, glass[5])
    c.hline(8, 10, 10, cw[4])
    c.hline(11, 12, 10, glass[4])
    c.set(13, 10, kuro[0])

    c.set(2, 11, kuro[1])
    c.hline(3, 6, 11, kuro[2])
    c.hline(7, 11, 11, kuro[1])
    c.hline(12, 13, 11, kuro[0])

    # --- Dark-Charcoal Structural Stanchions & Clear Cyan Glass Cabin (x=2..13, y=12..26) ---
    for y in range(12, 27):
        c.set(2, y, kuro[1])
        c.set(3, y, kuro[4] if y <= 16 else kuro[3])
        c.set(12, y, kuro[2] if y <= 19 else kuro[1])
        c.set(13, y, kuro[0])

    # Clear cyan-tinted glass backdrop
    c.rect(4, 12, 6, 24, glass[3])
    c.rect(7, 12, 11, 24, glass[2])
    # 3/4 interior floor visible through lower cyan glass
    c.hline(4, 7, 25, kuro[3])
    c.hline(8, 11, 25, glass[2])
    c.hline(4, 7, 26, kuro[2])
    c.hline(8, 11, 26, glass[1])

    # Crisp diagonal cyan-white glass reflections (shelter-grade specular streaks)
    for gx, gy, gc in [
        (4, 14, cw[5]), (5, 13, white[6]), (6, 12, glass[6]), (4, 15, glass[5]), (5, 14, glass[6]),
        (4, 23, glass[6]), (5, 22, cw[5]), (6, 21, glass[6]), (7, 20, glass[5]),
        (9, 24, glass[5]), (10, 23, glass[6]), (11, 22, glass[5]),
    ]:
        c.set(gx, gy, gc)

    # Metallic silver digital payphone unit & glowing screen inside (x=5..9, y=13..18)
    c.hline(6, 8, 13, cw[5]); c.set(9, 13, steel[4])
    c.set(6, 14, steel[5]); c.set(7, 14, white[6]); c.set(8, 14, teal[5]);  c.set(9, 14, steel[3])
    c.set(6, 15, steel[5]); c.set(7, 15, glass[6]); c.set(8, 15, teal[4]);  c.set(9, 15, steel[3])
    c.set(6, 16, steel[4]); c.set(7, 16, cw[5]);    c.set(8, 16, steel[5]); c.set(9, 16, steel[2])
    c.set(6, 17, steel[4]); c.set(7, 17, teal[5]);  c.set(8, 17, kuro[1]);  c.set(9, 17, steel[2])
    c.hline(6, 8, 18, steel[3]); c.set(9, 18, kuro[1])
    # Metallic handset on left cradle + armored cord
    c.set(5, 14, cw[4])
    c.set(5, 15, steel[3])
    c.set(5, 16, steel[3])
    c.set(5, 17, steel[5])
    c.set(5, 18, kuro[2])

    # Cantilevered frosted glass shelf (y=19) & spider tie-bar (y=20)
    c.hline(4, 5, 19, glass[5])
    c.hline(6, 8, 19, cw[4])
    c.hline(9, 11, 19, glass[4])

    c.hline(4, 9, 20, kuro[2])
    c.set(11, 20, kuro[2])
    # Vertical chrome door bar handle (x=10, y=17..21)
    for hy in range(17, 22):
        c.set(10, hy, white[6] if hy <= 19 else cw[5])

    # Slim metallic support spine in lower glass (x=7..8, y=21..25)
    c.vline(7, 21, 25, steel[4])
    c.vline(8, 21, 25, kuro[2])

    # --- Dark-Charcoal & Brushed-Steel Architectural Plinth (x=2..13, y=27..29) ---
    c.set(2, 27, kuro[1])
    c.hline(3, 4, 27, kuro[4])
    c.hline(5, 9, 27, steel[5])
    c.hline(10, 11, 27, kuro[3])
    c.set(12, 27, kuro[1])
    c.set(13, 27, kuro[0])

    c.set(2, 28, kuro[1])
    c.hline(3, 6, 28, kuro[3])
    c.hline(7, 10, 28, kuro[2])
    c.hline(11, 12, 28, kuro[1])
    c.set(13, 28, kuro[0])

    c.hline(2, 13, 29, kuro[0])

    # --- Grounded Bottom-Right Shadow ---
    for y in range(25, 30):
        c.shadow(14, y, inner=(y >= 27))
        if y >= 27:
            c.shadow(15, y, inner=False)
    for x in range(3, 16):
        if x <= 14:
            c.shadow(x, 30, inner=(4 <= x <= 13))
        if 4 <= x <= 14:
            c.shadow(x, 31, inner=False)

    return c.save("mc-ogv2-prop-phone-c.png")


# =============================================================================
# 4. mc-ogv2-prop-meter-a.png (16x32, 1x2)
#    Japanese curbside parking ticket meter (white/silver curved hood + blue P plate)
# =============================================================================
def gen_meter_a() -> Path:
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro = R["steel"], R["kuro"]
    blue, glass, teal, grn, red = R["blue"], R["glass"], R["teal"], R["green"], R["red"]
    pav, conc = R["pavement"], R["concrete"]

    # --- 3/4 Curved White/Silver Meter Hood (x=3..12, y=5..9; 5px top hood) ---
    c.hline(4, 7, 5, cw[1])
    c.hline(8, 11, 5, steel[2])

    c.set(3, 6, cw[2])
    c.hline(4, 7, 6, white[6])
    c.hline(8, 10, 6, white[5])
    c.set(11, 6, cw[3])
    c.set(12, 6, steel[1])

    c.set(3, 7, cw[3])
    c.hline(4, 8, 7, white[6])
    c.hline(9, 10, 7, cw[5])
    c.set(11, 7, cw[3])
    c.set(12, 7, steel[1])

    c.set(3, 8, cw[2])
    c.hline(4, 6, 8, white[5])
    c.hline(7, 10, 8, cw[4])
    c.set(11, 8, cw[2])
    c.set(12, 8, steel[1])

    # Crisp overhanging hood visor lip (y=9)
    c.set(3, 9, cw[3])
    c.hline(4, 8, 9, white[6])
    c.hline(9, 11, 9, cw[5])
    c.set(12, 9, steel[1])

    # --- Meter Box Front Panel (x=3..12, y=10..16) ---
    for y in range(10, 17):
        c.set(3, y, cw[3] if y <= 13 else (cw[2] if y <= 15 else steel[2]))
        c.set(12, y, steel[1] if y <= 15 else steel[0])

    c.hline(4, 8, 10, cw[2])
    c.hline(9, 11, 10, cw[1])

    # Digital readout slot (x=4..8, y=11..12) + LED & cancel button (x=9..11)
    c.set(4, 11, glass[0]); c.set(5, 11, teal[5]); c.set(6, 11, grn[5]);   c.set(7, 11, teal[4]); c.set(8, 11, glass[0])
    c.set(9, 11, cw[4]);    c.set(10, 11, grn[5]); c.set(11, 11, cw[3])

    c.set(4, 12, glass[1]); c.set(5, 12, teal[4]); c.set(6, 12, glass[5]); c.set(7, 12, grn[4]);  c.set(8, 12, glass[0])
    c.set(9, 12, cw[4]);    c.set(10, 12, red[4]); c.set(11, 12, cw[2])

    # Coin slot bezel & blue instruction strip (y=13..14)
    c.hline(4, 8, 13, white[5])
    c.set(9, 13, steel[5]); c.set(10, 13, cw[5]); c.set(11, 13, cw[3])

    c.set(4, 14, blue[3]); c.set(5, 14, blue[4]); c.set(6, 14, white[6]); c.set(7, 14, cw[4]); c.set(8, 14, white[4])
    c.set(9, 14, steel[5]); c.set(10, 14, kuro[0]); c.set(11, 14, steel[3])

    # Ticket mouth with white parking ticket stub (y=15) & bottom bevel (y=16)
    c.set(4, 15, cw[3]); c.set(5, 15, kuro[0]); c.set(6, 15, white[6]); c.set(7, 15, white[5]); c.set(8, 15, kuro[0])
    c.set(9, 15, steel[3]); c.set(10, 15, kuro[1]); c.set(11, 15, cw[2])

    c.hline(4, 7, 16, steel[2])
    c.hline(8, 11, 16, steel[1])

    # --- Upper Steel Pole Neck (x=6..9, y=17..18) ---
    c.set(6, 17, steel[1]); c.set(7, 17, steel[3]); c.set(8, 17, steel[2]); c.set(9, 17, kuro[0])
    c.set(6, 18, steel[2]); c.set(7, 18, steel[5]); c.set(8, 18, steel[3]); c.set(9, 18, steel[0])

    # --- Royal-Blue [P] Sign Plate on Pole (x=4..11, y=19..24) ---
    c.set(4, 19, blue[1])
    c.hline(5, 8, 19, white[6])
    c.hline(9, 10, 19, cw[4])
    c.set(11, 19, blue[0])

    for y in range(20, 24):
        c.set(4, y, blue[2])
        c.hline(5, 7, y, blue[3])
        c.hline(8, 10, y, blue[2])
        c.set(11, y, blue[0])

    # Crisp 3x4 white 'P' glyph centered at x=6..8, y=20..23
    c.vline(6, 20, 23, white[6])
    c.set(7, 20, white[6]); c.set(8, 20, white[6])
    c.set(8, 21, white[6])
    c.set(7, 22, white[6]); c.set(8, 22, cw[4])

    c.set(4, 24, blue[1])
    c.hline(5, 9, 24, cw[3])
    c.set(10, 24, blue[1])
    c.set(11, 24, blue[0])

    # --- Lower Galvanized Steel Pole (x=6..9, y=25..26) & Bolted Curb Base (x=4..11, y=27..29) ---
    c.set(6, 25, steel[1]); c.set(7, 25, steel[3]); c.set(8, 25, steel[2]); c.set(9, 25, kuro[0])
    c.set(6, 26, steel[2]); c.set(7, 26, steel[5]); c.set(8, 26, steel[3]); c.set(9, 26, steel[0])

    # 3/4 bolted curb base flange
    c.set(4, 27, conc[2])
    c.set(5, 27, white[5])  # left anchor bolt
    c.hline(6, 7, 27, steel[5])
    c.hline(8, 9, 27, steel[4])
    c.set(10, 27, steel[5])  # right anchor bolt
    c.set(11, 27, steel[1])

    c.set(4, 28, pav[1])
    c.hline(5, 7, 28, pav[4])
    c.hline(8, 9, 28, pav[3])
    c.set(10, 28, pav[2])
    c.set(11, 28, pav[0])

    c.hline(4, 8, 29, pav[0])
    c.hline(9, 11, 29, kuro[0])

    # --- Grounded Bottom-Right Shadow ---
    for y in range(27, 30):
        c.shadow(12, y, inner=(y >= 28))
        if y >= 28:
            c.shadow(13, y, inner=False)
    for x in range(5, 14):
        c.shadow(x, 30, inner=(5 <= x <= 12))
        if 6 <= x <= 12:
            c.shadow(x, 31, inner=False)

    return c.save("mc-ogv2-prop-meter-a.png")


# =============================================================================
# 5. mc-ogv2-prop-meter-b.png (16x32, 1x2)
#    Classic single-head urban parking meter (rounded dome + red/green flag)
# =============================================================================
def gen_meter_b() -> Path:
    c = Canvas(16, 32)
    kuro, steel = R["kuro"], R["steel"]
    glass, cw = R["glass"], R["coolwhite"]
    grn, red = R["green"], R["red"]

    # --- 3/4 Dark-Metallic Rounded Dome Head (x=4..11, y=6..17) ---
    # 5px 3/4 rounded dome top crown (y=6..10)
    c.set(6, 6, kuro[3]); c.set(7, 6, kuro[4]); c.set(8, 6, kuro[2]); c.set(9, 6, kuro[1])

    c.set(5, 7, kuro[2]); c.set(6, 7, cw[4]); c.set(7, 7, kuro[6]); c.set(8, 7, kuro[4]); c.set(9, 7, kuro[2]); c.set(10, 7, kuro[0])

    dome_r8 = [kuro[1], kuro[5], kuro[6], kuro[5], kuro[4], kuro[3], kuro[2], kuro[0]]
    dome_r9 = [kuro[1], kuro[4], kuro[5], kuro[4], kuro[3], kuro[2], kuro[1], kuro[0]]
    dome_r10 = [kuro[2], kuro[5], steel[5], kuro[5], kuro[4], kuro[3], kuro[2], kuro[0]]
    for dx in range(8):
        c.set(4 + dx, 8, dome_r8[dx])
        c.set(4 + dx, 9, dome_r9[dx])
        c.set(4 + dx, 10, dome_r10[dx])

    # Arched glass gauge window with tiny green & red time flags + dark pointer needle (y=11..13)
    c.set(4, 11, kuro[2]); c.set(5, 11, glass[3]); c.set(6, 11, cw[5]);    c.set(7, 11, glass[5])
    c.set(8, 11, glass[4]); c.set(9, 11, glass[4]); c.set(10, 11, glass[2]); c.set(11, 11, kuro[0])

    c.set(4, 12, kuro[2]); c.set(5, 12, glass[4]); c.set(6, 12, grn[5]);   c.set(7, 12, grn[4])
    c.set(8, 12, kuro[1]); c.set(9, 12, red[4]);   c.set(10, 12, red[3]);  c.set(11, 12, kuro[0])

    c.set(4, 13, kuro[1]); c.set(5, 13, cw[4]);    c.set(6, 13, grn[4]);   c.set(7, 13, cw[5])
    c.set(8, 13, kuro[0]); c.set(9, 13, red[3]);   c.set(10, 13, cw[3]);   c.set(11, 13, kuro[0])

    # Lower cast-metal coin mechanism body, turn knob & silver coin slot (y=14..17)
    sill_r14 = [kuro[1], kuro[4], kuro[5], kuro[4], kuro[3], kuro[3], kuro[2], kuro[0]]
    mech_r15 = [kuro[1], steel[6], steel[4], kuro[2], cw[4], kuro[0], kuro[2], kuro[0]]
    for dx in range(8):
        c.set(4 + dx, 14, sill_r14[dx])
        c.set(4 + dx, 15, mech_r15[dx])

    c.set(5, 16, kuro[2]); c.set(6, 16, kuro[3]); c.set(7, 16, kuro[3]); c.set(8, 16, kuro[2]); c.set(9, 16, kuro[1]); c.set(10, 16, kuro[0])
    c.set(6, 17, kuro[2]); c.set(7, 17, kuro[4]); c.set(8, 17, kuro[2]); c.set(9, 17, kuro[0])

    # --- Slender Galvanized Steel Pole (x=6..8, y=18..26) ---
    c.set(6, 18, steel[3]); c.set(7, 18, steel[2]); c.set(8, 18, kuro[0])
    for y in range(19, 27):
        c.set(6, y, cw[4] if y in (20, 21) else steel[5])
        c.set(7, y, steel[4] if y == 23 else steel[3])
        c.set(8, y, steel[1])

    # --- Cast-Metal Curb Base Collar (x=5..10, y=27..29) ---
    c.set(5, 27, kuro[2]); c.set(6, 27, steel[5]); c.set(7, 27, steel[4]); c.set(8, 27, steel[3]); c.set(9, 27, kuro[2]); c.set(10, 27, kuro[0])
    c.set(5, 28, kuro[1]); c.set(6, 28, kuro[3]);  c.set(7, 28, kuro[3]);  c.set(8, 28, kuro[2]);  c.set(9, 28, kuro[1]); c.set(10, 28, kuro[0])
    c.hline(5, 10, 29, kuro[0])

    # --- Grounded Bottom-Right Shadow ---
    for y in range(27, 30):
        c.shadow(11, y, inner=(y >= 28))
        if y >= 28:
            c.shadow(12, y, inner=False)
    for x in range(6, 13):
        c.shadow(x, 30, inner=(6 <= x <= 11))
        if 7 <= x <= 11:
            c.shadow(x, 31, inner=False)

    return c.save("mc-ogv2-prop-meter-b.png")


# =============================================================================
# 6. mc-ogv2-prop-meter-c.png (16x32, 1x2)
#    Modern solar-powered Tokyo coin-parking pay kiosk/meter
# =============================================================================
def gen_meter_c() -> Path:
    c = Canvas(16, 32)
    navy, blue = R["navy"], R["blue"]
    steel, kuro = R["steel"], R["kuro"]
    glass, teal, grn = R["glass"], R["teal"], R["green"]
    white, cw = R["white"], R["coolwhite"]
    yel, org = R["yellow"], R["orange"]

    # --- 3/4 Angled Photovoltaic Solar Top Panel (x=3..12, y=4..10; 7px top plane) ---
    c.hline(4, 7, 4, steel[3])
    c.hline(8, 10, 4, steel[2])
    c.set(11, 4, steel[1])

    solar_rows = [
        (5, [cw[4],    blue[4],  glass[6], blue[4],  steel[4], blue[3],  blue[2],  navy[2], navy[1], steel[1]]),
        (6, [cw[4],    glass[6], blue[5],  blue[3],  blue[4],  blue[3],  blue[2],  navy[2], navy[1], steel[1]]),
        (7, [steel[5], glass[5], glass[4], blue[4],  cw[4],    blue[4],  glass[4], blue[3], navy[2], navy[0]]),
        (8, [steel[5], blue[4],  blue[3],  blue[2],  blue[4],  blue[4],  blue[3],  navy[2], navy[1], navy[0]]),
        (9, [steel[5], blue[3],  blue[2],  navy[2],  steel[4], blue[3],  navy[2],  navy[1], navy[0], navy[0]]),
    ]
    for sy, cols in solar_rows:
        for dx, col in enumerate(cols):
            c.set(3 + dx, sy, col)

    # Protruding front silver solar frame lip (y=10)
    c.set(3, 10, steel[3])
    c.hline(4, 7, 10, cw[5])
    c.hline(8, 10, 10, steel[5])
    c.set(11, 10, steel[3])
    c.set(12, 10, navy[0])

    # --- Slim Dark-Navy & Brushed-Silver Vertical Terminal Body (x=3..12, y=11..27) ---
    # Under-solar shadow + glowing cyan/emerald LED availability strip (y=11)
    c.hline(3, 12, 11, navy[0])
    c.set(5, 11, teal[4]); c.set(6, 11, grn[5]); c.set(7, 11, teal[5]); c.set(8, 11, teal[4])

    for y in range(12, 28):
        c.set(3, y, steel[2] if y <= 19 else navy[1])
        c.set(4, y, cw[4] if y <= 16 else (steel[5] if y <= 22 else steel[4]))
        for x in range(5, 12):
            c.set(x, y, navy[2] if (x + y <= 26) else navy[1])
        c.set(12, y, navy[0])

    # Top display brow (y=12)
    c.hline(5, 8, 12, navy[3])
    c.hline(9, 11, 12, navy[2])

    # Glowing touchscreen display (x=5..10, y=13..16)
    c.set(5, 13, white[6]); c.set(6, 13, white[6]); c.set(7, 13, glass[6]); c.set(8, 13, glass[6]); c.set(9, 13, blue[5]); c.set(10, 13, navy[0])
    c.set(5, 14, glass[6]); c.set(6, 14, white[6]); c.set(7, 14, white[6]); c.set(8, 14, glass[5]); c.set(9, 14, blue[4]); c.set(10, 14, navy[0])
    c.set(5, 15, glass[5]); c.set(6, 15, glass[6]); c.set(7, 15, teal[5]);  c.set(8, 15, glass[4]); c.set(9, 15, blue[3]); c.set(10, 15, navy[0])
    c.set(5, 16, blue[3]);  c.set(6, 16, yel[5]);   c.set(7, 16, blue[4]);  c.set(8, 16, grn[5]);   c.set(9, 16, blue[2]); c.set(10, 16, navy[0])

    # Numeric keypad + Tokyo yellow/orange coin-parking badge & silver coin slot (y=18..19)
    c.set(5, 18, cw[4]);    c.set(6, 18, steel[5]); c.set(7, 18, steel[4]); c.set(9, 18, yel[5]); c.set(10, 18, steel[6])
    c.set(5, 19, steel[5]); c.set(6, 19, steel[4]); c.set(7, 19, steel[3]); c.set(9, 19, org[4]); c.set(10, 19, kuro[0])

    # Ticket dispenser mouth + dispensed white/blue parking ticket stub (y=21..22)
    c.hline(5, 8, 21, kuro[0])
    c.set(9, 21, teal[4])
    c.set(10, 21, kuro[1])

    c.set(5, 22, kuro[1])
    c.set(6, 22, white[6])
    c.set(7, 22, white[6])
    c.set(8, 22, blue[4])
    c.set(9, 22, kuro[1])

    # Recessed lower coin-return pocket (y=24..25) & cabinet seam (y=26..27)
    c.hline(6, 8, 24, kuro[0])
    c.hline(6, 8, 25, steel[3])
    c.hline(5, 10, 26, navy[0])
    c.set(10, 27, steel[4])

    # --- Anchored Steel Plinth Base (x=2..13, y=28..29) ---
    c.set(2, 28, steel[2])
    c.hline(3, 5, 28, cw[4])
    c.hline(6, 8, 28, steel[5])
    c.hline(9, 10, 28, steel[4])
    c.hline(11, 12, 28, steel[3])
    c.set(13, 28, kuro[0])

    c.hline(2, 5, 29, kuro[1])
    c.hline(6, 13, 29, kuro[0])

    # --- Grounded Bottom-Right Shadow ---
    for y in range(25, 30):
        if y < 28:
            c.shadow(13, y, inner=True)
            c.shadow(14, y, inner=False)
        else:
            c.shadow(14, y, inner=(y == 29))
    for x in range(3, 15):
        c.shadow(x, 30, inner=(4 <= x <= 13))
        if 4 <= x <= 13:
            c.shadow(x, 31, inner=False)

    return c.save("mc-ogv2-prop-meter-c.png")


def main() -> None:
    funcs = [
        gen_phone_a,
        gen_phone_b,
        gen_phone_c,
        gen_meter_a,
        gen_meter_b,
        gen_meter_c,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
