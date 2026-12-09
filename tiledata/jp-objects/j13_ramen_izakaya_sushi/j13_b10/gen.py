#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b10
(일본 음식·술·식기 마이크로소품 10종 — all 32x16 px / 2x1 tiles, Class C)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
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

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if (x in (x1, x2)) and (y in (y1, y2)):
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# 1. jp-j13-tonkotsu-gyoza (32x16, 2x1, Class C)
# Steaming red-rimmed bowl of tonkotsu ramen with egg and naruto swirl beside
# a plate of crispy gyoza dumplings.
# ==============================================================================
def gen_tonkotsu_gyoza() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    mp = P["maple"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    cd = P["cedar"]
    wd = P["wood"]
    tl = P["tile"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(8.5, 13.5, 6.2, 1.8, pv[0], pv[1])
    c.shadow_rect(17, 11, 30, 13, pv[0], pv[1])

    # --- LEFT: Steaming Red-Rimmed Chuka Donburi Bowl of Tonkotsu Ramen (x=1..15, y=0..13) ---
    # 3/4 rounded front exterior & ceramic foot ring (kodai) of the ramen bowl (y=9..13)
    c.hline(5, 11, 13, kr[0])
    c.hline(6, 10, 13, rd[1])
    c.fill_rect(3, 10, 13, 12, kr[1])
    c.vline(2, 8, 10, kr[0])
    c.vline(14, 8, 10, kr[0])
    c.set(3, 12, kr[0])
    c.set(13, 12, kr[0])
    # Red-and-gold chuka fret motif along front exterior curve
    c.hline(4, 12, 11, rd[2])
    for gx in (5, 8, 11):
        c.set(gx, 11, yl[4])
    c.set(4, 10, kr[3])  # warm left highlight on black-lacquer exterior

    # 3/4 elliptical top bowl rim (cx=8.0, cy=6.0, rx=7.0, ry=3.8)
    c.fill_ellipse(8.0, 6.0, 7.1, 3.9, mp[0])
    c.fill_ellipse(8.0, 6.0, 6.2, 3.2, rd[3])
    # Warm top-left rim highlight on red-rimmed donburi
    c.hline(4, 10, 3, rd[4])
    c.set(3, 4, rd[5])
    c.set(2, 5, rd[4])
    c.hline(4, 12, 9, rd[2])

    # Rich milky creamy-gold tonkotsu pork-bone broth surface (y=4..8)
    c.fill_ellipse(8.0, 6.3, 5.3, 2.4, cr[4])
    c.fill_ellipse(7.8, 6.2, 4.5, 1.9, cr[5])
    # Golden noodle strands peeking in broth
    c.hline(6, 9, 7, yl[4])
    c.set(7, 8, yl[5])

    # Dark crisp nori seaweed square tucked into back-right rim (x=11..13, y=2..4)
    c.fill_rect(11, 2, 13, 4, fl[0])
    c.set(11, 2, fl[1])
    c.set(13, 4, kr[0])

    # Toppings inside tonkotsu bowl:
    # 1) Soft-boiled marinated ajitama egg half (x=3..6, y=5..7)
    c.fill_rect(3, 5, 6, 7, wh[6])
    c.set(3, 5, cd[4])  # soy-marinated edge
    c.set(6, 7, cr[5])
    c.set(4, 6, or_[4])  # jammy orange-gold yolk!
    c.set(5, 6, yl[5])

    # 2) Braised chashu pork slice (x=8..11, y=6..8)
    c.fill_rect(8, 6, 11, 7, pk[3])
    c.set(9, 6, cr[6])   # tender pork fat marbling
    c.set(10, 7, wd[3])  # seared char edge

    # 3) Iconic white-and-pink Narutomaki fishcake swirl (x=9..11, y=4..5)
    c.fill_rect(9, 4, 11, 5, wh[6])
    c.set(10, 4, pk[3])
    c.set(10, 5, rd[4])

    # 4) Fresh chopped green negi scallions (x=6..8, y=4..5)
    c.set(7, 5, gr[4])
    c.set(8, 5, fl[5])
    c.set(6, 5, fl[3])

    # Crisp rising steam wisps above hot broth (y=0..1)
    c.set(6, 1, wh[6])
    c.set(7, 0, cw[4])
    c.set(10, 1, cw[5])

    # --- RIGHT: Porcelain Plate of Crispy Pan-Fried Gyoza + Chopsticks (x=17..30, y=3..14) ---
    # Rectangular ceramic gyoza plate with soy-chili dipping corner (x=17..30, y=4..12)
    c.fill_rect(17, 4, 30, 10, wh[5])
    c.stroke_rect(17, 4, 30, 10, tl[2])
    c.hline(18, 29, 5, wh[6])
    c.vline(18, 5, 9, wh[6])
    # 1px front porcelain plate thickness lip (y=11)
    c.hline(17, 30, 11, cw[2])
    c.set(17, 11, tl[1])
    c.set(30, 11, tl[1])
    c.hline(18, 29, 10, cw[4])

    # Built-in dipping sauce well on right end of gyoza plate (x=27..29, y=5..8)
    c.fill_rect(27, 5, 29, 8, cw[3])
    c.fill_rect(27, 6, 28, 8, rd[1])  # dark soy sauce
    c.set(28, 6, or_[4])              # bright drop of rayu chili oil!

    # 3 Plump Crispy Golden-Seared Yaki-Gyoza Dumplings lined side-by-side (x=18..26, y=5..9)
    for gx in (18, 21, 24):
        # Crispy golden-brown pan-seared flat crust (hane)
        c.vline(gx, 5, 8, or_[3])
        c.vline(gx + 1, 5, 8, yl[4])
        c.set(gx, 6, cd[4])
        c.set(gx + 1, 5, yl[5])
        # Plump pleated white-cream dumpling wrapper belly
        c.vline(gx + 2, 5, 9, cr[6])
        c.set(gx + 2, 9, cr[4])
        c.set(gx + 1, 9, wd[2])

    # Wooden Waribashi Chopsticks on a tiny vermilion ceramic hashioki rest in front (y=13..14)
    c.fill_rect(19, 13, 20, 14, rd[3])
    c.set(19, 13, rd[4])
    c.hline(17, 29, 13, cr[6])
    c.hline(17, 29, 14, cd[4])
    c.set(20, 13, rd[4])  # red rest visible cleanly under/beside sticks

    c.save("jp-j13-tonkotsu-gyoza")


# ==============================================================================
# 2. jp-j13-sushi-geta-set (32x16, 2x1, Class C)
# Wooden geta sushi board topped with vibrant tuna, salmon, shrimp and tamago
# nigiri beside soy dish and green teacup.
# ==============================================================================
def gen_sushi_geta_set() -> None:
    c = Canvas(32, 16)
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    kr = P["kuro"]
    tl = P["tile"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadows under geta feet, soy dish & teacup
    c.shadow_rect(2, 13, 20, 15, pv[0], pv[1])
    c.shadow_oval(27.5, 9.8, 3.2, 1.4, pv[0], pv[1])
    c.shadow_rect(22, 13, 27, 15, pv[0], pv[1])

    # --- LEFT: Pale Hinoki Wooden Sushi-Geta Board with Two Raised Foot Blocks (x=1..20, y=3..14) ---
    # Two vertical wooden geta legs (ashida) underneath board (y=12..14)
    for lx in (3, 16):
        c.fill_rect(lx, 12, lx + 2, 14, cd[4])
        c.vline(lx, 12, 14, wd[1])
        c.vline(lx + 2, 12, 14, wd[2])
        c.set(lx + 1, 13, cd[5])

    # Top 3/4 rectangular hinoki cypress plank (x=1..20, y=4..10) + 1px front plank bevel (y=11) + eave (y=12)
    c.fill_rect(1, 4, 20, 10, cd[6])
    c.stroke_rect(1, 4, 20, 10, wd[2])
    c.hline(2, 19, 5, cr[6])  # bright top-left hinoki edge highlight
    # Subtle natural cypress wood grain streaks
    for gx in (5, 11, 17):
        c.hline(gx, gx + 2, 7, cd[5])
    c.hline(1, 20, 11, cd[4])
    c.set(1, 11, wd[1])
    c.set(20, 11, wd[1])
    c.hline(2, 19, 12, wd[0])

    # Crisp green baran grass divider leaf behind sushi row (x=3..18, y=4..5)
    for bx in (4, 6, 9, 13, 16):
        c.set(bx, 4, gr[3])
        c.set(bx + 1, 5, fl[5])

    # Four Vibrant Edomae Nigiri Pieces (each showing plump white shari rice under glossy neta!)
    # 1) Maguro (Ruby Tuna Nigiri, x=3..5, y=4..9)
    c.fill_rect(3, 7, 5, 9, wh[6])     # shari rice base
    c.set(5, 9, cw[4])
    c.fill_rect(3, 4, 5, 7, rd[3])     # ruby tuna slice
    c.set(3, 4, rd[4])                 # glossy tuna specular
    c.set(4, 5, rd[4])
    c.set(5, 7, rd[1])

    # 2) Sake (Marbled Coral-Orange Salmon Nigiri, x=7..9, y=4..9)
    c.fill_rect(7, 7, 9, 9, wh[6])
    c.set(9, 9, cw[4])
    c.fill_rect(7, 4, 9, 7, or_[4])
    c.set(7, 4, or_[5])
    c.set(8, 5, cr[6])                 # white salmon fat marbling stripe!
    c.set(7, 6, cr[6])
    c.set(9, 7, or_[3])

    # 3) Ebi (Cooked Shrimp Nigiri with Red Tail Tip, x=11..13, y=4..9)
    c.fill_rect(11, 7, 13, 9, wh[6])
    c.set(13, 9, cw[4])
    c.fill_rect(11, 4, 13, 7, pk[4])
    c.set(11, 4, or_[4])
    c.set(12, 5, wh[6])                # shrimp segment band
    c.set(13, 6, or_[4])
    c.set(13, 4, rd[3])                # bright red ebi tail fan!

    # 4) Tamago (Golden Egg Omelet Nigiri with Nori Belt, x=15..18, y=4..9)
    c.fill_rect(15, 7, 17, 9, wh[6])
    c.fill_rect(15, 4, 18, 7, yl[5])
    c.hline(15, 18, 7, yl[4])
    c.vline(16, 4, 8, kr[0])           # crisp black nori seaweed belt!
    c.set(16, 5, fl[0])

    # Tiny mound of pale pink pickled gari ginger & green wasabi dab at front-left (x=2, y=8..9)
    c.set(2, 8, fl[5])                 # wasabi dot
    c.set(2, 9, pk[5])                 # pink gari ginger
    c.set(3, 9, pk[4])

    # --- TOP-RIGHT: Ceramic Yunomi Teacup of Steaming Green Agari Tea (x=25..30, y=1..9) ---
    c.set(27, 0, cw[5])                # subtle steam wisp
    # Cylindrical ribbed ceramic cup body (x=25..30, y=4..9)
    c.fill_rect(25, 4, 30, 9, cr[4])
    c.vline(25, 4, 9, tl[1])
    c.vline(30, 4, 9, tl[1])
    c.vline(26, 4, 8, cr[6])           # left ceramic highlight
    c.hline(26, 29, 7, tl[3])          # indigo-celadon potter's stripe
    c.hline(26, 29, 9, tl[1])
    # 3/4 elliptical teacup rim & vivid green matcha-sencha tea (y=2..4)
    c.fill_ellipse(27.5, 3.0, 2.8, 1.5, tl[1])
    c.fill_ellipse(27.5, 3.0, 2.1, 1.0, gr[4])
    c.set(27, 3, fl[5])
    c.hline(26, 29, 2, cr[6])

    # --- BOTTOM-RIGHT: Square Dark Ceramic Shoyuzara Soy Sauce Dish (x=22..27, y=10..14) ---
    c.fill_rect(22, 10, 27, 13, kr[2])
    c.stroke_rect(22, 10, 27, 13, kr[0])
    c.hline(23, 26, 10, st[4])         # glazed ceramic rim catchlight
    c.fill_rect(23, 11, 26, 12, rd[0]) # glossy dark soy sauce well
    c.set(23, 11, rd[2])
    c.set(24, 11, or_[3])              # amber soy reflection

    c.save("jp-j13-sushi-geta-set")


# ==============================================================================
# 3. jp-j13-yakitori-beer-mg (32x16, 2x1, Class C)
# Plate of glazed chicken yakitori skewers beside a frothy golden glass beer mug
# and green edamame bowl.
# ==============================================================================
def gen_yakitori_beer_mg() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    gr = P["green"]
    fl = P["foliage"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(1, 12, 13, 14, pv[0], pv[1])
    c.shadow_oval(18.5, 13.8, 4.3, 1.5, pv[0], pv[1])
    c.shadow_oval(27.5, 13.5, 3.6, 1.4, pv[0], pv[1])

    # --- LEFT: Dark Stoneware Plate of 3 Tare-Glazed Chicken Yakitori Skewers (x=1..14, y=4..13) ---
    c.fill_rect(1, 5, 12, 11, kr[2])
    c.stroke_rect(1, 5, 12, 11, kr[0])
    c.hline(2, 11, 5, kr[4])           # top ceramic bevel glint
    c.vline(1, 5, 11, kr[3])
    c.hline(1, 12, 12, kr[0])          # 1px front plate base thickness
    c.hline(2, 11, 12, kr[1])

    # 3 Savory Negima & Tsukune Yakitori Skewers with bamboo handles extending right (y=6, 8, 10)
    for idx_s, sy in enumerate((6, 8, 10)):
        # Pale bamboo kushi skewer stick protruding right (x=11..14)
        c.hline(11, 14, sy, cr[6] if idx_s != 2 else cd[5])
        if idx_s in (0, 2):
            # Negima skewer: glazed charred chicken thigh chunks alternating with bright green negi leek!
            c.set(3, sy, or_[3])
            c.set(4, sy, yl[5])        # glossy sweet-soy tare highlight!
            c.set(5, sy, gr[4])        # grilled green Tokyo scallion segment
            c.set(6, sy, fl[5])
            c.set(7, sy, or_[4])
            c.set(8, sy, wd[2])        # binchotan charcoal sear mark
            c.set(9, sy, or_[3])
            c.set(10, sy, yl[4])
        else:
            # Middle skewer: 3 plump glazed Tsukune chicken meatballs
            for mx in (3, 6, 9):
                c.set(mx, sy, or_[4])
                c.set(mx + 1, sy, rd[3])
                c.set(mx, sy - 1, yl[5])

    # Tiny bright yellow lemon wedge garnish on front-left corner of plate (x=2..3, y=10..11)
    c.set(2, 10, yl[5])
    c.set(3, 11, yl[4])
    c.set(2, 11, wh[6])

    # --- CENTER: Frothy Golden Draft Beer Mug / Nama-Biiru Jokki (x=15..23, y=1..14) ---
    # Sturdy clear glass D-handle on right side of mug (x=22..23, y=5..11)
    c.vline(23, 6, 10, gl[3])
    c.set(22, 5, cw[5])
    c.set(23, 5, gl[2])
    c.set(22, 11, gl[3])
    c.vline(22, 6, 10, TRANSPARENT)
    c.set(23, 7, wh[6])                # glass handle glint

    # Mug heavy glass base & cylinder body (x=15..21, y=4..13)
    c.fill_rect(15, 4, 21, 12, yl[4])
    c.vline(15, 4, 13, gl[2])
    c.vline(21, 4, 13, wd[2])
    # Glowing golden draft lager gradient + vertical faceted glass flutes + rising bubbles!
    c.vline(16, 5, 12, wh[6])          # crisp left glass refraction column
    c.vline(17, 5, 12, yl[5])          # bright sunlit golden pilsner
    c.vline(18, 5, 12, yl[4])
    c.vline(19, 5, 12, or_[4])         # rich amber core
    c.vline(20, 5, 12, or_[3])
    c.set(18, 8, wh[6])                # tiny rising carbonation bubble
    c.set(19, 10, cr[6])
    # Thick clear glass mug bottom (y=12..13)
    c.hline(16, 20, 12, cw[4])
    c.hline(16, 20, 13, gl[4])
    c.set(16, 13, wh[6])

    # Creamy billowing 3/4 elliptical white beer foam crown (x=15..21, y=1..4 -> 4px deep cap!)
    c.fill_ellipse(18.0, 2.6, 3.4, 1.8, cw[4])
    c.fill_ellipse(18.0, 2.3, 3.1, 1.5, wh[6])
    c.set(17, 1, wh[6])
    c.set(19, 1, cr[6])
    c.set(18, 5, wh[6])                # cute foam drip over front glass lip!

    # --- RIGHT: Small Wooden Bowl Brimming with Bright Green Salted Edamame (x=24..30, y=6..13) ---
    # 3/4 round wooden/lacquer bowl belly (x=24..30, y=9..13)
    c.hline(26, 29, 13, wd[0])
    c.fill_rect(25, 10, 29, 12, wd[2])
    c.vline(24, 8, 11, wd[1])
    c.vline(30, 8, 11, wd[0])
    c.set(25, 10, cd[4])               # warm wood highlight
    c.set(26, 11, rd[2])               # red-brown lacquer sheen

    # Mound of plump emerald edamame soybean pods piled above rim (x=24..30, y=6..9)
    c.fill_ellipse(27.2, 8.2, 3.1, 1.9, fl[3])
    for ex, ey, ecol in (
        (25, 8, gr[4]), (26, 7, fl[5]), (27, 7, fl[6]),
        (28, 8, gr[4]), (29, 8, fl[4]), (26, 9, fl[5]),
        (27, 9, gr[5]), (28, 6, fl[5]), (27, 8, wh[6]),  # sea-salt crystal glint!
    ):
        c.set(ex, ey, ecol)

    c.save("jp-j13-yakitori-beer-mg")


# ==============================================================================
# 4. jp-j13-katsudon-miso-tr (32x16, 2x1, Class C)
# Lacquer tray holding a hearty golden pork katsudon bowl, black-red miso soup
# bowl and yellow takuan pickles.
# ==============================================================================
def gen_katsudon_miso_tr() -> None:
    c = Canvas(32, 16)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    tl = P["tile"]
    gr = P["green"]
    fl = P["foliage"]
    pv = P["pavement"]

    # Ground contact shadow under rectangular teishoku lacquer tray
    c.shadow_rect(1, 12, 30, 15, pv[0], pv[1])

    # --- Rectangular Dark-Wood & Vermilion Teishoku Lacquer Tray / Obon (x=1..30, y=4..13) ---
    c.fill_rect(1, 4, 30, 12, dw[2])
    c.stroke_rect(1, 4, 30, 12, dw[0])
    # Raised vermilion-lacquer inner border trim + 1px front vertical tray wall (y=13)
    c.hline(2, 29, 4, rd[2])
    c.vline(2, 4, 11, rd[2])
    c.vline(29, 4, 11, rd[1])
    c.hline(2, 29, 12, rd[3])          # bright front tray lip
    c.hline(1, 30, 13, dw[1])          # front vertical wall thickness
    c.set(1, 13, dw[0])
    c.set(30, 13, dw[0])

    # --- LEFT ON TRAY: Hearty Porcelain Katsudon Donburi Bowl (x=3..15, y=1..11) ---
    # Smoothly tapered 3/4 rounded porcelain bowl exterior (y=7..11) with cobalt-blue band
    c.hline(6, 12, 11, tl[1])          # ceramic foot ring (kodai)
    c.hline(7, 11, 11, cw[3])
    c.hline(5, 13, 10, wh[5])
    c.set(5, 10, tl[2])
    c.set(13, 10, tl[1])
    c.fill_rect(4, 7, 14, 9, wh[5])
    c.vline(4, 7, 9, tl[2])
    c.vline(14, 7, 9, tl[1])
    c.hline(5, 13, 9, bl[3])           # classic cobalt-blue donburi stripe
    c.set(5, 8, wh[6])
    c.set(6, 8, wh[6])

    # Wide 3/4 bowl opening (cx=9.0, cy=5.0, rx=6.0, ry=3.2)
    c.fill_ellipse(9.0, 5.0, 6.1, 3.4, tl[2])
    c.fill_ellipse(9.0, 5.0, 5.3, 2.7, wh[6])  # fluffy white rice & porcelain rim
    # Simmered golden egg-and-dashi onion bed (y=3..7)
    c.fill_ellipse(9.0, 5.1, 4.6, 2.2, yl[4])
    c.hline(6, 12, 4, yl[5])
    c.set(5, 5, wh[6])                 # steamed white rice peeking on left

    # Sliced Crispy Golden Breaded Tonkatsu Pork Cutlet Strips across the center (x=6..12, y=3..7)
    for kx in (6, 8, 10, 12):
        c.vline(kx, 4, 6, or_[4])
        c.set(kx, 4, cd[6])            # crispy panko highlight
        c.set(kx, 6, or_[3])
    for sx in (7, 9, 11):
        c.vline(sx, 4, 6, wd[3])       # savory cutlet slice gap & soy-dashi glaze
        c.set(sx, 3, yl[5])            # soft golden egg ribbons over katsu
    # Fresh green mitsuba leaf garnish right on top of the katsudon!
    c.set(9, 5, gr[4])
    c.set(10, 5, fl[5])

    # --- TOP-RIGHT ON TRAY: Black-and-Red Lacquer Miso Soup Bowl (x=17..24, y=2..9) ---
    # Glossy black lacquer exterior belly (y=6..9)
    c.hline(19, 22, 9, kr[0])
    c.fill_rect(18, 6, 23, 8, kr[1])
    c.set(18, 7, kr[3])                # lacquer specular sheen
    # 3/4 round red-lined soup rim & warm miso broth (cx=20.5, cy=4.5, rx=3.6, ry=2.2)
    c.fill_ellipse(20.5, 4.5, 3.7, 2.3, kr[0])
    c.fill_ellipse(20.5, 4.5, 3.0, 1.7, rd[3])  # red inner lacquer rim
    c.fill_ellipse(20.5, 4.7, 2.4, 1.2, cd[5])  # warm golden-tan miso soup!
    c.set(19, 5, wh[6])                # tiny white silken tofu cube
    c.set(21, 4, fl[2])                # dark green wakame seaweed
    c.set(22, 5, gr[5])                # scallion ring

    # --- RIGHT ON TRAY: Small White Dish of Sunny Yellow Takuan Pickles (x=25..29, y=6..10) ---
    c.fill_rect(25, 6, 28, 10, wh[5])
    c.stroke_rect(25, 6, 28, 10, cw[2])
    c.set(26, 6, wh[6])
    # Two bright yellow half-moon takuan daikon slices!
    c.fill_rect(26, 7, 27, 8, yl[5])
    c.set(27, 9, yl[4])
    c.set(26, 9, yl[5])

    # Wooden chopsticks resting horizontally along front-right of tray (x=17..27, y=11)
    c.hline(17, 27, 11, cr[6])
    c.set(16, 11, rd[4])               # tiny red chopstick rest

    c.save("jp-j13-katsudon-miso-tr")


# ==============================================================================
# 5. jp-j13-okonomi-tako-pl (32x16, 2x1, Class C)
# Sauced-and-mayo okonomiyaki pancake beside a wooden boat tray of six hot
# takoyaki octopus balls.
# ==============================================================================
def gen_okonomi_tako_pl() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    ch = P["cha"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(8.0, 13.5, 6.6, 1.8, pv[0], pv[1])
    c.shadow_oval(23.5, 13.5, 6.8, 1.7, pv[0], pv[1])

    # --- LEFT: Sizzling Cast-Iron Round Teppan Plate with Osaka Okonomiyaki (x=1..15, y=2..13) ---
    # 3/4 round black cast-iron teppan plate + 1px front iron rim (y=12..13)
    c.fill_ellipse(8.0, 8.2, 6.8, 4.6, kr[0])
    c.fill_ellipse(8.0, 7.8, 6.2, 4.0, kr[2])
    c.hline(4, 12, 12, kr[3])          # metallic iron front rim highlight

    # Plump golden-cabbage savory okonomiyaki pancake (cx=8.0, cy=7.4, rx=5.3, ry=3.3)
    c.fill_ellipse(8.0, 7.6, 5.3, 3.3, or_[3])
    c.fill_ellipse(8.0, 7.3, 5.0, 2.9, yl[4])   # golden seared batter edge peeking!
    # Glossy rich dark-brown okonomi sauce coat on top
    c.fill_ellipse(8.0, 7.0, 4.5, 2.4, wd[1])
    c.fill_ellipse(7.8, 6.9, 4.0, 2.0, wd[2])

    # Iconic crisp white Kewpie mayonnaise zig-zag stripes across the dark sauce!
    for mx in (5, 7, 9, 11):
        c.vline(mx, 6, 8, cr[6])
        c.set(mx, 6 if (mx % 4 == 1) else 8, wh[6])
    c.set(6, 7, wh[6])
    c.set(10, 7, wh[6])

    # Green aonori seaweed flecks & amber katsuobushi bonito curls
    c.set(6, 5, gr[4])
    c.set(8, 8, fl[5])
    c.set(10, 5, gr[4])
    c.set(8, 6, cd[6])                 # dancing bonito flake curl
    c.set(7, 8, pk[4])                 # pickled red beni-shoga ginger dot!

    # Mini stainless metal hera/kote spatula resting on upper-left edge (x=1..4, y=2..4)
    c.fill_rect(3, 3, 4, 4, cw[5])     # shiny steel spatula blade
    c.line(1, 2, 2, 3, rd[3])          # red/wood mini handle

    # --- RIGHT: Wooden Boat Tray (Fune) of 6 Hot Takoyaki Octopus Balls (x=16..30, y=3..13) ---
    # Curved pine-wood fune boat hull (pointed prow at x=16 & stern at x=30, y=5..13)
    c.fill_ellipse(23.2, 8.8, 7.2, 3.9, wd[1])
    c.set(16, 8, wd[1])
    c.set(30, 8, wd[1])
    c.set(16, 9, cd[4])
    c.set(30, 9, cd[4])
    # Front curved pine boat plank thickness (y=11..12)
    c.hline(18, 28, 11, cd[5])
    c.hline(19, 27, 12, cd[4])
    # Pale hinoki/pine boat interior cavity (x=17..29, y=5..10)
    c.fill_ellipse(23.2, 8.0, 6.2, 2.9, cd[6])
    c.hline(18, 28, 6, cr[6])

    # 6 Plump Golden Takoyaki Balls arranged in 2 rows x 3 columns!
    # Back row: cx = 19, 23, 27 at y=5..7
    # Front row: cx = 19, 23, 27 at y=8..10
    for ry_top in (5, 8):
        for bx in (18, 22, 26):
            # 3x3 round golden-fried octopus ball
            c.fill_rect(bx, ry_top, bx + 2, ry_top + 2, or_[4])
            c.set(bx, ry_top, yl[5])           # warm golden batter highlight
            c.set(bx + 2, ry_top + 2, cd[4])   # lower curve shade
            # Glossy dark takoyaki sauce cap + mayo dot + green aonori fleck!
            c.hline(bx, bx + 1, ry_top, wd[1])
            c.set(bx + 1, ry_top, cr[6])       # creamy mayo drizzle dot
            c.set(bx + 2, ry_top + 1, gr[4])   # green aonori speck

    # Tiny birch toothpick stuck upright into the right-front takoyaki ball (x=28..29, y=3..5)
    c.line(27, 5, 29, 3, wh[6])

    c.save("jp-j13-okonomi-tako-pl")


# ==============================================================================
# 6. jp-j13-sake-tokkuri-cup (32x16, 2x1, Class C)
# Ceramic white-blue sake tokkuri flask, tiny ochoko cup and a steaming skewered
# oden plate.
# ==============================================================================
def gen_sake_tokkuri_cup() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["tile"]
    gl = P["glass"]
    st = P["steel"]
    ib = P["ibushi"]
    cd = P["cedar"]
    wd = P["wood"]
    or_ = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(5.5, 13.5, 3.8, 1.5, pv[0], pv[1])
    c.shadow_oval(11.0, 13.5, 2.6, 1.2, pv[0], pv[1])
    c.shadow_rect(15, 12, 29, 14, pv[0], pv[1])

    # --- LEFT: White-and-Cobalt Porcelain Sake Tokkuri Carafe (x=2..8, y=1..13) ---
    # Gracefully rounded bulbous porcelain gourd belly (x=2..8, y=6..13)
    c.hline(4, 6, 13, tl[1])
    c.hline(3, 7, 12, cw[3])
    c.set(3, 12, tl[2])
    c.set(7, 12, tl[1])
    c.fill_rect(2, 7, 8, 11, cw[4])
    c.vline(2, 8, 11, tl[2])
    c.vline(8, 8, 11, tl[1])
    c.set(2, 7, TRANSPARENT)
    c.set(8, 7, TRANSPARENT)
    c.set(3, 7, tl[2])
    c.set(7, 7, tl[1])
    c.hline(3, 7, 6, cw[5])
    c.set(3, 6, tl[2])
    c.set(7, 6, tl[2])
    # Left ceramic specular highlight & right shadow
    c.vline(3, 8, 11, wh[6])
    c.vline(4, 6, 11, wh[6])
    c.vline(5, 6, 11, wh[5])
    c.vline(7, 8, 11, cw[2])
    # Classic twin cobalt-blue brush bands around the white tokkuri belly (y=8, y=10)
    c.hline(3, 7, 8, bl[3])
    c.set(3, 8, bl[4])
    c.hline(3, 7, 10, nv[3])
    c.set(3, 10, bl[3])

    # Pinched slender neck (x=4..6, y=3..5) & flared 3/4 pouring mouth (x=3..7, y=1..2)
    c.fill_rect(4, 3, 6, 5, cw[3])
    c.vline(4, 3, 5, wh[6])
    c.vline(6, 3, 5, tl[2])
    c.hline(4, 6, 1, wh[6])
    c.hline(3, 7, 2, cw[4])
    c.set(5, 1, tl[1])                 # dark inner flask aperture
    c.set(3, 2, tl[2])
    c.set(7, 2, tl[2])

    # --- CENTER-LEFT: Tiny Matching White-and-Blue Ochoko Sake Cup (x=9..13, y=9..13) ---
    c.fill_rect(9, 10, 13, 12, wh[6])
    c.vline(9, 10, 12, tl[2])
    c.vline(13, 10, 12, tl[1])
    c.hline(10, 12, 13, tl[1])
    c.hline(10, 12, 11, bl[3])         # cobalt ring on cup exterior
    # 3/4 cup rim filled with clear shimmering nihonshu sake & blue janome bottom ring!
    c.hline(10, 12, 9, wh[6])
    c.hline(10, 12, 10, gl[6])
    c.set(11, 10, bl[4])

    # --- RIGHT: Steaming Glazed Stoneware Plate of Skewered Oden Trio (x=14..30, y=1..13) ---
    # Rising hot dashi steam wisps (y=1..2)
    c.set(19, 1, wh[6])
    c.set(20, 0, cw[4])
    c.set(25, 2, cw[5])

    # Warm stoneware oval-rectangular deep oden dish (x=14..29, y=4..12) + 1px front base (y=13)
    c.fill_rect(14, 4, 29, 11, cr[4])
    c.stroke_rect(14, 4, 29, 11, wd[2])
    c.hline(15, 28, 4, cr[6])
    c.hline(15, 28, 12, wd[2])
    c.hline(15, 28, 11, cd[5])
    # Golden-amber simmering dashi broth pool inside plate (x=15..28, y=5..10)
    c.fill_rect(15, 5, 28, 10, cd[4])
    c.hline(16, 27, 5, wd[3])

    # Skewered Oden Trio inside broth + bamboo skewer tips emerging right (x=28..30):
    # 1) Thick round dashi-braised Daikon radish slice (x=16..19, y=6..9)
    c.fill_rect(16, 6, 19, 9, cr[5])
    c.set(16, 6, cr[6])
    c.set(17, 7, yl[5])
    c.set(19, 9, cd[5])

    # 2) Grey triangle Konnyaku jelly cake on skewer (x=20..23, y=5..9)
    c.vline(20, 7, 9, ib[4])
    c.vline(21, 6, 9, ib[5])
    c.vline(22, 5, 9, ib[3])
    c.set(21, 7, ib[2])                # classic scored konnyaku cross-hatch dot

    # 3) Toasted tubular Chikuwa fishcake on bamboo skewer (x=24..27, y=6..9)
    c.fill_rect(24, 6, 27, 9, or_[4])
    c.hline(24, 27, 6, yl[5])          # golden roasted chikuwa center
    c.vline(24, 6, 9, wh[6])           # white fishcake ring end
    c.set(24, 7, wd[2])                # hollow chikuwa center hole!
    c.hline(28, 30, 7, cr[6])          # bamboo oden skewer handle jutting right!
    c.hline(28, 30, 9, cd[6])          # second skewer tip

    # Bright yellow dab of Karashi hot mustard perched on front-left rim of plate!
    c.set(15, 10, yl[5])
    c.set(16, 10, yl[4])

    c.save("jp-j13-sake-tokkuri-cup")


# ==============================================================================
# 7. jp-j13-bento-box-tea (32x16, 2x1, Class C)
# Open compartmentalized Japanese makunouchi bento lunchbox with rice, salmon
# and veggies beside a green bottled tea.
# ==============================================================================
def gen_bento_box_tea() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    fl = P["foliage"]
    pk = P["pink"]
    st = P["steel"]
    gl = P["glass"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(1, 12, 22, 15, pv[0], pv[1])
    c.shadow_oval(27.0, 13.8, 3.2, 1.4, pv[0], pv[1])

    # --- LEFT: Open Compartmentalized Black-and-Red Makunouchi Bento Box (x=1..22, y=3..13) ---
    # Outer black-lacquer bento box frame (3/4 top x=1..22, y=3..11 + 2px front wall y=12..13)
    c.fill_rect(1, 3, 22, 13, kr[1])
    c.stroke_rect(1, 3, 22, 11, kr[0])
    # Glossy vermilion-red inner lacquer rim & T-shaped compartment dividers!
    c.stroke_rect(2, 4, 21, 10, rd[3])
    c.vline(11, 4, 10, rd[3])          # vertical central divider
    c.hline(12, 21, 7, rd[2])          # horizontal right-side divider
    # Front vertical black-lacquer bento box wall (y=12..13) with gold/red accent stripe
    c.hline(2, 21, 11, rd[4])          # bright front top bezel
    c.hline(2, 21, 12, kr[2])
    c.hline(1, 22, 13, kr[0])

    # Compartment 1 (Left, x=3..10, y=5..9): Fluffy White Hinomaru Steamed Rice + Red Umeboshi!
    c.fill_rect(3, 5, 10, 9, wh[6])
    # Subtle rice grain texture & black sesame seeds (gomashio)
    for rx, ry in ((4, 6), (9, 5), (4, 9), (9, 8)):
        c.set(rx, ry, cw[4])
    c.set(5, 8, kr[1])
    c.set(8, 6, kr[1])
    # Iconic ruby-red pickled Umeboshi plum right in the center of the white rice!
    c.fill_rect(6, 6, 7, 7, rd[3])
    c.set(6, 6, rd[4])

    # Compartment 2 (Top-Right, x=12..20, y=5..6): Grilled Orange Salmon & Golden Tamagoyaki!
    # Diagonal fillet of grilled shiozake salmon (x=12..16, y=5..6)
    c.fill_rect(12, 5, 16, 6, or_[4])
    c.set(12, 5, or_[5])
    c.set(14, 5, cr[6])                # salmon flake highlight
    c.set(16, 6, st[3])                # crispy silver salmon skin corner!
    # Golden rolled tamagoyaki omelet (x=17..20, y=5..6)
    c.fill_rect(17, 5, 20, 6, yl[5])
    c.set(18, 6, yl[3])
    c.set(20, 6, or_[3])

    # Compartment 3 (Bottom-Right, x=12..20, y=8..9): Green Broccoli, Simmered Carrot & Pickles!
    c.fill_rect(12, 8, 14, 9, gr[3])   # fresh green broccoli florets
    c.set(12, 8, fl[5])
    c.set(13, 9, fl[4])
    c.fill_rect(15, 8, 17, 9, or_[4])  # simmered carrot & renkon
    c.set(17, 8, cr[6])
    c.fill_rect(18, 8, 20, 9, pk[3])   # Kyoto pink shibazuke pickles / kamaboko
    c.set(19, 8, pk[5])

    # --- RIGHT: Japanese Bottled Green Tea PET Bottle / Ryokucha (x=24..29, y=1..13) ---
    # Bright green screw cap (x=26..27, y=1..2)
    c.fill_rect(26, 1, 27, 2, gr[4])
    c.set(26, 1, fl[6])
    # Clear bottle neck & angled shoulder (x=25..28, y=3..4)
    c.hline(26, 27, 3, gl[6])
    c.hline(25, 28, 4, fl[4])
    c.set(25, 4, wh[6])
    # Cylindrical PET bottle body (x=24..29, y=5..13)
    c.fill_rect(24, 5, 29, 12, fl[3])
    c.vline(24, 5, 12, gr[0])
    c.vline(29, 5, 12, gr[0])
    c.hline(25, 28, 13, gr[0])
    # Brewed green tea liquid visible above & below label
    c.vline(25, 5, 12, fl[5])          # bright left refraction highlight
    c.vline(28, 5, 12, gr[1])          # deep tea shadow on right
    # Crisp Japanese green-and-white Ocha wrapper label around middle (x=25..28, y=7..10)
    c.fill_rect(25, 7, 28, 10, fl[6])
    c.vline(26, 7, 10, wh[6])
    c.set(27, 8, gr[2])                # vertical kanji tea calligraphy mark
    c.set(27, 9, gr[3])
    c.set(25, 8, yl[5])                # gold tea-leaf crest dot

    c.save("jp-j13-bento-box-tea")


# ==============================================================================
# 8. jp-j13-onigiri-karaage (32x16, 2x1, Class C)
# Two crisp nori-wrapped triangular onigiri rice balls beside golden fried
# karaage chicken and yellow tamagoyaki.
# ==============================================================================
def gen_onigiri_karaage() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    sw = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]
    kr = P["kuro"]
    fl = P["foliage"]
    gr = P["green"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow under woven bamboo platter
    c.shadow_rect(1, 12, 30, 15, pv[0], pv[1])

    # --- Woven Bamboo / Cedar Rectangular Platter with Fresh Green Bamboo Leaf (x=1..30, y=4..13) ---
    c.fill_rect(1, 4, 30, 12, sw[4])
    c.stroke_rect(1, 4, 30, 12, wd[2])
    # Subtle woven bamboo basket texture
    for by in range(5, 12):
        for bx in range(2, 30):
            if (bx + by) % 2 == 0:
                c.set(bx, by, sw[5] if by < 8 else sw[3])
    c.hline(2, 29, 4, cr[5])           # top-left bamboo rim highlight
    c.hline(2, 29, 12, cd[5])          # front top bevel
    c.hline(1, 30, 13, cd[3])          # 1px front vertical bamboo frame
    c.set(1, 13, wd[1])
    c.set(30, 13, wd[1])

    # Fresh green sasa bamboo leaf liner running diagonally across the platter (x=4..28, y=5..11)
    c.fill_rect(14, 5, 27, 11, gr[2])
    c.hline(15, 26, 6, gr[3])
    c.hline(16, 25, 10, gr[3])

    def draw_onigiri(cx_o: int, y_top: int, topping_col: RGBA) -> None:
        """Draws a plump 3/4 triangular Japanese white-rice onigiri wrapped in dark crisp nori."""
        # Rounded triangle rows (7 rows tall: widths 3, 5, 7, 7, 9, 9, 7)
        spans = [
            (cx_o - 1, cx_o + 1),
            (cx_o - 2, cx_o + 2),
            (cx_o - 3, cx_o + 3),
            (cx_o - 3, cx_o + 3),
            (cx_o - 4, cx_o + 4),
            (cx_o - 4, cx_o + 4),
            (cx_o - 3, cx_o + 3),
        ]
        for dy, (x1, x2) in enumerate(spans):
            yy = y_top + dy
            for xx in range(x1, x2 + 1):
                if xx == x1 and dy > 0:
                    col = cw[3]        # soft ceramic-blue left rice edge
                elif xx == x2:
                    col = cw[2]        # right shaded rice contour
                elif dy == len(spans) - 1:
                    col = cw[3]
                elif xx <= cx_o:
                    col = wh[6]        # snow-white sunlit steamed rice!
                else:
                    col = wh[5]
                c.set(xx, yy, col)
        # Appetizing filling dot peeking at top apex (salmon or umeboshi!)
        c.set(cx_o, y_top + 1, topping_col)
        # Crisp dark roasted nori seaweed wrapper band around lower center!
        for ny in range(y_top + 3, y_top + 7):
            for nx in range(cx_o - 2, cx_o + 3):
                if ny == y_top + 6 and nx in (cx_o - 2, cx_o + 2):
                    continue
                c.set(nx, ny, fl[0] if nx < cx_o + 1 else kr[0])
        c.set(cx_o - 1, y_top + 4, fl[1])  # subtle roasted nori sheen

    # --- LEFT: Two Plump Triangular Onigiri Rice Balls Overlapping in 3/4 Depth! ---
    # Back-left Onigiri (cx=6, y=2..8) topped with grilled orange salmon flake
    draw_onigiri(6, 2, or_[4])
    # Front-center-left Onigiri (cx=12, y=4..10) topped with ruby pickled umeboshi
    draw_onigiri(12, 4, rd[3])

    # --- CENTER-RIGHT: Three Crispy Golden-Fried Tori Karaage Nuggets + Lemon (x=17..23, y=5..11) ---
    karaage_blobs = (
        (17, 5, 20, 7),
        (20, 6, 23, 8),
        (17, 8, 21, 10),
    )
    for kx1, ky1, kx2, ky2 in karaage_blobs:
        c.fill_rect(kx1, ky1, kx2, ky2, or_[3])
        c.set(kx1, ky1, yl[5])         # crispy golden-fried starch crust highlight!
        c.set(kx1 + 1, ky1, or_[4])
        c.set(kx1 + 1, ky1 + 1, cd[6])
        c.set(kx2, ky2, wd[2])         # savory dark fried crevice
    # Tiny bright lemon wedge beside the karaage (x=22..23, y=10..11)
    c.set(22, 10, wh[6])
    c.set(23, 10, yl[5])
    c.set(22, 11, yl[4])

    # --- FAR-RIGHT: Two Thick Layered Golden Tamagoyaki Omelet Slices (x=24..28, y=5..10) ---
    # Back slice (x=24..27, y=5..7)
    c.fill_rect(24, 5, 27, 7, yl[5])
    c.hline(24, 27, 7, yl[4])
    c.set(25, 6, or_[3])               # rolled omelet inner spiral line!
    # Front slice overlapping forward (x=25..28, y=8..10)
    c.fill_rect(25, 8, 28, 10, yl[5])
    c.hline(25, 28, 10, or_[4])        # 3/4 front egg slice thickness
    c.set(26, 9, or_[3])               # inner omelet roll spiral
    c.set(28, 9, yl[3])

    c.save("jp-j13-onigiri-karaage")


# ==============================================================================
# 9. jp-j13-matcha-parfait-d (32x16, 2x1, Class C)
# Tall layered green Kyoto matcha parfait glass beside a skewer of three-color
# hanami dango and warm roasted tea.
# ==============================================================================
def gen_matcha_parfait_d() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gl = P["glass"]
    gr = P["green"]
    fl = P["foliage"]
    pk = P["pink"]
    mp = P["maple"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadows under parfait pedestal, dango plate & hojicha saucer
    c.shadow_oval(6.5, 13.8, 3.8, 1.4, pv[0], pv[1])
    c.shadow_rect(12, 12, 22, 14, pv[0], pv[1])
    c.shadow_oval(27.0, 13.6, 3.8, 1.4, pv[0], pv[1])

    # --- LEFT: Tall Layered Green Kyoto Matcha Parfait Glass (x=2..10, y=0..13) ---
    # Clear glass pedestal foot (x=4..9, y=13) & slender glass stem (x=6..7, y=11..12)
    c.hline(4, 9, 13, gl[3])
    c.hline(5, 8, 13, cw[5])
    c.set(5, 13, wh[6])
    c.vline(6, 11, 12, wh[6])
    c.vline(7, 11, 12, gl[3])

    # Flared clear glass tulip parfait cup showing distinct Kyoto matcha layers! (x=3..10, y=4..10)
    # Layer 4 (bottom y=9..10): deep emerald Uji matcha syrup & jelly
    c.hline(5, 8, 10, gr[1])
    c.hline(4, 9, 9, gr[2])
    c.set(5, 9, gr[4])
    # Layer 3 (y=8): crispy golden sponge / kinako granola crunch
    c.hline(4, 9, 8, yl[4])
    c.set(5, 8, yl[5])
    # Layer 2 (y=7): snowy white vanilla cream band
    c.hline(3, 10, 7, wh[6])
    c.set(9, 7, cw[4])
    # Layer 1 (y=5..6): bright green matcha soft-serve & jelly cubes inside glass rim
    c.fill_rect(3, 5, 10, 6, gr[4])
    c.set(4, 5, fl[5])
    c.set(9, 6, gr[2])
    # Clear glass tulip rim & left glass specular gleam
    c.vline(3, 5, 8, cw[5])
    c.vline(10, 5, 8, gl[3])
    c.set(4, 6, wh[6])
    c.set(4, 8, wh[6])

    # Parfait Toppings Crown above the glass rim (y=0..4):
    # Crispy wafer triangle / matcha biscuit stick jutting up-right (x=8..10, y=0..3)
    c.line(8, 3, 10, 1, cd[5])
    c.set(9, 1, yl[5])
    # Plump scoop of vibrant green Uji matcha ice cream (x=3..6, y=2..4)
    c.fill_rect(3, 2, 6, 4, gr[4])
    c.set(4, 2, fl[5])
    c.set(3, 3, fl[5])
    # Snowy whipped cream swirl & white shiratama mochi pearl (x=5..7, y=1..3)
    c.fill_rect(6, 1, 7, 3, wh[6])
    c.set(5, 1, wh[6])
    # Sweet dark-red azuki anko bean paste dollop (x=7..8, y=3..4) + red cherry/berry accent
    c.fill_rect(7, 3, 8, 4, mp[2])
    c.set(7, 3, rd[3])

    # --- CENTER: Dark Ceramic Sweet Dish with 3-Color Sanshoku Hanami Dango Skewer (x=12..22, y=7..13) ---
    # Sleek Kyoto black-slate oblong plate (x=12..22, y=8..12) + 1px front base (y=13)
    c.fill_rect(12, 8, 21, 12, kr[2])
    c.stroke_rect(12, 8, 21, 12, kr[0])
    c.hline(13, 20, 8, kr[4])
    c.hline(12, 21, 13, kr[0])

    # Bamboo skewer tip protruding right (x=21..22, y=10)
    c.hline(21, 22, 10, cr[6])

    # Three plump 3x3 round Sanshoku Dango balls side-by-side: Pink -> White -> Green!
    # 1) Sakura Pink Dango (x=13..15, y=8..10)
    c.fill_rect(13, 8, 15, 10, pk[4])
    c.set(13, 8, pk[5])
    c.set(15, 10, pk[2])
    # 2) Snow White Dango (x=16..18, y=8..10)
    c.fill_rect(16, 8, 18, 10, wh[6])
    c.set(18, 10, cw[3])
    c.set(18, 9, cw[4])
    # 3) Yomogi Herb Green Dango (x=19..21, y=8..10)
    c.fill_rect(19, 8, 21, 10, gr[4])
    c.set(19, 8, fl[5])
    c.set(21, 10, gr[2])

    # --- RIGHT: Warm Roasted Hojicha Tea in Earthenware Yunomi on Wooden Saucer (x=23..30, y=3..13) ---
    # Subtle warm tea steam wisp
    c.set(27, 3, wh[6])
    # Dark-wood Kyoto saucer (chataku, x=23..30, y=12..13)
    c.hline(23, 30, 12, dw[4])
    c.hline(24, 29, 13, dw[1])
    # Earthenware yunomi cup body (x=24..29, y=6..11)
    c.fill_rect(24, 6, 29, 11, cr[3])
    c.vline(24, 6, 11, wd[2])
    c.vline(29, 6, 11, wd[1])
    c.vline(25, 8, 11, cr[5])          # left ceramic glaze highlight
    c.hline(25, 28, 10, wd[3])         # subtle Shigaraki clay glaze foot band
    c.hline(25, 28, 11, wd[2])
    # 3/4 elliptical cup opening framing fragrant amber-brown roasted Hojicha tea (y=5..7)
    c.fill_ellipse(26.5, 6.0, 2.8, 1.5, wd[2])
    c.hline(25, 28, 5, cr[6])          # back porcelain lip catchlight
    c.fill_rect(25, 6, 28, 7, or_[3])  # rich roasted amber hojicha liquid!
    c.set(25, 6, yl[4])                # warm tea surface reflection
    c.set(26, 6, or_[4])
    c.hline(25, 28, 8, cr[5])          # front cup rim lip

    c.save("jp-j13-matcha-parfait-d")


# ==============================================================================
# 10. jp-j13-condiment-tray-j (32x16, 2x1, Class C)
# Japanese ramen-counter wooden caddy holding red-cap soy sauce, chili oil
# bottle, shichimi shaker and toothpick jar.
# ==============================================================================
def gen_condiment_tray_j() -> None:
    c = Canvas(32, 16)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gl = P["glass"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow under wooden ramen-counter condiment caddy
    c.shadow_rect(2, 12, 29, 15, pv[0], pv[1])

    # --- Back Wall & Recessed Interior of Wooden Ramen-Counter Caddy (x=2..29, y=6..10) ---
    c.fill_rect(2, 6, 29, 11, dw[2])
    c.hline(2, 29, 6, cd[4])           # back cedar rim top edge
    c.vline(2, 6, 13, wd[0])
    c.vline(29, 6, 13, wd[0])
    c.vline(3, 7, 10, cd[4])           # inner left wooden wall

    # --- 4 Classic Ramen-Shop Counter Bottles & Jars Standing Inside Caddy (left to right) ---

    # 1) Iconic Red-Cap Glass Soy Sauce Dispenser / Shoyu-sashi (x=4..9, y=1..10)
    # Flared bright-red dual-spout dispenser cap (x=5..8, y=1..3)
    c.fill_rect(5, 1, 8, 3, rd[3])
    c.hline(5, 7, 1, rd[4])
    c.set(5, 1, rd[5])                 # glossy red plastic cap highlight
    c.set(4, 2, rd[3])                 # tiny left pour spout tip
    c.set(9, 2, rd[2])                 # tiny right pour spout tip
    # Clear pinched glass waist (x=5..8, y=4..5) + flared dark-shoyu glass base (x=4..9, y=6..10)
    c.fill_rect(5, 4, 8, 5, gl[5])
    c.vline(5, 4, 5, wh[6])            # bright glass neck gleam
    c.fill_rect(4, 6, 9, 10, dw[0])    # rich dark mahogany soy sauce inside flared decanter
    c.vline(4, 6, 10, dw[2])
    c.vline(5, 6, 10, rd[1])           # warm amber-red soy refraction on left
    c.set(5, 6, wh[6])                 # glass shoulder specular dot
    # Tiny crisp white-and-red diamond brand crest on soy bottle front (x=6..7, y=7..8)
    c.set(6, 7, wh[6])
    c.set(7, 7, rd[4])
    c.set(6, 8, cr[5])

    # 2) Clear Glass Rayu Chili-Oil Jar with Orange-Red Lid & Tiny Spoon (x=11..16, y=3..10)
    # Hinged red-orange chili cap (x=11..15, y=3..4) + tiny metal spoon handle peeking right!
    c.fill_rect(11, 3, 15, 4, or_[4])
    c.hline(11, 14, 3, or_[5])
    c.set(16, 3, cw[5])                # tiny stainless chili-spoon handle tab!
    # Clear glass jar glowing with fiery amber-red chili oil & settled red chili sediment
    c.fill_rect(11, 5, 15, 10, or_[3])
    c.vline(11, 5, 10, yl[5])          # glowing golden chili-oil highlight
    c.vline(12, 5, 8, or_[4])
    c.hline(11, 15, 5, gl[6])          # clear glass headspace above oil
    c.fill_rect(12, 8, 15, 10, rd[2])  # crushed red chili flake sediment at bottom!
    c.vline(15, 5, 10, mp[1])

    # 3) Traditional Vermilion-and-Gold Shichimi Togarashi 7-Spice Shaker (x=18..22, y=2..10)
    # Domed dark metal/plastic shaker cap (x=19..21, y=2..3)
    c.fill_rect(19, 2, 21, 3, kr[2])
    c.set(19, 2, cw[5])
    # Cylindrical vermilion spice tin body (x=18..22, y=4..10)
    c.fill_rect(18, 4, 22, 10, rd[3])
    c.vline(18, 4, 10, rd[1])
    c.vline(19, 4, 10, rd[4])          # bright left cylinder highlight
    c.vline(22, 4, 10, mp[1])
    # Gold rim & vertical white kanji label strip down center
    c.hline(18, 22, 4, yl[5])
    c.vline(20, 5, 9, wh[6])
    c.set(20, 7, kr[1])                # tiny kanji brush stroke

    # 4) Birch Toothpick Jar / Tsumayoji-ire (x=24..28, y=3..10)
    # Fanning bundle of pale wooden toothpicks emerging at top (x=24..28, y=3..5)
    for tx in range(24, 29):
        c.vline(tx, 4, 5, cr[6] if (tx % 2 == 0) else cd[6])
    c.set(25, 3, wh[6])
    c.set(26, 3, cr[6])
    c.set(27, 3, cd[6])
    # Dark glazed ceramic / wood cylindrical toothpick holder body (x=24..28, y=6..10)
    c.fill_rect(24, 6, 28, 10, st[3])
    c.vline(24, 6, 10, kr[1])
    c.vline(25, 6, 10, cw[4])          # ceramic sheen
    c.vline(28, 6, 10, kr[0])
    c.hline(24, 28, 6, kr[2])

    # --- Front Retaining Cedar Wall of the Condiment Caddy Overlapping Lower Bottle Bases! (y=10..13) ---
    # 1px bright cedar top bevel at y=10, 3px warm wood front plank at y=11..13!
    c.hline(2, 29, 10, cd[6])
    c.set(2, 10, wd[1])
    c.set(29, 10, wd[1])
    c.fill_rect(3, 11, 28, 12, cd[4])
    # Subtle wood grain & brass corner joinery pins on front caddy wall
    for gx in (7, 15, 23):
        c.hline(gx, gx + 2, 12, cd[3])
    c.set(4, 11, yl[5])
    c.set(27, 11, yl[4])
    c.hline(2, 29, 13, wd[0])

    c.save("jp-j13-condiment-tray-j")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-tonkotsu-gyoza", 2, 1, "C"),
    ("jp-j13-sushi-geta-set", 2, 1, "C"),
    ("jp-j13-yakitori-beer-mg", 2, 1, "C"),
    ("jp-j13-katsudon-miso-tr", 2, 1, "C"),
    ("jp-j13-okonomi-tako-pl", 2, 1, "C"),
    ("jp-j13-sake-tokkuri-cup", 2, 1, "C"),
    ("jp-j13-bento-box-tea", 2, 1, "C"),
    ("jp-j13-onigiri-karaage", 2, 1, "C"),
    ("jp-j13-matcha-parfait-d", 2, 1, "C"),
    ("jp-j13-condiment-tray-j", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 204
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J13 Japanese Food, Sake & Tableware Micro-Props - Batch j13_b10 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 18 + (116 - up.height) // 2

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
        ty = y0 + cell_h - sprite.height - 12
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j13-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_tonkotsu_gyoza()
    gen_sushi_geta_set()
    gen_yakitori_beer_mg()
    gen_katsudon_miso_tr()
    gen_okonomi_tako_pl()
    gen_sake_tokkuri_cup()
    gen_bento_box_tea()
    gen_onigiri_karaage()
    gen_matcha_parfait_d()
    gen_condiment_tray_j()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
