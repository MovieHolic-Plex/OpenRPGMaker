#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c06_b03
(한국 고깃집·포차·분식·백반 10종)
Strict 3/4 orthographic projection, 100% locked to fable-city.json,
binary alpha (0 or 255), 0 pure-black (#000000) pixels.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


def draw_soju_bottle(c: Canvas, x: int, y_bottom: int, blue_brand: bool = False) -> None:
    """Draw a tiny crisp 3x8 iconic Korean soju bottle standing upright."""
    ramp = P["glass"] if blue_brand else P["green"]
    # Cap & neck (2 rows + 1 row)
    c.set(x + 1, y_bottom - 7, P["white"][6] if blue_brand else P["green"][4])
    c.set(x + 1, y_bottom - 6, ramp[2])
    # Shoulder
    c.set(x, y_bottom - 5, ramp[1])
    c.set(x + 1, y_bottom - 5, ramp[4])
    c.set(x + 2, y_bottom - 5, ramp[0])
    # Body upper
    c.set(x, y_bottom - 4, ramp[3])
    c.set(x + 1, y_bottom - 4, ramp[5])
    c.set(x + 2, y_bottom - 4, ramp[1])
    # White label band (2px tall)
    c.set(x, y_bottom - 3, P["coolwhite"][4])
    c.set(x + 1, y_bottom - 3, P["white"][6])
    c.set(x + 2, y_bottom - 3, P["blue"][3] if blue_brand else P["green"][3])
    c.set(x, y_bottom - 2, P["white"][5])
    c.set(x + 1, y_bottom - 2, P["red"][3] if not blue_brand else P["blue"][4])
    c.set(x + 2, y_bottom - 2, P["coolwhite"][2])
    # Lower glass base
    c.set(x, y_bottom - 1, ramp[2])
    c.set(x + 1, y_bottom - 1, ramp[3])
    c.set(x + 2, y_bottom - 1, ramp[0])
    c.set(x, y_bottom, ramp[0])
    c.set(x + 1, y_bottom, ramp[1])
    c.set(x + 2, y_bottom, ramp[0])


def draw_mini_pocha_stool(c: Canvas, x0: int, y0: int, is_blue: bool = False) -> None:
    """Draw a 7x11 miniature plastic pocha stool in front of the pojangmacha stall."""
    r = P["blue"] if is_blue else P["red"]
    # Ground shadow
    c.hline(x0, x0 + 6, y0 + 10, P["asphalt"][0])
    # Rear legs (depth-offset higher and darker)
    c.vline(x0 + 1, y0 + 5, y0 + 8, r[1])
    c.vline(x0 + 5, y0 + 5, y0 + 8, r[0])
    # Front legs
    c.vline(x0, y0 + 4, y0 + 9, r[1])
    c.vline(x0 + 1, y0 + 6, y0 + 9, r[3])
    c.vline(x0 + 6, y0 + 4, y0 + 9, r[0])
    c.vline(x0 + 5, y0 + 6, y0 + 9, r[2])
    # Cross brace
    c.hline(x0 + 1, x0 + 5, y0 + 5, r[1])
    # 3/4 Seat top (4px tall rounded top + 1px front lip)
    c.hline(x0 + 1, x0 + 5, y0, r[0])
    c.hline(x0, x0 + 6, y0 + 1, r[4])
    c.set(x0, y0 + 1, r[1])
    c.set(x0 + 6, y0 + 1, r[1])
    c.hline(x0, x0 + 6, y0 + 2, r[3])
    c.set(x0 + 1, y0 + 1, r[5])
    c.set(x0 + 3, y0 + 2, r[0])  # Iconic center finger hole
    c.set(x0, y0 + 2, r[1])
    c.set(x0 + 6, y0 + 2, r[0])
    c.hline(x0 + 1, x0 + 5, y0 + 3, r[4])
    c.hline(x0 + 1, x0 + 5, y0 + 4, r[1])


# ==============================================================================
# 1. mo2k-c06-kbbq-table-hood (3x3 -> 48x48, Class B)
# ==============================================================================
def gen_kbbq_table_hood() -> None:
    c = Canvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    rt = P["rooftile"]
    og = P["orange"]

    # Ground contact shadow
    c.rect(6, 44, 42, 46, P["asphalt"][0])
    c.ellipse_fill(23.5, 44.5, 10.0, 2.2, P["asphalt"][0])

    # Left & Right square stainless table legs
    for lx in (6, 38):
        c.rect(lx, 34, lx + 3, 44, st[0])
        c.vline(lx + 1, 34, 43, st[4])
        c.vline(lx + 2, 34, 43, st[2])
        c.hline(lx, lx + 3, 44, P["kuro"][0])
    # Rear legs peeking slightly inward (depth offset)
    c.rect(10, 34, 12, 41, st[1])
    c.vline(11, 34, 40, st[2])
    c.rect(35, 34, 37, 41, st[0])
    c.vline(36, 34, 40, st[1])

    # Central under-table cylindrical charcoal/ash collector drum (x=16..31, y=34..44)
    cyl_cols = [
        st[0], st[1], st[2], st[4], st[5], cw[4], st[5], st[4],
        st[3], st[3], st[2], st[2], st[1], st[1], st[0], st[0],
    ]
    for dx, col in enumerate(cyl_cols):
        x = 16 + dx
        y_end = 44 if 2 <= dx <= 13 else 43
        c.vline(x, 34, y_end, col)
    c.hline(18, 29, 44, st[0])
    c.hline(17, 30, 38, st[1])  # Drum seam band
    # Ash damper door & vent on drum
    c.rect(21, 39, 26, 42, st[1])
    c.rect(22, 40, 25, 41, st[3])
    c.set(25, 40, st[0])

    # Table front apron & side cutlery drawer (x=4..43, y=31..35)
    c.hline(4, 43, 31, st[6])       # 1px crisp front bullnose edge
    c.set(4, 31, st[1])
    c.set(43, 31, st[1])
    c.hline(4, 43, 32, st[3])       # Lower lip
    c.hline(4, 43, 33, st[0])       # 1px overhang shadow
    c.rect(5, 34, 42, 36, st[2])    # Apron face
    c.vline(5, 32, 36, st[0])
    c.vline(42, 32, 36, st[0])
    c.hline(5, 42, 36, st[0])
    # Gas / damper control dial on left apron
    c.rect(9, 34, 12, 35, P["kuro"][1])
    c.set(10, 34, P["red"][4])
    # Utensil/napkin drawer on right apron
    c.rect(31, 34, 38, 35, st[3])
    c.hline(33, 36, 35, st[5])

    # Deep 3/4 Rectangular Brushed Stainless Tabletop (x=4..43, y=19..30 -> 12px deep!)
    c.rect(4, 19, 43, 30, st[4])
    c.box_outline(4, 19, 43, 30, st[0])
    c.hline(5, 42, 20, st[5])
    # Smooth diagonal brushed metallic band (clean so small dishes read crisply)
    for y in range(20, 30):
        for x in range(5, 43):
            band = x + y * 2
            if 26 <= band <= 33 or 52 <= band <= 57:
                c.set(x, y, st[5])
            elif band in (29, 30) and x < 24:
                c.set(x, y, cw[4])
            elif x > 38 and y > 24:
                c.set(x, y, st[3])

    # Recessed Round Korean Charcoal Roaster Grill (불판, center cx=23.5, cy=25.0)
    c.ellipse_fill(23.5, 25.0, 9.2, 4.8, st[1])       # Outer socket shadow
    c.ellipse_fill(23.5, 25.0, 8.3, 4.2, P["yellow"][2])  # Brass water-ring rim
    c.ellipse_fill(23.5, 24.8, 7.6, 3.7, P["yellow"][4])
    c.ellipse_fill(23.5, 25.1, 6.8, 3.2, P["ink"][0])     # Charcoal pit

    # Glowing red-orange charcoal embers beneath grill grate
    ember_pts = [
        (19, 25, P["red"][3]), (20, 24, P["orange"][4]), (21, 26, P["red"][4]),
        (23, 25, P["orange"][5]), (24, 24, P["yellow"][4]), (25, 26, P["orange"][3]),
        (27, 25, P["red"][4]), (26, 24, P["red"][3]), (22, 24, P["red"][3]),
    ]
    for ex, ey, ecol in ember_pts:
        c.set(ex, ey, ecol)

    # Slotted grill plate grate bars
    for gx in range(18, 30, 2):
        c.vline(gx, 23, 27, st[3])

    # Sizzling Pork Belly Strips (삼겹살 3줄 + 마늘)
    # Strip 1 (upper)
    c.hline(19, 25, 23, P["aka"][4])
    c.set(20, 23, P["kinari"][4])
    c.set(23, 23, P["pink"][4])
    c.set(22, 23, P["brick"][2])
    # Strip 2 (middle sizzling)
    c.hline(19, 27, 25, P["pink"][4])
    c.set(20, 25, P["kinari"][5])
    c.set(22, 25, P["aka"][3])
    c.set(24, 25, P["kinari"][4])
    c.set(26, 25, P["brick"][3])
    # Strip 3 (lower seared)
    c.hline(21, 27, 26, P["aka"][5])
    c.set(23, 26, P["brick"][2])
    c.set(25, 26, P["kinari"][4])
    # Roasting garlic cloves & onion slice on grill edge
    c.set(27, 23, P["cream"][5])
    c.set(28, 24, P["cream"][4])
    c.set(18, 25, P["white"][5])

    # Left side of tabletop: Ssam basket (상추·깻잎), Kimchi dish, Silver tongs
    # Green ssam basket (x=6..12, y=20..24)
    c.rect(6, 21, 12, 24, P["wood"][2])
    c.rect(7, 20, 11, 23, P["foliage"][3])
    c.set(8, 20, P["foliage"][5])
    c.set(9, 21, P["foliage"][6])
    c.set(10, 21, P["green"][4])
    c.set(7, 22, P["foliage"][4])
    c.set(11, 22, P["foliage"][2])
    # Red Kimchi porcelain dish (x=7..11, y=26..28)
    c.rect(7, 26, 11, 28, cw[5])
    c.rect(8, 26, 10, 27, P["red"][3])
    c.set(9, 26, P["orange"][4])
    # Ssamjang mini dish (x=13..15, y=27..29)
    c.rect(13, 27, 15, 29, cw[4])
    c.set(14, 28, P["brick"][4])
    # Silver BBQ tongs resting at (13..15, 21..24)
    c.set(13, 21, st[6])
    c.set(14, 22, st[5])
    c.set(15, 23, st[6])
    c.set(14, 23, st[2])

    # Right side of tabletop: Emerald Soju bottle + 2 shot glasses + dipping dishes
    draw_soju_bottle(c, 38, 24, blue_brand=False)
    # Two clear soju shot glasses
    c.rect(34, 22, 35, 23, cw[5])
    c.set(35, 23, P["glass"][4])
    c.rect(35, 26, 36, 27, cw[5])
    c.set(36, 27, P["glass"][4])
    # Sesame oil dish & garlic plate on right
    c.rect(32, 28, 34, 29, cw[4])
    c.set(33, 28, P["yellow"][3])
    c.rect(38, 27, 41, 29, cw[5])
    c.set(39, 28, P["cream"][5])
    c.set(40, 28, P["foliage"][4])

    # Class B Slim Overhead Copper Exhaust Hood (x=16..31, y=0..17)
    # Ceiling flange collar
    c.rect(20, 0, 27, 1, st[1])
    c.hline(21, 26, 0, st[4])
    c.hline(21, 26, 1, st[2])

    # Slim 4px telescopic accordion copper duct (x=22..25, y=2..11)
    for y in range(2, 9):
        if y % 2 == 0:
            # Raised accordion ring
            c.set(21, y, rt[1])
            c.set(22, y, og[4])
            c.set(23, y, og[5])
            c.set(24, y, rt[4])
            c.set(25, y, rt[2])
            c.set(26, y, rt[0])
        else:
            # Recessed crease
            c.set(22, y, rt[2])
            c.set(23, y, og[3])
            c.set(24, y, rt[2])
            c.set(25, y, rt[0])

    # Rigid copper lower tube & damper knob (y=9..11)
    for y in range(9, 12):
        c.set(22, y, rt[1])
        c.set(23, y, og[5] if y != 10 else P["cream"][5])
        c.set(24, y, og[3])
        c.set(25, y, rt[1])
    # Damper key & dual pull handles
    c.hline(19, 21, 11, st[3])
    c.set(19, 12, st[4])
    c.hline(26, 28, 11, st[2])
    c.set(28, 12, st[1])

    # Flared conical copper bell nozzle (y=12..16, slim Class B intake rim)
    bell_spans = [
        (12, 20, 27),
        (13, 18, 29),
        (14, 17, 30),
        (15, 16, 31),
    ]
    for y, x0, x1 in bell_spans:
        w_span = x1 - x0
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, w_span)
            if x == x0 or x == x1:
                col = rt[0]
            elif t < 0.22:
                col = rt[3]
            elif t < 0.42:
                col = og[5] if y == 13 else og[4]
            elif t < 0.65:
                col = og[3]
            elif t < 0.85:
                col = rt[2]
            else:
                col = rt[1]
            c.set(x, y, col)
    c.set(21, 13, P["cream"][5])  # Specular copper highlight

    # Slim 2px dark elliptical hood intake underside + rolled stainless grease rim
    c.hline(16, 31, 16, st[4])
    c.set(16, 16, st[1])
    c.set(31, 16, st[0])
    c.hline(17, 30, 17, P["ink"][0])
    c.set(17, 17, st[2])
    c.set(30, 17, st[1])

    # Subtle savory grill smoke wisps rising into hood
    c.set(21, 18, cw[5])
    c.set(25, 19, cw[4])
    c.set(23, 20, cw[4])

    c.save("mo2k-c06-kbbq-table-hood")


