#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 2: Modern City Interior Windows & Seating (Pure 1-Pass).

Generates 6 1x pixel-art sprites strictly locked to palettes/fable-city.json:
  1. mci-window-curtain.png (32x32, 2x2 hang)
  2. mci-window-city.png    (32x32, 2x2 hang)
  3. mci-window-blind.png   (32x32, 2x2 hang)
  4. mci-wait-bench.png     (48x32, 3x2 floor)
  5. mci-bench-metal.png    (32x16, 2x1 floor)
  6. mci-coffee-table.png   (32x16, 2x1 floor)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata" / "modern-city" / "ogv2-wave2-mci" / "pieces"


class PaletteBook:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[tuple[int, int, int, int]]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r = self.ramps[ramp]
        if idx < 0 or idx >= len(r):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(r)-1}")
        return r[idx]


class Canvas:
    def __init__(self, w: int, h: int, pal: PaletteBook) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        self.set(x, y, self.pal.c(ramp, idx))

    def hline(self, x1: int, x2: int, y: int, ramp: str, idx: int) -> None:
        c = self.pal.c(ramp, idx)
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, ramp: str, idx: int) -> None:
        c = self.pal.c(ramp, idx)
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, ramp: str, idx: int) -> None:
        c = self.pal.c(ramp, idx)
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, c)


