#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J14 Konbini, Vending & Life Infrastructure — Batch j14_b04
(일본 이색·음료 자판기 컬렉션 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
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

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ground_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# 1. jp-j14-vending-red-drk (2x3 = 32x48, Class A)
#    Iconic glossy crimson Japanese street beverage vending machine showing
#    illuminated rows of cold blue and hot red canned drinks.
# ==============================================================================
def gen_vending_red_drk() -> None:
    c = Canvas(32, 48)
    rd, mp = P["red"], P["maple"]
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    bl, nv, gl = P["blue"], P["navy"], P["glass"]
    yw, og, gr, ch = P["yellow"], P["orange"], P["green"], P["cha"]
    asph = P["asphalt"]

    # Bottom-right opaque contact shadow
    c.ground_shadow(5, 45, 29, 46, asph[1])
    c.ground_shadow(28, 7, 29, 45, asph[1])

    # Outer rectangular silhouette (strictly vertical sides x=3..27, y=2..44)
    c.fill_rect(3, 2, 27, 44, mp[0])

    # --- Class A 3/4 Flat Roof Slab (y=3..8: 6px top plane + y=9 bright front edge + y=10 eave) ---
    c.fill_rect(4, 3, 26, 8, rd[3])
    c.hline(4, 26, 3, rd[2])
    c.vline(4, 3, 8, rd[4])
    c.vline(26, 3, 8, mp[2])
    # Pressed sheet-metal weather seam ribs on roof
    c.hline(6, 24, 5, mp[2])
    c.hline(6, 24, 6, rd[4])
    c.hline(4, 26, 9, rd[5])      # crisp front top edge bevel
    c.hline(5, 11, 9, wh[5])      # glossy top-left lacquer glint
    c.hline(4, 26, 10, mp[1])     # eave overhang shadow

    # Glossy crimson cabinet front chassis (y=11..43)
    c.fill_rect(4, 11, 26, 43, rd[3])
    c.vline(4, 11, 42, rd[4])     # left warm highlight column
    c.vline(26, 11, 42, mp[2])    # right side shaded edge

    # Illuminated showcase window frame (x=5..25, y=12..28)
    c.stroke_rect(5, 12, 25, 28, ku[1])
    c.fill_rect(6, 13, 24, 27, cw[5])
    c.hline(6, 24, 13, wh[6])     # top interior fluorescent tube

    # --- ROW 1 (y=14..18): Cold Beverages + Blue "つめたい" (COLD) Bar (y=19..20) ---
    # 5 miniature cans/PET bottles across x=7..23
    cold_drinks = [
        (7, rd[3], wh[6], rd[4]),   # Crimson Cola PET/can
        (11, gl[5], bl[4], wh[6]),  # Clear Mineral Water
        (15, bl[4], wh[6], bl[5]),  # Blue Ion Sports Drink
        (19, gr[4], yw[5], gr[5]),  # Melon Soda can
        (22, yw[4], wh[6], og[4]),  # Lemon Vitamin Fizz
    ]
    for dx, body_c, lbl_c, cap_c in cold_drinks:
        w = 2
        c.hline(dx, dx + w - 1, 14, cap_c)
        c.fill_rect(dx, 15, dx + w - 1, 18, body_c)
        c.set(dx, 16, lbl_c)
    # Crisp Blue COLD price & button strip (y=19..20)
    c.hline(6, 24, 19, bl[4])
    c.hline(6, 24, 20, bl[2])
    for bx in (7, 11, 15, 19, 22):
        c.set(bx, 19, wh[6])      # lit cold selection button dot

    # --- ROW 2 (y=21..25): Hot Winter Cans + Red/Orange "あたたかい" (HOT) Bar (y=26..27) ---
    c.hline(6, 24, 21, cw[4])
    hot_drinks = [
        (7, ku[1], yw[4], st[6]),   # Black Hot Canned Coffee
        (11, ch[4], wh[6], yw[5]),  # Café au Lait gold/brown can
        (15, yw[4], og[4], rd[3]),  # Hot Corn Potage Soup can
        (19, mp[3], wh[6], rd[4]),  # Hot Oshiruko sweet red-bean can
        (22, gr[3], wh[5], og[4]),  # Hot Green Tea mini PET
    ]
    for dx, body_c, lbl_c, cap_c in hot_drinks:
        c.hline(dx, dx + 1, 22, cap_c)
        c.fill_rect(dx, 23, dx + 1, 25, body_c)
        c.set(dx, 24, lbl_c)
    # Crisp Red/Orange HOT price & button strip (y=26..27)
    c.hline(6, 24, 26, rd[4])
    c.hline(6, 24, 27, mp[2])
    for bx in (7, 11, 15, 19, 22):
        c.set(bx, 26, yw[5])      # glowing warm selection button dot

    # Subtle diagonal glass reflection near upper-left of showcase
    c.set(7, 15, wh[6])
    c.set(8, 14, wh[6])

    # --- Middle Zone (y=29..35): Iconic White Ribbon Swoop (left) + Coin/Bill Panel (right) ---
    # Classic crimson-and-white dynamic ribbon wave on left front panel (x=5..16, y=30..34)
    c.hline(5, 10, 31, wh[6])
    c.hline(8, 14, 32, wh[6])
    c.hline(12, 16, 33, wh[5])
    c.hline(6, 11, 32, rd[5])

    # Metallic payment escutcheon on right (x=18..25, y=29..35)
    c.fill_rect(18, 29, 25, 35, st[4])
    c.stroke_rect(18, 29, 25, 35, st[2])
    # Red digital LED price readout ("130")
    c.fill_rect(19, 30, 22, 31, ku[0])
    c.set(19, 30, rd[4])
    c.set(21, 30, rd[4])
    # Coin slot & return lever on top-right, 1000-yen bill slot below
    c.set(24, 30, ku[0])
    c.set(24, 31, og[4])
    c.hline(19, 21, 33, ku[0])    # bill insert slit
    c.hline(19, 21, 32, gr[5])    # green bill-ready LED bar
    c.fill_rect(23, 33, 24, 34, ku[1])  # coin return cup

    # --- Lower Recessed Drink Pickup Hatch (x=6..21, y=36..40) ---
    c.stroke_rect(6, 36, 21, 40, mp[1])
    c.fill_rect(7, 37, 20, 39, ku[1])
    c.hline(7, 20, 37, st[5])     # stainless top hinge bar
    c.hline(12, 15, 38, cw[3])    # "PUSH" plate center

    # Lower right compressor louver & dark recessed kickplate (y=41..43)
    c.hline(22, 25, 38, mp[1])
    c.hline(22, 25, 40, mp[1])
    c.fill_rect(4, 42, 26, 43, ku[1])
    c.hline(4, 26, 41, mp[2])

    # Tiny stabilizing feet at bottom corners (y=44)
    c.fill_rect(4, 44, 6, 44, ku[2])
    c.fill_rect(24, 44, 26, 44, ku[2])
    c.fill_rect(7, 44, 23, 44, asph[1])

    c.save("jp-j14-vending-red-drk")


# ==============================================================================
# 2. jp-j14-vending-blue-tea (2x3 = 32x48, Class A)
#    Clean white-and-sky-blue Japanese street vending machine stocked with
#    bottled green tea, mineral water and sports drinks.
# ==============================================================================
def gen_vending_blue_tea() -> None:
    c = Canvas(32, 48)
    cw, wh, st, ku = P["coolwhite"], P["white"], P["steel"], P["kuro"]
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    gr, fo, yw, og, ch = P["green"], P["foliage"], P["yellow"], P["orange"], P["cha"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 29, 46, asph[1])
    c.ground_shadow(28, 7, 29, 45, asph[1])

    # Outer silhouette (x=3..27, y=2..44)
    c.fill_rect(3, 2, 27, 44, nv[0])

    # --- Class A 3/4 Flat Roof Slab (y=3..8: 6px white/blue top + y=9 bevel + y=10 eave) ---
    c.fill_rect(4, 3, 26, 8, cw[4])
    c.hline(4, 26, 3, bl[4])      # sky-blue rear trim collar
    c.vline(4, 3, 8, cw[5])
    c.vline(26, 3, 8, cw[2])
    c.stroke_rect(7, 5, 23, 7, cw[3])
    c.hline(4, 26, 9, wh[6])      # bright front top edge highlight
    c.hline(4, 26, 10, bl[3])     # cool sky-blue eave shadow band

    # Clean white upper body + refreshing sky-blue lower wave apron (y=11..43)
    c.fill_rect(4, 11, 26, 34, cw[5])
    c.vline(4, 11, 34, wh[6])
    c.vline(26, 11, 34, cw[3])
    # Sky-blue lower splash wave (y=33..41)
    c.fill_rect(4, 35, 26, 41, bl[4])
    c.hline(4, 13, 33, bl[5])
    c.hline(4, 17, 34, bl[4])
    c.hline(14, 26, 34, bl[5])
    c.vline(4, 35, 41, bl[5])
    c.vline(26, 35, 41, bl[2])

    # Illuminated cool-cyan showcase window (x=5..25, y=12..28)
    c.stroke_rect(5, 12, 25, 28, bl[2])
    c.fill_rect(6, 13, 24, 27, gl[6])
    c.hline(6, 24, 13, wh[6])

    # --- ROW 1 (y=14..18): Bottled Japanese Green Tea, Matcha & Barley Tea ---
    tea_bottles = [
        (7, gr[3], gr[5], og[4]),   # Oi-Ocha green tea PET (orange cap)
        (11, fo[4], yw[5], gr[5]),  # Rich Uji Matcha bottle
        (15, gr[4], wh[6], wh[6]),  # Ayataka cloudy green tea
        (19, ch[4], yw[4], og[4]),  # Mugicha roasted barley tea
        (22, tl[4], wh[6], bl[4]),  # Jasmine / Herb tea PET
    ]
    for dx, body_c, lbl_c, cap_c in tea_bottles:
        c.set(dx, 14, cap_c)
        c.fill_rect(dx, 15, dx + 1, 18, body_c)
        c.hline(dx, dx + 1, 16, lbl_c)
    # Sky-blue button bar 1 (y=19..20)
    c.hline(6, 24, 19, bl[4])
    c.hline(6, 24, 20, cw[3])
    for bx in (7, 11, 15, 19, 22):
        c.set(bx, 19, wh[6])

    # --- ROW 2 (y=21..25): Mineral Water & Ion Sports Drink PET Bottles ---
    c.hline(6, 24, 21, wh[6])
    water_bottles = [
        (7, gl[5], wh[6], bl[5]),   # Alps Natural Mineral Water
        (11, gl[5], bl[4], bl[5]),  # Sparkling Water
        (15, bl[3], wh[6], wh[6]),  # Pocari-style blue ion sports drink
        (19, cw[5], bl[4], bl[4]),  # Aquarius-style isotonic bottle
        (22, yw[5], gr[4], wh[6]),  # Citrus Vitamin Water
    ]
    for dx, body_c, lbl_c, cap_c in water_bottles:
        c.set(dx, 22, cap_c)
        c.fill_rect(dx, 23, dx + 1, 25, body_c)
        c.set(dx, 24, lbl_c)
        c.set(dx + 1, 23, wh[6])
    # Cool blue/teal button bar 2 (y=26..27)
    c.hline(6, 24, 26, bl[4])
    c.hline(6, 24, 27, bl[2])
    for bx in (7, 11, 15, 19, 22):
        c.set(bx, 26, gl[6])

    # --- Middle Zone (y=29..35): Green Tea Leaf / Water Drop Motif + IC Card Panel ---
    # Fresh green tea leaf & blue water droplet emblem on clean white field (x=6..15, y=30..33)
    c.fill_rect(7, 30, 9, 32, gr[4])
    c.set(8, 30, fo[5])
    c.set(6, 32, gr[3])
    c.fill_rect(12, 30, 13, 32, bl[4])
    c.set(12, 29, bl[5])

    # Modern dark-slate cashless IC & coin panel on right (x=17..25, y=29..35)
    c.fill_rect(17, 29, 25, 35, st[3])
    c.stroke_rect(17, 29, 25, 35, nv[2])
    # Glowing cyan/green Suica/IC touch pad on left of payment module
    c.fill_rect(18, 30, 20, 32, ku[1])
    c.set(19, 31, tl[5])
    # Digital display + coin slot + bill slit
    c.fill_rect(22, 30, 24, 31, ku[0])
    c.set(23, 30, gl[6])
    c.hline(18, 21, 34, ku[0])
    c.set(23, 34, st[6])

    # --- Lower Frosted-Blue Bottle Pickup Flap (x=6..21, y=36..40) ---
    c.stroke_rect(6, 36, 21, 40, bl[1])
    c.fill_rect(7, 37, 20, 39, gl[2])
    c.hline(7, 20, 37, cw[5])     # white-silver top hinge bar
    c.hline(11, 16, 38, gl[5])    # translucent frosted inner gleam

    # Base navy kickplate & corner feet (y=42..44)
    c.fill_rect(4, 42, 26, 43, nv[1])
    c.fill_rect(4, 44, 6, 44, ku[2])
    c.fill_rect(24, 44, 26, 44, ku[2])
    c.fill_rect(7, 44, 23, 44, asph[1])

    c.save("jp-j14-vending-blue-tea")


# ==============================================================================
# 3. jp-j14-vending-icecream (2x3 = 32x48, Class A)
#    Charming pastel-cream and mint Japanese Seventeen-style cone and stick
#    ice-cream vending machine with colorful flavor chart.
# ==============================================================================
def gen_vending_icecream() -> None:
    c = Canvas(32, 48)
    cr, wh, cw, st, ku = P["cream"], P["white"], P["coolwhite"], P["steel"], P["kuro"]
    tl, pk, yw, og = P["teal"], P["pink"], P["yellow"], P["orange"]
    rd, gr, fo, nv, ch = P["red"], P["green"], P["foliage"], P["navy"], P["cha"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 29, 46, asph[1])
    c.ground_shadow(28, 7, 29, 45, asph[1])

    # Outer silhouette (x=3..27, y=2..44)
    c.fill_rect(3, 2, 27, 44, tl[0])

    # --- Class A 3/4 Pastel Mint & Cream Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(4, 3, 26, 8, tl[4])
    c.hline(4, 26, 3, tl[3])
    c.vline(4, 3, 8, tl[5])
    c.vline(26, 3, 8, tl[2])
    # Cream & strawberry-pink decorative center top panel
    c.fill_rect(7, 4, 23, 7, cr[5])
    c.hline(8, 22, 6, pk[4])
    c.hline(4, 26, 9, cr[6])      # bright cream front roof edge
    c.hline(4, 26, 10, pk[2])     # warm berry overhang shadow

    # Pastel cream cabinet chassis with mint & pink side piping (y=11..43)
    c.fill_rect(4, 11, 26, 41, cr[6])
    c.vline(4, 11, 41, tl[5])     # pastel mint left trim
    c.vline(5, 11, 41, wh[6])
    c.vline(26, 11, 41, tl[3])    # shaded mint right trim

    # Cheerful Strawberry-Pink Header Marquee ("17 ICE" vibe, x=6..25, y=11..13)
    c.fill_rect(6, 11, 25, 13, pk[3])
    c.hline(6, 25, 11, pk[4])
    # "17" yellow badge on left + white pixel letters across marquee
    c.fill_rect(7, 11, 10, 13, yw[5])
    c.set(8, 12, rd[3])
    c.set(9, 12, rd[3])
    for lx in (13, 15, 18, 21, 23):
        c.set(lx, 12, wh[6])

    # --- Iconic Colorful Flavor Chart Grid (x=6..25, y=14..28) ---
    c.stroke_rect(6, 14, 25, 28, tl[3])
    c.fill_rect(7, 15, 24, 27, wh[6])

    # Row 1 of Flavor Cards (y=15..19): 4 Miniature Ice-Cream Cones!
    cone_flavors = [
        (7, pk[4], pk[5]),    # Strawberry Swirl Cone
        (12, tl[5], ch[2]),   # Choco-Mint Cone
        (16, cr[5], wh[6]),   # Rich Vanilla Cone
        (21, fo[5], gr[5]),   # Uji Matcha Cone
    ]
    for fx, scoop1, scoop2 in cone_flavors:
        c.fill_rect(fx, 15, fx + 2, 16, scoop1)
        c.set(fx + 1, 15, scoop2)
        c.hline(fx, fx + 2, 17, og[4])      # golden waffle cone rim
        c.set(fx + 1, 18, og[3])            # waffle cone tip
    # Pastel push-button strip 1 (y=19..20)
    c.hline(7, 24, 19, pk[5])
    for bx in (8, 13, 17, 22):
        c.set(bx, 19, pk[3])
    c.hline(7, 24, 20, cw[3])

    # Row 2 of Flavor Cards (y=21..25): 4 Colorful Popsicle Sticks & Ice Bars!
    bar_flavors = [
        (7, ch[3], ch[5]),    # Double Chocolate Almond Bar
        (12, nv[4], pk[4]),   # Kyoho Grape Sherbet Stick
        (16, yw[4], og[4]),   # Mango / Citrus Ice Bar
        (21, gr[4], pk[4]),   # Melon & Berry Pop
    ]
    for fx, bar1, bar2 in bar_flavors:
        c.fill_rect(fx, 21, fx + 2, 23, bar1)
        c.set(fx, 21, bar2)
        c.set(fx + 1, 24, cr[4])            # tiny wooden popsicle stick!
    # Pastel mint push-button strip 2 (y=26..27)
    c.hline(7, 24, 26, tl[5])
    for bx in (8, 13, 17, 22):
        c.set(bx, 26, tl[2])
    c.hline(7, 24, 27, cw[3])

    # --- Middle Zone (y=29..35): Cute Cone Decal (left) + Mint Payment Unit (right) ---
    # Twin-scoop pastel cone graphic on cream front (x=7..13, y=30..34)
    c.fill_rect(9, 30, 11, 31, pk[4])
    c.set(10, 30, wh[6])
    c.set(8, 31, tl[5])
    c.hline(9, 11, 32, og[4])
    c.set(10, 33, og[3])

    # Mint-and-silver coin & bill selector on right (x=16..24, y=29..35)
    c.fill_rect(16, 29, 24, 35, cw[4])
    c.stroke_rect(16, 29, 24, 35, tl[3])
    c.fill_rect(17, 30, 20, 31, ku[1])
    c.set(18, 30, rd[4])
    c.set(19, 30, rd[4])          # "160" LED price
    c.set(22, 30, ku[0])          # coin slot
    c.hline(17, 20, 33, ku[0])    # bill slot
    c.set(22, 33, pk[3])          # coin return button

    # --- Lower Insulated Freezer Dispensing Door (x=7..20, y=36..40) ---
    # Thick insulated pastel-mint door that seals -20C cold air inside
    c.stroke_rect(7, 36, 20, 40, tl[2])
    c.fill_rect(8, 37, 19, 39, tl[5])
    c.hline(8, 19, 37, wh[6])
    c.hline(11, 16, 38, pk[3])    # pink pull-flap grip handle

    # Pastel mint & pink lower skirt + feet (y=41..44)
    c.hline(4, 26, 41, pk[4])
    c.fill_rect(4, 42, 26, 43, tl[3])
    c.fill_rect(4, 44, 6, 44, ku[2])
    c.fill_rect(24, 44, 26, 44, ku[2])
    c.fill_rect(7, 44, 23, 44, asph[1])

    c.save("jp-j14-vending-icecream")


# ==============================================================================
# 4. jp-j14-vending-hot-food (3x3 = 48x48, Class A)
#    Nostalgic Showa yellow-and-orange highway rest-stop hot udon/ramen and
#    toasted sandwich vending machine with glowing 'HOT' marquee.
# ==============================================================================
def gen_vending_hot_food() -> None:
    c = Canvas(48, 48)
    yw, og, rd = P["yellow"], P["orange"], P["red"]
    cr, wh, st, ku = P["cream"], P["white"], P["steel"], P["kuro"]
    wd, cd, ch, gr, pk = P["wood"], P["cedar"], P["cha"], P["green"], P["pink"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 45, 46, asph[1])
    c.ground_shadow(44, 7, 45, 45, asph[1])

    # Wide Showa retro steel cabinet silhouette (x=3..43, y=2..44)
    c.fill_rect(3, 2, 43, 44, wd[0])

    # --- Class A 3/4 Vintage Mustard-Yellow Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(4, 3, 42, 8, yw[3])
    c.hline(4, 42, 3, yw[2])
    c.vline(4, 3, 8, yw[4])
    c.vline(42, 3, 8, og[2])
    # Top steam exhaust vent box & Showa weathered seam line
    c.fill_rect(16, 4, 29, 7, st[3])
    c.hline(17, 28, 4, st[5])
    c.hline(18, 27, 6, ku[1])
    c.set(8, 5, og[2])
    c.set(37, 6, og[2])
    c.hline(4, 42, 9, yw[5])      # bright warm front roof edge
    c.hline(4, 42, 10, og[1])     # deep retro orange-brown eave shadow

    # Showa Ochre-Yellow & Tangerine-Orange Steel Front Body (y=11..43)
    c.fill_rect(4, 11, 42, 42, yw[4])
    c.vline(4, 11, 42, yw[5])
    c.vline(42, 11, 42, og[2])
    # Retro horizontal orange waist band & lower border
    c.fill_rect(4, 17, 42, 18, og[3])
    c.fill_rect(4, 32, 42, 33, og[3])
    c.fill_rect(4, 41, 42, 42, og[2])

    # --- Glowing Showa "HOT" & Udon/Toast Lightbox Marquee (x=6..40, y=11..16) ---
    c.stroke_rect(6, 11, 40, 16, rd[2])
    c.fill_rect(7, 12, 39, 15, cr[6])
    # Bold glowing red badge on left (x=7..20, y=12..15) spelling crisp pixel "HOT"
    c.fill_rect(7, 12, 20, 15, rd[3])
    # 'H' (x=9..11, y=12..15)
    c.vline(9, 12, 15, yw[5])
    c.vline(11, 12, 15, yw[5])
    c.set(10, 13, yw[5])
    # 'O' (x=13..15, y=12..15)
    c.stroke_rect(13, 12, 15, 15, yw[5])
    # 'T' (x=17..19, y=12..15)
    c.hline(17, 19, 12, yw[5])
    c.vline(18, 12, 15, yw[5])

    # Right marquee side (x=22..38): Retro brushstroke characters ("うどん そば") + steam icon
    c.fill_rect(23, 13, 25, 15, rd[4])   # mini red bowl mark
    c.hline(23, 25, 12, og[4])
    for kx in (28, 30, 33, 35, 37):
        c.vline(kx, 12, 14, wd[1])
        c.set(kx + 1, 14, rd[3])

    # --- Center Backlit Dish Showcase (Left/Mid: x=6..28, y=19..31) ---
    c.stroke_rect(6, 19, 28, 31, st[3])
    c.fill_rect(7, 20, 27, 30, cr[5])

    # Dish Panel 1 (x=8..16, y=20..28): Steaming Kitsune/Tempura Udon Bowl!
    c.fill_rect(8, 20, 16, 28, ku[1])
    # Ceramic udon bowl seen in appetizing 3/4 graphic
    c.fill_rect(9, 23, 15, 27, rd[2])
    c.hline(9, 15, 22, cr[6])            # pale dashi broth & white udon noodles
    c.hline(10, 14, 23, wh[6])
    c.fill_rect(10, 21, 12, 22, og[4])   # golden shrimp tempura / aburaage
    c.set(11, 21, yw[5])
    c.set(13, 22, gr[4])                 # chopped green negi
    c.set(14, 22, pk[4])                 # pink kamaboko fishcake
    # Glowing red order button 1 + price window (y=29..30)
    c.fill_rect(9, 29, 12, 30, rd[4])
    c.fill_rect(14, 29, 16, 30, yw[5])

    # Center chrome divider
    c.vline(17, 20, 30, st[4])

    # Dish Panel 2 (x=18..26, y=20..28): Hot Toasted Ham & Cheese Sandwich!
    c.fill_rect(18, 20, 26, 28, wd[2])
    # Golden grill-marked triangle toast slices + foil wrap corner
    c.fill_rect(19, 21, 25, 26, og[4])
    c.hline(20, 24, 22, yw[5])           # golden toasted bread face
    c.set(21, 23, wd[3])                 # diagonal sear mark
    c.set(23, 24, wd[3])
    c.hline(20, 24, 25, pk[4])           # warm ham & melted yellow cheese layer
    c.set(22, 25, yw[5])
    c.hline(19, 25, 27, st[6])           # silver aluminum foil wrapper bottom
    # Glowing orange order button 2 (y=29..30)
    c.fill_rect(19, 29, 22, 30, og[4])
    c.fill_rect(24, 29, 26, 30, yw[5])

    # --- Right Retro Stainless Control Column (x=30..40, y=19..31) ---
    c.fill_rect(30, 19, 40, 31, st[5])
    c.stroke_rect(30, 19, 40, 31, st[2])
    # Glowing Showa Nixie / Red LED Countdown Timer ("25" seconds!)
    c.fill_rect(32, 20, 38, 23, ku[0])
    c.set(33, 21, og[5])
    c.set(34, 22, og[4])
    c.set(36, 21, rd[4])
    c.set(37, 22, og[5])
    # Amber "調理中" (Cooking) lamp + 100-yen coin slot + return cup
    c.fill_rect(32, 25, 35, 26, og[4])
    c.set(33, 25, yw[5])
    c.vline(38, 25, 26, ku[0])           # vertical coin slot
    c.fill_rect(32, 28, 35, 30, st[2])   # coin return cup
    c.set(38, 29, st[6])

    # --- Lower Hot Bowl Dispensing Bay & Wooden Chopstick Pocket (y=34..41) ---
    # Left wide stainless hot-udon delivery hatch (x=7..27, y=34..40)
    c.stroke_rect(7, 34, 27, 40, st[2])
    c.fill_rect(8, 35, 26, 39, ku[1])
    c.hline(8, 26, 35, st[5])            # stainless top shield bar
    c.hline(11, 23, 38, og[3])           # warm amber glow inside bowl chamber
    c.hline(14, 20, 39, yw[4])

    # Right built-in disposable waribashi (wooden chopsticks) holder pocket (x=30..39, y=34..40)
    c.stroke_rect(30, 34, 39, 40, st[2])
    c.fill_rect(31, 36, 38, 39, cr[4])
    # Upright wooden waribashi chopstick bundle tips peeking out at y=34..35!
    for cx in range(32, 38):
        c.vline(cx, 34, 35, cd[6] if cx % 2 == 0 else cd[4])
    c.hline(31, 38, 37, rd[3])           # red paper "箸" band across chopstick pocket

    # Dark vintage steel base kickplate & heavy feet (y=43..44)
    c.hline(4, 42, 43, ku[1])
    c.fill_rect(5, 44, 8, 44, ku[2])
    c.fill_rect(38, 44, 41, 44, ku[2])
    c.fill_rect(9, 44, 37, 44, asph[1])

    c.save("jp-j14-vending-hot-food")


# ==============================================================================
# 5. jp-j14-vending-frozen-r (3x3 = 48x48, Class A)
#    Modern matte-black and red Japanese 24-hour gourmet frozen ramen and gyoza
#    vending machine with large appetizing dish panels.
# ==============================================================================
def gen_vending_frozen_r() -> None:
    c = Canvas(48, 48)
    ku, st, wh, cw = P["kuro"], P["steel"], P["white"], P["coolwhite"]
    rd, mp, ak = P["red"], P["maple"], P["aka"]
    yw, og, cr, gr, fo = P["yellow"], P["orange"], P["cream"], P["green"], P["foliage"]
    gl, tl, ch = P["glass"], P["teal"], P["cha"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 45, 46, asph[1])
    c.ground_shadow(44, 7, 45, 45, asph[1])

    # Modern Dohiemon wide cabinet silhouette (x=3..43, y=2..44)
    c.fill_rect(3, 2, 43, 44, ku[0])

    # --- Class A 3/4 Matte-Black Steel Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(4, 3, 42, 8, ku[2])
    c.hline(4, 42, 3, ku[1])
    c.vline(4, 3, 8, ku[3])
    c.vline(42, 3, 8, ku[1])
    # Low-profile top freezer compressor shroud & crimson front wrap stripe
    c.fill_rect(10, 4, 26, 6, ku[3])
    c.hline(11, 25, 4, ku[4])
    c.hline(4, 42, 8, rd[3])      # crimson top-wrap lip
    c.hline(4, 42, 9, rd[4])      # crisp front 3/4 roof edge highlight
    c.hline(4, 14, 9, rd[5])
    c.hline(4, 42, 10, ku[0])     # crisp eave shadow

    # Matte-charcoal front chassis with bold crimson framing (y=11..43)
    c.fill_rect(4, 11, 42, 42, ku[1])
    c.vline(4, 11, 42, ku[3])
    c.vline(42, 11, 42, ku[0])

    # --- Vibrant Crimson & Gold "24H RAMEN & GYOZA" Header Banner (x=5..41, y=11..16) ---
    c.fill_rect(5, 11, 41, 16, rd[3])
    c.hline(5, 41, 11, rd[4])
    # Bold gold badge on left (x=6..18, y=11..16) spelling crisp 3x4 pixel "24H"
    c.fill_rect(6, 12, 18, 15, yw[4])
    c.hline(6, 18, 12, yw[5])
    # '2' (x=7..9, y=12..15)
    c.hline(7, 9, 12, ku[0])
    c.set(9, 13, ku[0])
    c.hline(7, 8, 14, ku[0])
    c.hline(7, 9, 15, ku[0])
    # '4' (x=11..13, y=12..15)
    c.vline(11, 12, 14, ku[0])
    c.hline(11, 13, 14, ku[0])
    c.vline(13, 12, 15, ku[0])
    # 'H' (x=15..17, y=12..15)
    c.vline(15, 12, 15, rd[2])
    c.vline(17, 12, 15, rd[2])
    c.set(16, 13, rd[2])
    # Bold white Japanese kanji signboard strokes ("ラーメン・餃子") on right (x=21..39)
    for gx in (21, 24, 27, 30, 34, 37):
        c.hline(gx, gx + 1, 12, wh[6])
        c.set(gx, 14, wh[5])
        c.set(gx + 1, 15, wh[6])
    c.set(32, 13, yw[5])

    # --- 4 Large Appetizing Gourmet Dish Photo Panels (2x2 grid, x=6..28, y=17..33) ---
    c.stroke_rect(6, 17, 28, 33, rd[3])
    c.fill_rect(7, 18, 27, 32, ku[2])
    c.vline(17, 18, 32, ku[0])
    c.hline(7, 27, 25, ku[0])

    # Panel 1 (Top-Left x=7..16, y=18..24): Rich Tonkotsu Chashu Ramen!
    c.fill_rect(7, 18, 16, 24, wh[6])
    c.fill_rect(8, 19, 15, 23, ku[0])    # black ramen donburi bowl
    c.fill_rect(9, 20, 14, 22, cr[5])    # creamy golden tonkotsu soup
    c.fill_rect(9, 20, 11, 21, ak[5])    # tender chashu pork round
    c.set(13, 20, wh[6])                 # ajitama egg white
    c.set(13, 21, og[4])                 # golden soft yolk
    c.set(12, 22, gr[4])                 # green scallion
    c.set(14, 19, fo[0])                 # crispy nori sheet peeking up
    c.set(7, 18, rd[3])                  # red #1 corner tag

    # Panel 2 (Top-Right x=18..27, y=18..24): Crispy Pan-Seared Yaki-Gyoza!
    c.fill_rect(18, 18, 27, 24, wh[6])
    c.fill_rect(19, 19, 26, 23, rd[2])   # crimson plate background
    # Row of golden-brown seared gyoza dumplings
    for dx in (19, 21, 23, 25):
        c.vline(dx, 20, 22, og[4])
        c.set(dx, 20, yw[5])
    c.set(18, 18, rd[3])

    # Panel 3 (Bottom-Left x=7..16, y=26..32): Fiery Red Tantanmen / Spicy Miso Ramen!
    c.fill_rect(7, 26, 16, 32, wh[6])
    c.fill_rect(8, 27, 15, 31, ku[0])
    c.fill_rect(9, 28, 14, 30, rd[4])    # rich chili-red soup
    c.set(11, 29, ch[3])                 # spiced minced pork mound
    c.set(12, 29, gr[4])                 # bok choy leaf
    c.set(13, 28, yw[5])                 # corn/butter pat
    c.set(7, 26, rd[3])

    # Panel 4 (Bottom-Right x=18..27, y=26..32): Gourmet Char-Siu & Karaage Pack!
    c.fill_rect(18, 26, 27, 32, yw[4])
    c.fill_rect(19, 27, 26, 31, ku[1])
    c.fill_rect(20, 28, 24, 30, og[4])
    c.set(21, 28, og[5])
    c.set(25, 30, yw[5])                 # lemon wedge
    c.set(18, 26, rd[3])

    # --- Right Sleek LCD Touchscreen & Cashless Kiosk Column (x=30..40, y=17..33) ---
    c.fill_rect(30, 17, 40, 33, ku[2])
    c.stroke_rect(30, 17, 40, 33, ku[3])
    # Bright vertical interactive LCD touch display (x=31..39, y=18..25)
    c.fill_rect(31, 18, 39, 25, wh[6])
    c.hline(31, 39, 18, rd[3])           # UI header bar
    c.fill_rect(32, 20, 34, 21, og[4])   # mini dish button A
    c.fill_rect(36, 20, 38, 21, rd[4])   # mini dish button B
    c.fill_rect(32, 23, 38, 24, gr[4])   # green "ORDER" touch button
    # QR / IC contactless reader + glowing bill slot (y=27..32)
    c.fill_rect(31, 27, 34, 29, ku[0])
    c.set(32, 28, tl[5])                 # glowing cyan IC wave dot
    c.set(37, 27, st[5])                 # coin slot
    c.hline(31, 36, 31, ku[0])           # 1000-yen bill acceptor
    c.hline(32, 35, 30, gr[5])           # green ready LED

    # --- Extra-Wide Crimson-Framed Frozen Box Pickup Hatch (x=6..40, y=35..41) ---
    c.stroke_rect(6, 35, 40, 40, rd[3])
    c.fill_rect(7, 36, 39, 39, ku[2])
    c.hline(7, 39, 36, st[4])            # brushed steel top hinge trim
    c.fill_rect(17, 37, 29, 38, ku[0])   # wide central recessed hand grip
    c.hline(18, 28, 37, rd[4])

    # Matte black base apron with red pinstripe & corner feet (y=42..44)
    c.hline(5, 41, 42, rd[2])
    c.hline(4, 42, 43, ku[0])
    c.fill_rect(5, 44, 8, 44, ku[2])
    c.fill_rect(38, 44, 41, 44, ku[2])
    c.fill_rect(9, 44, 37, 44, asph[1])

    c.save("jp-j14-vending-frozen-r")


# ==============================================================================
# 6. jp-j14-vending-beer-sk (2x3 = 32x48, Class A)
#    Weathered cream-and-gold vintage Japanese neighborhood liquor-shop beer
#    and one-cup sake vending machine with age-check card slot.
# ==============================================================================
def gen_vending_beer_sk() -> None:
    c = Canvas(32, 48)
    cr, wh, cw, st, ku = P["cream"], P["white"], P["coolwhite"], P["steel"], P["kuro"]
    yw, og, rd, bl, nv = P["yellow"], P["orange"], P["red"], P["blue"], P["navy"]
    gl, gr, ch, sn = P["glass"], P["green"], P["cha"], P["stone"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 29, 46, asph[1])
    c.ground_shadow(28, 7, 29, 45, asph[1])

    # Outer vintage cabinet silhouette (x=3..27, y=2..44)
    c.fill_rect(3, 2, 27, 44, sn[0])

    # --- Class A 3/4 Weathered Ivory-Cream & Gold Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(4, 3, 26, 8, cr[3])
    c.hline(4, 26, 3, cr[2])
    c.vline(4, 3, 8, cr[4])
    c.vline(26, 3, 8, cr[1])
    # Subtle outdoor weathering/rust patina along roof seam
    c.hline(6, 24, 5, cr[2])
    c.set(8, 4, ch[3])
    c.set(22, 6, ch[3])
    c.hline(4, 26, 9, cr[6])      # warm ivory front roof edge
    c.hline(4, 26, 10, cr[1])     # eave shadow

    # Vintage neighborhood liquor-shop ivory-cream & gold body (y=11..43)
    c.fill_rect(4, 11, 26, 41, cr[4])
    c.vline(4, 11, 41, cr[5])
    c.vline(26, 11, 41, cr[2])
    # Subtle weathered patina near bottom corners
    c.set(5, 40, cr[2])
    c.set(25, 39, ch[3])
    c.set(25, 40, cr[1])

    # Classic Gold & Red "酒 / BEER & SAKE 20+" Top Fascia (x=5..25, y=11..13)
    c.fill_rect(5, 11, 25, 13, yw[3])
    c.hline(5, 25, 11, yw[4])
    # Red "酒" / "20+" adult badge on left (x=6..9)
    c.fill_rect(6, 11, 9, 13, rd[3])
    c.set(7, 12, wh[6])
    c.set(8, 12, wh[5])
    # Classic navy/white liquor-shop kanji marks across gold header
    for lx in (12, 15, 18, 22):
        c.set(lx, 12, nv[1])
        c.set(lx + 1, 12, wh[6])

    # --- Illuminated Beer & One-Cup Sake Showcase (x=5..25, y=14..28) ---
    c.stroke_rect(5, 14, 25, 28, cr[1])
    c.fill_rect(6, 15, 24, 27, cr[6])

    # Row 1 (y=15..19): Golden Lager Cans, Silver Dry Beer & Dark Stout
    beer_cans = [
        (7, yw[4], wh[6], yw[5]),   # Golden Draft Beer can
        (11, yw[4], wh[6], rd[3]),  # Malt Lager gold/red can
        (15, st[5], rd[3], wh[6]),  # Silver Super-Dry can
        (19, nv[2], yw[4], st[6]),  # Dark Premium Navy Beer
        (22, yw[3], wh[6], yw[5]),  # Tall 500ml Golden Can
    ]
    for dx, body_c, mark_c, top_c in beer_cans:
        c.hline(dx, dx + 1, 15, top_c)
        c.fill_rect(dx, 16, dx + 1, 19, body_c)
        c.set(dx, 17, mark_c)
    # Amber-gold selection button bar 1 (y=20)
    c.hline(6, 24, 20, yw[3])
    for bx in (7, 11, 15, 19, 22):
        c.set(bx, 20, wh[6])

    # Row 2 (y=21..26): Iconic Japanese One-Cup Sake Glass Jars & Mini Sake Bottle!
    c.hline(6, 24, 21, cw[3])
    # 3 squat clear/blue-tinted Ozeki-style One-Cup Sake jars (x=7..17)
    for sx, lbl_acc in ((7, nv[3]), (11, rd[3]), (15, gr[3])):
        c.hline(sx, sx + 2, 22, st[6])       # pull-ring aluminum cap
        c.fill_rect(sx, 23, sx + 2, 25, gl[5])
        c.vline(sx + 1, 23, 25, wh[6])       # vertical traditional paper sake label
        c.set(sx + 1, 24, lbl_acc)
    # 2 mini brown glass sake / shochu bottles on right (x=19..23)
    for bx, lbl_c in ((19, cr[5]), (22, yw[4])):
        c.set(bx, 22, yw[4])
        c.fill_rect(bx, 23, bx + 1, 25, ch[2])
        c.set(bx, 24, lbl_c)
    # Button bar 2 (y=26..27)
    c.hline(6, 24, 26, yw[3])
    c.hline(6, 24, 27, cr[2])
    for bx in (8, 12, 16, 19, 22):
        c.set(bx, 26, yw[5])

    # --- Middle Zone (y=29..35): Legal 20+ Warning Plate + Age-Check Card Reader! ---
    # Left gold-trimmed adult warning notice plate & golden barley stripe (x=5..15)
    c.fill_rect(6, 29, 14, 33, wh[5])
    c.stroke_rect(6, 29, 14, 33, yw[3])
    c.hline(7, 13, 30, rd[3])     # red "20歳未満飲酒禁止" warning header bar
    c.hline(7, 12, 32, ku[2])
    c.hline(5, 15, 34, yw[4])     # vintage gold pinstripe

    # Right Payment & Prominent Blue Age-Check Driver's License / Card Slot (x=16..25, y=29..35)
    c.fill_rect(16, 29, 25, 35, st[4])
    c.stroke_rect(16, 29, 25, 35, st[2])
    # Dedicated Blue Age-Verification Card Reader box at top of payment column (x=17..24, y=29..32)
    c.fill_rect(17, 29, 24, 32, bl[3])
    c.hline(18, 22, 31, wh[6])    # illuminated horizontal license/card insert slot!
    c.set(23, 30, gr[5])          # green age-check active LED
    # Coin slot, red LED digits & bill acceptor below (y=33..34)
    c.fill_rect(17, 33, 19, 34, ku[0])
    c.set(18, 33, rd[4])
    c.hline(21, 23, 34, ku[0])
    c.set(24, 33, yw[4])

    # --- Lower Heavy Brushed-Steel Can/Jar Clunk Flap (x=6..21, y=36..40) ---
    c.stroke_rect(6, 36, 21, 40, cr[1])
    c.fill_rect(7, 37, 20, 39, st[3])
    c.hline(7, 20, 37, st[5])
    c.hline(11, 16, 38, ku[2])

    # Vintage dark-brown/gold base kickplate & feet (y=41..44)
    c.hline(4, 26, 41, yw[2])
    c.fill_rect(4, 42, 26, 43, ch[1])
    c.fill_rect(4, 44, 6, 44, ku[2])
    c.fill_rect(24, 44, 26, 44, ku[2])
    c.fill_rect(7, 44, 23, 44, asph[1])

    c.save("jp-j14-vending-beer-sk")


# ==============================================================================
# 7. jp-j14-vending-coffee-c (2x3 = 32x48, Class A)
#    Warm brown-and-cream Japanese freshly-ground cup-coffee and hot corn-soup
#    vending machine with glowing dispensing hatch.
# ==============================================================================
def gen_vending_coffee_c() -> None:
    c = Canvas(32, 48)
    wd, dw, ch, cd = P["wood"], P["darkwood"], P["cha"], P["cedar"]
    cr, wh, st, ku = P["cream"], P["white"], P["steel"], P["kuro"]
    yw, og, rd, gr = P["yellow"], P["orange"], P["red"], P["green"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 29, 46, asph[1])
    c.ground_shadow(28, 7, 29, 45, asph[1])

    # Outer espresso-brown cabinet silhouette (x=3..27, y=2..44)
    c.fill_rect(3, 2, 27, 44, dw[0])

    # --- Class A 3/4 Roasted-Mocha Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(4, 3, 26, 8, wd[3])
    c.hline(4, 26, 3, wd[2])
    c.vline(4, 3, 8, ch[4])
    c.vline(26, 3, 8, dw[2])
    # Top coffee-aroma vent grille & cream trim band
    c.fill_rect(9, 4, 21, 6, dw[2])
    c.hline(10, 20, 5, ch[4])
    c.hline(4, 26, 9, cd[6])      # warm cream-tan front roof edge
    c.hline(4, 26, 10, dw[1])     # deep espresso overhang shadow

    # Warm brown-and-cream cabinet front (y=11..43)
    c.fill_rect(4, 11, 26, 41, wd[2])
    c.vline(4, 11, 41, ch[4])
    c.vline(26, 11, 41, dw[1])

    # --- Top Café Marquee (left) & Visible Roasted Bean Hopper Window (right, y=12..18) ---
    # Warm glowing cream café sign with steaming white coffee cup icon (x=5..17, y=12..18)
    c.fill_rect(5, 12, 17, 18, cr[6])
    c.stroke_rect(5, 12, 17, 18, ch[3])
    # Steaming white cup on brown saucer (x=7..10, y=14..17)
    c.set(8, 13, og[4])           # warm aroma wisp
    c.fill_rect(7, 15, 9, 16, wh[6])
    c.set(10, 15, wh[5])          # cup handle
    c.hline(6, 10, 17, ch[3])     # saucer
    # Brown "挽きたて" café script strokes (x=12..15)
    c.hline(12, 15, 14, wd[2])
    c.hline(12, 15, 16, ch[4])

    # Clear Roasted Coffee Bean Mill Window on top-right (x=19..25, y=12..18)
    c.stroke_rect(19, 12, 25, 18, cd[5])
    c.fill_rect(20, 13, 24, 17, cr[5])
    # Mound of dark roasted whole coffee beans visible inside hopper!
    c.fill_rect(20, 15, 24, 17, dw[2])
    c.hline(21, 23, 14, wd[3])
    c.set(21, 16, ch[4])
    c.set(23, 15, ch[4])
    c.set(20, 13, wh[6])          # glass glint

    # --- Center Menu Board (Coffee + Corn Potage) & Customization Controls (y=20..28) ---
    # Cream menu panel on left (x=5..17, y=20..28)
    c.fill_rect(5, 20, 17, 28, cr[5])
    # Row of 3 coffee variety buttons (Black, Latte, Cocoa: y=21..23)
    for bx, bc in ((6, dw[2]), (10, ch[4]), (14, wd[3])):
        c.fill_rect(bx, 21, bx + 2, 23, bc)
        c.set(bx + 1, 22, wh[6])
    # Cheerful Golden-Yellow "HOT CORN POTAGE SOUP" promotional strip (x=6..16, y=25..27)
    c.fill_rect(6, 25, 16, 27, yw[4])
    c.hline(6, 16, 25, yw[5])
    c.fill_rect(7, 25, 8, 27, rd[3])     # red "HOT" tag
    c.set(11, 26, og[4])                 # sweet corn kernel dots
    c.set(13, 26, og[4])
    c.set(15, 26, wh[6])

    # Right Sugar/Milk LED Customizer & Coin/Bill Module (x=19..25, y=20..28)
    c.fill_rect(19, 20, 25, 28, st[4])
    c.stroke_rect(19, 20, 25, 28, dw[2])
    # Brewing / Sugar level LED indicator bars
    c.hline(20, 22, 21, og[5])
    c.hline(20, 22, 22, gr[5])
    c.set(24, 21, ku[0])          # coin slot
    # Digital price + bill slot
    c.fill_rect(20, 24, 23, 25, ku[0])
    c.set(21, 24, rd[4])
    c.hline(20, 23, 27, ku[0])

    # --- Iconic Warm Glowing Cup Dispensing Hatch (x=7..19, y=30..40) ---
    c.stroke_rect(7, 30, 19, 40, dw[1])
    # Illuminated golden-amber acrylic chamber interior!
    c.fill_rect(8, 31, 18, 39, yw[5])
    c.hline(8, 18, 31, wh[6])            # top chamber light bar
    c.vline(8, 32, 38, og[4])
    c.vline(18, 32, 38, og[4])
    c.hline(8, 18, 39, dw[2])            # dark drip-tray grate
    # Freshly brewed white paper coffee cup with brown sleeve sitting inside!
    c.hline(11, 15, 34, wh[6])           # cup rim
    c.fill_rect(12, 35, 14, 38, wh[6])   # paper cup body
    c.hline(12, 14, 36, ch[4])           # Kraft cup sleeve

    # Right lower panel cup-lid/stirrer graphic & dark espresso base (y=30..44)
    c.fill_rect(21, 31, 24, 38, cr[4])
    c.stroke_rect(21, 31, 24, 38, dw[2])
    c.hline(22, 23, 33, rd[3])
    c.fill_rect(4, 42, 26, 43, dw[1])
    c.fill_rect(4, 44, 6, 44, ku[2])
    c.fill_rect(24, 44, 26, 44, ku[2])
    c.fill_rect(7, 44, 23, 44, asph[1])

    c.save("jp-j14-vending-coffee-c")


# ==============================================================================
# 8. jp-j14-vending-battery (2x3 = 32x48, Class A)
#    Quirky compact green Japanese sightseeing and station utility vending
#    machine stocked with folded umbrellas, snacks and local souvenirs.
# ==============================================================================
def gen_vending_battery() -> None:
    c = Canvas(32, 48)
    gr, md, fo = P["green"], P["midori"], P["foliage"]
    cr, wh, cw, st, ku = P["cream"], P["white"], P["coolwhite"], P["steel"], P["kuro"]
    yw, og, rd, bl, nv, pk, tl = (
        P["yellow"],
        P["orange"],
        P["red"],
        P["blue"],
        P["navy"],
        P["pink"],
        P["teal"],
    )
    cd = P["cedar"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 29, 46, asph[1])
    c.ground_shadow(28, 7, 29, 45, asph[1])

    # Outer emerald-green station utility cabinet silhouette (x=3..27, y=2..44)
    c.fill_rect(3, 2, 27, 44, fo[0])

    # --- Class A 3/4 Sightseeing Green Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(4, 3, 26, 8, gr[2])
    c.hline(4, 26, 3, gr[1])
    c.vline(4, 3, 8, gr[3])
    c.vline(26, 3, 8, md[2])
    # Yellow-cream sightseeing stripe & weather seam on top roof
    c.fill_rect(6, 5, 24, 6, md[4])
    c.hline(6, 24, 7, yw[4])
    c.hline(4, 26, 9, gr[5])      # bright mint-green front roof edge
    c.hline(4, 26, 10, gr[0])     # crisp overhang shadow

    # Forest/emerald green body with cheerful yellow-cream sightseeing header (y=11..43)
    c.fill_rect(4, 11, 26, 41, gr[3])
    c.vline(4, 11, 41, gr[4])
    c.vline(26, 11, 41, gr[1])

    # Sightseeing & Utility Header Badge (x=5..25, y=11..13)
    c.fill_rect(5, 11, 25, 13, cr[6])
    c.hline(5, 25, 11, yw[4])
    # Tiny umbrella + lightning battery + Mt. Fuji green icon marks!
    c.set(7, 12, bl[4])           # umbrella icon dot
    c.set(10, 12, og[4])          # battery spark dot
    c.hline(14, 16, 12, gr[3])    # green mountain emblem
    c.set(15, 11, wh[6])
    for tx in (19, 21, 23):
        c.set(tx, 12, gr[1])

    # --- Large Clear Glass Multi-Shelf Utility Showcase (Left: x=5..19, y=14..33) ---
    c.stroke_rect(5, 14, 19, 33, gr[1])
    c.fill_rect(6, 15, 18, 32, cw[5])
    c.hline(6, 18, 15, wh[6])

    # Shelf 1 (y=16..20): Folded Travel Umbrellas with Curved Handles!
    umbrellas = [
        (7, nv[3], cd[5]),        # Navy commuter folding umbrella
        (10, rd[3], wh[6]),       # Red check folding umbrella
        (13, tl[4], wh[6]),       # Clear/aqua vinyl umbrella
        (16, yw[4], cd[4]),       # Bright yellow safety umbrella
    ]
    for ux, cloth_c, hnd_c in umbrellas:
        c.set(ux, 16, hnd_c)                 # tiny J-handle tip
        c.fill_rect(ux, 17, ux + 1, 20, cloth_c)
        c.set(ux, 18, wh[6])                 # strap band
    c.hline(6, 18, 21, st[3])                # metal spiral tray 1

    # Shelf 2 (y=22..26): AA Batteries, Disposable Camera & USB Phone Chargers!
    # Black & gold AA battery pack (x=7..9)
    c.fill_rect(7, 22, 9, 25, ku[1])
    c.hline(7, 9, 23, yw[4])
    # Green Fujifilm-style quick-snap camera box (x=11..13)
    c.fill_rect(11, 22, 13, 25, gr[4])
    c.set(12, 23, rd[4])
    c.set(12, 24, wh[6])
    # White & blue smartphone USB charger / powerbank pack (x=15..17)
    c.fill_rect(15, 22, 17, 25, wh[6])
    c.hline(15, 17, 24, bl[4])
    c.hline(6, 18, 26, st[3])                # metal spiral tray 2

    # Shelf 3 (y=27..32): Local Sightseeing Souvenirs (Omiyage Manju, Charm, Matcha Snack)!
    # Wrapped pink-sakura omiyage manju gift box (x=7..10)
    c.fill_rect(7, 28, 10, 31, cr[5])
    c.hline(7, 10, 29, pk[4])
    c.set(8, 30, rd[3])
    # Red & gold local shrine souvenir charm / keychain box (x=12..14)
    c.fill_rect(12, 28, 14, 31, rd[3])
    c.set(13, 29, yw[5])
    # Green regional matcha biscuit box (x=16..18)
    c.fill_rect(16, 28, 18, 31, fo[5])
    c.set(17, 29, yw[5])
    c.hline(6, 18, 32, st[4])

    # --- Right Numeric Keypad & Kiosk Payment Strip (x=20..25, y=14..33) ---
    c.fill_rect(20, 14, 25, 33, cr[5])
    c.stroke_rect(20, 14, 25, 33, gr[1])
    # Green digital item-number screen
    c.fill_rect(21, 15, 24, 17, ku[0])
    c.hline(22, 23, 16, gr[5])
    # 3x3 silver numeric selection keypad dots (y=19..23)
    for ky in (19, 21, 23):
        c.set(21, ky, st[3])
        c.set(23, ky, st[3])
    # Coin slot, green bill acceptor & return cup (y=25..31)
    c.set(24, 25, ku[0])
    c.hline(21, 23, 27, ku[0])
    c.hline(21, 23, 26, yw[4])
    c.fill_rect(21, 29, 23, 31, st[2])

    # --- Wide Bottom Deep Merchandise Delivery Bin (x=5..24, y=35..40) ---
    c.stroke_rect(5, 35, 24, 40, gr[1])
    c.fill_rect(6, 36, 23, 39, st[2])
    c.hline(6, 23, 36, st[5])     # wide stainless push-flap top rail
    c.hline(11, 18, 38, ku[1])

    # Dark forest-green base kickplate & feet (y=42..44)
    c.fill_rect(4, 42, 26, 43, gr[1])
    c.fill_rect(4, 44, 6, 44, ku[2])
    c.fill_rect(24, 44, 26, 44, ku[2])
    c.fill_rect(7, 44, 23, 44, asph[1])

    c.save("jp-j14-vending-battery")


# ==============================================================================
# 9. jp-j14-vending-pair-bn (4x3 = 64x48, Class A)
#    Pair of mismatched white and red Japanese alley vending machines standing
#    side-by-side beside a slotted empty-can recycling bin.
# ==============================================================================
def gen_vending_pair_bn() -> None:
    c = Canvas(64, 48)
    cw, wh, st, ku = P["coolwhite"], P["white"], P["steel"], P["kuro"]
    rd, mp, bl, nv, gl, tl = P["red"], P["maple"], P["blue"], P["navy"], P["glass"], P["teal"]
    yw, og, gr, fo, ch = P["yellow"], P["orange"], P["green"], P["foliage"], P["cha"]
    asph = P["asphalt"]

    # Unified bottom-right alley contact shadow
    c.ground_shadow(4, 45, 62, 46, asph[1])
    c.ground_shadow(61, 23, 62, 45, asph[1])
    c.ground_shadow(47, 7, 48, 22, asph[1])

    # ==========================================================================
    # UNIT A (Left, x=2..23, y=4..44): Compact White-and-Blue Alley Machine
    # (Slightly shorter 41px height creates authentic mismatched alley skyline!)
    # ==========================================================================
    c.fill_rect(2, 4, 23, 44, nv[0])

    # Class A 3/4 Flat Roof Slab (y=5..10: 6px top + y=11 front edge + y=12 eave)
    c.fill_rect(3, 5, 22, 10, cw[4])
    c.hline(3, 22, 5, cw[3])
    c.vline(3, 5, 10, cw[5])
    c.vline(22, 5, 10, cw[2])
    c.stroke_rect(5, 7, 20, 9, cw[3])
    c.hline(3, 22, 11, wh[6])     # crisp front top edge
    c.hline(3, 22, 12, bl[3])     # blue eave shadow

    # White body with diagonal sky-blue & green lower stripes (y=13..43)
    c.fill_rect(3, 13, 22, 41, cw[5])
    c.vline(3, 13, 41, wh[6])
    c.vline(22, 13, 41, cw[3])
    c.fill_rect(3, 36, 22, 41, bl[4])
    c.hline(3, 14, 35, tl[4])

    # Illuminated drink window (x=4..21, y=14..28)
    c.stroke_rect(4, 14, 21, 28, bl[2])
    c.fill_rect(5, 15, 20, 27, gl[6])
    c.hline(5, 20, 15, wh[6])

    # Row 1 drinks (y=16..19): Green teas & waters
    for idx, dx in enumerate((6, 10, 14, 18)):
        dc = gr[3] if idx < 2 else gl[5]
        c.fill_rect(dx, 16, dx + 1, 19, dc)
        c.set(dx, 16, og[4] if idx == 0 else bl[5])
        c.set(dx, 18, wh[6])
    c.hline(5, 20, 20, bl[4])
    for dx in (6, 10, 14, 18):
        c.set(dx, 20, wh[6])

    # Row 2 drinks (y=22..25): Sports blue, barley tea, citrus
    row2_c = [bl[4], ch[4], yw[4], fo[4]]
    for idx, dx in enumerate((6, 10, 14, 18)):
        c.fill_rect(dx, 22, dx + 1, 25, row2_c[idx])
        c.set(dx, 23, wh[6])
    c.hline(5, 20, 26, bl[4])
    c.hline(5, 20, 27, cw[3])

    # White machine control module (x=15..21, y=29..34) & left blue logo badge
    c.fill_rect(5, 30, 11, 32, bl[4])
    c.hline(6, 10, 31, wh[6])
    c.fill_rect(15, 29, 21, 34, st[3])
    c.fill_rect(16, 30, 18, 31, ku[0])
    c.set(17, 30, tl[5])
    c.hline(16, 19, 33, ku[0])

    # White machine pickup hatch (x=5..17, y=37..40) & base
    c.stroke_rect(5, 37, 17, 40, nv[1])
    c.fill_rect(6, 38, 16, 39, ku[2])
    c.hline(6, 16, 38, cw[5])
    c.fill_rect(3, 42, 22, 43, nv[1])
    c.fill_rect(3, 44, 5, 44, ku[2])
    c.fill_rect(20, 44, 22, 44, ku[2])
    c.fill_rect(6, 44, 19, 44, asph[1])

    # ==========================================================================
    # UNIT B (Center, x=24..46, y=2..44): Taller Glossy Crimson Alley Machine
    # ==========================================================================
    c.fill_rect(24, 2, 46, 44, mp[0])

    # Class A 3/4 Crimson Roof Slab (y=3..8: 6px top + y=9 front edge + y=10 eave)
    c.fill_rect(25, 3, 45, 8, rd[3])
    c.hline(25, 45, 3, rd[2])
    c.vline(25, 3, 8, rd[4])
    c.vline(45, 3, 8, mp[2])
    c.hline(27, 43, 5, mp[2])
    c.hline(27, 43, 6, rd[4])
    c.hline(25, 45, 9, rd[5])     # crisp front top edge
    c.hline(26, 31, 9, wh[5])
    c.hline(25, 45, 10, mp[1])    # eave shadow

    # Glossy crimson chassis (y=11..43)
    c.fill_rect(25, 11, 45, 41, rd[3])
    c.vline(25, 11, 41, rd[4])
    c.vline(45, 11, 41, mp[2])

    # Illuminated showcase window (x=26..44, y=12..28)
    c.stroke_rect(26, 12, 44, 28, ku[1])
    c.fill_rect(27, 13, 43, 27, cw[5])
    c.hline(27, 43, 13, wh[6])

    # Row 1 cold cans (y=15..18) + blue COLD bar (y=19..20)
    red_r1 = [rd[3], bl[4], gr[4], yw[4]]
    for idx, dx in enumerate((28, 32, 36, 40)):
        c.fill_rect(dx, 15, dx + 1, 18, red_r1[idx])
        c.hline(dx, dx + 1, 14, st[6])
        c.set(dx, 16, wh[6])
    c.hline(27, 43, 19, bl[4])
    c.hline(27, 43, 20, bl[2])
    for dx in (28, 32, 36, 40):
        c.set(dx, 19, wh[6])

    # Row 2 hot winter coffees & soups (y=22..25) + red HOT bar (y=26..27)
    red_r2 = [ku[1], ch[4], yw[4], mp[3]]
    for idx, dx in enumerate((28, 32, 36, 40)):
        c.fill_rect(dx, 22, dx + 1, 25, red_r2[idx])
        c.set(dx, 23, yw[5] if idx == 0 else wh[6])
    c.hline(27, 43, 26, rd[4])
    c.hline(27, 43, 27, mp[2])
    for dx in (28, 32, 36, 40):
        c.set(dx, 26, yw[5])

    # White wave ribbon + metallic coin panel (y=29..35)
    c.hline(26, 31, 31, wh[6])
    c.hline(29, 35, 32, wh[6])
    c.fill_rect(37, 29, 44, 35, st[4])
    c.stroke_rect(37, 29, 44, 35, st[2])
    c.fill_rect(38, 30, 40, 31, ku[0])
    c.set(39, 30, rd[4])
    c.set(42, 30, ku[0])
    c.hline(38, 41, 33, ku[0])

    # Lower dark drink pickup flap (x=27..40, y=36..40) & base
    c.stroke_rect(27, 36, 40, 40, mp[1])
    c.fill_rect(28, 37, 39, 39, ku[1])
    c.hline(28, 39, 37, st[5])
    c.fill_rect(25, 42, 45, 43, ku[1])
    c.fill_rect(25, 44, 27, 44, ku[2])
    c.fill_rect(43, 44, 45, 44, ku[2])
    c.fill_rect(28, 44, 42, 44, asph[1])

    # ==========================================================================
    # UNIT C (Right, x=48..60, y=19..44): Companion Slotted Can Recycling Bin
    # ==========================================================================
    # Rounded hood top outline (x=49..59 at y=19, widening to x=48..60 at y=21..44)
    c.hline(50, 58, 19, nv[0])
    c.hline(49, 59, 20, nv[0])
    c.fill_rect(48, 21, 60, 44, nv[0])

    # 3/4 Sloped Molded Plastic Hood Top (y=20..26: 7px hood top with twin circular holes!)
    c.hline(50, 58, 20, wh[6])
    c.fill_rect(49, 21, 59, 26, cw[5])
    c.vline(59, 21, 26, cw[3])
    # Twin rounded blue-ringed circular bottle/can apertures separated by clean center bridge
    for hx in (50, 55):
        c.hline(hx + 1, hx + 2, 22, bl[4])
        c.hline(hx, hx + 3, 23, bl[4])
        c.hline(hx, hx + 3, 24, bl[4])
        c.hline(hx + 1, hx + 2, 25, bl[5])
        c.fill_rect(hx + 1, 23, hx + 2, 24, ku[0])
    c.hline(49, 59, 26, wh[6])            # crisp front hood lip
    c.hline(49, 59, 27, cw[2])            # lid clamp seam

    # Lower white/grey molded bin tub + sky-blue recycling graphic band (y=28..43)
    c.fill_rect(49, 28, 59, 42, cw[4])
    c.vline(49, 28, 42, cw[5])
    c.vline(59, 28, 42, cw[2])
    # Blue recycling band (y=30..35) with twin white can/bottle icons
    c.fill_rect(49, 30, 59, 35, bl[3])
    c.hline(49, 59, 30, bl[4])
    c.vline(52, 32, 34, wh[6])
    c.vline(56, 31, 34, wh[6])
    c.hline(49, 59, 43, st[2])

    c.save("jp-j14-vending-pair-bn")


# ==============================================================================
# 10. jp-j14-vending-can-bin (2x2 = 32x32, Class B)
#     Classic rounded white-and-blue Japanese vending-machine companion
#     recycling bin with twin circular bottle and can openings.
# ==============================================================================
def gen_vending_can_bin() -> None:
    c = Canvas(32, 32)
    cw, wh, st, ku = P["coolwhite"], P["white"], P["steel"], P["kuro"]
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    asph = P["asphalt"]

    # Bottom-right opaque contact shadow
    c.ground_shadow(6, 29, 28, 30, asph[1])
    c.ground_shadow(27, 10, 28, 29, asph[1])

    # Rounded dome-hood top contour + strictly vertical lower sidewalls (x=4..26, y=3..28)
    c.hline(7, 23, 3, nv[0])
    c.hline(5, 25, 4, nv[0])
    c.fill_rect(4, 5, 26, 28, nv[0])

    # --- Class B 3/4 Molded Hood Top Plane (y=4..11: 8px deep rounded 3/4 hood + y=12 front lip) ---
    c.hline(7, 23, 4, wh[6])
    c.fill_rect(5, 5, 25, 11, cw[5])
    c.vline(5, 5, 11, wh[6])
    c.vline(25, 5, 11, cw[3])
    c.hline(6, 24, 5, wh[6])

    # Twin Rounded Circular Openings on the 3/4 Hood Face (foreshortened circular ports!)
    # Left Circular Opening (PET Bottles: center ~10.5, 8.5)
    c.hline(9, 12, 6, bl[4])
    c.fill_rect(8, 7, 13, 10, bl[4])
    c.hline(9, 12, 11, bl[5])
    # Rounded dark circular throat (4x3 oval minus corners -> crisp round port)
    c.hline(10, 11, 7, ku[0])
    c.hline(9, 12, 8, ku[0])
    c.hline(9, 12, 9, ku[0])
    c.hline(10, 11, 10, nv[1])
    c.set(9, 7, bl[3])
    c.set(12, 7, bl[3])

    # Right Circular Opening (Cans: center ~19.5, 8.5)
    c.hline(18, 21, 6, tl[4])
    c.fill_rect(17, 7, 22, 10, tl[4])
    c.hline(18, 21, 11, tl[5])
    c.hline(19, 20, 7, ku[0])
    c.hline(18, 21, 8, ku[0])
    c.hline(18, 21, 9, ku[0])
    c.hline(19, 20, 10, nv[1])
    c.set(18, 7, tl[3])
    c.set(21, 7, tl[3])

    # Crisp front hood lip bevel (y=12) + removable hood seam & side latch clips (y=13)
    c.hline(5, 25, 12, wh[6])
    c.hline(5, 25, 13, cw[2])
    c.set(5, 13, st[2])                   # left side plastic latch clip
    c.set(25, 13, st[2])                  # right side plastic latch clip

    # --- Front Molded White & Sky-Blue Recycling Tub Body (y=14..27) ---
    c.fill_rect(5, 14, 25, 26, cw[4])
    c.vline(5, 14, 26, cw[5])
    c.vline(6, 14, 26, wh[6])             # glossy cylindrical left highlight
    c.vline(24, 14, 26, cw[3])
    c.vline(25, 14, 26, cw[2])            # curved right shading

    # Bold Sky-Blue Recycling Label Band (x=5..25, y=16..23)
    c.fill_rect(5, 16, 25, 23, bl[3])
    c.hline(5, 25, 16, bl[4])
    c.vline(6, 16, 23, bl[4])
    c.vline(25, 16, 23, bl[2])
    c.vline(15, 17, 22, bl[2])            # subtle center divider between twin chutes

    # Left Chute Emblem: Crisp White PET Bottle Icon (x=9..11, y=17..22)
    c.set(10, 17, tl[5])                  # bottle cap
    c.fill_rect(9, 18, 11, 22, wh[6])
    c.set(10, 20, bl[4])                  # bottle label band

    # Right Chute Emblem: Crisp White Aluminum Can Icon (x=19..21, y=18..22)
    c.hline(19, 21, 18, cw[5])            # silver can rim
    c.fill_rect(19, 19, 21, 22, wh[6])
    c.set(20, 20, tl[4])                  # recycle dot mark

    # Lower molded tub ridge & sturdy dark base collar (y=25..28)
    c.hline(7, 23, 25, cw[5])
    c.hline(5, 25, 27, st[2])
    c.hline(6, 24, 28, nv[0])

    c.save("jp-j14-vending-can-bin")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-vending-red-drk", 2, 3, "A"),
    ("jp-j14-vending-blue-tea", 2, 3, "A"),
    ("jp-j14-vending-icecream", 2, 3, "A"),
    ("jp-j14-vending-hot-food", 3, 3, "A"),
    ("jp-j14-vending-frozen-r", 3, 3, "A"),
    ("jp-j14-vending-beer-sk", 2, 3, "A"),
    ("jp-j14-vending-coffee-c", 2, 3, "A"),
    ("jp-j14-vending-battery", 2, 3, "A"),
    ("jp-j14-vending-pair-bn", 4, 3, "A"),
    ("jp-j14-vending-can-bin", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J14 Konbini, Vending & Infra - Batch j14_b04 Japanese Vending Machine Collection (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (280 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_vending_red_drk()
    gen_vending_blue_tea()
    gen_vending_icecream()
    gen_vending_hot_food()
    gen_vending_frozen_r()
    gen_vending_beer_sk()
    gen_vending_coffee_c()
    gen_vending_battery()
    gen_vending_pair_bn()
    gen_vending_can_bin()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
