#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for c04_b01 (세면대·거울장·하부장 10종).

Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha 0 or 255 only (av=0), 0 pure-black #000000 pixels
- Form-Class A/B/C physical-depth 3/4 orthographic projection (vertical sides, no trapezoid, no iso side walls)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c04-vanity-sink-wood (32x32, Form-Class A)
# Warm oak floating bathroom vanity cabinet with crisp white ceramic vessel basin, brass faucet, soap pump
# ---------------------------------------------------------------------------
def gen_vanity_sink_wood() -> Path:
    c = Canvas(32, 32)
    wd = R["cedar"]
    dk = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    gd = R["yellow"]
    pv = R["pavement"]
    md = R["midori"]
    rt = R["rooftile"]

    # Floating wall/floor ambient shadow underneath cabinet
    c.rect(4, 28, 28, 29, pv[1])
    c.hline(5, 27, 28, pv[0])
    c.hline(6, 28, 30, pv[2])

    # Main floating cabinet box (x=2..29, y=8..27) - strict vertical sides!
    c.rect(2, 8, 29, 27, dk[1])

    # 7px horizontal 3/4 oak countertop plane (y=8..14)
    c.rect(3, 9, 28, 14, wd[5])
    c.hline(3, 28, 9, wd[4])
    c.hline(3, 27, 10, wd[6])
    # Subtle wood grain streaks on top plane
    for gx, gy in [(5, 11), (6, 11), (22, 12), (23, 12), (8, 13), (25, 10)]:
        c.px(gx, gy, wd[4])

    # 1px crisp front bevel (y=15) + 1px overhang eave shadow (y=16)
    c.hline(3, 28, 15, wd[6])
    c.px(28, 15, wd[4])
    c.hline(3, 28, 16, dk[2])

    # Front floating oak drawers (y=17..26, two wide horizontal drawers)
    # Upper drawer: y=17..21
    c.rect(3, 17, 28, 21, wd[4])
    c.hline(3, 27, 17, wd[5])
    c.vline(3, 17, 21, wd[5])
    c.vline(28, 17, 21, wd[2])
    c.hline(3, 28, 21, wd[2])
    # Wood grain texture on upper drawer
    for gx in (6, 7, 11, 21, 22, 25):
        c.px(gx, 19, wd[3])
    for gx in (8, 9, 19, 20):
        c.px(gx, 18, wd[5])

    # Drawer seam at y=22
    c.hline(3, 28, 22, dk[1])

    # Lower drawer: y=23..26
    c.rect(3, 23, 28, 26, wd[3])
    c.hline(3, 27, 23, wd[4])
    c.vline(3, 23, 26, wd[4])
    c.vline(28, 23, 26, wd[1])
    for gx in (5, 6, 13, 14, 23, 24):
        c.px(gx, 25, wd[2])

    # Brushed brass drawer bar pulls
    c.hline(12, 19, 19, gd[4])
    c.px(12, 19, gd[5])
    c.px(19, 19, gd[2])
    c.hline(12, 19, 20, dk[2])

    c.hline(12, 19, 24, gd[4])
    c.px(12, 24, gd[5])
    c.px(19, 24, gd[2])
    c.hline(12, 19, 25, dk[2])

    # Left prop: folded sage & cream hand towel on oak counter (x=4..8, y=9..13)
    c.rect(4, 10, 8, 13, md[2])
    c.rect(4, 10, 7, 11, md[5])
    c.hline(4, 7, 12, md[4])
    c.hline(4, 7, 13, R["cream"][5])
    c.px(8, 13, dk[3])

    # Crisp white ceramic vessel basin sitting on counter (x=9..22, y=5..13)
    # Contact shadow on counter
    c.hline(10, 21, 13, dk[3])
    c.px(22, 12, dk[3])
    # Vessel exterior shell
    c.rect(10, 6, 21, 12, cw[1])
    c.rect(9, 7, 22, 11, cw[1])
    # Front curved ceramic body (y=10..12)
    c.hline(10, 21, 12, wh[4])
    c.hline(10, 17, 12, wh[5])
    c.px(20, 12, cw[3])
    c.px(21, 12, cw[2])
    c.hline(10, 21, 11, wh[5])
    c.hline(10, 16, 11, wh[6])
    c.px(21, 11, cw[3])
    # Top 3/4 oval rim & recessed bowl (y=5..10)
    c.hline(11, 20, 5, cw[1])
    c.hline(11, 20, 6, wh[6])
    c.px(10, 7, wh[6])
    c.px(21, 7, wh[5])
    c.px(10, 8, wh[6])
    c.px(21, 8, cw[4])
    c.px(10, 9, wh[6])
    c.px(21, 9, cw[4])
    c.hline(11, 20, 10, wh[6])
    # Inner recessed ceramic bowl (x=11..20, y=7..9)
    c.hline(11, 20, 7, cw[2])
    c.hline(11, 20, 8, cw[4])
    c.hline(12, 19, 8, wh[4])
    c.hline(11, 20, 9, wh[5])
    # Brass pop-up drain
    c.px(15, 8, gd[3])
    c.px(16, 8, gd[2])

    # Tall swan-neck brass faucet behind vessel sink (x=15..18, y=1..6)
    c.vline(15, 2, 5, gd[4])
    c.vline(16, 1, 5, gd[2])
    c.px(15, 1, gd[5])
    c.px(14, 2, gd[5])
    c.px(14, 3, gd[3])  # spout tip pointing down into basin
    c.px(17, 4, gd[4])  # mixer lever
    c.px(18, 4, gd[3])

    # Right prop: amber apothecary liquid soap pump (x=24..27, y=5..12)
    c.rect(24, 8, 27, 12, rt[1])
    c.rect(24, 8, 26, 11, rt[4])
    c.px(24, 8, rt[5])
    c.px(24, 9, wh[5])  # minimalist white apothecary label
    c.px(25, 9, wh[4])
    c.px(24, 10, wh[5])
    c.px(25, 10, R["cream"][4])
    c.px(27, 12, dk[3])
    # Brass pump collar & spout
    c.px(25, 7, gd[3])
    c.px(25, 6, gd[4])
    c.px(24, 5, gd[5])
    c.px(25, 5, gd[4])

    return c.save("mo2k-c04-vanity-sink-wood")


