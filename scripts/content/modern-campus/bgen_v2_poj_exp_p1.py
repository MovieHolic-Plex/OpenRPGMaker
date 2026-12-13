#!/usr/bin/env python3
"""Pojangmacha-v2 Expansion Pack 1 — 5 Modular Parts (Carbon Medium Strict 1-Pass).

Generates 5 locked-palette pixel-art parts matching `pojangmacha-v2`:
1. `mc-poj2-ov-bungeoppang.png` (16x32, upper transparent overlay)
2. `mc-poj2-ov-skewer.png`      (16x32, upper transparent overlay)
3. `mc-poj2-ov-ramen.png`       (16x32, upper transparent overlay)
4. `mc-poj2-ov-bazaar.png`      (16x32, upper transparent overlay)
5. `mc-poj2-seat-table.png`     (32x32, lower standalone courtyard furniture snap)

All outputs enforce `fable-city.json` palette lock (`pv == 0`, `av == 0`,
`pure_black == 0`, `interior_dark0_ratio <= 0.28`) and emit a 4x visual alignment
preview sheet composited over `mc-poj2-bay-mA.png`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    load_palette,
    pixel_sha256,
    verify_part_image,
)

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
PARTS_DIR = ROOT / "tiledata" / "modern-campus" / "pojangmacha-v2" / "parts"
PREVIEW_PATH = ROOT / ".cache" / "pojangmacha-v2-exp" / "p1_preview_4x.png"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = CLEAR) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int]]] = [
            [bg for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        return im


def _paint_tungsten_bulb(cv: Canvas, cx: int, *, compact_halo: bool = False) -> None:
    """Paint hanging warm tungsten bulb centered at x=cx-1..cx+1, y=1..4 (transparent outside)."""
    wd = R["wood"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    ch = R["cha"]

    if not compact_halo:
        cv.p(cx - 2, 3, ch[5])
        cv.p(cx + 2, 3, ch[5])
        cv.p(cx - 2, 4, ch[5])
        cv.p(cx + 2, 4, ch[5])
        cv.hline(cx - 1, cx + 1, 5, ch[5])

    # Cord & brass socket (y=1..2)
    cv.p(cx, 1, wd[1])
    cv.p(cx - 1, 2, ch[5])
    cv.p(cx, 2, st[4])
    cv.p(cx + 1, 2, ch[5])

    # Glowing filament bulb glass (x=cx-1..cx+1, y=3..4)
    cv.p(cx - 1, 3, yl[5])
    cv.p(cx, 3, wh[6])
    cv.p(cx + 1, 3, yl[4])
    cv.p(cx - 1, 4, og[5])
    cv.p(cx, 4, yl[5])
    cv.p(cx + 1, 4, og[4])


def _paint_overlay_red_stool(
    cv: Canvas, sx0: int, sy0: int, *, tucked: bool = False
) -> None:
    """Paint 7px-wide molded red Korean plastic stool on transparent background (pojangmacha-v2 exact match)."""
    rd = R["red"]
    og = R["orange"]
    asp = R["asphalt"]

    sx1 = sx0 + 6
    leg_top = sy0 + 4
    leg_bot = min(cv.h - 2, sy0 + 8)

    # Contact shadow directly under the 4 plastic feet
    cv.hline(sx0, sx0 + 1, leg_bot, asp[0])
    cv.hline(sx1 - 1, sx1, leg_bot, asp[0])

    # 4 Splayed Molded Red Plastic Legs + Side Arch Skirt
    cv.vline(sx0, leg_top, leg_bot, rd[3])
    cv.vline(sx0 + 1, leg_top, leg_bot - 1, rd[2])
    cv.vline(sx1 - 1, leg_top, leg_bot - 1, rd[2])
    cv.vline(sx1, leg_top, leg_bot, rd[0])
    # Rear inner legs peeking under arch
    cv.vline(sx0 + 2, leg_top + 1, leg_bot - 1, rd[1])
    cv.vline(sx1 - 2, leg_top + 1, leg_bot - 1, rd[1])
    cv.hline(sx0 + 1, sx1 - 1, leg_top, rd[1])

    # 3/4 Top Molded Square Seat Plane (sy0..sy0+3)
    cv.hline(sx0 + 1, sx1 - 1, sy0, rd[1])
    cv.rect(sx0 + 1, sy0 + 1, sx1 - 1, sy0 + 2, rd[4])
    cv.p(sx0, sy0 + 1, rd[2])
    cv.p(sx1, sy0 + 1, rd[0])
    cv.p(sx0, sy0 + 2, rd[3])
    cv.p(sx1, sy0 + 2, rd[0])

    if tucked:
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, rd[3])
        cv.hline(sx0 + 1, sx0 + 3, sy0 + 2, rd[5])
    else:
        cv.hline(sx0 + 1, sx0 + 3, sy0 + 1, rd[5])
        cv.p(sx0 + 1, sy0 + 2, rd[5])

    cv.hline(sx0 + 1, sx1 - 1, sy0 + 3, og[4] if not tucked else rd[5])
    cv.p(sx0, sy0 + 3, rd[3])
    cv.p(sx1, sy0 + 3, rd[1])
    # Central finger-carry slot hole
    cv.p(sx0 + 3, sy0 + 2, rd[1])


def build_ov_bungeoppang() -> Canvas:
    """1. mc-poj2-ov-bungeoppang.png (16x32, upper transparent overlay)."""
    cv = Canvas(16, 32, CLEAR)
    ib = R["ibushi"]
    kr = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    og = R["orange"]
    yl = R["yellow"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    wh = R["white"]

    # Hanging warm tungsten bulb (y=1..4, centered x=6..8)
    _paint_tungsten_bulb(cv, cx=7)

    # Cast-iron hinged bungeoppang waffle press (x=1..7, y=10..14)
    # Heavy burner base & gas pilot sparks (y=13..14)
    cv.rect(1, 13, 7, 14, ib[1])
    cv.hline(1, 7, 13, st[3])
    cv.p(1, 14, kr[1])
    cv.p(7, 14, kr[1])
    cv.p(3, 14, og[5])  # gas burner flame peep
    cv.p(5, 14, og[4])

    # Hinged dual fish-mold iron plates (x=1..7, y=10..12)
    cv.rect(1, 10, 7, 12, kr[2])
    cv.hline(2, 6, 10, ib[4])
    cv.p(1, 10, st[5])  # left hinge handle lug
    cv.p(7, 10, ib[2])
    cv.vline(4, 10, 12, ib[1])  # center mold divider rib
    # Golden fish-bun silhouettes peeking out of the cast-iron molds!
    cv.p(2, 11, yl[5])
    cv.p(3, 11, og[5])
    cv.p(2, 12, og[4])
    cv.p(3, 12, cd[5])
    cv.p(5, 11, og[5])
    cv.p(6, 11, yl[4])
    cv.p(5, 12, cd[5])
    cv.p(6, 12, og[4])

    # Stainless warmer tray (x=8..14, y=11..14) piled with golden-brown bungeoppang
    cv.rect(8, 12, 14, 14, st[2])
    cv.vline(8, 12, 14, st[4])
    cv.vline(14, 12, 14, st[3])
    cv.hline(8, 14, 14, cw[4])
    cv.p(8, 14, st[5])
    # Stacked golden-brown bungeoppang pastries (x=9..12, y=11..13)
    cv.p(9, 11, yl[5])
    cv.p(10, 11, og[5])
    cv.p(11, 11, cd[5])
    cv.p(9, 12, og[5])
    cv.p(10, 12, yl[4])
    cv.p(11, 12, og[4])
    cv.p(9, 13, cd[5])
    cv.p(10, 13, og[5])
    cv.p(11, 13, yl[4])

    # Small brown kraft paper takeout bag (x=12..14, y=9..12) with peeking pastry tip
    cv.p(12, 9, cr[4])
    cv.p(13, 9, yl[5])
    cv.p(14, 9, cd[4])
    cv.vline(12, 10, 12, cd[5])
    cv.vline(13, 10, 12, cd[4])
    cv.vline(14, 10, 12, wd[3])
    cv.p(12, 13, cd[4])
    cv.p(13, 13, wd[3])

    # Delicate cream steam wisps (y=8..9)
    for sx, sy, sc in [
        (3, 8, cr[5]),
        (2, 9, cr[4]),
        (5, 9, wh[5]),
        (6, 8, cr[4]),
        (10, 9, cr[5]),
        (9, 8, cr[3]),
    ]:
        cv.p(sx, sy, sc)

    # Tucked red plastic stool (x=4..10, y=20..28)
    _paint_overlay_red_stool(cv, sx0=4, sy0=20, tucked=True)
    return cv


def build_ov_skewer() -> Canvas:
    """2. mc-poj2-ov-skewer.png (16x32, upper transparent overlay, no stool)."""
    cv = Canvas(16, 32, CLEAR)
    ib = R["ibushi"]
    kr = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    cr = R["cream"]
    cd = R["cedar"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]

    # Hanging warm tungsten bulb (y=1..4, x=7..9)
    _paint_tungsten_bulb(cv, cx=8)

    # Long dark cast-iron charcoal skewer grill (x=1..10, y=11..14)
    cv.rect(1, 12, 10, 14, kr[2])
    cv.vline(1, 11, 14, ib[2])
    cv.vline(10, 11, 14, ib[1])
    cv.hline(1, 10, 14, ib[3])
    cv.hline(2, 9, 14, st[3])
    cv.p(1, 14, kr[1])
    cv.p(10, 14, kr[1])

    # Glowing orange/red charcoal embers visible along grill slit (y=13, x=2..9)
    embers = [rd[3], og[5], yl[5], rd[4], kr[2], og[5], rd[4], og[4]]
    for idx, ex in enumerate(range(2, 10)):
        cv.p(ex, 13, embers[idx])

    # 4 diagonal wooden skewers with glazed crimson/amber meat & scallion bites (y=11..12)
    # Skewer 1 (x=2..3)
    cv.p(2, 12, cr[5])  # front bamboo stick handle
    cv.p(2, 11, rd[4])
    cv.p(3, 12, og[5])
    cv.p(3, 11, mp[4])
    # Skewer 2 (x=4..5)
    cv.p(4, 12, cd[6])
    cv.p(4, 11, og[5])
    cv.p(5, 12, gn[4])  # charred scallion segment
    cv.p(5, 11, rd[4])
    # Skewer 3 (x=6..7)
    cv.p(6, 12, cr[5])
    cv.p(6, 11, rd[3])
    cv.p(7, 12, yl[4])
    cv.p(7, 11, og[5])
    # Skewer 4 (x=8..9)
    cv.p(8, 12, cd[6])
    cv.p(8, 11, gn[4])
    cv.p(9, 12, rd[4])
    cv.p(9, 11, mp[4])

    # Red spicy sauce pot + tiny wooden brush (x=11..14, y=10..14)
    cv.rect(11, 12, 14, 14, st[2])
    cv.vline(11, 12, 14, st[4])
    cv.vline(14, 12, 14, st[1])
    cv.hline(11, 14, 14, st[3])
    # Glossy crimson spicy tare/gochujang sauce inside rim (y=12)
    cv.p(11, 12, cw[4])
    cv.p(12, 12, rd[4])
    cv.p(13, 12, mp[3])
    cv.p(12, 13, rd[3])  # rich red sauce drip on rim
    # Tiny angled wooden basting brush (y=10..11)
    cv.p(14, 10, cd[6])
    cv.p(13, 11, cd[4])
    cv.p(12, 11, rd[4])

    # Rising charcoal smoke/steam curls (y=6..10, soft coolwhite[4]/cream[4])
    for sx, sy, sc in [
        (3, 10, cr[4]),
        (2, 9, cw[4]),
        (3, 7, cw[3]),
        (6, 10, cr[5]),
        (5, 8, cr[4]),
        (6, 6, cw[4]),
        (8, 9, cw[4]),
        (9, 7, cr[4]),
    ]:
        cv.p(sx, sy, sc)

    return cv


def build_ov_ramen() -> Canvas:
    """3. mc-poj2-ov-ramen.png (16x32, upper transparent overlay)."""
    cv = Canvas(16, 32, CLEAR)
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    kr = R["kuro"]
    wd = R["wood"]
    cd = R["cedar"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cr = R["cream"]
    gn = R["green"]

    # Glowing crimson-red oval paper lantern (초롱, x=9..14, y=1..6)
    # Dark top cap & hook (y=1)
    cv.p(11, 1, kr[2])
    cv.p(12, 1, wd[1])
    # Upper lantern curve (y=2, x=10..13)
    cv.p(10, 2, rd[4])
    cv.p(11, 2, og[5])
    cv.p(12, 2, rd[4])
    cv.p(13, 2, rd[2])
    # Full glowing oval belly (y=3..4, x=9..14)
    cv.p(9, 3, rd[3])
    cv.p(10, 3, og[5])
    cv.p(11, 3, yl[5])
    cv.p(12, 3, og[5])
    cv.p(13, 3, rd[4])
    cv.p(14, 3, rd[2])

    cv.p(9, 4, rd[2])
    cv.p(10, 4, rd[4])
    cv.p(11, 4, yl[4])
    cv.p(12, 4, og[5])
    cv.p(13, 4, rd[3])
    cv.p(14, 4, rd[1])
    # Lower lantern taper (y=5, x=10..13)
    cv.p(10, 5, rd[3])
    cv.p(11, 5, og[4])
    cv.p(12, 5, rd[3])
    cv.p(13, 5, rd[1])
    # Dark bottom lacquer cap & warm tassel glint (y=6)
    cv.p(11, 6, kr[2])
    cv.p(12, 6, wd[1])
    cv.p(10, 6, yl[3])

    # Deep stainless noodle-boiler vat (x=1..7, y=10..14)
    cv.hline(2, 6, 10, st[3])
    cv.p(1, 11, st[4])
    cv.p(2, 11, wh[5])  # rolling boil foam
    cv.p(3, 11, yl[4])  # noodle strands in broth
    cv.p(4, 11, cr[5])
    cv.p(5, 11, st[5])  # second strainer rim
    cv.p(6, 11, cr[4])
    cv.p(7, 11, st[2])
    for vy in range(12, 15):
        cv.p(1, vy, st[3])
        cv.p(2, vy, cw[5] if vy < 14 else st[5])
        cv.p(3, vy, st[5] if vy < 14 else st[4])
        cv.p(4, vy, st[4])
        cv.p(5, vy, st[4] if vy == 12 else st[3])
        cv.p(6, vy, st[3] if vy == 12 else st[2])
        cv.p(7, vy, st[2] if vy < 14 else st[1])

    # Mesh strainer basket & upright wooden handle (x=2..3, y=8..11)
    cv.p(2, 8, cd[6])
    cv.p(2, 9, cd[4])
    cv.p(3, 9, st[5])
    cv.p(3, 10, cw[5])
    cv.p(2, 10, st[4])

    # Bright rising steam curls (y=6..9)
    for sx, sy, sc in [
        (4, 9, wh[6]),
        (5, 8, cr[5]),
        (4, 7, cw[4]),
        (5, 6, cr[4]),
        (6, 8, cw[4]),
        (1, 7, cr[3]),
    ]:
        cv.p(sx, sy, sc)

    # Ceramic ramen bowl with golden broth & green scallion dots (x=8..12, y=12..14)
    cv.p(8, 12, wh[6])
    cv.p(9, 12, yl[5])  # golden ramen broth
    cv.p(10, 12, gn[4])  # fresh green scallion dot
    cv.p(11, 12, og[5])  # seasoned egg / spicy oil
    cv.p(12, 12, wh[5])
    cv.p(8, 13, wh[5])
    cv.p(9, 13, rd[4])  # classic red ceramic bowl band
    cv.p(10, 13, wh[6])
    cv.p(11, 13, rd[3])
    cv.p(12, 13, cw[3])
    cv.hline(9, 11, 14, cw[3])
    cv.p(10, 14, wh[5])

    # Bamboo chopstick cup (x=13..14, y=11..14)
    cv.p(13, 11, cr[6])
    cv.p(14, 11, cd[5])
    cv.vline(13, 12, 14, wd[4])
    cv.vline(14, 12, 14, wd[2])
    cv.p(13, 13, cd[5])

    # Tucked red plastic stool (x=5..11, y=20..28)
    _paint_overlay_red_stool(cv, sx0=5, sy0=20, tucked=True)
    return cv


def build_ov_bazaar() -> Canvas:
    """4. mc-poj2-ov-bazaar.png (16x32, upper transparent overlay)."""
    cv = Canvas(16, 32, CLEAR)
    rd = R["red"]
    yl = R["yellow"]
    tl = R["teal"]
    og = R["orange"]
    gn = R["green"]
    cd = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    mp = R["maple"]
    ak = R["aka"]
    asp = R["asphalt"]

    # Hanging warm tungsten bulb (y=1..4, x=6..8)
    _paint_tungsten_bulb(cv, cx=7, compact_halo=True)

    # Festive triangular pennant flags (y=1..3, red / yellow / teal) tucked near top
    # Left crimson pennant (x=1..3, y=1..3) + mini yellow pennant (x=4..5, y=1..2)
    cv.p(1, 1, rd[4])
    cv.p(2, 1, rd[5])
    cv.p(3, 1, rd[3])
    cv.p(2, 2, rd[4])
    cv.p(3, 2, rd[2])
    cv.p(2, 3, rd[3])

    cv.p(4, 1, yl[5])
    cv.p(5, 1, yl[4])
    cv.p(4, 2, yl[4])

    # Right mini teal pennant (x=9..10, y=1..2) + yellow/teal pennant pair (x=11..14, y=1..3)
    cv.p(9, 1, tl[4])
    cv.p(10, 1, tl[3])
    cv.p(10, 2, tl[4])

    cv.p(11, 1, yl[5])
    cv.p(12, 1, yl[4])
    cv.p(13, 1, og[4])
    cv.p(12, 2, yl[5])
    cv.p(12, 3, og[4])
    cv.p(14, 1, tl[4])
    cv.p(14, 2, tl[3])

    # Left woven market basket (x=1..7, y=10..14) heaped with bright tangerines/mandarins
    for by in range(12, 15):
        for bx in range(1, 8):
            if by == 14 and bx in (1, 7):
                continue
            weave = cd[5] if (bx + by) % 2 == 0 else wd[4]
            if bx == 7 or by == 14:
                weave = wd[3] if (bx + by) % 2 == 0 else wd[2]
            cv.p(bx, by, weave)
    # Bright mandarin oranges mound + tiny green leaf (y=10..12)
    cv.p(3, 10, og[5])
    cv.p(4, 10, gn[4])  # citrus leaf accent
    cv.p(5, 10, yl[4])
    cv.p(2, 11, og[4])
    cv.p(3, 11, yl[4])
    cv.p(4, 11, og[5])
    cv.p(5, 11, og[4])
    cv.p(6, 11, og[3])
    cv.p(2, 12, og[5])
    cv.p(3, 12, og[4])
    cv.p(4, 12, yl[4])
    cv.p(5, 12, og[5])
    cv.p(6, 12, og[3])

    # Right roasted sweet-potato / chestnut basket (x=8..14, y=10..14) + paper scoop
    for by in range(12, 15):
        for bx in range(8, 15):
            if by == 14 and bx in (8, 14):
                continue
            weave = cd[4] if (bx + by) % 2 == 0 else wd[3]
            if bx == 14 or by == 14:
                weave = wd[2]
            cv.p(bx, by, weave)
    # Warm purple/ochre roasted sweet potatoes (aka / maple / yellow[4])
    cv.p(9, 10, mp[4])
    cv.p(10, 10, yl[4])  # golden split roasted flesh
    cv.p(11, 10, ak[3])
    cv.p(9, 11, ak[3])
    cv.p(10, 11, mp[4])
    cv.p(11, 11, yl[5])
    cv.p(12, 11, ak[4])
    cv.p(9, 12, mp[3])
    cv.p(10, 12, ak[4])
    cv.p(11, 12, mp[3])
    cv.p(12, 12, yl[4])
    # Crisp kraft/cream paper scoop cone (x=13..14, y=10..12)
    cv.p(13, 10, cr[6])
    cv.p(14, 10, cr[5])
    cv.p(13, 11, cr[5])
    cv.p(14, 11, cd[5])
    cv.p(13, 12, cd[5])

    # Wooden crate of fruit tucked beneath counter front (x=2..9, y=22..29)
    # Back crate rim & heaped bright oranges/apples inside (y=22..24)
    cv.hline(3, 8, 22, wd[2])
    cv.p(4, 22, og[5])
    cv.p(5, 22, gn[4])
    cv.p(6, 22, rd[4])
    cv.p(7, 22, og[4])
    cv.vline(2, 23, 28, cd[5])  # left corner wood stile
    cv.vline(9, 23, 28, wd[2])  # right shaded wood stile
    for fx, fc in [(3, og[4]), (4, yl[4]), (5, og[5]), (6, rd[4]), (7, og[5]), (8, og[3])]:
        cv.p(fx, 23, fc)
    for fx, fc in [(3, og[5]), (4, og[4]), (5, rd[3]), (6, yl[4]), (7, og[4]), (8, rd[3])]:
        cv.p(fx, 24, fc)
    # Slatted cedar crate front boards (y=25..28)
    cv.hline(2, 8, 25, cd[5])
    cv.p(8, 25, cd[4])
    cv.p(9, 25, wd[2])
    # Slat gap at y=26 with subtle fruit glint peeking through
    cv.hline(3, 8, 26, wd[2])
    cv.p(4, 26, og[3])
    cv.p(6, 26, rd[2])
    # Lower wooden slat (y=27..28)
    cv.hline(2, 8, 27, cd[4])
    cv.p(2, 27, cd[5])
    cv.p(9, 27, wd[2])
    cv.hline(2, 8, 28, wd[3])
    cv.p(9, 28, wd[1])
    # Ground contact shadow (y=29)
    cv.hline(2, 8, 29, asp[0])
    cv.p(9, 29, asp[1])

    return cv


def _paint_courtyard_stool(cv: Canvas, sx0: int, sy0: int) -> None:
    """Paint crisp 7x10 red plastic stool (x=sx0..sx0+6, y=sy0..sy0+9) for courtyard set."""
    rd = R["red"]
    og = R["orange"]

    sx1 = sx0 + 6
    # 3/4 Square Molded Seat Top (y=sy0..sy0+3 => 16..19)
    cv.hline(sx0 + 1, sx1 - 1, sy0, rd[2])
    cv.rect(sx0 + 1, sy0 + 1, sx1 - 1, sy0 + 2, rd[4])
    cv.hline(sx0 + 1, sx0 + 3, sy0 + 1, rd[5])
    cv.p(sx0 + 1, sy0 + 2, rd[5])
    cv.p(sx0 + 3, sy0 + 2, rd[1])  # central finger-carry slot hole
    cv.p(sx0, sy0 + 1, rd[3])
    cv.p(sx1, sy0 + 1, rd[1])
    cv.p(sx0, sy0 + 2, rd[3])
    cv.p(sx1, sy0 + 2, rd[1])
    cv.hline(sx0 + 1, sx1 - 1, sy0 + 3, og[4])
    cv.p(sx0, sy0 + 3, rd[3])
    cv.p(sx1, sy0 + 3, rd[1])

    # Molded Arch Apron & 4 Splayed Plastic Legs (y=sy0+4..sy0+9 => 20..25)
    leg_top = sy0 + 4
    leg_bot = sy0 + 9
    cv.hline(sx0 + 1, sx1 - 1, leg_top, rd[1])
    cv.vline(sx0, leg_top, leg_bot, rd[3])
    cv.vline(sx0 + 1, leg_top, leg_bot - 1, rd[2])
    cv.vline(sx1 - 1, leg_top, leg_bot - 1, rd[2])
    cv.vline(sx1, leg_top, leg_bot, rd[1])
    # Inner rear legs visible beneath molded arch
    cv.vline(sx0 + 2, leg_top + 1, leg_bot - 2, rd[1])
    cv.vline(sx1 - 2, leg_top + 1, leg_bot - 2, rd[1])


def build_seat_table() -> Canvas:
    """5. mc-poj2-seat-table.png (32x32, lower standalone courtyard furniture snap)."""
    cv = Canvas(32, 32, CLEAR)
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cr = R["cream"]
    gn = R["green"]
    rd = R["red"]
    og = R["orange"]

    # 1) Grounded solid contact shadow (kuro[0] / navy[0], alpha=255, y=23..28)
    # Beneath left stool (x=2..8), central drum barrel (x=9..22), and right stool (x=23..29)
    cv.hline(11, 20, 23, nv[0])
    cv.hline(2, 8, 24, nv[1])
    cv.hline(10, 21, 24, nv[0])
    cv.hline(23, 29, 24, nv[1])
    cv.hline(2, 9, 25, kr[0])
    cv.hline(10, 21, 25, kr[0])
    cv.hline(22, 29, 25, kr[0])
    cv.hline(3, 8, 26, nv[0])
    cv.hline(10, 21, 26, kr[0])
    cv.hline(23, 28, 26, nv[0])
    cv.hline(11, 20, 27, kr[0])
    cv.hline(13, 18, 28, nv[0])

    # 2) Flanking crisp red plastic stools: left (x=2..8, y=16..25) & right (x=23..29, y=16..25)
    _paint_courtyard_stool(cv, sx0=2, sy0=16)
    _paint_courtyard_stool(cv, sx0=23, sy0=16)

    # 3) Corrugated cobalt-blue / steel barrel drum body (x=11..20, y=17..24)
    # Cylindrical shading columns across x=11..20 (upper-left key light)
    drum_body = [bl[2], bl[3], bl[4], bl[4], bl[3], bl[3], bl[2], nv[2], nv[2], nv[1]]
    drum_rib = [bl[3], bl[4], bl[5], cw[4], bl[4], bl[4], bl[3], bl[2], nv[2], nv[1]]
    drum_groove = [nv[2], bl[2], bl[3], bl[3], bl[2], bl[2], nv[2], nv[2], nv[1], nv[1]]
    drum_chime = [st[2], st[4], st[5], st[5], st[4], st[3], st[2], st[1]]

    # Under-tabletop cast shadow collar (y=17)
    for idx, dx in enumerate(range(11, 21)):
        cv.p(dx, 17, nv[1] if idx >= 6 else nv[2])
        cv.p(dx, 18, drum_body[idx])
        cv.p(dx, 19, drum_rib[idx])      # upper barrel corrugation hoop
        cv.p(dx, 20, drum_groove[idx])   # recessed groove
        cv.p(dx, 21, drum_rib[idx])      # lower barrel corrugation hoop
        cv.p(dx, 22, drum_body[idx])
        cv.p(dx, 23, drum_groove[idx])

    # Curved bottom steel drum rim chime (y=24, x=12..19)
    for idx, dx in enumerate(range(12, 20)):
        cv.p(dx, 24, drum_chime[idx])

    # 4) True 3/4 oval stainless-steel tabletop (x=9..22, y=8..16)
    # Oval scanline spans (y: (x0, x1))
    oval_spans: dict[int, tuple[int, int]] = {
        8: (13, 18),
        9: (11, 20),
        10: (10, 21),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
        14: (10, 21),
        15: (11, 20),
    }
    for ty, (tx0, tx1) in oval_spans.items():
        for tx in range(tx0, tx1 + 1):
            # Brushed cool-steel directional gradient + sunlit upper-left rim
            if ty == 8:
                c = cw[5] if tx <= 16 else st[4]
            elif tx == tx0:
                c = cw[5] if ty <= 13 else st[5]
            elif tx == tx1:
                c = st[3] if ty <= 11 else st[2]
            elif ty == 15:
                c = cw[5] if tx <= 15 else (st[5] if tx <= 18 else st[3])
            else:
                diag = (tx - 9) + (ty - 8)
                if diag <= 4:
                    c = cw[4]
                elif diag <= 7:
                    c = st[6]
                elif diag <= 11:
                    c = st[5]
                else:
                    c = st[4]
            cv.p(tx, ty, c)

    # Rolled front stainless tabletop skirt edge (y=15..16) giving crisp 1px metal thickness
    cv.p(9, 14, st[3])
    cv.p(22, 14, st[1])
    cv.p(10, 15, st[3])
    cv.p(21, 15, st[1])
    front_lip = [st[3], st[4], st[5], st[4], st[4], st[3], st[2], st[2]]
    for idx, tx in enumerate(range(12, 20)):
        cv.p(tx, 16, front_lip[idx])

    # 5) Tabletop props: 2 upright green soju bottles, red spicy anju plate & 2 white paper cups
    # Upright green soju bottle 1 (x=12..13, y=8..11)
    cv.p(12, 8, gn[5])
    cv.p(12, 9, gn[3])
    cv.p(12, 10, cr[5])  # cream bottle label
    cv.p(13, 10, gn[2])
    cv.p(12, 11, gn[3])
    cv.p(13, 11, gn[1])

    # Upright green soju bottle 2 staggered 1px forward (x=16..17, y=9..12)
    cv.p(16, 9, gn[3])
    cv.p(16, 10, gn[4])
    cv.p(17, 10, gn[2])
    cv.p(16, 11, cr[5])
    cv.p(17, 11, gn[1])
    cv.p(16, 12, gn[2])
    cv.p(17, 12, gn[1])

    # Tiny red spicy dish plate in center-front (x=13..16, y=12..14)
    cv.hline(13, 15, 12, wh[5])
    cv.p(13, 13, wh[6])
    cv.p(14, 13, rd[4])  # spicy red tteokbokki/stir-fry
    cv.p(15, 13, og[5])
    cv.p(14, 12, rd[3])
    cv.p(15, 12, gn[4])  # tiny green scallion garnish
    cv.p(16, 13, cw[3])
    cv.hline(14, 15, 14, cw[3])

    # 2 white paper cups flanking left & right drinkers (x=10, y=11..12 & x=19, y=11..12)
    cv.p(10, 11, wh[6])
    cv.p(10, 12, cw[3])
    cv.p(19, 11, wh[6])
    cv.p(19, 12, cw[3])

    return cv


def render_preview_sheet(parts: dict[str, Image.Image]) -> Path:
    """Render 4x preview sheet showing raw transparent parts + overlays composited over mc-poj2-bay-mA."""
    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    bay_path = PARTS_DIR / "mc-poj2-bay-mA.png"
    roof_path = PARTS_DIR / "mc-poj2-roof-mA.png"
    bay_im = Image.open(bay_path).convert("RGBA")
    roof_im = Image.open(roof_path).convert("RGBA") if roof_path.exists() else None

    ov_names = [
        "mc-poj2-ov-bungeoppang",
        "mc-poj2-ov-skewer",
        "mc-poj2-ov-ramen",
        "mc-poj2-ov-bazaar",
    ]

    # Build a clean 1x logical canvas and upscale 4x nearest-neighbor
    w1, h1 = 224, 108
    sheet = Image.new("RGBA", (w1, h1), (26, 26, 44, 255))
    dr = ImageDraw.Draw(sheet)

    def paste_checker(dst: Image.Image, x0: int, y0: int, w: int, h: int) -> None:
        c_a = (36, 36, 56, 255)
        c_b = (46, 46, 70, 255)
        for yy in range(h):
            for xx in range(w):
                col = c_a if ((xx // 4) + (yy // 4)) % 2 == 0 else c_b
                dst.putpixel((x0 + xx, y0 + yy), col)
        dr.rectangle([x0 - 1, y0 - 1, x0 + w, y0 + h], outline=(100, 115, 145, 255))

    # Top row: Raw transparent 1x parts on 4px checkerboard (verifies TRUE 2-layer CLEAR bg)
    for idx, name in enumerate(ov_names):
        px = 8 + idx * 24
        py = 8
        paste_checker(sheet, px, py, 16, 32)
        sheet.alpha_composite(parts[name], (px, py))

    # Standalone courtyard drum table on top-right checkerboard
    paste_checker(sheet, 114, 8, 32, 32)
    sheet.alpha_composite(parts["mc-poj2-seat-table"], (114, 8))

    # Bottom-left: Individual bay-mA + overlay composites
    for idx, name in enumerate(ov_names):
        px = 8 + idx * 24
        py = 62
        comp = bay_im.copy()
        comp.alpha_composite(parts[name], (0, 0))
        dr.rectangle([px - 1, py - 1, px + 16, py + 32], outline=(132, 138, 146, 255))
        sheet.alpha_composite(comp, (px, py))

    # Bottom-right: Continuous 4-bay night street strip + unobstructed courtyard drum table beside it
    street_x, street_y = 112, 48
    dr.rectangle(
        [street_x - 2, street_y - 2, street_x + 104, street_y + 52],
        fill=(28, 26, 44, 255),
        outline=(84, 76, 104, 255),
    )
    for idx, name in enumerate(ov_names):
        bx = street_x + 2 + idx * 16
        if roof_im is not None:
            sheet.alpha_composite(roof_im, (bx, street_y))
        sheet.alpha_composite(bay_im, (bx, street_y + 16))
        sheet.alpha_composite(parts[name], (bx, street_y + 16))

    # Place courtyard seat-table right beside the 4-bay strip on dark street asphalt
    sheet.alpha_composite(parts["mc-poj2-seat-table"], (street_x + 70, street_y + 18))

    sheet_4x = sheet.resize((w1 * 4, h1 * 4), Image.Resampling.NEAREST)
    sheet_4x.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    palette = load_palette(PALETTE_PATH)

    builders = [
        ("mc-poj2-ov-bungeoppang", build_ov_bungeoppang),
        ("mc-poj2-ov-skewer", build_ov_skewer),
        ("mc-poj2-ov-ramen", build_ov_ramen),
        ("mc-poj2-ov-bazaar", build_ov_bazaar),
        ("mc-poj2-seat-table", build_seat_table),
    ]

    rendered: dict[str, Image.Image] = {}
    all_ok = True

    print(f"Palette: {palette.name} ({len(palette.allowed_rgb)} locked RGB colors)")
    for slug, fn in builders:
        im = fn().to_image()
        out_path = PARTS_DIR / f"{slug}.png"
        im.save(out_path)
        rendered[slug] = im

        rep = verify_part_image(out_path, palette)
        sha = pixel_sha256(im)[:12]
        status = "PASS" if rep.ok else "FAIL"
        print(
            f"[{status}] {out_path.name:28s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:3d} cols={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} "
            f"sha={sha}"
        )
        if not rep.ok:
            all_ok = False
            for err in rep.errors:
                print(f"   ERROR: {err}")

    preview = render_preview_sheet(rendered)
    print(f"Preview 4x saved: {preview}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
