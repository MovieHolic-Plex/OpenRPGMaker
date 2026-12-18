#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J14 Konbini, Vending & Life Infrastructure — Batch j14_b02
(콘비니 진열대·냉장고·도시락·잡지 코너 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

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

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def ground_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# 1. jp-j14-konbini-bento-ch (4x3 = 64x48, Class A)
#    Brightly lit open chilled Japanese convenience-store multi-tier deli cooler
#    packed with bento boxes, triangular onigiri, chilled pasta and fruit sandwiches.
# ==============================================================================
def gen_konbini_bento_ch() -> None:
    c = Canvas(64, 48)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    gr, rd, yw, og = P["green"], P["red"], P["yellow"], P["orange"]
    gl, fo, ch, pk = P["glass"], P["foliage"], P["cha"], P["pink"]
    asph, cr = P["asphalt"], P["cream"]

    # Bottom-right opaque contact shadow
    c.ground_shadow(4, 45, 62, 46, asph[1])
    c.ground_shadow(61, 8, 62, 45, asph[1])

    # Outer rectangular silhouette (strictly vertical left/right walls x=2..60)
    c.fill_rect(2, 2, 60, 44, st[0])

    # --- Class A 3/4 Top Canopy Hood (y=2..9: 7px flat top + front bevel) ---
    c.fill_rect(3, 3, 59, 8, cw[4])
    c.hline(3, 59, 3, cw[3])
    c.vline(3, 3, 8, cw[5])
    c.vline(59, 3, 8, cw[2])
    # Top refrigeration condenser vent louvers & central duct seam
    for vx in (8, 22, 38):
        c.fill_rect(vx, 4, vx + 9, 6, st[2])
        c.hline(vx + 1, vx + 8, 5, cw[3])
    c.hline(3, 59, 8, wh[6])  # crisp front 3/4 canopy edge highlight

    # Front fascia header strip (konbini green + orange/red deli stripe, y=9..11)
    c.hline(3, 59, 9, gr[1])  # eave shadow line
    c.fill_rect(3, 10, 59, 11, gr[3])
    c.hline(3, 59, 10, gr[4])
    c.hline(5, 16, 10, og[4])
    c.hline(5, 16, 11, rd[3])
    # Crisp white pixel glyph blocks on header ("DELI / お弁当")
    for gx in (21, 24, 27, 33, 36, 39, 42):
        c.set(gx, 10, wh[6])
        c.set(gx + 1, 11, wh[5])

    # Left & right insulated side cheek walls (x=3..5, x=57..59, y=12..37)
    c.fill_rect(3, 12, 5, 37, cw[4])
    c.vline(5, 12, 37, cw[2])
    c.fill_rect(57, 12, 59, 37, cw[3])
    c.vline(57, 12, 37, st[2])
    # Glass side cheek tint strips inside side walls
    c.vline(5, 14, 35, gl[4])
    c.vline(57, 14, 35, gl[3])

    # Open chilled cavity back wall with bright LED strip at top (x=6..56, y=12..37)
    c.fill_rect(6, 12, 56, 37, gl[1])
    c.hline(6, 56, 12, wh[6])  # bright under-canopy LED bar
    c.hline(6, 56, 13, gl[6])

    # --- TIER 1 (y=13..19): Triangular Onigiri (left) & Fruit Sandwiches (right) ---
    c.fill_rect(6, 14, 56, 18, cw[1])
    c.hline(6, 56, 18, gl[2])
    # 4 neat columns of triangular Japanese onigiri (x=7..30)
    onigiri_accents = [rd[3], og[4], gr[4], pk[4]]
    for idx, ox in enumerate((8, 14, 20, 26)):
        # Back-row peek top
        c.hline(ox + 1, ox + 3, 13, wh[4])
        # Front crisp white rice triangle (5px wide base, 4px tall)
        c.set(ox + 2, 14, wh[6])
        c.hline(ox + 1, ox + 3, 15, wh[6])
        c.hline(ox, ox + 4, 16, wh[5])
        c.hline(ox, ox + 4, 17, wh[4])
        # Dark nori seaweed wrap at bottom center + flavor sticker dot
        c.fill_rect(ox + 1, 16, ox + 3, 18, fo[0])
        c.set(ox + 2, 15, onigiri_accents[idx])

    # Vertical clear acrylic divider
    c.vline(32, 13, 18, gl[5])

    # 4 packs of konbini fruit sandwiches & tamago sando (x=34..55)
    sando_fillings = [
        (rd[3], rd[4]),    # strawberry cream sando
        (yw[4], og[4]),    # rich tamago egg sando
        (gr[4], yw[5]),    # kiwi & custard sando
        (pk[3], rd[4]),    # berry & peach sando
    ]
    for idx, sx in enumerate((34, 40, 46, 51)):
        f1, f2 = sando_fillings[idx]
        c.fill_rect(sx, 14, sx + 4, 18, wh[6])
        c.vline(sx + 4, 14, 18, cw[3])
        # Diagonal sandwich cut & colorful fruit/egg cross-section
        c.set(sx + 1, 15, f1)
        c.set(sx + 2, 16, f2)
        c.set(sx + 3, 17, f1)
        c.set(sx + 2, 15, wh[5])

    # Tier 1 shelf lip & price tags (y=19..20)
    c.hline(6, 56, 19, cw[5])
    c.hline(6, 56, 20, st[2])
    for px in (10, 22, 36, 48):
        c.fill_rect(px, 19, px + 2, 20, yw[4])
    c.fill_rect(16, 19, 18, 20, rd[3])

    # --- TIER 2 (y=21..27): Chilled Pasta, Cold Zaru Soba & Crisp Salads ---
    c.hline(6, 56, 21, gl[6])  # under-shelf LED glow
    c.fill_rect(6, 22, 56, 26, gl[1])

    # Bowl 1 (x=7..15): Napolitan tomato pasta
    c.fill_rect(7, 23, 15, 26, ku[1])
    c.hline(8, 14, 22, gl[5])  # clear dome lid rim
    c.fill_rect(8, 23, 14, 25, og[3])
    c.hline(9, 13, 24, rd[3])
    c.set(11, 24, gr[4])  # parsley garnish

    # Bowl 2 (x=17..25): Creamy carbonara / udon
    c.fill_rect(17, 23, 25, 26, ku[1])
    c.hline(18, 24, 22, gl[5])
    c.fill_rect(18, 23, 24, 25, cr[5])
    c.set(21, 24, og[4])  # soft egg yolk center
    c.set(19, 24, pk[3])  # bacon bit

    # Bowl 3 (x=27..35): Zaru soba buckwheat noodles + tsuyu cup
    c.fill_rect(27, 23, 35, 26, rd[1])
    c.fill_rect(28, 23, 32, 25, cr[3])
    c.set(30, 24, fo[0])  # shredded nori
    c.fill_rect(33, 23, 34, 25, ku[2])  # dipping sauce cup

    # Cups 4 & 5 (x=37..55): Fresh colorful garden & potato salad cups
    for sx, top_c in ((37, rd[4]), (44, yw[4]), (50, og[4])):
        c.fill_rect(sx, 22, sx + 5, 26, gl[4])
        c.fill_rect(sx + 1, 23, sx + 4, 25, gr[4])
        c.set(sx + 2, 23, fo[5])
        c.set(sx + 3, 24, top_c)
        c.hline(sx + 1, sx + 4, 22, wh[6])

    # Tier 2 shelf lip & POP tags (y=27..28)
    c.hline(6, 56, 27, cw[5])
    c.hline(6, 56, 28, st[2])
    for px in (9, 20, 31, 43, 52):
        c.fill_rect(px, 27, px + 2, 28, yw[4])

    # --- TIER 3 (y=29..37): Deep Well Packed with Makunouchi & Tonkatsu Bento Boxes ---
    c.hline(6, 56, 29, gl[6])
    c.fill_rect(6, 30, 56, 36, ku[0])

    # 4 detailed rectangular bento trays seen in 3/4 perspective (x=7..55)
    bentos = [
        (7, 18, og[4], yw[4]),   # Tonkatsu & tamago bento
        (20, 31, rd[3], gr[4]),  # Salmon shioyaki & broccoli makunouchi
        (33, 44, ch[4], og[3]),  # Hamburg steak & karaage bento
        (46, 55, yw[4], rd[4]),  # Omurice & Napolitan bento
    ]
    for x1, x2, main_c, side_c in bentos:
        # Black/crimson bento tray rim
        c.fill_rect(x1, 30, x2, 36, ku[1])
        c.hline(x1, x2, 30, rd[2])
        # White rice compartment on left + red umeboshi plum dot
        mid = x1 + (x2 - x1) // 2
        c.fill_rect(x1 + 1, 31, mid - 1, 35, wh[6])
        c.set(x1 + 2, 33, rd[3])
        # Main entree & colorful side dish compartments on right
        c.fill_rect(mid + 1, 31, x2 - 1, 33, main_c)
        c.set(mid + 2, 32, yw[5])
        c.fill_rect(mid + 1, 34, x2 - 2, 35, side_c)
        c.set(x2 - 1, 35, gr[4])
        # Clear plastic lid specular glint
        c.hline(x1 + 1, x1 + 3, 31, wh[6])

    # --- Front Chilled Well Bumper & Lower Intake Grille Base (y=38..43) ---
    c.hline(3, 59, 38, cw[5])
    c.hline(3, 59, 39, gr[3])  # signature konbini green bumper guard
    c.fill_rect(3, 40, 59, 43, cw[3])
    # Dark air-return louver slots along kickplate
    c.fill_rect(6, 41, 56, 42, ku[1])
    for lx in range(8, 55, 4):
        c.hline(lx, lx + 1, 41, st[3])

    c.save("jp-j14-konbini-bento-ch")


# ==============================================================================
# 2. jp-j14-konbini-drink-wl (4x3 = 64x48, Class A)
#    Tall multi-door glass-front convenience-store beverage refrigerator
#    glowing with rows of green tea, canned coffee, soda and golden beer cans.
# ==============================================================================
def gen_konbini_drink_wl() -> None:
    c = Canvas(64, 48)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    gr, rd, yw, og = P["green"], P["red"], P["yellow"], P["orange"]
    bl, nv, gl, pk = P["blue"], P["navy"], P["glass"], P["pink"]
    ch, tl, cr, asph = P["cha"], P["teal"], P["cream"], P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 45, 62, 46, asph[1])
    c.ground_shadow(61, 7, 62, 45, asph[1])

    # Outer cabinet silhouette (x=2..60, y=2..44)
    c.fill_rect(2, 2, 60, 44, ku[0])

    # --- Class A 3/4 Flat Roof Slab (y=2..8: 6px interior slab + 1px front bevel) ---
    c.fill_rect(3, 3, 59, 7, st[4])
    c.hline(3, 59, 3, st[3])
    c.vline(3, 3, 7, st[5])
    c.vline(59, 3, 7, st[2])
    # Twin top refrigeration fan housings & conduit rail
    for fx in (10, 38):
        c.fill_rect(fx, 4, fx + 12, 6, st[2])
        c.hline(fx + 1, fx + 11, 4, st[5])
        c.fill_rect(fx + 3, 5, fx + 9, 6, ku[1])
    c.hline(3, 59, 8, cw[5])  # crisp front top edge bevel
    c.hline(3, 59, 9, ku[1])  # eave shadow

    # Illuminated category header fascia (y=10..11)
    c.fill_rect(4, 10, 21, 11, gr[3])   # Door 1: Tea & Water (お茶・水)
    c.fill_rect(23, 10, 40, 11, bl[3])  # Door 2: Coffee & Soft Drinks
    c.fill_rect(42, 10, 58, 11, yw[3])  # Door 3: Beer & Chu-hi (お酒 20+)
    for tx in (7, 10, 14, 26, 30, 34, 45, 49):
        c.set(tx, 10, wh[6])
    # Red "20+" alcohol age badge on Door 3 header
    c.fill_rect(54, 10, 57, 11, rd[3])
    c.set(55, 10, wh[6])

    # Brushed steel cabinet surround & 3 glass door frames (y=12..39)
    c.fill_rect(3, 12, 59, 39, st[4])
    doors = [(4, 21), (23, 40), (42, 58)]
    for dx1, dx2 in doors:
        c.stroke_rect(dx1, 12, dx2, 39, st[3])
        c.fill_rect(dx1 + 1, 13, dx2 - 1, 38, gl[5])  # glowing cool interior backlight
        c.hline(dx1 + 1, dx2 - 1, 13, wh[6])          # top interior LED tube

    # --- DOOR 1 (x=5..20): Bottled Green Tea, Barley Tea & Mineral Water ---
    # Row 1 (y=14..18): Green Tea PET bottles (Oi Ocha / Ayataka)
    for bx in range(6, 19, 3):
        c.set(bx + 1, 14, og[4])             # orange/white bottle cap
        c.fill_rect(bx, 15, bx + 1, 18, gr[3])
        c.set(bx, 16, gr[5])                 # label highlight
    c.hline(5, 20, 19, cw[5])

    # Row 2 (y=20..24): Roasted Oolong / Barley Tea amber bottles
    for bx in range(6, 19, 3):
        c.set(bx + 1, 20, yw[4])
        c.fill_rect(bx, 21, bx + 1, 24, ch[3])
        c.set(bx, 22, cr[5])
    c.hline(5, 20, 25, cw[5])

    # Row 3 (y=26..30): Mineral Water & Sports Drink (blue/cyan PET)
    for idx, bx in enumerate(range(6, 19, 3)):
        body_c = bl[4] if idx % 2 == 0 else gl[6]
        c.set(bx, 26, bl[5])
        c.fill_rect(bx, 27, bx + 1, 30, body_c)
        c.set(bx + 1, 28, wh[6])
    c.hline(5, 20, 31, cw[5])

    # Row 4 (y=32..37): Tall 2L Green Tea & Water bottles
    for idx, bx in enumerate((6, 10, 14, 18)):
        tall_c = gr[2] if idx < 2 else bl[3]
        lbl_c = gr[5] if idx < 2 else wh[6]
        c.fill_rect(bx, 32, bx + 2, 37, tall_c)
        c.hline(bx, bx + 2, 34, lbl_c)
    c.hline(5, 20, 38, st[3])

    # --- DOOR 2 (x=24..39): Canned Coffee, Cola, Sodas & Milk Cartons ---
    # Row 1 (y=14..18): Iconic mini Japanese canned coffees (Boss blue, Gold, Black, Red)
    coffee_cols = [bl[3], yw[4], ku[2], rd[3], ch[4]]
    for idx, cx in enumerate(range(25, 39, 3)):
        cc = coffee_cols[idx % len(coffee_cols)]
        c.fill_rect(cx, 15, cx + 1, 18, cc)
        c.hline(cx, cx + 1, 14, st[6])  # aluminum can rim
        c.set(cx, 16, wh[6])
    c.hline(24, 39, 19, cw[5])

    # Row 2 (y=20..24): Cola (red), Melon Soda (green), Orange Fizz, Lemon
    soda_cols = [rd[3], rd[4], gr[4], og[4], yw[4]]
    for idx, cx in enumerate(range(25, 39, 3)):
        sc = soda_cols[idx % len(soda_cols)]
        c.set(cx, 20, rd[3] if idx < 2 else wh[6])
        c.fill_rect(cx, 21, cx + 1, 24, sc)
        c.set(cx, 22, wh[6])
    c.hline(24, 39, 25, cw[5])

    # Row 3 (y=26..30): Peach nectar, Energy drinks & Iced Milk Tea
    row3_cols = [pk[4], nv[3], tl[4], cr[4], pk[3]]
    for idx, cx in enumerate(range(25, 39, 3)):
        rc = row3_cols[idx % len(row3_cols)]
        c.fill_rect(cx, 26, cx + 1, 30, rc)
        c.set(cx, 27, yw[5] if idx == 1 else wh[6])
    c.hline(24, 39, 31, cw[5])

    # Row 4 (y=32..37): 1L Gable-top Milk & Fruit Juice Cartons
    carton_acc = [bl[4], rd[3], ch[4], gr[4]]
    for idx, cx in enumerate((25, 29, 33, 37)):
        c.hline(cx, cx + 2, 32, carton_acc[idx])  # gable roof top
        c.fill_rect(cx, 33, cx + 2, 37, wh[6])
        c.hline(cx, cx + 2, 35, carton_acc[idx])
    c.hline(24, 39, 38, st[3])

    # --- DOOR 3 (x=43..57): Golden Beer Cans, Silver Dry Beer & Chu-hi ---
    # Row 1 (y=14..18): Golden Lager & Malt Beer Cans
    for cx in range(44, 57, 3):
        c.hline(cx, cx + 1, 14, wh[6])
        c.fill_rect(cx, 15, cx + 1, 18, yw[4])
        c.set(cx, 16, yw[5])
        c.set(cx + 1, 17, yw[2])
    c.hline(43, 57, 19, cw[5])

    # Row 2 (y=20..24): Silver Super-Dry Cans & Dark Navy Premium Beer
    for idx, cx in enumerate(range(44, 57, 3)):
        if idx < 3:
            c.fill_rect(cx, 20, cx + 1, 24, st[5])
            c.set(cx, 22, rd[3])  # red dry logo mark
        else:
            c.fill_rect(cx, 20, cx + 1, 24, nv[2])
            c.set(cx, 22, yw[4])  # gold star mark
    c.hline(43, 57, 25, cw[5])

    # Row 3 (y=26..30): Lemon Sour & Pastel Fruit Chu-hi Cans
    chuhi_cols = [yw[5], yw[4], pk[4], tl[4], gl[6]]
    for idx, cx in enumerate(range(44, 57, 3)):
        c.fill_rect(cx, 26, cx + 1, 30, chuhi_cols[idx % len(chuhi_cols)])
        c.set(cx, 26, st[6])
    c.hline(43, 57, 31, cw[5])

    # Row 4 (y=32..37): 6-Pack Beer Cardboard Cases (Gold, Silver, Red)
    for cx, pc in ((44, yw[4]), (49, st[5]), (54, rd[3])):
        c.fill_rect(cx, 33, cx + 3, 37, pc)
        c.hline(cx, cx + 3, 32, wh[5])
        c.set(cx + 1, 35, wh[6])
    c.hline(43, 57, 38, st[3])

    # Subtle glass specular reflections & crisp silver vertical door handles
    for dx1, dx2 in doors:
        # Subtle short diagonal glass glint near top-left corner of each pane
        c.set(dx1 + 2, 15, wh[6])
        c.set(dx1 + 3, 14, wh[6])
        c.set(dx1 + 2, 27, gl[6])
        c.set(dx1 + 3, 26, gl[6])
        # Vertical metallic door handle on right side of door frame (Door 1 & 2 right, Door 3 left)
        hx = dx2 - 1 if dx1 < 40 else dx1 + 1
        c.vline(hx, 22, 29, st[6])
        c.set(hx, 22, wh[6])

    # Bottom dark compressor intake base grille (y=40..43)
    c.fill_rect(3, 40, 59, 43, ku[2])
    c.hline(3, 59, 40, st[2])
    for gx in range(6, 56, 5):
        c.hline(gx, gx + 2, 42, ku[0])

    c.save("jp-j14-konbini-drink-wl")


