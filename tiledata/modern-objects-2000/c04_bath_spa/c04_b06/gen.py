#!/usr/bin/env python3
"""
Blank-slate 1-Pass Carbon Medium generator for Batch c04_b06 (스파·마사지·에스테틱 10종)
OpenRPGMaker Modern Objects 2,000 — Category c04_bath_spa.

Strict adherence to:
- harness-data/object-gate/view34-guide.png & view34-pairs.png
- Form-Class A/B/C physical depth 3/4 orthographic projection (no trapezoid, no iso side face)
- 100% locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

CLEAR = (0, 0, 0, 0)


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

R: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in cols] for k, cols in RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in R.values() for c in cols
}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must not exist in palette"


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px_access = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return CLEAR

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, col)

    def box(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        border_col: tuple[int, int, int, int],
        fill_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill_col is not None:
            self.rect(x1, y1, x2, y2, fill_col)
        self.hline(x1, x2, y1, border_col)
        self.hline(x1, x2, y2, border_col)
        self.vline(x1, y1, y2, border_col)
        self.vline(x2, y1, y2, border_col)

    def ellipse(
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

    def save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px_access[x, y]
                if a == 0:
                    continue
                assert a == 255, f"Alpha violation at ({x},{y}): {a}"
                assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, "PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c04-massage-bed-spa (3x2 = 48x32, Form-Class A)
# Cushioned cream spa massage table with face-cradle cutout, warm wood legs,
# lower towel shelf, and folded runner
# ---------------------------------------------------------------------------
def draw_massage_bed_spa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    wh = R["white"]
    cd = R["cedar"]
    wd = R["wood"]
    md = R["midori"]
    pk = R["pink"]
    fl = R["foliage"]
    pv = R["pavement"]
    og = R["orange"]

    # Ground contact shadow (top-left warm light -> bottom-right offset)
    c.rect(9, 27, 45, 29, pv[1])
    c.hline(10, 44, 30, pv[1])
    c.rect(8, 28, 11, 29, pv[0])
    c.rect(41, 28, 44, 29, pv[0])

    # Back wooden legs (depth offset: higher & darker)
    c.rect(11, 18, 13, 26, wd[1])
    c.vline(11, 18, 26, wd[0])
    c.rect(38, 18, 40, 26, wd[1])
    c.vline(40, 18, 26, wd[0])

    # Slatted lower wooden towel shelf (3/4 plane y=21..25)
    c.rect(10, 21, 41, 24, cd[3])
    c.hline(10, 41, 21, wd[2])
    for sy in (22, 24):
        c.hline(11, 40, sy, cd[4])
    for sx in range(13, 40, 5):
        c.vline(sx, 21, 24, wd[2])
    c.hline(10, 41, 25, cd[2])
    c.hline(10, 41, 26, wd[0])

    # Lower shelf props: folded spa sheets (left), rolled white towels (mid), oil bottle (right)
    # Left folded cream & white bath sheets
    c.box(13, 19, 21, 24, cr[0], cr[4])
    c.hline(14, 20, 20, cr[6])
    c.hline(14, 20, 21, cr[5])
    c.hline(14, 20, 22, wh[6])
    c.hline(14, 20, 23, wh[4])

    # Mid 3 rolled white spa towels
    for rx in (23, 27, 31):
        c.rect(rx, 20, rx + 2, 24, wh[5])
        c.hline(rx, rx + 2, 20, wh[6])
        c.set(rx + 1, 22, wh[2])  # spiral roll core
        c.vline(rx + 2, 21, 24, wh[3])
        c.hline(rx, rx + 2, 24, wh[1])

    # Right amber aroma oil bottle + small wooden bowl on shelf
    c.rect(35, 19, 37, 24, og[2])
    c.vline(35, 20, 23, og[4])
    c.set(36, 18, wd[0])
    c.set(36, 21, cr[5])

    # Under-mattress solid wood frame apron & diagonal corner braces
    c.rect(8, 17, 43, 19, cd[3])
    c.hline(8, 43, 17, wd[2])
    c.hline(9, 42, 18, cd[4])
    c.hline(8, 43, 19, wd[0])
    # Braces
    c.set(11, 20, cd[2])
    c.set(12, 20, wd[1])
    c.set(39, 20, wd[1])
    c.set(40, 20, cd[2])

    # Front cedar legs (brighter, reaching y=29)
    for lx in (8, 41):
        c.vline(lx, 17, 29, wd[0])
        c.vline(lx + 1, 17, 28, cd[5])
        c.vline(lx + 2, 17, 28, cd[3])
        c.vline(lx + 3, 17, 29, wd[0])
        c.hline(lx, lx + 3, 29, wd[0])
        c.hline(lx + 1, lx + 2, 28, wd[2])

    # Face-cradle head cushion extending left (x=1..7, y=7..15)
    # Dual metal/wood bracket rods connecting cradle to bed
    c.hline(5, 7, 14, wd[1])
    c.hline(5, 7, 15, wd[0])
    # U-shaped face pillow (3/4 view with cutout hole)
    c.rect(2, 7, 7, 13, cr[5])
    c.hline(2, 7, 6, cr[0])
    c.vline(1, 7, 13, cr[0])
    c.hline(2, 6, 7, cr[6])
    c.hline(2, 6, 12, cr[3])
    c.hline(2, 7, 13, cr[0])
    # Oval face cutout opening showing dark hollow + inner rim
    c.rect(3, 8, 5, 10, cr[2])
    c.rect(3, 9, 5, 10, pv[0])
    c.set(4, 8, pv[0])

    # Main Cushioned Cream Massage Bed Mattress (x=7..44, y=4..16) — Class A!
    # Strict orthogonal vertical left/right edges!
    # 8px deep 3/4 top surface: y=5..12
    c.rect(8, 5, 43, 12, cr[5])
    c.hline(8, 43, 4, cr[0])
    c.vline(7, 5, 16, cr[0])
    c.vline(44, 5, 16, cr[0])
    # Top-left warm highlight & subtle upholstery contour
    c.rect(8, 5, 38, 7, cr[6])
    c.hline(8, 43, 5, wh[6])
    c.vline(8, 5, 12, wh[6])
    c.vline(43, 5, 12, cr[4])
    # Subtle center longitudinal stitch seam on leather
    for sx in range(11, 29, 2):
        c.set(sx, 8, cr[4])
    # 1px crisp front bevel edge at y=12..13
    c.hline(8, 43, 12, wh[6])
    # 3px plush vertical front skirt (y=13..15) + bottom outline y=16
    c.hline(8, 43, 13, cr[4])
    c.hline(8, 43, 14, cr[3])
    c.hline(8, 43, 15, cr[2])
    c.hline(8, 43, 16, cr[0])

    # Cylindrical cream ankle bolster pillow on left/head or foot end (x=39..42, y=5..11)
    c.rect(39, 6, 42, 11, cr[5])
    c.vline(39, 6, 11, cr[3])
    c.vline(40, 6, 11, wh[6])
    c.vline(42, 6, 11, cr[3])
    c.hline(39, 42, 5, cr[2])
    c.hline(39, 42, 11, cr[2])

    # Folded sage-green luxury spa runner draped across x=29..37
    # Top portion on mattress (y=5..12)
    c.rect(29, 5, 37, 12, md[5])
    c.vline(29, 5, 12, md[3])
    c.vline(37, 5, 12, md[3])
    c.rect(30, 5, 35, 8, md[6])
    # Front bevel of runner at y=12
    c.hline(29, 37, 12, md[7])
    # Hanging runner skirt draping over front mattress edge (y=13..19)
    c.rect(29, 13, 37, 18, md[4])
    c.vline(29, 13, 18, md[1])
    c.vline(37, 13, 18, md[1])
    c.hline(30, 36, 13, md[5])
    c.hline(30, 36, 17, cr[5])  # woven gold-cream trim stripe
    c.hline(29, 37, 19, md[1])

    # Rolled white hand towel + pink orchid bloom resting atop the sage runner
    c.rect(31, 7, 35, 9, wh[6])
    c.hline(31, 35, 10, wh[3])
    c.set(31, 8, wh[4])
    # Tiny orchid flower
    c.set(33, 7, pk[4])
    c.set(34, 7, pk[5])
    c.set(33, 8, pk[5])
    c.set(32, 8, fl[4])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c04-facial-steamer (1x2 = 16x32, Form-Class C)
# Rolling white-and-chrome aesthetician facial ozone steamer with articulated
# magnifying arm and fine mist
# ---------------------------------------------------------------------------
def draw_facial_steamer() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    tl = R["teal"]
    og = R["orange"]
    pv = R["pavement"]

    # Ground shadow
    c.rect(3, 28, 13, 30, pv[1])
    c.hline(5, 11, 27, pv[1])

    # 5-Star rolling caster base (Class C front/back leg depth offset)
    # Back legs (higher & darker: y=26..27)
    c.hline(3, 6, 26, st[2])
    c.hline(8, 11, 26, st[2])
    c.set(3, 27, kr[1])
    c.set(11, 27, kr[1])
    # Front legs (lower & brighter: y=27..29)
    c.set(5, 27, st[5])
    c.set(4, 28, st[4])
    c.set(2, 28, st[3])
    c.set(3, 28, st[4])
    c.rect(2, 29, 3, 30, kr[0])  # front-left caster wheel

    c.set(9, 27, st[4])
    c.set(10, 28, st[3])
    c.set(11, 28, st[3])
    c.rect(11, 29, 12, 30, kr[0])  # front-right caster wheel

    c.vline(7, 27, 28, st[5])
    c.rect(7, 29, 8, 30, kr[1])  # front-center caster wheel

    # Central telescopic chrome stand pole (x=6..8, y=10..26)
    c.vline(6, 11, 26, st[1])
    c.vline(7, 11, 26, st[6])
    c.vline(8, 11, 26, st[3])
    # Height adjustment black locking collar at y=23
    c.hline(6, 8, 23, kr[1])
    c.set(5, 23, kr[2])

    # Mid-height Ozone Steamer Housing (x=4..10, y=13..18)
    # 3px 3/4 top cap (y=13..15)
    c.hline(4, 10, 12, cw[0])
    c.rect(4, 13, 10, 15, wh[6])
    c.hline(4, 10, 14, cw[5])
    c.hline(4, 10, 15, wh[6])  # front edge highlight
    # Front control box (y=16..18)
    c.rect(4, 16, 10, 18, cw[3])
    c.vline(3, 13, 18, cw[0])
    c.vline(11, 13, 18, cw[0])
    c.hline(4, 10, 18, cw[1])
    # Glowing ozone & heater switches
    c.set(5, 16, tl[4])
    c.set(6, 16, tl[5])
    c.set(8, 16, og[4])
    c.set(9, 17, kr[1])

    # Clear glass water reservoir jar below housing (x=5..9, y=19..22)
    c.rect(5, 19, 9, 22, gl[4])
    c.vline(5, 19, 22, gl[1])
    c.vline(9, 19, 22, gl[1])
    c.hline(5, 9, 22, gl[1])
    c.vline(6, 19, 21, gl[6])  # water sheen
    c.vline(7, 19, 21, st[3])  # internal immersion heating coil
    c.hline(6, 8, 20, wh[6])  # water meniscus line

    # Articulated Magnifying Ring Lamp on left (x=1..5, y=3..11)
    # Slim spring arm from pole (x=3..5, y=8..11)
    c.set(4, 11, cw[4])
    c.set(3, 10, cw[5])
    c.set(2, 9, st[3])
    c.set(2, 8, cw[5])
    # Circular LED magnifying lamp head (x=1..5, y=3..7)
    c.box(1, 3, 5, 7, cw[1], wh[6])
    c.set(1, 3, CLEAR)
    c.set(5, 3, CLEAR)
    c.set(1, 7, CLEAR)
    c.set(5, 7, CLEAR)
    c.hline(2, 4, 2, cw[1])
    c.hline(2, 4, 3, wh[6])
    # Cyan magnifying glass lens center
    c.rect(2, 4, 4, 6, gl[5])
    c.set(2, 4, wh[6])
    c.set(4, 6, gl[3])

    # Articulated Ozone Steamer Spray Arm extending up-right (y=3..11)
    c.vline(6, 6, 11, st[2])
    c.vline(7, 6, 11, st[6])
    # Pivot knuckle at (6..7, 4..5)
    c.rect(6, 4, 8, 5, kr[1])
    c.set(7, 4, st[5])
    # Angled white steamer arm reaching cleanly up-right (x=8..12, y=3..5)
    c.hline(8, 11, 3, cw[0])
    c.hline(8, 12, 4, wh[6])
    c.hline(9, 11, 5, cw[3])
    # Distinct downward ozone spray nozzle head at (11..12, 5..6)
    c.rect(11, 5, 12, 6, kr[1])
    c.set(12, 5, st[5])
    c.set(12, 7, st[4])

    # Expanding airy cone of fine ozone mist drifting down-right (100% binary alpha!)
    c.set(13, 7, wh[6])
    c.set(14, 7, gl[6])
    c.set(13, 9, cw[5])
    c.set(15, 8, wh[6])
    c.set(14, 10, gl[6])
    c.set(15, 10, cw[4])
    c.set(12, 9, gl[5])
    c.set(15, 6, gl[6])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c04-hot-stone-warmer (2x2 = 32x32, Form-Class A)
# Warm bamboo spa cart topped with matte-black electric hot-stone warmer
# filled with glossy basalt stones and oils
# ---------------------------------------------------------------------------
def draw_hot_stone_warmer() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    sw = R["straw"]
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cr = R["cream"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    pv = R["pavement"]

    # Ground shadow
    c.rect(4, 28, 29, 30, pv[1])
    c.hline(6, 27, 31, pv[1])

    # 4 Rolling casters (back higher, front lower)
    c.rect(6, 26, 7, 27, kr[1])
    c.rect(24, 26, 25, 27, kr[1])
    c.rect(4, 28, 5, 30, kr[0])
    c.set(5, 28, yl[3])
    c.rect(26, 28, 27, 30, kr[0])
    c.set(26, 28, yl[3])

    # Back bamboo legs (x=6, x=25)
    c.vline(6, 15, 26, wd[1])
    c.vline(25, 15, 26, wd[1])

    # Lower bamboo shelf (3/4 plane y=21..25, front apron y=26..27)
    c.rect(5, 21, 26, 25, cd[4])
    c.hline(5, 26, 21, wd[2])
    c.hline(6, 25, 22, cd[5])
    c.hline(6, 25, 24, sw[4])
    c.hline(5, 26, 26, cd[2])
    c.hline(5, 26, 27, wd[0])

    # Props on lower bamboo shelf: folded cream/white spa towels & wooden stone bowl
    c.box(7, 19, 15, 24, cr[0], cr[5])
    c.hline(8, 14, 20, cr[6])
    c.hline(8, 14, 21, wh[6])
    c.hline(8, 14, 22, wh[4])
    c.hline(8, 14, 23, cr[4])
    # Spare basalt stones in a shallow dark dish on lower right
    c.rect(18, 21, 24, 24, wd[1])
    c.hline(18, 24, 24, wd[0])
    c.rect(19, 20, 20, 22, kr[3])
    c.set(19, 20, kr[5])
    c.rect(21, 20, 23, 22, kr[2])
    c.set(22, 20, kr[5])

    # Front bamboo corner posts (x=4..5 and x=26..27)
    for lx in (4, 26):
        c.vline(lx, 12, 28, wd[0])
        c.vline(lx + 1, 12, 27, cd[5])
        if lx == 4:
            c.vline(lx + 2, 16, 27, wd[0])
        else:
            c.vline(lx - 1, 16, 27, wd[0])
        # Bamboo node rings
        c.set(lx + 1, 19, wd[2])
        c.set(lx + 1, 24, wd[2])

    # Upper bamboo cart tabletop deck (x=3..28, y=10..17)
    c.rect(3, 10, 28, 15, cd[5])
    c.hline(3, 28, 9, wd[0])
    c.vline(3, 10, 17, wd[0])
    c.vline(28, 10, 17, wd[0])
    c.hline(4, 27, 15, cd[6])  # bright front table lip
    c.hline(4, 27, 16, cd[3])
    c.hline(3, 28, 17, wd[0])

    # Matte-Black Electric Hot-Stone Warmer Vat on left/center (x=4..21, y=2..14) — Class A!
    # Side handles
    c.rect(2, 6, 3, 8, kr[1])
    c.set(3, 6, kr[4])
    c.rect(22, 6, 22, 8, kr[1])

    # Deep 8px 3/4 Open Top Cavity (y=2..9) — dark mineral water & slate liner
    # cradling plump rounded glossy basalt river stones (no piano-key grid!)
    c.box(4, 2, 21, 9, kr[0], R["stone"][1])
    # Metallic brushed-steel pan rim + folded white towel edge along inner rim
    c.hline(5, 20, 2, st[4])
    c.vline(4, 3, 9, st[3])
    c.vline(21, 3, 9, st[2])
    c.hline(5, 20, 3, wh[4])  # white terry rim liner peeking around edge
    c.rect(5, 4, 20, 8, R["teal"][0])  # dark heated water reservoir depth

    # Plump organic rounded glossy basalt massage stones nested naturally!
    def draw_basalt(bx: int, by: int, bw: int, bh: int) -> None:
        c.rect(bx, by, bx + bw - 1, by + bh - 1, kr[2])
        c.hline(bx + 1, bx + bw - 2, by, kr[3])
        c.hline(bx + 1, bx + bw - 2, by + bh - 1, kr[0])
        if bw >= 4 and bh >= 3:
            c.set(bx, by, R["teal"][0])
            c.set(bx + bw - 1, by, R["teal"][0])
        c.set(bx + 1, by, kr[5])
        c.set(bx + 1, by + 1, kr[6])  # wet oiled basalt specular gleam!

    draw_basalt(5, 3, 5, 3)
    draw_basalt(11, 3, 4, 3)
    draw_basalt(16, 3, 4, 3)
    draw_basalt(6, 6, 5, 3)
    draw_basalt(12, 5, 5, 4)
    draw_basalt(17, 6, 3, 3)

    # Subtle steam wisp + bamboo stone tongs resting on left rim
    c.set(14, 1, wh[6])
    c.set(5, 2, sw[5])
    c.set(6, 3, sw[4])
    c.set(4, 1, sw[5])
    c.set(5, 1, sw[3])

    # Crisp 1px front rim of warmer pan at y=9
    c.hline(5, 20, 9, st[5])

    # Front vertical body of hot-stone warmer (y=10..14)
    c.rect(4, 10, 21, 14, kr[1])
    c.vline(4, 10, 14, kr[0])
    c.vline(21, 10, 14, kr[0])
    c.hline(5, 20, 10, kr[3])
    c.hline(5, 20, 11, st[2])  # stainless accent trim
    # Digital amber temp display & dial
    c.rect(8, 12, 12, 13, kr[0])
    c.set(9, 12, og[4])
    c.set(11, 12, yl[4])
    c.set(6, 12, rd[4])  # power light
    c.rect(16, 12, 17, 13, st[4])  # rotary thermostat knob
    c.set(16, 12, st[6])
    c.hline(4, 21, 14, kr[0])

    # Two Amber Glass Essential Massage Oil Pump Bottles on right of cart (x=23..27)
    # Tall amber bottle
    c.rect(23, 7, 25, 13, og[2])
    c.vline(23, 7, 13, og[4])
    c.vline(25, 7, 13, og[0])
    c.hline(23, 25, 13, wd[0])
    c.rect(23, 9, 24, 11, cr[6])  # spa label
    c.set(24, 6, kr[1])  # neck
    c.hline(23, 24, 5, kr[2])  # pump spout
    # Smaller golden oil bottle in front-right
    c.rect(25, 9, 27, 14, yl[2])
    c.vline(25, 9, 14, yl[4])
    c.vline(27, 9, 14, yl[0])
    c.set(26, 8, kr[1])
    c.set(26, 11, wh[6])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c04-towel-steamer-cab (1x2 = 16x32, Form-Class A)
# Compact cream countertop spa hot-towel warmer cabinet with glass window
# showing neatly rolled white towels
# ---------------------------------------------------------------------------
def draw_towel_steamer_cab() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cr = R["cream"]
    wh = R["white"]
    gl = R["glass"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    og = R["orange"]
    gn = R["green"]
    pv = R["pavement"]

    # Ground shadow & rubber feet
    c.rect(2, 29, 14, 30, pv[1])
    c.rect(2, 28, 3, 29, kr[0])
    c.rect(12, 28, 13, 29, kr[0])

    # Main Cream Hot-Towel Warmer Cabinet (x=1..14, y=4..28) — Strict Class A!
    # 5px deep 3/4 rectangular top plane (y=4..8) + 1px front bevel (y=9) + eave (y=10)
    c.rect(2, 4, 13, 8, cr[5])
    c.hline(2, 13, 3, cr[0])
    c.vline(1, 4, 28, cr[0])
    c.vline(14, 4, 28, cr[0])
    # Warm top-left highlight & subtle top heat-vent slots
    c.rect(2, 4, 11, 6, cr[6])
    c.hline(4, 7, 5, cr[3])
    c.hline(9, 11, 5, cr[3])
    # Crisp 1px front edge highlight (y=9) & 1px door-top eave shadow (y=10)
    c.hline(2, 13, 9, wh[6])
    c.hline(2, 13, 10, cr[2])

    # Front Cream Cabinet Door Frame (x=2..13, y=11..24)
    c.rect(2, 11, 13, 24, cr[4])
    c.vline(2, 11, 24, cr[5])  # left lit bevel
    c.vline(13, 11, 24, cr[3])  # right shaded bevel

    # Large Heated Tinted-Glass Viewing Window (x=2..11, y=12..23)
    c.box(2, 12, 11, 23, gl[1], gl[2])
    # Subtle warm interior UV/steam glow at top of window
    c.hline(3, 10, 13, gl[4])

    # Two Chrome Wire Racks packed with 6 symmetrically spaced rolled white towels!
    # Top row of 3 rolled white towels (x=3..4, 6..7, 9..10; y=14..16)
    for tx in (3, 6, 9):
        c.rect(tx, 14, tx + 1, 16, wh[6])
        c.hline(tx, tx + 1, 16, wh[4])
        c.set(tx, 15, wh[2])  # towel spiral center!
    c.hline(3, 10, 17, st[5])  # upper chrome wire rack

    # Bottom row of 3 rolled white towels (x=3..4, 6..7, 9..10; y=19..21)
    for tx in (3, 6, 9):
        c.rect(tx, 19, tx + 1, 21, wh[6])
        c.hline(tx, tx + 1, 21, wh[4])
        c.set(tx, 20, wh[2])  # towel spiral center!
    c.hline(3, 10, 22, st[5])  # lower chrome wire rack

    # Diagonal glass window reflection pixel glint
    c.set(3, 13, gl[6])
    c.set(4, 13, wh[6])

    # Vertical chrome door handle on right stile (x=12, y=15..20)
    c.vline(12, 15, 20, st[5])
    c.set(12, 15, st[6])
    c.set(12, 20, st[2])

    # Lower Cream Control Panel & Drip Tray (y=25..28)
    c.hline(2, 13, 24, cr[1])  # door bottom seam
    c.rect(2, 25, 13, 27, cr[3])
    c.hline(2, 13, 25, cr[4])
    # Illuminated red/amber power rocker switch + green ready LED + temp badge
    c.rect(3, 26, 4, 27, rd[4])
    c.set(3, 26, og[4])
    c.set(6, 26, gn[4])
    c.rect(9, 26, 12, 26, kr[1])
    c.set(10, 26, og[5])
    c.hline(1, 14, 28, cr[0])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c04-foot-spa-chair (2x3 = 32x48, Form-Class A)
# Plush cream leather pedicure throne chair with glowing recessed turquoise
# foot-soak basin in front
# ---------------------------------------------------------------------------
def draw_foot_spa_chair() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    wh = R["white"]
    cd = R["cedar"]
    wd = R["wood"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]
    yl = R["yellow"]
    pk = R["pink"]
    pv = R["pavement"]

    # Ground contact shadow
    c.rect(4, 44, 28, 46, pv[1])
    c.hline(6, 26, 47, pv[1])

    # --- UPPER PLUSH CREAM LEATHER PEDICURE THRONE (y=2..28) ---
    # 5px Deep 3/4 Backrest Top Crest (x=7..24, y=2..6) — Class A!
    c.rect(7, 3, 24, 6, cr[5])
    c.hline(8, 23, 2, cr[0])
    c.set(7, 3, cr[0])
    c.set(24, 3, cr[0])
    c.vline(6, 4, 15, cr[0])
    c.vline(25, 4, 15, cr[0])
    c.hline(8, 22, 3, cr[6])
    c.hline(7, 24, 6, wh[6])  # front top crest highlight

    # Plush neck/headrest bolster pillow centered on upper backrest (x=10..21, y=4..9)
    c.box(10, 4, 21, 9, cr[2], wh[5])
    c.rect(11, 5, 20, 7, wh[6])
    c.hline(11, 20, 8, cr[5])

    # Tufted Vertical Backrest Cushion (x=7..24, y=7..18)
    c.rect(7, 7, 24, 18, cr[4])
    #Re-stamp headrest on top of backrest
    c.box(10, 4, 21, 9, cr[2], wh[5])
    c.rect(11, 5, 20, 7, wh[6])
    c.hline(11, 20, 8, cr[5])
    # Left warm light, right shade on leather backrest
    c.rect(7, 7, 10, 17, cr[5])
    c.vline(7, 7, 17, cr[6])
    c.vline(24, 7, 17, cr[3])
    # Quilted vertical stitch channels & diamond button tufts
    for tx in (11, 15, 16, 20):
        if tx in (11, 20):
            c.vline(tx, 10, 17, cr[3])
    for bx in (12, 19):
        for by in (12, 15):
            c.set(bx, by, cr[1])
            c.set(bx, by - 1, cr[5])
    c.vline(15, 10, 17, cr[3])
    c.set(15, 12, cr[1])
    c.set(16, 15, cr[1])

    # Deep Cushioned Throne Seat (x=8..23, y=18..26) — 5px 3/4 seat plane + 3px bolster
    c.rect(8, 18, 23, 22, cr[5])
    c.hline(8, 23, 18, cr[2])  # backrest-to-seat crease
    c.rect(9, 19, 21, 21, cr[6])
    c.hline(8, 23, 22, wh[6])  # bright front seat knee roll highlight
    c.hline(8, 23, 23, cr[4])
    c.hline(8, 23, 24, cr[3])
    c.hline(8, 23, 25, cr[1])

    # Side Armrests with 5px 3/4 Warm Cedar Manicure Trays (x=3..8 and x=23..28, y=14..26)
    # Left armrest
    c.box(3, 14, 8, 18, wd[0], cd[5])
    c.rect(4, 15, 7, 16, cd[6])
    c.hline(4, 7, 17, cd[4])
    # Tiny pink manicure finger-soak bowl on left tray
    c.rect(5, 15, 6, 16, pk[4])
    c.set(5, 15, pk[5])
    # Left upholstered armrest side body
    c.rect(3, 19, 7, 26, cr[4])
    c.vline(3, 19, 26, cr[0])
    c.vline(8, 19, 25, cr[1])
    c.vline(4, 19, 25, cr[5])
    c.hline(3, 7, 26, cr[0])

    # Right armrest
    c.box(23, 14, 28, 18, wd[0], cd[4])
    c.rect(24, 15, 27, 16, cd[5])
    # Remote control handset on right tray
    c.rect(25, 15, 26, 17, st[2])
    c.set(25, 15, tl[4])
    # Right upholstered armrest side body
    c.rect(24, 19, 28, 26, cr[3])
    c.vline(28, 19, 26, cr[0])
    c.vline(23, 19, 25, cr[1])
    c.hline(24, 28, 26, cr[0])

    # Dark walnut massage-throne riser base under seat (x=6..25, y=26..29)
    c.rect(6, 26, 25, 29, wd[2])
    c.hline(6, 25, 26, wd[0])
    c.hline(7, 24, 27, wd[3])
    c.vline(6, 26, 29, wd[0])
    c.vline(25, 26, 29, wd[0])

    # --- LOWER PORCELAIN SPA PLATFORM & GLOWING TURQUOISE FOOT BASIN (y=29..45) ---
    # Outer sculpted white fiberglass/porcelain platform deck (x=4..27, y=29..44)
    c.rect(4, 30, 27, 43, wh[5])
    c.hline(5, 26, 29, wh[1])
    c.vline(4, 30, 43, wh[0])
    c.vline(27, 30, 43, wh[0])
    c.vline(5, 30, 41, wh[6])  # left rim sheen

    # Adjustable padded cream footrest cushion between seat & basin (x=11..20, y=28..31)
    c.vline(13, 30, 31, st[3])
    c.vline(18, 30, 31, st[3])
    c.box(11, 28, 20, 30, cr[1], cr[5])
    c.hline(12, 19, 29, cr[6])

    # Recessed Glowing Turquoise Foot-Soak Basin (x=7..24, y=32..41 — 10px deep 3/4!)
    c.box(7, 32, 24, 41, wh[1], tl[3])
    # Inner sloped porcelain back wall of basin (y=33..34)
    c.hline(8, 23, 33, wh[3])
    c.hline(8, 23, 34, tl[2])
    # Chrome whirlpool faucet & mixer tap centered at back of basin
    c.rect(15, 31, 16, 33, st[5])
    c.set(15, 31, st[6])
    c.set(13, 32, st[4])
    c.set(18, 32, st[4])

    # Luminous turquoise whirlpool water + underwater LED glow + white foam bubbles!
    c.rect(8, 35, 23, 40, tl[4])
    c.rect(10, 36, 21, 39, tl[5])
    c.rect(12, 37, 19, 38, gl[6])  # glowing underwater cyan center
    # Whirlpool jets & effervescent white bubbles
    for bx, by in ((9, 36), (11, 38), (14, 36), (17, 39), (20, 36), (22, 38)):
        c.set(bx, by, wh[6])
    # Submerged dark grey foot-massage roller nodules hint
    c.hline(11, 14, 39, tl[2])
    c.hline(17, 20, 39, tl[2])

    # Thick porcelain front rim (y=41) & sculpted rounded front apron skirt (y=42..44)
    c.hline(5, 26, 41, wh[6])
    c.hline(5, 26, 42, wh[4])
    c.hline(5, 26, 43, wh[3])
    c.set(4, 43, CLEAR)
    c.set(27, 43, CLEAR)
    c.set(5, 43, wh[0])
    c.set(26, 43, wh[0])
    # Gold/chrome luxury spa badge & LED strip on front apron
    c.hline(12, 19, 42, yl[4])
    c.set(15, 43, gl[5])
    c.set(16, 43, gl[5])
    c.hline(6, 25, 44, wh[0])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c04-foot-bath-wood (1x1 = 16x16, Form-Class A)
# Deep banded wooden foot-soak tub steaming with warm herbal water and
# floating flower petals
# ---------------------------------------------------------------------------
def draw_foot_bath_wood() -> Canvas:
    c = Canvas(1, 1)  # 16x16
    cd = R["cedar"]
    wd = R["wood"]
    tl = R["teal"]
    md = R["midori"]
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground contact shadow
    c.hline(3, 13, 14, pv[1])
    c.hline(4, 13, 15, pv[1])

    # Curved wooden stave tub body (x=2..13, y=5..14) — Strict barrel ellipse rule!
    for y in range(6, 14):
        c.set(2, y, wd[0])
        c.set(3, y, cd[5])
        c.set(4, y, cd[6] if y < 11 else cd[5])
        c.set(5, y, cd[4])
        c.set(6, y, cd[4])
        c.set(7, y, wd[2])  # vertical stave seam
        c.set(8, y, cd[3])
        c.set(9, y, cd[3])
        c.set(10, y, wd[1])  # vertical stave seam
        c.set(11, y, cd[2])
        c.set(12, y, cd[1])
        c.set(13, y, wd[0])

    # Curved bottom rim of cylindrical tub (y=13..14)
    c.set(2, 13, CLEAR)
    c.set(13, 13, CLEAR)
    c.set(3, 13, wd[0])
    c.set(12, 13, wd[0])
    c.hline(4, 11, 14, wd[0])

    # Two curved dark-iron/copper tension hoops following 3/4 cylinder curvature!
    # Upper hoop (y=9 at sides, y=10 across center)
    c.set(3, 9, kr[2])
    c.set(12, 9, kr[0])
    c.hline(4, 11, 10, kr[1])
    c.set(5, 10, st[4])  # metallic glint
    # Lower hoop (y=11 at sides, y=12 across center)
    c.set(3, 11, kr[2])
    c.set(12, 11, kr[0])
    c.hline(4, 11, 12, kr[1])
    c.set(5, 12, st[3])

    # 7px-tall Elliptical 3/4 Top Rim & Herbal Bathwater Opening (x=2..13, y=2..8)!
    # Outer dark outline of ellipse
    c.hline(5, 10, 2, wd[0])
    c.set(3, 3, wd[0])
    c.set(4, 3, wd[0])
    c.set(11, 3, wd[0])
    c.set(12, 3, wd[0])
    c.vline(2, 4, 6, wd[0])
    c.vline(13, 4, 6, wd[0])
    c.set(3, 7, wd[0])
    c.set(4, 7, wd[0])
    c.set(11, 7, wd[0])
    c.set(12, 7, wd[0])
    c.hline(5, 10, 8, wd[0])

    # Thick hinoki wooden rim ring
    c.hline(5, 10, 3, cd[5])
    c.set(3, 4, cd[6])
    c.set(12, 4, cd[3])
    c.set(3, 5, cd[6])
    c.set(12, 5, cd[3])
    c.set(3, 6, cd[5])
    c.set(12, 6, cd[3])
    c.hline(5, 10, 7, cd[6])  # bright front lip of tub rim
    c.set(4, 7, cd[5])
    c.set(11, 7, cd[4])

    # Steaming warm herbal water inside ellipse (x=4..11, y=4..6)
    c.rect(4, 4, 11, 6, md[4])
    c.hline(4, 11, 4, cd[2])  # inner back stave shadow above water
    c.hline(5, 10, 5, tl[4])
    c.hline(5, 9, 6, tl[5])
    # Floating rose & herbal flower petals!
    c.set(6, 5, pk[5])
    c.set(7, 5, pk[4])
    c.set(9, 6, rd[4])
    c.set(5, 6, yl[4])

    # Delicate rising white steam pixels at y=0..2
    c.set(6, 1, wh[6])
    c.set(5, 0, cw[5])
    c.set(10, 1, cw[5])
    c.set(9, 2, wh[6])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c04-aroma-oil-display (2x2 = 32x32, Form-Class A)
# Tiered walnut spa wall/counter display stocked with amber glass essential
# oil bottles and ceramic diffuser
# ---------------------------------------------------------------------------
def draw_aroma_oil_display() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    dw = R["darkwood"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    br = R["brick"]
    nv = R["navy"]
    gn = R["green"]
    tl = R["teal"]
    yl = R["yellow"]
    sw = R["straw"]
    kr = R["kuro"]
    fl = R["foliage"]
    pv = R["pavement"]

    # Ground shadow
    c.rect(3, 29, 30, 30, pv[1])

    # Main Rich Walnut Apothecary Display Cabinet (x=2..29, y=3..29) — Class A!
    # Strictly vertical left & right side walls
    c.vline(2, 4, 29, dw[0])
    c.vline(29, 4, 29, dw[0])

    # 6px Deep 3/4 Rectangular Walnut Top Plane (y=3..8) — view34-pairs bookshelf rule!
    c.hline(3, 28, 3, dw[0])
    c.rect(3, 4, 28, 7, wd[4])
    c.hline(3, 28, 4, wd[5])
    c.hline(4, 26, 6, wd[5])  # wood grain streak
    # Crisp 1px bright front bevel (y=8) + 1px cabinet eave shadow (y=9)
    c.hline(3, 28, 8, wd[6])
    c.hline(3, 28, 9, dw[0])

    # --- TOP SURFACE PROPS (Ceramic Aroma Diffuser + Reed Diffuser Tester Tray) ---
    # Sculpted matte-white ultrasonic aroma diffuser on right (x=20..25, y=2..7)
    c.box(20, 3, 25, 7, cw[1], wh[5])
    c.set(20, 3, CLEAR)
    c.set(25, 3, CLEAR)
    c.rect(21, 2, 24, 3, wh[6])
    c.vline(21, 3, 6, wh[6])
    c.hline(21, 24, 5, yl[4])  # glowing warm amber LED ring around diffuser!
    # Tiny aroma mist wisp rising from diffuser spout (y=0..1)
    c.set(22, 1, wh[6])
    c.set(23, 0, cw[5])

    # Left wooden tester tray with reed diffuser sticks & botanical leaf (x=6..15, y=4..7)
    c.rect(6, 6, 15, 7, dw[2])
    # Reed diffuser glass pot + reeds
    c.rect(8, 4, 10, 6, og[3])
    c.set(8, 4, yl[4])
    c.set(7, 2, sw[5])
    c.set(8, 3, sw[4])
    c.set(10, 2, sw[5])
    c.set(9, 3, sw[4])
    # Green botanical sprig next to tray
    c.set(12, 5, fl[4])
    c.set(13, 5, fl[5])
    c.set(14, 6, fl[3])

    # Walnut left & right cabinet stiles (x=3..4 and x=27..28, y=9..28)
    c.rect(3, 10, 4, 28, wd[3])
    c.vline(3, 10, 28, wd[4])
    c.rect(27, 10, 28, 28, wd[2])

    # --- TIER 1: Backlit Essential-Oil Dropper Bottle Alcove (x=5..26, y=10..15) ---
    c.rect(5, 10, 26, 15, cr[4])
    c.hline(5, 26, 10, cr[6])  # warm under-shelf LED strip light!
    c.vline(5, 10, 15, cr[2])  # inner side shadow

    # 6 Essential Oil Dropper Bottles (amber, cobalt, emerald apothecary bottles)
    tier1_bottles = [
        (6, og[3], og[4], br[1]),
        (9, og[2], yl[4], br[0]),
        (13, nv[2], nv[4], nv[0]),
        (16, nv[3], nv[5], nv[1]),
        (20, gn[2], gn[4], gn[0]),
        (23, og[3], og[4], br[1]),
    ]
    for bx, body_c, hi_c, sh_c in tier1_bottles:
        c.rect(bx, 12, bx + 2, 15, body_c)
        c.vline(bx, 12, 15, hi_c)
        c.vline(bx + 2, 12, 15, sh_c)
        c.rect(bx, 13, bx + 1, 14, wh[6])  # crisp apothecary label
        c.set(bx + 1, 11, kr[1])  # black dropper pipette bulb
        c.set(bx + 1, 12, yl[4])  # gold collar

    # Middle walnut shelf bar (y=16)
    c.hline(4, 27, 16, wd[5])
    c.hline(5, 26, 17, dw[1])

    # --- TIER 2: Carrier Oils, Hydrosols & Cream Balm Jars (x=5..26, y=18..22) ---
    c.rect(5, 18, 26, 22, cr[4])
    c.hline(5, 26, 18, cr[6])  # warm LED strip
    c.vline(5, 18, 22, cr[2])

    # Left: 3 wider amber carrier oil bottles
    for bx in (6, 10, 14):
        c.rect(bx, 19, bx + 2, 22, og[2])
        c.vline(bx, 19, 22, og[4])
        c.vline(bx + 2, 19, 22, br[0])
        c.set(bx + 1, 18, kr[1])
        c.hline(bx, bx + 1, 20, cr[6])
    # Right: 2 ceramic aroma balm jars (cream & jade-teal)
    c.rect(18, 20, 21, 22, wh[6])
    c.hline(18, 21, 19, wd[4])  # wooden jar lid
    c.hline(18, 21, 22, cw[2])
    c.rect(23, 20, 25, 22, tl[4])
    c.hline(23, 25, 19, yl[4])  # brass jar lid

    # Lower counter ledge (y=23)
    c.hline(3, 28, 23, wd[5])

    # --- LOWER WALNUT STORAGE DRAWERS (y=24..29) ---
    c.rect(4, 24, 27, 28, wd[2])
    # Left drawer panel (x=5..15) & Right drawer panel (x=16..26)
    c.box(5, 24, 15, 27, dw[1], wd[3])
    c.hline(9, 11, 25, yl[4])  # brass drawer pull
    c.box(16, 24, 26, 27, dw[1], wd[3])
    c.hline(20, 22, 25, yl[4])  # brass drawer pull

    # Plinth base
    c.hline(3, 28, 28, dw[2])
    c.hline(2, 29, 29, dw[0])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c04-skin-analyzer-cart (1x2 = 16x32, Form-Class B!)
# Sleek white rolling aesthetician cart with compact screen monitor and
# handheld LED skin-therapy wands
# ---------------------------------------------------------------------------
def draw_skin_analyzer_cart() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Ground shadow & 4 medical twin-wheel casters (y=28..30)
    c.rect(3, 29, 13, 30, pv[1])
    c.rect(3, 28, 4, 30, kr[1])
    c.set(3, 28, st[4])
    c.rect(11, 28, 12, 30, kr[1])
    c.set(11, 28, st[4])

    # --- UPPER SLIM FLAT LCD SKIN-ANALYZER MONITOR (x=3..12, y=2..10) — CLASS B! ---
    # Strict Class B rule: slim 1-2px top bezel ONLY (NO 5px thick CRT top!)
    c.hline(3, 12, 2, cw[0])  # 1px outer top edge
    c.hline(3, 12, 3, wh[6])  # 1px slim white upper bezel
    c.vline(3, 3, 10, cw[0])
    c.vline(12, 3, 10, cw[0])
    c.hline(4, 11, 10, cw[4])  # bottom bezel with tiny green status dot
    c.set(10, 10, tl[5])

    # Crisp dark clinical screen (x=4..11, y=4..9) showing skin-hydration scan UI!
    c.rect(4, 4, 11, 9, gl[0])
    # Glowing cyan facial scan contour on left of screen
    c.rect(5, 5, 7, 8, gl[3])
    c.set(5, 5, gl[6])
    c.set(6, 5, gl[6])
    c.set(6, 7, pk[4])  # UV moisture zone highlight
    c.set(5, 8, tl[4])
    # Analytics bar chart on right of screen
    c.vline(9, 6, 8, tl[5])
    c.vline(10, 5, 8, gl[6])
    c.set(10, 5, yl[4])

    # Slim aluminum monitor tilt stand neck (x=7..8, y=11..12)
    c.vline(7, 11, 12, st[5])
    c.vline(8, 11, 12, st[2])

    # --- LOWER ROLLING CART CONSOLE (x=3..12, y=12..27) — 5px Deep 3/4 Deck! ---
    # 5px 3/4 horizontal top console deck (y=12..16)
    c.rect(3, 12, 12, 16, wh[6])
    c.hline(3, 12, 12, cw[2])
    c.vline(3, 12, 27, cw[0])
    c.vline(12, 12, 27, cw[0])
    # Re-stamp monitor stand base cleanly on deck
    c.set(7, 12, st[5])
    c.set(8, 12, st[3])
    c.hline(6, 9, 13, cw[4])
    # Touch membrane buttons on 3/4 console deck (y=14..15)
    c.set(5, 14, tl[4])
    c.set(7, 14, bl[4])
    c.set(9, 14, pk[4])
    c.hline(4, 11, 16, wh[6])  # crisp 1px front bevel of cart top

    # Front Ultrasonic/RF Device Module Face (y=17..21)
    c.rect(4, 17, 11, 21, cw[4])
    c.hline(4, 11, 17, cw[2])
    # Glowing cyan horizontal clinical accent strip
    c.hline(5, 10, 18, gl[5])
    c.set(6, 18, wh[6])
    # Intensity dial & wand cord sockets
    c.rect(7, 19, 8, 20, st[4])
    c.set(7, 19, st[6])
    c.set(5, 20, kr[1])
    c.set(10, 20, kr[1])
    c.hline(4, 11, 21, cw[1])

    # Lower Open Utility Tray Shelf (y=22..26) & Base Plate (y=27)
    c.rect(4, 22, 11, 26, cw[2])
    # Conductive ultrasound gel pump bottle & cotton jar on lower shelf
    c.rect(5, 23, 6, 26, gl[5])
    c.set(5, 23, wh[6])
    c.rect(8, 24, 10, 26, wh[6])
    c.hline(8, 10, 24, cw[4])
    # Bottom cart base shelf
    c.hline(3, 12, 27, cw[4])
    c.hline(3, 12, 28, cw[0])

    # --- SIDE HANDHELD LED SKIN-THERAPY WANDS IN HOLSTERS (x=1..2 and x=13..14) ---
    # Left wand: Cryo / Blue-LED ultrasonic skin scrubber wand
    c.rect(1, 16, 2, 19, wh[5])  # holster + wand handle
    c.vline(1, 14, 19, cw[1])
    c.set(2, 15, wh[6])
    c.rect(1, 14, 2, 14, bl[4])  # glowing blue LED therapy head!
    c.set(2, 13, gl[6])
    # Coiled cord looping below left wand
    c.set(1, 20, cw[2])
    c.set(2, 21, cw[1])
    c.set(2, 22, cw[2])

    # Right wand: Red-LED RF collagen therapy wand
    c.rect(13, 16, 14, 19, wh[5])
    c.vline(14, 14, 19, cw[1])
    c.set(13, 15, wh[6])
    c.rect(13, 14, 14, 14, pk[4])  # glowing red/pink LED therapy head!
    c.set(13, 13, rd[5])
    # Coiled cord looping below right wand
    c.set(14, 20, cw[2])
    c.set(13, 21, cw[1])
    c.set(13, 22, cw[2])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c04-spa-water-disp (1x2 = 16x32, Form-Class C)
# Clear glass beverage dispenser jar filled with sliced lemon & cucumber
# infused water on oak stand with cups
# ---------------------------------------------------------------------------
def draw_spa_water_disp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    cd = R["cedar"]
    wd = R["wood"]
    gl = R["glass"]
    tl = R["teal"]
    yl = R["yellow"]
    gn = R["green"]
    fl = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground shadow
    c.rect(3, 29, 13, 30, pv[1])

    # --- WARM OAK WOODEN STAND & STACKED CUPS (x=2..13, y=18..29) — Class C ---
    # Back legs (depth offset: y=22..27, darker)
    c.vline(4, 22, 27, wd[1])
    c.vline(11, 22, 27, wd[1])

    # Lower oak crossbar shelf (x=4..11, y=25..27)
    c.rect(4, 25, 11, 26, cd[3])
    c.hline(4, 11, 27, wd[0])

    # Stacked crisp white paper/ceramic tasting cups on lower shelf!
    # Left cup stack
    c.rect(5, 22, 7, 25, wh[6])
    c.hline(5, 7, 23, cw[3])
    c.hline(5, 7, 25, cw[2])
    # Right cup stack
    c.rect(9, 23, 10, 25, wh[5])
    c.hline(9, 10, 24, cw[3])

    # Stand 4px 3/4 top platform (x=2..13, y=18..21)
    c.rect(2, 18, 13, 20, cd[5])
    c.hline(2, 13, 18, wd[1])
    c.hline(3, 12, 20, cd[6])  # bright front lip
    c.hline(2, 13, 21, wd[0])

    # Front oak stand legs (x=2..3 and x=12..13, y=19..29)
    c.vline(2, 18, 29, wd[0])
    c.vline(3, 21, 29, cd[4])
    c.set(3, 29, wd[0])
    c.vline(12, 21, 29, cd[3])
    c.set(12, 29, wd[0])
    c.vline(13, 18, 29, wd[0])

    # --- CLEAR GLASS LEMON-CUCUMBER INFUSED WATER JAR (x=3..12, y=1..19) ---
    # Warm oak circular jar lid: 4px 3/4 elliptical wooden cap (x=4..11, y=2..5)
    c.rect(7, 1, 8, 2, cd[5])  # wooden lid knob
    c.set(7, 1, cd[6])
    c.hline(5, 10, 2, wd[0])
    c.rect(4, 3, 11, 4, cd[5])
    c.hline(5, 10, 3, cd[6])
    c.vline(3, 3, 4, wd[0])
    c.vline(12, 3, 4, wd[0])
    c.hline(4, 11, 5, wd[0])

    # Crystal-clear cylindrical glass jar body (x=3..12, y=5..18)
    c.hline(4, 11, 5, gl[2])
    c.rect(4, 6, 11, 18, gl[5])
    c.vline(3, 6, 17, gl[1])
    c.vline(12, 6, 17, gl[1])
    c.set(4, 18, gl[1])
    c.set(11, 18, gl[1])
    c.hline(5, 10, 19, gl[0])

    # Upper air gap & elliptical water meniscus at y=6..7
    c.hline(4, 11, 6, gl[6])
    c.hline(4, 11, 7, wh[6])

    # Refreshing aqua detox water fill (y=8..18)
    c.rect(4, 8, 11, 17, gl[5])
    c.rect(9, 8, 11, 17, tl[5])  # cool aqua refraction on right
    c.hline(5, 10, 18, tl[4])

    # Floating yellow lemon slices inside water!
    # Lemon wheel 1 (x=5..7, y=9..11)
    c.rect(5, 9, 7, 11, yl[4])
    c.set(5, 9, yl[5])
    c.set(6, 10, wh[6])  # citrus pith center
    # Lemon wheel 2 (x=8..10, y=13..15)
    c.rect(8, 13, 10, 15, yl[4])
    c.set(9, 13, yl[5])
    c.set(9, 14, wh[6])

    # Crisp green cucumber rounds & mint leaves floating inside!
    # Cucumber slice 1 (x=8..10, y=8..10)
    c.rect(8, 8, 10, 10, gn[3])
    c.set(9, 9, gn[5])  # pale green cucumber core
    c.set(10, 8, fl[3])  # dark green rind
    # Cucumber slice 2 & mint leaf (x=5..7, y=14..16)
    c.rect(5, 14, 7, 16, gn[4])
    c.set(5, 15, fl[2])
    c.set(6, 15, wh[6])
    # Fresh mint leaf near top
    c.set(6, 8, fl[4])
    c.set(7, 8, fl[5])

    # Crisp vertical glass highlight strip on left (x=4, y=7..17)
    c.vline(4, 7, 17, wh[6])

    # Gleaming chrome/stainless dispenser spigot tap at front bottom (x=7..8, y=15..19)
    c.rect(7, 16, 8, 18, R["kuro"][1])  # dark gasket collar for crisp contrast
    c.rect(7, 16, 8, 17, st[5])
    c.set(7, 15, st[6])  # tap lever handle
    c.set(8, 15, st[3])
    c.set(7, 18, st[4])  # spout tip
    c.set(7, 19, gl[6])  # tiny sparkling water droplet!

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c04-spa-reception-bell (2x2 = 32x32, Form-Class A)
# Serene travertine-stone spa reception counter with orchid pot, gong bell,
# and chilled welcome tea
# ---------------------------------------------------------------------------
def draw_spa_reception_bell() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sn = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    pk = R["pink"]
    fl = R["foliage"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    kr = R["kuro"]
    pv = R["pavement"]

    # Ground contact shadow
    c.rect(2, 29, 30, 30, pv[1])

    # --- SERENE TRAVERTINE-STONE SPA RECEPTION COUNTER (x=1..30, y=8..29) — Class A! ---
    # Strictly vertical left/right outer contour
    c.vline(1, 9, 28, sn[0])
    c.vline(30, 9, 28, sn[0])

    # 7px Deep 3/4 Travertine Stone Countertop (y=8..14) + 1px front bevel (y=15) + eave (y=16)
    c.hline(2, 29, 8, sn[1])
    c.rect(2, 9, 29, 14, cr[5])
    # Natural porous travertine horizontal limestone veining
    c.hline(2, 29, 9, cr[6])
    c.hline(4, 13, 11, sn[5])
    c.hline(18, 27, 10, sn[6])
    c.hline(7, 22, 13, cr[4])
    c.hline(2, 29, 14, cr[6])
    # Crisp 1px bullnose front edge highlight (y=15) & 1px overhang shadow (y=16)
    c.hline(2, 29, 15, wh[6])
    c.hline(2, 29, 16, sn[1])

    # Front Architectural Facade (x=2..29, y=17..28)
    # Monolithic travertine stone side piers (x=2..6 and x=25..29)
    c.rect(2, 17, 6, 27, sn[5])
    c.vline(2, 17, 27, sn[6])
    c.hline(2, 6, 22, sn[3])  # stone ashlar joint
    c.vline(6, 17, 27, sn[2])

    c.rect(25, 17, 29, 27, sn[4])
    c.vline(25, 17, 27, sn[2])
    c.hline(25, 29, 22, sn[2])

    # Recessed Warm Backlit Vertical Wood-Slat Feature Panel (x=7..24, y=17..27)
    c.rect(7, 17, 24, 27, wd[1])
    # Hidden warm golden LED cove lighting across top of slat bay (y=17..18)
    c.hline(7, 24, 17, yl[5])
    c.hline(7, 24, 18, cr[5])
    # Vertical cedar architectural louvers (every 2px)
    for sx in range(8, 24, 2):
        c.vline(sx, 18, 26, cd[4])
        c.set(sx, 18, cd[6])
        c.set(sx, 19, cd[5])

    # Recessed travertine stone plinth base (y=27..29)
    c.hline(2, 29, 27, sn[3])
    c.hline(2, 29, 28, sn[2])
    c.hline(1, 30, 29, sn[0])

    # --- COUNTERTOP PROP 1: Cascading White & Pink Orchid Pot (x=3..10, y=1..12) ---
    # Ribbed white ceramic planter pot (x=4..8, y=8..12)
    c.box(4, 8, 8, 12, sn[2], wh[5])
    c.vline(5, 9, 11, wh[6])
    c.hline(5, 7, 8, dw[2])  # dark potting bark
    # Broad deep-green orchid basal leaves
    c.hline(3, 5, 7, fl[3])
    c.hline(7, 9, 7, fl[2])
    c.set(3, 8, fl[4])
    # Graceful arching flower stem rising to y=1 and cascading right (x=5..10)
    c.vline(5, 3, 6, fl[2])
    c.set(6, 2, fl[2])
    c.set(7, 2, fl[2])
    # 3 Phalaenopsis moth-orchid blooms (white petals + blush-pink lip!)
    for ox, oy in ((5, 2), (8, 2), (10, 4)):
        c.rect(ox, oy, ox + 1, oy + 1, wh[6])
        c.set(ox - 1, oy, wh[5])
        c.set(ox, oy + 1, pk[4])
        c.set(ox + 1, oy, pk[5])

    # --- COUNTERTOP PROP 2: Zen Brass Table Gong Bell (x=11..18, y=4..12) ---
    # Dark walnut miniature torii/A-frame gong stand with clear gap around circular gong!
    c.hline(11, 18, 4, dw[1])  # curved/stepped top lintel beam
    c.hline(12, 17, 5, wd[3])
    c.vline(12, 5, 12, dw[1])  # left post
    c.vline(17, 5, 12, dw[1])  # right post
    c.hline(11, 13, 12, dw[0])  # left foot
    c.hline(16, 18, 12, dw[0])  # right foot
    # Suspension cords
    c.set(14, 6, dw[2])
    c.set(15, 6, dw[2])
    # Suspended gleaming circular 4x4 brass gong disc (x=13..16, y=7..10, clipped corners!)
    c.hline(14, 15, 7, yl[5])
    c.hline(13, 16, 8, yl[4])
    c.hline(13, 16, 9, yl[4])
    c.hline(14, 15, 10, yl[2])
    c.set(13, 8, yl[5])
    c.set(14, 8, og[3])  # hammered brass bullseye center
    c.set(15, 9, og[2])
    # Tiny striker mallet hanging on right post
    c.set(18, 8, wd[4])
    c.set(18, 9, cr[6])

    # --- COUNTERTOP PROP 3: Chilled Welcome Tea & Towel Slate Tray (x=20..28, y=7..12) ---
    # Matte-black slate serving tray (x=20..28, y=10..12)
    c.rect(20, 10, 28, 12, kr[2])
    c.hline(20, 28, 12, kr[0])
    # Glass tea pitcher with golden-green herbal tea (x=21..23, y=7..11)
    c.rect(21, 7, 23, 11, gl[5])
    c.vline(21, 7, 11, wh[6])
    c.rect(22, 9, 23, 11, tl[4])
    c.set(22, 9, yl[4])
    c.set(20, 8, gl[3])  # pitcher handle
    # Two miniature white porcelain teacups (x=24..25 and x=26..27)
    c.rect(24, 9, 25, 11, wh[6])
    c.set(25, 9, tl[4])
    c.rect(26, 10, 27, 11, wh[5])
    c.set(27, 10, tl[4])

    return c


# ---------------------------------------------------------------------------
# Preview 4x QA Sheet Renderer
# ---------------------------------------------------------------------------
def render_preview_4x(items_meta: list[dict], pieces_dir: Path, out_path: Path) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 228
    cell_h = 268
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + 36 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 12),
        "Modern Objects 2,000 | c04_b06 (Spa, Massage & Aesthetic 10) | 4x Nearest QA",
        fill=(242, 232, 196, 255),
        font=font,
    )

    for idx, item in enumerate(items_meta):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = pad + 36 + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(42, 40, 56, 255),
            outline=(84, 76, 104, 255),
            width=1,
        )

        spr_path = pieces_dir / f"{item['id']}.png"
        spr = Image.open(spr_path).convert("RGBA")
        up = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)

        # Subtle checkerboard behind sprite bounds
        cx = x0 + (cell_w - up.width) // 2
        cy = y0 + 14 + (196 - up.height) // 2
        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (56, 54, 72, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (48, 46, 62, 255)
                draw.rectangle(
                    [cx + tx, cy + ty, min(cx + tx + 15, cx + up.width - 1), min(cy + ty + 15, cy + up.height - 1)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (cx, cy))

        short_id = item["id"].replace("mo2k-c04-", "")
        label1 = f"{short_id}"
        label2 = f"{item['w']}x{item['h']} ({spr.width}x{spr.height}) [Class {item['formClass']}]"
        draw.text((x0 + 12, y0 + cell_h - 42), label1, fill=(252, 250, 244, 255), font=font)
        draw.text((x0 + 12, y0 + cell_h - 26), label2, fill=(168, 196, 154, 255), font=font)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, "PNG")


GENERATORS = {
    "mo2k-c04-massage-bed-spa": draw_massage_bed_spa,
    "mo2k-c04-facial-steamer": draw_facial_steamer,
    "mo2k-c04-hot-stone-warmer": draw_hot_stone_warmer,
    "mo2k-c04-towel-steamer-cab": draw_towel_steamer_cab,
    "mo2k-c04-foot-spa-chair": draw_foot_spa_chair,
    "mo2k-c04-foot-bath-wood": draw_foot_bath_wood,
    "mo2k-c04-aroma-oil-display": draw_aroma_oil_display,
    "mo2k-c04-skin-analyzer-cart": draw_skin_analyzer_cart,
    "mo2k-c04-spa-water-disp": draw_spa_water_disp,
    "mo2k-c04-spa-reception-bell": draw_spa_reception_bell,
}


def main() -> None:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        cat = json.load(f)
    items = cat["batches"]["c04_b06"]["items"]
    assert len(items) == 10, f"Expected 10 items, got {len(items)}"

    for item in items:
        item_id = item["id"]
        fn = GENERATORS[item_id]
        canvas = fn()
        assert canvas.w == item["w"] * 16 and canvas.h == item["h"] * 16, (
            f"Size mismatch for {item_id}: got {canvas.w}x{canvas.h}, "
            f"expected {item['w']*16}x{item['h']*16}"
        )
        out_file = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_file)
        print(f"Wrote {out_file.relative_to(REPO_ROOT)} ({canvas.w}x{canvas.h})")

    render_preview_4x(items, PIECES_DIR, PREVIEW_PATH)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