# ==============================================================================
# 2. mo2k-c06-pocha-round-tbl (2x2 -> 32x32, Class A)
# ==============================================================================
def gen_pocha_round_tbl() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]

    # Ground contact shadow
    c.ellipse_fill(15.5, 28.5, 11.2, 2.8, P["asphalt"][0])

    # Ribbed Pocha Steel Drum Base (x=7..24, y=16..29)
    drum_x0, drum_x1 = 7, 24
    for x in range(drum_x0, drum_x1 + 1):
        dx = (x - 15.5) / 8.5
        curve = int(round(1.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        y_bot = 27 + curve
        t = (x - drum_x0) / (drum_x1 - drum_x0)
        if x in (drum_x0, drum_x1):
            base_c = nv[0]
            rib_c = nv[0]
        elif t < 0.18:
            base_c = nv[2]
            rib_c = bl[3]
        elif t < 0.38:
            base_c = nv[3]
            rib_c = bl[4]
        elif t < 0.62:
            base_c = nv[2]
            rib_c = nv[3]
        elif t < 0.82:
            base_c = nv[1]
            rib_c = nv[2]
        else:
            base_c = nv[0]
            rib_c = nv[1]

        for y in range(16, y_bot + 1):
            if y == y_bot:
                c.set(x, y, nv[0])
            elif y in (20, 24):
                c.set(x, y, rib_c)
            elif y in (21, 25):
                c.set(x, y, nv[0])
            elif y <= 18:
                c.set(x, y, nv[0] if t > 0.5 else nv[1])  # Tabletop overhang shadow on drum
            else:
                c.set(x, y, base_c)

    # Round 3/4 Brushed Stainless Tabletop (cx=15.5, cy=10.5, rx=13.5, ry=6.5 -> y=4..17)
    # First draw thick rolled stainless lower lip (cy=11.5)
    c.ellipse_fill(15.5, 11.7, 13.6, 6.4, st[0])
    for y in range(5, 18):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 11.2) / 6.0
            if dx * dx + dy * dy <= 1.0:
                c.set(x, y, st[4] if x < 16 else st[2])

    # Top brushed stainless plate (cy=10.2, rx=13.2, ry=5.9)
    for y in range(4, 17):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.0
            dy = (y - 10.2) / 5.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.86:
                    # Crisp 3/4 rim highlight along front/left, dark outline along back/right
                    if y >= 11:
                        col = st[6] if x < 20 else st[5]
                    else:
                        col = st[1] if x > 18 else st[2]
                else:
                    band = x + y * 2
                    if 21 <= band <= 25:
                        col = cw[4] if band == 23 and x < 18 else st[5]
                    elif 34 <= band <= 37:
                        col = st[5]
                    elif x > 22:
                        col = st[3]
                    else:
                        col = st[4]
                c.set(x, y, col)

    # Sizzling Black Cast-Iron Spicy Stir-Fry Pan (제육/닭발 팬, center-left x=6..17, y=8..14)
    c.ellipse_fill(11.5, 11.3, 5.6, 3.0, P["kuro"][0])
    c.ellipse_fill(11.5, 11.0, 4.8, 2.4, P["red"][2])
    # Pan side loop handles
    c.set(5, 11, P["kuro"][1])
    c.set(17, 11, P["kuro"][1])
    # Spicy orange-red stir-fry chunks, scallions & sesame seeds
    food_pixels = [
        (9, 10, P["red"][4]), (10, 10, P["orange"][4]), (11, 10, P["red"][3]),
        (12, 10, P["orange"][5]), (13, 10, P["red"][4]), (14, 11, P["red"][3]),
        (8, 11, P["orange"][3]), (10, 11, P["yellow"][4]), (11, 11, P["foliage"][5]),
        (12, 11, P["red"][4]), (13, 11, P["orange"][4]), (9, 12, P["red"][3]),
        (11, 12, P["orange"][4]), (12, 12, P["foliage"][6]), (14, 12, P["orange"][3]),
    ]
    for fx, fy, fcol in food_pixels:
        c.set(fx, fy, fcol)

    # Two Iconic Green Korean Soju Bottles on back-right of table
    draw_soju_bottle(c, 19, 9, blue_brand=False)
    draw_soju_bottle(c, 23, 11, blue_brand=False)

    # Frosted Golden Beer Glass (맥주잔, x=19..21, y=11..14)
    c.rect(19, 11, 21, 14, P["yellow"][3])
    c.hline(19, 21, 11, P["white"][6])  # Foam head
    c.set(19, 12, P["yellow"][5])
    c.set(21, 13, P["orange"][2])
    c.hline(19, 21, 14, cw[3])

    # Two Soju Shot Glasses + Spoon/Chopsticks
    c.rect(15, 6, 16, 7, cw[5])
    c.set(16, 7, P["glass"][4])
    c.rect(16, 13, 17, 14, cw[5])
    c.set(17, 14, P["glass"][4])
    # Silver chopsticks on front-left
    c.hline(7, 11, 14, st[6])
    c.hline(13, 14, 7, cw[5])  # Small garlic/ssamjang dish
    c.set(13, 7, P["brick"][4])

    c.save("mo2k-c06-pocha-round-tbl")


# ==============================================================================
# 3. mo2k-c06-pocha-plastic-ch (1x1 -> 16x16, Class A)
# ==============================================================================
def gen_pocha_plastic_ch() -> None:
    c = Canvas(16, 16)
    rd = P["red"]
    bl = P["blue"]

    # Ground contact shadow
    c.rect(3, 14, 12, 15, P["asphalt"][0])
    c.set(2, 14, P["asphalt"][0])
    c.set(13, 14, P["asphalt"][0])

    # Rear legs (depth-offset higher & shaded)
    c.rect(4, 10, 5, 13, rd[0])
    c.vline(4, 10, 12, rd[1])
    c.rect(10, 10, 11, 13, rd[0])

    # Molded arch cross-brace under nested stools
    c.hline(4, 11, 10, rd[1])
    c.hline(5, 10, 9, bl[2])

    # Front splayed molded plastic legs (red bottom stool legs with blue inner nesting)
    # Front-left leg
    c.vline(2, 9, 14, rd[0])
    c.vline(3, 9, 14, rd[4])
    c.vline(4, 9, 13, rd[2])
    c.set(3, 14, rd[1])
    # Front-right leg
    c.vline(13, 9, 14, rd[0])
    c.vline(12, 9, 14, rd[2])
    c.vline(11, 9, 13, rd[3])
    c.set(12, 14, rd[0])

    # Stacked Stool Rims!
    # 3rd stool (bottom red rim at y=9)
    c.hline(2, 13, 9, rd[3])
    c.set(2, 9, rd[0])
    c.set(13, 9, rd[0])
    c.set(3, 9, rd[4])
    c.set(4, 9, rd[4])

    # 2nd stool (iconic nested BLUE pocha stool rim at y=7..8!)
    c.hline(2, 13, 8, bl[1])
    c.hline(3, 12, 8, bl[3])
    c.set(3, 8, bl[4])
    c.set(4, 8, bl[5])
    c.set(12, 8, bl[2])
    c.hline(2, 13, 7, bl[0])
    c.hline(3, 10, 7, bl[4])

    # Top Red Stool: 1px molded front lip (y=6) + 5px deep 3/4 seat top (y=1..5)!
    c.hline(2, 13, 6, rd[1])
    c.hline(3, 12, 6, rd[2])
    c.set(3, 6, rd[3])

    # 5px tall 3/4 rounded-square plastic seat top (y=1..5)
    c.hline(4, 11, 1, rd[0])
    c.hline(3, 12, 2, rd[4])
    c.set(3, 2, rd[1])
    c.set(12, 2, rd[0])
    c.set(4, 2, rd[5])
    c.set(5, 2, rd[5])

    for y in (3, 4):
        c.hline(2, 13, y, rd[3])
        c.set(2, y, rd[1])
        c.set(13, y, rd[0])
        c.set(3, y, rd[4])
        c.set(4, y, rd[4] if y == 3 else rd[3])
        c.set(12, y, rd[2])

    # Iconic center oval finger grab-hole in the middle of the plastic stool!
    c.set(7, 3, rd[0])
    c.set(8, 3, rd[0])
    c.set(7, 4, rd[5])
    c.set(8, 4, rd[4])

    # Crisp bright front bevel edge of top seat (y=5)
    c.hline(3, 12, 5, rd[4])
    c.set(4, 5, rd[5])
    c.set(5, 5, rd[5])
    c.set(2, 5, rd[1])
    c.set(13, 5, rd[0])

    c.save("mo2k-c06-pocha-plastic-ch")


# ==============================================================================
# 4. mo2k-c06-bunsik-tteok-pan (3x2 -> 48x32, Class A)
# ==============================================================================
def gen_bunsik_tteok_pan() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]

    # Ground contact shadow
    c.rect(2, 30, 46, 31, P["asphalt"][0])

    # Strict vertical rectangular body (x=1..46, y=3..29)
    # 1. Deep 3/4 Top Stainless Cooking Deck (x=1..46, y=3..15 -> 13px deep!)
    c.rect(1, 3, 46, 15, st[4])
    c.box_outline(1, 3, 46, 15, st[0])
    c.hline(2, 45, 4, st[5])  # Backsplash top rim

    # Partition dividers between 3 cooking bays
    c.rect(20, 4, 21, 15, st[5])
    c.rect(33, 4, 34, 15, st[5])

    # --- Bay 1: Bubbling Crimson Tteokbokki Flat Pan (떡볶이 철판, x=3..19, y=5..14) ---
    c.rect(3, 5, 19, 14, st[1])
    c.hline(3, 19, 5, st[2])  # Inner recessed pan wall
    c.rect(3, 6, 19, 14, rd[2])
    # Rich gochujang sauce shading & simmering hot spots
    for y in range(6, 15):
        for x in range(3, 20):
            if (x * 3 + y * 5) % 7 in (0, 1):
                c.set(x, y, rd[3])
            elif (x + y) % 9 == 0:
                c.set(x, y, rd[1])

    # Plump rice cake cylinders (떡볶이 떡, glazed orange-cream pills)
    tteoks = [
        (4, 7, 6, 7), (9, 7, 11, 7), (14, 8, 16, 8),
        (5, 10, 7, 10), (11, 10, 13, 10), (15, 11, 18, 11),
        (4, 12, 6, 12), (9, 13, 12, 13), (14, 13, 16, 13),
    ]
    for tx0, ty0, tx1, ty1 in tteoks:
        c.hline(tx0, tx1, ty0, og[4])
        c.set(tx0 + 1, ty0, P["cream"][5])
        c.set(tx1, ty0, rd[4])

    # Boiled egg halves (계란) & green scallions (파)
    c.rect(7, 8, 8, 9, P["white"][6])
    c.set(8, 9, yl[4])
    c.rect(16, 6, 17, 7, P["white"][6])
    c.set(17, 7, yl[4])
    for sx, sy in ((8, 11), (13, 8), (6, 13), (17, 13), (11, 6)):
        c.set(sx, sy, P["foliage"][5])

    # --- Bay 2: Crispy Golden Assorted Tempura Tray (모둠튀김, x=22..32, y=4..14) ---
    c.rect(22, 5, 32, 14, st[2])
    c.hline(22, 32, 5, st[3])
    # Cohesive golden fried tempura clusters & dark-nori gimmari rolls
    c.rect(23, 6, 31, 13, yl[2])  # Warm golden tempura bed base
    tempura_px = [
        # Crispy fried shrimp 1 (top-left) with red-orange tail tip
        (23, 5, og[4]), (24, 5, yl[5]), (25, 5, P["cream"][5]), (26, 5, yl[4]),
        (24, 6, yl[4]), (25, 6, yl[5]), (26, 6, og[3]),
        # Gimmari roll 1 (김말이 dark seaweed core + golden batter coat)
        (28, 5, yl[4]), (29, 5, P["kuro"][0]), (30, 5, P["kuro"][1]), (31, 5, yl[3]),
        (28, 6, yl[5]), (29, 6, P["kuro"][1]), (30, 6, yl[4]),
        # Sweet potato & squid tempura rounds (middle)
        (23, 8, yl[5]), (24, 8, P["cream"][6]), (25, 8, yl[4]), (26, 8, og[3]),
        (23, 9, yl[4]), (24, 9, yl[5]), (25, 9, og[3]),
        (27, 8, yl[4]), (28, 8, P["cream"][5]), (29, 8, yl[5]), (30, 8, og[3]),
        (27, 9, og[3]), (28, 9, yl[4]), (29, 9, yl[3]),
        # Gimmari roll 2 (lower-left)
        (23, 11, yl[4]), (24, 11, P["kuro"][0]), (25, 11, P["kuro"][1]), (26, 11, yl[5]),
        (24, 12, yl[3]), (25, 12, P["kuro"][0]), (26, 12, og[3]),
        # Crispy fried shrimp 2 (lower-right)
        (28, 11, P["cream"][5]), (29, 11, yl[5]), (30, 11, yl[4]), (31, 11, og[4]),
        (27, 12, yl[4]), (28, 12, yl[5]), (29, 12, og[3]), (30, 12, yl[3]),
        (24, 13, yl[4]), (26, 13, yl[4]), (28, 13, yl[4]), (30, 13, og[3]),
    ]
    for tx, ty, tcol in tempura_px:
        c.set(tx, ty, tcol)

    # --- Bay 3: Steaming Odeng Skewer Broth Vat (어묵탕, x=35..44, y=5..14) ---
    c.rect(35, 5, 44, 14, st[1])
    c.rect(35, 6, 44, 14, P["straw"][2])
    # 4-compartment stainless divider cross inside broth vat
    c.vline(39, 5, 14, st[4])
    c.hline(35, 44, 10, st[4])
    # Folded golden fishcakes soaking in broth + wooden skewer sticks poking up!
    odeng_skewers = [
        (36, 3, 6), (38, 4, 7), (41, 3, 6), (43, 4, 7),
        (36, 8, 11), (38, 9, 12), (41, 8, 11), (43, 9, 12),
    ]
    for sx, sy_top, sy_cake in odeng_skewers:
        c.vline(sx, sy_top, sy_cake - 1, P["cedar"][6])
        c.set(sx, sy_cake, P["cream"][5])
        c.set(sx + 1 if sx % 2 == 0 else sx - 1, sy_cake + 1, P["straw"][4])
        c.set(sx, sy_cake + 1, P["cream"][4])

    # Stack of white paper odeng broth cups on back-right corner (x=44..45, y=2..5)
    c.rect(44, 2, 45, 5, P["white"][6])
    c.hline(44, 45, 3, cw[3])
    c.hline(44, 45, 5, cw[2])

    # 2. Front Bullnose Edge, Overhang Shadow & Gas Burner Control Bar (y=16..20)
    c.hline(1, 46, 16, st[6])   # 1px crisp front edge
    c.set(1, 16, st[1])
    c.set(46, 16, st[1])
    c.hline(1, 46, 17, st[0])   # 1px overhang shadow

    # Brushed stainless gas control apron (y=18..20)
    c.rect(1, 18, 46, 20, st[3])
    c.vline(1, 18, 29, st[0])
    c.vline(46, 18, 29, st[0])
    for kx in (7, 15, 27, 39):
        c.rect(kx, 18, kx + 1, 19, P["kuro"][0])
        c.set(kx, 18, rd[4])     # Gas dial pointer
        c.set(kx + 3, 19, og[4]) # Pilot flame peephole

    # 3. Vibrant Korean Street Bunsik Red & Cream Signboard Front Body (y=21..29)
    c.hline(2, 45, 21, rd[1])
    c.rect(2, 22, 45, 28, rd[3])
    # Stainless corner posts
    c.rect(2, 21, 3, 28, st[4])
    c.rect(44, 21, 45, 28, st[2])
    # Cream central menu/brand banner plaque (떡볶이·순대·튀김·오뎅 vibe)
    c.rect(6, 23, 41, 27, P["cream"][5])
    c.box_outline(5, 22, 42, 27, rd[1])
    c.hline(6, 41, 23, P["cream"][6])
    # Crisp pixel hangul-style character blocks on banner (4 menu words separated by dots)
    for bx in (8, 17, 26, 35):
        c.rect(bx, 24, bx + 2, 26, rd[3])
        c.set(bx + 1, 25, P["cream"][5])
        c.rect(bx + 4, 24, bx + 5, 26, rd[2])
        c.set(bx + 4, 25, P["cream"][5])
    for dot_x in (15, 24, 33):
        c.set(dot_x, 25, og[4])

    # Bottom stainless kickplate
    c.hline(1, 46, 29, st[1])
    c.hline(2, 45, 28, rd[1])

    c.save("mo2k-c06-bunsik-tteok-pan")


