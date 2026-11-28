#!/usr/bin/env python3
"""OGv2 Phase-3 P3-09: Outdoor Korean Campus Festival (대동제), Graduation Photo Zone & Quad Student Life Props (Pure 1-Pass).

Generates 6 1x pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-ogv2-fest-tent-booth.png         (48x48, 3x3) - University Festival Mongolian Canopy Tent Booth (축제)
  2. mc-ogv2-fest-snack-cart.png         (48x32, 3x2) - Campus Festival Street-Food & Cotton-Candy Stall
  3. mc-ogv2-grad-photo-wall.png         (48x48, 3x3) - Graduation Ceremony Photo-Zone Backdrop & Balloon Arch (졸업축하)
  4. mc-ogv2-welcome-arch-banner.png     (64x48, 4x3) - Campus Walkway Welcome Truss Arch (환영, x=16..47 y=32..47 alpha=0)
  5. mc-ogv2-amphitheater-step-bench.png (48x32, 3x2) - Outdoor Amphitheater 2-Tier Granite & Cedar Terrace
  6. mc-ogv2-campus-mobility-dock.png    (48x32, 3x2) - Campus Solar Shared-Bike & E-Kickboard Docking Station
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-campus" / "ogv2-phase3-campus" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        if steps == 0:
            self.dot(x0, y0, col)
            return
        for i in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * i / steps))
            y = int(round(y0 + (y1 - y0) * i / steps))
            self.dot(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.dot(x, y, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
        hi: tuple[int, int, int, int] | None = None,
    ) -> None:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.dot(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    col = hi if (hi is not None and dy == 0) else fg
                    self.dot(x0 + dx, y0 + dy, col)


# Hangul pixel glyphs (zero English characters anywhere)
GLYPH_FEST_CHUK = [
    "..###..",
    ".#####.",
    ".#...#.",
    "#######",
    "...#...",
    ".#####.",
    ".....#.",
]

GLYPH_FEST_JE = [
    "####.#.#",
    ".##..#.#",
    ".##..#.#",
    "#..#.###",
    "#..#.#.#",
    "#..#.#.#",
    ".....#.#",
]

GLYPH_GRAD_JOL = [
    "#####",
    ".#.#.",
    "..#..",
    "#####",
    ".....",
    "#####",
    "....#",
    "#####",
    "#....",
    "#####",
]

GLYPH_GRAD_EOP = [
    ".##..#",
    "#..#.#",
    "#..###",
    ".##..#",
    ".....#",
    ".#...#",
    ".#####",
    ".#...#",
    ".#####",
    "......",
]

GLYPH_GRAD_CHUK = [
    "..#..",
    "#####",
    ".#.#.",
    ".....",
    "#####",
    "..#..",
    ".....",
    "#####",
    "....#",
    "....#",
]

GLYPH_GRAD_HA = [
    "......",
    ".#..#.",
    "###.#.",
    "....#.",
    "###.#.",
    "#.#.##",
    "###.#.",
    "....#.",
    "....#.",
    "......",
]

GLYPH_ARCH_HWAN = [
    "..#...#..",
    "#####.#..",
    ".###..#..",
    "#...#.###",
    ".###..#..",
    "..#...#..",
    "#######..",
    ".#.......",
    ".#.......",
    ".#######.",
]

GLYPH_ARCH_YEONG = [
    ".##....#.",
    "#..#.###.",
    "#..#...#.",
    "#..#.###.",
    ".##....#.",
    ".......#.",
    "..#####..",
    ".#.....#.",
    ".#.....#.",
    "..#####..",
]


def draw_pennant(cv: Canvas, cx: int, y_top: int, base: str) -> None:
    """Draw a festive 3x3 triangular bunting flag."""
    cv.hline(cx - 1, cx + 1, y_top, c(base, 4))
    cv.dot(cx - 1, y_top, c(base, 5))
    cv.hline(cx - 1, cx, y_top + 1, c(base, 4))
    cv.dot(cx + 1, y_top + 1, c(base, 3))
    cv.dot(cx, y_top + 2, c(base, 2))


def draw_balloon(cv: Canvas, cx: int, cy: int, rx: float, ry: float, kind: str) -> None:
    """Draw a shaded round graduation balloon with crisp contour and specular dot."""
    if kind == "gold":
        rim, sh, mid, brt, spec = (
            c("yellow", 1),
            c("yellow", 3),
            c("yellow", 4),
            c("yellow", 5),
            c("cream", 6),
        )
    elif kind == "white":
        rim, sh, mid, brt, spec = (
            c("coolwhite", 1),
            c("coolwhite", 3),
            c("coolwhite", 5),
            c("white", 6),
            c("white", 6),
        )
    elif kind == "sky":
        rim, sh, mid, brt, spec = (
            c("glass", 2),
            c("glass", 4),
            c("glass", 5),
            c("glass", 6),
            c("white", 6),
        )
    else:  # royal blue accent
        rim, sh, mid, brt, spec = (
            c("navy", 1),
            c("blue", 2),
            c("blue", 3),
            c("blue", 4),
            c("blue", 5),
        )

    cv.ellipse_fill(cx, cy, rx + 0.7, ry + 0.7, rim)
    cv.ellipse_fill(cx, cy, rx, ry, sh)
    cv.ellipse_fill(cx - 0.4, cy - 0.4, max(0.8, rx - 0.5), max(0.8, ry - 0.5), mid)
    cv.ellipse_fill(cx - 0.7, cy - 0.7, max(0.6, rx - 1.1), max(0.6, ry - 1.1), brt)
    cv.dot(int(round(cx - rx * 0.35)), int(round(cy - ry * 0.35)), spec)


# ==============================================================================
# 1. mc-ogv2-fest-tent-booth.png (48x48, 3x3 tiles)
#    University Festival Mongolian Canopy Tent Booth (대학 축제 몽골텐트 동아리 부스)
# ==============================================================================
def gen_fest_tent_booth() -> Canvas:
    cv = Canvas(48, 48)

    # --- 1) Ground Contact Shadow & Booth Floor Zone (y=36..46) ---
    cv.hline(3, 44, 46, c("pavement", 0))
    cv.hline(4, 43, 45, c("kuro", 0))
    cv.rect(5, 37, 42, 44, c("pavement", 1))
    cv.rect(6, 36, 41, 38, c("pavement", 0))

    # --- 2) Under-Canopy Shade, Rear Curtain Pinboard & Steel Frame (y=23..37) ---
    # Deep interior canopy soffit & steel crossbar truss
    cv.rect(5, 23, 42, 28, c("kuro", 1))
    cv.hline(6, 41, 25, c("steel", 3))
    cv.hline(6, 41, 26, c("kuro", 2))

    # Rear half-curtain & club poster board (x=8..39, y=26..36)
    cv.box(8, 26, 39, 36, c("coolwhite", 1), c("coolwhite", 3))
    cv.hline(9, 38, 27, c("coolwhite", 2))
    # Club cork/foam board with colorful mini posters (icons/bars only, zero English)
    cv.box(13, 27, 34, 34, c("wood", 2), c("cedar", 4))
    # 3 colorful club posters pinned inside
    cv.rect(15, 28, 19, 33, c("cream", 6))
    cv.hline(16, 18, 29, c("red", 4))
    cv.rect(16, 31, 18, 32, c("blue", 4))

    cv.rect(21, 28, 26, 33, c("yellow", 5))
    cv.hline(22, 25, 29, c("navy", 2))
    cv.rect(22, 31, 25, 32, c("orange", 4))

    cv.rect(28, 28, 32, 33, c("white", 6))
    cv.hline(29, 31, 29, c("teal", 4))
    cv.rect(29, 31, 31, 32, c("pink", 4))

    # Rear galvanized tent legs & sandbags (x=6..7, x=40..41, y=24..37)
    for lx in (6, 40):
        cv.vline(lx, 24, 36, c("steel", 4))
        cv.vline(lx + 1, 24, 36, c("steel", 2))
        cv.rect(lx - 1, 35, lx + 2, 37, c("stone", 3))
        cv.hline(lx - 1, lx + 2, 35, c("stone", 5))

    # --- 3) Booth Side Props: Goods Parcel Box + Cooler (Left) & Stacked Chairs (Right) ---
    # Left: red/white beverage icebox cooler + kraft goods carton (x=5..11, y=34..43)
    cv.box(5, 37, 10, 43, c("red", 1), c("red", 3))
    cv.hline(5, 10, 37, c("white", 6))
    cv.hline(5, 10, 38, c("coolwhite", 4))
    cv.dot(7, 40, c("white", 5))
    # Kraft box behind cooler
    cv.box(7, 33, 12, 37, c("wood", 2), c("cedar", 5))
    cv.hline(8, 11, 34, c("cedar", 6))

    # Right: 3 Stacked Blue Campus Plastic Chairs (x=36..42, y=31..43)
    # Chair legs (4 splayed legs)
    cv.vline(36, 38, 42, c("steel", 3))
    cv.vline(38, 39, 43, c("steel", 4))
    cv.vline(40, 39, 43, c("kuro", 2))
    cv.vline(42, 38, 42, c("kuro", 1))
    # 3 stacked curved backrests & seats (stepped 2px vertically)
    for stack_i, sy in enumerate((35, 33, 31)):
        shade = 3 if stack_i == 0 else (4 if stack_i == 1 else 5)
        cv.box(36, sy, 42, sy + 4, c("blue", 1), c("blue", shade))
        cv.hline(37, 41, sy + 1, c("blue", min(5, shade + 1)))
        cv.hline(38, 40, sy + 2, c("navy", 1))  # backrest vent slot
    # Seat apron of top chair
    cv.rect(36, 36, 41, 38, c("blue", 4))
    cv.hline(36, 41, 36, c("blue", 5))

    # --- 4) Foreground Folding Table in Royal-Blue Tablecloth (x=10..35, y=32..45) ---
    # 3/4 Tabletop (x=11..34, y=32..36)
    cv.rect(11, 32, 34, 36, c("blue", 4))
    cv.hline(11, 34, 32, c("blue", 5))
    cv.vline(11, 32, 36, c("blue", 5))
    cv.vline(34, 32, 36, c("blue", 2))
    cv.hline(10, 35, 36, c("blue", 5))  # crisp front table lip

    # Draped Pleated Blue Tablecloth Front Skirt (x=10..35, y=37..44)
    cv.box(10, 37, 35, 44, c("navy", 0), c("blue", 2))
    for x in range(11, 35):
        col = c("blue", 3) if x % 4 in (0, 1) else (c("blue", 2) if x % 4 == 2 else c("navy", 2))
        cv.vline(x, 37, 43, col)
    # Gold decorative festival trim & emblem medallion on front cloth
    cv.hline(11, 34, 38, c("yellow", 4))
    cv.box(20, 39, 25, 43, c("yellow", 4), c("navy", 1))
    cv.rect(22, 40, 23, 42, c("yellow", 5))

    # Flyers, Club Goods, Cash/Raffle Box & Mini Sign on Tabletop (y=30..35)
    # Left stack of white & pink club flyers
    cv.rect(12, 33, 16, 35, c("white", 6))
    cv.hline(12, 16, 35, c("coolwhite", 3))
    cv.rect(14, 32, 18, 34, c("pink", 5))
    cv.dot(15, 33, c("red", 4))
    # Center wooden raffle/donation box
    cv.box(20, 30, 25, 35, c("wood", 1), c("cedar", 5))
    cv.hline(21, 24, 31, c("cedar", 6))
    cv.hline(22, 23, 31, c("kuro", 1))  # coin/ticket slot
    # Right goods badges, yellow pamphlets & mini easel card
    cv.rect(27, 33, 30, 35, c("yellow", 5))
    cv.dot(28, 34, c("teal", 4))
    cv.dot(29, 34, c("orange", 4))
    cv.box(31, 30, 34, 34, c("navy", 1), c("white", 6))
    cv.hline(32, 33, 31, c("red", 4))
    cv.hline(32, 33, 32, c("blue", 3))

    # --- 5) Front Galvanized Steel Legs & Sandbag Weights (x=3..4, x=43..44, y=23..45) ---
    # Left front pole + sandbag
    cv.vline(3, 23, 44, c("steel", 5))
    cv.vline(4, 23, 44, c("steel", 3))
    cv.vline(5, 24, 43, c("kuro", 1))
    cv.box(2, 41, 6, 45, c("kuro", 0), c("stone", 4))
    cv.hline(3, 5, 42, c("stone", 5))
    cv.hline(3, 5, 43, c("orange", 3))  # tie strap

    # Right front pole + sandbag
    cv.vline(42, 24, 43, c("kuro", 1))
    cv.vline(43, 23, 44, c("steel", 4))
    cv.vline(44, 23, 44, c("steel", 2))
    cv.box(41, 41, 45, 45, c("kuro", 0), c("stone", 3))
    cv.hline(42, 44, 42, c("stone", 4))
    cv.hline(42, 44, 43, c("orange", 3))

    # --- 6) Iconic White Peaked Mongolian Canopy Roof (몽골텐트 뾰족 지붕, x=2..45, y=1..24) ---
    # Peaked apex finial at (x=23..24, y=1..4) and concave/sweeping 3/4 pyramidal slopes
    # Rear eaves at y=12 (x=6..41), Front eaves at y=17 (x=2..45)
    for y in range(3, 18):
        t = (y - 3) / 14.0  # 0.0 at peak -> 1.0 at front eave y=17
        # Slightly concave Mongolian tent profile (t^0.82 flares gracefully near eaves)
        flare = math.pow(t, 0.85)
        half_front = 1.0 + flare * 20.5  # reaches ~21.5 -> x=2..45 at y=17
        x_l = int(round(23.5 - half_front))
        x_r = int(round(23.5 + half_front))

        # Diagonal hip ridge seams from apex (23.5, 3) to front corners (3, 17) and (44, 17)
        ridge_l = 23.5 - t * 19.5
        ridge_r = 23.5 + t * 19.5

        for x in range(x_l, x_r + 1):
            if x == x_l or x == x_r:
                col = c("coolwhite", 0)
            elif abs(x - ridge_l) < 0.7:
                col = c("coolwhite", 2)
            elif abs(x - ridge_r) < 0.7:
                col = c("coolwhite", 1)
            elif x < ridge_l:
                # Far-left side slope (bright sunlit PVC)
                col = c("white", 6) if y < 13 else c("white", 5)
            elif x > ridge_r:
                # Far-right side slope (cool shaded PVC)
                col = c("coolwhite", 3) if y < 12 else c("coolwhite", 2)
            else:
                # Broad 3/4 front triangular roof facet
                if x < 21:
                    col = c("white", 6) if y < 14 else c("white", 5)
                elif x <= 26:
                    col = c("white", 5) if y < 15 else c("white", 4)
                else:
                    col = c("coolwhite", 4) if y < 13 else c("coolwhite", 3)
            cv.dot(x, y, col)

    # Pointed steel & PVC Mongolian spire cap at top (x=22..25, y=1..4)
    cv.vline(23, 1, 3, c("steel", 6))
    cv.vline(24, 1, 3, c("steel", 3))
    cv.dot(23, 0, c("kuro", 1))
    cv.dot(24, 0, c("kuro", 1))
    cv.hline(22, 25, 3, c("coolwhite", 1))
    cv.hline(22, 25, 4, c("white", 6))

    # Crisp White Front Valance Skirt (x=2..45, y=17..23)
    cv.hline(2, 45, 17, c("coolwhite", 1))  # eave seam
    for y in range(18, 23):
        for x in range(2, 46):
            if x in (2, 45):
                col = c("coolwhite", 0)
            elif x < 24:
                col = c("white", 6) if y <= 20 else c("white", 5)
            else:
                col = c("coolwhite", 4) if y <= 20 else c("coolwhite", 3)
            cv.dot(x, y, col)
    # Scalloped/hemmed bottom edge of white valance
    for x in range(2, 46):
        cv.dot(x, 23, c("coolwhite", 0) if x % 3 == 0 else c("coolwhite", 1))

    # --- 7) Colorful Pennant Bunting & Hangul '축제' Valance Banner ---
    # Festive bunting garlands flanking the central banner along the valance
    bunting_left = [(4, 19, "red"), (7, 20, "yellow"), (10, 20, "teal")]
    bunting_right = [(37, 20, "pink"), (40, 20, "orange"), (43, 19, "blue")]
    cv.line(3, 18, 12, 20, c("kuro", 2))
    cv.line(35, 20, 44, 18, c("kuro", 2))
    for bx, by, bcol in bunting_left + bunting_right:
        draw_pennant(cv, bx, by, bcol)

    # Central Royal-Blue & Gold Hangul '축제' Banner (x=13..34, y=16..24)
    cv.box(13, 16, 34, 24, c("navy", 0), c("navy", 2))
    cv.hline(14, 33, 16, c("yellow", 4))
    cv.hline(14, 33, 24, c("yellow", 4))
    cv.vline(13, 17, 23, c("yellow", 3))
    cv.vline(34, 17, 23, c("yellow", 3))
    # Hangul '축' (x=15..21, y=17..23) + '제' (x=24..31, y=17..23)
    cv.bitmap(15, 17, GLYPH_FEST_CHUK, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))
    cv.bitmap(24, 17, GLYPH_FEST_JE, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))

    return cv


# ==============================================================================
# 2. mc-ogv2-fest-snack-cart.png (48x32, 3x2 tiles)
#    Campus Festival Street-Food & Cotton-Candy Stall (대학 축제 먹거리 부스 매대)
# ==============================================================================
def gen_fest_snack_cart() -> Canvas:
    cv = Canvas(48, 32)

    # --- 1) Ground Contact Shadow (y=29..30) ---
    cv.hline(4, 46, 30, c("pavement", 0))
    cv.hline(5, 37, 29, c("kuro", 0))
    cv.hline(39, 45, 29, c("kuro", 0))

    # --- 2) Parasol Center Mast Behind Counter (x=16..17, y=11..17) ---
    cv.vline(16, 11, 17, c("steel", 5))
    cv.vline(17, 11, 17, c("kuro", 2))

    # --- 3) Striped Yellow-and-Coral Market Parasol Canopy (x=2..31, y=1..12) ---
    # 3/4 oval parasol dome centered around (16.5, 8) with radial alternating stripes
    for y in range(2, 11):
        t = (y - 2) / 8.0
        half_w = 3.5 + math.pow(t, 0.62) * 11.2  # flares smoothly from apex to x=2..31
        xl = int(round(16.5 - half_w))
        xr = int(round(16.5 + half_w))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 2:
                col = c("brick", 1)
            else:
                # Radial wedge index (-3..+3) from apex (16.5, 1.5)
                ang = math.atan2(y - 1.2, (x - 16.5) * 0.72)
                sector = int(math.floor(ang / 0.42))
                is_yellow = (sector % 2 == 0)
                if is_yellow:
                    col = c("yellow", 5) if (x < 18 and y < 8) else (c("yellow", 4) if x < 24 else c("yellow", 3))
                else:
                    col = c("red", 5) if (x < 16 and y < 7) else (c("red", 4) if x < 23 else c("red", 3))
            cv.dot(x, y, col)

    # Wooden parasol top finial (x=16..17, y=0..2)
    cv.vline(16, 0, 1, c("cedar", 6))
    cv.vline(17, 0, 1, c("wood", 3))

    # Scalloped yellow & coral front valance along y=10..12 (x=2..31)
    for x in range(2, 32):
        wedge = ((x - 2) // 4) % 2
        if wedge == 0:
            c_top, c_bot, c_rim = c("yellow", 5), c("yellow", 4), c("orange", 2)
        else:
            c_top, c_bot, c_rim = c("red", 5), c("red", 4), c("red", 1)
        cv.dot(x, 10, c_top if x < 22 else c_bot)
        cv.dot(x, 11, c_bot)
        if (x - 2) % 4 in (1, 2):
            cv.dot(x, 12, c_rim)
        else:
            cv.dot(x, 11, c_rim)

    # --- 4) Food Cart Body & Stainless 3/4 Countertop (x=4..37, y=16..29) ---
    # Push-handle on far left (x=2..4, y=18..21)
    cv.hline(2, 4, 18, c("steel", 5))
    cv.vline(2, 18, 20, c("steel", 4))
    cv.hline(2, 4, 20, c("kuro", 2))

    # 3/4 Stainless Steel Counter Deck (x=4..37, y=16..20)
    cv.box(4, 16, 37, 20, c("steel", 2), c("steel", 5))
    cv.hline(5, 25, 16, c("steel", 6))
    cv.hline(5, 22, 17, c("white", 6))
    cv.hline(4, 37, 20, c("steel", 3))

    # Warm Cedar-Slatted Cart Front with Festive Apron Sign (x=5..36, y=21..28)
    cv.box(5, 21, 36, 28, c("wood", 0), c("cedar", 4))
    for x in range(6, 36):
        if x % 3 == 0:
            cv.vline(x, 21, 27, c("wood", 2))
        elif x < 20:
            cv.vline(x, 21, 27, c("cedar", 5))
    # Coral & cream decorative front menu banner (iconography only, zero English)
    cv.box(13, 22, 28, 26, c("red", 2), c("cream", 6))
    cv.hline(14, 27, 23, c("red", 4))
    # Cute mini skewer + cotton-candy icons on front banner
    cv.hline(16, 19, 25, c("orange", 4))
    cv.dot(20, 25, c("wood", 3))
    cv.rect(23, 24, 25, 25, c("pink", 4))
    cv.dot(24, 23, c("pink", 5))

    # Spoked Cart Wheels (x=8..12 & x=29..33, y=25..30)
    for wx in (8, 29):
        cv.ellipse_fill(wx + 2, 27.5, 2.4, 2.4, c("kuro", 0))
        cv.ellipse_fill(wx + 2, 27.5, 1.4, 1.4, c("kuro", 2))
        cv.dot(wx + 2, 27, c("steel", 5))
        cv.dot(wx + 2, 28, c("steel", 4))

    # --- 5) Station A (Left/Center): Sizzling Griddle, Skewers & Tornado Potatoes ---
    # Ketchup & Mustard squeeze bottles at left (x=5..8, y=13..17)
    cv.rect(5, 14, 6, 17, c("red", 4))
    cv.dot(5, 13, c("white", 6))
    cv.rect(7, 14, 8, 17, c("yellow", 4))
    cv.dot(7, 13, c("yellow", 5))

    # Cast-iron teppan griddle (x=9..19, y=16..19) with sizzling skewers (닭꼬치)
    cv.box(9, 16, 19, 19, c("kuro", 0), c("kuro", 2))
    for sx in (11, 13, 15, 17):
        cv.dot(sx, 17, c("orange", 4))
        cv.dot(sx, 18, c("red", 4))
        cv.dot(sx, 19, c("cream", 5))  # bamboo skewer handle sticking out front

    # Upright Tornado Potato Display Stand (회오리감자, x=20..25, y=11..18)
    cv.rect(20, 16, 25, 18, c("steel", 4))
    for tx, ty_top in ((21, 12), (23, 11), (25, 12)):
        cv.vline(tx, ty_top, 16, c("cream", 5))
        for sy in range(ty_top, 16):
            col = c("yellow", 5) if sy % 2 == 0 else c("orange", 4)
            cv.dot(tx, sy, col)
            if sy % 2 == 0:
                cv.dot(tx - 1, sy, c("yellow", 4))

    # --- 6) Station B (Right): Pastel Pink Cotton-Candy Bowl, Sky Glass Dome & Fluffy Clouds ---
    # Round pink-enamel spinning basin (x=27..36, y=15..19)
    cv.ellipse_fill(31.5, 17.0, 4.6, 2.2, c("pink", 1))
    cv.ellipse_fill(31.5, 16.8, 4.0, 1.7, c("pink", 4))
    cv.hline(29, 33, 16, c("pink", 5))
    cv.hline(30, 33, 15, c("white", 6))  # spun sugar ring inside bowl

    # Translucent sky-blue protective bubble dome (x=28..35, y=10..15)
    cv.ellipse_fill(31.5, 13.0, 3.6, 2.8, c("glass", 4))
    cv.ellipse_fill(31.3, 12.8, 2.8, 2.1, c("glass", 5))
    cv.hline(30, 32, 11, c("glass", 6))
    cv.dot(29, 12, c("white", 6))

    # 3 Fluffy Pastel Cotton-Candy Clouds on Sticks (솜사탕, x=35..39, y=8..16)
    sticks = [
        (36, 9, "pink"),     # pastel strawberry pink
        (38, 10, "sky"),     # pastel sky blue
        (34, 8, "gold"),     # pastel lemon yellow
    ]
    for cx, cy, kind in sticks:
        cv.vline(cx, cy + 2, 16, c("white", 5))
        draw_balloon(cv, cx, cy, 1.9, 1.8, kind)

    # --- 7) Wooden A-Frame Menu Board on Right (메뉴 입간판, x=39..46, y=17..29) ---
    # Rear easel leg
    cv.line(44, 18, 46, 28, c("wood", 2))
    # Front warm cedar frame & dark chalkboard
    cv.box(39, 17, 45, 28, c("wood", 1), c("cedar", 5))
    cv.box(40, 18, 44, 26, c("cedar", 3), c("kuro", 1))
    cv.vline(39, 27, 29, c("cedar", 4))
    cv.vline(45, 27, 29, c("cedar", 3))
    # Colorful chalk menu icons/lines (zero English)
    cv.hline(41, 43, 19, c("yellow", 5))
    cv.dot(41, 21, c("orange", 4))
    cv.hline(42, 43, 21, c("white", 6))
    cv.dot(41, 23, c("pink", 5))
    cv.hline(42, 43, 23, c("white", 6))
    cv.dot(41, 25, c("glass", 6))
    cv.hline(42, 43, 25, c("yellow", 4))

    return cv


# ==============================================================================
# 3. mc-ogv2-grad-photo-wall.png (48x48, 3x3 tiles)
#    Korean Graduation Ceremony Photo-Zone Backdrop & Balloon Arch (졸업식 야외 포토존 단상)
# ==============================================================================
def gen_grad_photo_wall() -> Canvas:
    cv = Canvas(48, 48)

    # --- 1) Ground Contact Shadow & 2-Step Red-Carpeted Platform (단상, x=3..44, y=32..46) ---
    cv.hline(3, 45, 46, c("pavement", 0))
    cv.hline(4, 44, 45, c("kuro", 0))

    # Lower broad carpeted step (x=4..43, y=38..44)
    cv.box(4, 38, 43, 44, c("red", 0), c("red", 3))
    cv.rect(5, 38, 42, 40, c("red", 4))  # 3/4 top carpet tread
    cv.hline(5, 24, 38, c("red", 5))
    cv.hline(4, 43, 41, c("yellow", 5))  # gleaming brass stair nosing
    cv.hline(5, 42, 42, c("red", 2))      # front carpet riser
    cv.hline(5, 42, 43, c("maple", 2))
    # White side trim along platform flanks
    cv.vline(4, 38, 44, c("coolwhite", 4))
    cv.vline(43, 38, 44, c("coolwhite", 2))

    # Upper stage platform (x=7..40, y=32..38)
    cv.box(7, 32, 40, 38, c("red", 0), c("red", 3))
    cv.rect(8, 32, 39, 35, c("red", 4))
    cv.hline(8, 25, 33, c("red", 5))
    cv.hline(7, 40, 36, c("yellow", 4))  # upper brass stair nosing
    cv.hline(8, 39, 37, c("maple", 2))
    cv.vline(7, 32, 38, c("coolwhite", 4))
    cv.vline(40, 32, 38, c("coolwhite", 2))

    # --- 2) Navy & Gold Graduation Backdrop Wall (포토월, x=8..40, y=8..33) ---
    # 3/4 right-side aluminum support truss thickness (x=39..40, y=9..33)
    cv.vline(39, 9, 33, c("steel", 4))
    cv.vline(40, 10, 33, c("kuro", 1))
    for ty in range(11, 32, 4):
        cv.dot(39, ty, c("kuro", 2))

    # Main prestigious royal-navy backdrop face (x=8..38, y=8..33)
    cv.box(8, 8, 38, 33, c("navy", 0), c("navy", 1))
    # Subtle diagonal silk-sheen gradient on navy panel
    for y in range(10, 32):
        for x in range(10, 37):
            if 18 <= (x + y) <= 34:
                cv.dot(x, y, c("navy", 2))

    # Gold crown moulding & inner ceremonial border (x=9..37, y=9..31)
    cv.hline(8, 38, 8, c("yellow", 5))
    cv.hline(8, 38, 9, c("yellow", 3))
    cv.box(10, 10, 37, 31, c("yellow", 4))
    cv.hline(11, 36, 10, c("yellow", 5))

    # Gold Mortarboard Cap (학사모) & Laurel Crest at Top Center (x=19..28, y=11..16)
    # Diamond mortarboard top
    cv.hline(22, 25, 11, c("yellow", 5))
    cv.hline(20, 27, 12, c("yellow", 4))
    cv.hline(21, 26, 13, c("kuro", 2))
    cv.hline(22, 25, 14, c("navy", 3))
    # Hanging gold tassel on right + laurel leaves flanking
    cv.vline(27, 12, 15, c("yellow", 5))
    cv.dot(18, 14, c("yellow", 4))
    cv.dot(19, 15, c("yellow", 5))
    cv.dot(29, 14, c("yellow", 4))
    cv.dot(28, 15, c("yellow", 5))

    # Crisp Hangul '졸업축하' across center of backdrop (x=11..35, y=17..26)
    cv.bitmap(11, 17, GLYPH_GRAD_JOL, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))
    cv.bitmap(17, 17, GLYPH_GRAD_EOP, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))
    cv.bitmap(24, 17, GLYPH_GRAD_CHUK, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))
    cv.bitmap(30, 17, GLYPH_GRAD_HA, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))

    # Gold ribbon scroll & rosette flourish below text (y=28..29)
    cv.hline(16, 31, 29, c("yellow", 4))
    cv.rect(23, 28, 24, 29, c("red", 4))
    cv.dot(15, 28, c("yellow", 5))
    cv.dot(32, 28, c("yellow", 5))

    # --- 3) Pastel Gold / White / Sky-Blue Balloon Arch (풍선 아치, x=3..44, y=2..36) ---
    arch_balloons = [
        # Left column ascending
        (6, 33, 2.5, 2.4, "royal"),
        (8, 30, 2.3, 2.3, "gold"),
        (5, 27, 2.5, 2.4, "white"),
        (8, 24, 2.3, 2.3, "sky"),
        (5, 20, 2.5, 2.4, "gold"),
        (8, 17, 2.2, 2.2, "white"),
        (5, 13, 2.5, 2.4, "sky"),
        (7, 9, 2.5, 2.4, "royal"),
        # Top arch crest
        (10, 6, 2.6, 2.4, "gold"),
        (14, 5, 2.5, 2.3, "white"),
        (18, 4, 2.6, 2.4, "sky"),
        (23, 4, 2.8, 2.5, "gold"),
        (28, 4, 2.6, 2.4, "white"),
        (32, 5, 2.5, 2.3, "royal"),
        (36, 6, 2.6, 2.4, "sky"),
        # Right column descending
        (40, 9, 2.5, 2.4, "gold"),
        (42, 13, 2.5, 2.4, "white"),
        (39, 17, 2.2, 2.2, "sky"),
        (42, 20, 2.5, 2.4, "royal"),
        (39, 24, 2.3, 2.3, "gold"),
        (42, 27, 2.5, 2.4, "white"),
        (39, 30, 2.3, 2.3, "sky"),
        (41, 33, 2.5, 2.4, "gold"),
    ]
    for bx, by, brx, bry, bkind in arch_balloons:
        draw_balloon(cv, bx, by, brx, bry, bkind)

    # --- 4) Foreground Props: Mascot Standee (Left) & Flower Bouquet Pedestal (Right) ---
    # Left: Cute University Bear Mascot Die-Cut Standee in Graduation Gown (x=5..13, y=26..42)
    # White die-cut foamboard halo outline & easel base
    cv.box(6, 28, 12, 41, c("coolwhite", 2), c("white", 6))
    cv.hline(5, 13, 41, c("steel", 3))
    # Bear round ears & smiling head (y=28..33)
    cv.dot(7, 28, c("cedar", 4))
    cv.dot(11, 28, c("cedar", 4))
    cv.rect(7, 29, 11, 33, c("cedar", 4))
    cv.hline(8, 10, 30, c("cedar", 5))
    cv.rect(8, 31, 10, 32, c("cream", 5))  # muzzle
    cv.dot(8, 30, c("kuro", 0))            # eyes
    cv.dot(10, 30, c("kuro", 0))
    cv.dot(9, 31, c("wood", 1))            # nose
    # Tiny mortarboard cap on mascot head (y=26..28)
    cv.hline(6, 12, 27, c("kuro", 1))
    cv.hline(8, 10, 26, c("kuro", 2))
    cv.vline(12, 27, 29, c("yellow", 5))   # gold tassel
    # Navy graduation gown & rolled white diploma with red ribbon (y=34..40)
    cv.rect(7, 34, 11, 40, c("navy", 2))
    cv.vline(9, 34, 40, c("yellow", 4))    # gold stole
    cv.hline(8, 11, 36, c("white", 6))     # diploma scroll
    cv.dot(9, 36, c("red", 4))             # ribbon bow

    # Right: Festive Graduation Flower Bouquet Stand (축하 꽃다발 스탠드, x=35..42, y=30..42)
    # White pedestal column
    cv.box(37, 36, 40, 42, c("coolwhite", 2), c("white", 5))
    cv.hline(36, 41, 42, c("coolwhite", 3))
    # Sky-blue & cream bouquet wrapping cone
    cv.line(36, 33, 38, 37, c("glass", 5))
    cv.line(41, 33, 39, 37, c("glass", 4))
    cv.rect(37, 34, 40, 36, c("glass", 5))
    cv.hline(37, 40, 36, c("red", 4))      # ribbon tie
    # Lush sunflower, pink rose & greenery bouquet crown (y=30..34)
    cv.ellipse_fill(38.5, 32.0, 3.0, 2.2, c("foliage", 3))
    cv.dot(37, 31, c("yellow", 5))
    cv.dot(38, 31, c("orange", 4))
    cv.dot(40, 31, c("pink", 5))
    cv.dot(39, 32, c("pink", 4))
    cv.dot(37, 33, c("white", 6))
    cv.dot(40, 33, c("yellow", 5))

    return cv


# ==============================================================================
# 4. mc-ogv2-welcome-arch-banner.png (64x48, 4x3 tiles)
#    Campus Walkway Festival/Freshman Welcome Truss Arch (신입생 환영·대동제 아치 현수막)
#    CRITICAL: Middle 2 bottom tiles (1,2) & (2,2) -> x=16..47, y=32..47 = 100% alpha=0!
# ==============================================================================
def gen_welcome_arch_banner() -> Canvas:
    cv = Canvas(64, 48)

    # --- 1) Left & Right Weighted Truss Pillar Bases (strictly x=1..15 and x=48..62) ---
    for side, x0 in (("left", 1), ("right", 48)):
        # Contact shadow under baseplate (y=46)
        cv.hline(x0, x0 + 14, 46, c("pavement", 0))
        cv.hline(x0 + 1, x0 + 13, 45, c("kuro", 0))

        # Heavy galvanized steel baseplate with yellow-and-dark safety stripes (y=42..45)
        cv.box(x0 + 1, 42, x0 + 13, 45, c("kuro", 0), c("steel", 3))
        cv.hline(x0 + 2, x0 + 12, 42, c("steel", 5))
        for sx in range(x0 + 2, x0 + 13):
            cv.dot(sx, 44, c("yellow", 4) if sx % 2 == 0 else c("kuro", 1))

        # Twin canvas sandbag weights resting on baseplate (y=39..42)
        cv.box(x0 + 1, 39, x0 + 5, 42, c("stone", 1), c("stone", 4))
        cv.hline(x0 + 2, x0 + 4, 40, c("stone", 5))
        cv.box(x0 + 9, 39, x0 + 13, 42, c("stone", 1), c("stone", 3))
        cv.hline(x0 + 10, x0 + 12, 40, c("stone", 4))

        # Vertical 3/4 Column: Royal-Blue Banner Front (8px) + Silver Box-Truss Right Side (3px)
        px0 = x0 + 2  # left: 3..13 (<=15), right: 50..60 (>=48)
        # Front royal-blue & gold pillar wrap (px0..px0+7, y=12..41)
        cv.box(px0, 12, px0 + 7, 41, c("navy", 0), c("blue", 3))
        cv.vline(px0 + 1, 13, 40, c("yellow", 4))
        cv.vline(px0 + 6, 13, 40, c("yellow", 3))
        cv.vline(px0 + 2, 13, 40, c("blue", 4))
        # Vertical gold festival diamond/star motifs on pillar banner
        for my in (26, 31, 36):
            cv.hline(px0 + 3, px0 + 4, my, c("yellow", 5))
            cv.hline(px0 + 3, px0 + 4, my + 1, c("white", 6))

        # 3/4 Right-Side Exposed Silver Aluminum X-Braced Box Truss (px0+8..px0+10, y=12..41)
        tx = px0 + 8
        cv.rect(tx, 12, tx + 2, 41, c("kuro", 1))
        cv.vline(tx, 12, 41, c("steel", 5))
        cv.vline(tx + 2, 12, 41, c("steel", 3))
        for ty in range(13, 40, 4):
            cv.hline(tx, tx + 2, ty, c("steel", 4))
            cv.dot(tx + 1, ty + 1, c("steel", 5))
            cv.dot(tx + 1, ty + 2, c("steel", 3))

    # --- 2) Diagonal Overhead Truss Knee-Braces (strictly y=23..29, well above y=32!) ---
    # Left knee-brace (x=13..19, y=23..29)
    cv.line(13, 29, 19, 23, c("steel", 5))
    cv.line(14, 29, 20, 23, c("kuro", 1))
    cv.line(13, 25, 17, 25, c("steel", 4))
    # Right knee-brace (x=44..49, y=23..29)
    cv.line(49, 29, 44, 23, c("steel", 4))
    cv.line(48, 29, 43, 23, c("kuro", 1))
    cv.line(46, 25, 49, 25, c("steel", 3))

    # --- 3) Wide 3/4 Overhead Arch Crown & Hangul '환영' Banner Beam (x=2..61, y=1..24) ---
    # Fluttering rooftop pennant flags on mini masts (y=0..6)
    flag_specs = [
        (7, 2, "red"),
        (20, 0, "teal"),
        (43, 0, "pink"),
        (56, 2, "orange"),
    ]
    for fx, fy, fcol in flag_specs:
        cv.vline(fx, fy, fy + 6, c("steel", 5))
        cv.hline(fx + 1, fx + 4, fy + 1, c(fcol, 5))
        cv.hline(fx + 1, fx + 3, fy + 2, c(fcol, 4))
        cv.hline(fx + 1, fx + 2, fy + 3, c(fcol, 3))

    # Curved 3/4 Arch Crest Top Plane (x=3..60, y=3..8)
    for x in range(3, 61):
        norm = (x - 31.5) / 29.0
        arch_top = int(round(3.0 + norm * norm * 3.2))  # y=3 at center -> y=6 at ends
        cv.dot(x, arch_top, c("yellow", 5) if x < 42 else c("yellow", 4))
        cv.dot(x, arch_top + 1, c("blue", 5) if x < 38 else c("blue", 4))
        for y in range(arch_top + 2, 8):
            cv.dot(x, y, c("blue", 4) if x < 34 else c("blue", 3))

    # Silver Horizontal Aluminum Truss Chords Framing Overhead Banner (y=7..8 and y=22..23)
    cv.hline(2, 61, 7, c("steel", 6))
    cv.hline(2, 61, 8, c("steel", 3))
    cv.hline(2, 61, 22, c("steel", 5))
    cv.hline(2, 61, 23, c("kuro", 0))

    # Main Royal-Blue & Gold Overhead Banner Fascia (x=3..60, y=9..21)
    cv.box(3, 9, 60, 21, c("yellow", 4), c("navy", 1))
    cv.hline(4, 59, 9, c("yellow", 5))
    # Subtle royal-blue center glow behind Hangul text
    for y in range(10, 21):
        for x in range(16, 48):
            if (x + y) % 3 != 0:
                cv.dot(x, y, c("navy", 2))

    # Left & Right University Shield + Spring Festival Blossom Medallions
    for mx in (7, 50):
        # Gold crest shield (mx..mx+6, y=11..19)
        cv.box(mx, 11, mx + 6, 17, c("yellow", 5), c("blue", 3))
        cv.hline(mx + 1, mx + 5, 18, c("yellow", 4))
        cv.hline(mx + 2, mx + 4, 19, c("yellow", 3))
        # Pink blossom / star emblem inside crest
        cv.dot(mx + 3, 13, c("pink", 5))
        cv.hline(mx + 2, mx + 4, 14, c("white", 6))
        cv.dot(mx + 3, 15, c("yellow", 5))

    # Bold Legible Hangul '환영' Centered on Overhead Beam (y=10..19)
    cv.bitmap(21, 10, GLYPH_ARCH_HWAN, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))
    cv.bitmap(34, 10, GLYPH_ARCH_YEONG, c("white", 6), shadow=c("navy", 0), hi=c("yellow", 5))

    # --- 4) Hanging Colorful Pennant Bunting Under Beam (strictly y=24..28!) ---
    bunting_arch = [
        (18, 24, "red"),
        (22, 25, "yellow"),
        (26, 26, "teal"),
        (30, 26, "pink"),
        (34, 26, "orange"),
        (38, 26, "blue"),
        (42, 25, "yellow"),
        (46, 24, "red"),
    ]
    cv.line(16, 24, 30, 26, c("kuro", 2))
    cv.line(30, 26, 34, 26, c("kuro", 2))
    cv.line(34, 26, 47, 24, c("kuro", 2))
    for bx, by, bcol in bunting_arch:
        draw_pennant(cv, bx, by, bcol)

    # Guarantee walk-through clearance on bottom middle 2 tiles (1,2) & (2,2)
    cv.clear_rect(16, 32, 47, 47)

    return cv


# ==============================================================================
# 5. mc-ogv2-amphitheater-step-bench.png (48x32, 3x2 tiles)
#    Outdoor Campus Amphitheater 2-Tier Granite & Cedar Seating Terrace (노천극장 계단식 관람석)
# ==============================================================================
def gen_amphitheater_step_bench() -> Canvas:
    cv = Canvas(48, 32)

    # --- 1) Ground Contact Shadow & Rear Lawn Edge (y=2..30) ---
    cv.hline(1, 46, 30, c("pavement", 0))
    cv.hline(2, 45, 29, c("kuro", 0))

    # Subtle campus quad grass tufts peeking behind top granite coping (y=2..4)
    for gx in (4, 5, 6, 12, 13, 35, 36, 42, 43, 44):
        cv.dot(gx, 3, c("lawn", 4))
        cv.dot(gx, 4, c("foliage", 3))
    cv.dot(5, 2, c("lawn", 5))
    cv.dot(43, 2, c("lawn", 5))

    # Rear Granite Coping Curb at Top of Upper Tier (x=2..45, y=4..6)
    cv.hline(3, 44, 4, c("concrete", 6))
    cv.hline(2, 45, 5, c("concrete", 5))
    cv.hline(2, 45, 6, c("concrete", 3))
    for jx in (11, 20, 29, 38):
        cv.vline(jx, 4, 6, c("concrete", 2))

    # --- 2) Upper (2nd) Tier: Warm Cedar Seating Deck + Right Granite Access Steps (y=7..16) ---
    # Cedar plank seat top (x=2..38, y=7..11)
    cv.hline(2, 38, 7, c("cedar", 5))
    cv.hline(2, 38, 8, c("cedar", 6))
    cv.hline(2, 38, 9, c("wood", 2))       # longitudinal slat groove
    cv.hline(2, 38, 10, c("cedar", 5))
    cv.hline(2, 38, 11, c("floorwood", 3)) # bullnose front timber lip
    for jx in (11, 20, 29):
        cv.vline(jx, 7, 8, c("cedar", 3))
        cv.vline(jx, 10, 10, c("cedar", 3))
    cv.vline(2, 7, 11, c("wood", 2))

    # Right-side integrated granite stair tread on Upper Tier (x=39..45, y=7..16)
    # Two half-height stone steps (y=7..11 and y=12..16)
    cv.rect(39, 7, 45, 9, c("concrete", 5))
    cv.hline(39, 45, 7, c("concrete", 6))
    cv.hline(39, 45, 10, c("concrete", 3))
    cv.hline(39, 45, 11, c("concrete", 1))

    cv.rect(39, 12, 45, 14, c("concrete", 5))
    cv.hline(39, 45, 12, c("concrete", 6))
    cv.hline(41, 43, 15, c("yellow", 5))   # recessed warm step safety light
    cv.hline(39, 40, 15, c("concrete", 2))
    cv.hline(44, 45, 15, c("concrete", 2))
    cv.hline(39, 45, 16, c("concrete", 1))

    # Upper Tier Chiseled Ashlar Granite Riser under Cedar Seat (x=2..38, y=12..16)
    cv.hline(2, 38, 12, c("stone", 1))     # overhang shadow under cedar lip
    for y in range(13, 17):
        for x in range(2, 39):
            col = c("concrete", 4) if (x + y) % 5 != 0 else c("stone", 4)
            if y == 16:
                col = c("concrete", 2)
            cv.dot(x, y, col)
    for jx in (8, 16, 24, 32, 38):
        cv.vline(jx, 13, 16, c("concrete", 1))

    # --- 3) Lower (1st) Tier: Warm Cedar Seating Deck + Right Granite Steps (y=17..28) ---
    # Cedar plank seat top (x=1..38, y=17..22)
    cv.hline(1, 38, 17, c("cedar", 4))
    cv.hline(1, 38, 18, c("cedar", 6))
    cv.hline(1, 38, 19, c("wood", 2))      # slat groove 1
    cv.hline(1, 38, 20, c("cedar", 5))
    cv.hline(1, 38, 21, c("cedar", 6))
    cv.hline(1, 38, 22, c("floorwood", 3)) # bullnose front timber lip
    for jx in (10, 19, 28):
        cv.vline(jx, 17, 18, c("cedar", 3))
        cv.vline(jx, 20, 21, c("cedar", 3))
    cv.vline(1, 17, 22, c("wood", 2))

    # Right-side integrated granite stair treads on Lower Tier (x=39..46, y=17..28)
    cv.rect(39, 17, 46, 20, c("concrete", 5))
    cv.hline(39, 46, 17, c("concrete", 6))
    cv.hline(39, 46, 21, c("concrete", 3))
    cv.hline(39, 46, 22, c("concrete", 1))

    cv.rect(39, 23, 46, 25, c("concrete", 5))
    cv.hline(39, 46, 23, c("concrete", 6))
    cv.hline(41, 44, 26, c("yellow", 5))   # recessed warm step light
    cv.hline(39, 40, 26, c("concrete", 2))
    cv.hline(45, 46, 26, c("concrete", 2))
    cv.hline(39, 46, 27, c("concrete", 2))
    cv.hline(39, 46, 28, c("concrete", 0))

    # Lower Tier Chiseled Ashlar Granite Front Riser (x=1..38, y=23..28)
    cv.hline(1, 38, 23, c("stone", 1))     # overhang shadow under cedar bullnose
    for y in range(24, 29):
        for x in range(1, 39):
            col = c("concrete", 4) if (x * 3 + y) % 6 != 0 else c("stone", 3)
            if y == 28:
                col = c("concrete", 1)
            cv.dot(x, y, col)
    for jx in (7, 15, 23, 31, 38):
        cv.vline(jx, 24, 28, c("concrete", 1))
    cv.vline(1, 23, 28, c("concrete", 1))
    cv.vline(46, 17, 28, c("concrete", 0))

    # --- 4) Casual Student Life Props on Terrace ---
    # A) Navy Student Backpack resting upright on Upper Tier (x=9..14, y=3..10)
    cv.box(9, 4, 14, 10, c("navy", 0), c("navy", 3))
    cv.hline(10, 13, 3, c("navy", 2))
    cv.hline(10, 13, 4, c("blue", 4))
    cv.box(10, 7, 13, 9, c("navy", 1), c("blue", 3))  # front zip pocket
    cv.hline(10, 13, 7, c("steel", 5))                # silver zipper
    cv.dot(11, 5, c("cedar", 5))                      # classic leather diamond lash tab
    cv.vline(8, 6, 10, c("navy", 1))                  # side strap

    # B) Open Textbook / Notebook & Yellow Pen on Upper Tier (x=18..24, y=7..10)
    cv.box(18, 7, 24, 10, c("coolwhite", 1), c("white", 6))
    cv.vline(21, 7, 10, c("coolwhite", 2))            # center book spine
    cv.hline(19, 20, 8, c("coolwhite", 3))
    cv.hline(22, 23, 8, c("coolwhite", 3))
    cv.dot(21, 10, c("red", 4))                       # bookmark ribbon tail
    cv.hline(25, 26, 9, c("yellow", 5))               # highlighter pen

    # C) Cream & Coral Student Eco-Bag draped on Lower Left Tier (x=5..10, y=16..23)
    cv.box(5, 17, 10, 22, c("kinari", 1), c("cream", 6))
    cv.hline(6, 9, 16, c("cream", 4))                 # tote handles
    cv.rect(6, 19, 9, 21, c("pink", 4))               # coral pocket graphic
    cv.hline(6, 9, 23, c("cream", 4))                 # bag corner overhanging lip

    # D) Two Takeout Iced Coffee Cups on Lower Center-Right Tier (x=27..32, y=15..21)
    # Cup 1: Iced Americano with kraft sleeve & green straw
    cv.dot(28, 15, c("green", 4))                     # straw
    cv.hline(27, 29, 16, c("white", 6))               # clear dome lid
    cv.rect(27, 17, 29, 20, c("wood", 2))             # dark espresso & ice
    cv.hline(27, 29, 18, c("cedar", 5))               # kraft paper sleeve
    cv.hline(27, 29, 21, c("wood", 1))
    # Cup 2: Iced Latte with orange straw
    cv.dot(32, 16, c("orange", 4))                    # straw
    cv.hline(31, 33, 17, c("white", 6))               # dome lid
    cv.rect(31, 18, 33, 21, c("cedar", 6))            # creamy iced latte
    cv.hline(31, 33, 19, c("teal", 4))                # campus cafe mint sleeve

    return cv


# ==============================================================================
# 6. mc-ogv2-campus-mobility-dock.png (48x32, 3x2 tiles)
#    Campus Shared Bicycle & E-Kickboard Solar Docking Station (공유자전거·킥보드 스테이션)
# ==============================================================================
def gen_campus_mobility_dock() -> Canvas:
    cv = Canvas(48, 32)

    # --- 1) 3/4 Rubber/Asphalt Mobility Station Pad & Lane Striping (x=1..46, y=19..30) ---
    cv.hline(2, 46, 30, c("pavement", 0))
    cv.hline(2, 45, 29, c("kuro", 0))

    for y in range(19, 29):
        shift = (28 - y) // 5
        xl = 1 + shift
        xr = 45 + (1 if y <= 23 else 0)
        for x in range(xl, xr + 1):
            if y == 19:
                col = c("asphalt", 3)
            elif y == 28 or x == xr:
                col = c("kuro", 0)
            elif x == xl:
                col = c("asphalt", 3)
            else:
                col = c("asphalt", 1 if (x + y) % 3 == 0 else 2)
            cv.dot(x, y, col)

    # Painted zone lines: green bike zone (x=10..28) & yellow kickboard zone (x=29..44)
    cv.hline(10, 28, 20, c("green", 4))
    cv.hline(10, 28, 27, c("green", 3))
    cv.hline(29, 44, 20, c("yellow", 4))
    cv.hline(29, 44, 27, c("yellow", 3))
    cv.vline(28, 20, 27, c("coolwhite", 4))

    # Low galvanized steel dock rail along rear/front of wheel bays (x=10..44, y=22..23)
    cv.hline(10, 44, 22, c("steel", 4))
    cv.hline(10, 44, 23, c("kuro", 1))

    # --- 2) Left Solar Smart Terminal Post (태양광 무인 대여 키오스크, x=1..9, y=2..28) ---
    # Kiosk baseplate (x=2..8, y=26..28)
    cv.box(2, 26, 8, 28, c("kuro", 0), c("steel", 3))
    cv.hline(3, 7, 26, c("steel", 5))

    # Vertical kiosk housing: green front + dark-steel 3/4 side (x=3..8, y=8..26)
    cv.box(3, 8, 8, 26, c("kuro", 0), c("green", 3))
    cv.vline(4, 9, 25, c("green", 4))
    cv.vline(7, 9, 25, c("green", 2))
    cv.vline(8, 8, 26, c("kuro", 1))
    # Glowing touchscreen display (x=4..6, y=10..15)
    cv.box(4, 10, 7, 15, c("kuro", 1), c("glass", 5))
    cv.hline(5, 6, 11, c("white", 6))
    cv.dot(5, 13, c("green", 5))
    # Smart card / phone tap pad (x=4..7, y=17..20)
    cv.rect(4, 17, 6, 19, c("kuro", 1))
    cv.dot(5, 17, c("green", 5))  # active status LED
    cv.dot(5, 18, c("yellow", 4))

    # Tilted 3/4 Photovoltaic Solar Panel on Top (x=1..9, y=2..7)
    cv.box(1, 2, 9, 7, c("steel", 5), c("glass", 2))
    cv.hline(1, 9, 7, c("kuro", 1))
    # Solar cell grid & diagonal sky reflection
    cv.vline(5, 3, 6, c("steel", 4))
    cv.hline(2, 8, 4, c("blue", 3))
    cv.dot(2, 3, c("glass", 5))
    cv.dot(3, 3, c("glass", 6))
    cv.dot(6, 5, c("glass", 5))

    # --- 3) Center: 2 Parked Green Campus Shared Bicycles (x=11..27, y=9..27) ---
    for bx in (11, 20):
        # Steel U-loop wheel dock clamp at front wheel
        cv.box(bx, 21, bx + 3, 25, c("steel", 4))

        # Rear Wheel & Green Fender (back-right, bx+4..bx+7, y=16..23)
        cv.rect(bx + 5, 17, bx + 7, 22, c("kuro", 0))
        cv.rect(bx + 5, 18, bx + 6, 21, c("kuro", 2))
        cv.dot(bx + 6, 19, c("steel", 5))   # rear hub & spokes
        cv.hline(bx + 4, bx + 7, 16, c("green", 4))
        cv.dot(bx + 7, 17, c("red", 4))     # red rear reflector

        # Front Wheel & Fork locked in Dock (front-left, bx..bx+3, y=20..26)
        cv.rect(bx, 21, bx + 3, 26, c("kuro", 0))
        cv.rect(bx + 1, 22, bx + 2, 25, c("kuro", 2))
        cv.dot(bx + 1, 23, c("steel", 5))   # front hub
        cv.hline(bx, bx + 2, 20, c("green", 5))

        # Step-Through Green Campus Frame receding front-left to back-right
        cv.line(bx + 2, 17, bx + 4, 21, c("green", 5))  # down tube
        cv.line(bx + 2, 18, bx + 5, 20, c("green", 3))  # step-through stay
        cv.vline(bx + 5, 14, 19, c("steel", 4))         # seatpost

        # Cushioned Black Saddle (bx+4..bx+6, y=13..14)
        cv.hline(bx + 4, bx + 6, 13, c("kuro", 2))
        cv.hline(bx + 4, bx + 6, 14, c("kuro", 0))

        # Steering Stem, Front Wire Basket & Handlebars (bx..bx+4, y=9..19)
        cv.vline(bx + 2, 10, 19, c("steel", 5))
        # Front mesh wire basket with white smart-bike plate
        cv.box(bx - 1, 13, bx + 2, 16, c("steel", 3), c("kuro", 2))
        cv.hline(bx, bx + 1, 14, c("white", 6))
        # Handlebars & rubber grips
        cv.hline(bx, bx + 4, 10, c("steel", 5))
        cv.dot(bx - 1, 10, c("kuro", 0))
        cv.dot(bx + 4, 9, c("kuro", 0))
        cv.dot(bx + 2, 11, c("green", 5))   # smart lock indicator

    # --- 4) Right: 2 Parked Shared Electric Kickboards in Wheel Docks (x=30..44, y=6..27) ---
    scooters = [
        (31, "teal"),
        (38, "yellow"),
    ]
    for bx, fleet in scooters:
        if fleet == "teal":
            c_dark, c_mid, c_brt, c_hi = c("teal", 2), c("teal", 3), c("teal", 4), c("teal", 5)
        else:
            c_dark, c_mid, c_brt, c_hi = c("orange", 2), c("yellow", 3), c("yellow", 4), c("yellow", 5)

        # Steel wheel-dock loop
        cv.box(bx, 22, bx + 2, 26, c("steel", 4))

        # Rear wheel & taillight (bx+4..bx+6, y=18..22)
        cv.rect(bx + 4, 19, bx + 6, 22, c("kuro", 0))
        cv.dot(bx + 5, 20, c("steel", 4))
        cv.hline(bx + 4, bx + 6, 18, c_brt)
        cv.dot(bx + 6, 19, c("red", 4))

        # 3/4 Standing footboard receding back-right (y=20..25)
        cv.hline(bx + 3, bx + 5, 21, c("asphalt", 3))
        cv.hline(bx + 2, bx + 4, 22, c("kuro", 2))
        cv.dot(bx + 3, 22, c_hi)
        cv.hline(bx + 1, bx + 4, 23, c("asphalt", 3))
        cv.dot(bx + 2, 23, c_hi)
        cv.dot(bx + 4, 23, c_mid)
        cv.hline(bx + 1, bx + 3, 24, c_brt)
        cv.dot(bx + 3, 24, c_dark)

        # Front wheel in dock (bx..bx+2, y=23..27)
        cv.rect(bx, 24, bx + 2, 27, c("kuro", 0))
        cv.dot(bx + 1, 25, c("steel", 5))
        cv.hline(bx, bx + 2, 23, c_hi)

        # Raked steering stem + swappable battery column (bx+1..bx+2, y=8..22)
        for sy in range(8, 23):
            if 12 <= sy <= 19:
                cv.dot(bx + 1, sy, c_hi if sy <= 15 else c_brt)
                cv.dot(bx + 2, sy, c_mid if sy <= 16 else c_dark)
            else:
                cv.dot(bx + 1, sy, c_hi if sy <= 10 else c_brt)
                cv.dot(bx + 2, sy, c("kuro", 2))
        cv.dot(bx + 1, 13, c("green", 5))   # battery LED
        cv.dot(bx, 9, c("white", 6))        # front headlamp

        # 3/4 Handlebars & grips (y=6..8)
        cv.hline(bx - 1, bx + 3, 7, c("steel", 4))
        cv.dot(bx - 1, 7, c("kuro", 0))
        cv.dot(bx + 3, 6, c("kuro", 0))
        cv.rect(bx + 1, 6, bx + 2, 7, c("kuro", 1))
        cv.dot(bx + 1, 6, c("glass", 6))

    return cv


def verify_arch_walkthrough(im: Image.Image) -> tuple[bool, int]:
    """Ensure x=16..47, y=32..47 is 100% transparent (alpha == 0)."""
    px = im.load()
    bad = 0
    for y in range(32, 48):
        for x in range(16, 48):
            if px[x, y][3] != 0:
                bad += 1
    return (bad == 0), bad


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-ogv2-fest-tent-booth.png", gen_fest_tent_booth),
        ("mc-ogv2-fest-snack-cart.png", gen_fest_snack_cart),
        ("mc-ogv2-grad-photo-wall.png", gen_grad_photo_wall),
        ("mc-ogv2-welcome-arch-banner.png", gen_welcome_arch_banner),
        ("mc-ogv2-amphitheater-step-bench.png", gen_amphitheater_step_bench),
        ("mc-ogv2-campus-mobility-dock.png", gen_campus_mobility_dock),
    ]

    failed = False
    print(
        f"{'Sprite':<38} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6} {'Status':<6} {'SHA256'}"
    )
    print("-" * 140)
    for filename, fn in specs:
        cv = fn()
        if filename == "mc-ogv2-welcome-arch-banner.png":
            arch_ok, arch_bad = verify_arch_walkthrough(cv.im)
            if not arch_ok:
                print(f"ARCH WALKTHROUGH FAIL: {arch_bad} non-transparent pixels in x=16..47, y=32..47")
                failed = True
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<38} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status:<6} {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
