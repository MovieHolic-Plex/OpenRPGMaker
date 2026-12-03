#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) generator for c27_cp_sf_tail.

Authors the final 4 cyberpunk_city + final 3 sf_station (7 total, 16px-grid 3/4 top-down)
remake sprites using strictly the locked fable-city.json palette (pv=0), binary alpha
(0 or 255, av=0), material-tinted outlines (ZERO #000000), and crisp 3/4 top planes.
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            rgb = (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_ramps(PALETTE_PATH)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.pix = self.im.load()

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.pix[x, y]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.pix[x, y] = col

    def px_under(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y) and self.pix[x, y][3] == 0:
            self.pix[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        mask = Image.new("1", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=1, outline=1)
        mp = mask.load()
        for y in range(self.h):
            for x in range(self.w):
                if mp[x, y]:
                    self.pix[x, y] = col

    def cast_ground_shadow(self, y_min: int, dx_max: int = 2, dy_max: int = 2) -> None:
        snap = [self.pix[x, y] for y in range(self.h) for x in range(self.w)]
        ink0 = P["ink"][0]
        asp0 = P["asphalt"][0]
        for y in range(y_min, self.h):
            for x in range(self.w):
                if snap[y * self.w + x][3] == 255:
                    for oy in range(0, dy_max + 1):
                        for ox in range(0, dx_max + 1):
                            if ox == 0 and oy == 0:
                                continue
                            col = ink0 if (ox <= 1 and oy <= 1) else asp0
                            self.px_under(x + ox, y + oy, col)

    def save(self, name: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out, format="PNG")
        return out


# ---------------------------------------------------------------------------
# 1. cp-ogv2-in-holo-dancer-pedestal.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_holo_dancer_pedestal() -> Path:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    teal = P["teal"]
    pink = P["pink"]
    navy = P["navy"]
    blue = P["blue"]

    # --- Stepped Octagonal Nightclub Dais (y=16..29, x=2..28) ---
    # Lower octagonal steel plinth skirt (y=23..29)
    lower_spans = {
        23: (4, 26),
        24: (3, 27),
        25: (2, 28),
        26: (2, 28),
        27: (3, 27),
        28: (5, 25),
        29: (8, 22),
    }
    for y, (x0, x1) in lower_spans.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 29:
                c.px(x, y, kuro[0] if x > 10 else steel[0])
            elif x <= 7:
                # Left angled sunlit brushed-steel facet
                c.px(x, y, steel[4] if y < 27 else steel[3])
            elif x >= 23:
                # Right angled shaded facet
                c.px(x, y, kuro[1] if x >= 25 else steel[1])
            else:
                # Front octagonal fascia (x=8..22)
                if y == 25:
                    # Club neon accent strip across front riser
                    if 11 <= x <= 19:
                        c.px(x, y, pink[4] if x % 2 == 0 else glass[5])
                    else:
                        c.px(x, y, teal[3])
                elif y == 28:
                    c.px(x, y, kuro[1])
                else:
                    c.px(x, y, kuro[3] if 9 <= x <= 15 else kuro[2])
    # Vertical facet seam lines on front skirt
    c.vline(8, 24, 28, steel[2])
    c.vline(22, 24, 28, kuro[0])

    # Upper octagonal 3/4 top deck (y=16..25, x=3..27 — 10px visible top plane!)
    top_spans = {
        16: (9, 21),
        17: (6, 24),
        18: (4, 26),
        19: (3, 27),
        20: (3, 27),
        21: (3, 27),
        22: (4, 26),
        23: (6, 24),
        24: (9, 21),
    }
    cx, cy = 15.0, 20.0
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            # Outer 1px rim contour / front bullnose bevel
            if y == 16:
                c.px(x, y, steel[2] if x > 16 else steel[3])
                continue
            if x in (x0, x1):
                if y >= 22:
                    c.px(x, y, steel[4] if x < 15 else steel[2])
                else:
                    c.px(x, y, steel[5] if x == x0 else steel[1])
                continue
            if y == 24:
                c.px(x, y, cool[4] if x <= 16 else steel[4])
                continue

            # Radial distance inside 3/4 top deck for concentric emitter ring & center lens
            nd = math.hypot((x - cx) / 9.2, (y - cy) / 3.5)
            if nd > 0.88:
                # Brushed dark-steel octagonal deck rim
                if x + y < 32:
                    c.px(x, y, steel[5] if (x + y) % 3 != 0 else cool[4])
                elif x < 16:
                    c.px(x, y, steel[4])
                else:
                    c.px(x, y, steel[3] if y < 21 else steel[2])
            elif nd > 0.64:
                # Recessed glowing cyan/magenta emitter ring!
                seg = (x + y) % 3
                if seg == 0:
                    c.px(x, y, glass[6] if y <= cy else teal[5])
                elif seg == 1:
                    c.px(x, y, pink[5] if x > cx else pink[4])
                else:
                    c.px(x, y, teal[4] if y < cy else blue[4])
            elif nd > 0.44:
                # Dark projector lens housing trench
                c.px(x, y, navy[0] if y < cy else glass[1])
            elif nd > 0.22:
                # Inner glowing cyan projection lens
                c.px(x, y, glass[6] if (x + y) % 2 == 0 else teal[5])
            else:
                # Brilliant white-hot holo emitter core
                c.px(x, y, white[6])

    # 4 tiny chrome projector emitter prongs around center lens
    for px_x, px_y, pcol in [
        (7, 20, steel[6]),
        (23, 20, steel[5]),
        (15, 17, cool[5]),
        (15, 23, cool[5]),
    ]:
        c.px(px_x, px_y, pcol)

    # --- Shimmering Cyan-Pink Holographic Dancer + Light-Ribbons (y=1..20) ---
    # Binary-alpha pixel dithering & scanline gaps (zero semi-transparency!)
    # Vertical projection beam rays rising out of center lens (y=17..20)
    for bx, by, bcol in [
        (13, 19, glass[5]), (14, 20, white[6]), (15, 19, white[6]), (16, 20, glass[6]),
        (17, 19, pink[4]), (12, 18, teal[4]), (18, 18, pink[4]),
        (14, 18, glass[6]), (16, 18, teal[5]),
    ]:
        c.px(bx, by, bcol)

    # Graceful holographic dancer silhouette (head, raised arm, arched torso, flowing skirt, dancing legs)
    dancer_pixels: list[tuple[int, int, RGBA]] = [
        # Crown halo / raised hand flourish (y=1..4)
        (13, 1, glass[6]), (12, 2, white[6]), (13, 3, teal[5]),
        (15, 3, pink[5]), (16, 3, glass[6]),
        # Sleek tilted head & cyber-bob hair (y=4..6)
        (14, 4, white[6]), (15, 4, glass[6]), (16, 4, pink[5]),
        (14, 5, glass[6]), (15, 5, white[6]), (16, 5, pink[4]),
        (15, 6, teal[5]),
        # Raised left arm (x=12..13, y=4..7) & extended right arm (x=17..20, y=7..9)
        (12, 4, glass[6]), (12, 5, teal[4]), (13, 6, glass[6]), (13, 7, white[6]),
        (17, 7, pink[5]), (18, 8, glass[6]), (19, 8, pink[4]), (20, 9, white[6]),
        # Arched torso & bust with scanline shimmer (y=7..11)
        (14, 7, white[6]), (15, 7, glass[6]), (16, 7, pink[5]),
        (14, 8, teal[5]), (15, 8, glass[5]), (16, 8, pink[4]),
        (14, 9, white[6]), (15, 9, glass[6]),
        (14, 10, teal[4]), (15, 10, pink[5]),
        (14, 11, glass[6]), (15, 11, white[6]), (16, 11, pink[4]),
        # Flowing cyber-skirt / holographic hip flare (y=12..14)
        (13, 12, glass[6]), (14, 12, teal[5]), (15, 12, pink[5]), (16, 12, pink[4]),
        (12, 13, teal[4]), (13, 13, white[6]), (15, 13, glass[6]), (16, 13, pink[5]), (17, 13, pink[3]),
        (12, 14, glass[5]), (14, 14, teal[5]), (17, 14, pink[4]),
        # Standing left leg (y=15..18) & poised bent right leg (y=14..17)
        (14, 15, white[6]), (14, 16, glass[6]), (15, 17, white[6]), (15, 18, glass[6]),
        (16, 15, pink[5]), (17, 16, glass[6]), (16, 17, pink[4]),
    ]
    for dx, dy, dcol in dancer_pixels:
        c.px(dx, dy, dcol)

    # Spiraling cyan/magenta holographic light-ribbons & dithered pixel sparkles around dancer
    ribbons: list[tuple[int, int, RGBA]] = [
        (10, 6, glass[5]), (9, 8, teal[4]), (10, 10, pink[4]), (11, 11, glass[6]),
        (20, 5, pink[4]), (21, 7, glass[5]), (19, 11, teal[5]), (20, 12, pink[5]),
        (10, 14, pink[4]), (9, 16, glass[5]), (11, 17, teal[5]),
        (19, 15, glass[6]), (20, 16, pink[4]), (18, 17, teal[4]),
        (17, 2, glass[5]), (10, 4, pink[4]), (21, 10, glass[6]),
    ]
    for rx, ry, rcol in ribbons:
        c.px(rx, ry, rcol)

    c.cast_ground_shadow(y_min=24, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-holo-dancer-pedestal.png")


# ---------------------------------------------------------------------------
# 2. cp-ogv2-in-neon-cocktail-table.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_neon_cocktail_table() -> Path:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    teal = P["teal"]
    navy = P["navy"]
    blue = P["blue"]
    pink = P["pink"]
    orange = P["orange"]
    green = P["green"]
    kawara = P["kawara"]

    # --- Weighted Brushed-Chrome Base Disc (cx=15.0, cy=26.0, y=23..29) ---
    bcx, bcy = 15.0, 26.0
    for y in range(23, 30):
        for x in range(7, 24):
            nd = math.hypot((x - bcx) / 7.6, (y - bcy) / 2.9)
            if y == 29:
                # Stepped bottom edge of weighted disc
                nd_up = math.hypot((x - bcx) / 7.6, (28 - bcy) / 2.9)
                if nd_up <= 0.95:
                    c.px(x, y, kuro[0] if (x < 10 or x > 20) else kuro[1])
                continue
            if nd <= 1.04:
                if nd > 0.88:
                    c.px(x, y, steel[2] if (x < bcx and y <= bcy) else kuro[0])
                elif y >= 28:
                    c.px(x, y, steel[4] if 11 <= x <= 18 else steel[2])
                else:
                    # Brushed chrome disc with cyan neon bounce from tabletop above
                    if abs(x - bcx) <= 2.4 and y <= 26:
                        c.px(x, y, glass[4] if y == 25 else teal[3])
                    elif x + y < 39:
                        c.px(x, y, white[6] if x + y < 36 else cool[5])
                    elif x < bcx:
                        c.px(x, y, steel[5])
                    else:
                        c.px(x, y, steel[3] if x < 20 else steel[2])

    # --- Brushed-Chrome Central Pedestal Column (x=13..17, y=16..25) ---
    col_shade = [steel[1], steel[5], white[6], steel[4], kuro[1]]
    for y in range(16, 26):
        for i, scol in enumerate(col_shade):
            x = 13 + i
            if y == 17:
                # Glowing cyan neon under-table collar ring
                c.px(x, y, glass[6] if 1 <= i <= 3 else teal[3])
            elif y == 16:
                c.px(x, y, kuro[0] if i in (0, 4) else kuro[1])
            elif y == 25 and i in (0, 4):
                c.px(x, y, steel[3])
            else:
                c.px(x, y, scol)

    # --- Circular Dark Smoked-Glass Tabletop + Bright Cyan Neon Rim (y=3..16, x=2..28) ---
    tcx, tcy = 15.0, 9.8
    trx, try_ = 12.2, 6.2
    for y in range(3, 17):
        for x in range(2, 29):
            nd = math.hypot((x - tcx) / trx, (y - tcy) / try_)
            # 1px lower glass bevel skirt along front half (y=11..16)
            nd_skirt = math.hypot((x - tcx) / trx, (y - 1.0 - tcy) / try_)
            if nd <= 1.02:
                if nd > 0.90:
                    # Outer crisp dark-cyan rim contour
                    if y < tcy and x < tcx:
                        c.px(x, y, teal[3])
                    else:
                        c.px(x, y, glass[2] if y < 14 else teal[2])
                elif nd > 0.77:
                    # Bright glowing cyan neon edge tube all around 3/4 tabletop!
                    if (x < tcx + 2 and y <= tcy) or (y >= 14 and 10 <= x <= 20):
                        c.px(x, y, white[6] if (x + y) % 4 == 0 else glass[6])
                    else:
                        c.px(x, y, glass[6] if (x + y) % 2 == 0 else teal[4])
                elif nd > 0.69:
                    # Inner neon glow falloff into smoked glass
                    c.px(x, y, glass[3] if (x + y) % 2 == 0 else glass[2])
                else:
                    # Dark smoked-glass mirror interior with NW-SE specular reflection streaks
                    diag = (x - tcx) + (y - tcy) * 1.6
                    if -3.2 <= diag <= -1.6 or 4.0 <= diag <= 5.1:
                        c.px(x, y, glass[2] if diag < 0 else kawara[2])
                    elif -1.5 < diag < -0.5:
                        c.px(x, y, kawara[3])
                    else:
                        c.px(x, y, navy[0] if (x + y) % 3 != 0 else glass[0])
            elif y >= 10 and nd_skirt <= 0.98:
                # Thick smoked-glass under-bevel catching neon rim glow
                c.px(x, y, teal[2] if 9 <= x <= 21 else kuro[1])

    # --- Lounge Tabletop Items: Napkin, Neon Coasters & 2 Glowing Cocktail Glasses ---
    # 1. Crisp folded white cocktail napkin (x=6..10, y=10..12)
    c.rect(6, 10, 10, 12, cool[4])
    c.hline(6, 9, 10, white[6])
    c.vline(6, 10, 11, white[6])
    c.hline(7, 10, 12, cool[2])
    c.px(8, 11, cool[3])

    # 2. Left-center glowing magenta coaster + V-shaped Cyber Martini Glass (x=10..14, y=4..11)
    # Neon pink coaster & glass bounce on smoked tabletop
    c.hline(11, 13, 11, pink[4])
    c.px(12, 11, pink[5])
    c.px(12, 12, pink[2])
    # Martini stem
    c.vline(12, 9, 10, glass[5])
    # Martini V-bowl & glowing neon magenta-sunset cocktail
    c.hline(10, 14, 5, white[6])
    c.px(10, 5, glass[6])
    c.px(14, 5, glass[5])
    c.hline(10, 14, 6, pink[5])
    c.px(11, 6, orange[4])
    c.px(13, 6, pink[4])
    c.hline(11, 13, 7, pink[4])
    c.px(12, 7, orange[5])
    c.px(12, 8, glass[6])
    # Tiny neon-lime garnish on rim
    c.px(14, 4, green[5])
    c.px(13, 4, green[4])

    # 3. Right glowing cyan coaster + Tall Electric-Blue Highball Cocktail (x=18..22, y=4..12)
    # Glowing cyan coaster pad
    c.rect(18, 11, 21, 12, teal[3])
    c.hline(18, 21, 11, glass[6])
    c.px(19, 12, teal[5])
    # Tall cylindrical highball glass (x=19..21, y=6..11)
    c.hline(19, 21, 6, white[6])
    for gy in range(7, 11):
        c.px(19, gy, glass[6])  # bright specular left wall
        c.px(20, gy, teal[5] if gy <= 8 else blue[4])  # glowing cyan-blue liqueur
        c.px(21, gy, blue[3] if gy >= 9 else teal[4])
    c.px(20, 7, white[6])  # floating ice cube glint
    # Angled neon-pink sipping straw
    c.px(21, 5, pink[5])
    c.px(22, 4, pink[5])
    c.px(22, 5, pink[3])

    c.cast_ground_shadow(y_min=25, dx_max=2, dy_max=1)
    return c.save("cp-ogv2-in-neon-cocktail-table.png")


# ---------------------------------------------------------------------------
# 3. cp-ogv2-in-pizza-energy-crate-table.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_pizza_energy_crate_table() -> Path:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    kawara = P["kawara"]
    navy = P["navy"]
    cedar = P["cedar"]
    cream = P["cream"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    green = P["green"]
    glass = P["glass"]
    teal = P["teal"]
    pink = P["pink"]

    # --- Makeshift Twin Ribbed Dark-Polymer Cargo Crates Base (x=2..28, y=6..28) ---
    # 3/4 Flat Polymer Crate Tabletop Surface (y=6..16, x=2..28 — 11px deep visible top!)
    for y in range(6, 17):
        inset = 2 if y == 6 else (1 if y in (7, 16) else 0)
        x0 = 2 + inset
        x1 = 28 - inset
        for x in range(x0, x1 + 1):
            if y == 6 or x in (x0, x1):
                c.px(x, y, kuro[1] if (y == 6 or x == x0) else kuro[0])
            elif y == 15:
                # Sunlit front 3/4 crate lid bullnose edge
                c.px(x, y, kuro[5] if x != 15 else kuro[1])
            elif y == 16:
                c.px(x, y, kuro[2] if x != 15 else kuro[0])
            elif x == 15:
                # Center seam between the two side-by-side polymer crates
                c.px(x, y, kuro[1])
            else:
                # Molded dark-polymer top deck with recessed grid waffles
                in_recess = (5 <= x <= 13 or 17 <= x <= 25) and (8 <= y <= 13)
                if not in_recess:
                    c.px(x, y, kuro[4] if (y <= 8 or x <= 4) else kuro[3])
                else:
                    # Molded waffle ribs inside crate top
                    if x in (8, 11, 20, 23) or y == 10:
                        c.px(x, y, kuro[3])
                    else:
                        c.px(x, y, kuro[2])

    # Corner polymer stacking lugs on crate top
    for lx, ly in [(4, 7), (13, 7), (17, 7), (26, 7), (4, 14), (26, 14)]:
        c.px(lx, ly, steel[4])

    # Front Ribbed Polymer Crate Walls & Heavy Latches (y=17..28, x=2..28)
    c.rect(2, 17, 28, 28, kuro[1])
    c.frame(2, 17, 28, 28, kuro[0])
    # Center vertical crate split seam
    c.vline(15, 17, 28, kuro[0])
    # Lid overhang shadow at y=17
    c.hline(3, 14, 17, kuro[0])
    c.hline(16, 27, 17, kuro[0])

    # Left crate (x=3..14) & Right crate (x=16..27) ribbed bays
    for cx0 in (3, 16):
        cx1 = cx0 + 11
        # Heavy molded polymer corner pillars
        c.rect(cx0, 18, cx0 + 1, 27, kuro[3])
        c.vline(cx0, 18, 26, kuro[4])
        c.rect(cx1 - 1, 18, cx1, 27, kuro[1])
        # Recessed dark bay with vertical structural ribs
        c.rect(cx0 + 2, 19, cx1 - 2, 26, navy[0])
        for rx in range(cx0 + 3, cx1 - 2, 2):
            c.vline(rx, 19, 26, kuro[3])
            c.vline(rx + 1, 19, 26, kuro[1])
        # Bottom polymer skid rail & forklift notch
        c.hline(cx0 + 1, cx1 - 1, 27, kuro[2])
        c.hline(cx0 + 4, cx0 + 7, 28, CLEAR)
        c.hline(cx0 + 4, cx0 + 7, 27, kuro[0])

        # Brushed-steel recessed crate toggle latches bridging top & front (y=16..21)
        lx = cx0 + 5
        c.rect(lx, 16, lx + 1, 21, kuro[0])
        c.vline(lx, 16, 20, steel[5])
        c.px(lx, 16, cool[5])
        c.px(lx + 1, 18, steel[3])
        c.px(lx, 20, steel[4])

    # Gritty hazard/stencil markings on crate fronts
    c.px(5, 24, yellow[4])
    c.px(6, 24, kuro[0])
    c.px(7, 24, yellow[4])
    c.px(23, 24, orange[4])
    c.px(24, 24, orange[3])

    # --- Cluttered Hacker-Den Tabletop: Open Pizza Box, 2 Neon Energy Cans, Datapad & Cables ---
    # 1. Open Cardboard Pizza Box (x=4..16, y=1..14)
    # Propped open tilted cardboard lid at back (x=5..15, y=1..7)
    c.poly([(6, 1), (14, 1), (15, 7), (5, 7)], cedar[1])
    c.poly([(6, 2), (14, 2), (14, 7), (6, 7)], cream[4])  # light inner cardboard lid
    c.hline(6, 14, 2, cedar[6])  # sunlit top cardboard crease
    c.vline(6, 2, 6, cedar[5])
    # Warm grease spot & tiny red pizzeria print peeking on inner lid
    c.rect(9, 4, 11, 5, cream[3])
    c.hline(9, 11, 3, red[3])
    c.px(10, 3, red[4])

    # Flat open lower pizza box tray on tabletop (x=4..16, y=7..14)
    c.rect(4, 7, 16, 14, cedar[1])
    c.rect(5, 8, 15, 13, cedar[5])
    c.hline(5, 15, 13, cedar[6])  # sunlit cardboard front lip
    c.vline(5, 8, 13, cream[5])
    # Drop shadow of pizza box on dark polymer top
    c.hline(5, 16, 14, kuro[0])
    c.vline(16, 9, 14, kuro[0])

    # Cheesy Pepperoni Pizza inside tray (x=6..14, y=8..12) with 1 slice taken out at SE!
    # Golden baked crust ring
    c.rect(6, 8, 14, 12, orange[3])
    c.hline(7, 13, 8, orange[4])
    c.vline(6, 9, 11, orange[4])
    # Melted mozzarella cheese interior
    c.rect(7, 9, 13, 11, yellow[4])
    c.px(8, 9, yellow[5])
    c.px(10, 10, yellow[5])
    c.px(7, 11, yellow[5])
    c.px(11, 9, yellow[5])
    # Missing slice wedge at SE corner (x=12..14, y=11..12) showing cardboard tray underneath!
    c.rect(12, 11, 14, 12, cedar[4])
    c.px(13, 12, cedar[3])
    # Savory red pepperoni slices!
    for px_x, px_y in [(7, 9), (9, 9), (12, 9), (8, 11), (10, 11), (11, 10)]:
        c.px(px_x, px_y, red[3] if (px_x + px_y) % 2 == 0 else red[4])

    # 2. Two Bright Neon Energy Drink Cans (x=18..25, y=5..12)
    # Can A: Tall neon-green cyber energy can (x=18..20, y=5..10)
    c.rect(18, 5, 20, 10, kuro[0])
    c.hline(18, 20, 5, white[6])  # silver pull-tab rim
    c.px(19, 5, steel[4])
    c.vline(18, 6, 9, green[5])   # glowing lime-green highlight
    c.vline(19, 6, 9, kuro[1])    # dark cyber stripe
    c.px(19, 7, green[5])         # neon lightning logo pip
    c.px(19, 8, yellow[5])
    c.vline(20, 6, 9, green[3])
    c.px(21, 10, kuro[0])         # can shadow

    # Can B: Bright cyan/magenta energy can stepped forward (x=22..24, y=7..12)
    c.rect(22, 7, 24, 12, kuro[0])
    c.hline(22, 24, 7, white[6])
    c.px(23, 7, steel[4])
    c.vline(22, 8, 11, glass[6])  # bright electric cyan
    c.vline(23, 8, 11, teal[4])
    c.px(23, 9, pink[5])          # hot-pink brand slash
    c.px(23, 10, pink[4])
    c.vline(24, 8, 11, teal[2])

    # 3. Hacker Mini-Datapad & Tangled Cables Draping Over Crate Edge (x=17..27, y=11..21)
    # Angled datapad on front-right corner (x=17..21, y=12..14)
    c.rect(17, 12, 21, 14, kuro[0])
    c.rect(18, 12, 20, 13, glass[6])
    c.px(19, 13, teal[4])
    c.px(18, 13, white[6])
    # Draped orange & cyan data cables snaking off right-front edge
    for cx_p, cy_p, ccol in [
        (21, 13, teal[4]), (22, 14, teal[4]), (23, 14, teal[5]),
        (24, 15, teal[4]), (24, 16, teal[3]), (24, 17, teal[4]),
        (25, 18, teal[3]), (25, 19, teal[2]),
        (21, 12, orange[4]), (25, 13, orange[4]), (26, 14, orange[4]),
        (26, 15, orange[5]), (26, 16, orange[3]), (26, 17, orange[3]),
    ]:
        c.px(cx_p, cy_p, ccol)

    c.cast_ground_shadow(y_min=23, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-in-pizza-energy-crate-table.png")


# ---------------------------------------------------------------------------
# 4. cp-ogv2-prop-olive-wood-crates.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_olive_wood_crates() -> Path:
    c = Canvas(32, 32)
    moss = P["moss"]
    midori = P["midori"]
    wood = P["wood"]
    cha = P["cha"]
    brick = P["brick"]
    straw = P["straw"]
    steel = P["steel"]
    kuro = P["kuro"]
    yellow = P["yellow"]
    orange = P["orange"]
    cream = P["cream"]

    # --- CRATE 1: Left-Base Military-Olive Munitions Crate (x=1..16, y=12..28) ---
    c.rect(1, 12, 16, 28, moss[0])
    # Visible 3/4 slatted olive top lid (y=13..18, x=2..15 — 6px top plane!)
    c.rect(2, 13, 15, 18, moss[4])
    c.hline(2, 14, 13, moss[5])
    c.vline(2, 13, 18, moss[5])
    # Recessed lid slats
    c.hline(4, 13, 15, moss[2])
    c.hline(4, 13, 17, moss[3])
    # Top iron corner brackets
    c.rect(2, 13, 3, 14, steel[5])
    c.rect(14, 13, 15, 14, steel[4])
    c.rect(2, 17, 3, 18, steel[5])

    # Front vertical face of Crate 1 (y=19..27, x=2..15)
    c.rect(2, 19, 15, 27, moss[2])
    c.hline(2, 14, 19, moss[5])  # crisp sunlit lid-front ridge
    # Framed vertical battens & recessed olive panel
    c.rect(2, 19, 3, 27, moss[3])
    c.rect(14, 19, 15, 27, moss[1])
    c.rect(4, 20, 13, 26, midori[1])
    c.hline(4, 13, 23, moss[1])
    # Iron corner brackets on front
    c.rect(2, 25, 3, 27, steel[3])
    c.px(2, 26, steel[4])
    c.rect(14, 25, 15, 27, steel[2])
    # Stencil hazard stripes (yellow/dark diagonal band at x=5..10, y=21..22)
    for sx in range(5, 11):
        c.px(sx, 21, yellow[4] if sx % 2 == 1 else kuro[1])
        c.px(sx, 22, yellow[3] if sx % 2 == 0 else kuro[1])
    # White military stencil code ticks
    c.hline(5, 7, 25, cream[4])
    c.px(9, 25, cream[3])

    # --- CRATE 2: Right-Base Weathered-Rust-Brown Wooden Crate (x=15..30, y=14..29) ---
    c.rect(15, 14, 30, 29, wood[0])
    # Visible 3/4 planked rust-brown top lid (y=15..20, x=16..29 — 6px top plane!)
    c.rect(16, 15, 29, 20, cha[5])
    c.hline(16, 28, 15, cha[6])
    c.vline(16, 15, 20, cha[6])
    # Horizontal timber plank seams on lid
    c.hline(17, 28, 17, wood[2])
    c.hline(17, 28, 18, cha[6])
    c.hline(17, 28, 19, cha[4])
    # Oxidized steel corner plates on lid
    c.rect(28, 15, 29, 16, steel[3])
    c.rect(16, 19, 17, 20, steel[4])
    c.rect(28, 19, 29, 20, steel[2])

    # Front vertical face of Crate 2 (y=21..28, x=16..29)
    c.rect(16, 21, 29, 28, wood[3])
    c.hline(16, 28, 21, cha[6])  # crisp front timber bevel
    # Outer timber frame + weathered rust-red/brown inner slats + diagonal brace
    c.rect(16, 21, 17, 28, cha[4])
    c.rect(28, 21, 29, 28, wood[1])
    c.rect(18, 22, 27, 27, brick[2])
    c.hline(18, 27, 24, wood[1])
    c.hline(18, 27, 26, wood[1])
    # Diagonal wooden cross-brace across front bay
    c.line(18, 27, 27, 22, cha[4])
    c.line(18, 26, 26, 22, cha[5])
    # Heavy dark-steel corner brackets & hazard stencil patch
    c.rect(16, 27, 17, 28, steel[3])
    c.rect(28, 27, 29, 28, steel[1])
    c.rect(24, 24, 26, 25, orange[4])
    c.px(25, 24, yellow[4])

    # --- Cast Occlusion Shadow from Top Crate onto Base Lids ---
    c.rect(7, 15, 24, 16, moss[0])
    c.hline(16, 24, 17, wood[1])

    # --- CRATE 3: Top Staggered Olive & Rust-Trimmed Smuggler Crate (x=6..23, y=2..15) ---
    c.rect(6, 2, 23, 15, moss[0])
    # Visible 3/4 top lid (y=3..8, x=7..22 — 6px top plane!)
    c.rect(7, 3, 22, 8, moss[4])
    c.hline(7, 21, 3, moss[5])
    c.vline(7, 3, 8, moss[5])
    c.rect(9, 4, 20, 7, moss[3])
    c.hline(9, 20, 5, moss[2])
    c.hline(9, 20, 6, moss[4])
    # Weathered rust-brown wooden battens & steel corner brackets on top crate lid
    c.rect(7, 3, 8, 4, steel[5])
    c.rect(21, 3, 22, 4, steel[4])
    c.rect(7, 7, 8, 8, steel[5])
    c.rect(21, 7, 22, 8, steel[3])

    # Front vertical face of Crate 3 (y=9..14, x=7..22)
    c.rect(7, 9, 22, 14, moss[2])
    c.hline(7, 21, 9, moss[5])
    # Rust-brown side battens + dark olive recessed center
    c.rect(7, 9, 8, 14, cha[4])
    c.px(7, 9, cha[6])
    c.rect(21, 9, 22, 14, cha[2])
    c.rect(9, 10, 20, 13, midori[1])
    # Center steel padlock latch
    c.rect(14, 9, 15, 11, steel[4])
    c.px(14, 9, steel[6])
    # Stencil hazard stripes on top crate front
    c.px(16, 12, yellow[4])
    c.px(17, 12, kuro[1])
    c.px(18, 12, yellow[4])
    c.px(19, 12, kuro[1])

    # --- Hemp Rope / Cargo Strapping Binding Top Crate & Trailing Onto Base ---
    for sx in (11, 18):
        # Sunlit strap across top lid (y=3..8)
        c.vline(sx, 3, 8, straw[4])
        c.px(sx, 3, straw[5])
        c.px(sx, 8, straw[5])
        # Shaded strap down front face (y=9..14) + steel tension buckle
        c.vline(sx, 9, 14, straw[3])
        c.px(sx, 11, steel[5])
    # Trailing knotted rope coil resting on Crate 2 lid (x=21..25, y=15..17)
    for rx, ry, rcol in [
        (19, 15, straw[3]), (20, 15, straw[4]), (21, 16, straw[4]),
        (22, 16, straw[5]), (23, 16, straw[3]), (22, 17, straw[2]), (24, 17, straw[3]),
    ]:
        c.px(rx, ry, rcol)

    c.cast_ground_shadow(y_min=23, dx_max=2, dy_max=2)
    return c.save("cp-ogv2-prop-olive-wood-crates.png")


# ---------------------------------------------------------------------------
# 5. sf-ogv2-rock-regolith-m.png (32x16, 2x1)
# ---------------------------------------------------------------------------
def build_rock_regolith_m() -> Path:
    c = Canvas(32, 16)
    ink = P["ink"]
    stone = P["stone"]
    pave = P["pavement"]
    ibushi = P["ibushi"]
    kawara = P["kawara"]
    steel = P["steel"]

    # Soft 2-tone lunar regolith ground shadow (bottom-right, y=11..15, x=4..29)
    c.poly([(5, 11), (26, 11), (29, 13), (27, 15), (7, 15), (4, 13)], ink[0])
    c.poly([(5, 11), (24, 11), (27, 13), (24, 14), (7, 14)], pave[0])
    c.px(28, 12, pave[1])
    c.px(4, 12, pave[1])

    # --- Main Multi-Faceted Regolith Boulder Outcrop (x=3..26, y=1..14) ---
    c.poly([(8, 1), (16, 1), (20, 3), (25, 5), (26, 9), (25, 13), (18, 14), (7, 14), (3, 11), (3, 5)], stone[0])
    # Material-tinted NW outline
    c.line(3, 5, 8, 1, stone[1])
    c.hline(8, 16, 1, stone[1])

    # Vertical cliff facets (y=7..13)
    # Left sunlit slate facet (x=4..9)
    c.poly([(4, 6), (9, 8), (9, 13), (4, 11)], stone[4])
    c.hline(5, 8, 10, stone[5])  # strata ledge highlight
    c.hline(5, 8, 9, stone[2])
    # Center fractured cool-slate cliff (x=9..17)
    c.poly([(9, 8), (17, 8), (17, 13), (9, 13)], pave[3])
    c.poly([(9, 11), (17, 11), (17, 13), (9, 13)], pave[2])
    c.line(11, 9, 15, 12, ink[0])     # diagonal basalt fracture
    c.line(11, 10, 14, 12, stone[5])  # fracture lower lip catchlight
    c.px(14, 9, steel[5])             # chondrite metallic fleck
    # Interlocking right spur cliff & deep SE undercut (x=17..25)
    c.poly([(17, 8), (22, 9), (22, 13), (17, 13)], kawara[3])
    c.poly([(22, 9), (25, 7), (25, 12), (22, 13)], pave[1])
    c.vline(17, 7, 12, ink[0])        # cleft shadow between main boulder & spur

    # Sunlit 3/4 Top Ridges (y=2..8 — ~46% visible top surface!)
    # Upper-left main dusty-silver crown (x=4..19, y=2..8)
    c.poly([(8, 2), (16, 2), (19, 4), (17, 8), (9, 8), (4, 5)], stone[5])
    c.hline(8, 15, 2, ibushi[7])
    c.line(4, 5, 8, 2, ibushi[7])
    c.hline(8, 16, 3, ibushi[6])
    c.hline(9, 16, 8, stone[6])  # crisp front ridge bevel
    c.line(4, 5, 9, 8, stone[6])

    # Right stepped regolith terrace spur top (x=18..25, y=4..9)
    c.poly([(19, 4), (24, 5), (25, 7), (22, 9), (18, 8)], kawara[5])
    c.line(19, 4, 24, 5, kawara[7])
    c.hline(18, 21, 8, kawara[6])

    # Impact pockmarks on sunlit crowns
    # Pockmark 1 on main crown (x=10..12, y=4..6)
    c.rect(10, 4, 12, 5, stone[3])
    c.hline(10, 11, 4, stone[2])
    c.px(10, 5, pave[2])
    c.hline(11, 12, 6, ibushi[7])
    # Pockmark 2 on right spur (x=21..22, y=6..7)
    c.px(21, 6, kawara[3])
    c.px(22, 7, kawara[7])

    # Scattered lunar gravel pebbles
    # Left pebble (x=1..3, y=11..13)
    c.rect(1, 12, 3, 13, ink[0])
    c.hline(1, 2, 11, stone[6])
    c.px(2, 12, stone[3])
    # Front-center chip (x=13..14, y=14..15)
    c.px(13, 14, ibushi[6])
    c.px(14, 14, stone[3])
    c.hline(13, 14, 15, ink[0])
    # Right companion pebble (x=27..30, y=11..14)
    c.rect(27, 12, 30, 14, ink[0])
    c.hline(27, 29, 11, ibushi[6])
    c.hline(27, 29, 12, pave[3])
    c.px(29, 13, pave[1])

    return c.save("sf-ogv2-rock-regolith-m.png")


# ---------------------------------------------------------------------------
# 6. sf-ogv2-rock-regolith-s.png (16x16, 1x1)
# ---------------------------------------------------------------------------
def build_rock_regolith_s() -> Path:
    c = Canvas(16, 16)
    ink = P["ink"]
    stone = P["stone"]
    pave = P["pavement"]
    ibushi = P["ibushi"]

    # Soft grounded shadow (bottom-right, y=11..14, x=3..14)
    c.poly([(4, 11), (13, 11), (14, 13), (12, 14), (4, 14), (3, 13)], ink[0])
    c.hline(4, 12, 13, pave[0])

    # Main small 3/4 faceted lunar regolith stone (x=2..12, y=2..13)
    c.poly([(5, 2), (10, 2), (12, 4), (12, 10), (10, 13), (4, 13), (2, 10), (2, 5)], stone[0])
    c.line(2, 5, 5, 2, stone[1])
    c.hline(5, 10, 2, stone[1])

    # Crisp sunlit 3/4 top highlight plane (y=3..7, x=3..11 — 5px = 45% of height!)
    c.poly([(5, 3), (10, 3), (11, 5), (9, 7), (5, 7), (3, 5)], stone[5])
    c.hline(5, 9, 3, ibushi[7])
    c.line(3, 5, 5, 3, ibushi[7])
    c.hline(5, 9, 4, ibushi[6])
    c.hline(5, 9, 7, stone[6])  # crisp front crown ridge
    c.px(4, 6, stone[6])
    # Stepped right crown bevel
    c.poly([(10, 4), (11, 5), (11, 7), (9, 7)], stone[4])
    # Tiny lunar pockmark on crown
    c.px(7, 5, stone[2])
    c.px(8, 6, ibushi[7])

    # Faceted vertical front & shadowed undercut (y=8..12)
    # Left sunlit facet
    c.poly([(3, 6), (5, 8), (5, 12), (3, 10)], stone[4])
    c.px(4, 10, stone[3])
    # Center slate face with micro-fracture
    c.rect(6, 8, 9, 12, pave[3])
    c.hline(6, 9, 11, pave[2])
    c.px(7, 9, ink[0])
    c.px(8, 10, stone[5])
    # Right shadowed undercut
    c.poly([(10, 8), (11, 7), (11, 11), (10, 12)], pave[1])

    # 2 tiny companion pebbles
    # Pebble 1 (SW: x=1..3, y=12..14)
    c.rect(1, 13, 3, 14, ink[0])
    c.hline(1, 2, 12, ibushi[6])
    c.px(2, 13, stone[3])
    # Pebble 2 (E: x=13..14, y=9..11)
    c.rect(13, 10, 14, 11, ink[0])
    c.px(13, 9, stone[5])
    c.px(14, 9, stone[4])
    c.px(13, 10, pave[2])

    return c.save("sf-ogv2-rock-regolith-s.png")


# ---------------------------------------------------------------------------
# 7. sf-ogv2-street-crate-pile.png (32x16, 2x1)
# ---------------------------------------------------------------------------
def build_street_crate_pile() -> Path:
    c = Canvas(32, 16)
    kuro = P["kuro"]
    asp = P["asphalt"]
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    tile = P["tile"]
    yellow = P["yellow"]
    glass = P["glass"]
    teal = P["teal"]
    orange = P["orange"]

    # Grounded bottom-right floor shadow
    c.rect(3, 12, 30, 14, kuro[0])
    c.rect(11, 14, 24, 15, kuro[0])
    c.px(31, 13, asp[0])
    c.px(2, 13, asp[0])

    # --- CRATE 1: Rear-Left Industrial Steel & White-Trim Case (x=1..14, y=1..13) ---
    c.rect(1, 1, 14, 13, kuro[0])
    c.hline(2, 13, 1, steel[1])
    c.vline(1, 2, 12, steel[1])
    # Visible recessed 3/4 top lid (y=2..6, x=2..13 — 5px tall!)
    c.rect(2, 2, 13, 6, cool[4])
    c.hline(2, 12, 2, white[6])
    c.vline(2, 2, 6, white[6])
    # Recessed inner steel lid + stiffening ribs
    c.rect(4, 3, 11, 5, steel[4])
    c.vline(6, 3, 5, cool[4])
    c.vline(9, 3, 5, cool[4])
    c.px(4, 4, steel[1])  # left lid clasp
    # Front vertical face (y=7..12, x=2..13)
    c.rect(2, 7, 13, 12, steel[3])
    c.hline(2, 12, 7, cool[5])  # crisp front lid lip
    c.rect(2, 7, 3, 12, cool[4])
    c.rect(4, 8, 11, 11, tile[2])
    # Yellow/dark diagonal hazard stripe band (y=9..10)
    for sx in range(4, 10):
        c.px(sx, 9, yellow[4] if sx % 2 == 0 else kuro[1])
        c.px(sx, 10, yellow[3] if sx % 2 == 1 else kuro[1])
    # Metallic front latch & cyan LED
    c.rect(7, 7, 8, 9, steel[1])
    c.px(7, 8, white[6])
    c.px(5, 11, glass[6])

    # --- CRATE 2: Rear-Right Slate-Steel & Cyan Hazard Case (x=15..29, y=2..13) ---
    c.rect(15, 2, 29, 13, kuro[0])
    c.hline(16, 28, 2, steel[1])
    # Visible recessed 3/4 top lid (y=3..7, x=16..28 — 5px tall!)
    c.rect(16, 3, 28, 7, steel[5])
    c.hline(16, 27, 3, cool[5])
    c.vline(16, 3, 7, cool[4])
    c.vline(28, 3, 7, steel[3])
    # Recessed blue-slate inner lid + stiffening ribs
    c.rect(18, 4, 26, 6, tile[4])
    c.vline(21, 4, 6, cool[4])
    c.vline(24, 4, 6, cool[4])
    c.px(26, 5, steel[1])  # right lid clasp
    # Front vertical face (y=8..12, x=16..28)
    c.rect(16, 8, 28, 12, steel[3])
    c.hline(16, 27, 8, cool[4])
    c.rect(27, 8, 28, 12, steel[1])
    c.rect(18, 9, 26, 11, tile[1])
    # Glowing cyan logistics/hazard band (y=9..10) + metallic latch
    c.hline(21, 26, 9, glass[6])
    c.hline(21, 26, 10, teal[4])
    c.rect(23, 8, 24, 10, steel[5])
    c.px(23, 8, white[6])
    c.px(26, 11, orange[4])

    # --- CRATE 3: Foreground Staggered White-Trim Field Case (x=9..22, y=5..15) ---
    # 1px dark occlusion shadow cast onto Crates 1 & 2 behind it
    c.hline(9, 22, 5, kuro[0])
    c.vline(8, 6, 12, kuro[0])
    c.rect(9, 6, 22, 15, kuro[0])
    c.hline(10, 21, 6, steel[2])
    # Visible recessed 3/4 top lid (y=6..9, x=10..21 — 4px tall!)
    c.rect(10, 6, 21, 9, cool[5])
    c.hline(10, 20, 6, white[6])
    c.vline(10, 6, 9, white[6])
    c.vline(21, 6, 9, cool[3])
    # Recessed dark-steel inner lid + center rib
    c.rect(12, 7, 19, 8, steel[4])
    c.vline(15, 7, 8, white[6])
    c.vline(16, 7, 8, steel[2])
    c.px(12, 7, steel[1])
    c.px(19, 7, steel[1])
    # Front vertical face (y=10..14, x=10..21)
    c.rect(10, 10, 21, 14, cool[3])
    c.hline(10, 20, 10, white[6])  # bright 3/4 front bezel edge
    c.rect(10, 10, 11, 14, cool[4])
    c.rect(20, 10, 21, 14, steel[2])
    c.rect(12, 11, 19, 13, kuro[1])
    # Yellow + Cyan hazard stripe band across foreground crate bay
    c.px(12, 12, yellow[4])
    c.px(13, 12, kuro[0])
    c.px(14, 12, yellow[4])
    c.px(17, 12, glass[6])
    c.px(18, 12, teal[4])
    c.px(19, 12, glass[6])
    # Center metallic clasp bridging lid & front
    c.rect(15, 10, 16, 12, steel[2])
    c.px(15, 10, white[6])
    c.px(15, 11, steel[5])

    return c.save("sf-ogv2-street-crate-pile.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    outputs = [
        build_holo_dancer_pedestal(),
        build_neon_cocktail_table(),
        build_pizza_energy_crate_table(),
        build_olive_wood_crates(),
        build_rock_regolith_m(),
        build_rock_regolith_s(),
        build_street_crate_pile(),
    ]
    for p in outputs:
        print(f"Generated {p}")


if __name__ == "__main__":
    main()