# ==============================================================================
# 3. jp-j14-konbini-ice-chest (4x2 = 64x32, Class B)
#    Low wide glass-sliding convenience-store freezer chest stocked with
#    popsicles, ice cream cups, frozen ramen and ice bags.
# ==============================================================================
def gen_konbini_ice_chest() -> None:
    c = Canvas(64, 32)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    rd, yw, og, gr, pk = P["red"], P["yellow"], P["orange"], P["green"], P["pink"]
    cd, asph = P["cedar"], P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 29, 62, 30, asph[1])
    c.ground_shadow(61, 8, 62, 29, asph[1])

    # Outer low chest silhouette (x=2..60, y=4..28)
    c.fill_rect(2, 4, 60, 28, nv[0])

    # --- Deep 3/4 Top Sliding-Glass Deck (y=4..17: 14px top view of chest!) ---
    # Insulated white/blue curved outer collar frame
    c.fill_rect(3, 5, 59, 17, cw[5])
    c.hline(3, 59, 5, wh[6])
    c.hline(3, 59, 17, wh[6])  # crisp front bumper highlight
    c.hline(4, 58, 6, bl[4])   # blue rubber seal trim

    # Twin sliding glass doors (Left: x=5..30, Right: x=32..57, y=7..15)
    c.fill_rect(5, 7, 57, 15, gl[2])  # deep frosty blue freezer interior
    c.vline(31, 6, 16, st[4])         # center sliding track mullion
    c.vline(32, 7, 15, st[2])

    # White wire basket dividers inside chest
    for wx in (17, 44):
        c.vline(wx, 7, 15, cw[3])

    # Bin 1 (x=6..16): Popsicles (GariGari-kun soda blue, melon green, strawberry pink)
    pops = [(6, gl[5], bl[4]), (9, gr[4], gr[5]), (12, pk[4], rd[4]), (14, og[4], yw[4])]
    for px, p_hi, p_lo in pops:
        c.fill_rect(px, 8, px + 1, 13, p_lo)
        c.set(px, 8, p_hi)
        c.set(px, 14, cd[5])  # wooden popsicle stick tip

    # Bin 2 (x=18..30): Round Ice-Cream Cups & Wafer Cones (Vanilla, Rich Berry, Matcha)
    cups = [(19, 8, wh[6], nv[2]), (23, 8, yw[5], rd[3]), (27, 8, gr[5], fo_c := P["foliage"][3]),
            (19, 12, pk[5], pk[3]), (23, 12, wh[6], bl[3]), (27, 12, og[5], cd[4])]
    for cx, cy, lid_c, rim_c in cups:
        c.fill_rect(cx, cy, cx + 2, cy + 2, rim_c)
        c.set(cx + 1, cy + 1, lid_c)
        c.set(cx, cy, wh[6])

    # Bin 3 (x=33..43): Frozen Ramen, Gyoza & Fried Rice Pouches
    # Black/gold gourmet frozen ramen pack
    c.fill_rect(33, 8, 37, 14, ku[1])
    c.fill_rect(34, 9, 36, 11, rd[3])
    c.hline(34, 36, 12, yw[4])
    # Red/yellow frozen gyoza & chahan packs
    c.fill_rect(39, 8, 43, 11, rd[4])
    c.hline(40, 42, 9, yw[5])
    c.fill_rect(39, 12, 43, 14, og[4])
    c.set(41, 13, gr[4])

    # Bin 4 (x=45..56): Translucent Crushed Lock-Ice Bags (氷)
    for ix in (46, 51):
        c.fill_rect(ix, 8, ix + 4, 14, gl[5])
        c.fill_rect(ix + 1, 9, ix + 3, 13, wh[6])
        c.hline(ix + 1, ix + 3, 11, bl[4])  # blue "ICE" band across frosty bag
        c.set(ix + 2, 9, gl[6])

    # Glass lid sliding handles & crisp frost highlights
    c.vline(7, 9, 13, st[5])
    c.vline(55, 9, 13, st[5])
    c.hline(9, 12, 7, wh[6])
    c.hline(35, 38, 7, wh[6])
    c.stroke_rect(5, 7, 30, 15, st[4])
    c.stroke_rect(32, 7, 57, 15, st[4])

    # --- Front Insulated Chest Body (y=18..27) ---
    c.hline(3, 59, 18, bl[3])   # cool konbini blue bumper molding
    c.fill_rect(3, 19, 59, 26, cw[4])
    c.vline(3, 19, 26, cw[5])
    c.vline(59, 19, 26, cw[2])
    c.hline(3, 59, 24, tl[4])   # lower cyan-mint accent stripe
    c.hline(3, 59, 25, bl[3])

    # Digital temperature gauge (-20C) on front-left
    c.fill_rect(6, 20, 11, 22, ku[1])
    c.hline(7, 9, 21, gr[5])

    # Promotional "ICE CREAM" colorful sticker POP banner in front-center
    c.fill_rect(22, 20, 41, 23, wh[6])
    c.stroke_rect(22, 20, 41, 23, bl[4])
    # Tiny soft-serve cone icon + text dots
    c.set(25, 21, pk[4])
    c.set(25, 22, og[4])
    for tx in (28, 30, 32, 35, 37, 39):
        c.set(tx, 21, bl[3])
        c.set(tx, 22, rd[4] if tx > 33 else tl[4])

    # Right side compressor louver vent & bottom recessed kickplate
    c.fill_rect(49, 20, 56, 22, cw[2])
    c.hline(50, 55, 21, st[2])
    c.fill_rect(4, 27, 58, 27, ku[2])

    c.save("jp-j14-konbini-ice-chest")


