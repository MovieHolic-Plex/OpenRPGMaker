#!/usr/bin/env python3
"""Gold-standard object-gen-v2 generator for micro-batch modern_city-b12 (10 items, 16x32 each).

Bespoke pixel-by-pixel authoring using ONLY locked palette colors from hunter-gate.json.
Zero generic box templates; distinct non-boxy silhouettes, clear 3/4 top-down orthographic
depth, upper-left lighting, material-colored outlines, and grounded contact shadows.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b12_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.px(x, y, c)

    def vline(x_self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            x_self.px(x, y, c)

    def fill(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.px(x, y, c)

    def save(self, path: Path) -> None:
        self.img.save(path, "PNG")


def draw_umbrella_stand(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-home-umbrella-stand (16x32): 빨강·남색·투명 우산을 꽂은 스테인리스 통."""
    c = Canvas(16, 32)
    steel = R["steel"]
    white = R["white"]
    kuro = R["kuro"]
    maple = R["maple"]
    red = R["red"]
    navy = R["navy"]
    glass = R["glass"]
    cha = R["cha"]

    # Ground contact shadow (elliptical, shifted 1px right for upper-left light)
    c.hline(5, 12, 30, kuro[0])
    c.px(12, 29, kuro[0])
    c.px(13, 29, kuro[0])

    # --- Back Cylindrical Rim & Dark Hollow (y=14..17, drawn BEFORE umbrellas enter it!) ---
    c.hline(5, 10, 14, steel[3])
    c.px(4, 15, steel[3])
    c.hline(5, 10, 15, kuro[1])
    c.px(11, 15, steel[2])
    c.px(3, 16, steel[2])
    c.hline(4, 11, 16, kuro[0])
    c.px(12, 16, steel[0])
    c.hline(4, 11, 17, kuro[0])

    # --- Center-back Navy Umbrella (tallest, y=2..17) ---
    c.hline(7, 8, 2, cha[7])
    c.px(6, 3, cha[6])
    c.px(6, 4, cha[4])
    c.px(9, 3, cha[5])
    c.px(9, 4, cha[4])
    c.px(8, 5, steel[5])  # chrome ferrule ring
    c.vline(6, 7, 17, navy[1])
    c.vline(7, 6, 17, navy[4])
    c.vline(8, 6, 17, navy[3])
    c.vline(9, 7, 17, navy[0])
    c.px(7, 10, navy[2])
    c.px(8, 10, white[5])  # snap button

    # --- Left Red Umbrella (leaning slightly left, y=4..17) ---
    c.hline(3, 4, 4, cha[7])
    c.px(2, 5, cha[6])
    c.px(2, 6, cha[4])
    c.px(5, 5, cha[5])
    c.px(5, 6, cha[4])
    c.px(5, 7, steel[5])
    c.px(4, 8, maple[2])
    c.px(5, 8, maple[5])
    c.px(6, 8, maple[2])
    for y in range(9, 18):
        xo = 0 if y < 13 else 1
        c.px(3 + xo, y, maple[1])
        c.px(4 + xo, y, maple[5] if y < 14 else maple[4])
        c.px(5 + xo, y, maple[3])
        c.px(6 + xo, y, red[0])
    c.px(4, 12, maple[2])
    c.px(5, 12, cha[7])

    # --- Right Clear Vinyl Umbrella (leaning slightly right, y=5..17) ---
    c.hline(11, 12, 5, white[6])
    c.px(13, 6, white[5])
    c.px(13, 7, white[3])
    c.px(11, 6, white[4])
    c.px(11, 7, steel[5])
    for y in range(8, 18):
        xb = 10 if y < 12 else 9
        c.px(xb, y, glass[3])
        c.px(xb + 1, y, white[6] if y % 2 == 0 else glass[6])
        c.px(xb + 2, y, glass[5])
        c.px(xb + 3, y, glass[2])
    c.px(10, 12, white[6])

    # --- Cylindrical Brushed Stainless Body & Curved Front Elliptical Lip (y=17..29) ---
    col_shade = {
        3: steel[1],
        4: steel[4],
        5: steel[6],
        6: white[5],
        7: steel[5],
        8: steel[4],
        9: steel[3],
        10: steel[2],
        11: steel[1],
        12: steel[0],
    }
    for y in range(18, 28):
        for x in range(3, 13):
            c.px(x, y, col_shade[x])

    # Smooth curved 3/4 elliptical front lip wrapping in front of umbrellas (y=17..18)
    c.px(3, 17, steel[2])
    c.px(4, 17, steel[5])
    c.px(11, 17, steel[3])
    c.px(12, 17, steel[0])
    c.px(4, 18, steel[5])
    c.hline(5, 8, 18, white[6])
    c.hline(9, 10, 18, steel[5])
    c.px(11, 18, steel[2])

    # Rolled decorative middle bead ring (y=23)
    c.px(3, 23, steel[1])
    c.px(4, 23, steel[5])
    c.hline(5, 7, 23, white[6])
    c.hline(8, 9, 23, steel[5])
    c.hline(10, 11, 23, steel[2])
    c.px(12, 23, steel[0])

    # Punched round ventilation holes (two neat rows at y=20 and y=25)
    for hx in (5, 7, 9, 11):
        c.px(hx, 20, kuro[1])
        c.px(hx, 25, kuro[1])

    # Rounded elliptical drip-tray bottom base (y=28..29)
    c.px(3, 28, steel[0])
    c.px(4, 28, steel[3])
    c.hline(5, 8, 28, steel[5])
    c.hline(9, 10, 28, steel[3])
    c.px(11, 28, steel[1])
    c.px(12, 28, kuro[0])
    c.px(4, 29, steel[1])
    c.hline(5, 8, 29, steel[2])
    c.hline(9, 10, 29, steel[1])
    c.px(11, 29, kuro[0])

    return c


