#!/usr/bin/env python3
"""Modern Objects 2000 — Batch c14_b01 (도시 공원 벤치·파고라·분수·정자 10종).

Blank-slate 1-Pass Carbon Medium (gemini-4-carbon, medium) pixel-art generator.
Enforces:
- 100% locked palette (`harness/object-gen-v2/palettes/fable-city.json`, pv=0)
- Strict binary alpha (0 or 255, av=0)
- Zero pure black (#000000 = 0px)
- Form-Class A/B/C 3/4 orthographic physical-depth grammar
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"
CATALOG_PATH = HERE.parent / "catalog.json"
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> RGBA:
    s = hx.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def _load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [_hex_to_rgba(c) for c in cols] for k, cols in data["ramps"].items()}


PAL = _load_ramps()


class Canvas:
    """Crisp binary-alpha pixel canvas locked to fable-city ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 2)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 2)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                dy = (y - cy) / max(0.001, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


# ---------------------------------------------------------------------------
# 1. mo2k-c14-park-bench-wood (3x2 = 48x32, Form-Class A)
#    Classic slatted warm-oak and black scrolled cast-iron park bench
#    with a forgotten newspaper and coffee cup
# ---------------------------------------------------------------------------
def gen_park_bench_wood() -> Image.Image:
    cv = Canvas(48, 32)
    wd = PAL["wood"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    cr = PAL["cream"]

    # Ground contact shadow (shifted bottom-right for top-left daylight)
    cv.rect(5, 27, 45, 29, pv[0])
    cv.hline(7, 44, 30, pv[0])
    cv.hline(6, 43, 26, pv[1])

    # Recessed rear cast-iron legs (depth-offset higher & darker)
    for lx in (6, 23, 40):
        cv.rect(lx, 22, lx + 1, 26, kr[0])
        cv.p(lx, 26, kr[1])

    # Backrest vertical iron straps behind slats
    for sx in (7, 23, 39):
        cv.rect(sx, 4, sx + 1, 16, kr[1])
        cv.vline(sx, 4, 15, kr[2])

    # 3 horizontal warm-oak backrest slats (strictly parallel horizontal, Class A)
    # Top crest rail (y=4..7) with subtle curved crown top & end ears
    cv.hline(5, 42, 4, wd[1])
    cv.hline(8, 39, 3, wd[1])
    cv.hline(8, 39, 4, cd[5])
    cv.hline(5, 42, 5, cd[4])
    cv.hline(5, 42, 6, cd[3])
    cv.hline(5, 42, 7, wd[1])
    # Woodgrain & iron bolt heads on crest rail
    for gx in (11, 17, 28, 34):
        cv.p(gx, 5, cd[5])
        cv.p(gx + 1, 6, fw[3])
    for bx in (7, 23, 40):
        cv.p(bx, 5, st[3])

    # Middle backrest slat (y=9..11)
    cv.hline(5, 42, 8, kr[0])  # 1px gap/frame shadow
    cv.hline(5, 42, 9, cd[4])
    cv.hline(5, 42, 10, cd[3])
    cv.hline(5, 42, 11, wd[1])
    for gx in (10, 19, 26, 36):
        cv.p(gx, 9, cd[5])
        cv.p(gx + 2, 10, wd[3])
    for bx in (7, 23, 40):
        cv.p(bx, 9, kr[2])

    # Lower backrest slat (y=12..14)
    cv.hline(5, 42, 12, cd[3])
    cv.hline(5, 42, 13, wd[4])
    cv.hline(5, 42, 14, wd[0])

    # Class A 3/4 Seat Top Plane: 6px deep parallel seat slats (y=15..20)
    # + 1px crisp front bullnose (y=21) + 2px under-seat shadow apron (y=22..23)
    cv.rect(4, 15, 43, 20, cd[4])
    # Rear seat plank (y=15..16)
    cv.hline(4, 43, 15, cd[3])
    cv.hline(4, 43, 16, cd[4])
    # Seat plank groove
    cv.hline(4, 43, 17, wd[2])
    # Mid seat plank (y=18..19)
    cv.hline(4, 43, 18, cd[5])
    cv.hline(4, 43, 19, cd[4])
    # Front seat plank top + bullnose highlight (y=20..21)
    cv.hline(4, 43, 20, cd[5])
    cv.hline(4, 43, 21, cd[6])
    # Sunlit left-top plank highlights & subtle grain
    for gx in (8, 14, 21, 27, 35, 39):
        cv.p(gx, 18, cd[6])
        cv.p(gx + 1, 16, cd[5])
    # 2px under-seat eave shadow + cast-iron front tie-rod
    cv.hline(4, 43, 22, wd[1])
    cv.hline(5, 42, 23, kr[0])
    cv.hline(7, 40, 24, kr[2])
    # Center cast-iron support leg under front
    cv.rect(23, 22, 24, 27, kr[1])
    cv.p(23, 23, kr[3])

    # Scrolled Victorian cast-iron armrests & front legs (left x=3..6, right x=41..44)
    for side, ax in ((-1, 3), (1, 41)):
        # Outer armrest loop & top rail (3/4 depth from back y=11 to front volute y=17)
        cv.rect(ax, 12, ax + 3, 22, kr[1])
        cv.vline(ax, 12, 28, kr[0])
        cv.vline(ax + 3, 13, 28, kr[0])
        # Sunlit iron top strap of armrest
        cv.hline(ax, ax + 2, 11, kr[3])
        cv.hline(ax, ax + 3, 12, st[3])
        cv.hline(ax + 1, ax + 2, 13, kr[4])
        # Scrolled front volute spiral (y=14..20)
        cv.p(ax + 1, 15, st[4])
        cv.p(ax + 2, 16, kr[3])
        cv.p(ax + 1, 17, kr[0])  # hollow scroll eye
        cv.p(ax + 2, 18, st[3])
        cv.p(ax + 1, 19, kr[3])
        # Sturdy front leg + flanged foot pad (y=22..29)
        cv.rect(ax + 1, 22, ax + 2, 28, kr[2])
        cv.vline(ax + 1, 22, 28, kr[4])
        cv.hline(ax, ax + 3, 29, kr[1])
        cv.p(ax + 1, 29, st[3])

    # Storytelling Prop 1: Forgotten folded newspaper on left-center of seat (x=10..19, y=15..20)
    cv.rect(10, 16, 19, 20, wd[2])  # drop shadow on slats
    cv.rect(10, 15, 18, 19, wh[5])
    cv.hline(10, 17, 15, wh[6])
    cv.vline(10, 15, 19, wh[6])
    cv.hline(11, 18, 19, cw[3])
    cv.vline(18, 16, 19, cw[2])  # folded thickness edge
    # Newspaper masthead & photo block & text lines
    cv.hline(11, 14, 16, kr[3])
    cv.rect(15, 16, 17, 17, PAL["blue"][3])
    cv.hline(11, 13, 18, cw[2])
    cv.hline(15, 17, 18, cw[2])

    # Storytelling Prop 2: Takeaway coffee cup on right-center of seat (x=30..34, y=12..19)
    # Shadow on seat
    cv.rect(32, 17, 35, 19, wd[2])
    # Cup body
    cv.rect(30, 14, 33, 19, cr[5])
    cv.vline(33, 14, 19, cr[3])
    # Kraft cardboard sleeve
    cv.rect(30, 16, 33, 17, cd[3])
    cv.p(30, 16, cd[5])
    cv.p(33, 17, wd[2])
    # White domed takeaway lid (3/4 top cap)
    cv.hline(29, 34, 13, wh[5])
    cv.hline(30, 33, 12, wh[6])
    cv.p(34, 13, cw[3])
    cv.p(32, 12, wd[1])  # tiny sip hole

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c14-park-pergola-vine (4x3 = 64x48, Form-Class C)
#    Sun-dappled cedar garden pergola arbor draped with lush green vines
#    and purple wisteria blossoms shading a bench
# ---------------------------------------------------------------------------
def gen_park_pergola_vine() -> Image.Image:
    cv = Canvas(64, 48)
    wd = PAL["wood"]
    cd = PAL["cedar"]
    sn = PAL["stone"]
    pv = PAL["pavement"]
    fl = PAL["foliage"]
    lw = PAL["lawn"]
    gr = PAL["green"]
    nv = PAL["navy"]
    pk = PAL["pink"]
    wh = PAL["white"]
    ik = PAL["ink"]

    # Dappled arbor ground shadow pad (y=39..46)
    cv.rect(7, 40, 58, 45, pv[0])
    cv.hline(9, 56, 39, pv[1])
    cv.hline(9, 56, 46, pv[0])
    # Warm sun-dappled flecks on stone/ground under trellis
    for sx, sy in ((15, 42), (16, 42), (26, 44), (27, 44), (39, 41), (40, 41), (48, 43)):
        cv.p(sx, sy, pv[2])

    # Recessed Rear Cedar Posts (x=11..13, x=50..52, y=15..40 — higher & darker for 3/4 depth)
    for px in (11, 50):
        cv.rect(px, 15, px + 2, 38, wd[2])
        cv.vline(px, 15, 38, wd[3])
        cv.vline(px + 2, 15, 38, wd[0])
        # Rear stone plinth shoe
        cv.rect(px - 1, 38, px + 3, 40, sn[2])
        cv.hline(px - 1, px + 2, 38, sn[3])

    # Side lattice trellises connecting back post (11 / 50) to front post (6 / 55)
    for lx0, lx1 in ((8, 11), (52, 55)):
        for ly in range(18, 38, 4):
            cv.hline(lx0, lx1, ly, wd[2])
        cv.vline((lx0 + lx1) // 2, 17, 38, wd[1])

    # Shaded Wooden Garden Bench nestled inside pergola (x=18..45, y=26..41)
    # Bench back legs
    cv.rect(20, 36, 21, 39, wd[0])
    cv.rect(42, 36, 43, 39, wd[0])
    # Bench backrest slats (shaded under vine canopy with sun-flecks on left)
    cv.rect(19, 26, 44, 28, wd[3])
    cv.hline(19, 44, 26, cd[3])
    cv.hline(21, 29, 26, cd[5])  # sunbeam fleck
    cv.hline(19, 44, 28, wd[1])
    cv.rect(19, 30, 44, 31, wd[2])
    cv.hline(20, 27, 30, cd[4])
    # Bench 3/4 seat plane (4px top y=33..36 + 1px front lip y=37)
    cv.rect(18, 33, 45, 36, wd[4])
    cv.hline(18, 45, 33, wd[2])
    cv.hline(18, 45, 35, cd[3])
    cv.hline(20, 31, 34, cd[5])  # warm sun patch on left half of seat
    cv.hline(22, 29, 35, cd[6])
    cv.hline(18, 45, 37, cd[4])
    cv.hline(18, 45, 38, wd[0])
    # Bench armrests & front legs
    for bx in (18, 44):
        cv.rect(bx, 31, bx + 1, 41, wd[1])
        cv.p(bx, 31, cd[3])
        cv.vline(bx, 38, 41, wd[2])

    # Foreground Cedar Timber Posts (x=6..9 and x=54..57, y=15..45 — stepped down & sunlit!)
    for px in (6, 54):
        cv.rect(px, 15, px + 3, 42, cd[3])
        cv.vline(px, 15, 42, wd[1])
        cv.vline(px + 1, 16, 41, cd[5])
        cv.vline(px + 2, 16, 41, cd[4])
        cv.vline(px + 3, 15, 42, wd[0])
        # Wood grain knots
        cv.p(px + 1, 25, cd[4])
        cv.p(px + 2, 33, wd[3])
        # Carved 3/4 stone anchor plinths at y=41..45
        cv.rect(px - 1, 41, px + 4, 42, sn[5])
        cv.hline(px - 1, px + 4, 41, sn[3])
        cv.rect(px - 1, 43, px + 4, 45, sn[3])
        cv.vline(px - 1, 42, 45, sn[1])
        cv.vline(px + 4, 42, 45, sn[0])
        cv.p(px + 1, 43, sn[4])

    # Diagonal cedar knee braces under main front girder
    for i in range(5):
        cv.hline(10 + i, 11 + i, 20 - i, cd[3])
        cv.p(10 + i, 21 - i, wd[1])
        cv.hline(52 - i, 53 - i, 20 - i, cd[2])
        cv.p(53 - i, 21 - i, wd[0])

    # 3/4 Overhead Cedar Pergola Roof Trellis (y=3..16, x=2..61, strictly parallel orthographic!)
    # Rear main bearer beam (y=4..6)
    cv.rect(4, 4, 59, 6, wd[3])
    cv.hline(4, 59, 4, cd[3])
    cv.hline(4, 59, 6, wd[0])

    # 9 perpendicular cross-rafters running back-to-front (y=2..16)
    rafter_xs = [6, 13, 20, 27, 34, 41, 48, 55]
    for rx in rafter_xs:
        cv.rect(rx, 2, rx + 2, 16, cd[3])
        cv.vline(rx, 2, 16, cd[5])
        cv.vline(rx + 2, 2, 16, wd[1])
        cv.hline(rx, rx + 2, 2, wd[1])
        cv.hline(rx, rx + 2, 16, wd[0])

    # Top horizontal purlin slats across rafters (y=5, y=8, y=11)
    for py in (5, 8, 11):
        cv.hline(3, 60, py, cd[5])
        cv.hline(3, 60, py + 1, cd[3])

    # Front main girder beam with decorative scrolled rafter tails (x=2..61, y=13..16)
    cv.rect(3, 13, 60, 15, cd[4])
    cv.hline(4, 59, 13, cd[6])
    cv.hline(3, 60, 15, wd[2])
    cv.hline(4, 59, 16, wd[0])
    # Scrolled beam tails at x=2..4 and x=59..61
    cv.rect(2, 13, 3, 14, cd[5])
    cv.p(1, 13, cd[4])
    cv.rect(60, 13, 61, 14, cd[3])
    cv.p(62, 13, wd[2])

    # Organic Multi-Lobed Vine Foliage Canopy (Keyaki cluster grammar — zero smooth ovals!)
    leaf_clusters = [
        (9, 6, 4), (14, 4, 5), (19, 7, 4), (24, 5, 5), (29, 8, 4),
        (35, 4, 5), (40, 7, 5), (46, 5, 4), (51, 8, 5), (55, 6, 4),
        (11, 11, 4), (17, 12, 4), (26, 11, 4), (38, 11, 4), (44, 12, 4), (52, 12, 4),
    ]
    # Deep shadow leaf pockets first
    for cx, cy, r in leaf_clusters:
        for dy in range(-r + 1, r):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy * 1.4 <= r * r + ((cx + dx * 3 + dy * 5) % 3):
                    cv.p(cx + dx, cy + dy, fl[1])
    # Mid-green leaf tufts
    for cx, cy, r in leaf_clusters:
        for dy in range(-r + 1, r - 1):
            for dx in range(-r + 1, r):
                if dx * dx + dy * dy * 1.5 <= (r - 1) * (r - 1) + 1:
                    tone = fl[3] if (dx + dy) <= 0 else fl[2]
                    cv.p(cx + dx, cy + dy, tone)
        # Top-left sunlit leaf highlights (2..4px clusters)
        cv.p(cx - 1, cy - 1, lw[4])
        cv.p(cx, cy - 1, fl[4])
        if r >= 5:
            cv.p(cx - 2, cy - 1, fl[5])
            cv.p(cx - 1, cy - 2, lw[5])
            cv.p(cx + 1, cy, gr[3])

    # Climbing vine tendrils wrapping front posts (left x=6..10, right x=53..57)
    vine_pts = [
        (7, 18), (8, 19), (9, 20), (8, 21), (7, 22), (6, 23), (7, 24), (8, 25), (9, 27), (8, 29), (7, 31),
        (56, 18), (55, 19), (54, 20), (55, 22), (56, 23), (57, 25), (55, 27), (54, 29), (55, 31),
    ]
    for vx, vy in vine_pts:
        cv.p(vx, vy, fl[2])
        cv.p(vx - 1 if vx > 32 else vx + 1, vy, fl[4])
        if vy % 4 == 1:
            cv.p(vx, vy - 1, lw[4])

    # Cascading Purple/Lavender/Pink Wisteria Blossom Racemes hanging from trellis!
    # Each raceme tapers naturally downward from broad top cluster to delicate tip
    racemes = [
        (10, 12, 8), (14, 13, 6), (18, 11, 9), (23, 13, 5), (27, 12, 7),
        (33, 13, 6), (39, 11, 9), (43, 13, 6), (47, 12, 8), (52, 13, 7), (56, 14, 5),
    ]
    for rx, ry, length in racemes:
        for dy in range(length):
            y = ry + dy
            half = 2 if dy < 2 else (1 if dy < length - 2 else 0)
            for dx in range(-half, half + 1):
                x = rx + dx
                # Dappled lavender-purple + pink + sunlit white blossom petals
                if dy == 0:
                    col = ik[2] if dx > 0 else nv[4]
                elif dx < 0 and dy % 2 == 1:
                    col = wh[5] if dy < 4 else pk[4]
                elif dx == 0:
                    col = pk[4] if (dy + rx) % 2 == 0 else nv[5]
                else:
                    col = nv[3] if dy % 2 == 0 else pk[2]
                cv.p(x, y, col)
        # Tiny bright petal tip at bottom of raceme
        cv.p(rx, ry + length, pk[5])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c14-park-fountain-tier (3x3 = 48x48, Form-Class A)
#    Carved limestone two-tier circular park plaza fountain sparkling
#    with arcing blue water jets and white foam ripples
# ---------------------------------------------------------------------------
def gen_park_fountain_tier() -> Image.Image:
    cv = Canvas(48, 48)
    sn = PAL["stone"]
    cr = PAL["cream"]
    pv = PAL["pavement"]
    gl = PAL["glass"]
    bl = PAL["blue"]
    tl = PAL["teal"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]

    cx = 23.5

    # Ground elliptical contact shadow (shifted bottom-right)
    cv.ellipse_fill(cx + 1.0, 39.0, 21.5, 6.8, pv[0])
    cv.ellipse_fill(cx + 0.5, 38.0, 20.5, 6.2, pv[1])

    # Lower Plaza Limestone Basin — Front Vertical Drum Wall & Stepped Plinth (Class A)
    # Stepped base plinth (y=36..44)
    for y in range(34, 45):
        for x in range(2, 46):
            dx = (x - cx) / 21.0
            # Lower plinth flare at bottom (y >= 41)
            rad = 21.2 if y >= 42 else 20.0
            dx_r = (x - cx) / rad
            dy_ell = (y - 37.5) / 6.8 if y >= 37 else 0.0
            in_drum = abs(x - cx) <= rad and (y <= 38 or (dx_r * dx_r + ((y - 38.0) / 6.5) ** 2 <= 1.0))
            if in_drum and y >= 31:
                # Cylindrical limestone shading (sunlit left, mid center, shaded right)
                if dx < -0.55:
                    col = sn[4]
                elif dx < -0.15:
                    col = sn[5]
                elif dx < 0.30:
                    col = sn[4]
                elif dx < 0.68:
                    col = sn[3]
                else:
                    col = sn[2]
                cv.p(x, y, col)

    # Bottom stone contour & stepped plinth molding on front drum
    for x in range(2, 46):
        # Find bottom-most stone pixel in column x
        bot = -1
        for y in range(46, 30, -1):
            if cv.px[x, y][3] == 255 and cv.px[x, y] not in (pv[0], pv[1]):
                bot = y
                break
        if bot >= 35:
            cv.p(x, bot, sn[0])
            cv.p(x, bot - 1, sn[2] if x < 24 else sn[1])
            if bot - 2 >= 34:
                cv.p(x, bot - 2, sn[5] if x < 26 else sn[3])  # plinth step highlight
            # Fluted relief panels on vertical drum face
            if bot - 4 >= 34 and (x in (9, 15, 21, 27, 33, 38)):
                for fy in range(max(35, bot - 6), bot - 2):
                    cv.p(x, fy, sn[2] if x < 26 else sn[1])
                    cv.p(x + 1, fy, sn[5] if x < 26 else sn[3])

    # Lower Basin 3/4 Elliptical Coping Rim (centered at cy=30.5, rx=20.8, ry=7.8 -> 15px tall 3/4 ellipse!)
    cy_low = 30.5
    for y in range(21, 41):
        for x in range(2, 46):
            nx = (x - cx) / 20.8
            ny = (y - cy_low) / 7.8
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.86:
                    # Outer contour & overhanging coping lip
                    col = sn[1] if ny > 0.3 or nx > 0.5 else sn[2]
                elif d >= 0.62:
                    # Wide carved limestone coping top plane
                    if ny < -0.2 and nx < 0.3:
                        col = cr[5]
                    elif nx < 0.25:
                        col = sn[6]
                    else:
                        col = sn[5]
                else:
                    # Inner basin wall & sparkling azure pool
                    if ny < -0.35:
                        col = sn[2]  # inner rear stone wall visible above waterline!
                    else:
                        # Rich sparkling blue-cyan fountain water
                        col = bl[3] if ny < 0.0 else (gl[4] if nx < 0.2 else bl[4])
                cv.p(x, y, col)

    # Under-coping shadow ring around front edge of lower rim
    for x in range(4, 44):
        nx = (x - cx) / 20.8
        if abs(nx) < 0.96:
            y_rim = int(round(cy_low + 7.8 * (1.0 - nx * nx) ** 0.5))
            cv.p(x, y_rim + 1, sn[1])

    # Radial masonry ashlar joint ticks on lower stone coping
    for jx, jy in ((6, 28), (12, 24), (23, 23), (35, 24), (41, 28), (10, 35), (19, 37), (29, 37), (38, 35)):
        cv.p(jx, jy, sn[3])

    # Sparkling concentric water ripples & foam rings in lower pool
    for rx_r, ry_r, col_l, col_r in ((14.0, 4.4, gl[6], gl[5]), (9.5, 3.0, wh[5], gl[6])):
        for deg_x in range(-15, 16):
            x = int(round(cx + deg_x))
            nx = (x - cx) / rx_r
            if abs(nx) <= 1.0:
                dy = ry_r * (1.0 - nx * nx) ** 0.5
                y1 = int(round(cy_low + 0.8 + dy))
                y2 = int(round(cy_low + 0.8 - dy * 0.7))
                if (x + y1) % 2 == 0:
                    cv.p(x, y1, col_l if x < 26 else col_r)
                if (x + y2) % 3 != 0 and y2 >= 27:
                    cv.p(x, y2, tl[4] if x > 24 else gl[5])

    # Central Fluted Pedestal Column rising from lower pool (x=19..28, y=20..31)
    for y in range(21, 31):
        cv.p(19, y, sn[1])
        cv.p(20, y, sn[4])
        cv.p(21, y, sn[5])
        cv.p(22, y, sn[6])
        cv.p(23, y, sn[4])
        cv.p(24, y, sn[5])
        cv.p(25, y, sn[3])
        cv.p(26, y, sn[2])
        cv.p(27, y, sn[1])
    # Frothy white splash collar around pedestal base (y=30..32)
    for sx in range(18, 30):
        cv.p(sx, 31, wh[6] if sx % 2 == 0 else gl[6])
        if sx in (19, 21, 23, 25, 27):
            cv.p(sx, 30, wh[5])
            cv.p(sx, 32, gl[6])

    # Upper Tier Scalloped Bowl (centered at cy=17.0, rx=11.5, ry=4.3)
    # Carved stone bowl underside first (y=18..22)
    for y in range(18, 23):
        half_w = max(4, 11 - (y - 17) * 2)
        for x in range(int(cx - half_w), int(cx + half_w) + 1):
            dx = (x - cx) / max(1, half_w)
            col = sn[1] if abs(dx) > 0.82 else (sn[5] if dx < -0.1 else (sn[3] if dx < 0.4 else sn[2]))
            cv.p(x, y, col)
    cv.hline(19, 28, 22, sn[1])

    # Upper bowl 3/4 elliptical rim & overflowing water pool
    cy_up = 16.5
    for y in range(12, 22):
        for x in range(11, 37):
            nx = (x - cx) / 11.8
            ny = (y - cy_up) / 4.2
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.72:
                    col = sn[1] if ny > 0.45 else (cr[5] if nx < 0.2 else sn[4])
                else:
                    col = gl[5] if ny < 0 else gl[6]
                cv.p(x, y, col)

    # Top Carved Acorn/Lotus Spout Finial (x=21..26, y=9..16)
    cv.rect(22, 11, 25, 16, sn[4])
    cv.vline(22, 11, 16, sn[5])
    cv.vline(25, 11, 16, sn[2])
    cv.hline(21, 26, 13, sn[5])
    cv.p(26, 13, sn[2])
    cv.hline(22, 25, 10, cr[5])
    cv.hline(23, 24, 9, sn[5])

    # Cascading Water Sheets & Droplets falling from upper bowl into lower pool!
    stream_xs = [13, 17, 21, 26, 30, 34]
    for idx, sx in enumerate(stream_xs):
        y_top = 18 if sx in (13, 34) else (19 if sx in (17, 30) else 20)
        y_bot = 29 if sx in (13, 34) else 31
        for wy in range(y_top, y_bot + 1):
            tone = wh[6] if (wy + idx) % 3 == 0 else (gl[6] if (wy + idx) % 2 == 0 else bl[4])
            cv.p(sx, wy, tone)
        # Foam splash crown where each cascade hits the lower pool
        cv.p(sx - 1, y_bot, wh[6])
        cv.p(sx, y_bot, wh[6])
        cv.p(sx + 1, y_bot, gl[6])
        cv.p(sx, y_bot + 1, cw[5])

    # Sparkling Crown Water Jet & Parabolic Side Water Arcs at Top (y=2..16)!
    # Central geyser plume (x=22..25, y=2..9)
    cv.vline(23, 2, 9, wh[6])
    cv.vline(24, 3, 9, gl[6])
    cv.p(22, 4, gl[6])
    cv.p(25, 4, cw[5])
    cv.p(23, 1, wh[6])

    # Graceful continuous arcing jets left & right into the upper bowl
    left_arc = [
        (22, 3), (21, 3), (20, 3), (19, 4), (18, 4), (17, 5), (16, 6),
        (16, 7), (15, 8), (15, 9), (15, 10), (14, 11), (14, 12), (14, 13), (14, 14), (14, 15),
    ]
    right_arc = [
        (25, 3), (26, 3), (27, 3), (28, 4), (29, 4), (30, 5), (31, 6),
        (31, 7), (32, 8), (32, 9), (32, 10), (33, 11), (33, 12), (33, 13), (33, 14), (33, 15),
    ]
    inner_l = [(22, 5), (21, 5), (20, 6), (19, 7), (19, 8), (18, 9), (18, 10), (18, 11), (18, 12), (18, 13), (18, 14)]
    inner_r = [(25, 5), (26, 5), (27, 6), (28, 7), (28, 8), (29, 9), (29, 10), (29, 11), (29, 12), (29, 13), (29, 14)]
    for i, (ax, ay) in enumerate(left_arc):
        cv.p(ax, ay, wh[6] if i % 3 != 2 else gl[6])
    for i, (ax, ay) in enumerate(right_arc):
        cv.p(ax, ay, wh[6] if i % 3 == 0 else gl[5])
    for i, (ax, ay) in enumerate(inner_l + inner_r):
        cv.p(ax, ay, cw[5] if i % 2 == 0 else gl[6])
    # Foam splash dots where upper arcs land in upper bowl + fine mist droplets
    for sx in (14, 18, 29, 33):
        cv.p(sx - 1, 15, wh[6])
        cv.p(sx + 1, 15, gl[6])
    for dx, dy in ((16, 3), (31, 3), (12, 9), (35, 9), (11, 24), (36, 24)):
        cv.p(dx, dy, wh[6])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c14-park-gazebo-hex (4x4 = 64x64, Form-Class A)
#    Inviting park wooden pavilion shelter with tiled shingled roof,
#    carved corner posts, and shaded seating railing
# ---------------------------------------------------------------------------
def gen_park_gazebo_hex() -> Image.Image:
    cv = Canvas(64, 64)
    kw = PAL["kawara"]
    tl_r = PAL["tile"]
    md = PAL["midori"]
    yl = PAL["yellow"]
    or_r = PAL["orange"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    fw = PAL["floorwood"]
    sn = PAL["stone"]
    pv = PAL["pavement"]
    cr = PAL["cream"]

    # 1. Ground contact shadow under octagonal pavilion base (y=52..62)
    for y in range(50, 63):
        chamfer = max(0, (y - 55) * 2) if y > 55 else max(0, (52 - y) * 2)
        cv.hline(6 + chamfer, 59 - chamfer, y, pv[0])
    cv.rect(23, 59, 41, 62, pv[0])

    # 2. Octagonal Stone Foundation Plinth & 3/4 Wooden Plank Deck Floor (y=42..58)
    # Octagonal deck top polygon (y=43..54): flat front x=18..45 at y=54, side wings out to x=7..56 at y=47..50
    for y in range(43, 55):
        if y < 47:
            inset = 7 + (47 - y) * 2
        elif y <= 50:
            inset = 7
        else:
            inset = 7 + (y - 50) * 3
        x0, x1 = inset, 63 - inset
        # Shaded rear floor transitioning to warm sunlit front threshold
        plank_base = wd[2] if y < 46 else (fw[2] if y < 49 else (cd[3] if y < 52 else cd[4]))
        cv.hline(x0, x1, y, plank_base)
        if y % 2 == 0:
            cv.hline(x0 + 1, x1 - 1, y, wd[1] if y < 48 else wd[3])
        # Plank joints
        for jx in range(x0 + 4, x1 - 2, 7):
            if (jx + y) % 3 == 0:
                cv.p(jx, y, wd[1])

    # Foundation front & chamfered stone/timber skirt walls (y=50..58)
    # Left chamfered skirt (x=7..18) & Right chamfered skirt (x=45..56)
    for dx in range(12):
        lx = 7 + dx
        rx = 56 - dx
        y_top = 50 + (dx // 3)
        cv.vline(lx, y_top, y_top + 4, sn[3] if dx % 4 != 0 else sn[2])
        cv.p(lx, y_top, cd[4])
        cv.p(lx, y_top + 4, sn[0])
        cv.vline(rx, y_top, y_top + 4, sn[2] if dx % 4 != 0 else sn[1])
        cv.p(rx, y_top, cd[3])
        cv.p(rx, y_top + 4, sn[0])

    # Corner stone piers (x=6..9, x=17..21, x=42..46, x=54..57)
    for px0, px1, py0, py1 in ((6, 9, 49, 54), (17, 21, 53, 58), (42, 46, 53, 58), (54, 57, 49, 54)):
        cv.rect(px0, py0, px1, py1, sn[3])
        cv.hline(px0, px1, py0, sn[5])
        cv.vline(px0, py0, py1, sn[4])
        cv.vline(px1, py0, py1, sn[1])
        cv.hline(px0, px1, py1, sn[0])

    # Welcoming 2-step wooden front entrance stairs (x=22..41, y=54..61)
    # Upper step (y=54..57)
    cv.rect(22, 54, 41, 55, cd[5])
    cv.hline(22, 41, 54, cd[6])
    cv.hline(22, 41, 56, wd[2])
    cv.hline(22, 41, 57, wd[1])
    # Lower step (y=58..61)
    cv.rect(23, 58, 40, 59, cd[5])
    cv.hline(23, 40, 58, cd[6])
    cv.hline(23, 40, 60, wd[2])
    cv.hline(23, 40, 61, wd[0])
    # Step side stringers
    cv.vline(22, 54, 60, wd[1])
    cv.vline(41, 54, 60, wd[0])

    # 3. Shaded Interior Back Columns, Built-in Perimeter Benches & Tea Table (y=28..48)
    for bpx in (17, 45):
        cv.rect(bpx, 28, bpx + 1, 45, wd[1])
        cv.vline(bpx, 28, 45, wd[2])
    # Back bench & railing visible in deep pavilion shade
    cv.rect(16, 38, 47, 40, wd[2])
    cv.hline(16, 47, 38, cd[2])
    cv.rect(14, 42, 49, 44, wd[3])  # back seat top
    cv.hline(14, 49, 42, cd[3])
    cv.hline(14, 49, 45, wd[0])
    # Left & right shaded interior built-in side benches
    cv.rect(10, 44, 17, 48, cd[3])
    cv.hline(10, 17, 44, cd[4])
    cv.rect(46, 44, 53, 48, wd[3])
    cv.hline(46, 53, 44, cd[2])

    # Cozy round park tea table in center of gazebo (x=27..36, y=43..49)
    cv.rect(31, 46, 32, 50, wd[1])
    cv.hline(29, 34, 50, wd[0])
    cv.ellipse_fill(31.5, 44.5, 4.8, 2.2, cd[4])
    cv.hline(28, 35, 43, cd[6])
    cv.hline(28, 35, 46, wd[1])
    # Tiny white teacup on gazebo table
    cv.p(30, 43, cr[6])
    cv.p(31, 44, cr[4])

    # 4. Outer & Front Carved Cedar Columns + Turned Balustrade Railings (y=26..54)
    # Outer left post (x=7..9, y=26..50) & outer right post (x=54..56, y=26..50)
    for px, sunlit in ((7, True), (54, False)):
        cv.rect(px, 26, px + 2, 50, cd[4] if sunlit else cd[2])
        cv.vline(px, 26, 50, wd[1])
        cv.vline(px + 1, 26, 50, cd[5] if sunlit else cd[3])
        cv.vline(px + 2, 26, 50, wd[1] if sunlit else wd[0])

    # Chamfered side balustrade railings (left x=10..17, right x=46..53, y=43..53)
    for side_idx, (rx0, rx1) in enumerate(((10, 17), (46, 53))):
        slope_dir = 1 if side_idx == 0 else -1
        for dx in range(rx1 - rx0 + 1):
            x = rx0 + dx if side_idx == 0 else rx1 - dx
            ry_top = 42 + (dx // 2)
            # Top handrail (2px 3/4 cap)
            cv.p(x, ry_top, cd[5] if side_idx == 0 else cd[4])
            cv.p(x, ry_top + 1, cd[3] if side_idx == 0 else wd[3])
            # Bottom rail
            cv.p(x, ry_top + 7, cd[3])
            cv.p(x, ry_top + 8, wd[1])
            # Turned vertical balusters every 2px
            if dx % 2 == 1:
                cv.vline(x, ry_top + 2, ry_top + 6, cd[4] if side_idx == 0 else cd[2])
                cv.p(x + slope_dir, ry_top + 4, wd[1])

    # Prominent Front Entrance Framing Posts (x=18..20 and x=43..45, y=27..54)
    for px in (18, 43):
        cv.rect(px, 27, px + 2, 54, cd[4])
        cv.vline(px, 27, 54, wd[1])
        cv.vline(px + 1, 28, 53, cd[6] if px == 18 else cd[5])
        cv.vline(px + 2, 27, 54, wd[1])
        # Carved column capital & base molding rings
        cv.hline(px - 1, px + 3, 29, cd[5])
        cv.hline(px - 1, px + 3, 30, wd[2])
        cv.hline(px - 1, px + 3, 52, cd[5])
        cv.hline(px - 1, px + 3, 53, wd[2])

    # Decorative carved timber corbel brackets & openwork lattice spandrel under front eaves (y=28..34)
    cv.rect(10, 28, 53, 29, wd[1])  # deep soffit shadow beam
    cv.hline(21, 42, 30, cd[4])
    cv.hline(21, 42, 31, wd[2])
    # Openwork fretwork spandrel & arch brackets flanking entrance
    for i in range(5):
        cv.p(21 + i, 34 - i, cd[5])
        cv.p(21 + i, 35 - i, wd[2])
        cv.p(42 - i, 34 - i, cd[4])
        cv.p(42 - i, 35 - i, wd[1])
        # Side bay brackets
        cv.p(10 + i, 32 - (i // 2), cd[4])
        cv.p(53 - i, 32 - (i // 2), cd[3])

    # Warm glowing brass park lantern suspended inside central entrance arch (x=30..33, y=30..35)
    cv.vline(31, 29, 30, wd[0])
    cv.hline(30, 33, 31, md[2])
    cv.rect(30, 32, 33, 34, yl[4])
    cv.rect(31, 32, 32, 33, yl[5])
    cv.p(30, 34, or_r[3])
    cv.p(33, 34, or_r[3])
    cv.hline(30, 33, 35, md[1])

    # 5. Crisp 3/4 Multi-Faceted Tiled Shingled Octagonal Roof (y=2..28, Class A 26px deep 3/4 roof!)
    # Three visible 3/4 octagonal facets meeting at apex (31.5, 7):
    # - Left sunlit facet (from apex to left eave x=3..18)
    # - Center broad front facet (from apex to front eave x=18..45)
    # - Right shaded facet (from apex to right eave x=45..60)
    for y in range(7, 26):
        t = (y - 7) / 18.0  # 0.0 at apex -> 1.0 at eaves
        half_outer = int(round(3 + t * 26.5))  # 3 -> 29.5 (x=2..61)
        half_inner = int(round(1.5 + t * 12.5))  # hip ridge lines -> x=18 and x=45 at y=25
        x_left = int(round(31.5 - half_outer))
        x_right = int(round(31.5 + half_outer))
        x_hip_l = int(round(31.5 - half_inner))
        x_hip_r = int(round(31.5 + half_inner))

        shingle_row = (y - 7) % 3
        shingle_shift = ((y - 7) // 3) % 2 * 2

        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                cv.p(x, y, kw[0])
            elif x < x_hip_l:
                # Left sunlit roof facet
                base = kw[5] if shingle_row == 0 else (kw[4] if shingle_row == 1 else kw[3])
                if shingle_row == 2 and (x + shingle_shift) % 4 == 0:
                    base = kw[2]
                elif shingle_row == 0 and (x + shingle_shift) % 4 == 2:
                    base = kw[6]
                cv.p(x, y, base)
            elif x <= x_hip_r:
                # Center front roof facet
                base = kw[4] if shingle_row == 0 else (tl_r[3] if shingle_row == 1 else kw[2])
                if shingle_row == 2 and (x + shingle_shift) % 4 == 0:
                    base = kw[1]
                elif shingle_row == 0 and (x + shingle_shift) % 4 == 1:
                    base = kw[5]
                cv.p(x, y, base)
            else:
                # Right shaded roof facet
                base = kw[3] if shingle_row == 0 else (kw[2] if shingle_row == 1 else kw[1])
                if shingle_row == 2 and (x + shingle_shift) % 4 == 0:
                    base = kw[0]
                cv.p(x, y, base)

        # Crisp raised hip-ridge cap tiles along the two octagonal seams!
        cv.p(x_hip_l, y, kw[6])
        cv.p(x_hip_l + 1, y, kw[3])
        cv.p(x_hip_r, y, kw[5])
        cv.p(x_hip_r + 1, y, kw[1])

    # Layered octagonal cedar eave fascia & drip molding (y=25..28)
    # Outer wings step up slightly (y=24..26) while center front fascia sits at y=26..28 for true 3/4 octagon!
    for x in range(2, 62):
        if x < 18:
            fy = 24 + (x - 2) // 8
        elif x <= 45:
            fy = 26
        else:
            fy = 26 - (x - 45) // 8
        cv.p(x, fy - 1, kw[1])
        cv.p(x, fy, cd[6] if x < 34 else cd[5])
        cv.p(x, fy + 1, cd[4] if x < 40 else cd[3])
        cv.p(x, fy + 2, wd[0])

    # Verdigris-copper & brass octagonal cupola finial crowning apex (x=28..35, y=2..8)
    cv.hline(28, 35, 8, md[1])
    cv.hline(29, 34, 7, md[4])
    cv.p(29, 7, md[5])
    cv.hline(30, 33, 6, md[3])
    cv.rect(31, 4, 32, 5, yl[4])
    cv.p(31, 4, yl[5])
    cv.vline(31, 2, 3, md[4])
    cv.p(32, 3, md[1])

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c14-park-picnic-tbl (3x2 = 48x32, Form-Class A)
#    Sturdy pine park picnic table with red-checkered cloth runner,
#    woven picnic basket, fruit, and drinks
# ---------------------------------------------------------------------------
def gen_park_picnic_tbl() -> Image.Image:
    cv = Canvas(48, 32)
    cd = PAL["cedar"]
    wd = PAL["wood"]
    sw = PAL["straw"]
    pv = PAL["pavement"]
    rd = PAL["red"]
    pk = PAL["pink"]
    wh = PAL["white"]
    cr = PAL["cream"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    yl = PAL["yellow"]
    or_r = PAL["orange"]
    gr = PAL["green"]

    # Ground contact shadow (shifted bottom-right)
    cv.rect(4, 26, 45, 29, pv[0])
    cv.hline(6, 44, 30, pv[0])
    cv.hline(5, 43, 25, pv[1])

    # Recessed Rear Attached Bench peeking behind tabletop (x=5..42, y=5..8)
    cv.hline(5, 42, 5, wd[1])
    cv.hline(5, 42, 6, cd[4])
    cv.hline(5, 42, 7, cd[3])
    cv.hline(5, 42, 8, wd[1])

    # Class A Sturdy Pine Tabletop: 8px deep parallel 3/4 rectangle (x=5..42, y=8..15)
    # + 1px bright front bullnose (y=15) + 2px timber apron shadow (y=16..17)
    cv.rect(5, 8, 42, 15, cd[5])
    cv.hline(5, 42, 7, wd[1])  # top contour
    cv.vline(4, 8, 16, wd[1])
    cv.vline(43, 8, 16, wd[0])
    # 3 pine plank divisions across tabletop
    cv.hline(5, 42, 8, cd[4])
    cv.hline(5, 42, 10, wd[3])  # plank seam 1
    cv.hline(5, 42, 11, cd[5])
    cv.hline(5, 42, 13, wd[3])  # plank seam 2
    cv.hline(5, 42, 14, cd[5])
    cv.hline(5, 42, 15, cd[6])  # crisp 1px front edge
    # Warm pine woodgrain highlights
    for gx, gy in ((8, 9), (14, 12), (33, 9), (38, 14), (11, 14), (36, 11)):
        cv.p(gx, gy, cd[6])
        cv.p(gx + 1, gy, sw[4])
    # Under-tabletop apron & shadow
    cv.hline(5, 42, 16, wd[2])
    cv.hline(6, 41, 17, wd[0])

    # A-Frame Heavy Timber Support Legs & Cross-Struts (visible between tabletop y=17 and front bench y=19, plus below y=24..29)
    for lx_top, lx_bot in ((11, 8), (36, 39)):
        step = -1 if lx_bot < lx_top else 1
        # Upper A-leg visible gap
        cv.rect(lx_top, 17, lx_top + 2, 19, wd[2])
        # Lower A-leg below front bench (y=24..29)
        cv.rect(lx_bot, 24, lx_bot + 2, 29, wd[2])
        cv.vline(lx_bot, 24, 29, cd[3] if step < 0 else wd[1])
        cv.vline(lx_bot + 2, 24, 29, wd[0])
        # Rear leg foot offset slightly higher/inward
        rear_x = lx_top - step * 2
        cv.rect(rear_x, 24, rear_x + 1, 27, wd[0])

    # Red-and-White Gingham Checkered Cloth Runner draped over center of table (x=18..30, y=7..18)
    for y in range(8, 16):
        for x in range(18, 31):
            cx_idx = (x - 18) // 2
            cy_idx = (y - 8) // 2
            if (cx_idx + cy_idx) % 2 == 0:
                col = wh[6] if x < 27 else wh[5]
            else:
                col = rd[4] if (cx_idx % 2 == 0) else pk[3]
            cv.p(x, y, col)
    # Front hanging drape of runner over front bullnose (y=15..18, shaded vertical fold!)
    for y in range(15, 19):
        for x in range(18, 31):
            cx_idx = (x - 18) // 2
            if (cx_idx + (y - 15)) % 2 == 0:
                col = wh[5] if y == 15 else cr[3]
            else:
                col = rd[3] if y == 15 else rd[1]
            cv.p(x, y, col)
    cv.hline(18, 30, 18, rd[0])  # runner hem contour

    # Front Attached Pine Bench (x=2..45, y=19..24 — Class A 4px 3/4 seat top + 1px edge + 1px shadow!)
    # Note: runner drape at y=18 stays cleanly above bench top at y=19
    cv.hline(2, 45, 19, wd[1])
    cv.rect(2, 20, 45, 22, cd[5])
    cv.hline(2, 45, 21, wd[3])  # two-slat bench seam
    cv.hline(2, 45, 20, cd[4])
    cv.hline(2, 45, 22, cd[5])
    cv.hline(2, 45, 23, cd[6])  # 1px front bullnose
    cv.hline(2, 45, 24, wd[1])  # underside shadow
    cv.vline(2, 20, 23, wd[1])
    cv.vline(45, 20, 23, wd[0])
    # Bench end support struts
    cv.rect(5, 24, 6, 28, cd[3])
    cv.p(6, 28, wd[1])
    cv.rect(41, 24, 42, 28, wd[3])
    cv.p(42, 28, wd[0])

    # Prop 1 (Left): Woven Wicker Picnic Basket (x=7..16, y=3..13)
    cv.rect(8, 12, 17, 13, wd[2])  # shadow on table
    # Basket body (x=7..15, y=7..12) with criss-cross wicker weave
    for y in range(7, 13):
        for x in range(7, 16):
            if x in (7, 15) or y == 12:
                cv.p(x, y, wd[1])
            else:
                weave = sw[4] if (x + y) % 2 == 0 else cd[3]
                if x >= 13:
                    weave = sw[2] if (x + y) % 2 == 0 else wd[3]
                cv.p(x, y, weave)
    # Hinged wicker lid (3/4 top plane y=5..7) + peek of red/white napkin
    cv.rect(7, 5, 15, 7, sw[5])
    cv.hline(7, 15, 5, wd[2])
    cv.hline(7, 15, 7, wd[2])
    cv.p(11, 6, wd[2])  # split lid seam
    cv.p(14, 7, rd[4])  # red gingham napkin corner peeking out
    cv.p(15, 7, wh[6])
    # Curved willow basket handle arch (x=10..12, y=2..5)
    cv.hline(10, 12, 2, wd[2])
    cv.p(9, 3, wd[2])
    cv.p(10, 3, sw[5])
    cv.p(13, 3, wd[1])
    cv.p(9, 4, cd[4])
    cv.p(13, 4, wd[2])

    # Prop 2 (Center on checkered runner): Picnic Plate with Red Apple, Sandwich & Lemon (x=20..28, y=9..14)
    cv.ellipse_fill(24.0, 11.5, 4.2, 2.2, wh[4])
    cv.ellipse_fill(24.0, 11.2, 3.4, 1.6, wh[6])
    # Shiny red apple
    cv.rect(21, 9, 23, 11, rd[4])
    cv.p(21, 9, rd[5])
    cv.p(23, 11, rd[2])
    cv.p(22, 8, gr[4])  # tiny green apple leaf
    # Sandwich wedge & golden fruit
    cv.rect(24, 10, 26, 11, cr[5])
    cv.p(25, 11, gr[4])
    cv.p(26, 9, yl[4])
    cv.p(27, 10, yl[5])

    # Prop 3 (Right): Cool Teal Beverage Pitcher/Thermos & Two Juice Cups (x=32..40, y=5..13)
    # Thermos pitcher (x=33..36, y=5..12)
    cv.rect(34, 11, 38, 12, wd[2])  # shadow
    cv.rect(33, 6, 36, 12, tl[3])
    cv.vline(33, 6, 12, tl[1])
    cv.vline(34, 6, 11, tl[5])
    cv.vline(36, 6, 12, tl[1])
    cv.hline(33, 36, 5, wh[6])  # white insulated lid
    cv.hline(33, 36, 6, wh[4])
    cv.vline(37, 7, 10, tl[2])  # pitcher handle
    # Two cups (orange juice cup & water cup) at x=38..40, y=9..13
    cv.rect(38, 9, 40, 12, wh[5])
    cv.p(39, 9, or_r[4])  # orange juice top
    cv.p(40, 11, wh[3])
    cv.rect(31, 10, 32, 12, gl[6])
    cv.p(31, 10, wh[6])

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c14-park-lamp-classic (1x4 = 16x64, Form-Class C)
#    Dark-green cast-iron Victorian park promenade lamp post topped
#    with twin warm-glowing milk-glass globes
# ---------------------------------------------------------------------------
def gen_park_lamp_classic() -> Image.Image:
    cv = Canvas(16, 64)
    md = PAL["midori"]
    yl = PAL["yellow"]
    or_r = PAL["orange"]
    cr = PAL["cream"]
    wh = PAL["white"]
    pv = PAL["pavement"]

    # Ground contact shadow (shifted bottom-right)
    cv.rect(4, 59, 14, 61, pv[0])
    cv.hline(5, 13, 62, pv[0])
    cv.hline(3, 12, 58, pv[1])

    # Molded Victorian Cast-Iron Octagonal Plinth Base (x=3..12, y=46..61)
    # Bottom wide flange (3/4 ellipse cap at y=58..61)
    cv.rect(3, 58, 12, 60, md[2])
    cv.hline(4, 11, 57, md[4])
    cv.hline(3, 12, 61, md[0])
    cv.vline(3, 58, 60, md[1])
    cv.vline(12, 58, 60, md[0])
    cv.hline(4, 7, 58, md[4])
    cv.hline(9, 11, 59, md[1])

    # Fluted plinth drum (x=4..11, y=48..57)
    for y in range(48, 58):
        cv.p(4, y, md[1])
        cv.p(5, y, md[3])
        cv.p(6, y, md[5])  # sunlit flute
        cv.p(7, y, md[3])
        cv.p(8, y, md[4])
        cv.p(9, y, md[2])
        cv.p(10, y, md[1])
        cv.p(11, y, md[0])
    # Heritage brass park crest medallion on plinth (x=6..9, y=51..54)
    cv.rect(6, 51, 9, 54, md[1])
    cv.rect(7, 52, 8, 53, yl[4])
    cv.p(7, 51, yl[5])
    # Plinth top torus molding (y=46..48)
    cv.hline(4, 11, 47, md[4])
    cv.hline(5, 10, 46, md[5])
    cv.p(10, 46, md[2])
    cv.p(11, 47, md[1])

    # Cylindrical Cast-Iron Column Shaft (x=6..9, y=15..45 — crisp 4px cylinder!)
    for y in range(15, 46):
        cv.p(6, y, md[1])
        cv.p(7, y, md[4])  # sunlit left-center cylinder highlight
        cv.p(8, y, md[2])
        cv.p(9, y, md[0])

    # Decorative cast-iron & brass annular collar rings along shaft
    for ry in (36, 25, 18):
        cv.hline(5, 10, ry, md[4])
        cv.p(6, ry, md[5])
        cv.p(10, ry, md[1])
        cv.hline(5, 10, ry + 1, md[1])
        cv.p(7, ry + 1, yl[3])

    # Central Victorian Finial Spire (x=7..8, y=3..14)
    cv.vline(7, 5, 14, md[4])
    cv.vline(8, 5, 14, md[1])
    cv.hline(6, 9, 14, md[3])
    cv.p(7, 3, yl[5])
    cv.p(7, 4, yl[4])
    cv.p(8, 4, yl[2])

    # Scrolled S-Curve Cast-Iron Cross-Brackets (x=2..13, y=14..21)
    # Left bracket arm & scroll curl
    for bx, by, col in (
        (5, 16, md[4]), (4, 16, md[4]), (3, 15, md[3]), (2, 14, md[2]),
        (5, 17, md[1]), (4, 18, md[3]), (3, 19, md[4]), (4, 20, md[2]), (5, 19, md[1]),
    ):
        cv.p(bx, by, col)
    # Right bracket arm & scroll curl
    for bx, by, col in (
        (10, 16, md[3]), (11, 16, md[2]), (12, 15, md[2]), (13, 14, md[0]),
        (10, 17, md[0]), (11, 18, md[2]), (12, 19, md[2]), (11, 20, md[0]), (10, 19, md[0]),
    ):
        cv.p(bx, by, col)

    # Twin Warm-Glowing Milk-Glass Globes (left center x=3, right center x=12, y=6..14)
    for gx0 in (1, 10):
        # Brass gallery cup holder at base of globe (y=13..14)
        cv.hline(gx0 + 1, gx0 + 3, 14, yl[2])
        cv.hline(gx0, gx0 + 4, 13, yl[4])
        cv.p(gx0 + 4, 13, yl[2])

        # Round milk-glass globe (5x6 px: x=gx0..gx0+4, y=7..12)
        # Outer warm amber/cream silhouette without harsh dark outline so it glows!
        cv.rect(gx0 + 1, 7, gx0 + 3, 12, yl[4])
        cv.rect(gx0, 8, gx0 + 4, 11, yl[4])
        # Warm golden-orange lower/right shading
        cv.vline(gx0 + 4, 8, 11, or_r[4])
        cv.hline(gx0 + 1, gx0 + 3, 12, or_r[4])
        cv.p(gx0, 8, cr[4])
        cv.p(gx0, 11, yl[3])
        # Luminous milk-white & pale-gold core glow
        cv.rect(gx0 + 1, 8, gx0 + 3, 11, yl[5])
        cv.rect(gx0 + 1, 8, gx0 + 2, 10, cr[6])
        cv.p(gx0 + 1, 8, wh[6])  # crisp specular milk-glass highlight

        # Tiny cast-iron finial cap atop each globe (y=5..6)
        cv.hline(gx0 + 1, gx0 + 3, 6, md[3])
        cv.p(gx0 + 2, 5, md[4])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c14-park-map-board (3x3 = 48x48, Form-Class B)
#    Timber-roofed wooden park trailhead directory board showing
#    green park paths, lake, restrooms, and red marker
# ---------------------------------------------------------------------------
def gen_park_map_board() -> Image.Image:
    cv = Canvas(48, 48)
    cd = PAL["cedar"]
    wd = PAL["wood"]
    ch = PAL["cha"]
    sn = PAL["stone"]
    pv = PAL["pavement"]
    md = PAL["midori"]
    cr = PAL["cream"]
    wh = PAL["white"]
    lw = PAL["lawn"]
    fl = PAL["foliage"]
    bl = PAL["blue"]
    gl = PAL["glass"]
    ea = PAL["earth"]
    rd = PAL["red"]
    yl = PAL["yellow"]
    st = PAL["steel"]

    # Ground contact shadow around twin post bases
    cv.rect(4, 42, 14, 45, pv[0])
    cv.rect(35, 42, 45, 45, pv[0])
    cv.rect(10, 43, 38, 45, pv[0])
    cv.hline(6, 43, 46, pv[0])

    # Twin Heavy Cedar Support Posts (x=6..9 and x=38..41, y=13..41)
    for px in (6, 38):
        cv.rect(px, 13, px + 3, 40, cd[3])
        cv.vline(px, 13, 40, wd[1])
        cv.vline(px + 1, 14, 39, cd[5])
        cv.vline(px + 2, 14, 39, cd[4])
        cv.vline(px + 3, 13, 40, wd[0])

        # Class B 3/4 Dressed Stone Anchor Plinths at base (y=39..45, 3px top bevel + 4px front block)
        cv.rect(px - 1, 39, px + 4, 41, sn[5])
        cv.hline(px - 1, px + 4, 39, sn[2])
        cv.hline(px, px + 3, 40, sn[6])
        cv.rect(px - 1, 42, px + 4, 45, sn[3])
        cv.vline(px - 1, 40, 45, sn[1])
        cv.vline(px + 4, 40, 45, sn[0])
        cv.hline(px - 1, px + 4, 45, sn[0])
        cv.p(px + 1, 43, st[4])  # steel anchor bolt plate

    # Framed Oak Map Display Cabinet (Class B: slim 2px bezel frame x=9..38, y=14..36)
    cv.box(9, 14, 38, 36, cd[4], wd[0])
    cv.hline(10, 37, 15, cd[3])
    cv.vline(10, 15, 35, cd[5])
    cv.vline(37, 15, 35, wd[2])
    cv.box(11, 16, 36, 34, cr[5], wd[1])

    # Heritage Forest-Green Park Header Banner (x=12..35, y=17..19)
    cv.rect(12, 17, 35, 19, md[2])
    cv.hline(12, 35, 17, md[3])
    # Crisp pixel lettering blocks: [tree icon] "PARK MAP"
    cv.p(13, 18, lw[5])
    cv.p(14, 18, fl[4])
    for tx in (17, 18, 20, 22, 23, 25, 28, 30, 32, 33):
        cv.p(tx, 18, cr[6])

    # Illustrated Park Trailhead Map Canvas (x=12..35, y=20..33)
    cv.rect(12, 20, 29, 33, cr[5])
    # Woodland & green lawn zones on map
    cv.rect(13, 21, 21, 26, lw[4])
    cv.rect(14, 21, 18, 24, lw[5])
    cv.rect(13, 28, 17, 32, lw[3])
    cv.rect(23, 29, 28, 32, lw[4])
    # Tiny dark-green tree tufts plotted on map
    for tx, ty in ((14, 22), (17, 23), (15, 30), (26, 30), (20, 22)):
        cv.p(tx, ty, fl[2])
        cv.p(tx, ty - 1, fl[4])

    # Sparkling Blue Park Lake on right-center of map (x=21..28, y=22..27)
    cv.ellipse_fill(24.5, 24.5, 3.6, 2.4, bl[4])
    cv.ellipse_fill(24.2, 24.3, 2.5, 1.5, gl[5])
    cv.p(23, 24, wh[6])

    # Winding tan walking trail paths across map
    trail_px = [
        (13, 27), (14, 27), (15, 27), (16, 26), (17, 26), (18, 27), (19, 27),
        (20, 28), (21, 28), (22, 28), (23, 28), (20, 26), (20, 25), (19, 24), (19, 22), (19, 21),
        (21, 29), (21, 31), (21, 32),
    ]
    for tx, ty in trail_px:
        cv.p(tx, ty, ea[4])

    # Bright Red "YOU ARE HERE" Pin Marker (x=17..19, y=26..29)
    cv.rect(17, 26, 19, 28, rd[3])
    cv.p(18, 27, wh[6])
    cv.p(18, 29, rd[2])

    # Right-hand Map Legend Sidebar (x=30..35, y=20..33)
    cv.rect(30, 20, 35, 33, wh[5])
    cv.vline(30, 20, 33, cr[2])
    # Legend colored symbols (blue restroom, green trail, yellow gazebo, red info)
    for ly, lcol in ((21, bl[3]), (24, fl[4]), (27, yl[3]), (30, rd[3])):
        cv.p(31, ly, lcol)
        cv.hline(33, 34, ly, sn[2])
        cv.hline(31, 34, ly + 1, cr[3])

    # Subtle protective glass cover diagonal specular sheen
    for i in range(6):
        cv.p(13 + i, 25 - i, wh[6])
        cv.p(15 + i, 26 - i, cr[6])

    # Lower Wooden Trail-Brochure Ledge below map frame (x=10..37, y=35..38)
    cv.hline(10, 37, 35, cd[5])
    cv.hline(10, 37, 36, cd[4])
    cv.hline(10, 37, 37, wd[1])
    # Dedicated wooden brochure holder pocket under lower-right corner (x=29..36, y=35..39)
    cv.box(29, 36, 36, 39, cd[3], wd[0])
    cv.p(30, 35, lw[4])
    cv.p(31, 35, wh[6])
    cv.p(33, 35, bl[4])
    cv.p(34, 35, yl[4])

    # Class B Thick 3/4 Pitched Cedar-Shingle Canopy Roof (x=2..45, y=3..14 -> strict vertical outer edges, zero trapezoid!)
    # Ridge beam cap (y=3..5)
    cv.hline(2, 45, 3, wd[1])
    cv.hline(2, 45, 4, cd[6])
    cv.hline(2, 45, 5, cd[4])
    cv.p(2, 4, wd[1])
    cv.p(45, 4, wd[0])
    cv.p(2, 5, wd[1])
    cv.p(45, 5, wd[0])
    # Staggered cedar/brown wood shingle courses sloping forward (y=6..11, strict vertical sides x=2..45)
    for y in range(6, 12):
        x0, x1 = 2, 45
        row_mod = (y - 6) % 2
        shift = ((y - 6) // 2) * 3
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.p(x, y, wd[1])
            elif x == x1:
                cv.p(x, y, wd[0])
            else:
                tone = ch[5] if x < 24 else ch[4]
                if row_mod == 1:
                    tone = ch[4] if x < 24 else ch[3]
                if (x + shift) % 5 == 0:
                    tone = ch[2]  # vertical shingle split gap
                elif row_mod == 0 and (x + shift) % 5 == 2 and x < 30:
                    tone = ch[6]  # sunlit shingle highlight
                cv.p(x, y, tone)

    # Thick timber front fascia board (y=12..13) + 2px deep eave shadow cast onto cabinet (y=14..15)
    cv.hline(2, 45, 12, cd[6])
    cv.hline(2, 45, 13, cd[4])
    cv.p(2, 12, wd[1])
    cv.p(45, 12, wd[0])
    cv.p(2, 13, wd[1])
    cv.p(45, 13, wd[0])
    cv.hline(4, 43, 14, wd[0])
    cv.hline(10, 37, 15, wd[1])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c14-park-water-fnt (1x2 = 16x32, Form-Class C)
#    Natural stone-column park drinking fountain with gleaming chrome spout
#    and low ground-level dog water dish
# ---------------------------------------------------------------------------
def gen_park_water_fnt() -> Image.Image:
    cv = Canvas(16, 32)
    sn = PAL["stone"]
    fg = PAL["flagstone"]
    st = PAL["steel"]
    gl = PAL["glass"]
    bl = PAL["blue"]
    wh = PAL["white"]
    pv = PAL["pavement"]

    # Ground contact shadow & wet splash stone pad
    cv.rect(2, 27, 15, 29, pv[0])
    cv.hline(3, 14, 30, pv[0])
    cv.hline(1, 11, 26, pv[1])

    # Dressed Natural Cut-Stone Column Shaft (x=2..10, y=10..28)
    for y in range(10, 29):
        for x in range(2, 11):
            if x == 2:
                col = sn[1]
            elif x == 10:
                col = sn[0]
            elif x <= 4:
                col = sn[5]
            elif x <= 7:
                col = sn[4]
            else:
                col = sn[2]
            cv.p(x, y, col)

    # Natural ashlar stone block courses & dressed mortar joints
    for my in (14, 18, 22, 26):
        cv.hline(3, 9, my, fg[2])
        cv.hline(3, 7, my + 1, sn[5])
    for mx, my0, my1 in ((6, 11, 14), (4, 15, 18), (7, 19, 22), (5, 23, 26)):
        cv.vline(mx, my0, my1, sn[2])
    # Stone column stepped base plinth (y=27..28)
    cv.hline(1, 10, 27, sn[4])
    cv.hline(1, 10, 28, sn[1])
    cv.p(1, 27, sn[2])

    # Chrome side push-button valve on upper left face (x=2..3, y=13..14)
    cv.p(2, 13, st[5])
    cv.p(3, 13, st[6])
    cv.p(3, 14, st[2])

    # 3/4 Oval Carved Stone Drinking Basin Top Cap (x=1..11, y=5..11 -> 6px tall 3/4 ellipse!)
    cv.ellipse_fill(6.0, 8.0, 5.0, 2.8, sn[5])
    # Outer rim contour & sunlit top bevel
    for x in range(2, 11):
        cv.p(x, 5 if 3 <= x <= 9 else 6, sn[2])
    cv.p(1, 7, sn[2])
    cv.p(1, 8, sn[1])
    cv.p(11, 7, sn[1])
    cv.p(11, 8, sn[0])
    cv.hline(3, 9, 11, sn[1])
    cv.hline(3, 7, 10, sn[6])
    cv.hline(8, 10, 10, sn[3])

    # Recessed stainless-steel & shimmering water catch bowl (x=3..9, y=7..9)
    cv.rect(3, 7, 9, 9, st[3])
    cv.hline(4, 8, 7, st[2])
    cv.rect(4, 8, 8, 9, gl[5])
    cv.p(5, 8, gl[6])
    cv.p(6, 9, bl[4])
    cv.p(8, 8, st[5])

    # Gleaming Chrome Bubbler Spout & Sparkling Arcing Water Stream (y=3..8)!
    cv.vline(8, 5, 7, st[5])
    cv.p(8, 4, wh[6])  # chrome nozzle head
    cv.p(9, 6, st[2])
    # Crisp arcing cyan-white drinking water stream (from x=7,y=3 -> x=4,y=8)
    cv.p(7, 3, wh[6])
    cv.p(6, 3, gl[6])
    cv.p(5, 4, wh[6])
    cv.p(5, 5, gl[6])
    cv.p(4, 6, gl[5])
    cv.p(4, 7, wh[6])

    # Low Ground-Level Dog / Pet Water Bowl on Right Bracket (x=9..15, y=20..29)
    # Tiny chrome pet fill spigot on right column wall
    cv.p(10, 20, st[5])
    cv.p(11, 20, wh[6])
    cv.p(11, 21, gl[6])  # tiny water drip into dog bowl!
    # Stone & steel mounting plinth under dog bowl (y=25..28)
    cv.rect(9, 25, 14, 28, sn[2])
    cv.hline(9, 14, 28, sn[0])
    cv.vline(14, 25, 28, sn[0])
    # 3/4 Round Stainless-Steel Pet Bowl (x=8..15, y=22..26) brimming with fresh blue water!
    cv.ellipse_fill(11.5, 24.2, 3.5, 2.2, st[4])
    cv.hline(9, 14, 26, st[1])
    cv.p(8, 24, st[2])
    cv.p(15, 24, st[1])
    cv.hline(9, 12, 22, st[6])
    # Sparkling blue water inside pet dish
    cv.rect(10, 23, 13, 24, bl[4])
    cv.p(10, 23, gl[6])
    cv.p(11, 23, wh[6])
    cv.p(12, 24, gl[5])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c14-park-trash-wood (2x2 = 32x32, Form-Class A)
#    Clean cedar-slatted steel municipal park dual recycling & general
#    waste bin blending with nature
# ---------------------------------------------------------------------------
def gen_park_trash_wood() -> Image.Image:
    cv = Canvas(32, 32)
    cd = PAL["cedar"]
    wd = PAL["wood"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    gr = PAL["green"]
    tl = PAL["teal"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]

    # Ground contact shadow (shifted bottom-right)
    cv.rect(4, 27, 29, 29, pv[0])
    cv.hline(5, 28, 30, pv[0])
    cv.hline(4, 28, 26, pv[1])

    # Short heavy-duty steel stub feet (left, center, right)
    for fx in (5, 15, 25):
        cv.rect(fx, 27, fx + 1, 29, kr[1])
        cv.p(fx, 28, kr[3])

    # Main Rectangular Dual Bin Cabinet Body (x=3..28, y=4..27 — strict vertical parallel edges!)
    # Class A Top Plane: 7px deep parallel 3/4 powder-coated dark steel dual lid (y=4..10)
    cv.rect(3, 4, 28, 10, kr[3])
    cv.hline(4, 27, 3, kr[1])  # top back contour
    cv.vline(3, 4, 27, kr[1])
    cv.vline(28, 4, 27, kr[0])
    # Sunlit top bevel & center lid seam
    cv.hline(4, 27, 4, kr[5])
    cv.rect(4, 5, 27, 9, kr[4])
    cv.vline(15, 4, 10, kr[2])
    cv.vline(16, 4, 10, kr[5])

    # Left Top Disposal Chute (General Waste — dark steel framed rectangular 3/4 slot x=6..13, y=5..8)
    cv.rect(6, 5, 13, 8, st[4])
    cv.hline(6, 13, 8, st[5])
    cv.rect(7, 6, 12, 7, kr[0])  # deep dark interior chute
    cv.hline(7, 12, 5, kr[2])

    # Right Top Disposal Chute (Recyclables — eco-green collar with twin bottle/can 3/4 holes x=18..25, y=5..8)
    cv.rect(18, 5, 25, 8, gr[3])
    cv.hline(18, 25, 5, gr[4])
    cv.hline(18, 25, 8, gr[5])
    cv.rect(19, 6, 20, 7, kr[0])  # bottle hole 1
    cv.rect(22, 6, 24, 7, kr[0])  # slot hole 2

    # Crisp 1px front steel lid edge (y=10) + 1px under-lid eave shadow (y=11)
    cv.hline(3, 28, 10, st[4])
    cv.hline(4, 15, 10, st[5])
    cv.hline(3, 28, 11, kr[0])

    # Front Vertical Cedar-Slatted Dual Compartments (y=12..26)
    cv.rect(4, 12, 27, 26, kr[1])  # dark steel liner behind slats
    # Left bay (x=5..14) and Right bay (x=17..26) vertical cedar wood slats
    for bay_x0 in (5, 17):
        for i in range(5):
            sx = bay_x0 + i * 2
            # Sunlit left slats transitioning subtly across bay
            slat_hi = cd[5] if i < 2 else (cd[4] if i < 4 else cd[3])
            slat_sh = cd[3] if i < 3 else wd[3]
            cv.vline(sx, 12, 25, slat_hi)
            cv.vline(sx + 1, 12, 25, slat_sh)
            # Subtle woodgrain fleck
            cv.p(sx, 13 + (i * 3) % 10, cd[6] if i < 3 else cd[4])
            cv.p(sx + 1, 21 - (i * 2) % 7, wd[2])

    # Horizontal black-steel retaining bands (y=13 and y=24) & center divider post (x=15..16)
    cv.hline(4, 27, 24, kr[2])
    cv.rect(15, 12, 16, 26, kr[2])
    cv.vline(15, 12, 26, kr[3])
    cv.vline(16, 12, 26, kr[0])
    # Bottom steel kick-frame (y=26..27)
    cv.hline(3, 28, 26, kr[3])
    cv.hline(3, 28, 27, kr[0])

    # Municipal Classification Plaques mounted on upper front (y=14..19)
    # Left Plaque: Slate-white General Waste badge (x=7..12, y=14..19)
    cv.box(7, 14, 12, 19, cw[5], kr[1])
    cv.p(9, 15, kr[2])   # person/bin icon head
    cv.vline(10, 16, 18, kr[2])
    cv.p(8, 17, kr[3])   # dropped litter dot
    cv.p(8, 18, kr[2])   # mini basket

    # Right Plaque: Eco-green Recycling badge (x=19..24, y=14..19)
    cv.box(19, 14, 24, 19, gr[3], kr[1])
    cv.hline(20, 23, 14, tl[3])
    # Crisp white triangle recycling loop glyph
    cv.hline(21, 22, 15, wh[6])
    cv.p(20, 16, wh[6])
    cv.p(23, 16, wh[6])
    cv.hline(20, 23, 17, wh[5])
    cv.p(21, 18, gr[4])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c14-park-birdhouse-p (1x3 = 16x48, Form-Class C)
#     Charming painted pastel-green wooden park birdhouse & seed feeder
#     mounted atop a rustic timber post
# ---------------------------------------------------------------------------
def gen_park_birdhouse_p() -> Image.Image:
    cv = Canvas(16, 48)
    md = PAL["midori"]
    tl = PAL["teal"]
    rt = PAL["rooftile"]
    ch = PAL["cha"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    sn = PAL["stone"]
    fl = PAL["foliage"]
    lw = PAL["lawn"]
    yl = PAL["yellow"]
    sw = PAL["straw"]
    gl = PAL["glass"]
    bl = PAL["blue"]
    or_r = PAL["orange"]
    wh = PAL["white"]
    pv = PAL["pavement"]

    # Ground contact shadow & small base stones/clover anchor (no grass halo!)
    cv.rect(4, 43, 13, 45, pv[0])
    cv.hline(5, 12, 46, pv[0])

    # Rustic Chamfered Cedar Mounting Post (x=5..8, y=19..45)
    for y in range(19, 45):
        cv.p(5, y, wd[1])
        cv.p(6, y, cd[5] if y % 7 != 0 else cd[4])
        cv.p(7, y, cd[3])
        cv.p(8, y, wd[0])
    # Woodgrain knot & bark texture on post
    cv.p(6, 31, wd[3])
    cv.p(7, 32, wd[2])
    cv.p(6, 38, cd[4])

    # Dressed garden base stones & tiny moss accent anchoring post foot (y=41..45)
    cv.rect(4, 42, 6, 44, sn[4])
    cv.p(4, 42, sn[5])
    cv.p(4, 44, sn[1])
    cv.rect(8, 43, 10, 45, sn[3])
    cv.p(9, 43, sn[4])
    cv.p(10, 45, sn[0])
    cv.p(5, 44, fl[3])
    cv.p(6, 45, lw[3])

    # Side Wooden Arm & Glass-Hopper Birdseed Feeder projecting right (x=8..14, y=22..31)
    # Horizontal timber bracket arm + diagonal brace
    cv.hline(8, 13, 29, cd[4])
    cv.hline(8, 13, 30, wd[1])
    cv.p(9, 31, wd[2])
    cv.p(8, 32, wd[1])
    # Seed tray (x=9..14, y=27..29) heaped with golden millet & sunflower seeds!
    cv.hline(9, 14, 28, cd[5])
    cv.p(9, 27, wd[2])
    cv.p(14, 27, wd[1])
    cv.p(14, 28, wd[1])
    cv.hline(10, 13, 27, yl[4])
    cv.p(11, 26, yl[5])
    cv.p(12, 27, sw[4])
    # Miniature clear glass seed tube hopper & pitched tin cap (x=10..13, y=22..26)
    cv.rect(10, 23, 13, 26, gl[4])
    cv.vline(11, 23, 25, gl[6])
    cv.p(11, 25, yl[3])  # seeds visible inside lower glass hopper
    cv.p(12, 25, sw[4])
    cv.hline(10, 13, 22, md[3])
    cv.hline(11, 12, 21, md[4])

    # Diagonal cedar knee braces under birdhouse platform (y=19..22)
    cv.p(4, 20, cd[4])
    cv.p(3, 19, cd[5])
    cv.p(9, 20, wd[3])
    cv.p(10, 19, wd[2])

    # Wide 3/4 Cedar Birdhouse Floor Platform (x=2..12, y=17..19)
    cv.hline(2, 12, 17, cd[6])
    cv.hline(2, 12, 18, cd[4])
    cv.hline(3, 11, 19, wd[1])
    cv.p(2, 18, wd[2])
    cv.p(12, 18, wd[0])

    # Pastel-Green Painted Wooden Birdhouse Cabin Body (x=3..11, y=9..17)
    for y in range(9, 17):
        for x in range(3, 12):
            if x == 3:
                col = md[2]
            elif x == 11:
                col = md[1]
            elif x <= 6:
                col = tl[5] if y % 2 == 0 else md[6]  # sunlit pastel mint-sage clapboard
            elif x <= 9:
                col = md[5]
            else:
                col = md[4]
            cv.p(x, y, col)

    # Cozy Dark Entrance Hole with Crisp White Trim Ring & Cedar Dowel Perch
    cv.rect(6, 11, 8, 13, wd[0])  # dark hollow interior
    cv.p(6, 10, wh[6])
    cv.p(7, 10, wh[6])
    cv.p(8, 10, wh[5])
    cv.p(5, 11, wh[6])
    cv.p(5, 12, wh[5])
    cv.p(9, 11, wh[4])
    cv.p(9, 12, wh[4])
    # Wooden perch peg sticking out at (7, 15) + cast shadow
    cv.p(7, 14, wh[5])
    cv.p(6, 15, cd[6])
    cv.p(7, 15, cd[4])
    cv.p(8, 16, md[2])  # shadow on cabin front

    # Cute Perched Bluebird on Left Corner of Platform (x=1..4, y=14..17)!
    cv.p(2, 15, bl[4])  # blue head
    cv.p(3, 15, bl[5])
    cv.p(4, 15, yl[4])  # tiny yellow beak facing entrance
    cv.p(2, 16, bl[3])  # wing
    cv.p(3, 16, or_r[4])  # robin/bluebird warm orange breast
    cv.p(1, 16, bl[2])  # tail feather

    # 3/4 Pitched Terracotta-Cedar Shingled Cottage Roof (x=1..13, y=2..10)
    # Visible 3/4 left/top shingle slope + pitched front gable eaves with white bargeboard trim!
    cv.hline(5, 9, 2, rt[1])
    cv.hline(4, 10, 3, ch[6])
    cv.hline(3, 11, 4, rt[4])
    cv.hline(2, 12, 5, rt[3])
    cv.hline(1, 13, 6, rt[4])
    cv.hline(1, 13, 7, rt[2])
    # Sunlit left roof shingles & warm terracotta texture
    for rx, ry in ((4, 4), (5, 4), (3, 5), (4, 5), (6, 5), (2, 6), (5, 6), (7, 3)):
        cv.p(rx, ry, ch[6] if rx < 6 else rt[5])
    for rx, ry in ((10, 4), (11, 5), (12, 6), (12, 7)):
        cv.p(rx, ry, rt[1])
    # Crisp white painted gable eave bargeboard trim forming cute peaked cottage front (y=6..9)
    for dx in range(6):
        lx = 7 - dx
        rx = 7 + dx
        ty = 5 + (dx * 3) // 5
        cv.p(lx, ty + 1, wh[6])
        cv.p(rx, ty + 1, wh[5] if dx < 4 else wh[4])
        if ty + 2 <= 9 and 3 <= lx <= 11:
            cv.p(lx, ty + 2, md[1])  # under-eave shadow on pastel wall
        if ty + 2 <= 9 and 3 <= rx <= 11:
            cv.p(rx, ty + 2, md[1])

    return cv.im


GENERATORS: list[tuple[str, tuple[int, int], str, str, Callable[[], Image.Image]]] = [
    ("mo2k-c14-park-bench-wood", (48, 32), "A", "공원 클래식 원목·주철 벤치", gen_park_bench_wood),
    ("mo2k-c14-park-pergola-vine", (64, 48), "C", "공원 등나무 덩굴 파고라 쉼터", gen_park_pergola_vine),
    ("mo2k-c14-park-fountain-tier", (48, 48), "A", "공원 광장 2단 석재 분수대", gen_park_fountain_tier),
    ("mo2k-c14-park-gazebo-hex", (64, 64), "A", "호수공원 팔각 목재 정자 쉼터", gen_park_gazebo_hex),
    ("mo2k-c14-park-picnic-tbl", (48, 32), "A", "공원 피크닉 테이블 & 도시락 바구니", gen_park_picnic_tbl),
    ("mo2k-c14-park-lamp-classic", (16, 64), "C", "산책로 클래식 2구 글로브 공원등", gen_park_lamp_classic),
    ("mo2k-c14-park-map-board", (48, 48), "B", "공원 산책로 종합안내 지도판", gen_park_map_board),
    ("mo2k-c14-park-water-fnt", (16, 32), "C", "공원 석재 음수대 & 반려견 급수볼", gen_park_water_fnt),
    ("mo2k-c14-park-trash-wood", (32, 32), "A", "공원 목재 슬랫 분리수거함", gen_park_trash_wood),
    ("mo2k-c14-park-birdhouse-p", (16, 48), "C", "공원 나무 새집 기둥 & 모이통", gen_park_birdhouse_p),
]


def build_preview_4x(rendered: list[tuple[str, tuple[int, int], str, str, Image.Image]]) -> None:
    """Render a crisp 4x nearest-neighbor labeled QA sheet (5 cols x 2 rows)."""
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 320
    header_h = 44
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "Modern Objects 2000 - c14_b01 (Urban Park Bench, Pergola, Fountain & Gazebo) @ 4x QA",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, (ew, eh), fcls, _name_ko, im) in enumerate(rendered):
        c, r = idx % cols, idx // cols
        cx0 = c * cell_w
        cy0 = header_h + r * cell_h

        # Card background + subtle 16px*4 = 64px tile checkerboard stage
        draw.rectangle(
            [cx0 + 8, cy0 + 8, cx0 + cell_w - 8, cy0 + cell_h - 8],
            fill=(36, 42, 54, 255),
            outline=(68, 78, 98, 255),
        )

        scale = 4
        sw, sh = ew * scale, eh * scale
        px0 = cx0 + (cell_w - sw) // 2
        py0 = cy0 + 46 + ((cell_h - 60) - sh) // 2

        # Draw 4x tile grid backdrop behind sprite
        for ty in range(eh // 16):
            for tx in range(ew // 16):
                gx0 = px0 + tx * 64
                gy0 = py0 + ty * 64
                bg = (46, 54, 68, 255) if (tx + ty) % 2 == 0 else (40, 47, 60, 255)
                draw.rectangle([gx0, gy0, gx0 + 63, gy0 + 63], fill=bg)
        draw.rectangle([px0 - 1, py0 - 1, px0 + sw, py0 + sh], outline=(88, 102, 126, 255))

        up = im.resize((sw, sh), Image.NEAREST)
        sheet.alpha_composite(up, (px0, py0))

        short_id = sid.replace("mo2k-c14-", "")
        draw.text((cx0 + 16, cy0 + 14), f"{idx + 1}. {short_id}", fill=(250, 243, 220, 255), font=font)
        draw.text(
            (cx0 + 16, cy0 + 28),
            f"{ew // 16}x{eh // 16} ({ew}x{eh}px) Class {fcls}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    expected = {
        it["id"]: (it["w"] * 16, it["h"] * 16, it["formClass"])
        for it in cat["batches"]["c14_b01"]["items"]
    }
    assert len(GENERATORS) == len(expected), "Generator count mismatch against catalog.json"

    allowed_rgb = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}

    rendered: list[tuple[str, tuple[int, int], str, str, Image.Image]] = []
    for sid, dims, fcls, name_ko, fn in GENERATORS:
        exp_w, exp_h, exp_cls = expected[sid]
        assert (exp_w, exp_h) == dims, f"Dim mismatch {sid}: {dims} vs {(exp_w, exp_h)}"
        assert exp_cls == fcls, f"FormClass mismatch {sid}: {fcls} vs {exp_cls}"

        im = fn()
        assert im.size == dims, f"Image size mismatch {sid}: {im.size} vs {dims}"

        px = im.load()
        opaque = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                assert a in (0, 255), f"Alpha violation {sid} ({x},{y}): {a}"
                if a == 255:
                    opaque += 1
                    assert (r, g, b) != (0, 0, 0), f"Pure black pixel {sid} ({x},{y})"
                    assert (r, g, b) in allowed_rgb, f"Palette violation {sid} ({x},{y}): {(r, g, b)}"

        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        rendered.append((sid, dims, fcls, name_ko, im))
        print(f"[c14_b01] wrote {out_path.name} ({dims[0]}x{dims[1]}, Class {fcls}, opaque={opaque}px)")

    build_preview_4x(rendered)
    print(f"[c14_b01] wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