def build_window_curtain(pal: PaletteBook) -> Image.Image:
    """1. mci-window-curtain.png (32x32): Sunlit Double Window with Tied-Back Drapes & Sill Plant."""
    cv = Canvas(32, 32, pal)

    # Outer wooden window frame (x=5..26, y=4..26) behind curtains
    cv.rect(5, 4, 26, 25, "wood", 2)
    cv.hline(5, 26, 4, "wood", 0)
    cv.vline(5, 4, 25, "wood", 1)
    cv.vline(26, 4, 25, "wood", 1)
    # Inner cream casement sash frame
    cv.rect(6, 5, 25, 25, "cream", 4)
    cv.hline(6, 25, 5, "cream", 6)
    cv.vline(6, 5, 25, "cream", 5)
    cv.vline(25, 5, 25, "cream", 2)

    # Double sunlit sky-blue glass panes: left (8..14, 6..24), right (17..23, 6..24)
    for px1, px2 in ((8, 14), (17, 23)):
        # Recessed sash shadow border
        cv.hline(px1 - 1, px2 + 1, 6, "cream", 2)
        cv.vline(px1 - 1, 6, 24, "cream", 2)
        cv.vline(px2 + 1, 6, 24, "cream", 5)
        for y in range(7, 25):
            if y <= 10:
                g_idx = 4
            elif y <= 16:
                g_idx = 5
            else:
                g_idx = 6
            cv.hline(px1, px2, y, "glass", g_idx)

        # Soft sunlit garden foliage silhouette near bottom of glass (y=21..24)
        for x in range(px1, px2 + 1):
            if (x + px1) % 3 != 0:
                cv.p(x, 23, "midori", 6)
            cv.p(x, 24, "midori", 5 if (x % 2 == 0) else 6)
        cv.p(px1 + 1, 22, "midori", 6)
        cv.p(px2 - 1, 22, "foliage", 6)

    # Upper horizontal transom bar (y=12) + center vertical mullion (x=15..16)
    cv.hline(7, 24, 12, "cream", 5)
    cv.hline(7, 24, 13, "cream", 2)
    cv.vline(15, 5, 25, "cream", 5)
    cv.vline(16, 5, 25, "cream", 2)
    # Tiny brass casement latch at center mullion (y=17..18)
    cv.p(15, 17, "yellow", 4)
    cv.p(16, 18, "yellow", 2)

    # Diagonal white sunlight glints across left & right panes
    for d in range(5):
        cv.p(9 + d, 8 + d, "white", 6)
        cv.p(10 + d, 8 + d, "glass", 6)
        cv.p(9 + d, 15 + d, "white", 6)
        cv.p(18 + d, 7 + d, "white", 6)
        cv.p(19 + d, 7 + d, "glass", 6)
        cv.p(18 + d, 15 + d, "white", 6)
    cv.p(11, 18, "white", 6)
    cv.p(20, 18, "white", 6)

    # Carved wood curtain rod (x=3..28, y=2..3) & ornate brass finials (x=1..2, 29..30)
    cv.hline(3, 28, 2, "wood", 5)
    cv.hline(3, 16, 2, "cedar", 5)
    cv.hline(3, 28, 3, "wood", 2)
    cv.hline(4, 27, 1, "wood", 0)
    # Wall mounting brackets
    for bx in (6, 25):
        cv.p(bx, 4, "wood", 1)
    # Left brass finial (x=1..3, y=1..4)
    cv.p(2, 1, "yellow", 2)
    cv.p(1, 2, "yellow", 5)
    cv.p(2, 2, "yellow", 4)
    cv.p(3, 2, "yellow", 3)
    cv.p(1, 3, "yellow", 3)
    cv.p(2, 3, "yellow", 2)
    cv.p(3, 3, "yellow", 1)
    cv.p(2, 4, "yellow", 1)
    # Right brass finial (x=28..30, y=1..4)
    cv.p(29, 1, "yellow", 2)
    cv.p(28, 2, "yellow", 4)
    cv.p(29, 2, "yellow", 5)
    cv.p(30, 2, "yellow", 3)
    cv.p(28, 3, "yellow", 2)
    cv.p(29, 3, "yellow", 2)
    cv.p(30, 3, "yellow", 1)
    cv.p(29, 4, "yellow", 1)

    # Brass curtain rings along rod
    for rx in (4, 6, 8, 10, 21, 23, 25, 27):
        cv.p(rx, 2, "yellow", 4)
        cv.p(rx, 3, "yellow", 2)

    # Softly pleated sage-green drapes with warm-cream inner lining, gathered at y=16..18
    # Left drape profile per row y=4..27: (outer_x, inner_x)
    left_spans: dict[int, tuple[int, int]] = {
        4: (3, 10),
        5: (3, 10),
        6: (3, 10),
        7: (3, 9),
        8: (3, 9),
        9: (3, 9),
        10: (2, 9),
        11: (2, 8),
        12: (2, 8),
        13: (2, 8),
        14: (2, 7),
        15: (2, 7),
        16: (3, 7),   # tieback waist
        17: (3, 7),   # tieback waist
        18: (2, 7),
        19: (2, 8),
        20: (2, 8),
        21: (2, 8),
        22: (2, 8),
        23: (2, 8),
        24: (2, 7),
        25: (2, 7),
        26: (2, 6),
        27: (3, 5),
    }
    for y, (lx1, lx2) in left_spans.items():
        for x in range(lx1, lx2 + 1):
            if x == lx1:
                cv.p(x, y, "midori", 1 if y < 25 else 0)
            elif x == lx2:
                # Warm-cream sheer inner lining trim curving down
                cv.p(x, y, "cream", 6 if y < 16 else 5)
            elif x == lx2 - 1 and y not in (16, 17):
                cv.p(x, y, "cream", 3 if (y % 3 == 0) else 4)
            else:
                # Pleat waves in sage midori
                pleat = (x - lx1) % 3
                if pleat == 1:
                    cv.p(x, y, "midori", 6 if y < 14 else 5)
                elif pleat == 2:
                    cv.p(x, y, "midori", 4)
                else:
                    cv.p(x, y, "midori", 2)
        # Right drape mirrored (31 - x) with top-left lighting adjustment
        rx1, rx2 = 31 - lx2, 31 - lx1
        for x in range(rx1, rx2 + 1):
            if x == rx2:
                cv.p(x, y, "midori", 0)
            elif x == rx1:
                cv.p(x, y, "cream", 5 if y < 16 else 4)
            elif x == rx1 + 1 and y not in (16, 17):
                cv.p(x, y, "cream", 3)
            else:
                pleat = (rx2 - x) % 3
                if pleat == 1:
                    cv.p(x, y, "midori", 5 if y < 14 else 4)
                elif pleat == 2:
                    cv.p(x, y, "midori", 3)
                else:
                    cv.p(x, y, "midori", 2)

    # Scalloped bottom hem shadow on drapes
    for hx in (3, 4, 5):
        cv.p(hx, 27, "midori", 1 if hx == 4 else 0)
    for hx in (26, 27, 28):
        cv.p(hx, 27, "midori", 1 if hx == 27 else 0)

    # Golden tie-back cords & tiny tassels at y=16..19
    for x in range(3, 8):
        cv.p(x, 16, "yellow", 5 if x <= 5 else 3)
        cv.p(x, 17, "yellow", 2 if x != 5 else 4)
    cv.p(5, 18, "yellow", 4)
    cv.p(5, 19, "yellow", 2)

    for x in range(24, 29):
        cv.p(x, 16, "yellow", 4 if x <= 26 else 3)
        cv.p(x, 17, "yellow", 2 if x != 26 else 3)
    cv.p(26, 18, "yellow", 4)
    cv.p(26, 19, "yellow", 2)

    # Wooden window sill (x=4..27, y=26..28) — drapes overlap outer ends naturally
    cv.hline(6, 25, 26, "cedar", 6)
    cv.hline(16, 25, 26, "cedar", 5)
    cv.hline(4, 27, 27, "cedar", 3)
    cv.p(4, 27, "wood", 1)
    cv.p(27, 27, "wood", 0)
    cv.hline(5, 26, 28, "wood", 1)
    cv.hline(7, 24, 29, "concrete", 1)

    # Tiny terracotta pot plant sitting on sill (x=17..22, y=19..26)
    # Pot rim (y=23) & tapered clay body (y=24..26)
    cv.hline(18, 21, 23, "aka", 6)
    cv.p(17, 23, "aka", 4)
    cv.p(22, 23, "aka", 2)
    cv.hline(18, 21, 24, "aka", 5)
    cv.p(21, 24, "aka", 3)
    cv.hline(18, 21, 25, "aka", 4)
    cv.p(18, 25, "aka", 5)
    cv.p(21, 25, "aka", 2)
    cv.hline(19, 20, 26, "aka", 2)
    cv.p(18, 26, "wood", 2)  # contact shadow on sill
    cv.p(21, 26, "wood", 2)
    # Lush sunlit leaves + tiny blossom (y=19..22)
    cv.p(19, 22, "foliage", 2)
    cv.p(20, 22, "foliage", 3)
    cv.p(17, 21, "foliage", 5)
    cv.p(18, 21, "foliage", 6)
    cv.p(19, 21, "foliage", 4)
    cv.p(20, 21, "foliage", 5)
    cv.p(21, 21, "foliage", 3)
    cv.p(22, 21, "foliage", 2)
    cv.p(18, 20, "foliage", 6)
    cv.p(19, 20, "foliage", 5)
    cv.p(20, 20, "pink", 5)    # tiny cheerful flower bud
    cv.p(21, 20, "foliage", 4)
    cv.p(19, 19, "foliage", 6)
    cv.p(20, 19, "pink", 4)

    return cv.im


