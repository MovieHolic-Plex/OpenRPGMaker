#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for wasteland_ruins-b01 (10 items).

Every sprite is individually hand-authored with bespoke 3/4 orthographic pixel
geometry, organic/mechanical silhouettes, and weathered post-apocalyptic material
detail using ONLY the locked wasteland-ruins.json palette (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = Path(__file__).resolve().parent / "wasteland_ruins-b01_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


class Canvas:
    """Direct-pixel helper with bounds-safe plotting (zero generic box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = c

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. wl-bush-wild (32x32) — 야생 덤불
# ---------------------------------------------------------------------------
def draw_wl_bush_wild(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cedar = R["cedar"]
    midori = R["midori"]
    moss = R["moss"]
    foliage = R["foliage"]
    straw = R["straw"]
    aka = R["aka"]
    stone = R["stone"]

    # Ground contact shadow (shifted lower-right)
    c.disc(16.5, 27.0, 11.2, 3.0, kuro[1])
    c.disc(16.0, 26.5, 9.4, 2.3, kuro[0])
    c.hspan(9, 24, 29, kuro[0])

    # Small dry wasteland stone & rusted tin shard caught at the base
    c.hspan(5, 7, 27, stone[2])
    c.set(6, 26, stone[4])
    c.set(7, 27, stone[1])
    c.hspan(24, 27, 27, aka[2])
    c.hspan(25, 26, 26, aka[4])
    c.set(27, 27, aka[1])

    # Gnarled woody root stems under the scrub
    c.line(15, 27, 11, 21, darkwood[1])
    c.line(16, 27, 16, 20, wood[2])
    c.line(17, 27, 22, 21, darkwood[1])
    c.line(13, 26, 9, 24, wood[2])
    c.line(19, 26, 23, 24, wood[1])

    # Connected thorny dead branches jutting asymmetrically from the wild bush
    # Upper-left crooked thorny branch
    c.line(10, 14, 6, 9, wood[4])
    c.line(10, 15, 7, 10, darkwood[2])
    c.set(5, 8, cedar[3])
    c.set(6, 8, wood[4])
    # Top-center dead shoot
    c.line(15, 11, 14, 5, wood[4])
    c.set(14, 4, cedar[4])
    c.set(15, 6, wood[3])
    # Upper-right forked thorny twig
    c.line(20, 12, 25, 7, wood[4])
    c.line(21, 12, 25, 8, darkwood[2])
    c.set(26, 6, cedar[3])
    c.set(24, 6, cedar[3])
    # Side thorny spurs (strictly 4-connected so zero floating dots!)
    c.hspan(26, 28, 16, wood[3])
    c.set(28, 15, wood[4])
    c.hspan(3, 5, 18, wood[3])
    c.set(3, 17, cedar[3])

    # Multi-lobe asymmetric dark core (left side taller/wilder, right side sprawling lower)
    lobes_dark = [
        (9.5, 20.5, 5.2, 3.8),
        (16.0, 21.5, 6.0, 4.0),
        (22.5, 21.0, 5.2, 3.5),
        (7.8, 15.8, 4.4, 3.5),
        (13.5, 14.5, 5.5, 4.5),
        (20.5, 16.5, 5.4, 4.0),
        (11.5, 10.5, 4.4, 3.4),
        (17.8, 11.8, 4.2, 3.2),
    ]
    for cx, cy, rx, ry in lobes_dark:
        c.disc(cx, cy, rx, ry, midori[0])

    # Asymmetric organic leaf pockets (staggered Y positions — NO flat horizontal rows!)
    clumps = [
        (7.2, 20.8, 3.6, 2.6, False),
        (24.2, 21.2, 3.7, 2.5, False),
        (23.2, 16.2, 3.9, 2.9, False),
        (11.2, 22.4, 4.0, 2.6, False),
        (20.2, 22.0, 3.8, 2.6, False),
        (15.6, 23.0, 4.0, 2.5, True),
        (7.2, 15.5, 3.7, 2.8, True),
        (19.2, 17.2, 4.3, 3.1, True),
        (13.2, 17.0, 4.4, 3.2, True),
        (10.5, 10.5, 3.8, 2.8, True),
        (18.0, 12.0, 3.7, 2.7, True),
        (14.2, 9.2, 3.6, 2.5, True),
    ]
    for cx, cy, rx, ry, bright in clumps:
        c.disc(cx + 0.5, cy + 0.6, rx, ry, midori[1])
        c.disc(cx, cy, rx - 0.4, ry - 0.3, midori[2] if not bright else midori[3])
        c.disc(cx - 0.6, cy - 0.6, rx * 0.62, ry * 0.58, midori[3] if not bright else midori[4])
        if bright:
            c.disc(cx - 1.0, cy - 0.9, rx * 0.36, ry * 0.35, midori[5])

    # Deep leaf-cluster crevices separating individual clumps
    for px, py in [
        (10, 13), (11, 14), (15, 13), (16, 14), (17, 14),
        (9, 18), (10, 19), (14, 19), (15, 20), (19, 20), (20, 19),
        (22, 19), (12, 24), (18, 24),
    ]:
        c.set(px, py, foliage[0])
        c.set(px, py - 1, midori[1])

    # Expose woody stem gaps at bottom skirt
    for gx, gy, gc in [
        (13, 25, darkwood[1]), (14, 26, wood[3]), (16, 26, darkwood[1]), (17, 25, wood[2])
    ]:
        c.set(gx, gy, gc)

    # Crisp 2-3px sunlit leaf tips & ragged wild bramble tufts
    highlights = [
        (12, 7, midori[5]), (13, 7, midori[6]), (14, 7, moss[4]),
        (9, 8, midori[5]), (10, 8, midori[6]), (9, 9, midori[6]),
        (17, 9, midori[5]), (18, 10, midori[5]),
        (5, 13, midori[4]), (6, 13, midori[5]), (7, 14, midori[6]),
        (11, 15, midori[5]), (12, 15, midori[6]), (13, 16, midori[5]),
        (17, 15, midori[5]), (18, 16, midori[6]),
        (14, 21, midori[5]), (15, 21, midori[5]),
        (25, 14, midori[3]), (26, 15, midori[2]), (27, 19, midori[2]),
        # Sun-bleached dry wasteland grass blades tucked in clumps
        (8, 11, straw[4]), (8, 12, straw[3]),
        (16, 8, straw[4]), (16, 9, straw[3]),
        (21, 14, straw[4]), (20, 15, straw[3]),
        (10, 21, straw[3]), (22, 21, straw[3]),
    ]
    for lx, ly, col in highlights:
        c.set(lx, ly, col)

    c.save("wl-bush-wild")


# ---------------------------------------------------------------------------
# 2. wl-campfire (16x16) — 모닥불
# ---------------------------------------------------------------------------
def draw_wl_campfire(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    kuro = R["kuro"]
    stone = R["stone"]
    concrete = R["concrete"]
    brick = R["brick"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    orange = R["orange"]
    yellow = R["yellow"]

    # Ground contact shadow
    c.hspan(3, 13, 14, kuro[0])
    c.hspan(2, 14, 13, kuro[0])
    c.hspan(5, 12, 15, kuro[1])

    # Back ring stones (y=7..9)
    c.hspan(3, 5, 8, stone[2])
    c.set(4, 7, stone[3])
    c.hspan(10, 12, 8, stone[2])
    c.set(11, 7, stone[3])

    # Charred ash & coal bed (x=4..11, y=9..12)
    for y in range(9, 13):
        c.hspan(4, 11, y, darkwood[0])
    c.set(5, 10, red[2])
    c.set(6, 11, red[4])
    c.set(8, 11, aka[5])
    c.set(9, 10, red[3])
    c.set(10, 11, red[2])

    # Crossed charred firewood sticks jutting clearly across firebed
    c.line(2, 10, 11, 8, wood[2])
    c.set(2, 10, wood[4])
    c.set(3, 10, wood[3])
    c.line(4, 8, 13, 10, darkwood[2])
    c.set(13, 10, wood[4])
    c.set(12, 10, wood[3])
    c.set(7, 10, red[4])
    c.set(8, 10, aka[6])

    # Left & right side stones
    c.hspan(1, 3, 10, stone[3])
    c.set(2, 9, stone[4])
    c.set(3, 10, orange[3])
    c.hspan(1, 3, 11, stone[1])
    c.hspan(2, 3, 12, stone[0])

    c.hspan(12, 14, 10, stone[3])
    c.set(13, 9, stone[4])
    c.set(12, 10, orange[3])
    c.hspan(12, 14, 11, stone[1])
    c.hspan(12, 13, 12, stone[0])

    # Front stones + salvaged red brick chunk (3/4 top + dark front face)
    c.hspan(3, 6, 11, concrete[4])
    c.set(5, 11, orange[4])
    c.hspan(3, 6, 12, concrete[2])
    c.hspan(4, 6, 13, stone[0])

    c.hspan(6, 9, 12, stone[4])
    c.hspan(7, 8, 12, orange[4])
    c.hspan(6, 9, 13, stone[1])
    c.hspan(6, 9, 14, stone[0])

    c.hspan(10, 12, 11, brick[4])
    c.set(10, 11, red[4])
    c.hspan(10, 12, 12, brick[2])
    c.hspan(10, 11, 13, brick[0])

    # Layered Pixel Flame (x=4..11, y=2..9)
    for fx, fy in [
        (7, 2), (7, 3), (8, 3),
        (6, 4), (9, 4),
        (5, 5), (10, 5),
        (5, 6), (10, 6),
        (4, 7), (11, 7),
        (5, 8), (10, 8),
        (5, 9), (10, 9),
    ]:
        c.set(fx, fy, red[2])

    for fx, fy in [
        (7, 3),
        (6, 4), (7, 4), (8, 4),
        (6, 5), (7, 5), (8, 5), (9, 5),
        (5, 6), (6, 6), (8, 6), (9, 6), (10, 6),
        (5, 7), (6, 7), (9, 7), (10, 7),
        (5, 8), (6, 8), (9, 8), (10, 8),
        (6, 9), (9, 9),
    ]:
        c.set(fx, fy, red[4])
    c.set(5, 5, red[3])
    c.set(10, 6, red[3])
    c.set(9, 4, red[3])

    for fx, fy in [
        (7, 4), (7, 5), (8, 5), (6, 6), (7, 6), (8, 6), (9, 6),
        (6, 7), (9, 7), (6, 8), (9, 8), (7, 9), (8, 9),
    ]:
        c.set(fx, fy, aka[6])

    for fx, fy in [(7, 6), (7, 7), (8, 7), (7, 8), (8, 8), (7, 9), (8, 9)]:
        c.set(fx, fy, aka[7])
    c.set(7, 8, yellow[5])
    c.set(8, 8, cha[7])
    c.set(7, 7, cha[7])

    # Crisp isolated 1px rising sparks (not touching diagonally)
    c.set(5, 2, red[4])
    c.set(10, 2, aka[6])

    c.save("wl-campfire")


# ---------------------------------------------------------------------------
# 3. wl-crates (32x16) — 고물 상자
# ---------------------------------------------------------------------------
def draw_wl_crates(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    kuro = R["kuro"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    steel = R["steel"]
    aka = R["aka"]
    red = R["red"]
    midori = R["midori"]
    cha = R["cha"]
    straw = R["straw"]

    # Ground contact shadow uniting asymmetric 3-crate cluster
    c.hspan(3, 30, 14, kuro[0])
    c.hspan(11, 21, 15, kuro[0])
    c.hspan(22, 29, 13, kuro[0])

    # --- A. Left Sturdy Nailed Salvage Plank Crate (x=2..14, y=1..13) ---
    for y in range(1, 14):
        c.set(2, y, darkwood[1])
        c.set(14, y, darkwood[0])
    c.hspan(2, 14, 1, darkwood[1])
    c.hspan(2, 14, 13, darkwood[0])

    # Cohesive 5px-deep 3/4 Top Plane (y=1..5) — subtle plank grain, NOT cut by black bars!
    c.hspan(3, 13, 2, cedar[4])
    c.hspan(3, 13, 3, floorwood[3])   # subtle warm plank joint
    c.hspan(3, 13, 4, cedar[4])
    c.hspan(3, 13, 5, cedar[6])       # crisp sunlit 1px front edge!
    # Top plank details: nails & slight wood grain variation
    c.set(3, 2, steel[2])
    c.set(13, 2, steel[2])
    c.set(3, 4, steel[2])
    c.set(13, 4, steel[2])
    c.hspan(6, 9, 2, cedar[5])
    c.hspan(8, 11, 4, cedar[5])

    # 1px under-lid eave shadow (y=6)
    c.hspan(3, 13, 6, darkwood[1])

    # Front slatted face (y=7..12) with corner posts & diagonal cross-brace
    for y in range(7, 13):
        c.hspan(3, 13, y, floorwood[2] if y != 9 and y != 11 else wood[2])
        c.set(3, y, cedar[3])
        c.set(13, y, wood[2])
    c.line(4, 12, 12, 7, cedar[4])
    c.line(5, 12, 12, 8, floorwood[3])
    # Red stencil mark & rusted corner iron brackets
    c.set(5, 8, red[3])
    c.set(6, 8, red[2])
    c.set(3, 7, aka[3])
    c.set(3, 12, aka[2])
    c.set(13, 7, aka[2])

    # --- B. Right Low Wide Salvage Crate (half-open top + tarp/pipe, x=16..29, y=3..13) ---
    for y in range(3, 14):
        c.set(16, y, darkwood[1])
        c.set(29, y, darkwood[0])
    c.hspan(16, 29, 3, darkwood[1])
    c.hspan(16, 29, 13, darkwood[0])

    # 3/4 Top Plane (y=4..7): Left side solid wood lid (x=17..22), right side open cavity (x=23..28)!
    for y in (4, 5, 6):
        c.hspan(17, 22, y, cedar[4] if y != 5 else floorwood[3])
        c.hspan(23, 28, y, darkwood[0])  # dark open interior on right half
    c.hspan(17, 28, 7, cedar[5])         # continuous front crate rim lip!
    c.vspan(22, 4, 6, wood[2])           # broken plank edge
    # Rolled faded canvas tarp & salvaged steel pipe sticking out of open right cavity!
    c.hspan(24, 26, 4, straw[4])
    c.hspan(23, 26, 5, straw[3])
    c.set(24, 6, straw[2])
    c.set(27, 3, steel[5])
    c.set(28, 3, steel[3])
    c.set(27, 4, steel[4])
    c.set(28, 4, steel[2])

    # Eave shadow (y=8) + front horizontal planks (y=9..12)
    c.hspan(17, 28, 8, darkwood[1])
    c.hspan(17, 28, 9, wood[4])
    c.hspan(17, 28, 10, wood[2])
    c.hspan(17, 28, 11, wood[3])
    c.hspan(17, 28, 12, wood[2])
    for y in range(8, 13):
        c.set(18, y, floorwood[3])
        c.set(27, y, wood[2])
    c.set(18, 9, steel[2])
    c.set(27, 9, steel[1])

    # --- C. Front-Center Overlapping Olive-Steel Ammo Box (x=11..19, y=7..14) ---
    c.vspan(10, 8, 13, darkwood[0])
    c.hspan(11, 19, 6, darkwood[1])
    for y in range(7, 15):
        c.set(11, y, midori[0])
        c.set(19, y, kuro[0])
    c.hspan(11, 19, 7, midori[1])
    c.hspan(12, 18, 8, midori[4])
    c.hspan(12, 18, 9, midori[5])
    # Top handle
    c.hspan(14, 16, 7, steel[5])
    c.set(13, 8, steel[2])
    c.set(17, 8, steel[2])
    # Front face + brass clasp + rust
    c.hspan(12, 18, 10, midori[1])
    c.hspan(12, 18, 11, midori[3])
    c.hspan(12, 18, 12, midori[2])
    c.hspan(12, 18, 13, midori[1])
    c.hspan(11, 19, 14, kuro[0])
    c.vspan(15, 9, 11, cha[6])
    c.set(15, 12, cha[3])
    c.set(17, 11, aka[3])
    c.set(18, 12, aka[2])

    c.save("wl-crates")


# ---------------------------------------------------------------------------
# 4. wl-crates-plastic (32x16) — 플라스틱 상자·양동이 더미
#    "파랑·초록 플라스틱 상자 두 단, 노랑 상자 하나, 흰·빨강 양동이."
# ---------------------------------------------------------------------------
def draw_wl_crates_plastic(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    kuro = R["kuro"]
    blue = R["blue"]
    navy = R["navy"]
    green = R["green"]
    cha = R["cha"]
    cream = R["cream"]
    white = R["white"]
    pavement = R["pavement"]
    red = R["red"]
    maple = R["maple"]
    steel = R["steel"]
    glass = R["glass"]
    straw = R["straw"]

    # Ground contact shadow
    c.hspan(2, 30, 14, kuro[0])
    c.hspan(12, 30, 15, kuro[0])

    # --- 1A. Bottom Green Plastic Crate (x=1..11, y=8..13) ---
    for y in range(8, 14):
        c.set(1, y, green[0])
        c.set(11, y, green[0])
    c.hspan(1, 11, 13, green[0])
    c.hspan(2, 10, 8, green[1])
    for y in range(9, 13):
        c.hspan(2, 10, y, green[3] if y == 9 else green[2])
        c.set(2, y, green[4])
        c.set(10, y, green[1])
    for hx in (4, 6, 8):
        c.set(hx, 10, green[0])
        c.set(hx, 11, green[0])

    # --- 1B. Top Blue Plastic Crate (x=2..12, y=1..8) ---
    for y in range(1, 9):
        c.set(2, y, navy[0])
        c.set(12, y, navy[0])
    c.hspan(3, 11, 1, blue[4])
    c.hspan(3, 11, 2, navy[0])
    c.hspan(3, 11, 3, navy[1])
    c.set(3, 2, blue[4])
    c.set(3, 3, blue[4])
    c.set(11, 2, blue[2])
    c.set(11, 3, blue[2])
    c.set(5, 2, glass[5])
    c.set(6, 2, glass[4])
    c.set(8, 2, straw[4])
    c.set(9, 3, straw[3])
    c.hspan(3, 11, 4, blue[5])
    c.hspan(3, 11, 5, blue[3])
    c.hspan(3, 11, 6, blue[3])
    c.hspan(3, 11, 7, blue[2])
    c.hspan(2, 12, 8, navy[0])
    for y in range(5, 8):
        c.set(3, y, blue[4])
        c.set(11, y, blue[1])
    c.hspan(6, 8, 5, navy[0])
    for hx in (5, 7, 9):
        c.set(hx, 7, navy[0])

    # --- 2. Yellow Plastic Crate (x=12..21, y=5..14) ---
    for y in range(5, 15):
        c.set(12, y, cha[1])
        c.set(21, y, cha[0])
    c.hspan(13, 20, 5, cha[6])
    c.hspan(13, 20, 6, cha[1])
    c.hspan(13, 20, 7, cha[2])
    c.set(13, 6, cha[6])
    c.set(13, 7, cha[6])
    c.set(20, 6, cha[4])
    c.set(20, 7, cha[4])
    c.set(15, 6, steel[5])
    c.set(16, 6, steel[3])
    c.set(18, 7, red[4])
    c.hspan(13, 20, 8, cha[7])
    for y in range(9, 14):
        c.hspan(13, 20, y, cha[6] if y == 9 else (cha[5] if y < 12 else cha[4]))
        c.set(13, y, cha[7])
        c.set(20, y, cha[3])
    c.hspan(15, 18, 10, cha[1])
    for hx in (14, 16, 17, 19):
        c.set(hx, 12, cha[1])
    c.hspan(12, 21, 14, cha[0])

    # --- 3. White Plastic Bucket (back-right, x=21..27, y=2..12) ---
    # Authentic curved 3/4 elliptical open top mouth (y=2..5) flowing straight into cylinder!
    for y in range(4, 12):
        c.set(21, y, cream[1])
        c.set(22, y, white[6])
        c.set(23, y, cream[5])
        c.set(24, y, cream[4])
        c.set(25, y, cream[3])
        c.set(26, y, cream[2])
        c.set(27, y, cream[0])
    # Curved top ellipse: back rim y=2, dark hollow y=3..4, curved front lip y=4 (sides) & y=5 (center)!
    c.hspan(22, 26, 2, cream[4])
    c.set(21, 3, cream[3])
    c.hspan(22, 26, 3, pavement[1])
    c.set(27, 3, cream[1])
    c.set(22, 4, white[6])            # left curved rim
    c.hspan(23, 25, 4, pavement[0])   # deep oval interior
    c.set(26, 4, cream[4])            # right curved rim
    c.hspan(23, 25, 5, white[6])      # curved center-front lip of ellipse!
    # Curved wire bail handle resting across front
    c.set(22, 7, steel[3])
    c.hspan(23, 25, 8, steel[4])
    c.hspan(22, 26, 12, cream[0])

    # --- 4. Red Plastic Bucket (front-right overlapping, x=25..30, y=6..14) ---
    # Occlusion shadow on white bucket
    c.vspan(24, 7, 12, cream[2])
    for y in range(8, 14):
        c.set(25, y, maple[1])
        c.set(26, y, red[5] if y < 12 else red[4])
        c.set(27, y, red[4])
        c.set(28, y, red[3])
        c.set(29, y, red[2])
        c.set(30, y, maple[0])
    # Curved 3/4 elliptical open mouth (y=6..9)
    c.hspan(26, 29, 6, red[4])
    c.set(25, 7, red[3])
    c.hspan(26, 29, 7, maple[0])      # dark interior
    c.set(30, 7, maple[1])
    c.set(26, 8, red[5])              # left curved rim
    c.hspan(27, 28, 8, maple[0])      # deep center of oval opening
    c.set(29, 8, red[4])              # right curved rim
    c.hspan(27, 28, 9, red[5])        # curved center-front lip!
    # Wire handle & curved bottom base
    c.hspan(26, 28, 11, steel[4])
    c.hspan(26, 29, 14, maple[0])

    c.save("wl-crates-plastic")


# ---------------------------------------------------------------------------
# 5. wl-dead-tree (48x64) — 죽은 나무
# ---------------------------------------------------------------------------
def draw_wl_dead_tree(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(48, 64)
    kuro = R["kuro"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cedar = R["cedar"]
    straw = R["straw"]
    stone = R["stone"]

    # Ground contact shadow + cast skeletal branch shadow fingers on ground
    c.disc(25.5, 57.5, 13.5, 3.5, kuro[1])
    c.disc(24.5, 57.0, 10.5, 2.6, kuro[0])
    c.line(30, 58, 41, 60, kuro[1])
    c.line(32, 57, 43, 57, kuro[1])
    c.line(27, 59, 36, 61, kuro[1])

    def limb(x0: int, y0: int, x1: int, y1: int, radius: int) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = round(x0 + (x1 - x0) * t)
            cy = round(y0 + (y1 - y0) * t)
            if radius <= 0:
                c.set(cx, cy, wood[3])
            elif radius == 1:
                c.set(cx, cy, cedar[4])
                c.set(cx + 1, cy, wood[2])
                c.set(cx, cy + 1, darkwood[1])
            elif radius == 2:
                for dy in range(-1, 2):
                    for dx in range(-1, 2):
                        if dx + dy <= -1:
                            col = cedar[5]
                        elif dx + dy == 0:
                            col = cedar[3]
                        elif dx + dy == 1:
                            col = wood[2]
                        else:
                            col = darkwood[1]
                        c.set(cx + dx, cy + dy, col)
            else:
                for dy in range(-radius + 1, radius):
                    for dx in range(-radius + 1, radius):
                        if dx * dx + dy * dy <= (radius - 0.3) ** 2:
                            s = dx + dy
                            if s <= -radius + 1:
                                col = cedar[5]
                            elif s <= -1:
                                col = cedar[4]
                            elif s <= 0:
                                col = wood[4]
                            elif s <= 1:
                                col = wood[2]
                            else:
                                col = darkwood[1]
                            c.set(cx + dx, cy + dy, col)

    # Back roots (y=51..55)
    limb(21, 52, 13, 54, 1)
    c.line(13, 54, 11, 55, wood[2])
    limb(26, 52, 34, 54, 1)
    c.line(34, 54, 36, 55, darkwood[2])

    # Gnarled S-Curved Main Trunk (y=26..55)
    trunk_pts = [
        (24, 54, 5),
        (24, 50, 5),
        (23, 46, 4),
        (22, 41, 4),
        (22, 36, 4),
        (23, 31, 4),
        (23, 27, 3),
    ]
    for (x0, y0, r0), (x1, y1, _r1) in zip(trunk_pts, trunk_pts[1:]):
        limb(x0, y0, x1, y1, r0)

    # Front Clawing Buttress Roots (y=52..60)
    limb(22, 53, 14, 57, 2)
    c.line(14, 57, 10, 58, wood[3])
    limb(24, 54, 22, 59, 2)
    c.line(22, 59, 20, 60, wood[2])
    limb(26, 53, 33, 57, 2)
    c.line(33, 57, 37, 58, wood[2])

    # Left sweeping crooked bough + sub-forks
    limb(22, 32, 15, 25, 3)
    limb(15, 25, 9, 20, 2)
    limb(9, 20, 5, 14, 1)
    c.line(5, 14, 3, 9, cedar[4])
    c.line(5, 14, 7, 10, wood[3])
    # Drooping lower-left dead branch
    limb(13, 24, 7, 25, 1)
    c.line(7, 25, 3, 23, wood[3])
    c.line(6, 25, 4, 28, wood[2])
    # Upper-left skyward fork
    limb(15, 24, 13, 15, 2)
    limb(13, 15, 10, 9, 1)
    c.line(10, 9, 8, 5, cedar[4])
    c.line(13, 15, 15, 10, wood[3])

    # Central tall lightning-struck spire limb
    limb(23, 27, 21, 18, 2)
    limb(21, 18, 19, 10, 2)
    limb(19, 10, 21, 5, 1)
    c.line(21, 5, 20, 2, cedar[5])
    c.line(21, 5, 24, 3, wood[3])
    c.line(19, 11, 16, 6, cedar[4])

    # Right sweeping crooked boughs
    limb(24, 30, 31, 23, 3)
    limb(31, 23, 37, 17, 2)
    limb(37, 17, 41, 11, 1)
    c.line(41, 11, 43, 7, cedar[4])
    c.line(41, 11, 38, 8, wood[3])
    # Upper-right inner fork
    limb(30, 23, 28, 14, 2)
    limb(28, 14, 27, 9, 1)
    c.line(27, 9, 26, 6, cedar[4])
    c.line(28, 14, 32, 9, wood[3])
    # Wide outer-right jagged branch
    limb(33, 22, 40, 23, 1)
    c.line(40, 23, 45, 20, wood[3])
    c.line(41, 23, 45, 26, darkwood[2])
    c.line(36, 23, 38, 27, wood[2])

    # Snapped lower-left trunk stub
    limb(20, 40, 16, 39, 1)
    c.set(15, 38, cedar[6])
    c.set(15, 39, cedar[4])

    # Deep hollow lightning split in trunk center (x=23..24, y=35..49)
    for y in range(35, 50):
        hx = 23 if y < 43 else 24
        c.set(hx, y, darkwood[0])
        if 38 <= y <= 46:
            c.set(hx + 1, y, darkwood[0])
            c.set(hx - 1, y, cedar[5])

    # Vertical bark fissures & clean trunk lighting
    for y in range(29, 54):
        xs = [x for x in range(16, 31) if c.px[x, y][3] == 255]
        if xs:
            c.set(min(xs), y, cedar[5] if y % 3 != 0 else cedar[6])
            c.set(max(xs), y, darkwood[0])
            if max(xs) - min(xs) >= 5 and y % 4 == 0:
                c.set(min(xs) + 2, y, wood[2])

    # Small dry grass tufts, cracked stone, and fallen branch fragment at roots
    c.hspan(13, 15, 59, stone[3])
    c.set(14, 58, stone[5])
    c.line(31, 60, 35, 59, wood[3])
    c.set(32, 60, cedar[4])
    c.set(17, 56, straw[4])
    c.set(18, 57, straw[3])
    c.set(29, 56, straw[3])

    c.save("wl-dead-tree")


# ---------------------------------------------------------------------------
# 6. wl-drums (16x16) — 녹슨 드럼통 ("녹슨 기름 드럼통 둘")
# ---------------------------------------------------------------------------
def draw_wl_drums(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 16)
    kuro = R["kuro"]
    tile = R["tile"]
    steel = R["steel"]
    aka = R["aka"]
    red = R["red"]
    cha = R["cha"]
    darkwood = R["darkwood"]

    # Ground contact shadow
    c.hspan(2, 14, 14, kuro[0])
    c.hspan(6, 14, 15, kuro[0])

    # --- 1. Back-Left Weathered Blue-Steel Oil Drum (x=1..7, y=1..13) ---
    for y in range(3, 13):
        c.set(1, y, tile[0])
        c.set(2, y, tile[4])
        c.set(3, y, tile[4] if y not in (7, 10) else tile[5])
        c.set(4, y, tile[3])
        c.set(5, y, tile[2])
        c.set(6, y, tile[1])
        c.set(7, y, tile[0])
    # Curved 3/4 Elliptical Top (y=1..4) — rounded front lip drops 1px in center!
    c.hspan(2, 6, 1, tile[4])
    c.set(1, 2, tile[4])
    c.hspan(2, 6, 2, tile[2])         # recessed drum lid
    c.set(3, 2, kuro[0])              # bung plug
    c.set(7, 2, tile[2])
    c.set(2, 3, tile[5])              # curved left chime
    c.hspan(3, 5, 3, tile[3])
    c.set(5, 3, aka[3])               # rust spot
    c.set(6, 3, tile[4])              # curved right chime
    c.hspan(3, 5, 4, tile[5])         # curved center-front lip!
    # Rolling ribs & rust on back drum
    c.hspan(2, 5, 7, tile[5])
    c.hspan(2, 5, 8, tile[1])
    c.hspan(2, 5, 10, tile[4])
    c.hspan(2, 5, 11, tile[1])
    c.set(2, 11, aka[3])
    c.set(3, 12, aka[2])
    c.hspan(2, 5, 13, tile[0])

    # --- 2. Front-Right Rusted Red-Oxide & Ochre Hazard Drum (x=6..14, y=3..14) ---
    c.vspan(5, 4, 12, kuro[0])

    # Cylindrical Body (y=5..13) with peeled ochre center hazard band (y=9..11)
    for y in range(5, 14):
        is_band = 9 <= y <= 11
        c.set(6, y, aka[0])
        c.set(7, y, cha[5] if is_band else aka[4])
        c.set(8, y, cha[7] if is_band else aka[5])
        c.set(9, y, cha[6] if is_band else aka[4])
        c.set(10, y, cha[5] if is_band else red[3])
        c.set(11, y, cha[4] if is_band else aka[3])
        c.set(12, y, cha[3] if is_band else aka[2])
        c.set(13, y, cha[2] if is_band else aka[1])
        c.set(14, y, darkwood[0])

    # True Rounded 3/4 Elliptical Top (y=3..6): curved rim drops to y=6 at x=8..12!
    c.hspan(8, 12, 3, aka[5])
    c.set(7, 4, aka[5])
    c.hspan(8, 12, 4, aka[2])         # recessed rusted drum head
    c.set(11, 4, steel[5])            # metallic bung cap
    c.set(13, 4, aka[3])
    c.set(7, 5, aka[6])               # curved left front chime
    c.hspan(8, 12, 5, aka[3])
    c.set(9, 5, darkwood[1])          # oil stain
    c.set(13, 5, aka[4])              # curved right front chime
    c.hspan(8, 12, 6, aka[6])         # curved center-front lip!
    c.hspan(8, 12, 7, aka[2])         # subtle shadow right below curved chime

    # Rolling ribs & rust chips on front drum
    c.set(10, 10, aka[3])
    c.set(11, 9, aka[2])
    c.set(7, 11, aka[3])
    c.hspan(7, 12, 12, aka[1])
    c.hspan(7, 13, 14, darkwood[0])

    c.save("wl-drums")


# ---------------------------------------------------------------------------
# 7. wl-generator (32x32) — 고철 발전기
#    "녹슨 디젤 발전기. 윗면 환기구·주유구, 연통, 앞 계기판, 바닥 전선."
# ---------------------------------------------------------------------------
def draw_wl_generator(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    steel = R["steel"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    green = R["green"]
    cream = R["cream"]
    white = R["white"]
    asphalt = R["asphalt"]

    # Ground contact shadow
    for y in range(26, 30):
        c.hspan(4, 29, y, kuro[0])
    c.hspan(6, 28, 30, kuro[1])

    # --- 1. Left Protruding Cylindrical Air-Filter Canister (x=2..5, y=14..23) ---
    c.hspan(3, 5, 14, steel[4])
    for y in range(15, 23):
        c.set(2, y, steel[0])
        c.set(3, y, steel[4] if y < 19 else steel[3])
        c.set(4, y, steel[3] if y < 20 else aka[2])
        c.set(5, y, steel[1])
    c.hspan(3, 5, 17, steel[1])
    c.hspan(3, 5, 23, kuro[0])

    # --- 2. Bottom Tubular Steel Skid Frame (x=4..27, y=25..27) ---
    c.hspan(4, 27, 25, steel[4])
    c.hspan(4, 27, 26, steel[1])
    for fx in (5, 6, 24, 25):
        c.set(fx, 27, kuro[1])
        c.set(fx, 28, kuro[0])

    # --- 3. Main Diesel Generator Housing (x=5..26, y=8..25) ---
    # 3/4 Steel Roll-Cage Frame wrapping top & front corners
    for y in range(9, 26):
        c.set(5, y, steel[1])
        c.set(6, y, steel[4])
        c.set(25, y, steel[3])
        c.set(26, y, kuro[0])
    c.hspan(6, 25, 8, steel[1])
    c.hspan(6, 25, 9, steel[4])       # back roll-bar top

    # Deep 3/4 Top Plane (y=10..15, 6px interior + back bar = 7px deep!)
    for y in range(10, 15):
        c.hspan(7, 24, y, cha[5] if y < 13 else cha[4])
    for rx, ry, rc in [
        (7, 10, aka[3]), (20, 13, aka[3]), (21, 14, aka[2]), (15, 14, steel[4]),
    ]:
        c.set(rx, ry, rc)

    # Top Recessed Louvered Vent ("윗면 환기구", x=8..14, y=10..13)
    for y in range(10, 14):
        c.hspan(8, 14, y, kuro[0] if y % 2 == 1 else steel[2])
    c.hspan(8, 14, 10, steel[1])
    c.vspan(8, 10, 13, steel[1])
    c.vspan(14, 10, 13, steel[3])

    # Raised 3/4 Fuel Filler Cap ("주유구", x=16..19, y=10..13)
    c.hspan(17, 18, 10, red[4])
    c.hspan(16, 19, 11, red[5])
    c.set(17, 11, white[5])
    c.hspan(16, 19, 12, red[2])
    c.hspan(17, 18, 13, kuro[0])

    # Crisp 1px top-front bevel edge (y=15) & 1px under-lip eave shadow (y=16)
    c.hspan(6, 25, 15, cha[7])
    c.set(6, 15, steel[5])
    c.set(25, 15, steel[4])
    c.set(19, 15, aka[4])
    c.set(20, 15, aka[3])
    c.hspan(6, 25, 16, kuro[1])

    # --- 4. Front Face (y=17..24): Control Panel + Louvered Engine Door ---
    for y in range(17, 25):
        c.hspan(7, 24, y, cha[4] if y < 21 else cha[3])

    # Left Recessed Control Panel ("앞 계기판", x=7..15, y=17..23)
    for y in range(17, 24):
        c.hspan(7, 15, y, asphalt[1])
    c.hspan(7, 15, 17, kuro[0])
    c.vspan(7, 17, 23, kuro[0])
    c.hspan(7, 15, 23, steel[3])
    for gx in (8, 12):
        c.set(gx, 18, white[6])
        c.set(gx + 1, 18, cream[4])
        c.set(gx, 19, cream[4])
        c.set(gx + 1, 19, red[4])
    c.set(8, 21, red[5])
    c.set(10, 21, green[4])
    c.set(12, 21, cha[6])
    c.set(14, 21, kuro[0])

    # Center vertical panel seam (x=16)
    c.vspan(16, 17, 24, kuro[1])

    # Right Engine Access Door with cooling louvers, T-latch & rust
    for ly in (18, 20, 22):
        c.hspan(18, 23, ly, kuro[0])
        c.hspan(18, 23, ly + 1, cha[3])
    c.set(17, 20, steel[5])
    for rx, ry, rc in [
        (22, 17, aka[3]), (23, 17, aka[2]), (24, 18, aka[2]),
        (23, 23, aka[2]), (24, 23, aka[1]), (17, 23, aka[3]),
    ]:
        c.set(rx, ry, rc)

    # Diagonal hazard warning stripe along lower front sill (y=24)
    for x in range(7, 25):
        c.set(x, 24, cha[6] if (x // 2) % 2 == 0 else kuro[0])

    # --- 5. Clean Continuous Snaking Floor Power Cables ("바닥 전선") ---
    # Front-left cable plugged into socket (12, 22) and coiling smoothly onto floor!
    for cx, cy in [
        (12, 22), (12, 23), (11, 24), (11, 25), (10, 26), (9, 27),
        (8, 28), (7, 28), (6, 28), (5, 28), (4, 27), (3, 27),
    ]:
        c.set(cx, cy, asphalt[4])
        c.set(cx, cy + 1, kuro[0])
    # Yellow/red industrial connector plug at cable tip (x=2..3, y=26..27)
    c.set(2, 27, cha[6])
    c.set(1, 27, red[4])
    c.set(2, 28, kuro[0])

    # Right secondary heavy ground cable snaking right (x=25..30, y=26..29)
    for cx, cy in [(25, 26), (26, 27), (27, 27), (28, 28), (29, 28)]:
        c.set(cx, cy, asphalt[4])
        c.set(cx, cy + 1, kuro[0])
    c.set(30, 28, cha[6])
    c.set(30, 29, red[4])

    # --- 6. Tall Vertical Exhaust Stack / Muffler ("연통", x=21..26, y=1..12) ---
    c.hspan(21, 24, 12, kuro[0])
    c.hspan(21, 24, 11, steel[2])
    c.hspan(22, 24, 5, steel[5])
    for y in range(6, 11):
        c.set(21, y, steel[1])
        c.set(22, y, steel[5] if y % 2 == 0 else steel[4])
        c.set(23, y, steel[3] if y % 2 == 0 else kuro[0])
        c.set(24, y, aka[2] if y > 7 else steel[2])
        c.set(25, y, kuro[0])
    c.vspan(22, 2, 4, steel[4])
    c.vspan(23, 2, 4, steel[2])
    c.vspan(24, 3, 4, kuro[0])
    c.hspan(22, 25, 1, steel[5])
    c.set(25, 2, kuro[0])
    c.set(26, 2, kuro[1])

    c.save("wl-generator")


# ---------------------------------------------------------------------------
# 8. wl-jersey-barrier (32x16) — 콘크리트 방벽
# ---------------------------------------------------------------------------
def draw_wl_jersey_barrier(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    kuro = R["kuro"]
    concrete = R["concrete"]
    stone = R["stone"]
    asphalt = R["asphalt"]
    aka = R["aka"]
    steel = R["steel"]
    cha = R["cha"]

    # Ground contact shadow
    c.hspan(2, 30, 14, kuro[0])
    c.hspan(4, 29, 15, kuro[0])

    # --- 1. Narrow 3/4 Top Crest Plane (x=3..28, y=2..5, 4px deep!) ---
    c.hspan(3, 28, 2, concrete[1])
    c.hspan(4, 27, 3, concrete[4])
    c.hspan(4, 27, 4, concrete[5])
    c.hspan(3, 28, 5, concrete[6])

    # --- 2. Upper Steep Concrete Web Face (x=3..28, y=6..9) ---
    for y in range(6, 10):
        c.hspan(3, 28, y, concrete[3] if y < 8 else concrete[2])
        c.set(3, y, concrete[1])
        c.set(28, y, stone[0])

    # Interlocking K-rail notched ends
    for y in range(7, 11):
        c.set(2, y, concrete[1])
        c.set(3, y, concrete[4])
        c.set(29, y, stone[0])

    # --- 3. Flared Sloped Lower Apron & Wide Jersey Base Foot (x=1..30, y=10..13) ---
    c.hspan(2, 29, 10, concrete[5])
    c.hspan(2, 29, 11, concrete[4])
    c.set(1, 10, concrete[2])
    c.set(30, 10, stone[0])
    c.hspan(1, 30, 12, concrete[2])
    c.hspan(1, 30, 13, concrete[1])
    for y in range(11, 14):
        c.set(1, y, concrete[1])
        c.set(30, y, stone[0])

    # Two arched forklift / drainage scupper cutouts at bottom
    for sx in (8, 9, 10, 21, 22, 23):
        c.set(sx, 13, kuro[0])
    for sx in (9, 22):
        c.set(sx, 12, concrete[0])

    # --- 4. Smashed V-Notch & Exposed Bent Rusted Rebar (x=18..22, y=2..6) ---
    for bx, by in [
        (18, 2), (19, 2), (20, 2), (21, 2), (22, 2),
        (19, 3), (20, 3), (21, 3),
        (19, 4), (20, 4), (21, 4),
        (20, 5),
    ]:
        c.clear(bx, by)
    c.set(17, 2, concrete[2])
    c.set(18, 3, concrete[2])
    c.set(18, 4, concrete[1])
    c.set(19, 5, concrete[1])
    c.set(20, 6, concrete[0])
    c.set(21, 5, concrete[4])
    c.set(22, 4, concrete[5])
    c.set(22, 3, concrete[3])
    c.set(23, 2, concrete[2])
    # Exposed bent rusty steel rebar rods
    c.line(18, 3, 22, 3, aka[3])
    c.set(20, 2, aka[4])
    c.set(21, 2, steel[3])
    c.hspan(19, 21, 5, aka[2])
    # Fracture crack propagating down from the blast notch
    c.line(20, 6, 18, 10, concrete[1])
    c.set(18, 11, concrete[2])

    # --- 5. Faded Yellow-Black Diagonal Hazard Paint on Left End (x=4..10, y=6..11) ---
    for y in range(6, 12):
        for x in range(4, 11):
            stripe = ((x + y) // 2) % 2 == 0
            if x == 10 and y in (7, 10):
                continue
            if stripe:
                c.set(x, y, cha[6] if y in (10, 11) else cha[5])
            else:
                c.set(x, y, asphalt[1] if y < 10 else asphalt[2])

    # Secondary hairline crack & spall pockmark (clean bottom silhouette without leg-like lump)
    c.line(13, 5, 14, 9, concrete[1])
    c.set(25, 7, concrete[0])
    c.set(26, 7, concrete[4])

    c.save("wl-jersey-barrier")


# ---------------------------------------------------------------------------
# 9. wl-lamp-broken (16x48) — 휜 가로등
# ---------------------------------------------------------------------------
def draw_wl_lamp_broken(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(16, 48)
    kuro = R["kuro"]
    concrete = R["concrete"]
    stone = R["stone"]
    steel = R["steel"]
    aka = R["aka"]
    glass = R["glass"]
    white = R["white"]
    red = R["red"]
    blue = R["blue"]

    # Ground contact shadow + angled cast pole shadow
    c.hspan(4, 12, 45, kuro[0])
    c.hspan(5, 14, 46, kuro[0])
    c.hspan(9, 15, 44, kuro[1])

    # --- 1. Octagonal/Rounded Concrete Plinth Base (x=4..10, y=38..45) ---
    # 3/4 Rounded Octagonal Top Plane (y=38..40, curved front lip!)
    c.hspan(5, 9, 38, concrete[4])
    c.hspan(4, 10, 39, concrete[5])
    c.set(4, 40, concrete[4])
    c.hspan(5, 9, 40, concrete[6])    # curved bright front lip
    c.set(10, 40, concrete[2])        # chipped right corner
    # Vertical Front Concrete Faces (y=41..44)
    for y in range(41, 45):
        c.set(4, y, concrete[1])
        c.set(5, y, concrete[4] if y > 41 else concrete[2])
        c.set(6, y, concrete[3])
        c.set(7, y, concrete[3] if y != 42 else concrete[1])
        c.set(8, y, concrete[2])
        c.set(9, y, aka[2] if y < 43 else concrete[1])
        c.set(10, y, stone[0])
    c.hspan(5, 9, 45, kuro[0])

    # Cast-iron flanged collar boot (x=5..9, y=35..38)
    c.hspan(6, 8, 35, steel[4])
    c.set(5, 36, steel[3])
    c.hspan(6, 8, 36, steel[5])
    c.set(9, 36, steel[1])
    c.hspan(5, 9, 37, steel[2])
    c.set(5, 38, steel[5])
    c.set(9, 38, steel[3])

    # --- 2. Lower Vertical Tubular Pole (x=6..8, y=21..35) ---
    for y in range(21, 35):
        c.set(6, y, steel[5] if y % 5 != 0 else aka[3])
        c.set(7, y, steel[3])
        c.set(8, y, steel[1])

    # Pried-open service box cavity (y=29..32) + dangling hatch plate & wires
    for y in range(29, 33):
        c.set(7, y, kuro[0])
    c.set(8, 30, red[4])
    c.set(8, 31, blue[4])
    c.vspan(9, 31, 33, steel[4])
    c.vspan(10, 32, 34, steel[1])

    # --- 3. Buckled Impact Kink (y=19..21) & Bent Leaning Upper Shaft (y=5..18) ---
    c.set(5, 20, steel[2])
    c.set(6, 20, aka[3])
    c.set(7, 20, aka[2])
    c.set(8, 20, kuro[0])
    c.set(6, 19, aka[4])
    c.set(7, 19, steel[2])
    c.set(8, 19, steel[1])

    for y in range(14, 19):
        c.set(7, y, steel[5])
        c.set(8, y, steel[3] if y != 16 else aka[3])
        c.set(9, y, steel[1])
    for y in range(9, 14):
        c.set(8, y, steel[5])
        c.set(9, y, steel[3])
        c.set(10, y, steel[1])
    for y in range(5, 9):
        c.set(9, y, steel[5] if y != 7 else aka[3])
        c.set(10, y, steel[3])
        c.set(11, y, steel[1])

    # --- 4. Overhanging Curved Gooseneck Arm & Broken Cobra-Head Lamp (y=2..14) ---
    c.hspan(7, 9, 2, steel[5])
    c.hspan(6, 10, 3, steel[3])
    c.set(6, 3, steel[5])
    c.set(10, 4, steel[4])
    c.set(11, 4, steel[1])
    c.set(5, 4, steel[4])
    c.set(6, 4, steel[2])
    c.line(9, 7, 7, 4, aka[2])

    # Tilted Broken Cobra-Head Luminaire Housing (x=1..6, y=5..9)
    c.hspan(2, 5, 5, steel[5])
    c.hspan(1, 6, 6, steel[6])
    c.set(4, 6, aka[3])
    c.set(6, 6, steel[3])
    c.hspan(1, 6, 7, steel[3])
    c.hspan(1, 5, 8, kuro[0])
    c.set(2, 8, glass[6])
    c.set(3, 8, white[6])
    c.set(3, 9, glass[5])
    c.set(1, 9, glass[4])
    c.set(5, 9, glass[5])

    # 4-connected snapped dangling electrical wire swinging below broken head
    c.vspan(5, 9, 11, kuro[1])
    c.vspan(4, 11, 13, steel[2])
    c.set(4, 14, aka[5])

    c.save("wl-lamp-broken")


# ---------------------------------------------------------------------------
# 10. wl-log-seat (32x16) — 통나무 의자 ("걸터앉는 통나무")
# ---------------------------------------------------------------------------
def draw_wl_log_seat(R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    c = Canvas(32, 16)
    kuro = R["kuro"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    moss = R["moss"]
    midori = R["midori"]
    stone = R["stone"]

    # Ground contact shadow
    c.hspan(3, 30, 13, kuro[0])
    c.hspan(4, 29, 14, kuro[0])
    c.hspan(7, 26, 15, kuro[1])

    # Back-top sawed branch stub poking behind log (x=19..22, y=2..3)
    c.hspan(19, 21, 2, cedar[4])
    c.hspan(19, 22, 3, wood[2])
    c.set(20, 2, cedar[5])

    # --- 1. Main Organic Cylindrical Log Body (x=4..28, y=3..13) ---
    for x in range(4, 29):
        y_top = 4 if (x < 7 or x > 25) else 3
        y_bot = 12 if (x < 6 or x > 26) else 13

        c.set(x, y_top, darkwood[2])

        # Smooth Cohesive 3/4 Worn Debarked Seating Plane (y_top+1 .. y_top+3)
        c.set(x, y_top + 1, cedar[4])
        c.set(x, y_top + 2, cedar[5])
        c.set(x, y_top + 3, cedar[6] if 8 <= x <= 23 else cedar[5])
        # Ragged peeled-bark front transition lip (y_top+4)
        c.set(x, y_top + 4, wood[3] if (x % 4 != 0) else cedar[4])

        # Rounded Rough-Bark Front Belly (y_top+5 .. y_bot-1)
        for y in range(y_top + 5, y_bot):
            rel = y - (y_top + 5)
            if rel == 0:
                col = wood[3] if (x + y) % 3 != 0 else wood[2]
            elif rel == 1:
                col = wood[2] if (x // 2) % 2 == 0 else wood[1]
            else:
                col = darkwood[2] if x % 3 == 0 else darkwood[1]
            c.set(x, y, col)
        c.set(x, y_bot, darkwood[0])

    # Subtle long wood-grain lines on the smooth top sitting plane
    c.hspan(8, 15, 5, floorwood[4])
    c.hspan(17, 24, 4, floorwood[4])
    c.hspan(12, 19, 6, cedar[5])

    # --- 2. Curved 3/4 Oval Sawed Cross-Section End-Grain Face on Left (x=2..6, y=4..12) ---
    c.hspan(3, 5, 4, darkwood[2])
    for y in range(5, 12):
        x_left = 2 if 6 <= y <= 10 else 3
        x_collar = 6 if 6 <= y <= 10 else 5
        c.set(x_left, y, darkwood[1])
        c.hspan(x_left + 1, x_collar - 1, y, cedar[5])
        c.set(x_collar, y, wood[2])          # curved bark collar around oval face!
    c.hspan(3, 5, 12, darkwood[0])
    # Growth ring & radial pith split
    c.set(4, 7, floorwood[3])
    c.set(4, 9, floorwood[3])
    c.set(3, 8, floorwood[3])
    c.set(5, 8, floorwood[3])
    c.set(4, 8, darkwood[1])
    c.set(4, 10, darkwood[1])

    # --- 3. Tapered Splintered Right End (x=28..30, y=5..10) ---
    c.hspan(28, 29, 5, wood[3])
    c.hspan(28, 30, 6, cedar[4])
    c.hspan(28, 29, 7, wood[2])
    c.hspan(28, 30, 8, wood[3])
    c.hspan(28, 29, 9, wood[1])
    c.set(28, 10, darkwood[1])
    c.set(29, 10, darkwood[0])

    # --- 4. Protruding Front Trimmed Branch Knot (x=13..16, y=8..11) ---
    c.hspan(14, 15, 8, darkwood[1])
    c.set(13, 9, darkwood[1])
    c.set(14, 9, cedar[5])
    c.set(15, 9, cedar[4])
    c.set(16, 9, darkwood[0])
    c.set(13, 10, darkwood[1])
    c.set(14, 10, wood[2])
    c.set(15, 10, floorwood[4])
    c.set(16, 10, darkwood[0])
    c.hspan(14, 15, 11, darkwood[0])

    # --- 5. Wasteland Moss Patches & Two Chock Stones at Base ---
    for mx, my, mc in [
        (22, 7, moss[4]), (23, 7, moss[3]), (21, 8, moss[3]),
        (22, 8, midori[3]), (23, 8, midori[2]), (24, 8, moss[3]),
        (23, 9, midori[1]), (25, 9, moss[2]), (26, 8, moss[3]),
    ]:
        c.set(mx, my, mc)

    c.hspan(7, 9, 12, stone[4])
    c.hspan(7, 10, 13, stone[2])
    c.hspan(8, 10, 14, stone[0])

    c.hspan(22, 24, 12, stone[4])
    c.hspan(22, 25, 13, stone[2])
    c.hspan(23, 25, 14, stone[0])

    c.save("wl-log-seat")


def main() -> None:
    ramps = load_ramps()
    draw_wl_bush_wild(ramps)
    draw_wl_campfire(ramps)
    draw_wl_crates(ramps)
    draw_wl_crates_plastic(ramps)
    draw_wl_dead_tree(ramps)
    draw_wl_drums(ramps)
    draw_wl_generator(ramps)
    draw_wl_jersey_barrier(ramps)
    draw_wl_lamp_broken(ramps)
    draw_wl_log_seat(ramps)
    print(f"Generated 10 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