# ==============================================================================
# 5. mo2k-c06-banchan-selfbar (3x2 -> 48x32, Class A)
# ==============================================================================
def gen_banchan_selfbar() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    cd = P["cedar"]
    wd = P["wood"]

    # Ground shadow
    c.rect(2, 30, 46, 31, P["asphalt"][0])

    # Upper Sneeze-Guard Canopy Roof (x=2..45, y=2..6 -> 5px deep 3/4 top!)
    c.rect(2, 2, 45, 6, gl[4])
    c.box_outline(2, 2, 45, 6, st[2])
    c.hline(3, 44, 3, gl[5])
    # Diagonal clean glass reflection strips on canopy top
    for i in range(3, 42):
        if i % 9 in (0, 1, 2):
            c.set(i, 4, gl[6])
            c.set(i + 1, 5, gl[5])
    c.hline(2, 45, 6, st[5])  # Crisp front stainless sneeze-guard bar

    # Stacked small white ceramic banchan dishes neatly seated on top of the canopy shelf!
    for sx in (5, 10, 35, 40):
        c.rect(sx, 2, sx + 3, 4, P["white"][5])
        c.hline(sx, sx + 3, 2, P["white"][6])
        c.hline(sx, sx + 3, 4, cw[2])
        c.hline(sx, sx + 3, 5, st[2])

    # Slim stainless vertical sneeze-guard side posts (x=2..3 and x=44..45, y=7..10)
    c.rect(2, 7, 3, 10, st[4])
    c.vline(2, 7, 10, st[1])
    c.rect(44, 7, 45, 10, st[2])
    c.vline(45, 7, 10, st[0])

    # Deep 3/4 Chilled Stainless Cold-Well Top (x=1..46, y=8..18 -> 11px deep!)
    c.rect(1, 8, 46, 18, cw[4])
    c.box_outline(1, 8, 46, 18, st[0])
    c.hline(2, 45, 8, st[5])

    # 6 Recessed Stainless Gastronorm Hotel Pans (2 rows x 3 cols)
    pans = [
        # Row 1 (y=9..12)
        (4, 15, 9, 12, "kimchi"),
        (18, 29, 9, 12, "ssam"),
        (32, 43, 9, 12, "radish"),
        # Row 2 (y=14..17)
        (4, 15, 14, 17, "garlic"),
        (18, 29, 14, 17, "ssamjang"),
        (32, 43, 14, 17, "namul"),
    ]
    for x0, x1, y0, y1, kind in pans:
        c.box_outline(x0 - 1, y0, x1 + 1, y1, st[2])
        c.hline(x0, x1, y0, st[1])  # Inner recessed rim
        for y in range(y0 + 1, y1 + 1):
            for x in range(x0, x1 + 1):
                h = (x * 5 + y * 3) % 7
                if kind == "kimchi":
                    col = P["red"][4] if h in (0, 1) else (P["orange"][4] if h == 2 else P["red"][2 + (h % 2)])
                elif kind == "ssam":
                    col = P["foliage"][5] if h in (0, 1) else (P["green"][4] if h == 2 else P["foliage"][3 + (h % 2)])
                elif kind == "radish":
                    col = P["white"][6] if h in (0, 1, 2) else (cw[5] if h in (3, 4) else cw[3])
                elif kind == "garlic":
                    col = P["foliage"][4] if h in (0, 4) else (P["cream"][6] if h in (1, 2) else P["cream"][4])
                elif kind == "ssamjang":
                    col = P["brick"][4] if h in (0, 1) else (P["rooftile"][4] if h == 2 else P["brick"][2 + (h % 2)])
                else:  # namul / bean sprouts
                    col = P["yellow"][5] if h in (0, 1) else (P["straw"][4] if h in (2, 3) else P["yellow"][3])
                c.set(x, y, col)

    # Silver serving tongs resting on dividers
    c.vline(16, 10, 13, st[6])
    c.vline(30, 14, 17, st[6])

    # Front Bullnose Edge, Overhang Shadow & Korean Wood-Slat Cabinet Body (y=18..29)
    c.hline(1, 46, 18, st[6])
    c.set(1, 18, st[1])
    c.set(46, 18, st[1])
    c.hline(1, 46, 19, wd[0])  # 1px crisp overhang shadow

    # Vertical oak-slat restaurant cabinet skirt (y=20..28)
    for x in range(2, 46):
        if x % 3 == 0:
            c.vline(x, 20, 28, wd[2])
        elif x % 3 == 1:
            c.vline(x, 20, 28, cd[4] if x < 34 else cd[3])
        else:
            c.vline(x, 20, 28, cd[3] if x < 34 else cd[2])
    c.vline(1, 19, 29, wd[0])
    c.vline(46, 19, 29, wd[0])
    c.hline(2, 45, 20, wd[1])

    # Inset brushed-steel digital chiller controller on right front (x=35..43, y=22..26)
    c.rect(35, 22, 43, 26, st[1])
    c.rect(36, 23, 42, 25, P["kuro"][0])
    # Glowing cyan-green "-2°C" LED digits
    c.set(37, 24, P["teal"][4])
    c.rect(39, 23, 40, 24, P["teal"][5])
    c.set(41, 24, P["green"][4])

    # Stainless lower plinth base
    c.hline(1, 46, 29, st[1])
    c.hline(2, 45, 28, st[3])

    c.save("mo2k-c06-banchan-selfbar")