def build_window_city(pal: PaletteBook) -> Image.Image:
    """2. mci-window-city.png (32x32): Panoramic Urban Skyline Window."""
    cv = Canvas(32, 32, pal)

    # Anodized dark architectural header lintel (x=1..30, y=3..4)
    cv.hline(2, 29, 3, "kawara", 4)
    cv.p(1, 3, "kuro", 1)
    cv.p(30, 3, "kuro", 0)
    cv.hline(1, 30, 4, "kuro", 1)
    cv.hline(2, 16, 4, "kuro", 2)

    # Outer dark-anodized frame verticals (x=1..2 and x=29..30, y=4..25)
    for y in range(5, 26):
        cv.p(1, y, "kuro", 1)
        cv.p(2, y, "kawara", 2 if y < 18 else 1)
        cv.p(29, y, "kuro", 2)
        cv.p(30, y, "kuro", 0)

    # Twilight dusk sky background across double glass (x=3..28, y=5..25)
    for y in range(5, 26):
        if y <= 7:
            ramp, idx = "navy", 1
        elif y <= 10:
            ramp, idx = "navy", 2
        elif y <= 13:
            ramp, idx = "navy", 3
        elif y <= 16:
            ramp, idx = "navy", 4
        elif y <= 18:
            ramp, idx = "kawara", 3
        else:
            ramp, idx = "pink", 2
        cv.hline(3, 28, y, ramp, idx)

    # Tiny crescent moon & stars in upper sky
    cv.p(24, 6, "yellow", 5)
    cv.p(25, 6, "white", 6)
    cv.p(25, 7, "yellow", 4)
    cv.p(7, 6, "navy", 5)
    cv.p(19, 6, "white", 5)

    # Far-background high-rise layer (blue[1..2] / kawara[2])
    far_towers = [
        (3, 6, 13),
        (10, 14, 11),
        (17, 21, 9),
        (25, 28, 12),
    ]
    for tx1, tx2, ty in far_towers:
        cv.rect(tx1, ty, tx2, 25, "blue", 1)
        cv.hline(tx1, tx2, ty, "kawara", 3)
        cv.vline(tx1, ty, 25, "blue", 2)

    # Spire + aviation beacon on tall tower (x=19, y=6..8)
    cv.vline(19, 7, 9, "kawara", 4)
    cv.p(19, 6, "red", 4)

    # Foreground crisp skyscraper silhouettes (kuro[1..2] / kawara[1] / navy[0])
    fg_towers = [
        (5, 9, 15, "kawara", 1),
        (11, 14, 17, "navy", 0),
        (18, 23, 12, "kawara", 1),
        (24, 27, 16, "navy", 0),
    ]
    for tx1, tx2, ty, r_name, r_idx in fg_towers:
        cv.rect(tx1, ty, tx2, 25, r_name, r_idx)
        cv.hline(tx1, tx2, ty, "kawara", 2)
        cv.vline(tx1, ty, 25, "kawara", 2)

    # Warm lit office windows (yellow[4..5], orange[4], cool glass[5])
    lit_windows = [
        # Left pane towers
        (4, 15, "yellow", 4),
        (6, 17, "yellow", 5), (8, 17, "orange", 4),
        (6, 19, "yellow", 4), (7, 19, "yellow", 5),
        (6, 21, "glass", 5), (8, 21, "yellow", 4),
        (7, 23, "orange", 4),
        (11, 13, "yellow", 4), (13, 13, "yellow", 5),
        (12, 19, "yellow", 5), (13, 19, "orange", 4),
        (12, 22, "yellow", 4),
        # Right pane towers
        (19, 14, "yellow", 5), (21, 14, "yellow", 4),
        (19, 16, "orange", 4), (20, 16, "yellow", 5), (22, 16, "glass", 5),
        (19, 18, "yellow", 4), (21, 18, "yellow", 5),
        (20, 20, "yellow", 5), (22, 20, "orange", 4),
        (19, 22, "glass", 5), (21, 22, "yellow", 4),
        (25, 18, "yellow", 5), (26, 18, "yellow", 4),
        (25, 20, "orange", 4),
        (26, 22, "yellow", 5),
        (27, 14, "yellow", 4),
    ]
    for wx, wy, wr, wi in lit_windows:
        cv.p(wx, wy, wr, wi)

    # Subtle diagonal glass reflection streaks before mullions
    for d in range(6):
        cv.p(4 + d, 6 + d, "glass", 5)
        if d < 4:
            cv.p(21 + d, 7 + d, "glass", 5)

    # Sleek anodized upper transom (y=9..10) & center vertical mullion (x=15..16)
    cv.hline(2, 29, 9, "kawara", 3)
    cv.hline(2, 29, 10, "kuro", 1)
    cv.vline(15, 5, 25, "kawara", 3)
    cv.vline(16, 5, 25, "kuro", 1)
    # Inner bottom window gasket (y=25)
    cv.hline(3, 14, 25, "kuro", 2)
    cv.hline(17, 28, 25, "kuro", 2)

    # Crisp architectural stone sill (x=1..30, y=26..28) + wall corbel shadow
    cv.hline(1, 30, 26, "stone", 6)
    cv.hline(18, 30, 26, "stone", 5)
    cv.p(1, 26, "stone", 4)
    cv.p(30, 26, "stone", 3)
    cv.hline(1, 30, 27, "stone", 4)
    cv.hline(18, 30, 27, "stone", 3)
    cv.p(1, 27, "stone", 2)
    cv.p(30, 27, "stone", 1)
    cv.hline(2, 29, 28, "stone", 1)
    cv.hline(4, 27, 29, "concrete", 1)

    return cv.im