# ==============================================================================
# 4. jp-j14-konbini-snack-gl (4x3 = 64x48, Class A)
#    Double-tiered convenience-store grocery gondola shelving packed with
#    colorful potato chips, cup ramen tubs, chocolate snacks and bagged bread.
# ==============================================================================
def gen_konbini_snack_gl() -> None:
    c = Canvas(64, 48)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    rd, yw, og, gr = P["red"], P["yellow"], P["orange"], P["green"]
    bl, pk, ch, cd = P["blue"], P["pink"], P["cha"], P["cedar"]
    cr, fo, asph = P["cream"], P["foliage"], P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 45, 62, 46, asph[1])
    c.ground_shadow(61, 8, 62, 45, asph[1])

    # Outer rectangular gondola frame (x=2..60, y=3..44)
    c.fill_rect(2, 3, 60, 44, st[1])

    # --- Class A 3/4 Gondola Top Cap Deck (y=3..9: 6px flat top + center spine + bevel) ---
    c.fill_rect(3, 4, 59, 8, cw[4])
    c.hline(3, 59, 4, cw[3])
    c.hline(4, 58, 6, st[3])   # double-sided center gondola spine rail!
    c.vline(31, 4, 8, st[3])   # bay upright post cap
    c.hline(3, 59, 9, wh[6])   # crisp front top edge highlight
    c.hline(3, 59, 10, st[2])  # eave shadow under top cap

    # Side upright steel posts & center bay divider (x=3..4, x=31, x=58..59)
    c.fill_rect(3, 11, 4, 41, cw[4])
    c.fill_rect(58, 11, 59, 41, cw[3])
    # Dark shelf cavity backing
    c.fill_rect(5, 11, 57, 41, cw[1])
    c.vline(31, 11, 41, st[3])

    # ==========================================================================
    # LEFT BAY (x=5..30): Cup Ramen Tubs, Potato Chips & Rice Crackers
    # ==========================================================================
    # Shelf 1 (y=11..19): Iconic Japanese Cup Ramen & Yakisoba Tubs
    c.fill_rect(5, 11, 30, 18, st[2])
    cups = [
        (6, wh[6], rd[3]),   # Classic red Cup Noodle
        (10, wh[6], bl[3]),  # Seafood blue Cup Noodle
        (14, yw[4], rd[3]),  # Curry gold Cup Noodle
        (18, gr[4], wh[6]),  # Kitsune udon green bowl
    ]
    for cx, base_c, band_c in cups:
        c.fill_rect(cx, 13, cx + 2, 18, base_c)
        c.hline(cx, cx + 2, 12, cr[5])   # peel-back foil lid top
        c.hline(cx, cx + 2, 15, band_c)
        c.set(cx + 1, 14, rd[4])
    # Wide square UFO/Peyoung yakisoba tubs stacked on right of shelf 1 (x=22..29)
    c.fill_rect(22, 13, 29, 15, cr[5])
    c.hline(23, 28, 14, rd[3])
    c.fill_rect(22, 16, 29, 18, wh[6])
    c.hline(23, 28, 17, og[4])

    # Shelf 2 (y=21..29): Puffy Foil Potato Chip Bags
    c.fill_rect(5, 21, 30, 28, st[2])
    chip_bags = [
        (6, og[4], yw[5], rd[3]),   # Consomme Punch orange
        (11, rd[3], yw[5], wh[6]),  # Usushio Light Salt red/gold
        (16, gr[3], gr[5], wh[6]),  # Nori-shio seaweed green
        (21, yw[4], og[3], ku[1]),  # Pizza Potato cheese/black
        (26, pk[4], wh[6], rd[4]),  # Plum / Shrimp crackers pink
    ]
    for bx, bg_c, hi_c, logo_c in chip_bags:
        c.fill_rect(bx, 22, bx + 3, 28, bg_c)
        c.hline(bx, bx + 3, 22, hi_c)   # crinkled foil top seal
        c.hline(bx + 1, bx + 2, 25, logo_c)
        c.set(bx + 1, 24, wh[6])

    # Shelf 3 (y=31..40): Tall Chip Canisters & Senbei Rice Cracker Packs
    c.fill_rect(5, 31, 30, 39, st[1])
    for cx, can_c in ((6, rd[3]), (9, gr[3]), (12, yw[4]), (15, bl[3])):
        c.fill_rect(cx, 33, cx + 1, 39, can_c)
        c.hline(cx, cx + 1, 32, wh[6])  # clear plastic canister cap
        c.set(cx, 35, wh[5])
    # Bagged golden senbei rice crackers (x=19..29)
    for sx in (19, 25):
        c.fill_rect(sx, 33, sx + 4, 39, cr[5])
        c.fill_rect(sx + 1, 35, sx + 3, 38, og[3])
        c.set(sx + 2, 36, ch[2])

    # ==========================================================================
    # RIGHT BAY (x=32..57): Chocolates/Pocky, Sweet Pastries & Shokupan Bread
    # ==========================================================================
    # Shelf 1 (y=11..19): Pocky, Matcha Chocolate & Biscuit Boxes
    c.fill_rect(32, 11, 57, 18, st[2])
    choc_boxes = [
        (33, rd[3], yw[5]),   # Red Pocky
        (37, pk[4], wh[6]),   # Strawberry Pocky
        (41, fo[4], fo[6]),   # Matcha green biscuit box
        (45, ch[3], yw[4]),   # Almond chocolate box
        (49, yw[4], ch[2]),   # Koala / Kinoko yellow snack box
        (53, bl[4], wh[6]),   # Milk biscuit blue box
    ]
    for bx, b_main, b_top in choc_boxes:
        c.fill_rect(bx, 13, bx + 2, 18, b_main)
        c.hline(bx, bx + 2, 12, b_top)
        c.set(bx + 1, 15, wh[6])

    # Shelf 2 (y=21..29): Konbini Bagged Sweet Bread (Melonpan, Yakisoba-pan, Croissant)
    c.fill_rect(32, 21, 57, 28, st[2])
    # 2 golden Melonpan in clear wrappers (x=33..40)
    for mx in (33, 37):
        c.fill_rect(mx, 23, mx + 3, 28, wh[5])   # clear plastic wrapper corners
        c.fill_rect(mx, 24, mx + 3, 27, yw[4])   # golden cookie crust
        c.set(mx + 1, 24, yw[5])
        c.set(mx + 2, 26, og[3])
    # 2 Yakisoba-pan / hotdog rolls (x=42..49)
    for yx in (42, 46):
        c.fill_rect(yx, 24, yx + 3, 27, cd[4])
        c.hline(yx + 1, yx + 2, 25, ch[2])       # dark yakisoba noodle filling
        c.set(yx + 1, 25, rd[3])                 # red pickled ginger dot
        c.set(yx, 23, wh[6])
    # 2 Chocolate coronet / curry-pan packs (x=51..56)
    c.fill_rect(51, 24, 56, 28, wh[5])
    c.fill_rect(51, 25, 53, 27, og[4])
    c.fill_rect(54, 25, 56, 27, ch[3])

    # Shelf 3 (y=31..40): Fluffy White Shokupan Loaves & Castella Cakes
    c.fill_rect(32, 31, 57, 39, st[1])
    for lx, tie_c in ((33, bl[4]), (39, rd[3]), (45, gr[3])):
        # Top bag twist-tie + clear collar
        c.set(lx + 2, 32, tie_c)
        c.hline(lx + 1, lx + 3, 33, wh[6])
        # Square shokupan loaf with golden crust & fluffy white center
        c.fill_rect(lx, 34, lx + 4, 39, cd[4])
        c.fill_rect(lx + 1, 35, lx + 3, 38, wh[6])
        c.hline(lx + 1, lx + 3, 36, tie_c)  # printed brand stripe on bag
    # Golden Baumkuchen / Castella packs on far right (x=51..56)
    c.fill_rect(51, 34, 56, 39, yw[4])
    c.fill_rect(52, 35, 55, 38, yw[5])
    c.hline(51, 56, 34, ch[3])

    # Crisp shelf front rails + bright yellow/red konbini POP price tags
    for sy in (19, 29, 40):
        c.hline(5, 57, sy, cw[5])
        c.hline(5, 57, sy + 1, st[3])
        for px in (8, 17, 25, 35, 44, 53):
            c.set(px, sy, yw[4])
            c.set(px + 1, sy, wh[6])
    # Two protruding red/yellow "NEW!" POP wobblers
    c.fill_rect(14, 19, 16, 20, rd[3])
    c.fill_rect(40, 29, 42, 30, yw[4])

    # Gondola base deck & dark kickplate (y=42..43)
    c.hline(3, 59, 42, cw[4])
    c.hline(3, 59, 43, ku[2])

    c.save("jp-j14-konbini-snack-gl")


