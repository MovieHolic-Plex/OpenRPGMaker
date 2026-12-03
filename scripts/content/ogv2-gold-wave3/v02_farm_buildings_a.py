#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V02) — Farm-Valley Hero Buildings A.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/farm-valley.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
rich 3/4 roof top planes (41-43% of building height), warm lit interior showcase windows,
centered south entrances, 2-tone opaque ground contact shadows, and strict Mode-1 (`방식 1`)
framed fascia signboards featuring pure Pixel-Art Pictogram Emblems ONLY (ZERO text/letters).

Generates 4 Hero Buildings:
  1. fm-f18-bld-seed-general-store.png (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  2. fm-f18-bld-dairy-creamery.png     (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  3. fm-f18-bld-village-bakery.png     (6x6 tiles =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  4. fm-f18-bld-cider-tavern-inn.png   (8x7 tiles = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "meta_v02.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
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

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


# ==============================================================================
# Shared Pastoral Architectural Helpers
# ==============================================================================
def draw_ground_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone opaque ground contact shadow anchored under plinth and steps."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) and y in (y0, y1):
                continue
            edge_dist = min(x - x0, x1 - x, y1 - y)
            tone = 1 if (y <= y0 + 1 and edge_dist >= 2) else 2
            cv.p_under(x, y, C("pavement", tone))


def draw_stone_plinth(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Coursed river-stone foundation plinth with mortar joints."""
    cv.rect(x0, y0, x1, y1, C("stone", 0))
    for y in range(y0 + 1, y1):
        ry = y - y0
        for x in range(x0 + 1, x1):
            stagger = 5 if ry >= 2 else 0
            if (x + stagger) % 10 == 0:
                cv.p(x, y, C("stone", 2))
            elif ry == 1:
                cv.p(x, y, C("stone", 5 if x < (x0 + x1) // 2 + 8 else 4))
            else:
                cv.p(x, y, C("flagstone", 3 if (x % 7 != 0) else 4))


def draw_whitewash_stone_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed: int = 17,
) -> None:
    """Sunlit spring whitewashed stone masonry with corner river-stone quoins."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        cy = (y - y0) // 5
        ry = (y - y0) % 5
        stagger = 5 if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C("coolwhite", 0))
                continue
            # Exposed river-stone corner quoins alternating in width
            q_w = 5 if (cy % 2 == 0) else 3
            if (x - x0 <= q_w) or (x1 - x <= q_w):
                is_left = (x - x0 <= q_w)
                if ry == 0:
                    cv.p(x, y, C("stone", 2))
                elif ry == 1:
                    cv.p(x, y, C("stone", 6 if is_left else 5))
                else:
                    cv.p(x, y, C("stone", 5 if is_left else 4))
                continue
            n = _hnoise((x + stagger) // 10, cy, seed)
            sun = 1 if (x < mid_x + 8 and y < (y0 + y1) // 2 + 4) else 0
            shade = -1 if x > x1 - 9 else 0
            if ry == 0 and (n % 3 == 0):
                cv.p(x, y, C("coolwhite", max(2, 3 + shade)))
            elif ((x + stagger) % 10 == 0) and (n % 4 == 0):
                cv.p(x, y, C("coolwhite", max(2, 3 + shade)))
            else:
                tone = max(3, min(6, 5 + sun + shade + (-1 if n % 9 == 0 else 0)))
                use_r = "white" if (n % 3 != 0) else "coolwhite"
                cv.p(x, y, C(use_r, min(len(R[use_r]) - 1, tone)))


def draw_fascia_frame(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    plate_ramp: str = "darkwood",
    trim_ramp: str = "cha",
) -> None:
    """Mode-1 framed fascia signboard base with beveled brass/oak trim & corner studs."""
    # Side wrought-iron mounting brackets
    cv.hline(x0 - 1, x0 + 1, y0 + 2, C("steel", 1))
    cv.hline(x0 - 1, x0 + 1, y1 - 2, C("steel", 1))
    cv.hline(x1 - 1, x1 + 1, y0 + 2, C("steel", 1))
    cv.hline(x1 - 1, x1 + 1, y1 - 2, C("steel", 1))

    # Drop shadow 1px beneath signboard
    cv.darken_rect(x0 + 1, y1 + 1, x1, y1 + 1, steps=2)

    # Outer soft dark contour (`ramp[0]`) + warm carved trim
    cv.rect(x0, y0, x1, y1, C("wood", 0))
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C(trim_ramp, 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("yellow", 5))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, C("yellow", 4))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C(trim_ramp, 3))
    cv.vline(x1 - 1, y0 + 2, y1 - 1, C(trim_ramp, 3))

    # Recessed dark signboard plate
    cv.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, C(plate_ramp, 0))
    mid_x = (x0 + x1) * 0.5
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            d_c = abs(x - mid_x)
            tone = 1 if (d_c < (x1 - x0) * 0.30 or (x + y) % 4 == 0) else 0
            cv.p(x, y, C(plate_ramp, tone))

    # 4 Brass corner rivets
    for sx, sy in ((x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x0 + 3, y1 - 3), (x1 - 3, y1 - 3)):
        cv.p(sx, sy, C("yellow", 5))


def draw_hanging_lantern(cv: Canvas, lx: int, ly0: int) -> None:
    """Warm brass porch lantern at (lx, ly0..ly0+6)."""
    cv.p(lx, ly0, C("steel", 1))
    cv.hline(lx - 1, lx + 1, ly0 + 1, C("cha", 5))
    cv.rect(lx - 2, ly0 + 2, lx + 2, ly0 + 5, C("cha", 1))
    cv.rect(lx - 1, ly0 + 2, lx + 1, ly0 + 4, C("yellow", 5))
    cv.p(lx, ly0 + 3, C("white", 6))
    cv.p(lx, ly0 + 6, C("cha", 3))


# ==============================================================================
# 1. Seed & General Store — `fm-f18-bld-seed-general-store.png` (7x6 = 112x96px)
#    `signSlot`: {"dx": 2, "dy": 3, "w": 3, "h": 1} -> x=32..79, y=48..63
# ==============================================================================
def build_seed_general_store() -> Canvas:
    """종자·농자재 잡화점 (112x96px): Green shingle 3/4 gable roof (y=3..42, 41.7% h)
    with glazed skylight clerestory, timber porch, lit window seed jars, and Mode-1
    Sprout + Grain-Sack Pictogram signboard (ZERO text).
    """
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Stone Foundation Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 91, 107, 95)
    draw_ground_shadow(cv, 38, 92, 73, 95)
    draw_stone_plinth(cv, 6, 88, 105, 92)

    # ------------------------------------------------------------------
    # B. Warm Clapboard & Timber-Framed Store Facade (y=43..88)
    # ------------------------------------------------------------------
    cv.rect(7, 43, 104, 88, C("wood", 0))
    for y in range(44, 88):
        ry = (y - 44) % 4
        for x in range(8, 104):
            n = _hnoise(x // 6, y // 4, 29)
            sun = 1 if (x < 62 and y < 66) else 0
            if ry == 0:
                cv.p(x, y, C("cream", 3 + sun))
            else:
                cv.p(x, y, C("cream", min(6, 5 + sun)) if n % 4 != 0 else C("kinari", min(5, 4 + sun)))

    # Vertical cedar corner & bay posts
    for px in (7, 29, 80, 102):
        cv.rect(px, 43, px + 2, 88, C("wood", 0))
        cv.vline(px + 1, 44, 87, C("cedar", 4 if px < 60 else 3))

    # Flanking 2F Mezzanine Seed-Loft Casement Windows (x=12..26 & x=85..99, y=46..60)
    for wx0, wx1 in ((12, 26), (85, 99)):
        mid = (wx0 + wx1) // 2
        cv.rect(wx0, 46, wx1, 60, C("wood", 0))
        cv.rect(wx0 + 1, 47, wx1 - 1, 59, C("cedar", 4))
        for y in range(48, 59):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid or y == 53:
                    cv.p(x, y, C("wood", 1))
                elif y <= 50:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("orange", 5 if x < mid else 4))
        cv.p(wx0 + 3, 49, C("white", 6))
        # Tiny green flowerbox sill
        cv.rect(wx0 - 1, 59, wx1 + 1, 61, C("wood", 1))
        cv.hline(wx0, wx1, 60, C("cedar", 5))
        for fx in range(wx0 + 1, wx1, 2):
            cv.p(fx, 58, C("foliage", 5))
            if fx % 4 == 0:
                cv.p(fx + 1, 58, C("yellow", 5))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Fresh Green Sprout + Cinched Burlap Grain-Sack Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    draw_fascia_frame(cv, 32, 48, 79, 62, plate_ramp="darkwood", trim_ramp="cha")

    # Left Pictogram (x=37..51, y=50..59): Lush Twin-Leaf Sprout Rising from Rich Soil Mound
    # Soil mound at base (x=39..49, y=58..59)
    for sx in range(40, 49):
        cv.p(sx, 59, C("soil", 3 if sx % 2 == 0 else 4))
    for sx in range(41, 48):
        cv.p(sx, 58, C("soil", 4 if sx < 45 else 3))
    # Central tender green stem (x=44, y=53..58)
    for sy in range(53, 59):
        cv.p(44, sy, C("green", 5 if sy <= 55 else 4))
    cv.p(45, 56, C("green", 3))
    # Left cotyledon leaf (x=38..43, y=51..55)
    for lx, ly, lt in (
        (39, 51, 5), (40, 51, 5), (41, 51, 4),
        (38, 52, 5), (39, 52, 5), (40, 52, 5), (41, 52, 4), (42, 52, 4),
        (39, 53, 4), (40, 53, 5), (41, 53, 4), (42, 53, 3), (43, 53, 4),
        (41, 54, 3), (42, 54, 3), (43, 54, 4),
    ):
        cv.p(lx, ly, C("green", lt))
    cv.p(39, 52, C("foliage", 6))  # Sunlit leaf highlight
    # Right cotyledon leaf (x=45..50, y=50..54)
    for lx, ly, lt in (
        (48, 50, 5), (49, 50, 5),
        (46, 51, 4), (47, 51, 5), (48, 51, 5), (49, 51, 4), (50, 51, 4),
        (45, 52, 4), (46, 52, 5), (47, 52, 4), (48, 52, 3), (49, 52, 3),
        (45, 53, 4), (46, 53, 3), (47, 53, 3),
    ):
        cv.p(lx, ly, C("green", lt))
    cv.p(48, 51, C("foliage", 6))

    # Center Golden Seed-Diamond Divider (x=54..56, y=54..56)
    cv.p(55, 54, C("yellow", 5))
    cv.hline(54, 56, 55, C("yellow", 5))
    cv.p(55, 56, C("cha", 5))

    # Right Pictogram (x=60..74, y=50..59): Plump Cinched Burlap Grain-Sack Overflowing with Golden Seeds
    # Flared ruffled sack ears & overflowing golden grain kernels at top (x=63..71, y=50..52)
    for gx, gy in ((64, 50), (65, 51), (66, 50), (67, 51), (68, 50), (69, 51)):
        cv.p(gx, gy, C("yellow", 5))
    cv.p(63, 51, C("straw", 5))
    cv.p(70, 51, C("straw", 4))
    # Crimson cinch cord at sack neck (x=64..69, y=52)
    cv.hline(64, 69, 52, C("red", 4))
    cv.p(70, 52, C("red", 3))
    # Rounded woven burlap sack belly (x=61..72, y=53..59)
    for y in range(53, 60):
        half = 4 if y in (53, 59) else (5 if y in (54, 58) else 6)
        sx0 = 67 - half
        sx1 = 66 + half
        for x in range(sx0, sx1 + 1):
            if x == sx0:
                cv.p(x, y, C("straw", 4))
            elif x == sx1 or y == 59:
                cv.p(x, y, C("cha", 4))
            elif (x + y) % 3 == 0 and x < 69:
                cv.p(x, y, C("straw", 5))
            else:
                cv.p(x, y, C("cha", 6 if x < 68 else 5))
    # Tiny stitched golden emblem patch on sack belly
    cv.rect(65, 55, 68, 57, C("yellow", 4))
    cv.p(66, 56, C("foliage", 4))
    cv.p(67, 56, C("green", 5))

    # ------------------------------------------------------------------
    # D. Timber Porch Overhang, Lit Seed-Jar Windows & South Entrance (y=63..93)
    # ------------------------------------------------------------------
    # Projecting cedar shingle & timber porch roof (x=5..106, y=63..68)
    cv.rect(5, 63, 106, 68, C("wood", 0))
    for y in range(64, 68):
        for x in range(6, 106):
            if y == 67:
                cv.p(x, y, C("cedar", 3 if x % 6 != 0 else 2))
            else:
                st = (x + (y % 2) * 3) % 6
                cv.p(x, y, C("cedar", 5 if (y == 64 and st != 0) else (4 if st != 0 else 2)))
    cv.darken_rect(8, 69, 103, 70, steps=1)

    # 4 Sturdy Timber Porch Posts
    for px in (7, 41, 68, 102):
        cv.rect(px, 68, px + 2, 88, C("wood", 0))
        cv.vline(px + 1, 69, 87, C("cedar", 4 if px < 60 else 3))
        cv.hline(px, px + 2, 70, C("wood", 2))

    # Left & Right Lit Seed-Jar Showcase Windows (x=11..39 & x=72..100, y=70..85)
    def draw_seed_jar_window(wx0: int, wx1: int, seed_offset: int) -> None:
        cv.rect(wx0, 70, wx1, 85, C("wood", 0))
        cv.rect(wx0 + 1, 71, wx1 - 1, 84, C("cedar", 3))
        # Warm lit apothecary interior
        for y in range(72, 84):
            for x in range(wx0 + 2, wx1 - 1):
                cv.p(x, y, C("yellow", 5 if y <= 75 else 4) if (x + y) % 5 != 0 else C("orange", 5))
        # Two wooden display shelves inside window (y=77 and y=82)
        cv.hline(wx0 + 2, wx1 - 2, 77, C("wood", 2))
        cv.hline(wx0 + 2, wx1 - 2, 82, C("wood", 2))
        # Row of colorful glass seed jars with cork stoppers on top & bottom shelves!
        jar_ramps = ["green", "red", "yellow", "teal", "orange", "foliage"]
        for j_idx, jx in enumerate(range(wx0 + 4, wx1 - 4, 4)):
            jr1 = jar_ramps[(j_idx + seed_offset) % len(jar_ramps)]
            jr2 = jar_ramps[(j_idx + seed_offset + 2) % len(jar_ramps)]
            # Upper shelf seed jar (y=73..76, 3px wide)
            cv.hline(jx, jx + 1, 73, C("cha", 5))  # cork lid
            cv.rect(jx, 74, jx + 2, 76, C(jr1, 4))
            cv.p(jx, 74, C("white", 6))  # glass gleam
            cv.p(jx + 1, 75, C(jr1, 5))
            # Lower shelf seed jar / seed packet box (y=78..81, 3px wide)
            cv.hline(jx, jx + 1, 78, C("cha", 5))
            cv.rect(jx, 79, jx + 2, 81, C(jr2, 4))
            cv.p(jx, 79, C("white", 6))
            cv.p(jx + 1, 80, C(jr2, 5))
        # Window sill
        cv.rect(wx0 - 1, 85, wx1 + 1, 87, C("wood", 0))
        cv.hline(wx0, wx1, 86, C("cedar", 5))

    draw_seed_jar_window(11, 39, 0)
    draw_seed_jar_window(72, 100, 3)

    # Centered South Country-Store Entrance (`x=44..67`, y=69..90)
    cv.rect(44, 69, 67, 89, C("wood", 0))
    cv.rect(45, 70, 66, 88, C("cedar", 4))
    # Lit transom fanlight over doors (y=71..73)
    cv.rect(47, 71, 64, 73, C("yellow", 5))
    for tx in (51, 55, 60):
        cv.vline(tx, 71, 73, C("wood", 2))
    cv.hline(46, 65, 74, C("wood", 1))
    # Double emerald-painted & cedar country store doors (x=47..64, y=75..88)
    for y in range(75, 89):
        for x in range(47, 65):
            if x in (55, 56):
                cv.p(x, y, C("wood", 0))
            elif y in (76, 77, 78, 79, 80) and (49 <= x <= 53 or 58 <= x <= 62):
                # Glass door panes showing warm golden interior
                cv.p(x, y, C("white", 6) if (x in (49, 58) and y == 76) else C("yellow", 5 if y <= 78 else 4))
            else:
                cv.p(x, y, C("foliage", 3 if x % 2 == 0 else 2))
    # Brass door handles
    cv.p(53, 83, C("yellow", 5))
    cv.p(58, 83, C("yellow", 5))

    # 2-Step Timber & Flagstone Store Stoop (x=40..71, y=89..94)
    cv.rect(41, 89, 70, 91, C("flagstone", 0))
    cv.hline(42, 69, 90, C("flagstone", 5))
    cv.rect(39, 91, 72, 93, C("flagstone", 0))
    cv.hline(40, 71, 92, C("flagstone", 4))

    # Porch Foreground Props:
    # Left (x=9..26, y=82..92): Seed Crate + Cinched Fertilizer Sack + Steel Watering Can
    cv.rect(9, 84, 18, 91, C("wood", 0))
    cv.rect(10, 85, 17, 90, C("cedar", 4))
    cv.hline(10, 17, 87, C("wood", 2))
    for sx, sc in ((11, "green"), (13, "yellow"), (15, "red"), (16, "teal")):
        cv.vline(sx, 83, 84, C(sc, 5))
    # Galvanized steel watering can (x=20..26, y=86..91)
    cv.rect(20, 87, 24, 91, C("steel", 1))
    cv.rect(21, 88, 23, 90, C("steel", 5))
    cv.p(21, 88, C("white", 6))
    cv.line(24, 89, 26, 87, C("steel", 4))  # spout
    cv.p(26, 86, C("yellow", 5))  # brass rose

    # Right (x=86..102, y=81..92): Tool Barrel with Shovel/Rake + Terracotta Sprout Pots
    cv.rect(93, 83, 101, 91, C("wood", 0))
    for by in range(84, 91):
        for bx in range(94, 101):
            if by in (85, 89):
                cv.p(bx, by, C("steel", 4 if bx < 98 else 2))
            else:
                cv.p(bx, by, C("cedar", 4 if bx < 98 else 3))
    # Shovel & rake handles poking out of barrel (y=78..83)
    cv.vline(95, 78, 83, C("cha", 6))
    cv.hline(94, 96, 78, C("steel", 5))
    cv.vline(99, 79, 83, C("cha", 5))
    cv.hline(98, 100, 79, C("red", 4))
    # Terracotta sprout pot (x=86..91, y=86..91)
    cv.rect(86, 87, 91, 91, C("brick", 0))
    cv.rect(87, 88, 90, 90, C("aka", 5))
    cv.p(88, 85, C("green", 5))
    cv.p(89, 86, C("green", 4))
    cv.p(87, 86, C("foliage", 5))

    # ------------------------------------------------------------------
    # E. Emerald-Green Shingle 3/4 Gable Roof + Skylight Clerestory (y=2..42)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 43, 104, 44, steps=2)

    # Main 3/4 Green Wood-Shingle Roof Plane (y=8..42 -> 35px + 6px clerestory = 40px = 41.7% height)
    for y in range(8, 43):
        t = (y - 8) / 34.0
        rx0 = int(round(10 - t * 6))
        rx1 = int(round(101 + t * 6))
        course = (y - 8) // 4
        ry = (y - 8) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 42:
                cv.p(x, y, C("foliage", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 41:
                # Warm cedar bargeboard & eaves trim
                cv.p(x, y, C("cedar", 5 if x < 56 else 4))
            elif y in (8, 9):
                # Cedar ridge cap beam
                cv.p(x, y, C("cedar", 5 if y == 8 else 3))
            else:
                sx = (x + stagger) % 6
                n = _hnoise(x // 6 + course * 3, course, 41)
                sun = 1 if (x < 56 and y < 28) else (0 if x < 84 else -1)
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("foliage", max(1, 2 + sun)))
                else:
                    tone = max(2, min(6, 4 + sun + (1 if ry == 0 else 0) + (1 if n % 5 == 0 else 0)))
                    use_r = "foliage" if (n % 3 != 0) else "midori"
                    cv.p(x, y, C(use_r, min(len(R[use_r]) - 1, tone)))

    # Raised Glazed Ridge Clerestory Monitor (x=34..77, y=2..9 — inspired by Farmers Market anchor!)
    cv.rect(34, 2, 77, 5, C("foliage", 0))
    cv.hline(35, 76, 3, C("foliage", 5))
    cv.hline(35, 76, 4, C("midori", 4))
    cv.rect(36, 5, 75, 9, C("wood", 0))
    for gx0 in (38, 48, 58, 68):
        cv.rect(gx0, 6, gx0 + 5, 8, C("yellow", 5))
        cv.hline(gx0, gx0 + 5, 8, C("orange", 4))
        cv.p(gx0, 6, C("white", 6))

    # Carved Cedar Corner Roof Finials
    for fx in (10, 101):
        cv.vline(fx, 5, 8, C("wood", 1))
        cv.p(fx, 5, C("yellow", 5))

    return cv


# ==============================================================================
# 2. Ranch Dairy Creamery — `fm-f18-bld-dairy-creamery.png` (7x6 = 112x96px)
#    `signSlot`: {"dx": 2, "dy": 3, "w": 3, "h": 1} -> x=32..79, y=48..63
# ==============================================================================
def build_dairy_creamery() -> Canvas:
    """목장 유제품 치즈공방 (112x96px): Sky-slate 2-pitch gambrel roof (y=2..42, 42.7% h)
    with oxidized-and-burnished copper vent cupola, whitewashed river-stone walls, and
    Milk-Can + Golden Cheese-Wheel Pictogram signboard (ZERO text).
    """
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & River-Stone Foundation (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 91, 107, 95)
    draw_ground_shadow(cv, 38, 92, 73, 95)
    draw_stone_plinth(cv, 6, 88, 105, 92)

    # ------------------------------------------------------------------
    # B. Whitewashed Stone Masonry Walls + Arched Louver Windows (y=43..88)
    # ------------------------------------------------------------------
    draw_whitewash_stone_wall(cv, 7, 43, 104, 88, seed=73)

    # Flanking 2F Arched Dairy Windows with Sky-Blue Shutters (x=13..27 & x=84..98, y=46..60)
    for wx0, wx1 in ((15, 25), (86, 96)):
        mid = (wx0 + wx1) // 2
        # Sky-blue painted shutters on left & right of window
        for sx0, sx1 in ((wx0 - 3, wx0 - 1), (wx1 + 1, wx1 + 3)):
            cv.rect(sx0, 47, sx1, 59, C("blue", 0))
            for sy in range(48, 59):
                cv.p(sx0 + 1, sy, C("blue", 5 if sy % 2 == 0 else 3))
        # Arched cream stone frame + warm lit glass
        cv.rect(wx0, 46, wx1, 59, C("tile", 0))
        cv.rect(wx0 + 1, 47, wx1 - 1, 58, C("white", 6))
        for y in range(48, 58):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid or y == 53:
                    cv.p(x, y, C("tile", 2))
                else:
                    cv.p(x, y, C("yellow", 5 if y <= 52 else 4))
        cv.p(wx0 + 2, 49, C("white", 6))
        cv.rect(wx0 - 1, 59, wx1 + 1, 60, C("stone", 4))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Gleaming Silver Milk-Can + Cut Golden Cheese-Wheel Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    draw_fascia_frame(cv, 32, 48, 79, 62, plate_ramp="navy", trim_ramp="cha")

    # Left Pictogram (x=38..50, y=50..59): Classic Silver Milk-Can Churn
    # Cap rim & neck (x=41..47, y=50..52)
    cv.hline(41, 47, 50, C("white", 6))
    cv.hline(42, 46, 51, C("steel", 4))
    cv.hline(41, 47, 52, C("steel", 5))
    # Twin side handles (x=39..40 and x=48..49, y=53..55)
    cv.vline(39, 53, 55, C("steel", 5))
    cv.p(40, 53, C("steel", 6))
    cv.vline(49, 53, 55, C("steel", 4))
    cv.p(48, 53, C("steel", 5))
    # Cylindrical silver body (x=40..48, y=53..59)
    for y in range(53, 60):
        for x in range(40, 49):
            if y == 59:
                cv.p(x, y, C("steel", 3))
            elif y == 54:
                cv.p(x, y, C("white", 6 if x <= 44 else 5))
            elif x in (41, 42):
                cv.p(x, y, C("white", 6))  # bright specular stripe
            elif x <= 45:
                cv.p(x, y, C("steel", 6))
            elif x <= 47:
                cv.p(x, y, C("steel", 5))
            else:
                cv.p(x, y, C("steel", 3))

    # Center Cream-Drop Divider Stud (x=53..55, y=54..56)
    cv.p(54, 54, C("yellow", 5))
    cv.hline(53, 55, 55, C("yellow", 5))
    cv.p(54, 56, C("cha", 5))

    # Right Pictogram (x=59..73, y=50..59): 3/4 Golden Swiss Cheese-Wheel with Cut Wedge Notch
    # Top 3/4 oval golden rind plane (x=59..73, y=50..54 — matches cylinder width x=59..73!)
    for y in range(50, 55):
        half = 4 if y == 50 else (6 if y in (51, 54) else 7)
        cx0 = 66 - half
        cx1 = 66 + half
        for x in range(cx0, cx1 + 1):
            # Clean dark cut-wedge notch on front-right (x >= 68, y >= 52)
            if x >= 68 and y >= 52 and (x - 67) >= (54 - y):
                continue
            cv.p(x, y, C("yellow", 5 if (y <= 52 and x <= 69) else 4))
    # Vertical cylindrical cheese wheel side & bright cut interior walls (x=59..73, y=54..59)
    for y in range(54, 60):
        for x in range(59, 74):
            if (x in (59, 73)) and y == 59:
                continue
            if x >= 68 and y <= 55:
                # Recessed inner cut-wall step of the missing wedge
                cv.p(x, y, C("orange", 4))
            elif x <= 66:
                # Smooth waxed golden-yellow front cylinder rind
                cv.p(x, y, C("yellow", 5 if 61 <= x <= 65 else 4) if y < 59 else C("cha", 5))
            elif x == 67:
                # Crisp vertical cut corner edge
                cv.p(x, y, C("cha", 5))
            else:
                # Cut interior cheese face on right
                cv.p(x, y, C("orange", 5 if x <= 71 else 4) if y < 59 else C("cha", 4))
    # Signature round Swiss-cheese eyes (holes) on top & cut faces
    for hx, hy in ((63, 52), (66, 51), (61, 56), (64, 57), (69, 56), (71, 57)):
        cv.p(hx, hy, C("cha", 3))

    # ------------------------------------------------------------------
    # D. Sky-Blue Striped Awning, Lit Cheese/Milk Windows & Entrance (y=63..93)
    # ------------------------------------------------------------------
    # Scalloped sky-blue & crisp-white creamery awning (x=8..103, y=63..68)
    for y in range(63, 69):
        for x in range(8, 104):
            if x in (8, 103) or y == 63:
                cv.p(x, y, C("blue", 0))
            else:
                stripe = ((x - 9) // 4) % 2
                if y == 68:
                    if (x % 4) in (1, 2):
                        cv.p(x, y, C("blue", 4) if stripe == 0 else C("white", 5))
                else:
                    cv.p(
                        x,
                        y,
                        C("blue", 5 if y <= 65 else 4)
                        if stripe == 0
                        else C("white", 6 if y <= 65 else 5),
                    )
    cv.darken_rect(9, 69, 102, 70, steps=1)

    # Left Showcase Window (x=12..39, y=70..85): Aging Racks of Golden Cheese Wheels
    cv.rect(12, 70, 39, 85, C("tile", 0))
    cv.rect(13, 71, 38, 84, C("white", 6))
    for y in range(72, 84):
        for x in range(14, 38):
            cv.p(x, y, C("yellow", 5 if y <= 75 else 4))
    cv.hline(14, 37, 77, C("cedar", 3))
    cv.hline(14, 37, 82, C("cedar", 3))
    # Stacked round golden cheese wheels inside left showcase
    for wy_shelf in (74, 79):
        for wx_w in (16, 23, 30):
            cv.rect(wx_w, wy_shelf, wx_w + 4, wy_shelf + 2, C("cha", 6))
            cv.hline(wx_w, wx_w + 4, wy_shelf, C("orange", 5))
            cv.p(wx_w + 1, wy_shelf + 1, C("cha", 4))
            cv.p(wx_w + 3, wy_shelf + 2, C("cha", 4))
    cv.p(15, 72, C("white", 6))
    cv.rect(11, 85, 40, 86, C("stone", 5))

    # Right Showcase Window (x=72..99, y=70..85): Glass Milk Bottles & Cream Crocks
    cv.rect(72, 70, 99, 85, C("tile", 0))
    cv.rect(73, 71, 98, 84, C("white", 6))
    for y in range(72, 84):
        for x in range(74, 98):
            cv.p(x, y, C("yellow", 5 if y <= 75 else 4))
    cv.hline(74, 97, 77, C("cedar", 3))
    cv.hline(74, 97, 82, C("cedar", 3))
    for wy_shelf in (73, 78):
        for bx in range(76, 96, 4):
            cv.p(bx + 1, wy_shelf, C("blue", 4))  # foil bottle cap
            cv.rect(bx, wy_shelf + 1, bx + 2, wy_shelf + 3, C("white", 6))
            cv.p(bx + 2, wy_shelf + 2, C("coolwhite", 4))
    cv.rect(71, 85, 100, 86, C("stone", 5))

    # Centered Sky-Blue & Whitewashed Dutch Double Entrance (`x=44..67`, y=69..90)
    cv.rect(44, 69, 67, 89, C("tile", 0))
    cv.rect(45, 70, 66, 88, C("white", 6))
    for y in range(71, 89):
        for x in range(47, 65):
            if x in (55, 56):
                cv.p(x, y, C("tile", 0))
            elif y == 80:
                cv.p(x, y, C("white", 6))  # Dutch door horizontal split shelf
            elif 73 <= y <= 78 and (49 <= x <= 53 or 58 <= x <= 62):
                cv.p(x, y, C("white", 6) if (x in (49, 58) and y == 73) else C("yellow", 5))
            else:
                cv.p(x, y, C("blue", 4 if (x % 2 == 0) else 3))
    cv.p(53, 82, C("yellow", 5))
    cv.p(58, 82, C("yellow", 5))

    # 2-Step River-Stone Threshold (x=39..72, y=89..94)
    cv.rect(41, 89, 70, 91, C("stone", 0))
    cv.hline(42, 69, 90, C("stone", 6))
    cv.rect(39, 91, 72, 93, C("stone", 0))
    cv.hline(40, 71, 92, C("stone", 5))

    # Foreground Dairy Props:
    # Left (x=8..21, y=81..91): Pair of Tall Silver Milk Cans
    for mcx in (9, 16):
        cv.rect(mcx, 82, mcx + 5, 91, C("steel", 0))
        cv.hline(mcx + 1, mcx + 4, 82, C("white", 6))
        cv.rect(mcx + 1, 84, mcx + 4, 90, C("steel", 5))
        cv.vline(mcx + 1, 84, 90, C("white", 6))
        cv.vline(mcx + 4, 84, 90, C("steel", 3))

    # Right (x=90..103, y=79..91): Wooden Butter Churn with Plunger + Milk Crate
    cv.vline(94, 79, 83, C("cha", 6))  # wooden dasher handle
    cv.rect(91, 83, 97, 91, C("wood", 0))
    for by in range(84, 91):
        for bx in range(92, 97):
            cv.p(bx, by, C("yellow", 5) if by in (85, 89) else C("cedar", 5 if bx < 95 else 3))
    cv.rect(98, 86, 103, 91, C("wood", 0))
    cv.rect(99, 87, 102, 90, C("cedar", 4))
    cv.p(99, 85, C("white", 6))
    cv.p(101, 85, C("white", 6))

    # ------------------------------------------------------------------
    # E. Sky-Slate Gambrel Roof + Copper Vent Cupola (y=1..42, 42.7% height)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 43, 104, 44, steps=2)

    # Upper Shallow Gambrel Pitch (y=11..23, x tapers 14..97 to 9..102)
    for y in range(11, 24):
        t = (y - 11) / 12.0
        rx0 = int(round(14 - t * 5))
        rx1 = int(round(97 + t * 5))
        course = (y - 11) // 3
        ry = (y - 11) % 3
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.p(x, y, C("tile", 0))
            elif x in (rx0 + 1, rx1 - 1):
                cv.p(x, y, C("white", 6 if x < 56 else 5))
            elif y in (11, 12):
                cv.p(x, y, C("tile", 6 if y == 11 else 4))
            else:
                sx = (x + stagger) % 6
                sun = 1 if x < 64 else 0
                if ry == 2 or sx == 0:
                    cv.p(x, y, C("tile", 3 + sun))
                else:
                    cv.p(x, y, C("tile", min(6, 5 + sun)) if (x + course) % 4 != 0 else C("glass", 5))

    # Crisp Whitewashed Gambrel Knuckle Break Trim (y=23..24)
    cv.hline(8, 103, 23, C("white", 6))
    cv.hline(8, 103, 24, C("tile", 1))

    # Lower Steeper Sky-Slate Gambrel Slope (y=25..42, x tapers 8..103 to 4..107)
    for y in range(25, 43):
        t = (y - 25) / 17.0
        rx0 = int(round(8 - t * 4))
        rx1 = int(round(103 + t * 4))
        course = (y - 25) // 4
        ry = (y - 25) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 42:
                cv.p(x, y, C("tile", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 41:
                cv.p(x, y, C("white", 6 if x < 56 else 5))
            else:
                sx = (x + stagger) % 6
                n = _hnoise(x // 6 + course, course, 52)
                sun = 1 if (x < 56 and y < 35) else (0 if x < 84 else -1)
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("tile", max(1, 2 + sun)))
                else:
                    tone = max(2, min(6, 4 + sun + (1 if ry == 0 else 0) + (1 if n % 6 == 0 else 0)))
                    cv.p(x, y, C("tile" if n % 4 != 0 else "kawara", tone))

    # Centered Copper Vent Cupola (`x=45..66, y=1..14`)
    # Whitewashed louvered cupola base (x=47..64, y=8..13)
    cv.rect(47, 8, 64, 13, C("tile", 0))
    cv.rect(48, 9, 63, 12, C("white", 6))
    for lx0 in (50, 57):
        for ly in (9, 11):
            cv.hline(lx0, lx0 + 4, ly, C("tile", 2))
            cv.hline(lx0, lx0 + 4, ly + 1, C("coolwhite", 4))
    # Burnished Copper & Verdigris-Patina Pagoda Cap (x=45..66, y=4..8)
    for y in range(4, 9):
        half = 6 + (y - 4) * 1
        cx0, cx1 = 55 - half, 56 + half
        for x in range(cx0, cx1 + 1):
            if x in (cx0, cx1) or y == 8:
                cv.p(x, y, C("cha", 1))
            elif y <= 5:
                # Warm burnished copper crown
                cv.p(x, y, C("orange", 5 if x < 56 else 4))
            else:
                # Patina copper ribs alternating with warm copper
                cv.p(x, y, C("teal", 4 if x < 56 else 3) if (x % 3 == 0) else C("cha", 6 if x < 56 else 5))
    # Copper finial spire (x=55..56, y=1..3)
    cv.vline(55, 1, 3, C("yellow", 5))
    cv.p(56, 2, C("cha", 6))
    cv.hline(54, 57, 2, C("yellow", 5))

    return cv


# ==============================================================================
# 3. Hearth Village Bakery — `fm-f18-bld-village-bakery.png` (6x6 = 96x96px)
#    `signSlot`: {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x=16..79, y=48..63
# ==============================================================================
def build_village_bakery() -> Canvas:
    """화덕 시골 빵집 (96x96px): Terracotta barrel-tile 3/4 roof (y=3..42, 41.7% h)
    with tall brick oven chimney, crimson-and-cream striped awning over warm bread
    showcase window, and Golden Wheat + Flaky Croissant Pictogram signboard (ZERO text).
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Brick-Trimmed Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 91, 91, 95)
    draw_ground_shadow(cv, 32, 92, 63, 95)
    draw_stone_plinth(cv, 6, 88, 89, 92)

    # ------------------------------------------------------------------
    # B. Warm Cream Plaster & Brick-Quoin Bakery Walls (y=43..88)
    # ------------------------------------------------------------------
    cv.rect(6, 43, 89, 88, C("brick", 0))
    for y in range(44, 88):
        cy = (y - 44) // 4
        for x in range(7, 89):
            q_w = 4 if (cy % 2 == 0) else 2
            if (x - 6 <= q_w) or (89 - x <= q_w) or y >= 83:
                # Exposed warm red-clay brick quoins & lower brick dado
                is_mortar = ((y - 44) % 4 == 0) or ((x + (cy % 2) * 3) % 6 == 0)
                cv.p(x, y, C("cream", 4) if is_mortar else C("brick", 5 if x < 54 else 4))
            else:
                n = _hnoise(x // 3, y // 3, 61)
                sun = 1 if (x < 54 and y < 65) else 0
                cv.p(x, y, C("cream", min(6, 5 + sun)) if n % 5 != 0 else C("kinari", min(5, 4 + sun)))

    # Carved cedar cornice beam under terracotta eaves (y=43..46)
    cv.rect(6, 43, 89, 46, C("wood", 0))
    cv.hline(7, 88, 44, C("cedar", 5))
    cv.hline(7, 88, 45, C("cedar", 3))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63)
    #    Golden Wheat Sheaf Stalks + Toasted Crescent Croissant Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    draw_fascia_frame(cv, 16, 48, 79, 62, plate_ramp="darkwood", trim_ramp="cha")

    # Left Pictogram (x=23..41, y=50..59): Plump Upright Golden Wheat Sheaf Tied with Crimson Ribbon
    # Three upright/fanning golden wheat stalks & flared bottom straw stems
    for sx, sy in ((29, 59), (30, 58), (32, 59), (32, 58), (35, 59), (34, 58)):
        cv.p(sx, sy, C("cha", 6))
    # Central vertical golden wheat ear (x=31..33, y=50..55)
    cv.vline(32, 50, 56, C("cha", 6))
    for wy in (51, 53, 55):
        cv.p(31, wy, C("yellow", 5))
        cv.p(33, wy, C("yellow", 5))
        cv.p(32, wy - 1, C("yellow", 5))
    # Left curving golden wheat ear (x=25..30, y=51..56)
    cv.line(31, 56, 26, 51, C("cha", 6))
    for wx, wy in ((25, 51), (26, 50), (27, 51), (26, 52), (28, 52), (27, 53), (29, 53), (28, 54), (30, 54)):
        cv.p(wx, wy, C("yellow", 5))
    # Right curving golden wheat ear (x=34..39, y=51..56)
    cv.line(33, 56, 38, 51, C("cha", 6))
    for wx, wy in ((39, 51), (38, 50), (37, 51), (38, 52), (36, 52), (37, 53), (35, 53), (36, 54), (34, 54)):
        cv.p(wx, wy, C("yellow", 5 if wy <= 52 else 4))
    # Crimson ribbon bow cinching the wheat sheaf waist (x=29..35, y=56..57)
    cv.hline(30, 34, 56, C("red", 4))
    cv.p(32, 56, C("red", 5))
    cv.p(29, 57, C("red", 3))
    cv.p(35, 57, C("red", 3))

    # Center Symmetrical Golden Diamond Stud (x=46..48, y=54..56)
    cv.p(47, 54, C("yellow", 5))
    cv.hline(46, 48, 55, C("yellow", 5))
    cv.p(47, 56, C("cha", 5))

    # Right Pictogram (x=53..72, y=51..59): Plump Layered Golden-Brown Crescent Croissant
    # Arching crescent pastry body: thick flaky center top (x=58..67, y=51..55),
    # curving down into toasted crescent horns at (53..57, 55..59) and (68..72, 55..59)
    for y in range(51, 60):
        for x in range(53, 73):
            dx = (x - 62.5) / 9.5
            dy = (y - 57.5) / 6.5
            r = math.hypot(dx, dy)
            if r <= 1.02 and not (y >= 55 and abs(x - 62.5) <= 4.3 and (y - 54) * 1.3 >= (4.5 - abs(x - 62.5)) * 0.6):
                seg = abs(x - 62.5)
                if seg in (2.5, 5.5):
                    cv.p(x, y, C("cha", 4))
                elif seg < 2.5:
                    cv.p(x, y, C("yellow", 5 if y <= 53 else 4))
                elif seg < 5.5:
                    cv.p(x, y, C("orange", 5 if y <= 54 else 4))
                else:
                    cv.p(x, y, C("cha", 6 if y <= 56 else 5))
    # Specular egg-wash shine on center crown
    cv.hline(61, 64, 52, C("white", 6))

    # ------------------------------------------------------------------
    # D. Striped Awning, Warm Bread Showcase, Hearth View & South Door (y=63..93)
    # ------------------------------------------------------------------
    # Crimson-Red & Cream Scalloped Bakery Awning (x=6..89, y=63..69)
    for y in range(63, 70):
        for x in range(6, 90):
            if x in (6, 89) or y == 63:
                cv.p(x, y, C("red", 0))
            else:
                stripe = ((x - 7) // 4) % 2
                if y == 69:
                    if (x % 4) in (1, 2):
                        cv.p(x, y, C("red", 3) if stripe == 0 else C("cream", 5))
                else:
                    cv.p(
                        x,
                        y,
                        C("red", 4 if y <= 65 else 3)
                        if stripe == 0
                        else C("cream", 6 if y <= 65 else 5),
                    )
    cv.darken_rect(8, 70, 87, 71, steps=1)

    # Left Warm Bread Showcase Window (`x=9..35`, y=71..84)
    cv.rect(9, 71, 35, 84, C("wood", 0))
    cv.rect(10, 72, 34, 83, C("cedar", 4))
    for y in range(73, 83):
        for x in range(11, 34):
            cv.p(x, y, C("yellow", 5 if y <= 76 else 4))
    cv.hline(11, 33, 78, C("wood", 2))
    # Upper shelf: Golden round country boules (x=13..17, 20..24, 27..31, y=75..77)
    for bx in (13, 20, 27):
        cv.rect(bx, 76, bx + 4, 77, C("cha", 6))
        cv.hline(bx + 1, bx + 3, 75, C("yellow", 5))
        cv.p(bx + 2, 76, C("white", 6))  # flour score slash
    # Lower shelf: Crusty baguettes & golden brioche loaves (y=79..82)
    for bx in (13, 19, 25, 30):
        cv.rect(bx, 80, bx + 2, 82, C("cha", 5))
        cv.hline(bx, bx + 2, 80, C("orange", 5))
        cv.p(bx + 1, 80, C("white", 6))
    cv.rect(8, 84, 36, 86, C("wood", 0))
    cv.hline(9, 35, 85, C("cedar", 5))

    # Right Hearth-Oven Showcase Window (`x=60..86`, y=71..84)
    cv.rect(60, 71, 86, 84, C("wood", 0))
    cv.rect(61, 72, 85, 83, C("cedar", 4))
    for y in range(73, 83):
        for x in range(62, 85):
            cv.p(x, y, C("orange", 5 if y <= 77 else 4))
    # Brick wood-fired oven arch glowing warmly inside right window (x=65..77, y=74..82)
    cv.rect(65, 75, 77, 82, C("brick", 3))
    cv.hline(66, 76, 74, C("brick", 4))
    cv.rect(68, 77, 74, 82, C("red", 4))
    cv.rect(69, 78, 73, 82, C("yellow", 5))
    cv.p(71, 80, C("white", 6))  # bright hearth flame core
    # Pastry rack beside oven (x=79..83, y=75..82)
    cv.hline(79, 83, 77, C("wood", 2))
    cv.hline(79, 83, 81, C("wood", 2))
    cv.hline(80, 82, 76, C("yellow", 5))
    cv.hline(80, 82, 80, C("orange", 5))
    cv.rect(59, 84, 87, 86, C("wood", 0))
    cv.hline(60, 86, 85, C("cedar", 5))

    # Centered South Bakery Entrance (`x=38..57`, y=70..90 — centered on x=47.5)
    cv.rect(38, 70, 57, 89, C("wood", 0))
    cv.rect(39, 71, 56, 88, C("cedar", 5))
    cv.rect(41, 72, 54, 88, C("wood", 2))
    for y in range(73, 89):
        for x in range(42, 54):
            if 74 <= y <= 80 and 44 <= x <= 51:
                # Warm arched bakery door window
                if y == 74 and x in (44, 51):
                    cv.p(x, y, C("wood", 2))
                elif x == 47 or y == 77:
                    cv.p(x, y, C("wood", 2))
                else:
                    cv.p(x, y, C("yellow", 5 if y <= 76 else 4))
            else:
                cv.p(x, y, C("cha", 5 if (x % 2 == 0) else 4))
    cv.p(52, 83, C("yellow", 5))  # brass doorknob

    # 2-Step Brick & Flagstone Stoop (`x=34..61`, y=89..94)
    cv.rect(36, 89, 59, 91, C("brick", 0))
    cv.hline(37, 58, 90, C("aka", 6))
    cv.rect(34, 91, 61, 93, C("flagstone", 0))
    cv.hline(35, 60, 92, C("flagstone", 5))

    # Foreground Bakery Props:
    # Left (`x=8..19, y=82..91`): Wicker Basket Brimming with Golden Baguettes
    cv.rect(9, 86, 18, 91, C("wood", 0))
    for by in range(87, 91):
        for bx in range(10, 18):
            cv.p(bx, by, C("straw", 5 if (bx + by) % 2 == 0 else 3))
    for bx, bh in ((11, 82), (13, 81), (15, 82), (16, 83)):
        cv.vline(bx, bh, 86, C("cha", 6))
        cv.p(bx, bh, C("yellow", 5))

    # Right (`x=76..88, y=83..91`): Stacked Oven Firewood Logs + White Flour Sack
    cv.rect(76, 85, 82, 91, C("cream", 1))
    cv.rect(77, 86, 81, 90, C("white", 6))
    cv.hline(77, 81, 85, C("red", 4))  # flour sack ribbon
    for lx, ly in ((83, 89), (85, 89), (87, 89), (84, 87), (86, 87)):
        cv.rect(lx, ly, lx + 1, ly + 1, C("cha", 6))
        cv.p(lx, ly, C("yellow", 5))  # cut log end grain

    # ------------------------------------------------------------------
    # E. Terracotta Barrel-Tile 3/4 Roof + Tall Brick Oven Chimney (y=1..42, 41.7% h)
    # ------------------------------------------------------------------
    # Tall Red-Brick Wood-Oven Chimney on Left Roof Slope (`x=11..24, y=2..26`)
    cv.rect(11, 4, 24, 26, C("brick", 0))
    for y in range(5, 26):
        ry = (y - 5) % 3
        for x in range(12, 24):
            if y in (5, 6):
                cv.p(x, y, C("stone", 5 if x < 19 else 4))
            elif ry == 0:
                cv.p(x, y, C("cream", 4))
            else:
                stagger = 2 if ((y // 3) % 2 == 1) else 0
                if (x + stagger) % 5 == 0:
                    cv.p(x, y, C("cream", 3))
                else:
                    cv.p(x, y, C("brick", 5 if x < 19 else 3))
    cv.rect(13, 2, 17, 4, C("aka", 5))
    cv.rect(18, 2, 22, 4, C("aka", 4))
    # Gentle fragrant white bakery steam puffs at y=0..2
    for sx, sy, st in ((15, 1, 6), (16, 0, 6), (17, 1, 5), (20, 1, 5), (21, 0, 5)):
        cv.p(sx, sy, C("white", st))

    # Main 3/4 Scalloped Terracotta Tile Roof Plane (`y=9..42`, x tapers 10..85 to 3..92)
    for y in range(9, 43):
        t = (y - 9) / 33.0
        rx0 = int(round(10 - t * 7))
        rx1 = int(round(85 + t * 7))
        course = (y - 9) // 4
        ry = (y - 9) % 4
        for x in range(rx0, rx1 + 1):
            # Keep upper chimney protruding cleanly through roof on left
            if 11 <= x <= 24 and y <= 21:
                continue
            if x in (rx0, rx1) or y == 42:
                cv.p(x, y, C("aka", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 41:
                cv.p(x, y, C("cedar", 5 if x < 48 else 4))
            elif y in (9, 10):
                # Terracotta ridge barrel tiles
                cv.p(x, y, C("aka", 6 if (x % 4 != 0 and y == 9) else 4))
            else:
                # Barrel mission tile ribs every 5px!
                rib = (x - rx0) % 5
                sun = 1 if (x < 52 and y < 29) else (0 if x < 72 else -1)
                if ry == 3:
                    cv.p(x, y, C("aka", max(1, 3 + sun)))
                elif rib == 0:
                    cv.p(x, y, C("aka", max(1, 2 + sun)))
                elif rib in (1, 2):
                    cv.p(x, y, C("aka", min(7, 5 + sun + (1 if ry == 0 else 0))))
                else:
                    cv.p(x, y, C("rooftile" if (course + x) % 5 == 0 else "aka", max(2, 4 + sun)))

    # Small Eyebrow Bread-Loft Vent Dormer on Right Roof Slope (`x=54..74, y=18..31`)
    d_mid = 64
    for y in range(18, 32):
        half = min(9, 2 + int((y - 18) * 0.7))
        for x in range(d_mid - half, d_mid + half + 1):
            if abs(x - d_mid) == half or y == 31:
                cv.p(x, y, C("wood", 0))
            elif abs(x - d_mid) == half - 1 or y <= 20:
                cv.p(x, y, C("aka", 6 if x < d_mid else 4))
            elif 23 <= y <= 29 and abs(x - d_mid) <= 3:
                cv.p(x, y, C("wood", 1) if (x == d_mid or y == 26) else C("yellow", 5))
            else:
                cv.p(x, y, C("cream", 6 if x < d_mid else 5))

    return cv


# ==============================================================================
# 4. Orchard Cider Tavern & Inn — `fm-f18-bld-cider-tavern-inn.png` (8x7 = 128x112px)
#    `signSlot`: {"dx": 2, "dy": 4, "w": 4, "h": 1} -> x=32..95, y=64..79
# ==============================================================================
def build_cider_tavern_inn() -> Canvas:
    """사과주 여관 주점 (128x112px): 2-story half-timbered gable inn with twin dormer
    windows on rich cedar-shingle 3/4 roof (y=3..48, 41.1% h), oak cider-barrel porch
    with warm lanterns, and Oak Cider Mug + Ripe Red Apple Pictogram signboard (ZERO text).
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & River-Stone Foundation (y=104..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 107, 123, 111)
    draw_ground_shadow(cv, 44, 108, 83, 111)
    draw_stone_plinth(cv, 7, 104, 120, 108)

    # ------------------------------------------------------------------
    # B. 1F Stone-and-Timber Tavern Base (`y=79..104`) + 2F Jettying Half-Timber (`y=48..65`)
    # ------------------------------------------------------------------
    # 1F Warm River-Stone & Cream Plaster Tavern Wall (`x=8..119, y=78..104`)
    cv.rect(8, 78, 119, 104, C("wood", 0))
    for y in range(79, 104):
        for x in range(9, 119):
            if y >= 98:
                # Stone lower wainscot
                is_joint = (y == 98) or ((x + (y % 2) * 4) % 8 == 0)
                cv.p(x, y, C("stone", 2 if is_joint else (5 if x < 68 else 4)))
            else:
                n = _hnoise(x // 3, y // 3, 83)
                cv.p(x, y, C("cream", 5 if x < 68 else 4) if n % 4 != 0 else C("kinari", 4))

    # 2F Jettying Half-Timbered Story (`x=6..121, y=48..79`)
    cv.rect(6, 48, 121, 79, C("wood", 0))
    for y in range(49, 78):
        for x in range(7, 121):
            n = _hnoise(x // 2, y // 2, 91)
            sun = 1 if (x < 72 and y < 64) else 0
            cv.p(x, y, C("cream", min(6, 5 + sun)) if n % 5 != 0 else C("kinari", min(5, 4 + sun)))

    # Heavy Dark-Oak Half-Timber Framing: Top/Mid/Jetty Tie-Beams, Studs & Diagonal Braces
    for hy in (48, 63, 77):
        cv.rect(6, hy, 121, hy + 1, C("wood", 1))
        cv.hline(7, 120, hy + 1, C("cedar", 4))
    for vx in (6, 30, 96, 119):
        cv.rect(vx, 48, vx + 2, 78, C("wood", 1))
        cv.vline(vx + 1, 49, 77, C("cedar", 3))
    # Classic diagonal oak braces in outer 2F panels
    cv.line(8, 56, 13, 63, C("wood", 2))
    cv.line(9, 56, 14, 63, C("cedar", 3))
    cv.line(119, 56, 114, 63, C("wood", 2))
    cv.line(118, 56, 113, 63, C("cedar", 3))
    cv.line(8, 65, 29, 76, C("wood", 2))
    cv.line(29, 65, 8, 76, C("wood", 2))
    cv.line(98, 65, 118, 76, C("wood", 2))
    cv.line(118, 65, 98, 76, C("wood", 2))

    # Flanking 2F Cozy Guestroom Windows + Geranium Flowerboxes (`x=11..27` & `x=100..116`, `y=50..62`)
    for wx0, wx1 in ((11, 27), (100, 116)):
        mid = (wx0 + wx1) // 2
        cv.rect(wx0, 50, wx1, 60, C("wood", 0))
        cv.rect(wx0 + 1, 51, wx1 - 1, 59, C("cedar", 4))
        for y in range(52, 59):
            for x in range(wx0 + 2, wx1 - 1):
                if x == mid or y == 55:
                    cv.p(x, y, C("wood", 1))
                elif x in (wx0 + 2, wx1 - 2) and y < 57:
                    cv.p(x, y, C("red", 4))  # warm crimson guest drapes
                else:
                    cv.p(x, y, C("yellow", 5 if y <= 55 else 4))
        # Blooming flowerbox (y=60..62)
        cv.rect(wx0 - 1, 60, wx1 + 1, 62, C("wood", 0))
        cv.hline(wx0, wx1, 61, C("cedar", 5))
        for fx in range(wx0, wx1 + 1):
            cv.p(fx, 59, C("foliage", 5 if fx % 2 == 0 else 3))
            if fx % 4 == 1:
                cv.p(fx, 59, C("red", 5))
            elif fx % 4 == 3:
                cv.p(fx, 59, C("yellow", 5))

    # Central 2F Mullioned Gallery Ribbon Above Signboard (`x=36..91`, `y=51..61`)
    for gx0 in (37, 56, 75):
        gx1 = gx0 + 15
        gmid = (gx0 + gx1) // 2
        cv.rect(gx0, 51, gx1, 61, C("wood", 0))
        cv.rect(gx0 + 1, 52, gx1 - 1, 60, C("cedar", 3))
        for y in range(53, 60):
            for x in range(gx0 + 2, gx1 - 1):
                if x == gmid or y == 56:
                    cv.p(x, y, C("wood", 1))
                else:
                    cv.p(x, y, C("yellow", 5 if y <= 56 else 4))
        cv.p(gx0 + 3, 54, C("white", 6))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Foaming Oak Cider Mug + Crisp Ripe Red Orchard Apple Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    draw_fascia_frame(cv, 32, 64, 95, 78, plate_ramp="darkwood", trim_ramp="cha")

    # Left-Center Pictogram (x=41..58, y=66..76): Stout Oak-Stave Cider Mug with Brass Hoops & Foam
    # Sturdy mug handle on left (`x=41..44, y=69..74`)
    cv.hline(42, 44, 69, C("yellow", 5))
    cv.vline(41, 70, 73, C("yellow", 5))
    cv.vline(42, 70, 73, C("cha", 5))
    cv.hline(42, 44, 74, C("cha", 5))
    # Oak tankard stave body (`x=45..56, y=69..76`)
    for y in range(69, 77):
        for x in range(45, 57):
            if y in (70, 74):
                # Gleaming brass barrel hoops around tankard!
                cv.p(x, y, C("yellow", 5 if x <= 52 else 4))
            elif y == 76:
                cv.p(x, y, C("cha", 4))
            elif x in (48, 52, 55):
                # Vertical oak stave grooves
                cv.p(x, y, C("cha", 3))
            elif x <= 47:
                cv.p(x, y, C("cha", 7))
            elif x <= 51:
                cv.p(x, y, C("cha", 6))
            else:
                cv.p(x, y, C("cha", 5))
    # Frothy sparkling white-and-gold cider foam head (`x=44..57, y=66..69`)
    for fx, fy, ft in (
        (47, 66, 6), (48, 66, 6), (51, 66, 6), (52, 66, 5),
        (45, 67, 6), (46, 67, 6), (47, 67, 6), (48, 67, 6), (49, 67, 6), (50, 67, 6), (51, 67, 6), (52, 67, 5), (53, 67, 5), (54, 67, 5),
        (44, 68, 6), (45, 68, 6), (46, 68, 5), (47, 68, 6), (48, 68, 6), (49, 68, 5), (50, 68, 6), (51, 68, 5), (52, 68, 5), (53, 68, 5), (54, 68, 4), (55, 68, 5),
        (46, 69, 6), (47, 69, 6), (53, 69, 6), (53, 70, 5),
    ):
        cv.p(fx, fy, C("white", ft))

    # Center Golden Cider-Bubble Diamond Divider (`x=63..65, y=70..72`)
    cv.p(64, 70, C("yellow", 5))
    cv.hline(63, 65, 71, C("yellow", 5))
    cv.p(64, 72, C("cha", 5))

    # Right-Center Pictogram (x=70..85, y=66..76): Plump Ripe Red Orchard Apple + Emerald Leaf
    # Woody stem (`x=77, y=66..68`) + fresh green orchard leaf (`x=78..83, y=66..68`)
    cv.vline(77, 66, 68, C("cha", 6))
    cv.p(76, 66, C("cha", 7))
    for lx, ly, lt in (
        (79, 66, 5), (80, 66, 5), (81, 66, 4),
        (78, 67, 5), (79, 67, 5), (80, 67, 4), (81, 67, 4), (82, 67, 3),
        (79, 68, 4), (80, 68, 3),
    ):
        cv.p(lx, ly, C("green", lt))
    # Plump twin-lobed crimson apple silhouette (`x=72..83, y=68..76`)
    for y in range(68, 77):
        if y == 68:
            spans = [(73, 76), (78, 81)]  # top twin apple shoulders around stem dimple
        elif y == 69:
            spans = [(72, 82)]
        elif y in (70, 71, 72):
            spans = [(71, 83)]
        elif y in (73, 74):
            spans = [(72, 82)]
        elif y == 75:
            spans = [(73, 81)]
        else:
            spans = [(74, 76), (78, 80)]  # subtle bottom apple dimple
        for ax0, ax1 in spans:
            for x in range(ax0, ax1 + 1):
                if x <= 74 and y <= 72:
                    cv.p(x, y, C("red", 5))
                elif x <= 79 and y <= 74:
                    cv.p(x, y, C("red", 4))
                else:
                    cv.p(x, y, C("red", 3 if x < 82 else 2))
    # Crisp glossy apple shine spot on upper-left cheek
    cv.p(73, 70, C("white", 6))
    cv.p(74, 70, C("pink", 5))
    cv.p(73, 71, C("pink", 5))

    # ------------------------------------------------------------------
    # D. 1F Oak-Barrel Porch, Warm Brass Lanterns, Bay Windows & South Door (y=79..110)
    # ------------------------------------------------------------------
    # Projecting Cedar-Shingle Porch Roof (`x=6..121, y=79..83`)
    cv.rect(6, 79, 121, 83, C("wood", 0))
    for y in range(80, 83):
        for x in range(7, 121):
            st = (x + (y % 2) * 3) % 6
            cv.p(x, y, C("cedar", 5 if (y == 80 and st != 0) else (4 if st != 0 else 2)))
    cv.darken_rect(9, 84, 118, 85, steps=1)

    # 4 Heavy Oak Porch Posts (`x=9..11, 45..47, 80..82, 116..118`)
    for px in (9, 45, 80, 116):
        cv.rect(px, 83, px + 2, 104, C("wood", 0))
        cv.vline(px + 1, 84, 103, C("cedar", 4 if px < 70 else 3))

    # Warm Hanging Brass Lanterns Flanking the Entrance (`x=41` & `x=86`, `y=84..90`)
    draw_hanging_lantern(cv, 41, 84)
    draw_hanging_lantern(cv, 86, 84)

    # Left & Right 1F Warm Lit Tavern Bay Windows (`x=14..37` & `x=90..113`, `y=86..99`)
    for wx0, wx1 in ((14, 37), (90, 113)):
        cv.rect(wx0, 86, wx1, 99, C("wood", 0))
        cv.rect(wx0 + 1, 87, wx1 - 1, 98, C("cedar", 4))
        for y in range(88, 98):
            for x in range(wx0 + 2, wx1 - 1):
                if x in (wx0 + 8, wx0 + 15) or y == 93:
                    cv.p(x, y, C("wood", 1))
                elif y <= 90:
                    cv.p(x, y, C("yellow", 5))
                elif y >= 95:
                    # Tavern oak table & amber cider pitchers visible inside
                    cv.p(x, y, C("wood", 2) if y >= 96 else C("orange", 5 if x % 4 == 0 else 4))
                else:
                    cv.p(x, y, C("orange", 5 if y <= 92 else 4))
        cv.p(wx0 + 3, 89, C("white", 6))

    # Centered Heavy Arched Double Oak Tavern Entrance (`x=50..77`, y=84..105)
    cv.rect(50, 84, 77, 104, C("wood", 0))
    cv.rect(51, 85, 76, 103, C("stone", 5))  # dressed stone portal surround
    cv.rect(53, 86, 74, 103, C("wood", 1))
    for y in range(87, 104):
        for x in range(54, 74):
            if x in (63, 64):
                cv.p(x, y, C("wood", 0))
            else:
                d_mid = 58 if x < 63 else 69
                # Warm glowing diamond glass windows in upper doors
                if abs(x - d_mid) + abs(y - 91) <= 2:
                    cv.p(x, y, C("yellow", 5) if abs(x - d_mid) + abs(y - 91) <= 1 else C("orange", 4))
                elif y in (95, 101):
                    cv.p(x, y, C("steel", 3))  # wrought-iron strap hinges
                else:
                    cv.p(x, y, C("cha", 5 if x % 2 == 0 else 4))
    cv.p(61, 97, C("yellow", 5))
    cv.p(66, 97, C("yellow", 5))

    # 2-Step River-Stone Tavern Porch Stairs (`x=45..82`, y=104..110)
    cv.rect(47, 104, 80, 106, C("stone", 0))
    cv.hline(48, 79, 105, C("stone", 6))
    cv.rect(45, 106, 82, 109, C("stone", 0))
    cv.hline(46, 81, 107, C("stone", 5))
    cv.hline(46, 81, 108, C("flagstone", 3))

    # Foreground Oak Barrel & Apple Basket Porch Props:
    # Left Porch (`x=10..27, y=96..107`): Tapped Horizontal Cider Cask on Rack + Upright Oak Barrel
    cv.rect(10, 97, 17, 106, C("wood", 0))
    for by in range(98, 106):
        for bx in range(11, 17):
            cv.p(bx, by, C("steel", 4 if bx < 14 else 2) if by in (99, 104) else C("cha", 6 if bx < 14 else 4))
    # Horizontal tapped cider barrel on wooden cradle (`x=18..28, y=98..106`)
    cv.rect(18, 98, 28, 104, C("wood", 0))
    for by in range(99, 104):
        for bx in range(19, 28):
            cv.p(bx, by, C("yellow", 5) if bx in (20, 26) else C("cha", 6 if by <= 101 else 4))
    cv.p(28, 101, C("yellow", 5))  # brass tap spigot
    cv.vline(20, 104, 106, C("wood", 2))
    cv.vline(26, 104, 106, C("wood", 2))

    # Right Porch (`x=100..117, y=95..107`): Upright Oak Barrel + Basket Overflowing with Red Apples
    cv.rect(109, 97, 117, 106, C("wood", 0))
    for by in range(98, 106):
        for bx in range(110, 117):
            cv.p(bx, by, C("steel", 4 if bx < 114 else 2) if by in (99, 104) else C("cha", 6 if bx < 114 else 4))
    # Wicker basket of red cider apples (`x=100..108, y=99..106`)
    cv.rect(100, 102, 108, 106, C("wood", 0))
    cv.rect(101, 103, 107, 105, C("straw", 4))
    for ax, ay, ac in (
        (101, 101, 4), (103, 100, 5), (105, 101, 4), (107, 101, 3),
        (102, 102, 5), (104, 102, 4), (106, 102, 4),
    ):
        cv.p(ax, ay, C("red", ac))
    cv.p(104, 99, C("green", 5))

    # ------------------------------------------------------------------
    # E. Cedar-Shingle 3/4 Gable Roof + Chimney + Twin Dormer Windows (y=2..48, 41.1% h)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 48, 121, 49, steps=2)

    # Tall River-Stone Hearth Chimney on Left Roof (`x=13..24, y=3..24`)
    cv.rect(13, 5, 24, 24, C("stone", 0))
    for y in range(6, 24):
        for x in range(14, 24):
            if y in (6, 7):
                cv.p(x, y, C("stone", 6 if x < 19 else 4))
            elif (y % 3) == 0 or ((x + (y // 3) * 2) % 5 == 0):
                cv.p(x, y, C("stone", 2))
            else:
                cv.p(x, y, C("stone", 5 if x < 19 else 3))
    cv.rect(15, 3, 18, 5, C("aka", 5))
    cv.rect(19, 3, 22, 5, C("aka", 4))
    for sx, sy, st in ((17, 1, 6), (18, 2, 5), (20, 1, 5), (21, 2, 4)):
        cv.p(sx, sy, C("white", st))

    # Main 3/4 Cedar-and-Brown-Slate Gable Roof Plane (`y=9..48`, x tapers 11..116 to 3..124)
    for y in range(9, 49):
        t = (y - 9) / 39.0
        rx0 = int(round(11 - t * 8))
        rx1 = int(round(116 + t * 8))
        course = (y - 9) // 4
        ry = (y - 9) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if 13 <= x <= 24 and y <= 20:
                continue
            if x in (rx0, rx1) or y == 48:
                cv.p(x, y, C("wood", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 47:
                cv.p(x, y, C("cedar", 5 if x < 64 else 4))
            elif y in (9, 10):
                cv.p(x, y, C("cha", 6 if y == 9 else 4))
            else:
                sx = (x + stagger) % 6
                n = _hnoise(x // 6 + course * 2, course, 77)
                sun = 1 if (x < 64 and y < 31) else (0 if x < 96 else -1)
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("cha", max(1, 2 + sun)))
                else:
                    tone = max(3, min(6, 4 + sun + (1 if ry == 0 else 0) + (1 if n % 5 == 0 else 0)))
                    use_r = "cha" if (n % 3 != 0) else "cedar"
                    cv.p(x, y, C(use_r, min(len(R[use_r]) - 1, tone)))

    # Twin Front-Projecting Half-Timbered Dormer Gables (`d_mid = 36` and `d_mid = 91`, `y=17..45`)
    for d_mid in (36, 91):
        for y in range(17, 46):
            half = min(13, 2 + int((y - 17) * 0.8))
            gx0, gx1 = d_mid - half, d_mid + half
            for x in range(gx0, gx1 + 1):
                dist_edge = half - abs(x - d_mid)
                if dist_edge == 0 or y == 45:
                    cv.p(x, y, C("wood", 0))
                elif dist_edge <= 2 and y < 40:
                    cv.p(x, y, C("cedar", 5 if x < d_mid else 3))
                elif y == 26 or (y > 26 and abs(x - d_mid) == 8):
                    cv.p(x, y, C("cedar", 3))
                else:
                    cv.p(x, y, C("cream", 6 if x < d_mid else 5))
        # Warm lit arched attic dormer window (`d_mid-5 .. d_mid+5`, `y=28..41`)
        for y in range(28, 42):
            for x in range(d_mid - 5, d_mid + 6):
                if y < 31 and abs(x - d_mid) > 5 - (31 - y):
                    continue
                if abs(x - d_mid) == 5 or y in (28, 41):
                    cv.p(x, y, C("wood", 1))
                elif x == d_mid or y == 34:
                    cv.p(x, y, C("wood", 2))
                else:
                    cv.p(x, y, C("yellow", 5 if y <= 34 else 4))
        cv.vline(d_mid, 13, 17, C("cha", 6))
        cv.p(d_mid, 12, C("yellow", 5))

    # Central Roof Ridge Golden Apple Weathervane (`x=63..64, y=2..9`)
    cv.vline(63, 2, 9, C("cha", 6))
    cv.hline(60, 66, 5, C("yellow", 5))
    cv.rect(62, 3, 64, 4, C("red", 4))
    cv.p(62, 3, C("yellow", 5))

    return cv


# ==============================================================================
# Metadata & Strict Verification Pipeline
# ==============================================================================
METADATA_V02 = [
    {
        "id": "fm-f18-bld-seed-general-store",
        "name": "종자·농자재 잡화점",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "store",
            "seed",
            "general-store",
            "porch",
            "shingle",
        ],
        "description": "청록 너와 박공 지붕과 채광창, 원목 포치와 색색의 씨앗 유리병 진열창, 새싹·곡식 자루 픽토그램 현판을 갖춘 종자·농자재 잡화점",
    },
    {
        "id": "fm-f18-bld-dairy-creamery",
        "name": "목장 유제품 치즈공방",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "dairy",
            "creamery",
            "cheese",
            "gambrel",
            "cupola",
        ],
        "description": "구리 환기 큐폴라가 솟은 하늘빛 슬레이트 갬브럴 지붕과 순백 회벽 석재 벽체, 은빛 원유 깡통·황금 치즈 휠 픽토그램 현판을 갖춘 유제품 치즈공방",
    },
    {
        "id": "fm-f18-bld-village-bakery",
        "name": "화덕 시골 빵집",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "bakery",
            "oven",
            "terracotta",
            "bread",
            "croissant",
        ],
        "description": "따스한 테라코타 기와 지붕과 붉은 벽돌 화덕 굴뚝, 줄무늬 차양 아래 노릇한 빵 진열창과 황금 밀 이삭·크루아상 픽토그램 현판이 달린 시골 빵집",
    },
    {
        "id": "fm-f18-bld-cider-tavern-inn",
        "name": "사과주 여관 주점",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "inn",
            "tavern",
            "cider",
            "half-timber",
            "dormer",
        ],
        "description": "쌍둥이 도머 창을 얹은 2층 하프팀버 박공 지붕과 오크 사과주 통·따뜻한 황동 등불 포치, 거품 오크잔·빨간 사과 픽토그램 현판이 있는 사과주 여관 주점",
    },
]

BUILDERS = [
    ("fm-f18-bld-seed-general-store.png", build_seed_general_store, (112, 96)),
    ("fm-f18-bld-dairy-creamery.png", build_dairy_creamery, (112, 96)),
    ("fm-f18-bld-village-bakery.png", build_village_bakery, (96, 96)),
    ("fm-f18-bld-cider-tavern-inn.png", build_cider_tavern_inn, (128, 112)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v02.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs (never overwrites *-x4.png)",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v02_farm_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                pdest = pdir / stage_path.name
                if not pdest.name.endswith("-x4.png"):
                    with Image.open(dest) as im:
                        im4 = im.resize(
                            (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                        )
                        im4.save(pdest)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V02, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V02)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