def build_window_blind(pal: PaletteBook) -> Image.Image:
    """3. mci-window-blind.png (32x32): Modern Venetian Blind Window."""
    cv = Canvas(32, 32, pal)

    # Outer modern architectural casing (x=2..29, y=3..25)
    cv.rect(2, 3, 29, 25, "coolwhite", 4)
    cv.vline(2, 4, 25, "coolwhite", 1)
    cv.vline(29, 4, 25, "coolwhite", 0)
    cv.vline(3, 5, 25, "coolwhite", 5)
    cv.vline(28, 5, 25, "coolwhite", 2)

    # Lower sunlit glass pane (x=4..27, y=17..25)
    for y in range(17, 26):
        if y == 17:
            # Cast shadow directly beneath lowered blind rail
            cv.hline(4, 27, y, "glass", 3)
        elif y <= 20:
            cv.hline(4, 27, y, "glass", 5)
        else:
            cv.hline(4, 27, y, "glass", 6)

    # Soft sunlit courtyard greenery silhouette through lower pane (y=22..25)
    foliage_heights = [
        24, 23, 22, 23, 24, 24, 23, 22, 22, 23, 24, 25,
        25, 24, 23, 22, 23, 23, 24, 23, 22, 23, 24, 24,
    ]
    for idx, fy in enumerate(foliage_heights):
        gx = 4 + idx
        for y in range(fy, 26):
            if y == fy:
                cv.p(gx, y, "foliage", 6 if gx < 16 else 5)
            else:
                cv.p(gx, y, "midori", 6 if (gx + y) % 2 == 0 else 5)

    # Center lower sash mullion (x=15..16, y=17..25)
    cv.vline(15, 17, 25, "coolwhite", 5)
    cv.vline(16, 17, 25, "coolwhite", 2)
    cv.p(15, 17, "coolwhite", 3)
    cv.p(16, 17, "coolwhite", 1)

    # Diagonal sunlit specular glints on lower panes
    for d in range(4):
        cv.p(6 + d, 19 + d, "white", 6)
        cv.p(7 + d, 19 + d, "glass", 6)
        cv.p(19 + d, 18 + d, "white", 6)

    # Clean architectural headbox valance (x=2..29, y=3..5)
    cv.hline(3, 28, 3, "white", 6)
    cv.p(2, 3, "coolwhite", 2)
    cv.p(29, 3, "coolwhite", 1)
    cv.hline(2, 29, 4, "cream", 5)
    cv.hline(3, 18, 4, "cream", 6)
    cv.p(2, 4, "coolwhite", 2)
    cv.p(29, 4, "coolwhite", 0)
    cv.hline(2, 29, 5, "cream", 2)
    cv.p(2, 5, "coolwhite", 1)
    cv.p(29, 5, "coolwhite", 0)

    # Upper half-lowered warm wood/ivory horizontal venetian slats (x=4..27, y=6..16)
    for y in range(6, 16):
        is_lit_slat = (y % 2 == 0)
        for x in range(4, 28):
            if is_lit_slat:
                # Sunlit top face of ivory/warm-wood louver
                if x == 4 or x == 27:
                    cv.p(x, y, "cream", 4)
                elif x < 18:
                    cv.p(x, y, "cream", 6)
                else:
                    cv.p(x, y, "cream", 5)
            else:
                # Shadowed underside & tiny daylight chink at outer edges
                if x in (4, 27):
                    cv.p(x, y, "glass", 4)
                else:
                    cv.p(x, y, "cedar", 3 if x < 16 else 2)

    # Weighted warm-wood bottom rail of blind (x=4..27, y=16)
    cv.hline(4, 27, 16, "cedar", 5)
    cv.hline(17, 27, 16, "cedar", 4)
    cv.p(4, 16, "cedar", 2)
    cv.p(27, 16, "cedar", 2)

    # Vertical woven ladder tapes at x=8 and x=23 (y=6..16)
    for lx in (8, 23):
        for y in range(6, 17):
            if y % 2 == 0:
                cv.p(lx, y, "white", 6)
            else:
                cv.p(lx, y, "cream", 3)

    # Right pull-cord (x=25, y=6..20) + sculpted wooden bell tassel (x=24..26, y=21..23)
    for y in range(6, 21):
        if y >= 17 or y % 2 == 1:
            cv.p(25, y, "cream", 3 if y < 17 else 5)
    # Wooden tassel knob
    cv.p(25, 21, "cedar", 6)
    cv.p(24, 22, "cedar", 5)
    cv.p(25, 22, "cedar", 4)
    cv.p(26, 22, "wood", 2)
    cv.hline(24, 26, 23, "wood", 1)

    # Neat architectural window sill (x=1..30, y=26..28) + soft drop shadow
    cv.hline(1, 30, 26, "white", 6)
    cv.hline(18, 30, 26, "coolwhite", 5)
    cv.p(1, 26, "coolwhite", 3)
    cv.p(30, 26, "coolwhite", 2)
    cv.hline(1, 30, 27, "coolwhite", 3)
    cv.p(1, 27, "coolwhite", 1)
    cv.p(30, 27, "coolwhite", 0)
    cv.hline(2, 29, 28, "coolwhite", 1)
    cv.hline(4, 27, 29, "concrete", 1)

    return cv.im


