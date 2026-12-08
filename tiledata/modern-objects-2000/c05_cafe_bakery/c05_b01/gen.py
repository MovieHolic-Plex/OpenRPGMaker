#!/usr/bin/env python3
"""
Blank-slate 1-Pass Carbon Medium generator for OpenRPGMaker Modern Objects 2,000
Batch c05_b01: 에스프레소·로스팅·바리스타 머신 10종 (Specialty Café Machinery)

Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Strict binary alpha 0 or 255 (av=0)
- Zero pure black #000000 pixels
- Strict 3/4 top-down orthographic projection (Form-Class A/B/C physical depth,
  vertical outer walls on rectilinear units, elliptical caps on cylinders,
  material-colored dark outlines, top-left warm lighting, bottom-right ground shadow)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black found in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


P = load_palette()
T = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), T)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return T

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
    ) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx if rx > 0 else 0
                dy = (y - cy) / ry if ry > 0 else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


def draw_cup_stack(
    c: Canvas,
    x: int,
    y_bottom: int,
    ramp: list[tuple[int, int, int, int]],
    count: int = 2,
    width: int = 4,
) -> None:
    """Draw tiny stacked ceramic espresso/latte cups on a warmer deck."""
    for i in range(count):
        yb = y_bottom - i * 3
        # Cup base & body (width px wide, 3px tall)
        c.hline(x, x + width - 1, yb, ramp[-3])
        c.hline(x, x + width - 1, yb - 1, ramp[-2])
        c.set(x, yb - 1, ramp[-1])
        c.set(x + width - 1, yb - 1, ramp[-4])
        # Smooth ceramic mouth rim
        c.hline(x, x + width - 1, yb - 2, ramp[-1])
        c.set(x + width - 1, yb - 2, ramp[-2])
        if i == count - 1 and width >= 4:
            c.set(x + 1, yb - 2, ramp[-2])
            c.set(x + 2, yb - 2, ramp[-3])
        # Tiny handle on right
        c.set(x + width, yb - 1, ramp[-3])


# ==============================================================================
# 1. mo2k-c05-espresso-2grp (2x2 = 32x32, Form B)
#    Brushed-steel & matte-black La Marzocco style 2-group espresso machine
# ==============================================================================
def make_espresso_2grp() -> None:
    c = Canvas(2, 2)
    st = P["steel"]
    ku = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    tl = P["teal"]
    wd = P["wood"]
    sh = P["asphalt"][0]

    # Grounding shadow (bottom-right)
    c.hline(4, 30, 30, sh)
    c.vline(30, 26, 30, sh)

    # Rubber leveling feet (y=29..30)
    c.rect(4, 29, 6, 30, ku[0])
    c.set(5, 29, ku[2])
    c.rect(25, 29, 27, 30, ku[0])
    c.set(26, 29, ku[1])

    # Main machine strict vertical silhouette x=2..29, y=6..28
    # Top 3/4 cup-warmer deck (y=6..12, 7px deep)
    c.rect(2, 6, 29, 12, st[4])
    c.hline(2, 29, 6, st[1])  # back outer rail outline
    c.vline(2, 6, 28, st[1])  # left strict vertical edge
    c.vline(29, 6, 28, st[0])  # right strict vertical edge
    # Brushed warmer surface gradient
    c.rect(3, 7, 15, 11, st[5])
    c.rect(16, 7, 28, 11, st[4])
    c.hline(4, 12, 8, st[6])
    # Warmer vent slots
    for sx in (6, 12, 18, 24):
        c.hline(sx, sx + 2, 10, st[2])
    # Stainless side & front cup-guard rails
    c.vline(3, 7, 11, cw[4])
    c.vline(28, 7, 11, st[3])
    c.hline(3, 28, 11, cw[5])  # gleaming front guard rail
    c.hline(3, 28, 12, st[3])  # deck lip

    # Stacked ceramic cups on top warmer (y=2..10)
    draw_cup_stack(c, 5, 9, wh, count=2, width=4)
    draw_cup_stack(c, 11, 10, tl, count=2, width=4)
    draw_cup_stack(c, 18, 9, cr, count=2, width=4)
    draw_cup_stack(c, 24, 10, wh, count=1, width=3)

    # Upper La Marzocco brow / control fascia (y=13..17)
    c.hline(3, 28, 13, ku[0])  # crisp 1px under-rail eave shadow
    c.rect(3, 14, 28, 17, ku[2])  # matte-black inset panel
    c.rect(3, 14, 6, 17, ku[3])  # top-left matte sheen
    c.hline(3, 28, 14, st[5])  # upper chrome trim strip
    c.hline(3, 28, 17, st[4])  # lower chrome brow edge
    # Center red/gold lion badge (x=15..16, y=15..16)
    c.rect(15, 15, 16, 16, rd[3])
    c.set(15, 15, yl[4])
    c.set(16, 16, rd[2])
    # Group brew button pads (left: x=8..11, right: x=20..23)
    for bx in (8, 20):
        c.set(bx, 15, og[4])      # glowing active shot LED
        c.set(bx + 1, 15, cw[4])  # silver button
        c.set(bx + 2, 15, st[4])
        c.set(bx + 3, 15, tl[4])  # ready LED
    # Rotary steam knobs at far left & right of brow
    c.rect(3, 15, 4, 16, ku[0])
    c.set(3, 15, ku[3])
    c.rect(27, 15, 28, 16, ku[0])
    c.set(27, 15, ku[2])

    # Recessed brew chamber (y=18..24)
    # Brushed steel side cheeks (x=3..4 and x=27..28)
    c.rect(3, 18, 4, 25, st[5])
    c.vline(3, 18, 25, cw[4])
    c.rect(27, 18, 28, 25, st[3])
    # Dark recessed stainless backsplash (x=5..26, y=18..24)
    c.rect(5, 18, 26, 24, ku[1])
    c.hline(5, 26, 18, ku[0])  # deep shadow under brow
    c.rect(7, 19, 12, 24, ku[2])
    c.rect(19, 19, 24, 24, ku[2])

    # Twin round analog pressure gauges in center (x=13..18, y=19..22)
    for gx in (13, 16):
        c.rect(gx, 19, gx + 2, 21, st[3])
        c.rect(gx + 1, 20, gx + 1, 20, wh[6])
        c.set(gx, 20, wh[5])
        c.set(gx + 2, 20, wh[4])
        c.set(gx + 1, 19, wh[6])
        c.set(gx + 1, 21, rd[3])  # gauge needle accent

    # 2 Brew Group Heads + Portafilters (x=8..11 and x=20..23)
    for gx, handle_dx in ((8, -1), (20, 1)):
        # Chrome group bell
        c.rect(gx, 18, gx + 3, 19, st[4])
        c.hline(gx + 1, gx + 2, 18, cw[5])
        c.hline(gx, gx + 3, 20, ku[0])  # portafilter basket rim
        c.hline(gx + 1, gx + 2, 20, st[5])
        # Protruding matte-black/walnut portafilter handle
        hx = gx + 1 + (0 if handle_dx < 0 else 1)
        c.set(hx, 21, cw[5])  # chrome ferrule
        c.rect(hx, 22, hx + 1, 23, ku[0])
        c.set(hx, 22, wd[3])  # dark walnut ergonomic sheen

    # Demitasse cup catching rich espresso under left group
    c.rect(8, 23, 10, 25, wh[5])
    c.set(8, 23, wh[6])
    c.set(9, 23, og[3])  # golden crema inside cup!
    # Stainless steaming pitcher on right side under right steam wand
    c.rect(23, 22, 26, 25, st[4])
    c.vline(23, 22, 25, cw[5])
    c.vline(26, 22, 25, st[2])
    c.hline(24, 25, 22, wh[6])  # steamed microfoam milk top!

    # Dual articulated stainless steam wands (left x=5..6, right x=25..26)
    c.vline(5, 18, 21, cw[5])
    c.set(5, 21, ku[0])  # black rubber burn-guard sleeve
    c.vline(6, 22, 24, st[5])
    c.vline(25, 18, 22, st[5])
    c.set(25, 20, ku[0])

    # 3/4 Slotted Stainless Drip Tray & Lower Apron (y=25..28)
    c.rect(3, 25, 28, 26, st[4])
    c.hline(3, 28, 25, st[5])
    for sx in range(5, 27, 2):
        c.set(sx, 26, ku[1])  # slotted drain grate holes
    c.hline(3, 28, 27, cw[5])  # crisp front lip of drip tray
    c.hline(3, 28, 28, st[3])  # lower stainless skirt
    c.hline(2, 29, 28, st[1])  # bottom outline

    c.save("mo2k-c05-espresso-2grp")


# ==============================================================================
# 2. mo2k-c05-espresso-3grp (3x2 = 48x32, Form B)
#    Wide copper-and-cream flagship 3-group Italian espresso machine
# ==============================================================================
def make_espresso_3grp() -> None:
    c = Canvas(3, 2)
    cp = P["rooftile"]   # hammered copper/terracotta tones
    og = P["orange"]     # bright polished copper
    cr = P["cream"]      # warm Italian cream enamel
    yl = P["yellow"]     # polished brass trim
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    rd = P["red"]
    gr = P["green"]
    md = P["midori"]
    wd = P["wood"]
    bk = P["brick"]
    sh = P["asphalt"][0]

    # Grounding shadow
    c.hline(4, 46, 30, sh)
    c.vline(46, 26, 30, sh)

    # Brass-tipped feet (y=29..30)
    for fx in (5, 22, 40):
        c.rect(fx, 29, fx + 2, 30, wd[0])
        c.set(fx + 1, 29, yl[3])

    # Strict 3/4 outer body x=2..45, y=6..28 (vertical outer edges x=2 and x=45)
    # Top 7px 3/4 Glowing Cup-Warmer Deck (y=6..12)
    c.rect(2, 6, 45, 12, cp[3])
    c.hline(2, 45, 6, wd[1])   # dark copper-brown back outline
    c.vline(2, 6, 28, wd[1])   # strict vertical left outline
    c.vline(45, 6, 28, wd[0])  # strict vertical right outline

    # Brass crown guard rail surrounding warmer tray
    c.hline(3, 44, 6, yl[3])
    c.vline(3, 6, 11, yl[4])
    c.vline(44, 6, 11, yl[2])
    # Warm glowing amber/cream cup-warmer surface (x=4..43, y=7..11)
    c.rect(4, 7, 43, 10, cr[4])
    c.rect(5, 8, 42, 10, yl[4])
    # Glowing warm heating strips across tray
    for wy in (8, 10):
        c.hline(6, 41, wy, yl[5])
    for wx in range(7, 41, 4):
        c.set(wx, 9, og[4])
        c.set(wx + 1, 9, og[3])
    c.hline(3, 44, 11, yl[5])  # gleaming brass front rail
    c.hline(3, 44, 12, cp[4])  # copper cornice lip

    # 3 Clusters of Stacked Porcelain Café Cups on Top (y=2..9)
    draw_cup_stack(c, 6, 9, wh, count=2, width=4)
    draw_cup_stack(c, 11, 9, cr, count=2, width=4)
    draw_cup_stack(c, 19, 9, bk, count=2, width=4)
    draw_cup_stack(c, 24, 9, wh, count=2, width=4)
    draw_cup_stack(c, 32, 9, md, count=2, width=4)
    draw_cup_stack(c, 37, 9, cr, count=2, width=4)

    # Upper Flagship Cream & Hammered-Copper Brow (y=13..17)
    c.hline(3, 44, 13, wd[1])  # 1px under-cornice eave shadow
    # Cream enamel central fascia (x=8..39, y=14..17)
    c.rect(8, 14, 39, 17, cr[5])
    c.rect(8, 14, 18, 16, cr[6])  # top-left warm ivory light
    c.rect(31, 14, 39, 17, cr[4])
    # Hammered copper end-cheeks (x=3..7 and x=40..44)
    c.rect(3, 14, 7, 17, og[3])
    c.vline(3, 14, 17, og[4])
    c.vline(7, 14, 17, yl[3])
    c.rect(40, 14, 44, 17, cp[3])
    c.vline(40, 14, 17, yl[2])
    c.hline(3, 44, 17, yl[3])  # brass lower brow trim

    # Central Italian Brass Crest & Dual Pressure Gauges (x=20..27, y=14..17)
    c.rect(20, 14, 27, 17, yl[3])
    c.hline(21, 26, 14, yl[5])
    c.rect(21, 15, 22, 16, wh[6])
    c.set(22, 15, rd[3])
    c.vline(23, 15, 16, yl[2])
    c.vline(24, 15, 16, yl[4])
    c.rect(25, 15, 26, 16, wh[6])
    c.set(26, 16, gr[3])

    # 3 Group Control Pads (x=11..14, x=33..36, plus flanking switches)
    for px0 in (11, 16, 30, 34):
        c.set(px0, 15, gr[4])
        c.set(px0 + 1, 15, yl[4])
        c.set(px0 + 2, 15, og[4])
    # Brass rotary steam valve wheels on outer cheeks
    c.rect(4, 15, 5, 16, yl[4])
    c.rect(42, 15, 43, 16, yl[3])

    # Wide Recessed Copper Brew Bay (y=18..24)
    # Outer copper side columns
    c.rect(3, 18, 5, 25, og[3])
    c.vline(3, 18, 25, og[5])
    c.rect(42, 18, 44, 25, cp[2])
    # Recessed hammered-copper backplate (x=6..41, y=18..24)
    c.rect(6, 18, 41, 24, cp[2])
    c.hline(6, 41, 18, wd[1])  # deep overhang shadow
    for hx in range(8, 40, 3):
        c.set(hx, 20, cp[3])
        c.set(hx + 1, 22, og[2])

    # 3 Brass/Chrome Brew Groups + Walnut Portafilters at x=11..14, x=22..25, x=33..36
    for idx, gx in enumerate((11, 22, 33)):
        # Polished brass group bell
        c.rect(gx, 18, gx + 3, 19, yl[3])
        c.hline(gx + 1, gx + 2, 18, yl[5])
        c.hline(gx, gx + 3, 20, cw[5])  # chrome bayonet ring
        # Walnut portafilter handle jutting forward
        hx = gx + 1
        c.set(hx, 21, st[5])
        c.rect(hx, 22, hx + 1, 23, wd[2])
        c.set(hx, 22, wd[5])
        # Cups on grate below group 1 and group 2
        if idx == 0:
            c.rect(gx, 23, gx + 2, 25, wh[6])
            c.set(gx + 1, 23, og[3])
        elif idx == 1:
            c.rect(gx - 1, 23, gx, 25, cr[5])
            c.rect(gx + 3, 23, gx + 4, 25, cr[5])

    # Dual Gleaming Steam Wands (left x=6..7, right x=39..40) + Copper Milk Pitcher
    c.vline(7, 18, 21, cw[5])
    c.set(7, 21, ku[1])
    c.vline(6, 22, 24, st[5])

    c.vline(40, 18, 21, cw[5])
    c.set(40, 21, ku[1])
    c.vline(41, 22, 24, st[4])
    # Copper milk pitcher under right steam wand
    c.rect(37, 22, 39, 25, og[4])
    c.set(37, 22, wh[6])
    c.set(39, 24, cp[2])

    # 3/4 Slotted Stainless & Brass Drip Tray (y=25..28)
    c.rect(3, 25, 44, 26, st[4])
    c.hline(3, 44, 25, st[5])
    for sx in range(5, 43, 2):
        c.set(sx, 26, ku[1])
    c.hline(3, 44, 27, yl[4])  # gleaming brass drip tray front trim
    c.hline(3, 44, 28, cp[3])  # hammered copper lower skirt
    c.hline(2, 45, 28, wd[0])  # bottom outline

    c.save("mo2k-c05-espresso-3grp")


# ==============================================================================
# 3. mo2k-c05-grinder-pro-dbl (2x2 = 32x32, Form C)
#    Pair of commercial café coffee grinders (matte-black & cream)
#    with clear bean hoppers packed with roasted coffee beans
# ==============================================================================
def make_grinder_pro_dbl() -> None:
    c = Canvas(2, 2)
    ku = P["kuro"]
    cr = P["cream"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    dw = P["darkwood"]
    wd = P["wood"]
    fw = P["floorwood"]
    st = P["steel"]
    yl = P["yellow"]
    tl = P["teal"]
    cp = P["rooftile"]
    rd = P["red"]
    sh = P["asphalt"][0]

    # Grounding shadows for both grinders
    c.hline(3, 15, 30, sh)
    c.vline(15, 27, 30, sh)
    c.hline(18, 30, 30, sh)
    c.vline(30, 27, 30, sh)

    # ---------------- LEFT GRINDER: Matte-Black Flat-Burr Pro (x=2..14) ----------------
    # 3/4 Base platform (x=2..14, y=25..29)
    c.rect(2, 25, 14, 29, ku[2])
    c.box_outline(2, 25, 14, 29, ku[0])
    c.rect(3, 25, 13, 27, ku[3])  # 3px 3/4 base top
    # Stainless circular grounds catch grate on base
    c.rect(5, 26, 11, 27, st[3])
    c.set(6, 26, st[5])
    c.set(8, 26, ku[1])
    c.set(10, 26, ku[1])
    c.hline(3, 13, 28, ku[1])  # front base edge

    # Vertical matte-black tower body (x=4..12, y=13..25)
    c.rect(4, 13, 12, 25, ku[2])
    c.vline(4, 13, 25, ku[0])
    c.vline(12, 13, 25, ku[0])
    c.vline(5, 14, 24, ku[3])  # top-left vertical chamfer highlight
    c.vline(11, 14, 24, ku[1])
    # Silver micrometric grind adjustment collar (y=12..13)
    c.hline(4, 12, 12, st[4])
    c.hline(5, 10, 12, cw[5])
    c.hline(4, 12, 13, st[2])
    # Glowing cyan OLED timer display (x=6..10, y=15..17)
    c.rect(6, 15, 10, 17, ku[0])
    c.set(7, 16, tl[4])
    c.set(9, 16, gl[5])
    # Angled chrome chute & portafilter fork (y=19..24)
    c.rect(7, 19, 9, 21, st[5])
    c.set(7, 19, cw[5])
    c.set(8, 22, ku[0])  # chute opening
    c.hline(5, 11, 23, st[4])  # portafilter fork arms
    c.set(5, 23, cw[5])
    c.set(11, 23, st[3])

    # Clear cylindrical bean hopper (x=3..13, y=2..11)
    # Hopper glass walls
    c.rect(4, 5, 12, 11, gl[4])
    c.vline(3, 4, 10, gl[2])
    c.vline(13, 4, 10, gl[2])
    c.vline(4, 5, 8, cw[5])  # crisp left glass reflection
    c.set(5, 6, gl[6])
    # Packed dark-roasted coffee beans inside hopper (y=7..11, 3/4 elliptical mound)
    c.rect(4, 7, 12, 11, dw[2])
    c.hline(5, 11, 6, wd[3])  # elliptical bean mound top
    for bx, by, col in (
        (5, 7, wd[4]), (7, 7, dw[3]), (9, 7, wd[3]), (11, 8, dw[1]),
        (4, 8, cw[5]), (6, 9, wd[4]), (8, 8, dw[1]), (10, 9, wd[3]),
        (5, 10, dw[3]), (7, 10, wd[2]), (9, 11, dw[1]), (11, 10, dw[2]),
    ):
        c.set(bx, by, col)
    # 3/4 Elliptical matte-black hopper lid (x=3..13, y=2..5)
    c.hline(5, 11, 2, ku[0])
    c.hline(4, 12, 3, ku[3])
    c.hline(4, 12, 4, ku[2])
    c.hline(5, 11, 5, ku[0])
    c.set(8, 1, ku[2])  # lid knob
    c.set(6, 3, ku[4])  # lid highlight

    # ---------------- RIGHT GRINDER: Warm-Cream Classic Conical (x=17..29) ----------------
    # 3/4 Cream & steel base platform (x=17..29, y=25..29)
    c.rect(17, 25, 29, 29, cr[3])
    c.box_outline(17, 25, 29, 29, wd[1])
    c.rect(18, 25, 28, 27, cr[5])  # 3px 3/4 base top
    c.rect(20, 26, 26, 27, st[4])  # circular catch tray
    c.set(21, 26, cw[5])
    c.set(23, 26, ku[1])
    c.hline(18, 28, 28, cr[2])

    # Die-cast warm-cream body (x=19..27, y=13..25)
    c.rect(19, 13, 27, 25, cr[4])
    c.vline(19, 13, 25, wd[1])
    c.vline(27, 13, 25, wd[1])
    c.rect(20, 14, 22, 24, cr[6])  # warm left cream highlight
    c.vline(26, 14, 24, cr[2])     # right shade
    # Brass micrometric grind collar (y=12..13) + side adjustment pin
    c.hline(19, 27, 12, yl[4])
    c.hline(20, 24, 12, yl[5])
    c.hline(19, 27, 13, yl[2])
    c.set(28, 12, yl[4])  # adjustment lever pin
    # Classic copper/red front medallion & power switch (y=15..17)
    c.rect(22, 15, 24, 17, cp[3])
    c.set(23, 16, yl[4])
    c.set(21, 22, rd[3])  # red rocker power switch
    # Polished steel chute & portafilter cradle (y=18..24)
    c.rect(22, 18, 24, 21, st[5])
    c.vline(22, 18, 21, cw[5])
    c.hline(20, 26, 23, st[4])
    c.set(20, 23, cw[5])

    # Clear conical/flared glass bean hopper (x=18..28, y=2..11)
    c.rect(19, 5, 27, 11, gl[4])
    c.vline(18, 4, 10, gl[2])
    c.vline(28, 4, 10, gl[2])
    c.vline(19, 5, 8, wh[6])  # bright glass reflection streak
    c.set(20, 6, gl[6])
    # Medium-roast specialty coffee beans inside (y=6..11)
    c.rect(19, 7, 27, 11, wd[3])
    c.hline(20, 26, 6, fw[3])  # elliptical bean top
    for bx, by, col in (
        (20, 7, fw[4]), (22, 7, dw[2]), (24, 7, wd[4]), (26, 8, dw[2]),
        (19, 8, wh[6]), (21, 9, fw[4]), (23, 8, dw[3]), (25, 9, wd[5]),
        (20, 10, wd[2]), (22, 10, fw[3]), (24, 11, dw[2]), (26, 10, wd[3]),
    ):
        c.set(bx, by, col)
    # 3/4 Elliptical dark-walnut hopper lid (x=18..28, y=2..5)
    c.hline(20, 26, 2, dw[1])
    c.hline(19, 27, 3, wd[4])
    c.hline(19, 27, 4, wd[3])
    c.hline(20, 26, 5, dw[1])
    c.set(23, 1, yl[4])  # brass lid finial
    c.set(21, 3, wd[5])

    c.save("mo2k-c05-grinder-pro-dbl")


# ==============================================================================
# 4. mo2k-c05-roaster-drum-lg (3x3 = 48x48, Form A)
#    Cast-iron dark-green and brass specialty coffee drum roaster
#    with cooling tray swirling fresh beans and exhaust pipe
# ==============================================================================
def make_roaster_drum_lg() -> None:
    c = Canvas(3, 3)
    fg = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    ms = P["moss"]
    yl = P["yellow"]
    og = P["orange"]
    ku = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    dw = P["darkwood"]
    wd = P["wood"]
    fw = P["floorwood"]
    rd = P["red"]
    sh = P["asphalt"][0]

    # Grounding shadow across bottom-right
    c.ellipse_fill(19.5, 44.0, 15.0, 3.2, sh)
    c.rect(34, 42, 45, 45, sh)

    # -------- 1. Rear-Right Cast-Iron Exhaust Cyclone & Chimney Pipe (x=34..43, y=3..43) --------
    # Horizontal connecting duct from drum back to cyclone (x=28..35, y=16..20)
    c.rect(28, 16, 35, 20, ku[2])
    c.hline(28, 35, 16, ku[0])
    c.hline(28, 35, 17, st[3])
    c.hline(28, 35, 20, ku[0])

    # Vertical exhaust chimney & cyclone column (x=35..43, y=4..38)
    c.rect(35, 5, 43, 36, ku[2])
    c.vline(35, 5, 36, ku[0])
    c.vline(43, 5, 36, ku[0])
    c.vline(36, 6, 35, st[3])  # cylindrical left highlight
    c.vline(37, 6, 35, ku[3])
    c.vline(41, 6, 35, ku[1])
    c.vline(42, 6, 35, ku[1])
    # Brass/steel flange rings along exhaust stack
    for fy in (12, 23, 33):
        c.hline(34, 44, fy, yl[2])
        c.hline(35, 40, fy, yl[4])
    # 3/4 Elliptical chimney cap at top (y=2..6, 5px ellipse!)
    c.ellipse_fill(39.0, 4.0, 4.5, 2.2, ku[0])
    c.ellipse_fill(39.0, 4.0, 3.6, 1.5, st[4])
    c.ellipse_fill(39.0, 4.0, 2.2, 0.9, ku[0])  # dark flue opening
    # Conical chaff collector & stand leg at bottom (y=36..43)
    c.rect(36, 36, 42, 40, ku[1])
    c.vline(37, 36, 40, ku[3])
    c.rect(37, 40, 41, 43, ku[0])
    c.vline(38, 40, 42, st[2])

    # -------- 2. Top Green-Bean Charging Hopper Funnel (x=13..25, y=2..13) --------
    # Tapered funnel cone (y=6..12)
    for dy, hw in enumerate((6, 5, 5, 4, 3, 3)):
        yy = 6 + dy
        x0, x1 = 19 - hw, 19 + hw
        c.hline(x0, x1, yy, st[4])
        c.set(x0, yy, st[1])
        c.set(x1, yy, st[1])
        if x0 + 1 <= x1 - 1:
            c.set(x0 + 1, yy, cw[4])
            c.set(x1 - 1, yy, st[2])
    # Brass throat collar entering drum top (y=11..12)
    c.rect(16, 11, 22, 12, yl[3])
    c.hline(17, 20, 11, yl[5])
    # 5px 3/4 Elliptical Hopper Rim filled with Raw Pale-Green Coffee Beans (y=2..6)
    c.ellipse_fill(19.0, 4.0, 6.5, 2.5, yl[2])
    c.ellipse_fill(19.0, 4.0, 5.6, 1.8, yl[4])
    c.ellipse_fill(19.0, 4.2, 4.6, 1.3, ms[3])  # unroasted green beans!
    for gx, gy, gcol in ((16, 4, ms[5]), (18, 4, md[5]), (20, 4, ms[4]), (22, 4, ms[2])):
        c.set(gx, gy, gcol)

    # -------- 3. Forest-Green Cast-Iron Roasting Drum Housing (x=7..31, y=12..29) --------
    # 7px deep 3/4 top barrel crown (y=12..18)
    c.rect(7, 12, 31, 28, fg[1])
    c.hline(8, 30, 12, fg[0])
    c.vline(7, 13, 28, fg[0])
    c.vline(31, 13, 28, fg[0])
    # Rich 3/4 lit forest-green top surface of drum barrel
    c.rect(8, 13, 30, 17, gr[1])
    c.rect(9, 13, 26, 16, gr[2])
    c.hline(10, 23, 14, md[4])  # top-left enameled cast-iron sheen
    c.hline(9, 28, 15, gr[2])
    # Brass barrel tension straps on drum top
    c.vline(11, 12, 18, yl[3])
    c.set(11, 14, yl[5])
    c.vline(27, 12, 18, yl[2])
    c.set(27, 14, yl[4])

    # Circular/Arched Brass-Trimmed Cast-Iron Front Faceplate (x=8..30, y=18..28)
    c.hline(8, 30, 18, yl[4])  # gleaming brass front brow of drum
    c.hline(8, 30, 19, yl[2])
    c.rect(9, 20, 29, 27, ku[1])  # dark cast-iron drum front plate
    c.box_outline(8, 19, 30, 28, yl[3])  # brass bezel frame
    c.vline(8, 19, 27, yl[4])

    # Analog brass temperature gauge on upper-left of faceplate (x=9..12, y=16..19)
    c.rect(9, 16, 12, 19, yl[3])
    c.rect(10, 17, 11, 18, wh[6])
    c.set(11, 17, rd[3])

    # Central drum axle bearing + wooden-handled trier sampler rod (x=11..17, y=21..23)
    c.rect(17, 21, 21, 23, st[3])
    c.set(19, 22, yl[4])
    c.rect(11, 22, 15, 23, wd[4])  # wooden trier pull-handle
    c.hline(11, 14, 22, wd[6])
    c.set(16, 22, cw[5])

    # Glowing amber roast sight-glass window on right (x=23..27, y=20..23)
    c.rect(23, 20, 27, 23, yl[3])
    c.rect(24, 21, 26, 22, og[4])
    c.set(24, 21, yl[5])
    c.set(25, 22, dw[2])  # tumbling coffee bean silhouette inside window!

    # Hinged brass bean-discharge chute door (x=16..22, y=24..28)
    c.rect(16, 24, 22, 27, yl[3])
    c.hline(17, 21, 24, yl[5])
    c.rect(17, 25, 21, 26, yl[2])
    # Counterweight lever arm on discharge door
    c.hline(22, 25, 25, st[5])
    c.set(26, 24, rd[3])  # red insulated knob

    # -------- 4. Protruding Front 3/4 Circular Cooling Tray & Swirling Beans (x=4..34, y=27..45) --------
    # Cylindrical forest-green & brass cooling base skirt below ellipse (y=33..44)
    for y in range(33, 45):
        for x in range(5, 34):
            dx = (x - 19.0) / 14.5
            if abs(dx) <= 1.0:
                if abs(dx) > 0.92 or y == 44:
                    col = fg[0]
                elif dx < -0.35:
                    col = gr[2]
                elif dx < 0.25:
                    col = gr[1]
                else:
                    col = fg[1]
                c.set(x, y, col)

    # Brass decorative waist band & perforated brass vent grille on skirt
    for x in range(6, 33):
        dx = (x - 19.0) / 14.2
        if abs(dx) <= 0.94:
            c.set(x, 38, yl[4] if dx < 0 else yl[2])
            c.set(x, 43, yl[3] if dx < 0 else yl[1])
    # Perforated airflow vent slots on front of cooling drum (x=13..25, y=40..42)
    c.rect(13, 40, 25, 42, ku[0])
    for vx in range(14, 25, 2):
        c.vline(vx, 40, 42, yl[3])

    # Large 11px-deep 3/4 Elliptical Cooling Sieve Basin on top (cx=19.0, cy=32.5, rx=15.0, ry=5.5)
    c.ellipse_fill(19.0, 32.5, 15.2, 5.6, fg[0])   # outer dark rim
    c.ellipse_fill(19.0, 32.5, 14.4, 4.9, yl[4])   # gleaming brass lip
    c.ellipse_fill(19.5, 32.7, 13.8, 4.5, yl[2])   # inner brass rim shade
    c.ellipse_fill(19.0, 32.7, 12.8, 3.9, dw[2])   # bed of freshly roasted beans!

    # Swirling concentric coffee bean texture inside cooling tray
    bean_tones = [dw[1], wd[3], fw[3], dw[3], wd[4], dw[2]]
    for y in range(29, 37):
        for x in range(7, 32):
            dx = (x - 19.0) / 12.4
            dy = (y - 32.7) / 3.6
            r2 = dx * dx + dy * dy
            if r2 <= 0.95:
                ring = int((r2 * 6) + (x + y) * 0.7) % len(bean_tones)
                c.set(x, y, bean_tones[ring])

    # Rotating Brass Cross-Agitator Stirring Arms & Center Hub (cx=19, cy=32)
    c.hline(9, 29, 32, yl[4])
    c.hline(9, 29, 33, yl[2])
    # Rake teeth stirring beans
    for rx in (11, 14, 16, 22, 24, 27):
        c.set(rx, 34, cw[4])
    # Central brass turret post
    c.rect(18, 30, 20, 33, yl[3])
    c.set(18, 30, yl[5])
    c.set(19, 30, yl[5])

    c.save("mo2k-c05-roaster-drum-lg")


# ==============================================================================
# 5. mo2k-c05-coldbrew-tower (1x3 = 16x48, Form C)
#    Tall dark-walnut wooden laboratory-style slow-drip glass Dutch coffee tower
#    with spiraling coil and amber carafe
# ==============================================================================
def make_coldbrew_tower() -> None:
    c = Canvas(1, 3)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    og = P["orange"]
    cp = P["rooftile"]
    sh = P["asphalt"][0]

    # Grounding shadow
    c.hline(3, 14, 46, sh)
    c.vline(14, 43, 46, sh)

    # -------- Dark Walnut Stand Frame --------
    # Bottom 3/4 Walnut Plinth Base (x=1..13, y=40..45)
    c.rect(1, 40, 13, 45, wd[3])
    c.box_outline(1, 40, 13, 45, dw[0])
    c.rect(2, 40, 12, 42, wd[4])     # 3px 3/4 walnut base top
    c.hline(2, 10, 40, cd[4])        # warm top-left edge sheen
    c.hline(4, 10, 42, yl[2])        # recessed brass carafe coaster ring
    c.hline(2, 12, 43, cd[4])        # crisp front bullnose edge
    c.hline(2, 12, 44, dw[2])        # dark walnut front apron
    c.set(7, 44, yl[4])              # tiny brass maker plaque
    # Brass-tipped feet (y=45..46)
    c.rect(2, 45, 3, 46, dw[0])
    c.set(2, 45, yl[3])
    c.rect(11, 45, 12, 46, dw[0])
    c.set(11, 45, yl[2])

    # Twin turned walnut vertical pillars (x=2..3 and x=11..12, y=11..40)
    for px0, is_left in ((2, True), (11, False)):
        c.vline(px0, 11, 40, wd[4] if is_left else wd[2])
        c.vline(px0 + 1, 11, 40, dw[2] if is_left else dw[0])
        # Turned baluster brass/wood collars
        for cy in (17, 31, 38):
            c.set(px0, cy, yl[4] if is_left else yl[3])

    # Upper Walnut Ring Shelf #1 (x=1..13, y=11..13)
    c.rect(1, 11, 13, 13, wd[3])
    c.hline(1, 13, 11, dw[1])
    c.hline(2, 12, 12, cd[4])
    c.hline(1, 13, 13, dw[0])

    # Middle Walnut Ring Shelf #2 (x=1..13, y=24..26)
    c.rect(1, 24, 13, 26, wd[3])
    c.hline(1, 13, 24, dw[1])
    c.hline(2, 12, 25, cd[4])
    c.hline(1, 13, 26, dw[0])

    # -------- Stage 1: Top Ice-Water Glass Globe (x=4..10, y=2..11) --------
    # Glass chamber filled with ice water
    c.rect(4, 4, 10, 10, gl[4])
    c.vline(4, 5, 10, gl[2])
    c.vline(10, 5, 10, gl[2])
    c.vline(5, 5, 9, wh[6])  # bright glass highlight
    # Ice cubes floating in water
    c.rect(6, 5, 8, 7, gl[6])
    c.set(6, 5, wh[6])
    c.set(8, 7, cw[5])
    c.rect(6, 8, 9, 10, gl[5])
    # 3/4 Walnut & Brass Lid on top (y=1..4)
    c.set(7, 1, yl[5])               # brass finial knob
    c.hline(5, 9, 2, dw[1])
    c.hline(4, 10, 3, wd[5])         # elliptical walnut lid top
    c.hline(5, 9, 4, dw[2])

    # Precision Brass Drip Valve Cock below Shelf #1 (y=14..15)
    c.hline(6, 9, 14, yl[4])
    c.set(9, 14, yl[5])              # brass thumbscrew
    c.set(7, 15, gl[6])              # falling ice-water droplet!

    # -------- Stage 2: Middle Ground-Coffee Glass Column (x=5..9, y=16..23) --------
    c.rect(5, 16, 9, 23, dw[2])
    c.vline(4, 16, 23, gl[2])
    c.vline(10, 16, 23, gl[2])
    c.vline(5, 16, 23, gl[5])        # glass wall specular over dark grounds
    c.hline(6, 8, 16, cw[4])         # top dispersion paper filter disc
    c.hline(6, 8, 18, wd[3])
    c.hline(6, 8, 20, wd[2])
    c.hline(6, 8, 22, dw[3])
    c.hline(6, 8, 23, cw[3])         # bottom filter disc

    # -------- Stage 3: Spiraling Glass Condenser Coil (x=5..9, y=27..33) --------
    # Helical glass loops carrying amber coffee drops
    coil_pixels = [
        (7, 27, gl[5]), (6, 28, gl[6]), (7, 28, og[3]), (8, 28, gl[4]),
        (9, 29, gl[5]), (8, 30, og[4]), (7, 30, gl[6]), (6, 30, wd[3]),
        (5, 31, gl[6]), (6, 32, gl[5]), (7, 32, og[3]), (8, 32, gl[4]),
        (7, 33, og[4]),
    ]
    for cx, cy, col in coil_pixels:
        c.set(cx, cy, col)

    # -------- Stage 4: Bottom Amber Cold-Brew Glass Carafe (x=4..10, y=34..42) --------
    # Flask neck (x=6..8, y=34..35)
    c.vline(6, 34, 35, gl[5])
    c.set(7, 34, gl[4])
    c.vline(8, 34, 35, gl[2])
    # Rounded carafe body (x=4..10, y=36..42)
    c.rect(4, 36, 10, 41, gl[4])
    c.vline(4, 37, 41, gl[2])
    c.vline(10, 37, 41, gl[2])
    c.hline(5, 9, 42, dw[1])
    # Upper clear glass air space (y=36..37)
    c.hline(5, 9, 36, gl[5])
    c.set(5, 37, wh[6])  # specular highlight
    # Rich jewel-amber cold brew coffee fill (y=38..41)
    c.hline(5, 9, 38, og[4])         # glowing amber meniscus!
    c.rect(5, 39, 9, 41, cp[3])
    c.rect(6, 40, 9, 41, dw[2])
    c.set(5, 39, og[3])              # amber rim glow
    c.set(5, 40, wh[5])              # glass reflection dot
    # Dainty glass server handle on right (x=13..14? keep inside pillar at x=10..11)
    c.set(11, 37, gl[5])
    c.set(11, 39, gl[4])

    c.save("mo2k-c05-coldbrew-tower")


# ==============================================================================
# 6. mo2k-c05-pourover-bar-3 (3x2 = 48x32, Form A)
#    Warm oak specialty pour-over coffee bar lined with 3 glass servers,
#    ceramic drippers, gooseneck kettle, and digital scales
# ==============================================================================
def make_pourover_bar_3() -> None:
    c = Canvas(3, 2)
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    ku = P["kuro"]
    st = P["steel"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    cp = P["rooftile"]
    tl = P["teal"]
    gr = P["green"]
    sh = P["asphalt"][0]

    # Grounding shadow
    c.hline(3, 47, 30, sh)
    c.vline(47, 25, 30, sh)

    # -------- Strict Class A 3/4 Oak Bar Cabinet (x=1..46, y=8..29) --------
    # Vertical outer edges x=1 and x=46 strictly straight!
    # 8px deep 3/4 warm honey-oak countertop (y=8..15)
    c.rect(1, 8, 46, 15, cd[4])
    c.hline(1, 46, 8, wd[1])   # back outline
    c.vline(1, 8, 29, wd[1])   # left vertical outline
    c.vline(46, 8, 29, wd[0])  # right vertical outline

    # Oak plank texture & top-left warmth on countertop
    c.rect(2, 9, 24, 14, cd[5])
    c.hline(3, 20, 10, cd[6])
    c.hline(8, 42, 11, cd[3])  # subtle wood grain seam
    c.hline(4, 38, 13, fw[4])
    c.hline(2, 45, 15, cd[6])  # crisp 1px sunlit front bullnose edge!
    c.hline(2, 45, 16, dw[1])  # 1px under-counter overhang shadow!

    # Front vertical oak cabinet (y=17..27) + matte-black toe-kick (y=28..29)
    c.rect(2, 17, 45, 27, cd[3])
    c.rect(2, 28, 45, 29, ku[1])
    c.hline(1, 46, 29, ku[0])

    # Vertical oak frame stiles dividing 3 barista bays (x=2..3, x=16, x=31, x=44..45)
    c.rect(2, 17, 3, 27, cd[4])
    c.vline(16, 17, 27, cd[4])
    c.vline(31, 17, 27, cd[3])
    c.rect(44, 17, 45, 27, wd[4])

    # Bay 1 (Left x=4..15, y=18..26): Open cubby with filter boxes & ceramic mugs
    c.rect(4, 18, 15, 26, dw[1])
    c.hline(4, 15, 26, wd[3])  # shelf bottom
    # Kraft V60 paper filter box (x=5..8, y=21..25)
    c.rect(5, 21, 8, 25, cr[4])
    c.set(6, 22, wd[3])
    # Stacked white mugs (x=10..13, y=20..25)
    c.rect(10, 20, 13, 25, wh[5])
    c.hline(10, 13, 22, cw[3])
    c.vline(10, 20, 25, wh[6])

    # Bay 2 (Center x=17..30, y=18..26): Twin oak barista drawers with brass pulls
    c.rect(17, 18, 30, 21, cd[4])
    c.box_outline(17, 18, 30, 21, wd[2])
    c.hline(18, 29, 19, cd[5])
    c.hline(22, 25, 20, yl[4])  # upper brass drawer pull

    c.rect(17, 23, 30, 26, cd[3])
    c.box_outline(17, 23, 30, 26, wd[1])
    c.hline(18, 29, 24, cd[4])
    c.hline(22, 25, 25, yl[4])  # lower brass drawer pull

    # Bay 3 (Right x=32..43, y=18..26): Open shelf with 3 specialty coffee bean tins/bags
    c.rect(32, 18, 43, 26, dw[1])
    c.hline(32, 43, 26, wd[3])
    # 3 colorful retail bean bags (teal, terracotta, cream)
    for bx, bcol, lcol in ((33, tl[3], cr[5]), (37, cp[4], wh[6]), (41, cr[5], dw[2])):
        c.rect(bx, 20, bx + 2, 25, bcol)
        c.hline(bx, bx + 2, 20, yl[3])  # bag clip
        c.set(bx + 1, 22, lcol)         # origin label

    # -------- 3 Pour-Over Brewing Stations on Countertop (y=2..14) --------
    stations = [
        (4, wh, gr[4]),   # #1 White porcelain V60 + green scale LED
        (16, og, tl[4]),  # #2 Hammered copper V60 + cyan scale LED
        (28, tl, og[4]),  # #3 Celadon teal V60 + amber scale LED
    ]
    for sx, drip_ramp, led_col in stations:
        # Matte-black digital brew scale pad (9px wide x 4px deep, y=11..14)
        c.rect(sx, 11, sx + 8, 14, ku[2])
        c.hline(sx, sx + 8, 11, ku[3])
        c.hline(sx, sx + 8, 14, ku[0])
        c.set(sx + 2, 13, led_col)      # glowing timer digits
        c.set(sx + 3, 13, led_col)
        c.set(sx + 6, 13, st[4])

        # Clear glass range server sitting on scale (sx+1..sx+7, y=7..12)
        c.rect(sx + 1, 8, sx + 7, 12, gl[4])
        c.vline(sx + 1, 8, 12, gl[2])
        c.vline(sx + 7, 8, 12, gl[2])
        c.vline(sx + 2, 8, 11, wh[6])   # bright left glass reflection
        # Freshly brewed ruby-amber specialty coffee inside server (y=10..12)
        c.hline(sx + 2, sx + 6, 10, og[3])
        c.rect(sx + 2, 11, sx + 6, 12, dw[2])
        c.set(sx + 2, 11, cp[3])
        # Tiny glass server handle on right (sx+8, y=9..11)
        c.set(sx + 8, 9, ku[2])
        c.set(sx + 8, 10, ku[1])

        # Conical ribbed V60 dripper perched on server (y=2..7)
        # Base flange sitting on server mouth (y=7, 5px wide)
        c.hline(sx + 2, sx + 6, 7, drip_ramp[-3])
        c.set(sx + 2, 7, drip_ramp[-1])
        # Narrow lower cone tip (y=6, 3px wide)
        c.hline(sx + 3, sx + 5, 6, drip_ramp[-3])
        c.set(sx + 3, 6, drip_ramp[-1])
        # Mid V-cone body (y=4..5, 5px wide) + dainty dripper side handle loop
        c.hline(sx + 2, sx + 6, 5, drip_ramp[-2])
        c.set(sx + 2, 5, drip_ramp[-1])
        c.set(sx + 6, 5, drip_ramp[-4])
        c.hline(sx + 2, sx + 6, 4, drip_ramp[-2])
        c.set(sx + 2, 4, drip_ramp[-1])
        c.set(sx + 7, 4, drip_ramp[-3])  # side handle ear
        # 3/4 Elliptical wide mouth of V60 cone (y=2..3, 7px wide) with wet dark coffee bloom!
        c.hline(sx + 2, sx + 6, 2, drip_ramp[-1])
        c.hline(sx + 1, sx + 7, 3, drip_ramp[-2])
        c.set(sx + 1, 3, drip_ramp[-1])
        c.set(sx + 7, 3, drip_ramp[-4])
        c.hline(sx + 3, sx + 5, 3, dw[2])  # blooming dark coffee bed inside cone!
        c.set(sx + 3, 2, wh[6])            # white paper filter tip peeking out!

    # -------- Sleek Matte-Black Gooseneck Kettle on Far Right (x=37..45, y=4..13) --------
    # Electric warming pad (x=39..44, y=11..13)
    c.rect(39, 11, 44, 13, ku[1])
    c.hline(39, 44, 11, ku[3])
    c.set(43, 13, og[4])  # temp hold LED
    # Tapered matte-black kettle body (x=39..44, y=5..11)
    c.rect(39, 6, 44, 11, ku[2])
    c.vline(39, 6, 11, ku[0])
    c.vline(44, 6, 11, ku[0])
    c.vline(40, 6, 10, ku[4])  # vertical metallic sheen
    # 3/4 Lid & walnut knob (y=4..5)
    c.hline(40, 43, 5, ku[3])
    c.set(41, 4, cd[5])        # warm walnut lid knob
    # Counterbalanced handle on right (x=45, y=6..9)
    c.vline(45, 6, 9, ku[1])
    # Signature S-curved slender gooseneck spout on left (x=36..38, y=5..10)
    c.set(38, 10, ku[3])
    c.set(38, 9, ku[3])
    c.set(37, 8, ku[4])
    c.set(37, 7, ku[4])
    c.set(37, 6, st[5])
    c.set(36, 6, cw[5])        # precision pour tip

    c.save("mo2k-c05-pourover-bar-3")


# ==============================================================================
# 7. mo2k-c05-ice-maker-cafe (2x2 = 32x32, Form A)
#    Brushed stainless steel under-counter commercial café ice machine
#    with angled front bin lid and ice scoop
# ==============================================================================
def make_ice_maker_cafe() -> None:
    c = Canvas(2, 2)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    gl = P["glass"]
    bl = P["blue"]
    gr = P["green"]
    sh = P["asphalt"][0]

    # Grounding shadow
    c.hline(4, 30, 30, sh)
    c.vline(30, 26, 30, sh)

    # Short leveling legs (y=29..30)
    c.rect(4, 29, 6, 30, ku[0])
    c.set(5, 29, st[4])
    c.rect(25, 29, 27, 30, ku[0])
    c.set(26, 29, st[3])

    # -------- Strict Class A Stainless Steel Cabinet (x=2..29, y=4..28) --------
    # Straight vertical left & right side edges x=2 and x=29!
    c.rect(2, 4, 29, 28, st[4])
    c.box_outline(2, 4, 29, 28, st[1])
    c.vline(29, 4, 28, st[0])

    # 7px Deep 3/4 Brushed Stainless Worktop (y=4..10)
    c.rect(3, 5, 28, 9, st[5])
    c.rect(3, 5, 16, 8, cw[4])
    # Subtle diagonal stainless sheen streaks
    for dx in range(0, 6):
        c.set(5 + dx, 5 + (dx // 2), cw[5])
        c.set(9 + dx, 5 + (dx // 2), cw[5])
    c.hline(3, 28, 10, cw[5])  # crisp 1px bright front worktop edge!
    c.hline(3, 28, 11, st[2])  # 1px under-top eave shadow

    # Sanitary Frost-Blue Acrylic Tray & Metal Ice Scoop on Top-Right (x=15..27, y=2..8)
    c.rect(15, 4, 27, 8, gl[3])
    c.rect(16, 5, 26, 7, gl[5])
    c.hline(16, 26, 8, gl[2])
    # Sparkling ice cubes + gleaming metal ice scoop with blue grip
    c.set(17, 6, wh[6])
    c.set(18, 5, gl[6])
    # Ice scoop bowl (x=18..22, y=3..6) + ergonomic blue handle (x=23..26, y=3..4)
    c.rect(18, 3, 22, 6, cw[4])
    c.hline(18, 22, 2, st[2])
    c.hline(18, 22, 3, wh[6])
    c.hline(18, 22, 6, st[2])
    c.set(17, 4, st[2])
    c.set(17, 5, st[4])
    c.hline(23, 26, 3, bl[3])
    c.hline(23, 26, 4, bl[1])
    c.set(24, 3, bl[4])

    # -------- Upper Recessed/Angled Ice Storage Bin Door (y=12..19) --------
    # Dark charcoal ABS side tracks framing the sliding bin door
    c.rect(3, 12, 28, 19, ku[2])
    c.vline(3, 12, 19, ku[1])
    c.vline(28, 12, 19, ku[0])
    # Angled brushed-steel bin lid plane with natural left-to-right 3/4 metallic falloff
    c.rect(5, 12, 16, 14, cw[4])
    c.rect(17, 12, 26, 14, st[5])
    c.hline(5, 18, 12, cw[5])
    c.vline(5, 12, 18, st[2])
    c.vline(26, 12, 18, st[2])
    # Full-width dark recessed grab-handle bar (x=6..25, y=15..16)
    c.rect(6, 15, 25, 16, ku[0])
    c.hline(7, 24, 15, ku[2])
    # Lower lid lip + frost-blue inspection window strip showing ice!
    c.hline(6, 25, 17, st[4])
    c.hline(8, 18, 18, gl[5])
    c.set(10, 18, wh[6])
    c.set(13, 18, gl[6])
    c.set(16, 18, wh[6])

    # -------- Lower Condenser Front Panel & Air Louvers (y=20..28) --------
    c.hline(3, 28, 20, st[1])  # horizontal panel seam
    c.rect(3, 21, 28, 27, st[4])
    c.vline(3, 21, 27, cw[4])  # left vertical highlight
    c.vline(28, 21, 27, st[3])

    # Prominent horizontal air-intake louver vents (x=5..20, y=22..26)
    for ly in (22, 24, 26):
        c.hline(5, 20, ly, ku[1])
        c.hline(5, 20, ly + 1 if ly < 26 else 27, st[5])

    # Right-side status badge & LED indicators (x=22..26, y=22..26)
    c.rect(22, 22, 26, 26, ku[1])
    c.set(23, 23, gr[4])  # power/run green LED
    c.set(25, 23, gl[5])  # ice-harvest cyan LED
    c.hline(23, 25, 25, bl[4])  # brand stripe

    c.save("mo2k-c05-ice-maker-cafe")


# ==============================================================================
# 8. mo2k-c05-blender-soundenc (1x2 = 16x32, Form C)
#    Matte-black café commercial smoothie blender inside clear acrylic
#    sound enclosure filled with berry frappe
# ==============================================================================
def make_blender_soundenc() -> None:
    c = Canvas(1, 2)
    ku = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    pk = P["pink"]
    mp = P["maple"]
    rd = P["red"]
    bl = P["blue"]
    sh = P["asphalt"][0]

    # Grounding shadow
    c.hline(3, 14, 30, sh)
    c.vline(14, 27, 30, sh)

    # Rubber feet (y=29..30)
    c.rect(3, 29, 4, 30, ku[0])
    c.rect(11, 29, 12, 30, ku[0])

    # -------- Heavy Matte-Black Motor Base (x=2..13, y=19..28) --------
    c.rect(2, 19, 13, 28, ku[2])
    c.box_outline(2, 19, 13, 28, ku[0])
    # 3px 3/4 upper motor deck & rubber sound-seal gasket (y=19..21)
    c.hline(3, 12, 19, ku[3])
    c.hline(3, 12, 20, ku[2])
    c.hline(3, 12, 21, st[4])  # chrome/steel trim ring
    # Left highlight chamfer
    c.vline(3, 22, 27, ku[3])
    # Glowing blue/cyan LCD program screen (x=4..9, y=22..23)
    c.rect(4, 22, 9, 23, bl[1])
    c.hline(5, 8, 22, gl[5])
    c.set(6, 23, bl[4])
    # Tactile speed buttons + red pulse switch (y=25..27)
    for bx in (4, 6, 8):
        c.set(bx, 25, st[5])
        c.set(bx, 27, st[4])
    c.rect(10, 25, 11, 26, rd[3])
    c.set(10, 25, rd[4])

    # -------- Clear Hinged Acrylic Sound Enclosure Dome (x=2..13, y=2..19) --------
    # Outer clear acrylic shell outlined in crisp cool glass-blue (gl[2])
    c.rect(2, 3, 13, 18, gl[4])
    c.hline(3, 12, 2, gl[2])
    c.vline(2, 3, 18, gl[2])
    c.vline(13, 3, 18, gl[2])
    c.hline(2, 13, 19, ku[1])  # rubber seal at base of hood

    # 3/4 Transparent Top Plane of Acrylic Hood (y=3..6)
    c.rect(3, 3, 12, 5, gl[5])
    c.hline(3, 10, 3, wh[6])   # bright top-left acrylic specular edge
    c.hline(3, 12, 6, cw[5])   # front upper curve highlight of hood
    c.rect(6, 2, 9, 2, ku[2])  # rear hinge clip
    # Left & right vertical acrylic wall refraction
    c.vline(3, 6, 18, wh[6])
    c.vline(12, 6, 18, gl[3])

    # -------- Inside Enclosure: Blender Pitcher Filled with Berry Frappe (x=4..11, y=6..18) --------
    # Black rubber blender jar lid (x=4..10, y=6..7)
    c.hline(5, 9, 5, ku[2])    # center feeder cap
    c.hline(4, 10, 6, ku[1])
    c.hline(4, 10, 7, ku[0])

    # Vibrant Swirled Berry-Raspberry Frappe inside jar (x=4..10, y=8..16)
    # Creamy whipped berry foam top (y=8..9)
    c.hline(4, 10, 8, wh[6])
    c.hline(4, 10, 9, pk[5])
    c.set(6, 8, pk[4])
    # Rich berry smoothie body (y=10..16)
    c.rect(4, 10, 10, 16, pk[3])
    c.vline(4, 10, 16, pk[4])  # lit left side
    c.vline(10, 10, 16, mp[3]) # deeper berry right side
    # Swirl ribbons & measurement ticks
    for sx, sy, scol in (
        (6, 10, mp[4]), (7, 11, pk[5]), (8, 11, mp[3]),
        (5, 12, wh[5]), (6, 13, mp[3]), (8, 13, pk[4]),
        (5, 14, wh[5]), (7, 14, pk[2]), (9, 15, mp[2]),
        (6, 16, mp[3]), (8, 16, pk[2]),
    ):
        c.set(sx, sy, scol)

    # Black pitcher handle visible on right inside hood (x=11, y=8..14)
    c.vline(11, 8, 14, ku[1])
    # Stainless blade collar base at bottom of jar (x=5..9, y=17..18)
    c.rect(5, 17, 9, 18, st[4])
    c.set(6, 17, cw[5])

    # Clear acrylic front lift-handle tab on hood (x=6..9, y=18)
    c.hline(6, 9, 18, wh[6])

    c.save("mo2k-c05-blender-soundenc")


# ==============================================================================
# 9. mo2k-c05-hot-water-disp (1x2 = 16x32, Form A)
#    Stainless steel commercial café hot-water boiler
#    with digital temp LED and porcelain drip grate
# ==============================================================================
def make_hot_water_disp() -> None:
    c = Canvas(1, 2)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    rd = P["red"]
    og = P["orange"]
    gr = P["green"]
    gl = P["glass"]
    sh = P["asphalt"][0]

    # Grounding shadow
    c.hline(3, 14, 30, sh)
    c.vline(14, 26, 30, sh)

    # Dark feet (y=29..30)
    c.rect(3, 29, 4, 30, ku[0])
    c.rect(11, 29, 12, 30, ku[0])

    # -------- Strict Class A Stainless Steel Column (x=2..13, y=2..28) --------
    # Straight vertical outer edges x=2 and x=13!
    c.rect(2, 2, 13, 28, st[4])
    c.box_outline(2, 2, 13, 28, st[1])
    c.vline(13, 2, 28, st[0])

    # 5px Deep 3/4 Brushed Stainless Top Lid (y=2..6)
    c.rect(3, 3, 12, 5, st[5])
    c.rect(3, 3, 8, 4, cw[4])
    c.set(7, 4, st[3])         # tiny top vent/service screw
    c.hline(3, 12, 6, cw[5])   # crisp 1px bright front lid edge!
    c.hline(3, 12, 7, st[2])   # 1px under-lid eave shadow!

    # Brushed stainless vertical shading on body (y=8..24)
    c.vline(3, 8, 24, cw[4])
    c.vline(4, 8, 24, st[5])
    c.vline(11, 8, 24, st[3])
    c.vline(12, 8, 24, st[2])

    # Inset Digital Temperature LED Fascia (x=4..11, y=9..13)
    c.rect(4, 9, 11, 13, ku[0])
    c.hline(4, 11, 13, st[5])  # lower bevel highlight
    # Glowing red-orange "96" temp digits + green ready dot
    c.set(5, 10, og[5])
    c.set(6, 10, og[4])
    c.set(5, 11, rd[4])
    c.set(6, 11, og[4])
    c.set(6, 12, rd[3])

    c.set(8, 10, og[4])
    c.set(8, 11, og[5])
    c.set(9, 11, rd[4])
    c.set(8, 12, rd[3])
    c.set(9, 12, og[4])

    c.set(10, 10, gr[4])       # green ready status LED

    # Recessed Stainless Cup-Splash Alcove (x=4..11, y=17..24)
    c.rect(4, 17, 11, 24, st[2])
    c.hline(4, 11, 17, st[1])
    c.vline(4, 18, 24, st[1])

    # Central Chrome & Red-Collar Safety Draw-Off Tap (x=6..9, y=15..20)
    c.rect(6, 15, 9, 16, cw[5])  # chrome faucet collar
    c.hline(6, 9, 17, rd[3])     # red hot-water warning ring
    c.rect(7, 15, 8, 17, ku[1])  # black pull-down safety lever
    c.set(7, 15, ku[3])
    c.rect(7, 18, 8, 20, st[5])  # downward dispense nozzle
    c.set(7, 19, cw[5])
    c.set(7, 21, gl[6])          # tiny hot-water drop glint

    # -------- 3/4 White Porcelain Drip Grate & Stainless Tray (y=24..28) --------
    # 3px 3/4 white porcelain slotted grate top (x=3..12, y=24..26)
    c.rect(3, 24, 12, 26, wh[5])
    c.hline(3, 12, 24, wh[6])
    for gx in (4, 6, 8, 10):
        c.set(gx, 25, st[3])     # porcelain drain slots
    c.hline(3, 12, 26, cw[4])    # crisp porcelain front edge
    # Stainless drip tray front skirt (y=27..28)
    c.hline(3, 12, 27, st[4])
    c.set(3, 27, cw[4])
    c.hline(2, 13, 28, st[1])

    c.save("mo2k-c05-hot-water-disp")


# ==============================================================================
# 10. mo2k-c05-syrup-pump-rack (2x1 = 32x16, Form B)
#     2-tier walnut café bar rack lined with 6 colorful glass coffee syrup
#     bottles (vanilla, caramel, hazelnut, berry, mint, mocha) with gold pumps
# ==============================================================================
def make_syrup_pump_rack() -> None:
    c = Canvas(2, 1)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    yl = P["yellow"]
    og = P["orange"]
    cp = P["rooftile"]
    cr = P["cream"]
    wh = P["white"]
    gl = P["glass"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    gr = P["green"]
    sh = P["asphalt"][0]

    # Grounding shadow at y=15
    c.hline(3, 30, 15, sh)
    c.vline(30, 12, 15, sh)

    # -------- 2-Tier Stepped Dark-Walnut Organizer Box (x=2..29, y=5..14) --------
    # Back upper walnut cradle & side cheeks
    c.rect(2, 6, 29, 14, dw[2])
    c.vline(2, 6, 14, dw[0])
    c.vline(29, 6, 14, dw[0])
    # Stepped left & right walnut side walls (high at y=6..8, front step at y=9..14)
    c.vline(3, 6, 9, wd[4])
    c.vline(3, 10, 13, cd[4])
    c.vline(28, 6, 13, wd[2])
    c.hline(2, 29, 5, dw[1])

    # -------- 6 Staggered Glass Syrup Bottles with Gold Pumps (4px wide each: x=4..27) --------
    # Alternating Back Tier (y_pump=0, elevated) and Front Lower Tier (y_pump=2, stepped down 2px)
    # so all 6 bottles, 6 gold pumps, colorful glass syrups, and cream labels read with zero occlusion!
    bottles = [
        # (x0, y_top, name, liquid_hi, liquid_mid, liquid_lo, label_accent)
        (4,  0, "vanilla",  yl[5], yl[4], og[3], yl[3]),   # Back 1: Golden Vanilla
        (8,  2, "berry",    pk[4], rd[3], rd[1], rd[3]),   # Front 1: Ruby Raspberry
        (12, 0, "caramel",  og[4], og[3], cp[2], og[3]),   # Back 2: Salted Caramel
        (16, 2, "mint",     tl[4], gr[3], gr[1], gr[3]),   # Front 2: Mint / Matcha
        (20, 0, "hazelnut", cd[4], wd[4], dw[2], gr[3]),   # Back 3: Roasted Hazelnut
        (24, 2, "mocha",    wd[4], dw[3], dw[1], yl[3]),   # Front 3: Dark Mocha Sauce
    ]

    for x0, yt, _name, l_hi, l_mid, l_lo, acc in bottles:
        # Gold pump nozzle & curved left-pointing spout (yt..yt+1)
        c.set(x0, yt, yl[4])          # gold spout tip pointing left!
        c.set(x0 + 1, yt, yl[5])      # gold pump head highlight
        c.set(x0 + 2, yt, yl[4])      # gold pump crown
        c.set(x0 + 1, yt + 1, yl[4])  # pump stem
        c.set(x0 + 2, yt + 1, yl[2])
        # Gold/brass bottle collar cap (yt+2)
        c.set(x0 + 1, yt + 2, yl[5])
        c.set(x0 + 2, yt + 2, yl[3])
        # Clear glass bottle shoulder (yt+3)
        c.set(x0, yt + 3, wh[6])
        c.set(x0 + 1, yt + 3, gl[5])
        c.set(x0 + 2, yt + 3, l_hi)
        c.set(x0 + 3, yt + 3, gl[3])

        # Glass syrup body down to walnut rail (yt+4 .. 11)
        for by in range(yt + 4, 12):
            c.set(x0, by, l_hi)
            c.set(x0 + 1, by, l_mid)
            c.set(x0 + 2, by, l_mid)
            c.set(x0 + 3, by, l_lo)
        # Vertical glass specular glint on left edge
        c.set(x0, yt + 4, wh[6])
        c.set(x0, yt + 5, l_hi)

        # Crisp cream paper café label band (3px tall)
        ly = yt + 6
        if ly + 1 <= 11:
            c.hline(x0 + 1, x0 + 2, ly, cr[6])
            c.set(x0 + 1, ly + 1, acc)    # flavor emblem dot
            c.set(x0 + 2, ly + 1, cr[5])

    # Middle walnut tier divider visible between front & back bottles (y=9)
    for dx in (4, 12, 20):
        c.hline(dx, dx + 3, 10, dw[1])
        c.hline(dx, dx + 3, 11, wd[3])

    # Front Walnut Lower Tray Rail cradling all bottles (x=2..29, y=12..14)
    c.hline(3, 28, 12, cd[5])        # gleaming warm walnut front rail lip
    c.hline(20, 28, 12, wd[5])
    c.hline(3, 28, 13, wd[3])        # walnut front face
    c.rect(15, 13, 16, 13, yl[4])    # tiny brass bar plaque in center
    c.hline(2, 29, 14, dw[0])        # dark walnut base outline

    c.save("mo2k-c05-syrup-pump-rack")


# ==============================================================================
# 4x Visual QA Contact Sheet Builder -> preview_4x.png
# ==============================================================================
def build_preview_4x() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = catalog["batches"]["c05_b01"]["items"]

    scale = 4
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 276
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2,000 - c05_b01 (Specialty Cafe Machinery 10/10) @ 4x + 1x",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, item in enumerate(items):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + row * cell_h

        # Card background & subtle checker tile grid
        draw.rectangle(
            [cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6],
            fill=(48, 52, 66, 255),
            outline=(84, 90, 108, 255),
        )

        piece_path = PIECES_DIR / f"{item['id']}.png"
        spr = Image.open(piece_path).convert("RGBA")
        up = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)

        # Checkerboard behind 4x sprite to verify crisp binary alpha & grounding
        stage_x = cx + (cell_w - up.width) // 2
        stage_y = cy + 52 + (192 - up.height) // 2
        tile_px = 16 * scale
        for ty in range(item["h"]):
            for tx in range(item["w"]):
                c_bg = (62, 67, 82, 255) if (tx + ty) % 2 == 0 else (55, 60, 74, 255)
                bx0 = stage_x + tx * tile_px
                by0 = stage_y + ty * tile_px
                draw.rectangle([bx0, by0, bx0 + tile_px - 1, by0 + tile_px - 1], fill=c_bg)

        sheet.alpha_composite(up, (stage_x, stage_y))
        # Also paste 1x native sprite in top-right corner of card
        sheet.alpha_composite(spr, (cx + cell_w - spr.width - 14, cy + 12))

        label = f"{idx+1}. {item['id'].replace('mo2k-c05-', '')}"
        meta = f"{item['w']}x{item['h']} ({spr.width}x{spr.height}px) [Class {item['formClass']}]"
        draw.text((cx + 12, cy + 10), label, fill=(250, 243, 220, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 24), meta, fill=(168, 174, 176, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    make_espresso_2grp()
    make_espresso_3grp()
    make_grinder_pro_dbl()
    make_roaster_drum_lg()
    make_coldbrew_tower()
    make_pourover_bar_3()
    make_ice_maker_cafe()
    make_blender_soundenc()
    make_hot_water_disp()
    make_syrup_pump_rack()
    build_preview_4x()
    print("Generated 10/10 sprites + preview_4x.png")


if __name__ == "__main__":
    main()