# ==============================================================================
# 6. mo2k-c06-soju-fridge-kr (2x3 -> 32x48, Class A)
# ==============================================================================
def gen_soju_fridge_kr() -> None:
    c = Canvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    gr = P["green"]

    # Ground contact shadow
    c.rect(3, 46, 29, 47, P["asphalt"][0])

    # 1. Deep 3/4 Top Roof Slab (x=2..29, y=1..7 -> 7px deep flat top!)
    c.rect(2, 1, 29, 7, cw[4])
    c.box_outline(2, 1, 29, 7, st[0])
    c.hline(3, 28, 2, cw[5])
    # Top rear condenser vent slots
    for vx in range(6, 26, 4):
        c.hline(vx, vx + 2, 3, st[2])
    for x in range(3, 29):
        if x > 21:
            c.vline(x, 2, 6, cw[3])
    c.hline(3, 28, 7, P["white"][6])  # Crisp 1px front roof edge

    # 2. Glowing Korean Soju Chiller Lightbox Header (x=2..29, y=8..12)
    c.rect(2, 8, 29, 12, gr[1])
    c.vline(2, 8, 45, st[0])
    c.vline(29, 8, 45, st[0])
    c.rect(4, 8, 27, 11, gr[3])
    c.rect(6, 9, 25, 10, P["white"][6])
    # Crisp green/blue brand logo pixels inside illuminated lightbox
    c.rect(8, 9, 10, 10, gr[4])
    c.rect(12, 9, 17, 10, gr[2])
    c.set(14, 9, P["white"][6])
    c.rect(20, 9, 23, 10, gl[4])
    c.hline(3, 28, 12, st[0])  # Overhang shadow below marquee

    # 3. Tall Double-Glazed Showcase Door (x=2..29, y=13..39)
    # Outer white/silver insulated walls
    c.vline(3, 13, 39, cw[5])
    c.vline(28, 13, 39, cw[2])
    # Brushed aluminum door frame (x=4..27, y=13..39)
    c.box_outline(4, 13, 27, 39, st[4])
    c.vline(27, 13, 39, st[2])

    # Chilled dark-blue interior cavity (x=5..26, y=14..38)
    c.rect(5, 14, 26, 38, gl[0])
    # Inner vertical white LED illumination strips
    c.vline(5, 14, 38, gl[4])
    c.vline(26, 14, 38, gl[2])

    # 4 Chrome Wire Shelves packed with Korean Soju & Beer bottles!
    for sy in (19, 25, 31, 38):
        c.hline(5, 26, sy, st[5])

    # Shelf 1 (y=14..18): 5 Emerald-Green Soju Bottles (참이슬/처음처럼)
    for bx in (6, 10, 14, 18, 22):
        c.set(bx + 1, 14, gr[4])
        c.hline(bx, bx + 2, 15, gr[3])
        c.set(bx + 2, 15, gr[1])
        c.hline(bx, bx + 2, 16, P["white"][6])  # White label
        c.set(bx + 1, 16, gr[4])
        c.hline(bx, bx + 2, 17, gr[4])
        c.set(bx + 2, 17, gr[2])
        c.hline(bx, bx + 2, 18, gr[2])

    # Shelf 2 (y=20..24): 3 Green Soju + 2 Sky-Blue Jinro Soju Bottles (진로 이즈백)
    for idx, bx in enumerate((6, 10, 14, 18, 22)):
        is_jinro = idx >= 3
        br = gl if is_jinro else gr
        c.set(bx + 1, 20, P["white"][6] if is_jinro else gr[4])
        c.hline(bx, bx + 2, 21, br[4])
        c.set(bx + 2, 21, br[2])
        c.hline(bx, bx + 2, 22, P["white"][6])
        c.set(bx + 1, 22, P["blue"][3] if is_jinro else P["red"][3])
        c.hline(bx, bx + 2, 23, br[4])
        c.hline(bx, bx + 2, 24, br[2])

    # Shelf 3 (y=26..30): 5 Amber Korean Lager Beer Bottles (카스/크라운)
    og = P["orange"]
    for bx in (6, 10, 14, 18, 22):
        c.set(bx + 1, 26, P["yellow"][4])  # Gold foil neck
        c.hline(bx, bx + 2, 27, og[3])
        c.set(bx + 2, 27, og[1])
        c.hline(bx, bx + 2, 28, P["white"][5])
        c.set(bx + 1, 28, P["blue"][3])
        c.hline(bx, bx + 2, 29, og[3])
        c.set(bx, 29, og[4])
        c.hline(bx, bx + 2, 30, og[1])

    # Shelf 4 (y=32..37): Tall Emerald Beer Bottles (테라) + Chilled Blue/Silver Cans
    for bx in (6, 10, 14):
        c.set(bx + 1, 32, P["yellow"][4])
        c.hline(bx, bx + 2, 33, P["foliage"][4])
        c.hline(bx, bx + 2, 34, P["foliage"][3])
        c.hline(bx, bx + 2, 35, P["cream"][5])
        c.set(bx + 1, 35, gr[3])
        c.hline(bx, bx + 2, 36, P["foliage"][4])
        c.hline(bx, bx + 2, 37, P["foliage"][2])
    for cx_can, can_r in ((18, P["blue"]), (22, st)):
        c.rect(cx_can, 34, cx_can + 2, 37, can_r[4])
        c.hline(cx_can, cx_can + 2, 34, st[6])
        c.vline(cx_can + 2, 34, 37, can_r[2])

    # Subtle diagonal glass reflection glints on showcase door
    for d in range(6):
        c.set(8 + d, 15 + d, gl[6])
        c.set(17 + d, 27 + d, gl[5])

    # Silver vertical door handle on left frame (x=5, y=22..30)
    c.vline(4, 22, 30, st[6])
    c.set(5, 22, st[5])
    c.set(5, 30, st[5])

    # 4. Lower Mechanical Compressor Louver Grille (x=2..29, y=40..45)
    c.rect(3, 40, 28, 45, st[2])
    c.hline(3, 28, 40, st[0])
    for ly in (41, 43):
        c.hline(5, 21, ly, P["kuro"][0])
        c.hline(5, 21, ly + 1, st[3])
    # Digital temperature readout panel on bottom-right
    c.rect(23, 41, 27, 43, P["kuro"][0])
    c.set(24, 42, gr[4])
    c.set(26, 42, gr[5])
    # Rubber leveling feet
    c.rect(4, 45, 6, 46, P["kuro"][0])
    c.rect(25, 45, 27, 46, P["kuro"][0])

    c.save("mo2k-c06-soju-fridge-kr")