# ==============================================================================
# 5. jp-j14-konbini-mag-rack (4x3 = 64x48, Class A)
#    Long window-facing slanted Japanese konbini magazine rack bursting with
#    colorful manga anthologies, weekly journals and comics.
# ==============================================================================
def gen_konbini_mag_rack() -> None:
    c = Canvas(64, 48)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    rd, yw, og, gr = P["red"], P["yellow"], P["orange"], P["green"]
    bl, nv, pk, tl = P["blue"], P["navy"], P["pink"], P["teal"]
    cr, gl, asph = P["cream"], P["glass"], P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 45, 62, 46, asph[1])
    c.ground_shadow(61, 9, 62, 45, asph[1])

    # Outer rectangular magazine stand frame (x=2..60, y=4..44, strictly vertical sides)
    c.fill_rect(2, 4, 60, 44, ku[1])

    # --- Class A 3/4 Flat Window-Ledge Top Deck (y=4..10: 6px flat top + front bevel) ---
    c.fill_rect(3, 5, 59, 9, cw[4])
    c.hline(3, 59, 5, st[3])
    c.vline(3, 5, 9, cw[5])
    c.vline(59, 5, 9, cw[2])
    # Green konbini category strip embedded near rear of top shelf
    c.hline(5, 57, 6, gr[3])
    c.hline(3, 59, 10, wh[6])  # crisp front top edge highlight
    c.hline(3, 59, 11, st[2])  # overhang shadow

    # Side metallic end-cheeks (x=3..4 and x=58..59)
    c.fill_rect(3, 12, 4, 41, cw[3])
    c.fill_rect(58, 12, 59, 41, cw[2])
    c.fill_rect(5, 12, 57, 41, ku[2])

    # --- TIER 1 (y=12..20): Weekly Journals, Fashion & TV Guides (9 glossy covers) ---
    tier1_covers = [
        (6, pk[4], wh[6], rd[3]),    # Fashion weekly
        (12, yw[4], rd[3], ku[1]),   # Scoop weekly tabloid
        (18, gl[5], nv[3], wh[6]),   # Idol / Music mag
        (24, wh[6], bl[4], rd[3]),   # Lifestyle / Business
        (30, gr[4], yw[5], wh[6]),   # Outdoor / Travel Japan
        (36, og[4], wh[6], ku[1]),   # Gourmet / Ramen guide
        (42, rd[3], yw[4], wh[6]),   # Car / Motorcycle weekly
        (48, tl[4], wh[6], pk[3]),   # Pop culture / Anime mag
        (53, nv[3], yw[5], wh[6]),   # Gaming weekly (Famitsu vibe)
    ]
    for mx, bg_c, title_c, acc_c in tier1_covers:
        w = 4 if mx == 53 else 5
        c.fill_rect(mx, 12, mx + w - 1, 19, bg_c)
        c.hline(mx, mx + w - 1, 12, title_c)  # masthead banner
        c.fill_rect(mx + 1, 14, mx + 2, 17, acc_c)
        c.set(mx + w - 1, 15, wh[6])
    # Chrome magazine retaining bar across Tier 1
    c.hline(5, 57, 19, st[5])
    c.hline(5, 57, 20, st[2])

    # --- TIER 2 (y=21..31): Thick Slanted Weekly Manga Anthologies (Jump/Sunday/Magazine) ---
    # Noticeable chunky paper top thickness (y=21..22 in cream[5..6]) for 3/4 volume!
    manga_issues = [
        (6, rd[3], yw[5], wh[6]),    # Shonen red/yellow anthology
        (13, bl[4], wh[6], og[4]),   # Battle blue anthology
        (20, yw[4], rd[4], ku[1]),   # Action yellow anthology
        (27, gr[4], wh[6], yw[5]),   # Sports green anthology
        (34, pk[3], yw[5], wh[6]),   # Shojo pink/gold anthology
        (41, nv[2], tl[5], rd[4]),   # Seinen dark mystery anthology
        (48, og[4], wh[6], bl[3]),   # Adventure orange anthology
    ]
    for mx, cov_c, hi_c, sub_c in manga_issues:
        w = 8 if mx == 48 else 6
        # Thick paper block top edge (3/4 phonebook-thick manga pages!)
        c.fill_rect(mx, 21, mx + w - 1, 22, cr[5])
        c.hline(mx, mx + w - 1, 21, cr[6])
        # Vibrant front cover art
        c.fill_rect(mx, 23, mx + w - 1, 30, cov_c)
        c.hline(mx + 1, mx + w - 2, 23, hi_c)
        c.fill_rect(mx + 1, 25, mx + 3, 28, sub_c)
        c.set(mx + 2, 26, ku[1])
        c.vline(mx + w - 1, 22, 30, ku[1])  # crisp separation shadow
    # Chrome retaining bar + sloped shelf lip (y=30..31)
    c.hline(5, 57, 30, st[6])
    c.hline(5, 57, 31, cw[4])

    # --- TIER 3 (y=32..41): Flat-Stacked New Manga Piles, Tankobon Row & Newspapers ---
    c.fill_rect(5, 32, 57, 41, ku[1])

    # Left (x=6..25): 3 flat 3/4 piles of freshly delivered thick manga magazines
    flat_stacks = [(6, rd[4], yw[4]), (13, bl[4], wh[6]), (20, og[4], gr[4])]
    for sx, top_c, logo_c in flat_stacks:
        # Top cover seen flat in 3/4 (y=33..36)
        c.fill_rect(sx, 33, sx + 5, 36, top_c)
        c.hline(sx + 1, sx + 4, 34, logo_c)
        # Stacked paper front edges (y=37..40) with horizontal bundle cord!
        c.fill_rect(sx, 37, sx + 5, 40, cr[5])
        c.hline(sx, sx + 5, 38, cr[3])
        c.vline(sx + 2, 33, 40, wh[6])  # white plastic tying strap!

    # Center (x=27..44): Row of vertical Tankobon manga spines
    spine_cols = [wh[6], rd[3], wh[5], bl[4], yw[4], ku[3], pk[4], gr[4], wh[6]]
    for idx, sx in enumerate(range(27, 45, 2)):
        sc = spine_cols[idx % len(spine_cols)]
        c.fill_rect(sx, 33, sx + 1, 40, sc)
        c.set(sx, 34, rd[3] if sc == wh[6] else wh[6])
        c.set(sx, 39, ku[2])

    # Right (x=46..56): Folded Japanese sports newspapers & road map books
    c.fill_rect(46, 33, 56, 36, cw[5])
    c.hline(47, 52, 34, pk[3])  # bold pink/red sports newspaper headline
    c.hline(47, 55, 35, bl[3])
    c.fill_rect(46, 37, 56, 40, cw[4])
    c.hline(46, 56, 39, cw[2])

    # Bottom steel plinth kickplate (y=42..43)
    c.hline(3, 59, 42, st[4])
    c.hline(3, 59, 43, ku[2])

    c.save("jp-j14-konbini-mag-rack")


