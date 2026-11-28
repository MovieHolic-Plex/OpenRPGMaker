#!/usr/bin/env python3
"""OGv2 Phase-2 Wave 04 (P2-04): Korean Boulevard Banner Lamps, Sidewalk Shop Signs & Concrete Transformer Pole.

Pure 1-Pass procedural pixel-art generator locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-prop-kr-lamp-flags.png  (16x48) - Korean boulevard streetlamp with twin LED arms & festival banner flags
  2. mc-prop-kr-sign-cafe.png   (16x32) - Korean sidewalk cafe walnut 3/4 signboard with iced coffee art
  3. mc-prop-kr-sign-conv.png   (16x32) - Korean convenience store illuminated lightbox (1+1 promo & water-tank base)
  4. mc-prop-kr-sign-pharm.png  (16x32) - Korean pharmacy illuminated signboard (emerald cross & crisp '약' glyph)
  5. mc-prop-kr-sign-food.png   (16x32) - Korean restaurant crimson/cream menu lightbox (steaming gukbap bowl)
  6. mc-prop-kr-pole-trans.png  (16x64) - Korean spun-concrete utility pole with transformer, splice box & hazard wrap
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa = max(0, x0)
        xb = min(self.w - 1, x1)
        ya = max(0, y0)
        yb = min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.dot(x0 + dx, y0 + dy, fg)


# ==============================================================================
# 1. mc-prop-kr-lamp-flags.png (16x48, 1x3 tiles)
#    Korean Boulevard Streetlamp with Twin Curved LED Arms & Festival Banners
# ==============================================================================
def gen_lamp_flags() -> Canvas:
    cv = Canvas(16, 48)

    # --- Central Pole Shaft (y=1..40) ---
    # Top finial cap (3/4 metallic tip at y=1..2)
    cv.dot(7, 1, P["steel"][6])
    cv.dot(8, 1, P["steel"][4])
    cv.dot(7, 2, P["kuro"][4])
    cv.dot(8, 2, P["kuro"][2])

    # Upper & mid dark-metallic shaft (x=7..8, y=3..37)
    for y in range(3, 38):
        cv.dot(7, y, P["kuro"][3])
        cv.dot(8, y, P["kuro"][1])

    # Decorative pole collars
    for cy in (10, 13, 33):
        cv.dot(7, cy, P["steel"][4])
        cv.dot(8, cy, P["steel"][2])

    # Lower tapered shaft transition (x=6..9, y=38..40)
    for y in range(38, 41):
        cv.dot(6, y, P["kuro"][2])
        cv.dot(7, y, P["kuro"][4])
        cv.dot(8, y, P["kuro"][2])
        cv.dot(9, y, P["kuro"][0])

    # --- Twin Curved LED Luminaire Arms at Top (y=1..10) ---
    # Left curved arm arching from pole (x=6, y=7) up to (x=3..5, y=2..4) and out to x=0..4
    left_arch_hi = [(6, 6), (6, 5), (5, 3), (4, 2), (3, 2)]
    left_arch_lo = [(6, 7), (5, 4), (4, 3), (3, 3)]
    for ax, ay in left_arch_hi:
        cv.dot(ax, ay, P["kuro"][4])
    for ax, ay in left_arch_lo:
        cv.dot(ax, ay, P["kuro"][1])
    # Under-arm scroll gusset brace (y=7..9)
    cv.dot(6, 9, P["kuro"][2])
    cv.dot(5, 8, P["kuro"][3])
    cv.dot(5, 7, P["kuro"][2])

    # Right curved arm arching symmetrically from (x=9, y=7) to x=11..15
    right_arch_hi = [(9, 6), (9, 5), (10, 3), (11, 2), (12, 2)]
    right_arch_lo = [(9, 7), (10, 4), (11, 3), (12, 3)]
    for ax, ay in right_arch_hi:
        cv.dot(ax, ay, P["kuro"][3])
    for ax, ay in right_arch_lo:
        cv.dot(ax, ay, P["kuro"][0])
    cv.dot(9, 9, P["kuro"][1])
    cv.dot(10, 8, P["kuro"][2])
    cv.dot(10, 7, P["kuro"][1])

    # Left 3/4 Aerodynamic LED Luminaire Head (x=0..4, y=3..6)
    cv.hline(1, 3, 3, P["steel"][5])   # 3/4 top die-cast housing plane
    cv.hline(0, 4, 4, P["kuro"][3])
    cv.dot(0, 4, P["kuro"][2])
    cv.dot(0, 5, P["kuro"][1])
    cv.hline(1, 3, 5, P["white"][6])   # bright LED emitter core
    cv.dot(4, 5, P["yellow"][5])
    cv.hline(1, 3, 6, P["yellow"][5])  # warm downward lens glow

    # Right 3/4 Aerodynamic LED Luminaire Head (x=11..15, y=3..6)
    cv.hline(12, 14, 3, P["steel"][5])
    cv.hline(11, 15, 4, P["kuro"][2])
    cv.dot(15, 4, P["kuro"][1])
    cv.dot(15, 5, P["kuro"][0])
    cv.dot(11, 5, P["yellow"][5])
    cv.hline(12, 14, 5, P["white"][6])
    cv.hline(12, 14, 6, P["yellow"][5])

    # --- Pair of Korean District Festival Vertical Banner Flags (y=14..32) ---
    # Top & bottom steel mounting crossbar rods (y=14 and y=32)
    for ry in (14, 32):
        cv.hline(1, 14, ry, P["steel"][4])
        cv.dot(1, ry, P["steel"][6])    # left ball finial
        cv.dot(14, ry, P["steel"][5])   # right ball finial
        cv.dot(7, ry, P["kuro"][3])     # center pole bracket
        cv.dot(8, ry, P["kuro"][1])

    # Mid-banner tension tie clips at y=23
    cv.dot(6, 23, P["steel"][3])
    cv.dot(9, 23, P["steel"][2])

    # LEFT FLAG (x=1..5, y=15..31): Coral-Red District Festival Banner
    for fy in range(15, 32):
        base = P["red"][4] if fy < 23 else P["red"][3]
        cv.dot(1, fy, P["red"][3] if fy < 23 else P["red"][2])
        cv.hline(2, 4, fy, base)
        cv.dot(5, fy, P["red"][2] if fy < 25 else P["red"][1])
    # Decorative festival wave & gold ribbon motif near bottom (y=28..31)
    cv.hline(2, 4, 28, P["orange"][4])
    cv.dot(2, 29, P["yellow"][4])
    cv.dot(3, 29, P["orange"][5])
    cv.dot(4, 29, P["red"][4])
    cv.hline(2, 4, 30, P["yellow"][4])
    cv.hline(1, 5, 31, P["red"][1])
    # Cream Hangul vertical strokes on coral-red flag ('축' / '제', x=2..4)
    cv.bitmap(2, 16, [
        ".#.",
        "###",
        ".#.",
        "###",
    ], P["cream"][6])
    cv.bitmap(2, 21, [
        "##.",
        ".##",
        "#.#",
        ".#.",
    ], P["cream"][6])
    # Small blossom accent at y=26..27
    cv.dot(3, 26, P["yellow"][5])
    cv.dot(2, 27, P["cream"][5])
    cv.dot(4, 27, P["cream"][5])

    # RIGHT FLAG (x=10..14, y=15..31): Cobalt-Blue Cultural Festival Banner
    for fy in range(15, 32):
        base = P["blue"][4] if fy < 23 else P["blue"][3]
        cv.dot(10, fy, P["blue"][3] if fy < 23 else P["blue"][2])
        cv.hline(11, 13, fy, base)
        cv.dot(14, fy, P["blue"][2] if fy < 25 else P["blue"][1])
    # Decorative teal/cyan wave motif near bottom (y=28..31)
    cv.hline(11, 13, 28, P["teal"][4])
    cv.dot(11, 29, P["blue"][4])
    cv.dot(12, 29, P["glass"][5])
    cv.dot(13, 29, P["teal"][5])
    cv.hline(11, 13, 30, P["glass"][5])
    cv.hline(10, 14, 31, P["blue"][1])
    # Cream Hangul vertical strokes on cobalt-blue flag ('문' / '화', x=11..13)
    cv.bitmap(11, 16, [
        "###",
        "#.#",
        "###",
        ".#.",
    ], P["cream"][6])
    cv.bitmap(11, 21, [
        ".#.",
        "###",
        ".#.",
        "###",
    ], P["cream"][6])
    cv.dot(12, 26, P["teal"][5])
    cv.dot(11, 27, P["cream"][5])
    cv.dot(13, 27, P["cream"][5])

    # --- Octagonal Cast-Metallic Base (y=41..47) ---
    # y=41: 3/4 octagonal top bevel collar (x=5..10)
    cv.dot(5, 41, P["kuro"][3])
    cv.hline(6, 8, 41, P["steel"][4])
    cv.dot(9, 41, P["kuro"][3])
    cv.dot(10, 41, P["kuro"][2])

    # y=42..44: Fluted octagonal pedestal with inspection hatch
    for by in range(42, 45):
        cv.dot(5, by, P["kuro"][2])
        cv.dot(6, by, P["kuro"][4])   # sunlit left-front facet
        cv.dot(7, by, P["kuro"][3])   # center facet (service door)
        cv.dot(8, by, P["kuro"][2])
        cv.dot(9, by, P["kuro"][1])   # shaded right-front facet
        cv.dot(10, by, P["kuro"][0])  # dark right side facet
    cv.dot(7, 42, P["steel"][5])      # inspection plate security bolt
    cv.dot(7, 44, P["kuro"][1])       # hatch bottom seam

    # y=45: Stepped lower octagonal plinth top plane (x=4..11)
    cv.dot(4, 45, P["kuro"][2])
    cv.hline(5, 8, 45, P["steel"][4])
    cv.hline(9, 10, 45, P["kuro"][2])
    cv.dot(11, 45, P["kuro"][1])

    # y=46: Anchor flange with silver bolts (x=3..12)
    cv.hline(3, 12, 46, P["kuro"][1])
    cv.dot(3, 46, P["kuro"][2])
    cv.dot(12, 46, P["kuro"][0])
    for bx in (4, 7, 10):
        cv.dot(bx, 46, P["steel"][5])

    # y=47: Octagonal bottom rim & pavement contact shadow (x=4..11)
    cv.hline(4, 11, 47, P["pavement"][0])
    cv.hline(5, 9, 47, P["kuro"][0])

    return cv


# ==============================================================================
# 2. mc-prop-kr-sign-cafe.png (16x32, 1x2 tiles)
#    Korean Sidewalk Cafe Standing Walnut 3/4 Signboard
# ==============================================================================
def gen_sign_cafe() -> Canvas:
    cv = Canvas(16, 32)

    # --- Ground Contact Shadow (y=30) ---
    cv.hline(2, 13, 30, P["pavement"][0])

    # --- Rear 3/4 A-Frame Support Leg & Brass Spreader Bar (x=12..14, y=5..28) ---
    cv.vline(12, 5, 11, P["wood"][2])
    cv.vline(13, 8, 19, P["wood"][1])
    cv.vline(14, 15, 27, P["wood"][0])
    cv.vline(13, 20, 27, P["wood"][2])
    # Brass folding spreader bar bridging front & rear legs
    cv.hline(12, 13, 18, P["yellow"][3])
    cv.dot(12, 17, P["steel"][4])

    # --- Weighted Cast-Iron / Stone Ballast Base Shelf (x=1..14, y=26..29) ---
    # 3/4 top surface of weighted base tray + heavy ballast block
    cv.hline(2, 13, 27, P["kuro"][3])
    cv.hline(3, 9, 26, P["stone"][2])     # heavy slate ballast weight block on tray
    cv.hline(4, 8, 26, P["stone"][3])     # top highlight of weight block
    cv.dot(6, 26, P["steel"][4])          # metal carry ring on weight
    cv.hline(3, 9, 27, P["kuro"][2])
    # Front/side thickness of weighted base plate (y=28..29)
    cv.hline(1, 12, 28, P["kuro"][1])
    cv.hline(13, 14, 28, P["kuro"][0])
    cv.hline(1, 13, 29, P["kuro"][0])

    # --- Warm Walnut Wood 3/4 Front Frame (x=1..12, y=3..29) ---
    # Top 3/4 walnut cap plane (y=3) with brass hinges
    cv.hline(2, 11, 3, P["cedar"][5])
    cv.dot(4, 3, P["yellow"][4])
    cv.dot(9, 3, P["yellow"][4])
    # Upper walnut frame rail (y=4)
    cv.hline(1, 11, 4, P["wood"][5])
    cv.dot(1, 4, P["wood"][2])
    cv.dot(12, 4, P["wood"][1])

    # Left & right walnut stiles + 3/4 side edge (y=5..25)
    for wy in range(5, 26):
        cv.dot(1, wy, P["wood"][1])
        cv.dot(2, wy, P["wood"][5] if wy % 6 != 0 else P["wood"][4])
        cv.dot(11, wy, P["wood"][4] if wy % 7 != 0 else P["wood"][3])
        cv.dot(12, wy, P["wood"][1])

    # Lower walnut frame rail (y=24..25) & front walnut legs (y=26..29)
    cv.hline(2, 11, 24, P["cedar"][5])    # 3/4 inner bottom ledge highlight
    cv.hline(1, 11, 25, P["wood"][4])
    cv.dot(1, 25, P["wood"][1])
    cv.dot(12, 25, P["wood"][0])
    # Front-left & front-right walnut legs seated into weighted base
    for ly in range(26, 30):
        cv.dot(1, ly, P["wood"][1])
        cv.dot(2, ly, P["wood"][4])
        cv.dot(10, ly, P["wood"][3])
        cv.dot(11, ly, P["wood"][1])

    # --- Cream Menu Board Surface (x=3..10, y=5..23) ---
    cv.hline(3, 10, 5, P["cream"][3])     # recessed top inner shadow
    cv.rect(3, 6, 10, 23, P["cream"][6])
    cv.vline(10, 6, 23, P["cream"][5])    # subtle warm edge shading

    # Top Korean Hangul cafe header strokes ('커피', y=6..8)
    cv.bitmap(4, 6, [
        "##.",
        ".##",
        "..#",
    ], P["wood"][1])
    cv.bitmap(8, 6, [
        "##",
        "##",
        "##",
    ], P["wood"][2])
    cv.dot(8, 7, P["cream"][6])           # hollow counter for '피'-like look
    cv.hline(4, 9, 9, P["cream"][3])      # delicate menu divider rule

    # Iced Coffee Cup Pixel Art (x=4..9, y=10..18)
    # Green cafe straw poking above dome lid
    cv.dot(7, 10, P["green"][3])
    cv.dot(8, 10, P["green"][4])
    cv.dot(6, 11, P["green"][3])
    # Clear dome lid & rim (y=11..12)
    cv.dot(5, 11, P["coolwhite"][5])
    cv.hline(7, 8, 11, P["coolwhite"][4])
    cv.hline(4, 9, 12, P["coolwhite"][3])
    cv.hline(5, 8, 12, P["white"][6])
    # Ice cubes + layered espresso/milk swirl (y=13..14)
    cv.dot(5, 13, P["white"][6])
    cv.dot(6, 13, P["wood"][5])
    cv.dot(7, 13, P["white"][6])
    cv.dot(8, 13, P["cream"][4])
    cv.dot(5, 14, P["wood"][4])
    cv.dot(6, 14, P["white"][6])
    cv.dot(7, 14, P["wood"][5])
    cv.dot(8, 14, P["wood"][3])
    # Kraft cup sleeve ('홀더') with green emblem dot (y=15..16)
    cv.hline(5, 8, 15, P["cedar"][4])
    cv.dot(5, 15, P["cedar"][5])
    cv.dot(6, 15, P["green"][3])
    cv.hline(5, 8, 16, P["cedar"][3])
    cv.dot(5, 16, P["cedar"][4])
    # Rich dark iced coffee bottom & clear cup base (y=17..18)
    cv.dot(5, 17, P["wood"][4])
    cv.hline(6, 7, 17, P["wood"][2])
    cv.dot(8, 17, P["wood"][1])
    cv.hline(5, 8, 18, P["coolwhite"][3])
    cv.hline(6, 7, 18, P["wood"][2])

    # Hangul Menu Item & Price Strokes (y=20..22)
    cv.hline(4, 6, 20, P["wood"][2])
    cv.dot(8, 20, P["red"][3])
    cv.dot(9, 20, P["orange"][3])
    cv.hline(4, 7, 22, P["wood"][2])
    cv.dot(9, 22, P["red"][3])

    return cv


# ==============================================================================
# 3. mc-prop-kr-sign-conv.png (16x32, 1x2 tiles)
#    Korean Convenience Store Illuminated Lightbox ('편의점 1+1 입간판')
# ==============================================================================
def gen_sign_conv() -> Canvas:
    cv = Canvas(16, 32)

    # --- Ground Contact Shadow (y=30) ---
    cv.hline(2, 13, 30, P["pavement"][0])

    # --- 3/4 Standing Illuminated Lightbox Cabinet (x=1..13, y=2..23) ---
    # 3/4 Top bezel plane (y=2)
    cv.hline(2, 12, 2, P["teal"][4])
    cv.hline(3, 10, 2, P["teal"][5])

    # Outer front bezel & 3/4 right side depth (y=3..23)
    cv.box(1, 3, 11, 23, P["coolwhite"][2], P["white"][6])
    cv.vline(12, 3, 23, P["steel"][3])    # 3/4 side aluminum housing
    cv.vline(13, 3, 23, P["kuro"][2])     # dark back trim of 3/4 side

    # --- Teal / White / Orange Convenience Header Band (y=3..7) ---
    # Teal top stripe (y=3..4)
    cv.hline(2, 10, 3, P["teal"][4])
    cv.hline(2, 10, 4, P["teal"][3])
    cv.hline(12, 13, 3, P["teal"][2])
    cv.hline(12, 13, 4, P["teal"][1])
    # Crisp white pin-stripe divider (y=5)
    cv.hline(2, 10, 5, P["white"][6])
    cv.dot(12, 5, P["coolwhite"][4])
    # Vivid orange lower header band (y=6..7)
    cv.hline(2, 10, 6, P["orange"][4])
    cv.hline(2, 10, 7, P["orange"][3])
    cv.hline(12, 13, 6, P["orange"][2])
    cv.hline(12, 13, 7, P["orange"][1])

    # --- Glowing White Acrylic Panel (x=2..10, y=8..22) ---
    cv.rect(2, 8, 10, 22, P["white"][6])
    cv.vline(2, 8, 22, P["coolwhite"][5])
    cv.vline(10, 8, 22, P["coolwhite"][5])

    # '1+1' Yellow Promo Badge (x=2..10, y=9..13)
    cv.rect(2, 9, 10, 13, P["yellow"][4])
    cv.hline(3, 9, 9, P["yellow"][5])     # bright top highlight
    cv.hline(3, 9, 13, P["orange"][4])    # warm bottom rim
    # Crisp '1+1' numerals centered at x=3..9, y=10..12 (zero touching pixels!)
    cv.bitmap(3, 10, [
        "#..#..#",
        "#.###.#",
        "#..#..#",
    ], P["red"][1])

    # Chilled PET Drink Bottle Pixel Art (x=3..5, y=15..20)
    cv.dot(4, 14, P["orange"][4])         # screw cap
    cv.hline(3, 5, 15, P["glass"][5])     # bottle shoulder
    cv.rect(3, 16, 5, 20, P["teal"][4])
    cv.vline(3, 16, 20, P["teal"][5])     # bottle highlight
    cv.vline(5, 16, 20, P["teal"][2])     # bottle right shade
    cv.hline(3, 5, 17, P["orange"][4])    # label stripe
    cv.dot(4, 18, P["white"][6])          # label sparkle

    # Bento Lunchbox ('도시락') Pixel Art (x=6..9, y=16..20)
    cv.box(6, 16, 9, 20, P["kuro"][2], P["white"][6])
    cv.dot(7, 17, P["white"][6])          # steamed rice compartment
    cv.dot(7, 18, P["white"][5])
    cv.dot(8, 17, P["yellow"][4])         # rolled egg / cutlet compartment
    cv.dot(8, 18, P["orange"][4])
    cv.dot(7, 19, P["red"][4])            # spicy side dish
    cv.dot(8, 19, P["green"][4])          # green garnish

    # Mini Korean promo caption strokes at bottom of acrylic (y=21..22)
    cv.hline(3, 5, 21, P["teal"][2])
    cv.hline(7, 9, 21, P["orange"][3])

    # --- Steel Neck Collars (y=24) & Dark-Charcoal Water-Tank Base (y=25..29) ---
    cv.rect(3, 24, 4, 24, P["steel"][4])
    cv.rect(8, 24, 9, 24, P["steel"][3])
    cv.dot(10, 24, P["kuro"][2])

    # 3/4 Molded Dark-Charcoal Water-Tank Base ('물통 받침대', NEVER #000000!)
    cv.hline(2, 13, 25, P["kuro"][3])     # visible 3/4 top plane of tank
    cv.hline(2, 12, 26, P["asphalt"][3])
    cv.dot(11, 25, P["blue"][4])          # iconic blue screw-on water fill cap!
    cv.dot(12, 25, P["blue"][2])
    # Molded structural ribs on front & dark 3/4 right side (y=27..29)
    cv.rect(1, 27, 12, 29, P["kuro"][1])
    cv.rect(13, 26, 14, 29, P["kuro"][0])
    cv.hline(2, 11, 27, P["kuro"][2])     # upper front chamfer highlight
    for rx in (3, 6, 9):
        cv.vline(rx, 27, 29, P["kuro"][0])  # vertical tank ribs

    return cv


# ==============================================================================
# 4. mc-prop-kr-sign-pharm.png (16x32, 1x2 tiles)
#    Korean Pharmacy Illuminated Signboard ('약국 녹십자 입간판')
# ==============================================================================
def gen_sign_pharm() -> Canvas:
    cv = Canvas(16, 32)

    # --- Glowing White/Mint 3/4 Acrylic Box (x=1..13, y=2..23) ---
    # 3/4 Top mint-emerald cap plane (y=2)
    cv.hline(2, 12, 2, P["green"][4])
    cv.hline(3, 10, 2, P["teal"][5])

    # Emerald/mint frame & 3/4 translucent side housing (y=3..23)
    cv.box(1, 3, 11, 23, P["green"][3], P["white"][6])
    cv.vline(11, 3, 23, P["green"][2])
    cv.vline(12, 3, 23, P["teal"][4])     # glowing mint 3/4 side acrylic strip
    cv.vline(13, 3, 23, P["green"][1])    # rear frame trim

    # Luminous white/mint inner face (x=2..10, y=4..22)
    cv.rect(2, 4, 10, 22, P["white"][6])
    cv.hline(2, 10, 4, P["teal"][5])      # soft mint upper inner glow
    cv.hline(2, 10, 22, P["coolwhite"][5])

    # --- Iconic Emerald-Green Cross Emblem ('녹십자', x=3..9, y=5..11) ---
    # Soft mint inner-corner halo pixels
    for hx, hy in ((4, 6), (8, 6), (4, 10), (8, 10)):
        cv.dot(hx, hy, P["teal"][5])
    # Outer cross arms (7x7 cross centered at x=6, y=8)
    cv.rect(5, 5, 7, 11, P["green"][3])
    cv.rect(3, 7, 9, 9, P["green"][3])
    # Shaded right/bottom edges of cross for crisp relief
    cv.vline(7, 5, 11, P["green"][2])
    cv.hline(3, 9, 9, P["green"][2])
    # Bright emerald core + center highlight
    cv.vline(6, 6, 10, P["green"][4])
    cv.hline(4, 8, 8, P["green"][4])
    cv.dot(6, 8, P["green"][5])

    # Delicate mint divider bar (y=12)
    cv.hline(3, 9, 12, P["teal"][5])

    # --- Crisp Korean '약' Character (x=3..9, y=13..21, 7x9 grid) ---
    # 'ㅇ' (x=3..5, y=13..17) + 'ㅑ' (x=7..9, y=13..17) + 'ㄱ' 받침 (x=4..8, y=19..21)
    cv.bitmap(3, 13, [
        ".#..#..",
        "#.#.###",
        "#.#.#..",
        "#.#.###",
        ".#..#..",
        ".......",
        ".#####.",
        ".....#.",
        ".....#.",
    ], P["green"][1])
    # Subtle deep-ink emphasis on primary strokes for razor-sharp readability
    cv.vline(7, 13, 17, P["green"][0])
    cv.hline(4, 8, 19, P["green"][0])
    cv.vline(8, 19, 21, P["green"][0])

    # --- Heavy Wheeled Steel Base ('바퀴 달린 철제 받침대', y=24..30) ---
    # Twin steel support stanchions (y=24..25)
    cv.vline(3, 24, 25, P["steel"][5])
    cv.vline(4, 24, 25, P["steel"][3])
    cv.vline(8, 24, 25, P["steel"][5])
    cv.vline(9, 24, 25, P["steel"][3])
    cv.dot(11, 24, P["kuro"][2])          # power cable grommet

    # Heavy 3/4 rectangular steel base plate (x=1..14, y=26..28)
    cv.hline(2, 13, 26, P["steel"][5])    # 3/4 top brushed-steel plane
    cv.hline(3, 9, 26, P["steel"][6])     # specular steel sheen
    cv.hline(1, 12, 27, P["steel"][3])    # front steel apron
    cv.hline(13, 14, 27, P["steel"][1])   # 3/4 side edge
    cv.hline(1, 12, 28, P["steel"][2])
    cv.dot(13, 28, P["kuro"][1])

    # Heavy-duty caster wheels ('바퀴') at corners + pavement shadow (y=28..30)
    cv.hline(4, 9, 30, P["pavement"][0])
    # Front-left caster (x=2..3, y=29..30)
    cv.dot(2, 29, P["steel"][4])
    cv.dot(3, 29, P["kuro"][2])
    cv.hline(2, 3, 30, P["kuro"][0])
    # Front-right caster (x=10..11, y=29..30)
    cv.dot(10, 29, P["steel"][4])
    cv.dot(11, 29, P["kuro"][2])
    cv.hline(10, 11, 30, P["kuro"][0])
    # Rear-right 3/4 caster peeking out (x=13..14, y=28..29)
    cv.dot(13, 28, P["steel"][3])
    cv.hline(13, 14, 29, P["kuro"][0])

    return cv


# ==============================================================================
# 5. mc-prop-kr-sign-food.png (16x32, 1x2 tiles)
#    Korean Restaurant Crimson/Cream Illuminated Menu Lightbox ('식당 입간판')
# ==============================================================================
def gen_sign_food() -> Canvas:
    cv = Canvas(16, 32)

    # --- Ground Contact Shadow (y=30) ---
    cv.hline(2, 13, 30, P["pavement"][0])

    # --- 3/4 Crimson & Warm-Cream Illuminated Lightbox (x=1..13, y=2..23) ---
    # 3/4 Top crimson hood plane (y=2)
    cv.hline(2, 12, 2, P["red"][4])
    cv.hline(3, 9, 2, P["red"][5])

    # Outer crimson frame & 3/4 side housing (y=3..23)
    cv.box(1, 3, 11, 23, P["red"][2], P["cream"][6])
    cv.vline(1, 3, 23, P["red"][3])       # lit left crimson bezel
    cv.vline(11, 3, 23, P["red"][1])      # right front bezel
    cv.vline(12, 3, 23, P["red"][0])      # 3/4 right side crimson depth
    cv.vline(13, 3, 23, P["kuro"][1])     # rear metal housing edge

    # --- Crimson Header Band with Glowing Hangul Strokes (y=3..7) ---
    cv.rect(2, 3, 10, 6, P["red"][2])
    cv.hline(2, 10, 3, P["red"][3])
    # Glowing cream/gold Hangul header strokes ('식당', x=3..9, y=4..6)
    cv.bitmap(3, 4, [
        ".#.",
        "#.#",
        "###",
    ], P["yellow"][5])
    cv.bitmap(7, 4, [
        "###",
        "#..",
        "###",
    ], P["yellow"][5])
    # Warm amber accent trim stripe (y=7)
    cv.hline(2, 10, 7, P["orange"][4])

    # --- Warm Cream Backlit Panel (x=2..10, y=8..22) ---
    cv.rect(2, 8, 10, 22, P["cream"][6])
    cv.vline(2, 8, 22, P["orange"][5])    # warm amber backlit inner edge glow
    cv.vline(10, 8, 22, P["cream"][5])
    cv.hline(2, 10, 22, P["orange"][5])

    # Steaming Gukbap / Ramyeon Bowl Icon (x=3..9, y=9..17)
    # Curly hot steam wisps rising (y=9..11)
    cv.dot(5, 9, P["orange"][4])
    cv.dot(4, 10, P["red"][4])
    cv.dot(6, 10, P["white"][6])
    cv.dot(6, 11, P["orange"][4])
    cv.dot(7, 9, P["orange"][4])
    cv.dot(8, 10, P["red"][4])

    # Rich toppings & spicy red broth at bowl mouth (y=12..13)
    cv.dot(4, 12, P["yellow"][4])         # golden ramyeon noodles
    cv.dot(5, 12, P["white"][6])          # boiled egg half
    cv.dot(6, 12, P["green"][4])          # chopped green scallion
    cv.dot(7, 12, P["red"][4])            # rich spicy gukbap broth
    cv.dot(8, 12, P["yellow"][4])
    cv.dot(3, 13, P["kuro"][2])           # earthen ttukbaegi / bowl rim left
    cv.hline(4, 8, 13, P["red"][3])       # bubbling red soup surface
    cv.dot(6, 13, P["orange"][4])
    cv.dot(9, 13, P["kuro"][2])           # bowl rim right

    # Rounded Korean ttukbaegi / red-banded bowl body (y=14..17)
    cv.dot(3, 14, P["kuro"][2])
    cv.dot(4, 14, P["red"][3])
    cv.hline(5, 7, 14, P["red"][4])       # classic red ceramic band
    cv.dot(8, 14, P["red"][2])
    cv.dot(9, 14, P["kuro"][1])

    cv.dot(3, 15, P["kuro"][1])
    cv.dot(4, 15, P["kuro"][3])           # glazed earthenware sheen
    cv.hline(5, 7, 15, P["kuro"][2])
    cv.hline(8, 9, 15, P["kuro"][0])

    cv.hline(4, 8, 16, P["kuro"][1])
    cv.dot(5, 16, P["kuro"][2])
    cv.hline(5, 7, 17, P["kuro"][0])      # bowl foot ring

    # Hangul Menu Name & Price Lines (y=19..21)
    cv.hline(3, 6, 19, P["red"][1])
    cv.hline(8, 9, 19, P["red"][3])
    cv.hline(3, 5, 21, P["wood"][1])
    cv.dot(6, 21, P["red"][1])
    cv.hline(8, 9, 21, P["red"][3])

    # --- Sturdy Brushed-Steel Stand Base (y=24..29) ---
    # Tubular stainless uprights + gussets (y=24..26)
    for sy in range(24, 27):
        cv.dot(3, sy, P["steel"][5])
        cv.dot(4, sy, P["steel"][3])
        cv.dot(8, sy, P["steel"][5])
        cv.dot(9, sy, P["steel"][3])
    cv.dot(5, 26, P["steel"][3])
    cv.dot(10, 26, P["steel"][2])

    # 3/4 Heavy brushed-steel base plate (x=1..14, y=27..29)
    cv.hline(2, 13, 27, P["steel"][5])    # 3/4 top steel deck
    cv.hline(4, 8, 27, P["steel"][6])     # bright steel highlight
    cv.hline(1, 12, 28, P["steel"][3])    # front steel edge
    cv.hline(13, 14, 28, P["steel"][1])   # 3/4 right edge
    cv.hline(1, 13, 29, P["kuro"][1])     # dark anti-slip base pads

    return cv


# ==============================================================================
# 6. mc-prop-kr-pole-trans.png (16x64, 1x4 tiles)
#    Authentic Korean Concrete Utility Pole ('변압기 전신주')
# ==============================================================================
def gen_pole_trans() -> Canvas:
    cv = Canvas(16, 64)

    # --- 1) Spun-Concrete Grey Pole Shaft (y=1..62) ---
    # 3/4 Conical spun-concrete top cap (x=5..7, y=1)
    cv.dot(5, 1, P["concrete"][6])
    cv.dot(6, 1, P["concrete"][5])
    cv.dot(7, 1, P["concrete"][3])

    # Upper tapered concrete shaft (x=5..7, y=2..29)
    for y in range(2, 30):
        cv.dot(5, y, P["concrete"][5])
        cv.dot(6, y, P["concrete"][4])
        cv.dot(7, y, P["concrete"][2])

    # Mid concrete shaft widening 1px (x=5..8, y=30..47)
    for y in range(30, 48):
        cv.dot(5, y, P["concrete"][5])
        cv.dot(6, y, P["concrete"][4])
        cv.dot(7, y, P["concrete"][3])
        cv.dot(8, y, P["concrete"][1])

    # Climbing step bolts ('발판볼트') along left/right of shaft
    for sy in (20, 27, 32, 45):
        cv.dot(4, sy, P["steel"][4])

    # --- 2) Top Steel Crossarm with Porcelain Insulators (y=2..10) ---
    # Galvanized steel crossarm ('완철', x=0..14, y=5..6)
    cv.hline(0, 14, 5, P["steel"][6])     # 3/4 top flange highlight
    cv.hline(0, 14, 6, P["steel"][3])     # front steel web
    cv.dot(6, 6, P["steel"][5])           # center through-bolt

    # Four ribbed porcelain insulators ('자기 애자') at y=2..4
    for ix in (1, 5, 10, 13):
        # Top conductor tie & ceramic cap (y=2)
        cv.dot(ix, 2, P["kuro"][2])
        cv.dot(ix + 1, 2, P["coolwhite"][5])
        # Upper porcelain skirt (y=3)
        cv.dot(ix, 3, P["white"][6])
        cv.dot(ix + 1, 3, P["coolwhite"][3])
        # Lower porcelain rib (y=4)
        cv.dot(ix, 4, P["coolwhite"][4])
        cv.dot(ix + 1, 4, P["coolwhite"][2])

    # Diagonal galvanized steel V-braces ('암타이', y=7..10)
    cv.dot(2, 7, P["steel"][4])
    cv.dot(3, 8, P["steel"][4])
    cv.dot(4, 9, P["steel"][4])
    cv.dot(11, 7, P["steel"][3])
    cv.dot(10, 8, P["steel"][3])
    cv.dot(9, 9, P["steel"][3])
    cv.hline(5, 7, 10, P["steel"][3])     # steel pole band clamp
    cv.dot(6, 10, P["steel"][5])

    # Cutout switch (COS) on left side (x=3..4, y=12..15) + primary drop wire
    cv.dot(3, 12, P["steel"][3])
    cv.dot(3, 13, P["white"][6])
    cv.dot(3, 14, P["coolwhite"][3])
    cv.dot(4, 15, P["steel"][3])
    cv.vline(11, 11, 13, P["kuro"][2])    # high-voltage drop lead into bushing

    # --- 3) Cylindrical Light-Grey Pole-Mounted Transformer ('주상변압기', y=14..28) ---
    # Steel mounting bands wrapping concrete pole at y=17 and y=25
    for by in (17, 25):
        cv.hline(5, 8, by, P["steel"][3])
        cv.dot(6, by, P["steel"][5])

    # Twin high-voltage porcelain bushings ('부싱') on top of tank (y=14..15)
    for bx in (9, 12):
        cv.dot(bx, 14, P["steel"][5])     # terminal cap
        cv.dot(bx, 15, P["brick"][2])     # brown glazed ceramic insulator bushing
    cv.dot(10, 15, P["wood"][3])          # secondary low-voltage bushing

    # 3/4 Elliptical Domed Transformer Lid (x=8..14, y=16..17)
    cv.hline(9, 13, 16, P["coolwhite"][5])  # visible 3/4 top lid surface
    cv.dot(10, 16, P["white"][6])
    cv.hline(8, 14, 17, P["steel"][4])      # clamped lid rim ring
    cv.dot(8, 17, P["steel"][5])
    cv.dot(14, 17, P["steel"][2])

    # Cylindrical Light-Grey Tank Body + Vertical Cooling Fins (x=8..14, y=18..27)
    for ty in range(18, 28):
        cv.dot(8, ty, P["coolwhite"][3])    # left curve edge
        cv.dot(9, ty, P["coolwhite"][5])    # cylindrical highlight
        cv.dot(10, ty, P["coolwhite"][4])   # mid-light body
        cv.dot(11, ty, P["coolwhite"][3])   # mid body
        # Vertical radiator cooling fins ('방열핀') on x=12..14 (y=19..26)
        if 19 <= ty <= 26:
            cv.dot(12, ty, P["coolwhite"][4])  # fin ridge 1
            cv.dot(13, ty, P["steel"][2])      # deep fin shadow groove
            cv.dot(14, ty, P["coolwhite"][2])  # outer fin ridge 2
        else:
            cv.dot(12, ty, P["coolwhite"][2])
            cv.dot(13, ty, P["steel"][3])
            cv.dot(14, ty, P["steel"][2])

    # KEPCO-style warning dot & capacity stencil on tank front (y=19..21)
    cv.dot(10, 19, P["red"][3])
    cv.hline(10, 11, 21, P["blue"][2])

    # Rounded bottom rim of transformer tank (y=28)
    cv.hline(9, 13, 28, P["steel"][2])
    cv.dot(9, 28, P["steel"][3])
    cv.dot(13, 28, P["steel"][1])

    # --- 4) Telecom Fiber-Optic Splice Box ('광케이블 단자함', y=34..42) ---
    # 3/4 Sloped weatherproof top hood (x=3..9, y=34)
    cv.hline(3, 9, 34, P["coolwhite"][5])
    cv.dot(9, 34, P["concrete"][3])

    # Front door (x=3..7) + 3/4 side wall (x=8..9) at y=35..41
    cv.box(3, 35, 7, 41, P["concrete"][3], P["coolwhite"][4])
    cv.vline(3, 35, 41, P["coolwhite"][5])  # lit left edge
    cv.rect(8, 35, 9, 41, P["concrete"][2]) # 3/4 right side depth
    cv.vline(9, 35, 41, P["concrete"][1])
    # Telecom operator color stripe & silver latch on door
    cv.dot(4, 36, P["orange"][4])
    cv.dot(5, 36, P["teal"][3])
    cv.vline(6, 38, 39, P["steel"][5])

    # Bottom cable gland ports (y=42)
    cv.hline(4, 8, 42, P["kuro"][1])
    cv.dot(5, 42, P["steel"][3])

    # Coiled dark fiber-optic slack loop ('여장 케이블 링') on right bracket (x=10..12, y=35..40)
    cv.hline(10, 11, 35, P["kuro"][2])
    cv.dot(10, 36, P["kuro"][2])
    cv.dot(12, 36, P["kuro"][1])
    cv.dot(10, 37, P["kuro"][1])
    cv.dot(12, 37, P["kuro"][1])
    cv.dot(10, 38, P["kuro"][1])
    cv.dot(12, 38, P["kuro"][0])
    cv.dot(10, 39, P["kuro"][1])
    cv.dot(12, 39, P["kuro"][0])
    cv.hline(10, 11, 40, P["kuro"][0])

    # Pole ID number plate ('전주 번호찰', x=5..7, y=44..46) + steel riser pipe (x=9, y=43..61)
    cv.rect(5, 44, 7, 46, P["coolwhite"][5])
    cv.hline(5, 7, 44, P["blue"][3])
    cv.dot(6, 45, P["kuro"][2])
    for ry in range(43, 62):
        cv.dot(9, ry, P["steel"][3] if ry % 5 != 0 else P["steel"][4])

    # --- 5) Iconic Yellow & Charcoal Diagonal Hazard Warning Band (y=48..61) ---
    # Top & bottom dark collar borders (x=4..8, y=48 and y=61)
    cv.hline(4, 8, 48, P["kuro"][1])
    cv.dot(4, 48, P["kuro"][2])
    cv.hline(4, 8, 61, P["kuro"][0])
    cv.dot(4, 61, P["kuro"][1])

    # Cylindrical 45-degree diagonal yellow & charcoal hazard stripes (x=4..8, y=49..60)
    yellow_cyl = [
        P["yellow"][5],
        P["yellow"][4],
        P["yellow"][4],
        P["yellow"][3],
        P["yellow"][2],
    ]
    charcoal_cyl = [
        P["kuro"][2],
        P["kuro"][1],
        P["kuro"][1],
        P["kuro"][0],
        P["kuro"][0],
    ]
    for hy in range(49, 61):
        for dx in range(5):
            hx = 4 + dx
            is_yellow = ((dx + (hy - 49)) % 4) < 2
            cv.dot(hx, hy, yellow_cyl[dx] if is_yellow else charcoal_cyl[dx])

    # --- 6) Concrete Ground Collar & Sidewalk Socket (y=62..63) ---
    cv.dot(3, 62, P["concrete"][4])
    cv.hline(4, 6, 62, P["concrete"][5])
    cv.hline(7, 8, 62, P["concrete"][3])
    cv.dot(9, 62, P["concrete"][2])
    cv.hline(3, 10, 63, P["pavement"][0])
    cv.hline(4, 8, 63, P["concrete"][0])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-prop-kr-lamp-flags.png", gen_lamp_flags),
        ("mc-prop-kr-sign-cafe.png", gen_sign_cafe),
        ("mc-prop-kr-sign-conv.png", gen_sign_conv),
        ("mc-prop-kr-sign-pharm.png", gen_sign_pharm),
        ("mc-prop-kr-sign-food.png", gen_sign_food),
        ("mc-prop-kr-pole-trans.png", gen_pole_trans),
    ]

    failed = False
    print(f"{'Sprite':<30} {'Size':<8} {'Opaque':>7} {'Colors':>7} {'PV':>4} {'AV':>4} {'Black':>6}  {'Status':<6}  {'SHA256'}")
    print("-" * 138)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<30} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6}  {status:<6}  {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