# ==============================================================================
# 7. mo2k-c06-rice-warmer-com (2x2 -> 32x32, Class A)
# ==============================================================================
def gen_rice_warmer_com() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    mp = P["maple"]

    # Ground shadow
    c.rect(3, 29, 29, 31, P["asphalt"][0])

    # 1. Commercial Stainless Steel Prep Stand Table (x=2..29, y=13..29)
    # Rear legs (depth-offset)
    c.vline(6, 22, 27, st[1])
    c.vline(25, 22, 27, st[0])
    # Lower stainless undershelf (x=4..27, y=25..27)
    c.rect(4, 25, 27, 27, st[3])
    c.hline(4, 27, 25, st[4])
    c.hline(4, 27, 27, st[0])
    # Extra tray of clean white dish towels / bowls on undershelf
    c.rect(8, 23, 15, 25, cw[4])
    c.hline(8, 15, 23, P["white"][6])
    c.rect(18, 24, 23, 25, st[5])

    # Front square stainless legs
    for lx in (3, 26):
        c.rect(lx, 22, lx + 2, 29, st[0])
        c.vline(lx + 1, 22, 28, st[5] if lx == 3 else st[3])
        c.set(lx + 1, 29, P["kuro"][1])

    # Deep 3/4 Rectangular Stainless Tabletop (x=2..29, y=13..20 -> 8px deep!)
    c.rect(2, 13, 29, 20, st[4])
    c.box_outline(2, 13, 29, 20, st[0])
    c.hline(3, 28, 14, st[5])
    c.hline(2, 29, 20, st[6])   # Crisp 1px front rim
    c.set(2, 20, st[1])
    c.set(29, 20, st[1])
    c.hline(2, 29, 21, st[0])   # 1px overhang shadow

    # 2. Giant Commercial Korean Thermal Rice Warmer (업소용 보온밥통, x=3..19, y=1..18)
    # Contact shadow on tabletop
    c.hline(5, 18, 19, st[1])

    # Cylindrical Drum Body (x=4..18, y=6..18)
    body_cols = [
        st[0], cw[3], cw[5], P["white"][6], cw[5], cw[4], cw[4], cw[3],
        cw[3], cw[2], cw[2], st[3], st[2], st[1], st[0],
    ]
    for idx, col in enumerate(body_cols):
        x = 4 + idx
        dx = (x - 11.0) / 7.5
        curve = 1 if abs(dx) < 0.72 else 0
        c.vline(x, 6, 17 + curve, col)
        c.set(x, 17 + curve, st[0])

    # Classic Korean commercial rice-warmer burgundy/floral decorative waist band (y=11..12)
    for idx in range(1, 14):
        x = 4 + idx
        c.set(x, 11, mp[4] if idx < 8 else mp[2])
        c.set(x, 12, mp[3] if idx < 8 else mp[1])
    # Tiny floral blossoms on band
    for fx in (7, 11, 15):
        c.set(fx, 11, P["pink"][4])
        c.set(fx + 1, 12, P["foliage"][4])

    # Front Keep-Warm Control Plate (보온 램프, x=9..13, y=14..16)
    c.rect(9, 14, 13, 16, P["kuro"][1])
    c.set(10, 15, P["orange"][5])  # Warm glowing LED
    c.set(12, 15, cw[4])

    # Heavy black molded side handles + white rice paddle (주걱) in holder!
    c.rect(2, 9, 3, 11, P["kuro"][0])
    c.set(3, 9, P["kuro"][2])
    c.rect(19, 9, 20, 11, P["kuro"][0])
    # White rice scoop paddle (주걱) standing in side clip with crisp dark outline
    c.rect(19, 4, 21, 8, st[1])
    c.rect(19, 5, 20, 7, P["white"][6])
    c.set(20, 8, cw[4])

    # 3/4 Domed Elliptical Stainless Lid (x=4..18, y=1..7 -> 7px tall 3/4 top!)
    c.ellipse_fill(11.0, 4.5, 7.3, 3.3, st[0])
    for y in range(1, 8):
        for x in range(4, 19):
            dx = (x - 11.0) / 6.7
            dy = (y - 4.3) / 2.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if y == 7:
                    col = st[6] if x < 14 else st[4]
                elif x < 9 and y < 5:
                    col = P["white"][6] if d2 < 0.45 else cw[5]
                elif x < 13:
                    col = st[5]
                else:
                    col = st[3]
                c.set(x, y, col)
    # Center dark latch button & rear hinge block
    c.rect(10, 3, 12, 4, P["kuro"][1])
    c.set(11, 3, st[5])
    c.rect(10, 1, 12, 2, st[2])
    c.set(14, 3, st[1])  # Steam vent hole

    # 3. Stacks of Shiny Silver Korean Lidded Rice Bowls (공깃밥 그릇, x=21..28, y=9..18)
    # Back stack (3 bowls, x=21..25, y=9..16)
    for by in (13, 11, 9):
        c.rect(21, by, 25, by + 2, st[0])
        c.hline(22, 24, by, P["white"][6])
        c.hline(21, 25, by + 1, st[5])
        c.set(25, by + 1, st[2])
    # Front-right stack (3 bowls, x=23..28, y=12..18)
    for by in (16, 14, 12):
        c.rect(23, by, 28, by + 2, st[0])
        c.hline(24, 27, by, P["white"][6])
        c.hline(23, 28, by + 1, st[5])
        c.set(24, by + 1, cw[5])
        c.set(28, by + 1, st[2])

    c.save("mo2k-c06-rice-warmer-com")