# ==============================================================================
# 6. jp-j14-konbini-daily-rk (3x3 = 48x48, Class A)
#    Compact convenience-store essentials shelf holding travel toiletries,
#    folding umbrellas, pocket tissues, batteries and smartphone cables.
# ==============================================================================
def gen_konbini_daily_rk() -> None:
    c = Canvas(48, 48)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    tl, bl, nv, gl = P["teal"], P["blue"], P["navy"], P["glass"]
    rd, yw, og, pk, gr = P["red"], P["yellow"], P["orange"], P["pink"], P["green"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 45, 46, asph[1])
    c.ground_shadow(44, 7, 45, 45, asph[1])

    # Outer compact gondola frame (x=3..43, y=2..44)
    c.fill_rect(3, 2, 43, 44, st[1])

    # --- Class A 3/4 Top Cap Slab (y=2..8: 6px flat top + 1px front bevel) ---
    c.fill_rect(4, 3, 42, 7, cw[4])
    c.hline(4, 42, 3, cw[3])
    c.vline(4, 3, 7, cw[5])
    c.vline(42, 3, 7, cw[2])
    c.hline(6, 40, 5, st[3])   # top stiffening seam
    c.hline(4, 42, 8, wh[6])   # crisp front top edge highlight
    c.hline(4, 42, 9, st[2])   # eave shadow

    # Teal-blue "DAILY / 生活用品" category header bar (y=10..11)
    c.fill_rect(4, 10, 42, 11, tl[2])
    c.hline(4, 42, 10, tl[3])
    for gx in (8, 11, 14, 19, 22, 26, 30, 34):
        c.set(gx, 10, wh[6])

    # Left & right side posts (x=4..5, x=41..42)
    c.fill_rect(4, 12, 5, 41, cw[4])
    c.fill_rect(41, 12, 42, 41, cw[3])

    # --- TIER 1 (y=12..21): Pegboard with Smartphone Cables, Chargers & Batteries ---
    c.fill_rect(6, 12, 40, 21, cw[3])
    for py in (13, 16, 19):
        for px in range(7, 40, 3):
            c.set(px, py, cw[2])

    # 3 White/Teal Smartphone Cable & Rapid Charger blister packs (x=7..24)
    for idx, bx in enumerate((7, 13, 19)):
        hdr_c = tl[4] if idx != 1 else bl[4]
        c.set(bx + 2, 12, st[4])  # euro-slot peg hook
        c.fill_rect(bx, 13, bx + 4, 20, wh[6])
        c.hline(bx, bx + 4, 13, hdr_c)
        # Coiled USB-C cable ring window
        c.stroke_rect(bx + 1, 15, bx + 3, 18, cw[2])
        c.set(bx + 2, 16, wh[6])

    # 2 Black-and-Gold Alkaline AA/AAA Battery Blister Cards (x=26..39)
    for bx in (26, 33):
        c.set(bx + 2, 12, st[4])
        c.fill_rect(bx, 13, bx + 5, 20, ku[2])
        c.hline(bx, bx + 5, 13, yw[4])
        # 4 tiny vertical gold-top batteries side by side
        for cell_x in range(bx + 1, bx + 5):
            c.set(cell_x, 15, yw[4])
            c.vline(cell_x, 16, 19, st[5] if cell_x % 2 == 0 else ku[0])
        c.set(bx + 4, 14, rd[3])

    c.hline(6, 40, 21, cw[5])
    c.hline(6, 40, 22, st[2])

    # --- TIER 2 (y=23..31): Travel Toiletries, Skincare Mini-Sets & Face Masks ---
    c.fill_rect(6, 23, 40, 30, cw[1])
    # Pastel travel shampoo / cleanser / toner bottles (x=7..21)
    bottles = [(7, gl[5], wh[6]), (10, pk[4], wh[6]), (13, bl[4], cw[5]), (16, tl[4], wh[6]), (19, yw[4], og[4])]
    for bx, body_c, cap_c in bottles:
        c.set(bx, 24, cap_c)
        c.fill_rect(bx, 25, bx + 1, 30, body_c)
        c.set(bx, 27, wh[6])

    # Crisp white surgical Face Mask pouches (x=23..31)
    for mx in (23, 28):
        c.fill_rect(mx, 24, mx + 3, 30, wh[6])
        c.hline(mx, mx + 3, 24, bl[4])
        c.hline(mx + 1, mx + 2, 27, gl[5])

    # Travel toothbrush & razor sets (x=33..39)
    c.fill_rect(33, 24, 35, 30, cw[5])
    c.vline(34, 25, 29, og[4])
    c.fill_rect(37, 24, 39, 30, cw[5])
    c.vline(38, 25, 29, gr[4])

    c.hline(6, 40, 31, cw[5])
    c.hline(6, 40, 32, st[2])

    # --- TIER 3 (y=33..41): Pocket Tissues, Boxed Socks/Shirts & Folding Umbrellas ---
    c.fill_rect(6, 33, 40, 41, ku[1])

    # Left (x=7..16): Stacked pastel pocket-tissue & wet-wipe multipacks
    c.fill_rect(7, 35, 11, 40, wh[6])
    c.hline(7, 11, 36, pk[4])
    c.hline(7, 11, 38, gl[5])
    c.fill_rect(12, 35, 16, 40, gl[6])
    c.hline(12, 16, 37, bl[4])

    # Center (x=18..26): Boxed konbini white T-shirt & socks packs (FamilyMart-style)
    c.fill_rect(18, 34, 22, 40, wh[6])
    c.hline(18, 22, 35, gr[3])
    c.hline(18, 22, 36, bl[3])
    c.fill_rect(23, 34, 26, 40, wh[5])
    c.hline(23, 26, 36, nv[3])

    # Right (x=28..39): Wire caddy holding upright compact folding umbrellas!
    c.stroke_rect(28, 35, 39, 40, st[4])
    umb_cols = [(29, nv[2], st[5]), (32, rd[3], ku[2]), (35, bl[4], wh[6]), (37, ku[2], cd_c := P["cedar"][4])]
    for ux, sleeve_c, knob_c in umb_cols:
        c.set(ux, 33, knob_c)  # umbrella handle knob sticking out top
        c.vline(ux, 34, 39, sleeve_c)
        c.vline(ux + 1, 34, 39, sleeve_c)
    c.hline(28, 39, 37, st[5])  # front wire retaining bar

    # Bottom shelf lip & steel base kickplate (y=41..43)
    c.hline(4, 42, 41, cw[5])
    c.hline(4, 42, 42, cw[3])
    c.hline(4, 42, 43, ku[2])

    c.save("jp-j14-konbini-daily-rk")


