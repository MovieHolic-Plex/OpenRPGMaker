#!/usr/bin/env python3
"""
Worker G38 — Gothic Manor Haunted Courtyard Props & Vertical Iron Fence (6 Gold Standard Sprites)
Target pack: tiledata/gothic-manor/ogv2-w12/
Locked palette: harness/object-gen-v2/palettes/gothic-manor.json (pv=0, av=0, zero #000000)

Sprites authored at 1x (16px grid):
  1. gm-w12-gas-streetlamp.png        (1x3 = 16x48)  창백한 주철 가스 가로등
  2. gm-w12-stone-iron-fence-v.png    (1x4 = 16x64)  석조 기단 주철 세로 담장 (y=0 <-> y=63 seamless)
  3. gm-w12-thorny-rose-hedge.png     (3x2 = 48x32)  검붉은 가시 장미 생울타리
  4. gm-w12-courtyard-well-cursed.png (3x3 = 48x48)  쇠사슬 봉인 이끼 돌우물
  5. gm-w12-gargoyle-plinth.png       (2x3 = 32x48)  석조 가고일 수호상 좌대
  6. gm-w12-withered-bench-urn.png    (3x2 = 48x32)  깨진 석조 화분과 정원 벤치
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable

from PIL import Image

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
STAGE_DIR = REPO_ROOT / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g38"


def hex_to_rgba(h: str) -> RGBA:
    s = h.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {h}")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden")
    return (r, g, b, 255)


class PaletteBank:
    """Strict wrapper around gothic-manor.json ramps with semantic Gothic aliases."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, hex_list in raw["ramps"].items():
            conv = [hex_to_rgba(h) for h in hex_list]
            self.ramps[name] = conv
            for c in conv:
                self.allowed_rgb.add((c[0], c[1], c[2]))

        # Semantic Gothic aliases mapped strictly onto fable-city ramps
        self.ramps["slate"] = list(self.ramps["ibushi"])
        self.ramps["brass"] = list(self.ramps["yellow"])
        self.ramps["purple"] = [
            self.ramps["ink"][0],
            self.ramps["ink"][1],
            self.ramps["ink"][2],
            self.ramps["concrete"][1],
            self.ramps["concrete"][2],
            self.ramps["white"][1],
        ]

    def __getitem__(self, ramp_name: str) -> list[RGBA]:
        return self.ramps[ramp_name]