# ==============================================================================
# 8. mo2k-c06-kimbap-roll-bar (3x2 -> 48x32, Class A)
# ==============================================================================
def gen_kimbap_roll_bar() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    cd = P["cedar"]
    wd = P["wood"]

    # Ground shadow
    c.rect(2, 30, 46, 31, P["asphalt"][0])

    # 1. Upper Glass-Shielded Ingredient Display Case (x=2..45, y=2..10)
    # 5px deep 3/4 flat glass top roof (y=2..6)
    c.rect(2, 2, 45, 6, gl[4])
    c.box_outline(2, 2, 45, 6, st[2])
    c.hline(3, 44, 3, gl[5])
    for gx in (7, 19, 31, 40):
        c.set(gx, 4, gl[6])
        c.set(gx + 1, 5, cw[5])
    c.hline(2, 45, 6, st[6])  # Crisp front metal bar of glass hood

    # Chilled 5-tray Kimbap Filling Showcase (y=7..10)
    c.rect(2, 7, 45, 10, st[2])
    c.vline(2, 7, 10, st[1])
    c.vline(45, 7, 10, st[0])
    trays = [
        (4, 11, [P["yellow"][4], P["yellow"][5], P["yellow"][3]]),       # 단무지 (yellow pickled radish)
        (12, 19, [P["foliage"][4], P["foliage"][5], P["foliage"][3]]),   # 시금치 (emerald spinach)
        (20, 27, [P["orange"][4], P["orange"][5], P["orange"][3]]),      # 당근채 (julienned carrot)
        (28, 35, [P["cream"][5], P["cream"][6], P["yellow"][4]]),        # 계란지단 (golden egg strips)
        (36, 43, [P["brick"][3], P["pink"][4], P["brick"][4]]),          # 우엉·햄 (burdock & ham)
    ]
    for tx0, tx1, cols in trays:
        c.vline(tx0 - 1, 7, 10, st[4])
        for y in range(7, 11):
            for x in range(tx0, tx1 + 1):
                c.set(x, y, cols[(x + y) % 3])

    # 2. Deep 3/4 Stainless & Cutting-Board Rolling Countertop (x=1..46, y=11..17)
    c.rect(1, 11, 46, 17, st[4])
    c.box_outline(1, 11, 46, 17, st[0])

    # Sanitary white polyethylene prep cutting board (x=3..29, y=11..16)
    c.rect(3, 11, 29, 15, P["white"][5])
    c.hline(3, 29, 11, P["white"][6])
    c.hline(3, 29, 16, cw[3])

    # Bamboo rolling mat (김발, x=5..14, y=12..15) with black nori, white rice & filling!
    for y in range(12, 16):
        for x in range(5, 15):
            c.set(x, y, P["straw"][4 if y % 2 == 0 else 3])
    c.rect(6, 12, 13, 15, P["kuro"][0])      # Roasted seaweed sheet
    c.rect(7, 13, 12, 14, P["white"][6])     # Seasoned rice layer
    c.set(8, 13, P["yellow"][4])             # Filling strip being rolled
    c.set(9, 13, P["foliage"][4])
    c.set(10, 13, P["orange"][4])
    c.set(11, 13, P["pink"][4])

    # Freshly sliced colorful Kimbap roll & cross-section coins (x=16..25, y=12..15)
    # Whole half-roll log
    c.rect(16, 12, 20, 14, P["kuro"][0])
    c.hline(16, 20, 12, P["kuro"][2])
    # 2 colorful sliced kimbap cross-sections showing nori ring + white rice + rainbow core
    for kx in (21, 24):
        c.rect(kx, 12, kx + 2, 14, P["kuro"][0])
        c.set(kx + 1, 12, P["white"][6])
        c.set(kx, 13, P["white"][6])
        c.set(kx + 2, 13, P["white"][5])
        c.set(kx + 1, 14, P["white"][5])
        c.set(kx + 1, 13, P["yellow"][4] if kx == 21 else P["orange"][4])
    # Chef slicing knife on board right edge (x=27..28, y=12..15)
    c.vline(27, 12, 14, st[5])
    c.set(27, 15, wd[3])

    # Right side of counter: Foil wrapper dispenser, sesame oil bottle, wrapped takeout logs
    c.rect(31, 11, 37, 13, st[5])       # Silver foil roll box
    c.hline(31, 37, 12, P["white"][6])
    c.rect(32, 14, 37, 16, cw[5])       # 2 foil-wrapped kimbap takeout packs
    c.hline(32, 37, 15, st[3])
    # Sesame oil bottle & sesame shaker
    c.rect(39, 11, 40, 14, P["orange"][3])
    c.set(39, 11, P["red"][4])
    c.rect(42, 12, 43, 14, P["cream"][5])
    c.set(42, 12, st[5])

    # 3. Front Edge, Overhang Shadow & Cozy Korean Kimbap-Shop Cabinet Body (y=17..29)
    c.hline(1, 46, 17, st[6])
    c.set(1, 17, st[1])
    c.set(46, 17, st[1])
    c.hline(1, 46, 18, wd[0])

    # Warm birch/cedar cabinet front with vibrant orange-and-cream kimbap banner stripe
    c.rect(2, 19, 45, 28, cd[4])
    c.vline(1, 18, 29, wd[0])
    c.vline(46, 18, 29, wd[0])
    for x in range(36, 46):
        c.vline(x, 19, 28, cd[3])
    # Cheerful Korean bunsik orange & cream accent band (y=20..22)
    c.hline(2, 45, 20, P["orange"][4])
    c.hline(2, 45, 21, P["cream"][6])
    c.hline(2, 45, 22, P["orange"][3])
    # Sliding cabinet door seam & recessed handles
    c.vline(24, 23, 28, wd[2])
    c.rect(21, 25, 22, 26, wd[2])
    c.rect(26, 25, 27, 26, wd[2])
    c.hline(1, 46, 29, wd[1])

    c.save("mo2k-c06-kimbap-roll-bar")