# ==============================================================================
# 7. jp-j14-konbini-cig-wall (3x3 = 48x48, Class A)
#    Numbered metallic backlit konbini tobacco wall cabinet arranged in neat
#    color-coded cigarette pack columns.
# ==============================================================================
def gen_konbini_cig_wall() -> None:
    c = Canvas(48, 48)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    nv, bl, rd, gr = P["navy"], P["blue"], P["red"], P["green"]
    yw, og, tl, pk = P["yellow"], P["orange"], P["teal"], P["pink"]
    gl, asph = P["glass"], P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 45, 46, asph[1])
    c.ground_shadow(44, 7, 45, 45, asph[1])

    # Outer sleek dark-metallic wall cabinet silhouette (x=3..43, y=2..44)
    c.fill_rect(3, 2, 43, 44, ku[0])

    # --- Class A 3/4 Brushed Metallic Top Roof (y=2..8: 6px flat top + front bevel) ---
    c.fill_rect(4, 3, 42, 7, st[3])
    c.hline(4, 42, 3, st[2])
    c.vline(4, 3, 7, st[4])
    c.vline(42, 3, 7, ku[3])
    # Top recessed electronics ballast panel
    c.fill_rect(9, 4, 37, 6, ku[3])
    c.hline(10, 36, 5, st[4])
    c.hline(4, 42, 8, st[6])   # crisp metallic front top edge highlight
    c.hline(4, 42, 9, ku[1])   # eave shadow

    # Backlit lightbox header (y=10..12) with "20+" age verification badge
    c.fill_rect(5, 10, 41, 11, gl[6])
    c.hline(6, 33, 10, wh[6])
    for tx in (8, 12, 16, 20, 25, 29):
        c.set(tx, 11, nv[3])
    # Red "20+" badge on header right
    c.fill_rect(35, 10, 40, 11, rd[3])
    c.set(36, 10, wh[6])
    c.set(38, 11, wh[6])
    c.hline(4, 42, 12, ku[2])

    # Left & right brushed steel cabinet side cheeks (x=4..5, x=41..42)
    c.fill_rect(4, 13, 5, 39, st[3])
    c.fill_rect(41, 13, 42, 39, st[2])

    # Backlit dispenser interior (x=6..40, y=13..39)
    c.fill_rect(6, 13, 40, 39, ku[1])

    # 8 neat spring-pusher columns (each 3px pack + 1px dark acrylic divider, x=7..38)
    # 4 shelves: Row 1 (y=13..18), Row 2 (y=20..25), Row 3 (y=27..32), Row 4 (y=34..39)
    row_palettes = [
        # Row 1: Classic Blue/Navy Mevius & Seven Stars, Red Chevron, Gold Mild
        [
            (nv[2], wh[6]), (nv[3], wh[6]), (bl[4], wh[6]), (wh[5], nv[3]),
            (rd[3], wh[6]), (rd[4], wh[6]), (yw[4], wh[6]), (yw[3], ku[2]),
        ],
        # Row 2: Emerald Menthols, Ice Cyan, Purple Capsule & Charcoal Sleek
        [
            (gr[3], wh[6]), (gr[4], wh[6]), (tl[4], wh[6]), (gl[5], nv[2]),
            (pk[2], tl[5]), (pk[3], wh[6]), (ku[3], st[6]), (st[5], ku[1]),
        ],
        # Row 3: American Spirit / Peace Navy / Gold / Orange / Soft Packs
        [
            (yw[4], rd[3]), (gl[5], yw[4]), (og[4], wh[6]), (nv[1], yw[4]),
            (bl[3], st[6]), (gr[2], yw[5]), (wh[6], rd[3]), (ku[2], yw[4]),
        ],
        # Row 4: Compact Heated-Tobacco Square Packs (IQOS/TEREA style)
        [
            (tl[4], wh[6]), (gr[4], wh[6]), (bl[4], wh[6]), (nv[3], tl[5]),
            (pk[4], wh[6]), (yw[4], wh[6]), (og[4], wh[6]), (st[5], bl[3]),
        ],
    ]

    row_ys = [13, 20, 27, 34]
    for r_idx, ry in enumerate(row_ys):
        # Backlit white LED glow bar behind top of each pack row
        c.hline(6, 40, ry, cw[5])
        packs = row_palettes[r_idx]
        for col_idx, (body_c, top_c) in enumerate(packs):
            px = 7 + col_idx * 4
            if r_idx < 3:
                # Standard vertical flip-top cigarette box (3x4)
                c.fill_rect(px, ry + 1, px + 2, ry + 4, body_c)
                c.hline(px, px + 2, ry + 1, top_c)   # flip-top collar highlight
                c.set(px + 1, ry + 2, top_c)         # brand crest dot
            else:
                # Compact square heated-tobacco box (3x3 with white side sleeve)
                c.hline(px, px + 2, ry + 1, ku[2])
                c.fill_rect(px, ry + 2, px + 2, ry + 4, wh[6])
                c.fill_rect(px + 1, ry + 2, px + 2, ry + 4, body_c)

        # Iconic Konbini Numbered Selector Rail below every row! ("01" .. "32")
        ny = ry + 5
        c.hline(6, 40, ny, ku[0])
        for col_idx in range(8):
            px = 7 + col_idx * 4
            # High-contrast glowing white/yellow number tag tile (2px wide)
            num_c = yw[5] if (r_idx + col_idx) % 3 == 0 else wh[6]
            c.set(px, ny, num_c)
            c.set(px + 1, ny, cw[4])

    # Lower locked stainless storage drawer base (y=40..43)
    c.fill_rect(4, 40, 42, 43, st[3])
    c.hline(4, 42, 40, st[5])
    c.vline(23, 40, 43, ku[1])  # twin cabinet door seam
    c.hline(12, 15, 41, st[6])  # left recessed pull + keyhole
    c.hline(31, 34, 41, st[6])  # right recessed pull + keyhole
    c.hline(4, 42, 43, ku[2])

    c.save("jp-j14-konbini-cig-wall")