class PixelCanvas:
    """Deterministic binary-alpha 3/4 pixel-art canvas with bespoke sculpting primitives."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[list[RGBA]] = [[TRANSPARENT for _ in range(width)] for _ in range(height)]

    def px(self, x: int, y: int, color: RGBA, *, wrap_y: bool = False) -> None:
        if wrap_y:
            y = y % self.h
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = color

    def get(self, x: int, y: int, *, wrap_y: bool = False) -> RGBA:
        if wrap_y:
            y = y % self.h
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def row_span(self, x0: int, y: int, colors: Iterable[RGBA | None]) -> None:
        for i, col in enumerate(colors):
            if col is not None:
                self.px(x0 + i, y, col)

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, wrap_y: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, wrap_y=wrap_y)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, wrap_y: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, wrap_y=wrap_y)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, wrap_y: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, wrap_y=wrap_y)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        dx, sx = abs(x1 - x0), (1 if x0 < x1 else -1)
        dy, sy = -abs(y1 - y0), (1 if y0 < y1 else -1)
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def plot_points(self, pts: Iterable[tuple[int, int]], color: RGBA, *, ox: int = 0, oy: int = 0) -> None:
        for x, y in pts:
            self.px(ox + x, oy + y, color)

    def plot_colored(self, pts: Iterable[tuple[int, int, RGBA]]) -> None:
        for x, y, col in pts:
            self.px(x, y, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx, ny = (x - cx) / rx, (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color)

    def verify_strict(self, name: str) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a not in (0, 255):
                    raise AssertionError(f"{name}: binary alpha violation at ({x},{y}) a={a}")
                if a == 255:
                    if (r, g, b) == (0, 0, 0):
                        raise AssertionError(f"{name}: pure black #000000 at ({x},{y})")
                    if (r, g, b) not in self.pal.allowed_rgb:
                        raise AssertionError(f"{name}: palette violation at ({x},{y}) rgb={(r,g,b)}")

    def save(self, out_path: Path) -> None:
        self.verify_strict(out_path.name)
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([px for row in self.buf for px in row])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")


# ==============================================================================
# 1. gm-w12-gas-streetlamp.png (1x3 tiles = 16x48 px — 창백한 주철 가스 가로등)
# ==============================================================================
def build_gas_streetlamp(pal: PaletteBank) -> PixelCanvas:
    """
    Victorian cast-iron courtyard gas streetlamp (16x48):
      - Atmospheric 3/4 ground gaslight pool + bottom-right cast-iron drop shadow
      - Mossy octagonal stone plinth & fluted cast-iron base
      - Tapered iron column, mid-torus brass collar & scrolled lamplighter crossbar
      - Hexagonal beveled glass lantern head with eerie cyan-amber mantle glow
      - Stepped verdigris-iron cupola hood & gilded brass spire finial
    """
    c = PixelCanvas(16, 48, pal)
    kuro = pal["kuro"]
    steel = pal["steel"]
    brass = pal["brass"]
    orange = pal["orange"]
    teal = pal["teal"]
    glass = pal["glass"]
    white = pal["white"]
    stone = pal["stone"]
    slate = pal["slate"]
    pavement = pal["pavement"]
    moss = pal["moss"]
    straw = pal["straw"]

    # --- 1. Ground Gaslight Pool & Cast-Iron Contact Shadow (y=39..47) ---
    pool_outer = [
        (4, 39), (5, 39), (6, 39), (9, 39), (10, 39), (11, 39),
        (2, 40), (3, 40), (12, 40), (13, 40),
        (1, 41), (14, 41), (1, 42), (14, 42),
        (1, 43), (14, 43), (15, 44),
        (1, 44), (2, 45), (3, 46), (13, 46), (14, 45),
        (4, 47), (5, 47), (6, 47), (7, 47), (8, 47), (9, 47), (10, 47), (11, 47), (12, 47),
    ]
    c.plot_points(pool_outer, pavement[1])

    # Mid cyan-grey cobble ring catching eerie gaslight from overhead lantern
    for y in range(40, 47):
        for x in range(2, 14):
            dx = (x - 7.5) / 6.0
            dy = (y - 43.0) / 3.4
            d2 = dx * dx + dy * dy
            if d2 <= 0.92:
                c.px(x, y, teal[0] if (x + y) % 3 == 0 else pavement[2])
            if d2 <= 0.62:
                c.px(x, y, teal[1] if (x + y) % 2 == 0 else straw[1])

    # Warm amber-cyan inner cobble halo right around the stone base curb
    halo_warm = [
        (2, 42), (3, 41), (2, 43), (3, 45), (4, 46), (5, 46),
        (6, 46), (7, 46), (12, 41), (13, 42),
    ]
    c.plot_points(halo_warm, straw[2])
    c.plot_points([(2, 41), (3, 40), (12, 40), (4, 47), (8, 46)], teal[2])
    c.plot_points([(3, 42), (4, 46)], brass[1])

    # Crisp bottom-right cast shadow thrown by octagonal pedestal (top-left light)
    shadow_pts = [
        (11, 43), (12, 43), (13, 43),
        (10, 44), (11, 44), (12, 44), (13, 44), (14, 44),
        (5, 45), (6, 45), (7, 45), (8, 45), (9, 45), (10, 45), (11, 45), (12, 45), (13, 45),
        (8, 46), (9, 46), (10, 46), (11, 46), (12, 46),
    ]
    c.plot_points(shadow_pts, kuro[0])
    c.plot_points([(13, 45), (12, 46), (7, 46)], pavement[0])

    # --- 2. Octagonal Stone Curb & Fluted Cast-Iron Pedestal Base (y=34..44) ---
    c.hline(4, 11, 41, stone[4])  # 3/4 visible horizontal stone ledge top
    c.row_span(3, 42, [stone[0], stone[5], stone[4], stone[3], stone[3], stone[3], stone[3], slate[2], slate[1], slate[0]])
    c.row_span(3, 43, [moss[0], moss[2], moss[3], stone[2], stone[3], stone[2], slate[2], moss[1], slate[1], slate[0]])
    c.hline(4, 11, 44, kuro[0])
    c.px(4, 44, moss[1])
    c.px(5, 44, stone[0])

    # Cast-iron octagonal fluted bell-plinth (y=34..41, x=4..11)
    c.row_span(5, 34, [kuro[0], steel[4], steel[5], steel[3], kuro[2], kuro[0]])
    c.row_span(4, 35, [kuro[0], steel[4], steel[5], kuro[3], kuro[2], kuro[1], kuro[1], kuro[0]])

    for y in range(36, 41):
        c.row_span(4, y, [
            kuro[0],
            steel[3] if y < 39 else steel[2],              # sunlit left flute rib
            kuro[1],                                       # flute groove
            steel[4] if y in (36, 37) else kuro[3],        # center-left rib
            kuro[2] if y == 36 else kuro[1],               # flute groove
            kuro[2],                                       # right-center rib
            kuro[1],
            kuro[0],
        ])

    # Ornamental brass rivet collar at base of iron drum (y=40..41)
    c.plot_colored([(5, 40, brass[3]), (7, 40, brass[4]), (9, 40, brass[2])])
    c.row_span(4, 41, [kuro[0], steel[3], steel[4], kuro[3], kuro[2], kuro[1], kuro[1], kuro[0]])

    # --- 3. Tapered Cast-Iron Column, Brass Torus & Ladder Crossbar (y=16..33) ---
    for y in range(28, 34):
        c.row_span(6, y, [kuro[0], steel[4] if y % 2 == 0 else steel[3], kuro[2], kuro[0]])

    # Mid-column decorative Victorian torus moulding + gilded brass ring (y=26..27)
    c.row_span(5, 26, [kuro[0], brass[4], brass[5], brass[3], brass[1], kuro[0]])
    c.row_span(5, 27, [kuro[0], steel[3], kuro[3], kuro[1], kuro[0], kuro[0]])

    for y in range(21, 26):
        c.row_span(6, y, [kuro[0], steel[4], kuro[2] if y > 22 else kuro[1], kuro[0]])

    # Victorian lamplighter crossbar ("ladder rest") & scrolled brackets (y=19..22, x=2..13)
    c.row_span(2, 19, [
        brass[4], steel[4], steel[5], steel[4], steel[5], brass[4],
        brass[3], steel[3], steel[3], kuro[3], kuro[2], brass[3],
    ])
    c.row_span(2, 20, [
        brass[1], kuro[0], kuro[0], kuro[0], kuro[2], steel[3],
        kuro[1], kuro[0], kuro[0], kuro[0], kuro[0], brass[0],
    ])
    c.plot_colored([
        (4, 21, kuro[2]), (5, 21, kuro[1]), (5, 22, kuro[2]),
        (10, 21, kuro[1]), (11, 21, kuro[0]), (10, 22, kuro[1]),
    ])

    # Neck collar & brass frog-cradle supporting lantern head (y=16..18)
    c.row_span(5, 18, [kuro[0], steel[4], steel[5], kuro[2], kuro[1], kuro[0]])
    c.row_span(4, 17, [kuro[1], brass[3], brass[4], brass[5], brass[3], brass[2], brass[1], kuro[0]])
    c.row_span(4, 16, [kuro[0], steel[3], teal[2], brass[3], brass[2], teal[1], kuro[2], kuro[0]])

    # --- 4. Hexagonal Beveled Glass Lantern Head & Pale Gas Mantle (y=9..15) ---
    # Upper wide hexagonal cage (y=9..12, x=3..12) tapering to (y=13..15, x=4..11)
    c.row_span(3, 9, [kuro[0], glass[5], teal[4], kuro[2], teal[5], teal[4], kuro[1], teal[3], glass[3], kuro[0]])
    c.row_span(3, 10, [kuro[0], glass[6], teal[5], steel[2], white[6], brass[5], kuro[2], teal[4], glass[4], kuro[0]])
    c.row_span(3, 11, [kuro[0], glass[5], teal[5], teal[4], white[6], brass[5], teal[4], teal[3], glass[3], kuro[0]])
    c.row_span(3, 12, [kuro[0], teal[4], teal[5], steel[2], brass[5], brass[4], kuro[2], teal[3], glass[2], kuro[0]])
    c.row_span(3, 13, [kuro[1], kuro[0], glass[5], teal[4], orange[4], brass[4], teal[3], glass[3], kuro[0], kuro[0]])
    c.row_span(4, 14, [kuro[0], teal[3], teal[4], brass[3], orange[3], teal[2], glass[2], kuro[0]])
    c.row_span(4, 15, [kuro[0], glass[3], kuro[2], brass[2], brass[1], kuro[1], teal[1], kuro[0]])

    # --- 5. Hexagonal Cupola Hood & Gilded Brass Spire Finial (y=1..8) ---
    # Wide projecting 3/4 hexagonal eaves at y=8 (x=2..13)
    c.row_span(2, 8, [
        kuro[0], steel[4], steel[5], teal[3], steel[4], brass[3],
        steel[3], kuro[3], kuro[2], kuro[1], kuro[1], kuro[0],
    ])
    # 3/4 sloped hexagonal verdigris-iron cupola roof (y=5..7)
    c.row_span(3, 7, [kuro[0], teal[3], teal[4], steel[5], steel[4], teal[2], kuro[3], kuro[2], kuro[1], kuro[0]])
    c.row_span(4, 6, [kuro[0], teal[4], steel[5], teal[3], teal[2], kuro[3], kuro[1], kuro[0]])
    c.row_span(5, 5, [kuro[0], brass[3], brass[4], brass[2], brass[1], kuro[0]])

    # Gilded brass spire finial (y=1..4)
    c.row_span(6, 4, [brass[0], brass[5], brass[3], brass[0]])
    c.row_span(7, 3, [brass[4], brass[2]])
    c.row_span(7, 2, [brass[5], brass[1]])
    c.px(7, 1, brass[4])

    # Subtle cyan atmospheric halo pixels flanking lantern eaves & base collar
    c.plot_colored([
        (2, 10, teal[2]), (2, 11, teal[3]), (13, 10, teal[1]), (13, 11, teal[2]),
        (3, 14, teal[2]), (12, 14, teal[1]),
    ])

    return c


# ==============================================================================
# 2. gm-w12-stone-iron-fence-v.png (1x4 tiles = 16x64 px — 세로 연속 주철 담장)
# ==============================================================================
def build_stone_iron_fence_v(pal: PaletteBank) -> PixelCanvas:
    """
    Vertically toroidal-seamless (y=0 wraps cleanly to y=63!) north-south
    Gothic perimeter fence (16x64):
      - Central x=3..12 continuous 3/4 mossy ashlar stone plinth wall:
          x=3 west soft stone contour, x=4..5 sunlit west ashlar bevel,
          x=6..9 flat 3/4 horizontal stone coping slab, x=10..11 shadowed east bevel,
          x=12 east slate contour, x=13..14 continuous east courtyard drop shadow.
      - Foreshortened wrought-iron rail & 8px-periodic gilded brass spearhead finials
        wrapping seamlessly across y=63 -> y=0!
      - Periodic Gothic stone pier boss at y=22..37 with 3/4 molded cap & finial.
    """
    c = PixelCanvas(16, 64, pal)
    stone = pal["stone"]
    slate = pal["slate"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    brass = pal["brass"]
    moss = pal["moss"]
    pavement = pal["pavement"]
    maple = pal["maple"]
    red = pal["red"]
    foliage = pal["foliage"]

    # --- 1. Continuous N-S Stone Plinth Wall & East Drop Shadow (y=0..63) ---
    for y in range(64):
        ym16 = y % 16
        ym8 = y % 8

        # East courtyard ground contact shadow cast by top-left daylight (x=13..14)
        c.px(13, y, kuro[0])
        c.px(14, y, pavement[0] if ym8 not in (3, 7) else kuro[0])

        # West soft stone contour (x=3) & East dark slate contour (x=12)
        c.px(3, y, stone[0])
        c.px(12, y, slate[0])

        # Sunlit West 3/4 Ashlar Bevel (x=4..5) with 8px staggered mortar joints
        if ym8 == 2:
            c.px(4, y, stone[2])
            c.px(5, y, stone[3])
        else:
            c.px(4, y, stone[5] if ym8 in (3, 4) else stone[4])
            c.px(5, y, stone[4] if ym16 < 8 else stone[3])

        # Shadowed East 3/4 Ashlar Bevel (x=10..11) with staggered courses (offset +4px)
        if (y + 4) % 8 == 2:
            c.px(10, y, slate[1])
            c.px(11, y, slate[0])
        else:
            c.px(10, y, slate[3] if (y + 4) % 8 in (3, 4) else slate[2])
            c.px(11, y, slate[1])

        # Unbroken 3/4 Horizontal Top Stone Coping Slab (x=6..9)
        if ym16 == 0:
            c.row_span(6, y, [stone[4], stone[3], stone[3], slate[3]])
        elif ym16 == 1:
            c.row_span(6, y, [stone[6], stone[6], stone[5], stone[4]])
        else:
            c.row_span(6, y, [
                stone[6] if ym8 < 4 else stone[5],
                stone[5],
                stone[5] if ym8 % 2 == 0 else stone[4],
                stone[4],
            ])

    # Damp courtyard moss pockets along stone bevels (including wrap-around patch at y=62..1)
    c.plot_colored([
        (4, 62, moss[2]), (4, 63, moss[3]), (5, 63, moss[2]),
        (4, 0, moss[3]), (5, 0, moss[2]), (4, 1, moss[1]),
        (3, 63, moss[0]), (3, 0, moss[0]),
        (4, 13, moss[2]), (4, 14, moss[3]), (5, 14, moss[2]), (4, 15, moss[1]),
        (10, 9, moss[1]), (10, 10, moss[2]), (11, 10, moss[0]),
        (4, 46, moss[2]), (4, 47, moss[3]), (5, 47, moss[3]), (5, 48, moss[2]),
        (10, 52, moss[2]), (10, 53, moss[1]), (11, 52, moss[0]),
    ])

    # --- 2. Foreshortened Wrought-Iron Rail & Gilded Spearheads (y=0..21 & y=38..63) ---
    # Major gilded spearheads at y = 4, 12, 20, [PIER 22..37], 44, 52, 60 -> 8px wrap pitch!
    for y in list(range(0, 22)) + list(range(38, 64)):
        c.px(7, y, steel[3] if y % 2 == 0 else kuro[3])
        c.px(8, y, kuro[1])
        c.px(9, y, slate[2])  # crisp 1px rail shadow cast onto stone coping

    # Minor Gothic iron spikes at y = 0, 8, 16, 40, 48, 56 (y=0 bridges y=63 -> y=0!)
    for my in (0, 8, 16, 40, 48, 56):
        c.px(6, my, steel[4])
        c.px(7, my, steel[5])
        c.px(8, my, kuro[0])
        c.px(6, (my - 1) % 64, kuro[2])
        c.px(7, (my - 1) % 64, steel[4])

    # Major gilded brass fleur-de-lis spearhead finials + scroll volutes
    for py in (4, 12, 20, 44, 52, 60):
        c.px(7, py - 2, brass[5])
        c.px(8, py - 2, brass[2])
        c.row_span(6, py - 1, [brass[4], brass[5], brass[3], brass[0]])
        c.row_span(5, py, [kuro[2], steel[4], brass[3], kuro[0], kuro[1]])
        c.row_span(6, py + 1, [kuro[2], steel[3], kuro[0], slate[1]])

    # Clinging thorny briar tendril & single crimson rosebud on lower iron span (y=49..52)
    c.plot_colored([
        (6, 49, foliage[2]), (6, 50, foliage[3]), (5, 50, red[3]),
        (5, 51, maple[2]), (6, 51, maple[0]), (6, 52, foliage[1]),
    ])

    # --- 3. Periodic Monumental Gothic Stone Pier Boss (y=22..37, x=2..13) ---
    for y in range(23, 38):
        c.px(14, y, kuro[0])
        if 25 <= y <= 36:
            c.px(15, y, pavement[0])

    c.row_span(6, 21, [kuro[1], steel[4], kuro[0]])
    c.hline(3, 12, 22, stone[0])
    c.hline(4, 10, 22, stone[5])
    c.px(11, 22, slate[3])

    # Broad horizontal 3/4 pier cap top plane (y=23..27, x=2..13)
    for y in range(23, 28):
        c.row_span(2, y, [
            stone[0], stone[6] if y < 26 else stone[5], stone[6], stone[5],
            stone[5], stone[5], stone[4], stone[4], slate[4], slate[3], slate[1], slate[0],
        ])

    # Carved Gothic stone & brass pier finial centered on the 3/4 cap (x=6..9, y=23..25)
    c.row_span(7, 23, [brass[5], brass[3]])
    c.row_span(6, 24, [stone[6], brass[4], brass[2], slate[1]])
    c.row_span(6, 25, [stone[4], stone[3], slate[2], slate[0]])
    c.plot_colored([(3, 26, moss[3]), (4, 26, moss[4]), (3, 27, moss[2])])

    # Molded south cornice lip of pier cap (y=28..29) + overhang shadow (y=30)
    c.px(2, 28, stone[0])
    c.hline(3, 8, 28, stone[4])
    c.hline(9, 11, 28, slate[3])
    c.row_span(12, 28, [slate[1], slate[0]])

    c.px(2, 29, stone[0])
    c.hline(3, 7, 29, stone[2])
    c.hline(8, 12, 29, slate[1])
    c.px(13, 29, slate[0])

    c.px(2, 30, stone[0])
    c.hline(3, 12, 30, slate[0])
    c.px(3, 30, stone[2])
    c.px(13, 30, slate[0])

    # Carved Pier Shaft with Recessed Gothic Lancet Panel (y=31..36, x=2..13)
    for y in range(31, 37):
        c.px(2, y, stone[0])
        c.px(3, y, stone[5] if y != 34 else stone[3])
        c.px(4, y, stone[4])
        if y == 31:
            c.row_span(5, y, [stone[3], slate[1], slate[0], slate[0], slate[1], slate[3]])
        elif y in (32, 33, 34, 35):
            c.row_span(5, y, [slate[1], slate[1], slate[2], slate[2], stone[3], slate[2]])
        else:
            c.row_span(5, y, [stone[4], stone[5], stone[4], stone[4], stone[3], slate[2]])
        c.row_span(11, y, [slate[2] if y != 34 else slate[1], slate[1], slate[0]])

    # South pier step-in collar & iron rail socket at y=37
    c.row_span(3, 37, [
        stone[0], moss[2], moss[3], stone[3], kuro[2],
        kuro[0], slate[2], slate[1], slate[1], slate[0],
    ])

    # Mechanical seamlessness self-check between y=63 and y=0 across all 16 columns
    for x in range(16):
        assert (c.get(x, 0)[3] == 255) == (c.get(x, 63)[3] == 255), f"Wrap seam gap at x={x}"

    return c


# ==============================================================================
# 3. gm-w12-thorny-rose-hedge.png (3x2 tiles = 48x32 px — 검붉은 가시 장미 생울타리)
# ==============================================================================
def build_thorny_rose_hedge(pal: PaletteBank) -> PixelCanvas:
    """
    Dense sculpted 3/4 topiary briar hedge (48x32):
      - Zero circular radial gradient blobs; built from 30+ multi-lobed dark emerald
        leaf tufts across foliage, midori, and moss ramps.
      - Unmistakable 3/4 top-down geometry: sunlit top crown plane (y=4..14, ~38%)
        cleanly separated by a scalloped brow ridge from the deep shadowed front wall (y=15..26).
      - Weathered mossy Gothic stone curb edging + gnarled darkwood briar stems + sharp thorns.
      - 10 bespoke velvety blood-crimson Gothic roses + 4 rosebuds + fallen petals.
    """
    c = PixelCanvas(48, 32, pal)
    foliage = pal["foliage"]
    midori = pal["midori"]
    moss = pal["moss"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    straw = pal["straw"]
    stone = pal["stone"]
    slate = pal["slate"]
    soil = pal["soil"]
    ink = pal["ink"]
    red = pal["red"]
    maple = pal["maple"]
    pink = pal["pink"]

    # --- 1. Ground Contact Shadow, Carved Gothic Stone Curb & Root Bed (y=26..30) ---
    c.hline(5, 44, 29, ink[0])
    c.hline(6, 45, 30, foliage[0])
    c.px(4, 29, foliage[0])
    c.px(45, 29, foliage[0])

    # Dark damp mulch tucked under overhanging lower briar leaves
    c.hline(4, 43, 26, soil[0])
    for x in range(4, 44):
        if x in (4, 43):
            c.px(x, 27, stone[0])
            c.px(x, 28, stone[0])
        elif x % 8 == 3:
            c.px(x, 27, stone[1])
            c.px(x, 28, slate[0])
        else:
            c.px(x, 27, stone[4] if x < 28 else stone[3])
            c.px(x, 28, stone[2] if x < 28 else slate[2])

    # Moss cushions, curb cracks & gnarled woody briar trunks emerging from curb
    c.plot_colored([
        (5, 27, moss[2]), (6, 27, moss[3]), (6, 28, moss[1]),
        (18, 27, moss[3]), (19, 27, moss[2]), (19, 28, moss[1]),
        (33, 27, moss[2]), (34, 28, moss[1]), (41, 27, moss[2]),
        (14, 28, red[3]), (15, 28, maple[2]), (29, 27, red[2]),
        (30, 29, maple[3]), (39, 28, red[3]), (8, 29, maple[2]),
    ])
    for rx in (11, 24, 37):
        c.row_span(rx, 26, [darkwood[1], wood[2]])
        c.px(rx, 27, darkwood[2])

    # --- 2. Scalloped Multi-Lobed Topiary Silhouette & Shadowed Front Wall ---
    top_profile = [
        26, 20, 14, 10, 8, 7, 6, 5, 5, 6, 5, 4,
        4, 5, 5, 4, 4, 5, 6, 5, 4, 4, 5, 4,
        4, 5, 4, 4, 5, 6, 5, 4, 4, 5, 5, 4,
        4, 5, 6, 5, 6, 7, 8, 10, 14, 19, 25, 26,
    ]
    bot_profile = [
        26, 24, 25, 26, 26, 27, 26, 26, 27, 26, 26, 26,
        27, 26, 26, 27, 26, 26, 26, 27, 26, 26, 27, 26,
        26, 26, 27, 26, 26, 27, 26, 26, 26, 27, 26, 26,
        27, 26, 26, 27, 26, 26, 27, 26, 25, 24, 26, 26,
    ]

    for x in range(1, 47):
        yt, yb = top_profile[x], bot_profile[x]
        if yt >= yb:
            continue
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (1, 46) or (x in (2, 45) and y in (yt + 1, yb - 1)):
                c.px(x, y, foliage[0] if (x + y) % 2 == 0 else midori[0])
            elif y <= 13:
                c.px(x, y, foliage[3] if (x + y) % 3 != 0 else midori[3])
            elif y == 14:
                c.px(x, y, foliage[2] if x % 4 != 0 else foliage[1])
            elif y >= 23:
                c.px(x, y, foliage[0] if (x + y) % 2 == 0 else foliage[1])
            else:
                c.px(x, y, foliage[1] if (x * 3 + y) % 4 != 0 else midori[2])

    # --- 3. Sculpted Leaf Clusters: 3/4 Sunlit Top Crown vs Shadowed Front Wall ---
    def paint_leaf_tuft(cx: int, cy: int, bright: RGBA, mid: RGBA, dark: RGBA) -> None:
        c.plot_points([(-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0)], bright, ox=cx, oy=cy)
        c.plot_points([(0, 0), (1, 0), (2, 0), (-1, 1), (0, 1)], mid, ox=cx, oy=cy)
        c.plot_points([(-2, 1), (1, 1), (2, 1), (0, 2)], dark, ox=cx, oy=cy)

    crown_tufts = [
        (7, 8, True), (12, 6, True), (17, 6, False), (22, 6, True),
        (27, 6, False), (32, 6, True), (37, 6, False), (40, 8, False),
        (6, 11, True), (11, 11, True), (16, 10, True), (21, 11, False),
        (26, 10, True), (31, 11, False), (36, 10, True), (41, 12, False),
    ]
    for tx, ty, warm_moss in crown_tufts:
        paint_leaf_tuft(
            tx, ty,
            moss[4] if warm_moss else foliage[5],
            foliage[4] if warm_moss else midori[4],
            foliage[2],
        )
        # Dewy top-left leaf-tip highlight on NW tufts
        if tx < 30 and warm_moss:
            c.px(tx - 1, ty - 1, foliage[6] if tx < 18 else moss[5])

    # Distinct 3/4 Scalloped Brow-Ridge Overhang along y=13..15
    for bx in (5, 10, 15, 20, 25, 30, 35, 40):
        c.row_span(bx, 13, [foliage[4], moss[3] if bx < 28 else midori[4], foliage[3]])
        c.row_span(bx, 14, [foliage[3], foliage[2]])
        c.row_span(bx, 15, [foliage[0], foliage[0], midori[0]])

    # 14 Shadowed Front-Wall Leaf Cascades (y=17..23)
    front_tufts = [
        (6, 18), (11, 17), (16, 19), (21, 17), (26, 19), (31, 17), (36, 19), (41, 18),
        (8, 22), (14, 23), (20, 22), (27, 23), (33, 22), (39, 23),
    ]
    for fx, fy in front_tufts:
        paint_leaf_tuft(fx, fy, foliage[3] if fx < 22 else midori[3], foliage[2], foliage[0])

    # --- 4. Intertwined Gnarled Briar Stems & Sharp Pale Thorns ---
    stem_paths = [
        [(11, 26), (10, 24), (9, 22), (8, 20), (9, 18), (11, 16), (13, 15)],
        [(12, 25), (14, 23), (16, 21), (18, 20), (20, 18)],
        [(24, 26), (23, 24), (22, 22), (23, 20), (25, 18), (27, 16)],
        [(25, 25), (27, 23), (29, 22), (31, 20), (33, 18)],
        [(37, 26), (38, 24), (39, 22), (38, 20), (36, 18), (35, 16)],
    ]
    for path in stem_paths:
        for i, (sx, sy) in enumerate(path):
            c.px(sx, sy, wood[0] if i % 2 == 0 else darkwood[2])
            if i % 2 == 1:
                c.px(sx + (1 if i % 4 == 1 else -1), sy - 1, straw[2])

    c.plot_colored([
        (8, 4, wood[1]), (8, 3, straw[3]), (19, 3, wood[1]), (20, 2, straw[2]),
        (30, 3, wood[1]), (29, 2, straw[3]), (39, 4, wood[1]), (40, 3, straw[2]),
        (2, 13, wood[1]), (1, 12, straw[2]), (2, 20, wood[0]), (1, 19, straw[2]),
        (45, 13, wood[1]), (46, 12, straw[2]), (45, 21, wood[0]), (46, 20, straw[1]),
    ])

    # --- 5. 10 Sculpted Velvety Blood-Crimson Gothic Roses + 4 Tight Rosebuds ---
    def sculpt_gothic_rose(cx: int, cy: int, sunlit: bool) -> None:
        """Organic 5x5 spiral-cupped crimson rose with sepal whispers & pink velvet glint."""
        c.px(cx - 2, cy - 1, foliage[3] if sunlit else foliage[2])
        c.px(cx + 2, cy + 1, foliage[1])
        if sunlit:
            c.px(cx - 1, cy - 2, moss[3])
        c.plot_points([(-1, 2), (0, 2), (1, 2), (2, 0), (2, 1), (-2, 1)], maple[0], ox=cx, oy=cy)
        c.px(cx - 2, cy, maple[1])
        c.px(cx + 1, cy - 2, maple[1])
        c.px(cx, cy - 2, red[1] if sunlit else maple[1])
        c.plot_points([(-1, 1), (0, 1), (1, 1), (1, 0)], maple[2], ox=cx, oy=cy)
        c.plot_points([(-1, 0), (0, -1), (1, -1)], red[2] if sunlit else maple[3], ox=cx, oy=cy)
        c.px(cx, cy, maple[1])
        c.px(cx + 1, cy, red[3] if sunlit else maple[3])
        if sunlit:
            c.px(cx - 1, cy - 1, pink[3])
            c.px(cx, cy - 1, red[4])
        else:
            c.px(cx - 1, cy - 1, red[3])
            c.px(cx, cy - 1, red[2])
            c.px(cx - 1, cy, red[3])

    for rx, ry, is_lit in [
        (9, 9, True), (19, 7, True), (29, 8, True), (38, 9, True),
        (6, 17, True), (14, 16, True), (22, 20, False),
        (27, 15, True), (34, 20, False), (41, 16, False),
    ]:
        sculpt_gothic_rose(rx, ry, sunlit=is_lit)

    # 4 tight crimson rosebuds tucked along the outer hedge silhouette
    for bx, by, tilt in [(4, 12, -1), (15, 11, 1), (24, 12, -1), (43, 12, 1)]:
        c.px(bx, by + 1, foliage[2])
        c.px(bx - tilt, by + 1, foliage[1])
        c.px(bx, by, maple[2])
        c.px(bx + tilt, by, maple[0])
        c.px(bx, by - 1, red[3])
        c.px(bx - tilt, by, red[2])

    return c


# ==============================================================================
# 4. gm-w12-courtyard-well-cursed.png (3x3 tiles = 48x48 px — 쇠사슬 봉인 이끼 돌우물)
# ==============================================================================
def build_courtyard_well_cursed(pal: PaletteBank) -> PixelCanvas:
    """
    Moss-overgrown circular stone manor well (48x48):
      - Damp mossy courtyard flagstone apron & bottom-right contact shadow (y=34..46)
      - Curved radial ashlar masonry cylinder & wide 3/4 elliptical coping ring (y=16..42)
      - Heavy weathered timber planks sealing the well mouth (y=18..25)
      - Eerie pale violet & cyan mist seeping upward between the boards (y=11..25)
      - Thick crisscross linked iron chains + gleaming brass/iron front padlock (y=18..35)
      - Rusted wrought-iron Gothic scrollwork pulley arch & dangling chain overhead (y=0..22)
    """
    c = PixelCanvas(48, 48, pal)
    stone = pal["stone"]
    slate = pal["slate"]
    pavement = pal["pavement"]
    moss = pal["moss"]
    wood = pal["wood"]
    darkwood = pal["darkwood"]
    kuro = pal["kuro"]
    steel = pal["steel"]
    brass = pal["brass"]
    cha = pal["cha"]
    teal = pal["teal"]
    glass = pal["glass"]
    purple = pal["purple"]
    pink = pal["pink"]
    white = pal["white"]
    ink = pal["ink"]

    # --- 1. Elliptical Mossy Courtyard Flagstone Apron & Contact Shadow (y=34..46) ---
    for y in range(34, 47):
        for x in range(2, 46):
            sdx, sdy = (x - 25.0) / 20.5, (y - 40.5) / 6.0
            if sdx * sdx + sdy * sdy <= 1.0:
                c.px(x, y, ink[0] if sdx * sdx + sdy * sdy < 0.85 else pavement[0])

            adx, ady = (x - 23.5) / 19.5, (y - 39.5) / 5.6
            r2 = adx * adx + ady * ady
            if r2 <= 1.0:
                if r2 > 0.86:
                    c.px(x, y, slate[0] if y >= 40 else stone[1])
                else:
                    ang = int((math.atan2(y - 39.5, x - 23.5) + math.pi) * 6.0 / math.pi)
                    if (x + y) % 7 == 0 and ang % 2 == 0:
                        c.px(x, y, moss[2] if x < 24 else moss[1])
                    elif x < 18:
                        c.px(x, y, pavement[3] if y < 41 else pavement[2])
                    else:
                        c.px(x, y, pavement[2] if x < 30 else pavement[1])

    # --- 2. Circular Moss-Overgrown Stone Well Cylinder (y=22..42, x=7..40) ---
    for x in range(7, 41):
        nx = (x - 23.5) / 16.5
        curv = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_bot = int(round(37.0 + 5.0 * curv))
        y_top = int(round(22.0 + 5.2 * curv))

        for y in range(y_top, y_bot + 1):
            curve_y = y - int(round(3.8 * curv))
            row_idx = curve_y // 4
            brick_w = 6 if abs(nx) < 0.55 else 4
            in_mortar = (curve_y % 4 == 0) or ((x + (3 if row_idx % 2 else 0)) % brick_w == 0)

            if x in (7, 40) or y == y_bot:
                c.px(x, y, stone[0] if x < 24 else slate[0])
            elif y == y_bot - 1:
                c.px(x, y, slate[1] if x > 22 else stone[1])
            elif in_mortar:
                c.px(x, y, stone[1] if nx < -0.15 else slate[1])
            elif nx < -0.55:
                c.px(x, y, stone[5] if curve_y % 4 == 1 else stone[4])
            elif nx < -0.10:
                c.px(x, y, stone[4] if curve_y % 4 == 1 else stone[3])
            elif nx < 0.35:
                c.px(x, y, stone[3] if curve_y % 4 == 1 else slate[3])
            else:
                c.px(x, y, slate[2] if nx < 0.72 else slate[1])

    c.plot_colored([
        (9, 28, moss[2]), (10, 28, moss[3]), (10, 29, moss[4]), (11, 29, moss[2]),
        (9, 30, moss[1]), (11, 35, moss[2]), (12, 36, moss[3]), (13, 36, moss[2]),
        (12, 37, moss[1]), (16, 39, moss[2]), (17, 40, moss[3]), (18, 40, moss[1]),
        (32, 35, moss[1]), (33, 36, moss[2]), (34, 36, moss[1]), (35, 37, moss[0]),
        (28, 39, moss[1]), (29, 39, moss[2]),
    ])

    # --- 3. Wide 3/4 Elliptical Stone Coping Ring (y=16..28, cx=23.5, cy=22.0) ---
    c.ellipse_fill(23.5, 22.0, 12.2, 3.7, ink[0])

    for y in range(16, 29):
        for x in range(6, 42):
            or2 = ((x - 23.5) / 17.2) ** 2 + ((y - 22.0) / 5.8) ** 2
            ir2 = ((x - 23.5) / 11.8) ** 2 + ((y - 22.2) / 3.3) ** 2
            if or2 <= 1.0 and ir2 >= 1.0:
                ang_deg = math.degrees(math.atan2(y - 22.0, x - 23.5))
                wedge = any(abs(((ang_deg - a + 180) % 360) - 180) < 3.8 for a in range(-165, 180, 30))
                if or2 > 0.87:
                    c.px(x, y, (stone[1] if x < 24 else slate[0]) if y >= 23 else (stone[0] if x < 26 else slate[0]))
                elif ir2 < 1.20:
                    c.px(x, y, slate[1] if y < 22 else stone[3])
                elif wedge:
                    c.px(x, y, stone[2] if x < 26 else slate[2])
                elif x < 18 and y <= 24:
                    c.px(x, y, stone[6])
                elif x < 28:
                    c.px(x, y, stone[5])
                else:
                    c.px(x, y, stone[4] if y < 23 else slate[4])

    c.plot_points([(11, 19), (12, 19), (12, 18), (33, 24), (34, 24)], moss[3])
    c.plot_points([(10, 19), (13, 19), (32, 24), (35, 24), (34, 25)], moss[1])

    # --- 4. Heavy Timber Seal Planks & Seeping Violet/Cyan Cursed Mist ---
    c.plot_points([(16, 21), (17, 21), (20, 22), (26, 21), (29, 22), (30, 21)], teal[2])
    c.plot_points([(18, 22), (23, 21), (27, 22)], purple[3])

    for x0, x1, py0, py1 in [(11, 36, 18, 19), (9, 38, 21, 22), (11, 36, 24, 25)]:
        c.plot_points([(x0 - 1, py0), (x0 - 1, py1), (x1 + 1, py0), (x1 + 1, py1)], darkwood[0])
        for x in range(x0, x1 + 1):
            grain = (x * 5 + py0) % 7
            if x < 20:
                c.px(x, py0, wood[4] if grain != 0 else wood[3])
                c.px(x, py1, darkwood[3])
            elif x < 30:
                c.px(x, py0, wood[3] if grain != 2 else darkwood[4])
                c.px(x, py1, darkwood[2])
            else:
                c.px(x, py0, darkwood[4] if grain != 1 else darkwood[3])
                c.px(x, py1, darkwood[1])
        c.px(x0 + 1, py0, steel[3])
        c.px(x1 - 1, py0, steel[2])

    for gx in range(13, 35):
        c.px(gx, 20, (teal[3] if gx < 24 else purple[3]) if gx % 3 == 0 else ink[0])
        c.px(gx, 23, (purple[3] if gx < 23 else teal[3]) if (gx + 1) % 3 == 0 else ink[0])

    # --- 5. Thick Padlocked Crisscross Iron Chains (`X` + Front Padlock, y=18..35) ---
    for step in range(23):
        cy = 18 + (step * 7) // 22
        for cx in (12 + step, 35 - step):
            if step % 2 == 0:
                c.px(cx, cy, steel[5] if cx < 25 else steel[4])
                c.px(cx, cy + 1, kuro[0])
            else:
                c.px(cx, cy, kuro[2])
                c.px(cx + 1, cy, steel[3])

    for y in range(18, 29):
        c.row_span(22, y, [
            kuro[0],
            steel[5] if y % 2 == 0 else kuro[2],
            kuro[2] if y % 2 == 0 else steel[4],
            kuro[0],
        ])

    c.line(16, 26, 22, 29, kuro[1])
    c.line(16, 25, 22, 28, steel[4])
    c.line(31, 26, 25, 29, kuro[1])
    c.line(31, 25, 25, 28, steel[3])

    # Gilded Brass & Iron Padlock on front masonry (x=21..26, y=28..35)
    c.rect(22, 30, 27, 35, kuro[0])
    c.row_span(22, 28, [steel[4], steel[5], steel[3], kuro[2]])
    c.px(22, 29, steel[4])
    c.px(25, 29, kuro[2])
    c.rect(21, 30, 26, 34, brass[0])
    c.rect(22, 30, 25, 33, brass[3])
    c.hline(22, 24, 30, brass[5])
    c.plot_colored([
        (22, 31, brass[4]), (25, 31, brass[2]), (25, 32, brass[2]),
        (25, 33, brass[1]), (23, 31, kuro[0]), (24, 31, brass[2]), (23, 32, kuro[0]),
    ])

    # Eerie Pale Violet & Cyan Cursed Mist Wisps rising above chains & planks (y=11..22)
    c.plot_colored([
        (16, 22, teal[4]), (15, 21, teal[5]), (15, 20, glass[6]),
        (16, 19, teal[4]), (16, 18, teal[3]), (15, 16, teal[4]), (16, 14, glass[5]),
        (29, 20, teal[4]), (30, 19, teal[5]), (31, 18, teal[3]),
        (30, 16, glass[5]), (29, 15, teal[4]), (22, 14, teal[4]),
        (19, 20, pink[3]), (18, 19, pink[4]), (19, 17, purple[4]),
        (20, 15, white[1]), (19, 13, purple[3]),
        (27, 22, pink[3]), (28, 21, pink[4]), (27, 19, purple[5]),
        (26, 17, pink[3]), (27, 14, purple[4]),
    ])

    # --- 6. Rusted Wrought-Iron Gothic Pulley Arch Overhead (y=0..22) ---
    for y in range(9, 22):
        c.row_span(8, y, [cha[4] if y in (13, 14, 19) else steel[4], kuro[0]])
        c.row_span(38, y, [cha[3] if y in (12, 18) else steel[3], kuro[0]])
        if y in (12, 17):
            c.plot_colored([(7, y, kuro[2]), (10, y, kuro[1]), (37, y, kuro[2]), (40, y, kuro[0])])

    c.rect(7, 21, 10, 22, kuro[1])
    c.row_span(7, 21, [steel[4], brass[3]])
    c.rect(37, 21, 40, 22, kuro[0])
    c.row_span(37, 21, [steel[3], cha[3]])

    arch_offsets = [
        (8, 9), (9, 8), (10, 7), (11, 7), (12, 6), (13, 6), (14, 5), (15, 5),
        (16, 4), (17, 4), (18, 4), (19, 3), (20, 3), (21, 3), (22, 3), (23, 2),
        (24, 2), (25, 3), (26, 3), (27, 3), (28, 3), (29, 4), (30, 4), (31, 4),
        (32, 5), (33, 5), (34, 6), (35, 6), (36, 7), (37, 7), (38, 8), (39, 9),
    ]
    for ax, ay in arch_offsets:
        c.px(ax, ay, cha[4] if ax in (13, 14, 30, 31) else (steel[4] if ax < 26 else steel[3]))
        c.px(ax, ay + 1, kuro[0])

    c.plot_colored([
        (23, 0, steel[4]), (23, 1, steel[5]), (24, 1, kuro[1]), (22, 2, kuro[2]), (25, 2, kuro[1]),
        (23, 4, kuro[1]), (23, 5, kuro[1]), (24, 4, kuro[0]), (24, 5, kuro[0]),
        (22, 6, steel[4]), (23, 6, steel[5]), (24, 6, steel[3]), (25, 6, kuro[1]),
        (21, 7, steel[4]), (23, 7, brass[3]), (26, 7, kuro[0]),
        (21, 8, steel[3]), (24, 8, kuro[2]), (26, 8, kuro[0]),
        (22, 9, kuro[2]), (23, 9, kuro[1]), (24, 9, kuro[0]), (25, 9, kuro[0]),
        (23, 10, steel[4]), (24, 10, kuro[0]), (23, 11, cha[3]),
        (24, 12, steel[4]), (23, 13, kuro[1]), (23, 14, steel[4]),
        (24, 15, steel[3]), (25, 14, kuro[2]),
    ])
    c.plot_points([
        (10, 10), (11, 9), (12, 9), (11, 11), (10, 12),
        (37, 10), (36, 9), (35, 9), (36, 11), (37, 12),
    ], kuro[2])

    return c


# ==============================================================================
# 5. gm-w12-gargoyle-plinth.png (2x3 tiles = 32x48 px — 석조 가고일 수호상 좌대)
# ==============================================================================
def build_gargoyle_plinth(pal: PaletteBank) -> PixelCanvas:
    """
    Tall Gothic carved stone pedestal (32x48) supporting a crouching winged
    stone gargoyle guardian:
      - Stepped mossy stone plinth foot + ground contact shadow (y=40..46)
      - Ashlar shaft with deeply recessed Gothic pointed-arch panel & trefoil (y=27..39)
      - Wide 3/4 horizontal molded cornice slab (y=21..26, 4px deep top surface!)
      - Dramatic folded bat-like stone wings with thumb claws & ribbed membranes (y=2..20)
      - Horned brow, snarling fanged muzzle, ruby/amber eye glint & 4 talons gripping cornice
    """
    c = PixelCanvas(32, 48, pal)
    stone = pal["stone"]
    slate = pal["slate"]
    moss = pal["moss"]
    kuro = pal["kuro"]
    ink = pal["ink"]
    pavement = pal["pavement"]
    red = pal["red"]
    brass = pal["brass"]

    # --- 1. Ground Contact Shadow & Stepped Mossy Plinth Base (y=40..46) ---
    c.hline(5, 29, 45, ink[0])
    c.hline(7, 28, 46, kuro[0])
    c.plot_colored([(29, 44, kuro[0]), (30, 45, pavement[0])])

    c.hline(5, 26, 40, stone[0])
    c.hline(5, 19, 41, stone[5])          # bright 3/4 horizontal top bevel
    c.hline(20, 26, 41, stone[4])
    c.px(4, 41, stone[0])
    c.px(27, 41, slate[0])

    for y in (42, 43):
        c.px(4, y, stone[0])
        for x in range(5, 27):
            if x in (11, 20):
                c.px(x, y, stone[2] if x < 16 else slate[1])
            elif x < 13:
                c.px(x, y, stone[4] if y == 42 else stone[3])
            elif x < 21:
                c.px(x, y, stone[3] if y == 42 else stone[2])
            else:
                c.px(x, y, slate[2] if y == 42 else slate[1])
        c.px(27, y, slate[0])

    c.hline(4, 27, 44, slate[0])
    c.plot_points([(5, 42), (6, 42), (6, 43), (7, 43)], moss[3])
    c.plot_points([(5, 43), (8, 43), (23, 43), (24, 43)], moss[2])
    c.px(25, 43, moss[1])

    # --- 2. Pedestal Shaft with Recessed Pointed-Arch Gothic Panel (y=27..39) ---
    c.hline(7, 24, 27, slate[0])
    c.plot_colored([(6, 27, stone[0]), (7, 27, stone[2]), (25, 27, slate[0])])

    for y in range(28, 40):
        c.row_span(6, y, [
            stone[0],
            stone[5] if y % 4 != 0 else stone[3],
            stone[4] if y % 4 != 0 else stone[2],
            stone[3],
        ])
        c.row_span(22, y, [
            slate[3],
            slate[2] if (y + 2) % 4 != 0 else slate[1],
            slate[1],
            slate[0],
        ])

        if y == 28:
            c.hline(10, 21, y, stone[3])
            c.row_span(15, y, [slate[0], slate[0]])
        elif y == 29:
            c.hline(10, 13, y, stone[3])
            c.hline(14, 17, y, slate[0])
            c.px(18, y, stone[4])
            c.hline(19, 21, y, slate[3])
        elif y == 30:
            c.row_span(10, y, [stone[3], stone[3], slate[0]])
            c.hline(13, 18, y, ink[1])
            c.row_span(19, y, [stone[4], slate[3], slate[3]])
        elif y == 31:
            c.row_span(10, y, [stone[2], slate[0]])
            c.hline(12, 19, y, ink[1])
            c.row_span(20, y, [stone[4], slate[3]])
        elif 32 <= y <= 38:
            c.px(10, y, slate[0])
            c.hline(11, 19, y, slate[1] if y < 36 else slate[2])
            c.row_span(20, y, [stone[4], slate[2]])
        else:
            c.px(10, y, stone[4])
            c.hline(11, 18, y, stone[5])
            c.hline(19, 21, y, stone[4])

    # Carved Gothic Trefoil / Diamond Rosette Boss inside the recessed arch (x=14..17, y=32..36)
    c.plot_points([(15, 32), (16, 32), (14, 34), (17, 34), (15, 36), (16, 36)], stone[3])
    c.plot_points([(15, 33), (16, 33), (15, 34)], stone[4])
    c.plot_points([(16, 34), (15, 35), (16, 35)], slate[2])

    # --- 3. Wide 3/4 Molded Cornice Slab (y=21..26, x=4..27 — 4px Visible Top Plane!) ---
    c.hline(5, 26, 21, stone[0])
    for y in range(22, 25):
        c.px(4, y, stone[0])
        for x in range(5, 27):
            if x < 14:
                c.px(x, y, stone[6] if y == 22 else stone[5])
            elif x < 22:
                c.px(x, y, stone[5])
            else:
                c.px(x, y, stone[4] if y < 24 else slate[4])
        c.px(27, y, slate[0])

    c.px(4, 25, stone[0])
    c.hline(5, 16, 25, stone[4])
    c.hline(17, 23, 25, stone[3])
    c.hline(24, 26, 25, slate[3])
    c.px(27, 25, slate[0])

    c.px(4, 26, stone[0])
    c.hline(5, 13, 26, stone[2])
    c.hline(14, 26, 26, slate[1])
    c.px(27, 26, slate[0])
    c.plot_colored([(5, 23, moss[3]), (6, 23, moss[3]), (6, 24, moss[3]), (5, 24, moss[2]), (23, 25, slate[1]), (24, 24, slate[2])])

    # --- 4. Dramatic Folded Bat-Like Stone Gargoyle Wings (y=2..20, x=1..30) ---
    wing_cols = {
        # Left wing (sunlit leading edge)
        1: (12, 18, slate[0], slate[0]), 2: (9, 19, stone[5], slate[2]),
        3: (6, 18, stone[6], slate[3]),  4: (4, 19, stone[6], slate[2]),
        5: (2, 20, stone[6], slate[4]),  6: (3, 19, slate[5], slate[2]),
        7: (5, 18, slate[4], slate[1]),  8: (7, 20, slate[5], slate[3]),
        9: (8, 19, slate[3], slate[1]),  10: (9, 18, slate[2], slate[1]),
        # Right wing (cooler slate ribs)
        21: (9, 18, slate[2], slate[1]), 22: (8, 19, slate[3], slate[1]),
        23: (7, 20, slate[4], slate[2]), 24: (5, 18, slate[3], slate[1]),
        25: (3, 19, slate[4], slate[2]), 26: (2, 20, stone[5], slate[3]),
        27: (4, 19, slate[4], slate[2]), 28: (6, 18, slate[3], slate[1]),
        29: (9, 19, slate[2], slate[1]), 30: (12, 18, slate[0], slate[0]),
    }
    for x, (yt, yb, lead_col, mem_col) in wing_cols.items():
        c.px(x, yt, slate[0] if x in (1, 9, 10, 21, 22, 30) else lead_col)
        if yt + 1 <= yb:
            c.px(x, yt + 1, lead_col)
        for y in range(yt + 2, yb):
            c.px(x, y, mem_col if y < yb - 2 else slate[1])
        c.px(x, yb, slate[0])
    c.plot_colored([(5, 2, stone[6]), (6, 2, slate[0]), (26, 2, stone[5]), (25, 2, slate[0])])

    # --- 5. Crouching Gargoyle Body, Horned Head, Eye Glint & Talons (y=5..26) ---
    c.hline(9, 23, 23, slate[2])
    c.hline(10, 22, 24, slate[1])

    for y in range(16, 23):
        c.row_span(8, y, [slate[0], stone[5] if y < 20 else stone[4], slate[4]])
        c.row_span(21, y, [slate[3], slate[2], slate[0]])

    # Curled stone gargoyle tail wrapping onto right side of cornice
    c.plot_points([(24, 21), (25, 22), (26, 22)], slate[3])
    c.plot_points([(24, 22), (25, 23), (26, 23)], slate[0])
    c.px(26, 21, stone[4])

    for y in range(14, 23):
        for x in range(11, 21):
            if y <= 17:
                if x in (15, 16):
                    c.px(x, y, slate[2] if y == 14 else slate[1])
                elif x < 15:
                    c.px(x, y, stone[5] if y < 16 else slate[4])
                else:
                    c.px(x, y, slate[4] if y < 16 else slate[2])
            elif x in (11, 12):
                c.px(x, y, stone[5] if x == 11 else slate[4])
            elif x in (19, 20):
                c.px(x, y, slate[3] if x == 19 else slate[2])
            else:
                c.px(x, y, slate[1] if y < 21 else slate[0])

    # 4 Clawed Stone Talons gripping OVER the front cornice slab edge (y=23..26)
    for tx, bright_side in [(9, True), (12, True), (19, False), (22, False)]:
        knuckle = stone[6] if bright_side else stone[4]
        mid_claw = stone[5] if bright_side else slate[3]
        c.row_span(tx, 23, [knuckle, mid_claw])
        c.row_span(tx, 24, [knuckle, slate[2]])
        c.row_span(tx, 25, [mid_claw, slate[0]])
        c.px(tx, 26, slate[0])

    # Fierce Horned Gargoyle Head, Ruby/Amber Eyes & Fanged Snarl (y=5..15)
    c.plot_points([(10, 5), (11, 6), (12, 7)], stone[6])
    c.plot_points([(10, 6), (11, 7), (12, 8)], slate[3])
    c.plot_points([(21, 5), (20, 6), (19, 7)], stone[5])
    c.plot_points([(21, 6), (20, 7), (19, 8)], slate[2])
    c.plot_colored([
        (9, 5, slate[0]), (22, 5, slate[0]),
        (9, 9, stone[5]), (10, 9, slate[4]), (9, 10, slate[0]),
        (22, 9, slate[3]), (21, 9, slate[2]), (22, 10, slate[0]),
    ])

    c.hline(13, 18, 7, slate[0])
    c.row_span(11, 8, [slate[0], stone[5], stone[5], stone[5], stone[5], stone[5], slate[4], slate[4], slate[4], slate[0]])
    c.row_span(11, 9, [slate[0], stone[6], stone[6], stone[6], stone[6], stone[4], stone[4], stone[4], stone[4], slate[0]])
    c.row_span(11, 10, [slate[0], stone[4], slate[2], slate[2], slate[2], slate[2], slate[2], slate[2], slate[3], slate[0]])
    c.row_span(11, 11, [slate[0], ink[0], red[4], brass[4], stone[4], slate[3], brass[3], red[3], ink[0], slate[0]])
    c.row_span(11, 12, [slate[0], stone[5], stone[5], stone[6], stone[5], slate[4], slate[4], slate[3], slate[2], slate[0]])
    c.row_span(12, 13, [slate[0], stone[6], ink[0], ink[0], ink[0], ink[0], stone[5], slate[0]])
    c.row_span(13, 14, [slate[3], slate[2], slate[2], slate[2], slate[2], slate[1]])
    c.plot_colored([(11, 14, moss[3]), (12, 14, moss[3]), (11, 15, moss[3]), (10, 15, moss[2])])

    return c


# ==============================================================================
# 6. gm-w12-withered-bench-urn.png (3x2 tiles = 48x32 px — 깨진 석조 화분과 정원 벤치)
# ==============================================================================
def build_withered_bench_urn(pal: PaletteBank) -> PixelCanvas:
    """
    Atmospheric courtyard vignette (48x32):
      - Left/Center (x=2..31, y=5..30): Victorian scrollwork wrought-iron & weathered
        oak-slat garden bench with clear 3/4 slatted seat (y=16..22), triple-arched
        filigree backrest, scrolled armrests, cabriole legs & fallen crimson/dead leaves.
      - Right (x=33..46, y=4..30): Cracked fluted classical stone garden urn with
        3/4 soil mouth, missing rim shard on ground, trailing dead ivy & withered roses.
    """
    c = PixelCanvas(48, 32, pal)
    kuro = pal["kuro"]
    steel = pal["steel"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    darkwood = pal["darkwood"]
    stone = pal["stone"]
    slate = pal["slate"]
    pavement = pal["pavement"]
    soil = pal["soil"]
    moss = pal["moss"]
    foliage = pal["foliage"]
    straw = pal["straw"]
    cha = pal["cha"]
    maple = pal["maple"]
    red = pal["red"]
    orange = pal["orange"]
    ink = pal["ink"]

    # --- 1. Ground Contact Shadows, Fallen Rim Shard & Scattered Leaves (y=27..30) ---
    c.hline(4, 30, 28, kuro[0])
    c.hline(3, 31, 29, ink[0])
    c.hline(5, 30, 30, pavement[0])
    c.hline(34, 46, 29, ink[0])
    c.hline(35, 45, 30, kuro[0])
    c.plot_colored([
        (33, 29, pavement[0]), (47, 29, pavement[0]),
        (12, 29, maple[3]), (13, 29, red[2]), (23, 28, straw[3]), (24, 29, cha[4]),
    ])

    # --- 2. Victorian Filigree Wrought-Iron Backrest & Under-Frame (x=4..29, y=5..28) ---
    for lx in (6, 16, 27):
        c.vline(lx, 22, 27, kuro[1])
        c.vline(lx + 1, 22, 27, kuro[0])
    c.hline(4, 29, 25, kuro[2])
    c.hline(4, 29, 26, kuro[0])
    c.plot_points([(11, 23), (10, 24), (12, 24), (22, 23), (21, 24), (23, 24)], kuro[2])

    for y in range(8, 17):
        c.row_span(4, y, [steel[4] if y < 13 else steel[3], kuro[0]])
        c.row_span(28, y, [steel[3] if y < 12 else kuro[2], kuro[0]])

    crest_top = [
        (5, 8), (6, 8), (7, 7), (8, 7), (9, 6), (10, 6), (11, 6), (12, 7),
        (13, 8), (14, 8), (15, 7), (16, 6), (17, 6), (18, 7), (19, 8), (20, 8),
        (21, 7), (22, 6), (23, 6), (24, 6), (25, 7), (26, 7), (27, 8), (28, 8),
    ]
    for cx, cy in crest_top:
        c.px(cx, cy, steel[4] if cx < 20 else steel[3])
        c.px(cx, cy + 1, kuro[0])
    c.row_span(16, 5, [steel[5], kuro[1]])
    c.hline(5, 28, 15, kuro[1])

    # Openwork Victorian filigree scrollwork inside backrest (transparent air gaps!)
    for sx in (10, 16, 17, 23):
        c.vline(sx, 8, 14, kuro[2] if sx in (10, 16) else kuro[1])
    c.plot_colored([
        (7, 10, steel[3]), (8, 9, kuro[2]), (8, 11, steel[3]), (9, 12, kuro[1]), (7, 13, kuro[2]),
        (12, 10, kuro[2]), (13, 11, steel[3]), (14, 10, kuro[2]), (13, 13, kuro[1]),
        (19, 10, kuro[2]), (20, 11, steel[3]), (21, 10, kuro[2]), (20, 13, kuro[1]),
        (25, 9, kuro[2]), (26, 10, steel[3]), (25, 11, kuro[2]), (24, 12, kuro[1]), (26, 13, kuro[1]),
        (6, 7, moss[3]), (7, 7, moss[3]), (6, 8, moss[3]), (5, 8, moss[2]), (7, 8, moss[2]), (8, 8, moss[2]),
    ])

    # --- 3. Clear 3/4 Slatted Weathered Oak Seat & Cast-Iron Armrests (y=12..29) ---
    for sy, is_slat in [(16, True), (17, False), (18, True), (19, False), (20, True), (21, True)]:
        for x in range(4, 30):
            if not is_slat:
                c.px(x, sy, kuro[2] if x in (16, 17) else (darkwood[1] if x < 22 else darkwood[0]))
            elif x in (16, 17) and sy in (16, 18, 20):
                c.px(x, sy, steel[3] if x == 16 else kuro[2])
            else:
                knot = (x * 7 + sy * 3) % 11 == 0
                if sy == 21:
                    c.px(x, sy, wood[3] if x < 20 else darkwood[4])
                elif x < 14:
                    c.px(x, sy, cedar[4] if (sy == 20 and not knot) else (wood[3] if knot else wood[5]))
                elif x < 24:
                    c.px(x, sy, wood[3] if knot else wood[4])
                else:
                    c.px(x, sy, darkwood[4] if knot else wood[3])

    c.hline(4, 29, 22, darkwood[0])

    # Fallen crimson & dead autumn leaves + moss resting on the 3/4 wooden seat slats
    c.plot_colored([
        (9, 18, red[3]), (10, 18, maple[3]), (10, 19, maple[1]),
        (22, 16, straw[4]), (23, 17, orange[3]), (24, 17, cha[3]),
        (25, 19, moss[3]), (26, 19, moss[2]),
    ])

    # Scrolled Cast-Iron Armrests & Front Cabriole Legs (Left x=2..4, Right x=29..31)
    for side_x, is_left in ((2, True), (29, False)):
        c.row_span(side_x + 1, 12, [steel[4] if is_left else steel[3], kuro[1]])
        c.row_span(side_x, 13, [steel[5] if is_left else steel[3], steel[4] if is_left else kuro[2], kuro[0]])
        c.row_span(side_x, 14, [steel[4] if is_left else steel[3], kuro[2], kuro[0]])
        c.row_span(side_x, 15, [kuro[2], steel[3] if is_left else kuro[2]])
        c.row_span(side_x + 1, 16, [steel[4] if is_left else kuro[2], kuro[0]])
        for y in range(17, 29):
            c.row_span(side_x + 1, y, [
                steel[4] if (is_left and y < 24) else (steel[3] if is_left else kuro[3]),
                kuro[0],
            ])
        c.px(side_x, 28, steel[3] if is_left else kuro[2])

    # --- 4. Cracked Fluted Classical Stone Garden Urn (x=33..46, y=9..29) ---
    c.hline(35, 43, 24, stone[0])
    c.hline(35, 40, 25, stone[5])
    c.hline(41, 43, 25, stone[4])
    c.plot_colored([(34, 25, stone[0]), (44, 25, slate[0])])

    for y in range(26, 29):
        c.px(34, y, stone[0])
        for x in range(35, 44):
            if x < 39:
                c.px(x, y, stone[4] if y == 26 else stone[3])
            elif x < 42:
                c.px(x, y, stone[3] if y == 26 else slate[2])
            else:
                c.px(x, y, slate[2] if y == 26 else slate[1])
        c.px(44, y, slate[0])

    # Moss on plinth + Broken triangular stone rim shard lying on ground at (44..46, 27..29)
    c.plot_colored([
        (35, 27, moss[3]), (36, 27, moss[3]), (35, 28, moss[3]), (36, 28, moss[1]),
        (44, 27, stone[5]), (45, 27, stone[4]), (46, 28, slate[2]),
        (44, 28, stone[3]), (45, 28, slate[1]), (46, 29, slate[0]),
    ])

    # Waisted classical urn stem & collar (x=36..42, y=21..24)
    c.hline(36, 42, 21, slate[0])
    for y in (22, 23):
        c.row_span(37, y, [stone[0], stone[5] if y == 22 else stone[4], stone[3], slate[2], slate[0]])
    c.hline(36, 42, 24, stone[3])
    c.plot_colored([(36, 24, stone[4]), (42, 24, slate[1])])

    # Wide Fluted Classical Urn Bowl (y=12..20) with missing chipped right rim
    bowl_widths = {
        12: (33, 43), 13: (33, 44), 14: (33, 45), 15: (33, 45),
        16: (34, 45), 17: (34, 44), 18: (35, 44), 19: (35, 43), 20: (36, 42),
    }
    for y, (bx0, bx1) in bowl_widths.items():
        c.px(bx0, y, stone[0])
        c.px(bx1, y, slate[0])
        for x in range(bx0 + 1, bx1):
            rib = (x % 2 == 1)
            if x <= 36:
                c.px(x, y, stone[6] if rib else stone[4])
            elif x <= 39:
                c.px(x, y, stone[5] if rib else stone[3])
            elif x <= 42:
                c.px(x, y, stone[3] if rib else slate[2])
            else:
                c.px(x, y, slate[2] if rib else slate[1])

    # 3/4 Elliptical Molded Urn Rim & Dark Potting Soil Mouth (y=9..12)
    c.hline(35, 42, 9, stone[0])
    c.row_span(34, 10, [stone[5], stone[4], soil[1], soil[1], soil[1], soil[1], soil[1], soil[1], stone[3], slate[0]])
    c.row_span(33, 11, [stone[0], stone[6], soil[2], soil[0], soil[0], soil[0], soil[0], soil[0], soil[1], slate[1], ink[0]])
    c.row_span(34, 12, [stone[6], stone[5], stone[5], stone[5], stone[5], stone[5], stone[5], stone[4], ink[0]])

    # Jagged Diagonal Crack descending down the fluted stone bowl (y=12..18)
    for kx, ky in [(42, 12), (41, 13), (41, 14), (40, 15), (40, 16), (39, 17), (39, 18), (42, 15), (43, 16)]:
        c.px(kx, ky, ink[0])
        if kx + 1 < 45:
            c.px(kx + 1, ky, stone[4])

    # --- 5. Trailing Dead Ivy Vines & Withered Gothic Roses Spilling from Urn ---
    c.plot_colored([
        (37, 10, darkwood[2]), (36, 9, cha[2]), (36, 8, straw[1]), (35, 7, darkwood[2]),
        (39, 10, darkwood[1]), (39, 9, straw[2]), (39, 8, straw[1]), (39, 7, cha[2]), (39, 6, darkwood[2]),
        (40, 10, cha[2]), (41, 9, darkwood[2]), (42, 8, straw[1]), (43, 7, cha[2]),
        (41, 11, darkwood[2]), (43, 10, straw[1]), (44, 10, cha[2]),
    ])

    for wx, wy in [(35, 6), (39, 4), (43, 6), (45, 9)]:
        c.px(wx, wy + 1, straw[1])
        c.row_span(wx - 1, wy, [red[2], maple[2], maple[0]])
        c.row_span(wx - 1, wy - 1, [maple[3], red[3]])

    c.plot_colored([
        (35, 12, moss[2]), (34, 13, moss[3]), (35, 14, straw[2]), (34, 15, moss[1]), (35, 16, foliage[1]),
        (42, 11, moss[2]), (43, 12, moss[3]), (44, 13, straw[2]), (43, 14, foliage[1]),
        (44, 15, moss[2]), (45, 16, straw[1]), (44, 17, moss[1]), (45, 18, cha[2]),
        (44, 19, moss[2]), (45, 20, straw[2]), (44, 21, moss[0]),
    ])

    return c


# ==============================================================================
# Batch Runner
# ==============================================================================
def main() -> None:
    pal = PaletteBank(PALETTE_PATH)
    STAGE_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("gm-w12-gas-streetlamp.png", build_gas_streetlamp),
        ("gm-w12-stone-iron-fence-v.png", build_stone_iron_fence_v),
        ("gm-w12-thorny-rose-hedge.png", build_thorny_rose_hedge),
        ("gm-w12-courtyard-well-cursed.png", build_courtyard_well_cursed),
        ("gm-w12-gargoyle-plinth.png", build_gargoyle_plinth),
        ("gm-w12-withered-bench-urn.png", build_withered_bench_urn),
    ]

    print(f"Generating {len(builders)} Gothic Courtyard Gold Standard sprites -> {STAGE_DIR}")
    for filename, fn in builders:
        canvas = fn(pal)
        out_file = STAGE_DIR / filename
        canvas.save(out_file)
        opaque = sum(1 for row in canvas.buf for px in row if px[3] == 255)
        print(f"  [OK] {filename:34s} {canvas.w:2d}x{canvas.h:<2d} opaque={opaque:4d}")


if __name__ == "__main__":
    main()
