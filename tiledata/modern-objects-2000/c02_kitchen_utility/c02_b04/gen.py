#!/usr/bin/env python3
"""1-Pass blank-slate pixel-art generator for Modern Objects 2,000 — Batch c02_b04 (소형 주방가전 10종).

All RGB colors come strictly from `harness/object-gen-v2/palettes/fable-city.json`
with binary alpha (0 or 255) and zero #000000 pixels.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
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
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c02-rice-cooker-kr (1x2 = 16x32, FormClass A)
#    Kitchen appliance stand with sleek metallic-red-and-black Korean IH
#    pressure rice cooker on slide-out shelf
# ---------------------------------------------------------------------------
def draw_rice_cooker_kr() -> Path:
    c = Canvas(16, 32)
    cedar = R["cedar"]
    wood = R["wood"]
    white = R["white"]
    cool = R["coolwhite"]
    kuro = R["kuro"]
    steel = R["steel"]
    maple = R["maple"]
    red = R["red"]
    orange = R["orange"]
    sh = R["asphalt"][0]
    sh2 = R["pavement"][0]

    # Grounded bottom-right cast shadow
    c.hline(2, 14, 30, sh)
    c.hline(3, 13, 31, sh2)
    c.vline(14, 18, 30, sh2)

    # Main vertical cabinet frame (x=1..13, y=2..29) — strict vertical walls
    c.rect(1, 7, 13, 29, white[4])
    c.vline(1, 3, 29, cool[0])
    c.vline(13, 3, 29, steel[1])
    c.hline(1, 13, 29, steel[0])

    # FormClass A 5px horizontal oak top plane (y=2..6, x=1..13)
    c.hline(1, 13, 2, wood[2])
    c.set(13, 2, wood[1])
    c.rect(2, 3, 12, 5, cedar[4])
    c.hline(2, 10, 3, cedar[5])
    c.hline(4, 7, 4, cedar[3])
    c.hline(9, 11, 5, cedar[3])
    c.vline(1, 3, 6, wood[2])
    c.vline(13, 3, 6, wood[1])
    # Bright 1px front lip (y=6) + 1px under-eave shadow (y=7)
    c.hline(2, 12, 6, cedar[6])
    c.set(12, 6, cedar[5])
    c.hline(2, 12, 7, cool[1])

    # Open appliance bay interior (x=2..12, y=8..18)
    c.rect(2, 8, 12, 18, kuro[1])
    c.hline(2, 12, 8, kuro[0])
    c.vline(2, 8, 18, kuro[0])
    c.vline(12, 8, 18, kuro[0])
    c.rect(3, 9, 11, 10, kuro[2])

    # Korean Metallic-Red & Black IH Pressure Rice Cooker on slide-out tray
    # Plump Cuckoo-style oval silhouette (x=3..11, y=9..18)
    c.hline(5, 9, 9, maple[2])
    c.hline(4, 10, 10, red[3])
    c.hline(3, 11, 11, red[3])
    c.hline(3, 11, 12, maple[3])
    # Glossy metallic-red lid highlights
    c.hline(5, 7, 10, red[4])
    c.set(5, 10, red[5])
    c.set(4, 11, red[5])
    c.set(5, 11, red[4])
    # Chrome steam pressure vent cap + lock dial on lid top
    c.set(9, 9, steel[5])
    c.set(9, 10, steel[6])
    c.hline(6, 8, 11, steel[5])
    c.set(7, 11, steel[6])
    # Chrome lid trim band (y=13)
    c.hline(4, 10, 13, steel[3])
    c.set(6, 13, steel[6])  # push-release button
    c.set(7, 13, steel[5])
    c.set(3, 13, maple[2])
    c.set(11, 13, maple[1])

    # Rounded metallic-red lower body wrapping cleanly underneath (y=14..18)
    c.rect(3, 14, 11, 17, red[2])
    c.vline(3, 11, 17, maple[1])
    c.vline(4, 14, 17, red[4])
    c.set(4, 14, red[5])
    c.vline(10, 14, 17, maple[2])
    c.vline(11, 11, 17, maple[0])
    c.hline(4, 10, 17, maple[3])
    c.set(5, 17, red[3])
    c.hline(4, 10, 18, kuro[0])

    # Compact black oval IH digital control shield (x=5..9, y=14..16)
    c.rect(5, 14, 9, 16, kuro[1])
    c.set(6, 15, orange[5])  # glowing digital timer/temp LED
    c.set(7, 15, orange[4])
    c.set(8, 15, red[4])
    c.set(7, 16, steel[5])

    # Slide-out shelf protruding forward with chrome rail glides (y=19..20)
    c.hline(2, 12, 19, white[6])
    c.set(2, 19, steel[4])
    c.set(12, 19, steel[3])
    c.hline(2, 12, 20, cool[2])
    c.hline(5, 9, 20, steel[5])

    # Lower cabinet storage door (y=21..28, x=2..12)
    c.hline(2, 12, 21, cool[1])
    c.rect(2, 22, 12, 27, white[5])
    c.vline(2, 22, 27, white[6])
    c.vline(12, 22, 27, white[3])
    c.hline(5, 9, 23, cool[2])
    c.hline(5, 9, 24, white[6])
    c.hline(3, 11, 27, white[3])
    c.hline(2, 12, 28, steel[2])

    return c.save("mo2k-c02-rice-cooker-kr")


# ---------------------------------------------------------------------------
# 2. mo2k-c02-espresso-home (1x1 = 16x16, FormClass B)
#    Chrome-and-cream home espresso machine with portafilter, pressure gauge,
#    and small white demitasse cup
# ---------------------------------------------------------------------------
def draw_espresso_home() -> Path:
    c = Canvas(16, 16)
    steel = R["steel"]
    cream = R["cream"]
    white = R["white"]
    kuro = R["kuro"]
    red = R["red"]
    orange = R["orange"]
    wood = R["wood"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(3, 14, 14, sh)
    c.hline(4, 13, 15, sh)
    c.vline(13, 11, 14, sh)

    # Top 3/4 cup-warming deck with brushed-chrome rail (y=1..4, x=2..12)
    c.hline(3, 11, 1, steel[3])
    c.set(2, 2, steel[2])
    c.set(12, 2, steel[1])
    c.rect(3, 2, 11, 3, cream[5])
    c.hline(3, 10, 2, steel[6])  # shiny chrome guard rail
    c.hline(2, 12, 4, steel[6])  # bright front chrome bevel
    c.set(2, 4, steel[2])
    c.set(12, 4, steel[1])

    # Upper cream-and-chrome control head (y=5..8, x=2..12)
    c.rect(2, 5, 12, 8, cream[4])
    c.vline(2, 3, 13, steel[1])
    c.vline(12, 3, 13, steel[0])
    c.vline(3, 5, 12, cream[6])   # glossy left cream housing pillar
    c.vline(11, 5, 12, cream[2])  # shaded right cream housing pillar
    c.hline(4, 10, 8, steel[2])   # under-head chrome shadow lip

    # Round pressure gauge on left-center (x=4..5, y=6..7)
    c.set(4, 6, white[6])
    c.set(5, 6, steel[5])
    c.set(4, 7, steel[5])
    c.set(5, 7, red[3])           # red pressure needle

    # Brew indicator lamp + chrome rocker switch + steam dial
    c.set(7, 6, orange[4])
    c.set(9, 6, steel[6])
    c.set(9, 7, steel[3])
    c.set(10, 6, kuro[2])         # integrated front-right steam knob

    # Recessed dark stainless brew alcove (y=9..12, x=4..10)
    c.rect(4, 9, 10, 12, kuro[1])

    # Chrome steam wand on left (x=4, y=9..11)
    c.vline(4, 9, 11, steel[5])
    c.set(4, 11, steel[6])

    # Central chrome grouphead (x=6..8, y=9) + angled black portafilter handle!
    c.hline(6, 8, 9, steel[5])
    c.set(7, 9, steel[6])
    # Black portafilter handle angling forward-right cleanly within silhouette
    c.set(8, 10, steel[4])
    c.set(9, 10, kuro[2])
    c.set(10, 10, kuro[0])
    c.set(11, 10, steel[6])       # chrome handle tip overlapping right pillar

    # Small white demitasse cup with dark espresso crema on drip grate (x=6..8, y=11..12)
    c.set(6, 11, white[6])
    c.set(7, 11, wood[2])         # espresso crema visible in 3/4!
    c.set(8, 11, white[5])
    c.set(9, 11, white[4])        # tiny cup handle ear
    c.hline(6, 8, 12, white[5])
    c.set(6, 12, white[6])

    # Forward stainless drip tray (y=13..14, x=2..12)
    c.hline(3, 11, 13, steel[5])
    c.set(3, 13, steel[6])
    c.set(5, 13, steel[1])
    c.set(7, 13, steel[1])
    c.set(9, 13, steel[1])
    c.hline(2, 12, 14, steel[1])
    c.hline(3, 11, 14, steel[2])
    c.set(2, 14, steel[0])
    c.set(12, 14, steel[0])

    return c.save("mo2k-c02-espresso-home")


# ---------------------------------------------------------------------------
# 3. mo2k-c02-toaster-retro (1x1 = 16x16, FormClass A)
#    Pastel-cream rounded 2-slot pop-up toaster with golden toast slices
#    peeking out the top
# ---------------------------------------------------------------------------
def draw_toaster_retro() -> Path:
    c = Canvas(16, 16)
    cream = R["cream"]
    steel = R["steel"]
    yellow = R["yellow"]
    orange = R["orange"]
    fwood = R["floorwood"]
    kuro = R["kuro"]
    white = R["white"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(3, 14, 14, sh)
    c.hline(4, 13, 15, sh)
    c.vline(13, 11, 14, sh)

    # Rounded retro toaster body (x=2..12, y=3..13), FormClass A 5px top (y=3..7)
    c.hline(3, 11, 3, cream[1])
    c.rect(2, 4, 12, 7, cream[5])
    c.vline(2, 4, 12, cream[0])
    c.vline(12, 4, 12, cream[0])

    # Chrome 2-slot top bezel (x=3..11, y=4..6)
    c.rect(3, 4, 11, 6, steel[5])
    c.hline(4, 10, 4, kuro[0])    # rear slot
    c.hline(4, 10, 5, kuro[0])    # front slot

    # Back golden toast slice peeking out of rear slot (x=5..9, y=1..3)
    c.hline(5, 9, 1, fwood[2])
    c.set(4, 2, fwood[2])
    c.set(10, 2, fwood[2])
    c.hline(5, 9, 2, yellow[4])
    c.set(6, 2, yellow[5])

    # Front golden toast slice seated directly into front slot at y=5 (x=5..9, y=3..5)
    c.hline(5, 9, 3, fwood[2])
    c.set(4, 4, fwood[2])
    c.set(10, 4, fwood[2])
    c.hline(5, 9, 4, yellow[4])
    c.set(5, 4, yellow[5])
    c.set(8, 4, orange[4])
    c.hline(5, 9, 5, orange[3])   # base of toast slice disappearing into slot!
    # Chrome front surround of top deck at y=6 + bright 3/4 cream front lip at y=7
    c.hline(3, 11, 6, steel[6])
    c.set(3, 6, cream[5])
    c.set(11, 6, cream[4])
    c.hline(3, 11, 7, cream[6])
    c.set(3, 7, white[6])
    c.set(11, 7, cream[4])

    # Front pastel-cream rounded body (y=8..12, x=3..11)
    c.rect(3, 8, 11, 12, cream[4])
    c.vline(3, 8, 12, cream[6])
    c.set(4, 8, white[6])
    c.vline(4, 9, 11, cream[5])
    c.vline(10, 8, 12, cream[3])
    c.vline(11, 8, 12, cream[2])

    # Retro chrome badge & browning dial
    c.hline(6, 8, 9, steel[6])
    c.set(5, 9, steel[4])
    c.set(7, 11, steel[5])
    c.set(6, 11, cream[2])
    c.set(7, 12, cream[1])

    # Compact side push-down carriage lever attached cleanly on right (x=13, y=8..9)
    c.set(13, 8, steel[5])
    c.set(13, 9, kuro[1])

    # Chrome base skirt & rubber feet (y=13..14)
    c.hline(3, 11, 13, steel[4])
    c.set(3, 13, steel[6])
    c.set(11, 13, steel[2])
    c.set(2, 13, steel[1])
    c.set(12, 13, steel[1])
    c.set(3, 14, kuro[0])
    c.set(11, 14, kuro[0])

    return c.save("mo2k-c02-toaster-retro")


# ---------------------------------------------------------------------------
# 4. mo2k-c02-kettle-gooseneck (1x1 = 16x16, FormClass C)
#    Matte-black electric gooseneck pour-over kettle on digital temperature
#    base beside ceramic dripper
# ---------------------------------------------------------------------------
def draw_kettle_gooseneck() -> Path:
    c = Canvas(16, 16)
    kuro = R["kuro"]
    cedar = R["cedar"]
    wood = R["wood"]
    orange = R["orange"]
    white = R["white"]
    cool = R["coolwhite"]
    glass = R["glass"]
    roof = R["rooftile"]
    sh = R["asphalt"][0]

    # Grounded shadows for base + dripper server
    c.hline(2, 14, 14, sh)
    c.hline(3, 14, 15, sh)

    # 3/4 Square digital kettle power base (x=1..8, y=11..14)
    c.rect(2, 11, 8, 12, kuro[2])
    c.hline(2, 8, 11, kuro[3])
    c.vline(1, 12, 13, kuro[0])
    c.vline(8, 12, 13, kuro[0])
    c.hline(2, 7, 13, kuro[1])
    c.hline(2, 8, 14, kuro[0])
    # Rotary temp knob (left) + glowing warm amber LED temp display (right)
    c.set(2, 13, kuro[4])
    c.set(6, 13, orange[4])
    c.set(7, 13, orange[5])

    # Matte-black Fellow-style kettle body (x=3..7, y=4..12)
    # 3/4 elliptical lid (y=4..5) with warm walnut knob at (5, 3)
    c.set(5, 3, cedar[5])
    c.hline(4, 6, 4, kuro[4])
    c.hline(3, 7, 5, kuro[3])
    c.set(4, 5, kuro[5])

    # Kettle cylinder walls (y=6..11) with crisp matte rim-light for dark floors
    c.rect(3, 6, 7, 11, kuro[2])
    c.vline(3, 5, 11, kuro[1])
    c.vline(4, 6, 11, kuro[3])
    c.set(4, 6, kuro[4])
    c.set(4, 7, kuro[4])
    c.vline(6, 6, 11, kuro[1])
    c.vline(7, 5, 11, kuro[0])
    c.hline(4, 6, 12, kuro[0])

    # Angular counterbalanced handle on left (x=1..2, y=6..10)
    c.set(2, 6, kuro[4])
    c.set(1, 6, kuro[3])
    c.vline(1, 7, 9, kuro[2])
    c.set(1, 10, kuro[1])
    c.set(2, 9, kuro[1])

    # Iconic slender S-curve gooseneck spout on right (x=8..10, y=5..10)
    c.set(8, 10, kuro[2])
    c.set(8, 9, kuro[3])
    c.set(9, 8, kuro[3])
    c.set(9, 7, kuro[4])
    c.set(9, 6, kuro[4])
    c.set(10, 5, kuro[5])  # precision pour tip poised over V60 dripper!
    c.set(10, 6, kuro[2])

    # Right side: Crisp V-shaped white ceramic V60 dripper on glass server (x=10..14, y=7..14)
    c.hline(10, 14, 7, white[6])
    c.set(10, 7, cool[3])
    c.set(14, 7, cool[2])
    c.set(11, 7, wood[2])  # dark coffee grounds visible inside 3/4 rim!
    c.set(12, 7, wood[3])
    c.set(13, 7, wood[2])
    # True V-cone taper (y=8..9) + flat dripper collar flange (y=10)
    c.hline(11, 13, 8, white[5])
    c.set(11, 8, white[6])
    c.set(13, 8, cool[3])
    c.set(12, 9, white[5])
    c.set(11, 9, cool[3])
    c.set(13, 9, cool[2])
    c.hline(10, 13, 10, white[5])
    c.set(13, 10, cool[2])

    # Clear glass carafe server filled with dark amber coffee (y=11..13, x=10..13 + handle x=14)
    c.vline(10, 11, 13, glass[5])
    c.vline(13, 11, 13, glass[2])
    c.set(14, 11, glass[4])  # carafe glass handle with 1px clean right margin
    c.set(14, 12, glass[2])
    c.set(11, 11, glass[6])
    c.set(12, 11, glass[4])
    c.set(11, 12, roof[4])   # warm amber coffee highlight
    c.set(12, 12, wood[2])
    c.set(11, 13, wood[2])
    c.set(12, 13, wood[1])
    c.hline(10, 13, 14, kuro[0])

    return c.save("mo2k-c02-kettle-gooseneck")


# ---------------------------------------------------------------------------
# 5. mo2k-c02-blender-smoothie (1x1 = 16x16, FormClass C)
#    Heavy-duty kitchen countertop blender with clear pitcher filled with
#    bright mango-orange smoothie
# ---------------------------------------------------------------------------
def draw_blender_smoothie() -> Path:
    c = Canvas(16, 16)
    kuro = R["kuro"]
    steel = R["steel"]
    glass = R["glass"]
    cool = R["coolwhite"]
    orange = R["orange"]
    yellow = R["yellow"]
    white = R["white"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(4, 13, 14, sh)
    c.hline(4, 12, 15, sh)
    c.vline(12, 12, 14, sh)

    # Vented black 3/4 elliptical blender lid + center clear plug (x=3..10, y=1..3)
    c.hline(6, 8, 1, cool[4])
    c.set(7, 1, white[6])
    c.hline(4, 10, 2, kuro[3])
    c.set(3, 2, kuro[4])        # left pour spout beak
    c.set(5, 2, kuro[5])
    c.hline(4, 10, 3, kuro[1])
    c.set(4, 3, kuro[2])

    # Clear pitcher walls (x=4..10, y=4..9) filled with bright mango-orange smoothie
    c.vline(4, 4, 9, glass[5])
    c.set(4, 4, glass[6])
    c.set(4, 5, white[6])
    c.vline(10, 4, 9, cool[1])
    c.hline(5, 9, 4, glass[5])
    c.set(9, 4, glass[3])

    # 3/4 elliptical mango-smoothie surface meniscus (y=5, x=5..9)
    c.hline(5, 9, 5, yellow[4])
    c.set(6, 5, yellow[5])
    c.set(9, 5, orange[4])

    # Vibrant mango-orange smoothie body (y=6..9, x=5..9)
    c.rect(5, 6, 9, 9, orange[4])
    c.vline(5, 6, 8, orange[5])
    c.set(6, 6, yellow[4])
    c.vline(8, 6, 9, orange[3])
    c.vline(9, 6, 9, orange[2])
    c.set(8, 6, cool[4])        # pitcher measurement ticks
    c.set(8, 8, cool[4])

    # Sturdy black pitcher handle on right (x=11..12, y=4..8)
    c.hline(11, 12, 4, kuro[3])
    c.vline(12, 5, 8, kuro[2])
    c.set(12, 5, kuro[4])
    c.set(11, 8, kuro[1])

    # Black rubber blade coupling collar (y=10, x=4..10)
    c.hline(4, 10, 10, kuro[1])
    c.set(5, 10, kuro[3])
    c.set(7, 10, steel[4])

    # Heavy brushed-steel & charcoal motor base (x=3..11, y=11..14)
    c.hline(3, 11, 11, steel[5])
    c.set(3, 11, steel[2])
    c.set(11, 11, steel[1])
    c.rect(3, 12, 11, 13, steel[3])
    c.vline(3, 12, 13, steel[1])
    c.vline(4, 12, 13, steel[4])
    c.vline(11, 12, 13, steel[0])
    c.set(5, 12, steel[6])
    c.set(7, 12, kuro[0])
    c.set(7, 13, steel[6])
    c.set(9, 12, orange[4])
    c.hline(3, 11, 14, kuro[0])

    return c.save("mo2k-c02-blender-smoothie")


# ---------------------------------------------------------------------------
# 6. mo2k-c02-stand-mixer-red (1x1 = 16x16, FormClass C)
#    Iconic glossy crimson planetary stand mixer with brushed stainless
#    mixing bowl and whisk
# ---------------------------------------------------------------------------
def draw_stand_mixer_red() -> Path:
    c = Canvas(16, 16)
    red = R["red"]
    maple = R["maple"]
    steel = R["steel"]
    cream = R["cream"]
    white = R["white"]
    kuro = R["kuro"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(3, 14, 14, sh)
    c.hline(4, 13, 15, sh)
    c.vline(13, 12, 14, sh)

    # Glossy crimson tilt-head upper motor housing (x=2..12, y=2..6)
    c.hline(4, 11, 2, maple[2])
    c.hline(3, 12, 3, red[3])
    c.hline(4, 8, 3, red[4])
    c.set(5, 3, red[5])
    c.set(6, 3, white[6])
    c.hline(2, 12, 4, red[3])
    c.set(2, 4, steel[5])       # front chrome attachment hub
    c.set(3, 4, red[4])
    c.set(12, 3, maple[1])
    c.set(12, 4, maple[0])

    # Chrome trim band around tilt-head (y=5)
    c.hline(3, 11, 5, steel[5])
    c.set(4, 5, steel[6])
    c.set(12, 5, steel[2])
    c.set(2, 5, maple[1])
    c.hline(3, 8, 6, maple[1])

    # Rear vertical crimson column on right (x=9..12, y=6..12)
    c.rect(9, 6, 12, 12, red[3])
    c.vline(9, 6, 12, maple[2])
    c.vline(10, 6, 12, red[4])
    c.vline(12, 6, 12, maple[0])
    c.set(11, 6, kuro[1])
    c.set(10, 6, steel[5])

    # Planetary wire whisk descending into bowl (x=4..6, y=6..8)
    c.set(5, 6, steel[6])
    c.set(6, 6, steel[4])
    c.set(4, 7, steel[5])
    c.set(5, 7, white[6])
    c.set(6, 7, steel[5])

    # Brushed stainless steel mixing bowl (x=2..9, y=8..12)
    c.hline(2, 9, 8, steel[5])
    c.set(3, 8, steel[6])
    c.set(2, 8, steel[2])
    c.set(9, 8, steel[2])
    c.set(2, 9, steel[3])
    c.set(3, 9, steel[6])
    c.hline(4, 7, 9, cream[5])
    c.set(5, 9, cream[6])
    c.set(8, 9, steel[4])
    c.set(9, 9, steel[2])

    c.set(1, 9, steel[4])       # small bowl handle ear on left
    c.set(1, 10, steel[2])
    c.rect(2, 10, 8, 11, steel[4])
    c.vline(2, 10, 11, steel[2])
    c.vline(3, 10, 12, steel[5])
    c.vline(4, 10, 12, steel[6])
    c.vline(7, 10, 12, steel[3])
    c.vline(8, 10, 11, steel[2])
    c.vline(9, 10, 11, steel[1])
    c.hline(3, 7, 12, steel[3])
    c.set(4, 12, steel[5])

    # Sculpted crimson 3/4 base plate wrapping underneath (x=2..12, y=13..14)
    c.hline(2, 12, 13, red[3])
    c.hline(3, 6, 13, red[4])
    c.set(2, 13, maple[1])
    c.set(12, 13, maple[0])
    c.hline(2, 12, 14, maple[0])

    return c.save("mo2k-c02-stand-mixer-red")


# ---------------------------------------------------------------------------
# 7. mo2k-c02-balmuda-toaster (1x1 = 16x16, FormClass A)
#    Minimalist matte-black Japanese steam toaster oven with glowing warm
#    interior glass door and knobs
# ---------------------------------------------------------------------------
def draw_balmuda_toaster() -> Path:
    c = Canvas(16, 16)
    kuro = R["kuro"]
    steel = R["steel"]
    orange = R["orange"]
    yellow = R["yellow"]
    fwood = R["floorwood"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(2, 14, 14, sh)
    c.hline(3, 13, 15, sh)
    c.vline(14, 11, 14, sh)

    # Boxy horizontal minimalist body (x=1..13, y=3..13)
    # FormClass A 5px matte-black 3/4 top plane (y=3..7, x=1..13)
    c.hline(1, 13, 3, kuro[2])
    c.set(1, 3, kuro[1])
    c.set(13, 3, kuro[0])
    c.rect(2, 4, 12, 6, kuro[2])
    c.hline(2, 11, 4, kuro[3])
    c.hline(3, 6, 4, kuro[4])   # crisp top-left matte sheen so top pops on dark floors
    c.vline(1, 4, 13, kuro[1])
    c.vline(13, 4, 13, kuro[0])

    # Balmuda 5cc steam water inlet cap centered on top-front (x=6..7, y=5)
    c.set(6, 5, kuro[5])
    c.set(7, 5, orange[3])

    # Front top edge & sleek protruding bar handle (y=7) + under-handle shadow (y=8)
    c.hline(2, 12, 7, kuro[4])
    c.hline(3, 10, 7, kuro[5])
    c.set(3, 7, steel[5])
    c.hline(2, 12, 8, kuro[0])

    # Front vertical door & control panel (y=9..12, x=2..12)
    c.rect(2, 9, 12, 12, kuro[1])
    c.vline(2, 9, 12, kuro[2])

    # Iconic shaped warm-glowing oven glass window (x=3..9, y=9..12)
    c.rect(3, 9, 9, 12, orange[3])
    c.set(3, 9, kuro[1])
    c.set(9, 9, kuro[1])
    c.hline(4, 8, 9, yellow[4])
    c.set(5, 9, yellow[5])
    c.hline(4, 8, 10, yellow[5])
    c.hline(5, 7, 11, fwood[3])
    c.set(4, 11, orange[4])
    c.set(8, 11, orange[4])
    c.hline(4, 8, 12, orange[2])

    # Right control column (x=10..12, y=9..12): two minimalist dials with amber ring dot
    c.set(11, 9, kuro[4])
    c.set(12, 9, orange[4])
    c.set(11, 11, kuro[4])
    c.set(11, 12, orange[5])

    # Bottom bezel & short feet (y=13..14)
    c.hline(1, 13, 13, kuro[0])
    c.hline(2, 12, 13, kuro[1])
    c.set(2, 14, kuro[0])
    c.set(12, 14, kuro[0])

    return c.save("mo2k-c02-balmuda-toaster")


# ---------------------------------------------------------------------------
# 8. mo2k-c02-food-processor (1x1 = 16x16, FormClass C)
#    Compact white-and-steel food processor with clear chopping bowl and
#    herb garnish
# ---------------------------------------------------------------------------
def draw_food_processor() -> Path:
    c = Canvas(16, 16)
    white = R["white"]
    cool = R["coolwhite"]
    steel = R["steel"]
    glass = R["glass"]
    fol = R["foliage"]
    green = R["green"]
    red = R["red"]
    orange = R["orange"]
    kuro = R["kuro"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(3, 14, 14, sh)
    c.hline(4, 13, 15, sh)
    c.vline(13, 12, 14, sh)

    # Vertical feed-tube chute & pusher on lid (x=6..8, y=1..2)
    c.hline(6, 8, 1, white[5])
    c.set(6, 2, glass[6])
    c.set(7, 2, cool[4])
    c.set(8, 2, cool[2])

    # Smooth 3/4 elliptical clear bowl lid (x=3..10, y=3..4)
    c.hline(4, 9, 3, cool[4])
    c.set(5, 3, glass[6])
    c.set(6, 3, white[6])
    c.hline(3, 10, 4, cool[4])
    c.set(4, 4, white[6])
    c.set(3, 4, cool[2])
    c.set(10, 4, cool[1])

    # Wide cylindrical clear work bowl (x=3..10, y=5..9)
    c.rect(4, 5, 9, 7, glass[5])
    c.vline(3, 5, 9, cool[1])
    c.vline(4, 5, 7, white[6])
    c.vline(9, 5, 7, glass[3])
    c.vline(10, 5, 9, cool[0])

    # Central stainless S-blade spindle inside bowl (x=6..7, y=5..7)
    c.vline(6, 5, 7, steel[6])
    c.vline(7, 5, 7, steel[3])
    c.set(5, 7, steel[5])

    # Chopped fresh green herbs & red pepper garnish at bowl bottom (y=8..9, x=4..9)
    c.hline(4, 9, 8, fol[5])
    c.set(4, 8, green[4])
    c.set(6, 8, red[3])
    c.set(8, 8, fol[4])
    c.set(9, 8, fol[3])
    c.hline(4, 9, 9, fol[4])
    c.set(5, 9, fol[6])
    c.set(7, 9, fol[3])
    c.set(8, 9, orange[4])
    c.set(9, 9, fol[2])

    # Interlocking safety handle column on right (x=11..12, y=4..9)
    c.set(11, 4, white[4])
    c.vline(11, 5, 9, cool[2])
    c.vline(12, 5, 9, cool[0])
    c.set(11, 6, white[5])

    # Sturdy white-and-brushed-steel motor base (x=2..11, y=10..14)
    c.hline(2, 11, 10, white[6])
    c.set(2, 10, cool[1])
    c.set(11, 10, cool[0])
    c.rect(2, 11, 11, 13, white[4])
    c.vline(2, 11, 13, cool[0])
    c.vline(3, 11, 12, white[6])
    c.vline(10, 11, 12, cool[3])
    c.vline(11, 11, 13, steel[1])

    # Brushed steel lower band + 3 paddle buttons (ON / PULSE / OFF)
    c.hline(3, 10, 13, steel[4])
    c.set(4, 12, steel[5])
    c.set(6, 12, orange[4])
    c.set(8, 12, kuro[2])
    c.hline(2, 11, 14, steel[0])

    return c.save("mo2k-c02-food-processor")


# ---------------------------------------------------------------------------
# 9. mo2k-c02-waffle-maker (1x1 = 16x16, FormClass A)
#    Mint-green clamshell waffle iron with golden waffle grid peeking out
#    and ready LED
# ---------------------------------------------------------------------------
def draw_waffle_maker() -> Path:
    c = Canvas(16, 16)
    teal = R["teal"]
    midori = R["midori"]
    yellow = R["yellow"]
    orange = R["orange"]
    fwood = R["floorwood"]
    kuro = R["kuro"]
    steel = R["steel"]
    green = R["green"]
    white = R["white"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(3, 14, 14, sh)
    c.hline(4, 13, 15, sh)
    c.vline(13, 11, 14, sh)

    # FormClass A Mint-green clamshell upper lid (x=2..12, y=3..8 -> 6px 3/4 top!)
    c.hline(3, 11, 3, teal[2])
    c.rect(2, 4, 12, 7, teal[4])
    c.vline(2, 4, 8, teal[1])
    c.vline(12, 4, 8, teal[0])
    c.hline(3, 10, 4, teal[5])
    c.set(4, 4, white[6])
    c.rect(4, 5, 9, 6, teal[3])
    c.hline(4, 8, 5, teal[4])
    # Glowing green Ready LED indicator jewel on top-right of lid
    c.set(10, 5, green[5])
    c.set(10, 6, teal[2])
    # Crisp 1px front bevel of top lid at y=8
    c.hline(3, 11, 8, teal[5])
    c.set(11, 8, teal[3])

    # Golden Belgian waffle checkerboard grid peeking out (y=9..10, x=3..11)
    c.set(2, 9, kuro[1])
    c.set(12, 9, kuro[0])
    c.set(2, 10, kuro[1])
    c.set(12, 10, kuro[0])
    for x in range(3, 12):
        if x % 2 == 1:
            c.set(x, 9, yellow[4])
            c.set(x, 10, fwood[2])
        else:
            c.set(x, 9, orange[3])
            c.set(x, 10, yellow[4])
    c.set(3, 9, yellow[5])
    c.set(11, 10, orange[2])

    # Lower mint-green clamshell base (y=11..13, x=2..12)
    c.rect(2, 11, 12, 12, teal[3])
    c.vline(2, 11, 13, teal[0])
    c.vline(3, 11, 12, teal[4])
    c.vline(11, 11, 12, teal[2])
    c.vline(12, 11, 13, teal[0])
    c.hline(3, 11, 13, midori[0])

    # Cool-touch black front latch handle jutting forward (x=5..9, y=12..13)
    c.hline(5, 9, 12, kuro[3])
    c.set(7, 12, steel[5])
    c.hline(5, 9, 13, kuro[1])

    return c.save("mo2k-c02-waffle-maker")


# ---------------------------------------------------------------------------
# 10. mo2k-c02-soda-maker (1x1 = 16x16, FormClass C)
#     Sleek vertical matte-white sparkling water carbonator with clear
#     bubbling bottle attached
# ---------------------------------------------------------------------------
def draw_soda_maker() -> Path:
    c = Canvas(16, 16)
    white = R["white"]
    cool = R["coolwhite"]
    steel = R["steel"]
    glass = R["glass"]
    kuro = R["kuro"]
    sh = R["asphalt"][0]

    # Grounded bottom-right shadow
    c.hline(4, 13, 14, sh)
    c.hline(4, 12, 15, sh)
    c.vline(13, 12, 14, sh)

    # Sleek SodaStream-style overhanging top head (x=3..11, y=1..5)
    c.hline(4, 10, 1, cool[1])
    c.set(3, 2, cool[1])
    c.set(11, 2, cool[0])
    c.rect(4, 2, 10, 3, white[5])
    c.hline(4, 8, 2, white[6])
    # Top circular carbonation push button (x=8..9, y=2)
    c.set(8, 2, steel[6])
    c.set(9, 2, kuro[2])
    # Front bevel of overhanging head (y=4..5)
    c.hline(3, 11, 4, white[6])
    c.set(3, 4, cool[1])
    c.set(11, 4, cool[1])
    c.hline(3, 10, 5, white[3])
    # Quick-lock silver carbonating nozzle collar under overhang (x=8..10, y=5)
    c.set(8, 5, steel[5])
    c.set(9, 5, steel[4])
    c.set(10, 5, steel[2])

    # Vertical slim matte-white rear CO2 cylinder column (x=3..6, y=3..13)
    c.rect(3, 5, 6, 13, white[4])
    c.vline(3, 3, 13, cool[0])
    c.vline(4, 4, 13, white[6])
    c.vline(6, 5, 12, cool[2])

    # Clear sparkling water bottle locked under nozzle (x=7..11, y=6..12)
    c.vline(7, 6, 11, glass[6])  # bright glass left edge specular
    c.vline(11, 6, 11, glass[2])
    c.rect(8, 6, 10, 11, glass[4])
    c.vline(10, 6, 11, glass[3])
    # Distinct rising fizz bubbles inside sparkling water!
    c.set(9, 6, glass[5])        # carbonation jet from nozzle
    c.set(8, 8, white[6])
    c.set(10, 7, white[6])
    c.set(9, 10, white[6])
    c.set(8, 11, glass[6])
    # Chrome/charcoal bottle bottom cap (y=12, x=8..10)
    c.hline(8, 10, 12, steel[3])
    c.set(8, 12, steel[5])

    # Integrated 3/4 base platform + stainless drip grate (x=3..12, y=13..14)
    c.hline(3, 11, 13, white[5])
    c.set(3, 13, cool[0])
    c.set(12, 13, cool[0])
    c.hline(8, 10, 13, steel[4])
    c.set(9, 13, steel[2])
    c.hline(3, 12, 14, cool[0])
    c.hline(4, 11, 14, cool[1])

    return c.save("mo2k-c02-soda-maker")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x dual-tone inspection sheet at BATCH_DIR/preview_4x.png."""
    scale = 4
    cols = 5
    cell_w = 140
    cell_h = 176
    pad = 16
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h), (42, 44, 56, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        r, col = divmod(idx, cols)
        ox = pad + col * cell_w
        oy = pad + r * cell_h
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)

        # Left sub-card: dark slate background; Right sub-card: warm light kitchen floor tone
        draw.rectangle([ox + 4, oy + 4, ox + 66, oy + 144], fill=(32, 30, 48, 255), outline=(84, 76, 104, 255))
        draw.rectangle([ox + 70, oy + 4, ox + 132, oy + 144], fill=(214, 196, 180, 255), outline=(148, 128, 138, 255))

        for bx in (ox + 35 - up.width // 2, ox + 101 - up.width // 2):
            by = oy + 136 - up.height
            sheet.alpha_composite(up, (bx, by))

        label = p.stem.replace("mo2k-c02-", "")
        draw.text((ox + 6, oy + 150), label[:20], fill=(238, 242, 242, 255))

    out = BATCH_DIR / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    paths = [
        draw_rice_cooker_kr(),
        draw_espresso_home(),
        draw_toaster_retro(),
        draw_kettle_gooseneck(),
        draw_blender_smoothie(),
        draw_stand_mixer_red(),
        draw_balmuda_toaster(),
        draw_food_processor(),
        draw_waffle_maker(),
        draw_soda_maker(),
    ]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites and {preview}")


if __name__ == "__main__":
    main()