def build_wait_bench(pal: PaletteBook) -> Image.Image:
    """4. mci-wait-bench.png (48x32): 3-Seat Ergonomic Lobby Waiting Beam Bench."""
    cv = Canvas(48, 32, pal)

    # 3 distinct ergonomic seats: (3..14), (18..29), (33..44) -> notched gaps at 15..17 & 30..32
    seat_ranges = [(3, 14), (18, 29), (33, 44)]

    for sx1, sx2 in seat_ranges:
        # Rounded ergonomic backrest silhouette (y=5..15)
        # y=5: rounded top crest (inset by 2px each side)
        cv.hline(sx1 + 2, sx2 - 2, 5, "teal", 0)
        # y=6: top thickness rim (inset by 1px each side)
        cv.p(sx1 + 1, 6, "teal", 0)
        cv.hline(sx1 + 2, sx2 - 2, 6, "teal", 5)
        cv.p(sx2 - 2, 6, "teal", 4)
        cv.p(sx2 - 1, 6, "teal", 0)

        # y=7..15: sculpted upholstered backrest with bolstered side seams
        for y in range(7, 16):
            cv.p(sx1, y, "teal", 0)
            cv.p(sx2, y, "teal", 0)
            for x in range(sx1 + 1, sx2):
                if y == 7:
                    cv.p(x, y, "teal", 5 if x <= sx1 + 6 else 4)
                elif y <= 10:
                    if x == sx1 + 1:
                        cv.p(x, y, "teal", 4)
                    elif x == sx2 - 1:
                        cv.p(x, y, "glass", 2)
                    elif x <= sx1 + 6:
                        cv.p(x, y, "teal", 4)
                    else:
                        cv.p(x, y, "teal", 3)
                elif y == 12:
                    # Ergonomic stitched lumbar contour seam
                    cv.p(x, y, "teal", 2 if x <= sx1 + 5 else 1)
                elif y <= 14:
                    cv.p(x, y, "teal", 3 if x <= sx1 + 5 else 2)
                else:
                    # Deep crease where backrest meets seat pad (y=15)
                    cv.p(x, y, "teal", 1)

        # Subtle upper-left specular highlight on backrest cushion
        cv.p(sx1 + 2, 8, "teal", 5)
        cv.p(sx1 + 3, 8, "teal", 5)
        cv.p(sx1 + 2, 9, "teal", 5)

        # 3/4 visible cushioned seat pad (y=16..22)
        for y in range(16, 20):
            cv.p(sx1, y, "teal", 1 if y < 19 else 0)
            cv.p(sx2, y, "teal", 0)
            for x in range(sx1 + 1, sx2):
                if y == 16:
                    cv.p(x, y, "teal", 3 if x <= sx1 + 6 else 2)
                elif y in (17, 18):
                    if x <= sx1 + 7:
                        cv.p(x, y, "teal", 5 if (y == 17 and x <= sx1 + 4) else 4)
                    else:
                        cv.p(x, y, "teal", 3)
                else:
                    # Front top ridge of waterfall cushion (y=19)
                    cv.p(x, y, "teal", 5 if x <= sx1 + 6 else 4)

        # Plump waterfall front lip (y=20..21) & dark molded under-shell (y=22)
        cv.p(sx1, 20, "teal", 0)
        cv.hline(sx1 + 1, sx2 - 1, 20, "teal", 3)
        cv.hline(sx1 + 1, sx1 + 5, 20, "teal", 4)
        cv.p(sx2, 20, "teal", 0)

        cv.p(sx1 + 1, 21, "teal", 0)
        cv.hline(sx1 + 2, sx2 - 2, 21, "blue", 1)
        cv.hline(sx1 + 2, sx1 + 6, 21, "teal", 2)
        cv.p(sx2 - 1, 21, "teal", 0)

        cv.hline(sx1 + 2, sx2 - 2, 22, "kuro", 1)

    # Curved brushed-chrome end & divider armrests
    # Left end (x=1..2), Divider 1 (x=15..17), Divider 2 (x=30..32), Right end (x=45..46)
    # Outer left armrest (x=1..2, y=13..23)
    cv.p(2, 12, "steel", 4)
    cv.p(1, 13, "steel", 6)
    cv.p(2, 13, "steel", 5)
    for y in range(14, 23):
        cv.p(1, y, "steel", 5 if y < 19 else 4)
        cv.p(2, y, "steel", 2 if y < 21 else 1)
    cv.p(2, 23, "kuro", 1)

    # Outer right armrest (x=45..46, y=13..23)
    cv.p(45, 12, "steel", 4)
    cv.p(45, 13, "steel", 6)
    cv.p(46, 13, "steel", 3)
    for y in range(14, 23):
        cv.p(45, y, "steel", 5 if y < 19 else 4)
        cv.p(46, y, "steel", 1 if y < 21 else 0)
    cv.p(45, 23, "kuro", 1)

    # Center divider armrests in the notched gaps (x=15..17 and x=30..32, y=12..23)
    for dx in (15, 30):
        cv.p(dx + 1, 12, "steel", 5)
        cv.p(dx, 13, "steel", 2)
        cv.p(dx + 1, 13, "steel", 6)
        cv.p(dx + 2, 13, "steel", 1)
        for y in range(14, 23):
            cv.p(dx, y, "steel", 3 if y < 19 else 1)
            cv.p(dx + 1, y, "steel", 5 if y < 20 else 4)
            cv.p(dx + 2, y, "steel", 1)

    # Heavy dark-steel horizontal support beam (x=3..44, y=23..24)
    cv.hline(3, 44, 23, "kuro", 3)
    for bx in range(4, 44, 4):
        cv.p(bx, 23, "steel", 4)
    cv.hline(3, 44, 24, "kuro", 0)
    # Seat mounting brackets under cushion centers
    for cx in (8, 23, 38):
        cv.p(cx, 22, "kuro", 2)
        cv.p(cx + 1, 22, "kuro", 0)

    # Twin T-foot steel pedestals at x=6..15 and x=32..41 (y=25..30)
    for px_center in (10, 36):
        # Vertical column (px_center..px_center+1, y=25..27)
        for y in range(25, 28):
            cv.p(px_center - 1, y, "kuro", 1)
            cv.p(px_center, y, "steel", 5)
            cv.p(px_center + 1, y, "steel", 3)
            cv.p(px_center + 2, y, "kuro", 0)
        # Flared brushed-chrome T-foot base (px_center-4 .. px_center+5, y=28..29)
        fx1, fx2 = px_center - 4, px_center + 5
        cv.hline(fx1 + 1, fx2 - 1, 28, "steel", 5)
        cv.p(px_center, 28, "steel", 6)
        cv.p(fx1, 28, "steel", 2)
        cv.p(fx2, 28, "steel", 1)
        cv.hline(fx1, fx2, 29, "kuro", 1)
        cv.hline(fx1 + 2, fx2 - 2, 29, "steel", 2)
        # Non-slip rubber glides & subtle contact shadow (y=30)
        cv.p(fx1, 30, "kuro", 0)
        cv.p(fx1 + 1, 30, "kuro", 0)
        cv.p(fx2 - 1, 30, "kuro", 0)
        cv.p(fx2, 30, "kuro", 0)
        cv.hline(fx1 + 2, fx2 - 2, 30, "pavement", 1)

    return cv.im