def draw_konbini_hot_snack(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-konbini-hot-snack (16x32): 불 켜진 유리 상자 속 치킨·고로케·핫도그."""
    c = Canvas(16, 32)
    steel = R["steel"]
    white = R["white"]
    kuro = R["kuro"]
    maple = R["maple"]
    red = R["red"]
    orange = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    glass = R["glass"]
    ibushi = R["ibushi"]

    # Ground contact shadow
    c.hline(3, 14, 30, kuro[0])
    c.px(13, 29, kuro[0])

    # --- Upper Warmer Showcase Hood (y=3..8, x=2..13, 5px deep 3/4 top plane) ---
    c.hline(3, 12, 3, maple[1])
    c.px(2, 4, maple[1])
    c.hline(3, 12, 4, maple[4])
    c.px(13, 4, maple[1])
    for y in (5, 6):
        c.px(2, y, maple[1])
        c.hline(3, 8, y, maple[5] if y == 5 else maple[4])
        c.hline(9, 12, y, maple[4] if y == 5 else maple[3])
        c.px(13, y, maple[0])
    # Crisp 1px top-front highlight lip (y=7)
    c.px(2, 7, maple[2])
    c.hline(3, 9, 7, orange[5])
    c.hline(10, 12, 7, orange[4])
    c.px(13, 7, maple[0])
    # Illuminated sign fascia strip (y=8)
    c.px(2, 8, maple[0])
    c.hline(3, 12, 8, maple[2])
    c.px(4, 8, white[6])
    c.px(5, 8, orange[5])
    c.px(6, 8, white[6])
    c.hline(8, 11, 8, orange[4])
    c.px(13, 8, maple[0])

    # --- Lit Glass Showcase Chamber (y=9..17, x=2..13) ---
    c.fill(3, 9, 12, 17, cha[1])
    c.hline(3, 12, 9, orange[4])  # warm halogen ceiling glow
    c.vline(2, 9, 17, steel[3])
    c.vline(13, 9, 17, steel[0])

    # Upper rack (y=10..13): Crispy fried chicken & golden croquettes
    # Chicken drumsticks on left (x=4..7)
    c.px(4, 10, orange[5])
    c.px(5, 10, orange[4])
    c.px(4, 11, orange[4])
    c.px(5, 11, aka[4])
    c.px(6, 11, orange[5])
    c.px(7, 11, cha[7])  # bone/crust tip
    c.hline(4, 6, 12, orange[3])
    # Golden oval croquettes on right (x=8..11)
    c.px(8, 11, orange[5])
    c.px(9, 11, orange[4])
    c.px(8, 12, orange[3])
    c.px(9, 12, cha[3])
    c.px(10, 11, orange[5])
    c.px(11, 11, orange[4])
    c.px(10, 12, orange[3])
    c.px(11, 12, cha[3])
    # Chrome wire rack shelf (y=13)
    c.hline(3, 12, 13, steel[5])
    c.px(4, 13, white[6])
    c.px(9, 13, white[6])

    # Lower rack (y=14..17): Red hotdogs/corn-dogs on sticks in paper trays
    c.px(4, 15, maple[4])
    c.px(5, 15, orange[5])  # zigzag mustard
    c.px(6, 15, maple[4])
    c.px(4, 16, maple[3])
    c.px(5, 16, maple[4])
    c.px(6, 16, maple[2])
    c.px(7, 16, cha[7])  # skewer stick
    c.hline(4, 6, 17, white[5])
    # Right corn-dogs
    c.px(9, 15, orange[5])
    c.px(10, 15, red[4])  # ketchup dot
    c.px(11, 15, orange[4])
    c.px(9, 16, orange[4])
    c.px(10, 16, orange[3])
    c.px(11, 16, cha[7])
    c.hline(9, 11, 17, white[5])

    # Crisp diagonal glass reflection pixels
    c.px(3, 10, white[6])
    c.px(4, 10, glass[6])
    c.px(3, 11, glass[6])
    c.px(12, 14, white[5])
    c.px(11, 15, glass[6])

    # Side stainless tong-holder pocket jutting on right (x=14, y=11..15)
    c.px(14, 11, white[6])  # silver tongs handle poking out
    c.px(14, 12, steel[5])
    c.vline(14, 13, 15, steel[3])
    c.px(14, 15, steel[1])

    # Warmer base control bezel (y=18, x=2..13)
    c.px(2, 18, steel[1])
    c.hline(3, 12, 18, kuro[2])
    c.px(4, 18, red[4])     # power switch
    c.px(6, 18, orange[5])  # warm lamp
    c.px(11, 18, steel[5])  # dial
    c.px(13, 18, steel[0])

    # --- Protruding Konbini Countertop Slab Overhang (y=19..20, x=1..14) ---
    c.px(1, 19, steel[2])
    c.hline(2, 10, 19, white[5])
    c.hline(11, 13, 19, steel[5])
    c.px(14, 19, steel[1])
    c.px(1, 20, steel[1])
    c.hline(2, 13, 20, steel[3])
    c.px(14, 20, steel[0])

    # --- Lower Counter Pedestal with Kraft Snack-Bag Rack (y=21..29, x=2..13) ---
    c.hline(2, 13, 21, ibushi[1])  # under-counter eave shadow
    for y in range(22, 28):
        c.px(2, y, ibushi[1])
        c.hline(3, 8, y, ibushi[4])
        c.hline(9, 12, y, ibushi[3])
        c.px(13, y, ibushi[0])

    # Kraft paper bags tucked in front wire pocket (x=4..11, y=22..26)
    c.hline(5, 10, 22, cha[7])
    c.fill(5, 23, 10, 26, cha[5])
    c.vline(5, 23, 26, cha[6])
    c.vline(10, 23, 26, cha[3])
    c.hline(4, 11, 24, steel[6])
    c.hline(4, 11, 27, steel[2])

    # Recessed kickplate (y=28..29, x=3..12)
    c.hline(3, 12, 28, kuro[1])
    c.hline(3, 12, 29, kuro[0])

    return c


def draw_konbini_oden(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-konbini-oden (16x32): 칸 나뉜 스테인리스 냄비에 무·달걀·어묵, 위 뚜껑 걸이."""
    c = Canvas(16, 32)
    steel = R["steel"]
    white = R["white"]
    kuro = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    orange = R["orange"]
    glass = R["glass"]
    concrete = R["concrete"]
    floorwood = R["floorwood"]
    darkwood = R["darkwood"]

    # Ground contact shadow
    c.hline(3, 14, 30, kuro[0])
    c.px(13, 29, kuro[0])

    # --- Hinged Open Glass/Stainless Lid Rack Above Vat (y=3..9) ---
    # Side stainless mounting brackets anchored to rear corners of vat (x=2 & x=13, y=5..9)
    c.vline(2, 5, 9, steel[4])
    c.vline(13, 5, 9, steel[2])
    # Flipped-up clear sneeze-guard lid in stainless frame (x=3..12, y=3..6)
    c.hline(3, 12, 3, steel[4])
    c.px(3, 4, steel[5])
    c.hline(4, 11, 4, glass[6])
    c.px(5, 4, white[6])
    c.px(6, 4, white[6])
    c.px(12, 4, steel[2])
    c.px(3, 5, steel[4])
    c.hline(4, 11, 5, glass[5])
    c.px(4, 5, white[6])
    c.px(12, 5, steel[2])
    c.hline(3, 12, 6, steel[5])
    c.px(7, 6, floorwood[4])  # wooden lid handle bar
    c.px(8, 6, floorwood[3])

    # Gentle hot steam wisps rising between pot and open lid (y=7..8)
    c.px(5, 7, white[5])
    c.px(9, 8, white[4])

    # Ladle handle resting out of back-right corner (x=14, y=7..9)
    c.px(14, 7, kuro[1])
    c.px(14, 8, steel[6])
    c.px(13, 9, steel[5])

    # --- 3/4 Divided Stainless Oden Vat (y=9..20, x=1..14) ---
    c.hline(2, 13, 9, steel[3])
    c.hline(2, 13, 10, steel[6])
    c.vline(1, 10, 17, steel[2])
    c.vline(2, 10, 16, steel[5])
    c.vline(13, 10, 16, steel[3])
    c.vline(14, 10, 17, steel[0])

    # Deep savory dashi broth interior (x=3..12, y=11..16)
    c.fill(3, 11, 12, 16, cha[1])

    # Brushed stainless 4-grid cross dividers (x=7 vertical, y=13 horizontal)
    c.vline(7, 11, 16, steel[4])
    c.hline(3, 12, 13, steel[4])
    c.px(7, 13, white[5])

    # Top-Left Cell (x=3..6, y=11..12): Thick round Daikon radish rings
    c.px(4, 11, white[6])
    c.px(5, 11, white[5])
    c.px(4, 12, white[5])
    c.px(5, 12, cha[6])

    # Top-Right Cell (x=8..12, y=11..12): Simmered peeled eggs
    c.px(9, 11, white[6])
    c.px(10, 11, aka[7])
    c.px(9, 12, cha[6])
    c.px(11, 11, white[6])
    c.px(12, 12, aka[6])

    # Bottom-Left Cell (x=3..6, y=14..16): Folded fishcake skewers (kushi-odeng)
    c.px(3, 14, cha[7])  # bamboo skewer tip
    c.px(4, 14, orange[5])
    c.px(5, 14, cha[7])
    c.px(4, 15, cha[6])
    c.px(5, 15, orange[4])
    c.px(6, 15, cha[6])
    c.px(5, 16, cha[4])

    # Bottom-Right Cell (x=8..12, y=14..16): Grey Konnyaku triangle & Kinchaku tofu pouch
    c.px(9, 14, concrete[5])
    c.px(8, 15, concrete[4])
    c.px(9, 15, concrete[3])
    c.px(11, 14, orange[5])
    c.px(11, 15, orange[4])
    c.px(12, 15, orange[3])

    # Crisp 3/4 front stainless rim & pot wall with side handles (y=17..20)
    c.px(1, 17, steel[2])
    c.hline(2, 9, 17, white[5])
    c.hline(10, 13, 17, steel[5])
    c.px(14, 17, steel[0])
    c.px(1, 18, steel[3])  # left pot handle lug
    c.px(14, 18, steel[0])  # right pot handle lug
    for y in (18, 19):
        c.px(2, y, steel[2])
        c.hline(3, 8, y, steel[4] if y == 18 else steel[3])
        c.hline(9, 12, y, steel[3] if y == 18 else steel[2])
        c.px(13, y, steel[0])
    # Black induction warmer control bezel (y=20)
    c.px(2, 20, kuro[1])
    c.hline(3, 12, 20, kuro[2])
    c.px(4, 20, orange[5])
    c.px(11, 20, steel[5])
    c.px(13, 20, kuro[0])

    # --- Wood-Paneled Konbini Counter Base with Takeout Cup Cubby (y=21..29, x=2..13) ---
    for y in range(21, 29):
        c.px(2, y, darkwood[1])
        c.hline(3, 8, y, floorwood[3])
        c.hline(9, 12, y, floorwood[2])
        c.px(13, y, darkwood[0])
    c.hline(3, 12, 21, floorwood[4])

    # Recessed cubby holding stacked white oden cups, lids & wooden chopsticks (x=4..11, y=23..27)
    c.fill(4, 23, 11, 27, darkwood[1])
    c.hline(5, 7, 24, white[6])
    c.hline(5, 7, 25, white[4])
    c.hline(5, 7, 26, white[5])
    c.hline(5, 7, 27, white[3])
    c.hline(9, 10, 25, white[5])
    c.hline(9, 10, 26, cha[7])
    c.hline(9, 10, 27, cha[5])
    c.hline(3, 12, 28, darkwood[2])
    c.hline(3, 12, 29, kuro[0])

    return c


def draw_baguette_basket(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-mart-baguette-basket (16x32): 낮은 받침 위 바게트·롤빵을 꽂은 등나무 바구니."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    orange = R["orange"]
    cha = R["cha"]
    earth = R["earth"]
    soil = R["soil"]
    cedar = R["cedar"]
    darkwood = R["darkwood"]
    white = R["white"]
    maple = R["maple"]

    # Ground contact shadow under legs
    c.hline(3, 13, 30, kuro[0])
    c.px(4, 29, kuro[0])
    c.px(12, 29, kuro[0])

    # --- Hand-Arranged Bouquet of Crusty Baguettes & Rolls (y=2..14) ---
    # 1) Center-tall Artisan Baguette tilting slightly right at tip (y=2..12)
    c.px(8, 2, orange[4])  # rounded tapered bread tip
    c.hline(7, 9, 3, orange[4])
    c.px(7, 3, orange[5])
    for y in range(4, 13):
        xo = 7 if y < 8 else 6
        c.px(xo, y, orange[2])
        c.px(xo + 1, y, orange[5] if y in (4, 7, 10) else orange[4])
        c.px(xo + 2, y, cha[7] if y in (5, 8) else orange[3])
        c.px(xo + 3, y, orange[1])

    # 2) Left Baguette leaning outward to the left in a kraft bakery sleeve (y=4..13)
    c.px(3, 4, orange[4])  # tapered rounded tip
    for y in range(5, 10):
        xo = 2 if y < 8 else 3
        c.px(xo, y, orange[2])
        c.px(xo + 1, y, orange[5] if y in (5, 8) else orange[4])
        c.px(xo + 2, y, cha[7] if y == 6 else orange[3])
        c.px(xo + 3, y, orange[1])
    # Kraft paper wrap around lower half (y=9..13, x=3..6)
    for y in range(9, 14):
        c.px(3, y, cedar[3])
        c.px(4, y, cedar[6])
        c.px(5, y, cedar[5])
        c.px(6, y, cedar[2])

    # 3) Right shorter Baguette leaning outward to the right (y=6..13)
    c.px(12, 6, orange[3])
    for y in range(7, 13):
        xo = 10 if y < 10 else 9
        c.px(xo, y, orange[2])
        c.px(xo + 1, y, orange[4])
        c.px(xo + 2, y, cha[7] if y == 8 else orange[3])
        c.px(xo + 3, y, orange[1])

    # 4) Plump golden dinner rolls & croissant nestled in front of baguettes (y=11..14)
    c.hline(5, 7, 11, orange[5])
    c.hline(5, 7, 12, orange[4])
    c.px(6, 11, cha[7])  # flour-dusted roll crest
    c.hline(9, 11, 11, orange[4])
    c.hline(8, 11, 12, orange[3])
    c.px(10, 11, orange[5])
    c.hline(4, 11, 13, orange[2])

    # --- Woven Rattan Basket (y=13..24, x=2..13 tapering to x=3..12) ---
    # Curved 3/4 braided rim dipping 1px forward in center (y=13..15) + ear handles (x=1, x=14)
    c.px(2, 13, soil[2])
    c.px(3, 13, cha[5])
    c.px(12, 13, cha[4])
    c.px(13, 13, soil[1])
    c.px(1, 14, soil[1])
    c.px(2, 14, cha[5])
    c.hline(3, 11, 14, cha[6])
    c.px(12, 14, cha[4])
    c.px(13, 14, soil[2])
    c.px(14, 14, soil[0])
    # Side braided ear handles
    c.px(1, 15, cha[5])
    c.px(1, 16, soil[1])
    c.px(14, 15, soil[2])
    c.px(14, 16, soil[0])
    # Under-rim shadow groove
    c.px(2, 15, soil[1])
    c.hline(3, 12, 15, soil[2])
    c.px(13, 15, soil[0])

    # Cylindrical checker rattan weave (y=16..23)
    for y in range(16, 24):
        xl = 2 if y < 22 else 3
        xr = 13 if y < 22 else 12
        c.px(xl, y, soil[1])
        c.px(xr, y, soil[0])
        for x in range(xl + 1, xr):
            hi = (x + y) % 2 == 0
            if x <= 6:
                col = cha[6] if hi else cha[4]
            elif x <= 9:
                col = cha[5] if hi else earth[1]
            else:
                col = earth[2] if hi else soil[2]
            c.px(x, y, col)

    # Little blackboard bakery tag clipped to front of basket (x=6..9, y=16..18)
    c.fill(6, 16, 9, 18, darkwood[1])
    c.px(6, 16, maple[4])
    c.px(7, 17, white[6])
    c.px(8, 17, orange[5])

    c.px(3, 24, soil[0])
    c.hline(4, 11, 24, soil[2])
    c.px(12, 24, soil[0])

    # --- Low Wooden Display Stand (y=25..29) ---
    c.px(2, 25, darkwood[2])
    c.hline(3, 12, 25, earth[4])
    c.px(13, 25, darkwood[1])
    c.px(2, 26, darkwood[1])
    c.hline(3, 9, 26, earth[2])
    c.hline(10, 12, 26, soil[2])
    c.px(13, 26, darkwood[0])
    for y in range(27, 30):
        c.px(3, y, earth[2])
        c.px(4, y, darkwood[1])
        c.px(11, y, soil[2])
        c.px(12, y, darkwood[0])
    c.hline(5, 10, 27, kuro[0])

    return c


def draw_basket_stacker(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-mart-basket-stacker (16x32): 바퀴 달린 받침에 파랑·주황 장바구니를 높이 쌓았다."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    blue = R["blue"]
    navy = R["navy"]
    orange = R["orange"]

    # Ground contact shadow
    c.hline(3, 13, 30, kuro[0])
    c.px(4, 29, kuro[0])
    c.px(12, 29, kuro[0])

    # Tall tubular chrome guide hoop behind stack (y=2..4)
    c.hline(4, 11, 2, steel[5])
    c.px(3, 3, steel[5])
    c.px(12, 3, steel[3])

    # --- Top Open 3/4 Blue Shopping Basket (y=4..9, x=2..13) ---
    c.hline(3, 12, 4, blue[3])
    c.px(2, 5, blue[2])
    c.px(13, 5, blue[1])
    c.fill(3, 5, 12, 8, navy[1])
    for mx in (5, 7, 9, 11):
        c.px(mx, 7, navy[0])
    # Folded white carry handles resting across left & right edges
    c.vline(3, 5, 8, white[6])
    c.px(4, 6, white[4])
    c.vline(12, 5, 8, white[4])
    c.px(11, 6, white[2])
    # Top basket side rims & bright 3/4 front rim (y=9) with center handle hinge accent
    c.vline(2, 6, 9, blue[3])
    c.vline(13, 6, 9, blue[1])
    c.px(2, 9, blue[2])
    c.hline(3, 12, 9, blue[5])
    c.hline(10, 12, 9, blue[4])
    c.px(7, 9, white[5])
    c.px(8, 9, white[4])
    c.px(13, 9, blue[0])

    # --- Nested Blue Baskets (3px pitch -> clear overhanging lip x=2..13 + recessed wall x=3..12) ---
    for ry in (12, 15):
        # 2px recessed tapered wall under upper rim (ry-2, ry-1)
        c.px(3, ry - 2, blue[0])
        c.hline(4, 11, ry - 2, blue[1])
        c.px(12, ry - 2, navy[0])
        c.px(3, ry - 1, blue[1])
        c.hline(4, 9, ry - 1, blue[3])
        c.hline(10, 11, ry - 1, blue[2])
        c.px(12, ry - 1, blue[0])
        # Overhanging basket rim lip (ry, x=2..13)
        c.px(2, ry, blue[2])
        c.hline(3, 9, ry, blue[5])
        c.hline(10, 12, ry, blue[3])
        c.px(7, ry, white[5])  # folded handle clip detail
        c.px(8, ry, white[4])
        c.px(13, ry, blue[0])

    # --- Nested Vibrant Orange Baskets (ry = 18, 21) ---
    for ry in (18, 21):
        c.px(3, ry - 2, orange[0])
        c.hline(4, 11, ry - 2, orange[1])
        c.px(12, ry - 2, kuro[0])
        c.px(3, ry - 1, orange[1])
        c.hline(4, 9, ry - 1, orange[3])
        c.hline(10, 11, ry - 1, orange[2])
        c.px(12, ry - 1, orange[0])
        # Overhanging orange basket rim lip (ry, x=2..13)
        c.px(2, ry, orange[2])
        c.hline(3, 9, ry, orange[5])
        c.hline(10, 12, ry, orange[3])
        c.px(7, ry, white[5])
        c.px(8, ry, white[4])
        c.px(13, ry, orange[0])

    # Bottom orange basket mesh skirt (x=3..12, y=22..24)
    for y in range(22, 25):
        c.px(3, y, orange[1])
        c.hline(4, 8, y, orange[3] if y > 22 else orange[1])
        c.hline(9, 11, y, orange[2] if y > 22 else orange[1])
        c.px(12, y, orange[0])
    for mx in (5, 7, 9, 11):
        c.px(mx, 23, orange[0])

    # Chrome dolly side uprights (x=1 & x=14 at base / x=2 & x=13 lower frame)
    c.vline(2, 22, 25, steel[5])
    c.vline(13, 22, 25, steel[2])

    # --- Steel Dolly Base & 4 Swivel Caster Wheels (y=25..29) ---
    c.px(2, 25, steel[3])
    c.hline(3, 10, 25, white[5])
    c.hline(11, 12, 25, steel[4])
    c.px(13, 25, steel[1])
    c.px(2, 26, steel[1])
    c.hline(3, 12, 26, steel[2])
    c.px(13, 26, steel[0])

    # Rear casters peeking in depth
    c.px(5, 27, kuro[2])
    c.px(10, 27, kuro[1])

    # Front swivel casters (x=3..4 and x=11..12, y=27..29)
    c.px(3, 27, steel[5])
    c.px(4, 27, steel[3])
    c.px(3, 28, kuro[2])
    c.px(4, 28, kuro[1])
    c.px(3, 29, kuro[1])
    c.px(4, 29, kuro[0])

    c.px(11, 27, steel[4])
    c.px(12, 27, steel[2])
    c.px(11, 28, kuro[2])
    c.px(12, 28, kuro[0])
    c.px(11, 29, kuro[1])
    c.px(12, 29, kuro[0])

    return c


def draw_egg_tower(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-mart-egg-tower (16x32): 계단식 나무 받침에 흰·갈색 달걀판."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    white = R["white"]
    aka = R["aka"]
    cha = R["cha"]
    orange = R["orange"]
    cedar = R["cedar"]
    stone = R["stone"]
    earth = R["earth"]
    soil = R["soil"]
    darkwood = R["darkwood"]
    maple = R["maple"]

    # Ground contact shadow
    c.hline(3, 14, 30, kuro[0])
    c.px(3, 29, kuro[0])
    c.px(13, 29, kuro[0])

    # Farm price placard at top (x=5..10, y=2..4)
    c.hline(5, 10, 2, maple[3])
    c.px(5, 3, maple[2])
    c.hline(6, 9, 3, white[6])
    c.px(7, 3, orange[4])
    c.px(10, 3, maple[1])
    c.px(7, 4, darkwood[2])
    c.px(8, 4, darkwood[1])

    # --- Tier 1 (Top Narrow Step, x=3..12, y=5..10): Brown Eggs in Pulp Pockets ---
    # Molded dark pulp tray cavity so individual 2x2 egg domes are separated by 1px pocket gaps!
    c.fill(3, 5, 12, 9, darkwood[2])
    c.hline(4, 11, 5, cedar[2])
    # 3 distinct plump brown eggs across (x=4..5, x=7..8, x=10..11) x 2 rows (y=5..6, y=7..8)
    for ey in (5, 7):
        for ex in (4, 7, 10):
            c.px(ex, ey, aka[7])
            c.px(ex + 1, ey, orange[4])
            c.px(ex, ey + 1, cha[5])
            c.px(ex + 1, ey + 1, cha[3])
    # Scalloped pulp carton lip (y=9) + wooden step beam (y=10)
    for x in range(3, 13):
        c.px(x, 9, cedar[5] if x in (4, 5, 7, 8, 10, 11) else cedar[2])
    c.px(3, 10, darkwood[2])
    c.hline(4, 11, 10, earth[4])
    c.px(12, 10, darkwood[1])

    # --- Tier 2 (Middle Wider Step, x=2..13, y=11..17): Crisp White Eggs in Pulp Pockets ---
    c.fill(2, 11, 13, 15, stone[1])
    # 4 distinct plump white eggs across (x=3..4, x=6..7, x=9..10, x=12..12/11..12 -> x=3,6,9,11? Let's space x=2..3,5..6,8..9,11..12 with side rims!)
    for ey in (11, 13):
        for ex in (3, 6, 9, 11):
            if ex == 11:
                c.px(11, ey, white[6])
                c.px(12, ey, white[4])
                c.px(11, ey + 1, white[4])
                c.px(12, ey + 1, white[2])
            else:
                c.px(ex, ey, white[6])
                c.px(ex + 1, ey, white[5])
                c.px(ex, ey + 1, white[4])
                c.px(ex + 1, ey + 1, white[2])
    # Scalloped grey pulp tray front lip (y=15) + timber step fascia (y=16..17)
    for x in range(2, 14):
        c.px(x, 15, stone[5] if x in (3, 4, 6, 7, 9, 10, 11, 12) else stone[2])
    c.px(2, 16, darkwood[2])
    c.hline(3, 12, 16, earth[4])
    c.px(13, 16, darkwood[1])
    c.px(2, 17, darkwood[1])
    c.hline(3, 12, 17, soil[2])
    c.px(13, 17, darkwood[0])

    # --- Tier 3 (Lower Wide Step, x=1..14, y=18..23): Half Brown Tray + Half White Tray ---
    c.fill(1, 18, 14, 22, darkwood[2])
    c.vline(1, 18, 22, darkwood[1])
    c.vline(14, 18, 22, darkwood[0])
    # Left carton (x=2..7): 2x2 separated brown eggs at x=2..3 and x=5..6
    for ey in (18, 20):
        for ex in (2, 5):
            c.px(ex, ey, aka[7])
            c.px(ex + 1, ey, orange[4])
            c.px(ex, ey + 1, cha[5])
            c.px(ex + 1, ey + 1, cha[3])
    # Right carton (x=8..13): 2x2 separated white eggs at x=9..10 and x=12..13
    for ey in (18, 20):
        for ex in (9, 12):
            c.px(ex, ey, white[6])
            c.px(ex + 1, ey, white[5])
            c.px(ex, ey + 1, white[4])
            c.px(ex + 1, ey + 1, white[2])
    # Molded tray lips (y=22)
    for x in range(2, 8):
        c.px(x, 22, cedar[5] if x in (2, 3, 5, 6) else cedar[2])
    for x in range(8, 14):
        c.px(x, 22, stone[5] if x in (9, 10, 12, 13) else stone[2])

    # --- Slatted Timber Market Stand Base (y=23..29, x=2..13) ---
    c.px(1, 23, darkwood[2])
    c.hline(2, 13, 23, earth[4])
    c.px(14, 23, darkwood[1])
    for y in range(24, 28):
        c.px(2, y, darkwood[1])
        for x in range(3, 13):
            if x in (5, 8, 11):
                c.px(x, y, soil[1])
            elif x < 9:
                c.px(x, y, earth[3] if y == 24 else earth[2])
            else:
                c.px(x, y, earth[1] if y == 24 else soil[2])
        c.px(13, y, darkwood[0])
    # Corner timber legs (x=2..4 & x=11..13, y=28..29)
    c.px(2, 28, darkwood[1])
    c.hline(3, 4, 28, earth[2])
    c.hline(11, 12, 28, soil[2])
    c.px(13, 28, darkwood[0])
    c.hline(5, 10, 28, kuro[0])
    c.px(2, 29, darkwood[1])
    c.px(3, 29, soil[2])
    c.px(12, 29, soil[1])
    c.px(13, 29, darkwood[0])

    return c


def draw_flower_buckets(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-mart-flower-buckets (16x32): 계단 받침 위 튤립·장미·해바라기 양동이 셋."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    orange = R["orange"]
    red = R["red"]
    maple = R["maple"]
    pink = R["pink"]
    green = R["green"]
    foliage = R["foliage"]
    lawn = R["lawn"]
    earth = R["earth"]
    soil = R["soil"]
    darkwood = R["darkwood"]

    # Ground contact shadow
    c.hline(2, 14, 30, kuro[0])
    c.px(3, 29, kuro[0])
    c.px(13, 29, kuro[0])

    # --- Stepped Wood & Iron Florist Rack (y=23..29, x=1..14) ---
    # 3/4 lower wooden plank shelf (y=24..26, x=1..14) so both front buckets sit solidly ON it
    c.hline(2, 13, 24, earth[4])
    c.px(1, 25, darkwood[2])
    c.hline(2, 13, 25, earth[3])
    c.px(14, 25, darkwood[1])
    c.px(1, 26, darkwood[1])
    c.hline(2, 9, 26, soil[2])
    c.hline(10, 13, 26, darkwood[3])
    c.px(14, 26, kuro[0])
    # Iron rack legs (x=2..3 & x=12..13, y=27..29) + cross shadow
    c.hline(4, 11, 27, kuro[0])
    for y in range(27, 30):
        c.px(2, y, kuro[3])
        c.px(3, y, kuro[1])
        c.px(12, y, kuro[2])
        c.px(13, y, kuro[0])

    # --- Bucket 1 (Back-Top Elevated: Golden Sunflowers, x=4..11, y=2..15) ---
    # Lush green foliage crown
    c.fill(4, 4, 11, 9, foliage[2])
    c.px(4, 4, green[3])
    c.px(11, 4, foliage[1])
    c.px(3, 6, green[4])
    c.px(12, 6, foliage[2])

    # Two big distinct round 3x3 Sunflower heads + one side bud!
    # Left-top sunflower centered at (6, 4)
    c.fill(5, 3, 7, 5, orange[4])
    c.px(5, 3, orange[5])
    c.px(6, 3, orange[5])
    c.px(5, 4, orange[5])
    c.px(6, 4, darkwood[1])  # dark brown seed disk center
    # Right-lower sunflower centered at (9, 6)
    c.fill(8, 5, 10, 7, orange[4])
    c.px(8, 5, orange[5])
    c.px(9, 5, orange[5])
    c.px(8, 6, orange[5])
    c.px(9, 6, darkwood[1])
    # Top golden bud at (8, 2..3) & green leaves
    c.px(8, 2, orange[5])
    c.px(9, 2, orange[4])
    c.px(5, 7, green[4])
    c.px(6, 8, lawn[4])

    # Upper galvanized bucket (x=5..10, y=9..15)
    c.hline(5, 10, 9, white[5])
    c.px(10, 9, steel[3])
    for y in range(10, 15):
        c.px(5, y, steel[2])
        c.px(6, y, steel[5])
        c.px(7, y, steel[4])
        c.px(8, y, steel[3])
        c.px(9, y, steel[2])
        c.px(10, y, steel[1])

    # --- Bucket 2 (Front-Left: Crimson Roses in Charcoal Bucket, x=1..7, y=11..25) ---
    c.fill(2, 12, 6, 17, foliage[2])
    c.px(1, 14, green[3])
    c.px(1, 15, foliage[3])
    c.px(7, 14, foliage[1])
    c.px(3, 11, green[4])
    c.px(5, 11, foliage[3])
    for rx, ry in ((2, 13), (5, 12), (4, 14), (2, 16), (5, 15)):
        c.px(rx, ry, maple[5] if rx < 5 else red[4])
        c.px(rx + 1, ry, red[2])
        c.px(rx, ry + 1, maple[3])
    c.px(4, 16, green[4])

    # Tapered charcoal florist bucket resting firmly on y=25 shelf
    c.px(1, 17, kuro[2])
    c.hline(2, 6, 17, kuro[6])
    c.px(7, 17, kuro[1])
    for y in range(18, 25):
        xl = 1 if y < 20 else 2
        xr = 7 if y < 20 else 6
        c.px(xl, y, kuro[1])
        c.px(xl + 1, y, kuro[4])
        for x in range(xl + 2, xr):
            c.px(x, y, kuro[2] if x < 5 else kuro[1])
        c.px(xr, y, kuro[0])
    c.hline(3, 5, 25, kuro[0])

    # --- Bucket 3 (Front-Right: Pink Tulips in Silver Bucket, x=8..14, y=12..25) ---
    c.fill(9, 14, 13, 17, green[2])
    c.px(8, 15, lawn[5])
    c.px(8, 16, green[3])
    c.px(14, 15, green[2])
    c.px(11, 12, green[4])
    for tx, ty, hi, mid in (
        (9, 13, pink[5], pink[3]),
        (12, 13, pink[4], pink[2]),
        (10, 15, pink[5], red[3]),
        (13, 15, pink[4], pink[2]),
    ):
        c.px(tx, ty, hi)
        c.px(tx, ty + 1, mid)
        c.px(tx + 1, ty + 1, pink[2])

    # Tapered galvanized silver bucket resting firmly on y=25 shelf
    c.px(8, 18, steel[2])
    c.hline(9, 13, 18, white[5])
    c.px(14, 18, steel[1])
    for y in range(19, 25):
        xl = 8 if y < 21 else 9
        xr = 14 if y < 21 else 13
        c.px(xl, y, steel[2])
        c.px(xl + 1, y, white[5] if y != 22 else steel[6])
        for x in range(xl + 2, xr):
            c.px(x, y, steel[4] if x < 12 else steel[2])
        c.px(xr, y, steel[0])
    c.hline(9, 12, 22, steel[2])
    c.px(10, 22, steel[5])
    c.hline(10, 12, 25, steel[1])

    return c


def draw_sample_cart(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-mart-sample-cart (16x32): 줄무늬 파라솔 아래 핫플레이트와 이쑤시개 시식 컵."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    maple = R["maple"]
    orange = R["orange"]
    cha = R["cha"]
    aka = R["aka"]

    # Ground contact shadow
    c.hline(3, 14, 30, kuro[0])
    c.px(4, 29, kuro[0])
    c.px(12, 29, kuro[0])

    # --- 3D Radial Red & White Striped Dome Parasol (y=1..9, x=1..14) ---
    c.px(7, 1, steel[6])
    c.px(8, 1, steel[3])

    dome_rows = {
        2: (5, 10),
        3: (3, 12),
        4: (2, 13),
        5: (1, 14),
        6: (1, 14),
        7: (1, 14),
        8: (1, 14),
    }
    for y, (xl, xr) in dome_rows.items():
        half_span = max(2.5, (xr - xl + 1) / 2.0)
        for x in range(xl, xr + 1):
            # Radial angle parameter u in [-1.0, +1.0] so stripes converge toward top apex!
            u = (x - 7.5) / half_span
            if u < -0.58:
                gore = "red"
            elif u < -0.18:
                gore = "white"
            elif u <= 0.18:
                gore = "red"
            elif u <= 0.58:
                gore = "white"
            else:
                gore = "red"

            if x == xl:
                col = maple[1] if gore == "red" else white[2]
            elif x == xr:
                col = maple[0] if gore == "red" else white[1]
            elif gore == "red":
                if y <= 4 and x <= 8:
                    col = maple[5]
                elif x <= 9:
                    col = maple[4]
                else:
                    col = maple[2]
            else:
                if y <= 4 and x <= 9:
                    col = white[6]
                elif x <= 9:
                    col = white[5]
                else:
                    col = white[3]
            c.px(x, y, col)

    # Scalloped valance fringe at y=9 matching the 5 radial gores
    for x in range(1, 15):
        if x in (1, 2, 7, 8, 13, 14):
            c.px(x, 9, maple[3] if x < 10 else maple[1])
        elif x in (4, 5, 10, 11):
            c.px(x, 9, white[5] if x < 9 else white[2])
        else:
            c.px(x, 9, kuro[1])

    # Offset chrome umbrella pole at back-right (x=11..12, y=10..14)
    c.vline(11, 10, 14, steel[5])
    c.vline(12, 10, 14, steel[2])

    # Savory steam wisps rising above hotplate in open air gap
    c.px(5, 11, white[5])
    c.px(7, 12, white[4])

    # --- 3/4 Cart Countertop with Sizzling Hotplate & Toothpick Cups (y=14..19, x=2..13) ---
    c.hline(3, 12, 14, steel[4])
    c.fill(2, 15, 13, 18, white[4])
    c.vline(2, 15, 19, steel[2])
    c.vline(13, 15, 19, steel[1])
    c.hline(3, 12, 19, white[6])

    # Left: Cast-iron electric griddle (x=3..8, y=14..18) with sizzling golden bites
    c.hline(4, 8, 14, kuro[2])
    c.fill(3, 15, 8, 17, kuro[1])
    c.hline(3, 8, 18, kuro[3])
    c.px(4, 15, orange[5])
    c.px(6, 15, aka[6])
    c.px(5, 16, orange[4])
    c.px(7, 16, orange[5])
    c.px(4, 17, orange[3])
    c.px(8, 18, maple[4])  # red power light

    # Right: Toothpick jar & white paper sample cups (x=9..12, y=14..18)
    c.px(10, 14, cha[7])  # toothpicks
    c.px(11, 14, cha[6])
    c.px(10, 15, white[6])
    c.px(11, 15, white[5])
    c.px(9, 16, white[6])
    c.px(10, 16, white[4])
    c.px(11, 17, white[6])
    c.px(12, 17, white[3])

    # Clipped side waste cup for used toothpicks on left (x=1, y=20..24)
    c.px(1, 20, white[5])
    c.vline(1, 21, 23, steel[3])
    c.px(1, 24, steel[1])

    # --- Promotional Red Cart Body & Poster Sign (y=20..29, x=2..13) ---
    for y in range(20, 27):
        c.px(2, y, maple[1])
        c.hline(3, 8, y, maple[4] if y > 20 else maple[2])
        c.hline(9, 12, y, maple[3] if y > 20 else maple[1])
        c.px(13, y, maple[0])

    # White promotional signboard on front (x=4..11, y=22..26)
    c.fill(4, 22, 11, 26, white[5])
    c.hline(4, 11, 22, white[6])
    c.px(5, 23, orange[5])
    c.px(6, 23, orange[4])
    c.px(5, 24, orange[3])
    c.px(6, 24, maple[4])
    c.hline(8, 10, 23, maple[4])
    c.hline(8, 10, 25, steel[3])

    # Bottom bumper & swivel casters (y=27..29)
    c.hline(2, 13, 27, steel[3])
    c.px(3, 28, steel[4])
    c.px(4, 28, kuro[2])
    c.px(3, 29, kuro[1])
    c.px(4, 29, kuro[0])
    c.px(11, 28, steel[3])
    c.px(12, 28, kuro[1])
    c.px(11, 29, kuro[1])
    c.px(12, 29, kuro[0])

    return c


def draw_scale_station(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-mart-scale-station (16x32): 전자 저울과 비닐봉지 롤을 올린 작은 스테인리스 대."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    white = R["white"]
    glass = R["glass"]
    green = R["green"]
    teal = R["teal"]
    maple = R["maple"]
    orange = R["orange"]

    # Ground contact shadow
    c.hline(3, 13, 30, kuro[0])
    c.px(4, 29, kuro[0])
    c.px(12, 29, kuro[0])

    # --- Left Tall Produce Bag-Roll Dispenser Rack (x=1..8, y=3..16) ---
    c.vline(4, 3, 16, steel[5])
    c.vline(5, 3, 16, steel[2])
    # Horizontal spindle & clear plastic bag roll (x=2..7, y=4..6)
    c.px(1, 5, steel[4])
    c.px(8, 5, steel[2])
    for x in range(2, 8):
        c.px(x, 4, white[6] if x < 6 else glass[6])
        c.px(x, 5, glass[6] if x < 6 else glass[5])
        c.px(x, 6, glass[4])
    # Translucent produce bag sheet hanging down (x=2..5, y=7..11)
    for y in range(7, 11):
        c.px(2, y, glass[5])
        c.px(3, y, white[6] if y == 8 else glass[6])
        c.px(4, y, glass[5])
        c.px(5, y, glass[4])
    c.hline(2, 5, 11, white[5])

    # --- Right Digital Label-Printing Scale Tower (x=7..13, y=6..18) ---
    c.hline(9, 12, 6, steel[4])
    c.fill(8, 7, 13, 11, kuro[1])
    c.vline(8, 7, 11, steel[3])
    c.vline(13, 7, 11, kuro[0])
    # Bright green/cyan digital readout (x=9..12, y=8)
    c.px(9, 8, green[5])
    c.px(10, 8, green[4])
    c.px(11, 8, teal[5])
    c.px(12, 8, green[4])
    # Keypad & printed white sticky label sticking out (y=10..11)
    c.px(9, 10, orange[4])
    c.px(10, 10, white[5])
    c.px(11, 10, green[4])
    c.px(10, 11, white[6])
    c.px(11, 11, white[5])
    # Scale display neck
    c.vline(10, 12, 13, steel[5])
    c.vline(11, 12, 13, steel[2])

    # --- 3/4 Brushed Stainless Tabletop (y=15..20, x=2..13) ---
    # Shaded brushed steel top plane (steel[3..4]) so bright scale platter pops cleanly!
    c.hline(2, 13, 15, steel[2])
    c.fill(2, 16, 13, 18, steel[4])
    c.vline(2, 15, 20, steel[2])
    c.vline(13, 15, 20, steel[0])

    # Distinct dark scale housing (x=7..12, y=16..17) + crisp silver weighing pan (y=14..15)
    c.fill(7, 16, 12, 17, kuro[2])
    c.px(8, 17, green[4])  # tiny level/ready LED on scale body
    c.hline(7, 12, 14, white[6])
    c.hline(7, 12, 15, white[4])
    # Red & green apples being weighed on top of pan (y=13..14)
    c.px(8, 13, maple[5])
    c.px(9, 13, maple[3])
    c.px(8, 14, maple[4])
    c.px(10, 13, green[5])
    c.px(10, 14, green[3])

    # Crisp bright 3/4 front table edge & apron (y=19..20)
    c.px(2, 19, steel[2])
    c.hline(3, 9, 19, steel[6])
    c.hline(10, 12, 19, steel[5])
    c.px(13, 19, steel[0])
    c.px(2, 20, steel[1])
    c.hline(3, 12, 20, ibushi[2])
    c.px(13, 20, steel[0])

    # --- Stepped-In Open Stainless Stand & Lower Shelf (y=21..29, x=3..12) ---
    for y in range(21, 30):
        c.px(3, y, steel[4])
        c.px(4, y, steel[2])
        c.px(11, y, steel[3])
        c.px(12, y, steel[0])
    c.hline(5, 10, 21, kuro[1])

    # Spare bag roll & green basket on lower stainless shelf (y=23..26)
    c.hline(5, 7, 23, white[6])
    c.hline(5, 7, 24, glass[5])
    c.hline(8, 10, 23, green[4])
    c.hline(8, 10, 24, green[2])
    c.hline(4, 11, 25, steel[5])
    c.hline(4, 11, 26, steel[2])

    return c


def draw_self_checkout(R: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    """mc-in-r10-mart-self-checkout (16x32): 터치 화면 기둥·스캐너 유리·카드 단말·봉투 선반."""
    c = Canvas(16, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    white = R["white"]
    coolwhite = R["coolwhite"]
    glass = R["glass"]
    blue = R["blue"]
    green = R["green"]
    teal = R["teal"]
    orange = R["orange"]
    red = R["red"]

    # Ground contact shadow (L-shaped kiosk + lower right bagging scale)
    c.hline(2, 15, 30, kuro[0])
    c.hline(2, 14, 29, kuro[0])

    # --- Top Status Pole & Glowing Green/White Beacon (x=2..3, y=2..5) ---
    c.px(2, 2, white[6])
    c.px(3, 2, green[5])
    c.px(2, 3, green[4])
    c.px(3, 3, teal[3])
    c.vline(2, 4, 5, steel[5])
    c.vline(3, 4, 5, steel[2])

    # --- Slim Class-B Touchscreen Kiosk Head (x=2..9, y=5..13) ---
    c.hline(2, 9, 5, steel[5])
    c.px(9, 5, steel[3])
    c.fill(2, 6, 9, 12, kuro[1])
    c.vline(1, 6, 12, steel[2])
    c.vline(9, 6, 12, kuro[0])
    # Crisp self-checkout UI screen (x=3..8, y=7..11)
    c.hline(3, 8, 7, blue[4])
    c.fill(3, 8, 8, 11, white[6])
    c.hline(3, 5, 8, steel[3])
    c.hline(3, 5, 9, steel[3])
    c.hline(3, 4, 10, steel[4])
    c.fill(6, 9, 8, 10, orange[4])  # bright orange PAY button
    c.px(6, 9, orange[5])
    c.hline(4, 7, 13, steel[3])

    # --- Angled Credit-Card Pinpad on Side Bracket (x=10..13, y=10..13) ---
    c.hline(11, 12, 10, kuro[3])
    c.fill(10, 11, 13, 13, kuro[1])
    c.px(11, 11, glass[6])
    c.px(12, 11, glass[5])
    c.px(11, 12, green[4])
    c.px(12, 12, red[4])
    c.px(10, 13, steel[4])

    # --- Main 3/4 Flatbed Barcode Scanner Counter (x=1..9, y=14..19, 6px deep top plane) ---
    c.hline(1, 9, 14, steel[3])
    c.fill(1, 15, 9, 18, steel[5])
    c.vline(1, 14, 19, steel[2])
    c.vline(9, 14, 19, steel[1])
    # Glowing cyan flatbed scanner glass + red laser scan line (x=3..7, y=15..17)
    c.fill(3, 15, 7, 17, glass[4])
    c.px(3, 15, glass[6])
    c.px(4, 15, white[6])
    c.px(5, 16, red[4])
    c.px(6, 16, red[3])
    # Front 3/4 edge of scanner deck (y=19)
    c.px(1, 19, steel[2])
    c.hline(2, 8, 19, white[5])
    c.px(9, 19, steel[1])

    # --- Lower Main Kiosk Cabinet (x=1..9, y=20..28) ---
    for y in range(20, 29):
        c.px(1, y, ibushi[1])
        c.hline(2, 5, y, ibushi[4])
        c.hline(6, 8, y, ibushi[3])
        c.px(9, y, ibushi[0])
    c.hline(2, 8, 20, blue[3])
    # Receipt printer slot + white paper receipt tongue (x=4..5, y=21..22)
    c.px(4, 21, kuro[0])
    c.px(5, 21, white[6])
    c.px(5, 22, white[5])
    # Cash/bill acceptor LED & panel seam
    c.px(7, 22, kuro[1])
    c.px(7, 23, green[4])
    c.hline(3, 7, 25, ibushi[2])
    c.hline(1, 9, 28, kuro[1])

    # --- Right Stepped-Down Bagging Scale Shelf & Hanging T-Shirt Bag (x=10..14, y=16..28) ---
    # Chrome bag-holder arms at y=16
    c.hline(10, 14, 16, steel[5])
    c.px(14, 16, steel[3])
    # White T-shirt plastic shopping bag hanging with two ear handles & V-neck opening!
    c.px(11, 17, white[6])  # left bag loop handle
    c.px(12, 17, kuro[2])   # open V-neck gap showing dark rack behind
    c.px(13, 17, orange[4])  # grocery item peeking inside open bag!
    c.px(14, 17, white[4])  # right bag loop handle
    for y in range(18, 23):
        c.px(11, y, white[6] if y < 21 else white[5])
        c.px(12, y, white[5])
        c.px(13, y, coolwhite[4] if y < 21 else coolwhite[3])
        c.px(14, y, coolwhite[2])
    # 3/4 Stainless bagging scale platform & pedestal (x=10..14, y=23..28)
    c.hline(10, 14, 23, steel[4])
    c.hline(10, 13, 24, white[5])
    c.px(14, 24, steel[2])
    for y in range(25, 29):
        c.hline(10, 13, y, ibushi[3] if y < 28 else kuro[1])
        c.px(14, y, ibushi[0])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps()

    builders = {
        "mc-in-r10-home-umbrella-stand": draw_umbrella_stand,
        "mc-in-r10-konbini-hot-snack": draw_konbini_hot_snack,
        "mc-in-r10-konbini-oden": draw_konbini_oden,
        "mc-in-r10-mart-baguette-basket": draw_baguette_basket,
        "mc-in-r10-mart-basket-stacker": draw_basket_stacker,
        "mc-in-r10-mart-egg-tower": draw_egg_tower,
        "mc-in-r10-mart-flower-buckets": draw_flower_buckets,
        "mc-in-r10-mart-sample-cart": draw_sample_cart,
        "mc-in-r10-mart-scale-station": draw_scale_station,
        "mc-in-r10-mart-self-checkout": draw_self_checkout,
    }

    for item_id, fn in builders.items():
        canvas = fn(R)
        canvas.save(OUT_DIR / f"{item_id}.png")
        print(f"wrote {item_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
