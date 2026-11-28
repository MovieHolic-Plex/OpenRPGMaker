#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 1 — Indoor Wall Hangings & Tall Plant (Pure 1-Pass).

Generates 6 locked-palette 1x PNG sprites into:
  tiledata/modern-city/ogv2-wave2-mci/pieces/
    1. mci-wall-clock.png   (16x32)
    2. mci-art-frame.png    (32x32)
    3. mci-menu-board.png   (32x32)
    4. mci-notice-board.png (16x32)
    5. mci-tv-wall.png      (32x32)
    6. mci-plant-tall.png   (16x32)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-wave2-mci/pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.r = ramps
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = self.r[ramp][idx]

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, ramp, idx)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, ramp, idx)

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, ramp, idx)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mci-wall-clock.png (16x32) — Brushed-Rim Wall Clock & Mini Calendar
# ---------------------------------------------------------------------------
def make_wall_clock(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    c = Canvas(16, 32, ramps)

    # Subtle 3/4 top cedar/steel rim depth at y=2
    for x, idx in [(5, 5), (6, 6), (7, 5), (8, 5), (9, 4), (10, 3)]:
        c.set(x, 2, "cedar", idx)

    # Soft bottom-right wall drop shadow behind circular clock
    for x in range(6, 11):
        c.set(x, 15, "concrete", 1)
    for x, y in [(11, 14), (12, 13), (13, 12)]:
        c.set(x, y, "concrete", 1)

    # 12x12 sculpted circular clock body: x=2..13, y=3..14
    circle_spans = {
        3: (5, 10),
        4: (4, 11),
        5: (3, 12),
        6: (2, 13),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (2, 13),
        12: (3, 12),
        13: (4, 11),
        14: (5, 10),
    }
    dial_spans = {
        5: (6, 9),
        6: (5, 10),
        7: (4, 11),
        8: (4, 11),
        9: (4, 11),
        10: (4, 11),
        11: (5, 10),
        12: (6, 9),
    }

    for y, (x0, x1) in circle_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 3
                or y == 14
                or (y - 1 in circle_spans and not (circle_spans[y - 1][0] <= x <= circle_spans[y - 1][1]))
                or (y + 1 in circle_spans and not (circle_spans[y + 1][0] <= x <= circle_spans[y + 1][1]))
            )
            in_dial = y in dial_spans and dial_spans[y][0] <= x <= dial_spans[y][1]
            light_score = (7.5 - x) + (8.5 - y)

            if in_dial:
                # Recessed inner top shadow under bezel
                if y == 5 or (y == 6 and x in (5, 10)):
                    c.set(x, y, "coolwhite", 2)
                elif light_score > 1.5:
                    c.set(x, y, "white", 6)
                elif light_score > -2.0:
                    c.set(x, y, "white", 5)
                else:
                    c.set(x, y, "white", 4)
            elif is_edge:
                if light_score >= 1.5:
                    c.set(x, y, "steel", 2)
                elif light_score >= -1.5:
                    c.set(x, y, "steel", 1)
                else:
                    c.set(x, y, "steel", 0)
            else:
                # Inner brushed bevel ring (warm cedar + brushed steel sheen)
                if light_score >= 2.5:
                    c.set(x, y, "steel", 6)
                elif light_score >= 0.5:
                    c.set(x, y, "steel", 5)
                elif light_score >= -2.0:
                    c.set(x, y, "cedar", 4)
                else:
                    c.set(x, y, "steel", 3)

    # Subtle glass diagonal highlight on dial
    c.set(5, 7, "glass", 6)
    c.set(6, 6, "glass", 6)

    # Cardinal hour ticks (12, 3, 6, 9)
    c.set(7, 5, "cedar", 2)
    c.set(8, 5, "cedar", 2)
    c.set(11, 8, "steel", 3)
    c.set(8, 12, "steel", 3)
    c.set(4, 8, "steel", 3)

    # Clock hands: 10:10 pose + red second hand + brass center pin
    c.set(6, 8, "kuro", 0)
    c.set(5, 7, "kuro", 0)
    c.set(8, 8, "kuro", 0)
    c.set(9, 7, "kuro", 0)
    c.set(10, 6, "kuro", 1)
    c.set(8, 10, "red", 4)
    c.set(9, 11, "red", 4)
    c.set(7, 9, "yellow", 4)

    # Hanging mini tear-off date plaque (x=4..11, y=17..24) + twin binder rings
    c.set(6, 16, "steel", 4)
    c.set(9, 16, "steel", 4)

    # Teal header bar at y=17 (sculpted rounded corners + bright bevel)
    c.set(4, 17, "teal", 1)
    c.hline(5, 8, 17, "teal", 4)
    c.hline(9, 10, 17, "teal", 3)
    c.set(11, 17, "teal", 1)
    c.set(6, 17, "teal", 5)
    c.set(9, 17, "teal", 5)

    # Tear-off coolwhite sheet (x=4..11, y=18..24)
    for y in range(18, 25):
        c.set(4, y, "coolwhite", 3 if y < 24 else 2)
        c.hline(5, 10, y, "coolwhite", 5 if y < 24 else 4)
        c.set(11, y, "coolwhite", 2 if y < 23 else 5)

    # Page curl highlight at bottom-right + thin bottom stack edge
    c.set(10, 24, "white", 6)
    c.set(11, 23, "white", 6)
    c.set(11, 24, "coolwhite", 1)
    c.hline(5, 10, 25, "concrete", 1)

    # Crisp "28" pixel digits across y=19..23 (2 at x=5..6, gap at x=7, 8 at x=8..10)
    # Digit "2"
    c.set(5, 19, "kuro", 2)
    c.set(6, 19, "kuro", 1)
    c.set(6, 20, "kuro", 1)
    c.set(5, 21, "kuro", 2)
    c.set(6, 21, "kuro", 1)
    c.set(5, 22, "kuro", 1)
    c.set(5, 23, "kuro", 1)
    c.set(6, 23, "kuro", 1)

    # Digit "8" with bright hollow counters at (9,20) and (9,22)
    for y in (19, 21, 23):
        c.set(8, y, "kuro", 2)
        c.set(9, y, "kuro", 1)
        c.set(10, y, "kuro", 2)
    for y in (20, 22):
        c.set(8, y, "kuro", 1)
        c.set(9, y, "white", 6)
        c.set(10, y, "kuro", 1)

    return c.save("mci-wall-clock.png")


