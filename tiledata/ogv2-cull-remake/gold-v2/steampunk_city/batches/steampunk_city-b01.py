#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for steampunk_city-b01 (10 items).

Every sprite is individually hand-authored with custom geometry, rich Victorian
steampunk materials (riveted iron, polished brass, copper piping, verdigris,
walnut cabinetry, glowing firelight, amber ale glass), clear 3/4 orthographic
top-down depth, material-keyed dark outlines (zero #000000), binary alpha, and
100% locked colors from fable-city.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "steampunk_city-b01_out"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Bounds-safe RGBA pixel canvas locked strictly to fable-city palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def span_fill(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. sp-bar-counter (64x32) — 선술집 바(놋쇠 난간 + 잔)
# ---------------------------------------------------------------------------
def draw_bar_counter() -> None:
    c = Canvas(64, 32)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    steel = R["steel"]
    brass = R["yellow"]
    copper = R["orange"]
    glass = R["glass"]
    white = R["white"]
    cream = R["cream"]
    green = R["green"]
    red = R["red"]

    # Grounded contact shadow (bottom & right overhang)
    c.hline(4, 62, 30, ink[0])
    c.hline(6, 61, 31, ink[0])
    c.vline(61, 16, 30, ink[0])
    c.vline(62, 18, 29, ink[0])

    # Countertop 3/4 horizontal slab (y=8..15, 8px deep!) with chamfered ends
    # Outer darkwood outline of counter top
    c.hline(3, 60, 7, dwood[0])
    c.px(2, 8, dwood[0])
    c.px(61, 8, dwood[0])
    c.vline(2, 8, 15, dwood[0])
    c.vline(61, 8, 15, dwood[0])

    # Walnut plank countertop surface (y=8..13)
    for y in range(8, 14):
        for x in range(3, 61):
            # Subtle warm wood grain & upper-left sheen
            base = wood[4] if (x + y * 3) % 11 != 0 else wood[3]
            if y in (8, 9) and x < 42:
                base = wood[5] if (x % 7 != 0) else cedar[3]
            elif y == 11:
                # Plank seam line across walnut top
                base = wood[2] if x % 9 != 4 else wood[3]
            elif y in (12, 13):
                base = cedar[3] if x < 48 else wood[4]
            # Diagonal sheen streak
            if 18 <= x - y <= 21 or 38 <= x - y <= 40:
                if y != 11:
                    base = cedar[4]
            c.px(x, y, base)

    # Folded linen bar towel resting on walnut counter (x=41..45, y=10..13)
    c.span_fill(41, 10, 44, 12, cream[5])
    c.hline(41, 43, 10, white[6])
    c.hline(41, 44, 12, cream[3])
    c.vline(45, 11, 12, dwood[1])

    # Beveled mahogany front bullnose edge (y=14..15) + eave shadow (y=16)
    c.hline(3, 46, 14, cedar[4])
    c.hline(47, 60, 14, wood[5])
    c.hline(3, 60, 15, wood[1])
    # Riveted brass corner bumpers on counter bullnose
    for bx in (2, 3, 4, 59, 60, 61):
        c.px(bx, 14, brass[4] if bx < 10 else brass[3])
        c.px(bx, 15, brass[1])
    c.px(3, 8, brass[3])
    c.px(60, 8, brass[2])

    # Rear raised brass gallery rail ("놋쇠 난간") along back & side edges of bar top
    # Side return rails
    c.vline(4, 5, 11, brass[3])
    c.vline(59, 5, 11, brass[2])
    c.px(4, 5, brass[5])
    c.px(59, 5, brass[4])
    # Horizontal upper brass gallery bar (y=5..6)
    c.hline(4, 59, 5, brass[4])
    c.hline(5, 42, 5, brass[5])
    c.hline(4, 59, 6, brass[1])
    # Turned brass stanchion posts anchoring gallery rail into walnut top (y=5..8)
    for px_x in (4, 15, 26, 37, 48, 59):
        c.vline(px_x, 5, 8, brass[3])
        c.px(px_x, 5, brass[5])
        c.px(px_x, 8, dwood[1])

    # Front vertical cabinet body (y=16..28, x=3..60)
    c.vline(3, 16, 29, dwood[0])
    c.vline(60, 16, 29, dwood[0])
    # Deep eave shadow directly under countertop bullnose
    c.hline(4, 59, 16, dwood[0])
    c.hline(4, 59, 17, dwood[1])

    # Fill cabinet wall base
    c.span_fill(4, 18, 59, 26, wood[2])

    # Four carved walnut pilasters with brass rivet plates (x=4..6, 21..23, 40..42, 57..59)
    for px0 in (4, 21, 40, 57):
        c.vline(px0, 17, 26, wood[3])
        c.vline(px0 + 1, 17, 26, wood[4] if px0 < 50 else wood[3])
        c.vline(px0 + 2, 17, 26, dwood[1])
        # Brass rosette plates at top & bottom of each pilaster
        c.px(px0 + 1, 18, brass[4])
        c.px(px0 + 1, 19, brass[2])
        c.px(px0 + 1, 25, brass[3])

    # Three recessed Victorian wainscoted bays (7..20, 24..39, 43..56)
    bays = [(7, 20), (24, 39), (43, 56)]
    for bx0, bx1 in bays:
        # Outer sunken shadow frame
        c.hline(bx0, bx1, 18, dwood[0])
        c.vline(bx0, 18, 25, dwood[0])
        c.hline(bx0, bx1, 25, wood[4])
        c.vline(bx1, 19, 25, wood[3])
        # Vertical beadboard walnut slats inside panel
        for sx in range(bx0 + 1, bx1):
            tone = wood[3] if (sx - bx0) % 3 == 1 else (wood[2] if (sx - bx0) % 3 == 2 else dwood[2])
            c.vline(sx, 19, 24, tone)
        # Brass corner rivets inside panel
        c.px(bx0 + 1, 19, brass[3])
        c.px(bx1 - 1, 19, brass[2])

    # Decorative copper steam-warmer pipe & mini pressure gauge across center bay (x=25..38)
    c.hline(25, 38, 21, copper[4])
    c.hline(25, 38, 22, copper[1])
    # Mini round pressure gauge in center of middle bay (x=30..33, y=20..23)
    c.span_fill(30, 20, 33, 23, brass[2])
    c.px(30, 20, brass[4])
    c.px(31, 21, cream[6])
    c.px(32, 21, cream[5])
    c.px(31, 22, cream[4])
    c.px(32, 22, red[3])

    # Cast-iron kickplate plinth (y=27..28)
    c.hline(3, 60, 27, kuro[1])
    c.hline(3, 60, 28, kuro[0])

    # Projecting lower brass customer footrail ("놋쇠 발걸이", y=28..29)
    c.hline(5, 58, 28, brass[4])
    c.hline(6, 40, 28, brass[5])
    c.hline(5, 58, 29, brass[1])
    for fx in (6, 22, 41, 57):
        c.px(fx, 27, kuro[2])
        c.px(fx, 28, brass[5])
        c.px(fx, 29, kuro[1])
        c.px(fx, 30, kuro[0])

    # --- PROPS ON TOP OF BAR (breaking silhouette cleanly above y=5..8) ---
    # A) Steampunk Twin-Tap Brass Beer Engine (x=9..18, y=1..11)
    # Walnut & brass mounting plinth on counter
    c.span_fill(11, 9, 16, 11, kuro[1])
    c.hline(11, 16, 9, steel[4])
    c.hline(10, 17, 12, dwood[1])  # contact shadow on walnut top
    # Pressurized copper barrel column (x=12..15, y=3..9)
    c.vline(12, 3, 9, copper[1])
    c.vline(13, 3, 9, copper[4])
    c.vline(14, 3, 9, copper[3])
    c.vline(15, 3, 9, copper[1])
    c.hline(12, 15, 3, brass[4])
    c.px(13, 2, brass[5])
    c.px(14, 2, brass[3])
    # Tiny white gauge on beer tower
    c.px(13, 5, cream[6])
    c.px(14, 5, brass[3])
    # Twin mahogany/red tap handles rising at y=1..3 + swan-neck spouts
    c.vline(11, 1, 3, red[3])
    c.px(11, 1, brass[5])
    c.px(10, 4, brass[4])
    c.px(10, 5, brass[3])
    c.vline(16, 1, 3, red[2])
    c.px(16, 1, brass[4])
    c.px(17, 4, brass[3])
    c.px(17, 5, brass[2])

    # B) Frothy Amber Ale Mug #1 (x=27..31, y=5..12)
    c.hline(28, 30, 5, white[6])
    c.hline(27, 30, 6, white[5])
    c.px(27, 5, cream[5])
    # Glass mug body with glowing golden ale
    c.vline(27, 7, 11, glass[4])
    c.vline(30, 7, 11, copper[1])
    for my in range(7, 11):
        c.px(28, my, brass[4] if my < 9 else copper[4])
        c.px(29, my, copper[3])
    c.hline(27, 30, 11, glass[2])
    c.hline(28, 31, 12, dwood[1])  # mug shadow on counter
    # Mug handle on right
    c.px(31, 7, glass[4])
    c.px(31, 8, glass[3])
    c.px(31, 9, glass[2])

    # C) Frothy Amber Ale Mug #2 (x=34..38, y=6..13)
    c.hline(35, 37, 6, white[6])
    c.hline(35, 37, 7, cream[5])
    c.vline(35, 8, 12, glass[5])
    c.vline(37, 8, 12, copper[2])
    for my in range(8, 12):
        c.px(36, my, brass[4] if my == 8 else copper[4])
    c.hline(35, 37, 12, glass[2])
    c.hline(35, 38, 13, dwood[1])
    c.px(38, 9, glass[3])
    c.px(38, 10, glass[2])

    # D) Dark Green Spirits Bottle & Brass Goblet (x=49..55, y=3..12)
    # Cork & bottle neck
    c.px(50, 2, cedar[4])
    c.vline(50, 3, 5, green[2])
    c.px(50, 4, green[4])
    # Bottle body (x=49..51, y=6..11)
    c.vline(49, 6, 11, green[3])
    c.vline(50, 6, 11, green[2])
    c.vline(51, 6, 11, green[0])
    c.px(49, 6, green[4])
    # Cream bottle label
    c.px(49, 8, cream[5])
    c.px(50, 8, cream[6])
    c.px(49, 9, cream[4])
    c.px(50, 9, red[3])
    c.hline(49, 52, 12, dwood[1])
    # Small brass goblet next to bottle (x=54..56, y=8..12)
    c.hline(54, 56, 8, brass[5])
    c.hline(54, 56, 9, brass[3])
    c.px(55, 10, brass[2])
    c.hline(54, 56, 11, brass[4])
    c.hline(55, 57, 12, dwood[1])

    c.save("sp-bar-counter")


# ---------------------------------------------------------------------------
# 2. sp-barrel-rack (32x32) — 술통 받침대(받침 위 세운 술통 둘 + 꼭지)
# ---------------------------------------------------------------------------
def draw_barrel_rack() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    steel = R["steel"]
    brass = R["yellow"]
    copper = R["orange"]

    # Grounded contact shadow under trestle rack & drip pans
    c.hline(3, 29, 30, ink[0])
    c.hline(4, 28, 31, ink[0])
    c.hline(2, 29, 29, ink[0])

    # Lower trestle rack shelf & splayed iron legs (y=21..30)
    # Rear cross-rail shadow
    c.hline(4, 27, 24, dwood[0])
    # Lower wooden drip-shelf plank (y=26..27)
    c.hline(4, 27, 26, wood[3])
    c.hline(4, 27, 27, dwood[2])
    # Copper drip bowls under each barrel's spigot
    for dx in (7, 21):
        c.hline(dx, dx + 3, 26, copper[4])
        c.hline(dx, dx + 3, 27, copper[1])
        c.px(dx + 1, 26, brass[4])

    # Heavy oak & wrought-iron cradle beam (y=22..25)
    c.hline(2, 29, 22, dwood[0])
    c.hline(2, 29, 23, wood[4])
    c.hline(2, 29, 24, wood[2])
    c.hline(2, 29, 25, dwood[0])
    # Four riveted cast-iron trestle legs (x=3..5, 13..14, 17..18, 26..28)
    leg_spans = [(3, 5), (13, 14), (17, 18), (26, 28)]
    for lx0, lx1 in leg_spans:
        for lx in range(lx0, lx1 + 1):
            tone = steel[3] if lx == lx0 else (kuro[2] if lx < lx1 else kuro[0])
            c.vline(lx, 22, 29, tone)
        c.px(lx0, 23, brass[4])  # brass bolt head on iron bracket
        c.hline(lx0, lx1, 30, kuro[0])

    # Helper dedicated exclusively to these two curved upright oak casks
    def paint_upright_cask(cx0: int, has_gauge_bung: bool) -> None:
        # Cask width = 14px (cx0 .. cx0+13), height y=4..23
        # Curved stave profile per row y
        for y in range(6, 24):
            if y in (6, 7, 22, 23):
                inset = 1
            else:
                inset = 0
            xa = cx0 + inset
            xb = cx0 + 13 - inset
            for x in range(xa, xb + 1):
                rel = x - cx0
                if x == xa or x == xb:
                    col = dwood[0]
                elif rel in (1, 2):
                    col = wood[3]
                elif rel in (3, 4, 5):
                    col = cedar[4] if rel == 4 else wood[5]
                elif rel in (6, 7, 8):
                    col = wood[4] if rel != 7 else dwood[2]  # stave seam
                elif rel in (9, 10):
                    col = wood[2] if rel != 10 else dwood[1]
                else:
                    col = wood[1]
                # Additional vertical stave groove at rel==3 and rel==10
                if rel == 3 and y % 2 == 0:
                    col = wood[4]
                c.px(x, y, col)

        # Curved riveted iron hoops (dip +1px in center for 3/4 cylindrical depth!)
        for hy_base in (10, 17):
            for dx in range(0, 14):
                x = cx0 + dx
                sag = 1 if 3 <= dx <= 10 else 0
                hy = hy_base + sag
                if dx in (0, 13):
                    c.px(x, hy, kuro[0])
                    c.px(x, hy + 1, kuro[0])
                else:
                    top_c = steel[4] if 2 <= dx <= 5 else (steel[3] if dx <= 8 else kuro[2])
                    bot_c = kuro[1] if dx <= 8 else kuro[0]
                    c.px(x, hy, top_c)
                    c.px(x, hy + 1, bot_c)
                    if dx in (3, 7, 10):
                        c.px(x, hy, steel[5] if dx < 9 else steel[3])

        # Bottom curved chine rim (y=23..24)
        c.hline(cx0 + 2, cx0 + 11, 23, dwood[1])
        c.hline(cx0 + 3, cx0 + 10, 24, dwood[0])

        # 3/4 Elliptical Top Head (y=3..9 — 6px tall unmistakable ellipse!)
        # Outer darkwood stave chine ring
        c.hline(cx0 + 4, cx0 + 9, 3, dwood[0])
        c.hline(cx0 + 2, cx0 + 11, 4, dwood[0])
        c.hline(cx0 + 1, cx0 + 12, 5, dwood[1])
        c.hline(cx0 + 1, cx0 + 12, 8, dwood[0])
        c.hline(cx0 + 3, cx0 + 10, 9, dwood[0])
        c.px(cx0 + 1, 6, dwood[0])
        c.px(cx0 + 12, 6, dwood[0])
        c.px(cx0 + 1, 7, dwood[0])
        c.px(cx0 + 12, 7, dwood[0])

        # Sunken oak lid interior (y=4..8)
        c.hline(cx0 + 4, cx0 + 9, 4, wood[3])
        c.hline(cx0 + 2, cx0 + 11, 5, cedar[3])
        c.hline(cx0 + 2, cx0 + 11, 6, wood[4])  # plank joint shadow on row 6
        c.hline(cx0 + 2, cx0 + 8, 6, cedar[4])
        c.hline(cx0 + 2, cx0 + 11, 7, cedar[3])
        c.hline(cx0 + 3, cx0 + 10, 8, cedar[4])
        # Rim top highlight on front/left chine lip
        c.hline(cx0 + 3, cx0 + 8, 8, cedar[5])

        if has_gauge_bung:
            # Brass pressure relief valve & copper bung on left cask lid
            c.px(cx0 + 6, 6, brass[2])
            c.px(cx0 + 7, 6, brass[4])
            c.px(cx0 + 6, 5, brass[5])
            c.px(cx0 + 7, 5, copper[3])
            c.px(cx0 + 6, 4, brass[4])
        else:
            # Iron-ringed oak bung stopper on right cask lid
            c.px(cx0 + 6, 6, kuro[2])
            c.px(cx0 + 7, 6, steel[4])
            c.px(cx0 + 6, 5, cedar[5])

        # Gleaming Brass Tap Spigot ("꼭지") jutting out front-center (y=18..23)
        sx = cx0 + 6
        # Dark-rimmed round brass bung plate on barrel front (x=sx..sx+2, y=20..21)
        c.px(sx - 1, 20, dwood[0])
        c.px(sx + 3, 20, dwood[0])
        c.span_fill(sx, 20, sx + 2, 21, brass[3])
        c.px(sx, 20, brass[5])
        c.px(sx + 2, 21, copper[2])
        # Crisp T-handle valve key above stem (y=18..19)
        c.hline(sx, sx + 2, 18, brass[5])
        c.px(sx + 2, 18, brass[3])
        c.px(sx + 1, 19, brass[4])
        # Downward spigot spout nozzle & droplet glint
        c.px(sx + 1, 22, brass[4])
        c.px(sx + 1, 23, copper[3])
        c.px(sx + 1, 24, brass[5])

    paint_upright_cask(2, True)
    paint_upright_cask(16, False)

    c.save("sp-barrel-rack")


# ---------------------------------------------------------------------------
# 3. sp-bed (32x48) — 무쇠 틀 침대(누비 이불, 머리판 북쪽)
# ---------------------------------------------------------------------------
def draw_bed() -> None:
    c = Canvas(32, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    brass = R["yellow"]
    copper = R["orange"]
    cream = R["cream"]
    white = R["white"]
    red = R["red"]
    maple = R["maple"]
    dwood = R["darkwood"]

    # Grounded shadow under bed & casters (open under-bed clearance between front legs)
    c.span_fill(5, 42, 26, 43, ink[0])
    c.hline(7, 24, 44, ink[0])
    c.hline(3, 7, 46, ink[0])
    c.hline(25, 29, 46, ink[0])
    c.hline(4, 6, 47, ink[0])
    c.hline(26, 28, 47, ink[0])

    # --- NORTH WROUGHT-IRON HEADBOARD (y=1..15) ---
    # Left & right iron corner posts (x=3..5, x=26..28)
    for px0 in (3, 26):
        c.vline(px0, 4, 16, kuro[0])
        c.vline(px0 + 1, 4, 16, steel[3] if px0 == 3 else steel[2])
        c.vline(px0 + 2, 4, 16, kuro[1] if px0 == 3 else kuro[0])
        # Turned brass ball-and-collar finial at top of headboard posts (y=1..4)
        c.px(px0 + 1, 1, brass[5])
        c.hline(px0, px0 + 2, 2, brass[4])
        c.px(px0, 2, brass[5])
        c.px(px0 + 2, 2, brass[2])
        c.hline(px0, px0 + 2, 3, brass[2])
        c.px(px0 + 1, 4, brass[3])

    # Arched top iron rail of headboard (3/4 top edge bevel + front face)
    for x in range(6, 26):
        arch_y = 3 if 11 <= x <= 20 else (4 if 8 <= x <= 23 else 5)
        c.px(x, arch_y - 1, kuro[0])
        c.px(x, arch_y, steel[4] if x < 18 else steel[3])  # 3/4 top highlight
        c.px(x, arch_y + 1, kuro[2])
        c.px(x, arch_y + 2, kuro[0])

    # Dark backing shadow & vertical iron spindles inside headboard (y=6..12)
    c.span_fill(6, 6, 25, 12, ink[0])
    for sx in (7, 9, 11, 20, 22, 24):
        c.vline(sx, 6, 11, steel[2] if sx < 16 else kuro[3])
        c.px(sx, 7, brass[3])

    # Central brass steampunk gear-rosette crest in headboard (x=13..18, y=4..10)
    c.span_fill(14, 5, 17, 9, brass[2])
    c.px(13, 6, brass[4])
    c.px(13, 8, brass[3])
    c.px(18, 6, brass[2])
    c.px(18, 8, brass[1])
    c.px(15, 4, brass[5])
    c.px(16, 4, brass[4])
    c.px(15, 6, brass[5])
    c.px(16, 6, copper[4])
    c.px(15, 7, copper[3])
    c.px(16, 7, brass[3])

    # --- MATTRESS & PILLOWS (y=11..38, x=4..27) ---
    # Side iron frame rails running N-S
    c.vline(3, 15, 40, kuro[0])
    c.vline(28, 15, 40, kuro[0])

    # Linen mattress under-sheet base behind pillows
    c.span_fill(4, 11, 27, 17, cream[3])

    # Two plump cream-linen pillows (x=5..15, x=16..26, y=11..16)
    for p0, p1 in ((5, 15), (16, 26)):
        c.hline(p0 + 1, p1 - 1, 10, cream[1])
        for py in range(11, 16):
            for px_x in range(p0, p1 + 1):
                if px_x in (p0, p1) or py == 15:
                    tone = cream[2]
                elif py in (11, 12) and px_x < p1 - 2:
                    tone = white[6] if py == 11 else cream[6]
                elif px_x < p0 + 7:
                    tone = cream[5]
                else:
                    tone = cream[4]
                c.px(px_x, py, tone)
        # Subtle pillow dimple crease
        c.hline(p0 + 3, p1 - 3, 13, cream[4])
        c.px(p0 + 2, 12, white[6])

    # Folded-down cream & gold sheet collar (y=16..19)
    c.hline(4, 27, 16, cream[1])
    c.hline(4, 23, 17, cream[6])
    c.hline(24, 27, 17, cream[4])
    c.hline(4, 24, 18, cream[5])
    c.hline(25, 27, 18, cream[3])
    # Gold embroidered trim along sheet fold
    for x in range(4, 28):
        c.px(x, 19, brass[4] if x % 2 == 0 else brass[2])

    # Rich burgundy/crimson diamond-tufted Victorian quilt (y=20..36, x=4..27)
    for y in range(20, 37):
        for x in range(4, 28):
            # 4x4 quilted puff grid
            gx = (x - 4) % 5
            gy = (y - 20) % 5
            is_right_drape = x >= 25
            is_left_drape = x <= 5
            if gx == 0 and gy == 0 and 6 <= x <= 25 and 21 <= y <= 34:
                # Tufted button dimple with gold stitch
                col = brass[3] if (x + y) % 2 == 0 else maple[1]
            elif gx == 0 or gy == 0:
                # Quilt stitch channel
                col = maple[2] if not is_right_drape else maple[1]
            elif gx in (1, 2) and gy in (1, 2):
                # Upper-left puff highlight
                col = red[4] if (x < 21 and y < 33) else red[3]
            else:
                col = red[3] if x < 23 else maple[3]

            if is_left_drape:
                col = maple[3] if x == 5 else maple[1]
            elif is_right_drape:
                col = maple[2] if x == 25 else (maple[1] if x == 26 else maple[0])
            if y >= 35:
                # Front mattress curve turning downward toward footboard
                col = maple[2] if y == 35 else maple[1]
            c.px(x, y, col)

    # --- SOUTH WROUGHT-IRON FOOTBOARD & CASTERS (y=31..46) ---
    # Front iron corner posts (x=3..5, x=26..28) rising to brass finials at y=31..33
    for px0 in (3, 26):
        c.vline(px0, 34, 45, kuro[0])
        c.vline(px0 + 1, 34, 45, steel[3] if px0 == 3 else steel[2])
        c.vline(px0 + 2, 34, 45, kuro[1] if px0 == 3 else kuro[0])
        # Brass ball finial on footboard posts
        c.px(px0 + 1, 31, brass[5])
        c.hline(px0, px0 + 2, 32, brass[4])
        c.px(px0, 32, brass[5])
        c.px(px0 + 2, 32, brass[2])
        c.hline(px0, px0 + 2, 33, brass[1])
        # Brass caster wheel at bottom of post (y=45..46)
        c.px(px0 + 1, 45, brass[3])
        c.px(px0 + 1, 46, kuro[0])

    # Horizontal footboard top rail (y=34..35, 3/4 top edge + shadow)
    c.hline(6, 25, 34, steel[4])
    c.hline(6, 18, 34, steel[5])
    c.hline(6, 25, 35, kuro[1])

    # Visible front vertical edge of mattress & iron box-spring behind spindles (y=36..41)
    for x in range(6, 26):
        c.px(x, 36, maple[2] if x < 22 else maple[1])
        c.px(x, 37, maple[1])
        c.px(x, 38, cream[3] if x < 22 else cream[2])  # mattress ticking trim
        c.px(x, 39, kuro[2])
        c.px(x, 40, steel[2] if x % 4 == 0 else kuro[1])  # riveted iron bed rail
        c.px(x, 41, kuro[0])

    # Vertical footboard iron spindles & central small brass gear plate in front (y=36..40)
    for sx in (8, 11, 20, 23):
        c.vline(sx, 36, 40, steel[3] if sx < 16 else steel[2])
    c.span_fill(14, 36, 17, 39, brass[2])
    c.px(14, 36, brass[4])
    c.px(15, 37, brass[5])
    c.px(16, 38, copper[3])

    c.save("sp-bed")


# ---------------------------------------------------------------------------
# 4. sp-bench (32x16) — 무쇠 다리 나무 벤치
# ---------------------------------------------------------------------------
def draw_bench() -> None:
    c = Canvas(32, 16)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    steel = R["steel"]
    brass = R["yellow"]

    # Grounded contact shadow under feet & bench apron
    c.hline(3, 29, 14, ink[0])
    c.hline(2, 4, 15, ink[0])
    c.hline(15, 17, 15, ink[0])
    c.hline(27, 29, 15, ink[0])

    # Cast-iron backrest uprights (left x=3..4, center x=15..16, right x=27..28)
    for ux in (3, 15, 27):
        c.vline(ux, 1, 7, steel[3] if ux < 20 else steel[2])
        c.vline(ux + 1, 1, 7, kuro[1])
        c.px(ux, 1, brass[4])  # small brass finial rivet on iron upright

    # Two contoured walnut/cedar backrest slats (y=2..3 and y=5..6) with 1px open gap at y=4
    for sy, hi_c, mid_c in ((2, cedar[4], wood[4]), (5, cedar[3], wood[3])):
        c.hline(5, 26, sy, hi_c)
        c.hline(5, 26, sy + 1, mid_c)
        # Outline & iron center clamp
        c.px(4, sy, dwood[1])
        c.px(27, sy, dwood[0])
        c.px(15, sy, steel[3])
        c.px(16, sy, kuro[1])
        # Brass carriage bolt heads near ends
        c.px(6, sy, brass[4])
        c.px(25, sy, brass[3])

    # 1px dark iron gap between backrest slats (y=4) keeping uprights visible
    for ux in (3, 15, 27):
        c.px(ux, 4, steel[2])
        c.px(ux + 1, 4, kuro[0])

    # 3/4 Horizontal Seat Plane (y=7..11 — 5px deep unmistakable horizontal seat!)
    # Rear slat (y=7..8)
    c.hline(4, 27, 7, dwood[1])
    c.hline(5, 22, 7, wood[4])
    c.hline(23, 26, 7, wood[3])
    c.hline(4, 27, 8, cedar[3])
    # Slat seam groove (y=9) + front bullnose slat (y=9..10)
    for x in range(4, 28):
        c.px(x, 9, wood[2] if x % 3 == 0 else cedar[4])
    c.hline(4, 24, 10, cedar[5])  # crisp lit front edge of seat!
    c.hline(25, 27, 10, cedar[3])
    # Brass seat rivets
    for bx in (6, 15, 25):
        c.px(bx, 8, brass[3])
        c.px(bx, 10, brass[4])
    # Deep 1px underside seat shadow (y=11)
    c.hline(4, 27, 11, dwood[0])

    # Scrolled Victorian cast-iron armrests (left x=1..4, right x=27..30, y=5..11)
    # Left armrest scroll
    c.px(2, 5, steel[4])
    c.px(3, 5, steel[3])
    c.px(1, 6, kuro[0])
    c.px(2, 6, steel[5])
    c.px(3, 6, kuro[1])
    c.px(1, 7, kuro[0])
    c.px(2, 7, steel[3])
    c.px(2, 8, brass[4])  # brass scroll rosette
    c.px(3, 8, kuro[1])
    c.px(2, 9, steel[3])
    c.px(3, 9, kuro[2])
    c.px(2, 10, kuro[1])
    c.px(3, 10, steel[2])

    # Right armrest scroll
    c.px(28, 5, steel[3])
    c.px(29, 5, kuro[1])
    c.px(28, 6, kuro[1])
    c.px(29, 6, steel[4])
    c.px(30, 6, kuro[0])
    c.px(29, 7, steel[2])
    c.px(30, 7, kuro[0])
    c.px(28, 8, kuro[1])
    c.px(29, 8, brass[3])
    c.px(28, 9, kuro[2])
    c.px(29, 9, steel[2])
    c.px(28, 10, kuro[1])
    c.px(29, 10, kuro[0])

    # Front & rear cast-iron legs (rear legs tucked inward & darker for 3/4 depth)
    # Rear legs (y=12..13)
    c.vline(5, 12, 13, kuro[0])
    c.vline(26, 12, 13, kuro[0])
    # Front cabriole iron legs (y=11..14)
    for lx in (2, 15, 28):
        c.vline(lx, 11, 14, steel[3] if lx < 20 else steel[2])
        c.vline(lx + 1, 11, 14, kuro[0])
        c.px(lx, 14, steel[4] if lx == 2 else steel[2])

    c.save("sp-bench")


# ---------------------------------------------------------------------------
# 5. sp-boiler (48x48) — 세운 보일러(리벳 원통 + 화실 문 불빛 + 압력계)
# ---------------------------------------------------------------------------
def draw_boiler() -> None:
    c = Canvas(48, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    pave = R["pavement"]
    brass = R["yellow"]
    copper = R["orange"]
    red = R["red"]
    cream = R["cream"]
    glass = R["glass"]
    cha = R["cha"]

    # Grounded contact shadow under octagonal hearth base & side pipe supports
    c.ellipse_fill(24.5, 44.5, 18.5, 3.0, ink[0])
    c.hline(8, 42, 46, ink[0])

    # --- STEPPED OCTAGONAL MASONRY & CAST-IRON PLINTH (y=38..46, x=8..39) ---
    # 3/4 visible upper stone/iron ledge (y=38..40)
    c.hline(10, 37, 38, kuro[0])
    c.hline(9, 38, 39, pave[4])
    c.hline(9, 24, 39, pave[5])
    c.hline(8, 39, 40, pave[3])
    # Vertical plinth blocks (y=41..44)
    for y in range(41, 45):
        for x in range(8, 40):
            if x in (8, 39) or y == 44:
                col = kuro[0]
            elif x < 14:
                col = pave[3]
            elif x < 29:
                col = pave[2] if (x % 6 != 0) else kuro[1]
            else:
                col = pave[1] if (x % 6 != 0) else kuro[0]
            c.px(x, y, col)
    # Bolted iron hold-down lugs on plinth corners
    for bx in (11, 23, 35):
        c.px(bx, 40, brass[3])
        c.px(bx, 41, kuro[2])
    c.hline(9, 38, 45, kuro[0])

    # --- CYLINDRICAL RIVETED BOILER VESSEL (x=11..36, y=8..39) ---
    for y in range(11, 40):
        # Slight curve at bottom seam (y=39)
        xa, xb = (12, 35) if y == 39 else (11, 36)
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                col = kuro[0]
            elif x == 12:
                col = steel[2]
            elif 13 <= x <= 15:
                col = steel[4]
            elif 16 <= x <= 18:
                col = steel[5] if x == 17 else steel[4]
            elif 19 <= x <= 25:
                col = ibushi[3] if x < 23 else steel[2]
            elif 26 <= x <= 31:
                col = steel[1] if x < 29 else kuro[2]
            elif 32 <= x <= 34:
                col = kuro[1]
            else:
                col = cha[2]  # warm copper bounce on right edge
            c.px(x, y, col)

    # 3/4 Elliptical Domed Top Head of Boiler Drum (x=11..36, y=6..14 — 9px tall dome!)
    c.ellipse_fill(23.5, 10.5, 12.6, 4.3, steel[3])
    c.ellipse_fill(21.5, 9.8, 9.0, 3.0, steel[4])
    c.ellipse_fill(19.0, 9.2, 5.2, 1.8, steel[5])
    # Crisp dark outline along upper dome arc
    for x in range(12, 36):
        dx = (x - 23.5) / 12.6
        if abs(dx) <= 1.0:
            y_top = int(round(10.5 - 4.3 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.px(x, y_top, kuro[0])
    # Riveted crown chine band curving around top of cylinder (y=13..15)
    for x in range(11, 37):
        sag = 1 if 16 <= x <= 31 else (0 if 13 <= x <= 34 else -1)
        by = 14 + sag
        if x in (11, 36):
            c.px(x, by, kuro[0])
        else:
            c.px(x, by, steel[4] if x < 22 else kuro[2])
            c.px(x, by + 1, kuro[1] if x < 25 else kuro[0])
            if x % 3 == 1:
                c.px(x, by, steel[6] if x < 22 else steel[3])

    # Mid & Lower Curved Riveted Girth Bands (y=23..24 and y=37..38)
    for base_y in (23, 37):
        for x in range(11, 37):
            sag = 1 if 16 <= x <= 31 else 0
            by = base_y + sag
            if x in (11, 36):
                c.px(x, by, kuro[0])
            else:
                c.px(x, by, steel[4] if x < 21 else (steel[2] if x < 29 else kuro[1]))
                c.px(x, by + 1, kuro[1] if x < 26 else kuro[0])
                if x % 3 == 0:
                    c.px(x, by, brass[4] if base_y == 23 and x < 24 else steel[5] if x < 24 else steel[3])

    # Vertical riveted boiler plate seam on right-front (x=30)
    for y in range(16, 37, 3):
        c.px(30, y, steel[3])
        c.px(31, y, kuro[0])

    # --- CENTRAL BRASS STEAM DOME & EXHAUST FLUE STACK (x=19..28, y=1..9) ---
    # Brass collar base sitting on boiler dome (y=6..9)
    c.span_fill(19, 6, 28, 9, brass[2])
    c.hline(20, 27, 9, brass[1])
    c.vline(19, 6, 8, brass[1])
    c.vline(20, 6, 8, brass[4])
    c.vline(21, 6, 8, brass[5])
    c.vline(27, 6, 8, copper[1])
    c.vline(28, 6, 8, kuro[0])
    # Upper dark iron exhaust stack with 3/4 elliptical opening (x=20..27, y=1..6)
    c.span_fill(21, 2, 26, 5, kuro[2])
    c.vline(21, 2, 5, kuro[0])
    c.vline(22, 2, 5, steel[4])
    c.vline(23, 2, 5, steel[3])
    c.vline(26, 2, 5, kuro[0])
    # Flared 3/4 elliptical flue mouth at y=1..4
    c.hline(21, 26, 1, steel[4])
    c.hline(20, 27, 2, steel[3])
    c.px(20, 2, kuro[0])
    c.px(27, 2, kuro[0])
    c.hline(21, 26, 2, ink[0])  # hollow dark flue interior
    c.hline(21, 26, 3, kuro[0])
    c.hline(20, 27, 3, steel[4])
    c.hline(22, 25, 3, ink[0])
    c.hline(21, 26, 4, steel[4])

    # --- LARGE ROUND BRASS PRESSURE GAUGE (x=19..27, y=15..22) ---
    # Brass bezel
    c.ellipse_fill(23.0, 18.5, 4.2, 3.8, brass[2])
    for gx, gy in ((20, 16), (21, 15), (22, 15), (23, 15), (19, 17), (19, 18)):
        c.px(gx, gy, brass[5])
    c.px(26, 20, copper[1])
    c.px(25, 21, copper[1])
    # Cream dial interior (x=21..25, y=17..20)
    c.span_fill(21, 17, 25, 20, cream[6])
    c.px(21, 17, cream[4])
    c.px(25, 17, red[3])  # red high-pressure zone!
    c.px(25, 18, red[4])
    # Dark pressure needle pointing upper-right
    c.px(23, 19, ink[0])
    c.px(24, 18, ink[0])
    c.px(22, 20, cream[4])

    # --- ARCHED CAST-IRON FIREBOX DOOR WITH GLOWING COAL FIRE (x=16..31, y=25..37) ---
    # Outer arched iron frame
    c.hline(18, 29, 25, kuro[0])
    c.hline(17, 30, 26, steel[3])
    c.span_fill(16, 27, 31, 36, kuro[1])
    c.vline(16, 27, 36, kuro[0])
    c.vline(31, 27, 36, kuro[0])
    c.vline(17, 27, 35, steel[3])
    # Heavy iron hinges on left (x=15..16) & latch handle on right (x=31..32)
    for hy in (28, 33):
        c.px(15, hy, steel[4])
        c.px(16, hy, brass[3])
    c.px(31, 30, brass[4])
    c.px(32, 30, brass[2])
    c.px(32, 31, kuro[0])

    # Glowing coal fire inside furnace grate (x=18..29, y=27..35)
    for fy in range(27, 36):
        for fx in range(18, 30):
            # Arched top corner cutoff
            if fy == 27 and fx in (18, 29):
                c.px(fx, fy, kuro[0])
                continue
            # Vertical dark cast-iron damper/grate bars at x=20, 23, 26, 28
            if fx in (20, 23, 26) and fy >= 29:
                c.px(fx, fy, kuro[0] if fy < 34 else red[1])
            else:
                # Fire gradient: white-yellow hot heart at bottom-center -> orange -> ember red top
                dist = abs(fx - 23.5) + max(0, 33 - fy) * 0.8
                if dist < 2.4:
                    fc = brass[5]
                elif dist < 4.2:
                    fc = copper[5]
                elif dist < 6.0:
                    fc = copper[4] if (fx + fy) % 2 == 0 else copper[3]
                else:
                    fc = red[3] if fy > 28 else red[2]
                c.px(fx, fy, fc)

    # Projecting 3/4 ash-lip shelf catching warm orange firelight! (y=36..37, x=15..32)
    c.hline(15, 32, 36, copper[3])
    c.hline(19, 28, 36, copper[4])
    c.hline(15, 32, 37, kuro[0])
    # Warm ember glow reflected on stone plinth below firebox
    c.hline(19, 28, 39, copper[2])
    c.hline(21, 26, 39, copper[3])

    # --- LEFT WATER-LEVEL GLASS SIGHT GAUGE & FEED PIPE (x=5..11, y=15..35) ---
    # Upper & lower brass gauge cocks connecting into boiler side (y=16, y=30)
    for gy in (16, 30):
        c.hline(6, 11, gy, brass[4])
        c.hline(6, 11, gy + 1, brass[1])
        c.px(5, gy, brass[5])
    # Vertical glass sight tube (x=6..8, y=18..29)
    for gy in range(18, 30):
        c.px(6, gy, glass[1])
        if gy < 22:
            c.px(7, gy, glass[5])  # steam space above meniscus
        elif gy == 22:
            c.px(7, gy, cream[6])  # bright water meniscus line!
        else:
            c.px(7, gy, glass[3])  # pressurized water column
        c.px(8, gy, glass[0])
    # Lower copper feedwater pipe elbowing down into base (x=6..10, y=32..39)
    c.vline(6, 32, 38, copper[1])
    c.vline(7, 32, 38, copper[4])
    c.vline(8, 32, 38, copper[2])
    c.hline(6, 9, 39, brass[2])

    # --- RIGHT CURVED COPPER STEAM MANIFOLD & RED VALVE WHEEL (x=28..44, y=6..38) ---
    # Horizontal copper pipe emerging from brass steam dome (x=28..40, y=6..8)
    c.hline(28, 39, 6, copper[1])
    c.hline(28, 40, 7, copper[4])
    c.hline(29, 38, 7, copper[5])
    c.hline(28, 41, 8, copper[2])
    c.hline(28, 39, 9, kuro[0])
    # Curved elbow turning downward at x=39..42, y=7..11
    c.px(40, 7, copper[3])
    c.px(41, 8, copper[4])
    c.px(42, 9, kuro[0])
    # Vertical copper steam down-pipe (x=39..42, y=9..38)
    for py in range(9, 39):
        c.px(39, py, kuro[0])
        c.px(40, py, copper[4])
        c.px(41, py, copper[2])
        c.px(42, py, kuro[0])
    # Bolted brass pipe flanges (y=14..15 and y=32..33) + tie-bracket into boiler (y=29)
    for fy in (14, 32):
        c.hline(38, 43, fy, brass[4])
        c.hline(38, 43, fy + 1, brass[1])
    c.hline(36, 39, 29, steel[3])
    c.hline(36, 39, 30, kuro[0])
    # Base floor flange for copper pipe (x=38..43, y=39..41)
    c.hline(38, 43, 39, brass[3])
    c.hline(38, 43, 40, kuro[1])

    # Vivid Crimson Cast-Iron Shutoff Handwheel on right pipe (x=41..46, y=20..26)
    c.hline(42, 44, 23, brass[4])  # valve stem
    # Circular red wheel rim (x=43..46, y=20..26)
    c.vline(45, 20, 26, red[3])
    c.vline(46, 21, 25, red[1])
    c.vline(43, 21, 25, red[4])
    c.px(44, 20, red[5])
    c.px(44, 26, red[1])
    c.px(44, 23, brass[5])  # brass wheel hub

    c.save("sp-boiler")


# ---------------------------------------------------------------------------
# 6. sp-bollard (16x16) — 계선주(무쇠 버섯 머리)
# ---------------------------------------------------------------------------
def draw_bollard() -> None:
    c = Canvas(16, 16)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    brass = R["yellow"]

    # Grounded right-bottom contact shadow (y=13..15)
    c.hline(4, 13, 14, ink[0])
    c.hline(5, 12, 15, ink[0])
    c.px(13, 13, ink[0])
    c.px(14, 13, ink[0])

    # Bolted octagonal/elliptical cast-iron base flange (x=2..13, y=11..14)
    c.hline(3, 12, 11, kuro[0])
    c.hline(2, 13, 12, steel[3])
    c.hline(3, 7, 12, steel[4])  # 3/4 upper-left flange bevel
    c.hline(2, 13, 13, kuro[1])
    c.px(2, 13, kuro[0])
    c.px(13, 13, kuro[0])
    c.hline(3, 12, 14, kuro[0])
    # Anchor bolts on base flange
    c.px(4, 12, brass[3])
    c.px(11, 12, steel[5])

    # Pinched cylindrical cast-iron waist shaft (x=5..10, y=7..12)
    for y in range(7, 13):
        c.px(5, y, kuro[0])
        c.px(6, y, steel[4] if y > 7 else kuro[1])
        c.px(7, y, steel[3] if y > 7 else kuro[0])
        c.px(8, y, steel[2] if y > 7 else kuro[0])
        c.px(9, y, kuro[1] if y > 7 else kuro[0])
        c.px(10, y, kuro[0])

    # Stubby lateral mooring horn lugs (x=3..4 and x=11..12 at y=8..9)
    c.px(3, 8, steel[4])
    c.px(4, 8, steel[5])
    c.px(3, 9, kuro[0])
    c.px(4, 9, kuro[1])
    c.px(11, 8, steel[3])
    c.px(12, 8, kuro[2])
    c.px(11, 9, kuro[1])
    c.px(12, 9, kuro[0])

    # Heavy 3/4 Elliptical Mushroom Cap ("무쇠 버섯 머리", x=3..12, y=2..6 — 5px tall!)
    c.hline(5, 10, 1, kuro[0])
    c.hline(4, 11, 2, steel[4])
    c.px(3, 2, kuro[0])
    c.px(12, 2, kuro[0])

    # Row 3..5 dome volume
    for y in (3, 4, 5):
        c.px(2, y, kuro[0])
        c.px(13, y, kuro[0])
        for x in range(3, 13):
            if y == 3 and x in (4, 5, 6, 7):
                col = steel[6] if x in (5, 6) else steel[5]
            elif y == 4 and x in (4, 5, 6):
                col = steel[5]
            elif x <= 8 and y < 5:
                col = steel[4]
            elif x <= 9:
                col = steel[3] if y < 5 else steel[2]
            else:
                col = kuro[2] if y < 5 else kuro[1]
            c.px(x, y, col)

    # Brass center crown rivet on mushroom top
    c.px(7, 3, brass[5])
    c.px(8, 3, brass[3])

    # Bottom lip of mushroom cap (y=6) overhanging the shaft with rounded 3/4 rim
    c.hline(3, 12, 6, kuro[0])
    c.hline(4, 11, 6, steel[2])
    c.hline(5, 8, 6, steel[3])
    c.hline(5, 10, 7, kuro[0])

    c.save("sp-bollard")


# ---------------------------------------------------------------------------
# 7. sp-bookshelf (32x32) — 책장
# ---------------------------------------------------------------------------
def draw_bookshelf() -> None:
    c = Canvas(32, 32)
    ink = R["ink"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    brass = R["yellow"]
    copper = R["orange"]
    red = R["red"]
    maple = R["maple"]
    navy = R["navy"]
    teal = R["teal"]
    green = R["green"]
    cream = R["cream"]
    glass = R["glass"]
    steel = R["steel"]

    # Grounded contact shadow & recessed kick-arch shadow
    c.hline(3, 30, 31, ink[0])
    c.hline(2, 29, 30, ink[0])
    c.vline(30, 9, 30, ink[0])

    # --- 3/4 HORIZONTAL WALNUT TOP PLANE (x=2..29, y=3..8 — 6px deep!) ---
    c.hline(3, 28, 3, dwood[0])
    c.vline(2, 4, 29, dwood[0])
    c.vline(29, 4, 29, dwood[0])

    # Flat walnut top board (y=4..7)
    for y in range(4, 8):
        for x in range(3, 29):
            col = wood[4] if (x + y * 2) % 7 != 0 else wood[3]
            if y in (6, 7) and x < 23:
                col = cedar[3] if x % 5 != 0 else wood[5]
            if y == 5 and 6 <= x <= 16:
                col = wood[5]
            c.px(x, y, col)

    # Molded front cornice edge (y=8) + riveted brass corner brackets + eave shadow (y=9)
    c.hline(3, 23, 8, cedar[4])
    c.hline(24, 28, 8, wood[5])
    # Brass corner brackets on cornice & rear top corners
    for bx in (2, 3, 4, 27, 28, 29):
        c.px(bx, 8, brass[4] if bx < 10 else brass[3])
    c.px(3, 4, brass[3])
    c.px(28, 4, brass[2])
    c.px(15, 8, brass[4])
    c.px(16, 8, brass[3])
    c.hline(3, 28, 9, dwood[0])

    # --- COMPACT BRASS ORRERY / GLOBE ON TOP RIGHT (x=21..26, y=0..6) ---
    # Keeps x=3..20 completely open flat wood top while breaking pure box silhouette!
    c.hline(22, 26, 6, dwood[1])  # shadow on walnut top
    c.hline(22, 25, 5, brass[3])  # turned brass pedestal foot
    c.px(23, 4, brass[4])
    # Brass meridian ring + tiny verdigris/teal celestial sphere (y=0..4)
    c.px(23, 0, brass[5])
    c.px(24, 0, brass[4])
    c.px(21, 1, brass[4])
    c.px(22, 1, teal[4])
    c.px(23, 1, teal[5])
    c.px(24, 1, teal[3])
    c.px(25, 1, brass[3])
    c.px(21, 2, brass[5])
    c.px(22, 2, teal[3])
    c.px(23, 2, brass[4])  # equatorial brass band
    c.px(24, 2, teal[2])
    c.px(25, 2, brass[2])
    c.px(22, 3, brass[4])
    c.px(23, 3, brass[3])
    c.px(24, 3, brass[2])

    # --- SHELVING BODY (x=3..28, y=10..28) ---
    # Dark interior backing
    c.span_fill(4, 10, 27, 27, dwood[0])

    # Side walnut stiles (x=3, x=28) & center divider stile (x=15..16)
    c.vline(3, 9, 29, wood[3])
    c.vline(28, 9, 29, dwood[2])
    c.vline(15, 10, 28, wood[4])
    c.vline(16, 10, 28, dwood[2])

    # Horizontal walnut shelves at y=15..16, y=22..23, and base rail y=28..29
    for sy in (15, 22, 28):
        c.hline(3, 28, sy, cedar[4] if sy < 28 else wood[4])
        c.hline(21, 28, sy, wood[4] if sy < 28 else wood[3])
        c.hline(4, 27, sy + 1, dwood[1] if sy < 28 else dwood[0])
        # Brass rivets on side & center stiles
        c.px(3, sy, brass[4])
        c.px(15, sy, brass[4])
        c.px(28, sy, brass[2])

    # Helper for upright leather-bound tomes in a shelf bay
    def book(x: int, w: int, y_top: int, y_bot: int, ramp: list[tuple[int, int, int, int]], band_c: tuple[int, int, int, int]) -> None:
        for bx in range(x, x + w):
            tone = ramp[4] if bx == x else (ramp[3] if bx < x + w - 1 else ramp[1])
            c.vline(bx, y_top, y_bot, tone)
        c.hline(x, x + w - 1, y_top, cream[5])  # top page edge visible in 3/4!
        if y_bot - y_top >= 3:
            c.hline(x, x + w - 1, y_top + 2, band_c)

    # SHELF 1 (y=10..14): Left bay books (x=4..14) + Right bay alchemy jar & books (x=17..27)
    book(4, 2, 11, 14, red, brass[4])
    book(6, 3, 10, 14, navy, brass[4])
    book(9, 2, 11, 14, cedar, cream[5])
    book(11, 2, 10, 14, green, brass[4])
    book(13, 2, 12, 14, maple, brass[3])

    # Right bay shelf 1: Glowing cyan glass specimen jar (x=18..20, y=11..14) + thick folios
    c.hline(18, 20, 11, brass[4])  # brass lid
    c.vline(18, 12, 14, glass[5])
    c.vline(19, 12, 14, glass[4])
    c.vline(20, 12, 14, glass[2])
    c.px(19, 13, cream[6])
    book(22, 2, 11, 14, maple, brass[4])
    book(24, 2, 10, 14, teal, brass[4])
    book(26, 2, 11, 14, wood, cream[5])

    # SHELF 2 (y=17..21): Varied volumes, leaning book, rolled scroll + brass gear bookend
    book(4, 3, 17, 21, teal, brass[4])
    book(7, 2, 18, 21, red, cream[5])
    book(9, 2, 17, 21, cream, red[3])
    # Leaning crimson book (x=11..14, y=18..21)
    c.px(11, 18, red[4])
    c.px(12, 19, red[4])
    c.px(12, 20, red[3])
    c.px(13, 20, red[3])
    c.px(13, 21, red[2])
    c.px(14, 21, red[2])

    # Right bay shelf 2: Books + brass hourglass + thick folio
    book(17, 2, 17, 21, navy, brass[4])
    book(19, 2, 18, 21, green, brass[4])
    # Brass & cyan-glass steampunk hourglass (x=22..24, y=17..21)
    c.hline(22, 24, 17, brass[4])
    c.px(23, 18, glass[5])
    c.px(23, 19, brass[5])
    c.px(23, 20, glass[4])
    c.hline(22, 24, 21, brass[3])
    book(26, 2, 17, 21, maple, cream[5])

    # SHELF 3 (y=24..27): Heavy encyclopedias & ledgers
    book(4, 3, 24, 27, maple, brass[4])
    book(7, 2, 24, 27, steel, brass[4])
    book(9, 3, 24, 27, navy, cream[5])
    book(12, 3, 25, 27, cedar, brass[3])

    book(17, 3, 24, 27, wood, brass[4])
    book(20, 2, 24, 27, red, brass[4])
    book(22, 3, 24, 27, green, cream[5])
    book(25, 3, 24, 27, navy, brass[3])

    # Carved bracket plinth feet at bottom (y=29..30) with hollow kick gaps
    for fx0, fx1 in ((2, 6), (14, 17), (25, 29)):
        c.hline(fx0, fx1, 29, wood[3])
        c.hline(fx0, fx1, 30, dwood[0])
        c.px(fx0 + 1, 29, brass[3])

    c.save("sp-bookshelf")


# ---------------------------------------------------------------------------
# 8. sp-buffer-stop (16x32) — 선로 끝 차막이(나무 들보 + 빨강 완충기, 동서 선로 두 줄을 막는다)
# ---------------------------------------------------------------------------
def draw_buffer_stop() -> None:
    c = Canvas(16, 32)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    wood = R["wood"]
    dwood = R["darkwood"]
    cedar = R["cedar"]
    red = R["red"]
    brass = R["yellow"]
    cream = R["cream"]
    stone = R["stone"]

    # Footprint is bottom tile (0,1) -> y=16..31, blocking TWO East-West rails!
    # Crushed ballast stones & grounded contact shadows
    for bx, by, bc in (
        (3, 16, stone[1]), (8, 16, stone[2]), (13, 17, stone[1]),
        (3, 23, stone[2]), (9, 24, stone[1]), (14, 23, stone[2]),
        (4, 30, ink[0]), (8, 30, ink[0]), (13, 30, ink[0]),
        (1, 30, ink[0]), (6, 30, ink[0]), (11, 30, ink[0]),
    ):
        c.px(bx, by, bc)

    # Three N-S wooden railway sleepers ties (x=1..2, x=6..7, x=11..12, y=16..30)
    for tx in (1, 6, 11):
        c.vline(tx, 16, 29, wood[3])
        c.vline(tx + 1, 16, 29, dwood[1])
        c.px(tx, 16, cedar[3])
        c.hline(tx, tx + 1, 30, ink[0])

    # TWO PARALLEL EAST-WEST STEEL RAILS entering from West (x=0..14):
    # North rail at y=18..19, South rail at y=28..29 (10px gauge -> clean open sleepers between!)
    for ry in (18, 28):
        c.hline(0, 14, ry, steel[5])      # bright steel rail head
        c.hline(9, 14, ry, steel[3])      # shaded behind steel struts
        c.hline(0, 14, ry + 1, kuro[1])   # rail web & shadow
        for tx in (1, 6, 11):
            c.px(tx, ry + 1, kuro[0])

    # --- RIVETED STEEL A-FRAME STANCHIONS & DIAGONAL RAKING STRUTS ---
    # Rear steel tie-bar linking North & South raking struts (x=12..13, y=13..26)
    c.vline(12, 13, 26, steel[2])
    c.vline(13, 14, 26, kuro[0])

    # North A-frame stanchion anchored on North rail (y=18) rising to y=7
    c.vline(6, 7, 18, steel[4])
    c.vline(7, 7, 18, kuro[1])
    c.hline(6, 8, 6, steel[5])  # top steel stanchion cap protruding above beam
    for step in range(9):
        sx = 8 + step
        sy = 9 + step
        if sx <= 15 and sy <= 18:
            c.px(sx, sy, steel[4])
            c.px(sx, sy + 1, kuro[1])
            if sy + 2 <= 19:
                c.px(sx, sy + 2, kuro[0])
    c.px(14, 18, brass[4])  # bolted rail shoe

    # South A-frame stanchion anchored on South rail (y=28) rising to y=17
    c.vline(6, 17, 28, steel[4])
    c.vline(7, 17, 28, kuro[1])
    for step in range(9):
        sx = 8 + step
        sy = 19 + step
        if sx <= 15 and sy <= 28:
            c.px(sx, sy, steel[4])
            c.px(sx, sy + 1, kuro[1])
            if sy + 2 <= 29:
                c.px(sx, sy + 2, kuro[0])
    c.px(14, 28, brass[4])  # bolted rail shoe

    # --- HEAVY N-S OAK BUFFER CROSS-BEAM ("나무 들보", x=5..9, y=8..23) ---
    # Held 5px above the rails (z=8px) so South rail (y=28) & West North rail (x=0..4, y=18) stay visible!
    # 3/4 horizontal top plane of the oak beam (x=5..9, y=7..9)
    c.hline(5, 9, 7, dwood[0])
    c.hline(5, 8, 8, cedar[5])
    c.px(9, 8, dwood[0])
    c.hline(5, 8, 9, cedar[4])
    c.px(9, 9, dwood[0])

    # Span of the N-S oak beam (x=5..9, y=10..20) with warning stripe & iron straps
    for y in range(10, 21):
        c.px(5, y, dwood[0])
        c.px(6, y, cedar[4] if y % 3 != 0 else wood[5])
        c.px(7, y, wood[4])
        c.px(8, y, wood[2])
        c.px(9, y, dwood[0])

    # Bolted steel mounting collars around the beam at North (y=10..11) & South (y=19..20) buffer axes
    for sy in (10, 19):
        c.hline(5, 9, sy, steel[4])
        c.hline(5, 9, sy + 1, kuro[1])
        c.px(6, sy, brass[4])
        c.px(8, sy, steel[5])

    # Crisp 3/4 South end-grain face of the oak beam (x=5..9, y=21..23)
    c.hline(5, 9, 21, cedar[4])
    c.span_fill(6, 22, 8, 22, wood[3])
    c.px(5, 22, dwood[0])
    c.px(9, 22, dwood[0])
    c.px(7, 22, brass[4])
    c.hline(5, 9, 23, dwood[0])

    # --- TWO VIVID RED HYDRAULIC BUFFERS ("빨강 완충기") facing West over the two rails! ---
    # North buffer at y=8..13 (8px directly above North rail y=18)
    # South buffer at y=17..22 (8px directly above South rail y=28)
    for by in (8, 17):
        # Horizontal steel plunger cylinder (x=3..5, y=by+1..by+4)
        c.hline(3, 5, by + 1, kuro[0])
        c.hline(3, 5, by + 2, steel[5])
        c.hline(3, 5, by + 3, kuro[2])
        c.hline(3, 5, by + 4, kuro[0])
        # Convex crimson buffer impact disc facing West (x=0..2, y=by..by+5)
        c.hline(1, 2, by, red[0])
        c.px(0, by + 1, red[0])
        c.px(1, by + 1, red[5])
        c.px(2, by + 1, red[4])
        c.px(0, by + 2, red[4])
        c.px(1, by + 2, cream[5])  # painted white/cream target center spot + gleam!
        c.px(2, by + 2, red[3])
        c.px(0, by + 3, red[3])
        c.px(1, by + 3, red[4])
        c.px(2, by + 3, red[2])
        c.px(0, by + 4, red[0])
        c.px(1, by + 4, red[2])
        c.px(2, by + 4, red[1])
        c.hline(1, 2, by + 5, red[0])

    c.save("sp-buffer-stop")


# ---------------------------------------------------------------------------
# 9. sp-chimney (16x80) — 독립 공장 굴뚝(그을린 벽돌 원통, 돌 받침)
# ---------------------------------------------------------------------------
def draw_chimney() -> None:
    c = Canvas(16, 80)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    asphalt = R["asphalt"]
    brick = R["brick"]
    cha = R["cha"]
    stone = R["stone"]
    pave = R["pavement"]
    brass = R["yellow"]

    # Grounded contact shadow under stone plinth (y=78..79)
    c.hline(2, 14, 78, ink[0])
    c.hline(3, 13, 79, ink[0])
    c.px(14, 77, ink[0])
    c.px(15, 77, ink[0])

    # --- DRESSED STONE PEDESTAL BASE (x=1..14, y=58..77) ---
    # 3/4 Sloped stone weathering shoulder cap (y=58..62, flaring from x=2..13 to x=1..14)
    c.hline(2, 13, 58, stone[0])
    c.hline(2, 13, 59, stone[4])
    c.hline(3, 8, 59, stone[5])
    c.hline(1, 14, 60, stone[5])
    c.hline(9, 13, 60, stone[3])
    c.px(1, 60, stone[0])
    c.px(14, 60, stone[0])
    c.hline(1, 14, 61, stone[6])
    c.hline(9, 13, 61, stone[4])
    c.px(1, 61, stone[0])
    c.px(14, 61, stone[0])
    c.hline(1, 14, 62, stone[1])  # crisp front cornice shadow line

    # Dressed ashlar stone masonry wall (y=63..75, x=1..14)
    for y in range(63, 76):
        is_mortar_h = (y - 63) % 4 == 3
        row_idx = (y - 63) // 4
        for x in range(1, 15):
            if x in (1, 14):
                c.px(x, y, stone[0])
                continue
            is_mortar_v = ((x + (row_idx % 2) * 3) % 6 == 0)
            if is_mortar_h or is_mortar_v:
                col = pave[1] if x < 10 else pave[0]
            elif x <= 4:
                col = stone[5] if x <= 3 else stone[4]
            elif x <= 9:
                col = stone[3]
            elif x <= 12:
                col = stone[1]
            else:
                col = pave[0]
            c.px(x, y, col)

    # Arched cast-iron soot clean-out hatch on south stone face (x=5..10, y=66..75)
    c.hline(6, 9, 66, kuro[0])
    for y in range(67, 76):
        for x in range(5, 11):
            if x in (5, 10) or y == 67 and x in (5, 10):
                col = kuro[0]
            elif x == 6:
                col = steel[3]
            elif x in (7, 8):
                col = kuro[2] if y % 3 != 0 else kuro[1]
            else:
                col = kuro[1]
            c.px(x, y, col)
    # Brass latch handle & iron rivets on clean-out door
    c.px(9, 71, brass[4])
    c.px(6, 69, steel[4])
    c.px(6, 73, steel[4])

    # Stepped stone plinth foot (y=76..77, x=1..14)
    c.hline(1, 14, 76, pave[4])
    c.hline(9, 14, 76, pave[2])
    c.px(1, 76, pave[0])
    c.px(14, 76, pave[0])
    c.hline(1, 14, 77, pave[0])

    # --- TALL CYLINDRICAL SOOT-STAINED BRICK SHAFT (y=11..58) ---
    # Upper narrower taper: y=11..34 -> x=3..12 (10px wide)
    # Lower wider taper:    y=35..58 -> x=2..13 (12px wide)
    for y in range(11, 59):
        xa, xb = (3, 12) if y < 35 else (2, 13)
        course = (y - 11) // 3
        is_joint = (y - 11) % 3 == 2
        # Heavy coal soot near crown (y<21) and directly under iron hoops
        soot_heavy = (y <= 18) or (y in (23, 37, 50))
        soot_med = (19 <= y <= 22) or (y in (24, 38, 51, 57, 58))

        for x in range(xa, xb + 1):
            if x in (xa, xb):
                c.px(x, y, brick[0] if not soot_heavy else kuro[0])
                continue
            rel = (x - xa) / float(xb - xa)  # 0.0 left .. 1.0 right
            brick_seam = ((x + (course % 2) * 2) % 4 == 0)

            if soot_heavy:
                if rel < 0.38:
                    col = asphalt[2] if not is_joint else asphalt[1]
                elif rel < 0.68:
                    col = asphalt[1] if not is_joint else asphalt[0]
                else:
                    col = asphalt[0]
            elif soot_med:
                if is_joint or brick_seam:
                    col = brick[0]
                elif rel < 0.42:
                    col = cha[3]
                elif rel < 0.72:
                    col = cha[2]
                else:
                    col = cha[1]
            else:
                if is_joint or brick_seam:
                    col = brick[1] if rel < 0.55 else brick[0]
                elif rel < 0.22:
                    col = brick[3]
                elif rel < 0.48:
                    col = brick[5] if (course + x) % 5 != 0 else brick[4]
                elif rel < 0.74:
                    col = brick[3] if (course + x) % 4 != 0 else cha[3]
                else:
                    col = brick[1]
            c.px(x, y, col)

    # Curved riveted wrought-iron tension hoops around brick cylinder (y=21, 35, 48)
    for hy, hx0, hx1 in ((21, 3, 12), (35, 2, 13), (48, 2, 13)):
        # Tension bolt ears protruding 1px outside brick shaft!
        c.px(hx0 - 1, hy + 1, kuro[1])
        c.px(hx1 + 1, hy + 1, kuro[0])
        for x in range(hx0, hx1 + 1):
            sag = 1 if (hx0 + 2) <= x <= (hx1 - 2) else 0
            yy = hy + sag
            if x in (hx0, hx1):
                c.px(x, yy, kuro[0])
                c.px(x, yy + 1, kuro[0])
            else:
                c.px(x, yy, steel[4] if x < 8 else (steel[2] if x < 11 else kuro[1]))
                c.px(x, yy + 1, kuro[1] if x < 9 else kuro[0])
                if x in (5, 8, 10):
                    c.px(x, yy, steel[5] if x < 9 else brass[3])

    # Iron staple ladder rungs climbing the right-front side of shaft (x=10..12, y=14..56)
    for ly in range(15, 57, 5):
        lx = 10 if ly < 35 else 11
        c.px(lx, ly, steel[4])
        c.px(lx + 1, ly, steel[3])
        c.px(lx, ly + 1, kuro[0])
        c.px(lx + 1, ly + 1, kuro[0])

    # --- CORBELED CROWN & 3/4 ELLIPTICAL HOLLOW FLUE TOP (y=2..11) ---
    # Stepped lower corbel neck (y=9..10, x=2..13)
    c.hline(2, 13, 10, kuro[0])
    c.hline(2, 13, 9, asphalt[2])
    c.hline(3, 8, 9, brick[2])
    c.px(2, 9, kuro[0])
    c.px(13, 9, kuro[0])

    # Flared cast-iron & brick crown collar (y=6..8, x=1..14)
    c.hline(1, 14, 8, kuro[0])
    c.hline(2, 10, 8, kuro[2])
    for x in range(1, 15):
        c.px(x, 7, kuro[0] if x in (1, 14) else (steel[3] if x < 8 else kuro[2]))

    # 3/4 Elliptical Top Rim & Dark Soot-Blackened Flue Interior (x=1..14, y=2..6 — 5px tall ellipse!)
    c.hline(4, 11, 2, kuro[0])
    c.hline(2, 13, 3, steel[4])
    c.px(2, 3, kuro[0])
    c.px(13, 3, kuro[0])
    c.hline(1, 14, 4, steel[3])
    c.px(1, 4, kuro[0])
    c.px(14, 4, kuro[0])
    c.hline(1, 14, 5, steel[4])
    c.px(1, 5, kuro[0])
    c.px(14, 5, kuro[0])
    c.hline(2, 13, 6, steel[5])  # lit front inner lip of crown!
    c.hline(9, 13, 6, steel[3])
    c.px(2, 6, kuro[0])
    c.px(13, 6, kuro[0])

    # Hollow dark soot flue pit inside the elliptical rim (x=4..11, y=3..5)
    c.hline(5, 10, 3, asphalt[1])  # inner back brick wall hit by faint top light
    c.hline(4, 11, 4, ink[0])
    c.hline(4, 11, 5, kuro[0])

    c.save("sp-chimney")


# ---------------------------------------------------------------------------
# 10. sp-clock-post (16x48) — 거리 시계 기둥(무쇠 기둥 + 둥근 시계 북 — 넓은 녹청 뚜껑이 위에서 보인다)
# ---------------------------------------------------------------------------
def draw_clock_post() -> None:
    c = Canvas(16, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    brass = R["yellow"]
    copper = R["orange"]
    teal = R["teal"]
    midori = R["midori"]
    cream = R["cream"]
    white = R["white"]

    # Grounded contact shadow under octagonal base (y=45..47)
    c.hline(2, 14, 46, ink[0])
    c.hline(4, 12, 47, ink[0])
    c.px(13, 45, ink[0])
    c.px(14, 45, ink[0])

    # --- OCTAGONAL VICTORIAN CAST-IRON PEDESTAL BASE (x=2..13, y=37..45) ---
    # 3/4 Sloped upper iron cap of pedestal (y=37..39)
    c.hline(4, 11, 37, kuro[0])
    c.hline(3, 12, 38, steel[4])
    c.hline(8, 12, 38, steel[2])
    c.px(3, 38, kuro[0])
    c.px(12, 38, kuro[0])
    c.hline(3, 12, 39, steel[3])
    c.hline(9, 12, 39, kuro[2])
    c.px(3, 39, kuro[0])
    c.px(12, 39, kuro[0])

    # Pedestal paneled body with inlaid vertical brass municipal plaque (y=40..44)
    for y in range(40, 45):
        c.px(3, y, kuro[0])
        c.px(4, y, steel[3])
        c.px(5, y, kuro[2])
        c.px(6, y, kuro[1])
        c.px(7, y, brass[4] if 41 <= y <= 43 else kuro[2])
        c.px(8, y, brass[2] if 41 <= y <= 43 else kuro[1])
        c.px(9, y, kuro[1])
        c.px(10, y, kuro[2])
        c.px(11, y, kuro[1])
        c.px(12, y, kuro[0])

    # Flanged iron foot molding (x=2..13, y=44..45)
    c.hline(2, 13, 44, steel[3])
    c.hline(8, 13, 44, kuro[2])
    c.px(2, 44, kuro[0])
    c.px(13, 44, kuro[0])
    c.hline(2, 13, 45, kuro[0])

    # --- FLUTED CAST-IRON COLUMN & BRASS MID-COLLAR (x=5..10, y=22..36) ---
    for y in range(25, 37):
        c.px(6, y, kuro[0])
        c.px(7, y, steel[4])  # crisp fluted iron highlight
        c.px(8, y, kuro[2])
        c.px(9, y, kuro[0])

    # Turned brass mid-shaft collar ring (x=5..10, y=30..31)
    c.hline(5, 10, 30, brass[4])
    c.px(6, 30, brass[5])
    c.px(10, 30, copper[1])
    c.hline(5, 10, 31, brass[2])
    c.px(5, 31, kuro[0])
    c.px(10, 31, kuro[0])

    # Ornate scrolled cast-iron saddle bracket under clock drum (x=3..12, y=22..24)
    c.hline(3, 12, 22, kuro[1])
    c.px(3, 22, steel[4])
    c.px(12, 22, kuro[0])
    c.hline(4, 11, 23, steel[3])
    c.px(7, 23, brass[4])  # brass bracket rosette
    c.px(8, 23, brass[3])
    c.hline(5, 10, 24, kuro[1])
    c.px(3, 23, kuro[0])
    c.px(12, 23, kuro[0])

    # --- ROUND BRASS-RIMMED CLOCK DRUM ("둥근 시계 북", x=2..13, y=10..20) ---
    # Side ornate brass/iron scroll ears at x=1 and x=14 (y=13..16)
    for ey in (13, 16):
        c.px(1, ey, brass[4])
        c.px(14, ey, copper[2])
    c.px(1, 14, kuro[1])
    c.px(14, 14, kuro[0])
    c.px(1, 15, brass[3])
    c.px(14, 15, copper[1])

    # Cylindrical brass drum housing (x=2..13, y=10..20)
    for y in range(10, 21):
        inset = 1 if y in (10, 20) else 0
        xa, xb = 2 + inset, 13 - inset
        for x in range(xa, xb + 1):
            if x == xa:
                col = copper[0]
            elif x == xb:
                col = kuro[0]
            elif x <= 5:
                col = brass[4] if y < 18 else brass[3]
            elif x <= 9:
                col = brass[3]
            else:
                col = copper[2] if x == 10 else copper[1]
            c.px(x, y, col)

    # Symmetric circular 8x8 illuminated cream clock face on south front (x=4..11, y=11..18)
    for y in range(11, 19):
        for x in range(4, 12):
            if y in (11, 18) and x in (4, 5, 10, 11):
                continue
            if y in (12, 17) and x in (4, 11):
                continue
            col = white[6] if (x <= 8 and y >= 13) else cream[5]
            if y == 11 or (y == 12 and x in (5, 10)):
                col = cream[3]  # subtle inner top bezel shadow
            c.px(x, y, col)

    # Ornate scrolled cast-iron saddle bracket under clock drum (x=3..12, y=21..24)
    c.hline(3, 12, 21, kuro[1])
    c.px(3, 21, steel[4])
    c.px(12, 21, kuro[0])
    c.hline(3, 12, 22, steel[3])
    c.px(3, 22, kuro[0])
    c.px(12, 22, kuro[0])

    # Cardinal hour ticks (12, 3, 6, 9)
    c.px(7, 12, kuro[2])
    c.px(10, 14, kuro[2])
    c.px(7, 17, kuro[2])
    c.px(5, 14, kuro[2])

    # Crisp dark clock hands (minute hand up to 12, hour hand to 4 o'clock) + brass pin
    c.vline(7, 12, 14, ink[0])
    c.px(8, 15, ink[0])
    c.px(9, 16, ink[0])
    c.px(7, 14, brass[4])

    # --- WIDE VERDIGRIS COPPER DOME CAP ("넓은 녹청 뚜껑이 위에서 보인다", x=1..14, y=3..10) ---
    # 7px tall, 14px wide unmistakable 3/4 verdigris dome!
    c.hline(5, 10, 3, teal[0])
    c.hline(3, 12, 4, teal[0])
    c.hline(4, 9, 4, teal[4])
    c.hline(10, 11, 4, teal[2])

    for y in range(5, 9):
        xa, xb = (2, 13) if y == 5 else (1, 14)
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                col = teal[0]
            elif x <= 4:
                col = teal[4] if y < 8 else teal[3]
            elif x <= 7:
                col = midori[6] if (y in (5, 6) and x in (5, 6)) else teal[5]
            elif x <= 10:
                col = teal[3] if y < 8 else teal[2]
            else:
                col = teal[1] if x < 13 else midori[1]
            # Subtle radial standing-seam copper ribs at x=5 and x=10
            if x == 5 and y in (6, 7):
                col = teal[3]
            elif x == 10 and y in (6, 7):
                col = teal[1]
            c.px(x, y, col)

    # Beaded verdigris & raw-copper front overhang rim (y=9..10) casting shadow on drum
    c.hline(1, 14, 9, teal[0])
    for x in range(2, 14):
        c.px(x, 9, brass[3] if x % 3 == 0 else (teal[4] if x < 9 else teal[2]))
    c.hline(2, 13, 10, teal[0])

    # Turned brass spire finial crowning the verdigris dome (x=7..8, y=1..3)
    c.px(7, 1, brass[5])
    c.px(8, 1, brass[3])
    c.px(7, 2, brass[5])
    c.px(8, 2, copper[3])
    c.hline(6, 9, 3, brass[3])
    c.px(7, 3, brass[5])

    c.save("sp-clock-post")


def main() -> None:
    draw_bar_counter()
    draw_barrel_rack()
    draw_bed()
    draw_bench()
    draw_boiler()
    draw_bollard()
    draw_bookshelf()
    draw_buffer_stop()
    draw_chimney()
    draw_clock_post()
    print(f"Generated 10 bespoke sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