# ==============================================================================
# 8. jp-j14-konbini-kuji-tbl (3x2 = 48x32, Class B)
#    Promotional convenience-store lottery prize display table showing
#    boxed anime figures, plush prizes and a red ticket draw box.
# ==============================================================================
def gen_konbini_kuji_tbl() -> None:
    c = Canvas(48, 32)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    rd, yw, og, bl, nv = P["red"], P["yellow"], P["orange"], P["blue"], P["navy"]
    pk, tl, gr, cr, gl = P["pink"], P["teal"], P["green"], P["cream"], P["glass"]
    ink, asph = P["ink"], P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 29, 45, 30, asph[1])
    c.ground_shadow(44, 14, 45, 29, asph[1])

    # --- Lower Draped Promotional Table Skirt & Tabletop (Class B base) ---
    # Outline of table body (x=3..43, y=11..28)
    c.fill_rect(3, 11, 43, 28, nv[0])

    # Deep 3/4 Tabletop Surface (y=11..17: 7px flat top covered in crisp display cloth)
    c.fill_rect(4, 12, 42, 16, cw[5])
    c.hline(4, 42, 12, bl[5])
    c.hline(4, 42, 17, wh[6])  # crisp front tabletop lip

    # Festive Royal-Blue Pleated Tablecloth Skirt (y=18..27)
    c.fill_rect(4, 18, 42, 27, nv[3])
    c.hline(4, 42, 18, nv[2])
    # Pleat folds on skirt
    for px in (7, 13, 35, 40):
        c.vline(px, 19, 27, nv[2])
        c.vline(px + 1, 19, 27, nv[4])
    # Gold promotional ribbon stripe across skirt
    c.hline(4, 42, 26, yw[4])

    # Front Promo Poster Banner ("一番くじ / 1回 750円") pinned to center of skirt (x=15..32, y=19..25)
    c.fill_rect(15, 19, 32, 25, wh[6])
    c.stroke_rect(15, 19, 32, 25, rd[3])
    c.fill_rect(16, 20, 21, 24, rd[3])   # bold red "KUJI" crest block
    c.set(18, 22, yw[5])
    c.set(19, 21, wh[6])
    for tx in (23, 25, 27, 29):
        c.set(tx, 21, nv[2])
        c.set(tx, 23, rd[4])

    # --- BACK-LEFT ("A賞" Tall Windowed Anime Figure Box, x=5..16, y=2..14) ---
    c.stroke_rect(5, 2, 16, 14, ink[0])
    # 3/4 box top lid (y=3..5)
    c.fill_rect(6, 3, 15, 5, rd[4])
    c.hline(6, 15, 5, yw[5])
    # Box front frame & clear collector blister window
    c.fill_rect(6, 6, 15, 13, rd[3])
    c.fill_rect(7, 7, 13, 12, gl[2])
    # Miniature anime hero figure inside blister window!
    c.hline(9, 11, 8, yw[5])   # bright spiky golden hair
    c.hline(9, 11, 9, cr[6])   # face
    c.fill_rect(9, 10, 11, 12, bl[4])  # outfit
    c.set(8, 10, rd[4])        # flowing red cape
    c.set(12, 9, wh[6])        # gleaming sword/wand highlight
    # Golden "A" prize seal on box corner
    c.fill_rect(14, 7, 15, 8, yw[5])

    # --- BACK-CENTER ("B賞" Plump Cute Mascot Plush on Stepped Riser, x=18..30, y=4..14) ---
    # Stepped display riser box under plush
    c.fill_rect(18, 10, 30, 14, bl[3])
    c.hline(18, 30, 10, bl[5])
    # Plump round pastel-pink & cream mascot plushie sitting on riser!
    c.fill_ellipse(24, 8, 4.5, 4.2, ink[0])
    c.fill_ellipse(24, 8, 3.6, 3.3, pk[5])
    # Cute plush ears
    c.fill_rect(20, 4, 21, 5, pk[4])
    c.fill_rect(27, 4, 28, 5, pk[4])
    # Cream tummy, dark dot eyes & festive red bow
    c.fill_rect(23, 9, 25, 10, cr[6])
    c.set(22, 7, ink[0])
    c.set(26, 7, ink[0])
    c.set(21, 8, pk[3])        # rosy cheek
    c.set(27, 8, pk[3])
    c.hline(23, 25, 11, rd[3]) # red prize ribbon bow

    # --- FRONT-LEFT/CENTER ("C/D賞" Blind Mini-Boxes & Acrylic Stands, y=13..16) ---
    mini_prizes = [(7, tl[4], wh[6]), (12, yw[4], rd[3]), (18, og[4], wh[6]), (23, gr[4], yw[5])]
    for mx, mc, tc in mini_prizes:
        c.fill_rect(mx, 13, mx + 3, 16, mc)
        c.hline(mx, mx + 3, 13, tc)
        c.vline(mx + 3, 13, 16, ink[0])

    # --- FRONT-RIGHT (Iconic Red "くじ箱" Ticket Draw Box! x=32..41, y=6..16) ---
    c.stroke_rect(32, 6, 41, 16, rd[0])
    # 3/4 Top face of draw box (y=7..10: 4px top with dark round hand-slot hole!)
    c.fill_rect(33, 7, 40, 10, rd[4])
    c.hline(33, 40, 10, rd[5])
    c.fill_rect(35, 8, 38, 9, ink[0])  # round dark ticket draw hand-opening!
    # Front face of draw box (y=11..15) with white circle & gold star emblem
    c.fill_rect(33, 11, 40, 15, rd[3])
    c.fill_rect(35, 12, 38, 14, wh[6])
    c.fill_rect(36, 13, 37, 13, yw[4])
    # Tiny stack of folded paper kuji tickets beside the box (x=28..30, y=14..16)
    c.fill_rect(28, 14, 30, 16, wh[6])
    c.set(29, 15, bl[4])

    c.save("jp-j14-konbini-kuji-tbl")


