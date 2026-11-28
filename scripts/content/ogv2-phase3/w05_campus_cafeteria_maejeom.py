#!/usr/bin/env python3
"""OGv2 Phase-3 Agent 05 — Korean School Cafeteria (급식실) & Store (매점) Interior Props (Pure 1-Pass).

Generates 6 locked-palette 3/4 top-down pixel sprites into:
  tiledata/modern-campus/ogv2-phase3-campus/pieces/

Sprites:
  1. mc-ogv2-geupsik-bain-marie.png  (64x32) — Cafeteria Stainless 5-Dish Bain-Marie Line
  2. mc-ogv2-geupsik-sterilizer.png  (32x48) — UV Tray/Cutlery Sterilizer & Soup Barrel
  3. mc-ogv2-geupsik-tray-return.png (48x32) — Tray Return Conveyor, Waste Chute & Soak Bins
  4. mc-ogv2-maejeom-bread-shelf.png (48x32) — School Store Bakery, Snack & Cup-Noodle Gondola
  5. mc-ogv2-maejeom-drink-micro.png (48x48) — Glass Drink Chiller, Dual Microwaves & Hot-Water Bar
  6. mc-ogv2-student-kiosk-bar.png   (48x32) — Meal-Ticket Touch Kiosk & Iced-Coffee Pickup Bar
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"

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
# 1. mc-ogv2-geupsik-bain-marie.png (64x32)
#    Korean school cafeteria stainless-steel 5-dish serving line (급식실 배식대)
# ---------------------------------------------------------------------------
def build_geupsik_bain_marie(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(64, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    foliage = R["foliage"]
    green = R["green"]
    cedar = R["cedar"]
    straw = R["straw"]
    cha = R["cha"]
    teal = R["teal"]

    # --- Floor contact shadow & stainless leveling legs (y=28..30) ---
    c.hline(3, 61, 30, kuro[0])
    c.hline(2, 61, 29, kuro[1])
    for lx in (4, 21, 40, 57):
        c.rect(lx, 28, lx + 2, 30, steel[3])
        c.vline(lx, 28, 29, cw[4])
        c.vline(lx + 2, 28, 30, steel[1])
        c.hline(lx, lx + 2, 30, kuro[0])

    # --- Main Stainless Warming Counter Body (x=2..61, y=7..28) ---
    c.vline(2, 8, 28, steel[0])
    c.vline(61, 8, 28, kuro[1])
    c.hline(3, 60, 7, steel[1])

    # 3/4 Stainless Bain-Marie Top Deck (x=3..60, y=8..16)
    c.rect(3, 8, 60, 16, steel[5])
    c.hline(3, 60, 8, cw[5])
    c.hline(3, 45, 9, white[6])
    c.vline(3, 8, 16, cw[5])
    c.vline(60, 8, 16, steel[3])
    c.hline(3, 60, 16, white[6])  # bright front bullnose deck edge

    # --- 5 Food Wells in 3/4 Top Plane (y=9..15) ---
    # 1) Large Steamed White Rice Tub (밥통, x=5..16, y=9..15)
    c.rect(5, 9, 16, 15, steel[2])
    c.hline(5, 16, 9, steel[1])
    c.hline(5, 16, 15, cw[4])
    # Fluffy mounded steamed white rice
    c.rect(6, 10, 15, 14, white[6])
    c.hline(7, 14, 9, white[6])
    c.hline(6, 15, 13, cream[6])
    c.hline(6, 15, 14, cw[4])
    for rx, ry in ((8, 11), (11, 10), (13, 12), (9, 13)):
        c.px(rx, ry, cw[5])
    # White rice scoop handle resting at top-left
    c.px(6, 8, cw[5])
    c.px(7, 9, cream[5])

    # 2) Spicy Red Tteokbokki / Stir-fried Pork-Kimchi (제육/떡볶이, x=18..27, y=9..15)
    c.rect(18, 9, 27, 15, steel[2])
    c.hline(18, 27, 9, steel[1])
    c.rect(19, 10, 26, 14, red[3])
    c.hline(19, 25, 10, red[4])
    c.hline(20, 24, 11, orange[4])
    # Glossy rice-cake / meat highlights & green scallion flecks
    c.px(20, 11, red[5])
    c.px(23, 12, red[5])
    c.px(25, 11, orange[5])
    c.px(21, 13, orange[4])
    c.px(22, 11, foliage[5])
    c.px(24, 13, foliage[4])
    c.px(20, 12, white[6])  # sesame glint

    # 3) Crispy Golden Tonkatsu Cutlets (돈까스, x=29..38, y=9..15)
    c.rect(29, 9, 38, 15, steel[2])
    c.hline(29, 38, 9, steel[1])
    c.rect(30, 10, 37, 14, cedar[4])
    # Sliced golden-fried cutlets arranged diagonally
    for kx in (30, 32, 34, 36):
        c.vline(kx, 10, 13, orange[4])
        c.px(kx, 10, yellow[5])
        c.px(kx + 1, 11, straw[4])
        c.px(kx + 1, 13, cedar[3])
    # Savory brown tonkatsu sauce drizzle across center
    c.hline(31, 36, 12, cha[1])
    c.px(33, 11, cha[2])

    # 4) Seasoned Spinach / Greens Namul (시금치나물, x=40..48, y=9..15)
    c.rect(40, 9, 48, 15, steel[2])
    c.hline(40, 48, 9, steel[1])
    c.rect(41, 10, 47, 14, foliage[3])
    c.hline(41, 46, 10, foliage[4])
    c.px(42, 11, foliage[5])
    c.px(45, 11, green[4])
    c.px(43, 13, foliage[5])
    c.px(46, 12, foliage[2])
    # Carrot shred & sesame garnish
    c.px(44, 11, orange[4])
    c.px(42, 12, yellow[5])
    c.px(45, 13, white[6])

    # 5) Inset Round Hot Soup Well + Ladle (된장국/국통, x=50..59, y=9..15)
    c.rect(50, 9, 59, 15, steel[3])
    c.rect(51, 9, 58, 15, steel[1])
    c.rect(51, 10, 58, 14, orange[2])
    c.rect(52, 10, 57, 13, orange[3])
    c.hline(52, 56, 11, yellow[3])
    # Tofu cubes & green onion rings floating in broth
    c.px(53, 11, cream[6])
    c.px(56, 12, cream[5])
    c.px(54, 12, foliage[5])
    c.px(55, 13, orange[4])
    # Long stainless soup ladle sticking up on right (creates organic skyline!)
    c.px(57, 10, cw[5])
    c.px(58, 9, white[6])
    c.px(58, 8, cw[5])
    c.px(59, 7, kuro[2])

    # --- Sneeze-Guard Glass Canopy & Chrome Posts (x=4..59, y=2..8) ---
    # Top glass shelf plane (y=2..4)
    c.hline(5, 58, 2, steel[3])
    c.hline(5, 58, 3, glass[5])
    c.hline(6, 57, 4, glass[6])
    # Sloped front sneeze-guard shield (y=5..6) — translucent glints over rear edge
    c.hline(5, 58, 5, glass[4])
    c.hline(5, 58, 6, cw[5])  # crisp front chrome sneeze-guard trim bar
    for gx in (9, 10, 23, 24, 37, 38, 51, 52):
        c.px(gx, 3, white[6])
        c.px(gx + 1, 5, glass[6])
    # 4 vertical chrome sneeze-guard support posts
    for spx in (5, 22, 41, 58):
        c.vline(spx, 2, 8, steel[2])
        c.px(spx, 2, white[6])
        c.px(spx, 8, kuro[2])

    # Organic top-shelf props: Napkin dispenser & ladle cup on sneeze-guard top (y=0..2)
    c.rect(11, 1, 15, 2, cw[5])
    c.hline(11, 15, 0, steel[3])
    c.px(12, 1, white[6])
    c.px(14, 1, teal[4])
    # Extra tong holder cup on right shelf
    c.rect(45, 1, 47, 2, steel[4])
    c.px(45, 0, cw[5])
    c.px(47, 0, cw[4])

    # --- Lower Brushed Stainless Cabinet Front (x=3..60, y=19..28) ---
    for y in range(19, 29):
        c.hline(3, 60, y, steel[4] if y < 25 else steel[3])
    c.hline(3, 60, 19, steel[1])  # shadow cast by projecting tray slide rail!
    c.hline(3, 60, 20, steel[2])
    c.hline(3, 60, 28, steel[1])
    # 4 recessed cabinet doors + brushed metallic sheen
    for d_x1, d_x2 in ((4, 15), (17, 29), (31, 43), (45, 52)):
        c.vline(d_x1, 21, 27, cw[4])
        c.vline(d_x2, 21, 27, steel[2])
        c.hline(d_x1 + 1, d_x2 - 1, 21, steel[5])
        c.px(d_x1 + 2, 22, white[6])
        c.px(d_x1 + 3, 23, cw[5])
        # Recessed vertical pull
        c.vline(d_x2 - 2, 23, 25, steel[1])
    # Right-side thermostat & warm indicator panel (x=54..59, y=21..26)
    c.rect(54, 21, 59, 26, kuro[2])
    c.hline(54, 59, 21, steel[3])
    c.px(55, 22, green[5])   # power ON LED
    c.px(57, 22, orange[4])  # heater warm LED
    c.px(58, 22, red[4])
    c.rect(55, 24, 56, 25, steel[5])  # rotary thermostat dial
    c.px(58, 24, teal[4])

    # --- Projecting Front 3-Bar Tubular Tray Slide Rail (트레이 레일, x=1..62, y=16..18) ---
    c.hline(1, 62, 16, cw[5])
    c.hline(1, 62, 17, steel[3])
    c.hline(1, 62, 18, white[6])
    c.px(1, 16, steel[2])
    c.px(1, 18, steel[2])
    c.px(62, 16, steel[1])
    c.px(62, 18, steel[1])
    # Support brackets under rail
    for bx in (6, 23, 40, 56):
        c.vline(bx, 16, 19, steel[2])
        c.px(bx, 19, kuro[1])

    # One silver 5-compartment meal tray (식판) resting on left slide rail (x=8..16, y=15..18)
    c.rect(8, 15, 16, 18, cw[5])
    c.hline(8, 16, 15, white[6])
    c.hline(8, 16, 18, steel[3])
    c.px(9, 16, white[6])    # rice scoop already served!
    c.px(10, 16, white[6])
    c.px(12, 16, red[4])     # side dish dab
    c.px(14, 16, yellow[4])  # tonkatsu dab
    c.px(14, 17, orange[3])  # soup well

    return c


# ---------------------------------------------------------------------------
# 2. mc-ogv2-geupsik-sterilizer.png (32x48)
#    Cafeteria UV spoon/chopstick/tray sterilizer cabinet & soup urn
# ---------------------------------------------------------------------------
def build_geupsik_sterilizer(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 48)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    navy = R["navy"]
    blue = R["blue"]
    pink = R["pink"]
    teal = R["teal"]
    green = R["green"]
    red = R["red"]
    orange = R["orange"]

    # --- Floor contact shadow (y=44..46) ---
    c.hline(2, 29, 46, kuro[0])
    c.hline(2, 29, 45, kuro[1])

    # ===================================================================
    # LEFT: Tall Stainless Double-Door UV Sterilizer Cabinet (x=1..21, y=2..45)
    # ===================================================================
    # Sturdy stainless cabinet feet (y=43..45)
    for fx in (2, 18):
        c.rect(fx, 43, fx + 2, 45, steel[3])
        c.px(fx, 43, cw[5])
        c.hline(fx, fx + 2, 45, kuro[0])

    # 3/4 Top Roof Plane (x=1..21, y=4..8)
    c.hline(2, 20, 4, steel[1])
    c.px(1, 5, steel[1])
    c.px(21, 5, steel[1])
    c.hline(2, 20, 5, cw[5])
    c.hline(2, 20, 6, steel[5])
    c.hline(2, 20, 7, steel[4])
    c.hline(2, 20, 8, white[6])  # sunlit front roof lip

    # Organic Top Prop: Perforated green/teal utensil caddy + stacked spare cups (x=3..13, y=1..6)
    c.rect(4, 3, 9, 6, teal[3])
    c.hline(4, 9, 3, teal[5])
    c.vline(9, 3, 6, teal[1])
    c.px(5, 2, white[6])
    c.px(7, 2, cw[5])
    c.px(8, 1, white[6])
    # Small exhaust vent cap on top-right of cabinet (x=14..18, y=3..6)
    c.rect(14, 4, 18, 6, steel[3])
    c.hline(14, 18, 3, cw[4])
    c.hline(15, 17, 5, kuro[2])

    # Main Brushed Stainless Cabinet Body (x=1..21, y=8..43)
    c.vline(1, 6, 43, steel[0])
    c.vline(21, 6, 43, kuro[1])
    for y in range(9, 43):
        c.px(2, y, white[6] if y < 22 else cw[5])
        c.hline(3, 10, y, cw[4] if y < 26 else steel[5])
        c.hline(12, 19, y, steel[5] if y < 26 else steel[4])
        c.px(20, y, steel[3])

    # Upper Control Fascia (x=2..20, y=9..11)
    c.rect(3, 9, 19, 11, steel[2])
    c.rect(5, 9, 10, 10, kuro[0])
    c.px(6, 9, teal[5])     # glowing digital timer digits
    c.px(7, 9, teal[4])
    c.px(9, 9, green[5])
    c.px(13, 10, blue[5])   # UV sterilization active lamp
    c.px(15, 10, pink[4])   # heater lamp
    c.px(17, 10, red[4])    # power switch
    c.hline(2, 20, 12, steel[1])

    # Center Double-Door Seam (x=11, y=13..39)
    c.vline(11, 13, 39, kuro[2])

    # --- Twin Glowing Violet-Blue UV Viewing Windows (x=4..8 & x=14..18, y=14..37) ---
    for wx1, wx2 in ((4, 8), (14, 18)):
        # Recessed dark window gasket
        c.rect(wx1 - 1, 14, wx2 + 1, 37, steel[2])
        c.vline(wx1 - 1, 14, 37, steel[1])
        c.vline(wx2 + 1, 14, 37, cw[4])
        # Deep UV violet-indigo ambient chamber
        c.rect(wx1, 14, wx2, 37, navy[2])
        # Top UV-C fluorescent tube glow!
        c.hline(wx1, wx2, 14, white[6])
        c.hline(wx1, wx2, 15, pink[4])
        c.hline(wx1, wx2, 16, navy[5])

        # Rack 1 (y=17..19): Inverted stainless water cups catching UV glow
        c.hline(wx1, wx2, 20, blue[4])
        for cx_cup in (wx1, wx1 + 2, wx1 + 4):
            c.vline(cx_cup, 17, 19, cw[5])
            c.px(cx_cup, 17, white[6])
            if cx_cup + 1 <= wx2:
                c.vline(cx_cup + 1, 17, 19, navy[4])

        # Rack 2 (y=21..25): Upright stainless spoons & chopsticks in UV baskets
        c.hline(wx1, wx2, 26, blue[4])
        c.rect(wx1, 23, wx2, 25, navy[3])
        for sx in range(wx1, wx2 + 1):
            c.px(sx, 21 + (sx % 2), white[6] if sx % 2 == 0 else navy[5])
            c.px(sx, 22, cw[4] if sx % 2 == 0 else blue[4])

        # Rack 3 (y=27..31): Stacked silver 5-compartment meal trays (식판) on edge
        c.hline(wx1, wx2, 32, blue[4])
        for tx in range(wx1, wx2 + 1):
            is_tray = (tx - wx1) % 2 == 0
            c.vline(tx, 27, 31, cw[5] if is_tray else navy[1])
            if is_tray:
                c.px(tx, 27, white[6])
                c.px(tx, 29, pink[4])  # violet UV reflection on polished steel tray!

        # Rack 4 (y=33..36): More vertically slotted meal trays
        c.hline(wx1, wx2, 37, blue[3])
        for tx in range(wx1, wx2 + 1):
            is_tray = (tx - wx1) % 2 == 1
            c.vline(tx, 33, 36, blue[5] if is_tray else navy[1])
            if is_tray:
                c.px(tx, 33, cw[5])

        # Diagonal tempered glass specular reflection
        c.px(wx1, 18, white[6])
        c.px(wx1 + 1, 19, blue[5])

    # Chrome Door Latch Handles (x=10 and x=12, y=24..27)
    c.vline(10, 24, 27, white[6])
    c.vline(12, 24, 27, cw[5])
    c.px(10, 28, steel[2])
    c.px(12, 28, steel[2])

    # Lower Cabinet Kick Louvers (y=40..43)
    c.hline(2, 20, 39, steel[2])
    for ly in (40, 42):
        c.hline(4, 9, ly, steel[2])
        c.hline(13, 18, ly, steel[2])
    c.hline(2, 20, 43, steel[1])

    # ===================================================================
    # RIGHT: Insulated Cylindrical Soup Urn (보온 국통) on Wheeled Dolly (x=21..30, y=24..45)
    # ===================================================================
    # 3/4 Domed Stainless Lid + Center Loop Handle (y=24..29)
    c.hline(24, 27, 24, kuro[1])     # top grip bar
    c.px(24, 25, steel[3])
    c.px(27, 25, steel[3])
    c.hline(23, 28, 26, steel[1])
    c.hline(22, 29, 27, white[6])    # sunlit 3/4 elliptical lid crown
    c.hline(22, 29, 28, cw[5])
    c.px(22, 27, steel[2])
    c.px(29, 27, steel[2])
    c.px(29, 28, steel[3])
    # Dark insulated lid gasket & side toggle clamps at y=29
    c.hline(22, 29, 29, kuro[2])
    c.px(21, 29, cw[5])              # left toggle clamp
    c.px(30, 29, steel[4])           # right toggle clamp

    # Cylindrical Brushed Stainless Soup Barrel Body (x=22..29, y=30..40)
    for y in range(30, 41):
        c.px(22, y, steel[2])
        c.px(23, y, white[6])        # bright cylindrical vertical specular highlight
        c.px(24, y, cw[5])
        c.px(25, y, steel[5])
        c.px(26, y, steel[5])
        c.px(27, y, steel[4])
        c.px(28, y, steel[3])
        c.px(29, y, steel[1])
    # Side carry handles & upper/lower reinforcing steel bands
    c.hline(23, 28, 32, steel[3])
    c.hline(23, 28, 39, steel[3])
    c.vline(30, 32, 34, steel[2])
    # Warm caution / soup temperature badge & front dispense spigot (x=25..27, y=35..39)
    c.hline(25, 26, 34, orange[4])
    c.rect(25, 37, 26, 39, kuro[1])
    c.px(25, 37, red[4])             # hot soup tap lever!
    c.px(26, 40, cw[5])              # spout tip

    # Wheeled Stainless Ring Dolly Base (x=22..29, y=41..45)
    c.hline(22, 29, 41, cw[4])
    c.hline(22, 29, 42, steel[2])
    c.rect(22, 43, 23, 45, kuro[1])  # left caster wheel
    c.px(22, 43, steel[4])
    c.rect(28, 43, 29, 45, kuro[1])  # right caster wheel
    c.px(28, 43, steel[3])

    return c


# ---------------------------------------------------------------------------
# 3. mc-ogv2-geupsik-tray-return.png (48x32)
#    Cafeteria dish & tray return conveyor counter (급식실 식판 퇴식구 컨베이어)
# ---------------------------------------------------------------------------
def build_geupsik_tray_return(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    tile = R["tile"]
    glass = R["glass"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    green = R["green"]
    straw = R["straw"]

    # --- Floor contact shadow (y=29..30) ---
    c.hline(2, 45, 30, kuro[0])
    c.hline(3, 45, 29, kuro[1])

    # ===================================================================
    # REAR: Dish-Room Pass-Through Window Bulkhead (퇴식구 창, x=14..45, y=2..14)
    # ===================================================================
    c.hline(15, 44, 2, tile[2])
    c.hline(15, 44, 3, cw[5])        # 3/4 top ledge of pass-through frame
    c.hline(14, 45, 4, tile[5])
    c.vline(14, 4, 14, tile[2])
    c.vline(45, 4, 14, tile[1])
    c.rect(15, 5, 44, 13, tile[6])
    # Stainless window frame surrounding pass-through opening (x=17..42, y=5..13)
    c.rect(17, 5, 42, 13, steel[3])
    c.hline(17, 42, 5, steel[1])
    # Dark dishwashing room interior + translucent blue-green PVC splash strips!
    c.rect(18, 6, 41, 12, navy[0])
    for sx in range(19, 41, 3):
        c.vline(sx, 6, 12, glass[3])
        c.vline(sx + 1, 6, 11, glass[4])
        c.px(sx, 6, glass[5])
        c.px(sx + 1, 7, white[5])

    # ===================================================================
    # RIGHT & CENTER: Roller Conveyor Counter + Stacked Meal Trays (x=12..46, y=12..29)
    # ===================================================================
    # Conveyor 3/4 Trough Deck (x=12..46, y=12..18)
    c.hline(13, 45, 12, steel[2])
    c.hline(12, 46, 13, cw[5])       # rear stainless guide rail
    c.rect(12, 14, 46, 17, kuro[2])  # roller bed cavity
    # Cylindrical steel rollers every 2px across trough
    for rx in range(13, 46, 2):
        c.vline(rx, 14, 17, steel[5])
        c.px(rx, 14, white[6])
        c.vline(rx + 1, 14, 17, steel[2])
    # Front stainless guide rail & bullnose lip (y=17..18)
    c.hline(12, 46, 17, white[6])
    c.hline(12, 46, 18, steel[4])
    c.vline(12, 13, 28, steel[1])
    c.vline(46, 13, 28, kuro[1])

    # --- 2 Stacks of 5-Compartment Silver Korean Meal Trays (식판) on Rollers ---
    for tx in (20, 32):
        # Stack height base (3 nested trays, y=10..16)
        c.rect(tx, 11, tx + 9, 16, steel[3])
        c.hline(tx, tx + 9, 16, kuro[1])     # shadow on rollers
        c.hline(tx, tx + 9, 15, cw[4])       # lower nested tray rim
        c.hline(tx, tx + 9, 14, steel[2])
        # Top tray 3/4 face (y=10..13)
        c.rect(tx, 10, tx + 9, 13, cw[5])
        c.hline(tx, tx + 9, 10, white[6])
        c.vline(tx, 10, 13, white[6])
        c.vline(tx + 9, 10, 13, steel[3])
        # 5 stamped recessed compartments inside top 식판!
        c.rect(tx + 1, 11, tx + 2, 11, steel[3])  # side dish 1
        c.px(tx + 4, 11, steel[2])                # sauce well
        c.rect(tx + 6, 11, tx + 8, 11, steel[3])  # side dish 2
        c.rect(tx + 1, 12, tx + 4, 13, steel[4])  # rice well
        c.rect(tx + 6, 12, tx + 8, 13, steel[4])  # soup well
        c.hline(tx + 1, tx + 8, 13, cw[4])

    # --- Cutlery Soak Bins (수저 담금통) at Left End of Counter (x=11..18, y=9..15) ---
    c.rect(11, 11, 18, 15, teal[3])
    c.hline(11, 18, 11, teal[5])
    c.rect(12, 12, 17, 13, glass[5])  # soapy soak water surface
    # Bristling silver spoons & chopsticks sticking up at y=8..12!
    for ux, uy in ((12, 9), (13, 8), (15, 9), (16, 8), (17, 10)):
        c.vline(ux, uy, 12, white[6] if ux % 2 == 1 else cw[4])
    c.hline(11, 18, 15, teal[1])

    # --- Lower Stainless Conveyor Frame & Control Box (x=13..45, y=19..29) ---
    c.rect(13, 19, 45, 28, steel[4])
    c.hline(13, 45, 19, steel[2])
    c.hline(13, 45, 28, steel[1])
    # Recessed lower sliding doors (x=23..33 & x=34..44)
    c.rect(23, 21, 44, 27, steel[3])
    c.vline(33, 21, 27, steel[1])
    c.vline(34, 21, 27, cw[4])
    c.hline(24, 43, 21, steel[2])
    c.px(25, 22, cw[5])
    c.px(36, 22, cw[5])
    # Yellow Conveyor Switch Box with Red Emergency Stop Button (x=15..20, y=20..24)
    c.rect(15, 20, 20, 24, yellow[4])
    c.hline(15, 20, 20, yellow[5])
    c.vline(20, 20, 24, orange[2])
    c.px(17, 22, red[4])             # red mushroom E-stop
    c.px(18, 22, red[3])
    c.px(16, 21, green[5])           # conveyor running LED
    # Stainless support legs
    for lx in (13, 28, 44):
        c.rect(lx, 28, lx + 1, 30, steel[3])
        c.px(lx, 28, cw[5])
        c.hline(lx, lx + 1, 30, kuro[0])

    # ===================================================================
    # LEFT FOREGROUND: Blue Food-Waste Chute Barrel (잔반통, x=1..12, y=15..30)
    # ===================================================================
    # Stainless chute funnel lip on top of blue barrel (x=2..11, y=15..18)
    c.hline(3, 10, 15, steel[2])
    c.hline(2, 11, 16, white[6])
    c.hline(2, 11, 17, cw[4])
    c.rect(4, 16, 9, 17, kuro[1])    # deep waste chute mouth
    c.px(5, 17, orange[3])           # tiny food scrap hint inside chute
    c.px(7, 17, straw[3])
    c.hline(2, 11, 18, blue[5])      # bright royal-blue barrel rim

    # Cylindrical Royal-Blue Plastic Waste Barrel Body (x=2..11, y=19..29)
    for y in range(19, 30):
        c.px(2, y, blue[2])
        c.px(3, y, blue[5])          # bright left cylindrical highlight
        c.px(4, y, blue[4])
        c.hline(5, 8, y, blue[3])
        c.px(9, y, blue[2])
        c.px(10, y, blue[1])
        c.px(11, y, navy[1])
    # Molded barrel reinforcing ribs & side handles
    c.hline(3, 10, 22, blue[4])
    c.hline(3, 10, 23, blue[2])
    c.vline(1, 20, 22, blue[2])      # left handle ear
    c.vline(12, 20, 22, navy[1])     # right handle ear
    c.hline(3, 10, 29, navy[0])
    c.hline(3, 10, 30, kuro[0])

    return c


# ---------------------------------------------------------------------------
# 4. mc-ogv2-maejeom-bread-shelf.png (48x32)
#    Korean school store (매점) bakery, snack & cup-ramyeon 3-tier gondola
# ---------------------------------------------------------------------------
def build_maejeom_bread_shelf(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    wood = R["wood"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    straw = R["straw"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    green = R["green"]
    foliage = R["foliage"]
    blue = R["blue"]
    teal = R["teal"]
    pink = R["pink"]
    cha = R["cha"]

    # --- Plinth & floor contact shadow (y=29..30) ---
    c.hline(3, 45, 30, kuro[0])
    c.rect(3, 28, 44, 29, kuro[1])

    # --- Gondola Backboard & Warm Cedar Cheek Side Panels (x=2..45, y=4..29) ---
    # Backboard in warm cream/pegboard
    c.rect(4, 5, 43, 27, cream[4])
    for py in (8, 16, 23):
        c.hline(4, 43, py, wood[1])  # deep shelf under-shadow

    # Left & right warm timber side cheeks (x=2..3 and x=44..45)
    c.vline(2, 5, 29, wood[1])
    c.vline(3, 4, 29, cedar[5])
    c.px(3, 4, cedar[6])
    c.vline(44, 4, 29, cedar[3])
    c.vline(45, 5, 29, wood[0])
    # Center vertical steel divider upright
    c.vline(23, 5, 27, steel[2])
    c.vline(24, 5, 27, steel[3])

    # Top 3/4 Wooden Shelf Deck (y=6..7)
    c.hline(3, 44, 6, cedar[6])
    c.hline(3, 44, 7, fwood[4])

    # ===================================================================
    # TOP OVER-SHELF (y=1..6): Pyramid Cup-Ramyeon Stacks & Puffed Snack Bags
    # ===================================================================
    # Left: 2-tier pyramid of Korean Cup Ramyeon bowls (육개장/신라면/김치사발면, x=5..21, y=1..6)
    # Bottom row of 3 tapered white/red ramyeon cups (x=5..9, 11..15, 17..21, y=4..6)
    for rx, lid_c in ((5, red[4]), (11, orange[4]), (17, red[3])):
        c.hline(rx, rx + 4, 4, lid_c)
        c.hline(rx, rx + 4, 5, white[6])
        c.hline(rx + 1, rx + 3, 6, red[4])
        c.px(rx + 2, 5, lid_c)
    # Upper pyramid row of 2 stacked ramyeon cups (x=8..12, 14..18, y=1..3) -> stepped skyline!
    for rx, lid_c in ((8, red[4]), (14, yellow[4])):
        c.hline(rx, rx + 4, 1, lid_c)
        c.px(rx + 1, 1, white[6])
        c.hline(rx, rx + 4, 2, white[6])
        c.hline(rx + 1, rx + 3, 3, lid_c)

    # Right: Airy Foil Snack Bags standing tall (x=25..42, y=2..6)
    snack_top = [
        (25, 29, yellow[4], yellow[5], red[4]),    # Honey/potato chip bag
        (30, 34, green[3], foliage[5], white[6]),  # Onion/herb snack bag
        (35, 38, blue[3], blue[4], yellow[5]),     # Salted corn chip bag
        (39, 43, red[3], red[4], yellow[4]),       # Shrimp cracker bag
    ]
    for sx1, sx2, sh_c, hi_c, acc_c in snack_top:
        c.hline(sx1, sx2, 2, hi_c)                 # crimped foil top seal
        c.rect(sx1, 3, sx2, 6, sh_c)
        c.vline(sx1, 3, 6, hi_c)
        c.px(sx1 + 1, 4, acc_c)
        c.px(sx1 + 2, 4, white[6])

    # ===================================================================
    # TIER 1 (y=9..15): Wrapped School 매점 Breads (피자빵·크림빵·초코롤·소보로빵)
    # ===================================================================
    # 1A) Savory Pizza Breads (피자빵, x=5..12, y=10..13)
    for bx in (5, 9):
        c.px(bx, 10, white[6])                     # clear cellophane twist ear!
        c.rect(bx, 11, bx + 3, 13, orange[4])
        c.hline(bx + 1, bx + 2, 11, yellow[5])     # melted cheese
        c.px(bx + 1, 12, red[4])                   # pizza sauce
        c.px(bx + 2, 12, foliage[5])               # bell pepper dot

    # 1B) Plump Cream / Red-Bean Buns (단팥·슈크림빵, x=14..22, y=10..13)
    for bx in (14, 19):
        c.hline(bx + 1, bx + 2, 10, cream[6])
        c.rect(bx, 11, bx + 3, 13, fwood[5])
        c.hline(bx + 1, bx + 2, 12, white[6])      # whipped cream filling peek
        c.px(bx + 3, 10, glass[6])                 # cellophane wrapper glint

    # 1C) Rich Chocolate Rolls / Choco Bread (초코롤빵, x=25..33, y=10..13)
    for bx in (25, 30):
        c.hline(bx, bx + 3, 10, cha[3])
        c.rect(bx, 11, bx + 3, 13, wood[2])
        c.px(bx + 1, 11, cream[5])                 # swirl center
        c.px(bx, 10, white[6])                     # wrapper glint

    # 1D) Golden Streusel Soboro Breads (소보로빵, x=35..43, y=10..13)
    for bx in (35, 40):
        c.hline(bx + 1, bx + 2, 10, yellow[5])
        c.rect(bx, 11, bx + 3, 13, orange[4])
        c.px(bx + 1, 12, yellow[4])
        c.px(bx + 2, 11, cedar[4])
        c.px(bx + 3, 10, white[6])

    # Shelf 1 Deck + Yellow Korean Price Tags (y=14..15)
    c.hline(4, 43, 14, cedar[5])
    c.hline(4, 43, 15, steel[1])
    for ptx in (6, 15, 26, 36):
        c.hline(ptx, ptx + 2, 15, yellow[5])
        c.px(ptx + 2, 15, yellow[4])

    # ===================================================================
    # TIER 2 (y=16..22): Cookie Boxes, Choco-Pie Packs & Sweet Pouches
    # ===================================================================
    mid_items = [
        (5, 9, red[4], white[6], cha[2]),          # Choco-pie red box
        (10, 13, pink[4], white[6], pink[2]),      # Strawberry biscuit stick box
        (14, 18, yellow[4], orange[4], white[6]),  # Custard cake box
        (19, 22, green[4], yellow[5], green[2]),   # Matcha wafer pack
        (25, 29, blue[4], white[6], yellow[4]),    # Milk biscuit carton
        (30, 34, orange[4], yellow[5], cedar[3]),  # Caramel puff box
        (35, 38, teal[4], white[6], teal[2]),      # Mint candy tub
        (39, 43, red[3], yellow[4], white[6]),     # Spicy tteok snack pack
    ]
    for ix1, ix2, c_main, c_band, c_sh in mid_items:
        c.rect(ix1, 17, ix2, 20, c_main)
        c.hline(ix1, ix2, 17, c_band)
        c.vline(ix2, 18, 20, c_sh)
        c.px(ix1 + 1, 19, c_band)

    # Shelf 2 Deck + Yellow Price Tags (y=21..22)
    c.hline(4, 43, 21, cedar[5])
    c.hline(4, 43, 22, steel[1])
    for ptx in (6, 14, 26, 35, 40):
        c.hline(ptx, ptx + 1, 22, yellow[5])

    # ===================================================================
    # TIER 3 (y=23..28): Bottom Bulk Cartons & Multipack Ramyeon / Jelly Tubs
    # ===================================================================
    # Kraft snack carton on left (x=5..13, y=24..27)
    c.rect(5, 24, 13, 27, straw[4])
    c.hline(5, 13, 24, straw[5])
    c.rect(7, 25, 10, 26, red[4])
    c.px(8, 25, white[6])
    # Shrink-wrapped 6-pack cup noodles (x=15..22, y=24..27)
    c.rect(15, 24, 22, 27, cw[5])
    c.hline(15, 22, 24, red[4])
    c.hline(15, 22, 26, orange[4])
    c.px(16, 25, glass[6])
    # Clear jelly / candy jars & multipack snacks on right (x=25..43, y=24..27)
    c.rect(25, 24, 30, 27, glass[5])
    c.hline(25, 30, 24, red[4])      # red jar lid
    c.px(26, 26, yellow[4])
    c.px(28, 25, pink[4])
    c.px(29, 26, green[4])

    c.rect(32, 24, 37, 27, blue[3])
    c.hline(32, 37, 24, blue[5])
    c.px(34, 25, yellow[5])

    c.rect(38, 24, 43, 27, orange[3])
    c.hline(38, 43, 24, yellow[4])
    c.px(40, 25, white[6])

    # Bottom Shelf Lip + Price Tags (y=28)
    c.hline(4, 43, 28, wood[2])
    for ptx in (8, 18, 27, 39):
        c.hline(ptx, ptx + 1, 28, yellow[5])

    return c


# ---------------------------------------------------------------------------
# 5. mc-ogv2-maejeom-drink-micro.png (48x48)
#    School 매점 glass-door drink chiller + dual microwave & hot-water counter
# ---------------------------------------------------------------------------
def build_maejeom_drink_micro(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    pink = R["pink"]
    green = R["green"]
    foliage = R["foliage"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    wood = R["wood"]
    straw = R["straw"]
    cha = R["cha"]

    # --- Floor contact shadow across full station (y=45..46) ---
    c.hline(2, 46, 46, kuro[0])
    c.hline(2, 46, 45, kuro[1])

    # ===================================================================
    # LEFT: Tall Illuminated School 매점 Glass Drink Cooler (x=2..23, y=3..45)
    # ===================================================================
    # 3/4 Top Condenser Roof (x=3..22, y=3..5)
    c.hline(4, 21, 3, kuro[1])
    c.hline(6, 19, 3, steel[3])
    c.hline(3, 22, 4, steel[4])
    c.hline(3, 22, 5, navy[2])

    # Lit Cyan/White Top Marquee Header (x=2..23, y=6..9, ZERO letters!)
    c.vline(2, 5, 44, kuro[0])
    c.vline(23, 5, 44, kuro[1])
    c.rect(3, 6, 22, 9, teal[3])
    c.hline(4, 21, 6, glass[6])
    c.hline(4, 21, 7, white[6])
    c.hline(4, 21, 8, glass[5])
    # Cheerful graphic citrus/banana/milk droplet icon dots on marquee
    c.rect(10, 7, 11, 8, yellow[5])
    c.px(12, 7, green[4])
    c.px(14, 7, pink[4])
    c.px(15, 8, blue[4])

    # Tall Glass Door Frame & Illuminated Interior (x=3..22, y=10..40)
    c.rect(3, 10, 22, 40, kuro[1])
    c.hline(3, 22, 10, steel[2])
    c.rect(4, 11, 21, 39, glass[2])
    c.hline(4, 21, 11, white[6])     # top LED strip
    c.vline(4, 12, 38, glass[5])     # left LED strip glow
    c.vline(20, 12, 38, glass[4])

    # 5 Crisp White Wire Shelves + Yellow Price Tags (y=16, 22, 28, 34, 39)
    for sy in (16, 22, 28, 34, 39):
        c.hline(4, 20, sy, cw[5])
        c.px(6, sy, yellow[5])
        c.px(13, sy, yellow[5])
        c.px(18, sy, yellow[4])

    # Shelf 1 (y=12..15): Iconic Chubby Korean Banana Milk (단지 바나나우유) & Strawberry Milk!
    for jx, body_c, cap_c in (
        (5, yellow[5], green[4]),
        (8, yellow[5], green[4]),
        (11, yellow[4], green[4]),
        (14, pink[5], red[4]),
        (17, pink[4], red[4]),
    ):
        c.hline(jx, jx + 1, 12, cap_c)          # green/red foil seal cap!
        c.rect(jx, 13, jx + 1, 15, body_c)      # chubby tapered jar body
        c.px(jx, 13, white[6])

    # Shelf 2 (y=18..21): Peach Tea & Apple/Orange Juice Brick Cartons (피크닉·쿨피스)
    for jx, body_c, top_c in (
        (5, pink[4], white[6]),
        (8, pink[4], yellow[5]),
        (11, foliage[5], white[6]),
        (14, orange[4], yellow[5]),
        (17, orange[5], red[4]),
    ):
        c.hline(jx, jx + 1, 18, top_c)
        c.rect(jx, 19, jx + 1, 21, body_c)
        c.px(jx, 20, white[6])

    # Shelf 3 (y=24..27): Choco Milk, Coffee Milk & White Milk Gable Cartons
    for jx, body_c, roof_c in (
        (5, cha[3], cream[5]),
        (8, wood[3], orange[4]),
        (11, cedar[4], cream[6]),
        (14, white[6], blue[4]),
        (17, white[5], green[4]),
    ):
        c.px(jx, 24, roof_c)                    # pitched gable-top carton peak!
        c.px(jx + 1, 24, white[6])
        c.rect(jx, 25, jx + 1, 27, body_c)

    # Shelf 4 (y=30..33): Canned Sodas & Sports Drinks
    for jx, body_c, stripe_c in (
        (5, blue[4], white[6]),
        (8, blue[3], cw[5]),
        (11, green[4], yellow[5]),
        (14, red[4], white[6]),
        (17, teal[4], white[6]),
    ):
        c.rect(jx, 30, jx + 1, 33, body_c)
        c.px(jx, 30, cw[5])
        c.px(jx, 31, stripe_c)

    # Shelf 5 (y=35..38): Cold Water & Barley Tea PET Bottles
    for jx, body_c, cap_c in (
        (5, glass[6], blue[4]),
        (8, glass[5], blue[4]),
        (11, glass[6], teal[4]),
        (14, yellow[3], orange[4]),
        (17, cedar[4], red[4]),
    ):
        c.px(jx, 35, cap_c)
        c.rect(jx, 36, jx + 1, 38, body_c)
        c.px(jx, 36, white[6])

    # Glass diagonal specular streak & vertical chrome pull handle (x=21, y=21..29)
    c.px(6, 12, white[6])
    c.px(7, 13, glass[6])
    c.vline(21, 21, 29, white[6])
    c.px(21, 30, steel[3])

    # Bottom Louvered Compressor Grille (x=3..22, y=41..44)
    c.rect(3, 41, 22, 44, kuro[2])
    c.hline(3, 22, 41, steel[2])
    for vx in range(5, 18, 2):
        c.vline(vx, 42, 43, kuro[0])
        c.vline(vx + 1, 42, 43, steel[2])
    c.px(20, 42, green[5])

    # ===================================================================
    # RIGHT: Counter w/ 2 White Microwaves on Rack + Hot-Water Dispenser (x=24..46)
    # ===================================================================
    # --- 3/4 Countertop Surface (x=24..46, y=27..31) ---
    c.hline(24, 45, 27, wood[2])
    c.rect(24, 28, 46, 30, cream[6])
    c.hline(24, 46, 30, white[6])
    c.hline(24, 46, 31, cedar[5])    # warm bullnose wood edge
    c.vline(46, 28, 44, wood[1])

    # --- 2 White Microwaves on 2-Tier Steel Rack (x=25..37, y=11..29) ---
    # Rack vertical steel posts
    c.vline(25, 13, 29, steel[2])
    c.vline(37, 13, 29, steel[1])
    c.hline(25, 37, 20, steel[4])    # mid rack shelf bar

    # Upper White Microwave (x=25..37, y=11..19 — active warm glow inside!)
    c.hline(26, 36, 11, cw[2])
    c.hline(25, 37, 12, white[6])    # 3/4 top surface of upper microwave
    c.rect(25, 13, 37, 19, white[6])
    c.vline(25, 13, 19, cw[3])
    c.vline(37, 13, 19, cw[2])
    c.hline(25, 37, 19, cw[3])
    # Microwave glass window (warm amber interior heating bread!)
    c.rect(26, 14, 32, 18, kuro[1])
    c.rect(27, 15, 31, 17, orange[3])
    c.hline(28, 30, 16, yellow[5])   # glowing warm snack inside!
    c.px(27, 15, white[6])
    # Handle & digital green timer + keypad
    c.vline(33, 14, 18, cw[4])
    c.rect(34, 14, 36, 15, kuro[1])
    c.px(35, 14, green[5])
    c.px(35, 17, teal[4])
    c.px(36, 17, orange[4])

    # Lower White Microwave (x=25..37, y=21..29 — standby sleek dark glass!)
    c.rect(25, 21, 37, 29, cw[5])
    c.hline(25, 37, 21, white[6])
    c.vline(25, 21, 29, cw[3])
    c.vline(37, 21, 29, cw[2])
    c.hline(25, 37, 29, cw[2])
    # Dark glass window with diagonal glint
    c.rect(26, 23, 32, 27, kuro[1])
    c.px(27, 24, glass[5])
    c.px(28, 25, glass[3])
    c.vline(33, 23, 27, white[6])
    c.rect(34, 23, 36, 24, kuro[1])
    c.px(35, 23, teal[5])
    c.px(35, 26, green[4])
    c.px(36, 26, red[4])

    # --- Commercial Hot-Water Dispenser for Cup Noodles (온수기, x=39..45, y=15..29) ---
    c.hline(40, 44, 15, steel[2])
    c.hline(39, 45, 16, white[6])    # 3/4 stainless top lid
    c.rect(39, 17, 45, 28, cw[5])
    c.vline(39, 17, 28, white[6])
    c.vline(44, 17, 28, steel[4])
    c.vline(45, 17, 28, steel[2])
    c.hline(39, 45, 18, steel[3])
    # Vertical water-level gauge + red HOT & blue WARM taps!
    c.vline(43, 20, 25, glass[4])
    c.px(40, 19, red[4])             # boiling indicator LED
    c.px(41, 19, green[5])
    c.px(40, 23, red[4])             # red hot-water safety tap
    c.px(42, 23, blue[4])            # blue tap
    # Dark drip tray + waiting red cup ramyeon at y=25..29!
    c.rect(39, 27, 45, 29, kuro[1])
    c.rect(40, 25, 42, 27, white[6])
    c.hline(40, 42, 25, red[4])

    # --- Lower Wood Utility Counter w/ Chopstick Cubby & Waste Bin Slot (x=24..45, y=32..44) ---
    c.rect(24, 32, 45, 44, cedar[5])
    c.hline(24, 45, 32, wood[2])
    c.vline(24, 32, 44, wood[2])
    c.vline(35, 32, 44, wood[2])
    # Left cubby: Wooden chopsticks & napkin dispenser recess (x=26..33, y=34..38)
    c.rect(26, 34, 33, 38, wood[1])
    c.rect(27, 35, 29, 38, straw[5])  # bundle of wooden chopsticks!
    c.rect(31, 36, 32, 38, white[6])  # tissue stack
    # Lower cabinet pull
    c.hline(28, 31, 41, steel[4])
    # Right bay: Cup-ramyeon empty bowl disposal flap (x=37..43, y=34..43)
    c.rect(37, 34, 43, 37, steel[3])
    c.hline(38, 42, 35, kuro[1])      # swing trash flap slit
    c.rect(37, 39, 43, 43, fwood[4])
    c.px(38, 41, steel[4])

    return c


# ---------------------------------------------------------------------------
# 6. mc-ogv2-student-kiosk-bar.png (48x32)
#    University student union touch meal-ticket kiosk & iced-coffee pickup bar
# ---------------------------------------------------------------------------
def build_student_kiosk_bar(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    stone = R["stone"]
    glass = R["glass"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    cha = R["cha"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    green = R["green"]
    foliage = R["foliage"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    pink = R["pink"]

    # ===================================================================
    # LEFT: Standing Self-Order Meal-Ticket Touch Kiosk (무인 식권발매기, x=2..15, y=2..30)
    # ===================================================================
    # Heavy steel floor footplate (x=2..14, y=28..30)
    c.hline(2, 14, 30, kuro[0])
    c.hline(2, 14, 29, steel[3])
    c.hline(3, 13, 28, cw[4])

    # Lower pedestal column (x=4..12, y=22..28)
    c.rect(4, 22, 12, 27, steel[4])
    c.vline(4, 22, 27, cw[5])
    c.vline(11, 22, 27, steel[3])
    c.vline(12, 22, 27, kuro[2])

    # Upper Kiosk Touch Housing (x=3..13, y=2..22)
    c.hline(4, 12, 2, steel[1])
    c.hline(3, 13, 3, white[6])      # 3/4 angled top bezel
    c.rect(3, 4, 13, 22, kuro[2])
    c.vline(3, 4, 22, cw[5])
    c.vline(13, 4, 22, kuro[0])

    # Bright Portrait Touchscreen UI (x=4..12, y=5..16 — ZERO letters!)
    c.rect(4, 5, 12, 16, white[6])
    c.hline(4, 12, 5, blue[4])       # top app header bar
    c.px(5, 5, teal[5])
    # 2x3 grid of colorful campus meal & drink photo tiles
    menu_tiles = [
        (5, 7, orange[4]), (9, 7, red[4]),
        (5, 10, foliage[5]), (9, 10, yellow[4]),
        (5, 13, cedar[4]), (9, 13, pink[4]),
    ]
    for mx, my, mc in menu_tiles:
        c.rect(mx, my, mx + 2, my + 1, mc)
        c.px(mx, my, cream[6])
    # Bottom green/blue order confirm button bar
    c.hline(5, 11, 15, cw[4])
    c.hline(5, 8, 16, blue[4])
    c.hline(9, 11, 16, green[4])

    # Card Reader, QR Scanner & Paper Meal-Ticket (식권) Dispenser Bay (x=4..12, y=18..21)
    c.rect(4, 18, 12, 21, kuro[1])
    c.rect(5, 18, 7, 19, steel[3])   # receipt/ticket slot bezel
    c.rect(5, 19, 6, 21, white[6])   # white paper 식권 peeking out!
    c.px(6, 20, blue[4])
    c.rect(9, 18, 11, 19, yellow[4]) # IC/campus card tap pad
    c.px(10, 20, teal[5])            # glowing QR scanner window

    # ===================================================================
    # RIGHT: Wood-and-Stone Espresso & Iced-Coffee Pickup Bar (x=17..46, y=3..30)
    # ===================================================================
    # Plinth shadow (x=17..46, y=29..30)
    c.hline(17, 46, 30, kuro[0])
    c.hline(17, 46, 29, dwood[1])

    # Lower Architectural Fluted Oak Slatted Front (x=17..46, y=18..28)
    c.vline(17, 14, 29, wood[1])
    c.vline(46, 14, 29, dwood[0])
    for sx in range(18, 46):
        if sx % 2 == 0:
            c.vline(sx, 18, 28, cedar[5])
            c.px(sx, 18, cedar[4])
            c.px(sx, 28, fwood[3])
        else:
            c.vline(sx, 18, 28, wood[2])
    # Subtle recessed brass/stone toe trim at y=28
    c.hline(18, 45, 18, wood[1])     # under-counter lip shadow

    # 3/4 Pale Quartz Stone Countertop Slab (x=17..46, y=13..17)
    c.hline(18, 45, 13, stone[2])
    c.rect(17, 14, 46, 16, stone[6])
    c.hline(18, 45, 14, white[6])
    c.hline(17, 46, 17, stone[5])    # crisp front stone bullnose edge
    c.px(46, 17, stone[3])

    # --- 1) Commercial 2-Group Espresso Machine (x=18..29, y=3..15) ---
    # Stacked white espresso cups on top cup-warmer rail (y=3..5)
    for cx_cup in (19, 22, 26):
        c.hline(cx_cup, cx_cup + 1, 3, white[6])
        c.hline(cx_cup, cx_cup + 1, 4, cw[4])
    # Machine 3/4 top deck & polished stainless body (y=5..15)
    c.hline(18, 29, 5, white[6])
    c.rect(18, 6, 29, 14, steel[4])
    c.vline(18, 6, 14, cw[5])
    c.vline(29, 6, 14, kuro[2])
    c.hline(19, 28, 7, kuro[2])
    c.px(23, 7, white[6])            # central pressure gauge
    c.px(24, 7, red[4])
    c.px(20, 7, green[5])
    # Dark brew chamber + dual portafilter handles + steam wand
    c.rect(19, 9, 28, 13, kuro[1])
    c.hline(20, 21, 10, steel[5])    # left group head
    c.vline(20, 11, 12, kuro[3])
    c.hline(25, 26, 10, steel[5])    # right group head
    c.vline(26, 11, 12, kuro[3])
    c.vline(28, 9, 12, cw[5])        # chrome steam wand
    # Stainless drip tray on stone counter (y=14..15)
    c.hline(18, 29, 14, cw[5])
    c.hline(18, 29, 15, steel[2])

    # --- 2) 3 Flavored Syrup Bottles w/ Pumps (x=31..36, y=8..15) ---
    for bx, syrup_c in ((31, yellow[4]), (33, orange[4]), (35, red[4])):
        c.px(bx, 8, kuro[2])         # black pump nozzle!
        c.px(bx, 9, cw[5])           # bottle neck
        c.vline(bx, 10, 14, syrup_c)
        c.vline(bx + 1, 10, 14, glass[4])
        c.px(bx, 12, white[6])       # syrup label dot
        c.hline(bx, bx + 1, 15, stone[4])

    # --- 3) Pickup Bar Mat + 3 Takeaway Iced-Coffee Cups w/ Straws (x=37..45, y=7..15) ---
    c.rect(37, 14, 45, 15, kuro[1])  # dark rubber pickup mat

    # Cup 1 (x=37..39): Iced Americano w/ green straw
    c.px(38, 7, green[4])
    c.px(38, 8, green[5])
    c.hline(37, 39, 9, glass[6])     # clear dome lid
    c.rect(37, 10, 39, 14, cha[1])
    c.px(37, 10, white[6])           # ice cube glint
    c.px(38, 11, cha[3])

    # Cup 2 (x=40..42): Layered Iced Cafe Latte w/ orange straw
    c.px(41, 7, orange[4])
    c.px(41, 8, orange[5])
    c.hline(40, 42, 9, glass[6])
    c.hline(40, 42, 10, cedar[4])    # espresso float layer
    c.hline(40, 42, 11, fwood[5])
    c.rect(40, 12, 42, 14, cream[6]) # cold milk layer
    c.px(40, 12, white[6])

    # Cup 3 (x=43..45): Strawberry / Matcha Iced Latte w/ pink/green layers
    c.px(44, 8, green[4])
    c.hline(43, 45, 9, white[6])     # whipped/dome top
    c.hline(43, 45, 10, foliage[5])  # matcha float
    c.rect(43, 11, 45, 14, pink[4])  # strawberry milk base
    c.px(43, 12, pink[5])

    return c


def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("mc-ogv2-geupsik-bain-marie.png", (64, 32), build_geupsik_bain_marie),
        ("mc-ogv2-geupsik-sterilizer.png", (32, 48), build_geupsik_sterilizer),
        ("mc-ogv2-geupsik-tray-return.png", (48, 32), build_geupsik_tray_return),
        ("mc-ogv2-maejeom-bread-shelf.png", (48, 32), build_maejeom_bread_shelf),
        ("mc-ogv2-maejeom-drink-micro.png", (48, 48), build_maejeom_drink_micro),
        ("mc-ogv2-student-kiosk-bar.png", (48, 32), build_student_kiosk_bar),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = 0
    print(f"{'Sprite':<34} {'Size':<8} {'Opaque':<7} {'Colors':<7} {'PV':<4} {'AV':<4} {'Black':<6} {'SHA256'}")
    print("-" * 138)
    for filename, expected_size, fn in builders:
        canvas = fn(ramps)
        assert (canvas.w, canvas.h) == expected_size, f"Size mismatch for {filename}"
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "OK" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{filename:<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:<7} {rep.unique_colors:<7} "
            f"{rep.palette_violations:<4} {rep.alpha_violations:<4} "
            f"{rep.pure_black_pixels:<6} {rep.pixel_sha256}  {status}"
        )
        if not rep.ok:
            failed += 1

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
