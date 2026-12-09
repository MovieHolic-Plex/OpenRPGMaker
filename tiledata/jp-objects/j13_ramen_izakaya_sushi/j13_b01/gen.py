#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b01
(라멘집(라멘야)·식권기·카운터·육수솥 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned ramen counter, doorway noren, kitchen & dispensers!)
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
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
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
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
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


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j13-ramen-ticket-mch (32x48, 2x3, Class A)
# Classic cream-and-red Japanese ramen shop entrance meal-ticket vending machine
# (shokkenki) with rows of illuminated colorful dish buttons and coin slot.
# ==============================================================================
def gen_ramen_ticket_mch() -> None:
    c = Canvas(32, 48)
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    bl = P["blue"]
    pk = P["pink"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 28, 46, pv[0], pv[1])

    # 2. Machine Outer Chassis & 3/4 Top Plane (x=4..27, y=3..44)
    # Deep 7px 3/4 top roof (y=3..9) in warm cream steel
    _draw_top_plane(c, 4, 3, 27, 9, kr[0], cr[3], cr[4], cr[5], wh[6], rd[0])
    # Small yellow "おすすめ" menu pop-stand perched on top-left of machine roof (x=6..14, y=1..5)
    c.fill_rect(6, 1, 14, 5, rd[0])
    c.fill_rect(7, 2, 13, 4, yl[5])
    c.hline(7, 13, 2, wh[6])
    c.set(8, 3, rd[3])
    c.set(10, 3, rd[2])
    c.set(12, 3, rd[3])

    # 3. Vibrant Crimson Top Header Fascia ("食券" / Ramen Bowl Emblem, y=10..15)
    c.fill_rect(4, 10, 27, 15, kr[0])
    c.fill_rect(5, 10, 26, 14, rd[2])
    c.hline(5, 25, 10, rd[4])
    c.vline(5, 10, 14, rd[3])
    c.vline(26, 10, 14, rd[1])
    # Illuminated white sign box inside red header (x=7..24, y=11..13)
    c.fill_rect(7, 11, 24, 13, wh[6])
    c.hline(7, 24, 13, cr[5])
    # Tiny red ramen bowl icon on left + "食券" pixel strokes
    c.hline(9, 11, 12, rd[3])
    c.set(10, 11, yl[4])
    for tx in (14, 16, 19, 21, 23):
        c.set(tx, 12, rd[2])

    # 4. Main Cream Enameled Steel Body (x=4..27, y=16..43)
    c.fill_rect(4, 16, 27, 43, kr[0])
    c.fill_rect(5, 16, 26, 40, cr[5])
    c.vline(5, 16, 40, wh[5])   # top-left highlight edge
    c.vline(26, 16, 40, cr[3])  # right shaded edge
    c.hline(5, 26, 40, cr[3])

    # 5. Recessed Button Matrix Panel (Left: x=6..19, y=17..35)
    c.fill_rect(6, 17, 19, 35, kr[1])
    c.stroke_rect(6, 17, 19, 35, st[1])

    # Row 1 (y=18..21): Two Large Featured Photo-Buttons (Special Chashu Ramen & Tonkotsu Set!)
    # Button A (x=7..12, y=18..21) - Rich Red/Gold Special Ramen
    c.fill_rect(7, 18, 12, 21, rd[3])
    c.hline(7, 12, 18, rd[5])
    c.fill_rect(8, 19, 10, 20, yl[5])
    c.set(11, 20, wh[6])
    # Button B (x=13..18, y=18..21) - Amber Miso Butter Set
    c.fill_rect(13, 18, 18, 21, or_[3])
    c.hline(13, 18, 18, or_[5])
    c.fill_rect(14, 19, 16, 20, wh[6])
    c.set(17, 20, yl[5])

    # Rows 2, 3, 4 (y=23..25, 27..29, 31..33): 4 columns of colorful backlit dish buttons!
    btn_rows = [
        # y=23: Classic Ramen flavors (Shoyu Red, Tonkotsu Cream, Miso Orange, Shio Blue)
        (23, [(rd[4], rd[2]), (wh[6], cr[4]), (or_[4], or_[3]), (bl[5], bl[3])]),
        # y=27: Toppings (Chashu Pink, Ajitama Yellow, Negi Green, Nori/Menma Cream)
        (27, [(pk[4], pk[2]), (yl[5], yl[3]), (gr[4], gr[2]), (cr[6], cr[3])]),
        # y=31: Sides & Drinks (Gyoza Orange, Fried Rice Yellow, Extra Noodle Red, Beer Blue)
        (31, [(or_[5], rd[3]), (yl[4], or_[3]), (rd[5], rd[3]), (bl[4], bl[2])]),
    ]
    btn_xs = (7, 10, 13, 16)
    for ry, cols in btn_rows:
        for bx, (top_c, bot_c) in zip(btn_xs, cols):
            c.fill_rect(bx, ry, bx + 1, ry + 1, bot_c)
            c.hline(bx, bx + 1, ry, top_c)
            c.set(bx + 1, ry + 2, kr[0])  # crisp button drop-shadow gap

    # 6. Right Payment & Ticket Dispenser Column (x=20..25, y=17..35)
    c.fill_rect(20, 17, 25, 35, st[2])
    c.vline(20, 17, 35, st[4])
    # Red LED Price Display ("850", x=21..24, y=18..20)
    c.fill_rect(21, 18, 24, 20, kr[0])
    c.set(21, 19, rd[4])
    c.set(22, 19, or_[5])
    c.set(24, 19, rd[4])
    # Bill Acceptor Slot with Glowing Green Entry LED (y=22..24)
    c.fill_rect(21, 22, 24, 24, kr[0])
    c.hline(21, 23, 22, gr[4])
    c.hline(21, 24, 23, kr[2])
    # Gleaming Chrome Coin Slot & Return Lever (y=26..29)
    c.fill_rect(21, 26, 24, 29, st[5])
    c.set(22, 27, kr[0])        # vertical coin slit
    c.set(22, 28, kr[0])
    c.set(24, 27, rd[3])        # red cancel/return toggle
    # Ticket Dispense Slot with Fresh White Paper Meal Ticket Peeking Out! (y=31..34)
    c.fill_rect(21, 31, 24, 34, kr[0])
    c.fill_rect(22, 32, 23, 34, wh[6])
    c.set(22, 33, bl[3])        # blue ink print on ticket

    # 7. Lower Service Door, Coin Return Cup & Dark Steel Kickplate (y=36..44)
    c.hline(5, 26, 36, cr[3])
    # Recessed coin return cup (x=20..24, y=37..39)
    c.fill_rect(20, 37, 24, 39, st[1])
    c.hline(20, 24, 39, st[4])
    # Service panel seam & chrome lock cylinder on left (x=7..17, y=37..39)
    c.stroke_rect(7, 37, 17, 39, cr[3])
    c.set(15, 38, st[4])
    # Heavy dark steel base plinth & feet (y=41..44)
    c.fill_rect(5, 41, 26, 43, st[1])
    c.hline(5, 26, 41, rd[2])   # matching red bottom trim stripe
    c.fill_rect(5, 43, 8, 44, kr[0])
    c.fill_rect(23, 43, 26, 44, kr[0])

    c.save("jp-j13-ramen-ticket-mch")