# ==============================================================================
# 9. jp-j14-konbini-trash-3b (3x2 = 48x32, Class B)
#    Classic Japanese convenience-store triple-slot recycling bin labeled for
#    burnables, PET bottles and aluminum cans.
# ==============================================================================
def gen_konbini_trash_3b() -> None:
    c = Canvas(48, 32)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    rd, gr, bl, yw = P["red"], P["green"], P["blue"], P["yellow"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 29, 45, 30, asph[1])
    c.ground_shadow(44, 9, 45, 29, asph[1])

    # --- Class B Slim Raised Classification Backboard (x=3..43, y=3..7) ---
    c.fill_rect(3, 3, 43, 28, st[1])
    # Slim 2px top edge of backboard (y=3..4)
    c.hline(4, 42, 3, cw[4])
    c.hline(4, 42, 4, wh[6])

    # 3 Color-Coded Sorting Header Badges (y=5..7):
    # Left: Red (Burnables / 燃えるゴミ), Center: Green (PET / ペットボトル), Right: Blue (Cans / かん・びん)
    c.fill_rect(4, 5, 16, 7, rd[3])
    c.fill_rect(17, 5, 29, 7, gr[3])
    c.fill_rect(30, 5, 42, 7, bl[3])
    for hx in (7, 10, 13, 20, 23, 26, 33, 36, 39):
        c.set(hx, 6, wh[6])

    # --- Deep 3/4 Top Lid Deck (y=8..15: 8px deep rectangular top surface!) ---
    c.fill_rect(4, 8, 42, 15, cw[4])
    c.hline(4, 42, 8, cw[3])
    c.vline(16, 8, 15, st[3])  # compartment seam 1
    c.vline(29, 8, 15, st[3])  # compartment seam 2
    c.hline(4, 42, 15, wh[6])  # crisp front lid edge highlight

    # Compartment 1 Top (x=5..15): Rectangular swing-flap drop chute for burnables
    c.stroke_rect(6, 9, 14, 13, rd[3])
    c.fill_rect(7, 10, 13, 12, ku[0])
    c.hline(7, 13, 10, ku[2])  # recessed flap shadow

    # Compartment 2 Top (x=18..28): Twin circular PET-bottle recycling holes!
    for hx in (19, 24):
        c.fill_rect(hx, 9, hx + 3, 13, gr[3])
        c.fill_rect(hx + 1, 10, hx + 2, 12, ku[0])

    # Compartment 3 Top (x=31..41): Twin circular aluminum-can/bottle holes!
    for hx in (32, 37):
        c.fill_rect(hx, 9, hx + 3, 13, bl[3])
        c.fill_rect(hx + 1, 10, hx + 2, 12, ku[0])

    # --- Front Powder-Coated Steel Cabinet Doors (y=16..26) ---
    c.hline(4, 42, 16, st[3])  # under-lid shadow line
    doors = [
        (4, 15, rd[3], "burnable"),
        (17, 28, gr[3], "pet"),
        (30, 42, bl[3], "can"),
    ]
    for dx1, dx2, acc_c, kind in doors:
        c.fill_rect(dx1, 17, dx2, 26, cw[4])
        c.vline(dx1, 17, 26, cw[5])
        c.vline(dx2, 17, 26, cw[2])
        # Recessed door pull handle at top of door
        mid = (dx1 + dx2) // 2
        c.hline(mid - 1, mid + 1, 18, st[2])

        # Clean recycling pictogram decal panel on each front door (y=20..24)
        c.fill_rect(mid - 3, 20, mid + 3, 24, wh[6])
        c.hline(mid - 3, mid + 3, 20, acc_c)
        if kind == "burnable":
            # Tiny paper/cup trash icon
            c.fill_rect(mid - 1, 22, mid + 1, 23, rd[4])
            c.set(mid, 21, yw[4])
        elif kind == "pet":
            # Tiny green PET bottle silhouette
            c.set(mid, 21, gr[4])
            c.fill_rect(mid - 1, 22, mid + 1, 23, gr[3])
        else:
            # Tiny blue drink can & bottle pair
            c.vline(mid - 1, 22, 23, bl[4])
            c.vline(mid + 1, 21, 23, bl[3])

    # Dark charcoal recessed base kickplate (y=27)
    c.fill_rect(4, 27, 42, 27, ku[2])

    c.save("jp-j14-konbini-trash-3b")


# ==============================================================================
# 10. jp-j14-konbini-entry-mt (3x2 = 48x32, Class C)
#     Walkable ground decal of a dark charcoal-and-green ribbed rubber
#     Japanese convenience-store entrance welcome mat.
# ==============================================================================
def gen_konbini_entry_mt() -> None:
    c = Canvas(48, 32)
    asph, tm, md, gr = P["asphalt"], P["tarmac"], P["midori"], P["green"]
    cw = P["coolwhite"]

    # Flat walkable floor mat footprint (x=2..45, y=5..27) — zero box wall height!
    # Subtle 1px ground edge contact shadow on right/bottom
    c.hline(4, 46, 28, asph[0])
    c.vline(46, 7, 28, asph[0])

    # Outer beveled black-rubber safety ramp border (2px wide, top-left lit bevel)
    c.fill_rect(2, 5, 45, 27, asph[1])
    c.hline(2, 45, 5, tm[2])      # top rubber ramp highlight
    c.vline(2, 5, 27, tm[2])     # left rubber ramp highlight
    c.hline(3, 44, 6, tm[1])      # inner rubber bevel slope
    c.vline(3, 6, 26, tm[1])
    c.hline(3, 45, 27, asph[0])   # bottom rubber bevel shadow
    c.vline(45, 6, 27, asph[0])   # right rubber bevel shadow

    # Corner safety rubber miter marks
    for cx, cy in ((3, 6), (44, 6), (3, 26), (44, 26)):
        c.set(cx, cy, tm[3])

    # --- Inner Konbini Emerald-Green & Charcoal Ribbed Scraper Carpet (x=4..43, y=7..25) ---
    # Signature konbini green woven outer carpet border (2px wide)
    c.fill_rect(4, 7, 43, 25, md[2])
    c.stroke_rect(4, 7, 43, 25, gr[1])
    c.stroke_rect(5, 8, 42, 24, md[3])

    # Crisp emerald accent bands at top and bottom of inner field (y=9..10 and y=22..23)
    c.fill_rect(6, 9, 41, 10, gr[2])
    for rx in range(6, 42, 2):
        c.set(rx, 9, md[4])
    c.fill_rect(6, 22, 41, 23, gr[2])
    for rx in range(7, 42, 2):
        c.set(rx, 23, md[4])

    # Central dark charcoal ribbed dirt-scraper field (x=6..41, y=11..21)
    for y in range(11, 22):
        rib_base = tm[1] if y % 2 == 0 else asph[1]
        c.hline(6, 41, y, rib_base)
        # Subtle woven brush-tuft micro-ribs
        for x in range(6 + (y % 2), 42, 3):
            c.set(x, y, tm[2] if y % 2 == 0 else asph[2])

    # Clean woven muted-mint & silver-grey "WELCOME" pixel motif centered at x=10..38, y=14..18
    # Keeps low floor-friendly contrast while looking unmistakably like a konbini welcome mat!
    glyph_c = md[5]
    hi_c = cw[2]
    # W (x=10..14)
    c.vline(10, 14, 17, glyph_c)
    c.set(11, 18, glyph_c)
    c.vline(12, 15, 17, hi_c)
    c.set(13, 18, glyph_c)
    c.vline(14, 14, 17, glyph_c)
    # E (x=16..18)
    c.vline(16, 14, 18, glyph_c)
    c.hline(17, 18, 14, hi_c)
    c.set(17, 16, glyph_c)
    c.hline(17, 18, 18, glyph_c)
    # L (x=20..22)
    c.vline(20, 14, 18, glyph_c)
    c.hline(21, 22, 18, hi_c)
    # C (x=24..26)
    c.vline(24, 15, 17, glyph_c)
    c.hline(25, 26, 14, hi_c)
    c.hline(25, 26, 18, glyph_c)
    # O (x=28..30)
    c.stroke_rect(28, 14, 30, 18, glyph_c)
    c.set(29, 14, hi_c)
    # M (x=32..35)
    c.vline(32, 14, 18, glyph_c)
    c.set(33, 15, hi_c)
    c.set(34, 15, hi_c)
    c.vline(35, 14, 18, glyph_c)
    # E (x=37..39)
    c.vline(37, 14, 18, glyph_c)
    c.hline(38, 39, 14, hi_c)
    c.set(38, 16, glyph_c)
    c.hline(38, 39, 18, glyph_c)

    # Small konbini dual-stripe corner accents inside charcoal field (x=7, x=41)
    c.vline(7, 13, 19, md[3])
    c.vline(41, 13, 19, md[3])

    c.save("jp-j14-konbini-entry-mt")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-konbini-bento-ch", 4, 3, "A"),
    ("jp-j14-konbini-drink-wl", 4, 3, "A"),
    ("jp-j14-konbini-ice-chest", 4, 2, "B"),
    ("jp-j14-konbini-snack-gl", 4, 3, "A"),
    ("jp-j14-konbini-mag-rack", 4, 3, "A"),
    ("jp-j14-konbini-daily-rk", 3, 3, "A"),
    ("jp-j14-konbini-cig-wall", 3, 3, "A"),
    ("jp-j14-konbini-kuji-tbl", 3, 2, "B"),
    ("jp-j14-konbini-trash-3b", 3, 2, "B"),
    ("jp-j14-konbini-entry-mt", 3, 2, "C"),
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
        "J14 Konbini, Vending & Infra - Batch j14_b02 Shelving, Coolers, Bento & Magazines (4x QA + 1x | fable-city.json)",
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
    gen_konbini_bento_ch()
    gen_konbini_drink_wl()
    gen_konbini_ice_chest()
    gen_konbini_snack_gl()
    gen_konbini_mag_rack()
    gen_konbini_daily_rk()
    gen_konbini_cig_wall()
    gen_konbini_kuji_tbl()
    gen_konbini_trash_3b()
    gen_konbini_entry_mt()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