def build_bench_metal(pal: PaletteBook) -> Image.Image:
    """5. mci-bench-metal.png (32x16): Sleek Concourse Brushed-Steel & Wood-Slat Bench."""
    cv = Canvas(32, 16, pal)

    # 3/4 perspective backless bench (x=2..29, y=2..14)
    # Top-back edge (y=2, x=3..28)
    cv.hline(5, 26, 2, "wood", 1)
    cv.p(3, 2, "steel", 1)
    cv.p(4, 2, "steel", 4)
    cv.p(27, 2, "steel", 3)
    cv.p(28, 2, "steel", 0)

    # 3 warm timber slats separated by crisp dark grooves across x=5..26 (y=3..8)
    # Slat 1 (y=3)
    for x in range(5, 27):
        cv.p(x, 3, "cedar", 6 if x < 16 else 5)
    cv.p(9, 3, "cedar", 5)
    cv.p(21, 3, "cedar", 4)

    # Groove 1 (y=4) with brushed metal center spine glint
    cv.hline(5, 26, 4, "wood", 1)
    cv.p(15, 4, "steel", 3)
    cv.p(16, 4, "steel", 2)

    # Slat 2 (y=5)
    for x in range(5, 27):
        cv.p(x, 5, "cedar", 6 if x < 18 else 5)
    cv.p(7, 5, "cream", 5)
    cv.p(13, 5, "cedar", 5)
    cv.p(23, 5, "cedar", 4)

    # Groove 2 (y=6) with center spine glint
    cv.hline(5, 26, 6, "wood", 1)
    cv.p(15, 6, "steel", 3)
    cv.p(16, 6, "steel", 2)

    # Front bullnose Slat 3 (y=7 sunlit top, y=8 warm wood lip)
    for x in range(5, 27):
        cv.p(x, 7, "cream", 5 if x < 14 else "cedar" if False else 5)
        if x >= 14:
            cv.p(x, 7, "cedar", 6 if x < 22 else 5)
        cv.p(x, 8, "cedar", 4 if x < 17 else 3)

    # Brushed-chrome machined end caps bookending seat plane (left x=2..4, right x=27..29, y=3..8)
    for y in range(3, 9):
        cv.p(2, y, "steel", 1 if y > 3 else 2)
        cv.p(3, y, "steel", 6 if y in (4, 5, 6) else 5)
        cv.p(4, y, "steel", 4 if y < 7 else 3)

        cv.p(27, y, "steel", 5 if y in (4, 5) else 4)
        cv.p(28, y, "steel", 3 if y < 7 else 2)
        cv.p(29, y, "steel", 0)

    # Bevel brushed-steel front apron (x=2..29, y=9..10)
    cv.p(2, 9, "steel", 1)
    cv.hline(3, 18, 9, "steel", 5)
    cv.hline(5, 11, 9, "steel", 6)
    cv.hline(19, 28, 9, "steel", 4)
    cv.p(29, 9, "steel", 0)

    cv.hline(3, 28, 10, "kuro", 1)
    cv.p(2, 10, "kuro", 0)
    cv.p(29, 10, "kuro", 0)

    # Sturdy dark-steel side legs (x=3..5 and x=26..28, y=11..14) + 3/4 rear leg depth + crossbar
    for y in range(11, 14):
        # Left leg
        cv.p(3, y, "kuro", 1)
        cv.p(4, y, "steel", 4)
        cv.p(5, y, "kuro", 0)
        # Right leg
        cv.p(26, y, "kuro", 1)
        cv.p(27, y, "steel", 3)
        cv.p(28, y, "kuro", 0)

    # 3/4 rear leg depth pixels peeking behind
    cv.p(6, 11, "kuro", 0)
    cv.p(25, 11, "kuro", 0)

    # Center under-apron bracket (x=15..16, y=11) + horizontal steel crossbar (x=6..25, y=12..13)
    cv.p(15, 11, "steel", 3)
    cv.p(16, 11, "kuro", 1)
    cv.hline(6, 25, 12, "steel", 3)
    cv.hline(8, 16, 12, "steel", 4)
    cv.hline(6, 25, 13, "kuro", 1)

    # Flared footpads on floor (y=14) — open floor under crossbar (x=7..24 transparent)
    cv.p(2, 14, "kuro", 0)
    cv.p(3, 14, "steel", 3)
    cv.p(4, 14, "steel", 4)
    cv.p(5, 14, "kuro", 1)
    cv.p(6, 14, "kuro", 0)

    cv.p(25, 14, "kuro", 0)
    cv.p(26, 14, "steel", 2)
    cv.p(27, 14, "steel", 3)
    cv.p(28, 14, "kuro", 1)
    cv.p(29, 14, "kuro", 0)

    return cv.im