# ==============================================================================
# 2. jp-j13-ramen-counter-rd (64x32, 4x2, Class B)
# Unmanned classic crimson-topped Japanese ramen shop wooden counter with three
# round stools, steaming ramen bowls, water pitcher and chopstick box. NO people!
# ==============================================================================
def gen_ramen_counter_rd() -> None:
    c = Canvas(64, 32)
    rd = P["red"]
    ak = P["aka"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    pk = P["pink"]
    gl = P["glass"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadows (L-wing left + main counter + 3 round stools)
    c.shadow_rect(3, 23, 16, 28, pv[0], pv[1])
    c.shadow_rect(15, 20, 61, 25, pv[0], pv[1])
    for sx in (24, 39, 54):
        c.shadow_oval(sx, 28.5, 5.2, 2.2, pv[0], pv[1])

    # 2. Warm Slatted Cedar Wood Counter Front Aprons (Unmanned L-Counter Base)
    # Main counter recessed wooden front (x=15..60, y=13..23)
    c.fill_rect(15, 13, 60, 23, dw[0])
    c.fill_rect(16, 13, 59, 21, wd[3])
    for vx in range(17, 59, 2):
        c.vline(vx, 14, 21, cd[4])
    c.hline(16, 59, 13, dw[1])   # deep under-counter overhang shadow
    c.hline(16, 59, 22, kr[1])   # dark recessed toe-kick
    # Brass/steel customer bag hook rail & footrest bar along front (y=15, y=21)
    c.hline(16, 59, 20, st[3])

    # Left L-Return Wing Forward Wooden Front (x=3..15, y=18..26)
    c.fill_rect(3, 18, 15, 26, dw[0])
    c.fill_rect(4, 18, 14, 24, wd[3])
    for vx in range(5, 14, 2):
        c.vline(vx, 19, 24, cd[4])
    c.hline(4, 14, 18, dw[1])
    c.hline(4, 14, 25, kr[1])

    # 3. Classic Vibrant Crimson Lacquered L-Shaped 3/4 Countertop!
    # Main horizontal crimson slab (x=2..61, y=5..12) + Left L-return slab (x=2..15, y=5..17)
    # Outline first
    c.fill_rect(2, 5, 61, 12, rd[0])
    c.fill_rect(2, 5, 15, 17, rd[0])
    # Top crimson surface fill
    c.fill_rect(3, 6, 60, 10, rd[3])
    c.fill_rect(3, 6, 14, 15, rd[3])
    # Top-left warm vermilion specular sheen across L-surface
    c.hline(3, 59, 6, rd[4])
    c.vline(3, 6, 15, rd[4])
    c.fill_rect(4, 7, 26, 8, rd[4])
    # Inner L-corner & front 1px crimson bevel highlight + 1px dark overhang lip
    c.hline(15, 60, 11, rd[5])
    c.hline(15, 60, 12, rd[0])
    c.hline(3, 14, 16, rd[5])
    c.hline(2, 15, 17, rd[0])
    c.vline(15, 12, 16, rd[1])  # clean vertical inner L-step edge

    # Low wooden counter back-rim (privacy/splash lip toward kitchen: x=2..61, y=4..5)
    c.hline(2, 61, 4, dw[0])
    c.hline(3, 60, 5, cd[5])

    # 4. Left L-Wing Countertop Props: Chilled Water Pitcher, Chopstick Box & Condiment Caddy
    # Frosted Ice-Water Pitcher (x=5..8, y=6..11)
    c.fill_rect(5, 7, 8, 11, gl[4])
    c.vline(5, 7, 11, gl[6])
    c.set(6, 8, wh[6])          # floating ice cube highlight
    c.set(7, 9, wh[6])
    c.hline(5, 8, 6, rd[2])     # red pitcher lid
    c.set(9, 8, gl[5])          # pitcher handle
    c.set(9, 9, gl[5])

    # Dark Wood Waribashi Chopstick Box & Bamboo Tips (x=4..9, y=12..15)
    c.fill_rect(4, 12, 9, 15, dw[0])
    c.fill_rect(5, 13, 8, 14, dw[3])
    c.hline(8, 10, 13, cr[6])   # pale wooden chopsticks peeking out right end
    c.hline(8, 10, 14, cr[4])

    # Small Ramen Spice Trio on L-corner (Rayu chili oil, white vinegar, black pepper tin: x=11..14, y=8..13)
    c.fill_rect(11, 8, 12, 10, st[4])
    c.set(11, 8, wh[6])         # pepper shaker
    c.fill_rect(12, 11, 13, 13, or_[4])
    c.set(12, 10, rd[3])        # rayu chili bottle

    # 5. Main Crimson Countertop Props: Two Steaming Ramen Donburi Bowls & Crispy Gyoza Side!
    # Ramen Bowl 1 (in front of left-center stool, cx=24, y=5..10)
    def draw_ramen_bowl(bx: int, by: int) -> None:
        # Classic white ceramic donburi bowl with red rim stripe (7x5)
        c.fill_rect(bx + 1, by + 1, bx + 5, by + 4, wh[5])
        c.hline(bx + 1, bx + 5, by + 4, wh[3])
        c.hline(bx, bx + 6, by + 1, rd[2])
        c.hline(bx, bx + 6, by + 2, wh[6])
        # Rich golden broth + chashu + egg + negi + dark nori square
        c.hline(bx + 1, bx + 5, by + 1, yl[4])
        c.set(bx + 2, by + 1, pk[4])    # chashu slice
        c.set(bx + 3, by + 1, gr[4])    # chopped green negi
        c.set(bx + 4, by + 1, or_[4])   # golden ajitama egg yolk
        c.fill_rect(bx + 5, by - 1, bx + 6, by, kr[0])  # crisp roasted nori sheet!
        # Delicate white steam pixels rising above bowl (y=1..3)
        c.set(bx + 2, by - 2, wh[6])
        c.set(bx + 4, by - 3, wh[5])

    draw_ramen_bowl(21, 5)
    # Pair of bamboo chopsticks & white ceramic renge spoon beside Bowl 1 (x=29..32, y=7..9)
    c.hline(29, 32, 8, cr[6])
    c.hline(29, 32, 9, cr[5])

    # Small Plate of Golden Pan-Fried Gyoza at Middle Place Setting (x=36..42, y=6..9)
    c.fill_rect(36, 7, 42, 9, wh[5])
    c.hline(37, 41, 6, wh[6])
    for gx in (37, 39, 41):
        c.set(gx, 7, or_[4])
        c.set(gx, 8, yl[5])

    # Ramen Bowl 2 (in front of right stool, cx=54, y=5..10)
    draw_ramen_bowl(50, 5)
    # White ceramic renge soup ladle resting on right side of Bowl 2
    c.set(57, 7, wh[6])
    c.set(58, 6, wh[5])

    # 6. Three Unmanned Classic Round Ramen-Shop Stools (cx = 24, 39, 54, y=18..29)
    # NO PEOPLE — crisp 3/4 round cushioned seats + gleaming chrome legs & foot ring!
    for sx in (24, 39, 54):
        # Chrome legs (back leg darker, left/right front legs bright)
        c.vline(sx, 23, 27, st[2])
        c.vline(sx - 3, 22, 29, st[4])
        c.vline(sx - 2, 22, 29, st[1])
        c.vline(sx + 3, 22, 29, st[3])
        c.vline(sx + 2, 22, 29, st[1])
        # Chrome circular footrest ring (y=26)
        c.hline(sx - 3, sx + 3, 26, st[5])
        # Rubber floor glides
        c.set(sx - 3, 29, kr[0])
        c.set(sx + 3, 29, kr[0])
        # Thick 5px 3/4 Round Vinyl Cushion Top (x=sx-4..sx+4, y=18..22)
        c.fill_ellipse(sx, 20.2, 4.4, 2.5, kr[0])
        c.fill_ellipse(sx, 19.8, 3.6, 1.9, ak[3])   # deep warm maroon-red seat vinyl
        c.hline(sx - 2, sx + 1, 19, rd[4])          # top-left cushion specular highlight
        c.hline(sx - 3, sx + 3, 21, ak[2])          # thick cushion side rim

    c.save("jp-j13-ramen-counter-rd")


# ==============================================================================
# 3. jp-j13-ramen-noodle-vat (64x32, 4x2, Class B)
# Stainless-steel ramen kitchen boiling noodle boiler steaming with five hooked
# mesh tebo noodle strainers and hanging ceramic bowls.
# ==============================================================================
def gen_ramen_noodle_vat() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    gl = P["glass"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 61, 30, pv[0], pv[1])

    # 2. Left-to-Center: Heavy Commercial Stainless Ramen Noodle Boiler (x=2..43, y=4..29)
    # Stainless Splashback & Swivel Water Faucet (x=2..43, y=4..7)
    c.fill_rect(2, 4, 43, 7, st[0])
    c.hline(3, 42, 4, cw[5])
    c.fill_rect(3, 5, 42, 6, st[4])
    # Chrome swivel water tap at x=21..25, y=2..6
    c.fill_rect(22, 2, 24, 6, st[5])
    c.set(22, 2, wh[6])
    c.hline(24, 26, 3, st[5])
    c.set(26, 4, gl[6])         # water droplet at spout tip

    # Deep 3/4 Stainless Top Boiler Deck (x=2..43, y=7..16: 10px deep!)
    _draw_top_plane(c, 2, 7, 43, 16, st[0], st[3], st[4], st[5], wh[6], st[1])

    # Recessed Boiling Cauldron Well inside Deck (x=5..40, y=8..13)
    c.fill_rect(5, 8, 40, 13, st[1])
    c.fill_rect(6, 9, 39, 12, gl[4])
    # Frothy rolling boil water highlights
    for wx in range(7, 39, 3):
        c.set(wx, 9, gl[6])
        c.set(wx + 1, 12, wh[5])

    # FIVE Hooked Mesh Tebo Noodle Strainers sitting in the boiling bath!
    # Staggered 5 circular mesh baskets with golden noodles + wooden handles sticking forward!
    tebo_xs = (8, 15, 22, 29, 36)
    for idx, tx in enumerate(tebo_xs):
        ty = 9 if idx % 2 == 0 else 10
        # Circular wire mesh basket rim (5x3 oval)
        c.fill_rect(tx - 2, ty, tx + 2, ty + 2, st[5])
        c.hline(tx - 1, tx + 1, ty, wh[6])
        # Golden-cream boiling ramen noodles swirling inside basket
        c.hline(tx - 1, tx + 1, ty + 1, yl[5] if idx % 2 == 0 else cr[5])
        c.set(tx, ty + 1, yl[4])
        # Iconic wooden tebo handle projecting forward over front boiler lip (y=13..17)!
        c.vline(tx, ty + 2, ty + 3, st[4])          # metal hook neck
        c.fill_rect(tx - 1, ty + 4, tx, ty + 6, dw[0])
        c.vline(tx - 1, ty + 4, ty + 6, cd[5])      # warm cedar handle grip
        c.vline(tx, ty + 4, ty + 6, wd[3])

    # Crisp Pixel Wisps of White Steam Rising Above Boiling Vat (y=1..4)
    steam_pts = [
        (9, 2, wh[6]), (10, 1, cw[5]), (16, 3, wh[6]), (17, 2, wh[5]),
        (29, 2, wh[6]), (30, 1, cw[4]), (36, 3, wh[6]), (37, 2, wh[5]),
    ]
    for sx, sy, sc in steam_pts:
        c.set(sx, sy, sc)

    # Boiler Front Brushed Stainless Cabinet, Burner Dials & Drain Valve (x=2..43, y=17..29)
    c.fill_rect(2, 17, 43, 27, st[0])
    c.fill_rect(3, 17, 42, 26, st[4])
    c.vline(3, 17, 26, st[5])
    c.vline(42, 17, 26, st[2])
    # Recessed dark control strip (x=5..39, y=18..22)
    c.fill_rect(5, 18, 39, 22, st[2])
    c.hline(5, 39, 22, st[5])
    # Heavy gas burner dials, red piezo igniters & glowing blue flame sight-glasses
    for kx in (8, 17, 27, 36):
        c.fill_rect(kx, 19, kx + 2, 21, kr[1])
        c.set(kx + 1, 19, rd[4])        # red temperature pointer
        c.set(kx - 2, 20, bl[5])        # glowing blue pilot flame window!
    # Brass drain cock at bottom left (x=11..13, y=24..25)
    c.fill_rect(11, 24, 12, 25, yl[3])
    c.set(11, 24, yl[5])
    # Sturdy stainless legs (y=27..29)
    for lx in (3, 22, 40):
        c.fill_rect(lx, 27, lx + 2, 29, st[3])
        c.vline(lx, 27, 29, st[5])

    # 3. Right Side Attached Prep Station with Overhead Hanging/Stacked Ceramic Ramen Bowls (x=44..61, y=2..29)
    # Overhead Stainless Wire Shelf / Bowl Warmer Rack (x=44..61, y=2..11)
    c.vline(45, 3, 15, st[3])
    c.vline(60, 3, 15, st[2])
    c.fill_rect(44, 7, 61, 9, st[0])
    c.hline(45, 60, 7, wh[6])
    c.hline(45, 60, 8, st[4])
    # Hanging / inverted ceramic ramen donburi bowls on upper rack (x=46..59, y=2..7)
    # Stack 1 (x=46..52): Classic white-and-crimson ramen bowls
    c.fill_rect(46, 3, 52, 6, wh[5])
    c.hline(47, 51, 2, wh[6])
    c.hline(46, 52, 4, rd[3])
    c.hline(46, 52, 6, rd[2])
    # Stack 2 (x=53..59): Sleek black-and-red lacquer miso donburi bowls
    c.fill_rect(53, 3, 59, 6, kr[1])
    c.hline(54, 58, 2, kr[3])
    c.hline(53, 59, 5, rd[3])
    # Hooks/tongs hanging under upper rack (y=10..12)
    c.vline(48, 9, 11, st[5])
    c.vline(52, 9, 12, st[5])
    c.fill_rect(55, 9, 58, 11, rd[3])   # digital kitchen timer clipped to rail
    c.set(56, 10, wh[6])

    # Lower Work Counter & Tare Sauce Pot + Bowl Storage Shelf (x=44..61, y=13..29)
    _draw_top_plane(c, 44, 13, 61, 18, st[0], st[3], st[4], st[5], wh[6], st[1])
    # Shoyu tare sauce pot with hooked metal ladle sitting on prep top (x=47..53, y=11..15)
    c.fill_rect(47, 12, 52, 15, st[4])
    c.hline(47, 52, 12, wh[6])
    c.hline(48, 51, 13, dw[1])          # rich dark shoyu tare inside
    c.line(51, 12, 54, 10, st[6])       # hooked ladle handle

    # Open under-shelf holding spare white ceramic bowls (x=44..61, y=19..29)
    c.fill_rect(44, 19, 61, 27, st[0])
    c.fill_rect(45, 19, 60, 25, kr[1])
    c.hline(45, 60, 25, st[4])
    # Two stacks of spare bowls inside lower cubby (y=20..24)
    c.fill_rect(47, 21, 52, 24, wh[5])
    c.hline(47, 52, 22, rd[3])
    c.fill_rect(54, 21, 58, 24, wh[5])
    c.hline(54, 58, 22, bl[3])
    # Right end leg
    c.fill_rect(59, 27, 61, 29, st[3])

    c.save("jp-j13-ramen-noodle-vat")


# ==============================================================================
# 4. jp-j13-ramen-broth-pots (48x32, 3x2, Class B)
# Pair of towering simmering stainless-steel tonkotsu pork-bone soup stockpots
# bubbling over heavy gas burners with long metal ladle.
# ==============================================================================
def gen_ramen_broth_pots() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    rd = P["red"]
    bl = P["blue"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Heavy Commercial Low Stockpot Gas Range (スープ寸胴レンジ, x=3..44, y=19..29)
    c.fill_rect(3, 19, 44, 27, st[0])
    c.fill_rect(4, 20, 43, 22, kr[1])   # cast-iron grate bed
    c.fill_rect(4, 23, 43, 26, st[4])   # stainless front manifold apron
    c.hline(4, 43, 23, st[5])
    # Glowing Blue-Cyan Gas Flame Rings under Both Pots (y=21..22)
    for fx in (8, 10, 12, 15, 17, 28, 30, 33, 35, 37):
        c.set(fx, 22, bl[4])
        c.set(fx + 1, 21, gl[6])
    # Heavy cast-iron grate ribs & front gas control valves
    for gx in (6, 13, 20, 27, 34, 41):
        c.vline(gx, 20, 22, kr[3])
    for vx in (11, 16, 31, 36):
        c.fill_rect(vx, 24, vx + 1, 25, kr[0])
        c.set(vx, 24, rd[4])
    # Sturdy low range legs (y=27..29)
    for lx in (4, 22, 41):
        c.fill_rect(lx, 27, lx + 2, 29, st[3])
        c.vline(lx, 27, 29, st[5])

    # Helper to draw a towering cylindrical 3/4 stainless Zundonabe Stockpot (oval cap >= 6px!)
    def draw_zundonabe(x1: int, x2: int, y_top: int, y_bot: int, is_tonkotsu: bool) -> None:
        cx = (x1 + x2) / 2.0
        rx = (x2 - x1) / 2.0
        # Cylindrical vertical body (y_top+3 .. y_bot-2)
        for y in range(y_top + 3, y_bot - 1):
            for x in range(x1, x2 + 1):
                if x == x1 or x == x2:
                    c.set(x, y, st[0])
                else:
                    t = (x - x1) / (x2 - x1)
                    if t < 0.16:
                        col = st[3]
                    elif t < 0.34:
                        col = cw[5] if (x == x1 + 3) else st[5]
                    elif t < 0.62:
                        col = st[4]
                    elif t < 0.84:
                        col = st[3]
                    else:
                        col = st[2]
                    c.set(x, y, col)
        # Subtle horizontal spun-metal reflection bands
        c.hline(x1 + 2, x2 - 2, (y_top + y_bot) // 2 + 1, st[3])
        c.set(x1 + 3, (y_top + y_bot) // 2 + 1, wh[6])

        # Rounded 3/4 Bottom Rim of Stockpot sitting on burner grate
        c.fill_ellipse(cx, y_bot - 1.5, rx, 2.0, st[0])
        c.fill_ellipse(cx, y_bot - 2.0, rx - 1.0, 1.5, st[3])
        c.set(x1 + 3, y_bot - 2, st[5])

        # Heavy Riveted Side Loop Handles on Left & Right
        hy = y_top + 6
        c.fill_rect(x1 - 2, hy, x1, hy + 2, st[0])
        c.set(x1 - 1, hy + 1, st[5])
        c.fill_rect(x2, hy, x2 + 2, hy + 2, st[0])
        c.set(x2 + 1, hy + 1, st[4])

        # Wide 6px-tall 3/4 Elliptical Top Rim & Simmering Broth Interior!
        cy_top = y_top + 2.8
        c.fill_ellipse(cx, cy_top, rx, 3.0, st[0])
        c.fill_ellipse(cx, cy_top, rx - 0.8, 2.3, st[5])
        # Bright top-left rim specular arc
        c.hline(int(cx - rx + 2), int(cx + 1), y_top, wh[6])
        # Inner pot wall & rich bubbling soup surface
        c.fill_ellipse(cx, cy_top + 0.3, rx - 1.8, 1.7, st[2])
        if is_tonkotsu:
            # Creamy milky-white Tonkotsu pork-bone broth bubbling vigorously!
            c.fill_ellipse(cx, cy_top + 0.5, rx - 2.2, 1.4, cr[5])
            c.hline(x1 + 4, x2 - 5, y_top + 3, cr[6])
            c.set(x1 + 5, y_top + 2, wh[6])     # rolling white bone-broth foam bubble
            c.set(x1 + 9, y_top + 3, wh[6])
            c.set(x1 + 7, y_top + 3, yl[5])     # golden collagen sheen
            # Pork marrow bone knuckle peeking slightly out of creamy broth!
            c.fill_rect(x1 + 10, y_top + 1, x1 + 12, y_top + 2, cr[4])
            c.set(x1 + 11, y_top + 1, wh[6])
        else:
            # Golden-amber rich aromatic Dashi/Shoyu stock with green negi leek & garlic!
            c.fill_ellipse(cx, cy_top + 0.5, rx - 2.2, 1.4, or_[4])
            c.hline(x1 + 4, x2 - 5, y_top + 3, yl[4])
            c.set(x1 + 5, y_top + 3, gr[4])     # simmering green leek section
            c.set(x1 + 6, y_top + 3, gr[5])
            c.set(x1 + 9, y_top + 2, wh[6])     # simmering bubble

    # 3. Left Giant Stockpot (Tonkotsu, x=5..22, y=3..22) & Right Giant Stockpot (x=25..42, y=4..22)
    draw_zundonabe(5, 22, 3, 22, is_tonkotsu=True)
    draw_zundonabe(25, 42, 4, 22, is_tonkotsu=False)

    # 4. Long Stainless-Steel Soup Ladle (お玉) Resting Out of Right Stockpot (x=35..44, y=1..6)
    c.line(35, 6, 42, 1, st[0])
    c.line(36, 6, 43, 1, wh[6])
    c.set(44, 1, st[4])         # hooked ladle end
    c.set(44, 2, st[0])

    # 5. Delicate Rising Steam Dots Above Both Simmering Pots
    for sx, sy, sc in ((9, 1, wh[6]), (14, 0, cw[4]), (29, 2, wh[6]), (33, 1, cw[5])):
        c.set(sx, sy, sc)

    c.save("jp-j13-ramen-broth-pots")


# ==============================================================================
# 5. jp-j13-ramen-noren-red (48x32, 3x2, Class A)
# Vibrant crimson Japanese ramen shop doorway cloth noren curtain with crisp
# white brush calligraphy hanging beneath timber eaves. Open walkthrough, NO people!
# ==============================================================================
def gen_ramen_noren_red() -> None:
    c = Canvas(48, 32)
    rd = P["red"]
    kw = P["kawara"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    sw = P["straw"]
    st = P["steel"]
    pv = P["pavement"]

    # 1. Ground contact shadows ONLY under left & right doorway posts (open center walkthrough!)
    c.shadow_rect(2, 26, 12, 30, pv[0], pv[1])
    c.shadow_rect(35, 26, 45, 30, pv[0], pv[1])

    # 2. Left & Right Traditional Cedar Entrance Posts + Sliding Door Jam Lattice (y=8..29)
    for px1, px2 in ((3, 7), (40, 44)):
        c.fill_rect(px1, 8, px2, 27, dw[0])
        c.fill_rect(px1 + 1, 9, px2 - 1, 26, wd[3])
        c.vline(px1 + 1, 9, 26, cd[4])
        # Granite post plinth stone at base (y=26..29)
        c.fill_rect(px1, 26, px2, 29, st[0])
        c.fill_rect(px1 + 1, 27, px2 - 1, 28, st[4])
        c.hline(px1 + 1, px2 - 1, 26, st[5])

    # Side wooden koushi lattice jamb frames flanking the open walkthrough (`x=8..10`, `x=37..39`)
    for jx in (8, 37):
        c.fill_rect(jx, 9, jx + 2, 28, dw[0])
        c.vline(jx + 1, 10, 27, wd[2])
        for gy in range(11, 27, 3):
            c.set(jx + 1, gy, cd[3])

    # 3. Deep 3/4 Traditional Japanese Kawara-Tiled Timber Shop Eaves (x=1..46, y=1..9: 8px deep!)
    c.fill_rect(1, 1, 46, 8, kw[0])
    # Top ridge cap beam (y=1..2)
    c.hline(2, 45, 1, kw[5])
    c.hline(2, 45, 2, kw[3])
    # Sloping 3/4 Kawara Roof Tiles with Vertical Tile Ribs (y=3..6)
    for rx in range(2, 46):
        is_rib = (rx % 4 == 0)
        c.set(rx, 3, kw[5] if is_rib else kw[3])
        c.set(rx, 4, kw[4] if is_rib else kw[2])
        c.set(rx, 5, kw[5] if is_rib else kw[3])
        c.set(rx, 6, kw[6] if is_rib else kw[1])  # round eave-end kawara tile tips!
    # Warm Cedar Fascia Lintel Beam & Under-Eave Shadow (y=7..9)
    c.hline(2, 45, 7, cd[5])
    c.hline(2, 45, 8, wd[3])
    c.hline(3, 44, 9, dw[0])

    # 4. Bamboo Noren Rod & 4-Panel Split Vibrant Crimson Cloth Noren Curtain (x=9..38, y=9..20)
    # Open clear walkthrough space below y=20 (`x=11..36, y=21..31` = 100% transparent!)
    c.hline(9, 38, 9, sw[4])
    c.set(9, 9, sw[5])
    c.set(38, 9, sw[2])

    # Four split crimson fabric flaps: (10..15), (17..22), (25..30), (32..37), y=10..20
    panels = [(10, 15), (17, 22), (25, 30), (32, 37)]
    for idx, (nx1, nx2) in enumerate(panels):
        c.fill_rect(nx1, 10, nx2, 20, rd[0])
        c.fill_rect(nx1 + 1, 10, nx2 - 1, 19, rd[3])
        # Top shadow under bamboo rod + warm sunlight gradient across cloth
        c.hline(nx1 + 1, nx2 - 1, 10, rd[2])
        c.hline(nx1 + 1, nx2 - 1, 11, rd[4])
        c.vline(nx1 + 1, 11, 18, rd[4])
        # Subtle white/cream bottom ramen fretwork stripe along hem (y=19)
        c.hline(nx1 + 1, nx2 - 1, 19, rd[2])
        for hx in range(nx1 + 1, nx2, 2):
            c.set(hx, 19, cr[5])

    # Crisp White Brush Calligraphy ("らーめん") across the 4 crimson panels!
    # Panel 1 ("ら"): x=11..14, y=12..17
    for px, py in ((12, 12), (13, 12), (11, 14), (11, 15), (12, 14), (13, 14), (14, 15), (13, 17), (12, 17)):
        c.set(px, py, wh[6])
    # Panel 2 ("ー" bold ramen brushstroke + crest): x=18..21, y=14..15
    c.hline(18, 21, 14, wh[6])
    c.hline(19, 21, 15, cr[5])
    # Panel 3 ("め"): x=26..29, y=12..17
    for px, py in ((27, 12), (26, 14), (27, 14), (28, 13), (29, 14), (29, 16), (28, 17), (26, 16)):
        c.set(px, py, wh[6])
    # Panel 4 ("ん"): x=33..36, y=12..17
    for px, py in ((35, 12), (34, 13), (33, 15), (33, 16), (34, 15), (35, 16), (36, 17)):
        c.set(px, py, wh[6])

    c.save("jp-j13-ramen-noren-red")


# ==============================================================================
# 6. jp-j13-ramen-wall-menu (48x32, 3x2, Class A)
# Warm weathered cedar ramen-shop wall lined with vertical wooden menu plaques
# (shoyu, miso, tonkotsu, gyoza) and price tags.
# ==============================================================================
def gen_ramen_wall_menu() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Class A 3/4 Top Cedar Wall Cap Beam / Shelf Ledge (x=2..45, y=3..9: 7px deep!)
    _draw_top_plane(c, 2, 3, 45, 9, dw[0], wd[3], cd[3], cd[4], cd[5], dw[0], grain=True)

    # Charming Ramen-Shop Ledge Ornaments Atop Wall Shelf (Lucky Red Daruma & Mini Sake Bottle)
    # Red Daruma Doll on top-left (x=6..9, y=1..5)
    c.fill_rect(6, 1, 9, 5, rd[0])
    c.fill_rect(7, 2, 8, 4, rd[3])
    c.hline(7, 8, 2, wh[6])     # Daruma face
    c.set(7, 4, yl[4])          # gold belly stripe
    # Ceramic bowl stack & lucky green bamboo sprig on top-right (x=37..42, y=2..5)
    c.fill_rect(38, 3, 42, 5, wh[5])
    c.hline(38, 42, 4, rd[3])
    c.set(36, 3, gr[4])
    c.set(37, 2, gr[5])

    # 3. Warm Weathered Cedar Ramen-Shop Wall Face (x=2..45, y=10..28)
    c.fill_rect(2, 10, 45, 28, dw[0])
    c.fill_rect(3, 10, 44, 25, wd[3])
    # Vertical cedar board grain & seams
    for px in range(3, 45):
        if px % 6 == 0:
            c.vline(px, 10, 25, dw[2])
        elif px % 6 == 1:
            c.vline(px, 10, 25, wd[4])
    # Horizontal dark timber hanging rail (y=11) & sturdy lower baseboard (y=26..28)
    c.hline(3, 44, 11, dw[1])
    c.hline(3, 44, 25, cd[4])
    c.fill_rect(3, 26, 44, 27, dw[2])

    # 4. Six Crisp Vertical Wooden Menu Plaques (木札 Kifuda) + Special Paper Tag!
    # Plaques: (x1..x1+4, y=11..24) for Shoyu, Miso, Tonkotsu, Chashu, Gyoza, Ajitama/Rice
    plaques = [
        # (x, wood_hi, wood_fill, ink_col, price_bg, is_red_special)
        (5,  cr[6], cr[5], dw[0], wh[6], False),   # 醤油ラーメン (Shoyu)
        (11, cd[6], cd[5], dw[0], wh[6], False),   # 味噌ラーメン (Miso)
        (17, wh[6], cr[6], rd[2], yl[5], False),   # 豚骨特製 (Tonkotsu Special - red brush!)
        (23, cr[6], cd[5], dw[0], wh[6], False),   # チャーシュー麺 (Chashu)
        (29, cd[6], cr[4], dw[0], yl[5], False),   # 焼餃子 (Gyoza)
        (35, rd[4], rd[3], wh[6], yl[5], True),    # 替玉・大盛 (Red Lacquer Extra Noodles)
    ]
    for idx, (qx, q_hi, q_bg, q_ink, p_bg, is_red) in enumerate(plaques):
        # Hanging peg dot on rail
        c.set(qx + 2, 10, kr[2])
        # Wooden plaque body (5px wide x 13px tall: x=qx..qx+4, y=11..23)
        c.fill_rect(qx, 11, qx + 4, 23, dw[0])
        c.fill_rect(qx + 1, 12, qx + 3, 22, q_bg)
        c.vline(qx + 1, 12, 22, q_hi)
        # Vertical brush calligraphy strokes down center (x=qx+2, y=13..19)
        c.set(qx + 2, 13, q_ink)
        c.set(qx + 2, 14, q_ink)
        if idx % 2 == 0:
            c.set(qx + 3, 14, q_ink)
        c.set(qx + 2, 16, q_ink)
        c.set(qx + 1 if idx == 2 else qx + 2, 17, q_ink)
        c.set(qx + 2, 18, q_ink)
        # Crisp bottom price tag ("750", "850", "350" at y=20..22)
        c.fill_rect(qx + 1, 20, qx + 3, 22, p_bg)
        c.set(qx + 1, 21, rd[3])
        c.set(qx + 3, 21, kr[0] if not is_red else rd[2])

    # Small yellow handwritten "おすすめ!" burst note pinned at far right (x=41..43, y=13..20)
    c.fill_rect(41, 13, 43, 20, yl[5])
    c.set(42, 13, rd[3])        # red thumbtack
    c.vline(42, 15, 18, rd[2])

    c.save("jp-j13-ramen-wall-menu")


# ==============================================================================
# 7. jp-j13-ramen-gyoza-grl (48x32, 3x2, Class B)
# Compact stainless-steel Japanese ramen-shop gyoza griddle sizzling with crisp
# golden pan-fried dumplings, metal lid and soy/chili oil bottles.
# ==============================================================================
def gen_ramen_gyoza_grl() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Stainless-Steel Prep Stand & Under-Shelf with Gyoza Plates (x=2..45, y=13..29)
    # Under-counter dark shadow & open stainless shelf (y=19..27)
    c.fill_rect(3, 19, 44, 27, st[0])
    c.fill_rect(4, 19, 43, 25, kr[1])
    c.hline(4, 43, 25, st[4])
    c.hline(4, 43, 26, st[2])
    # Stacked white oval ceramic gyoza serving dishes & metal batter/water jug on lower shelf
    for sx in (7, 16):
        c.fill_rect(sx, 21, sx + 7, 24, wh[5])
        c.hline(sx + 1, sx + 6, 21, wh[6])
        c.hline(sx, sx + 7, 23, cw[3])
    # Brass/golden sesame-oil tin on lower right shelf (x=28..34, y=20..24)
    c.fill_rect(28, 20, 34, 24, yl[3])
    c.stroke_rect(28, 20, 34, 24, dw[0])
    c.hline(29, 33, 21, yl[5])
    c.set(31, 22, rd[3])

    # Sturdy stainless legs (y=26..29)
    for lx in (3, 23, 42):
        c.fill_rect(lx, 19, lx + 2, 29, st[4])
        c.stroke_rect(lx, 19, lx + 2, 29, st[0])
        c.vline(lx + 1, 20, 28, st[5])

    # 3/4 Stainless Table Deck under Griddle & Condiments (x=2..45, y=12..18: 7px deep!)
    _draw_top_plane(c, 2, 12, 45, 18, st[0], st[3], st[4], st[5], wh[6], st[1])

    # 3. Twin-Zone Commercial Stainless Gyoza Griddle (x=3..33, y=4..17)
    # Outer stainless griddle box
    c.fill_rect(3, 5, 33, 17, st[0])
    c.fill_rect(4, 6, 32, 13, st[4])
    c.hline(4, 32, 5, wh[6])
    # Front control bezel of griddle (y=14..16): twin thermostat knobs, red pilot lamps & grease tray
    c.fill_rect(4, 14, 32, 16, st[3])
    c.fill_rect(7, 14, 9, 16, kr[1])
    c.set(8, 14, rd[4])
    c.set(11, 15, or_[5])       # glowing amber heat lamp
    c.fill_rect(14, 15, 21, 16, st[5])  # pull-out grease catch drawer
    c.fill_rect(25, 14, 27, 16, kr[1])
    c.set(26, 14, rd[4])
    c.set(29, 15, or_[5])

    # Left Zone (x=5..18, y=6..13): Open Seasoned Black Iron Teppan Sizzling with Crispy Golden Gyoza!
    c.fill_rect(5, 6, 18, 13, kr[0])
    c.fill_rect(6, 7, 17, 12, kr[1])
    # Golden lacy "hane" crust + two rows of 4 plump pan-fried gyoza dumplings!
    c.fill_rect(6, 7, 17, 12, cd[4])
    for row_y in (7, 10):
        for gx in (7, 10, 13, 15):
            c.hline(gx, gx + 1, row_y, or_[4])      # golden-brown seared crust top
            c.set(gx, row_y, yl[5])                 # crispy highlight
            c.hline(gx, gx + 1, row_y + 1, cr[6])   # tender steamed white pleated dumpling belly
    # Tiny white steam/sizzle dots rising from open iron griddle
    c.set(8, 3, wh[6])
    c.set(14, 2, cw[5])

    # Right Zone (x=19..31, y=3..13): Heavy Rectangular 3/4 Stainless Steaming Lid!
    _draw_top_plane(c, 19, 4, 31, 12, st[0], st[3], st[4], cw[5], wh[6], st[2])
    c.hline(20, 30, 12, st[5])
    # Sturdy wooden/black heat-proof bridge handle centered atop lid (x=23..27, y=3..6)
    c.fill_rect(23, 3, 27, 5, dw[0])
    c.hline(24, 26, 3, cd[5])
    c.hline(24, 26, 4, wd[3])
    # Wisps of white steam puffing from under steaming lid!
    c.set(21, 2, wh[6])
    c.set(31, 2, wh[5])
    c.set(32, 1, cw[4])

    # 4. Right Countertop Condiment & Metal Spatula Station (x=34..44, y=6..15)
    # Wooden condiment tray (x=35..44, y=11..15)
    c.fill_rect(35, 11, 44, 15, dw[0])
    c.fill_rect(36, 12, 43, 14, cd[4])
    # Dark soy sauce dispenser with red spout cap (x=36..37, y=7..13)
    c.fill_rect(36, 8, 37, 13, dw[1])
    c.hline(36, 37, 7, rd[3])
    c.set(36, 10, wh[6])        # white label
    # Glowing orange-red Rayu chili oil jar (x=39..40, y=9..13)
    c.fill_rect(39, 9, 40, 13, or_[4])
    c.hline(39, 40, 8, rd[4])
    c.set(39, 10, yl[5])
    # Clear rice-vinegar bottle (x=42..43, y=8..13)
    c.fill_rect(42, 8, 43, 13, cw[5])
    c.set(42, 7, yl[4])
    # Metal gyoza turner spatula resting at x=34, y=9..14
    c.vline(34, 9, 12, st[6])
    c.vline(34, 13, 14, wd[3])

    c.save("jp-j13-ramen-gyoza-grl")


# ==============================================================================
# 8. jp-j13-ramen-topping-bar (48x32, 3x2, Class B)
# Countertop chilled glass prep showcase holding stainless trays of sliced
# chashu pork, marinated soft-boiled eggs, bamboo menma and green scallions.
# ==============================================================================
def gen_ramen_topping_bar() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    pk = P["pink"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    fl = P["foliage"]
    gl = P["glass"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    bl = P["blue"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Lower Commercial Refrigerated Prep Table Base (x=2..45, y=16..29)
    # 3/4 Stainless Table Deck (y=15..19)
    _draw_top_plane(c, 2, 15, 45, 19, st[0], st[3], st[4], st[5], wh[6], st[1])
    # Two Chilled Stainless Under-Counter Doors + Compressor Vent Panel (y=20..27)
    c.fill_rect(2, 20, 45, 27, st[0])
    c.fill_rect(3, 20, 44, 26, st[4])
    # Left compressor louver grille + glowing cyan-blue "4°C" digital thermometer (x=4..12)
    c.fill_rect(4, 21, 11, 25, st[2])
    c.fill_rect(5, 21, 9, 22, kr[0])
    c.set(6, 21, gl[6])
    c.set(8, 21, bl[5])
    for ly in (23, 25):
        c.hline(5, 10, ly, st[1])
    # Twin chilled cabinet doors (x=13..28, x=29..43)
    c.stroke_rect(13, 20, 28, 26, st[2])
    c.stroke_rect(29, 20, 43, 26, st[2])
    c.vline(26, 22, 24, st[1])  # recessed door pull
    c.vline(31, 22, 24, st[1])
    # Short stainless feet (y=27..29)
    for lx in (4, 23, 41):
        c.fill_rect(lx, 27, lx + 2, 29, st[3])
        c.vline(lx, 27, 29, st[5])

    # 3. Countertop Chilled Glass Topping Showcase (ネタケース, x=3..44, y=3..17)
    # Outer stainless & chilled glass box
    c.fill_rect(3, 3, 44, 17, st[0])
    # 3/4 Top Glass Canopy Roof (x=3..44, y=3..8: 6px deep!)
    c.fill_rect(4, 4, 43, 7, gl[4])
    c.hline(4, 43, 4, cw[5])    # rear stainless hinge bar
    c.hline(4, 43, 7, wh[6])    # crisp front glass bevel edge!
    c.hline(4, 43, 8, st[5])    # stainless top front frame rail
    # Crisp diagonal white specular glass reflections on top canopy
    c.line(8, 6, 11, 4, gl[6])
    c.line(23, 6, 26, 4, wh[6])
    c.line(36, 6, 39, 4, gl[6])

    # Chilled Interior Well with 4 Stainless Gastronorm Hotel Pans (x=4..43, y=9..15)
    c.fill_rect(4, 9, 43, 15, st[2])

    # Pan 1 (x=5..13, y=9..14): Braised Sliced Chashu Pork Belly (チャーシュー)
    c.fill_rect(5, 9, 13, 14, st[1])
    for cx_p in (6, 8, 10, 11):
        c.fill_rect(cx_p, 10, cx_p + 1, 13, pk[4])
        c.set(cx_p, 10, wd[3])      # caramelized soy-braised pork crust
        c.set(cx_p + 1, 11, cr[6])  # tender white pork marbling
        c.set(cx_p, 13, pk[3])

    # Pan 2 (x=15..23, y=9..14): Soy-Marinated Soft-Boiled Ajitama Eggs (味玉)
    c.fill_rect(15, 9, 23, 14, st[1])
    eggs = [(16, 10), (20, 10), (16, 12), (20, 12)]
    for ex, ey in eggs:
        c.fill_rect(ex, ey, ex + 2, ey + 1, wh[6])  # bright white egg albumen
        c.set(ex + 1, ey, or_[4])                   # rich jammy orange-gold yolk!
        c.set(ex + 2, ey + 1, cd[4])                # marinated amber soy exterior

    # Pan 3 (x=25..33, y=9..14): Seasoned Bamboo Menma & Pink-Swirl Narutomaki
    c.fill_rect(25, 9, 33, 14, st[1])
    # Golden-tan bamboo menma strips on left half (x=26..29)
    for mx in range(26, 30):
        c.vline(mx, 10, 13, cd[5] if mx % 2 == 0 else yl[3])
    # White-and-pink spiral Narutomaki fishcake slices on right half (x=30..32)
    c.fill_rect(30, 10, 32, 13, wh[6])
    c.set(31, 11, pk[4])
    c.set(31, 13, pk[4])

    # Pan 4 (x=35..42, y=9..14): Fresh Chopped Emerald Scallions (刻みネギ) & Roasted Nori
    c.fill_rect(35, 9, 42, 14, st[1])
    # Lush mound of chopped green negi (x=35..39, y=10..13)
    c.fill_rect(35, 10, 39, 13, gr[3])
    for nx, ny, nc in ((36, 10, gr[5]), (38, 10, fl[6]), (35, 11, gr[4]), (37, 11, wh[6]), (39, 12, gr[5]), (36, 12, fl[5])):
        c.set(nx, ny, nc)
    # Neat upright stack of dark-green roasted nori sheets (x=40..42, y=10..13)
    c.fill_rect(40, 10, 42, 13, kr[0])
    c.vline(40, 10, 13, fl[1])

    # Front glass window gleam & lower stainless showcase rail (y=15..16)
    c.set(7, 10, wh[6])
    c.set(27, 10, gl[6])
    c.hline(4, 43, 15, cw[4])
    c.hline(4, 43, 16, st[4])

    c.save("jp-j13-ramen-topping-bar")


# ==============================================================================
# 9. jp-j13-ramen-lantern-rd (32x48, 2x3, Class A)
# Glowing tall red oval Japanese ramen-shop outdoor akachochin lantern hanging
# beside a timber corner post.
# ==============================================================================
def gen_ramen_lantern_rd() -> None:
    c = Canvas(32, 48)
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kw = P["kawara"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadows (under post base + subtle warm shadow under hanging lantern)
    c.shadow_rect(15, 41, 29, 46, pv[0], pv[1])
    c.shadow_oval(11.0, 44.0, 5.5, 1.8, pv[0], pv[1])

    # 2. Sturdy Weathered Cedar Shop Corner Post & Stone Plinth (x=20..27, y=6..45)
    c.fill_rect(20, 6, 27, 40, dw[0])
    c.fill_rect(21, 7, 26, 39, wd[3])
    c.vline(21, 7, 39, cd[4])   # warm top-left lit corner edge
    c.vline(22, 7, 39, wd[4])
    c.vline(26, 7, 39, wd[2])   # shaded right side of timber post
    # Wood grain knots
    for ky in (14, 24, 33):
        c.set(24, ky, dw[2])

    # Heavy Cut-Granite Corner Plinth Stone at Base of Post (x=19..28, y=39..45)
    _draw_top_plane(c, 19, 39, 28, 42, st[0], st[3], st[4], st[5], wh[5], st[1])
    c.fill_rect(19, 42, 28, 45, st[0])
    c.fill_rect(20, 42, 27, 44, st[3])
    c.vline(20, 42, 44, st[4])

    # Small Stacked Cedar Noodle Delivery Crate / Shop Sign Block beside Post Base (x=14..19, y=38..44)
    _draw_top_plane(c, 14, 38, 19, 41, dw[0], wd[3], cd[4], cd[5], cr[5], dw[1])
    c.fill_rect(14, 41, 19, 44, dw[0])
    c.fill_rect(15, 41, 18, 43, cd[3])
    c.set(16, 42, rd[3])        # crimson shop seal stamp

    # 3. Cantilevered Timber Bracket Arm & 3/4 Mini Kawara Rain-Hood Eave (x=4..28, y=2..9)
    # 3/4 Pitched Kawara Mini-Eave Roof (6px deep: y=2..7)
    c.fill_rect(4, 2, 28, 7, kw[0])
    c.hline(5, 27, 2, kw[5])
    for rx in range(5, 28):
        rib = (rx % 3 == 0)
        c.set(rx, 3, kw[5] if rib else kw[3])
        c.set(rx, 4, kw[4] if rib else kw[2])
        c.set(rx, 5, kw[6] if rib else kw[3])
    # Cedar horizontal cantilever arm & diagonal knee brace into post (y=6..12)
    c.fill_rect(5, 6, 27, 8, dw[0])
    c.hline(6, 26, 7, cd[5])
    c.line(16, 8, 20, 12, dw[0])
    c.line(17, 8, 20, 11, cd[4])

    # Iron hanging hook at x=11, y=8..10
    c.vline(11, 8, 10, kr[2])
    c.set(12, 9, st[5])

    # 4. Tall Glowing Red Oval Akachochin Paper Lantern (x=4..18, y=10..37)
    # Top 3/4 Black Lacquered Lantern Rim Cap (x=7..15, y=10..12)
    c.fill_rect(7, 10, 15, 12, kr[0])
    c.hline(8, 14, 10, kr[4])
    c.hline(8, 14, 11, kr[2])

    # Plump Tall Oval Glowing Red Paper Body (cx=11.0, cy=23.0, rx=7.2, ry=11.2 -> y=12..34)
    cx, cy, rx, ry = 11.0, 23.0, 7.2, 11.2
    for y in range(12, 35):
        for x in range(3, 20):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.84:
                    col = rd[0]
                else:
                    # Warm glowing core shifted slightly top-left!
                    gdx = (x - (cx - 1.2)) / rx
                    gdy = (y - (cy - 1.5)) / ry
                    gd2 = gdx * gdx + gdy * gdy
                    if gd2 < 0.16:
                        col = or_[5]
                    elif gd2 < 0.36:
                        col = rd[4]
                    elif gd2 < 0.64:
                        col = rd[3]
                    else:
                        col = rd[2]
                    # Pleated bamboo horizontal lantern ribs every 3px!
                    if y % 3 == 0 and d2 < 0.80:
                        col = rd[3] if col == or_[5] else (rd[2] if col in (rd[4], rd[3]) else rd[1])
                c.set(x, y, col)

    # Bold Vertical Ramen Calligraphy ("らーめん") down the Glowing Lantern Center (x=9..13, y=14..31)
    # Warm cream halo pixels + crisp dark kuro brush strokes so it pops like a lit paper lantern!
    c.fill_rect(10, 14, 12, 31, or_[5])
    c.set(9, 15, yl[5])
    c.set(9, 22, yl[5])
    # "ら" (y=14..18)
    for px, py in ((11, 14), (10, 15), (10, 16), (11, 16), (12, 17), (11, 18)):
        c.set(px, py, kr[0])
    # "ー" (vertical dash bar: x=11, y=20..22)
    c.vline(11, 20, 22, kr[0])
    # "め" (y=24..27)
    for px, py in ((10, 24), (11, 25), (12, 24), (12, 26), (10, 26), (11, 27)):
        c.set(px, py, kr[0])
    # "ん" (y=29..31)
    for px, py in ((11, 29), (10, 30), (10, 31), (12, 31)):
        c.set(px, py, kr[0])

    # Bottom Black Lacquered Lantern Cap & Golden/Red Cord Tassel (y=34..39)
    c.fill_rect(7, 34, 15, 36, kr[0])
    c.hline(8, 14, 35, kr[3])
    c.vline(11, 37, 39, yl[4])
    c.set(10, 39, rd[3])
    c.set(12, 39, yl[5])

    c.save("jp-j13-ramen-lantern-rd")


# ==============================================================================
# 10. jp-j13-ramen-water-self (32x48, 2x3, Class A)
# Compact Japanese ramen-shop self-service chilled water dispenser station with
# stacked blue/clear plastic tumblers and tissue box.
# ==============================================================================
def gen_ramen_water_self() -> None:
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    cr = P["cream"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow
    c.shadow_rect(4, 42, 28, 46, pv[0], pv[1])

    # 2. Tall Self-Service Water Dispenser Cabinet & 3/4 Top Cup Shelf (x=5..26, y=5..44)
    # Deep 6px 3/4 Stainless/Cool-White Top Tray (y=5..10)
    _draw_top_plane(c, 5, 5, 26, 10, st[0], cw[2], cw[4], cw[5], wh[6], st[1])

    # Atop the Machine (y=1..8): Two Stacks of Translucent Blue Plastic Tumblers + Tissue Box!
    # Cup Stack 1 (x=7..10, y=1..7) & Cup Stack 2 (x=12..15, y=2..7)
    for sx, sy_top in ((7, 1), (12, 2)):
        c.fill_rect(sx, sy_top, sx + 3, 7, gl[2])
        c.fill_rect(sx + 1, sy_top + 1, sx + 2, 7, gl[5])
        # Nested cup rims every 2px + crisp white specular gleam!
        for cy_rim in range(sy_top, 7, 2):
            c.hline(sx, sx + 3, cy_rim, gl[6])
            c.set(sx + 1, cy_rim, wh[6])

    # White-and-Blue Tissue Box with Fluffy White Tissue Puff on Right Top (x=17..24, y=2..8)
    c.fill_rect(17, 4, 24, 8, bl[1])
    c.fill_rect(18, 5, 23, 7, wh[5])
    c.hline(18, 23, 6, bl[4])   # classic Japanese tissue box blue wave stripe
    # Fluffy white tissue standing out of top slot (x=19..22, y=1..4)
    c.fill_rect(19, 2, 22, 4, wh[6])
    c.set(20, 1, wh[6])
    c.set(22, 3, cw[4])

    # 3. Upper Front Sign Fascia ("セルフお水" / Cold Water Controls, y=11..15)
    c.fill_rect(5, 11, 26, 43, st[0])
    c.fill_rect(6, 11, 25, 15, bl[3])
    c.hline(6, 25, 11, bl[5])
    # Clean white pixel characters & cold/chill indicator LEDs
    for tx in (8, 10, 13, 15, 17):
        c.set(tx, 13, wh[6])
    c.fill_rect(20, 12, 23, 14, kr[0])
    c.set(21, 13, gr[4])        # green "適温/冷水" chill ready LED
    c.set(22, 13, gl[6])

    # 4. Recessed Stainless Water Dispensing Alcove & Drip Grate (x=6..25, y=16..28)
    c.fill_rect(6, 16, 25, 28, cw[4])
    c.vline(6, 16, 28, wh[6])
    c.vline(25, 16, 28, cw[2])
    # Deep recessed stainless splash niche (x=8..23, y=16..27)
    c.fill_rect(8, 16, 23, 27, st[1])
    c.fill_rect(9, 17, 22, 24, st[2])
    # Left Spout: Ice Water ("冷水" blue push button + chrome nozzle + filled cup!)
    c.fill_rect(11, 17, 14, 18, bl[4])
    c.vline(12, 19, 20, st[6])  # chrome water nozzle
    c.vline(12, 21, 22, gl[6])  # sparkling chilled water stream into cup!
    # Clear blue tumbler sitting on grate catching ice water (x=11..14, y=22..25)
    c.fill_rect(11, 22, 14, 25, gl[4])
    c.vline(11, 22, 25, wh[6])
    c.hline(11, 14, 22, gl[6])

    # Right Spout: Cold Barley/Oolong Tea or Ice Dispenser ("麦茶" teal button + chrome push lever)
    c.fill_rect(17, 17, 20, 18, tl[3])
    c.vline(18, 19, 20, st[5])
    c.fill_rect(18, 21, 19, 23, st[3])  # push-back cup lever

    # Perforated Stainless Drip-Tray Grate at y=25..27
    c.fill_rect(8, 25, 23, 27, st[4])
    c.hline(8, 23, 25, wh[6])
    for gx in range(9, 23, 2):
        c.set(gx, 26, st[1])

    # 5. Lower Cool-White Steel Cabinet with Spare Cup Cubby & Louvered Vent Door (y=29..44)
    c.fill_rect(6, 29, 25, 42, cw[4])
    c.vline(6, 29, 42, wh[5])
    c.vline(25, 29, 42, cw[2])
    # Open middle cubby shelf holding spare wooden toothpick jar & folded napkins (x=8..23, y=30..35)
    c.fill_rect(8, 30, 23, 35, st[1])
    c.hline(8, 23, 35, cw[5])
    # Tray of spare sky-blue tumblers (x=9..15, y=31..34)
    c.fill_rect(9, 32, 15, 34, gl[5])
    c.hline(9, 15, 32, wh[6])
    # Napkin holder & wooden toothpick cup (x=17..22, y=31..34)
    c.fill_rect(17, 31, 20, 34, wh[6])
    c.fill_rect(21, 32, 22, 34, cd[4])
    c.set(21, 31, cr[5])

    # Lower compressor panel with cooling louver slots (x=8..23, y=37..41)
    c.stroke_rect(8, 37, 23, 41, cw[2])
    for ly in (38, 40):
        c.hline(10, 21, ly, st[2])

    # Dark steel base feet (y=43..44)
    c.fill_rect(6, 43, 9, 44, kr[0])
    c.fill_rect(22, 43, 25, 44, kr[0])

    c.save("jp-j13-ramen-water-self")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-ramen-ticket-mch", 2, 3, "A"),
    ("jp-j13-ramen-counter-rd", 4, 2, "B"),
    ("jp-j13-ramen-noodle-vat", 4, 2, "B"),
    ("jp-j13-ramen-broth-pots", 3, 2, "B"),
    ("jp-j13-ramen-noren-red", 3, 2, "A"),
    ("jp-j13-ramen-wall-menu", 3, 2, "A"),
    ("jp-j13-ramen-gyoza-grl", 3, 2, "B"),
    ("jp-j13-ramen-topping-bar", 3, 2, "B"),
    ("jp-j13-ramen-lantern-rd", 2, 3, "A"),
    ("jp-j13-ramen-water-self", 2, 3, "A"),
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
        "J13 Ramen, Izakaya, Sushi & Teppan - Batch j13_b01 Ramen Shop (4x QA + 1x | fable-city.json)",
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
    gen_ramen_ticket_mch()
    gen_ramen_counter_rd()
    gen_ramen_noodle_vat()
    gen_ramen_broth_pots()
    gen_ramen_noren_red()
    gen_ramen_wall_menu()
    gen_ramen_gyoza_grl()
    gen_ramen_topping_bar()
    gen_ramen_lantern_rd()
    gen_ramen_water_self()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