# ---------------------------------------------------------------------------
# 2. mo2k-c04-vanity-sink-dbl (64x32, Form-Class A)
# Luxury veined-marble double bathroom vanity with two undermount sinks, folded white towels, and dark wood drawers
# ---------------------------------------------------------------------------
def gen_vanity_sink_dbl() -> Path:
    c = Canvas(64, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    dw = R["darkwood"]
    wd = R["wood"]
    gd = R["yellow"]
    gl = R["glass"]
    pv = R["pavement"]
    cr = R["cream"]
    st = R["straw"]
    tl = R["teal"]

    # Ground contact shadow
    c.hline(3, 61, 30, pv[1])
    c.hline(4, 60, 29, pv[0])

    # Rear Carrara marble low backsplash (x=2..61, y=3..4)
    c.rect(2, 3, 61, 4, cw[1])
    c.hline(3, 60, 3, wh[6])
    c.hline(3, 60, 4, cw[4])
    for vx in (11, 24, 37, 52):
        c.px(vx, 4, cw[2])

    # Thick 8px deep Carrara veined marble countertop (x=2..61, y=5..12) + front bullnose y=13
    c.rect(2, 5, 61, 13, cw[0])
    c.rect(3, 5, 60, 12, wh[5])
    c.hline(3, 59, 5, wh[6])
    c.hline(3, 60, 13, wh[6])
    c.px(60, 13, cw[4])

    # Delicate diagonal Carrara marble veins across top & bullnose
    veins = [
        (5, 6), (6, 7), (7, 7), (26, 5), (27, 6), (28, 7),
        (35, 10), (36, 11), (37, 12), (38, 13),
        (56, 7), (57, 8), (58, 9), (22, 12), (23, 13),
        (4, 10), (5, 11), (42, 5), (43, 6),
    ]
    for vx, vy in veins:
        c.px(vx, vy, cw[3])
        if vx + 1 <= 59 and vy <= 12:
            c.px(vx + 1, vy, wh[4])

    # Two symmetrical rectangular undermount porcelain sinks (left x=8..24, right x=39..55, y=6..11)
    for sx0, sx1 in [(8, 24), (39, 55)]:
        c.box_outline(sx0, 6, sx1, 11, cw[2])
        c.hline(sx0, sx1, 6, cw[1])  # undermount stone shadow lip
        c.hline(sx0 + 1, sx1 - 1, 7, cw[2])
        c.hline(sx0 + 1, sx1 - 1, 8, cw[4])
        c.hline(sx0 + 1, sx1 - 1, 9, wh[5])
        c.hline(sx0 + 1, sx1 - 1, 10, wh[6])
        c.hline(sx0 + 1, sx1 - 1, 11, cw[4])
        # Subtle water sheen & brass drain
        mid = (sx0 + sx1) // 2
        c.px(mid, 9, gd[2])
        c.px(mid + 1, 9, gd[1])
        c.px(sx0 + 3, 9, gl[6])
        c.px(sx0 + 4, 10, gl[6])

        # Brushed brass 3-hole hotel swan-neck faucet set behind each sink
        c.vline(mid, 1, 5, gd[4])
        c.vline(mid + 1, 1, 5, gd[2])
        c.px(mid, 1, gd[5])
        c.px(mid - 1, 2, gd[4])
        c.px(mid - 1, 3, gd[3])
        # Hot & cold cross handles
        c.rect(mid - 4, 4, mid - 3, 5, gd[3])
        c.px(mid - 4, 4, gd[5])
        c.rect(mid + 4, 4, mid + 5, 5, gd[3])
        c.px(mid + 4, 4, gd[5])

    # Center luxury marble counter amenity tray (x=27..36, y=3..11)
    c.hline(27, 36, 11, dw[1])
    c.hline(27, 36, 10, wd[4])
    c.px(27, 10, dw[2])
    c.px(36, 10, dw[1])
    # Reed diffuser bottle + sticks (x=28..30)
    c.rect(28, 6, 30, 9, wh[5])
    c.px(28, 6, wh[6])
    c.px(30, 8, cw[3])
    c.px(29, 5, gd[4])
    c.px(28, 3, wd[4])
    c.px(29, 4, wd[3])
    c.px(30, 3, wd[2])
    # Jade/teal lotion pump (x=32..33)
    c.rect(32, 6, 33, 9, tl[4])
    c.px(32, 6, tl[5])
    c.px(32, 5, gd[4])
    # Rolled mini face cloth (x=34..35)
    c.rect(34, 8, 35, 9, wh[6])
    c.px(35, 9, cw[3])

    # Dark walnut lower vanity carcass (x=3..60, y=14..29) - strict vertical sides!
    c.rect(3, 14, 60, 28, dw[0])
    # 1px under-counter eave shadow at y=14
    c.hline(4, 59, 14, dw[1])

    # Upper row of 3 dark walnut drawers (y=15..20)
    bays = [(4, 23), (25, 38), (40, 59)]
    for bx0, bx1 in bays:
        c.rect(bx0, 15, bx1, 20, dw[3])
        c.hline(bx0, bx1 - 1, 15, dw[4])
        c.vline(bx0, 15, 20, dw[4])
        c.hline(bx0, bx1, 20, dw[1])
        c.vline(bx1, 15, 20, dw[1])
        # Subtle warm walnut grain
        c.hline(bx0 + 2, bx1 - 3, 17, wd[3])
        c.hline(bx0 + 4, bx1 - 2, 19, dw[2])
        # Brass pull handle
        hm = (bx0 + bx1) // 2
        c.hline(hm - 2, hm + 2, 17, gd[4])
        c.px(hm - 2, 17, gd[5])
        c.px(hm + 2, 17, gd[2])
        c.hline(hm - 2, hm + 2, 18, dw[1])

    # Divider rail at y=21
    c.hline(4, 59, 21, dw[2])

    # Open lower walnut towel shelf (y=22..27) + bottom rail y=28
    c.rect(5, 22, 58, 26, dw[1])  # recessed dark shelf cavity
    c.hline(4, 59, 27, wd[4])     # visible walnut shelf lip
    c.hline(4, 59, 28, dw[2])
    # Center vertical support stile
    c.rect(24, 22, 24, 27, dw[3])
    c.rect(39, 22, 39, 27, dw[3])

    # Left & Right plush folded white & cream hotel bath towel stacks!
    for tx0, tx1 in [(7, 21), (42, 56)]:
        # Bottom folded bath sheet (cream-white)
        c.rect(tx0, 25, tx1, 26, cr[5])
        c.hline(tx0, tx1 - 1, 25, cr[6])
        c.hline(tx0 + 1, tx1 - 1, 26, cr[3])
        # Top folded bath sheet (crisp hotel white)
        c.rect(tx0 + 1, 22, tx1 - 1, 24, wh[5])
        c.hline(tx0 + 1, tx1 - 2, 22, wh[6])
        c.hline(tx0 + 2, tx1 - 2, 23, cw[3])  # towel fold crease!
        c.hline(tx0 + 1, tx1 - 2, 24, wh[6])
        c.px(tx1 - 1, 23, cw[2])
        c.px(tx1 - 1, 24, cw[3])

    # Center woven spa basket in middle cubby (x=27..36, y=23..26)
    c.rect(27, 23, 36, 26, st[3])
    for y in range(23, 27):
        for x in range(27, 37):
            if (x + y) % 2 == 0:
                c.px(x, y, st[4])
    c.hline(28, 35, 22, wh[5])  # small rolled hand cloths peeking out
    c.hline(30, 33, 24, wd[1])  # basket handle slot

    # Short walnut block feet (y=29..30)
    for fx0, fx1 in [(4, 7), (30, 33), (56, 59)]:
        c.rect(fx0, 29, fx1, 30, dw[2])
        c.vline(fx0, 29, 30, dw[4])

    return c.save("mo2k-c04-vanity-sink-dbl")


# ---------------------------------------------------------------------------
# 3. mo2k-c04-pedestal-sink (16x32, Form-Class A)
# Classic glossy white porcelain pedestal bathroom sink with chrome faucet and bar soap
# ---------------------------------------------------------------------------
def gen_pedestal_sink() -> Path:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    pk = R["pink"]
    pv = R["pavement"]

    # Ground contact shadow
    c.hline(4, 13, 30, pv[1])
    c.px(13, 29, pv[1])

    # Elliptical stepped porcelain pedestal foot (y=27..29)
    c.rect(4, 27, 11, 29, cw[0])
    c.rect(3, 28, 12, 29, cw[0])
    c.hline(5, 10, 27, wh[5])
    c.px(5, 27, wh[6])
    c.hline(4, 11, 28, wh[5])
    c.hline(4, 7, 28, wh[6])
    c.px(11, 28, cw[3])
    c.hline(4, 11, 29, cw[3])
    c.hline(4, 7, 29, wh[4])

    # Fluted vertical porcelain pedestal column (x=5..10, y=16..26) - strict vertical sides!
    c.rect(5, 16, 10, 26, cw[0])
    c.vline(6, 16, 26, wh[6])   # left highlight flute
    c.vline(7, 16, 26, wh[5])
    c.vline(8, 16, 26, cw[4])   # center flute
    c.vline(9, 16, 26, cw[2])   # right shadow flute
    # Under-basin neck shadow at y=16..17
    c.hline(6, 9, 16, cw[1])
    c.hline(6, 9, 17, cw[2])
    c.px(6, 17, cw[4])

    # Sculpted porcelain basin apron & 7px 3/4 horizontal top deck (x=1..14, y=5..15)
    c.rect(2, 5, 13, 13, cw[0])
    c.rect(1, 6, 14, 11, cw[0])
    c.rect(3, 13, 12, 14, cw[0])
    c.rect(4, 14, 11, 15, cw[0])

    # Apron shading (y=12..15)
    c.hline(2, 13, 12, wh[6])  # crisp front ceramic rim
    c.px(13, 12, cw[4])
    c.hline(3, 12, 13, wh[5])
    c.hline(3, 7, 13, wh[6])
    c.px(11, 13, cw[3])
    c.px(12, 13, cw[2])
    c.hline(4, 11, 14, wh[4])
    c.px(10, 14, cw[3])
    c.px(11, 14, cw[2])
    c.hline(5, 10, 15, cw[3])

    # 7px horizontal porcelain top deck (y=5..11)
    c.rect(3, 5, 12, 11, wh[5])
    c.rect(2, 6, 13, 10, wh[5])
    c.hline(3, 11, 5, wh[6])
    c.vline(2, 6, 10, wh[6])
    c.hline(3, 11, 11, wh[6])
    c.vline(13, 6, 10, cw[4])

    # Recessed oval inner sink bowl (x=3..12, y=7..10)
    c.hline(4, 11, 7, cw[2])
    c.px(3, 8, cw[2])
    c.hline(4, 11, 8, cw[4])
    c.px(12, 8, cw[3])
    c.px(3, 9, cw[3])
    c.hline(4, 11, 9, wh[4])
    c.px(12, 9, cw[3])
    c.hline(4, 11, 10, wh[5])
    # Chrome drain dot
    c.px(7, 8, st[2])
    c.px(8, 8, st[1])

    # Classic chrome faucet & hot/cold taps (y=2..6)
    c.vline(7, 2, 5, st[5])
    c.vline(8, 2, 5, st[2])
    c.px(7, 2, st[6])
    c.px(7, 4, st[6])
    # Left hot tap & right cold tap
    c.px(5, 4, R["red"][3])
    c.px(5, 5, st[3])
    c.px(10, 4, R["blue"][3])
    c.px(10, 5, st[3])

    # Pastel pink bar soap on right rim (x=11..12, y=6)
    c.px(11, 6, pk[5])
    c.px(12, 6, pk[3])

    return c.save("mo2k-c04-pedestal-sink")


# ---------------------------------------------------------------------------
# 4. mo2k-c04-mirror-cab-led (32x32, Form-Class B)
# Modern matte-white bathroom medicine mirror cabinet with warm backlit halo glow along edges
# ---------------------------------------------------------------------------
def gen_mirror_cab_led() -> Path:
    c = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    yl = R["yellow"]
    cr = R["cream"]
    og = R["orange"]

    # Warm backlit LED halo ring around wall cabinet (x=2..29, y=2..29, binary alpha 255)
    c.rect(3, 2, 28, 29, og[4])
    c.rect(2, 3, 29, 28, og[4])
    c.rect(4, 2, 27, 29, yl[4])
    c.rect(2, 4, 29, 27, yl[4])
    c.rect(3, 3, 28, 28, yl[5])
    c.rect(4, 3, 27, 28, cr[6])
    c.rect(3, 4, 28, 27, cr[6])

    # Slim Form-Class B matte-white medicine cabinet (x=4..27, y=4..27) - strict vertical sides!
    c.rect(4, 4, 27, 27, cw[0])

    # Physically SLIM 2px 3/4 top depth rim (y=4..5) + 1px front top bezel (y=6)
    c.hline(5, 26, 4, cw[1])
    c.hline(5, 26, 5, wh[5])
    c.hline(5, 22, 5, wh[6])
    c.hline(5, 26, 6, wh[6])
    c.px(26, 6, cw[4])

    # Left & Right mirrored cabinet doors (x=5..15 and x=16..26, y=7..26)
    for dx0, dx1 in [(5, 15), (16, 26)]:
        for y in range(7, 27):
            for x in range(dx0, dx1 + 1):
                # Smooth cool silver-cyan mirror gradient
                t = (x - 5) + (y - 7)
                if t < 11:
                    col = gl[5]
                elif t < 20:
                    col = gl[4]
                elif t < 29:
                    col = cw[4]
                else:
                    col = gl[3]
                c.px(x, y, col)

    # Crisp diagonal mirror reflection sheen streaks
    for k in range(16):
        # Broad sheen
        for off in range(3):
            x = 6 + k + off
            y = 22 - k
            if 5 <= x <= 26 and 7 <= y <= 26:
                c.px(x, y, wh[6] if off == 1 else gl[6])
        # Secondary thin sheen
        x2 = 12 + k
        y2 = 25 - k
        if 5 <= x2 <= 26 and 7 <= y2 <= 26:
            c.px(x2, y2, gl[6])

    # Inset frosted warm-white LED light strip inside mirror glass (x=6, x=25, y=8, y=25)
    c.hline(6, 14, 8, wh[6])
    c.hline(17, 25, 8, wh[6])
    c.hline(6, 14, 25, cr[6])
    c.hline(17, 25, 25, cr[6])
    c.vline(6, 8, 25, wh[6])
    c.vline(25, 8, 25, cr[6])

    # Crisp 1px center vertical door gap (x=15..16 seam)
    c.vline(15, 7, 26, gl[2])
    c.vline(16, 7, 26, gl[6])

    # Illuminated circular LED touch-sensor button on right mirror door (x=20..21, y=22..23)
    c.rect(20, 22, 21, 23, wh[6])
    c.px(21, 23, gl[6])

    # Slim 1px matte-white bottom cabinet lip (y=27)
    c.hline(5, 26, 27, cw[2])

    return c.save("mo2k-c04-mirror-cab-led")


# ---------------------------------------------------------------------------
# 5. mo2k-c04-mirror-round-bath (16x32, Form-Class B)
# Slim brass-rimmed circular bathroom mirror above a tiny glass shelf with toothbrush cup and cleanser
# ---------------------------------------------------------------------------
def gen_mirror_round_bath() -> Path:
    c = Canvas(16, 32)
    yl = R["yellow"]
    ch = R["cha"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    pk = R["pink"]
    tl = R["teal"]

    # Hand-tuned 12x12 pixel-perfect circular brass-rimmed wall mirror (x=2..13, y=3..14)
    # Row spans for outer 12x12 circle: [4, 8, 10, 10, 12, 12, 12, 12, 10, 10, 8, 4]
    spans = [
        (6, 9),   # y=3
        (4, 11),  # y=4
        (3, 12),  # y=5
        (3, 12),  # y=6
        (2, 13),  # y=7
        (2, 13),  # y=8
        (2, 13),  # y=9
        (2, 13),  # y=10
        (3, 12),  # y=11
        (3, 12),  # y=12
        (4, 11),  # y=13
        (6, 9),   # y=14
    ]
    # 1px bottom-right wall drop-shadow (offset +1,+1)
    for dy, (sx0, sx1) in enumerate(spans):
        c.hline(sx0 + 1, sx1 + 1, 4 + dy, cw[1])

    # Outer bronze contour
    for dy, (sx0, sx1) in enumerate(spans):
        y = 3 + dy
        for x in range(sx0, sx1 + 1):
            c.px(x, y, ch[2] if (x + y) < 16 else ch[1])

    # Slim 1px gleaming brushed-brass bezel ring (10x10 inside: y=4..13)
    inner_brass = [
        (6, 9),   # y=4
        (4, 11),  # y=5
        (4, 11),  # y=6
        (3, 12),  # y=7
        (3, 12),  # y=8
        (3, 12),  # y=9
        (3, 12),  # y=10
        (4, 11),  # y=11
        (4, 11),  # y=12
        (6, 9),   # y=13
    ]
    for dy, (bx0, bx1) in enumerate(inner_brass):
        y = 4 + dy
        for x in range(bx0, bx1 + 1):
            s = (x - 7.5) + (y - 8.5)
            col = yl[5] if s < -2.5 else (yl[4] if s < 2.0 else yl[2])
            c.px(x, y, col)

    # Smooth 8x8 circular mirror glass interior (y=5..12)
    glass_spans = [
        (6, 9),   # y=5
        (5, 10),  # y=6
        (4, 11),  # y=7
        (4, 11),  # y=8
        (4, 11),  # y=9
        (4, 11),  # y=10
        (5, 10),  # y=11
        (6, 9),   # y=12
    ]
    glass_pts: set[tuple[int, int]] = set()
    for dy, (gx0, gx1) in enumerate(glass_spans):
        y = 5 + dy
        for x in range(gx0, gx1 + 1):
            glass_pts.add((x, y))
            s = (x - 7.5) + (y - 8.5)
            col = gl[5] if s < -1.5 else (gl[4] if s < 2.0 else gl[3])
            c.px(x, y, col)

    # Crisp diagonal specular sheen streaks across round mirror glass
    for k in range(-4, 5):
        p1 = (7 + k, 8 - k)
        if p1 in glass_pts:
            c.px(p1[0], p1[1], wh[6])
        p2 = (8 + k, 10 - k)
        if p2 in glass_pts:
            c.px(p2[0], p2[1], gl[6])

    # Tiny tempered glass wall shelf below mirror (x=1..14, y=24..26)
    c.hline(2, 13, 26, cw[1])  # subtle wall shadow under shelf
    c.hline(1, 14, 24, gl[6])  # 1px top glass plane
    c.px(1, 24, gl[4])
    c.px(14, 24, gl[4])
    c.hline(1, 14, 25, gl[3])  # 1px front glass thickness
    c.hline(3, 12, 25, gl[4])
    # Tiny brass shelf brackets (x=3, x=12)
    c.px(3, 26, yl[3])
    c.px(3, 27, ch[2])
    c.px(12, 26, yl[3])
    c.px(12, 27, ch[2])

    # Left on shelf: ceramic toothbrush tumbler cup (x=3..6, y=20..24) + 2 toothbrushes (y=18..20)
    c.px(3, 18, wh[6])  # left bristle head
    c.px(3, 19, pk[4])  # coral toothbrush neck
    c.px(4, 20, pk[3])
    c.px(6, 18, wh[6])  # right bristle head
    c.px(6, 19, tl[4])  # mint toothbrush neck
    c.px(5, 20, tl[3])
    # Ceramic tumbler body
    c.rect(3, 21, 6, 24, cw[1])
    c.vline(4, 21, 23, wh[6])
    c.vline(5, 21, 23, wh[4])
    c.px(3, 21, wh[5])
    c.px(3, 22, wh[5])

    # Right on shelf: pastel mint facial cleanser pump bottle (x=9..12, y=18..24)
    c.rect(9, 20, 12, 24, tl[1])
    c.vline(10, 20, 23, tl[5])
    c.vline(11, 20, 23, tl[3])
    c.px(10, 22, wh[6])  # clean white label band
    c.px(11, 22, wh[4])
    # White pump head
    c.px(10, 19, wh[5])
    c.px(11, 19, cw[3])
    c.px(9, 18, wh[6])
    c.px(10, 18, wh[6])

    return c.save("mo2k-c04-mirror-round-bath")


# ---------------------------------------------------------------------------
# 6. mo2k-c04-linen-tower-tall (16x48, Form-Class A)
# Tall narrow white bathroom linen cabinet with open shelves holding rolled sage and cream bath towels
# ---------------------------------------------------------------------------
def gen_linen_tower_tall() -> Path:
    c = Canvas(16, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    md = R["midori"]
    cr = R["cream"]
    gd = R["yellow"]
    pv = R["pavement"]
    wd = R["cedar"]

    # Ground contact shadow
    c.hline(3, 14, 46, pv[1])
    c.px(14, 45, pv[1])

    # Main tall narrow white cabinet carcass (x=2..13, y=3..45) - strict vertical sides!
    c.rect(2, 3, 13, 43, cw[0])

    # 5px horizontal 3/4 top roof plane (y=3..7) + 1px front cornice (y=8) + 1px eave shadow (y=9)
    c.rect(3, 4, 12, 7, wh[5])
    c.hline(3, 11, 4, wh[6])
    c.hline(3, 12, 8, wh[6])
    c.px(12, 8, cw[4])
    c.hline(3, 12, 9, cw[1])

    # Vertical side stiles (x=3 and x=12, y=10..29)
    c.vline(3, 10, 29, wh[5])
    c.vline(12, 10, 29, cw[3])

    # Open Shelf 1 cavity (x=4..11, y=10..17) holding rolled sage & cream bath towels
    c.rect(4, 10, 11, 17, pv[1])
    c.hline(4, 11, 10, pv[0])
    # Bottom-left rolled sage towel (x=4..7, y=14..17)
    c.rect(4, 14, 7, 17, md[4])
    c.hline(4, 6, 14, md[6])
    c.px(4, 15, md[5])
    c.px(6, 16, md[2])  # spiral roll core!
    c.px(5, 16, md[5])
    c.vline(7, 15, 17, md[2])
    # Bottom-right rolled cream towel (x=8..11, y=14..17)
    c.rect(8, 14, 11, 17, cr[5])
    c.hline(8, 10, 14, cr[6])
    c.px(10, 16, cr[2])  # spiral roll core!
    c.px(9, 16, cr[6])
    c.vline(11, 15, 17, cr[3])
    # Top pyramid rolled cream-white spa towel (x=6..9, y=11..13)
    c.rect(6, 11, 9, 13, wh[5])
    c.hline(6, 8, 11, wh[6])
    c.px(8, 12, cw[2])  # spiral core
    c.px(9, 12, cw[3])

    # Shelf 1 divider (y=18..19)
    c.hline(3, 12, 18, wd[5])  # warm oak accent shelf lip
    c.hline(3, 12, 19, cw[1])

    # Open Shelf 2 cavity (x=4..11, y=20..27) holding folded sage & cream towels
    c.rect(4, 20, 11, 27, pv[1])
    c.hline(4, 11, 20, pv[0])
    # Left stack: folded cream & white towels (x=4..7, y=22..27)
    c.rect(4, 25, 7, 27, cr[5])
    c.hline(4, 6, 25, cr[6])
    c.hline(4, 7, 26, cr[3])
    c.rect(4, 22, 7, 24, wh[5])
    c.hline(4, 6, 22, wh[6])
    c.hline(4, 7, 23, cw[3])
    # Right stack: folded sage towels (x=8..11, y=22..27)
    c.rect(8, 25, 11, 27, md[4])
    c.hline(8, 10, 25, md[5])
    c.hline(8, 11, 26, md[2])
    c.rect(8, 22, 11, 24, md[5])
    c.hline(8, 10, 22, md[6])
    c.hline(8, 11, 23, md[3])

    # Waist counter divider (y=28..29)
    c.hline(3, 12, 28, wh[6])
    c.hline(3, 12, 29, cw[2])

    # Lower closed Shaker cabinet door (x=3..12, y=30..42)
    c.rect(3, 30, 12, 42, wh[5])
    c.vline(3, 30, 42, wh[6])
    c.vline(12, 30, 42, cw[3])
    # Recessed shaker panel (x=5..10, y=32..40)
    c.hline(5, 10, 32, cw[3])
    c.vline(5, 32, 40, cw[3])
    c.hline(5, 10, 40, wh[6])
    c.vline(10, 33, 40, wh[6])
    c.rect(6, 33, 9, 39, wh[4])
    # Brushed brass vertical door knob (x=10, y=35..36)
    c.px(10, 35, gd[5])
    c.px(10, 36, gd[3])
    c.px(10, 37, cw[2])

    # Cabinet legs & recessed toe-kick (y=43..45)
    c.rect(2, 43, 4, 45, cw[0])
    c.vline(3, 43, 45, wh[5])
    c.rect(11, 43, 13, 45, cw[0])
    c.vline(12, 43, 45, cw[3])
    c.rect(5, 44, 10, 45, pv[0])

    return c.save("mo2k-c04-linen-tower-tall")


# ---------------------------------------------------------------------------
# 7. mo2k-c04-sink-corner-mini (16x32, Form-Class A)
# Compact ceramic corner hand-wash basin with chrome tap and hand towel ring
# ---------------------------------------------------------------------------
def gen_sink_corner_mini() -> Path:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    tl = R["teal"]
    pv = R["pavement"]

    # Floor projection shadow under wall-hung mini sink
    c.hline(4, 12, 29, pv[1])
    c.hline(5, 11, 30, pv[2])

    # Chrome towel ring & draped striped hand towel under left side (x=3..7, y=16..27)
    c.hline(4, 6, 16, st[4])
    c.px(3, 17, st[6])
    c.px(7, 17, st[2])
    c.px(3, 18, st[5])
    c.px(7, 18, st[2])
    # Draped sky-blue & white striped hand towel (x=3..7, y=18..27)
    c.rect(3, 18, 7, 27, gl[2])
    c.vline(4, 18, 26, gl[6])
    c.vline(5, 18, 26, gl[5])
    c.vline(6, 18, 26, gl[3])
    # Crisp white decorative towel stripe near hem (y=25)
    c.hline(4, 6, 25, wh[6])
    c.px(6, 25, cw[4])

    # Exposed gleaming chrome P-trap siphon pipe under right side (x=8..12, y=17..23)
    c.vline(9, 17, 22, st[5])
    c.vline(10, 17, 22, st[2])
    c.px(9, 23, st[3])
    c.px(10, 23, st[1])
    c.hline(10, 12, 20, st[5])
    c.hline(10, 12, 21, st[2])
    c.vline(12, 19, 22, st[3])  # wall escutcheon flange

    # Compact wall-hung ceramic hand-wash basin (x=2..13, y=6..16) - strict vertical sides!
    c.rect(2, 6, 13, 15, cw[0])
    c.rect(3, 15, 12, 16, cw[0])

    # 6px horizontal 3/4 ceramic top deck (y=6..11)
    c.rect(3, 6, 12, 11, wh[5])
    c.hline(3, 12, 6, wh[6])
    c.vline(3, 6, 11, wh[6])
    # Recessed compact inner bowl (x=4..11, y=8..10)
    c.hline(4, 11, 8, cw[2])
    c.hline(4, 11, 9, cw[4])
    c.hline(5, 10, 9, wh[4])
    c.hline(4, 11, 10, wh[5])
    c.px(8, 9, st[2])  # drain

    # Crisp front porcelain rim (y=12) + compact curved ceramic apron (y=13..15)
    c.hline(3, 12, 12, wh[6])
    c.px(12, 12, cw[4])
    c.hline(3, 12, 13, wh[5])
    c.hline(3, 7, 13, wh[6])
    c.px(12, 13, cw[3])
    c.hline(3, 12, 14, wh[4])
    c.px(11, 14, cw[3])
    c.px(12, 14, cw[2])
    c.hline(4, 11, 15, cw[3])

    # Corner-mounted compact chrome tap on top-right rear deck (x=10..11, y=3..7)
    c.vline(10, 3, 6, st[5])
    c.vline(11, 3, 6, st[2])
    c.px(10, 3, st[6])
    c.px(9, 4, st[5])  # spout angled toward center of bowl
    c.px(12, 4, st[4])  # small lever

    # Tiny mint soap bar/pump on top-left corner deck (x=4..5, y=5..7)
    c.rect(4, 5, 5, 7, tl[4])
    c.px(4, 5, tl[5])
    c.px(4, 4, wh[6])

    return c.save("mo2k-c04-sink-corner-mini")


# ---------------------------------------------------------------------------
# 8. mo2k-c04-counter-terrazzo (32x32, Form-Class A)
# Trendy speckled terrazzo bathroom sink vanity with matte-black faucet and pastel ceramic tray
# ---------------------------------------------------------------------------
def gen_counter_terrazzo() -> Path:
    c = Canvas(32, 32)
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    md = R["midori"]
    pk = R["pink"]
    tl = R["teal"]
    rt = R["rooftile"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Ground contact shadow
    c.rect(4, 29, 28, 30, pv[1])
    c.hline(5, 27, 29, pv[0])

    # Slim matte-black metal frame legs (x=3..5 and x=26..28, y=27..30)
    c.rect(3, 27, 5, 30, kr[0])
    c.vline(4, 27, 29, kr[2])
    c.rect(26, 27, 28, 30, kr[0])
    c.vline(27, 27, 29, kr[2])

    # Lower vertical-fluted sage-green vanity cabinet (x=2..29, y=16..27) - strict vertical sides!
    c.rect(2, 16, 29, 27, md[0])
    # 1px under-slab eave shadow at y=16
    c.hline(3, 28, 16, md[1])
    # Fluted sage doors (left x=3..15, center seam x=15..16, right x=16..28)
    for x in range(3, 29):
        if x == 15:
            c.vline(x, 17, 26, md[0])
            continue
        tone = md[5] if (x % 2 == 1) else md[3]
        if x >= 24 and (x % 2 == 0):
            tone = md[2]
        c.vline(x, 17, 26, tone)
        c.px(x, 17, md[6] if (x % 2 == 1) else md[4])
    # Bottom cabinet rail
    c.hline(3, 28, 26, md[2])
    # Matte-black round knobs (x=13, x=17, y=20..21)
    c.rect(13, 20, 13, 21, kr[1])
    c.px(13, 20, kr[3])
    c.rect(17, 20, 17, 21, kr[1])
    c.px(17, 20, kr[3])

    # Chunky speckled terrazzo slab countertop: 8px 3/4 top (y=6..13) + 2px thick slab edge (y=14..15)
    c.rect(2, 6, 29, 15, R["kinari"][0])
    c.rect(3, 6, 28, 13, cr[6])
    c.hline(3, 28, 6, wh[6])
    c.hline(3, 28, 14, cr[5])
    c.hline(3, 28, 15, cr[3])

    # Colorful mineral terrazzo speckles across top & slab front edge!
    specks = [
        (4, 7, pk[3]), (7, 13, tl[4]), (19, 7, rt[4]), (22, 6, pk[4]),
        (26, 7, tl[3]), (28, 11, rt[3]), (18, 12, yl[3]), (4, 11, tl[3]),
        (6, 14, pk[3]), (10, 15, tl[3]), (15, 14, rt[4]), (20, 15, pk[4]),
        (24, 14, tl[4]), (27, 15, yl[3]), (18, 9, kr[3]), (25, 13, pk[3]),
    ]
    for sx, sy, col in specks:
        c.px(sx, sy, col)

    # Left-offset undermount oval white porcelain sink (x=5..17, y=7..12)
    c.rect(6, 7, 16, 12, cw[2])
    c.rect(5, 8, 17, 11, cw[2])
    c.hline(6, 16, 7, R["kinari"][1])
    c.hline(6, 16, 8, cw[3])
    c.hline(6, 16, 9, wh[5])
    c.hline(6, 16, 10, wh[6])
    c.hline(6, 16, 11, wh[5])
    # Matte-black drain dot
    c.px(11, 9, kr[1])

    # Minimalist matte-black L-spout faucet (x=9..12, y=2..7)
    c.vline(11, 2, 6, kr[1])
    c.vline(10, 2, 6, kr[4])
    c.px(10, 2, kr[5])
    c.px(11, 2, kr[3])
    c.px(9, 2, kr[4])   # crisp horizontal L-spout arm
    c.px(9, 3, kr[2])
    c.px(9, 4, kr[0])   # spout tip
    c.px(12, 5, kr[3])  # side pin lever

    # Pastel blush-pink ceramic oval tray on right counter (x=19..27, y=8..12)
    c.rect(20, 8, 26, 12, pk[2])
    c.rect(19, 9, 27, 11, pk[2])
    c.rect(20, 9, 26, 11, pk[5])
    c.hline(20, 25, 9, pk[4])

    # Skincare bottle & amber candle sitting on pastel tray
    # Mint pump bottle (x=20..22, y=5..10)
    c.rect(20, 7, 22, 10, tl[2])
    c.vline(21, 7, 9, tl[5])
    c.px(20, 8, tl[4])
    c.px(21, 6, kr[2])
    c.px(20, 5, kr[3])
    c.px(21, 5, kr[2])
    # Cream/amber jar (x=24..26, y=7..10)
    c.rect(24, 8, 26, 10, yl[2])
    c.px(24, 8, yl[5])
    c.px(25, 8, yl[4])
    c.hline(24, 26, 7, wh[6])

    return c.save("mo2k-c04-counter-terrazzo")


# ---------------------------------------------------------------------------
# 9. mo2k-c04-over-toilet-rack (32x48, Form-Class C)
# Open white-metal over-the-toilet bathroom space-saver shelf stocked with toilet paper rolls and baskets
# ---------------------------------------------------------------------------
def gen_over_toilet_rack() -> Path:
    c = Canvas(32, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["straw"]
    wd = R["cedar"]
    fl = R["foliage"]
    gl = R["glass"]
    pk = R["pink"]
    tl = R["teal"]
    pv = R["pavement"]

    # Floor contact shadows under the 4 tubular legs (front/rear 3/4 depth offset!)
    c.rect(2, 46, 5, 47, pv[1])
    c.rect(27, 46, 30, 47, pv[1])
    c.rect(5, 43, 7, 44, pv[2])
    c.rect(25, 43, 27, 44, pv[2])

    # Rear vertical tubular legs (x=5..6 left, x=25..26 right, y=3..43) - darker & 3px higher!
    c.vline(5, 3, 43, cw[1])
    c.vline(6, 3, 43, cw[3])
    c.vline(25, 3, 43, cw[3])
    c.vline(26, 3, 43, cw[1])

    # Top decorative slim header cross-bar (y=2..3) & thin rear wire X-brace (y=11..26)
    c.hline(6, 25, 2, cw[1])
    c.hline(6, 25, 3, cw[4])
    # Subtle rear stabilizer cross-wire behind shelves (keeps wall space open!)
    for i in range(14):
        c.px(8 + i, 12 + i, cw[2])
        c.px(23 - i, 12 + i, cw[2])
    # Toilet-clearance arch horizontal tie bar at y=29 (x=6..25 below y=29 is 100% OPEN!)
    c.hline(6, 25, 29, cw[2])

    # Side stabilizer depth rungs connecting front (x=2..3 / 28..29) and rear (x=5..6 / 25..26) legs
    for ry in (9, 18, 27, 37):
        c.hline(3, 5, ry, cw[3])
        c.hline(3, 5, ry + 1, cw[1])
        c.hline(26, 28, ry, cw[3])
        c.hline(26, 28, ry + 1, cw[1])

    # 3 slim open white-metal shelves (y=8..10, y=17..19, y=26..28)
    for sy in (8, 17, 26):
        c.rect(4, sy, 27, sy + 2, cw[1])
        c.hline(4, 27, sy, cw[4])      # rear wire shelf plane
        c.hline(3, 28, sy + 1, wh[5])  # mid 3/4 shelf plane
        c.hline(3, 28, sy + 2, wh[6])  # crisp 1px front tubular rail

    # --- Shelf 1 Props (top shelf y=8..10): 3 white TP rolls + trailing bathroom pothos plant ---
    for rx in (6, 11, 16):
        # Cylindrical white toilet paper roll (4px wide x 5px tall)
        c.rect(rx, 4, rx + 3, 9, cw[1])
        c.hline(rx + 1, rx + 2, 4, wh[6])
        c.vline(rx, 5, 8, wh[6])
        c.vline(rx + 1, 5, 8, wh[5])
        c.vline(rx + 2, 5, 8, cw[4])
        c.vline(rx + 3, 5, 8, cw[2])
        c.px(rx + 1, 5, cw[2])  # hollow cardboard core dot on top ellipse!
        c.px(rx + 2, 5, cw[1])

    # Potted trailing green fern/pothos on top-right (x=21..26, y=3..11)
    c.rect(21, 6, 24, 9, cw[1])
    c.rect(22, 6, 23, 8, wh[5])
    # Leafy clusters (no smooth circle - crisp 2-3px foliage clusters!)
    leaves = [
        (21, 4, fl[5]), (22, 3, fl[6]), (23, 4, fl[4]), (24, 4, fl[5]),
        (20, 5, fl[4]), (22, 5, fl[3]), (23, 5, fl[5]), (25, 5, fl[6]),
        (25, 6, fl[4]), (26, 7, fl[5]), (25, 8, fl[3]), (26, 9, fl[4]),
        (25, 10, fl[5]),
    ]
    for lx, ly, col in leaves:
        c.px(lx, ly, col)

    # --- Shelf 2 Props (middle shelf y=17..19): 2 woven rattan storage baskets ---
    for bx0, bx1 in [(6, 14), (17, 25)]:
        # Fluffy white towel tops peeking out of baskets
        c.hline(bx0 + 1, bx1 - 1, 12, wh[6])
        c.px(bx0 + 4, 12, cw[3])
        # Rattan basket body (y=13..18)
        c.rect(bx0, 13, bx1, 18, R["wood"][1])
        for y in range(13, 18):
            for x in range(bx0 + 1, bx1):
                col = wd[5] if (x + y) % 2 == 0 else st[3]
                if x >= bx1 - 2:
                    col = wd[3] if (x + y) % 2 == 0 else st[2]
                c.px(x, y, col)
        c.hline(bx0 + 1, bx1 - 1, 13, st[5])
        # Dark oval handle cutout
        hm = (bx0 + bx1) // 2
        c.hline(hm - 1, hm + 1, 15, R["wood"][0])

    # --- Shelf 3 Props (lower shelf y=26..28): 2 TP rolls + folded guest towels + spa bottles ---
    for rx in (6, 10):
        c.rect(rx, 22, rx + 3, 27, cw[1])
        c.hline(rx + 1, rx + 2, 22, wh[6])
        c.vline(rx, 23, 26, wh[6])
        c.vline(rx + 1, 23, 26, wh[5])
        c.vline(rx + 2, 23, 26, cw[4])
        c.px(rx + 1, 23, cw[2])

    # Folded sky-blue guest towels (x=15..19, y=23..27)
    c.rect(15, 25, 19, 27, gl[4])
    c.hline(15, 18, 25, gl[6])
    c.rect(15, 23, 19, 24, wh[5])
    c.hline(15, 18, 23, wh[6])

    # Pastel pink & teal bathroom bottles (x=21..25, y=21..27)
    c.rect(21, 23, 22, 27, pk[4])
    c.px(21, 23, pk[5])
    c.px(21, 22, wh[6])
    c.rect(24, 22, 25, 27, tl[4])
    c.px(24, 22, tl[5])
    c.px(24, 21, wh[6])

    # Front vertical white-metal tubular posts drawn on foreground (x=2..3 left, x=28..29 right, y=5..46)
    for fx in (2, 28):
        c.vline(fx, 5, 46, cw[1])
        c.vline(fx + 1, 5, 46, wh[6])
        c.px(fx, 5, wh[5])
        # Top curved elbow connecting front post to rear post
        if fx == 2:
            c.px(3, 4, wh[6])
            c.px(4, 3, wh[5])
        else:
            c.px(28, 4, wh[5])
            c.px(27, 3, cw[4])
        # Rubber foot cap at y=46
        c.px(fx, 46, cw[0])
        c.px(fx + 1, 46, cw[2])

    return c.save("mo2k-c04-over-toilet-rack")


# ---------------------------------------------------------------------------
# 10. mo2k-c04-mirror-sliding-kr (32x32, Form-Class B)
# Standard Korean apartment wide mirrored sliding upper bathroom cabinet with clean diagonal glass sheen
# ---------------------------------------------------------------------------
def gen_mirror_sliding_kr() -> Path:
    c = Canvas(32, 32)
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    tl = R["teal"]

    # Slim Form-Class B Korean upper sliding mirror cabinet (x=2..29, y=4..25) - strict vertical sides!
    c.rect(2, 4, 29, 25, st[1])

    # Physically SLIM 2px 3/4 top depth (y=4..5) + 1px brushed-aluminum top track rail (y=6)
    c.hline(3, 28, 4, cw[2])
    c.hline(3, 28, 5, wh[5])
    c.hline(3, 24, 5, wh[6])
    c.hline(3, 28, 6, st[6])
    c.px(28, 6, st[4])

    # Outer brushed-aluminum vertical frame stiles (x=3 and x=28, y=7..24)
    c.vline(3, 7, 24, st[5])
    c.vline(28, 7, 24, st[4])
    # Bottom aluminum sliding track rail (y=25) + subtle wall shadow (y=26)
    c.hline(3, 28, 25, st[5])
    c.hline(4, 28, 26, cw[1])

    # Left recessed sliding mirror door (x=4..14, y=7..24)
    for y in range(7, 25):
        for x in range(4, 15):
            t = (x - 4) + (y - 7)
            col = gl[5] if t < 10 else (gl[4] if t < 19 else gl[3])
            c.px(x, y, col)

    # Diagonal glass reflection sheen on left door
    for k in range(12):
        for off in range(2):
            x, y = 5 + k + off, 20 - k
            if 4 <= x <= 13 and 7 <= y <= 24:
                c.px(x, y, wh[6] if off == 0 else gl[6])

    # 1px vertical overlap drop-shadow cast by right sliding door onto left glass (x=14)
    c.vline(14, 7, 24, gl[1])

    # Right forward-overlapping sliding mirror door (x=15..27, y=7..24)
    c.vline(15, 7, 24, st[6])  # crisp aluminum overlap stile!
    for y in range(7, 25):
        for x in range(16, 28):
            t = (x - 16) + (y - 7)
            col = cw[5] if t < 8 else (gl[5] if t < 16 else (gl[4] if t < 23 else gl[3]))
            c.px(x, y, col)

    # Diagonal glass reflection sheen on right door
    for k in range(14):
        for off in range(3):
            x, y = 16 + k + off, 22 - k
            if 16 <= x <= 27 and 7 <= y <= 24:
                c.px(x, y, wh[6] if off == 1 else gl[6])
        x2, y2 = 19 + k, 24 - k
        if 16 <= x2 <= 27 and 7 <= y2 <= 24:
            c.px(x2, y2, gl[6])

    # Recessed vertical aluminum finger-pull handles on both sliding doors (x=5 and x=26, y=13..18)
    c.vline(5, 13, 18, st[3])
    c.vline(6, 13, 18, wh[6])
    c.vline(26, 13, 18, st[2])
    c.vline(25, 13, 18, st[5])

    # Integrated Korean under-cabinet slim chrome towel rod (x=6..25, y=26..28)
    c.vline(6, 26, 28, st[3])
    c.vline(25, 26, 28, st[2])
    c.hline(6, 25, 28, st[5])
    c.hline(7, 20, 28, st[6])

    # Small folded mint-and-white hand towel draped on left of under-bar (x=8..13, y=27..30)
    c.rect(8, 27, 13, 30, tl[2])
    c.rect(8, 27, 12, 29, tl[5])
    c.hline(8, 12, 27, wh[6])
    c.hline(8, 12, 29, wh[6])

    return c.save("mo2k-c04-mirror-sliding-kr")


# ---------------------------------------------------------------------------
# Render 4x Visual QA Preview Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
def build_preview_4x(paths: list[Path]) -> Path:
    cols = 5
    rows = 2
    cell_w = 292
    cell_h = 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 30, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        c_idx = idx % cols
        r_idx = idx // cols
        x0 = c_idx * cell_w
        y0 = r_idx * cell_h

        # Subtle checkerboard stage box so alpha & contours are unmistakable
        bx0, by0, bx1, by1 = x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8
        for cy in range(by0, by1, 12):
            for cx in range(bx0, bx1, 12):
                shade = (44, 50, 64, 255) if ((cx // 12 + cy // 12) % 2 == 0) else (36, 41, 53, 255)
                draw.rectangle([cx, cy, min(cx + 11, bx1), min(cy + 11, by1)], fill=shade)
        draw.rectangle([bx0, by0, bx1, by1], outline=(78, 88, 110, 255))

        im = Image.open(p).convert("RGBA")
        w, h = im.size
        short = p.stem.replace("mo2k-c04-", "")
        draw.text((x0 + 10, y0 + 7), f"{idx + 1}. {short} ({w}x{h})", fill=(235, 240, 250, 255))

        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = bx0 + ((bx1 - bx0) - scaled.width) // 2
        py = by0 + ((by1 - by0) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        gen_vanity_sink_wood(),
        gen_vanity_sink_dbl(),
        gen_pedestal_sink(),
        gen_mirror_cab_led(),
        gen_mirror_round_bath(),
        gen_linen_tower_tall(),
        gen_sink_corner_mini(),
        gen_counter_terrazzo(),
        gen_over_toilet_rack(),
        gen_mirror_sliding_kr(),
    ]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites and {preview}")


if __name__ == "__main__":
    main()
