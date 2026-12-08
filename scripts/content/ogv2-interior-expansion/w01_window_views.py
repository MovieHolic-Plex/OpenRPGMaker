#!/usr/bin/env python3
"""OGv2 Interior Expansion Wave-1: 5 Varied Modern City Exterior Window Views (Pure 1-Pass).

Generates 5 1x pixel-art 32x32 (`2x2` tiles, `hang`) window sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json`, matching `mci-window-city.png`'s exact
architectural silhouette (x=1..30, y=3..29), double-casement transom/mullion geometry,
3/4 protruding sill depth (y=26..28), and subtle wall-contact shadow (y=29):

  1. mci-window-rain-night.png (32x32, 2x2 hang) — Rainy-Night Neon Alley Window
  2. mci-window-sunset.png     (32x32, 2x2 hang) — Golden-Hour Sunset Skyline Window
  3. mci-window-day-park.png   (32x32, 2x2 hang) — Crisp Daytime Park & Avenue Window
  4. mci-window-sakura.png     (32x32, 2x2 hang) — Spring Cherry-Blossom Avenue Window
  5. mci-window-snow-night.png (32x32, 2x2 hang) — Snowy Winter Night Streetlamp Window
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
OUT_DIR = REPO_ROOT / "tiledata" / "modern-city" / "ogv2-interior-expansion" / "pieces"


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
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(r) - 1}")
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


def build_window_rain_night(pal: PaletteBook) -> Image.Image:
    """1. mci-window-rain-night.png (32x32): Rainy-Night Neon Alley Window."""
    cv = Canvas(32, 32, pal)

    # Dark charcoal/navy aluminum header lintel (x=1..30, y=3..4)
    cv.hline(2, 29, 3, "kawara", 3)
    cv.hline(2, 14, 3, "kawara", 4)
    cv.p(1, 3, "kuro", 1)
    cv.p(30, 3, "kuro", 0)
    cv.hline(1, 30, 4, "kuro", 1)
    cv.hline(2, 16, 4, "kawara", 1)

    # Outer dark charcoal/navy frame verticals (x=1..2 and x=29..30, y=5..25)
    for y in range(5, 26):
        cv.p(1, y, "kuro", 1)
        cv.p(2, y, "kawara", 2 if y < 17 else 1)
        cv.p(29, y, "kuro", 2)
        cv.p(30, y, "kuro", 0)

    # Deep indigo rainy night sky across glass viewport (x=3..28, y=5..24)
    for y in range(5, 25):
        if y <= 7:
            ramp, idx = "navy", 0
        elif y <= 10:
            ramp, idx = "blue", 0
        elif y <= 14:
            ramp, idx = "navy", 1
        elif y <= 18:
            ramp, idx = "ink", 1
        else:
            ramp, idx = "kuro", 1
        cv.hline(3, 28, y, ramp, idx)

    # Moody raincloud bank in upper night sky
    cv.hline(5, 11, 6, "kawara", 1)
    cv.hline(7, 13, 7, "kawara", 2)
    cv.hline(18, 25, 6, "kawara", 1)
    cv.hline(20, 27, 7, "blue", 1)

    # Left pane: wet dark-brick alley building & glistening roof parapet (x=3..10, y=12..24)
    cv.rect(3, 13, 10, 24, "brick", 0)
    cv.hline(3, 10, 12, "kawara", 3)  # rain-slicked parapet cap
    cv.p(4, 12, "glass", 4)           # wet cyan highlight on parapet
    cv.p(8, 12, "pink", 3)            # neon bounce on wet parapet
    cv.vline(10, 13, 24, "brick", 1)
    # Wet brick courses catching ambient neon glow
    for by in (14, 16, 18, 20, 22):
        cv.p(4, by, "brick", 1)
        cv.p(6, by + 1, "brick", 1)
        cv.p(8, by, "brick", 2)
    # Warm lit apartment window in brick wall (x=4..5, y=16..18)
    cv.rect(4, 16, 5, 18, "orange", 3)
    cv.p(4, 16, "yellow", 5)
    cv.p(5, 17, "orange", 4)

    # Deeper narrow alley background (x=11..14, y=15..24) with wet fire-escape & puddle shimmer
    cv.rect(11, 15, 14, 24, "kuro", 0)
    cv.hline(11, 14, 15, "kawara", 1)
    cv.p(13, 17, "yellow", 4)
    cv.p(13, 20, "teal", 3)
    # Wet alley asphalt reflection at bottom left (y=23..24)
    cv.p(11, 23, "red", 3)
    cv.p(12, 24, "pink", 4)
    cv.p(13, 24, "orange", 4)
    cv.p(14, 23, "teal", 4)

    # Vertical glowing crimson/magenta neon shop blade sign (x=9..11, y=13..20)
    cv.vline(9, 13, 20, "brick", 2)   # neon halo on brick wall
    cv.vline(10, 13, 20, "red", 4)
    cv.p(10, 14, "pink", 5)
    cv.p(10, 16, "red", 5)
    cv.p(10, 18, "pink", 5)
    cv.p(10, 19, "red", 5)
    cv.p(11, 14, "red", 3)            # mounting bracket + glow
    cv.p(11, 18, "red", 3)

    # Right pane: across-alley multi-story wet building & rooftop AC duct (x=18..28, y=11..24)
    cv.rect(20, 9, 24, 11, "kawara", 1)
    cv.hline(20, 24, 9, "kawara", 3)
    cv.rect(18, 11, 28, 24, "kuro", 1)
    cv.hline(18, 28, 11, "kawara", 3)
    cv.p(19, 11, "teal", 4)           # wet rooftop reflection
    cv.p(25, 11, "glass", 5)
    cv.vline(18, 12, 24, "kawara", 2)
    # Wet brick/tile wall texture on right building
    for wy in (13, 18, 21):
        cv.p(25, wy, "brick", 1)
        cv.p(27, wy, "kawara", 2)

    # Glowing cyan/teal horizontal neon shop fascia sign (x=19..24, y=14..16)
    cv.rect(19, 14, 24, 16, "teal", 2)
    cv.hline(19, 24, 15, "teal", 5)
    cv.p(20, 15, "glass", 6)
    cv.p(22, 15, "white", 6)
    cv.p(23, 15, "teal", 4)
    cv.hline(19, 24, 17, "glass", 2)  # cyan wash down wet facade

    # Glowing warm amber/crimson izakaya/diner neon sign & awning below (x=21..27, y=19..23)
    cv.hline(21, 27, 19, "orange", 4)
    cv.p(22, 19, "yellow", 5)
    cv.p(24, 19, "yellow", 5)
    cv.p(26, 19, "red", 4)
    cv.hline(21, 27, 20, "red", 3)    # striped wet awning
    cv.p(23, 20, "orange", 5)
    cv.p(25, 20, "orange", 4)
    # Warm lit shopfront glass & lantern under awning (y=21..23)
    cv.rect(22, 21, 26, 23, "orange", 3)
    cv.p(22, 21, "yellow", 5)
    cv.p(23, 22, "yellow", 4)
    cv.p(25, 21, "yellow", 5)
    cv.p(27, 21, "red", 4)            # hanging red lantern
    cv.p(27, 22, "orange", 5)
    # Wet rain-slicked alley pavement reflections at bottom right (y=24)
    cv.p(18, 24, "teal", 4)
    cv.p(19, 24, "glass", 5)
    cv.p(21, 24, "teal", 3)
    cv.p(23, 24, "yellow", 4)
    cv.p(24, 24, "orange", 4)
    cv.p(26, 24, "red", 4)

    # Crisp diagonal silver-blue rain streaks & clinging glass droplets across all panes
    rain_streaks = [
        # Upper left & right transom panes (y=5..8)
        ((4, 5), (6, 7), "glass", 5),
        ((10, 6), (12, 8), "coolwhite", 4),
        ((19, 5), (21, 7), "glass", 5),
        ((25, 6), (27, 8), "blue", 4),
        # Main left pane (x=3..14, y=11..24)
        ((4, 11), (7, 14), "glass", 5),
        ((11, 12), (13, 14), "coolwhite", 4),
        ((6, 18), (8, 20), "glass", 6),
        ((11, 19), (13, 21), "blue", 5),
        # Main right pane (x=17..28, y=11..24)
        ((18, 12), (20, 14), "coolwhite", 4),
        ((24, 12), (26, 14), "glass", 5),
        ((18, 18), (20, 20), "glass", 6),
        ((25, 16), (27, 18), "blue", 5),
    ]
    for (sx, sy), (ex, ey), r_name, r_idx in rain_streaks:
        steps = ex - sx
        for d in range(steps + 1):
            cv.p(sx + d, sy + d, r_name, r_idx)

    # Tiny individual water beads clinging to window glass
    for dx, dy, dr, di in (
        (8, 15, "glass", 6),
        (5, 22, "coolwhite", 5),
        (13, 16, "glass", 5),
        (22, 13, "glass", 6),
        (19, 22, "coolwhite", 5),
    ):
        cv.p(dx, dy, dr, di)

    # Dark charcoal/navy upper transom (y=9..10) & center vertical mullion (x=15..16)
    cv.hline(2, 29, 9, "kawara", 3)
    cv.hline(2, 29, 10, "kuro", 1)
    cv.vline(15, 5, 25, "kawara", 3)
    cv.vline(16, 5, 25, "kuro", 1)
    # Gunmetal casement latch at center mullion (y=17..18)
    cv.p(15, 17, "steel", 4)
    cv.p(16, 18, "kuro", 2)
    # Inner bottom window gasket with pooled rain sheen (y=25)
    cv.hline(3, 14, 25, "kuro", 2)
    cv.hline(17, 28, 25, "kuro", 2)
    cv.p(7, 25, "glass", 4)
    cv.p(21, 25, "teal", 4)

    # 3/4 wet dark-slate sill (x=1..30, y=26..28) + water droplets + wall contact shadow (y=29)
    cv.hline(1, 30, 26, "kawara", 5)
    cv.hline(17, 30, 26, "kawara", 4)
    cv.p(1, 26, "kawara", 3)
    cv.p(30, 26, "kawara", 2)
    # Glistening rainwater droplets beaded on the 3/4 sill top (y=26)
    for wx, wr, wi in (
        (5, "glass", 6),
        (10, "white", 6),
        (13, "pink", 4),
        (19, "glass", 6),
        (23, "white", 6),
        (26, "orange", 4),
    ):
        cv.p(wx, 26, wr, wi)
        cv.p(wx + 1, 26, "kawara", 3)

    cv.hline(1, 30, 27, "kawara", 3)
    cv.hline(18, 30, 27, "kawara", 2)
    cv.p(1, 27, "kuro", 2)
    cv.p(30, 27, "kuro", 1)
    cv.hline(2, 29, 28, "kuro", 1)
    cv.hline(4, 27, 29, "concrete", 1)

    return cv.im


def build_window_sunset(pal: PaletteBook) -> Image.Image:
    """2. mci-window-sunset.png (32x32): Golden-Hour Sunset Skyline Window."""
    cv = Canvas(32, 32, pal)

    # Warm oak/bronze architectural header lintel (x=1..30, y=3..4)
    cv.hline(2, 29, 3, "cedar", 4)
    cv.hline(2, 16, 3, "cedar", 5)
    cv.p(1, 3, "wood", 1)
    cv.p(30, 3, "darkwood", 1)
    cv.hline(1, 30, 4, "wood", 1)
    cv.hline(2, 16, 4, "wood", 2)

    # Outer warm oak/bronze frame verticals (x=1..2 and x=29..30, y=5..25)
    for y in range(5, 26):
        cv.p(1, y, "wood", 1)
        cv.p(2, y, "cedar", 4 if y < 18 else 3)
        cv.p(29, y, "wood", 3)
        cv.p(30, y, "darkwood", 1)

    # Rich amber/coral/peach sunset gradient sky across glass (x=3..28, y=5..24)
    for y in range(5, 25):
        if y <= 6:
            ramp, idx = "pink", 2
        elif y <= 8:
            ramp, idx = "pink", 3
        elif y <= 10:
            ramp, idx = "red", 4
        elif y <= 12:
            ramp, idx = "orange", 4
        elif y <= 14:
            ramp, idx = "orange", 5
        elif y <= 17:
            ramp, idx = "yellow", 4
        else:
            ramp, idx = "yellow", 5
        cv.hline(3, 28, y, ramp, idx)

    # Glowing low golden sun disc near horizon (x=11..13, y=13..15)
    cv.rect(11, 13, 13, 15, "yellow", 5)
    cv.p(12, 13, "cream", 6)
    cv.p(11, 14, "cream", 6)
    cv.p(12, 14, "white", 6)
    cv.p(13, 14, "cream", 6)

    # Wisps of golden & coral-lit sunset clouds
    # Left upper cloud wisp (y=6..7)
    cv.hline(5, 10, 6, "orange", 4)
    cv.hline(6, 9, 6, "orange", 5)
    cv.hline(7, 12, 7, "red", 3)
    # Right upper cloud wisp (y=6..8)
    cv.hline(19, 25, 6, "orange", 4)
    cv.hline(20, 23, 6, "yellow", 4)
    cv.hline(18, 24, 7, "red", 4)
    cv.hline(21, 26, 8, "pink", 2)
    # Mid-sky golden cloud ribbon (y=11..12)
    cv.hline(21, 27, 11, "yellow", 5)
    cv.hline(22, 26, 12, "orange", 4)

    # Mid-distance twilight skyline silhouettes (plum/burgundy with warm golden rim-light)
    mid_towers = [
        (3, 7, 14),
        (9, 12, 16),
        (17, 21, 12),
        (24, 28, 14),
    ]
    for tx1, tx2, ty in mid_towers:
        cv.rect(tx1, ty, tx2, 24, "rooftile", 1)
        cv.hline(tx1, tx2, ty, "orange", 4)      # golden sunset roof rim
        cv.vline(tx1, ty, 24, "rooftile", 3)     # sun-kissed edge
    # Communications spire on mid-right tower (x=19, y=7..11)
    cv.vline(19, 8, 11, "rooftile", 2)
    cv.p(19, 7, "yellow", 5)

    # Foreground deep twilight skyscraper silhouettes (ink[1] / brick[0])
    fg_towers = [
        (5, 9, 17, "brick", 0),
        (11, 14, 18, "ink", 1),
        (19, 23, 15, "ink", 1),
        (25, 28, 18, "brick", 0),
    ]
    for tx1, tx2, ty, r_name, r_idx in fg_towers:
        cv.rect(tx1, ty, tx2, 24, r_name, r_idx)
        cv.hline(tx1, tx2, ty, "rooftile", 4)    # warm bronze roof edge
        cv.vline(tx1, ty, 24, "brick", 2)

    # First warm lit twilight office/apartment windows
    lit_windows = [
        (4, 16, "orange", 4),
        (6, 19, "yellow", 5), (8, 19, "orange", 4),
        (6, 21, "yellow", 4),
        (7, 23, "orange", 5),
        (12, 20, "yellow", 5), (13, 22, "orange", 4),
        (18, 14, "yellow", 4),
        (20, 17, "yellow", 5), (22, 17, "orange", 4),
        (20, 19, "cream", 6), (21, 19, "yellow", 4),
        (20, 22, "orange", 5), (22, 21, "yellow", 5),
        (26, 20, "yellow", 5), (27, 22, "orange", 4),
    ]
    for wx, wy, wr, wi in lit_windows:
        cv.p(wx, wy, wr, wi)

    # Diagonal golden sunlight glints across the glass panes
    for d in range(4):
        cv.p(4 + d, 6 + d, "yellow", 5)
        cv.p(5 + d, 6 + d, "orange", 5)
        cv.p(5 + d, 11 + d, "cream", 6)
        cv.p(22 + d, 11 + d, "cream", 6)

    # Warm oak/bronze upper transom (y=9..10) & center vertical mullion (x=15..16)
    cv.hline(2, 29, 9, "cedar", 5)
    cv.hline(17, 29, 9, "cedar", 4)
    cv.hline(2, 29, 10, "wood", 2)
    cv.vline(15, 5, 25, "cedar", 4)
    cv.vline(16, 5, 25, "wood", 2)
    # Warm brass casement handle at center mullion (y=17..18)
    cv.p(15, 17, "yellow", 5)
    cv.p(16, 18, "orange", 3)
    # Inner bottom wooden sash frame (y=25)
    cv.hline(3, 14, 25, "wood", 2)
    cv.hline(17, 28, 25, "wood", 2)

    # 3/4 warm oak/bronze sill bathed in sunset gold (x=1..30, y=26..28) + wall shadow (y=29)
    cv.hline(1, 30, 26, "cedar", 6)
    cv.hline(3, 15, 26, "cream", 5)
    cv.hline(18, 30, 26, "cedar", 5)
    cv.p(1, 26, "cedar", 4)
    cv.p(30, 26, "cedar", 3)
    cv.hline(1, 30, 27, "cedar", 4)
    cv.hline(18, 30, 27, "wood", 4)
    cv.p(1, 27, "wood", 2)
    cv.p(30, 27, "wood", 1)
    cv.hline(2, 29, 28, "wood", 1)
    cv.hline(4, 27, 29, "concrete", 1)

    return cv.im


def build_window_day_park(pal: PaletteBook) -> Image.Image:
    """3. mci-window-day-park.png (32x32): Crisp Daytime Park & Avenue Window."""
    cv = Canvas(32, 32, pal)

    # Clean off-white/birch modern casement header lintel (x=1..30, y=3..4)
    cv.hline(2, 29, 3, "white", 6)
    cv.p(1, 3, "coolwhite", 2)
    cv.p(30, 3, "coolwhite", 1)
    cv.hline(1, 30, 4, "coolwhite", 3)
    cv.hline(2, 16, 4, "white", 5)
    cv.p(1, 4, "coolwhite", 1)
    cv.p(30, 4, "coolwhite", 0)

    # Outer off-white/birch casement verticals (x=1..2 and x=29..30, y=5..25)
    for y in range(5, 26):
        cv.p(1, y, "coolwhite", 2)
        cv.p(2, y, "white", 6 if y < 19 else 5)
        cv.p(29, y, "coolwhite", 4)
        cv.p(30, y, "coolwhite", 1)

    # Bright daytime blue sky gradient across glass (x=3..28, y=5..24)
    for y in range(5, 25):
        if y <= 6:
            ramp, idx = "blue", 3
        elif y <= 10:
            ramp, idx = "blue", 4
        elif y <= 14:
            ramp, idx = "blue", 5
        else:
            ramp, idx = "glass", 6
        cv.hline(3, 28, y, ramp, idx)

    # Soft puffy cumulus clouds sculpted in clustered pixels
    # Left upper cloud (x=5..11, y=6..8)
    cv.hline(7, 9, 6, "white", 6)
    cv.hline(5, 11, 7, "white", 6)
    cv.p(11, 7, "white", 5)
    cv.hline(6, 11, 8, "coolwhite", 4)
    cv.p(7, 8, "white", 5)
    # Right puffy cloud visible across transom & upper main pane (x=19..26, y=6..12)
    cv.hline(21, 24, 6, "white", 6)
    cv.hline(19, 26, 7, "white", 6)
    cv.hline(18, 26, 8, "white", 5)
    cv.p(20, 8, "white", 6)
    cv.hline(19, 25, 11, "white", 6)
    cv.hline(20, 26, 12, "coolwhite", 4)

    # Warm low-rise avenue buildings behind the park canopy
    # Left cream & terracotta town building (x=3..8, y=14..22)
    cv.hline(3, 8, 14, "rooftile", 4)
    cv.hline(3, 6, 14, "rooftile", 5)
    cv.rect(3, 15, 8, 22, "cream", 5)
    cv.vline(8, 15, 22, "cream", 3)
    cv.p(4, 16, "glass", 3)
    cv.p(6, 16, "glass", 4)
    cv.p(4, 19, "glass", 3)
    # Right sunlit brick low-rise avenue building (x=22..28, y=13..22)
    cv.hline(22, 28, 13, "stone", 6)
    cv.rect(22, 14, 28, 22, "aka", 5)
    cv.vline(22, 14, 22, "aka", 6)
    cv.p(24, 15, "glass", 3)
    cv.p(26, 15, "glass", 4)
    cv.p(26, 18, "glass", 3)

    # Sunlit park lawn & sandy avenue footpath along bottom of view (y=22..24)
    cv.hline(3, 28, 22, "lawn", 5)
    cv.hline(3, 28, 23, "lawn", 4)
    cv.hline(3, 28, 24, "cream", 4)   # warm park promenade path
    cv.hline(8, 21, 24, "lawn", 3)    # tree shade on park grass

    # Lush multi-clustered park tree canopies (keyaki leaf clusters, top-left lit)
    # Tree 1 (left-center park zelkova: x=5..14, y=16..23)
    t1_rows = {
        16: [(8, 11, "foliage", 6)],
        17: [(7, 10, "foliage", 6), (11, 13, "foliage", 5)],
        18: [(6, 9, "foliage", 6), (10, 12, "foliage", 5), (13, 14, "foliage", 4)],
        19: [(5, 7, "foliage", 6), (8, 11, "foliage", 5), (12, 14, "foliage", 3)],
        20: [(5, 8, "foliage", 5), (9, 10, "foliage", 3), (11, 13, "foliage", 4), (14, 14, "foliage", 2)],
        21: [(6, 8, "foliage", 4), (9, 12, "foliage", 3), (13, 14, "foliage", 2)],
        22: [(7, 12, "foliage", 2)],
    }
    for y, spans in t1_rows.items():
        for x1, x2, r_name, r_idx in spans:
            cv.hline(x1, x2, y, r_name, r_idx)
    # Tree 1 trunk glimpse
    cv.vline(9, 22, 24, "wood", 3)
    cv.vline(10, 22, 24, "wood", 2)

    # Tree 2 (right-center park canopy: x=17..25, y=15..23)
    t2_rows = {
        15: [(19, 21, "foliage", 6)],
        16: [(18, 21, "foliage", 6), (22, 23, "foliage", 5)],
        17: [(17, 20, "foliage", 6), (21, 23, "foliage", 5), (24, 24, "foliage", 4)],
        18: [(17, 19, "foliage", 6), (20, 22, "foliage", 4), (23, 25, "foliage", 5)],
        19: [(17, 19, "foliage", 5), (20, 23, "foliage", 4), (24, 25, "foliage", 3)],
        20: [(17, 18, "foliage", 4), (19, 21, "foliage", 3), (22, 24, "foliage", 4), (25, 25, "foliage", 2)],
        21: [(18, 23, "foliage", 3), (24, 24, "foliage", 2)],
    }
    for y, spans in t2_rows.items():
        for x1, x2, r_name, r_idx in spans:
            cv.hline(x1, x2, y, r_name, r_idx)
    # Tree 2 trunk glimpse
    cv.vline(20, 22, 24, "wood", 3)
    cv.vline(21, 22, 24, "wood", 2)

    # Crisp diagonal white glass reflections
    for d in range(4):
        cv.p(4 + d, 11 + d, "white", 6)
        cv.p(5 + d, 11 + d, "glass", 6)
    for d in range(3):
        cv.p(10 + d, 12 + d, "white", 6)
        cv.p(18 + d, 11 + d, "white", 6)

    # Clean off-white/birch upper transom (y=9..10) & center vertical mullion (x=15..16)
    cv.hline(2, 29, 9, "white", 6)
    cv.hline(2, 29, 10, "coolwhite", 3)
    cv.vline(15, 5, 25, "white", 6)
    cv.vline(16, 5, 25, "coolwhite", 3)
    # Brushed satin-nickel casement latch at center mullion (y=17..18)
    cv.p(15, 17, "steel", 5)
    cv.p(16, 18, "steel", 3)
    # Clean bottom inner sash seal (y=25)
    cv.hline(3, 14, 25, "coolwhite", 3)
    cv.hline(17, 28, 25, "coolwhite", 3)

    # 3/4 clean off-white/birch sill (x=1..30, y=26..28) + wall contact shadow (y=29)
    cv.hline(1, 30, 26, "white", 6)
    cv.hline(18, 30, 26, "white", 5)
    cv.p(1, 26, "coolwhite", 3)
    cv.p(30, 26, "coolwhite", 2)
    cv.hline(1, 30, 27, "coolwhite", 4)
    cv.hline(18, 30, 27, "coolwhite", 3)
    cv.p(1, 27, "coolwhite", 2)
    cv.p(30, 27, "coolwhite", 1)
    cv.hline(2, 29, 28, "coolwhite", 1)
    cv.hline(4, 27, 29, "concrete", 1)

    return cv.im


def build_window_sakura(pal: PaletteBook) -> Image.Image:
    """4. mci-window-sakura.png (32x32): Spring Cherry-Blossom Avenue Window."""
    cv = Canvas(32, 32, pal)

    # Warm cedar/cream wooden header lintel (x=1..30, y=3..4)
    cv.hline(2, 29, 3, "cedar", 5)
    cv.hline(2, 16, 3, "cedar", 6)
    cv.p(1, 3, "wood", 2)
    cv.p(30, 3, "wood", 1)
    cv.hline(1, 30, 4, "cedar", 3)
    cv.p(1, 4, "wood", 1)
    cv.p(30, 4, "wood", 0)

    # Outer warm cedar/cream wooden verticals (x=1..2 and x=29..30, y=5..25)
    for y in range(5, 26):
        cv.p(1, y, "wood", 2)
        cv.p(2, y, "cream", 5 if y < 18 else 4)
        cv.p(29, y, "cedar", 4)
        cv.p(30, y, "wood", 1)

    # Clear spring sky gradient across glass (x=3..28, y=5..24)
    for y in range(5, 25):
        if y <= 7:
            ramp, idx = "blue", 4
        elif y <= 12:
            ramp, idx = "blue", 5
        elif y <= 16:
            ramp, idx = "glass", 6
        else:
            ramp, idx = "kinari", 5
        cv.hline(3, 28, y, ramp, idx)

    # Soft sunlit spring city rooftops below (y=18..24)
    # Left pane sunlit slate & warm stucco house (x=3..12, y=19..24)
    cv.hline(4, 11, 19, "kawara", 5)
    cv.hline(3, 12, 20, "kawara", 4)
    cv.rect(3, 21, 12, 24, "cream", 6)
    cv.vline(12, 21, 24, "cream", 4)
    cv.p(5, 22, "glass", 4)
    cv.p(8, 22, "glass", 4)
    cv.p(10, 22, "glass", 3)
    # Center-right sunlit terracotta roof & kinari wall (x=17..27, y=18..24)
    cv.hline(18, 25, 18, "rooftile", 5)
    cv.hline(17, 26, 19, "rooftile", 4)
    cv.rect(17, 20, 26, 24, "kinari", 5)
    cv.vline(26, 20, 24, "kinari", 3)
    cv.p(19, 21, "glass", 4)
    cv.p(22, 21, "glass", 4)
    cv.p(24, 21, "glass", 3)
    # Distant green spring hedge line at bottom edge (y=24)
    for gx in (3, 4, 13, 14, 27, 28):
        cv.p(gx, 23, "foliage", 5)
        cv.p(gx, 24, "foliage", 4)

    # Delicate sakura branches reaching from upper-left & upper-right
    # Left bough & twigs
    for bx, by in ((3, 6), (4, 6), (5, 7), (6, 7), (7, 8), (3, 11), (4, 12), (5, 12), (6, 13), (8, 11), (9, 12)):
        cv.p(bx, by, "wood", 2 if bx > 4 else 1)
    # Right bough & arching spring twigs
    for bx, by in ((28, 5), (27, 6), (26, 6), (25, 7), (24, 7), (23, 8), (28, 11), (27, 12), (26, 12), (25, 13), (24, 14), (22, 12)):
        cv.p(bx, by, "wood", 2 if bx < 27 else 1)

    # Clustered pink cherry-blossom clouds framing upper & side glass
    # Left blossom clusters (upper transom + upper-left main pane)
    left_blossoms = [
        # (x, y, ramp, idx)
        (3, 5, "pink", 5), (4, 5, "white", 6), (5, 5, "pink", 5), (6, 5, "pink", 4), (7, 5, "pink", 5),
        (5, 6, "white", 6), (6, 6, "pink", 5), (7, 6, "pink", 4), (8, 6, "pink", 5), (9, 6, "pink", 4),
        (3, 7, "pink", 4), (4, 7, "pink", 5), (8, 7, "white", 6), (9, 7, "pink", 5), (10, 7, "pink", 3),
        (4, 8, "pink", 3), (5, 8, "pink", 4), (6, 8, "pink", 5), (8, 8, "pink", 4), (9, 8, "pink", 3),
        # Lower-left cascading sakura cluster (y=11..16)
        (3, 12, "pink", 5), (4, 11, "white", 6), (5, 11, "pink", 5), (6, 11, "pink", 4), (7, 11, "white", 6),
        (6, 12, "pink", 5), (7, 12, "pink", 4), (8, 12, "pink", 5), (10, 11, "pink", 5), (10, 12, "pink", 4),
        (3, 13, "white", 6), (4, 13, "pink", 5), (5, 13, "pink", 4), (7, 13, "pink", 3), (8, 13, "pink", 4), (9, 13, "pink", 3),
        (3, 14, "pink", 4), (4, 14, "pink", 5), (5, 14, "pink", 3), (6, 14, "pink", 4),
        (3, 15, "pink", 5), (4, 15, "pink", 3), (3, 16, "pink", 4),
    ]
    for bx, by, br, bi in left_blossoms:
        cv.p(bx, by, br, bi)

    # Right blossom clusters (upper transom + upper-right main pane)
    right_blossoms = [
        (21, 5, "pink", 5), (22, 5, "white", 6), (23, 5, "pink", 5), (24, 5, "pink", 4), (26, 5, "pink", 5), (27, 5, "pink", 4),
        (20, 6, "pink", 5), (21, 6, "pink", 4), (22, 6, "pink", 5), (23, 6, "pink", 3), (25, 6, "white", 6), (28, 6, "pink", 4),
        (21, 7, "pink", 4), (22, 7, "pink", 3), (26, 7, "pink", 5), (27, 7, "pink", 4), (28, 7, "pink", 3),
        (24, 8, "pink", 5), (25, 8, "pink", 4), (27, 8, "pink", 4), (28, 8, "pink", 2),
        # Lower-right cascading sakura cluster (y=11..17)
        (21, 11, "white", 6), (22, 11, "pink", 5), (23, 11, "pink", 4), (25, 11, "white", 6), (26, 11, "pink", 5), (27, 11, "pink", 4),
        (20, 12, "pink", 5), (21, 12, "pink", 4), (23, 12, "pink", 5), (24, 12, "pink", 4), (25, 12, "pink", 3), (28, 12, "pink", 4),
        (21, 13, "pink", 3), (23, 13, "white", 6), (24, 13, "pink", 5), (26, 13, "pink", 5), (27, 13, "pink", 4), (28, 13, "pink", 3),
        (23, 14, "pink", 4), (25, 14, "pink", 5), (26, 14, "pink", 3), (27, 14, "pink", 4), (28, 14, "pink", 3),
        (25, 15, "pink", 4), (27, 15, "pink", 5), (28, 15, "pink", 3),
        (27, 16, "pink", 4), (28, 16, "pink", 3),
    ]
    for bx, by, br, bi in right_blossoms:
        cv.p(bx, by, br, bi)

    # Falling sakura petals drifting across clear sky & rooftops
    for px, py, pr, pi in (
        (12, 7, "pink", 5),
        (11, 15, "pink", 5),
        (9, 17, "white", 6),
        (13, 18, "pink", 4),
        (7, 20, "pink", 5),
        (18, 14, "pink", 5),
        (21, 16, "white", 6),
        (19, 19, "pink", 4),
        (23, 22, "pink", 5),
    ):
        cv.p(px, py, pr, pi)

    # Crisp diagonal sunlight glints on glass
    for d in range(3):
        cv.p(11 + d, 11 + d, "white", 6)
        cv.p(17 + d, 11 + d, "white", 6)

    # Warm cream/cedar upper transom (y=9..10) & center vertical mullion (x=15..16)
    cv.hline(2, 29, 9, "cream", 5)
    cv.hline(17, 29, 9, "cedar", 6)
    cv.hline(2, 29, 10, "cedar", 3)
    cv.vline(15, 5, 25, "cream", 5)
    cv.vline(16, 5, 25, "cedar", 3)
    # Brass casement latch at center mullion (y=17..18)
    cv.p(15, 17, "yellow", 4)
    cv.p(16, 18, "yellow", 2)
    # Inner bottom cedar sash bar (y=25)
    cv.hline(3, 14, 25, "cedar", 3)
    cv.hline(17, 28, 25, "cedar", 3)

    # 3/4 warm cedar/cream sill (x=1..30, y=26..28) + fallen petals + wall shadow (y=29)
    cv.hline(1, 30, 26, "cream", 6)
    cv.hline(17, 30, 26, "cedar", 6)
    cv.p(1, 26, "cedar", 4)
    cv.p(30, 26, "cedar", 3)
    # Tiny fallen sakura petals resting on sill
    cv.p(8, 26, "pink", 5)
    cv.p(9, 26, "pink", 4)
    cv.p(22, 26, "pink", 5)

    cv.hline(1, 30, 27, "cedar", 4)
    cv.hline(18, 30, 27, "cedar", 3)
    cv.p(1, 27, "wood", 2)
    cv.p(30, 27, "wood", 1)
    cv.hline(2, 29, 28, "wood", 1)
    cv.hline(4, 27, 29, "concrete", 1)

    return cv.im


def build_window_snow_night(pal: PaletteBook) -> Image.Image:
    """5. mci-window-snow-night.png (32x32): Snowy Winter Night Streetlamp Window."""
    cv = Canvas(32, 32, pal)

    # Deep slate/dark-wood architectural header lintel (x=1..30, y=3..4)
    cv.hline(2, 29, 3, "ibushi", 3)
    cv.hline(2, 15, 3, "ibushi", 4)
    cv.p(1, 3, "kuro", 1)
    cv.p(30, 3, "kuro", 0)
    cv.hline(1, 30, 4, "darkwood", 2)
    cv.p(1, 4, "kuro", 1)
    cv.p(30, 4, "kuro", 0)

    # Outer deep slate/dark-wood verticals (x=1..2 and x=29..30, y=5..25)
    for y in range(5, 26):
        cv.p(1, y, "kuro", 1)
        cv.p(2, y, "darkwood", 3 if y < 18 else 2)
        cv.p(29, y, "ibushi", 2)
        cv.p(30, y, "kuro", 0)

    # Deep winter night sky across glass (x=3..28, y=5..24)
    for y in range(5, 25):
        if y <= 7:
            ramp, idx = "navy", 0
        elif y <= 11:
            ramp, idx = "blue", 0
        elif y <= 15:
            ramp, idx = "tile", 1
        elif y <= 19:
            ramp, idx = "tile", 2
        else:
            ramp, idx = "kawara", 2
        cv.hline(3, 28, y, ramp, idx)

    # Left pane: snow-capped dark rooftops & cozy winter buildings (x=3..14, y=13..24)
    # Rear snow-capped building (x=3..9, y=13..24)
    cv.rect(3, 15, 9, 24, "kuro", 1)
    cv.hline(3, 9, 13, "white", 6)       # fresh snow crest
    cv.hline(3, 9, 14, "coolwhite", 4)   # blue-shaded snow cornice overhang
    cv.p(4, 14, "white", 6)
    cv.p(7, 14, "white", 6)
    # Cozy warm lit apartment windows
    cv.p(5, 17, "yellow", 5)
    cv.p(6, 17, "orange", 4)
    cv.p(5, 20, "orange", 4)
    cv.p(6, 20, "yellow", 4)

    # Closer lower pitched snow roof in left pane (x=8..14, y=17..24)
    cv.rect(8, 19, 14, 24, "navy", 0)
    cv.hline(9, 14, 17, "white", 6)
    cv.hline(8, 14, 18, "coolwhite", 4)
    cv.p(10, 18, "white", 6)
    cv.p(13, 18, "glass", 6)
    cv.p(10, 21, "yellow", 5)
    cv.p(12, 21, "orange", 4)

    # Right pane: snowy winter street below + snow-capped eave + glowing amber streetlamp
    # Far-right dark building with snow-capped roof (x=24..28, y=13..22)
    cv.rect(24, 15, 28, 22, "kuro", 1)
    cv.hline(24, 28, 13, "white", 6)
    cv.hline(24, 28, 14, "coolwhite", 4)
    cv.p(26, 14, "white", 6)
    cv.p(26, 18, "yellow", 4)

    # Snow-blanketed street & sidewalk at bottom of right pane (x=17..28, y=22..24)
    cv.hline(17, 28, 22, "tile", 4)
    cv.hline(17, 28, 23, "coolwhite", 3)
    cv.hline(17, 28, 24, "coolwhite", 4)

    # Glowing warm amber streetlamp halo (center at x=20..21, y=17)
    # Outer warm atmospheric amber-rose winter halo
    for hx, hy in (
        (19, 15), (20, 15), (21, 15), (22, 15),
        (18, 16), (23, 16),
        (18, 17), (23, 17),
        (18, 18), (23, 18),
        (19, 19), (21, 19), (22, 19),
    ):
        cv.p(hx, hy, "rooftile", 4)
    # Mid amber/gold halo ring
    for hx, hy in (
        (20, 16), (22, 16),
        (19, 17), (22, 17),
        (19, 18), (21, 18), (22, 18),
    ):
        cv.p(hx, hy, "orange", 4)
    # Inner bright golden glow & lantern glass core
    cv.p(21, 16, "kuro", 1)              # wrought-iron lantern cap
    cv.p(20, 17, "orange", 5)
    cv.p(21, 17, "white", 6)             # incandescent core
    cv.p(21, 18, "yellow", 5)
    # Wrought-iron gooseneck & lamp post (x=20, y=18..24)
    cv.vline(20, 18, 24, "kuro", 0)
    cv.p(20, 19, "darkwood", 3)          # warm rim-light on iron post
    cv.p(20, 21, "darkwood", 3)
    # Warm golden pool of streetlamp light on the snowy street below (y=22..24)
    cv.hline(19, 22, 22, "orange", 4)
    cv.hline(18, 23, 23, "orange", 5)
    cv.p(21, 23, "yellow", 5)
    cv.hline(19, 23, 24, "yellow", 5)
    cv.p(20, 24, "kuro", 1)              # lamp base shadow on snow

    # Crisp white snowflakes falling across the night sky
    snowflakes = [
        # Upper transom panes (y=5..8)
        (5, 6, "white", 6), (9, 7, "coolwhite", 5), (13, 6, "white", 6),
        (18, 6, "white", 6), (22, 7, "coolwhite", 5), (26, 6, "white", 6),
        # Main left pane
        (4, 11, "white", 6), (8, 12, "coolwhite", 5), (12, 11, "white", 6),
        (11, 14, "white", 6), (13, 15, "glass", 6), (4, 18, "white", 6), (8, 22, "coolwhite", 5),
        # Main right pane (snowflakes near streetlamp catch golden light!)
        (18, 12, "white", 6), (22, 11, "coolwhite", 5), (26, 11, "white", 6),
        (17, 15, "yellow", 5), (24, 17, "yellow", 5), (17, 20, "white", 6), (25, 20, "coolwhite", 5),
    ]
    for sx, sy, sr, si in snowflakes:
        cv.p(sx, sy, sr, si)

    # Frosted crystalline corners on inside edges of the window panes
    frost_pixels = [
        # Upper-left & upper-right transom corners
        (3, 5, "coolwhite", 5), (4, 5, "glass", 6), (3, 6, "glass", 6),
        (28, 5, "coolwhite", 5), (27, 5, "glass", 6), (28, 6, "glass", 6),
        (3, 8, "glass", 6), (28, 8, "glass", 6),
        # Lower panes upper & bottom frosted corners
        (3, 11, "coolwhite", 5), (4, 11, "glass", 6), (14, 11, "glass", 6),
        (17, 11, "glass", 6), (27, 11, "glass", 6), (28, 11, "coolwhite", 5),
        (3, 23, "glass", 6), (3, 24, "coolwhite", 5), (4, 24, "coolwhite", 4), (5, 24, "glass", 6),
        (13, 24, "glass", 6), (14, 24, "coolwhite", 5), (14, 23, "glass", 6),
        (17, 23, "glass", 6), (17, 24, "coolwhite", 5), (18, 24, "glass", 6),
        (26, 24, "glass", 6), (27, 24, "coolwhite", 4), (28, 24, "coolwhite", 5), (28, 23, "glass", 6),
    ]
    for fx, fy, fr, fi in frost_pixels:
        cv.p(fx, fy, fr, fi)

    # Deep slate/dark-wood upper transom (y=9..10) & center vertical mullion (x=15..16)
    cv.hline(2, 29, 9, "ibushi", 3)
    cv.hline(4, 9, 9, "coolwhite", 4)    # light rime frost along outer transom ledge
    cv.hline(21, 26, 9, "coolwhite", 3)
    cv.hline(2, 29, 10, "kuro", 1)
    cv.vline(15, 5, 25, "ibushi", 3)
    cv.vline(16, 5, 25, "kuro", 1)
    # Brushed pewter casement latch at center mullion (y=17..18)
    cv.p(15, 17, "coolwhite", 4)
    cv.p(16, 18, "ibushi", 2)
    # Inner bottom window gasket with light frost edge (y=25)
    cv.hline(3, 14, 25, "kuro", 2)
    cv.hline(17, 28, 25, "kuro", 2)

    # 3/4 deep slate/dark-wood sill with frosted accents (x=1..30, y=26..28) + wall shadow (y=29)
    cv.hline(1, 30, 26, "ibushi", 5)
    cv.hline(18, 30, 26, "ibushi", 4)
    cv.p(1, 26, "ibushi", 3)
    cv.p(30, 26, "ibushi", 2)
    # Frost glints on sill corners
    cv.p(3, 26, "coolwhite", 5)
    cv.p(4, 26, "coolwhite", 4)
    cv.p(27, 26, "coolwhite", 4)

    cv.hline(1, 30, 27, "ibushi", 3)
    cv.hline(18, 30, 27, "ibushi", 2)
    cv.p(1, 27, "kuro", 2)
    cv.p(30, 27, "kuro", 1)
    cv.hline(2, 29, 28, "kuro", 1)
    cv.hline(4, 27, 29, "concrete", 1)

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = PaletteBook(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mci-window-rain-night.png", (32, 32), build_window_rain_night),
        ("mci-window-sunset.png", (32, 32), build_window_sunset),
        ("mci-window-day-park.png", (32, 32), build_window_day_park),
        ("mci-window-sakura.png", (32, 32), build_window_sakura),
        ("mci-window-snow-night.png", (32, 32), build_window_snow_night),
    ]

    print(
        f"{'Sprite':<28} {'Size':<8} {'Opaque':<8} {'Colors':<8} "
        f"{'PV':<4} {'AV':<4} {'PB':<4} {'dL':<7} {'adj_dL':<7} {'SHA256[:12]':<14} {'Status'}"
    )
    print("-" * 108)
    failed = False
    for filename, expected_size, builder in specs:
        im = builder(pal)
        assert im.size == expected_size, f"{filename}: got {im.size}, expected {expected_size}"
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<28} {f'{rep.width}x{rep.height}':<8} {rep.opaque_pixels:<8} "
            f"{rep.unique_colors:<8} {rep.palette_violations:<4} {rep.alpha_violations:<4} "
            f"{rep.pure_black_pixels:<4} {rep.oklab_dl_span:<7.2f} {rep.adj_oklab_dl:<7.2f} "
            f"{rep.pixel_sha256[:12]:<14} {status}"
        )
        if not rep.ok or (rep.width, rep.height) != expected_size:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
