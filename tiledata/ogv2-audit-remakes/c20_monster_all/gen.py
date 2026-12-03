#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-Pass generator for c20_monster_all (6 coastal & home objects).

Renders:
  1. mk-ogv2-coast-office.png      (96x112, 6x7)
  2. mk-ogv2-coast-tent-blue.png   (48x32,  3x2)
  3. mk-ogv2-coast-tent-orange.png (48x32,  3x2)
  4. mk-ogv2-coast-sailboat.png    (48x48,  3x3)
  5. mk-ogv2-coast-jar-b.png       (16x16,  1x1)
  6. mk-ogv2-h-fridge.png          (16x32,  1x2)

Strictly locked to harness/object-gen-v2/palettes/fable-city.json, binary alpha (0/255), zero #000000.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black found in ramp {name}")
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


class Canvas:
    """Exact integer-grid RGBA pixel buffer (inclusive rect/line coordinates, zero anti-aliasing)."""

    def __init__(self, w: int, h: int, allowed_rgb: set[tuple[int, int, int]]) -> None:
        self.w = w
        self.h = h
        self.allowed_rgb = allowed_rgb
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def frame(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        sx = 1 if x1 < x2 else -1
        dy = -abs(y2 - y1)
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        while True:
            self.px(x1, y1, c)
            if x1 == x2 and y1 == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x1 += sx
            if e2 <= dx:
                err += dx
                y1 += sy

    def save(self, path: Path) -> None:
        flat: list[RGBA] = []
        for y in range(self.h):
            for x in range(self.w):
                c = self.buf[y][x]
                if c[3] == 0:
                    flat.append(CLEAR)
                else:
                    if c[3] != 255:
                        raise AssertionError(f"Non-binary alpha {c} at ({x},{y})")
                    rgb = (c[0], c[1], c[2])
                    if rgb == (0, 0, 0):
                        raise AssertionError(f"Pure black at ({x},{y})")
                    if rgb not in self.allowed_rgb:
                        raise AssertionError(f"Off-palette RGB {rgb} at ({x},{y})")
                    flat.append(c)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. mk-ogv2-coast-office.png (96x112, 6x7)
# ---------------------------------------------------------------------------
def draw_coast_office(R: dict[str, list[RGBA]], allowed: set[tuple[int, int, int]]) -> Canvas:
    c = Canvas(96, 112, allowed)
    ink = R["ink"]
    pav = R["pavement"]
    tile = R["tile"]
    steel = R["steel"]
    glass = R["glass"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    blue = R["blue"]
    navy = R["navy"]
    teal = R["teal"]
    cedar = R["cedar"]
    wood = R["wood"]
    fw = R["floorwood"]
    brick = R["brick"]
    fol = R["foliage"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    kuro = R["kuro"]

    # Ground & right-side 3/4 building drop shadow
    c.rect(90, 10, 92, 109, ink[0])
    c.rect(93, 12, 94, 108, pav[0])
    c.px(93, 11, pav[0])
    c.px(91, 9, pav[0])
    c.rect(5, 109, 92, 110, ink[0])
    c.hline(6, 91, 111, pav[0])
    c.px(4, 109, pav[0])
    c.px(93, 109, pav[0])

    # --- 3/4 Rooftop Zone (y=1..39, ~35% height) ---
    # Outer parapet shell
    c.rect(3, 6, 89, 35, blue[0])
    # North coping
    c.hline(4, 88, 7, cw[5])
    c.hline(4, 88, 8, cw[3])
    # Left & right parapet walls
    c.vline(4, 7, 34, cw[5])
    c.vline(5, 8, 34, cw[3])
    c.vline(6, 9, 34, tile[1])
    c.vline(87, 9, 34, tile[2])
    c.vline(88, 8, 34, cw[4])
    # Recessed north parapet interior drop wall (4px deep)
    c.hline(6, 87, 9, tile[1])
    c.rect(7, 10, 86, 11, tile[3])
    c.hline(7, 86, 12, tile[2])

    # Recessed rooftop deck floor (x=7..86, y=13..34)
    for y in range(13, 35):
        for x in range(7, 87):
            base = tile[5] if (x + y < 62 and (x + y) % 7 != 0) else tile[4]
            if (y - 13) % 6 == 0 or (x - 7) % 10 == 0:
                base = tile[3]
            c.px(x, y, base)
    # Subtle inner shadow along north & left parapet base
    c.hline(7, 86, 13, tile[2])
    c.vline(7, 13, 34, tile[3])

    # Wooden break-deck & coastal shrub on center-left deck (x=25..34, y=24..31)
    c.rect(25, 24, 34, 30, wood[2])
    for py in range(25, 30, 2):
        c.hline(26, 33, py, cedar[5])
        c.hline(26, 33, py + 1, cedar[4])
    # Small potted coastal palm on deck
    c.rect(28, 25, 31, 28, brick[4])
    c.hline(28, 31, 25, brick[5])
    for dx, dy, col in [
        (-2, -2, fol[4]), (-1, -3, fol[5]), (0, -3, fol[6]), (1, -3, fol[4]),
        (2, -2, fol[3]), (-1, -1, fol[3]), (0, -2, fol[5]), (1, -1, fol[2]),
        (0, -1, fol[2]), (2, -1, fol[2]),
    ]:
        c.px(29 + dx, 25 + dy, col)

    # Left Stairhead Penthouse (x=8..25, y=2..22)
    c.rect(26, 10, 28, 22, tile[1])  # cast shadow right
    c.hline(10, 27, 23, tile[1])     # cast shadow bottom
    # Penthouse 3/4 ocean-blue metal roof (y=2..8)
    c.rect(7, 2, 26, 8, blue[0])
    c.rect(8, 3, 25, 6, blue[4])
    c.hline(8, 22, 3, blue[5])
    for rx in range(10, 25, 4):
        c.vline(rx, 3, 6, blue[3])
    c.hline(8, 25, 7, cw[5])
    c.hline(8, 25, 8, blue[1])
    # Penthouse cream wall (y=9..22)
    c.rect(8, 9, 25, 22, tile[0])
    c.rect(9, 9, 22, 21, cream[5])
    c.vline(9, 9, 21, cream[6])
    c.rect(23, 9, 24, 21, cream[3])
    c.hline(9, 24, 15, cream[4])
    # Louvered vent on penthouse left
    c.rect(10, 11, 13, 16, steel[1])
    for ly in (12, 14):
        c.hline(11, 12, ly, cw[3])
        c.hline(11, 12, ly + 1, steel[2])
    # Steel access door with porthole & amber light
    c.rect(15, 11, 21, 21, steel[1])
    c.rect(16, 12, 20, 21, steel[3])
    c.vline(16, 12, 21, steel[4])
    c.rect(17, 13, 19, 15, glass[1])
    c.px(17, 13, glass[5])
    c.px(18, 14, glass[3])
    c.px(20, 17, yel[4])  # brass handle
    c.px(18, 9, org[3])
    c.px(18, 10, yel[5])  # safety beacon

    # Dual Rooftop HVAC Chiller Units (x=34..48 & x=51..65, y=11..23)
    for ux in (34, 51):
        c.rect(ux + 2, 13, ux + 16, 24, tile[1])  # shadow
        c.rect(ux, 11, ux + 14, 23, steel[0])
        # 3/4 top panel
        c.rect(ux + 1, 12, ux + 13, 14, cw[5])
        c.hline(ux + 1, ux + 12, 15, white[6])
        c.px(ux + 13, 12, cw[3])
        # Front face
        c.rect(ux + 1, 16, ux + 13, 22, cw[4])
        c.vline(ux + 13, 16, 22, cw[2])
        # Dark circular fan grille + fan blades
        c.rect(ux + 2, 17, ux + 8, 21, kuro[1])
        c.px(ux + 2, 17, cw[3])
        c.px(ux + 8, 17, cw[3])
        c.px(ux + 2, 21, cw[3])
        c.px(ux + 8, 21, cw[3])
        c.px(ux + 5, 19, steel[5])
        c.px(ux + 4, 18, steel[4])
        c.px(ux + 6, 20, steel[4])
        c.px(ux + 6, 18, steel[3])
        c.px(ux + 4, 20, steel[3])
        # Service louvers + status LEDs
        c.hline(ux + 10, ux + 12, 19, steel[2])
        c.hline(ux + 10, ux + 12, 21, steel[2])
        c.px(ux + 10, 17, teal[4])
        c.px(ux + 12, 17, org[4])
    # Coolant conduit linking HVAC units
    c.hline(41, 60, 25, steel[5])
    c.hline(41, 60, 26, steel[2])

    # Coastal Comms Mast & Radar Tower (x=69..85, y=1..25)
    c.rect(72, 18, 85, 25, tile[1])  # pad shadow
    c.rect(71, 17, 83, 24, steel[1])
    c.rect(72, 18, 82, 20, steel[5])
    c.rect(72, 21, 82, 23, steel[3])
    # Lattice tower legs + orange/white harbor stripes
    for ty in range(4, 20):
        spread = (ty - 4) // 5
        lx = 76 - spread
        rx = 78 + spread
        band = cw[5] if (ty // 3) % 2 == 0 else org[4]
        shade = steel[3] if (ty // 3) % 2 == 0 else org[2]
        c.px(lx, ty, band)
        c.px(rx, ty, shade)
        if ty % 3 == 0 and rx - lx >= 2:
            c.hline(lx + 1, rx - 1, ty, steel[2])
    # Cross-arm & radar dish + VHF whip
    c.hline(70, 84, 8, steel[2])
    c.hline(70, 84, 7, steel[5])
    # White parabolic marine radar dish on left (x=69..73, y=5..9)
    c.rect(70, 5, 72, 9, cw[4])
    c.vline(69, 6, 8, white[6])
    c.vline(70, 6, 8, white[6])
    c.px(73, 7, blue[3])
    # VHF whip & anemometer on right
    c.vline(83, 2, 7, cw[5])
    c.px(82, 4, steel[4])
    c.px(84, 4, steel[4])
    # Glowing red/amber top beacon
    c.px(77, 3, steel[4])
    c.px(77, 2, red[4])
    c.px(77, 1, yel[5])
    c.px(76, 1, org[4])

    # Front Rooftop Safety Railing & Planters (y=29..34)
    c.hline(7, 86, 29, cw[5])
    c.hline(7, 86, 30, steel[2])
    c.hline(7, 86, 32, blue[3])
    for px_r in range(8, 87, 8):
        c.vline(px_r, 29, 34, steel[4])
        c.px(px_r + 1, 33, tile[2])
    # 3 neat rooftop flower/sea-grass planters along front deck
    for plx in (11, 42, 72):
        c.rect(plx, 32, plx + 8, 34, brick[2])
        c.hline(plx + 1, plx + 7, 33, brick[4])
        for gx in range(plx + 1, plx + 8):
            c.px(gx, 31, fol[4] if gx % 2 == 0 else fol[3])
            if gx % 3 == 0:
                c.px(gx, 30, fol[5])
        c.px(plx + 3, 31, yel[5])

    # Projecting 3/4 Ocean-Blue & Cream Cornice (y=35..40)
    c.rect(2, 35, 90, 39, blue[0])
    c.hline(3, 89, 35, cream[6])
    c.hline(3, 89, 36, cream[4])
    c.hline(3, 89, 37, blue[4])
    c.hline(3, 89, 38, blue[2])
    for dx in range(5, 88, 4):
        c.px(dx, 38, blue[4])
    c.hline(3, 89, 39, blue[1])

    # --- Upper Office Facade (2F & 3F, y=40..77) ---
    c.rect(3, 40, 89, 77, tile[0])
    for y in range(40, 78):
        for x in range(4, 89):
            if x <= 6:
                col = cream[6]
            elif x >= 85:
                col = cream[3]
            else:
                col = cream[5]
            if (y - 40) % 6 == 0 and col != cream[6]:
                col = cream[4] if x < 85 else cream[2]
            c.px(x, y, col)
    # Under-cornice shadow
    c.hline(4, 88, 40, cream[1])
    c.hline(4, 88, 41, cream[3])

    # Ocean-Blue Mid-Floor Spandrel Stripe (y=58..62)
    c.hline(4, 88, 58, cw[5])
    c.hline(4, 88, 59, blue[4])
    c.rect(4, 60, 88, 61, blue[2])
    c.hline(4, 88, 62, blue[1])

    # 4 Recessed Reflective Glass Window Bays (3F: y=43..56, 2F: y=64..76)
    bays = [(9, 24), (28, 44), (48, 64), (68, 83)]
    for b_idx, (bx1, bx2) in enumerate(bays):
        # Recessed spandrel accent panel on stripe
        c.rect(bx1 + 1, 60, bx2 - 1, 61, blue[3])
        c.hline(bx1 + 2, bx2 - 2, 60, blue[1])

        # Mullion bevels between bays
        if b_idx > 0:
            c.vline(bx1 - 3, 42, 57, cream[6])
            c.vline(bx1 - 1, 42, 57, cream[3])
            c.vline(bx1 - 3, 63, 77, cream[6])
            c.vline(bx1 - 1, 63, 77, cream[3])

        for floor_idx, (wy1, wy2) in enumerate([(43, 55), (64, 75)]):
            # Recessed ocean-blue aluminum frame
            c.rect(bx1, wy1, bx2, wy2, blue[1])
            c.hline(bx1, bx2, wy1, blue[0])
            c.vline(bx1, wy1, wy2, blue[0])
            c.vline(bx2, wy1 + 1, wy2, blue[3])
            # Glass interior
            gx1, gx2 = bx1 + 1, bx2 - 1
            gy1, gy2 = wy1 + 2, wy2 - 1
            c.hline(gx1, gx2, wy1 + 1, glass[1])  # deep upper reveal
            mid_x = (gx1 + gx2) // 2
            for gy in range(gy1, gy2 + 1):
                t = (gy - gy1) / max(1, gy2 - gy1)
                g_col = glass[2] if t < 0.35 else (glass[3] if t < 0.75 else glass[4])
                for gx in range(gx1, gx2 + 1):
                    c.px(gx, gy, g_col)
            # Warm subtle interior office details before reflection overlay
            c.hline(gx1 + 1, mid_x - 1, gy1 + 1, yel[4] if (b_idx + floor_idx) % 2 == 0 else glass[3])
            if (b_idx + floor_idx) % 3 == 0:
                # Indoor leafy plant silhouette in corner
                c.rect(gx2 - 3, gy2 - 2, gx2 - 2, gy2, fol[3])
                c.px(gx2 - 3, gy2 - 3, fol[5])
            elif (b_idx + floor_idx) % 3 == 1:
                # Desk + glowing monitor
                c.hline(gx1 + 2, gx1 + 5, gy2, cedar[4])
                c.rect(gx1 + 3, gy2 - 2, gx1 + 4, gy2 - 1, teal[5])
            else:
                # Harbor chart / shelf
                c.rect(mid_x + 2, gy2 - 2, mid_x + 5, gy2, cream[4])
                c.px(mid_x + 3, gy2 - 1, blue[4])

            # Diagonal crisp sky reflections
            for d in range(6):
                c.px(gx1 + 1 + d, gy1 + 5 - d, glass[6] if d in (2, 3) else glass[5])
                if d < 4:
                    c.px(mid_x + 2 + d, gy1 + 6 - d, glass[5])

            # Transom & central vertical mullion
            c.hline(gx1, gx2, wy1 + 4, cw[4])
            c.vline(mid_x, wy1 + 1, wy2, blue[2])
            c.vline(mid_x + 1, wy1 + 1, wy2, cw[3])

            # Projecting pale-cream window sill + 1px shadow
            c.hline(bx1 - 1, bx2 + 1, wy2 + 1, cream[6])
            c.hline(bx1, bx2 + 1, wy2 + 2, cream[2])

    # Center harbor anchor/compass medallion on blue accent stripe (x=43..49, y=58..62)
    c.rect(43, 58, 49, 62, navy[1])
    c.frame(43, 58, 49, 62, yel[4])
    c.vline(46, 59, 61, white[6])
    c.hline(45, 47, 60, yel[5])

    # --- Ground-Floor Glass Lobby Overhang & Entrance (y=78..108) ---
    # 3/4 Sloped ocean-blue & cool-white metal canopy roof (y=78..83)
    c.rect(2, 78, 90, 88, navy[0])
    for cy in range(78, 84):
        for cx in range(3, 90):
            stripe = ((cx - 3) // 4) % 2 == 0
            if stripe:
                col = blue[5] if cy <= 79 else (blue[4] if cy <= 81 else blue[3])
            else:
                col = cw[5] if cy <= 80 else cw[4]
            if (cx - 3) % 4 == 3:
                col = blue[2] if stripe else cw[2]
            c.px(cx, cy, col)
    # Navy & ocean-blue fascia band (y=84..88)
    c.hline(3, 89, 84, cw[5])
    c.rect(3, 85, 89, 87, navy[1])
    c.hline(3, 89, 88, blue[3])
    # Harbor crest emblem on left of fascia (x=8..15, y=85..87)
    c.rect(8, 85, 14, 87, blue[3])
    c.px(10, 86, yel[5])
    c.px(11, 85, yel[5])
    c.px(11, 86, white[6])
    c.px(11, 87, yel[4])
    c.px(12, 86, yel[5])
    # Crisp pixel company lettering blocks across fascia (x=19..76, y=85..87)
    for lx in [20, 22, 25, 26, 29, 30, 33, 34, 38, 39, 42, 43, 49, 50, 53, 54]:
        c.vline(lx, 85, 87, white[6])
    for hx in [21, 25, 29, 33, 38, 42, 49, 53]:
        c.px(hx, 86, glass[5])
    # Wave accent bar on right of fascia
    for wx in range(62, 84):
        wy = 86 if (wx // 3) % 2 == 0 else 87
        c.px(wx, wy, teal[4])
        c.px(wx, wy - 1, glass[5])

    # Ground-floor wall & granite plinth (y=89..108)
    c.rect(3, 89, 89, 108, tile[0])
    c.rect(4, 90, 88, 104, cream[5])
    c.vline(4, 90, 104, cream[6])
    c.rect(85, 90, 88, 104, cream[3])
    c.rect(4, 105, 88, 108, tile[2])
    c.hline(4, 88, 105, tile[4])
    # Under-canopy shadow + warm recessed downlights (y=89..90)
    c.hline(4, 88, 89, ink[1])
    for dlx in (14, 26, 40, 52, 66, 78):
        c.hline(dlx, dlx + 1, 89, yel[5])
        c.hline(dlx, dlx + 1, 90, cream[6])

    # Left Lobby Show-Window: harbor ship scale model & ocean route board (x=9..29, y=91..104)
    c.rect(9, 91, 29, 104, blue[1])
    c.rect(10, 92, 28, 103, cream[4])
    c.hline(10, 28, 92, cream[6])  # ceiling glow
    c.rect(10, 100, 28, 103, fw[3])  # warm wood floor
    # Blue ocean route chart on back wall
    c.rect(12, 94, 19, 98, blue[3])
    c.px(14, 95, cream[5])
    c.px(17, 96, yel[5])
    # Miniature sailboat model on display pedestal
    c.rect(21, 99, 26, 102, cedar[3])
    c.hline(21, 26, 98, navy[2])
    c.hline(22, 25, 97, white[6])
    c.vline(24, 94, 97, cream[6])
    c.px(25, 95, cream[5])
    # Window glass reflection sheen
    for d in range(6):
        c.px(11 + d, 99 - d, glass[6] if d in (2, 3) else glass[5])
    c.hline(9, 29, 104, steel[5])

    # Center Double Automatic Glass Lobby Entrance (x=33..59, y=90..108)
    c.rect(33, 90, 59, 108, blue[1])
    c.frame(34, 90, 58, 107, steel[5])
    # Illuminated transom header
    c.rect(35, 91, 57, 93, glass[4])
    c.hline(37, 55, 92, cream[6])
    # Twin glass doors (x=36..45 & x=47..56, y=94..106)
    c.vline(46, 94, 106, steel[1])
    for dx1, dx2 in [(36, 45), (47, 56)]:
        for dy in range(94, 107):
            col = glass[2] if dy < 98 else (glass[3] if dy < 103 else glass[1])
            c.hline(dx1, dx2, dy, col)
        c.hline(dx1, dx2, 100, blue[4])  # safety stripe
        for d in range(5):
            c.px(dx1 + 1 + d, 101 - d, glass[6])
    # Brushed silver door handles
    c.vline(44, 98, 102, steel[6])
    c.vline(48, 98, 102, steel[6])
    # Tiled entrance step & blue welcome mat
    c.hline(34, 58, 107, cw[5])
    c.hline(38, 54, 108, blue[3])

    # Right Lobby Show-Window: reception counter, monitor & palm (x=63..83, y=91..104)
    c.rect(63, 91, 83, 104, blue[1])
    c.rect(64, 92, 82, 103, cream[4])
    c.hline(64, 82, 92, cream[6])
    c.rect(64, 100, 82, 103, fw[3])
    # Reception desk & glowing teal screen
    c.rect(66, 98, 75, 102, cedar[4])
    c.hline(66, 75, 98, cream[6])
    c.rect(69, 95, 72, 97, teal[4])
    c.px(70, 96, teal[5])
    # Indoor palm in right corner
    c.rect(78, 100, 80, 102, brick[4])
    c.rect(77, 96, 81, 99, fol[3])
    c.px(78, 95, fol[5])
    c.px(80, 96, fol[5])
    for d in range(6):
        c.px(65 + d, 99 - d, glass[6] if d in (2, 3) else glass[5])
    c.hline(63, 83, 104, steel[5])

    # Coastal ceramic planters flanking ground floor corners (x=4..8 & x=84..88, y=101..108)
    for px0 in (4, 84):
        c.rect(px0, 104, px0 + 4, 108, blue[1])
        c.rect(px0 + 1, 105, px0 + 3, 107, blue[3])
        c.hline(px0, px0 + 4, 104, cw[5])
        c.rect(px0 + 1, 101, px0 + 3, 103, fol[3])
        c.px(px0 + 1, 100, fol[5])
        c.px(px0 + 3, 101, fol[5])
        c.px(px0 + 2, 102, fol[4])

    return c


# ---------------------------------------------------------------------------
# Shared helper for 48x32 coastal festival tents (Blue & Orange)
# ---------------------------------------------------------------------------
def _draw_tent_shell(
    c: Canvas,
    R: dict[str, list[RGBA]],
    stripe_ramp: list[RGBA],
    scallop_trim: RGBA,
    bamboo_counter: bool,
) -> None:
    ink = R["ink"]
    pav = R["pavement"]
    cream = R["cream"]
    wood = R["wood"]
    cedar = R["cedar"]
    straw = R["straw"]
    yel = R["yellow"]

    # Ground drop shadow (bottom-right)
    c.rect(6, 29, 44, 30, ink[0])
    c.rect(42, 22, 45, 29, ink[0])
    c.hline(7, 45, 31, pav[0])
    c.vline(46, 24, 30, pav[0])
    c.px(5, 30, pav[0])

    # Interior dark shaded stall backdrop & side posts (y=14..28)
    c.rect(4, 14, 41, 22, ink[0])
    c.rect(6, 16, 39, 21, ink[1])
    # Wooden support poles
    for px_p in (4, 40):
        c.vline(px_p, 14, 28, wood[1])
        c.vline(px_p + 1, 14, 28, cedar[4] if px_p == 4 else wood[3])

    # Draped side tie-back curtains (x=3..6 & x=39..42, y=15..26)
    for side_x, is_left in [(3, True), (39, False)]:
        for cy in range(15, 26):
            w_curt = 3 if cy not in (20, 21) else 2
            x0 = side_x if is_left else side_x + (3 - w_curt)
            c.px(x0, cy, stripe_ramp[0])
            c.px(x0 + 1, cy, stripe_ramp[3 if is_left else 2])
            if w_curt == 3:
                c.px(x0 + 2, cy, stripe_ramp[2 if is_left else 1])
        # Gold/straw tie-back cord at y=20
        c.hline(side_x, side_x + 2, 20, yel[4])

    # 3/4 Pitched Striped Canopy (y=1..15)
    # Ridge pole + brass ball finials (y=1)
    c.hline(7, 38, 1, wood[2])
    c.hline(8, 37, 1, cedar[4])
    c.rect(6, 1, 7, 2, yel[5])
    c.rect(38, 1, 39, 2, yel[4])

    # Sloped canopy surface (y=2..11): widens from x=6..39 (34px) to x=2..43 (42px)
    for y in range(2, 12):
        t = (y - 2) / 9.0
        left_x = int(round(6 - 4 * t))
        right_x = int(round(39 + 4 * t))
        span = max(1, right_x - left_x + 1)
        for x in range(left_x, right_x + 1):
            rel = (x - left_x) / span
            s_idx = min(6, int(rel * 7))
            in_stripe_pos = (rel * 7) - s_idx
            is_accent = (s_idx % 2 == 0)
            # Outline at extreme left/right roof edges
            if x == left_x or x == right_x:
                c.px(x, y, stripe_ramp[0] if is_accent else cream[0])
                continue
            # Top-left to bottom-right sunlight gradient
            sun_bias = (1.0 - t * 0.7) + (0.25 if rel < 0.45 else -0.15)
            if y == 11:
                # Eave bend highlight!
                col = stripe_ramp[5] if is_accent else cream[6]
            elif is_accent:
                if in_stripe_pos > 0.84:
                    col = stripe_ramp[2]
                elif sun_bias > 0.85:
                    col = stripe_ramp[5]
                elif sun_bias > 0.50:
                    col = stripe_ramp[4]
                else:
                    col = stripe_ramp[3]
            else:
                if in_stripe_pos > 0.84:
                    col = cream[3]
                elif sun_bias > 0.80:
                    col = cream[6]
                elif sun_bias > 0.45:
                    col = cream[5]
                else:
                    col = cream[4]
            c.px(x, y, col)

    # Scalloped / draped vertical valance (y=12..15, x=2..43, 7 stripes of 6px each)
    for x in range(2, 44):
        s_idx = min(6, (x - 2) // 6)
        local_x = (x - 2) % 6
        is_accent = (s_idx % 2 == 0)
        # Scallop arch drops to y=15 in center (local_x 1..4) and notches to y=14 at seams (0, 5)
        bot_y = 15 if local_x in (1, 2, 3, 4) else 14
        for y in range(12, bot_y + 1):
            if x in (2, 43):
                c.px(x, y, stripe_ramp[0] if is_accent else cream[0])
            elif y == bot_y:
                c.px(x, y, scallop_trim)
            else:
                if is_accent:
                    col = stripe_ramp[2] if (y == 12 and s_idx < 4) else stripe_ramp[1]
                else:
                    col = cream[3] if (y == 12 and s_idx < 4) else cream[2]
                if local_x == 5:
                    col = stripe_ramp[0] if is_accent else cream[1]
                c.px(x, y, col)
        # Under-valance 1px dark shadow
        c.px(x, bot_y + 1, ink[0])

    # 3/4 Counter below (x=4..41, y=20..29)
    c.rect(4, 20, 41, 29, wood[0])
    # 3/4 Countertop (y=20..23)
    if bamboo_counter:
        c.rect(5, 20, 40, 22, straw[5])
        for bx in range(6, 40, 3):
            c.px(bx, 21, straw[4])
        c.hline(5, 40, 23, cedar[4])
    else:
        c.rect(5, 20, 40, 22, cedar[6])
        c.hline(5, 40, 21, cedar[5])
        c.hline(5, 40, 23, cedar[4])
    c.hline(5, 40, 24, wood[1])  # under-lip shadow
    # Counter front apron (y=25..28)
    for x in range(5, 41):
        if bamboo_counter:
            col = straw[3] if (x % 2 == 0) else cedar[3]
            if x > 32:
                col = straw[2] if (x % 2 == 0) else cedar[2]
            c.vline(x, 25, 28, col)
            c.px(x, 26, wood[2])
        else:
            if (x - 5) % 4 == 0:
                c.vline(x, 25, 28, wood[1])
            else:
                c.vline(x, 25, 28, cedar[3] if x < 28 else wood[3])


# ---------------------------------------------------------------------------
# 2. mk-ogv2-coast-tent-blue.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def draw_coast_tent_blue(R: dict[str, list[RGBA]], allowed: set[tuple[int, int, int]]) -> Canvas:
    c = Canvas(48, 32, allowed)
    _draw_tent_shell(c, R, R["blue"], R["cream"][5], bamboo_counter=False)

    blue = R["blue"]
    navy = R["navy"]
    white = R["white"]
    cw = R["coolwhite"]
    pink = R["pink"]
    teal = R["teal"]
    glass = R["glass"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    straw = R["straw"]
    wood = R["wood"]
    ink = R["ink"]

    # Warm fairy bulbs under eaves
    for bx in (11, 19, 27, 35):
        c.px(bx, 16, yel[5])
        c.px(bx, 17, org[4])

    # Blue-and-white wave cloth banner on counter front (x=17..28, y=23..28)
    c.rect(17, 23, 28, 28, blue[0])
    c.rect(18, 24, 27, 27, blue[3])
    c.hline(18, 27, 24, blue[4])
    for wx in range(19, 27):
        c.px(wx, 26 if wx % 2 == 0 else 25, white[6])
    c.px(18, 28, yel[4])
    c.px(27, 28, yel[4])

    # 1) Seashell display tray (x=6..13, y=19..22)
    c.rect(6, 20, 13, 22, navy[1])
    # Pink spiral conch
    c.rect(7, 19, 9, 21, pink[4])
    c.px(7, 19, pink[5])
    c.px(9, 21, pink[2])
    # White fluted scallop + sea-teal starfish
    c.rect(10, 19, 11, 20, white[6])
    c.px(11, 20, cw[3])
    c.px(12, 20, teal[5])
    c.px(12, 21, teal[3])

    # 2) Harbor snacks basket & taiyaki skewers (x=15..22, y=18..22)
    c.rect(15, 20, 20, 22, straw[2])
    c.hline(16, 19, 21, straw[4])
    # Golden fish pastries / snacks
    c.rect(16, 18, 17, 19, org[4])
    c.px(16, 18, yel[5])
    c.rect(18, 18, 19, 19, org[5])
    c.px(19, 19, org[3])
    # Colorful snack bag beside basket
    c.rect(21, 18, 22, 21, red[4])
    c.px(21, 19, yel[5])
    c.px(22, 18, white[6])

    # 3) Chilled coastal drinks & sodas (x=24..30, y=17..22)
    # Tall sea-blue bottle
    c.vline(24, 18, 21, glass[5])
    c.vline(25, 18, 21, teal[3])
    c.px(24, 17, white[6])
    # Iced ocean-ade cup with red straw
    c.rect(27, 19, 28, 21, glass[5])
    c.px(27, 19, white[6])
    c.px(28, 20, glass[3])
    c.px(28, 17, red[4])
    c.px(28, 18, red[4])
    # Citrus cooler bottle
    c.vline(30, 18, 21, yel[5])
    c.px(30, 17, teal[4])

    # 4) Souvenir coastal monster plushies on wooden riser (x=32..39, y=16..22)
    c.rect(32, 20, 39, 22, wood[2])
    # Round sky-blue sea-spirit plushie (x=32..35, y=16..20)
    c.rect(32, 17, 35, 20, blue[4])
    c.hline(33, 34, 16, blue[5])
    c.rect(33, 19, 34, 20, white[6])
    c.px(32, 18, ink[0])
    c.px(34, 18, ink[0])
    c.px(35, 17, yel[4])  # cute fin
    # Coral-pink shell plushie (x=36..39, y=17..20)
    c.rect(36, 17, 39, 20, pink[4])
    c.px(37, 16, pink[5])
    c.px(38, 16, pink[3])
    c.px(37, 19, white[6])
    c.px(36, 18, ink[0])
    c.px(38, 18, ink[0])

    return c


# ---------------------------------------------------------------------------
# 3. mk-ogv2-coast-tent-orange.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def draw_coast_tent_orange(R: dict[str, list[RGBA]], allowed: set[tuple[int, int, int]]) -> Canvas:
    c = Canvas(48, 32, allowed)
    _draw_tent_shell(c, R, R["orange"], R["yellow"][5], bamboo_counter=True)

    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    pink = R["pink"]
    teal = R["teal"]
    green = R["green"]
    fol = R["foliage"]
    blue = R["blue"]
    glass = R["glass"]
    steel = R["steel"]
    white = R["white"]
    wood = R["wood"]

    # Colorful festival bunting flags under eaves
    for fx, fcol in [(10, teal[4]), (16, yel[5]), (22, pink[4]), (28, green[4]), (34, yel[5])]:
        c.hline(fx, fx + 1, 16, fcol)
        c.px(fx, 17, fcol)

    # Tropical sun cloth banner on bamboo counter front (x=17..28, y=23..28)
    c.rect(17, 23, 28, 28, org[0])
    c.rect(18, 24, 27, 27, org[3])
    c.hline(18, 27, 24, teal[4])
    c.rect(22, 25, 23, 26, yel[5])
    c.px(21, 26, yel[4])
    c.px(24, 25, yel[4])

    # 1) Tropical Shaved-Ice Machine & 3 Syrup Cups (x=6..16, y=16..22)
    # Vintage teal-and-silver ice shaver (x=6..10, y=16..21)
    c.rect(7, 17, 9, 21, teal[3])
    c.vline(7, 17, 20, teal[5])
    c.hline(7, 9, 16, steel[5])
    c.px(10, 17, steel[6])  # hand wheel
    c.px(10, 18, steel[4])
    c.px(8, 19, white[6])   # ice block
    # 3 tall shaved-ice cups (strawberry, mango, melon) at x=11..16
    for cx_cup, top_c, mid_c in [(11, red[4], pink[4]), (13, org[4], yel[5]), (15, green[4], green[5])]:
        c.rect(cx_cup, 20, cx_cup + 1, 21, glass[5])
        c.hline(cx_cup, cx_cup + 1, 19, white[6])
        c.px(cx_cup, 18, top_c)
        c.px(cx_cup + 1, 18, mid_c)

    # 2) Overflowing Tropical Fruit Bowls (x=18..29, y=17..22)
    # Bowl 1: Golden pineapple + bananas (x=18..23)
    c.rect(18, 20, 23, 22, wood[3])
    c.hline(18, 23, 20, wood[4])
    # Spiky pineapple
    c.rect(19, 18, 20, 20, yel[4])
    c.px(19, 18, yel[5])
    c.px(19, 16, fol[5])
    c.px(20, 17, fol[4])
    c.px(18, 17, fol[3])
    # Bananas
    c.hline(21, 23, 19, yel[5])
    c.px(22, 18, yel[4])

    # Bowl 2: Watermelon wedges & bright tangerines (x=24..29)
    c.rect(24, 20, 29, 22, wood[2])
    c.hline(24, 29, 20, wood[4])
    # Watermelon wedge
    c.hline(25, 27, 19, green[3])
    c.hline(25, 26, 18, red[4])
    c.px(26, 17, red[3])
    # Tangerines
    c.rect(28, 18, 29, 19, org[5])
    c.px(29, 19, org[3])

    # 3) Colorful Beach Toys (x=31..43, y=17..23)
    # Striped red-white-blue beach ball (x=31..34, y=18..21)
    c.rect(31, 18, 34, 21, white[6])
    c.hline(31, 32, 18, red[4])
    c.px(31, 19, red[4])
    c.hline(33, 34, 20, blue[4])
    c.px(33, 21, blue[3])
    c.px(32, 19, yel[5])
    # Yellow sand bucket & red mini shovel (x=36..39, y=18..21)
    c.rect(36, 19, 38, 21, yel[4])
    c.vline(36, 19, 21, yel[5])
    c.hline(36, 38, 18, teal[4])
    c.vline(39, 17, 20, red[4])
    # Inflatable coral-and-white swim ring hanging on right post (x=39..43, y=19..23)
    c.frame(40, 19, 43, 23, org[4])
    c.px(40, 19, white[6])
    c.px(41, 19, org[5])
    c.px(43, 21, white[6])
    c.px(41, 23, org[2])
    c.rect(41, 20, 42, 22, R["ink"][0])

    return c


# ---------------------------------------------------------------------------
# 4. mk-ogv2-coast-sailboat.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def draw_coast_sailboat(R: dict[str, list[RGBA]], allowed: set[tuple[int, int, int]]) -> Canvas:
    c = Canvas(48, 48, allowed)
    navy = R["navy"]
    blue = R["blue"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    wood = R["wood"]
    cedar = R["cedar"]
    fw = R["floorwood"]
    straw = R["straw"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]

    # Hull curve helpers across x=4..41 (bow at left-front x=4, transom stern at right-back x=41)
    def hull_bounds(x: int) -> tuple[int, int, int]:
        u = (x - 4) / 37.0  # 0.0 at bow -> 1.0 at stern
        # Far (north) gunwale arcs from (4, 32) up to y=25 around midships/aft, ending at (41, 27)
        y_far = int(round(32 - 5.0 * u - 5.2 * math.sin(math.pi * (u ** 0.85))))
        # Near (south) gunwale arcs from (4, 33) down to y=36 across midships, rising to (41, 34)
        y_near = int(round(33 + 1.0 * u + 3.4 * math.sin(math.pi * u)))
        # Exterior chine / waterline arcs from (4, 35) down to y=42 across midships, rising to (41, 39)
        y_chine = int(round(35 + 4.0 * u + 4.6 * math.sin(math.pi * u)))
        return y_far, max(y_far + 1, y_near), max(y_near + 1, y_chine)

    # 1) Opaque marine water reflection & wake shadow beneath hull (y=37..46)
    for x in range(5, 45):
        xc = min(41, max(4, x - 2))
        _, _, y_ch = hull_bounds(xc)
        c.vline(x, y_ch + 1, y_ch + 3, navy[0])
        c.px(x, y_ch + 4, glass[1])
        if x % 3 != 0:
            c.px(x, y_ch + 5, glass[2])
    # Crisp white/cyan seafoam wake glints along bow & stern chine
    for wx, wy in [(6, 38), (7, 39), (9, 40), (12, 42), (37, 42), (40, 41), (43, 40)]:
        c.px(wx, wy, glass[5] if wx % 2 == 0 else teal[4])

    # 2) Wooden bowsprit projecting forward-left (x=1..6, y=30..32)
    c.line(1, 30, 5, 32, cedar[5])
    c.line(1, 31, 5, 33, wood[1])
    c.px(1, 30, yel[4])

    # 3) True 3/4 Open Boat Hull: far gunwale, curved interior timber deck + benches, near gunwale, white/navy hull side
    for x in range(4, 42):
        y_far, y_near, y_chine = hull_bounds(x)

        # Far gunwale outline & sunlit wooden/white rail
        c.px(x, y_far - 1, navy[0])
        c.px(x, y_far, white[5] if x < 30 else cw[4])
        if y_near - y_far >= 2:
            c.px(x, y_far + 1, cedar[4])

        # Open interior timber deck (visible from 3/4 above!)
        for y in range(y_far + 2, y_near):
            if y == y_far + 2:
                # Recessed shadow directly under far gunwale
                col = wood[1] if x > 10 else cedar[4]
            elif x <= 11:
                # Raised triangular cedar foredeck at bow
                col = cedar[5] if (y % 2 == 0) else cedar[4]
            else:
                # Planked teak deck sole with horizontal seams & hull ribs
                if y % 2 == 0:
                    col = fw[4] if x < 32 else fw[3]
                else:
                    col = fw[3] if x < 32 else fw[2]
                if x in (17, 27, 35):
                    col = wood[2]  # curved interior rib frames
            c.px(x, y, col)

        # Thwart wooden benches spanning across the open interior!
        if x in (14, 15, 21, 22, 23, 30, 31) or x >= 38:
            for y in range(y_far + 1, y_near):
                c.px(x, y, cedar[6] if x in (14, 21, 30, 38) else cedar[5])
        elif x in (16, 24, 32):
            # 1px bench shadow on interior sole
            for y in range(y_far + 2, y_near):
                c.px(x, y, wood[1])

        # Near (south) gunwale cap-rail catching top-left sun
        c.px(x, y_near, white[6] if x < 34 else cw[4])
        if y_near - 1 > y_far + 1:
            c.px(x, y_near - 1, cedar[3])

        # Exterior 3D curved white-and-navy hull side (y_near+1 .. y_chine)
        side_h = max(1, y_chine - y_near)
        for dy in range(1, side_h + 1):
            y = y_near + dy
            if dy == side_h:
                col = navy[0]
            elif dy == side_h - 1:
                col = navy[1] if x > 22 else blue[2]
            elif dy == side_h - 2 and side_h >= 4:
                col = blue[3] if x < 26 else navy[2]
            elif dy == side_h - 3 and side_h >= 5:
                col = yel[4] if x < 30 else cream[3]  # brass cove pinstripe
            else:
                col = white[6] if x < 16 else (white[5] if x < 30 else cw[3])
            c.px(x, y, col)

    # Bow stem outline & coiled anchor rope on foredeck
    c.vline(4, 31, 35, navy[0])
    c.rect(8, 31, 10, 32, straw[4])
    c.px(8, 31, straw[5])
    c.px(10, 32, straw[2])

    # Red-and-white coastal life-ring resting in aft cockpit (x=34..37, y=27..30)
    c.frame(34, 27, 37, 30, red[4])
    c.px(34, 27, white[6])
    c.px(37, 28, white[6])
    c.px(35, 30, white[6])

    # Transom stern bevel & wooden rudder + tiller (x=41..45, y=27..39)
    c.vline(41, 27, 39, cw[2])
    c.vline(42, 28, 38, navy[0])
    c.rect(43, 30, 44, 38, wood[2])
    c.vline(43, 30, 37, cedar[4])
    c.vline(45, 32, 37, wood[0])
    c.line(39, 28, 43, 30, cedar[5])  # tiller arm reaching into stern cockpit

    # 4) Wooden Mast stepping visibly INSIDE the center bench (x=21..22, y=2..31)
    c.vline(21, 2, 31, cedar[5])
    c.vline(22, 2, 31, wood[2])
    c.hline(21, 22, 31, yel[4])  # brass mast-step collar on center bench!
    c.line(23, 31, 26, 32, wood[1])  # mast shadow inside deck

    # Fluttering coastal pennant at masthead (y=1..3, x=22..29)
    c.hline(22, 27, 1, org[5])
    c.hline(23, 29, 2, org[4])
    c.hline(23, 26, 3, blue[4])

    # 5) Wooden Boom (y=23..24, x=23..43) — sits cleanly ABOVE y=25 so open hull interior stays 100% visible!
    c.hline(23, 43, 23, cedar[5])
    c.hline(23, 43, 24, wood[1])

    # 6) Billowing Sunlit Cream Mainsail with Curved Ocean-Blue Stripe (x=23..43, y=4..22)
    for y in range(4, 23):
        v = (y - 4) / 18.0  # 0 at head -> 1 at boom
        # Luff bows 1px left in mid-belly with wind; leech sweeps out in a full curve to x=43
        x_left = 23
        x_right = int(round(24 + 19.0 * (v ** 0.68) + 1.8 * math.sin(math.pi * v)))
        x_right = min(43, x_right)
        span = max(1, x_right - x_left + 1)
        for x in range(x_left, x_right + 1):
            h_rel = (x - x_left) / span
            # Curved stripe band following 3D sail belly
            belly_dip = int(round(1.6 * math.sin(math.pi * h_rel)))
            stripe_y = y - belly_dip
            is_edge = (x == x_right) or (y == 4)
            if is_edge:
                c.px(x, y, cream[1] if h_rel < 0.6 else cream[0])
                continue
            if 13 <= stripe_y <= 15:
                col = blue[5] if h_rel < 0.25 else (blue[4] if h_rel < 0.65 else blue[3])
                if stripe_y == 15 and h_rel > 0.7:
                    col = blue[2]
            elif stripe_y == 11:
                col = blue[4] if h_rel < 0.5 else blue[3]
            else:
                # Rich wind-filled cream shading (top-left sunlit -> lower-right curved shade)
                lum = (1.0 - 0.45 * v) - 0.55 * h_rel
                if lum > 0.52:
                    col = cream[6]
                elif lum > 0.22:
                    col = cream[5]
                elif lum > -0.05:
                    col = cream[4]
                else:
                    col = cream[3]
                if y in (8, 18) and x % 2 == 0 and col == cream[5]:
                    col = cream[4]  # subtle reef panel seam
            c.px(x, y, col)

    # 7) Billowing Foresail / Jib (x=6..19, y=6..25) — raised foot clears foredeck!
    for y in range(6, 26):
        v = (y - 6) / 19.0
        x_left = int(round(20 - 14.0 * (v ** 0.88)))
        # Curved trailing leech of jib bows gracefully to x=19..20 then arcs up at foot y=23..25
        if y <= 22:
            x_right = int(round(20 - 1.5 * v + 1.2 * math.sin(math.pi * v)))
        else:
            x_right = int(round(19 - (y - 22) * 3.5))
        if x_left > x_right:
            continue
        span = max(1, x_right - x_left + 1)
        for x in range(x_left, x_right + 1):
            h_rel = (x - x_left) / span
            if x == x_left or x == x_right or (y >= 23 and x >= x_right - 1):
                c.px(x, y, cream[1])
            elif 17 <= y <= 18:
                c.px(x, y, blue[5] if h_rel < 0.45 else blue[3])
            else:
                c.px(x, y, cream[6] if (h_rel < 0.55 and y < 19) else cream[5])

    # Taut forestay & sheet line to bowsprit tip
    c.line(6, 25, 2, 30, cream[1])
    c.line(13, 24, 15, 28, cream[2])

    return c


# ---------------------------------------------------------------------------
# 5. mk-ogv2-coast-jar-b.png (16x16, 1x1)
# ---------------------------------------------------------------------------
def draw_coast_jar_b(R: dict[str, list[RGBA]], allowed: set[tuple[int, int, int]]) -> Canvas:
    c = Canvas(16, 16, allowed)
    teal = R["teal"]
    straw = R["straw"]
    wood = R["wood"]
    cream = R["cream"]
    white = R["white"]
    ink = R["ink"]
    pav = R["pavement"]

    # Opaque bottom-right ground drop shadow
    c.hline(10, 13, 12, ink[0])
    c.px(14, 12, pav[0])
    c.hline(9, 13, 13, ink[0])
    c.px(14, 13, pav[0])
    c.hline(5, 12, 14, ink[0])
    c.hline(13, 14, 14, pav[0])
    c.hline(6, 12, 15, pav[0])

    # 3/4 Elliptical Rim Opening (y=1..4, x=4..10) with dark hollow mouth
    c.px(5, 1, teal[0])
    c.px(6, 1, teal[4])
    c.px(7, 1, teal[5])
    c.px(8, 1, teal[3])
    c.px(9, 1, teal[0])

    c.px(4, 2, teal[0])
    c.px(5, 2, teal[4])
    c.hline(6, 8, 2, ink[0])   # deep dark interior mouth
    c.px(9, 2, teal[1])
    c.px(10, 2, teal[0])

    c.px(4, 3, teal[0])
    c.px(5, 3, teal[5])
    c.hline(6, 7, 3, teal[0])  # shaded inner throat
    c.px(8, 3, teal[2])
    c.px(9, 3, teal[3])
    c.px(10, 3, teal[0])

    # Sunlit front rim lip (y=4)
    c.px(4, 4, teal[0])
    c.px(5, 4, teal[5])
    c.px(6, 4, white[6])
    c.px(7, 4, teal[5])
    c.px(8, 4, teal[4])
    c.px(9, 4, teal[2])
    c.px(10, 4, teal[0])

    # Neck + amphora ear-handles + woven cord collar (y=5..7)
    c.px(3, 5, teal[0])
    c.px(4, 5, teal[4])
    c.hline(5, 8, 5, teal[2])
    c.px(9, 5, teal[1])
    c.px(10, 5, teal[2])
    c.px(11, 5, teal[0])

    # y=6: left/right handles + sunlit braided straw cord band
    c.px(2, 6, teal[0])
    c.px(3, 6, teal[4])
    c.px(4, 6, straw[4])
    c.px(5, 6, straw[5])
    c.px(6, 6, straw[4])
    c.px(7, 6, straw[5])
    c.px(8, 6, straw[3])
    c.px(9, 6, straw[2])
    c.px(10, 6, wood[1])
    c.px(11, 6, teal[2])
    c.px(12, 6, teal[0])

    # y=7: lower cord band + knot + handle joins
    c.px(2, 7, teal[0])
    c.px(3, 7, teal[3])
    c.px(4, 7, wood[1])
    c.px(5, 7, straw[3])
    c.px(6, 7, straw[5])  # cord knot highlight
    c.px(7, 7, straw[2])
    c.px(8, 7, straw[2])
    c.px(9, 7, straw[1])
    c.px(10, 7, teal[1])
    c.px(11, 7, teal[1])
    c.px(12, 7, teal[0])

    # Glazed Sea-Green Amphora Belly (y=8..12) with glossy teal highlight curve
    belly_rows = [
        # y=8
        (8, 2, [teal[0], teal[3], white[6], teal[5], teal[4], teal[3], teal[3], teal[2], teal[1], teal[2], teal[0]]),
        # y=9
        (9, 2, [teal[0], teal[3], teal[5], teal[5], teal[4], teal[3], teal[2], teal[2], teal[1], teal[2], teal[0]]),
        # y=10
        (10, 2, [teal[0], teal[2], teal[4], teal[4], teal[3], teal[3], teal[2], teal[1], teal[1], teal[2], teal[0]]),
        # y=11
        (11, 2, [teal[0], teal[2], teal[3], teal[4], teal[3], teal[2], teal[2], teal[1], teal[1], teal[0]]),
    ]
    for ry, x0, cols in belly_rows:
        for i, col in enumerate(cols):
            c.px(x0 + i, ry, col)
    c.px(12, 11, ink[0])

    # y=12: tapering lower belly
    for i, col in enumerate([teal[0], teal[2], teal[3], teal[2], teal[2], teal[1], teal[1], teal[0]]):
        c.px(3 + i, 12, col)

    # y=13: unglazed ceramic foot ring
    for i, col in enumerate([teal[0], cream[3], cream[4], cream[3], cream[2], teal[1], teal[0]]):
        c.px(4 + i, 13, col)
    c.hline(5, 9, 14, teal[0])

    return c


# ---------------------------------------------------------------------------
# 6. mk-ogv2-h-fridge.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def draw_h_fridge(R: dict[str, list[RGBA]], allowed: set[tuple[int, int, int]]) -> Canvas:
    c = Canvas(16, 32, allowed)
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    steel = R["steel"]
    wood = R["wood"]
    cedar = R["cedar"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    teal = R["teal"]
    blue = R["blue"]
    pink = R["pink"]
    green = R["green"]
    fol = R["foliage"]
    ink = R["ink"]
    pav = R["pavement"]

    # Bottom-right ground drop shadow
    c.vline(14, 24, 30, ink[0])
    c.vline(15, 26, 30, pav[0])
    c.hline(2, 13, 30, ink[0])
    c.hline(3, 14, 31, pav[0])

    # --- 3/4 Sunlit Top Surface (y=4..10, x=1..13, ~31% height) ---
    c.hline(2, 12, 4, cw[0])
    c.rect(1, 5, 13, 10, cw[0])
    c.rect(2, 5, 11, 9, cream[6])
    c.hline(2, 10, 8, white[6])
    c.hline(2, 10, 9, white[6])
    c.vline(12, 5, 9, cw[3])
    # Rounded front crown edge of fridge top (y=10)
    c.hline(2, 10, 10, white[6])
    c.px(11, 10, white[5])
    c.px(12, 10, cw[3])

    # Small Fruit Bowl on Top-Left (x=3..8, y=1..7)
    c.hline(5, 8, 7, white[2])  # cast shadow on fridge top
    # Wooden bowl rim & base (y=4..6)
    c.hline(3, 8, 4, wood[1])
    c.hline(3, 8, 5, cedar[4])
    c.px(3, 5, cedar[6])
    c.px(4, 5, cedar[5])
    c.px(8, 5, wood[2])
    c.hline(4, 7, 6, wood[2])
    c.px(5, 6, cedar[4])
    # Red apple + sunny citrus + green leaf in bowl (y=1..4)
    c.px(5, 1, fol[5])
    c.rect(4, 2, 5, 4, red[4])
    c.px(4, 2, pink[5])
    c.px(5, 4, red[3])
    c.rect(6, 2, 7, 4, org[4])
    c.px(6, 2, yel[5])
    c.px(7, 3, yel[4])

    # Cozy Ceramic Mug on Top-Right (x=9..12, y=3..7)
    c.hline(10, 12, 7, white[2])  # mug shadow on top
    c.hline(9, 11, 3, white[6])
    c.px(10, 3, wood[2])          # warm cocoa/coffee peek
    c.rect(9, 4, 11, 6, teal[4])
    c.vline(9, 4, 6, teal[5])
    c.vline(11, 4, 6, teal[2])
    c.vline(12, 4, 5, teal[3])    # mug ear-handle

    # --- Upper Freezer Door (y=11..17, x=1..13) ---
    for y in range(11, 18):
        c.px(1, y, cw[1])
        c.px(2, y, white[6])      # sunlit rounded left door edge
        for x in range(3, 10):
            c.px(x, y, white[5] if y < 16 else white[4])
        c.px(10, y, white[4])
        c.px(11, y, cw[3])        # 3/4 right side thickness
        c.px(12, y, cw[2])
        c.px(13, y, steel[1])

    # Brushed silver freezer handle (x=3, y=12..16)
    c.vline(3, 12, 15, steel[6])
    c.px(3, 16, steel[4])
    c.vline(4, 13, 16, white[2])

    # Freezer magnets: star magnet + pinned cream memo note
    c.px(6, 12, yel[5])
    c.px(7, 12, org[4])
    c.rect(8, 13, 10, 16, cream[6])
    c.px(9, 13, red[4])           # red dot magnet holding note
    c.hline(8, 9, 15, cw[2])      # tiny scribble line

    # Recessed Door Gasket Seam (y=18)
    c.px(1, 18, cw[0])
    c.hline(2, 10, 18, cw[1])
    c.hline(11, 12, 18, steel[2])
    c.px(13, 18, steel[1])

    # --- Lower Main Fridge Door (y=19..28, x=1..13) ---
    c.px(1, 19, cw[1])
    c.hline(2, 9, 19, white[6])   # top lip highlight
    c.px(10, 19, white[4])
    c.px(11, 19, cw[3])
    c.px(12, 19, cw[2])
    c.px(13, 19, steel[1])

    for y in range(20, 28):
        c.px(1, y, cw[1])
        c.px(2, y, white[6])
        face = white[5] if y < 25 else white[4]
        for x in range(3, 10):
            c.px(x, y, face)
        c.px(10, y, white[4] if y < 25 else white[3])
        c.px(11, y, cw[3])
        c.px(12, y, cw[2])
        c.px(13, y, steel[1])

    # Rounded bottom door bevel (y=28)
    c.px(1, 28, cw[0])
    c.hline(2, 9, 28, white[3])
    c.hline(10, 12, 28, cw[2])
    c.px(13, 28, steel[1])

    # Brushed silver lower fridge handle (x=3, y=20..25)
    c.vline(3, 20, 23, steel[6])
    c.vline(3, 24, 25, steel[4])
    c.vline(4, 21, 25, white[2])

    # Colorful lower door magnets (blue fish/wave, green clover, pink berry)
    c.px(6, 21, blue[5])
    c.px(7, 21, blue[3])
    c.px(9, 23, green[4])
    c.px(9, 24, green[2])
    c.px(7, 25, pink[4])
    c.px(8, 25, red[3])

    # Base steel kickplate grille & levelling feet (y=29)
    c.hline(2, 3, 29, steel[0])
    c.hline(4, 9, 29, steel[2])
    c.px(5, 29, steel[4])
    c.px(7, 29, steel[4])
    c.px(9, 29, steel[4])
    c.hline(10, 12, 29, steel[0])
    c.px(13, 29, ink[0])

    return c


def main() -> None:
    ramps, allowed = load_ramps(PALETTE_PATH)
    targets = [
        ("mk-ogv2-coast-office.png", draw_coast_office),
        ("mk-ogv2-coast-tent-blue.png", draw_coast_tent_blue),
        ("mk-ogv2-coast-tent-orange.png", draw_coast_tent_orange),
        ("mk-ogv2-coast-sailboat.png", draw_coast_sailboat),
        ("mk-ogv2-coast-jar-b.png", draw_coast_jar_b),
        ("mk-ogv2-h-fridge.png", draw_h_fridge),
    ]
    for filename, fn in targets:
        canvas = fn(ramps, allowed)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Wrote {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
