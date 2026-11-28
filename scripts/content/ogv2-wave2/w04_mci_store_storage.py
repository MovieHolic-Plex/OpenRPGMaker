#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 4 — Store, Lounge & Storage Interior Props (Pure 1-Pass).

Generates 6 locked-palette 3/4 top-down pixel sprites into:
  tiledata/modern-city/ogv2-wave2-mci/pieces/

Sprites:
  1. mci-counter-register.png (48x32) — Retail POS Checkout Counter
  2. lounge-sofa-cream.png    (32x32) — Plush 2-Seat Cream Leather Lounge Sofa
  3. mci-fridge.png           (16x32) — Tall Sleek 2-Door Kitchen/Breakroom Fridge
  4. mci-cooler.png           (32x32) — Commercial 2-Door Illuminated Beverage Chiller
  5. mci-rack.png             (48x32) — Heavy-Duty Industrial Warehouse Storage Rack
  6. sento-shoe-locker.png    (32x32) — Traditional Cypress Multi-Cubby Shoe Locker
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave2-mci" / "pieces"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

Color = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: Color) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: Color) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mci-counter-register.png (48x32) — Retail POS Checkout Counter
# ---------------------------------------------------------------------------
def build_counter_register(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    teal = R["teal"]
    blue = R["blue"]
    navy = R["navy"]
    green = R["green"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    pink = R["pink"]
    cedar = R["cedar"]

    # --- Base plinth & floor contact shadow (y=28..30) ---
    c.hline(3, 44, 30, kuro[0])
    c.hline(2, 45, 29, kuro[1])
    c.hline(2, 45, 28, kuro[2])
    c.px(2, 30, kuro[1])
    c.px(45, 30, kuro[1])
    # Subtle metallic kickplate sheen
    c.hline(6, 18, 29, steel[1])
    c.hline(26, 38, 29, steel[1])

    # --- Main Counter Front Body (x=1..46, y=15..28) ---
    # Soft side contours in steel[1] / cream[1]
    c.vline(1, 13, 28, steel[1])
    c.vline(46, 13, 28, steel[1])
    c.px(1, 29, kuro[1])
    c.px(46, 29, kuro[1])

    # Top 3/4 Counter Plane (x=2..45, y=11..15)
    c.hline(3, 44, 11, concrete := R["concrete"][2])
    c.px(2, 12, R["concrete"][2])
    c.px(45, 12, R["concrete"][2])
    c.hline(3, 44, 12, cream[6])
    c.hline(2, 45, 13, white[5])
    c.hline(2, 45, 14, cream[5])
    # Crisp sunlit front counter bullnose lip at y=15
    c.hline(2, 45, 15, white[6])
    c.px(2, 15, cream[5])
    c.px(45, 15, cream[4])

    # Teal signature retail fascia stripe (y=16..18)
    c.hline(2, 45, 16, teal[4])
    c.hline(2, 45, 17, teal[3])
    c.hline(2, 45, 18, teal[1])
    # Side vertical shading on fascia
    c.vline(2, 16, 18, teal[2])
    c.vline(45, 16, 18, teal[0])
    # Crisp cream accent trim line at y=19
    c.hline(2, 45, 19, white[5])

    # Warm cream lower counter body (y=20..27)
    c.rect(2, 20, 45, 27, cream[5])
    c.vline(2, 20, 27, cream[6])
    c.vline(3, 20, 27, cream[5])
    c.vline(44, 20, 27, cream[4])
    c.vline(45, 20, 27, cream[3])
    c.hline(2, 45, 27, cream[3])

    # --- Recessed Impulse Gum / Candy Front Rack (x=5..28, y=20..26) ---
    c.rect(5, 20, 28, 26, kuro[1])
    c.hline(5, 28, 20, cream[1])
    c.vline(5, 20, 26, cream[2])
    c.vline(28, 20, 26, cream[2])
    # Two crisp wire/chrome shelf lips at y=23 and y=26
    c.hline(6, 27, 23, cw[4])
    c.hline(6, 27, 26, cw[3])

    # Upper impulse row (y=21..22): colorful mints, gum & candy packs
    upper_packs = [
        (6, 8, red[4], red[5]),
        (9, 11, yellow[4], yellow[5]),
        (12, 14, green[3], green[4]),
        (15, 17, blue[3], blue[4]),
        (18, 20, pink[3], pink[4]),
        (21, 23, orange[3], orange[4]),
        (24, 26, teal[3], teal[4]),
    ]
    for x1, x2, c_dark, c_hi in upper_packs:
        c.hline(x1, x2, 21, c_hi)
        c.hline(x1, x2, 22, c_dark)
        c.px(x1, 21, white[6])  # tiny foil wrapper glint

    # Lower impulse row (y=24..25): chocolate bars, lozenges & snack pouches
    lower_packs = [
        (6, 9, cedar[3], orange[4]),
        (10, 12, blue[4], cw[5]),
        (13, 16, red[3], yellow[4]),
        (17, 19, green[4], yellow[5]),
        (20, 23, pink[4], white[5]),
        (24, 27, yellow[3], orange[5]),
    ]
    for x1, x2, c_dark, c_hi in lower_packs:
        c.hline(x1, x2, 24, c_hi)
        c.hline(x1, x2, 25, c_dark)

    # --- Right Cream Cabinet Panel (x=31..43, y=20..26) ---
    c.vline(30, 20, 26, cream[3])
    c.rect(31, 20, 43, 26, cream[5])
    c.hline(31, 43, 20, cream[3])
    c.vline(31, 20, 26, cream[3])
    c.hline(32, 42, 21, cream[6])
    c.hline(32, 42, 26, cream[4])
    # Neat teal eco-bag / basket emblem on right panel
    c.rect(36, 23, 39, 25, teal[3])
    c.hline(36, 39, 23, teal[4])
    c.px(37, 22, teal[2])
    c.px(38, 22, teal[2])
    c.px(37, 24, white[6])

    # --- Countertop Props (Organic Stepped Silhouette y=3..14) ---
    # 1) Dual-Display POS Cash Register (x=6..19, y=3..14)
    # Soft contact shadow on counter
    c.hline(6, 20, 14, cream[3])
    # Cash drawer base (x=6..19, y=10..13)
    c.rect(6, 10, 19, 13, kuro[2])
    c.hline(6, 19, 10, steel[3])
    c.vline(6, 10, 13, kuro[1])
    c.vline(19, 10, 13, kuro[0])
    c.hline(6, 19, 13, kuro[0])
    # Cash drawer slot & key lock
    c.hline(8, 14, 12, steel[2])
    c.px(16, 12, yellow[4])
    c.px(17, 12, steel[4])

    # Receipt printer side pod (x=15..19, y=7..10) + white paper slip peeking out!
    c.rect(15, 7, 19, 10, kuro[2])
    c.hline(15, 18, 7, steel[3])
    c.vline(19, 7, 10, kuro[0])
    c.rect(16, 5, 18, 7, white[6])
    c.px(18, 6, cw[3])
    c.px(16, 6, cw[4])

    # Customer rear-facing pole/top display + main operator touchscreen (x=7..15, y=3..10)
    # Rear customer total display (x=8..15, y=3..6)
    c.rect(8, 3, 15, 6, kuro[1])
    c.hline(8, 15, 3, steel[2])
    c.rect(9, 4, 14, 5, teal[1])
    # Crisp glowing price digits
    c.px(10, 4, green[5])
    c.px(11, 4, white[6])
    c.px(12, 4, green[5])
    c.px(13, 4, green[4])
    c.hline(10, 13, 5, teal[3])

    # Angled POS touchscreen (x=7..15, y=6..10)
    c.rect(7, 6, 15, 10, kuro[1])
    c.hline(7, 14, 6, steel[3])
    c.rect(8, 7, 14, 9, teal[2])
    c.rect(8, 7, 11, 8, teal[4])
    c.px(9, 7, white[6])
    c.px(12, 7, yellow[4])
    c.px(13, 7, orange[4])
    c.px(12, 8, green[4])
    c.px(13, 8, blue[4])
    c.hline(8, 13, 9, cw[4])

    # 2) Barcode Scanner & Card Reader + Blue Tray Mat (x=21..31, y=7..14)
    # Blue cash/card mat on countertop (inspired by konbini reference)
    c.rect(24, 12, 30, 14, blue[3])
    c.hline(25, 29, 13, blue[4])
    c.px(27, 13, white[6])

    # Gooseneck barcode scanner (x=21..24, y=7..13)
    c.rect(21, 7, 24, 9, kuro[2])
    c.hline(21, 23, 7, steel[4])
    c.px(24, 8, red[4])  # red laser lens
    c.px(24, 9, red[3])
    c.vline(22, 9, 12, kuro[1])
    c.hline(21, 23, 12, kuro[2])
    c.hline(21, 23, 13, kuro[0])

    # Angled IC/NFC card reader terminal (x=25..29, y=8..12)
    c.rect(25, 8, 29, 12, navy[1])
    c.hline(25, 29, 8, steel[3])
    c.vline(29, 8, 12, kuro[0])
    # Glowing NFC screen
    c.rect(26, 9, 28, 10, blue[4])
    c.px(26, 9, cw[5])
    # Keypad buttons (green OK, yellow, red cancel)
    c.px(26, 11, red[4])
    c.px(27, 11, yellow[4])
    c.px(28, 11, green[4])

    # 3) Stacked Blue Shopping Baskets (x=34..44, y=5..14)
    c.hline(35, 44, 14, cream[3])  # basket shadow on counter
    # Lower nested basket body (x=35..43, y=8..13)
    c.rect(35, 8, 43, 13, blue[2])
    c.vline(35, 8, 13, blue[3])
    c.vline(43, 8, 13, blue[1])
    c.hline(35, 43, 13, blue[1])
    # Nested basket rims (3 stacked rims at y=6..7, y=9, y=11)
    c.hline(34, 44, 6, blue[4])
    c.hline(34, 44, 7, blue[3])
    c.px(34, 6, blue[5])
    c.px(35, 6, blue[5])
    c.hline(34, 44, 9, blue[4])
    c.hline(34, 44, 11, blue[4])
    c.px(44, 7, blue[1])
    c.px(44, 9, blue[2])
    c.px(44, 11, blue[2])
    # Basket interior dark cavity (y=7..8)
    c.hline(36, 42, 7, blue[1])
    c.hline(36, 42, 8, blue[0])
    # Mesh perforations on front face
    for bx in (37, 39, 41):
        c.px(bx, 10, blue[0])
        c.px(bx, 12, blue[0])
    # Twin folded silver/white carry handles arching at y=5..6
    c.hline(36, 38, 5, cw[5])
    c.hline(40, 42, 5, cw[4])
    c.px(36, 6, steel[4])
    c.px(42, 6, steel[3])

    return c


# ---------------------------------------------------------------------------
# 2. lounge-sofa-cream.png (32x32) — Plush 2-Seat Cream Leather Lounge Sofa
# ---------------------------------------------------------------------------
def build_lounge_sofa_cream(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 32)
    cream = R["cream"]
    white = R["white"]
    wood = R["wood"]
    dwood = R["darkwood"]
    teal = R["teal"]
    yellow = R["yellow"]
    orange = R["orange"]
    kuro = R["kuro"]

    # --- Short Walnut Legs & Under-Sofa Depth (y=26..29) ---
    # Subtle floor shadow under front rail and between legs
    c.hline(5, 26, 28, cream[0])
    # Recessed back legs
    c.rect(7, 26, 8, 28, dwood[1])
    c.rect(23, 26, 24, 28, dwood[1])
    # Front tapered walnut legs (left x=3..5, right x=26..28, y=26..29)
    c.rect(3, 26, 5, 29, wood[2])
    c.vline(3, 26, 28, wood[4])
    c.vline(5, 26, 29, dwood[1])
    c.hline(3, 4, 28, yellow[3])  # warm brass ferrule
    c.hline(3, 5, 29, dwood[1])

    c.rect(26, 26, 28, 29, wood[2])
    c.vline(26, 26, 28, wood[4])
    c.vline(28, 26, 29, dwood[1])
    c.hline(26, 27, 28, yellow[3])  # warm brass ferrule
    c.hline(26, 28, 29, dwood[1])

    # Walnut wood base trim rail (x=2..29, y=25..26)
    c.hline(2, 29, 25, wood[3])
    c.hline(3, 28, 25, wood[4])
    c.hline(2, 29, 26, dwood[2])
    c.px(2, 25, wood[1])
    c.px(29, 25, wood[1])

    # --- Sculpted Rounded 3/4 Backrest (x=4..27, y=6..16) ---
    # Stepped soft leather top outline (split slightly at x=15..16 for twin cushions)
    c.hline(6, 14, 6, cream[0])
    c.hline(17, 25, 6, cream[0])
    c.hline(15, 16, 7, cream[1])
    c.px(5, 7, cream[0])
    c.px(26, 7, cream[0])
    c.px(4, 8, cream[0])
    c.px(27, 8, cream[0])
    c.vline(3, 9, 11, cream[0])
    c.vline(28, 9, 11, cream[0])

    # Fill backrest leather body
    c.rect(5, 7, 26, 16, cream[5])
    c.vline(4, 9, 15, cream[4])
    c.vline(27, 9, 15, cream[3])

    # Top 3/4 backrest cushion highlight (sunlit ivory leather crown)
    c.hline(6, 14, 7, white[6])
    c.hline(17, 25, 7, white[5])
    c.hline(5, 14, 8, cream[6])
    c.hline(17, 26, 8, cream[6])
    c.hline(6, 13, 9, white[5])
    c.hline(18, 24, 9, cream[5])

    # Center seam between the two plush back cushions (x=15..16)
    c.vline(15, 8, 16, cream[3])
    c.vline(16, 8, 16, cream[4])
    c.px(15, 7, cream[2])

    # Tufted leather dimples & subtle quilted folds (y=10..15)
    for tx in (8, 12, 19, 23):
        c.px(tx, 11, cream[1])      # deep button tuft
        c.px(tx - 1, 10, cream[6])  # upper-left puff highlight
        c.px(tx + 1, 10, cream[4])
        c.px(tx - 1, 12, cream[4])
        c.px(tx + 1, 12, cream[3])  # lower-right dimple shadow
    # Lower backrest tuck shadow right above seat plane
    c.hline(6, 25, 15, cream[3])
    c.hline(6, 25, 16, cream[2])

    # --- Rolled Plush Armrests (Left x=1..6, Right x=25..30, y=11..24) ---
    # Left armrest
    c.hline(2, 5, 11, cream[0])
    c.vline(1, 12, 23, cream[0])
    c.px(2, 24, cream[0])
    c.rect(2, 12, 6, 23, cream[5])
    # 3/4 top surface of left armrest catching bright top-left light
    c.hline(2, 5, 12, white[6])
    c.hline(2, 6, 13, cream[6])
    c.hline(2, 6, 14, cream[6])
    c.vline(6, 13, 22, cream[3])  # inner armrest crease against seat
    # Front rolled scroll detail on left armrest (y=16..23)
    c.hline(2, 5, 16, cream[4])
    c.rect(2, 17, 5, 21, cream[5])
    c.px(3, 18, cream[6])
    c.px(4, 19, cream[3])
    c.px(3, 20, cream[2])
    c.hline(2, 5, 23, cream[3])
    c.hline(3, 5, 24, cream[2])

    # Right armrest
    c.hline(26, 29, 11, cream[0])
    c.vline(30, 12, 23, cream[0])
    c.px(29, 24, cream[0])
    c.rect(25, 12, 29, 23, cream[4])
    # 3/4 top surface of right armrest
    c.hline(26, 29, 12, cream[6])
    c.hline(25, 29, 13, cream[6])
    c.hline(25, 28, 14, cream[5])
    c.vline(25, 13, 22, cream[2])  # inner armrest shadow
    c.vline(29, 14, 23, cream[3])  # right outer shade
    # Front rolled scroll detail on right armrest
    c.hline(26, 29, 16, cream[3])
    c.rect(26, 17, 28, 21, cream[5])
    c.px(27, 18, cream[6])
    c.px(27, 19, cream[3])
    c.px(28, 20, cream[2])
    c.hline(26, 29, 23, cream[2])
    c.hline(26, 28, 24, cream[2])

    # --- Deep 3/4 Seat Cushions & Front Apron (x=6..25, y=16..24) ---
    # 3/4 horizontal seat top plane (y=16..20)
    c.rect(6, 16, 25, 20, cream[5])
    c.hline(7, 14, 17, cream[6])
    c.hline(17, 24, 17, cream[6])
    c.hline(8, 13, 18, white[5])
    c.hline(18, 23, 18, cream[6])
    c.hline(7, 24, 16, cream[3])  # crease under backrest
    # Center split between twin seat cushions
    c.vline(15, 16, 23, cream[2])
    c.vline(16, 16, 23, cream[3])
    c.px(15, 20, cream[1])

    # Piped seam & plump front seat bullnose (y=20..24)
    c.hline(6, 14, 20, cream[4])
    c.hline(17, 25, 20, cream[4])
    c.hline(6, 14, 21, cream[6])
    c.hline(17, 25, 21, cream[5])
    c.hline(6, 14, 22, cream[5])
    c.hline(17, 25, 22, cream[4])
    c.hline(6, 25, 23, cream[3])
    # Tailored cream lower apron above walnut rail (y=24)
    c.hline(5, 26, 24, cream[2])

    # --- Cozy Accent Throw Cushions (Teal & Mustard) ---
    # 1) Plump Teal Velvet Throw Cushion on left (x=6..12, y=11..17)
    c.hline(7, 11, 11, teal[0])
    c.hline(7, 11, 17, teal[0])
    c.vline(6, 12, 16, teal[0])
    c.vline(12, 12, 16, teal[0])
    c.rect(7, 12, 11, 16, teal[3])
    c.hline(7, 10, 12, teal[5])
    c.hline(7, 10, 13, teal[4])
    c.px(8, 13, white[5])  # soft velvet sheen
    c.hline(8, 11, 16, teal[2])
    c.vline(11, 13, 16, teal[2])
    # Soft shadow cast onto cream seat
    c.hline(7, 12, 18, cream[3])
    c.px(13, 16, cream[3])
    c.px(13, 17, cream[3])

    # 2) Cozy Mustard Accent Pillow on right (x=19..25, y=12..17)
    c.hline(20, 24, 12, orange[1])
    c.hline(20, 24, 17, orange[1])
    c.vline(19, 13, 16, orange[1])
    c.vline(25, 13, 16, orange[1])
    c.rect(20, 13, 24, 16, yellow[3])
    c.hline(20, 23, 13, yellow[5])
    c.hline(20, 22, 14, yellow[4])
    c.px(21, 15, orange[3])  # subtle woven stripe accent
    c.px(23, 14, orange[3])
    c.hline(21, 24, 16, yellow[2])
    c.vline(24, 14, 16, yellow[2])
    # Soft shadow cast onto right seat cushion
    c.hline(20, 24, 18, cream[3])
    c.px(18, 16, cream[3])
    c.px(18, 17, cream[3])

    return c


# ---------------------------------------------------------------------------
# 3. mci-fridge.png (16x32) — Tall Sleek 2-Door Kitchen/Breakroom Fridge
# ---------------------------------------------------------------------------
def build_fridge(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(16, 32)
    cw = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    kuro = R["kuro"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    teal = R["teal"]
    foliage = R["foliage"]
    cedar = R["cedar"]
    straw = R["straw"]

    # --- Dark Base Grille & Feet (x=1..14, y=28..30) ---
    c.hline(2, 13, 30, kuro[1])
    c.hline(2, 3, 30, kuro[0])
    c.hline(12, 13, 30, kuro[0])
    c.rect(1, 28, 14, 29, kuro[1])
    c.vline(1, 28, 29, steel[0])
    c.vline(14, 28, 29, steel[0])
    # Slatted compressor vent dots
    for vx in range(3, 13, 2):
        c.px(vx, 28, steel[3])
        c.px(vx, 29, kuro[0])
        c.px(vx + 1, 28, kuro[0])
        c.px(vx + 1, 29, steel[2])

    # --- Rounded 3/4 Top Cornice (x=1..14, y=3..6) ---
    c.hline(2, 13, 3, cw[0])
    c.px(1, 4, cw[0])
    c.px(14, 4, cw[0])
    c.hline(2, 13, 4, cw[5])
    c.hline(2, 13, 5, cw[4])
    c.hline(2, 13, 6, white[6])  # bright top front cornice edge
    c.px(1, 5, cw[0])
    c.px(14, 5, steel[1])
    c.px(1, 6, cw[0])
    c.px(14, 6, steel[1])

    # --- Organic Top Props: Cereal Box & Snack Basket (y=1..5) ---
    # Cheerful red/yellow cereal box on top-left (x=3..6, y=1..4)
    c.hline(3, 6, 1, red[1])
    c.vline(3, 1, 4, red[1])
    c.vline(6, 1, 4, red[1])
    c.rect(4, 2, 5, 4, red[4])
    c.px(4, 2, yellow[5])
    c.px(5, 2, orange[4])
    c.px(4, 3, yellow[4])
    c.hline(4, 6, 5, cw[2])  # small contact shadow on fridge top

    # Woven cedar/straw snack basket on top-right (x=8..12, y=2..4)
    c.px(9, 2, foliage[4])   # green apple peeking out
    c.px(10, 2, orange[4])   # tangerine peeking out
    c.px(11, 2, yellow[4])
    c.hline(8, 12, 3, cedar[2])
    c.hline(9, 11, 3, straw[4])
    c.hline(8, 12, 4, cedar[1])
    c.px(9, 4, cedar[4])
    c.px(11, 4, cedar[3])
    c.hline(8, 12, 5, cw[2])

    # --- Two-Door Brushed Pearl/Silver Body (x=1..14, y=7..27) ---
    c.vline(1, 7, 27, cw[0])
    c.vline(14, 7, 27, steel[1])

    for y in range(7, 28):
        # Smooth brushed metallic horizontal shading from bright left to cool right
        c.px(2, y, white[6])
        c.px(3, y, cw[5])
        c.hline(4, 8, y, cw[4])
        c.hline(9, 11, y, cw[3])
        c.px(12, y, cw[2])
        c.px(13, y, steel[4])

    # Upper Freezer Door (y=7..13) + Recessed Handle Groove (y=14)
    c.hline(2, 13, 7, cw[5])
    c.hline(2, 13, 13, cw[2])
    # Recessed horizontal pocket handle & door gasket at y=14
    c.hline(2, 13, 14, steel[1])
    c.hline(3, 8, 14, steel[5])   # brushed chrome recessed pull
    c.hline(4, 7, 14, white[6])

    # Colorful Pixel Magnets & Sticky Note on Freezer Door (y=8..12)
    # Red heart/berry magnet
    c.px(5, 9, red[4])
    c.px(5, 10, cw[2])
    # Sunny yellow memo note held by blue dot magnet
    c.rect(8, 9, 10, 11, yellow[5])
    c.hline(8, 10, 11, yellow[4])
    c.px(9, 9, blue[4])  # magnet pin
    c.px(11, 10, cw[2])  # paper drop shadow
    c.px(11, 11, cw[2])
    # Teal magnet
    c.px(6, 11, teal[4])
    c.px(6, 12, cw[2])

    # Lower Tall Fridge Door (y=15..27)
    c.hline(2, 13, 15, white[6])
    c.px(13, 15, cw[4])
    # Vertical recessed chrome pocket handle on left (x=3..4, y=16..22)
    c.vline(3, 16, 22, steel[2])
    c.vline(4, 16, 22, white[6])
    c.px(3, 16, steel[1])
    c.px(3, 22, steel[1])
    # Sleek digital temp / inverter badge on upper right of fridge door
    c.rect(9, 17, 11, 18, steel[3])
    c.px(10, 17, teal[4])
    # Bottom door bevel above grille
    c.hline(2, 13, 27, cw[1])
    c.px(2, 27, cw[2])

    return c


# ---------------------------------------------------------------------------
# 4. mci-cooler.png (32x32) — Commercial 2-Door Illuminated Beverage Chiller
# ---------------------------------------------------------------------------
def build_cooler(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    navy = R["navy"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    foliage = R["foliage"]
    blue = R["blue"]
    pink = R["pink"]
    cream = R["cream"]
    cedar = R["cedar"]

    # --- 3/4 Top Roof & Cooling Unit Louver Box (x=3..28, y=1..3) ---
    c.hline(5, 26, 1, kuro[1])
    c.hline(9, 22, 1, steel[2])  # raised top condenser cover
    c.hline(10, 21, 2, steel[4])
    c.hline(4, 9, 2, steel[3])
    c.hline(22, 27, 2, steel[3])
    c.px(3, 2, kuro[1])
    c.px(28, 2, kuro[1])
    c.hline(3, 28, 3, navy[2])
    c.px(2, 3, kuro[1])
    c.px(29, 3, kuro[1])

    # --- Curved Cyan/White Illuminated Header Canopy (x=2..29, y=4..6) ---
    c.vline(2, 4, 29, kuro[0])
    c.vline(29, 4, 29, kuro[0])
    c.rect(3, 4, 28, 6, teal[2])
    c.hline(4, 27, 4, glass[6])
    c.hline(4, 27, 5, white[6])
    c.hline(4, 27, 6, teal[4])
    # Crisp cyan/blue graphic accents on lit marquee
    for lx in (7, 9, 10, 13, 14, 17, 18, 21, 22, 24):
        c.px(lx, 5, teal[3] if lx % 2 == 0 else blue[4])
    c.px(6, 5, orange[4])  # tiny sun/citrus emblem dot

    # --- Twin Dark-Framed Glass Doors (x=2..29, y=7..26) ---
    c.rect(3, 7, 28, 26, kuro[1])
    # Center vertical mullion (x=15..16)
    c.vline(15, 7, 26, kuro[2])
    c.vline(16, 7, 26, kuro[1])
    c.hline(3, 28, 7, steel[2])
    c.hline(3, 28, 26, kuro[2])

    # Glowing Glass Door Interiors: Left (x=4..14, y=8..25), Right (x=17..27, y=8..25)
    for gx1, gx2 in ((4, 14), (17, 27)):
        c.rect(gx1, 8, gx2, 25, glass[3])
        # Cool LED ceiling tube & bright side glow
        c.hline(gx1, gx2, 8, white[6])
        c.hline(gx1 + 1, gx2 - 1, 9, glass[5])
        c.vline(gx1, 9, 24, glass[5])
        c.vline(gx2, 9, 24, glass[4])
        # Deeper cool blue recess behind bottles
        c.rect(gx1 + 1, 10, gx2 - 1, 24, glass[2])
        # 4 crisp metallic/white shelves at y=12, 16, 20, 25
        for sy in (12, 16, 20, 25):
            c.hline(gx1, gx2, sy, cw[5])
            c.px(gx1 + 2, sy, yellow[4])  # tiny price tag
            c.px(gx2 - 2, sy, yellow[4])

    # --- 4 Rows of Crisp Colorful Cans & Bottles ---
    # Row 1 (y=9..11, 2px cans with 1px gap): Cola, Citrus, Melon Soda, Lemon
    row1_left = [(5, red[4], white[6]), (8, red[4], white[6]), (11, orange[4], yellow[5])]
    row1_right = [(18, foliage[5], white[6]), (21, foliage[4], yellow[5]), (24, yellow[4], white[6])]
    for bx, body_c, hi_c in row1_left + row1_right:
        c.rect(bx, 9, bx + 1, 11, body_c)
        c.px(bx, 9, cw[5])
        c.px(bx, 10, hi_c)

    # Row 2 (y=13..15, tall cans & cartons): Sports Blue, Teal Sparkling, Peach Pink, Milk Coffee
    row2_left = [(5, blue[4], white[6]), (8, blue[3], cw[5]), (11, teal[4], white[6])]
    row2_right = [(18, pink[4], white[6]), (21, cream[5], cedar[3]), (24, cedar[4], cream[6])]
    for bx, body_c, band_c in row2_left + row2_right:
        c.rect(bx, 13, bx + 1, 15, body_c)
        c.hline(bx, bx + 1, 14, band_c)
        c.px(bx, 13, white[6])

    # Row 3 (y=17..19, PET bottles with colored caps): Green Tea, Water, Orange, Berry
    row3_left = [(5, green[4], orange[4]), (8, green[3], orange[4]), (11, glass[6], blue[4])]
    row3_right = [(18, orange[4], foliage[5]), (21, orange[3], foliage[5]), (24, red[3], white[6])]
    for bx, body_c, cap_c in row3_left + row3_right:
        c.px(bx, 17, cap_c)
        c.px(bx + 1, 17, glass[4])
        c.rect(bx, 18, bx + 1, 19, body_c)
        c.px(bx, 18, white[6])

    # Row 4 (y=21..24, tall bottles & energy drinks): Golden Tea, Energy, Tonic, Craft Cola
    row4_left = [(5, yellow[3], red[4]), (8, yellow[4], red[4]), (11, kuro[2], foliage[5])]
    row4_right = [(18, blue[4], cw[5]), (21, teal[3], yellow[5]), (24, R["maple"][4], cream[5])]
    for bx, body_c, label_c in row4_left + row4_right:
        c.px(bx, 21, label_c)
        c.px(bx + 1, 21, glass[3])
        c.rect(bx, 22, bx + 1, 24, body_c)
        c.px(bx, 23, label_c)

    # Subtle diagonal glass glint + vertical brushed chrome handles (x=13 and x=18)
    c.px(6, 9, glass[6])
    c.px(7, 10, glass[6])
    c.px(19, 9, glass[6])
    c.px(20, 10, glass[6])
    c.vline(13, 13, 20, cw[5])
    c.px(13, 13, white[6])
    c.vline(18, 13, 20, cw[5])
    c.px(18, 13, white[6])

    # --- Slatted Compressor Kickplate & Caster Feet (x=2..29, y=27..30) ---
    c.rect(3, 27, 28, 29, kuro[2])
    c.hline(3, 28, 27, steel[2])
    for vx in range(4, 24, 2):
        c.vline(vx, 28, 29, kuro[0])
        c.vline(vx + 1, 28, 29, steel[2])
    # Glowing green compressor status LED on bottom right
    c.px(25, 28, green[5])
    c.px(26, 28, green[4])
    # Sturdy bottom feet at y=30
    c.hline(3, 6, 30, kuro[0])
    c.hline(14, 17, 30, kuro[0])
    c.hline(25, 28, 30, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 5. mci-rack.png (48x32) — Heavy-Duty Industrial Warehouse Storage Rack
# ---------------------------------------------------------------------------
def build_rack(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    blue = R["blue"]
    orange = R["orange"]
    steel = R["steel"]
    kuro = R["kuro"]
    straw = R["straw"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    wood = R["wood"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    teal = R["teal"]
    yellow = R["yellow"]
    red = R["red"]

    # --- 3/4 Rear Uprights & Side Diagonal Bracing (Depth Frame) ---
    # Rear posts (recessed 2px inward/upward for 3/4 depth)
    for rx in (4, 24, 42):
        c.vline(rx, 4, 28, blue[1])
        c.vline(rx + 1, 4, 28, blue[0])
    # Left & Right side frame diagonal steel cross-bracing
    for y in range(6, 28, 4):
        c.px(3, y, steel[2])
        c.px(3, y + 1, steel[3])
        c.px(44, y, steel[2])
        c.px(44, y + 1, steel[1])

    # --- 3/4 Shelf Wire/Steel Decks (behind front orange beams) ---
    for dy in (7, 17, 26):
        c.hline(3, 44, dy, steel[3])
        for gx in range(5, 44, 3):
            c.px(gx, dy, steel[4])

    # --- Cargo Layer 1: Uneven Organic Top Silhouette (y=1..7) ---
    # 1A) Tall Taped Kraft Shipping Box (x=5..13, y=1..7)
    c.hline(6, 13, 1, cedar[1])
    c.px(5, 2, cedar[1])
    c.hline(6, 12, 2, straw[5])  # 3/4 box top plane
    c.hline(5, 13, 3, straw[4])
    c.hline(7, 11, 2, cream[6])  # kraft packing tape strip across top
    c.vline(9, 3, 4, cream[5])   # tape flap over front edge
    c.rect(5, 4, 13, 7, cedar[4])
    c.vline(5, 3, 7, cedar[2])
    c.vline(13, 2, 7, cedar[2])
    c.hline(6, 12, 4, cedar[5])
    # Shipping label & red fragile mark
    c.rect(6, 5, 8, 6, white[6])
    c.px(7, 6, kuro[3])
    c.px(11, 5, red[4])
    c.px(11, 6, red[3])

    # 1B) Lower Stepped Parcel (x=14..21, y=3..7) -> creates uneven skyline!
    c.hline(15, 20, 3, cedar[1])
    c.hline(15, 20, 4, straw[4])
    c.px(17, 4, cream[6])
    c.rect(14, 5, 21, 7, straw[3])
    c.vline(14, 4, 7, straw[1])
    c.vline(21, 4, 7, straw[1])
    c.hline(15, 20, 5, straw[4])
    c.px(18, 6, white[5])
    c.px(19, 6, blue[3])

    # 1C) Slatted Timber Crate on Right Bay (x=25..33, y=2..7)
    c.hline(26, 33, 2, wood[1])
    c.hline(26, 32, 3, cedar[6])  # 3/4 crate lid
    c.rect(25, 4, 33, 7, fwood[4])
    c.vline(25, 3, 7, wood[2])
    c.vline(33, 3, 7, wood[2])
    c.hline(26, 32, 5, wood[2])   # horizontal slat gap
    c.hline(26, 32, 4, fwood[5])
    c.hline(26, 32, 6, fwood[4])
    c.px(27, 4, kuro[2])
    c.px(29, 6, kuro[2])

    # 1D) Shrink-Wrapped Supply Multipack (x=35..42, y=3..7)
    c.hline(36, 41, 3, cw[1])
    c.hline(36, 41, 4, white[6])
    c.rect(35, 5, 42, 7, cw[4])
    c.vline(35, 4, 7, cw[1])
    c.vline(42, 4, 7, cw[1])
    c.px(36, 5, glass[6])
    c.px(37, 6, glass[5])
    c.hline(36, 41, 6, blue[4])  # blue shrink-band stripe

    # --- Cargo Layer 2: Middle Shelf (y=10..17) ---
    # 2A) Three Industrial Blue Parts Hopper Bins (x=4..9, 10..15, 16..21, y=12..17)
    bin_contents = [yellow[4], cw[5], orange[4]]
    for idx, bx in enumerate((4, 10, 16)):
        c.rect(bx, 12, bx + 5, 17, blue[3])
        c.hline(bx, bx + 5, 12, blue[5])
        c.vline(bx, 12, 17, blue[4])
        c.vline(bx + 5, 12, 17, blue[1])
        # Open front hopper mouth showing small hardware inside
        c.rect(bx + 1, 13, bx + 4, 14, blue[0])
        c.px(bx + 2, 14, bin_contents[idx])
        c.px(bx + 3, 14, white[5])
        # Crisp white bin ID label on front lip
        c.hline(bx + 2, bx + 3, 16, white[6])

    # 2B) Stacked Corrugated Cartons (x=25..34, y=10..17)
    c.hline(26, 33, 10, cedar[1])
    c.hline(26, 33, 11, straw[5])
    c.rect(25, 12, 34, 14, cedar[4])
    c.hline(25, 34, 14, cedar[2])
    c.rect(25, 15, 34, 17, straw[3])
    c.vline(25, 11, 17, cedar[2])
    c.vline(34, 11, 17, cedar[2])
    c.px(29, 11, cream[6])
    c.vline(29, 12, 13, cream[5])
    c.rect(27, 15, 29, 16, white[6])
    c.px(32, 16, red[3])

    # 2C) Teal Industrial Supply Tote / Jerrycans (x=35..42, y=11..17)
    for jx, cap_c in ((35, red[4]), (39, yellow[4])):
        c.hline(jx + 1, jx + 2, 11, cap_c)
        c.rect(jx, 12, jx + 3, 17, teal[3])
        c.vline(jx, 12, 17, teal[4])
        c.vline(jx + 3, 12, 17, teal[1])
        c.rect(jx + 1, 14, jx + 2, 15, white[5])

    # --- Cargo Layer 3: Bottom Shelf (y=20..26) ---
    # 3A) Shrink-Wrapped White Bulk Reams (x=4..13, y=20..26)
    c.hline(5, 12, 20, cw[5])
    c.rect(4, 21, 13, 26, cw[4])
    c.vline(4, 21, 26, cw[2])
    c.vline(13, 21, 26, cw[1])
    c.hline(5, 12, 22, white[6])
    c.hline(5, 12, 24, cw[3])
    c.vline(7, 20, 26, blue[3])   # pallet strapping band
    c.vline(10, 20, 26, blue[3])

    # 3B) Heavy Dark Tool/Parts Crate with Yellow Latches (x=14..21, y=21..26)
    c.hline(15, 20, 21, steel[4])
    c.rect(14, 22, 21, 26, steel[2])
    c.vline(14, 22, 26, steel[3])
    c.vline(21, 22, 26, kuro[1])
    c.hline(14, 21, 23, kuro[1])
    c.px(16, 23, yellow[4])
    c.px(19, 23, yellow[4])

    # 3C) Bulk Kraft Carton & Yellow Caution Case (x=25..43, y=20..26)
    c.hline(26, 34, 20, straw[4])
    c.rect(25, 21, 35, 26, cedar[3])
    c.vline(25, 21, 26, cedar[4])
    c.vline(35, 21, 26, cedar[1])
    c.vline(30, 20, 23, cream[5])
    c.rect(27, 23, 29, 24, white[5])

    c.hline(37, 42, 21, yellow[5])
    c.rect(36, 22, 43, 26, yellow[3])
    c.vline(36, 22, 26, yellow[4])
    c.vline(43, 22, 26, orange[2])
    c.hline(36, 43, 23, kuro[1])
    c.px(38, 23, cw[5])
    c.px(41, 23, cw[5])

    # --- Orange Horizontal Load Beams (Foreground y=8..9, y=18..19, y=27..28) ---
    for by in (8, 18, 27):
        c.hline(3, 44, by, orange[4])
        c.hline(3, 44, by + 1, orange[3])
        # Crisp bright highlight runs along upper beam lip
        c.hline(4, 21, by, orange[5])
        c.hline(25, 43, by, orange[5])
        # Subtle beam end-connector bolts next to blue uprights
        for bx in (3, 21, 25, 44):
            c.px(bx, by, orange[2])
            c.px(bx, by + 1, orange[1])

    # --- Front Blue Upright Steel Posts (x=1..2, x=22..23, x=45..46, y=3..30) ---
    for px_x in (1, 22, 45):
        # Post cap at y=3
        c.hline(px_x, px_x + 1, 3, blue[5])
        c.vline(px_x, 4, 29, blue[4])
        c.vline(px_x + 1, 4, 29, blue[2])
        # Teardrop rack slot perforations every 3px
        for py in range(5, 29, 3):
            c.px(px_x + 1, py, blue[0])
        # Heavy bolted steel footplate at y=30
        c.hline(max(0, px_x - 1), min(47, px_x + 2), 30, kuro[1])
        c.px(px_x, 30, steel[3])

    return c


# ---------------------------------------------------------------------------
# 6. sento-shoe-locker.png (32x32) — Traditional Cypress Multi-Cubby Locker
# ---------------------------------------------------------------------------
def build_sento_shoe_locker(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 32)
    cedar = R["cedar"]
    fwood = R["floorwood"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cream = R["cream"]
    white = R["white"]
    yellow = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    teal = R["teal"]
    blue = R["blue"]
    kuro = R["kuro"]

    # --- Dark Recessed Plinth & Corner Timber Feet (x=2..29, y=28..30) ---
    c.hline(3, 28, 30, kuro[0])
    c.rect(3, 28, 28, 29, dwood[1])
    c.hline(4, 27, 28, dwood[0])
    # Sturdy corner timber feet (x=2..4 and x=27..29)
    c.rect(2, 28, 4, 30, wood[2])
    c.vline(2, 28, 30, wood[1])
    c.px(3, 28, wood[3])
    c.rect(27, 28, 29, 30, wood[2])
    c.vline(29, 28, 30, wood[0])
    c.px(27, 28, wood[3])

    # --- Warm Hinoki/Cedar 3/4 Top Shelf (x=1..30, y=4..7) ---
    c.hline(2, 29, 4, wood[1])
    c.px(1, 5, wood[1])
    c.px(30, 5, wood[1])
    c.hline(2, 29, 5, cedar[6])
    c.hline(2, 29, 6, cream[5])   # sunlit pale hinoki top plane
    c.hline(2, 29, 7, fwood[5])   # warm overhanging front cornice lip
    c.px(1, 6, wood[1])
    c.px(30, 6, wood[1])
    c.px(1, 7, wood[1])
    c.px(30, 7, wood[1])

    # --- Organic Top Props: Lucky Tray w/ Figurine & Folded Sento Towels (y=1..5) ---
    # 1) Small red-lacquer tray + tiny white/gold maneki-neko charm (x=5..12, y=1..5)
    c.hline(5, 12, 5, aka[2])
    c.hline(6, 11, 4, aka[4])
    c.px(5, 4, aka[1])
    c.px(12, 4, aka[1])
    # Tiny beckoning cat / ceramic charm on tray (x=7..9, y=1..4)
    c.px(7, 1, red[3])     # ear tip
    c.px(9, 1, red[3])     # ear tip
    c.hline(7, 9, 2, white[6])
    c.hline(7, 9, 3, white[5])
    c.px(8, 3, red[4])     # red collar
    c.px(8, 4, yellow[4])  # gold koban coin
    c.px(10, 3, yellow[4])

    # 2) Neatly stacked folded sento bath towels on right (x=19..26, y=2..5)
    # Bottom dyed indigo/teal towel (y=4..5)
    c.hline(19, 26, 4, teal[4])
    c.hline(19, 26, 5, blue[3])
    c.px(19, 4, teal[2])
    c.px(26, 4, teal[2])
    # Upper folded white cotton tenugui towel (y=2..3)
    c.hline(20, 25, 2, white[6])
    c.hline(20, 25, 3, cream[6])
    c.px(25, 3, cream[4])

    # --- Main Wooden Cabinet Frame & 4x3 Cubby Grid (x=2..29, y=8..27) ---
    c.rect(2, 8, 29, 27, wood[2])
    c.vline(2, 8, 27, wood[1])
    c.vline(29, 8, 27, wood[0])
    # Cast shadow right beneath overhanging top lip
    c.hline(3, 28, 8, wood[1])
    # Horizontal frame rails at y=14, 20, and bottom molded apron y=26..27
    c.hline(3, 28, 14, wood[2])
    c.hline(3, 28, 20, wood[2])
    c.hline(3, 28, 26, fwood[2])
    c.hline(3, 28, 27, wood[1])
    # Vertical stiles at x=3, 9, 15..16 (center post), 22, 28
    c.vline(3, 8, 26, fwood[2])
    c.vline(9, 8, 26, wood[2])
    c.vline(15, 8, 26, wood[2])
    c.vline(16, 8, 26, fwood[2])
    c.vline(22, 8, 26, wood[2])
    c.vline(28, 8, 26, wood[1])

    # 4 columns x 3 rows = 12 Cubby Doors (each exact 5x5 px!)
    col_xs = [4, 10, 17, 23]
    row_ys = [9, 15, 21]
    # Natural subtle hinoki/cedar timber tone variation across doors
    for r_idx, cy in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            warm_variant = (r_idx + c_idx) % 3
            base_c = cedar[5] if warm_variant == 0 else (fwood[5] if warm_variant == 1 else cedar[4])
            hi_c = cedar[6] if warm_variant != 2 else fwood[5]
            sh_c = fwood[3] if warm_variant == 1 else cedar[3]

            # Fill 5x5 cubby door face
            c.rect(cx, cy, cx + 4, cy + 4, base_c)
            c.hline(cx, cx + 4, cy, hi_c)       # top sunlit bevel
            c.vline(cx, cy, cy + 3, hi_c)       # left sunlit bevel
            c.hline(cx, cx + 4, cy + 4, sh_c)   # bottom door bevel
            c.vline(cx + 4, cy + 1, cy + 4, sh_c)

            # Tiny ivory number plaque at top-left (dx=1..2, dy=1)
            c.px(cx + 1, cy + 1, white[6])
            c.px(cx + 2, cy + 1, cream[5])

            # Traditional wooden key-plank latch (dx=3, dy=2..3)
            has_key_tag = (r_idx * 4 + c_idx) not in (2, 5, 9)  # 3 cubbies in-use (key taken!)
            c.px(cx + 3, cy + 2, wood[2])
            if has_key_tag:
                c.px(cx + 3, cy + 3, cream[6])  # wooden key tag inserted
                c.px(cx + 2, cy + 3, yellow[3]) # tiny brass pin
            else:
                c.px(cx + 3, cy + 3, dwood[1])  # empty keyhole slot

    return c


def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("mci-counter-register.png", (48, 32), build_counter_register),
        ("lounge-sofa-cream.png", (32, 32), build_lounge_sofa_cream),
        ("mci-fridge.png", (16, 32), build_fridge),
        ("mci-cooler.png", (32, 32), build_cooler),
        ("mci-rack.png", (48, 32), build_rack),
        ("sento-shoe-locker.png", (32, 32), build_sento_shoe_locker),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = 0
    print(f"{'Sprite':<26} {'Size':<8} {'Opaque':<7} {'Colors':<7} {'PV':<4} {'AV':<4} {'Black':<6} {'SHA256[:12]'}")
    print("-" * 82)
    for filename, expected_size, fn in builders:
        canvas = fn(ramps)
        assert (canvas.w, canvas.h) == expected_size, f"Size mismatch for {filename}"
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "OK" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{filename:<26} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:<7} {rep.unique_colors:<7} "
            f"{rep.palette_violations:<4} {rep.alpha_violations:<4} "
            f"{rep.pure_black_pixels:<6} {rep.pixel_sha256[:12]}  {status}"
        )
        if not rep.ok:
            failed += 1

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
