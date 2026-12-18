#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for micro-batch sky_island-b06 (10 items).

Items:
  1. si-statue       (16x32) — 날개 석상
  2. si-stele        (16x32) — 비석(문양)
  3. si-stool        (16x16) — 나무 걸상
  4. si-table        (32x16) — 네모 탁자
  5. si-table-round  (16x16) — 둥근 탁자
  6. si-tallgrass    (16x16) — 키 큰 풀
  7. si-telescope    (32x48) — 큰 망원경
  8. si-tree-big     (48x64) — 큰 활엽수
  9. si-tree-blossom (32x48) — 꽃나무(분홍)
 10. si-tree-pine    (32x48) — 바늘잎 나무
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "sky_island-b06_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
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

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ============================================================================
# 1. si-statue (16x32) — 날개 석상
# ============================================================================
def build_si_statue() -> None:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    gl = R["glass"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ink = R["ink"]

    # Grounded contact shadow (shifted lower-right for upper-left sunlight)
    c.hline(3, 14, 29, ink[0])
    c.hline(3, 14, 30, ink[0])
    c.hline(4, 13, 31, ink[0])

    # Stepped 3/4 Alabaster Sanctuary Plinth (y=21..29)
    # 3/4 horizontal top terrace of pedestal (3px visible depth y=21..23)
    c.hline(3, 12, 21, st[2])
    c.hline(4, 11, 21, cw[4])
    c.hline(3, 12, 22, cw[5])
    c.set(3, 22, st[2])
    c.set(12, 22, st[1])
    # Crisp front arris of pedestal top at y=23
    c.hline(3, 8, 23, wh[6])
    c.hline(9, 11, 23, cw[4])
    c.set(2, 23, st[2])
    c.set(12, 23, st[1])

    # Overhang eave shadow + gilded brass studs (y=24)
    c.hline(3, 12, 24, st[1])
    c.hline(4, 11, 24, st[2])
    c.set(4, 24, og[4])
    c.set(11, 24, og[3])

    # Plinth vertical front shaft with carved relief & cyan gem (y=25..27)
    for y in range(25, 28):
        c.set(3, y, st[2])
        c.set(4, y, wh[4])
        c.hline(5, 10, y, cw[2])
        c.set(11, y, st[3])
        c.set(12, y, st[0])
    c.hline(5, 10, 25, st[2])
    c.set(6, 26, og[5])
    c.set(7, 26, gl[5])
    c.set(8, 26, gl[4])
    c.set(9, 26, og[3])
    c.hline(5, 10, 27, cw[4])

    # Wider lower plinth footing (y=28..29)
    c.set(2, 28, st[2])
    c.hline(3, 8, 28, wh[5])
    c.hline(9, 12, 28, cw[3])
    c.set(13, 28, st[1])
    c.hline(2, 13, 29, st[0])
    c.hline(3, 9, 29, st[2])

    # Open-V Sweeping Angel Wings (clear sky gap beside head x=4..5 & x=10..11 at y=3..7!)
    # Left wing (x=0..5, y=2..16): high outer primary tips flaring outward from shoulders
    left_wing = {
        2: [(1, wh[6]), (2, cw[4])],
        3: [(0, cw[3]), (1, wh[6]), (2, wh[5])],
        4: [(0, wh[5]), (1, wh[6]), (2, wh[5]), (3, cw[3])],
        5: [(0, st[2]), (1, wh[5]), (2, wh[6]), (3, wh[4])],
        6: [(0, cw[4]), (1, wh[6]), (2, cw[3]), (3, wh[5]), (4, cw[3])],
        7: [(1, st[2]), (2, wh[5]), (3, wh[6]), (4, wh[4]), (5, st[2])],
        8: [(1, cw[4]), (2, wh[6]), (3, cw[3]), (4, wh[5]), (5, cw[3])],
        9: [(1, st[2]), (2, wh[5]), (3, cw[4]), (4, cw[2])],
        10: [(2, cw[3]), (3, wh[5]), (4, cw[3])],
        11: [(2, st[2]), (3, cw[4]), (4, st[2])],
        12: [(3, cw[3]), (4, st[2])],
        13: [(3, st[1]), (4, st[2])],
    }
    for y, row in left_wing.items():
        for x, col in row:
            c.set(x, y, col)

    # Right wing (x=10..15, y=2..13): shaded marble feathers flaring symmetrically outward
    right_wing = {
        2: [(13, cw[3]), (14, wh[5])],
        3: [(13, wh[5]), (14, cw[3]), (15, st[2])],
        4: [(12, cw[3]), (13, cw[4]), (14, cw[3]), (15, st[1])],
        5: [(12, cw[4]), (13, cw[3]), (14, st[3]), (15, st[1])],
        6: [(11, st[2]), (12, cw[3]), (13, st[2]), (14, cw[3]), (15, st[0])],
        7: [(10, st[2]), (11, cw[3]), (12, cw[4]), (13, cw[2]), (14, st[1])],
        8: [(10, cw[2]), (11, cw[3]), (12, st[2]), (13, cw[3]), (14, st[0])],
        9: [(11, st[2]), (12, cw[3]), (13, st[2]), (14, st[0])],
        10: [(11, cw[2]), (12, cw[3]), (13, st[1])],
        11: [(11, st[2]), (12, st[3]), (13, st[0])],
        12: [(11, st[2]), (12, st[1])],
        13: [(11, st[1]), (12, st[0])],
    }
    for y, row in right_wing.items():
        for x, col in row:
            c.set(x, y, col)

    # Golden Halo Circlet & Distinct Central Sculpted Head (x=6..9, y=3..8)
    c.set(6, 3, yl[5])
    c.set(7, 3, og[5])
    c.set(8, 3, og[4])
    c.set(9, 3, ch[3])

    c.set(6, 4, wh[6])
    c.set(7, 4, wh[6])
    c.set(8, 4, wh[5])
    c.set(9, 4, cw[3])

    c.set(6, 5, wh[6])
    c.set(7, 5, wh[5])
    c.set(8, 5, cw[4])
    c.set(9, 5, st[2])

    c.set(6, 6, wh[5])
    c.set(7, 6, st[3])  # serene brow/eye shadow
    c.set(8, 6, cw[3])
    c.set(9, 6, st[2])

    c.set(7, 7, wh[5])
    c.set(8, 7, cw[3])
    c.set(7, 8, cw[2])
    c.set(8, 8, st[2])

    # Shoulders, Gilded Clasps & Glowing Cyan Aether Crystal Heart (y=9..13)
    c.set(5, 9, og[5])
    c.set(6, 9, wh[6])
    c.set(7, 9, cw[4])
    c.set(8, 9, cw[3])
    c.set(9, 9, cw[2])
    c.set(10, 9, og[3])

    c.set(5, 10, wh[5])
    c.set(6, 10, wh[6])
    c.set(7, 10, gl[5])
    c.set(8, 10, gl[3])
    c.set(9, 10, cw[3])
    c.set(10, 10, st[2])

    c.set(5, 11, wh[5])
    c.set(6, 11, gl[5])
    c.set(7, 11, gl[6])  # radiant crystal core
    c.set(8, 11, gl[4])
    c.set(9, 11, cw[3])
    c.set(10, 11, st[1])

    c.set(5, 12, cw[4])
    c.set(6, 12, wh[6])  # left marble hand cradling gem
    c.set(7, 12, gl[5])
    c.set(8, 12, gl[3])
    c.set(9, 12, cw[4])  # right marble hand
    c.set(10, 12, st[1])

    c.set(5, 13, st[2])
    c.set(6, 13, wh[5])
    c.set(7, 13, og[5])  # gilded sash clasp
    c.set(8, 13, og[4])
    c.set(9, 13, cw[2])
    c.set(10, 13, st[1])

    # Fluted Marble Robe Drapery flaring gently onto plinth top (y=14..22)
    for y in range(14, 21):
        c.set(5, y, st[2] if y % 2 == 0 else cw[2])
        c.set(6, y, wh[6] if y < 18 else wh[5])
        c.set(7, y, cw[3] if y not in (15, 16) else (og[4] if y == 15 else og[3]))
        c.set(8, y, wh[4])
        c.set(9, y, cw[2])
        c.set(10, y, st[1])

    c.set(4, 21, st[2])
    c.set(5, 21, wh[5])
    c.set(6, 21, wh[6])
    c.set(7, 21, cw[3])
    c.set(8, 21, wh[4])
    c.set(9, 21, cw[2])
    c.set(10, 21, st[2])
    c.set(11, 21, st[1])

    c.set(5, 22, wh[5])
    c.set(6, 22, cw[4])
    c.set(7, 22, st[2])
    c.set(8, 22, cw[3])
    c.set(9, 22, st[2])
    c.set(10, 22, st[1])

    c.save("si-statue")


# ============================================================================
# 2. si-stele (16x32) — 비석(문양)
# ============================================================================
def build_si_stele() -> None:
    c = Canvas(16, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    rt = R["rooftile"]
    gl = R["glass"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ms = R["moss"]
    fl = R["foliage"]
    pk = R["pink"]
    ink = R["ink"]

    # Grounded contact shadow
    c.hline(2, 14, 29, ink[0])
    c.hline(2, 15, 30, ink[0])
    c.hline(3, 14, 31, ink[0])

    # Stepped Octagonal 3/4 Sanctuary Socket Base (y=22..29, x=1..14)
    c.hline(3, 12, 22, rt[2])
    c.hline(2, 13, 23, cw[4])
    c.set(2, 23, st[2])
    c.set(13, 23, st[1])
    c.hline(2, 9, 24, wh[5])
    c.hline(10, 12, 24, cw[3])
    c.set(1, 24, st[2])
    c.set(13, 24, st[1])
    c.set(14, 24, st[0])

    for y in range(25, 29):
        c.set(1, y, st[1])
        c.hline(2, 5, y, cw[3] if y == 25 else st[4])
        c.set(6, y, st[2])
        c.hline(7, 10, y, st[3])
        c.set(11, y, st[1])
        c.hline(12, 13, y, st[2])
        c.set(14, y, st[0])
    c.hline(1, 14, 25, st[2])
    c.hline(2, 8, 25, cw[2])
    c.hline(2, 13, 29, st[0])

    # Creeping Sky-Moss & Tiny Pink Blossom on Left Base Corner
    c.set(2, 25, ms[4])
    c.set(3, 25, fl[5])
    c.set(1, 26, ms[2])
    c.set(2, 26, fl[4])
    c.set(3, 26, ms[3])
    c.set(4, 26, fl[3])
    c.set(2, 27, fl[3])
    c.set(3, 27, pk[5])
    c.set(4, 27, ms[2])
    c.set(2, 28, ms[1])
    c.set(3, 28, fl[2])

    # Top Finial Crystal & 4px-deep 3/4 Beveled Monolith Crown (y=2..8)
    c.set(7, 2, gl[6])
    c.set(8, 2, gl[4])
    c.set(6, 3, og[4])
    c.set(7, 3, gl[5])
    c.set(8, 3, gl[3])
    c.set(9, 3, ch[3])

    c.hline(5, 10, 4, rt[2])
    c.hline(6, 9, 4, cw[4])
    c.set(7, 4, og[5])
    c.set(8, 4, og[3])

    c.set(4, 5, rt[2])
    c.hline(5, 9, 5, cw[5])
    c.set(10, 5, cw[3])
    c.set(11, 5, rt[1])

    c.set(3, 6, rt[2])
    c.hline(4, 9, 6, cw[5])
    c.hline(10, 11, 6, cw[4])
    c.set(12, 6, rt[1])

    c.set(2, 7, og[4])
    c.set(3, 7, yl[5])
    c.hline(4, 9, 7, wh[6])
    c.hline(10, 11, 7, cw[4])
    c.set(12, 7, og[3])
    c.set(13, 7, ch[2])

    c.set(2, 8, ch[2])
    c.hline(3, 12, 8, rt[1])
    c.set(3, 8, og[4])
    c.set(12, 8, ch[2])
    c.set(13, 8, rt[0])

    # Main Monolith Shaft (y=9..20, x=3..12)
    for y in range(9, 21):
        c.set(3, y, rt[2] if y < 16 else rt[1])
        c.set(4, y, cw[4] if y < 15 else rt[6])
        c.hline(5, 10, y, rt[2])  # dark chiseled recessed rune tablet face
        c.set(11, y, rt[3])
        c.set(12, y, rt[0])
    # Stone tablet frame border inside shaft
    c.hline(5, 10, 9, rt[4])
    c.hline(5, 10, 20, rt[5])

    # Subtle weathered stone chip on right edge (y=14..15)
    c.set(12, 14, TRANSPARENT)
    c.set(11, 14, rt[1])
    c.set(12, 15, rt[3])

    # Upper Luminous Winged Celestial Diamond-Eye Sigil (y=10..14)
    c.set(7, 10, gl[6])
    c.set(8, 10, gl[4])
    c.set(6, 11, gl[4])
    c.set(7, 11, gl[5])
    c.set(8, 11, gl[5])
    c.set(9, 11, gl[3])

    c.set(5, 12, gl[5])
    c.set(6, 12, gl[5])
    c.set(7, 12, wh[6])  # radiant eye core
    c.set(8, 12, gl[6])
    c.set(9, 12, gl[4])
    c.set(10, 12, gl[3])

    c.set(6, 13, gl[3])
    c.set(7, 13, gl[5])
    c.set(8, 13, gl[4])
    c.set(9, 13, rt[1])
    c.set(7, 14, gl[4])
    c.set(8, 14, gl[3])

    # Thin gilded brass divider bar (y=15)
    c.set(5, 15, og[5])
    c.set(6, 15, og[4])
    c.set(7, 15, yl[5])
    c.set(8, 15, og[4])
    c.set(9, 15, og[3])
    c.set(10, 15, ch[2])

    # Clean Connected Celestial Rune Script Lines (y=16..19 — legible connected strokes, zero checkerboard!)
    # Left glyph & right glyph
    for rx, ry, rcol in [
        (5, 16, gl[6]), (6, 16, gl[5]), (8, 16, gl[5]), (9, 16, gl[4]), (10, 16, gl[4]),
        (6, 17, gl[4]),                 (9, 17, gl[5]),
        (5, 18, gl[5]), (6, 18, gl[4]), (8, 18, gl[4]), (9, 18, gl[4]),
        (5, 19, gl[4]),                 (10, 19, gl[3]),
    ]:
        c.set(rx, ry, rcol)

    # Gilded Brass Collar Band clasping base of monolith into socket (y=21..22)
    c.set(3, 21, ch[2])
    c.set(4, 21, yl[5])
    c.hline(5, 8, 21, og[4])
    c.hline(9, 11, 21, og[3])
    c.set(12, 21, ch[1])

    c.set(3, 22, ch[1])
    c.hline(4, 8, 22, ch[3])
    c.hline(9, 11, 22, ch[2])
    c.set(12, 22, rt[0])

    c.save("si-stele")


# ============================================================================
# 3. si-stool (16x16) — 나무 걸상
# ============================================================================
def build_si_stool() -> None:
    c = Canvas(16, 16)
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    ink = R["ink"]

    # Grounded contact shadow (y=13..14, leaving open air between legs at y=9..12!)
    c.hline(4, 13, 13, ink[0])
    c.hline(3, 14, 14, ink[0])

    # Rear legs (recessed higher & darker for 3/4 depth: y=9..12, open air at x=6..9!)
    c.vline(5, 9, 11, wd[2])
    c.set(5, 12, dw[1])
    c.vline(10, 9, 11, wd[1])
    c.set(10, 12, dw[0])

    # Crisp thin wooden cross-stretcher rung at y=11 ONLY (open transparent air at y=9..10 & y=12!)
    c.hline(4, 7, 11, ch[4])
    c.hline(8, 11, 11, ch[2])

    # Front-left leg (x=3..4, y=9..13) & Front-right leg (x=11..12, y=9..13)
    for y in range(9, 14):
        c.set(2, y, dw[1])
        c.set(3, y, ch[5] if y < 13 else yl[5])  # brass foot ferrule at y=13
        c.set(4, y, ch[3] if y < 13 else og[4])
        c.set(11, y, ch[4] if y < 13 else og[4])
        c.set(12, y, ch[2] if y < 13 else ch[3])
        c.set(13, y, dw[0])
    c.hline(3, 4, 14, dw[1])
    c.hline(11, 12, 14, dw[0])

    # Chamfered-Octagonal Thick Wooden Seat: 5px deep 3/4 Top Plane (y=2..6, x=2..13)
    c.hline(4, 11, 1, wd[2])

    c.set(3, 2, wd[2])
    c.hline(4, 9, 2, ch[6])
    c.hline(10, 11, 2, ch[5])
    c.set(12, 2, wd[1])

    c.set(2, 3, wd[2])
    c.hline(3, 10, 3, ch[6])
    c.hline(11, 12, 3, ch[5])
    c.set(4, 3, yl[5])
    c.set(11, 3, og[4])
    c.set(13, 3, wd[1])

    c.set(2, 4, wd[2])
    c.hline(3, 12, 4, ch[5])
    c.set(3, 4, ch[6])
    c.set(7, 4, gl[5])
    c.set(8, 4, og[4])
    c.set(13, 4, dw[1])

    c.set(2, 5, wd[2])
    c.hline(3, 10, 5, ch[6])
    c.hline(11, 12, 5, ch[5])
    c.set(4, 5, og[4])
    c.set(11, 5, ch[4])
    c.set(13, 5, dw[1])

    # Row y=6 (top plane row 5 — bright front-top bevel arris!)
    c.set(3, 6, wd[2])
    c.hline(4, 9, 6, ch[7])
    c.hline(10, 11, 6, ch[6])
    c.set(12, 6, dw[1])

    # Seat vertical front thickness & under-eave shadow (y=7..8)
    c.set(2, 7, dw[1])
    c.set(3, 7, ch[5])
    c.hline(4, 9, 7, ch[4])
    c.hline(10, 11, 7, ch[3])
    c.set(12, 7, ch[2])
    c.set(13, 7, dw[0])

    c.set(3, 8, dw[1])
    c.hline(4, 11, 8, dw[2])
    c.set(7, 8, og[4])
    c.set(12, 8, dw[0])

    c.save("si-stool")


# ============================================================================
# 4. si-table (32x16) — 네모 탁자
# ============================================================================
def build_si_table() -> None:
    c = Canvas(32, 16)
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    og = R["orange"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    wh = R["white"]
    gl = R["glass"]
    ink = R["ink"]

    # Grounded contact shadow on floor (y=13..15, open air at y=11..12 under apron!)
    c.hline(3, 30, 13, ink[0])
    c.hline(2, 30, 14, ink[0])
    c.hline(4, 29, 15, ink[0])

    # Rear legs peeking in 3/4 depth (shorter, darker: y=11..12)
    for rx in (6, 7):
        c.vline(rx, 11, 12, wd[2] if rx == 6 else dw[1])
    for rx in (24, 25):
        c.vline(rx, 11, 12, wd[2] if rx == 24 else dw[0])

    # Strictly Vertical Outer Edges (x=1..30) — ZERO trapezoid!
    # 7px-deep Rectangular 3/4 Tabletop (y=1..7)
    c.hline(2, 29, 0, wd[2])
    for y in range(1, 8):
        c.set(1, y, wd[2] if y < 5 else dw[1])
        c.set(30, y, dw[1] if y < 5 else dw[0])
        base = ch[6] if y in (1, 2, 4, 6) else ch[5]
        for x in range(2, 30):
            col = base
            if x >= 24 and base == ch[6]:
                col = ch[5]
            elif x >= 26 and base == ch[5]:
                col = ch[4]
            c.set(x, y, col)

    # Subtle horizontal wood plank grooves & staggered grain highlights on tabletop
    for x in range(3, 29):
        if x not in range(12, 20):
            c.set(x, 3, ch[4] if x < 22 else ch[3])
            c.set(x, 5, ch[4] if x < 20 else ch[3])
    c.set(7, 2, ch[7])
    c.set(8, 2, ch[7])
    c.set(22, 4, ch[4])
    c.set(6, 6, ch[7])

    # Bright front-top edge arris across y=7
    c.hline(2, 23, 7, ch[7])
    c.hline(24, 29, 7, ch[6])

    # Gilded Brass Corner L-Brackets on Tabletop
    for bx, by in [(2, 1), (3, 1), (2, 2), (28, 1), (29, 1), (29, 2),
                   (2, 6), (2, 7), (3, 7), (29, 6), (28, 7), (29, 7)]:
        c.set(bx, by, yl[5] if bx < 16 else og[4])

    # Tabletop Front Bevel Rim (y=8), Overhang Eave Shadow (y=9), Carved Apron (y=10)
    c.set(1, 8, dw[1])
    c.hline(2, 21, 8, ch[4])
    c.hline(22, 29, 8, ch[3])
    c.set(2, 8, og[4])
    c.set(29, 8, og[3])
    c.set(30, 8, dw[0])

    c.set(2, 9, dw[1])
    c.hline(3, 28, 9, dw[2])
    c.set(29, 9, dw[0])

    c.set(2, 10, dw[1])
    c.hline(3, 20, 10, ch[3])
    c.hline(21, 28, 10, ch[2])
    c.set(29, 10, dw[0])
    # Brass apron drawer pulls on left and right bays
    c.set(8, 10, yl[5])
    c.set(9, 10, og[4])
    c.set(22, 10, og[4])
    c.set(23, 10, ch[3])

    # Front Legs (Front-left x=2..4, Front-right x=27..29, y=10..14) with open air between!
    for y in range(10, 14):
        c.set(1, y, dw[1])
        c.set(2, y, ch[5] if y < 13 else yl[5])
        c.set(3, y, ch[4] if y < 13 else og[4])
        c.set(4, y, dw[1])

        c.set(27, y, ch[4] if y < 13 else og[4])
        c.set(28, y, ch[2] if y < 13 else ch[3])
        c.set(29, y, dw[1])
        c.set(30, y, dw[0])
    c.hline(2, 4, 14, dw[1])
    c.hline(27, 29, 14, dw[0])

    # Celestial Sky-Blue & Gold Embroidered Table Runner (x=12..19)
    for y in range(1, 8):
        c.set(12, y, og[5] if y < 7 else yl[5])
        c.set(13, y, bl[5])
        c.hline(14, 16, y, bl[4])
        c.hline(17, 18, y, bl[3])
        c.set(19, y, og[4] if y < 7 else og[5])
    c.set(15, 2, wh[6])
    c.set(16, 2, gl[5])
    c.set(14, 3, gl[5])
    c.set(15, 3, yl[5])
    c.set(16, 3, og[5])
    c.set(17, 3, gl[4])
    c.set(15, 4, gl[5])
    c.set(16, 4, wh[5])
    c.hline(13, 16, 7, bl[5])
    c.hline(17, 18, 7, bl[4])

    # Vertical hanging banner drop of runner (y=8..12)
    c.set(12, 8, og[4])
    c.hline(13, 16, 8, bl[3])
    c.hline(17, 18, 8, bl[2])
    c.set(19, 8, ch[2])

    c.set(12, 9, dw[1])
    c.hline(13, 18, 9, nv[2])
    c.set(13, 9, bl[2])

    c.set(13, 10, og[4])
    c.hline(14, 17, 10, bl[2])
    c.set(15, 10, yl[5])
    c.set(16, 10, gl[5])
    c.set(18, 10, dw[1])

    c.set(14, 11, og[4])
    c.set(15, 11, bl[2])
    c.set(16, 11, nv[2])
    c.set(17, 11, ch[3])
    c.set(15, 12, yl[5])
    c.set(16, 12, og[4])

    c.save("si-table")


# ============================================================================
# 5. si-table-round (16x16) — 둥근 탁자
# ============================================================================
def build_si_table_round() -> None:
    c = Canvas(16, 16)
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    gl = R["glass"]
    ink = R["ink"]

    # Grounded contact shadow (y=13..15)
    c.hline(4, 13, 13, ink[0])
    c.hline(3, 13, 14, ink[0])
    c.hline(5, 12, 15, ink[0])

    # Turned Central Pedestal & Three Splayed Tripod Feet (y=9..14)
    for y in range(9, 13):
        c.set(6, y, dw[1])
        c.set(7, y, ch[5] if y != 11 else yl[5])
        c.set(8, y, ch[3] if y != 11 else og[4])
        c.set(9, y, dw[0])

    # Left splayed foot
    c.set(5, 11, dw[1])
    c.set(4, 12, dw[1])
    c.set(5, 12, ch[5])
    c.set(6, 12, ch[4])
    c.set(3, 13, dw[1])
    c.set(4, 13, yl[5])
    c.set(5, 13, ch[4])
    c.set(4, 14, dw[1])

    # Right splayed foot
    c.set(10, 11, dw[1])
    c.set(9, 12, ch[3])
    c.set(10, 12, ch[3])
    c.set(11, 12, dw[0])
    c.set(10, 13, ch[2])
    c.set(11, 13, og[4])
    c.set(12, 13, dw[0])
    c.set(11, 14, dw[0])

    # Center-front carved toe
    c.set(7, 13, ch[4])
    c.set(8, 13, dw[1])

    # 7px-deep Elliptical 3/4 Tabletop (y=1..7, x=1..14) + 2px Curved Rim (y=7..9)
    top_spans = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (1, 14),
        5: (1, 14),
        6: (2, 13),
        7: (4, 11),
    }
    rim_spans = {
        6: (1, 14),
        7: (2, 13),
        8: (3, 12),
        9: (5, 10),
    }
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 9:
                c.set(x, y, dw[1] if x < 8 else dw[0])
            elif x < 7:
                c.set(x, y, ch[4])
            elif x < 10:
                c.set(x, y, ch[3])
            else:
                c.set(x, y, ch[2])

    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = x == x0 or x == x1 or y == 1
            if is_edge:
                c.set(x, y, wd[2] if (x + y < 10) else dw[1])
            else:
                is_front_lip = (y == 7) or (y == 6 and (x <= 4 or x >= 11)) or (y == 5 and (x == 2 or x == 13))
                if is_front_lip:
                    c.set(x, y, ch[7] if x <= 10 else ch[6])
                elif x + y <= 11:
                    c.set(x, y, ch[6])
                else:
                    c.set(x, y, ch[5])

    # Inlaid Ivory & Cyan Celestial Compass Star in center of round tabletop
    c.set(7, 3, wh[6])
    c.set(8, 3, og[4])
    c.set(6, 4, yl[5])
    c.set(7, 4, gl[5])
    c.set(8, 4, gl[4])
    c.set(9, 4, og[4])
    c.set(7, 5, og[5])
    c.set(8, 5, wh[5])

    c.save("si-table-round")


# ============================================================================
# 6. si-tallgrass (16x16) — 키 큰 풀
# ============================================================================
def build_si_tallgrass() -> None:
    c = Canvas(16, 16)
    fl = R["foliage"]
    gn = R["green"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]
    ink = R["ink"]

    # Grounded contact shadow under root clump (NO square turf plate!)
    c.hline(3, 13, 13, ink[0])
    c.hline(3, 14, 14, ink[0])
    c.hline(5, 12, 15, ink[0])

    # Dense dark root & rear blade mass (gives rich volume, zero thin comb gaps!)
    for y, x0, x1 in [(12, 3, 12), (11, 3, 12), (10, 4, 12), (9, 4, 11)]:
        c.hline(x0, x1, y, fl[1] if y < 12 else fl[0])

    # Rear arching dark-teal blades at varied natural heights
    back_blades = [
        [(4, 10), (3, 9), (2, 8), (2, 7), (1, 6)],
        [(6, 10), (6, 9), (5, 8), (5, 7), (4, 6), (3, 5)],
        [(9, 10), (10, 9), (10, 8), (11, 7), (11, 6), (12, 5)],
        [(11, 11), (12, 10), (13, 9), (13, 8), (14, 7)],
    ]
    for blade in back_blades:
        for i, (bx, by) in enumerate(blade):
            c.set(bx, by, fl[1] if i < 2 else (fl[2] if i < 4 else tl[2]))

    # Mid & Front Sunlit Arching Sword-Blades (asymmetric heights, 2px base -> 1px curved tip)
    blades_fg = [
        # Left low-arching blade (reaches y=5 -> curves left to x=1, y=6)
        [(4, 13, fl[1]), (4, 12, fl[3]), (3, 11, fl[4]), (3, 10, fl[4]),
         (2, 9, fl[5]), (2, 8, gn[4]), (1, 8, fl[4])],
        # Left-mid blade (reaches y=3 -> curves left to (3,3))
        [(6, 13, fl[1]), (5, 12, fl[3]), (5, 11, fl[4]), (5, 10, gn[3]),
         (5, 9, fl[5]), (4, 8, fl[5]), (4, 7, fl[5]), (4, 6, fl[6]), (3, 5, fl[6]), (3, 4, tl[5])],
        # Tallest hero spire blade (center-right curve up to y=1..2!)
        [(8, 13, fl[1]), (7, 12, fl[3]), (7, 11, gn[3]), (7, 10, gn[4]),
         (8, 9, fl[5]), (8, 8, fl[5]), (8, 7, gn[4]), (8, 6, fl[6]),
         (8, 5, fl[6]), (9, 4, tl[5]), (9, 3, yl[5]), (10, 2, wh[6])],
        # Mid-right blade (curves right to (13,5))
        [(9, 13, fl[0]), (9, 12, fl[2]), (10, 11, fl[3]), (10, 10, fl[4]),
         (11, 9, fl[4]), (11, 8, fl[5]), (12, 7, fl[5]), (12, 6, fl[6]), (13, 6, tl[4])],
        # Short foreground overlap tuft (3/4 front grounding at y=9..13)
        [(6, 13, fl[2]), (6, 12, gn[3]), (6, 11, gn[4]), (7, 13, fl[1]),
         (8, 12, fl[3]), (9, 11, fl[4]), (9, 10, fl[5]),
         (11, 13, fl[0]), (11, 12, fl[2]), (12, 11, fl[3]), (13, 10, fl[4])],
    ]
    for blade in blades_fg:
        for bx, by, bcol in blade:
            c.set(bx, by, bcol)

    # One secondary delicate golden seed-ear on left-mid blade tip (connected smoothly via tl[5])
    c.set(2, 4, yl[5])

    c.save("si-tallgrass")


# ============================================================================
# 7. si-telescope (32x48) — 큰 망원경
# ============================================================================
def build_si_telescope() -> None:
    c = Canvas(32, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    rt = R["rooftile"]
    gl = R["glass"]
    bl = R["blue"]
    nv = R["navy"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    sl = R["steel"]
    ink = R["ink"]

    # 1) Grounded Contact Shadow (y=41..46)
    for y in range(41, 47):
        rx = 11.5 - abs(y - 43.5) * 1.4
        for x in range(int(16.5 - rx), int(16.5 + rx) + 1):
            c.set(x, y, ink[0])

    # 2) Engraved 3/4 Alabaster & Brass Azimuth Ring Plinth (x=5..26, y=36..45)
    cx_b, cy_b = 15.5, 40.0
    for y in range(36, 46):
        for x in range(5, 27):
            dx = (x - cx_b) / 10.5
            dy = (y - cy_b) / 4.0
            d = dx * dx + dy * dy
            dy_up = (y - 1.5 - cy_b) / 4.0
            d_up = dx * dx + dy_up * dy_up
            if d <= 1.0:
                if d >= 0.78:
                    if y >= 42:
                        c.set(x, y, wh[5] if x < 16 else cw[3])
                    elif x + y < 54:
                        c.set(x, y, cw[5])
                    else:
                        c.set(x, y, st[3])
                    if d >= 0.90:
                        c.set(x, y, st[1] if y < 41 else st[2])
                elif d >= 0.54:
                    c.set(x, y, yl[5] if (x + y) % 3 == 0 and x < 18 else (og[4] if x < 17 else ch[3]))
                else:
                    c.set(x, y, nv[2] if (x == 15 or y == 40) else nv[1])
            elif y >= 41 and d_up <= 1.0:
                if d_up >= 0.88 and y >= 44:
                    c.set(x, y, st[0])
                elif x < 14:
                    c.set(x, y, cw[3])
                elif x < 19:
                    c.set(x, y, st[3])
                else:
                    c.set(x, y, st[1])
    c.set(15, 40, yl[5])
    c.set(16, 40, og[4])

    # 3) Rear Mahogany Tripod Leg (recessed behind pier: x=14..16, y=31..38)
    for y in range(31, 39):
        c.set(14, y, dw[1])
        c.set(15, y, wd[2])
        c.set(16, y, wd[1])

    # 4) Central Brass & Fluted Ivory Observatory Pier Column (x=13..18, y=24..38)
    for y in range(24, 39):
        c.set(13, y, dw[1])
        c.set(14, y, wh[5] if 28 <= y <= 35 else yl[5])
        c.set(15, y, cw[4] if 28 <= y <= 35 else og[4])
        c.set(16, y, cw[3] if 28 <= y <= 35 else og[3])
        c.set(17, y, st[2] if 28 <= y <= 35 else ch[2])
        c.set(18, y, st[0])
    for cy_ring in (27, 36):
        c.set(12, cy_ring, ch[2])
        c.set(13, cy_ring, yl[5])
        c.hline(14, 16, cy_ring, og[4])
        c.set(17, cy_ring, ch[3])
        c.set(18, cy_ring, ch[1])

    # 5) Front-Left & Front-Right Splayed Mahogany-and-Brass Tripod Legs
    for step in range(13):
        lx = int(round(7 + step * 6 / 12))
        ly = 42 - step
        c.set(lx - 1, ly, dw[1])
        c.set(lx, ly, yl[5] if step in (0, 1, 7) else ch[5])
        c.set(lx + 1, ly, og[4] if step in (0, 1, 7) else wd[3])
        c.set(lx + 2, ly, dw[1])

        rx = int(round(24 - step * 6 / 12))
        ry = 42 - step
        c.set(rx - 2, ry, dw[1])
        c.set(rx - 1, ry, og[4] if step in (0, 1, 7) else ch[4])
        c.set(rx, ry, ch[3] if step in (0, 1, 7) else wd[2])
        c.set(rx + 1, ry, dw[0])

    # 6) Counterweight Shaft & Polished Brass Counterweight Sphere (x=7..12, y=24..30)
    c.set(12, 24, sl[4])
    c.set(11, 25, sl[5])
    c.set(12, 25, sl[2])
    c.set(10, 26, sl[4])
    for y in range(26, 31):
        for x in range(7, 12):
            dist = math.hypot(x - 9.0, y - 28.0)
            if dist <= 2.35:
                if dist >= 1.85:
                    c.set(x, y, ch[2] if x + y < 37 else dw[1])
                elif x <= 8 and y <= 27:
                    c.set(x, y, yl[5])
                elif x + y <= 37:
                    c.set(x, y, og[4])
                else:
                    c.set(x, y, ch[3])

    # 7) Toothed Brass Altitude Quadrant Gear Arc (x=11..20, y=17..25)
    for deg in range(15, 175, 8):
        rad = math.radians(deg)
        gx = int(round(15.5 + 4.8 * math.cos(rad)))
        gy = int(round(20.5 + 4.2 * math.sin(rad)))
        c.set(gx, gy, yl[5] if deg > 95 else og[4])
        gx2 = int(round(15.5 + 3.8 * math.cos(rad)))
        gy2 = int(round(20.5 + 3.3 * math.sin(rad)))
        c.set(gx2, gy2, ch[2])

    # 8) Main Tapered Cylindrical Refracting Optical Tube
    # Axis from Objective Center (7.5, 9.5) -> Rear Focuser Cell (23.0, 22.0)
    ax0, ay0 = 7.5, 9.5
    ax1, ay1 = 23.0, 22.0
    vx, vy = ax1 - ax0, ay1 - ay0
    vlen2 = vx * vx + vy * vy
    vlen = math.sqrt(vlen2)
    nx, ny = vy / vlen, -vx / vlen  # points upper-right

    for y in range(3, 27):
        for x in range(2, 28):
            px_v, py_v = x - ax0, y - ay0
            t = (px_v * vx + py_v * vy) / vlen2
            if -0.02 <= t <= 1.02:
                if t < 0.24:
                    rad = 5.0
                elif t < 0.65:
                    rad = 4.2 - (t - 0.24) * 1.1
                else:
                    rad = 3.5 - (t - 0.65) * 1.2
                perp = px_v * nx + py_v * ny
                if abs(perp) <= rad:
                    norm_p = perp / rad
                    is_brass_ring = (
                        (0.21 <= t <= 0.27)
                        or (0.47 <= t <= 0.55)
                        or (0.63 <= t <= 0.68)
                        or (0.93 <= t <= 1.02)
                    )
                    if abs(norm_p) >= 0.83:
                        c.set(x, y, ch[2] if (is_brass_ring and norm_p > 0) else (rt[2] if norm_p > 0 else rt[0]))
                    elif is_brass_ring:
                        if norm_p > 0.35:
                            c.set(x, y, yl[5])
                        elif norm_p > -0.15:
                            c.set(x, y, og[4])
                        elif norm_p > -0.55:
                            c.set(x, y, og[3])
                        else:
                            c.set(x, y, ch[2])
                    else:
                        if norm_p > 0.42:
                            c.set(x, y, wh[6])
                        elif norm_p > 0.05:
                            c.set(x, y, wh[5])
                        elif norm_p > -0.35:
                            c.set(x, y, cw[4])
                        elif norm_p > -0.68:
                            c.set(x, y, cw[2])
                        else:
                            c.set(x, y, rt[2])

    # 9) 3/4 Foreshortened Objective Hood Opening & Gleaming Azure-Cyan Glass Lens
    ux, uy = vx / vlen, vy / vlen
    for y in range(3, 16):
        for x in range(2, 14):
            dx, dy = x - 7.0, y - 9.7
            along = (dx * ux + dy * uy) / 2.6
            across = (dx * nx + dy * ny) / 4.9
            ed = along * along + across * across
            if ed <= 1.08:
                if ed >= 0.68:
                    if across > 0.2 or along < -0.3:
                        c.set(x, y, yl[5] if across > 0.45 else og[4])
                    else:
                        c.set(x, y, ch[3] if across > -0.5 else dw[1])
                else:
                    if -0.55 <= along <= 0.05 and 0.05 <= across <= 0.55:
                        c.set(x, y, wh[6])
                    elif across + along < -0.15:
                        c.set(x, y, gl[5])
                    elif across > 0.15:
                        c.set(x, y, bl[2])
                    else:
                        c.set(x, y, gl[3])
    c.set(6, 7, wh[6])
    c.set(7, 8, gl[6])
    c.set(6, 11, gl[6])

    # 10) Parallel Brass Finder Scope with Crisp Open Gap above Main Barrel!
    # Two mounting stalks bridging gap between main barrel and finder tube
    c.set(15, 10, dw[1])
    c.set(16, 9, og[4])
    c.set(20, 14, dw[1])
    c.set(21, 13, og[4])
    # Slender parallel brass finder tube from (14,6) to (23,13) — clearly separated by open sky gap!
    for step in range(10):
        fx = int(round(14 + step * 9 / 9))
        fy = int(round(6 + step * 7 / 9))
        c.set(fx, fy - 1, yl[5] if step in (0, 4, 9) else og[5])
        c.set(fx, fy, ch[3] if step in (0, 4, 9) else og[3])
    c.set(13, 5, gl[6])  # gleaming cyan finder objective lens
    c.set(13, 6, og[4])

    # 11) Central Brass Cradle Pivot Trunnion on Fork (x=15..17, y=18..22)
    for y in range(18, 23):
        c.set(15, y, yl[5] if y < 21 else og[4])
        c.set(16, y, og[4] if y < 21 else ch[3])
        c.set(17, y, dw[1])
    c.set(15, 19, wh[6])

    # 12) Hand-Pixelled Rear Brass Focuser, Focus Knob & Upturned 90° Eyepiece (x=22..28, y=19..26)
    # Focuser drawtube collar & shaft (x=23..26, y=21..24)
    c.hline(24, 26, 21, yl[5])
    c.hline(24, 26, 22, og[4])
    c.hline(23, 26, 23, ch[3])
    c.hline(23, 26, 24, dw[1])
    # Round brass focus wheel underneath (x=22..23, y=24..25)
    c.set(22, 24, yl[5])
    c.set(23, 24, og[4])
    c.set(22, 25, og[3])
    c.set(23, 25, dw[1])
    # Upturned 90-degree brass star-diagonal eyepiece barrel & cyan ocular lens (x=26..28, y=18..23)
    c.set(26, 20, yl[5])
    c.set(27, 20, og[4])
    c.set(28, 20, dw[1])
    c.set(26, 21, yl[5])
    c.set(27, 21, og[4])
    c.set(28, 21, dw[1])
    c.set(27, 22, ch[3])
    c.set(28, 22, dw[1])
    c.set(26, 19, gl[6])  # bright ocular eyepiece lens
    c.set(27, 19, gl[5])
    c.set(28, 19, ch[2])

    c.save("si-telescope")


# ============================================================================
# Helper for multi-clustered organic leaf tufts (NO smooth radial gradient!)
# ============================================================================
def _hash2d(x: int, y: int, seed: int = 0) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n ^ (n >> 13)) & 0xFFFF


def _leaf_cluster_dist(x: int, y: int, cx: float, cy: float, rx: float, ry: float, seed: int) -> float:
    ang = math.atan2(y - cy, x - cx)
    scallop = (
        0.10 * math.sin(ang * 7.0 + seed * 1.1)
        + 0.07 * math.cos(ang * 13.0 - seed * 0.7)
        + 0.04 * math.sin(ang * 19.0 + seed * 2.3)
    )
    dx = (x - cx) / (rx * (1.0 + scallop))
    dy = (y - cy) / (ry * (1.0 + scallop))
    return math.sqrt(dx * dx + dy * dy)


# ============================================================================
# 8. si-tree-big (48x64) — 큰 활엽수
# ============================================================================
def build_si_tree_big() -> None:
    c = Canvas(48, 64)
    fl = R["foliage"]
    gn = R["green"]
    tl = R["teal"]
    ms = R["moss"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    asph = R["asphalt"]
    ink = R["ink"]

    # 1) 2-Stage Grounded Contact Shadow with serrated grass-edge notches (y=52..62, x=7..41)
    for y in range(52, 63):
        for x in range(7, 42):
            dx = (x - 24.5) / 16.0
            dy = (y - 57.2) / 4.6
            notch = 0.08 * math.sin(x * 1.7 + y * 0.9)
            d = dx * dx + dy * dy + notch
            if d <= 0.76:
                c.set(x, y, ink[0])
            elif d <= 0.98 and (x + y) % 2 == 0:
                c.set(x, y, asph[0])

    # 2) Gnarled Ancient Sky-Wood Trunk, Forked Upper Limbs & Flaring Buttress Roots (y=36..59)
    for y in range(38, 59):
        t = (y - 38) / 20.0
        flare = 0.0 if t < 0.55 else ((t - 0.55) / 0.45) ** 1.7 * 5.2
        x_left = int(round(19.5 - flare - 0.6 * math.sin(y * 0.3)))
        x_right = int(round(27.5 + flare * 1.05))
        for x in range(x_left, x_right + 1):
            if x == x_left:
                c.set(x, y, wd[1])
            elif x == x_right:
                c.set(x, y, dw[0])
            else:
                rel = (x - x_left) / max(1, (x_right - x_left))
                bark_groove = ((x * 3 + y // 2) % 5 == 0) and 0.2 < rel < 0.8
                if y < 42:
                    c.set(x, y, wd[1] if rel < 0.5 else dw[1])
                elif bark_groove:
                    c.set(x, y, wd[2] if rel < 0.55 else wd[1])
                elif rel < 0.25:
                    c.set(x, y, cd[4])
                elif rel < 0.52:
                    c.set(x, y, wd[5] if y < 55 else cd[3])
                elif rel < 0.76:
                    c.set(x, y, wd[3])
                else:
                    c.set(x, y, wd[1])

    for step in range(7):
        c.hline(17 - step // 2, 19 - step // 2, 40 - step, wd[1])
        c.hline(28 + step // 2, 30 + step // 2, 40 - step, dw[1])

    c.hline(14, 16, 58, wd[3])
    c.hline(13, 15, 59, wd[1])
    c.hline(21, 24, 59, wd[2])
    c.hline(31, 34, 58, wd[1])
    c.hline(32, 35, 59, dw[0])
    for mx, my, mc in [
        (18, 52, ms[3]), (19, 53, ms[4]), (18, 53, ms[3]),
        (17, 54, ms[4]), (18, 54, ms[2]), (16, 55, ms[3]),
        (17, 55, ms[2]), (15, 56, ms[2]), (22, 56, ms[2]),
    ]:
        c.set(mx, my, mc)

    # 3) Multi-Layered 9-Dome Broadleaf Crown (pure cohesive lush emerald/mint clusters!)
    boughs = [
        (11.0, 31.5, 9.5, 8.5, 11, -1),
        (36.5, 31.0, 9.5, 8.5, 17, -1),
        (23.5, 34.0, 10.5, 8.2, 23, -1),
        (13.5, 18.0, 10.8, 9.2, 31, 0),
        (34.5, 18.5, 11.0, 9.2, 37, -1),
        (23.8, 10.0, 9.2, 8.5, 43, +1),
        (14.0, 24.5, 10.2, 8.5, 53, +1),
        (32.0, 24.5, 10.0, 8.5, 59, 0),
        (23.0, 20.5, 9.5, 8.0, 67, +1),
    ]

    for cx_l, cy_l, rx_l, ry_l, seed_l, bias in boughs:
        x0 = max(1, int(cx_l - rx_l - 3))
        x1 = min(46, int(cx_l + rx_l + 3))
        y0 = max(1, int(cy_l - ry_l - 3))
        y1 = min(44, int(cy_l + ry_l + 3))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = _leaf_cluster_dist(x, y, cx_l, cy_l, rx_l, ry_l, seed_l)
                if d <= 1.0:
                    cl_x = (x + (y % 2)) // 3
                    cl_y = y // 2
                    tuft = ((_hash2d(cl_x, cl_y, seed_l) % 7) - 3) * 0.06
                    nx = (x - cx_l) / rx_l
                    ny = (y - cy_l) / ry_l
                    lit = (-0.58 * nx - 0.72 * ny) + tuft + bias * 0.14

                    if d >= 0.87:
                        if ny > 0.25 or nx > 0.45:
                            col = fl[0]
                        elif lit > 0.30:
                            col = fl[3]
                        else:
                            col = fl[1]
                    else:
                        if lit > 0.58:
                            col = tl[5] if (cl_x + cl_y) % 3 == 0 else fl[6]
                        elif lit > 0.30:
                            col = fl[5] if (cl_x + cl_y) % 2 == 0 else gn[4]
                        elif lit > 0.04:
                            col = fl[4] if (cl_x ^ cl_y) % 3 != 0 else gn[3]
                        elif lit > -0.24:
                            col = fl[3]
                        elif lit > -0.50:
                            col = fl[2]
                        else:
                            col = fl[1] if ny < 0.45 else fl[0]
                    c.set(x, y, col)

    # Crisp sunlit mint-emerald leaf pads on upper-left bough crowns
    for sx, sy, scol in [
        (20, 4, tl[5]), (21, 4, gn[5]), (22, 5, fl[6]), (18, 6, tl[5]), (19, 6, fl[6]),
        (8, 12, tl[5]), (9, 12, fl[6]), (10, 13, gn[5]), (7, 14, fl[6]), (8, 14, fl[5]),
        (9, 19, tl[5]), (10, 19, gn[5]), (11, 20, fl[6]), (18, 15, tl[5]), (19, 15, gn[5]),
        (20, 16, fl[6]), (28, 13, fl[6]), (29, 13, fl[5]), (27, 19, fl[6]), (28, 19, fl[5]),
    ]:
        c.set(sx, sy, scol)

    c.save("si-tree-big")


# ============================================================================
# 9. si-tree-blossom (32x48) — 꽃나무(분홍)
# ============================================================================
def build_si_tree_blossom() -> None:
    c = Canvas(32, 48)
    pk = R["pink"]
    mp = R["maple"]
    wh = R["white"]
    fl = R["foliage"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    asph = R["asphalt"]
    ink = R["ink"]

    # 1) Grounded Contact Shadow + Fallen Pink Petals (y=40..46, x=5..27)
    for y in range(40, 46):
        for x in range(5, 28):
            dx = (x - 16.5) / 10.5
            dy = (y - 43.0) / 2.8
            d = dx * dx + dy * dy + 0.08 * math.sin(x * 1.9 + y)
            if d <= 0.78:
                c.set(x, y, ink[0])
            elif d <= 1.0 and (x + y) % 2 == 0:
                c.set(x, y, asph[0])

    # 2) Poetic Slightly-Curved Pale Silver-Cedar Trunk & Forked Boughs (y=26..44)
    for y in range(28, 44):
        t = (y - 28) / 15.0
        curve = -0.9 * math.sin(t * math.pi)
        flare = 0.0 if t < 0.6 else ((t - 0.6) / 0.4) ** 1.6 * 3.4
        xl = int(round(13.8 + curve - flare))
        xr = int(round(17.8 + curve + flare))
        for x in range(xl, xr + 1):
            if x == xl:
                c.set(x, y, wd[1])
            elif x == xr:
                c.set(x, y, dw[0])
            else:
                rel = (x - xl) / max(1, xr - xl)
                if y < 31:
                    c.set(x, y, wd[1] if rel < 0.5 else dw[1])
                elif rel < 0.35:
                    c.set(x, y, cd[4])
                elif rel < 0.70:
                    c.set(x, y, cd[3] if (x + y) % 4 != 0 else wd[3])
                else:
                    c.set(x, y, wd[2])
    for step in range(5):
        c.hline(12 - step, 13 - step, 29 - step, wd[1])
        c.hline(18 + step, 19 + step, 29 - step, dw[1])

    # 3) 6 Billowing Celestial Sakura Blossom Clouds (y=2..31, x=1..30)
    clouds = [
        (7.5, 22.5, 6.2, 5.6, 13, -1),
        (24.0, 23.0, 6.2, 5.6, 19, -1),
        (8.5, 13.5, 6.8, 6.0, 29, 0),
        (23.0, 14.0, 6.8, 6.0, 37, -1),
        (15.5, 8.2, 7.2, 6.0, 47, +1),
        (15.5, 18.0, 7.4, 5.8, 61, +1),
    ]

    for cx_l, cy_l, rx_l, ry_l, seed_l, bias in clouds:
        x0 = max(1, int(cx_l - rx_l - 2))
        x1 = min(30, int(cx_l + rx_l + 2))
        y0 = max(1, int(cy_l - ry_l - 2))
        y1 = min(31, int(cy_l + ry_l + 2))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = _leaf_cluster_dist(x, y, cx_l, cy_l, rx_l, ry_l, seed_l)
                if d <= 1.0:
                    cl_x = (x + (y % 2)) // 2
                    cl_y = y // 2
                    tuft = ((_hash2d(cl_x, cl_y, seed_l) % 7) - 3) * 0.06
                    nx = (x - cx_l) / rx_l
                    ny = (y - cy_l) / ry_l
                    lit = (-0.55 * nx - 0.74 * ny) + tuft + bias * 0.14

                    if d >= 0.85:
                        if ny > 0.25 or nx > 0.45:
                            col = mp[0] if ny > 0.55 else pk[0]
                        elif lit > 0.20:
                            col = pk[3]  # soft rose self-outline on sunlit upper-left crown
                        else:
                            col = pk[2] if ny < 0 else pk[1]
                    else:
                        if lit > 0.56:
                            col = wh[6] if (cl_x + cl_y) % 3 == 0 else pk[5]
                        elif lit > 0.26:
                            col = pk[5] if (cl_x + cl_y) % 2 == 0 else pk[4]
                        elif lit > -0.04:
                            col = pk[4] if (cl_x ^ cl_y) % 2 == 0 else pk[3]
                        elif lit > -0.34:
                            col = pk[2]
                        else:
                            col = pk[1] if ny < 0.5 else pk[0]
                    c.set(x, y, col)

    # Peeking Spring-Emerald Leaf Tips tucked between pink blossom clouds
    leaf_peeks = [
        [(10, 6, fl[5]), (11, 6, fl[4])],
        [(4, 17, fl[5]), (5, 17, fl[3]), (4, 18, fl[2])],
        [(26, 17, fl[4]), (27, 17, fl[2])],
        [(12, 24, fl[4]), (13, 24, fl[3]), (12, 25, fl[2])],
        [(19, 24, fl[3]), (20, 24, fl[2])],
        [(22, 8, fl[4]), (23, 9, fl[3])],
    ]
    for grp in leaf_peeks:
        for lx, ly, lcol in grp:
            c.set(lx, ly, lcol)

    # Fallen Pink Blossom Petals resting grounded on the contact shadow (zero mid-air stray dots!)
    for px_f, py_f, pcol in [
        (8, 42, pk[5]), (9, 42, pk[4]),
        (11, 44, pk[4]),
        (21, 42, pk[5]),
        (23, 44, pk[4]), (24, 44, pk[3]),
    ]:
        c.set(px_f, py_f, pcol)

    c.save("si-tree-blossom")


# ============================================================================
# 10. si-tree-pine (32x48) — 바늘잎 나무
# ============================================================================
def build_si_tree_pine() -> None:
    c = Canvas(32, 48)
    fl = R["foliage"]
    md = R["midori"]
    tl = R["teal"]
    wd = R["wood"]
    br = R["brick"]
    ch = R["cha"]
    dw = R["darkwood"]
    asph = R["asphalt"]
    ink = R["ink"]

    # 1) Grounded Contact Shadow (y=40..46, x=5..27)
    for y in range(40, 46):
        for x in range(5, 28):
            dx = (x - 16.5) / 10.5
            dy = (y - 43.0) / 2.7
            d = dx * dx + dy * dy + 0.07 * math.sin(x * 2.1 + y)
            if d <= 0.78:
                c.set(x, y, ink[0])
            elif d <= 1.0 and (x + y) % 2 == 0:
                c.set(x, y, asph[0])

    # 2) Straight Sturdy Reddish-Cedar Trunk & Flared Roots (x=12..19, y=34..44)
    for y in range(34, 44):
        flare = 0 if y < 40 else (y - 39)
        xl = 14 - flare // 2
        xr = 17 + (flare + 1) // 2
        for x in range(xl, xr + 1):
            if x == xl:
                c.set(x, y, dw[1])
            elif x == xr:
                c.set(x, y, dw[0])
            elif y < 37:
                c.set(x, y, wd[1])
            elif x <= 15:
                c.set(x, y, ch[4] if (x + y) % 3 != 0 else br[2])
            else:
                c.set(x, y, wd[2])

    # 3) Conical 5-Tier Alpine Sky-Pine Needle Skirts
    tiers = [
        (26, 37, 6.0, 14.0, 5, 101),
        (19, 29, 4.5, 11.5, 5, 202),
        (13, 22, 3.2, 9.0, 4, 303),
        (7, 15, 1.8, 6.5, 3, 404),
        (2, 9, 0.4, 3.8, 2, 505),
    ]

    cx = 15.5
    for t_idx, (yt, yb, hwt, hwb, n_lobes, seed) in enumerate(tiers):
        if t_idx > 0:
            for y in range(yb - 1, min(38, yb + 3)):
                for x in range(1, 31):
                    rel_x = (x - cx) / max(1.0, hwb)
                    if abs(rel_x) <= 0.92:
                        lobe_wave = 1.6 * math.cos(rel_x * math.pi * n_lobes)
                        if y <= yb + 1 + lobe_wave * 0.5 and c.get(x, y) != TRANSPARENT:
                            c.set(x, y, fl[0])

        for y in range(yt, yb + 2):
            v = (y - yt) / max(1.0, (yb - yt))
            if v < 0:
                continue
            hw = hwt + (hwb - hwt) * min(1.12, v ** 0.88)
            for x in range(1, 31):
                dx = x - cx
                if abs(dx) > hw + 1.2:
                    continue
                u = dx / max(1.0, hw)
                hem_lobe = 1.4 * abs(math.cos(u * math.pi * n_lobes * 0.5)) - 0.6 * (u * u)
                side_jag = ((y + seed) % 3 == 0) * 0.8
                if abs(dx) <= hw + side_jag and y <= yb + hem_lobe:
                    is_outer_edge = (abs(dx) >= hw + side_jag - 1.0) or (y >= yb + hem_lobe - 0.9)
                    fan_ang = math.atan2(y - (yt - 1), dx)
                    rib = math.sin(fan_ang * (8 + n_lobes * 2) + seed)
                    # Clustered 2x2 needle tuft variation to avoid straight diagonal highlight lines
                    tuft = ((_hash2d(x // 2, y // 2, seed) % 5) - 2) * 0.07
                    lit = -0.52 * u - 0.46 * (v - 0.45) + 0.17 * rib + tuft

                    if is_outer_edge:
                        if y >= yb + hem_lobe - 0.9 or u > 0.35:
                            col = fl[0] if u > 0 else md[0]
                        elif lit > 0.25:
                            col = tl[3]
                        else:
                            col = md[1]
                    else:
                        if lit > 0.58:
                            col = tl[5] if (x // 2 + y) % 2 == 0 else tl[4]
                        elif lit > 0.26:
                            col = tl[3] if rib > 0 else md[4]
                        elif lit > -0.02:
                            col = md[3] if rib > -0.2 else tl[2]
                        elif lit > -0.32:
                            col = md[2] if (x ^ y) % 2 == 0 else tl[1]
                        else:
                            col = md[1] if v < 0.82 else fl[0]
                    c.set(x, y, col)

    c.set(15, 1, tl[4])
    c.set(15, 2, tl[5])
    c.set(16, 2, md[2])

    # 4 Warm Brown Pinecones nestled under evergreen bough eaves
    for px_c, py_c in [(11, 15), (19, 21), (9, 28), (21, 29)]:
        c.set(px_c, py_c, ch[4])
        c.set(px_c, py_c + 1, wd[2])
        c.set(px_c + 1, py_c + 1, dw[1])

    c.save("si-tree-pine")


def main() -> None:
    build_si_statue()
    build_si_stele()
    build_si_stool()
    build_si_table()
    build_si_table_round()
    build_si_tallgrass()
    build_si_telescope()
    build_si_tree_big()
    build_si_tree_blossom()
    build_si_tree_pine()
    print(f"Generated 10 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