def build_coffee_table(pal: PaletteBook) -> Image.Image:
    """6. mci-coffee-table.png (32x16): Rounded Walnut Lounge Coffee Table."""
    cv = Canvas(32, 16, pal)

    # Rounded-corner 3/4 warm walnut tabletop (x=2..29, y=1..9)
    # Row spans for smooth rounded oval-rect silhouette
    top_spans: dict[int, tuple[int, int]] = {
        1: (5, 26),
        2: (3, 28),
        3: (2, 29),
        4: (2, 29),
        5: (2, 29),
        6: (2, 29),
        7: (3, 28),
    }
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 1:
                cv.p(x, y, "wood", 1 if x > 14 else 2)
            elif x == x1 or x == x2:
                cv.p(x, y, "wood", 1 if x == x1 else 0)
            elif y == 2 and (x <= 4 or x >= 27):
                cv.p(x, y, "wood", 2 if x <= 4 else 1)
            else:
                # Rich mid-century walnut top with horizontal woodgrain & top-left sheen
                if y == 2:
                    cv.p(x, y, "cedar", 5 if x < 16 else 4)
                elif y == 3:
                    cv.p(x, y, "cedar", 5 if (x < 14 and x % 5 != 0) else 4)
                elif y == 4:
                    cv.p(x, y, "wood", 6 if x < 13 else 5)
                elif y == 5:
                    cv.p(x, y, "cedar", 4 if (x + 2) % 6 != 0 else 3)
                elif y == 6:
                    cv.p(x, y, "wood", 5 if x < 16 else 4)
                else:
                    # Front top rim highlight (y=7)
                    cv.p(x, y, "cedar", 5 if x < 17 else 4)

    # Subtle darker walnut grain streaks on tabletop
    for gx, gy in ((6, 3), (7, 3), (14, 4), (15, 4), (25, 5), (26, 5), (12, 6), (13, 6)):
        cv.p(gx, gy, "wood", 4)

    # Sculpted rounded walnut front thickness lip (y=8..9)
    cv.p(3, 8, "wood", 1)
    cv.hline(4, 17, 8, "wood", 4)
    cv.hline(18, 27, 8, "wood", 3)
    cv.p(28, 8, "wood", 0)

    cv.p(4, 9, "darkwood", 1)
    cv.hline(5, 26, 9, "wood", 1)
    cv.p(27, 9, "darkwood", 0)

    # Prop 1: Tiny white ceramic coffee cup on saucer (x=8..12, y=2..6)
    # Soft cast shadow under saucer
    cv.hline(9, 12, 6, "wood", 2)
    cv.p(12, 5, "wood", 2)
    # White ceramic saucer (x=8..11, y=4..5)
    cv.p(8, 4, "white", 5)
    cv.p(12, 4, "white", 3)
    cv.p(8, 5, "white", 4)
    cv.hline(9, 11, 5, "white", 5)
    cv.p(11, 5, "white", 3)
    # Ceramic cup + dark espresso center + tiny handle
    cv.p(9, 2, "white", 6)
    cv.p(10, 2, "white", 6)
    cv.p(11, 2, "white", 5)
    cv.p(9, 3, "white", 6)
    cv.p(10, 3, "darkwood", 1)  # rich dark coffee inside cup
    cv.p(11, 3, "white", 5)
    cv.p(12, 3, "white", 4)     # tiny cup handle
    cv.p(9, 4, "white", 6)
    cv.p(10, 4, "white", 5)
    cv.p(11, 4, "white", 3)

    # Prop 2: Angled pastel magazine on right side of tabletop (x=17..24, y=3..7)
    # skewed 1px right as y goes down so it reads naturally angled!
    # Drop shadow on walnut
    cv.hline(19, 24, 7, "wood", 2)
    cv.p(24, 5, "wood", 2)
    cv.p(24, 6, "wood", 2)
    # Row y=3: top angled edge of magazine
    cv.p(17, 3, "white", 6)
    cv.p(18, 3, "white", 6)
    cv.p(19, 3, "pink", 5)
    cv.p(20, 3, "pink", 4)
    cv.p(21, 3, "white", 5)
    cv.p(22, 3, "white", 4)
    # Row y=4: pastel pink/coral & teal cover art
    cv.p(17, 4, "white", 5)
    cv.p(18, 4, "pink", 5)
    cv.p(19, 4, "pink", 4)
    cv.p(20, 4, "teal", 5)
    cv.p(21, 4, "teal", 4)
    cv.p(22, 4, "white", 6)
    cv.p(23, 4, "white", 4)
    # Row y=5: lower cover graphic + page edge
    cv.p(18, 5, "white", 6)
    cv.p(19, 5, "pink", 4)
    cv.p(20, 5, "cream", 6)
    cv.p(21, 5, "teal", 4)
    cv.p(22, 5, "pink", 3)
    cv.p(23, 5, "white", 5)
    # Row y=6: bottom white page border of angled magazine
    cv.hline(18, 23, 6, "white", 5)
    cv.p(23, 6, "white", 3)

    # Lower magazine shelf bar & mid-century tapered walnut legs (y=10..14)
    # Recessed back legs (x=8 and x=23, y=10..12) for 3/4 depth
    for y in range(10, 13):
        cv.p(8, y, "darkwood", 1)
        cv.p(23, y, "darkwood", 1)

    # Slatted lower walnut magazine shelf bar (x=6..25, y=11..12)
    # Plus a neat folded cream lookbook resting on the lower shelf (x=12..17, y=10..11)
    cv.hline(12, 17, 10, "cream", 5)
    cv.p(17, 10, "cream", 3)
    cv.hline(6, 25, 11, "cedar", 4)
    cv.hline(12, 17, 11, "cream", 3)
    cv.hline(6, 25, 12, "wood", 1)

    # Tapered front legs: left (x=4..5 -> x=4) and right (x=26..27 -> x=27) with brass tips
    # Left front leg (y=10..14)
    cv.p(4, 10, "wood", 3)
    cv.p(5, 10, "wood", 1)
    cv.p(4, 11, "cedar", 4)
    cv.p(5, 11, "wood", 2)
    cv.p(4, 12, "cedar", 4)
    cv.p(5, 12, "wood", 1)
    cv.p(4, 13, "wood", 3)
    cv.p(5, 13, "darkwood", 1)
    cv.p(4, 14, "yellow", 4)  # brass ferrule foot

    # Right front leg (y=10..14)
    cv.p(26, 10, "wood", 2)
    cv.p(27, 10, "wood", 1)
    cv.p(26, 11, "wood", 3)
    cv.p(27, 11, "wood", 1)
    cv.p(26, 12, "wood", 2)
    cv.p(27, 12, "darkwood", 1)
    cv.p(26, 13, "darkwood", 1)
    cv.p(27, 13, "wood", 2)
    cv.p(27, 14, "yellow", 3)  # brass ferrule foot

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = PaletteBook(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mci-window-curtain.png", (32, 32), build_window_curtain),
        ("mci-window-city.png", (32, 32), build_window_city),
        ("mci-window-blind.png", (32, 32), build_window_blind),
        ("mci-wait-bench.png", (48, 32), build_wait_bench),
        ("mci-bench-metal.png", (32, 16), build_bench_metal),
        ("mci-coffee-table.png", (32, 16), build_coffee_table),
    ]

    print(f"{'Sprite':<24} {'Size':<8} {'Opaque':<8} {'Colors':<8} {'PV':<4} {'AV':<4} {'PB':<4} {'Status'}")
    print("-" * 78)
    failed = False
    for filename, expected_size, builder in specs:
        im = builder(pal)
        assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<24} {f'{rep.width}x{rep.height}':<8} {rep.opaque_pixels:<8} "
            f"{rep.unique_colors:<8} {rep.palette_violations:<4} {rep.alpha_violations:<4} "
            f"{rep.pure_black_pixels:<4} {status}"
        )
        if not rep.ok or (rep.width, rep.height) != expected_size:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