# ==============================================================================
# 9. mo2k-c06-pocha-orange-tent (4x3 -> 64x48, Class A)
# ==============================================================================
def gen_pocha_orange_tent() -> None:
    c = Canvas(64, 48)
    og = P["orange"]
    rd = P["red"]
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]

    # Ground contact shadow under stall & front stools
    c.rect(4, 44, 60, 46, P["asphalt"][0])

    # ==========================================================================
    # 1. Strict 3/4 Rectangular Orange Tarpaulin Roof Canopy (x=2..61, y=1..16)
    #    Full rectangular width 60px top-to-eave (NO trapezoid, NO iso side!)
    # ==========================================================================
    c.rect(2, 1, 61, 12, og[3])
    c.box_outline(2, 1, 61, 12, rd[0])

    # Back narrow slope behind steel ridge bar (y=2..3) + glowing ridge bar (y=4)
    c.hline(3, 60, 2, og[4])
    c.hline(3, 60, 3, og[5])
    c.hline(3, 60, 4, P["yellow"][4])  # Ridge pipe highlight

    # Main 3/4 sloped orange tarpaulin canopy plane (y=5..11)
    for y in range(5, 12):
        for x in range(3, 61):
            # Warm interior bulb glow softly illuminating center of orange tarp!
            dist_bulb = min(abs(x - 22), abs(x - 42))
            if y <= 7 and x < 48:
                col = og[4] if dist_bulb > 6 else og[5]
            elif y <= 9:
                col = og[3] if dist_bulb > 5 else og[4]
            else:
                col = rd[3] if x > 48 else og[2]
            c.set(x, y, col)

    # Welded tarpaulin seam ribs every 10px (strictly vertical!)
    for rx in (12, 22, 32, 42, 52):
        c.vline(rx, 2, 11, rd[2])
        c.vline(rx + 1, 2, 11, og[4])

    # Crisp front eave bar (y=12) + hanging scalloped vinyl/orange valance flap (y=13..16)
    c.hline(3, 60, 12, og[5])
    c.rect(2, 13, 61, 15, rd[3])
    c.vline(2, 13, 15, rd[0])
    c.vline(61, 13, 15, rd[0])
    # Clear vinyl window patches inset along valance flap
    for wx in (6, 18, 30, 42, 52):
        c.rect(wx, 13, wx + 5, 14, og[4])
        c.hline(wx + 1, wx + 4, 14, P["yellow"][4])
    # Scalloped bottom trim of tarpaulin valance (y=16)
    for x in range(2, 62):
        if (x // 3) % 2 == 0:
            c.set(x, 16, rd[1])
        else:
            c.set(x, 15, rd[0])
            c.set(x, 16, P["ink"][0])

    # ==========================================================================
    # 2. Glowing Open Night-Stall Interior & Tied Orange Tarp Curtains (y=17..27)
    # ==========================================================================
    c.rect(4, 17, 59, 27, P["wood"][0])

    # Warm radial glow behind hanging incandescent bulbs at x=21 and x=43
    for y in range(17, 26):
        for x in range(9, 55):
            d = min(math.hypot(x - 21, (y - 19) * 1.4), math.hypot(x - 43, (y - 19) * 1.4))
            if d < 4.2:
                c.set(x, y, P["brick"][2])
            elif d < 8.0:
                c.set(x, y, P["brick"][1])

    # Clear vinyl side wind-shields on left/right edges inside curtains
    c.rect(8, 17, 10, 26, gl[2])
    c.vline(9, 18, 25, gl[4])
    c.rect(53, 17, 55, 26, gl[1])
    c.vline(54, 18, 25, gl[3])

    # Left & Right Rolled-Up Tied Orange Tarpaulin Corner Curtains (x=3..7 & x=56..60)
    for cx0, is_right in ((3, False), (56, True)):
        c.rect(cx0, 17, cx0 + 4, 41, rd[0])
        c.vline(cx0 + 1, 17, 40, og[4] if not is_right else og[3])
        c.vline(cx0 + 2, 17, 40, og[3] if not is_right else rd[3])
        c.vline(cx0 + 3, 17, 40, rd[2])
        # Tie-back cord knot at y=26
        c.hline(cx0, cx0 + 4, 26, P["cream"][5])
        c.hline(cx0, cx0 + 4, 27, rd[1])

    # Hanging wooden Korean pocha menu plaques (나무 메뉴판, well-separated from bulbs)
    for mx in (12, 28, 32, 36, 49):
        c.rect(mx, 17, mx + 2, 21, P["cedar"][5])
        c.vline(mx + 2, 17, 21, P["wood"][2])
        c.set(mx + 1, 18, rd[3])
        c.set(mx + 1, 20, P["wood"][1])

    # Two glowing bare incandescent bulbs hanging on cords with warm golden halo!
    for bx in (21, 43):
        c.vline(bx, 17, 18, st[2])
        c.rect(bx - 1, 19, bx + 1, 20, P["yellow"][5])
        c.set(bx, 19, P["white"][6])
        c.set(bx - 2, 19, og[4])
        c.set(bx + 2, 19, og[4])
        c.set(bx, 21, og[5])

    # Interior Street-Cart Cooking Line (y=23..27):
    # Left: Steaming stainless odeng broth vat + skewers + white steam wisps
    c.rect(11, 23, 22, 26, st[4])
    c.rect(12, 24, 21, 25, P["straw"][3])
    for sx in (13, 15, 18, 20):
        c.vline(sx, 22, 24, P["cedar"][6])
    c.set(14, 20, cw[5])  # Rising steam wisps
    c.set(17, 19, cw[4])
    c.set(19, 21, cw[5])

    # Center: Sizzling red-orange stir-fry / tteokbokki griddle over blue-orange burner
    c.rect(25, 23, 38, 26, P["kuro"][1])
    c.rect(26, 23, 37, 25, rd[3])
    for fx in range(27, 37, 2):
        c.set(fx, 24, og[4])
        c.set(fx + 1, 23, P["yellow"][4])
    c.set(30, 24, P["foliage"][5])
    c.set(34, 24, P["foliage"][5])

    # Right: Green Soju bottles cluster & stacked white bowls
    for sbx in (41, 44, 47):
        c.vline(sbx, 22, 26, P["green"][3])
        c.set(sbx, 24, P["white"][6])
        c.set(sbx, 21, P["green"][5])
    c.rect(50, 23, 52, 26, P["white"][5])
    c.hline(50, 52, 23, P["white"][6])

    # ==========================================================================
    # 3. Front Customer Eating Shelf, Stainless Pushcart & Wheels (y=27..44)
    # ==========================================================================
    # 4px deep 3/4 wooden/stainless customer counter bar (x=7..56, y=27..30)
    c.rect(7, 27, 56, 30, P["cedar"][5])
    c.hline(7, 56, 27, P["cedar"][6])
    c.hline(7, 56, 30, P["cedar"][3])
    c.vline(7, 27, 30, P["wood"][1])
    c.vline(56, 27, 30, P["wood"][1])
    c.hline(7, 56, 31, P["wood"][0])  # Counter overhang shadow

    # Small customer dishes & green soju bottles served along the eating counter!
    for dx in (16, 31, 46):
        c.rect(dx, 28, dx + 2, 29, P["white"][6])
        c.set(dx + 1, 28, og[4])
        c.vline(dx + 4, 26, 29, P["green"][4])
        c.set(dx + 4, 28, P["white"][6])

    # Lower sheet-metal & orange-skirted pojangmacha cart body (x=8..55, y=32..41)
    c.rect(8, 32, 55, 41, st[3])
    c.box_outline(8, 32, 55, 41, st[0])
    # Orange lower vinyl skirt strip along cart front
    c.rect(9, 32, 54, 35, rd[3])
    c.hline(9, 54, 33, og[3])
    c.hline(9, 54, 35, rd[1])
    # Brushed steel lower cart panels
    for px_div in (23, 40):
        c.vline(px_div, 36, 40, st[1])
        c.vline(px_div + 1, 36, 40, st[4])

    # Pushcart rubber wheels on left & right underframe (y=39..44)
    for wx in (9, 50):
        c.rect(wx, 39, wx + 4, 44, P["kuro"][0])
        c.rect(wx + 1, 40, wx + 3, 43, P["kuro"][2])
        c.set(wx + 2, 41, st[5])  # Axle hub

    # ==========================================================================
    # 4. Three Iconic Red & Blue Plastic Pocha Stools Tucked at the Counter!
    # ==========================================================================
    draw_mini_pocha_stool(c, 14, 35, is_blue=False)
    draw_mini_pocha_stool(c, 29, 35, is_blue=True)
    draw_mini_pocha_stool(c, 44, 35, is_blue=False)

    c.save("mo2k-c06-pocha-orange-tent")


# ==============================================================================
# 10. mo2k-c06-delivery-box-moto (2x2 -> 32x32, Class A)
# ==============================================================================
def gen_delivery_box_moto() -> None:
    c = Canvas(32, 32)
    tl = P["teal"]
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]

    # Ground contact shadow
    c.rect(2, 28, 30, 30, P["asphalt"][0])

    # ==========================================================================
    # 1. Right-Back: Stacked Korean Takeout Containers (포장 용기, x=21..29, y=5..16)
    # ==========================================================================
    # Compact dark-navy tray crate base (x=21..29, y=13..18)
    c.rect(21, 13, 29, 18, P["navy"][2])
    c.box_outline(21, 13, 29, 18, P["navy"][0])
    c.hline(22, 28, 14, P["blue"][3])

    # Stack of 3 sealed takeout soup/bunsik containers (x=22..28, y=5..13)
    c.box_outline(21, 5, 29, 13, kr[0])
    c.rect(22, 11, 28, 13, P["red"][3])
    c.hline(22, 28, 11, P["white"][5])
    c.rect(22, 9, 28, 10, cw[4])
    c.hline(22, 28, 9, P["white"][6])
    # Top container with 4px 3/4 heat-sealed film lid showing warm spicy stew tint!
    c.rect(22, 5, 28, 8, P["white"][6])
    c.rect(23, 6, 27, 7, P["orange"][4])
    c.set(24, 6, P["yellow"][5])
    c.set(26, 7, P["red"][3])

    # ==========================================================================
    # 2. Left: Commercial Insulated Scooter Delivery Top-Box (배달통, x=2..19, y=3..28)
    # ==========================================================================
    # Steel mounting rack frame under box (y=27..28)
    c.rect(2, 27, 19, 28, kr[1])
    c.hline(3, 18, 27, kr[3])
    c.set(4, 28, st[4])
    c.set(17, 28, st[3])

    # Deep 3/4 Insulated Lid Top (x=2..19, y=3..9 -> 7px deep flat top!)
    c.rect(2, 3, 19, 9, tl[4])
    c.box_outline(2, 3, 19, 9, tl[0])
    c.hline(3, 18, 4, tl[5])
    # Molded recessed center panel on lid
    c.rect(5, 5, 16, 8, tl[3])
    c.hline(5, 16, 8, tl[5])
    # Black rubber corner bumpers on lid
    for bx, by in ((2, 3), (18, 3), (2, 9), (18, 9)):
        c.rect(bx, by, min(19, bx + 1), by, kr[1])
    # Clipped white printed delivery receipt slip on top!
    c.rect(11, 5, 15, 7, P["white"][6])
    c.set(12, 6, kr[3])
    c.set(14, 6, P["red"][3])

    # Lid lip, rubber weather gasket & central chrome latch (y=10..14)
    c.hline(2, 19, 10, tl[5])   # Crisp 1px front lid bevel
    c.set(2, 10, kr[1])
    c.set(19, 10, kr[0])
    c.hline(2, 19, 11, kr[0])   # Weather seal gasket & overhang shadow

    # Sturdy vertical FRP box body (x=2..19, y=12..26)
    c.rect(2, 12, 19, 26, tl[3])
    for x in range(15, 19):
        c.vline(x, 12, 26, tl[2])
    c.vline(3, 12, 26, tl[4])
    # Black heavy-duty vertical rubber corner guards
    c.vline(2, 12, 26, kr[1])
    c.vline(19, 12, 26, kr[0])
    c.hline(2, 19, 26, kr[0])

    # Chrome toggle buckle latch (x=9..12, y=10..14)
    c.rect(9, 10, 12, 14, kr[1])
    c.rect(10, 11, 11, 13, st[6])
    c.set(10, 13, st[4])

    # Crisp white delivery logo plaque on front face (x=6..15, y=16..20)
    c.rect(6, 16, 15, 20, P["white"][6])
    c.hline(6, 15, 20, cw[3])
    # Bold pixel hangul-style delivery emblem inside plaque
    c.rect(8, 17, 9, 19, tl[1])
    c.rect(11, 17, 13, 19, tl[1])
    c.set(12, 18, P["white"][6])

    # High-vis yellow & red reflective safety chevron strip near bottom (y=23..24)
    for x in range(4, 18):
        is_yel = ((x - 4) // 2) % 2 == 0
        c.set(x, 23, P["yellow"][5] if is_yel else P["red"][4])
        c.set(x, 24, P["yellow"][4] if is_yel else P["red"][3])

    # ==========================================================================
    # 3. Right-Front: Glossy White Scooter Delivery Helmet (헬멧, x=18..30, y=17..29)
    # ==========================================================================
    # Rounded 3/4 helmet shell (cx=24.0, cy=23.0, rx=6.0, ry=5.8)
    c.ellipse_fill(24.0, 23.0, 6.1, 5.8, st[0])
    for y in range(17, 29):
        for x in range(18, 31):
            dx = (x - 24.0) / 5.4
            dy = (y - 23.0) / 5.1
            if dx * dx + dy * dy <= 1.0:
                if y <= 20 and x <= 25:
                    col = P["white"][6]
                elif x <= 23:
                    col = P["white"][5]
                elif x <= 26:
                    col = cw[4]
                else:
                    col = cw[2]
                c.set(x, y, col)

    # Red racing safety stripe across helmet crown
    c.hline(21, 26, 18, P["red"][3])
    c.set(22, 18, P["red"][4])
    c.set(20, 19, P["red"][4])

    # Curved dark-tinted polycarbonate windshield visor facing front-right (x=21..29, y=21..25)
    c.rect(21, 21, 29, 25, gl[0])
    c.rect(22, 21, 28, 24, gl[1])
    c.set(21, 23, st[4])  # Visor pivot hinge button
    # Diagonal sky glint on visor
    c.set(24, 21, gl[6])
    c.set(23, 22, gl[5])
    c.set(26, 22, gl[4])
    c.set(25, 23, gl[5])

    # Dark rubber bottom neck roll & chin guard (y=27..28)
    c.hline(19, 29, 27, kr[1])
    c.hline(20, 28, 28, kr[0])

    c.save("mo2k-c06-delivery-box-moto")


def main() -> None:
    gen_kbbq_table_hood()
    gen_pocha_round_tbl()
    gen_pocha_plastic_ch()
    gen_bunsik_tteok_pan()
    gen_banchan_selfbar()
    gen_soju_fridge_kr()
    gen_rice_warmer_com()
    gen_kimbap_roll_bar()
    gen_pocha_orange_tent()
    gen_delivery_box_moto()
    print("Generated 10/10 sprites in", OUT_DIR)


if __name__ == "__main__":
    main()
