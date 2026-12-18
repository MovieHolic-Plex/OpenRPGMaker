#!/usr/bin/env python3
"""
Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2,000
Category: c04_bath_spa — Batch: c04_b08 (파우더룸·탈의실·라커 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Binary alpha (0 or 255), 0 pure-black (#000000) pixels, Form-Class A/B/C 3/4 orthographic craft.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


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

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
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
# 1. mo2k-c04-powder-counter-3x (3x2 -> 48x32, Form Class B)
# Wide marble powder-room counter with two round backlit wall mirrors,
# tissue boxes, and hairdryers
# ---------------------------------------------------------------------------
def draw_powder_counter_3x() -> Path:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    yl = P["yellow"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    ku = P["kuro"]
    st = P["steel"]
    pk = P["pink"]
    tl = P["teal"]
    asph = P["asphalt"]

    # Ground contact shadow (right & bottom)
    c.hline(3, 46, 30, asph[1])
    c.hline(4, 45, 31, asph[0])
    c.vline(46, 17, 30, asph[1])

    # Subtle lower backsplash rail behind counter (keeps upper round mirror halos 100% isolated & glowing)
    c.rect(3, 12, 44, 13, cw[3])
    c.hline(3, 44, 12, cw[1])

    # Two slim round backlit wall mirrors (Class B: thin 1px brass rim + soft halo, NO thick forehead)
    for mcx in (13.5, 34.5):
        mcy = 7.2
        # Warm LED backlight halo
        c.ellipse_fill(mcx, mcy, 6.6, 6.5, yl[4])
        c.ellipse_fill(mcx, mcy, 6.1, 6.0, cr[6])
        # Slim 1px brass rim
        for y in range(1, 14):
            for x in range(int(mcx - 7), int(mcx + 8)):
                dist = math.hypot(x - mcx, y - mcy)
                if 4.65 <= dist <= 5.6:
                    if (x - mcx) + (y - mcy) < -1.5:
                        c.set(x, y, yl[5])
                    elif (x - mcx) + (y - mcy) > 2.0:
                        c.set(x, y, yl[1])
                    else:
                        c.set(x, y, yl[3])
                elif dist < 4.65:
                    # Mirror glass interior
                    val = (x - mcx) * 0.7 + (y - mcy)
                    if val < -2.2:
                        c.set(x, y, gl[6])
                    elif val < 1.5:
                        c.set(x, y, gl[5])
                    else:
                        c.set(x, y, cw[4])
                    # Crisp diagonal glass reflection streaks
                    rel = (x - int(mcx - 4)) + (y - int(mcy - 4))
                    if rel in (5, 6):
                        c.set(x, y, wh[6])
                    elif rel == 8:
                        c.set(x, y, wh[5])

    # Small center wall sconce lamp between mirrors
    c.rect(23, 5, 24, 8, yl[5])
    c.rect(23, 8, 24, 10, yl[2])
    c.set(23, 4, cr[6])
    c.set(24, 4, cr[6])

    # Thick lower counter body (Class B lower cabinet: 6px deep marble top y=14..19)
    # Outer marble outline
    c.rect(2, 14, 45, 20, wh[0])
    # 6px 3/4 Veined Marble Top Surface (y=15..19, plus top border y=14)
    c.hline(3, 44, 14, cw[1])
    c.rect(3, 15, 44, 19, wh[5])
    c.hline(3, 38, 15, wh[6])
    c.vline(3, 15, 19, wh[6])
    c.vline(44, 15, 19, wh[3])
    # Subtle Carrara diagonal marble veining
    veins = [
        (7, 16), (8, 16), (9, 17), (10, 18),
        (19, 15), (20, 16), (21, 16), (22, 17),
        (30, 16), (31, 17), (32, 18), (33, 18),
        (40, 15), (41, 16),
    ]
    for vx, vy in veins:
        c.set(vx, vy, wh[3])
        c.set(vx + 1, vy, wh[4])

    # Front 1px bright marble lip + 1px overhang shadow
    c.hline(3, 44, 20, wh[6])
    c.set(44, 20, wh[4])
    c.hline(2, 45, 21, wd[1])

    # Lower oak cabinet structure with two powder knee-space bays & center/side drawer pedestals
    c.rect(2, 22, 45, 29, wd[0])
    # Left drawer pedestal (x=3..8), Center drawer column (x=21..26), Right drawer pedestal (x=39..44)
    for px0, px1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(px0, 22, px1, 28, cd[4])
        c.vline(px0, 22, 28, cd[5])
        c.vline(px1, 22, 28, cd[2])
        # Two stacked drawer seams
        c.hline(px0, px1, 25, wd[2])
        # Brass pulls
        midx = (px0 + px1) // 2
        c.hline(midx, midx + 1, 23, yl[4])
        c.hline(midx, midx + 1, 27, yl[3])

    # Under-counter knee bays (x=9..20 and x=27..38) with recessed warm oak back & tucked pouf stools
    for bx0, bx1 in ((9, 20), (27, 38)):
        c.rect(bx0, 22, bx1, 29, ku[1])
        c.hline(bx0, bx1, 22, wd[0])
        c.rect(bx0 + 1, 23, bx1 - 1, 26, wd[2])
        # Tucked cushioned vanity stool top peeking under counter
        sx0, sx1 = bx0 + 3, bx1 - 3
        c.rect(sx0, 25, sx1, 27, cr[4])
        c.hline(sx0, sx1, 25, cr[5])
        c.hline(sx0, sx1, 27, cr[2])
        c.vline(sx0 + 1, 28, 29, wd[3])
        c.vline(sx1 - 1, 28, 29, wd[2])

    # Props on marble countertop (left station & right station)
    for ox in (0, 21):
        # Crisp white/wood tissue box with puff of white tissue
        tx = 5 + ox
        c.rect(tx, 15, tx + 4, 17, cd[3])
        c.hline(tx, tx + 4, 15, cd[5])
        c.hline(tx + 1, tx + 3, 14, wh[6])
        c.set(tx + 2, 13, wh[6])
        c.set(tx + 3, 13, wh[5])

        # Skincare pump bottles
        c.rect(tx + 6, 14, tx + 7, 17, tl[4] if ox == 0 else pk[4])
        c.set(tx + 6, 13, wh[6])
        c.rect(tx + 9, 15, tx + 10, 17, cr[5])
        c.set(tx + 9, 14, yl[4])

        # Sleek hairdryer resting on counter mat
        hx = 17 + ox
        c.rect(hx, 15, hx + 3, 16, st[5])       # metallic barrel
        c.set(hx, 15, wh[6])
        c.set(hx + 3, 15, pk[3] if ox == 0 else tl[3])  # accent ring
        c.rect(hx + 2, 17, hx + 3, 18, ku[2])   # handle
        c.set(hx + 1, 18, ku[1])                # cord curl

    return c.save("mo2k-c04-powder-counter-3x")


# ---------------------------------------------------------------------------
# 2. mo2k-c04-changing-bench-wd (3x1 -> 48x16, Form Class A)
# Sturdy warm-oak slatted locker-room changing bench with clean 5px+ top and black steel legs
# ---------------------------------------------------------------------------
def draw_changing_bench_wd() -> Path:
    c = Canvas(48, 16)
    cd = P["cedar"]
    wd = P["wood"]
    ku = P["kuro"]
    wh = P["white"]
    tl = P["teal"]
    asph = P["asphalt"]

    # Ground contact shadow connecting legs
    c.hline(4, 44, 14, asph[1])
    c.hline(3, 8, 15, asph[0])
    c.hline(21, 26, 15, asph[0])
    c.hline(39, 45, 15, asph[0])

    # Recessed back legs & lower steel shoe-shelf rail (depth offset!)
    c.hline(6, 41, 11, ku[1])
    c.hline(6, 41, 12, ku[2])
    for lx in (6, 24, 41):
        c.rect(lx, 9, lx + 1, 13, ku[0])

    # Front black steel square U-legs (left, center, right) - NO #000000
    for lx in (3, 22, 41):
        c.rect(lx, 9, lx + 2, 14, ku[1])
        c.vline(lx, 9, 14, ku[3])       # left light catch
        c.vline(lx + 1, 9, 14, ku[2])
        c.vline(lx + 2, 9, 14, ku[0])   # right dark edge
        c.hline(lx, lx + 2, 14, ku[0])  # rubber foot pad

    # Bench outer dark wood border around 6px 3/4 top seat (y=1..9)
    c.rect(2, 1, 45, 9, wd[0])
    # Black steel end-frame brackets clasping left & right ends
    for ex in (2, 44):
        c.rect(ex, 2, ex + 1, 8, ku[2])
        c.vline(ex, 2, 8, ku[3])
        c.vline(ex + 1, 2, 8, ku[0])

    # 6px 3/4 Top Seat Plane (y=2..7): 3 crisp horizontal warm-oak slats!
    # Slat 1 (back): y=2..3
    c.hline(4, 43, 2, cd[5])
    c.hline(4, 43, 3, cd[4])
    # Slat gap groove at y=4 (dashed dark wood grain + slatted air gap)
    c.hline(4, 43, 4, wd[2])
    for gx in range(6, 42, 4):
        c.hline(gx, gx + 1, 4, wd[0])
    # Slat 2 (mid): y=5
    c.hline(4, 43, 5, cd[5])
    # Slat gap groove at y=6
    c.hline(4, 43, 6, wd[2])
    for gx in range(5, 42, 4):
        c.hline(gx, gx + 1, 6, wd[0])
    # Slat 3 (front bright slat): y=7
    c.hline(4, 43, 7, cd[6])
    # Subtle wood grain knots across slats
    for kx, ky in ((9, 2), (16, 5), (27, 3), (31, 7), (13, 7), (23, 5)):
        c.set(kx, ky, cd[3])
        c.set(kx + 1, ky, cd[4])

    # Front seat edge bevel (y=8) + under-seat shadow (y=9)
    c.hline(4, 43, 8, cd[3])
    c.hline(3, 44, 9, wd[1])

    # Compact folded white spa towel & teal locker wrist-key band on right side (x=34..40)
    c.rect(34, 2, 40, 6, wh[1])
    c.rect(35, 2, 39, 4, wh[6])
    c.hline(35, 39, 4, wh[4])
    c.hline(35, 39, 5, wh[5])
    # Coiled teal spa locker key wristband beside towel
    c.set(32, 4, tl[4])
    c.set(33, 4, tl[5])
    c.set(32, 5, tl[2])

    return c.save("mo2k-c04-changing-bench-wd")


# ---------------------------------------------------------------------------
# 3. mo2k-c04-locker-bank-4col (3x3 -> 48x48, Form Class A)
# Clean matte-white and birch 4-column modern spa changing lockers with digital keypads
# ---------------------------------------------------------------------------
def draw_locker_bank_4col() -> Path:
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    cd = P["cedar"]
    cr = P["cream"]
    wd = P["wood"]
    ku = P["kuro"]
    tl = P["teal"]
    og = P["orange"]
    yl = P["yellow"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.hline(3, 46, 46, asph[1])
    c.hline(4, 45, 47, asph[0])
    c.vline(46, 5, 46, asph[1])

    # Strictly parallel vertical outer cabinet box (x=2..45, y=2..45)
    c.rect(2, 2, 45, 45, wd[0])

    # 3/4 Top Birch Slab (y=3..8 -> 6px flat plane + 1px front cornice y=9 + 1px eave shadow y=10)
    c.rect(3, 3, 44, 8, cd[5])
    c.hline(3, 40, 3, cd[6])
    c.vline(3, 3, 8, cd[6])
    c.vline(44, 3, 8, cd[3])
    # Subtle birch wood grain lines on top plane
    for gx, gy in ((8, 5), (9, 5), (18, 4), (19, 4), (29, 6), (30, 6), (37, 5)):
        c.set(gx, gy, cd[4])
    # Neat spare spa towel stack on top-left corner (keeps 85% of rectangular top slab crystal clear)
    c.hline(7, 12, 1, wh[0])
    c.rect(6, 2, 13, 6, wh[1])
    c.rect(7, 2, 12, 4, wh[6])
    c.hline(7, 12, 5, wh[4])

    # Front birch cornice lip + eave overhang shadow
    c.hline(3, 44, 9, cd[6])
    c.set(44, 9, cd[4])
    c.hline(2, 45, 10, wd[1])

    # Birch wood surround frame on front face (y=11..43)
    c.rect(3, 11, 44, 43, cd[4])
    c.vline(3, 11, 43, cd[5])
    c.vline(44, 11, 43, cd[2])

    # Recessed matte-charcoal toe-kick plinth (y=44..45)
    c.rect(3, 44, 44, 45, ku[1])
    c.hline(3, 44, 44, ku[0])

    # 4 columns x 2 tiers = 8 modern matte-white locker doors
    col_ranges = [(4, 13), (14, 23), (24, 33), (34, 43)]
    tier_ranges = [(12, 26), (28, 42)]

    # Horizontal birch divider between upper and lower tiers
    c.hline(4, 43, 27, cd[3])

    for col_idx, (x0, x1) in enumerate(col_ranges):
        # Vertical seam between columns
        if col_idx > 0:
            c.vline(x0, 12, 42, cw[1])
        for tier_idx, (y0, y1) in enumerate(tier_ranges):
            dx0 = x0 + (1 if col_idx > 0 else 0)
            dx1 = x1
            # Matte-white door panel
            c.rect(dx0, y0, dx1, y1, wh[5])
            c.hline(dx0, dx1 - 1, y0, wh[6])         # top highlight
            c.vline(dx0, y0, y1 - 1, wh[6])          # left highlight
            c.vline(dx1, y0, y1, cw[2])              # right door bevel
            c.hline(dx0, dx1, y1, cw[2])             # bottom door bevel

            # Top louver air vents (2 crisp horizontal slots)
            c.hline(dx0 + 2, dx1 - 2, y0 + 2, cw[1])
            c.hline(dx0 + 2, dx1 - 2, y0 + 4, cw[1])

            # Warm brass/birch locker number tag (top-left below vents)
            c.rect(dx0 + 1, y0 + 6, dx0 + 3, y0 + 7, yl[3])
            c.set(dx0 + 1, y0 + 6, yl[5])

            # Sleek dark digital keypad lock + glowing LED indicator + recessed pull
            kx = dx1 - 3
            ky = y0 + 7
            c.rect(kx, ky, kx + 1, ky + 4, ku[1])
            c.set(kx, ky, ku[3])
            # Keypad micro-dots
            c.set(kx, ky + 2, cw[4])
            c.set(kx + 1, ky + 3, cw[3])
            # LED status: mostly available cyan/teal, 2 occupied amber/orange
            occupied = (col_idx == 1 and tier_idx == 0) or (col_idx == 3 and tier_idx == 1)
            c.set(kx + 1, ky + 1, og[4] if occupied else tl[5])

    return c.save("mo2k-c04-locker-bank-4col")


# ---------------------------------------------------------------------------
# 4. mo2k-c04-towel-return-bin (1x2 -> 16x32, Form Class A)
# Wood-grain spa towel-drop chute cabinet with top slot and visible white towel hamper inside
# ---------------------------------------------------------------------------
def draw_towel_return_bin() -> Path:
    c = Canvas(16, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    ku = P["kuro"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.hline(2, 14, 30, asph[1])
    c.hline(3, 13, 31, asph[0])
    c.vline(14, 7, 30, asph[1])

    # Outer dark wood outline (x=1..13, y=3..29)
    c.rect(1, 3, 13, 29, wd[0])

    # 6px 3/4 Top Surface (y=4..9)
    c.rect(2, 4, 12, 9, cd[5])
    c.hline(2, 11, 4, cd[6])
    c.vline(2, 4, 9, cd[6])
    c.vline(12, 4, 9, cd[3])

    # Top towel-drop chute opening (x=4..10, y=5..8) with inner dark bevel
    c.rect(4, 5, 10, 8, dw[0])
    c.hline(4, 10, 5, wd[2])
    c.hline(4, 10, 8, cd[6])
    # Fluffy white towel corner draped into the top drop chute!
    c.rect(5, 6, 7, 8, wh[5])
    c.set(5, 5, wh[6])
    c.set(6, 5, wh[6])
    c.set(6, 9, wh[4])

    # Front lip (y=10) + eave overhang shadow (y=11)
    c.hline(2, 12, 10, cd[6])
    c.set(12, 10, cd[4])
    c.hline(1, 13, 11, wd[1])

    # Front wood cabinet body (y=12..28)
    c.rect(2, 12, 12, 28, cd[4])
    c.vline(2, 12, 28, cd[5])
    c.vline(12, 12, 28, cd[2])
    # Subtle wood grain
    c.vline(4, 12, 16, cd[3])
    c.vline(10, 12, 16, cd[3])

    # Brass "TOWEL" plaque at upper front (y=13..14)
    c.rect(5, 13, 9, 14, yl[3])
    c.hline(5, 8, 13, yl[5])

    # Large lower viewing cutout / hamper bay (x=3..11, y=16..26) showing piled white towels
    c.rect(3, 16, 11, 26, dw[1])
    # Mound of fluffy used white & cream spa towels inside hamper
    towel_pixels = [
        (5, 18, wh[5]), (6, 18, wh[6]), (8, 18, cr[5]), (9, 18, cr[6]),
        (4, 19, wh[5]), (5, 19, wh[6]), (6, 19, wh[6]), (7, 19, cw[3]), (8, 19, cr[6]), (9, 19, cr[5]), (10, 19, cr[4]),
        (4, 20, wh[6]), (5, 20, wh[6]), (6, 20, wh[5]), (7, 20, wh[4]), (8, 20, wh[6]), (9, 20, wh[5]), (10, 20, cw[3]),
        (4, 22, wh[4]), (5, 22, wh[5]), (6, 22, wh[6]), (7, 22, cw[3]), (8, 22, cr[5]), (9, 22, wh[6]), (10, 22, wh[4]),
        (4, 23, cw[3]), (5, 23, wh[6]), (6, 23, wh[6]), (7, 23, wh[5]), (8, 23, wh[4]), (9, 23, wh[5]), (10, 23, cw[2]),
        (4, 24, wh[5]), (5, 24, wh[4]), (6, 24, cr[5]), (7, 24, cr[6]), (8, 24, cr[4]), (9, 24, wh[5]), (10, 24, wh[3]),
        (4, 25, cw[2]), (5, 25, wh[3]), (6, 25, cr[4]), (7, 25, cr[3]), (8, 25, wh[4]), (9, 25, cw[3]), (10, 25, cw[2]),
    ]
    for tx, ty, tc in towel_pixels:
        c.set(tx, ty, tc)

    # Slim horizontal chrome retaining rod across hamper cutout (y=21) so white towels read unmistakably
    c.hline(3, 11, 21, P["steel"][4])
    c.hline(4, 8, 21, P["steel"][6])
    c.hline(3, 11, 16, wd[0])
    c.hline(3, 11, 26, cd[5])

    # Dark recessed toe-kick plinth (y=28..29)
    c.rect(2, 28, 12, 29, ku[1])

    return c.save("mo2k-c04-towel-return-bin")


# ---------------------------------------------------------------------------
# 5. mo2k-c04-hairdryer-wall-bay (2x2 -> 32x32, Form Class B)
# Wall-mounted oak powder station with dual chrome hairdryers, combs, and skincare pumps
# ---------------------------------------------------------------------------
def draw_hairdryer_wall_bay() -> Path:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    md = P["midori"]
    pk = P["pink"]
    cr = P["cream"]
    yl = P["yellow"]
    asph = P["asphalt"]

    # Ground shadow for wall-station footprint & mini waste bin below
    c.hline(4, 28, 29, asph[1])
    c.hline(11, 21, 30, asph[0])

    # Upper wall-mounted slim oak backboard (Class B thin upper panel: 2px top rim y=2..3)
    c.rect(2, 2, 29, 15, wd[0])
    c.hline(3, 28, 2, cd[6])
    c.hline(3, 28, 3, cd[4])
    c.rect(3, 4, 28, 14, cd[3])
    c.vline(3, 3, 14, cd[5])
    c.vline(28, 3, 14, cd[2])

    # Inset horizontal vanity mirror strip in center of oak backboard (x=9..22, y=5..12)
    c.rect(9, 5, 22, 12, wd[1])
    c.rect(10, 6, 21, 11, gl[5])
    c.hline(10, 17, 6, gl[6])
    # Diagonal mirror sheen
    for i in range(5):
        c.set(12 + i, 10 - i, wh[6])
        c.set(14 + i, 10 - i, gl[6])

    # Dual wall-holstered chrome hairdryers on left (x=4..8) and right (x=23..27)
    # Left hairdryer (pointing right toward mirror)
    c.rect(4, 6, 6, 8, st[5])       # chrome rear barrel
    c.hline(4, 6, 6, wh[6])         # top specular gleam
    c.set(4, 7, ku[2])              # rear intake grille
    c.rect(7, 7, 8, 8, ku[2])       # tapered concentrator nozzle
    c.hline(4, 7, 10, st[4])        # chrome wall holster ring
    c.rect(5, 9, 6, 12, ku[1])      # pistol handle sitting in ring
    # Right hairdryer (pointing left toward mirror)
    c.rect(25, 6, 27, 8, st[5])     # chrome rear barrel
    c.hline(25, 27, 6, wh[6])
    c.set(27, 7, ku[2])             # rear intake grille
    c.rect(23, 7, 24, 8, ku[2])     # tapered concentrator nozzle
    c.hline(24, 27, 10, st[4])      # chrome wall holster ring
    c.rect(25, 9, 26, 12, ku[1])    # pistol handle sitting in ring

    # Thick cantilevered oak shelf & drawer console (Class B lower body: 5px top y=15..19)
    c.rect(2, 15, 29, 24, wd[0])
    c.rect(3, 15, 28, 19, cd[5])
    c.hline(3, 25, 15, cd[6])
    c.vline(3, 15, 19, cd[6])
    c.vline(28, 15, 19, cd[3])
    # Front lip (y=20) + drawer front (y=21..23)
    c.hline(3, 28, 20, cd[6])
    c.hline(3, 28, 21, wd[1])
    c.rect(3, 22, 28, 23, cd[3])
    c.vline(15, 22, 23, wd[1])
    c.hline(8, 10, 22, yl[4])
    c.hline(21, 23, 22, yl[4])

    # Coiled black power cords hanging below left & right holsters (y=21..27)
    for cx0 in (5, 25):
        c.set(cx0, 25, ku[1])
        c.set(cx0 + 1, 26, ku[2])
        c.set(cx0, 27, ku[1])

    # Combs/brushes cup & skincare pump bottles sitting on the 5px oak shelf
    # Ceramic comb & brush cup (x=10..12, y=13..17)
    c.rect(10, 15, 12, 17, cr[5])
    c.set(10, 15, wh[6])
    c.vline(10, 12, 14, cd[3])   # wooden hairbrush
    c.set(10, 12, ku[2])
    c.vline(12, 13, 14, pk[4])   # pastel comb

    # Skincare pump bottles (x=14..21)
    # Bottle 1: sage toner pump
    c.rect(14, 14, 16, 18, md[5])
    c.vline(14, 14, 18, md[6])
    c.set(15, 13, wh[6])
    c.set(16, 13, wh[5])
    # Bottle 2: pink emulsion pump
    c.rect(18, 15, 19, 18, pk[4])
    c.set(18, 14, wh[6])
    # Jar 3: cream jar with gold lid
    c.rect(21, 16, 22, 18, cr[6])
    c.hline(21, 22, 16, yl[4])

    # Wall brackets & brushed-steel mini pedal bin tucked underneath (x=13..18, y=25..29)
    c.vline(4, 25, 27, wd[1])
    c.vline(27, 25, 27, wd[1])
    c.rect(13, 25, 18, 29, st[1])
    c.hline(14, 17, 25, st[6])
    c.rect(14, 26, 17, 28, st[4])
    c.vline(14, 26, 28, st[5])
    c.hline(15, 16, 29, ku[2])  # foot pedal

    return c.save("mo2k-c04-hairdryer-wall-bay")


# ---------------------------------------------------------------------------
# 6. mo2k-c04-body-dryer-plate (1x1 -> 16x16, Form Class A)
# Modern white circular step-on full-body warm-air dryer pad with subtle glowing ring
# ---------------------------------------------------------------------------
def draw_body_dryer_plate() -> Path:
    c = Canvas(16, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    tl = P["teal"]
    gl = P["glass"]
    ku = P["kuro"]
    asph = P["asphalt"]

    cx, cy = 7.5, 7.0
    rx, ry = 6.3, 4.8

    # Ground contact shadow underneath elliptical base (y=9..14)
    c.ellipse_fill(cx + 0.5, cy + 3.2, rx, ry, asph[1])

    # 3/4 Cylindrical Side Skirt (3px vertical thickness below top ellipse!)
    for dy_off in (2.2, 1.4, 0.7):
        for y in range(1, 15):
            for x in range(1, 15):
                dx = (x - cx) / rx
                dy = (y - (cy + dy_off)) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 >= 0.76 or y >= 12:
                        c.set(x, y, cw[0])
                    elif x < 6:
                        c.set(x, y, wh[4])
                    elif x < 10:
                        c.set(x, y, cw[3])
                    else:
                        c.set(x, y, cw[1])

    # Glowing cyan/teal perimeter LED halo ring along upper bevel
    for y in range(1, 13):
        for x in range(1, 15):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.74:
                    c.set(x, y, tl[4] if x > 9 or y > 9 else gl[6])
                elif d2 >= 0.58:
                    c.set(x, y, tl[5] if (x + y) % 2 == 0 else wh[6])
                else:
                    # Matte pearl-white top deck
                    c.set(x, y, wh[6] if (x + y) < 13 else wh[5])

    # Top outline along back edge so white pad pops cleanly on light floors too
    for x in range(4, 12):
        if c.get(x, 2) != TRANSPARENT and c.get(x, 1) == TRANSPARENT:
            c.set(x, 2, cw[1])
    for x in (2, 3, 12, 13):
        for y in (3, 4):
            if c.get(x, y) != TRANSPARENT and c.get(x, y - 1) == TRANSPARENT:
                c.set(x, y, cw[1])

    # Left & Right ergonomic non-slip foot pads + radial warm-air vent nozzles
    # Left foot zone (x=4..6, y=5..8)
    c.rect(5, 5, 6, 8, cw[3])
    c.set(5, 5, cw[2])
    c.set(5, 8, st[3])
    # Right foot zone (x=9..10, y=5..8)
    c.rect(9, 5, 10, 8, cw[3])
    c.set(10, 5, cw[2])
    c.set(10, 8, st[3])

    # Center air-jet grille dots & top digital LED indicator
    c.set(7, 4, tl[5])
    c.set(8, 4, tl[4])
    for vy in (6, 8):
        c.set(7, vy, st[3])
        c.set(8, vy, st[3])
    c.set(4, 7, st[3])
    c.set(11, 7, st[3])

    return c.save("mo2k-c04-body-dryer-plate")


# ---------------------------------------------------------------------------
# 7. mo2k-c04-privacy-curtain-sp (2x3 -> 32x48, Form Class C)
# Curved ceiling-track sage linen privacy changing curtain partially drawn showing bench inside
# ---------------------------------------------------------------------------
def draw_privacy_curtain_sp() -> Path:
    c = Canvas(32, 48)
    md = P["midori"]
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    ku = P["kuro"]
    asph = P["asphalt"]

    # Ground contact shadow under curved booth footprint
    c.hline(4, 28, 45, asph[1])
    c.hline(5, 27, 46, asph[0])

    # Back wall / rear curtain lining inside the booth (dimly lit deep sage, y=5..40)
    c.rect(5, 5, 26, 40, md[1])
    for bx in range(6, 26):
        tone = md[2] if (bx % 4 in (0, 1)) else md[1]
        c.vline(bx, 6, 39, tone)

    # Interior Booth Floor Slatted Hinoki Duckboard Mat (x=8..24, y=39..44)
    c.rect(8, 39, 24, 44, wd[0])
    for my in (40, 42):
        c.hline(9, 23, my, cd[4])
    for my in (41, 43):
        c.hline(9, 23, my, wd[2])

    # Interior Warm-Oak Changing Bench / Stool peeking through opening (x=12..24, y=29..39)
    # Bench legs
    c.rect(13, 35, 14, 39, ku[1])
    c.rect(22, 35, 23, 39, ku[0])
    # 4px 3/4 Wooden Seat Top (y=29..32) + 1px lip (y=33) + shadow (y=34)
    c.rect(12, 29, 24, 34, wd[0])
    c.rect(13, 30, 23, 32, cd[5])
    c.hline(13, 21, 30, cd[6])
    c.hline(13, 23, 33, cd[3])
    # Folded cream garment / spa robe resting on inner bench corner
    c.rect(19, 27, 23, 30, cr[5])
    c.hline(19, 22, 27, cr[6])
    c.hline(19, 23, 30, cr[3])

    # Small brass robe hook + white towel hanging inside back wall (x=18..20, y=13..21)
    c.set(19, 13, yl[4])
    c.rect(18, 14, 20, 21, wh[4])
    c.vline(18, 14, 20, wh[5])
    c.vline(20, 14, 21, wh[2])

    # Front-Left Sage Linen Curtain Panel (x=3..16, y=8..44) - lush vertical pleats!
    pleat_cols_left = [
        (3, md[0]),
        (4, md[4]), (5, md[6]), (6, md[5]), (7, md[3]),
        (8, md[5]), (9, md[6]), (10, md[4]), (11, md[2]),
        (12, md[4]), (13, md[6]), (14, md[5]), (15, md[3]),
        (16, md[1]),
    ]
    for px, col in pleat_cols_left:
        y_top = 8 if 5 <= px <= 15 else 7
        y_bot = 44 if (px % 4 in (1, 2)) else 43
        c.vline(px, y_top, y_bot, col)
        # Top header pleat gathers
        c.set(px, y_top, md[2] if col == md[0] else md[5])
        # Subtle linen weave highlight near upper-left light source
        if col == md[6]:
            c.vline(px, y_top + 2, y_top + 14, md[7])
        # Weighted bottom hemstitch line
        c.set(px, y_bot, md[1])
        c.set(px, y_bot - 1, md[2] if col in (md[2], md[3]) else md[4])

    # Front-Right Gathered / Tied-Back Sage Linen Curtain Panel (x=22..28, y=7..44)
    for y in range(7, 45):
        # Hourglass pinch around tieback at y=25..26
        dist_tie = abs(y - 25)
        x_inner = 24 if dist_tie <= 2 else (23 if dist_tie <= 6 else 22)
        x_outer = 27 if dist_tie <= 3 else 28
        for x in range(x_inner, x_outer + 1):
            if x == x_inner or x == x_outer:
                c.set(x, y, md[1])
            elif x == x_inner + 1:
                c.set(x, y, md[5] if y < 25 else md[6])
            elif x == x_inner + 2:
                c.set(x, y, md[4])
            else:
                c.set(x, y, md[3])
        if y == 44:
            for x in range(x_inner, x_outer + 1):
                c.set(x, y, md[1])

    # Warm tan leather/brass curtain tieback band at y=25..26 on right panel
    c.rect(24, 25, 27, 26, cd[4])
    c.hline(24, 26, 25, cd[6])
    c.set(27, 25, yl[4])

    # Class C Curved 3/4 Brushed-Steel Ceiling Track Oval Loop (y=2..9)
    # Ceiling suspension rods (2 slim vertical mounts at top)
    c.vline(9, 0, 2, st[3])
    c.vline(22, 0, 2, st[2])
    # Back arc of oval rail (y=2..5)
    for x in range(4, 28):
        dx = (x - 15.5) / 12.0
        if abs(dx) <= 1.0:
            by = int(round(5.0 - 2.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.set(x, by, st[2])
            c.set(x, by + 1, st[4])
    # Front arc of oval rail (y=5..8, 2px slim tubular pipe + glints + curtain rings)
    for x in range(3, 29):
        dx = (x - 15.5) / 12.5
        if abs(dx) <= 1.0:
            fy = int(round(5.2 + 2.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.set(x, fy - 1, st[1])
            c.set(x, fy, st[6] if x < 18 else st[5])
            c.set(x, fy + 1, st[2])
            # Curtain ring hooks along drawn left & right sections
            if (4 <= x <= 15 or 23 <= x <= 27) and x % 2 == 1:
                c.set(x, fy + 2, yl[4])

    return c.save("mo2k-c04-privacy-curtain-sp")


# ---------------------------------------------------------------------------
# 8. mo2k-c04-shoe-locker-spa (2x3 -> 32x48, Form Class A)
# Grid of 12 compact wooden spa entrance shoe cubbies with brass number tags and keys
# ---------------------------------------------------------------------------
def draw_shoe_locker_spa() -> Path:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    rd = P["red"]
    tl = P["teal"]
    fl = P["foliage"]
    wh = P["white"]
    ku = P["kuro"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.hline(3, 30, 46, asph[1])
    c.hline(4, 29, 47, asph[0])
    c.vline(30, 5, 46, asph[1])

    # Outer parallel rectangular wooden cabinet (x=2..29, y=2..45)
    c.rect(2, 2, 29, 45, wd[0])

    # 6px 3/4 Top Cedar Surface (y=3..8) + 1px front cornice (y=9) + 1px eave shadow (y=10)
    c.rect(3, 3, 28, 8, cd[5])
    c.hline(3, 25, 3, cd[6])
    c.vline(3, 3, 8, cd[6])
    c.vline(28, 3, 8, cd[3])
    for gx, gy in ((11, 5), (12, 5), (17, 4), (18, 4), (14, 7)):
        c.set(gx, gy, cd[4])

    # Small brass key-return tray on top-left (x=5..10, y=4..6)
    c.rect(5, 4, 10, 6, yl[2])
    c.rect(6, 5, 9, 5, yl[5])
    c.set(7, 5, rd[4])  # returned red wrist key inside tray

    # Tiny ceramic welcome succulent on top-right corner (x=22..25, y=1..6)
    c.rect(22, 4, 25, 6, wh[5])
    c.hline(22, 25, 6, wh[3])
    c.set(23, 1, fl[4])
    c.set(23, 2, fl[6])
    c.set(24, 2, fl[4])
    c.set(22, 3, fl[4])
    c.set(23, 3, fl[5])
    c.set(24, 3, fl[3])
    c.set(25, 3, fl[2])

    # Front cornice & eave shadow
    c.hline(3, 28, 9, cd[6])
    c.set(28, 9, cd[4])
    c.hline(2, 29, 10, wd[1])

    # Wooden cabinet front face (y=11..43) with crisp dark cubby grid dividers
    c.rect(3, 11, 28, 43, wd[1])
    c.vline(3, 11, 43, cd[4])
    c.vline(28, 11, 43, wd[1])

    # 3 columns x 4 rows = 12 compact wooden spa shoe cubbies!
    cols = [(4, 10), (12, 19), (21, 27)]
    rows = [(12, 18), (20, 26), (28, 34), (36, 42)]

    for r_idx, (y0, y1) in enumerate(rows):
        for c_idx, (x0, x1) in enumerate(cols):
            idx = r_idx * 3 + c_idx
            # One cubby (row 2, col 1 -> idx 7) open/glass-peek showing neatly placed white spa slippers!
            if idx == 7:
                c.rect(x0, y0, x1, y1, dw[0])
                c.hline(x0, x1, y1, cd[3])
                # Pair of white bathhouse slippers inside cubby
                c.rect(x0 + 1, y1 - 2, x0 + 2, y1 - 1, wh[5])
                c.set(x0 + 1, y1 - 2, wh[6])
                c.rect(x0 + 4, y1 - 2, x0 + 5, y1 - 1, wh[4])
                c.set(x0 + 4, y1 - 2, wh[5])
                # Brass number plaque at top
                c.hline(x0 + 2, x0 + 4, y0, yl[4])
                continue

            # Closed warm cedar cubby door
            c.rect(x0, y0, x1, y1, cd[4])
            c.hline(x0, x1 - 1, y0, cd[5])
            c.vline(x0, y0, y1 - 1, cd[5])
            c.vline(x1, y0, y1, wd[2])
            c.hline(x0, x1, y1, wd[2])
            # Bottom finger vent notch
            c.hline(x0 + 2, x1 - 2, y1 - 1, wd[3])

            # Gleaming brass number plaque (top-left/center)
            c.hline(x0 + 1, x0 + 2, y0 + 1, yl[5])
            c.set(x0 + 2, y0 + 1, yl[3])

            # Brass lock cylinder + dangling bathhouse key fob on right edge
            kx = x1 - 1
            ky = y0 + 3
            c.set(kx, ky, yl[4])
            # Most cubbies have key inserted with red/teal numbered fob dangling 1px below
            if idx not in (2, 9):
                tag_col = rd[4] if (idx % 2 == 0) else tl[4]
                c.set(kx, ky + 1, tag_col)

    # Recessed dark wood plinth base (y=44..45)
    c.rect(3, 44, 28, 45, ku[1])
    c.hline(3, 28, 44, dw[1])

    return c.save("mo2k-c04-shoe-locker-spa")


# ---------------------------------------------------------------------------
# 9. mo2k-c04-drink-cooler-spa (2x2 -> 32x32, Form Class A)
# Compact wooden spa snack counter displaying chilled sweet sikhye bottles
# and woven basket of brown roasted eggs
# ---------------------------------------------------------------------------
def draw_drink_cooler_spa() -> Path:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["straw"]
    ch = P["cha"]
    cr = P["cream"]
    yl = P["yellow"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    bl = P["blue"]
    ku = P["kuro"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.hline(2, 30, 30, asph[1])
    c.hline(3, 29, 31, asph[0])
    c.vline(30, 9, 30, asph[1])

    # Counter outer box (x=1..29, y=6..29)
    c.rect(1, 6, 29, 29, wd[0])

    # 6px 3/4 Warm Hinoki Wood Countertop (y=7..12) + 1px front lip (y=13) + 1px eave shadow (y=14)
    c.rect(2, 7, 28, 12, cd[5])
    c.hline(2, 26, 7, cd[6])
    c.vline(2, 7, 12, cd[6])
    c.vline(28, 7, 12, cd[3])
    c.hline(2, 28, 13, cd[6])
    c.set(28, 13, cd[4])
    c.hline(1, 29, 14, wd[1])

    # --- ON COUNTERTOP LEFT: Chilled acrylic ice tray with 3 sweet Sikhye bottles (x=3..14, y=2..11) ---
    c.rect(3, 7, 14, 11, gl[3])
    c.rect(4, 8, 13, 10, gl[6])
    c.hline(4, 13, 10, wh[6])  # crushed ice bed
    # 3 golden-amber Sikhye PET/glass bottles standing in ice
    for bx, cap_col in ((5, rd[4]), (8, bl[4]), (11, rd[4])):
        c.hline(bx, bx + 1, 2, cap_col)          # bottle cap
        c.rect(bx, 3, bx + 1, 4, gl[6])          # bottle neck
        c.rect(bx, 5, bx + 1, 7, yl[4])          # golden sikhye tea
        c.set(bx, 5, yl[5])                      # amber highlight
        c.hline(bx, bx + 1, 8, cr[6])            # sweet white rice grains at bottom!

    # --- ON COUNTERTOP RIGHT: Woven straw basket heaped with brown jjimjilbang roasted eggs (x=16..27, y=3..11) ---
    # Woven rattan basket rim & base
    c.rect(16, 7, 27, 11, wd[1])
    c.rect(17, 8, 26, 10, st[3])
    for wx in range(17, 27, 2):
        c.set(wx, 9, st[4])
        c.set(wx + 1, 10, st[2])
    c.hline(17, 26, 8, st[5])

    # Heap of 6 glossy brown roasted eggs (구운계란) nestled inside basket (y=3..8)
    eggs = [
        (18, 6), (21, 6), (24, 6),   # front row of eggs
        (19, 4), (23, 4),            # upper row of eggs
        (21, 3),                     # top peak egg
    ]
    for ex, ey in eggs:
        c.rect(ex, ey, ex + 2, ey + 1, ch[4])
        c.set(ex, ey, ch[6])         # warm glossy shell highlight
        c.set(ex + 1, ey, ch[5])
        c.set(ex + 2, ey + 1, ch[2]) # shaded shell underside

    # --- FRONT BODY (y=15..28) ---
    c.rect(2, 15, 28, 28, cd[4])
    c.vline(2, 15, 28, cd[5])
    c.vline(28, 15, 28, cd[2])

    # Left half: Built-in illuminated glass mini beverage cooler (x=3..16, y=16..27)
    c.rect(3, 16, 16, 27, ku[1])       # dark metallic cooler door frame
    c.box_outline(3, 16, 16, 27, ku[2])
    c.vline(15, 19, 24, cw[4])         # sleek silver door handle
    # Illuminated cool interior window (x=4..14, y=17..26)
    c.rect(4, 17, 14, 26, gl[4])
    c.hline(4, 14, 17, wh[6])          # top white LED strip light!
    c.hline(4, 14, 22, cw[3])          # wire fridge shelf

    # Upper fridge shelf: 3 chilled Sikhye cans/bottles (y=18..21)
    for fx in (5, 8, 11):
        c.rect(fx, 19, fx + 1, 21, yl[4])
        c.set(fx, 18, rd[4])
        c.set(fx, 21, cr[6])
    # Lower fridge shelf: chilled mineral water & barley tea bottles (y=23..26)
    for fx, bcol in ((5, gl[6]), (8, gl[5]), (11, ch[5])):
        c.rect(fx, 24, fx + 1, 26, bcol)
        c.set(fx, 23, bl[4] if bcol != ch[5] else yl[4])

    # Diagonal glass door sheen
    c.set(5, 20, wh[6])
    c.set(6, 19, wh[6])

    # Right half: Slatted hinoki wood panel + cute Korean snack menu sign (x=18..27, y=16..27)
    for sx in range(18, 28, 2):
        c.vline(sx, 16, 27, cd[3])
    # Cream wooden menu board (x=19..26, y=17..23)
    c.rect(19, 17, 26, 23, wd[1])
    c.rect(20, 18, 25, 22, cr[6])
    # Micro menu icons: amber cup + brown egg + price dots
    c.set(21, 19, yl[3])
    c.hline(23, 24, 19, wd[2])
    c.set(21, 21, ch[4])
    c.hline(23, 24, 21, rd[3])

    # Dark plinth base (y=28..29)
    c.rect(2, 28, 28, 29, ku[1])

    return c.save("mo2k-c04-drink-cooler-spa")


# ---------------------------------------------------------------------------
# 10. mo2k-c04-weigh-height-mach (1x3 -> 16x48, Form Class B)
# Clinical-modern white automatic height-and-weight stadiometer platform
# with vertical column and digital readout
# ---------------------------------------------------------------------------
def draw_weigh_height_mach() -> Path:
    c = Canvas(16, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    ku = P["kuro"]
    tl = P["teal"]
    gr = P["green"]
    og = P["orange"]
    asph = P["asphalt"]

    # Ground contact shadow around 3/4 platform base
    c.hline(3, 14, 46, asph[1])
    c.hline(4, 13, 47, asph[0])
    c.vline(14, 38, 46, asph[1])

    # --- LOWER THICK 3/4 SCALE PLATFORM (Class B base: 6px top y=36..41 + 3px skirt y=42..44) ---
    c.rect(2, 36, 13, 45, cw[0])
    # 6px 3/4 top deck (y=36..41)
    c.rect(3, 36, 12, 41, wh[5])
    c.hline(3, 11, 36, wh[6])
    c.vline(3, 36, 41, wh[6])
    c.vline(12, 36, 41, cw[3])
    # Dark non-slip rubber standing mat on forward 3/4 scale deck (x=4..11, y=37..41)
    c.rect(4, 37, 11, 41, asph[2])
    # Left & right ergonomic grey foot-placement pads
    c.rect(5, 38, 6, 40, st[3])
    c.set(5, 38, st[4])
    c.rect(9, 38, 10, 40, st[3])
    c.set(9, 38, st[4])
    # Front bevel lip (y=42) + 3D platform side skirt (y=43..44) + rubber leveling feet (y=45)
    c.hline(3, 12, 42, wh[6])
    c.set(12, 42, cw[3])
    c.hline(3, 12, 43, cw[3])
    c.hline(3, 12, 44, cw[2])
    c.hline(2, 13, 45, asph[1])
    c.rect(3, 45, 4, 45, ku[1])
    c.rect(11, 45, 12, 45, ku[1])

    # --- SLIM VERTICAL STADIOMETER COLUMN mounted at rear of platform (x=6..9, y=13..36) ---
    c.rect(5, 13, 10, 36, cw[0])
    c.vline(6, 13, 36, wh[6])     # lit left column face
    c.vline(7, 13, 36, wh[5])
    c.vline(8, 13, 36, cw[4])     # ruler track
    c.vline(9, 13, 36, cw[2])     # shaded right edge
    # Centimeter ruler graduation tick marks along column
    for ry in range(15, 35, 2):
        c.set(8, ry, cw[1] if ry % 4 == 1 else st[3])
    # Column base flange bolted to rear of platform (y=36)
    c.rect(6, 36, 9, 36, cw[3])
    c.set(6, 36, wh[5])

    # --- UPPER ULTRASONIC SENSOR BOOM & DIGITAL READOUT HEAD (y=2..13) ---
    # Ultrasonic overhead measuring boom projecting forward in 3/4 (x=3..12, y=2..6)
    c.rect(3, 2, 12, 6, cw[0])
    # 3px 3/4 top cap of slim sensor arm (y=2..4)
    c.hline(4, 11, 2, wh[6])
    c.hline(4, 11, 3, wh[5])
    c.hline(4, 11, 4, cw[4])
    # Dual circular dark ultrasonic transducers under front of boom (y=5)
    c.hline(4, 11, 5, cw[2])
    c.set(5, 5, ku[2])
    c.set(6, 5, st[3])
    c.set(9, 5, ku[2])
    c.set(10, 5, st[3])

    # Sleek digital display console head below boom (x=3..12, y=7..12)
    c.rect(3, 7, 12, 12, ku[1])
    c.hline(4, 11, 7, cw[4])       # slim silver bezel top
    c.box_outline(3, 7, 12, 12, cw[0])
    c.rect(4, 8, 11, 11, ku[0])    # dark screen glass
    # Glowing cyan height digits (top row) & green weight digits (bottom row)
    c.hline(5, 8, 9, tl[5])
    c.set(10, 9, og[4])
    c.hline(6, 9, 10, gr[5])

    return c.save("mo2k-c04-weigh-height-mach")


def render_preview_4x(paths: list[Path]) -> Path:
    scale = 4
    pad = 12
    cols = 5
    rows = 2
    cell_w = 48 * scale + pad * 2
    cell_h = 48 * scale + pad * 2 + 16
    sheet = Image.new("RGBA", (cols * cell_w + pad, rows * cell_h + pad), (34, 32, 46, 255))

    # Draw checkerboard tile grid behind each sprite to inspect transparency & 16px grid alignment
    from PIL import ImageDraw

    draw = ImageDraw.Draw(sheet)
    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w + (cell_w - up.width) // 2
        oy = pad + row * cell_h + (cell_h - 16 - up.height) // 2

        # 16px*scale tile checkerboard background
        step = 8 * scale
        for ty in range(0, up.height, step):
            for tx in range(0, up.width, step):
                even = ((tx // step) + (ty // step)) % 2 == 0
                bg = (58, 56, 72, 255) if even else (48, 46, 62, 255)
                draw.rectangle(
                    [ox + tx, oy + ty, min(ox + up.width, ox + tx + step) - 1, min(oy + up.height, oy + ty + step) - 1],
                    fill=bg,
                )
        sheet.alpha_composite(up, (ox, oy))
        label = p.stem.replace("mo2k-c04-", "")
        draw.text((pad + col * cell_w + 6, oy + up.height + 4), f"{label} ({im.width}x{im.height})", fill=(220, 216, 228, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        draw_powder_counter_3x(),
        draw_changing_bench_wd(),
        draw_locker_bank_4col(),
        draw_towel_return_bin(),
        draw_hairdryer_wall_bay(),
        draw_body_dryer_plate(),
        draw_privacy_curtain_sp(),
        draw_shoe_locker_spa(),
        draw_drink_cooler_spa(),
        draw_weigh_height_mach(),
    ]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} pieces -> {PIECES_DIR}")
    print(f"Preview 4x -> {preview}")


if __name__ == "__main__":
    main()