# ---------------------------------------------------------------------------
# 2. mci-art-frame.png (32x32) — Brass-Lit Framed Landscape Painting
# ---------------------------------------------------------------------------
def make_art_frame(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    c = Canvas(32, 32, ramps)

    # Overhead slim brass gallery picture light (x=10..21, y=1..3) + neck arms (y=4)
    c.set(14, 1, "yellow", 1)
    c.set(15, 1, "yellow", 4)
    c.set(16, 1, "yellow", 3)
    c.set(17, 1, "yellow", 1)

    c.set(10, 2, "yellow", 1)
    c.hline(11, 13, 2, "yellow", 4)
    c.hline(14, 17, 2, "yellow", 5)
    c.hline(18, 20, 2, "yellow", 4)
    c.set(21, 2, "yellow", 1)

    c.set(10, 3, "yellow", 1)
    c.set(11, 3, "yellow", 3)
    c.hline(12, 19, 3, "orange", 5)
    c.hline(14, 17, 3, "yellow", 5)
    c.set(20, 3, "yellow", 3)
    c.set(21, 3, "yellow", 1)

    c.set(13, 4, "yellow", 3)
    c.set(18, 4, "yellow", 2)

    # Soft wall drop shadow beneath & right of frame
    c.hline(4, 29, 28, "concrete", 1)
    c.vline(30, 7, 26, "concrete", 1)

    # Sculpted walnut-and-gold bevel frame (x=2..29, y=5..27) with chamfered corners
    c.hline(3, 28, 5, "wood", 0)
    c.hline(12, 19, 5, "wood", 2)  # warmed under brass lamp

    # 3/4 sunlit top ledge of frame at y=6
    c.set(2, 6, "wood", 0)
    c.hline(3, 10, 6, "wood", 5)
    c.hline(11, 20, 6, "cedar", 6)  # warm lamp pool on walnut top
    c.hline(21, 28, 6, "wood", 5)
    c.set(29, 6, "wood", 0)

    # Inner top molding step at y=7
    c.set(2, 7, "wood", 0)
    c.set(3, 7, "yellow", 4)  # corner filigree pip
    c.hline(4, 27, 7, "wood", 2)
    c.hline(12, 19, 7, "wood", 3)
    c.set(28, 7, "yellow", 3)
    c.set(29, 7, "wood", 0)

    # Side walnut moldings (y=8..24)
    for y in range(8, 25):
        c.set(2, y, "wood", 0)
        c.set(3, y, "wood", 5 if y < 18 else 4)
        c.set(4, y, "wood", 2)
        c.set(27, y, "wood", 3)
        c.set(28, y, "wood", 2)
        c.set(29, y, "wood", 0)

    # Bottom walnut molding (y=25..27)
    c.set(2, 25, "wood", 0)
    c.set(3, 25, "yellow", 4)
    c.hline(4, 27, 25, "wood", 4)
    c.set(28, 25, "yellow", 3)
    c.set(29, 25, "wood", 0)

    c.set(2, 26, "wood", 0)
    c.hline(3, 28, 26, "wood", 2)
    c.set(29, 26, "wood", 0)
    c.hline(3, 28, 27, "wood", 0)

    # Miter lines at corners
    for x, y in [(4, 6), (27, 6), (4, 26), (27, 26)]:
        c.set(x, y, "wood", 1)

    # Inner gilded gold fillet (x=5..26, y=8..24)
    c.hline(5, 26, 8, "yellow", 2)
    c.hline(11, 20, 8, "yellow", 4)
    c.hline(5, 26, 24, "yellow", 4)
    c.hline(10, 21, 24, "yellow", 5)
    c.vline(5, 9, 23, "yellow", 3)
    c.vline(26, 9, 23, "yellow", 2)

    # Cream mat passe-partout (x=6..25, y=9..23)
    c.rect(6, 9, 25, 23, "cream", 5)
    c.hline(6, 25, 9, "cream", 3)      # recessed shadow under top fillet
    c.hline(11, 20, 9, "cream", 4)     # lamp glow
    c.hline(10, 21, 10, "cream", 6)    # bright lit top mat
    c.hline(7, 24, 22, "white", 6)     # inner bottom mat bevel highlight
    c.vline(7, 10, 22, "cream", 4)     # inner left mat bevel

    # Painterly seascape/sunset canvas (x=8..23, y=11..21)
    # Sky gradient (y=11..15)
    sky_rows = [
        # y=11: dusk blue to soft rose
        [("blue", 2), ("blue", 2), ("blue", 3), ("blue", 3), ("pink", 3), ("pink", 3), ("pink", 4), ("pink", 4),
         ("pink", 4), ("pink", 4), ("pink", 3), ("pink", 3), ("blue", 3), ("blue", 3), ("blue", 2), ("blue", 2)],
        # y=12: rose clouds & amber glow
        [("blue", 3), ("pink", 3), ("pink", 4), ("pink", 4), ("pink", 5), ("orange", 4), ("orange", 4), ("orange", 5),
         ("orange", 5), ("orange", 5), ("orange", 4), ("pink", 4), ("pink", 4), ("pink", 3), ("blue", 3), ("blue", 3)],
        # y=13: glowing sun upper arc
        [("pink", 3), ("pink", 4), ("orange", 3), ("orange", 4), ("orange", 4), ("orange", 5), ("orange", 5), ("yellow", 5),
         ("white", 6), ("yellow", 5), ("orange", 5), ("orange", 4), ("orange", 4), ("pink", 4), ("pink", 4), ("pink", 3)],
        # y=14: sun disc core
        [("orange", 3), ("orange", 4), ("orange", 4), ("orange", 5), ("orange", 5), ("yellow", 5), ("yellow", 5), ("white", 6),
         ("white", 6), ("yellow", 5), ("yellow", 5), ("orange", 5), ("orange", 4), ("orange", 4), ("orange", 3), ("pink", 4)],
        # y=15: horizon golden band
        [("orange", 4), ("orange", 4), ("orange", 5), ("orange", 5), ("yellow", 5), ("yellow", 5), ("yellow", 5), ("yellow", 5),
         ("yellow", 5), ("yellow", 5), ("orange", 5), ("orange", 5), ("orange", 4), ("orange", 4), ("orange", 4), ("orange", 3)],
    ]
    for dy, row in enumerate(sky_rows):
        for dx, (ramp, idx) in enumerate(row):
            c.set(8 + dx, 11 + dy, ramp, idx)

    # Ocean water (y=16..21)
    for y in range(16, 22):
        for x in range(8, 24):
            if y == 16:
                c.set(x, y, "blue", 3 if (x % 3) else 4)
            elif y in (17, 18):
                c.set(x, y, "blue", 2 if ((x + y) % 2 == 0) else 3)
            elif y == 19:
                c.set(x, y, "teal", 3 if (x % 2 == 0) else 2)
            else:
                c.set(x, y, "teal", 4 if ((x + y) % 3 == 0) else 3)

    # Shimmering sunset reflection column on sea (around x=15..18)
    for x, y, ramp, idx in [
        (15, 16, "yellow", 5), (16, 16, "white", 6), (17, 16, "yellow", 5), (18, 16, "orange", 5),
        (14, 17, "orange", 4), (16, 17, "yellow", 5), (17, 17, "orange", 5), (19, 17, "orange", 4),
        (15, 18, "orange", 5), (16, 18, "yellow", 5), (18, 18, "orange", 4),
        (16, 19, "orange", 4), (17, 19, "pink", 4),
        (15, 20, "pink", 4), (17, 20, "orange", 5),
    ]:
        c.set(x, y, ramp, idx)

    # Lush coastal headland & pine cliff on left (x=8..13, y=13..17) + right cape (x=21..23)
    cliff_pixels = [
        (8, 13, "foliage", 3), (9, 13, "foliage", 4),
        (8, 14, "foliage", 2), (9, 14, "foliage", 3), (10, 14, "foliage", 4), (11, 14, "orange", 4),
        (8, 15, "foliage", 1), (9, 15, "foliage", 2), (10, 15, "foliage", 3), (11, 15, "foliage", 4), (12, 15, "foliage", 4),
        (8, 16, "foliage", 1), (9, 16, "foliage", 1), (10, 16, "foliage", 2), (11, 16, "foliage", 3), (12, 16, "foliage", 2), (13, 16, "cream", 4),
        (8, 17, "foliage", 2), (9, 17, "foliage", 2), (10, 17, "cream", 5),
        # Right distant island/cape
        (22, 14, "foliage", 3), (23, 14, "foliage", 2),
        (21, 15, "foliage", 4), (22, 15, "foliage", 2), (23, 15, "foliage", 1),
    ]
    for x, y, ramp, idx in cliff_pixels:
        c.set(x, y, ramp, idx)

    # Tiny sailboat silhouette + foreground sandy shore foam
    c.set(13, 14, "white", 6)
    c.set(13, 15, "cream", 6)
    for x, y, ramp, idx in [
        (8, 20, "blue", 5), (9, 20, "white", 6), (10, 20, "blue", 5),
        (8, 21, "cream", 4), (9, 21, "cream", 5), (10, 21, "cream", 4), (11, 21, "blue", 5), (12, 21, "white", 5),
    ]:
        c.set(x, y, ramp, idx)

    return c.save("mci-art-frame.png")


# ---------------------------------------------------------------------------
# 3. mci-menu-board.png (32x32) — Cafe Bistro Wood-Framed Chalkboard Menu
# ---------------------------------------------------------------------------
def make_menu_board(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    c = Canvas(32, 32, ramps)

    # Overhead warm cafe sconce trim (y=1..3) + wrought-iron rail
    c.hline(6, 25, 2, "kuro", 2)
    for sx in (8, 20):
        c.set(sx + 1, 1, "kuro", 1)
        c.set(sx + 2, 1, "kuro", 2)
        c.set(sx, 2, "yellow", 3)
        c.set(sx + 1, 2, "yellow", 5)
        c.set(sx + 2, 2, "yellow", 4)
        c.set(sx + 3, 2, "yellow", 2)
        c.set(sx + 1, 3, "yellow", 5)
        c.set(sx + 2, 3, "orange", 5)

    # Center carved cedar crown plaque between sconces (x=13..18, y=3)
    c.set(13, 3, "cedar", 1)
    c.hline(14, 17, 3, "cedar", 4)
    c.set(18, 3, "cedar", 1)

    # Soft wall shadow below chalk ledge
    c.hline(3, 28, 29, "concrete", 1)

    # Warm cedar frame (x=1..30, y=4..27) with chamfered top outer corners
    c.hline(2, 29, 4, "cedar", 0)
    c.hline(14, 17, 4, "cedar", 5)
    c.set(15, 4, "yellow", 4)
    c.set(16, 4, "yellow", 3)

    # 3/4 sunlit top bevel of cedar frame at y=5
    c.set(1, 5, "cedar", 0)
    c.hline(2, 29, 5, "cedar", 5)
    c.hline(7, 12, 5, "cedar", 6)   # sconce warm pool left
    c.hline(19, 24, 5, "cedar", 6)  # sconce warm pool right
    c.set(30, 5, "cedar", 0)

    # Inner top cedar molding at y=6
    c.set(1, 6, "cedar", 0)
    c.set(2, 6, "cedar", 2)
    c.hline(3, 28, 6, "cedar", 3)
    c.set(29, 6, "cedar", 2)
    c.set(30, 6, "cedar", 0)

    # Cedar side stiles (x=1..3 and x=28..30, y=7..25) with natural wood grain
    for y in range(7, 26):
        c.set(1, y, "cedar", 0)
        c.set(2, y, "cedar", 5 if (y % 5 != 0) else 4)
        c.set(3, y, "cedar", 3 if (y % 4 != 0) else 2)
        c.set(28, y, "cedar", 3 if (y % 4 != 2) else 4)
        c.set(29, y, "cedar", 2 if (y % 5 != 1) else 3)
        c.set(30, y, "cedar", 0)

    # Dark slate chalkboard (x=4..27, y=7..25)
    for y in range(7, 26):
        for x in range(4, 28):
            if y == 7 or x == 4:
                c.set(x, y, "kuro", 0)
            elif (x * 7 + y * 13) % 11 == 0:
                c.set(x, y, "kawara", 1)
            elif (x * 5 + y * 3) % 9 == 0:
                c.set(x, y, "kuro", 2)
            else:
                c.set(x, y, "kuro", 1)

    # Top mint/amber cafe header banner on slate (y=8..9)
    for x in (7, 8, 23, 24):
        c.set(x, 9, "teal", 4)
    c.set(9, 8, "teal", 5)
    c.set(22, 8, "teal", 5)
    for x in (11, 12, 14, 15, 17, 18, 20):
        c.set(x, 8, "yellow", 5)
    for x in (11, 14, 15, 17, 20, 21):
        c.set(x, 9, "orange", 5)

    # Left column: charming pixel espresso cup (y=11..17) + croissant (y=19..23)
    # Steam wisps
    c.set(7, 11, "coolwhite", 4)
    c.set(9, 11, "coolwhite", 3)
    c.set(8, 12, "coolwhite", 5)
    # Espresso cup 3/4 rim + dark crema inside
    c.set(6, 13, "cream", 6)
    c.set(7, 13, "wood", 2)
    c.set(8, 13, "wood", 3)
    c.set(9, 13, "wood", 1)
    c.set(10, 13, "cream", 5)
    # Cup body + handle
    for y in (14, 15):
        c.set(6, y, "cream", 6)
        c.set(7, y, "cream", 6)
        c.set(8, y, "cream", 5)
        c.set(9, y, "cream", 4)
        c.set(10, y, "cream", 3)
        c.set(11, y, "cream", 5)
    c.set(7, 16, "cream", 5)
    c.set(8, 16, "cream", 4)
    c.set(9, 16, "cream", 3)
    # Saucer
    c.set(5, 17, "cream", 4)
    c.hline(6, 9, 17, "cream", 6)
    c.set(10, 17, "cream", 4)
    c.set(11, 17, "cream", 3)

    # Golden flaky crescent croissant (x=5..11, y=19..23)
    croissant = [
        (7, 19, "yellow", 5), (8, 19, "orange", 5), (9, 19, "orange", 4),
        (6, 20, "orange", 5), (7, 20, "yellow", 5), (8, 20, "orange", 3), (9, 20, "orange", 5), (10, 20, "orange", 4),
        (5, 21, "orange", 4), (6, 21, "orange", 5), (7, 21, "orange", 2), (9, 21, "orange", 2), (10, 21, "orange", 4), (11, 21, "orange", 3),
        (5, 22, "orange", 4), (6, 22, "orange", 3), (10, 22, "orange", 3), (11, 22, "orange", 2),
        (6, 23, "orange", 2), (10, 23, "orange", 2),
    ]
    for x, y, ramp, idx in croissant:
        c.set(x, y, ramp, idx)

    # Dotted vertical chalk divider at x=13
    for y in range(11, 25, 2):
        c.set(13, y, "kuro", 3)

    # Right column: section headers + crisp dotted price rows
    # Amber section header (y=11)
    for x in (15, 16, 17, 19, 20):
        c.set(x, 11, "orange", 5 if x < 18 else 4)
    c.set(22, 11, "yellow", 5)

    # Menu rows y=13, 15, 17
    menu_rows = [
        (13, [15, 16, 17, 19], [21, 22], [24, 26]),
        (15, [15, 16, 18, 19, 20], [22], [24, 25, 26]),
        (17, [15, 16, 17], [19, 21, 22], [25, 26]),
    ]
    for y, item_xs, dot_xs, price_xs in menu_rows:
        for x in item_xs:
            c.set(x, y, "cream", 6 if (x % 2) else 5)
        for x in dot_xs:
            c.set(x, y, "kuro", 4)
        for x in price_xs:
            c.set(x, y, "yellow", 5)

    # Mint section header (y=19)
    for x in (15, 16, 18, 19, 20):
        c.set(x, 19, "teal", 5 if x < 18 else 4)

    # Pastry/special rows y=21, 23
    for x in (15, 16, 17, 19, 20):
        c.set(x, 21, "cream", 6)
    c.set(22, 21, "pink", 4)
    c.set(24, 21, "yellow", 5)
    c.set(26, 21, "yellow", 5)

    for x in (15, 16, 18, 19):
        c.set(x, 23, "cream", 5)
    c.set(21, 23, "kuro", 4)
    c.set(22, 23, "kuro", 4)
    c.set(24, 23, "orange", 5)
    c.set(25, 23, "yellow", 5)
    c.set(26, 23, "yellow", 5)

    # Protruding 3/4 chalk ledge (y=26..28) + chalk sticks & felt eraser
    c.set(1, 26, "cedar", 1)
    c.hline(2, 29, 26, "cedar", 6)
    c.set(30, 26, "cedar", 1)

    # Chalk sticks & felt blackboard eraser sitting on ledge
    c.hline(7, 9, 26, "white", 6)
    c.hline(12, 13, 26, "pink", 4)
    c.hline(17, 18, 26, "teal", 5)
    c.hline(22, 25, 25, "orange", 4)
    c.set(22, 25, "orange", 5)
    c.hline(22, 25, 26, "kuro", 2)

    c.set(1, 27, "cedar", 0)
    c.hline(2, 29, 27, "cedar", 3)
    c.hline(6, 20, 27, "cedar", 4)
    c.set(30, 27, "cedar", 0)

    c.hline(2, 29, 28, "cedar", 0)

    return c.save("mci-menu-board.png")


# ---------------------------------------------------------------------------
# 4. mci-notice-board.png (16x32) — Cork Bulletin Board with Pinned Flyers
# ---------------------------------------------------------------------------
def make_notice_board(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    c = Canvas(16, 32, ramps)

    # Brass hanging eyelets on top
    c.set(4, 2, "yellow", 4)
    c.set(11, 2, "yellow", 3)

    # Soft wall shadow below bottom marker tray
    c.hline(3, 12, 29, "concrete", 1)

    # Warm oak frame (x=1..14, y=3..27) with chamfered top outer corners
    c.hline(2, 13, 3, "wood", 0)
    c.set(1, 4, "wood", 0)
    c.hline(2, 13, 4, "wood", 5)
    c.hline(4, 9, 4, "wood", 6)
    c.set(14, 4, "wood", 0)

    for y in range(5, 26):
        c.set(1, y, "wood", 0)
        c.set(2, y, "wood", 5 if (y % 4 != 0) else 4)
        c.set(13, y, "wood", 3 if (y % 4 != 2) else 4)
        c.set(14, y, "wood", 0)

    # Textured warm cork backing (x=3..12, y=5..25)
    cork_palette = [("straw", 2), ("straw", 3), ("cedar", 3), ("straw", 1), ("cedar", 2)]
    for y in range(5, 26):
        for x in range(3, 13):
            if y == 5 or x == 3:
                c.set(x, y, "cedar", 1)
            else:
                ramp, idx = cork_palette[(x * 3 + y * 5) % len(cork_palette)]
                c.set(x, y, ramp, idx)

    # 1) Sky-blue schedule flyer (top-right, x=7..12, y=7..14)
    for y in range(7, 15):
        for x in range(7, 13):
            c.set(x, y, "blue" if y == 8 else "coolwhite", 3 if y == 8 else (5 if x < 12 else 4))
    c.hline(8, 11, 10, "blue", 3)
    c.hline(8, 10, 12, "blue", 2)
    c.set(11, 13, "blue", 4)
    c.hline(8, 12, 15, "cedar", 1)  # flyer shadow on cork
    c.set(9, 7, "red", 4)           # red pushpin head
    c.set(10, 7, "red", 2)

    # 2) Tilted yellow sticky memo overlapping left (x=3..8, y=9..15)
    for y in range(9, 16):
        for x in range(3, 9):
            if (x == 3 and y == 9) or (x == 8 and y == 15):
                continue
            if y == 15 or (x == 8 and y == 14):
                c.set(x, y, "yellow", 4)
            else:
                c.set(x, y, "yellow", 5)
    c.hline(4, 7, 11, "yellow", 2)
    c.hline(4, 6, 13, "yellow", 2)
    c.hline(4, 7, 16, "cedar", 1)
    c.set(5, 9, "teal", 4)          # teal pushpin head
    c.set(6, 9, "teal", 2)

    # 3) Crisp white index card (lower-right, x=8..12, y=16..21)
    c.rect(8, 16, 12, 21, "white", 6)
    c.vline(12, 16, 21, "coolwhite", 4)
    c.hline(9, 11, 18, "teal", 3)
    c.hline(9, 11, 20, "kuro", 3)
    c.hline(9, 12, 22, "cedar", 1)
    c.set(10, 16, "red", 4)         # red pushpin head

    # 4) Coral notice flyer overlapping lower-left (x=4..9, y=17..23)
    for y in range(17, 24):
        for x in range(4, 10):
            if y == 18:
                c.set(x, y, "red", 3)
            elif x == 9 or y == 23:
                c.set(x, y, "pink", 4)
            else:
                c.set(x, y, "pink", 5)
    c.hline(5, 8, 20, "red", 2)
    c.hline(5, 7, 22, "pink", 2)
    c.hline(5, 9, 24, "cedar", 1)
    c.set(6, 17, "teal", 4)         # teal pushpin head

    # Bottom oak & aluminum marker tray (x=1..14, y=26..28)
    c.set(1, 26, "wood", 0)
    c.hline(2, 13, 26, "wood", 6)
    c.set(14, 26, "wood", 0)

    # Red-capped marker + blue magnet resting on tray
    c.set(4, 25, "red", 4)
    c.hline(5, 7, 25, "white", 6)
    c.set(10, 25, "blue", 4)
    c.set(11, 25, "blue", 3)

    c.set(1, 27, "wood", 0)
    c.hline(2, 13, 27, "wood", 3)
    c.hline(3, 9, 27, "wood", 4)
    c.set(14, 27, "wood", 0)
    c.hline(2, 13, 28, "wood", 0)

    return c.save("mci-notice-board.png")


# ---------------------------------------------------------------------------
# 5. mci-tv-wall.png (32x32) — 55" Wall-Mounted OLED Smart TV & Soundbar
# ---------------------------------------------------------------------------
def make_tv_wall(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    c = Canvas(32, 32, ramps)

    # 3/4 ultra-slim brushed gunmetal top panel edge (x=2..29, y=3)
    c.set(2, 3, "kuro", 1)
    c.hline(3, 18, 3, "kuro", 4)
    c.hline(6, 13, 3, "kuro", 5)
    c.hline(19, 28, 3, "kuro", 3)
    c.set(29, 3, "kuro", 1)

    # Razor-slim dark bezel (x=1..30, y=4..21)
    c.rect(1, 4, 30, 20, "kuro", 0)
    c.hline(2, 29, 20, "kuro", 2)   # metallic slim bottom chin
    c.set(15, 20, "kuro", 5)        # center brand badge pip
    c.set(16, 20, "kuro", 4)
    c.hline(2, 29, 21, "kuro", 1)   # recessed under-bezel shadow

    # Vivid evening city/broadcast OLED screen (x=2..29, y=5..19)
    for y in range(5, 20):
        for x in range(2, 30):
            if y <= 6:
                c.set(x, y, "navy", 1)
            elif y <= 8:
                c.set(x, y, "navy", 2)
            elif y == 9:
                c.set(x, y, "navy", 3)
            elif y == 10:
                c.set(x, y, "orange", 4 if x < 18 else 3)
            elif y <= 12:
                c.set(x, y, "orange" if y == 11 else "yellow", 5)
            elif y == 13:
                c.set(x, y, "orange", 4)
            elif y <= 15:
                c.set(x, y, "teal" if ((x + y) % 3 == 0) else "navy", 3 if y == 14 else 2)
            else:
                c.set(x, y, "navy", 0)

    # Evening city skyline silhouettes (x=2..17, y=6..13) + glowing windows
    towers = [
        (3, 5, 9),
        (6, 9, 7),
        (10, 10, 11),
        (11, 13, 8),
        (14, 17, 10),
    ]
    c.set(7, 6, "teal", 5)  # spire beacon
    for x0, x1, top_y in towers:
        for y in range(top_y, 14):
            for x in range(x0, x1 + 1):
                c.set(x, y, "navy", 0 if x == x1 else 1)
                if y > top_y and (x + y) % 2 == 0 and x < x1:
                    if (x * 3 + y) % 5 == 0:
                        c.set(x, y, "yellow", 5)
                    elif (x + y * 2) % 4 == 0:
                        c.set(x, y, "teal", 4)

    # Golden harbor water reflections (y=14..15)
    for x, y, ramp, idx in [
        (4, 14, "yellow", 5), (7, 14, "teal", 4), (8, 14, "yellow", 5), (12, 14, "orange", 5), (15, 14, "teal", 5),
        (6, 15, "orange", 4), (9, 15, "teal", 4), (13, 15, "yellow", 5),
    ]:
        c.set(x, y, ramp, idx)

    # Right live broadcast sports/market graphic panel (x=19..28, y=6..14)
    # "LIVE" badge at top-right (x=24..28, y=6)
    c.set(24, 6, "red", 4)
    c.set(25, 6, "red", 4)
    c.set(26, 6, "white", 6)
    c.set(27, 6, "white", 5)
    c.set(28, 6, "red", 3)

    c.rect(19, 8, 28, 14, "navy", 0)
    c.hline(19, 28, 8, "teal", 4)
    # Rising broadcast graphic bars (teal / orange / yellow)
    c.vline(20, 12, 13, "teal", 3)
    c.vline(22, 11, 13, "teal", 4)
    c.vline(24, 10, 13, "orange", 4)
    c.vline(26, 9, 13, "yellow", 5)
    c.set(27, 9, "teal", 5)

    # Lower chyron news ticker (x=2..29, y=16..18)
    c.rect(2, 16, 7, 18, "red", 4)
    c.hline(2, 7, 16, "orange", 5)
    for x in (3, 5, 6):
        c.set(x, 17, "white", 6)

    c.rect(8, 16, 29, 17, "coolwhite", 5)
    for x in (9, 10, 11, 13, 14, 16, 17, 18, 20, 21, 23, 24):
        c.set(x, 17, "navy", 1)
    c.hline(8, 29, 18, "navy", 1)
    for x, ramp, idx in [(9, "yellow", 5), (10, "yellow", 5), (13, "teal", 5), (14, "teal", 4),
                         (18, "orange", 5), (22, "teal", 5), (23, "teal", 4), (26, "yellow", 5)]:
        c.set(x, 18, ramp, idx)

    # Diagonal OLED glass sheen across upper-left (x=3..10, y=5..11)
    for x, y, ramp, idx in [
        (4, 5, "navy", 3), (5, 5, "glass", 5),
        (3, 6, "navy", 3), (4, 6, "white", 6), (8, 5, "navy", 3),
        (3, 7, "glass", 5), (7, 6, "navy", 3),
        (6, 7, "navy", 4), (5, 8, "navy", 4), (4, 9, "navy", 4),
    ]:
        c.set(x, y, ramp, idx)

    # Concealed wall cable channel (x=15..16, y=22..23)
    c.vline(15, 22, 23, "kuro", 3)
    c.vline(16, 22, 23, "kuro", 2)

    # Sleek wall-mounted soundbar (x=5..26, y=24..26) + cyan status LED
    c.hline(6, 25, 24, "kuro", 4)
    c.hline(8, 15, 24, "kuro", 5)
    c.hline(10, 12, 24, "kuro", 6)

    for x in range(5, 27):
        if x in (5, 26):
            c.set(x, 25, "kuro", 1)
        else:
            c.set(x, 25, "kuro", 2 if (x % 2 == 0) else 1)

    # Crisp cyan status LED on soundbar center
    c.set(15, 25, "teal", 5)
    c.set(16, 25, "teal", 4)

    c.set(5, 26, "kuro", 1)
    c.hline(6, 25, 26, "kuro", 0)
    c.set(26, 26, "kuro", 1)
    c.hline(6, 25, 27, "concrete", 1)

    return c.save("mci-tv-wall.png")


# ---------------------------------------------------------------------------
# 6. mci-plant-tall.png (16x32) — 3/4 Indoor Fiddle-Leaf Fig in Stand Planter
# ---------------------------------------------------------------------------
def draw_fiddle_leaf(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
    ramp: str,
    bright_bias: int = 0,
) -> None:
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    for y in range(max(1, int(cy - ry - 2)), min(21, int(cy + ry + 3))):
        for x in range(max(1, int(cx - rx - 2)), min(15, int(cx + rx + 3))):
            dx = x - cx
            dy = y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            # Violin/fiddle broad-tip lobe modulation
            widen = 1.0 + 0.18 * math.sin(v * 2.4)
            d2 = (u / max(0.65, widen)) ** 2 + v * v
            if d2 <= 1.0:
                if d2 > 0.72:
                    # Soft colored leaf contour (brighter on top-left, dark on bottom-right)
                    idx = 2 if (dx + dy < -0.5) else (1 if (dx + dy < 1.2) else 0)
                elif abs(u) < 0.22 and abs(v) < 0.72:
                    # Pale central leaf midrib vein
                    idx = min(6, 5 + bright_bias)
                else:
                    lit = (-dx * 0.45 - dy * 0.55) / max(rx, ry)
                    if lit > 0.22:
                        idx = min(6, 5 + bright_bias)
                    elif lit > -0.15:
                        idx = min(6, 4 + bright_bias)
                    else:
                        idx = max(1, 3 + bright_bias - 1)
                c.set(x, y, ramp, idx)


def make_plant_tall(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    c = Canvas(16, 32, ramps)

    # Floor contact shadow beneath cross-stand (y=30)
    c.hline(4, 11, 30, "concrete", 0)

    # Woody branched trunk (y=17..22)
    for x, y, ramp, idx in [
        (6, 18, "wood", 4), (7, 18, "wood", 2), (9, 18, "wood", 3),
        (7, 19, "wood", 4), (8, 19, "wood", 2), (9, 19, "wood", 1),
        (7, 20, "cedar", 4), (8, 20, "wood", 2),
        (7, 21, "cedar", 3), (8, 21, "wood", 1),
    ]:
        c.set(x, y, ramp, idx)

    # Deep interior leaf shadow core so layered leaves pop with depth
    for y in range(6, 18):
        x0 = 4 if 8 <= y <= 15 else 5
        x1 = 11 if 8 <= y <= 15 else 10
        for x in range(x0, x1 + 1):
            c.set(x, y, "foliage", 0 if (x + y) % 2 else 1)

    # Back-layer broad leaves (midori & darker foliage)
    draw_fiddle_leaf(c, 4.3, 6.2, 2.7, 3.2, -32, "midori", 0)
    draw_fiddle_leaf(c, 11.2, 6.8, 2.8, 3.1, 35, "midori", 0)
    draw_fiddle_leaf(c, 4.0, 15.5, 2.6, 3.0, -48, "midori", 0)
    draw_fiddle_leaf(c, 11.3, 15.8, 2.6, 2.9, 45, "foliage", 0)

    # Mid- & front-layer sunlit fiddle-leaf fig lobes (x=1..14, y=1..19)
    draw_fiddle_leaf(c, 8.0, 4.0, 2.8, 3.1, 8, "foliage", 1)      # sunlit crown leaf
    draw_fiddle_leaf(c, 3.8, 11.2, 3.0, 2.8, -22, "foliage", 1)   # sunlit left hero leaf
    draw_fiddle_leaf(c, 11.4, 11.5, 2.9, 2.7, 26, "foliage", 0)   # right broad leaf
    draw_fiddle_leaf(c, 7.8, 10.2, 2.9, 3.4, -5, "foliage", 1)    # center-front hero leaf
    draw_fiddle_leaf(c, 7.6, 15.6, 2.5, 2.6, 12, "midori", 1)     # lower-front leaf

    # Hand-tuned sunlit specular leaf tips & crisp central veins
    for x, y, ramp, idx in [
        (7, 1, "foliage", 5), (8, 1, "foliage", 4),
        (7, 2, "foliage", 6), (8, 2, "foliage", 5), (8, 3, "foliage", 6),
        (2, 10, "foliage", 6), (3, 10, "foliage", 6), (4, 11, "foliage", 5),
        (7, 8, "foliage", 6), (7, 9, "foliage", 6), (8, 10, "foliage", 5),
        (12, 10, "foliage", 5), (7, 14, "midori", 6), (8, 15, "midori", 5),
        # Deep tuck shadows under overlapping front leaf edges
        (6, 13, "foliage", 0), (9, 13, "foliage", 0), (5, 8, "foliage", 1), (10, 8, "foliage", 0),
    ]:
        c.set(x, y, ramp, idx)

    # 3/4 elliptical ceramic planter opening & rich potting soil (x=4..11, y=21..23)
    c.hline(5, 10, 21, "cream", 4)
    c.set(5, 21, "cream", 5)
    c.set(6, 21, "cream", 6)
    # Re-poke trunk base emerging from soil center
    c.set(7, 21, "cedar", 3)
    c.set(8, 21, "wood", 1)

    c.set(4, 22, "cream", 5)
    c.set(5, 22, "soil", 2)
    c.set(6, 22, "soil", 1)
    c.set(7, 22, "wood", 2)
    c.set(8, 22, "soil", 0)
    c.set(9, 22, "moss", 2)
    c.set(10, 22, "soil", 1)
    c.set(11, 22, "cream", 2)

    # Front rim lip of ceramic pot (y=23)
    c.set(4, 23, "cream", 2)
    c.set(5, 23, "cream", 6)
    c.set(6, 23, "white", 6)
    c.set(7, 23, "cream", 6)
    c.set(8, 23, "cream", 5)
    c.set(9, 23, "cream", 4)
    c.set(10, 23, "cream", 3)
    c.set(11, 23, "cream", 1)

    # Matte cream upper cylinder (y=24..25)
    for y in (24, 25):
        c.set(4, y, "cream", 1)
        c.set(5, y, "cream", 6)
        c.set(6, y, "cream", 6 if y == 24 else 5)
        c.set(7, y, "cream", 5)
        c.set(8, y, "cream", 4)
        c.set(9, y, "cream", 3)
        c.set(10, y, "cream", 2)
        c.set(11, y, "cream", 0)

    # Dipped terracotta lower cylinder (y=26..27 + curved base y=28)
    for y in (26, 27):
        c.set(4, y, "brick", 1)
        c.set(5, y, "brick", 6)
        c.set(6, y, "aka", 6)
        c.set(7, y, "brick", 5)
        c.set(8, y, "brick", 4)
        c.set(9, y, "brick", 3)
        c.set(10, y, "brick", 2)
        c.set(11, y, "brick", 0)

    c.hline(5, 10, 28, "brick", 3)
    c.set(5, 28, "brick", 4)
    c.set(6, 28, "brick", 5)
    c.set(10, 28, "brick", 1)

    # Short walnut wood cross-stand hugging planter (x=3..12, y=25..30)
    # Left walnut post (sunlit) + right walnut post (shaded)
    c.set(3, 25, "wood", 5)
    c.vline(3, 26, 29, "wood", 4)
    c.set(3, 30, "wood", 1)
    c.set(4, 29, "wood", 3)
    c.set(4, 30, "wood", 2)

    c.set(12, 25, "wood", 3)
    c.vline(12, 26, 29, "wood", 2)
    c.set(12, 30, "wood", 0)
    c.set(11, 29, "wood", 1)
    c.set(11, 30, "wood", 0)

    # Walnut front cross-rail & lap joint at y=28..29
    c.hline(4, 11, 29, "wood", 2)
    c.hline(5, 7, 29, "wood", 4)
    c.set(7, 28, "wood", 5)
    c.set(8, 28, "wood", 3)

    return c.save("mci-plant-tall.png")


def main() -> None:
    ramps = load_ramps()
    outputs = [
        make_wall_clock(ramps),
        make_art_frame(ramps),
        make_menu_board(ramps),
        make_notice_board(ramps),
        make_tv_wall(ramps),
        make_plant_tall(ramps),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"wrote {p.name}: {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
