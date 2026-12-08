#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Batch j04_b06
(마츠리 먹을거리·시원한 얼음통·야타이 소품 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Form-Class Physical-Depth 3/4 top-down orthographic (Classes A, B, C; zero baked-in people).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-ice-tub-ramune", 2, 2, "C"),
    ("jp-j04-kakigori-sign-fl", 1, 2, "C"),
    ("jp-j04-gas-tank-yatai", 2, 2, "C"),
    ("jp-j04-folding-table-fd", 3, 2, "A"),
    ("jp-j04-beer-keg-tap", 2, 2, "A"),
    ("jp-j04-shaved-ice-cart", 2, 2, "A"),
    ("jp-j04-candy-apple-rack", 2, 2, "A"),
    ("jp-j04-taiko-cart-small", 2, 2, "C"),
    ("jp-j04-festival-menu-bd", 2, 2, "B"),
    ("jp-j04-water-tank-poly", 2, 1, "C"),
]


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = CLEAR
            else:
                assert c[:3] in ALLOWED_RGB, f"Illegal color {c}"
                self.px[x, y] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j04-ice-tub-ramune (32x32, 2x2, Class C)
# Rustic cedar-stave festival ice tub filled with sparkling crushed ice
# cooling sky-blue glass ramune bottles and amber beer bottles
# ---------------------------------------------------------------------------
def gen_ice_tub_ramune() -> None:
    cv = Canvas(32, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    tl = P["teal"]
    cha = P["cha"]
    org = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    rd = P["red"]
    kr = P["kuro"]

    # Ground contact shadow + melted ice puddle glints
    cv.ellipse_fill(16.5, 26.5, 13.0, 4.0, kr[1])
    cv.ellipse_fill(18.0, 27.5, 11.5, 3.2, kr[0])
    # Small cool water droplets / melt puddle on right-front floor
    for wx, wy, wc in [
        (27, 29, gl[2]), (28, 29, gl[3]), (29, 28, gl[4]),
        (5, 29, gl[2]), (6, 30, gl[3]),
    ]:
        cv.set(wx, wy, wc)

    # Cedar barrel body (x=4..27, y=11..28) curving at bottom like an authentic taru/oke tub
    for x in range(4, 28):
        # Bottom curve follows ellipse ry=4.0 around cx=15.5
        dx = (x - 15.5) / 12.0
        drop = int(round(3.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        yb = 24 + drop
        yt = 11

        # Cylindrical horizontal lighting (light from top-left)
        if x in (4, 27):
            c_stave = wood[0]
        elif x in (5, 26):
            c_stave = cedar[1]
        elif x <= 8:
            c_stave = cedar[3]
        elif x <= 14:
            c_stave = cedar[4]
        elif x <= 19:
            c_stave = cedar[3]
        elif x <= 23:
            c_stave = cedar[2]
        else:
            c_stave = cedar[1]

        # Vertical stave plank seams every 3px
        is_seam = (x in (7, 10, 13, 17, 20, 23))
        for y in range(yt, yb + 1):
            if y == yb:
                cv.set(x, y, wood[0])
            elif is_seam:
                cv.set(x, y, wood[1] if x > 16 else cedar[1])
            else:
                # Slight vertical darkening near bottom
                if y >= yb - 1 and c_stave in (cedar[4], cedar[3]):
                    cv.set(x, y, cedar[2])
                else:
                    cv.set(x, y, c_stave)

        # Two curved brass/copper barrel hoops around front wall
        hoop1_y = 16 + int(round(2.4 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        hoop2_y = 21 + int(round(2.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        for hy in (hoop1_y, hoop2_y):
            if 4 < x < 27 and yt <= hy < yb:
                hc = yl[4] if 7 <= x <= 14 else (yl[3] if x <= 20 else yl[1])
                cv.set(x, hy, hc)
                if hy + 1 < yb:
                    cv.set(x, hy + 1, wood[1])

    # Side wooden lug handles sticking up on left (x=2..4) and right (x=27..29)
    cv.rect(2, 9, 4, 14, cedar[2])
    cv.vline(2, 9, 14, wood[0])
    cv.set(3, 9, cedar[5])
    cv.set(3, 11, wood[0])  # rope/grip hole
    cv.rect(27, 9, 29, 14, cedar[1])
    cv.vline(29, 9, 14, wood[0])
    cv.set(28, 9, cedar[4])
    cv.set(28, 11, wood[0])

    # Deep 3/4 oval top rim of the cedar tub (cx=15.5, cy=11.0, rx=12.0, ry=5.5 -> 11px tall top!)
    cv.ellipse_fill(15.5, 11.0, 12.0, 5.5, wood[1])
    cv.ellipse_fill(15.5, 11.0, 11.2, 4.8, cedar[5])
    # Inner shaded back wall of tub rim
    cv.ellipse_fill(15.5, 11.3, 10.2, 4.0, cedar[2])

    # Sparkling crushed ice mound filling the tub opening
    cv.ellipse_fill(15.5, 11.4, 9.8, 3.8, cw[3])
    cv.ellipse_fill(15.0, 11.0, 8.6, 3.2, cw[4])
    cv.ellipse_fill(14.5, 10.8, 6.8, 2.5, cw[5])

    # Faceted crushed-ice crystal glints & icy cyan crevices
    ice_pixels = [
        (7, 11, gl[4]), (8, 10, wh[6]), (9, 12, gl[5]), (10, 9, wh[6]),
        (11, 13, gl[4]), (12, 11, wh[6]), (13, 14, bl[5]), (14, 10, gl[5]),
        (15, 12, wh[6]), (16, 14, gl[4]), (17, 9, wh[6]), (18, 13, gl[5]),
        (19, 11, wh[6]), (20, 13, bl[4]), (21, 10, cw[5]), (22, 12, gl[4]),
        (23, 11, cw[4]), (11, 8, wh[6]), (15, 8, cw[5]), (19, 9, gl[5]),
    ]
    for ix, iy, ic in ice_pixels:
        cv.set(ix, iy, ic)

    def draw_ramune_bottle(bx: int, by: int, cap_col: tuple[int, int, int, int]) -> None:
        """Draw an iconic Codd-neck sky-blue glass ramune bottle nested in ice at (bx, by=bottom in ice)."""
        # Ice frost ring around base
        cv.set(bx - 1, by, wh[6])
        cv.set(bx + 3, by, cw[5])
        # Lower glass body (3px wide: bx..bx+2, y=by-4..by-1)
        cv.rect(bx, by - 4, bx + 2, by - 1, tl[4])
        cv.vline(bx, by - 4, by - 1, gl[6])      # left specular highlight
        cv.vline(bx + 2, by - 4, by - 1, gl[2])  # right deep cyan glass edge
        # Crisp white/red festival label band
        cv.set(bx, by - 2, wh[6])
        cv.set(bx + 1, by - 2, rd[3])
        cv.set(bx + 2, by - 2, gl[3])
        # Pinched Codd marble neck (y=by-6..by-5)
        cv.set(bx, by - 5, tl[5])
        cv.set(bx + 1, by - 5, wh[6])  # glass marble glint inside!
        cv.set(bx + 2, by - 5, gl[3])
        cv.set(bx + 1, by - 6, gl[4])
        # Colored plastic push-cap top (y=by-7)
        cv.set(bx, by - 7, cap_col)
        cv.set(bx + 1, by - 7, cap_col)

    def draw_beer_bottle(bx: int, by: int) -> None:
        """Draw an amber Japanese festival beer bottle with gold foil neck nested in ice."""
        cv.set(bx - 1, by, cw[5])
        # Amber body (3px wide, y=by-4..by-1)
        cv.rect(bx, by - 4, bx + 2, by - 1, cha[2])
        cv.vline(bx, by - 4, by - 1, org[4])     # amber glass highlight
        cv.vline(bx + 2, by - 4, by - 1, cha[0]) # dark amber edge
        # Cream & red beer label
        cv.set(bx, by - 2, wh[5])
        cv.set(bx + 1, by - 2, wh[6])
        cv.set(bx + 1, by - 3, rd[3])
        # Slim neck + gold foil top (y=by-7..by-5)
        cv.set(bx + 1, by - 5, cha[2])
        cv.set(bx + 1, by - 6, yl[4])
        cv.set(bx + 1, by - 7, yl[5])

    # Back row of bottles (drawn first so front bottles overlap cleanly)
    draw_beer_bottle(11, 10)
    draw_ramune_bottle(16, 10, bl[4])
    draw_beer_bottle(20, 11)

    # Front row of chilled bottles nestled in sparkling ice
    draw_ramune_bottle(7, 12, bl[4])
    draw_ramune_bottle(13, 13, pk[3])
    draw_beer_bottle(18, 13)
    draw_ramune_bottle(22, 12, bl[3])

    # Extra crushed ice chunks overlapping bottle bases so they look genuinely buried in ice!
    for ix, iy, ic in [
        (8, 12, wh[6]), (9, 12, cw[4]), (13, 13, wh[6]), (15, 13, gl[5]),
        (18, 13, cw[5]), (19, 13, wh[6]), (22, 12, cw[5]), (12, 11, wh[6]),
    ]:
        cv.set(ix, iy, ic)

    # Re-affirm crisp front rim highlight of the cedar tub in front of the ice
    for x in range(6, 26):
        dx = (x - 15.5) / 11.2
        ry_front = int(round(11.0 + 4.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        c_rim = cedar[6] if 8 <= x <= 16 else cedar[4]
        cv.set(x, ry_front, c_rim)
        cv.set(x, ry_front + 1, wood[1])

    cv.save("jp-j04-ice-tub-ramune")


# ---------------------------------------------------------------------------
# 2. jp-j04-kakigori-sign-fl (16x32, 1x2, Class C)
# Iconic Japanese summer white-and-blue wave '氷' (ice) vertical hanging
# flag banner framed on a slim wooden street stand
# ---------------------------------------------------------------------------
def gen_kakigori_sign_fl() -> None:
    cv = Canvas(16, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    gl = P["glass"]
    rd = P["red"]
    st = P["stone"]
    kr = P["kuro"]

    # Ground contact shadow
    cv.rect(2, 28, 14, 30, kr[1])
    cv.hline(3, 13, 30, kr[0])

    # 3/4 wooden street stand cross-foot base (back leg higher/darker, front leg lower/brighter)
    # Back horizontal cross-foot (y=26..27)
    cv.rect(1, 26, 10, 27, wood[2])
    cv.hline(1, 10, 26, cedar[3])
    # Stone weight block resting on stand base (x=5..10, y=25..28)
    cv.rect(5, 25, 10, 28, st[2])
    cv.hline(5, 10, 25, st[5])
    cv.hline(5, 10, 26, st[4])
    cv.box(5, 25, 10, 28, st[0])
    cv.rect(6, 26, 9, 27, st[3])
    # Front horizontal wooden foot (y=28..29, x=1..12)
    cv.rect(1, 28, 12, 29, cedar[3])
    cv.hline(1, 12, 28, cedar[5])
    cv.hline(1, 12, 30, wood[0])
    cv.set(1, 29, wood[0])
    cv.set(12, 29, wood[0])

    # Diagonal wooden brace at bottom of pole
    cv.line(4, 24, 7, 28, cedar[2])
    cv.line(4, 25, 6, 28, wood[1])

    # Vertical cedar pole on left (x=2..3, y=2..29)
    cv.vline(2, 2, 29, cedar[4])
    cv.vline(3, 2, 29, wood[2])
    cv.vline(1, 3, 28, wood[0])
    # Pole brass finial cap at top (x=2..3, y=1..2)
    cv.rect(2, 1, 3, 2, P["yellow"][4])
    cv.set(2, 1, P["yellow"][5])

    # Top horizontal wooden arm (x=2..14, y=2..3)
    cv.hline(2, 14, 2, cedar[5])
    cv.hline(2, 14, 3, wood[2])
    cv.set(14, 2, P["yellow"][4])
    cv.set(14, 3, wood[0])

    # White hanging cloth loop tabs along top arm (y=4..5)
    for lx in (5, 8, 11, 13):
        cv.set(lx, 4, cw[2])
        cv.set(lx + 1 if lx < 13 else lx, 4, wh[6])

    # Hanging vertical kakigori flag cloth (x=4..14, y=5..24) with gentle breeze wave at bottom
    for y in range(5, 25):
        for x in range(4, 15):
            # Bottom flutter cutout on row 24
            if y == 24 and x in (4, 8, 9, 14):
                continue
            # Cloth shading folds
            if x == 4:
                c = cw[2]
            elif x == 14:
                c = cw[1]
            elif x in (8, 12):
                c = cw[4]
            elif x in (5, 9, 10):
                c = wh[6]
            else:
                c = wh[5]
            cv.set(x, y, c)

    # Top cool sky-blue ice icicle/scallop border (y=5..7)
    cv.hline(4, 14, 5, bl[4])
    for x in range(4, 15):
        if x % 2 == 0:
            cv.set(x, 6, gl[5])
            if x in (6, 10, 14):
                cv.set(x, 7, gl[6])
        else:
            cv.set(x, 6, bl[5])

    # Bold crimson '氷' (koori / shaved ice) kanji in center (x=5..13, y=8..18)
    # Clean 1px white breathing space on both sides of central vertical hook stroke (x=9)!
    # Top brush dot (y=8..9)
    cv.set(8, 8, rd[3])
    cv.set(9, 9, rd[2])
    # Center vertical spine (x=9, y=10..17) + bottom-left hook (x=8, y=17)
    cv.vline(9, 10, 17, rd[2])
    cv.set(9, 10, rd[3])
    cv.set(8, 17, rd[3])
    # Left 'フ' stroke (x=5..7, y=12..16) — separated cleanly from x=9 by x=8!
    cv.hline(5, 7, 12, rd[3])
    cv.set(7, 13, rd[2])
    cv.set(6, 14, rd[2])
    cv.set(5, 15, rd[3])
    # Right upper short inward flick (x=12..13, y=11..12) + right sweeping diagonal (x=11..13, y=13..16)
    cv.set(13, 11, rd[3])
    cv.set(12, 12, rd[2])
    cv.set(11, 13, rd[2])
    cv.set(11, 14, rd[3])
    cv.set(12, 15, rd[2])
    cv.set(13, 16, rd[3])

    # Classic blue-and-cyan summer wave pattern across bottom hem (y=20..24)
    for x in range(4, 15):
        wave_top = 20 if (x % 4 in (1, 2)) else 21
        for y in range(wave_top, 24):
            if y == wave_top:
                cv.set(x, y, gl[5])
            elif y == 21:
                cv.set(x, y, bl[4])
            elif y == 22:
                cv.set(x, y, bl[3])
            else:
                cv.set(x, y, bl[2])
        if cv.get(x, 24)[3] != 0:
            cv.set(x, 24, bl[1])

    # White foam wave crests on row 21
    for wx in (5, 9, 13):
        cv.set(wx, 20, wh[6])

    cv.save("jp-j04-kakigori-sign-fl")


# ---------------------------------------------------------------------------
# 3. jp-j04-gas-tank-yatai (32x32, 2x2, Class C)
# Authentic Japanese yatai kitchen backstage detail: twin chained grey
# LP propane gas cylinders with brass regulator valve & orange gas hose
# ---------------------------------------------------------------------------
def gen_gas_tank_yatai() -> None:
    cv = Canvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    yl = P["yellow"]
    org = P["orange"]
    rd = P["red"]
    wh = P["white"]
    wd = P["wood"]
    cd = P["cedar"]

    # Ground contact shadow under both tanks + coiled orange hose
    cv.ellipse_fill(10.0, 28.0, 6.2, 2.5, kr[1])
    cv.ellipse_fill(21.0, 27.0, 6.2, 2.5, kr[1])
    cv.rect(11, 27, 22, 29, kr[1])

    # Wooden backstage anchor post behind the twin cylinders (x=14..16, y=5..27)
    cv.rect(14, 5, 16, 27, wd[2])
    cv.vline(14, 5, 27, cd[4])
    cv.vline(16, 5, 27, wd[0])
    cv.rect(14, 4, 16, 5, cd[5])  # top cut face of wooden post

    def draw_lp_cylinder(x0: int, y_top: int, y_bot: int) -> None:
        """Draw a 10px-wide Japanese grey steel LP gas cylinder (x0..x0+9)."""
        # Bottom steel foot-ring (y_bot-1..y_bot)
        cv.rect(x0 + 1, y_bot - 1, x0 + 8, y_bot, st[1])
        cv.hline(x0 + 2, x0 + 7, y_bot, kr[0])
        cv.set(x0 + 2, y_bot - 1, st[3])
        cv.set(x0 + 3, y_bot - 1, st[4])

        # Cylindrical body (y_top+6 .. y_bot-2)
        shades = [st[0], st[2], st[4], st[5], st[4], st[3], st[3], st[2], st[1], st[0]]
        for dx in range(10):
            x = x0 + dx
            y_start = y_top + 6
            y_end = y_bot - 2
            if dx in (0, 9):
                y_start += 1
                y_end -= 1
            for y in range(y_start, y_end + 1):
                cv.set(x, y, shades[dx])

        # Rounded 3/4 top dome shoulder (y_top+4 .. y_top+6)
        cv.hline(x0 + 1, x0 + 8, y_top + 5, st[4])
        cv.set(x0 + 1, y_top + 5, st[1])
        cv.set(x0 + 8, y_top + 5, st[1])
        cv.set(x0 + 2, y_top + 5, st[5])
        cv.set(x0 + 3, y_top + 5, st[6])
        cv.hline(x0 + 2, x0 + 7, y_top + 4, st[5])
        cv.set(x0 + 2, y_top + 4, st[3])
        cv.set(x0 + 7, y_top + 4, st[2])

        # Center horizontal weld ring
        y_weld = (y_top + 6 + y_bot - 2) // 2
        for dx in range(1, 9):
            cv.set(x0 + dx, y_weld, st[1] if dx > 5 else st[2])
            cv.set(x0 + dx, y_weld + 1, st[5] if dx in (2, 3) else st[3])

        # Protective top collar shroud (x0+2..x0+7, y_top..y_top+3) with front window showing brass valve
        cv.rect(x0 + 2, y_top, x0 + 7, y_top + 3, st[2])
        cv.hline(x0 + 2, x0 + 7, y_top, st[5])       # 3/4 elliptical top lip
        cv.vline(x0 + 2, y_top, y_top + 3, st[4])
        cv.vline(x0 + 7, y_top, y_top + 3, st[0])
        # Cutout window in shroud + gleaming brass valve inside
        cv.rect(x0 + 3, y_top + 1, x0 + 6, y_top + 3, kr[1])
        cv.rect(x0 + 4, y_top + 1, x0 + 5, y_top + 3, yl[3])
        cv.set(x0 + 4, y_top + 1, yl[5])  # brass valve wheel highlight

        # Authentic Japanese red '火' hazard stripe & vertical 'LP' stencil on cylinder front
        y_lbl = y_top + 8
        # Red warning badge
        cv.rect(x0 + 3, y_lbl, x0 + 5, y_lbl + 2, rd[3])
        cv.set(x0 + 4, y_lbl, wh[6])
        cv.set(x0 + 3, y_lbl + 1, rd[4])
        # Grey/dark stencil marks below weld
        cv.set(x0 + 4, y_weld + 3, kr[2])
        cv.set(x0 + 4, y_weld + 4, kr[2])
        cv.set(x0 + 5, y_weld + 4, kr[2])

    # Right cylinder slightly 1px higher (3/4 depth offset), left cylinder slightly forward
    draw_lp_cylinder(17, 4, 27)
    draw_lp_cylinder(4, 5, 28)

    # Central twin-cylinder changeover regulator & pressure gauge mounted on post (x=13..17, y=6..10)
    cv.rect(13, 7, 17, 10, st[3])
    cv.box(13, 7, 17, 10, kr[1])
    cv.hline(14, 16, 7, st[5])
    # Round white pressure gauge dial with red needle (x=14..16, y=5..7)
    cv.rect(14, 5, 16, 7, wh[6])
    cv.set(15, 6, rd[3])
    cv.set(14, 5, st[2])
    cv.set(16, 5, st[2])
    # Brass manifold fittings & high-pressure pigtails connecting to both tank valves
    cv.set(12, 8, yl[4])
    cv.set(18, 8, yl[4])
    cv.line(9, 7, 12, 8, kr[1])
    cv.line(18, 8, 21, 6, kr[1])

    # Galvanized steel safety chain strapped tightly across both cylinders (y=17..19)
    chain_pts = [
        (3, 17), (4, 18), (5, 18), (6, 19), (7, 19), (8, 19), (9, 19), (10, 19),
        (11, 18), (12, 18), (13, 17), (14, 17), (15, 17), (16, 17), (17, 17),
        (18, 18), (19, 18), (20, 18), (21, 18), (22, 18), (23, 18), (24, 17),
        (25, 17), (26, 16),
    ]
    for idx, (cx, cy) in enumerate(chain_pts):
        cv.set(cx, cy, st[6] if idx % 2 == 0 else st[3])
        cv.set(cx, cy + 1, kr[1])

    # Bright orange Japanese LP rubber gas hose descending from regulator and coiling on floor (right-front)
    hose_pts = [
        (15, 11), (15, 12), (15, 13), (15, 14), (15, 15), (15, 16),
        (15, 20), (15, 21), (15, 22), (15, 23), (16, 24), (16, 25),
        (17, 26), (18, 27), (19, 28), (20, 28), (21, 29), (22, 29),
        (23, 29), (24, 29), (25, 28), (26, 28), (27, 28), (28, 29), (29, 29),
    ]
    for hx, hy in hose_pts:
        cv.set(hx, hy, org[4])
        if hy + 1 < 31 and cv.get(hx, hy + 1)[3] in (0, 255):
            if cv.get(hx, hy + 1) in (CLEAR, kr[1]):
                cv.set(hx, hy + 1, org[1])
    # Brass hose clamp
    cv.set(15, 11, yl[4])

    cv.save("jp-j04-gas-tank-yatai")


# ---------------------------------------------------------------------------
# 4. jp-j04-folding-table-fd (48x32, 3x2, Class A)
# Red-cloth-draped festival folding table set with wooden boat trays of
# takoyaki, foaming draft beer cups, and chopsticks
# ---------------------------------------------------------------------------
def gen_folding_table_fd() -> None:
    cv = Canvas(48, 32)
    rd = P["red"]
    aka = P["aka"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    cha = P["cha"]
    yl = P["yellow"]
    fl = P["foliage"]
    pk = P["pink"]
    gl = P["glass"]
    bl = P["blue"]
    st = P["steel"]
    kr = P["kuro"]

    # Ground contact shadow spanning 3-tile table footprint
    cv.rect(4, 27, 45, 29, kr[1])
    cv.hline(6, 44, 30, kr[1])
    cv.hline(8, 42, 28, kr[0])

    # Folding steel pipe legs under table (strict 3/4 depth: back legs higher/darker, front legs lower/brighter)
    # Back-left & back-right legs (y=22..27)
    for bx in (9, 38):
        cv.vline(bx, 22, 27, st[1])
        cv.vline(bx + 1, 22, 27, kr[1])
    # Diagonal folding scissor braces
    cv.line(7, 23, 11, 27, st[2])
    cv.line(40, 23, 36, 27, st[2])
    # Front-left & front-right folding steel legs (y=22..29)
    for fx in (6, 41):
        cv.vline(fx, 22, 29, st[4])
        cv.vline(fx + 1, 22, 29, st[2])
        cv.set(fx, 29, kr[1])      # rubber foot cap
        cv.set(fx + 1, 29, kr[0])

    # Strict Class A rectangular 3/4 tabletop (x=3..44, y=6..17 -> 12px deep flat plane! Zero trapezoid!)
    cv.rect(3, 6, 44, 17, rd[3])
    # Top/back & side cloth border edges
    cv.hline(3, 44, 6, rd[1])
    cv.hline(4, 43, 7, rd[4])
    cv.vline(3, 6, 22, rd[0])
    cv.vline(44, 6, 22, rd[0])
    # Subtle woven damask/linen sheen across red tablecloth plane
    for y in range(8, 17):
        for x in range(5, 43):
            if (x + y * 2) % 11 == 0:
                cv.set(x, y, rd[4])
            elif y >= 15 and (x % 7 == 0):
                cv.set(x, y, rd[2])

    # Crisp 1px front table edge highlight (y=17) + white/gold festival trim line (y=18)
    cv.hline(4, 43, 17, rd[5])
    cv.hline(4, 43, 18, wh[5])

    # Pleated crimson front tablecloth skirt overhang (y=19..23) + eave shadow onto legs
    for x in range(4, 44):
        pleat = x % 4
        if pleat == 0:
            c_sk = rd[1]
        elif pleat == 1:
            c_sk = rd[3]
        elif pleat == 2:
            c_sk = rd[2]
        else:
            c_sk = rd[0]
        for y in range(19, 23):
            cv.set(x, y, c_sk)
        # Scalloped bottom hem on row 23
        if pleat in (1, 2):
            cv.set(x, 23, rd[1])
            cv.set(x, 22, yl[4])  # tiny gold festival trim stitch
        else:
            cv.set(x, 22, rd[0])

    def draw_takoyaki_boat(bx: int, by: int) -> None:
        """Draw a pine-wood boat tray (11x5px) filled with 6 sauced takoyaki balls."""
        # Contact shadow on red cloth
        cv.hline(bx + 1, bx + 10, by + 5, rd[0])
        # Boat ends (pointed wooden prow & stern)
        cv.set(bx, by + 2, cd[5])
        cv.set(bx, by + 3, cd[3])
        cv.set(bx + 11, by + 2, cd[4])
        cv.set(bx + 11, by + 3, cd[2])
        # Wooden boat rim & tray body
        cv.rect(bx + 1, by + 1, bx + 10, by + 4, cd[5])
        cv.hline(bx + 1, bx + 10, by + 4, cd[3])
        cv.rect(bx + 2, by + 1, bx + 9, by + 3, cr[3])
        # 2x3 plump golden takoyaki balls topped with brown sauce, cream mayo & green aonori
        ball_xs = [bx + 2, bx + 5, bx + 8]
        for gx in ball_xs:
            # Golden batter base
            cv.rect(gx, by, gx + 1, by + 2, cha[5])
            # Glossy dark takoyaki sauce top
            cv.set(gx, by, wd[1])
            cv.set(gx + 1, by, cha[2])
            # Mayo drizzle & green aonori fleck
            cv.set(gx, by + 1, cr[6])
            cv.set(gx + 1, by + 1, fl[4])
        # Tiny dab of pink pickled ginger (beni-shoga) on corner
        cv.set(bx + 9, by + 2, pk[3])

    def draw_beer_cup(cx: int, cy: int) -> None:
        """Draw a foaming golden festival draft beer cup (4x6px) standing on tabletop."""
        # Shadow on cloth
        cv.hline(cx + 1, cx + 4, cy + 5, rd[0])
        # Golden beer body with effervescent highlight
        cv.rect(cx, cy + 2, cx + 3, cy + 4, yl[3])
        cv.vline(cx, cy + 2, cy + 4, yl[5])
        cv.vline(cx + 3, cy + 2, cy + 4, yl[2])
        cv.set(cx + 1, cy + 3, yl[4])
        # Clear cup bottom rim
        cv.hline(cx, cx + 3, cy + 5, gl[5])
        # Puffy creamy white foam head overflowing slightly at top
        cv.hline(cx, cx + 3, cy + 1, wh[6])
        cv.hline(cx + 1, cx + 2, cy, wh[6])
        cv.set(cx + 3, cy + 1, wh[4])

    # Populate the 3/4 tabletop with an inviting summer matsuri feast!
    # 1) Left wooden boat of takoyaki (x=6..17, y=9..14)
    draw_takoyaki_boat(6, 9)

    # 2) Center-right second wooden boat of takoyaki (x=22..33, y=10..15)
    draw_takoyaki_boat(22, 10)

    # 3) Two cold foaming draft beer cups (back-center x=17, y=4; right x=36, y=6)
    draw_beer_cup(17, 4)
    draw_beer_cup(36, 6)

    # 4) Chilled sky-blue glass ramune bottle on back-left (x=12..14, y=3..8)
    cv.rect(12, 5, 14, 8, gl[4])
    cv.vline(12, 5, 8, gl[6])
    cv.set(13, 6, wh[6])
    cv.set(13, 4, gl[5])
    cv.set(13, 3, bl[4])

    # 5) Small white paper plate of yakitori skewers on front-right (x=35..41, y=13..16)
    cv.rect(35, 13, 41, 15, wh[5])
    cv.hline(35, 41, 15, wh[3])
    cv.hline(36, 40, 16, rd[0])
    # Two glazed yakitori chicken skewers
    cv.hline(36, 39, 13, cha[3])
    cv.set(37, 13, cha[5])
    cv.set(40, 13, cr[4])  # bamboo skewer tip
    cv.hline(36, 39, 14, cha[2])
    cv.set(38, 14, cha[4])
    cv.set(40, 14, cr[4])

    # 6) Two pairs of wooden waribashi chopsticks in red-and-white paper sleeves
    # Pair 1 beside left takoyaki boat (x=7..14, y=15)
    cv.hline(7, 9, 15, rd[4])
    cv.set(8, 15, wh[6])
    cv.hline(10, 14, 15, cr[5])
    # Pair 2 angled near center boat (x=24..31, y=8)
    cv.hline(24, 26, 8, wh[6])
    cv.set(25, 8, rd[3])
    cv.hline(27, 31, 8, cr[5])

    cv.save("jp-j04-folding-table-fd")


# ---------------------------------------------------------------------------
# 5. jp-j04-beer-keg-tap (32x32, 2x2, Class A)
# Compact festival draft-beer pouring stand with stainless steel tap tower,
# CO2 tank, stacked plastic cups, and golden foam mug
# ---------------------------------------------------------------------------
def gen_beer_keg_tap() -> None:
    cv = Canvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    md = P["midori"]
    rd = P["red"]

    # Ground contact shadow under chiller cabinet & side CO2 cylinder
    cv.rect(3, 27, 30, 30, kr[1])
    cv.hline(5, 28, 29, kr[0])

    # Side dark-green steel CO2 gas cylinder on right (x=24..29, y=11..28)
    # Rounded bottle shoulder + body
    cv.rect(25, 13, 28, 28, md[2])
    cv.vline(24, 14, 27, md[0])
    cv.vline(25, 14, 27, md[4])  # cylinder specular highlight
    cv.vline(26, 13, 28, md[3])
    cv.vline(28, 14, 27, md[1])
    cv.vline(29, 14, 27, kr[0])
    cv.hline(25, 28, 28, kr[0])
    # Brass CO2 regulator & round white pressure gauge dial (y=9..12)
    cv.rect(26, 11, 27, 12, yl[4])
    cv.set(26, 10, yl[5])
    cv.rect(27, 9, 29, 11, wh[6])
    cv.set(28, 10, rd[3])
    cv.set(29, 9, st[2])
    # Braided gas line connecting CO2 regulator into beer chiller cabinet
    cv.line(23, 15, 26, 12, kr[2])
    cv.set(24, 14, st[4])

    # Main Class A draft beer chiller dispenser cabinet (x=3..23, y=10..28)
    # 1) 6px deep 3/4 brushed stainless steel top counter (x=3..23, y=10..15)
    cv.rect(3, 10, 23, 15, st[5])
    cv.hline(3, 23, 10, st[2])
    cv.vline(3, 10, 28, st[1])
    cv.vline(23, 10, 28, st[0])
    # Specular diagonal sheen on stainless top
    for sx in range(5, 10):
        cv.set(sx, 11, st[6])
        cv.set(sx + 1, 12, st[6])
    # Recessed perforated drip tray on front-center of 3/4 top (x=9..19, y=12..14)
    cv.rect(9, 12, 19, 14, kr[2])
    cv.hline(9, 19, 12, st[2])
    for gx in range(10, 19, 2):
        cv.set(gx, 13, st[4])
        cv.set(gx + 1, 14, st[3])

    # 2) Crisp 1px stainless front edge lip (y=16) + 1px under-lip eave shadow (y=17)
    cv.hline(4, 22, 16, st[6])
    cv.hline(4, 22, 17, kr[1])

    # 3) Vertical front cabinet face (x=4..22, y=18..28)
    # Classic Japanese festival draft beer royal-blue & gold livery panel!
    cv.rect(4, 18, 22, 27, bl[2])
    cv.hline(4, 22, 28, kr[0])
    # Gold frame border around front poster graphic (x=5..17, y=19..26)
    cv.box(5, 19, 17, 26, yl[4], fill=bl[1])
    # Mini foaming golden beer mug emblem inside blue poster (x=7..10, y=21..25)
    cv.rect(7, 22, 9, 25, yl[4])
    cv.vline(7, 22, 25, yl[5])
    cv.hline(7, 9, 21, wh[6])
    cv.set(8, 20, wh[6])
    cv.set(10, 23, wh[5])  # mug handle
    cv.set(10, 24, wh[5])
    # Crisp white '生' / draft text strokes beside mug icon (x=12..15, y=21..25)
    cv.hline(12, 15, 22, wh[6])
    cv.hline(12, 15, 24, wh[5])
    cv.vline(13, 21, 25, wh[6])
    # Stainless cooling louver vents on right strip of front face (x=19..21, y=19..26)
    cv.rect(18, 18, 22, 27, st[3])
    for vy in (20, 22, 24, 26):
        cv.hline(19, 21, vy, kr[2])
        cv.hline(19, 21, vy - 1, st[4])

    # 4) Gleaming chrome cylindrical draft tap tower rising from back-center of top (x=12..16, y=3..11)
    cv.rect(12, 4, 16, 11, st[4])
    cv.vline(12, 4, 11, st[2])
    cv.vline(13, 4, 11, st[6])  # bright chrome highlight column
    cv.vline(15, 4, 11, st[3])
    cv.vline(16, 4, 11, st[1])
    # Elliptical chrome tower top cap (y=3) & base flange collar (y=11)
    cv.hline(13, 15, 3, st[6])
    cv.hline(11, 17, 11, st[3])
    cv.set(12, 11, st[5])
    # Twin draft beer tap levers (black & gold foam-control handles at y=1..5) + brass spouts (y=6..8)
    # Left tap
    cv.vline(11, 2, 4, kr[1])
    cv.set(11, 1, yl[5])
    cv.set(11, 5, yl[4])
    cv.set(11, 6, yl[3])
    # Right tap (actively pouring / primary tap)
    cv.vline(17, 2, 4, kr[1])
    cv.set(17, 1, yl[5])
    cv.set(17, 5, yl[4])
    cv.set(17, 6, yl[3])

    # 5) Freshly poured golden draft beer mug sitting on the drip tray (x=15..19, y=9..14)
    cv.rect(15, 11, 18, 14, yl[4])
    cv.vline(15, 11, 14, yl[5])
    cv.vline(18, 11, 14, yl[2])
    cv.set(19, 12, gl[6])  # glass mug handle
    cv.set(19, 13, gl[5])
    # Creamy white foam dome crowning the mug
    cv.hline(15, 18, 10, wh[6])
    cv.hline(16, 17, 9, wh[6])
    cv.set(18, 10, cw[4])

    # 6) Tall stack of nested translucent plastic festival cups on left corner of counter (x=5..8, y=4..13)
    for cy in range(5, 14):
        cv.set(5, cy, wh[6] if cy % 2 == 0 else cw[4])
        cv.set(6, cy, cw[5] if cy % 2 == 0 else gl[6])
        cv.set(7, cy, cw[3] if cy % 2 == 0 else gl[4])
        cv.set(8, cy, cw[2])
    # Elliptical open rim of top plastic cup
    cv.hline(5, 8, 4, wh[6])
    cv.hline(6, 7, 5, gl[4])

    cv.save("jp-j04-beer-keg-tap")


# ---------------------------------------------------------------------------
# 6. jp-j04-shaved-ice-cart (32x32, 2x2, Class A)
# Charming retro wooden pushcart topped with a cast-iron blue hand-cranked
# kakigori ice shaver, glass syrup jars, and '氷' mini flag
# ---------------------------------------------------------------------------
def gen_shaved_ice_cart() -> None:
    cv = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    bl = P["blue"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]

    # Ground contact shadow under pushcart & wheels
    cv.rect(4, 28, 28, 30, kr[1])
    cv.hline(6, 26, 29, kr[0])

    # Wooden push-handle protruding on left (x=1..4, y=15..17)
    cv.hline(1, 4, 15, cd[5])
    cv.hline(1, 4, 16, wd[2])
    cv.set(1, 16, wd[0])
    cv.set(2, 17, wd[1])

    # Back wheel hint (3/4 depth offset, 2px higher & darker behind cart apron)
    cv.rect(8, 25, 12, 27, kr[1])
    cv.rect(20, 25, 24, 27, kr[1])

    # Class A wooden pushcart body (x=4..26, y=14..26)
    # 1) 6px deep 3/4 cedar plank counter deck (x=4..26, y=14..19)
    cv.rect(4, 14, 26, 19, cd[4])
    cv.hline(4, 26, 14, wd[2])
    cv.vline(4, 14, 26, wd[0])
    cv.vline(26, 14, 26, wd[0])
    for px in range(6, 25, 4):
        cv.vline(px, 15, 18, cd[3])
        cv.vline(px + 1, 15, 18, cd[5])
    # 2) Crisp 1px bright front deck lip (y=19) + 1px eave shadow (y=20)
    cv.hline(5, 25, 19, cd[6])
    cv.hline(5, 25, 20, wd[1])

    # 3) Front cedar cart apron (x=5..25, y=21..26) draped with blue-white summer wave bunting!
    cv.rect(5, 21, 25, 26, cd[2])
    cv.hline(4, 26, 26, wd[0])
    # Festive blue-and-white scalloped summer wave bunting across upper front apron (y=21..23)
    for x in range(5, 26):
        stripe = (x // 2) % 2 == 0
        cv.set(x, 21, bl[3] if stripe else wh[6])
        cv.set(x, 22, bl[4] if stripe else cw[4])
        if x % 2 == 0:
            cv.set(x, 23, gl[5] if stripe else bl[2])

    # 4) Pair of spoked wooden/iron pushcart wheels in front (cx=9 & cx=21, y=24..30)
    for wx in (7, 19):
        # 5x6 spoked wheel
        cv.rect(wx + 1, 24, wx + 3, 29, cd[3])
        cv.rect(wx, 25, wx + 4, 28, cd[3])
        # Dark iron tire rim
        for rx, ry in [
            (wx + 1, 24), (wx + 2, 24), (wx + 3, 24),
            (wx + 1, 29), (wx + 2, 29), (wx + 3, 29),
            (wx, 25), (wx, 26), (wx, 27), (wx, 28),
            (wx + 4, 25), (wx + 4, 26), (wx + 4, 27), (wx + 4, 28),
        ]:
            cv.set(rx, ry, kr[1])
        # Spokes + brass axle hub
        cv.set(wx + 1, 25, wd[1])
        cv.set(wx + 3, 25, wd[1])
        cv.set(wx + 1, 28, wd[1])
        cv.set(wx + 3, 28, wd[1])
        cv.set(wx + 2, 26, yl[4])
        cv.set(wx + 2, 27, yl[3])

    # 5) Hero centerpiece on left of cart deck: Retro cast-iron sky-blue kakigori ice shaver (x=6..15, y=2..16)
    # Cast-iron base plate sitting on wooden deck (x=7..14, y=14..16)
    cv.rect(7, 15, 14, 16, bl[2])
    cv.hline(7, 14, 15, bl[4])
    cv.hline(7, 14, 17, wd[1])  # contact shadow on deck
    # Cast-iron twin pillars (x=8, x=13, y=7..15)
    cv.vline(8, 7, 15, bl[4])
    cv.vline(13, 7, 15, bl[2])
    # Shaving tray table at mid-height (x=7..14, y=11)
    cv.hline(7, 14, 11, st[5])
    cv.hline(7, 14, 12, bl[2])
    # Clear sparkling ice block clamped on shaving stage (x=9..12, y=8..10)
    cv.rect(9, 8, 12, 10, gl[5])
    cv.set(9, 8, wh[6])
    cv.set(10, 9, wh[6])
    cv.set(12, 10, gl[3])
    # Cast-iron arched top yoke (x=8..13, y=5..6) + vertical steel screw spindle (x=10..11, y=2..7)
    cv.hline(8, 13, 6, bl[3])
    cv.hline(9, 12, 5, bl[4])
    cv.vline(10, 2, 7, st[5])
    cv.vline(11, 3, 7, st[3])
    cv.hline(9, 12, 2, yl[4])  # brass top crown bevel gear
    # Large spoked hand-crank flywheel on left side of shaver (x=5..7, y=4..9)
    cv.vline(5, 5, 8, bl[4])
    cv.vline(7, 5, 8, bl[3])
    cv.hline(5, 7, 4, bl[5])
    cv.hline(5, 7, 9, bl[2])
    cv.set(6, 6, yl[4])        # wheel hub
    cv.set(4, 6, cd[5])        # wooden crank handle knob!
    # White bowl under shaver catching snowy shaved ice drizzled with red strawberry syrup (x=9..12, y=13..15)
    cv.hline(9, 12, 14, wh[5])
    cv.hline(10, 11, 15, cw[3])
    cv.hline(9, 12, 13, wh[6])
    cv.set(10, 12, wh[6])
    cv.set(11, 12, rd[4])      # bright strawberry syrup top!
    cv.set(10, 13, rd[3])

    # 6) Rainbow glass syrup bottles + cup stack on right side of cart deck (x=16..24, y=10..16)
    syrups = [
        (16, rd[4], rd[2]),  # Ichigo (strawberry red)
        (19, gr[4], gr[2]),  # Melon (emerald green)
        (22, bl[4], bl[2]),  # Blue Hawaii (ocean blue)
    ]
    for sx, c_hi, c_lo in syrups:
        cv.rect(sx, 12, sx + 1, 15, c_lo)
        cv.vline(sx, 12, 15, c_hi)
        cv.set(sx, 13, wh[6])   # tiny white label/glint
        cv.set(sx, 11, st[5])   # silver pour spout
        cv.set(sx + 1, 16, wd[1])

    # Short stack of white fluted kakigori cups at front-right corner (x=24..25, y=13..17)
    cv.rect(24, 13, 25, 17, wh[6])
    cv.vline(25, 13, 17, cw[3])
    cv.set(24, 15, bl[4])

    # 7) Mini '氷' banner flag fluttering on a bamboo stick at back-right corner (x=25..30, y=1..14)
    cv.vline(25, 1, 14, P["straw"][4])
    cv.set(25, 1, yl[4])
    # Mini white cloth flag (x=26..30, y=2..9)
    cv.rect(26, 2, 30, 9, wh[6])
    cv.vline(30, 2, 9, cw[3])
    cv.hline(26, 30, 2, bl[4])
    cv.hline(26, 30, 9, bl[4])
    cv.set(27, 8, gl[5])
    cv.set(29, 8, gl[5])
    # Tiny crisp red '氷' mark on mini flag (x=27..29, y=4..7)
    cv.vline(28, 4, 7, rd[3])
    cv.set(27, 5, rd[3])
    cv.set(29, 5, rd[3])
    cv.set(27, 7, rd[4])
    cv.set(29, 7, rd[4])

    cv.save("jp-j04-shaved-ice-cart")


# ---------------------------------------------------------------------------
# 7. jp-j04-candy-apple-rack (32x32, 2x2, Class A)
# Illuminated compact tabletop festival display rack gleaming with rows of
# glossy crimson candied apples and emerald muscat skewers
# ---------------------------------------------------------------------------
def gen_candy_apple_rack() -> None:
    cv = Canvas(32, 32)
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    fl = P["foliage"]
    org = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gl = P["glass"]
    cd = P["cedar"]
    wd = P["wood"]
    kr = P["kuro"]

    # Ground contact shadow
    cv.rect(4, 28, 29, 30, kr[1])
    cv.hline(6, 27, 29, kr[0])

    # Class A illuminated festival display case (x=3..28, y=3..28, strict vertical left/right edges!)
    # 1) Warm light-amber / glass interior backdrop (x=4..27, y=8..15) so ruby apples & emerald grapes pop clearly!
    cv.rect(4, 8, 27, 15, P["kinari"][1])
    cv.rect(5, 9, 26, 14, cr[2])
    # Warm golden bulb glow washing down from the upper canopy hood
    cv.hline(5, 26, 8, yl[5])
    for gx in (7, 12, 19, 24):
        cv.set(gx, 8, wh[6])
        cv.set(gx, 9, yl[5])

    # 2) 5px deep Class A 3/4 canopy hood roof at top (x=3..28, y=3..7)
    # Red-and-cream striped festival candy canopy top!
    for x in range(3, 29):
        is_red = ((x - 3) // 3) % 2 == 0
        for y in range(3, 7):
            if y == 3:
                cv.set(x, y, rd[1] if is_red else cr[3])
            else:
                cv.set(x, y, rd[3] if is_red else wh[6])
    # Crisp 1px front canopy lip (y=7)
    for x in range(3, 29):
        is_red = ((x - 3) // 3) % 2 == 0
        cv.set(x, 7, rd[4] if is_red else wh[6])
    cv.vline(3, 3, 28, wd[0])
    cv.vline(28, 3, 28, wd[0])

    # 3) Stepped 7px-deep illuminated 3/4 display tray deck (x=4..27, y=15..21)
    # Back tier (y=15..17), front tier (y=18..20), crisp front counter edge (y=21)
    cv.rect(4, 15, 27, 17, cr[5])
    cv.hline(4, 27, 17, cd[3])
    cv.rect(4, 18, 27, 20, cr[6])
    cv.hline(4, 27, 21, wh[6])  # bright lit acrylic/wood front lip

    # 4) Festive front cabinet apron (x=4..27, y=22..28)
    cv.hline(4, 27, 22, rd[1])  # eave shadow under tray lip
    for x in range(4, 28):
        is_red = ((x - 4) // 3) % 2 == 0
        for y in range(23, 28):
            cv.set(x, y, rd[3] if is_red else cr[5])
    cv.hline(3, 28, 28, wd[0])
    # Cute framed candy-apple emblem plaque in center of front apron (x=12..19, y=23..27)
    cv.box(12, 23, 19, 27, cd[2], fill=cr[6])
    cv.rect(15, 24, 16, 26, rd[3])
    cv.set(15, 24, wh[6])
    cv.set(16, 23, gr[4])

    def draw_candy_apple(ax: int, ay: int) -> None:
        """Draw a plump 4x4 glossy crimson candied apple (ringo-ame) on a bamboo skewer."""
        # Upright bamboo skewer stick above apple (y=ay-2..ay-1) + peg base below (y=ay+4)
        cv.vline(ax + 1, ay - 2, ay - 1, cr[6])
        cv.set(ax + 2, ay - 2, cd[4])
        cv.set(ax + 1, ay + 4, cd[2])  # stand hole shadow
        # Plump 4x4 crimson candy-glazed apple body with distinct rounded ruby silhouette
        cv.rect(ax, ay, ax + 3, ay + 3, rd[3])
        cv.set(ax, ay, rd[1])
        cv.set(ax + 3, ay, rd[0])
        cv.set(ax, ay + 3, rd[1])
        cv.set(ax + 3, ay + 3, rd[0])
        cv.vline(ax + 3, ay + 1, ay + 2, rd[1])
        cv.hline(ax + 1, ax + 2, ay + 3, rd[1])
        # Sugar-glass candy window specular highlight on top-left!
        cv.set(ax + 1, ay + 1, wh[6])
        cv.set(ax + 1, ay, pk[5])
        cv.set(ax, ay + 1, rd[4])
        cv.set(ax + 2, ay + 2, rd[2])

    def draw_muscat_skewer(mx: int, my: int, mode: str = "muscat") -> None:
        """Draw a glossy 3-berry emerald shine-muscat (or orange mikan) tanghulu candy skewer."""
        cv.set(mx + 1, my - 1, cr[6])
        cv.set(mx + 1, my + 6, cd[2])
        if mode == "mikan":
            c_hi, c_mid, c_lo = org[5], org[3], org[1]
        else:
            c_hi, c_mid, c_lo = fl[6], gr[4], gr[1]
        for idx in range(3):
            by = my + idx * 2
            cv.rect(mx, by, mx + 2, by + 1, c_mid)
            cv.set(mx, by, wh[6] if idx in (0, 2) else c_hi)
            cv.set(mx + 1, by, wh[6] if idx == 1 else c_hi)
            cv.set(mx + 2, by + 1, c_lo)
            cv.set(mx + 2, by, c_mid)

    # Back tier (y=11): alternating glossy crimson candy apples & emerald muscat skewers with clean spacing!
    draw_candy_apple(5, 10)
    draw_muscat_skewer(10, 9, mode="muscat")
    draw_candy_apple(14, 10)
    draw_muscat_skewer(19, 9, mode="muscat")
    draw_candy_apple(23, 10)

    # Front tier (y=15): staggered jewel-like row of crimson candy apples & emerald muscat skewers!
    draw_muscat_skewer(6, 14, mode="muscat")
    draw_candy_apple(10, 16)
    draw_muscat_skewer(15, 14, mode="muscat")
    draw_candy_apple(19, 16)
    draw_muscat_skewer(24, 14, mode="mikan")

    # Slim acrylic/glass corner side posts & diagonal glass glare hints on left/right edges (x=4, x=27)
    cv.vline(4, 8, 20, gl[5])
    cv.vline(27, 8, 20, gl[4])
    cv.set(5, 10, wh[6])
    cv.set(26, 18, gl[6])

    cv.save("jp-j04-candy-apple-rack")


# ---------------------------------------------------------------------------
# 8. jp-j04-taiko-cart-small (32x32, 2x2, Class C)
# Adorable neighborhood kids-festival small wooden wheeled cart carrying
# a compact taiko drum adorned with red-white cords
# ---------------------------------------------------------------------------
def gen_taiko_cart_small() -> None:
    cv = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    rt = P["rooftile"]
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    kr = P["kuro"]
    st = P["straw"]

    # Ground contact shadow under cart & coiled pull-rope
    cv.rect(6, 27, 28, 30, kr[1])
    cv.hline(8, 26, 29, kr[0])
    cv.rect(2, 27, 6, 29, kr[1])

    # Back wheels peeking 2px higher & darker behind frame (3/4 depth)
    cv.rect(9, 23, 13, 26, kr[1])
    cv.rect(21, 23, 25, 26, kr[1])

    # Back-right corner wooden lantern post with glowing mini red-white chochin (x=25..29, y=3..19)
    cv.vline(26, 3, 19, wd[2])
    cv.vline(25, 3, 19, cd[4])
    cv.hline(25, 29, 3, cd[5])
    # Mini glowing festival chochin hanging at (x=27..30, y=5..10)
    cv.hline(28, 29, 5, kr[1])
    cv.rect(27, 6, 30, 9, rd[3])
    cv.hline(27, 30, 7, yl[5])
    cv.set(28, 7, wh[6])
    cv.set(28, 8, yl[4])
    cv.hline(28, 29, 10, kr[1])

    # Class C open wooden wheeled pull-cart deck (x=6..27, y=18..23)
    # 4px 3/4 cedar plank deck (y=18..21) + 2px side beam wrapped in red-white kohaku cord (y=22..23)
    cv.rect(6, 18, 27, 21, cd[4])
    cv.hline(6, 27, 18, wd[2])
    cv.hline(6, 27, 21, cd[6])  # bright front edge of plank deck
    for px in range(8, 26, 4):
        cv.vline(px, 19, 20, cd[3])
    # Red-and-white ceremonial spiral cord along side beam (y=22..23)
    for x in range(6, 28):
        is_red = ((x // 2) % 2 == 0)
        cv.set(x, 22, rd[3] if is_red else wh[6])
        cv.set(x, 23, rd[1] if is_red else cr[3])
    cv.vline(6, 18, 23, wd[0])
    cv.vline(27, 18, 23, wd[0])

    # Four small paper shide (紙垂) zigzags hanging under the cart rail
    for sx in (11, 16, 21):
        cv.set(sx, 24, wh[6])
        cv.set(sx + 1, 25, cr[4])

    # Front spoked wooden cart wheels (left x=8..12, right x=20..24, y=24..29)
    for wx in (8, 20):
        cv.rect(wx + 1, 24, wx + 3, 29, cd[3])
        cv.rect(wx, 25, wx + 4, 28, cd[3])
        for rx, ry in [
            (wx + 1, 24), (wx + 2, 24), (wx + 3, 24),
            (wx + 1, 29), (wx + 2, 29), (wx + 3, 29),
            (wx, 25), (wx, 26), (wx, 27), (wx, 28),
            (wx + 4, 25), (wx + 4, 26), (wx + 4, 27), (wx + 4, 28),
        ]:
            cv.set(rx, ry, kr[1])
        cv.set(wx + 2, 26, yl[4])
        cv.set(wx + 2, 27, wd[1])

    # Braided red-and-white ceremonial kids' pull-rope (引き綱) extending forward-left onto ground (x=1..6, y=21..28)
    rope_pts = [(6, 22), (5, 23), (4, 24), (3, 25), (2, 26), (2, 27), (3, 28), (4, 28), (5, 27)]
    for idx, (rx, ry) in enumerate(rope_pts):
        cv.set(rx, ry, rd[3] if idx % 2 == 0 else wh[6])
    # Gold rope tassel tip
    cv.set(1, 27, yl[4])
    cv.set(1, 28, yl[5])

    # Angled wooden cradle saddle supporting the taiko drum (x=10..23, y=15..19)
    cv.rect(10, 16, 12, 19, wd[2])
    cv.vline(10, 16, 19, cd[4])
    cv.rect(20, 16, 22, 19, wd[1])
    cv.vline(20, 16, 19, cd[3])
    cv.hline(11, 21, 17, wd[0])

    # Compact barrel-shaped festival Taiko drum mounted in 3/4 view (x=8..24, y=5..17)
    # 1) Lacquered vermilion-mahogany curved barrel body extending to back-right (x=12..24, y=5..16)
    for x in range(12, 25):
        # Barrel bulges slightly in middle (x=17..19) and tapers at back drumhead (x=23..24)
        if x in (17, 18, 19):
            yt, yb = 5, 16
        elif x in (14, 15, 16, 20, 21):
            yt, yb = 5, 16
        else:
            yt, yb = 6, 15

        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 24:
                cv.set(x, y, wd[0])
            elif y <= yt + 2:
                cv.set(x, y, rt[4] if x <= 20 else rt[3])  # warm top-lit lacquered wood sheen!
            elif y <= yt + 5:
                cv.set(x, y, rt[3] if x <= 20 else rt[2])
            elif y <= yb - 3:
                cv.set(x, y, wd[3])
            else:
                cv.set(x, y, wd[1])

    # Back cowhide rim peek at x=23..24 + decorative red-white waist cord & gold tassel on barrel
    cv.vline(23, 6, 15, cr[4])
    # Diagonal red-and-white decorative tension cords across drum barrel
    for cx, cy in [(15, 7), (16, 8), (17, 9), (18, 10), (19, 11), (20, 12), (21, 13)]:
        cv.set(cx, cy, wh[6] if cx % 2 == 0 else rd[4])
    for cx, cy in [(15, 13), (16, 12), (17, 11), (18, 10), (19, 9), (20, 8), (21, 7)]:
        cv.set(cx, cy, rd[3] if cx % 2 == 0 else wh[6])
    # Gold side ring & crimson tassel at barrel center (x=18, y=10..14)
    cv.set(18, 10, yl[5])
    cv.set(18, 11, yl[4])
    cv.vline(18, 12, 14, rd[3])

    # 2) Front-left 3/4 oval stretched cowhide drumhead (cx=11.5, cy=11.0, rx=3.8, ry=5.5 -> x=8..15, y=5..16)
    cv.ellipse_fill(11.5, 11.0, 3.8, 5.6, wd[0])
    cv.ellipse_fill(11.5, 11.0, 3.1, 4.8, cr[5])
    cv.ellipse_fill(11.2, 10.6, 2.3, 3.8, cr[6])
    # Ring of black iron byo tacks around cowhide perimeter
    for tx, ty in [(11, 6), (13, 7), (14, 10), (14, 13), (12, 15), (10, 15), (9, 13), (9, 9)]:
        cv.set(tx, ty, kr[1])
    # Crimson Tomoe / festival sun crest painted in center of drumhead (x=10..12, y=9..12)
    cv.set(11, 9, rd[3])
    cv.set(12, 10, rd[2])
    cv.set(11, 11, rd[3])
    cv.set(10, 10, rd[4])
    cv.set(11, 12, rd[3])

    # 3) Pair of pale wooden bachi drumsticks resting neatly on front-right of cart deck (x=19..25, y=18..19)
    cv.hline(20, 24, 18, cr[6])
    cv.hline(19, 23, 19, st[5])

    cv.save("jp-j04-taiko-cart-small")


# ---------------------------------------------------------------------------
# 9. jp-j04-festival-menu-bd (32x32, 2x2, Class B)
# Wooden A-frame Japanese festival menu easel displaying bold brush-painted
# crimson price strips and cute food doodles
# ---------------------------------------------------------------------------
def gen_festival_menu_bd() -> None:
    cv = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    gr = P["green"]
    cha = P["cha"]
    st = P["steel"]
    kr = P["kuro"]

    # Ground contact shadow linking front easel legs & angled back A-frame legs
    cv.rect(6, 26, 26, 30, kr[1])
    cv.hline(7, 25, 28, kr[0])

    # Class B 3/4 A-frame back support legs (offset higher y=20..26 & darker so A-frame depth reads instantly!)
    # Left back leg & brass folding stay bar
    cv.rect(9, 21, 10, 26, wd[1])
    cv.set(8, 24, yl[4])  # brass folding hinge arm between front and back leg
    # Right back leg & visible angled A-frame strut on right side (x=25..27)
    cv.line(25, 6, 27, 26, wd[1])
    cv.line(24, 6, 26, 26, wd[2])
    cv.set(25, 18, yl[4])  # side brass spreader chain/hinge!
    cv.set(26, 18, yl[3])

    # Front wooden easel legs extending below menu board (left x=6..7, right x=23..24, y=23..29)
    for lx in (6, 23):
        cv.vline(lx, 23, 29, cd[4])
        cv.vline(lx + 1, 23, 29, wd[2])
        cv.set(lx - 1, 23, wd[0])
        cv.hline(lx, lx + 1, 29, wd[0])

    # Main Class B wooden menu board frame (x=5..25, y=4..23)
    # Slim 2px 3/4 top cap bevel (y=4..5) — true Class B thin wooden sign frame (NOT a 5px brick block!)
    cv.hline(5, 25, 4, cd[5])
    cv.hline(5, 25, 5, wd[2])
    cv.vline(5, 4, 23, wd[0])
    cv.vline(6, 5, 22, wd[3])
    cv.vline(24, 5, 22, wd[2])
    cv.vline(25, 4, 23, wd[0])

    # Clip-on warm festival gooseneck lamp at top center (x=14..17, y=1..4)
    cv.hline(14, 17, 1, st[4])
    cv.hline(14, 17, 2, st[2])
    cv.hline(14, 17, 3, yl[5])
    cv.set(15, 3, wh[6])  # glowing warm bulb

    # Warm Japanese washi/cream menu board interior (x=7..23, y=6..21)
    cv.rect(7, 6, 23, 21, cr[5])
    # Warm top light gradient under lamp
    cv.hline(10, 20, 6, cr[6])

    # Bold crimson header banner across top of board ('祭 お品書き' motif, x=8..22, y=6..8)
    cv.rect(8, 6, 22, 8, rd[3])
    cv.hline(8, 22, 6, rd[4])
    # Crisp white brush title strokes on crimson header
    for wx in (10, 11, 13, 15, 16, 18, 20):
        cv.set(wx, 7, wh[6])
    cv.set(13, 8, cr[5])
    cv.set(18, 8, cr[5])

    # Three vertical Japanese festival tanzaku (短冊) brush-painted price strips on left (y=10..20)
    strips = [
        (8, wh[6], rd[3]),   # Strip 1: white paper with red border
        (12, yl[5], rd[3]),  # Strip 2: golden-yellow special strip
        (16, wh[6], bl[3]),  # Strip 3: white paper with cool-blue border (kakigori)
    ]
    for sx, c_paper, c_accent in strips:
        cv.rect(sx, 10, sx + 2, 20, c_paper)
        cv.hline(sx, sx + 2, 10, c_accent)
        # Vertical black ink brush characters (y=12..16)
        cv.set(sx + 1, 12, kr[1])
        cv.set(sx + 1, 13, kr[2])
        cv.set(sx + 1, 15, kr[1])
        cv.set(sx + 1, 16, kr[2])
        # Bold crimson '500' price mark at bottom of strip (y=18..19)
        cv.set(sx + 1, 18, rd[3])
        cv.set(sx + 1, 19, rd[2])
        cv.set(sx, 20, cr[3])

    # Cute hand-drawn festival food doodles on right column of board (x=20..22, y=10..20)!
    # Doodle 1 (top, y=10..12): Sauce-topped Takoyaki ball with green aonori
    cv.rect(20, 10, 22, 12, cha[5])
    cv.hline(20, 22, 10, wd[1])
    cv.set(21, 11, gr[4])
    # Doodle 2 (mid, y=14..16): Blue & strawberry Kakigori shaved-ice cup
    cv.hline(20, 22, 14, rd[4])
    cv.set(21, 13, wh[6])
    cv.hline(20, 22, 15, wh[6])
    cv.set(21, 16, bl[4])
    # Doodle 3 (bot, y=18..20): Glossy crimson Candy Apple on tiny stick
    cv.set(21, 17, wd[2])
    cv.rect(20, 18, 22, 20, rd[3])
    cv.set(20, 18, wh[6])

    # Projecting 3/4 bottom wooden chalk/flyer ledge across front of easel (x=4..25, y=22..23)
    cv.hline(4, 25, 22, cd[6])
    cv.hline(4, 25, 23, wd[2])
    cv.hline(5, 24, 24, wd[0])

    cv.save("jp-j04-festival-menu-bd")


# ---------------------------------------------------------------------------
# 10. jp-j04-water-tank-poly (32x16, 2x1, Class C)
# Practical Japanese food-stall supply cluster: two translucent white 20L
# plastic water jerrycans beside a blue wash basin
# ---------------------------------------------------------------------------
def gen_water_tank_poly() -> None:
    cv = Canvas(32, 16)
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    kr = P["kuro"]

    # Ground contact shadow across compact 32x16 footprint
    cv.rect(2, 13, 30, 15, kr[1])
    cv.hline(4, 18, 14, kr[0])
    cv.hline(20, 29, 14, kr[0])

    def draw_poly_tank_20l(x0: int, y0: int, cap_ramp: list[tuple[int, int, int, int]], has_spigot: bool) -> None:
        """Draw an 8x12 translucent milky-white 20L Japanese polyethylene jerrycan (ポリタンク)."""
        # Outer silhouette & molded plastic body (x0..x0+7, y0+2..y0+11)
        # Upper air space inside translucent white tank (y0+3..y0+6)
        cv.rect(x0, y0 + 3, x0 + 7, y0 + 6, cw[4])
        # Lower water-filled half refracting cool pale aqua through milky plastic (y0+7..y0+11)
        cv.rect(x0, y0 + 7, x0 + 7, y0 + 11, gl[6])
        cv.hline(x0 + 1, x0 + 6, y0 + 7, gl[5])  # visible internal water meniscus line!
        for y in range(y0 + 8, y0 + 11):
            cv.set(x0 + 1, y, cw[4])
            cv.set(x0 + 2, y, gl[6])
            cv.set(x0 + 5, y, cw[3])
            cv.set(x0 + 6, y, gl[5])

        # Molded horizontal reinforcement ribs across front face
        cv.hline(x0 + 1, x0 + 6, y0 + 5, cw[5])
        cv.hline(x0 + 1, x0 + 6, y0 + 9, cw[3])

        # Soft material-ramp outlines (coolwhite[0] / glass[2] — never black!)
        cv.vline(x0, y0 + 3, y0 + 11, cw[1])
        cv.vline(x0 + 7, y0 + 3, y0 + 11, cw[0])
        cv.hline(x0 + 1, x0 + 6, y0 + 11, cw[0])
        # Bright left-front vertical corner highlight
        cv.vline(x0 + 1, y0 + 3, y0 + 10, wh[6])

        # 3/4 molded top shoulder + integral plastic carry handle (y0+1..y0+3)
        cv.rect(x0 + 1, y0 + 1, x0 + 6, y0 + 2, wh[6])
        cv.hline(x0 + 1, x0 + 6, y0 + 3, wh[6])
        # Handle grip cutout hole in top center (x0+3..x0+4, y0+2)
        cv.set(x0 + 3, y0 + 2, cw[1])
        cv.set(x0 + 4, y0 + 2, cw[1])
        cv.hline(x0 + 2, x0 + 5, y0 + 1, cw[5])

        # Colored screw cap on spout neck (x0+1..x0+2, y0..y0+1) + tiny rear vent cap (x0+6, y0+1)
        cv.rect(x0 + 1, y0, x0 + 2, y0 + 1, cap_ramp[3])
        cv.set(x0 + 1, y0, cap_ramp[4])
        cv.set(x0 + 6, y0 + 1, cap_ramp[3])

        # Optional small red/white dispense tap cock near bottom-front
        if has_spigot:
            cv.set(x0 + 3, y0 + 10, wh[6])
            cv.set(x0 + 3, y0 + 9, rd[3])
            cv.set(x0 + 3, y0 + 11, cw[1])

    # Tank 2 (slightly further back at x=10..17, y=1..12, blue cap)
    draw_poly_tank_20l(10, 1, bl, has_spigot=False)
    # Tank 1 (1px forward at x=2..9, y=2..13, classic red cap + dispense spigot)
    draw_poly_tank_20l(2, 2, rd, has_spigot=True)

    # Sky-blue round plastic festival wash basin (タライ) on right (x=19..30, y=5..14)
    # Curved lower blue plastic bowl base (y=9..14)
    cv.ellipse_fill(24.5, 10.8, 5.4, 3.3, bl[1])
    cv.ellipse_fill(24.5, 10.2, 5.4, 3.0, bl[2])
    # Rolled 3/4 oval outer rim of blue wash basin (cx=24.5, cy=8.5, rx=5.8, ry=3.2 -> 12x7px top!)
    cv.ellipse_fill(24.5, 8.5, 5.8, 3.2, bl[4])
    cv.ellipse_fill(24.5, 8.2, 5.6, 2.9, bl[5])
    # Inner shaded basin wall + clear shimmering wash water inside
    cv.ellipse_fill(24.5, 8.6, 4.7, 2.2, bl[2])
    cv.ellipse_fill(24.5, 8.8, 4.3, 1.9, gl[5])
    cv.ellipse_fill(24.2, 8.8, 3.2, 1.3, tl[5])
    # Crisp water ripple highlights inside basin
    cv.set(22, 8, wh[6])
    cv.set(23, 8, wh[6])
    cv.set(26, 9, gl[6])
    # Clean white cotton festival hand-towel (手ぬぐい) folded neatly over front-left basin rim (x=20..22, y=9..12)
    cv.rect(20, 9, 21, 12, wh[6])
    cv.vline(22, 9, 11, cw[3])
    cv.set(20, 11, bl[4])  # classic blue tenugui stripe

    cv.save("jp-j04-water-tank-poly")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 248
    cell_h = 224
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b06 - Matsuri Food, Ice Tub & Yatai Props 10x 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 14 + (144 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 62, 76, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 96, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 96, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 146, 164, 255))

        # 1x corner thumbnail in bottom-right of card
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 114, 128, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ice_tub_ramune()
    gen_kakigori_sign_fl()
    gen_gas_tank_yatai()
    gen_folding_table_fd()
    gen_beer_keg_tap()
    gen_shaved_ice_cart()
    gen_candy_apple_rack()
    gen_taiko_cart_small()
    gen_festival_menu_bd()
    gen_water_tank_poly()
    build_preview_4x()
    print(f"Generated {len(ITEMS)} sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
