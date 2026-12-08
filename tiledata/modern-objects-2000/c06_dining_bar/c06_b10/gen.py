#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c06_b10
(식당 인테리어·대기석·소품·간판 10종)

Strict rules:
- 3/4 orthographic projection (zero trapezoid, zero isometric side walls)
- Form-Class physical depth (Class A deep top planes / ellipse caps; Class B slim upper frames; Class C round frame/leg depth offset)
- 100% locked to fable-city.json (pv=0), binary alpha 0 or 255 (av=0), #000000 0px
- Material-colored dark outlines and top-left warm directional lighting
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            r = int(hs[0:2], 16)
            g = int(hs[2:4], 16)
            b = int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append((r, g, b, 255))
        pal[name] = ramp
    return pal


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(x_self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            x_self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c06-waiting-bench-rst (48x32, Class A)
# Warm timber restaurant waiting bench beside a small clipboard podium
# ---------------------------------------------------------------------------
def draw_waiting_bench_rst() -> Path:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    st = P["steel"]
    kr = P["kuro"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    mp = P["maple"]

    # Ground contact shadows (offset down-right for top-left lighting)
    c.rect(3, 28, 32, 29, P["asphalt"][0])
    c.hline(4, 31, 30, P["pavement"][0])
    c.rect(35, 28, 46, 29, P["asphalt"][0])
    c.hline(36, 45, 30, P["pavement"][0])

    # --- LEFT: Warm Timber Waiting Bench (x: 2..31, y: 5..29) ---
    # Rear legs (slightly recessed & darker)
    c.rect(4, 22, 5, 27, kr[0])
    c.vline(4, 22, 26, kr[2])
    c.rect(28, 22, 29, 27, kr[0])
    c.vline(28, 22, 26, kr[2])

    # Backrest side upright posts (strict vertical, no trapezoid)
    for px0 in (2, 29):
        c.rect(px0, 5, px0 + 2, 16, dw[0])
        c.hline(px0, px0 + 2, 5, wd[1])
        c.set(px0 + 1, 6, cd[5])  # top cap highlight
        c.vline(px0 + 1, 7, 15, cd[4] if px0 == 2 else cd[3])

    # Backrest top timber rail (y: 5..10) + lower backrest slat (y: 11..14)
    c.rect(4, 5, 29, 6, wd[0])
    c.hline(5, 28, 6, cd[5])
    c.hline(5, 18, 6, cd[6])  # top-left warm sheen
    c.rect(5, 7, 28, 9, cd[4])
    c.hline(5, 28, 9, wd[3])
    c.hline(5, 28, 10, dw[1])
    for gx in (9, 16, 23):
        c.set(gx, 8, cd[3])
        c.set(gx + 1, 8, fw[3])

    # Second horizontal backrest slat (y: 11..14)
    c.hline(5, 28, 11, cd[5])
    c.rect(5, 12, 28, 13, cd[3])
    c.hline(5, 28, 14, dw[1])
    # Dark steel backrest support brackets visible in gap
    for bx in (7, 16, 25):
        c.vline(bx, 10, 15, kr[1])
        c.vline(bx + 1, 10, 15, kr[3])

    # Bench Seat (Class A furniture slab: 6px deep 3/4 top face y:15..20 + 1px front bevel y:21 + 2px front apron y:22..23)
    c.box_outline(2, 14, 31, 24, dw[0])
    # 6px flat 3/4 seat top composed of 3 warm oak planks
    c.hline(3, 30, 15, cd[4])
    c.hline(3, 30, 16, cd[3])
    c.hline(3, 30, 17, dw[2])  # plank seam 1
    c.hline(3, 30, 18, cd[5])
    c.hline(3, 30, 19, dw[2])  # plank seam 2
    c.hline(3, 30, 20, cd[5])

    # Top-left warm directional sheen + natural oak grain accents across seat planks
    c.hline(3, 18, 15, cd[5])
    c.hline(3, 21, 18, cd[6])
    c.hline(3, 23, 20, cd[6])
    for kx, ky in ((8, 16), (14, 18), (11, 20), (26, 16), (27, 20)):
        c.set(kx, ky, fw[3])
    # Countersunk brass joinery bolts near ends of planks
    for by in (16, 18, 20):
        c.set(4, by, wd[2])
        c.set(29, by, wd[2])

    # Small folded burgundy-leather waiting menu booklet resting flat on right side of bench (x: 20..25, y: 16..19)
    c.rect(20, 16, 25, 19, mp[1])
    c.rect(20, 16, 24, 18, mp[3])
    c.hline(21, 23, 17, cr[5])  # cream menu label strip on cover

    # 1px crisp front edge highlight (y: 21) + front timber apron (y: 22..23)
    c.hline(3, 30, 21, cr[4])
    c.hline(24, 30, 21, cd[5])
    c.hline(3, 30, 22, fw[2])
    c.hline(3, 30, 23, wd[2])

    # Front powder-coated dark steel bench legs & stretcher bar (y: 24..29)
    for lx in (3, 16, 28):
        w_leg = 1 if lx == 16 else 2
        c.rect(lx, 24, lx + w_leg, 29, kr[0])
        c.vline(lx + 1 if w_leg == 2 else lx, 24, 28, kr[3])
        if w_leg == 2:
            c.vline(lx, 24, 28, kr[2])
            c.hline(lx, lx + 2, 29, dw[1])
    c.hline(5, 28, 26, kr[2])
    c.hline(5, 28, 27, kr[0])

    # --- RIGHT: Small Waitlist Clipboard Podium (x: 34..45, y: 8..29) ---
    # Deep 8px 3/4 open top reading face (y: 8..15) + 2px front lip (y: 16..17) + shaft + 3/4 rectangular base
    c.box_outline(34, 8, 45, 18, dw[0])
    c.rect(35, 9, 44, 15, wd[4])
    c.hline(35, 44, 9, cd[5])
    c.vline(35, 9, 15, cd[5])

    # Waitlist paper clipboard resting on top face (x: 36..42, y: 9..15)
    c.rect(36, 10, 42, 15, wh[6])
    c.hline(36, 42, 15, cr[3])
    c.hline(38, 40, 9, st[5])  # silver clipboard clip
    c.set(39, 9, wh[6])
    # Customer waitlist written lines + red checkmarks
    c.hline(37, 41, 11, st[3])
    c.set(37, 11, rd[3])
    c.hline(37, 41, 13, st[3])
    c.set(37, 13, rd[3])
    c.hline(37, 39, 14, st[4])
    # Tiny brass pen tethered on right side of podium top
    c.vline(43, 11, 13, yl[4])
    c.set(43, 14, kr[1])

    # Podium front lip & eave shadow (y: 16..19)
    c.hline(35, 44, 16, cd[5])
    c.hline(35, 44, 17, wd[2])
    c.hline(36, 43, 19, dw[0])

    # Podium central wooden/steel pedestal column (x: 38..41, y: 19..24)
    c.rect(38, 19, 41, 24, dw[0])
    c.vline(39, 20, 24, cd[4])
    c.vline(40, 20, 24, wd[3])
    c.hline(38, 41, 24, yl[3])
    c.set(39, 24, yl[5])

    # Podium rectangular 3/4 plinth base (x: 35..44, y: 24..29)
    c.box_outline(35, 24, 44, 29, dw[0])
    c.rect(36, 25, 43, 26, cd[4])
    c.hline(36, 41, 25, cd[5])
    c.hline(36, 43, 27, cd[6])
    c.hline(36, 43, 28, wd[2])

    return c.save("mo2k-c06-waiting-bench-rst")


# ---------------------------------------------------------------------------
# 2. mo2k-c06-booth-divider-wd (32x48, Class B)
# Japanese/Korean vertical oak-slat restaurant booth privacy divider with warm subtle glow
# ---------------------------------------------------------------------------
def draw_booth_divider_wd() -> Path:
    c = Canvas(32, 48)
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    kr = P["kuro"]

    # Ground contact shadow
    c.rect(3, 45, 30, 46, P["asphalt"][0])
    c.hline(4, 29, 47, P["pavement"][0])

    # --- Upper Slim Oak-Slat Screen (Class B upper structure: x: 2..29, y: 3..31) ---
    c.box_outline(2, 3, 29, 9, dw[0])
    c.hline(3, 28, 4, cd[5])
    c.hline(3, 20, 4, cd[6])
    c.hline(3, 28, 5, cd[5])
    c.hline(3, 28, 6, cd[4])
    for gx in (8, 15, 23):
        c.set(gx, 5, fw[4])
    c.hline(3, 28, 7, cr[4])  # crisp 1px front edge
    c.hline(3, 28, 8, wd[3])  # front fascia

    # Outer left & right vertical oak frame posts (x: 3..5 and x: 26..28, y: 9..31)
    for px0, is_left in ((3, True), (26, False)):
        c.vline(px0 - 1 if is_left else px0 + 3, 9, 31, dw[0])
        c.vline(px0, 9, 31, cd[5] if is_left else cd[3])
        c.vline(px0 + 1, 9, 31, cd[4])
        c.vline(px0 + 2, 9, 31, wd[3] if is_left else wd[2])

    # Horizontal mid-tie joinery bar behind slats (y: 19..21, x: 6..25)
    c.hline(6, 25, 19, wd[1])
    c.hline(6, 25, 20, wd[3])
    c.hline(6, 25, 21, dw[0])

    # 6 Vertical Oak Slats (x = 7..8, 10..11, 13..14, 17..18, 20..21, 23..24; y: 9..31)
    slat_xs = [7, 10, 13, 17, 20, 23]
    for sx in slat_xs:
        for y in range(9, 32):
            if y == 9:
                c.set(sx, y, wd[2])
                c.set(sx + 1, y, wd[1])
            elif y >= 29:
                c.set(sx, y, yl[5])
                c.set(sx + 1, y, og[4])
            elif y >= 27:
                c.set(sx, y, cr[4])
                c.set(sx + 1, y, fw[5])
            elif y >= 25:
                c.set(sx, y, cd[6])
                c.set(sx + 1, y, cd[5])
            else:
                c.set(sx, y, cd[5])
                c.set(sx + 1, y, cd[3])
        # Subtle wood grain knot on alternating slats
        gy = 14 if (sx % 2 == 1) else 23
        c.set(sx, gy, cd[4])

    # Warm ambient glow pixels inside the lower slat gaps (y: 28..31)
    gap_xs = [6, 9, 12, 15, 16, 19, 22, 25]
    for gx in gap_xs:
        c.set(gx, 31, yl[5])
        c.set(gx, 30, yl[4])
        c.set(gx, 29, og[3])
        c.set(gx, 28, wd[3])

    # --- Lower Solid Booth Cabinet Plinth (Class B thick lower body: x: 2..29, y: 31..45) ---
    c.box_outline(2, 31, 29, 45, dw[0])
    c.rect(3, 31, 28, 35, cd[4])
    c.hline(3, 28, 31, cd[5])
    # Recessed warm amber LED light trough running along center of top ledge (x: 4..27, y: 32..34)
    c.box_outline(4, 32, 27, 34, wd[2])
    c.hline(5, 26, 32, yl[5])
    c.hline(8, 23, 32, cr[6])
    c.hline(5, 26, 33, og[4])
    c.hline(3, 28, 35, cd[5])
    c.hline(3, 28, 36, cr[5])  # 1px crisp front edge highlight
    c.hline(3, 28, 37, dw[2])  # eave shadow

    # Front timber wainscot body (y: 38..43) with two recessed architectural panels
    c.rect(3, 38, 28, 43, cd[3])
    for p0, p1 in ((5, 14), (17, 26)):
        c.hline(p0, p1, 38, dw[2])
        c.vline(p0, 38, 42, dw[2])
        c.rect(p0 + 1, 39, p1 - 1, 41, wd[3])
        c.set(p0 + 3, 40, fw[2])
        c.set(p1 - 3, 40, cd[2])
        c.hline(p0 + 1, p1, 42, cd[4])
        c.vline(p1, 39, 42, cd[4])

    # Dark stone/rubber restaurant kickplate plinth at floor (y: 44)
    c.hline(3, 28, 44, kr[2])
    c.hline(3, 14, 44, kr[3])

    return c.save("mo2k-c06-booth-divider-wd")


# ---------------------------------------------------------------------------
# 3. mo2k-c06-condiment-caddy (16x16, Class A)
# Compact wooden table caddy holding soy sauce, vinegar, chili flakes, toothpicks, and napkin holder
# ---------------------------------------------------------------------------
def draw_condiment_caddy() -> Path:
    c = Canvas(16, 16)
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    rd = P["red"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gn = P["green"]
    cr = P["cream"]

    # Tabletop contact shadow
    c.hline(2, 14, 14, P["asphalt"][0])
    c.set(14, 13, P["asphalt"][0])
    c.hline(3, 14, 15, P["pavement"][0])

    # 1) Rear-left: Upright chopsticks & stainless spoon stand (x: 2..5, y: 1..7)
    c.vline(2, 1, 5, cd[5])   # oak chopstick
    c.vline(3, 1, 5, cr[5])   # birch chopstick
    c.set(4, 1, wh[6])        # stainless spoon head highlight
    c.set(5, 1, st[4])
    c.set(4, 2, cw[5])
    c.set(5, 2, st[3])
    c.vline(4, 3, 5, st[4])   # spoon stem

    # 2) Rear-right: Crisp folded white paper napkins standing in napkin slot (x: 10..13, y: 2..7)
    c.box_outline(10, 2, 14, 7, cw[1])
    c.rect(11, 3, 13, 6, wh[6])
    c.hline(11, 13, 4, cw[4])  # napkin fold crease
    c.vline(13, 3, 6, cw[4])

    # Caddy 3/4 wooden box frame (x: 1..14, y: 5..13; open top compartment y: 5..9 = 5px deep!)
    c.hline(2, 9, 4, dw[0])
    c.hline(2, 9, 5, cd[4])   # back wooden rim
    c.vline(1, 5, 13, dw[0])
    c.vline(14, 5, 13, dw[0])
    c.vline(2, 5, 9, cd[5])   # left wooden rim top
    c.vline(13, 6, 9, cd[4])  # right wooden rim top
    c.rect(3, 6, 12, 8, dw[2])

    # 3) Soy sauce bottle (x: 3..5, y: 4..8) — iconic red pour cap + rich dark brewer's soy + warm band label
    c.hline(3, 5, 4, rd[4])
    c.set(3, 4, rd[5])
    c.set(4, 3, rd[3])        # spout nozzle
    c.hline(3, 5, 5, cw[5])   # glass neck
    c.rect(3, 6, 5, 8, wd[1]) # dark amber-brown soy sauce (smooth, no eyeball dot!)
    c.vline(3, 6, 8, wd[3])   # left glass sheen
    c.hline(3, 4, 7, cr[5])   # clean 2px horizontal band label

    # 4) Vinegar cruet (x: 6..8, y: 4..8) — green cap + pale golden vinegar
    c.hline(6, 7, 4, gn[4])
    c.set(6, 4, gn[5])
    c.hline(6, 8, 5, wh[6])
    c.rect(6, 6, 8, 8, yl[4])
    c.vline(6, 6, 8, cr[6])
    c.vline(8, 6, 8, yl[2])

    # 5) Chili flakes (gochugaru) shaker + birch toothpicks (x: 9..12, y: 5..8)
    c.hline(9, 10, 5, st[5])  # silver shaker top
    c.rect(9, 6, 10, 8, rd[3])
    c.set(9, 6, rd[4])
    c.hline(11, 12, 6, cr[6]) # toothpick tips
    c.rect(11, 7, 12, 8, yl[3])

    # Front wooden wall of caddy (y: 9..13: 1px bright oak front lip + 3px warm oak front face + dark wood base)
    c.hline(2, 13, 9, cd[6])
    c.hline(10, 13, 9, cd[5])
    c.rect(2, 10, 13, 12, cd[4])
    c.hline(2, 13, 12, wd[3])
    # Clean finger-grip routing groove / wood grain on front face
    c.hline(6, 9, 11, fw[3])
    c.set(3, 10, cd[5])
    c.hline(1, 14, 13, dw[0])

    return c.save("mo2k-c06-condiment-caddy")


# ---------------------------------------------------------------------------
# 4. mo2k-c06-water-pitcher-set (16x16, Class A)
# Chilled condensation-beaded Korean barley-tea water pitcher + stainless cup stack
# ---------------------------------------------------------------------------
def draw_water_pitcher_set() -> Path:
    c = Canvas(16, 16)
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    og = P["orange"]
    yl = P["yellow"]
    rt = P["rooftile"]

    # Tabletop contact shadow
    c.hline(3, 14, 14, P["asphalt"][0])
    c.hline(4, 14, 15, P["pavement"][0])

    # --- LEFT: Chilled Polycarbonate Barley-Tea Pitcher (x: 1..10, y: 1..14) ---
    # Clear polycarbonate handle on left (x: 1..2, y: 4..10)
    c.vline(1, 4, 10, gl[1])
    c.set(2, 4, gl[1])
    c.set(2, 10, gl[1])
    c.vline(2, 5, 9, cw[5])
    c.set(2, 7, TRANSPARENT)  # open handle loop
    c.set(2, 8, TRANSPARENT)

    # 4px tall 3/4 elliptical restaurant flip-top lid cap (y: 1..4)
    c.hline(4, 8, 1, cw[0])
    c.set(3, 2, cw[0])
    c.set(9, 2, cw[0])
    c.hline(4, 8, 2, wh[6])
    c.hline(4, 8, 3, cw[4])
    c.set(3, 3, cw[1])
    c.set(9, 3, wh[5])        # pour spout lip
    c.set(10, 2, cw[0])
    c.set(10, 3, cw[0])
    c.hline(4, 8, 4, cw[2])   # front ellipse rim of lid
    c.set(6, 2, cw[3])        # flip-hatch seam

    # Pitcher cylinder walls & chilled frost headspace (y: 5..6)
    c.vline(3, 4, 13, gl[1])
    c.vline(9, 4, 13, gl[1])
    c.hline(4, 8, 5, cw[4])
    c.set(4, 5, wh[6])
    c.hline(4, 8, 6, yl[4])
    c.set(4, 6, yl[5])

    # Roasted golden-amber Korean barley tea (보리차) body (y: 7..12)
    for y in range(7, 13):
        c.set(4, y, yl[4])
        c.set(5, y, og[4])
        c.set(6, y, og[3])
        c.set(7, y, rt[4])
        c.set(8, y, og[1])

    # Crisp vertical specular highlight + chilled condensation water beads
    c.vline(4, 5, 11, wh[6])
    c.set(4, 9, cw[4])
    c.set(6, 8, cw[5])
    c.set(7, 10, gl[6])
    c.set(5, 11, cw[5])
    c.set(8, 7, gl[5])

    # Thick clear polycarbonate base ring (y: 13..14)
    c.hline(4, 8, 13, cw[4])
    c.set(4, 13, wh[6])
    c.hline(4, 8, 14, gl[0])

    # --- RIGHT: Neat Stack of 3 Brushed Stainless Korean Water Cups (x: 10..14, y: 6..14) ---
    c.hline(11, 13, 6, st[1])
    c.set(10, 7, st[1])
    c.set(14, 7, st[0])
    c.hline(11, 13, 7, st[2])  # inner stainless cup hollow
    c.set(13, 7, st[1])
    c.hline(11, 13, 8, wh[6])  # gleaming front elliptical cup rim
    c.set(13, 8, st[5])

    c.vline(10, 8, 13, st[1])
    c.vline(14, 8, 13, st[0])
    for y in range(9, 14):
        c.set(11, y, wh[6] if y in (9, 11) else cw[5])
        c.set(12, y, st[5])
        c.set(13, y, st[3])
    # Stacked cup ridges at y=10 and y=12
    c.hline(11, 13, 10, st[2])
    c.set(11, 10, st[5])
    c.hline(11, 13, 12, st[2])
    c.set(11, 12, st[5])
    c.hline(11, 13, 14, st[0])

    return c.save("mo2k-c06-water-pitcher-set")


# ---------------------------------------------------------------------------
# 5. mo2k-c06-highchair-rest (16x32, Class C)
# Classic wooden restaurant toddler booster highchair with safety strap
# ---------------------------------------------------------------------------
def draw_highchair_rest() -> Path:
    c = Canvas(16, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    st = P["steel"]
    cr = P["cream"]
    nv = P["navy"]

    # Ground shadow connecting rear legs (y: 26) and flared front legs (y: 29)
    c.rect(2, 27, 14, 29, P["asphalt"][0])
    c.hline(3, 14, 30, P["pavement"][0])

    # --- Backrest (x: 3..12, y: 3..11) ---
    c.hline(4, 11, 3, dw[0])
    c.hline(4, 11, 4, cd[6])   # 3/4 top edge of crest rail
    c.set(3, 4, dw[0])
    c.set(12, 4, dw[0])
    c.hline(4, 11, 5, cd[4])
    c.hline(4, 11, 6, wd[2])
    c.vline(3, 5, 11, dw[0])
    c.vline(4, 5, 11, cd[5])
    c.vline(11, 5, 11, cd[3])
    c.vline(12, 5, 11, dw[0])
    for spx in (6, 9):
        c.vline(spx, 7, 11, cd[4])
        c.set(spx, 7, wd[2])

    # --- Wrap-Around Toddler Feeding Tray (x: 2..13, y: 11..16) ---
    # 4px deep 3/4 tray top face (y: 12..15) with raised lip & sunken dish recess + 1px front face (y: 16)
    c.box_outline(2, 11, 13, 16, dw[0])
    c.rect(3, 12, 12, 15, cd[5])
    c.hline(4, 11, 13, wd[3])
    c.hline(4, 11, 14, cd[4])
    c.hline(3, 12, 12, cd[6])
    c.vline(3, 12, 15, cd[6])
    c.hline(3, 12, 15, cr[4])
    c.hline(3, 12, 16, wd[3])

    # --- Toddler Seat & T-Bar Crotch Safety Strap (y: 17..20, x: 3..12) ---
    c.rect(4, 17, 11, 19, cd[3])
    c.hline(4, 11, 17, dw[1])
    c.hline(4, 11, 19, cd[5])
    c.hline(4, 11, 20, dw[0])
    # Dark safety harness T-strap & waist belt + silver buckle
    c.hline(5, 10, 18, nv[1])
    c.vline(7, 17, 20, kr[1])
    c.vline(8, 17, 20, kr[2])
    c.set(7, 18, st[5])
    c.set(8, 18, st[4])

    # --- Wide-Stance Anti-Tip A-Frame Wooden Legs with 3/4 Depth Offset (y: 17..29) ---
    # Rear legs (recessed inward x: 4..5 & 10..11, ending higher at y: 26, darker wood)
    c.vline(4, 21, 26, dw[1])
    c.vline(5, 21, 26, wd[2])
    c.vline(10, 21, 26, wd[2])
    c.vline(11, 21, 26, dw[1])

    # Front left leg: slight classic highchair A-flare (x: 2..3 for y:17..23 -> x: 1..2 for y:24..29)
    c.rect(2, 17, 3, 23, dw[0])
    c.vline(3, 17, 23, cd[5])
    c.rect(1, 23, 2, 29, dw[0])
    c.vline(2, 23, 28, cd[5])
    c.set(3, 24, dw[0])

    # Front right leg: symmetric A-flare (x: 12..13 for y:17..23 -> x: 13..14 for y:24..29)
    c.rect(12, 17, 13, 23, dw[0])
    c.vline(12, 17, 23, cd[4])
    c.rect(13, 23, 14, 29, dw[0])
    c.vline(13, 23, 28, cd[4])
    c.set(12, 24, dw[0])

    # Toddler footrest step bar across front legs (y: 23..24, x: 3..12)
    c.hline(3, 12, 23, cd[5])
    c.hline(3, 12, 24, wd[2])

    return c.save("mo2k-c06-highchair-rest")


# ---------------------------------------------------------------------------
# 6. mo2k-c06-wine-cork-jar (16x32, Class C)
# Tall decorative glass apothecary cylinder packed full of vintage stamped wine corks
# ---------------------------------------------------------------------------
def draw_wine_cork_jar() -> Path:
    c = Canvas(16, 32)
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    cd = P["cedar"]
    sw = P["straw"]
    cr = P["cream"]
    sl = P["soil"]
    mp = P["maple"]
    wd = P["wood"]

    # Ground shadow
    c.hline(3, 13, 29, P["asphalt"][0])
    c.hline(4, 14, 30, P["pavement"][0])

    # --- Top Glass Apothecary Finial Knob (x: 6..9, y: 1..4) ---
    c.hline(7, 8, 1, gl[2])
    c.rect(6, 2, 9, 3, gl[5])
    c.set(6, 2, gl[2])
    c.set(9, 2, gl[2])
    c.set(7, 2, wh[6])
    c.hline(7, 8, 4, gl[3])

    # --- 5px Tall 3/4 Elliptical Glass Lid Cap (x: 3..12, y: 4..8) ---
    c.hline(5, 10, 4, gl[2])
    c.hline(4, 11, 5, cw[5])
    c.hline(5, 8, 5, wh[6])
    c.hline(3, 12, 6, gl[5])
    c.set(3, 6, gl[1])
    c.set(12, 6, gl[1])
    c.hline(3, 12, 7, cw[4])
    c.set(3, 7, gl[1])
    c.set(12, 7, gl[1])
    c.hline(4, 11, 8, gl[3])

    # Recessed glass neck collar (y: 9)
    c.hline(4, 11, 9, gl[2])
    c.set(5, 9, cw[5])

    # --- Tall Cylindrical Glass Jar Body (x: 2..13, y: 10..28) ---
    c.vline(2, 11, 27, gl[1])
    c.vline(13, 11, 27, gl[0])
    c.set(3, 10, gl[2])
    c.set(12, 10, gl[1])
    c.hline(4, 11, 10, gl[4])
    c.hline(3, 12, 11, gl[3])

    # Cohesive warm cork shadow bed inside cylinder
    c.rect(3, 12, 12, 26, wd[2])

    # Clean, readable 4px × 2px vintage wine cork cylinders stacked organically inside
    corks = [
        # (x, y, w, body_col, hi_col, stain_end)  stain_end: 'R', 'L', or None
        (4, 12, 4, cd[4], cd[6], "R"),
        (9, 12, 3, sw[4], cr[5], None),
        (3, 14, 4, cr[4], cr[5], None),
        (8, 14, 4, cd[3], cd[5], "L"),
        (4, 16, 4, sw[3], sw[5], None),
        (9, 16, 3, cd[4], cd[5], "R"),
        (3, 18, 3, sl[4], cd[5], None),
        (7, 18, 5, cr[3], cr[5], "R"),
        (4, 20, 4, cd[4], cd[6], "L"),
        (9, 20, 3, sw[3], sw[4], None),
        (3, 22, 4, sw[4], cr[5], None),
        (8, 22, 4, cd[3], cd[5], "R"),
        (4, 24, 4, cr[4], cr[5], None),
        (9, 24, 3, sl[4], cd[4], "L"),
        (4, 26, 4, cd[3], cd[5], None),
        (9, 26, 3, sw[3], sw[4], None),
    ]
    for cx0, cy0, cw_len, bcol, hcol, stain in corks:
        for dx in range(cw_len):
            px = cx0 + dx
            if 3 <= px <= 12:
                c.set(px, cy0, hcol)
                if cy0 + 1 <= 26:
                    c.set(px, cy0 + 1, bcol)
        if stain == "L" and 3 <= cx0 <= 12:
            c.set(cx0, cy0, mp[4])
            if cy0 + 1 <= 26:
                c.set(cx0, cy0 + 1, mp[3])
        elif stain == "R" and 3 <= cx0 + cw_len - 1 <= 12:
            c.set(cx0 + cw_len - 1, cy0, mp[3])
            if cy0 + 1 <= 26:
                c.set(cx0 + cw_len - 1, cy0 + 1, mp[2])

    # Smooth translucent glass specular reflection strip on left & cool refraction on right
    for y in range(11, 27):
        c.set(3, y, cw[5] if y % 6 != 0 else gl[5])
        if y in (12, 13, 14, 18, 19, 20, 24, 25):
            c.set(4, y, wh[6])
        c.set(12, y, gl[3])

    # Thick heavy clear glass base disc (y: 27..29)
    c.hline(3, 12, 27, cw[4])
    c.hline(4, 8, 27, wh[6])
    c.hline(3, 12, 28, gl[3])
    c.set(2, 27, gl[1])
    c.set(13, 27, gl[0])
    c.hline(3, 12, 29, gl[0])

    return c.save("mo2k-c06-wine-cork-jar")


# ---------------------------------------------------------------------------
# 7. mo2k-c06-chalk-special-bd (32x32, Class B)
# Rustic wooden framed wall chalkboard displaying 'TODAY SPECIAL' dish sketch and prices (Class B slim!)
# ---------------------------------------------------------------------------
def draw_chalk_special_bd() -> Path:
    c = Canvas(32, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    gn = P["green"]
    pk = P["pink"]
    cr = P["cream"]

    # Subtle wall drop shadow (bottom & right 1px)
    c.hline(3, 30, 30, P["ink"][0])
    c.vline(30, 4, 30, P["ink"][0])

    # --- Rustic Timber Frame (Class B slim wall-mounted board: x: 2..29, y: 2..29) ---
    c.hline(2, 29, 2, dw[0])
    c.hline(3, 28, 3, cd[6])  # slim 1px 3/4 top edge plane (Class B slim!)
    c.vline(2, 2, 29, dw[0])
    c.vline(29, 2, 29, dw[0])

    # Front rustic wooden frame molding
    c.rect(3, 4, 28, 5, cd[4])
    c.hline(3, 24, 4, cd[5])
    c.rect(3, 6, 4, 26, cd[4])
    c.vline(3, 6, 25, cd[5])
    c.rect(27, 6, 28, 26, wd[3])
    c.vline(27, 6, 25, cd[3])

    for gx, gy in ((10, 4), (19, 5), (3, 13), (4, 21), (27, 11), (28, 19)):
        c.set(gx, gy, wd[2])
    for bx, by in ((3, 4), (28, 4), (3, 26), (28, 26)):
        c.set(bx, by, yl[4])

    c.hline(5, 26, 6, kr[0])
    c.vline(5, 6, 25, kr[0])

    # --- Matte Slate Chalkboard Surface (x: 6..26, y: 7..25) ---
    c.rect(6, 7, 26, 25, kr[1])
    for sx, sy in ((8, 9), (14, 8), (21, 10), (9, 18), (19, 17), (15, 23), (23, 22)):
        c.set(sx, sy, kr[2])
        c.set(sx + 1, sy, kr[2])

    # Top Banner: 'TODAY SPECIAL' chalk header (y: 8..9)
    c.set(7, 8, yl[4])
    c.set(7, 9, yl[3])
    c.set(25, 8, yl[4])
    c.set(25, 9, yl[3])
    for x in (8, 10, 11, 13, 15):
        c.set(x, 8, wh[6])
    for x in (8, 10, 12, 13, 14, 15):
        c.set(x, 9, cr[5])
    for x in (17, 19, 20, 22, 24):
        c.set(x, 8, yl[5])
    for x in (17, 18, 19, 21, 22, 23, 24):
        c.set(x, 9, yl[4])
    for x in range(7, 26, 2):
        c.set(x, 11, cw[3])

    # Left Side Chalk Art: Steaming Chef's Dish Sketch (x: 7..15, y: 13..23)
    c.set(9, 14, cw[4])
    c.set(10, 13, wh[5])
    c.set(12, 14, cw[4])
    c.set(13, 13, wh[5])
    c.hline(9, 13, 16, cw[4])
    c.hline(8, 14, 17, wh[6])
    c.rect(7, 18, 15, 21, kr[2])
    c.vline(7, 18, 21, wh[5])
    c.vline(15, 18, 21, cw[4])
    c.hline(8, 14, 22, wh[6])
    c.hline(9, 13, 23, cw[3])
    c.rect(9, 18, 13, 20, og[4])
    c.hline(9, 12, 18, rd[4])
    c.set(10, 19, yl[5])
    c.set(13, 20, gn[4])
    c.set(14, 19, gn[5])
    c.set(8, 20, yl[4])

    # Right Side Chalk Menu Items & Prices (x: 17..25, y: 13..24)
    c.set(17, 13, pk[4])
    c.hline(19, 22, 13, wh[5])
    c.hline(24, 25, 13, yl[5])
    c.hline(19, 21, 14, cw[3])

    c.set(17, 17, gn[4])
    c.hline(19, 22, 17, wh[5])
    c.hline(24, 25, 17, yl[5])
    c.hline(19, 20, 18, cw[3])

    c.set(17, 21, og[4])
    c.hline(19, 22, 21, wh[5])
    c.hline(24, 25, 21, yl[5])
    c.hline(21, 24, 24, pk[4])

    # Protruding Bottom Wooden Chalk Tray Ledge (y: 26..29) + colorful chalk sticks & eraser
    c.hline(3, 28, 26, cd[6])
    c.hline(3, 28, 27, cd[4])
    c.hline(3, 28, 28, wd[2])
    c.hline(2, 29, 29, dw[0])
    c.hline(8, 10, 25, wh[6])
    c.hline(12, 13, 25, yl[5])
    c.set(15, 25, pk[4])
    c.hline(20, 23, 24, cd[5])
    c.hline(20, 23, 25, kr[4])

    return c.save("mo2k-c06-chalk-special-bd")


# ---------------------------------------------------------------------------
# 8. mo2k-c06-coat-stand-bistro (16x48, Class C)
# Classic curved brass bistro coat-and-hat tree stand near restaurant entrance
# ---------------------------------------------------------------------------
def draw_coat_stand_bistro() -> Path:
    c = Canvas(16, 48)
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    wd = P["wood"]
    dw = P["darkwood"]

    # Ground shadow under 4-leg scrolled bistro footprint (rear legs higher y:42, front legs lower y:45)
    c.ellipse_fill(7.8, 44.8, 5.8, 1.8, P["asphalt"][0])
    c.hline(4, 12, 46, P["pavement"][0])

    # Helper to draw a bright brass pixel with dark bronze outline underneath/around where empty
    def put_brass(pts: list[tuple[int, int, tuple[int, int, int, int]]]) -> None:
        # First pass: dark bronze 4-neighbor contour for crisp contrast on any floor
        for x, y, _ in pts:
            for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= ox < c.w and 0 <= oy < c.h and c.get(ox, oy)[3] == 0:
                    c.set(ox, oy, dw[0])
        # Second pass: gleaming brass core pixels
        for x, y, col in pts:
            c.set(x, y, col)

    # --- Central Tall Turned Brass Column (x: 7..8, y: 3..41) ---
    for y in range(3, 42):
        c.set(6, y, dw[0])
        c.set(7, y, yl[5] if y % 7 not in (0, 1) else cr[6])
        c.set(8, y, yl[3])
        c.set(9, y, dw[0])

    # Top Turned Brass Acorn Finial (y: 1..4)
    c.hline(7, 8, 1, dw[0])
    c.set(7, 2, cr[6])
    c.set(8, 2, yl[4])
    c.set(6, 2, dw[0])
    c.set(9, 2, dw[0])
    c.hline(6, 9, 3, yl[4])
    c.set(7, 3, cr[6])
    c.set(5, 3, dw[0])
    c.set(10, 3, dw[0])

    # --- Symmetrical Thonet Curved Brass S-Hook Crown (y: 4..15, x: 1..14) ---
    crown_hooks: list[tuple[int, int, tuple[int, int, int, int]]] = [
        # Left upper sweeping hat hook + turned ball finial at (2, 4)
        (6, 7, yl[5]), (5, 6, yl[5]), (4, 5, cr[6]), (3, 4, cr[6]), (2, 4, cr[6]), (2, 5, yl[4]),
        # Left lower curved coat prong + ball tip at (3, 11)
        (6, 10, yl[4]), (5, 11, yl[5]), (4, 12, yl[4]), (3, 11, cr[6]),
        # Right upper sweeping hat hook + turned ball finial at (13, 4)
        (9, 7, yl[4]), (10, 6, yl[4]), (11, 5, yl[5]), (12, 4, yl[5]), (13, 4, cr[6]), (13, 5, yl[3]),
        # Right lower curved coat prong + ball tip at (12, 11)
        (9, 10, yl[3]), (10, 11, yl[4]), (11, 12, yl[3]), (12, 11, yl[5]),
        # Foreshortened front-left & front-right hooks with bright ball tips
        (5, 8, cr[6]), (10, 8, yl[5]),
    ]
    put_brass(crown_hooks)

    # Brass binding collar ring at crown junction (y: 8..9, x: 6..9)
    c.hline(6, 9, 8, cr[6])
    c.hline(6, 9, 9, og[2])

    # Mid-column decorative turned brass torus collar (y: 19..20)
    put_brass([(6, 19, cr[6]), (7, 19, cr[6]), (8, 19, yl[5]), (9, 19, yl[3]),
               (6, 20, yl[3]), (7, 20, yl[4]), (8, 20, og[2]), (9, 20, og[1])])

    # --- 3/4 Elliptical Brass Umbrella-Holder Ring (y: 27..31, x: 3..12) ---
    # Back half of ellipse (y: 27..28)
    back_ring = [
        (5, 27, yl[2]), (6, 27, yl[3]), (9, 27, yl[2]), (10, 27, og[2]),
        (4, 28, yl[3]), (11, 28, og[2]),
    ]
    put_brass(back_ring)
    # Re-assert central brass pole passing IN FRONT of back arc at y: 26..29
    for y in range(26, 30):
        c.set(7, y, yl[5])
        c.set(8, y, yl[3])
    # Front gleaming half of 3/4 elliptical umbrella ring passing IN FRONT of pole (y: 29..31)
    front_ring = [
        (3, 29, yl[5]), (12, 29, yl[3]),
        (4, 30, yl[5]), (11, 30, yl[4]),
        (5, 31, yl[5]), (6, 31, cr[6]), (7, 31, cr[6]), (8, 31, yl[5]), (9, 31, yl[4]), (10, 31, yl[3]),
    ]
    put_brass(front_ring)

    # --- 4-Way Arched Bistro Scroll Legs + Drip Pan Ring (y: 37..45) ---
    # Rear legs (ending higher at y: 42, darker warm bronze for 3/4 depth offset!)
    rear_legs = [
        (5, 39, yl[2]), (4, 40, og[2]), (3, 41, og[2]), (3, 42, yl[2]),
        (10, 39, og[2]), (11, 40, og[1]), (12, 41, og[1]), (12, 42, og[2]),
    ]
    put_brass(rear_legs)

    # Circular 3/4 brass drip-tray ring nestled above feet (y: 40..41, x: 5..10)
    drip_ring = [
        (6, 40, yl[4]), (7, 40, yl[5]), (8, 40, yl[4]), (9, 40, yl[3]),
        (5, 41, yl[4]), (6, 41, yl[3]), (7, 41, og[2]), (8, 41, og[2]), (9, 41, og[1]), (10, 41, og[2]),
    ]
    put_brass(drip_ring)

    # Front sweeping scrolled brass legs (arching down to y: 45!)
    front_legs = [
        # Front-left arched scroll leg
        (6, 37, yl[5]), (5, 38, yl[5]), (4, 40, cr[6]), (3, 42, yl[5]), (2, 44, cr[6]), (3, 45, yl[4]),
        # Front-right arched scroll leg
        (9, 37, yl[4]), (10, 38, yl[4]), (11, 40, yl[5]), (12, 42, yl[4]), (13, 44, yl[5]), (12, 45, yl[3]),
    ]
    put_brass(front_legs)

    return c.save("mo2k-c06-coat-stand-bistro")


# ---------------------------------------------------------------------------
# 9. mo2k-c06-hanging-lamps-bar (48x32, Class C)
# Three matte-black enamel dome industrial pendant lamps glowing warm amber
# ---------------------------------------------------------------------------
def draw_hanging_lamps_bar() -> Path:
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    wh = P["white"]
    wd = P["wood"]

    # --- Top Ceiling Mounting Canopy Track (x: 4..43, y: 1..5) ---
    c.box_outline(4, 1, 43, 5, kr[0])
    c.hline(5, 42, 2, kr[3])
    c.hline(5, 28, 2, kr[4])
    c.hline(5, 42, 3, kr[4])
    c.hline(5, 42, 4, kr[1])
    # Mounting screw rivets on ceiling canopy
    for rx in (7, 24, 40):
        c.set(rx, 3, st[4])

    # Three suspended industrial dome lamps centered at x = 9, 24, 39
    centers = [9, 24, 39]

    for cx in centers:
        # Brass cord-grip bushing under canopy bar (y: 5..6)
        c.hline(cx - 1, cx + 1, 5, yl[3])
        c.set(cx, 5, yl[5])
        c.set(cx, 6, og[2])

        # Braided matte-black suspension cord hanging cleanly in mid-air (y: 7..16)
        for y in range(7, 17):
            c.set(cx - 1, y, kr[0])
            c.set(cx, y, kr[3] if y % 2 == 0 else kr[1])

        # Vintage turned-brass socket gallery neck (y: 16..19)
        c.hline(cx - 1, cx + 1, 16, yl[4])
        c.set(cx - 1, 16, cr[5])
        c.rect(cx - 2, 17, cx + 2, 18, yl[3])
        c.vline(cx - 1, 17, 18, yl[5])
        c.vline(cx + 2, 17, 18, wd[1])
        c.hline(cx - 2, cx + 2, 19, kr[0])

        # --- Matte-Black Enamel Industrial Barn/Dome Shade (x: cx-7 .. cx+7, y: 20..28) ---
        dome_spans = [
            (20, 3),
            (21, 5),
            (22, 6),
            (23, 6),
            (24, 7),
            (25, 7),
        ]
        for dy, hw in dome_spans:
            for dx in range(-hw, hw + 1):
                px = cx + dx
                if abs(dx) == hw:
                    col = kr[0]
                elif dy == 20:
                    col = kr[4] if dx <= 0 else kr[2]
                elif dx <= -hw + 2:
                    col = kr[4] if dy <= 23 else kr[3]
                elif dx <= 0:
                    col = kr[3] if dy <= 22 else kr[2]
                elif dx <= 3:
                    col = kr[2] if dy <= 21 else kr[1]
                else:
                    col = kr[1]
                c.set(px, dy, col)
        # Matte enamel specular curve on upper-left dome shoulder
        c.set(cx - 3, 21, kr[5])
        c.set(cx - 4, 22, kr[5])
        c.set(cx - 4, 23, st[4])

        # Rolled matte-black outer lip + warm golden-amber enameled inner reflector ellipse (y: 25..29)
        c.hline(cx - 6, cx + 6, 25, kr[3])
        c.set(cx - 7, 25, kr[0])
        c.set(cx + 7, 25, kr[0])
        c.set(cx - 7, 26, kr[0])
        c.set(cx + 7, 26, kr[0])
        c.set(cx - 6, 27, kr[1])
        c.set(cx + 6, 27, kr[1])
        c.set(cx - 5, 28, kr[0])
        c.set(cx + 5, 28, kr[0])

        # Glowing warm amber reflector bowl inside underside of dome (3/4 ellipse y: 26..28)
        c.hline(cx - 6, cx + 6, 26, og[3])
        c.hline(cx - 4, cx + 4, 26, yl[4])
        c.hline(cx - 5, cx + 5, 27, yl[4])
        c.hline(cx - 3, cx + 3, 27, yl[5])
        c.hline(cx - 4, cx + 4, 28, og[3])
        c.hline(cx - 2, cx + 2, 28, yl[4])

        # Glowing warm vintage Edison bulb peeking from center of dome mouth (y: 27..30)
        c.rect(cx - 1, 27, cx + 1, 29, yl[5])
        c.set(cx, 27, wh[6])     # bright incandescent filament core
        c.set(cx, 28, cr[6])
        c.set(cx - 1, 29, og[4])
        c.set(cx + 1, 29, og[4])
        c.set(cx, 30, og[3])     # warm amber bulb tip

    return c.save("mo2k-c06-hanging-lamps-bar")


# ---------------------------------------------------------------------------
# 10. mo2k-c06-cashier-tip-mint (16x16, Class A)
# Tiny restaurant checkout tray with crystal bowl of green mints, business card holder, and toothpick box
# ---------------------------------------------------------------------------
def draw_cashier_tip_mint() -> Path:
    c = Canvas(16, 16)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    gn = P["green"]
    tl = P["teal"]
    yl = P["yellow"]
    cr = P["cream"]
    rd = P["red"]
    nv = P["navy"]

    # Tabletop contact shadow
    c.hline(2, 14, 14, P["asphalt"][0])
    c.set(14, 13, P["asphalt"][0])
    c.hline(3, 14, 15, P["pavement"][0])

    # --- Dark Walnut 3/4 Checkout Valet Tray Base (x: 1..14, y: 5..13) ---
    c.box_outline(1, 5, 14, 13, dw[0])
    c.hline(2, 13, 5, cd[4])
    c.vline(2, 5, 11, cd[5])
    c.vline(13, 5, 11, wd[3])
    c.rect(3, 6, 12, 10, dw[1])

    # --- 1) Rear-Right: Upright Brass & Wood Business Card Stand with Restaurant Cards (x: 8..13, y: 1..6) ---
    c.box_outline(8, 1, 14, 6, cw[1])
    c.rect(9, 2, 13, 4, cr[6])
    c.hline(9, 13, 2, wh[6])
    c.set(10, 3, rd[3])          # tiny red restaurant seal on card
    c.hline(11, 12, 3, nv[2])    # printed name line
    c.hline(10, 12, 4, cw[2])
    c.hline(8, 13, 5, yl[5])     # brass cradle bar
    c.hline(9, 13, 6, yl[2])

    # --- 2) Left-Front: Faceted Crystal Bowl Heaped with Green Peppermint Candies (x: 2..7, y: 4..10) ---
    c.hline(3, 6, 4, cw[2])
    c.vline(2, 5, 8, gl[1])
    c.vline(7, 5, 8, gl[1])
    # Wrapped emerald & mint-green peppermint candies heaped inside
    c.rect(3, 5, 6, 7, gn[4])
    c.set(4, 4, gn[5])
    c.set(5, 4, wh[6])           # candy cellophane twist glint
    c.set(3, 5, wh[6])
    c.set(4, 5, tl[5])
    c.set(6, 5, gn[3])
    c.set(4, 6, gn[5])
    c.set(5, 6, wh[6])
    # Faceted crystal bowl front wall & gleaming rim (y: 7..9)
    c.hline(3, 6, 7, cw[5])
    c.set(3, 7, wh[6])
    c.hline(3, 6, 8, gl[5])
    c.set(4, 8, wh[6])
    c.hline(3, 6, 9, gl[3])

    # Clean 1px dark separator inside tray at x=8 between crystal mint bowl and toothpick holder
    c.vline(8, 7, 10, dw[1])

    # --- 3) Front-Right: Compact Wooden Toothpick Box Bristling with Birch Toothpicks (x: 9..12, y: 6..10) ---
    c.hline(9, 12, 6, cr[6])     # pale birch toothpick tips
    c.set(10, 6, P["straw"][4])
    c.hline(9, 12, 7, cr[5])
    c.set(11, 7, yl[4])
    c.rect(9, 8, 12, 10, cd[4])  # cedar toothpick holder cup
    c.vline(9, 8, 10, cd[5])
    c.vline(12, 8, 10, wd[2])

    # Front wooden lip of the checkout tray (y: 11..12) + bottom outline (y: 13)
    c.hline(2, 13, 11, cd[6])
    c.hline(9, 13, 11, cd[5])
    c.hline(2, 13, 12, wd[3])
    c.hline(1, 14, 13, dw[0])

    return c.save("mo2k-c06-cashier-tip-mint")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render clean 4x checkerboard inspection sheet for visual QA."""
    scale = 4
    pad = 24
    cols = 5
    imgs = [Image.open(p).convert("RGBA") for p in paths]
    cell_w = max(im.width * scale for im in imgs) + 32
    cell_h = max(im.height * scale for im in imgs) + 36

    rows = (len(imgs) + cols - 1) // cols
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (42, 40, 56, 255))
    spx = sheet.load()

    for idx, im in enumerate(imgs):
        r = idx // cols
        col = idx % cols
        ox = pad + col * cell_w
        oy = pad + r * cell_h

        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        bx = ox + (cell_w - up.width) // 2
        by = oy + (cell_h - up.height) // 2

        for yy in range(up.height):
            for xx in range(up.width):
                chk = (58, 56, 72, 255) if ((xx // 8) + (yy // 8)) % 2 == 0 else (48, 46, 62, 255)
                spx[bx + xx, by + yy] = chk

        sheet.alpha_composite(up, (bx, by))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    funcs = [
        draw_waiting_bench_rst,
        draw_booth_divider_wd,
        draw_condiment_caddy,
        draw_water_pitcher_set,
        draw_highchair_rest,
        draw_wine_cork_jar,
        draw_chalk_special_bd,
        draw_coat_stand_bistro,
        draw_hanging_lamps_bar,
        draw_cashier_tip_mint,
    ]
    paths = [fn() for fn in funcs]
    prev = build_preview_4x(paths)
    print(f"Generated {len(paths)} pieces in {PIECES_DIR}")
    print(f"Saved 4x preview to {prev}")


if __name__ == "__main__":
    main()
