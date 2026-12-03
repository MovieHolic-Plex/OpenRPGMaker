#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V09) — Farm-Valley Fences, Gates & Stone Arch Bridge.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/farm-valley.json`
with zero pure-black pixels (`#000000 = 0`, `pv = 0`, `av = 0`), material-specific
`ramp[0]` soft contours, unmistakable 3/4 top capstones/pergola/parapet planes,
seamless modular edge alignment, and 2-tone ground contact shadows.

Generates 6 Farm-Valley Structure Pieces:
  1. fm-f18-fence-drystone-h.png       (3x2 tiles = 48x32px) — 돌담 목초지 울타리(가로)
  2. fm-f18-fence-drystone-v.png       (1x3 tiles = 16x48px) — 돌담 목초지 울타리(세로)
  3. fm-f18-fence-rose-arch-gate.png   (3x3 tiles = 48x48px) — 장미 덩굴 나무 아치문
  4. fm-f18-fence-white-picket-h.png   (3x1 tiles = 48x16px) — 하얀 피켓 정원 울타리
  5. fm-f18-fence-white-picket-gate.png(2x2 tiles = 32x32px) — 하얀 피켓 정원 대문
  6. fm-f18-str-stone-creek-bridge-h.png(4x3 tiles = 64x48px) — 시골 돌무지 아치 다리(가로)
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
DEFAULT_META_PATH = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "meta_v09.json"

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
    """Pixel-exact RGBA canvas strictly using farm-valley palette ramp colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_wrap_x(self, x: int, y: int, c: Color) -> None:
        if 0 <= y < self.h:
            self.px[y][x % self.w] = c

    def p_wrap_y(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w:
            self.px[y % self.h][x] = c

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
        self.rect(x, y0, y1=y1, x1=x, c=c)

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

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        im.save(path, format="PNG")


def _draw_cobble_wrap_x(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    ramp: str,
    hi: int = 5,
    mid: int = 3,
    lo: int = 2,
    rim: int = 0,
    seed: int = 1,
) -> None:
    """Draw a rounded 3D dry-laid pasture stone wrapping seamlessly in X."""
    for dy in range(h):
        for dx in range(w):
            is_corner = (dx in (0, w - 1)) and (dy in (0, h - 1))
            if is_corner:
                cv.p_wrap_x(x0 + dx, y0 + dy, C("stone", 0))
                continue
            if dy == h - 1 or dx == w - 1:
                col = C(ramp, rim if dy == h - 1 and dx == w - 1 else lo - 1)
            elif dy == 0 and dx == 0:
                col = C(ramp, mid)
            elif dy == 0 or (dy == 1 and dx < w - 2):
                col = C(ramp, hi if (dx < w // 2 + 1 and dy == 0) else hi - 1)
            elif dx == 0:
                col = C(ramp, hi - 1 if dy < h - 2 else mid)
            elif dy == h - 2 or dx == w - 2:
                col = C(ramp, lo)
            else:
                n = _hnoise(x0 + dx, y0 + dy, seed) % 5
                col = C(ramp, mid + (1 if n == 0 else (-1 if n == 4 else 0)))
            cv.p_wrap_x(x0 + dx, y0 + dy, col)


def _draw_moss_pad(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    seed: int = 7,
    wrap_x: bool = False,
    wrap_y: bool = False,
) -> None:
    """Paint a cushiony 3/4 moss pad with NW highlight and deep green edge."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            dist = (dx * dx) / max(1.0, rx * rx + 0.5) + (dy * dy) / max(1.0, ry * ry + 0.5)
            jitter = (_hnoise(cx + dx, cy + dy, seed) % 10) / 28.0
            if dist + jitter > 1.08:
                continue
            if dist + jitter > 0.80:
                col = C("moss", 1 if dy >= 0 else 2)
            elif dx <= 0 and dy <= 0 and dist < 0.45:
                col = C("moss", 5) if (_hnoise(dx, dy, seed + 3) % 3 == 0) else C("lawn", 5)
            elif dy <= 0:
                col = C("moss", 4) if (_hnoise(dx, dy, seed + 1) % 2 == 0) else C("lawn", 3)
            else:
                col = C("moss", 2 if dy == ry else 3)
            if wrap_x:
                cv.p_wrap_x(cx + dx, cy + dy, col)
            elif wrap_y:
                cv.p_wrap_y(cx + dx, cy + dy, col)
            else:
                cv.p(cx + dx, cy + dy, col)


def _draw_grass_tuft(cv: Canvas, cx: int, by: int, variant: int = 0) -> None:
    """Crisp pasture grass tuft along ground contact line."""
    blades = [
        (-2, 0, C("lawn", 1)),
        (-2, -1, C("lawn", 3)),
        (-1, 0, C("lawn", 0)),
        (-1, -1, C("lawn", 2)),
        (-1, -2, C("lawn", 5)),
        (0, 0, C("foliage", 1)),
        (0, -1, C("lawn", 3)),
        (1, 0, C("lawn", 1)),
        (1, -1, C("lawn", 4)),
        (1, -2, C("foliage", 5)),
        (2, 0, C("foliage", 2)),
    ]
    for dx, dy, col in blades:
        sx = -dx if (variant % 2 == 1) else dx
        if variant >= 2 and dy == -2 and abs(dx) == 1:
            continue
        cv.p(cx + sx, by + dy, col)
    if variant == 3:
        cv.p(cx, by - 2, C("yellow", 5))
    elif variant == 4:
        cv.p(cx - 1, by - 2, C("pink", 4))


# ============================================================================
# 1. fm-f18-fence-drystone-h (3x2 = 48x32px) — 돌담 목초지 울타리(가로)
# ============================================================================
def build_fence_drystone_h() -> Canvas:
    cv = Canvas(48, 32)

    # Base dark drystone core so zero accidental gaps appear between cobbles
    for y in range(7, 28):
        for x in range(48):
            cv.p(x, y, C("stone", 0 if y >= 13 else 1))

    # --- 1) South vertical drystone masonry courses (y = 14..27), seamless X ---
    # Course C (bottom, y = 23..27): sturdy foundation boulders
    course_c = [
        (0, 7, "stone"),
        (7, 6, "ibushi"),
        (13, 8, "earth"),
        (21, 6, "stone"),
        (27, 7, "flagstone"),
        (34, 8, "ibushi"),
        (42, 6, "earth"),
    ]
    for x0, w, rmp in course_c:
        hi = 4 if rmp != "earth" else 4
        _draw_cobble_wrap_x(cv, x0, 23, w, 5, rmp, hi=hi, mid=3, lo=1, rim=0, seed=31 + x0)

    # Course B (middle, y = 18..22): staggered rounded river cobbles
    course_b = [
        (3, 6, "ibushi"),
        (9, 7, "stone"),
        (16, 6, "flagstone"),
        (22, 8, "earth"),
        (30, 6, "stone"),
        (36, 7, "ibushi"),
        (43, 8, "stone"),
    ]
    for x0, w, rmp in course_b:
        _draw_cobble_wrap_x(cv, x0, 18, w, 5, rmp, hi=5, mid=3, lo=1, rim=0, seed=57 + x0)

    # Course A (upper under-cap course, y = 14..18): tightly chinked smaller stones
    course_a = [
        (1, 5, "stone"),
        (6, 6, "earth"),
        (12, 6, "ibushi"),
        (18, 5, "stone"),
        (23, 6, "concrete"),
        (29, 6, "flagstone"),
        (35, 6, "earth"),
        (41, 7, "ibushi"),
    ]
    for x0, w, rmp in course_a:
        _draw_cobble_wrap_x(cv, x0, 14, w, 5, rmp, hi=4, mid=3, lo=1, rim=0, seed=83 + x0)

    # Add two vertical "through-stones" (tie stones) spanning middle+bottom for authentic craft
    _draw_cobble_wrap_x(cv, 11, 18, 5, 7, "stone", hi=5, mid=3, lo=2, rim=0, seed=101)
    _draw_cobble_wrap_x(cv, 33, 17, 5, 7, "ibushi", hi=5, mid=4, lo=2, rim=0, seed=109)

    # --- 2) Broad 3/4 Top Capstone Course (y = 6..13, 7-8px deep sunlit top plane!) ---
    capstones = [
        (0, 6, "stone", 0),
        (6, 6, "ibushi", 1),
        (12, 7, "concrete", 0),
        (19, 5, "kinari", 1),
        (24, 7, "stone", 0),
        (31, 6, "ibushi", 0),
        (37, 5, "stone", 1),
        (42, 6, "concrete", 0),
    ]
    for x0, w, rmp, y_off in capstones:
        yt = 6 + y_off
        yb = 12
        # North contour
        for dx in range(w):
            cv.p_wrap_x(x0 + dx, yt, C("stone", 0))
        # Sunlit 3/4 horizontal top surface (yt+1 .. yb-1)
        top_hi = 6 if rmp in ("stone", "ibushi", "concrete") else 5
        top_mid = 5 if rmp in ("stone", "ibushi", "concrete") else 4
        top_lo = 4 if rmp in ("stone", "ibushi", "concrete") else 3
        for y in range(yt + 1, yb):
            for dx in range(w):
                if dx == 0:
                    col = C("stone", 2 if y < yb - 1 else 1)
                elif dx == w - 1:
                    col = C(rmp, top_lo - 1)
                elif y == yt + 1:
                    col = C(rmp, top_hi)
                else:
                    n = _hnoise(x0 + dx, y, 211) % 6
                    col = C(rmp, top_hi if n == 0 else (top_lo if n == 5 else top_mid))
                cv.p_wrap_x(x0 + dx, y, col)
        # Front capstone thickness lip (y = 12..13) + 1px overhang shadow at y = 14
        for dx in range(w):
            lip_c = C("stone", 2) if dx in (0, w - 1) else C(rmp, top_lo - 1)
            cv.p_wrap_x(x0 + dx, 12, lip_c)
            cv.p_wrap_x(x0 + dx, 13, C("stone", 1 if dx not in (0, w - 1) else 0))
            cv.p_wrap_x(x0 + dx, 14, C("stone", 0))

    # --- 3) Cushiony Moss Pads & Crevice Lichen ---
    _draw_moss_pad(cv, 6, 10, 3, 2, seed=11, wrap_x=True)
    _draw_moss_pad(cv, 7, 13, 2, 2, seed=12, wrap_x=True)
    _draw_moss_pad(cv, 24, 9, 3, 2, seed=21, wrap_x=True)
    _draw_moss_pad(cv, 23, 14, 2, 3, seed=22, wrap_x=True)
    _draw_moss_pad(cv, 38, 11, 2, 2, seed=31, wrap_x=True)
    _draw_moss_pad(cv, 16, 22, 2, 2, seed=41, wrap_x=True)
    _draw_moss_pad(cv, 42, 21, 2, 2, seed=43, wrap_x=True)

    # Warm golden stonecrop specks on moss
    for sx, sy in ((5, 9), (24, 8), (25, 10), (38, 10)):
        cv.p_wrap_x(sx, sy, C("straw", 4))

    # --- 4) South 2-tone Ground Contact Shadow & Grass Tufts (y = 27..30) ---
    for x in range(48):
        cv.p(x, 27, C("stone", 0))
        cv.p(x, 28, C("ink", 0))
        cv.p(x, 29, C("stone", 0) if (_hnoise(x, 29, 9) % 3 != 0) else C("pavement", 0))
        if _hnoise(x, 30, 17) % 2 == 0:
            cv.p(x, 30, C("stone", 1))

    _draw_grass_tuft(cv, 4, 28, variant=0)
    _draw_grass_tuft(cv, 15, 28, variant=3)
    _draw_grass_tuft(cv, 28, 28, variant=1)
    _draw_grass_tuft(cv, 40, 28, variant=4)

    return cv


# ============================================================================
# 2. fm-f18-fence-drystone-v (1x3 = 16x48px) — 돌담 목초지 울타리(세로)
# ============================================================================
def build_fence_drystone_v() -> Canvas:
    cv = Canvas(16, 48)

    # Seamless Y-tiling (0..47):
    # x = 2       : west drystone contour
    # x = 3..9    : 3/4 sunlit flat capstones (7px wide!)
    # x = 9..11   : shaded east cobble side flank (3D volume!)
    # x = 12      : east base contour
    # x = 13..14  : 2-tone east ground cast shadow

    # 1) East ground cast shadow (x = 13..14)
    for y in range(48):
        cv.p(12, y, C("stone", 0))
        cv.p(13, y, C("ink", 0))
        if _hnoise(14, y, 61) % 3 != 0:
            cv.p(14, y, C("stone", 1))

    # 2) Shaded east masonry side flank (x = 9..12), staggered vertical cobbles
    side_courses = [
        (0, 6, "stone"),
        (6, 5, "ibushi"),
        (11, 6, "earth"),
        (17, 5, "flagstone"),
        (22, 6, "stone"),
        (28, 5, "ibushi"),
        (33, 6, "earth"),
        (39, 5, "stone"),
        (44, 4, "flagstone"),
    ]
    for y0, h, rmp in side_courses:
        for dy in range(h):
            yy = (y0 + dy) % 48
            if dy == h - 1:
                cv.p(9, yy, C("stone", 0))
                cv.p(10, yy, C("stone", 0))
                cv.p(11, yy, C("stone", 0))
            else:
                cv.p(9, yy, C(rmp, 3 if dy == 0 else 2))
                cv.p(10, yy, C(rmp, 2 if dy <= 1 else 1))
                cv.p(11, yy, C(rmp, 1))
                cv.p(12, yy, C("stone", 0))

    # 3) Chain of 3/4 Top Capstones down the spine (x = 2..9, with wider tie-caps at y=10..15 & 34..39)
    caps = [
        (0, 5, "stone", False),
        (5, 5, "ibushi", False),
        (10, 6, "concrete", True),   # wider tie-pier capstone
        (16, 5, "stone", False),
        (21, 6, "kinari", False),
        (27, 7, "ibushi", False),
        (34, 6, "concrete", True),   # wider tie-pier capstone
        (40, 4, "stone", False),
        (44, 4, "ibushi", False),
    ]
    for y0, h, rmp, is_pier in caps:
        xl = 1 if is_pier else 2
        xr = 11 if is_pier else 9
        top_hi = 6 if rmp in ("stone", "ibushi", "concrete") else 5
        top_mid = 5 if rmp in ("stone", "ibushi", "concrete") else 4
        top_lo = 4 if rmp in ("stone", "ibushi", "concrete") else 3

        for dy in range(h):
            yy = (y0 + dy) % 48
            # West & east capstone edges
            cv.p(xl, yy, C("stone", 0))
            cv.p(xr, yy, C("stone", 1 if dy < h - 1 else 0))
            if is_pier:
                cv.p(xr + 1, yy, C("stone", 0))
            for x in range(xl + 1, xr):
                if dy == 0:
                    # North joint edge + highlight
                    col = C("stone", 1) if x in (xl + 1, xr - 1) else C(rmp, top_hi)
                elif dy == h - 1:
                    # South overhang lip of capstone!
                    col = C(rmp, top_lo - 1) if not is_pier else C("stone", 2)
                elif x <= xl + 2:
                    col = C(rmp, top_hi)
                elif x >= xr - 1:
                    col = C(rmp, top_lo)
                else:
                    n = _hnoise(x, yy, 307) % 5
                    col = C(rmp, top_hi if n == 0 else (top_lo if n == 4 else top_mid))
                cv.p(x, yy, col)

        # If tie-pier capstone, add crisp 1px south shadow lip onto next stone
        if is_pier:
            ys = (y0 + h) % 48
            for x in range(xl + 1, xr + 1):
                cv.p(x, ys, C("stone", 0))

    # 4) Cushiony moss pads & edge grass tufts
    _draw_moss_pad(cv, 4, 5, 2, 2, seed=71, wrap_y=True)
    _draw_moss_pad(cv, 8, 15, 3, 2, seed=73, wrap_y=True)
    _draw_moss_pad(cv, 3, 27, 2, 3, seed=79, wrap_y=True)
    _draw_moss_pad(cv, 8, 39, 3, 2, seed=83, wrap_y=True)
    cv.p(4, 4, C("straw", 4))
    cv.p(8, 14, C("straw", 4))

    # Tiny grass tufts along west & east stone base
    for gy in (14, 38):
        cv.p(1, gy, C("lawn", 2))
        cv.p(1, gy - 1, C("lawn", 4))
        cv.p(12, gy + 1, C("lawn", 1))
        cv.p(12, gy, C("lawn", 4))

    return cv


# ============================================================================
# 3. fm-f18-fence-rose-arch-gate (3x3 = 48x48px) — 장미 덩굴 나무 아치문
# ============================================================================
def _draw_rose_blossom(cv: Canvas, cx: int, cy: int, ramp: str = "pink", big: bool = True) -> None:
    """Paint a layered cabochon climbing rose with concentric sunlit petals."""
    if big:
        # 4x4 / 5x4 lush multi-petal rose
        pts = [
            (-1, -2, 3), (0, -2, 5), (1, -2, 4),
            (-2, -1, 2), (-1, -1, 5), (0, -1, 4), (1, -1, 5), (2, -1, 2),
            (-2, 0, 1), (-1, 0, 3), (0, 0, 2), (1, 0, 4), (2, 0, 1),
            (-1, 1, 1), (0, 1, 3), (1, 1, 1),
        ]
        for dx, dy, idx in pts:
            cv.p(cx + dx, cy + dy, C(ramp, idx))
        # Warm golden-blush rose heart
        cv.p(cx, cy - 1, C("yellow", 5) if ramp == "red" else C("pink", 5))
    else:
        # Dainty 3x3 rosebud
        bud = [
            (0, -1, 5), (-1, 0, 4), (0, 0, 3), (1, 0, 4), (0, 1, 1),
        ]
        for dx, dy, idx in bud:
            cv.p(cx + dx, cy + dy, C(ramp, idx))
        cv.p(cx - 1, cy + 1, C("foliage", 2))
        cv.p(cx + 1, cy + 1, C("foliage", 3))


def _draw_vine_cluster(cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int) -> None:
    """Lush emerald rose-leaf cluster."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx * dx) / max(1.0, rx * rx + 0.4) + (dy * dy) / max(1.0, ry * ry + 0.4)
            j = (_hnoise(cx + dx, cy + dy, seed) % 9) / 24.0
            if d + j > 1.06:
                continue
            if d + j > 0.78:
                col = C("foliage", 0 if dy > 0 else 1)
            elif dx <= 0 and dy <= 0 and d < 0.42:
                col = C("lawn", 5) if (_hnoise(dx, dy, seed + 5) % 2 == 0) else C("green", 4)
            elif dy <= 0:
                col = C("foliage", 4) if (_hnoise(dx, dy, seed + 2) % 2 == 0) else C("lawn", 3)
            else:
                col = C("foliage", 2 if dy < ry else 1)
            cv.p(cx + dx, cy + dy, col)


def build_fence_rose_arch_gate() -> Canvas:
    cv = Canvas(48, 48)
    # Central walkway x = 16..31 (16px wide!) kept strictly open below y = 17!

    # --- 1) Ground shadows under left & right columns + side fence wings (y = 42..45) ---
    for x in range(0, 16):
        cv.p(x, 43, C("ink", 0))
        cv.p(x, 44, C("stone", 1) if x >= 6 else TRANSPARENT)
    for x in range(32, 48):
        cv.p(x, 43, C("ink", 0))
        cv.p(x, 44, C("stone", 1) if x <= 41 else TRANSPARENT)
    for x in range(7, 16):
        cv.p(x, 42, C("stone", 0))
    for x in range(32, 41):
        cv.p(x, 42, C("stone", 0))

    # --- 2) Left & Right Whitewashed Wing Fence Connectors (x = 0..6, x = 41..47, y = 29..42) ---
    for side_x0, side_x1 in ((0, 6), (41, 47)):
        # Upper & lower white rails
        for ry in (32, 38):
            cv.hline(side_x0, side_x1, ry, C("coolwhite", 0))
            cv.hline(side_x0, side_x1, ry + 1, C("white", 5))
            cv.hline(side_x0, side_x1, ry + 2, C("white", 1))
        # Two pointed white pickets per wing
        picket_xs = (1, 4) if side_x0 == 0 else (42, 45)
        for px in picket_xs:
            cv.p(px + 1, 29, C("coolwhite", 0))
            cv.p(px, 30, C("coolwhite", 1))
            cv.p(px + 1, 30, C("white", 6))
            cv.p(px + 2, 30, C("coolwhite", 1))
            for py in range(31, 42):
                cv.p(px, py, C("white", 5))
                cv.p(px + 1, py, C("cream", 6 if py < 36 else 5))
                cv.p(px + 2, py, C("white", 1))
            cv.hline(px, px + 2, 42, C("stone", 0))

    # --- 3) Twin 3/4 Whitewashed Lattice Side Towers (x = 7..15 and x = 32..40, y = 13..42) ---
    for tx0 in (7, 32):
        # Dark leafy interior behind crisscross lattice (x = tx0+2 .. tx0+6)
        cv.rect(tx0 + 2, 14, tx0 + 6, 40, C("foliage", 1))
        for ly in range(15, 40):
            for lx in range(tx0 + 2, tx0 + 7):
                # Crisscross diagonal whitewashed trellis slats
                d1 = (lx - tx0 + ly) % 4 == 0
                d2 = (lx - tx0 - ly) % 4 == 0
                if d1 and d2:
                    cv.p(lx, ly, C("white", 6))
                elif d1 or d2:
                    cv.p(lx, ly, C("white", 5 if ly < 32 else 4))
                elif (ly % 4) == 2:
                    cv.p(lx, ly, C("foliage", 0))

        # Outer & inner vertical square whitewashed posts (width 3px each: tx0..tx0+2 and tx0+6..tx0+8)
        for px in (tx0, tx0 + 6):
            for py in range(13, 41):
                cv.p(px, py, C("coolwhite", 0))
                cv.p(px + 1, py, C("white", 6 if py < 28 else 5))
                cv.p(px + 2, py, C("white", 2 if px == tx0 else 1))
        # Horizontal tie-crossbars on tower
        for cy in (14, 26, 39):
            cv.hline(tx0, tx0 + 8, cy, C("coolwhite", 0))
            cv.hline(tx0 + 1, tx0 + 7, cy + 1, C("white", 5))

        # Molded river-stone & whitewashed plinth bases (y = 40..42)
        cv.hline(tx0 - 1, tx0 + 9, 40, C("stone", 1))
        cv.hline(tx0, tx0 + 8, 40, C("stone", 5))
        cv.hline(tx0 - 1, tx0 + 9, 41, C("stone", 3))
        cv.hline(tx0 - 1, tx0 + 9, 42, C("stone", 0))

    # --- 4) 3/4 Arched Pergola Canopy & Projecting Whitewashed Cross-Rafters (y = 2..17) ---
    # Arch curve helper: rises from y=12 at x=8/39 up to y=5 at center x=23..24
    def arch_y(x: int) -> int:
        dx = (x - 23.5) / 16.5
        return int(round(5.0 + 7.2 * (dx * dx)))

    # Fill 3/4 pergola top roof plane (5px deep north-to-south!) with dark leafy canopy + rafters
    for x in range(7, 41):
        ay = arch_y(x)
        # Back (north) arch rim + 5px 3/4 top roof plane + front arch rib
        cv.p(x, ay - 3, C("foliage", 1))
        for y in range(ay - 2, ay + 3):
            cv.p(x, y, C("foliage", 2 if y < ay else 1))
        # Front curved whitewashed arch beam (3px thick: ay+3 .. ay+5)
        cv.p(x, ay + 3, C("coolwhite", 0))
        cv.p(x, ay + 4, C("white", 6 if 14 <= x <= 33 else 5))
        cv.p(x, ay + 5, C("white", 3))
        cv.p(x, ay + 6, C("coolwhite", 0))
        # Underneath inner arch soffit shadow (visible in central span x=15..32)
        if 15 <= x <= 32:
            cv.p(x, ay + 7, C("white", 1))
            cv.p(x, ay + 8, C("coolwhite", 0))

    # Projecting 3/4 whitewashed pergola cross-rafters strictly within arch span!
    rafter_xs = [11, 16, 21, 26, 31, 36]
    for rx in rafter_xs:
        ay = arch_y(rx)
        cv.p(rx, ay - 4, C("coolwhite", 0))
        cv.p(rx + 1, ay - 4, C("coolwhite", 0))
        for ry in range(ay - 3, ay + 5):
            cv.p(rx, ry, C("white", 6))
            cv.p(rx + 1, ry, C("cream", 4))
            cv.p_under(rx + 2, ry, C("coolwhite", 0))
        cv.p(rx, ay + 5, C("white", 5))
        cv.p(rx + 1, ay + 5, C("white", 2))
        cv.p(rx, ay + 6, C("coolwhite", 0))

    # --- 5) Lush Climbing Rose Vines (Leaves + Pink & Crimson Roses) ---
    # Canopy foliage masses draped organically over left shoulder, crown, and right shoulder
    canopy_pods = [
        (10, 10, 4, 3, 11),
        (15, 7, 4, 3, 17),
        (21, 5, 4, 2, 23),
        (27, 5, 4, 2, 29),
        (33, 7, 4, 3, 37),
        (38, 10, 4, 3, 41),
        # Climbing vines wrapping both lattice towers
        (9, 17, 3, 3, 51),
        (12, 23, 3, 3, 53),
        (9, 30, 3, 3, 57),
        (11, 37, 3, 3, 59),
        (38, 17, 3, 3, 61),
        (35, 24, 3, 3, 67),
        (38, 31, 3, 3, 71),
        (36, 37, 3, 3, 73),
    ]
    for cx, cy, rx, ry, sd in canopy_pods:
        _draw_vine_cluster(cv, cx, cy, rx, ry, sd)

    # Re-expose glimpses of two sunlit 3/4 pergola rafter tops peeking through the roses
    for rx in (21, 26):
        ay = arch_y(rx)
        cv.p(rx, ay - 3, C("white", 6))
        cv.p(rx, ay - 2, C("white", 6))
        cv.p(rx + 1, ay - 2, C("cream", 4))

    # Delicate hanging vine tendrils at upper arch corners (keeping x=17..30 clear!)
    for hx, hy in ((16, 15), (16, 16), (17, 14), (31, 15), (31, 16), (30, 14)):
        cv.p(hx, hy, C("foliage", 2))
    cv.p(16, 17, C("lawn", 4))
    cv.p(31, 17, C("lawn", 4))

    # Blooming Pink & Crimson Red Climbing Roses!
    roses = [
        # Arch crown & shoulders
        (10, 9, "pink", True),
        (15, 6, "red", True),
        (19, 5, "pink", False),
        (24, 4, "red", True),
        (29, 5, "pink", True),
        (34, 7, "red", True),
        (39, 10, "pink", False),
        # Left lattice column
        (9, 16, "red", False),
        (12, 22, "pink", True),
        (9, 29, "red", True),
        (12, 36, "pink", False),
        # Right lattice column
        (38, 16, "pink", True),
        (35, 23, "red", False),
        (38, 30, "pink", True),
        (35, 36, "red", True),
    ]
    for rx, ry, rmp, is_big in roses:
        _draw_rose_blossom(cv, rx, ry, ramp=rmp, big=is_big)

    # Base garden tufts hugging outer wings & column plinths (central x=16..31 stays 100% clear!)
    _draw_grass_tuft(cv, 3, 42, variant=4)
    _draw_grass_tuft(cv, 8, 42, variant=0)
    _draw_grass_tuft(cv, 39, 42, variant=1)
    _draw_grass_tuft(cv, 44, 42, variant=3)

    return cv


# ============================================================================
# 4. fm-f18-fence-white-picket-h (3x1 = 48x16px) — 하얀 피켓 정원 울타리
# ============================================================================
def build_fence_white_picket_h() -> Canvas:
    cv = Canvas(48, 16)

    # 16px-modular layout across 48px (tiles 0, 1, 2):
    #   tx = 1..4   : 4px square post with 3/4 sunlit post cap (y = 0..14)
    #   tx = 5..6   : 2px gap showing horizontal rails + open air (y = 8..9 transparent!)
    #   tx = 7..9   : 3px pointed picket #1 (y = 2..14)
    #   tx = 10..11 : 2px gap showing horizontal rails + open air
    #   tx = 12..14 : 3px pointed picket #2 (y = 2..14)
    #   tx = 15 + 0 : 2px seamless inter-tile rail gap!

    # 1) Upper (y = 5..7) and Lower (y = 10..12) horizontal backing rails across 0..47
    for x in range(48):
        # Upper rail
        cv.p(x, 5, C("coolwhite", 0))
        cv.p(x, 6, C("white", 5))
        cv.p(x, 7, C("coolwhite", 1))
        # Lower rail
        cv.p(x, 10, C("coolwhite", 0))
        cv.p(x, 11, C("cream", 5))
        cv.p(x, 12, C("coolwhite", 0))

    # 2) Three 16px modules: Posts + Pointed Pickets
    for tile_i in range(3):
        bx = tile_i * 16

        # --- Square Main Post (bx+1 .. bx+4, y = 0..14) with 3/4 Top Cap ---
        px0 = bx + 1
        # y = 0: Soft slate-white top cap back contour
        cv.hline(px0, px0 + 3, 0, C("coolwhite", 0))
        # y = 1..2: Bright 3/4 square post cap top plane!
        cv.p(px0, 1, C("coolwhite", 1))
        cv.p(px0 + 1, 1, C("white", 6))
        cv.p(px0 + 2, 1, C("white", 6))
        cv.p(px0 + 3, 1, C("coolwhite", 1))

        cv.p(px0, 2, C("coolwhite", 1))
        cv.p(px0 + 1, 2, C("cream", 6))
        cv.p(px0 + 2, 2, C("white", 5))
        cv.p(px0 + 3, 2, C("coolwhite", 1))

        # y = 3: Cap front lip + y = 4 subtle neck shadow
        cv.p(px0, 3, C("coolwhite", 0))
        cv.p(px0 + 1, 3, C("white", 3))
        cv.p(px0 + 2, 3, C("white", 2))
        cv.p(px0 + 3, 3, C("coolwhite", 0))

        # y = 4..13: Post vertical body
        for y in range(4, 14):
            cv.p(px0, y, C("coolwhite", 0))
            cv.p(px0 + 1, y, C("white", 6 if y > 4 else 4))
            cv.p(px0 + 2, y, C("cream", 5 if y > 4 else 3))
            cv.p(px0 + 3, y, C("coolwhite", 0))

        # Cast 1px right-side post shadow onto rails at bx+5
        for ry in (6, 11):
            cv.p(bx + 5, ry, C("white", 2))

        # --- Two Pointed Pickets per Bay (bx+7..bx+9 and bx+12..bx+14) ---
        for pk in (bx + 7, bx + 12):
            # Symmetric spear tip with sunlit 3/4 top bevel
            cv.p(pk + 1, 2, C("coolwhite", 0))
            cv.p(pk, 3, C("coolwhite", 1))
            cv.p(pk + 1, 3, C("white", 6))
            cv.p(pk + 2, 3, C("coolwhite", 1))

            cv.p(pk, 4, C("white", 5))
            cv.p(pk + 1, 4, C("white", 6))
            cv.p(pk + 2, 4, C("coolwhite", 1))

            for y in range(5, 14):
                cv.p(pk, y, C("white", 5 if y != 6 and y != 11 else 4))
                cv.p(pk + 1, y, C("cream", 6 if y < 9 else 5))
                cv.p(pk + 2, y, C("coolwhite", 1))
            # Subtle galvanized nail pin at rail intersections
            cv.p(pk + 1, 6, C("white", 2))
            cv.p(pk + 1, 11, C("white", 2))

    # 3) Crisp Grass-Line Shadow & Pasture Tufts (y = 13..15)
    for x in range(48):
        if cv.get(x, 13)[3] > 0:
            cv.p(x, 14, C("ink", 0))
            cv.p(x, 15, C("stone", 1))
        else:
            # Soft grass-line shadow bridging under rails
            cv.p(x, 14, C("stone", 0))

    # Dainty grass tufts at post bases (staying away from x=0/47 seam edges)
    _draw_grass_tuft(cv, 3, 14, variant=2)
    _draw_grass_tuft(cv, 19, 14, variant=3)
    _draw_grass_tuft(cv, 35, 14, variant=4)

    return cv


# ============================================================================
# 5. fm-f18-fence-white-picket-gate (2x2 = 32x32px) — 하얀 피켓 정원 대문
# ============================================================================
def build_fence_white_picket_gate() -> Canvas:
    cv = Canvas(32, 32)
    # Aligns seamlessly on left/right with fm-f18-fence-white-picket-h (bottom row y=16..31)!

    # --- 1) Flagstone Threshold & 2-Tone Grass-Line Shadow (y = 28..31) ---
    # Stepping threshold stone under gate leaves (x = 9..22, y = 28..30)
    for x in range(9, 23):
        cv.p(x, 28, C("stone", 1))
        cv.p(x, 29, C("stone", 4 if x in (11, 12, 17, 18) else 3))
        cv.p(x, 30, C("stone", 0))
    # Joint cracks in threshold
    cv.p(15, 29, C("stone", 1))
    cv.p(19, 29, C("stone", 2))

    # --- 2) Left & Right Wing Rail Connectors (x = 0..3, x = 28..31, matching picket-h y+16!) ---
    for wx0, wx1 in ((0, 3), (28, 31)):
        # Upper rail (y = 21..23 = 16 + 5..7) & Lower rail (y = 26..28 = 16 + 10..12)
        for x in range(wx0, wx1 + 1):
            cv.p(x, 21, C("coolwhite", 0))
            cv.p(x, 22, C("white", 5))
            cv.p(x, 23, C("coolwhite", 1))

            cv.p(x, 26, C("coolwhite", 0))
            cv.p(x, 27, C("cream", 5))
            cv.p(x, 28, C("coolwhite", 0))
            cv.p(x, 30, C("stone", 0))
        # One half/edge picket on outer side for visual rhythm
        pk = 1 if wx0 == 0 else 29
        cv.p(pk, 19, C("coolwhite", 0))
        cv.p(pk, 20, C("white", 6))
        cv.p(pk + 1, 20, C("coolwhite", 1))
        for y in range(21, 30):
            cv.p(pk, y, C("white", 5))
            cv.p(pk + 1, y, C("coolwhite", 1))

    # --- 3) Twin Latched White Picket Gate Leaves (x = 10..15 left, x = 16..21 right) ---
    # Backing gate frame rails (upper y = 18..20, lower y = 25..27) with subtle center split
    for x in range(10, 22):
        is_seam = x in (15, 16)
        cv.p(x, 18, C("coolwhite", 0))
        cv.p(x, 19, C("coolwhite", 1) if is_seam else C("white", 4))
        cv.p(x, 20, C("coolwhite", 0))

        cv.p(x, 25, C("coolwhite", 0))
        cv.p(x, 26, C("coolwhite", 1) if is_seam else C("cream", 4))
        cv.p(x, 27, C("coolwhite", 0))

    # Four arched-crest gate pickets: x = 10..11, 13..14 (left leaf) | 17..18, 20..21 (right leaf)
    gate_pickets = [
        (10, 15),  # outer left picket (tip y=15)
        (13, 13),  # inner left picket (taller arch crest y=13!)
        (17, 13),  # inner right picket (taller arch crest y=13!)
        (20, 15),  # outer right picket (tip y=15)
    ]
    for pk, tip_y in gate_pickets:
        cv.p(pk, tip_y, C("coolwhite", 0))
        cv.p(pk + 1, tip_y, C("coolwhite", 1))
        cv.p(pk, tip_y + 1, C("white", 6))
        cv.p(pk + 1, tip_y + 1, C("cream", 5))
        for y in range(tip_y + 2, 29):
            cv.p(pk, y, C("white", 6 if y < 22 else 5))
            cv.p(pk + 1, y, C("white", 2 if y in (19, 26) else 3))

    # Center meeting stile seam (only along rails/latch y=18..28 so arched picket tips stand free!)
    cv.vline(15, 18, 28, C("coolwhite", 0))
    cv.vline(16, 18, 28, C("white", 3))
    # Brass latch escutcheon + latch bar + ring
    cv.rect(14, 20, 17, 22, C("cha", 1))
    cv.p(14, 21, C("yellow", 5))
    cv.p(15, 21, C("cha", 6))
    cv.p(16, 21, C("yellow", 5))
    cv.p(17, 21, C("cha", 4))
    cv.p(16, 22, C("cha", 5))

    # Wrought-iron strap hinges on outer leaf edges
    for hy in (19, 26):
        cv.p(9, hy, C("steel", 1))
        cv.p(10, hy, C("steel", 2))
        cv.p(11, hy, C("steel", 3))
        cv.p(20, hy, C("steel", 3))
        cv.p(21, hy, C("steel", 2))
        cv.p(22, hy, C("steel", 1))

    # --- 4) Twin Tall Whitewashed Gate Posts (x = 4..9 left, x = 22..27 right, y = 10..29) ---
    for px0 in (4, 22):
        # Post shaft (y = 13..29, 6px wide) with classic fluted panel highlight
        for y in range(13, 30):
            cv.p(px0, y, C("coolwhite", 0))
            cv.p(px0 + 1, y, C("white", 6))
            cv.p(px0 + 2, y, C("cream", 5 if 16 <= y <= 26 else 6))
            cv.p(px0 + 3, y, C("white", 3 if 16 <= y <= 26 else 5))
            cv.p(px0 + 4, y, C("white", 2))
            cv.p(px0 + 5, y, C("coolwhite", 0))
        # Plinth collar at base (y = 28..29)
        cv.hline(px0, px0 + 5, 28, C("stone", 3))
        cv.hline(px0, px0 + 5, 29, C("stone", 1))

        # Overhanging 3/4 Molded Post Cap (x = px0-1 .. px0+6 = 8px wide, y = 9..13)
        cx0, cx1 = px0 - 1, px0 + 6
        cv.hline(cx0 + 1, cx1 - 1, 9, C("coolwhite", 0))
        # 3/4 sunlit flat top plane (y = 10..11)
        cv.p(cx0, 10, C("coolwhite", 0))
        cv.hline(cx0 + 1, cx1 - 1, 10, C("white", 6))
        cv.p(cx1, 10, C("coolwhite", 0))

        cv.p(cx0, 11, C("coolwhite", 0))
        cv.hline(cx0 + 1, cx1 - 2, 11, C("cream", 6))
        cv.p(cx1 - 1, 11, C("white", 4))
        cv.p(cx1, 11, C("coolwhite", 0))

        # Molded cornice lip (y = 12) + neck shadow (y = 13)
        cv.p(cx0, 12, C("coolwhite", 0))
        cv.hline(cx0 + 1, cx1 - 1, 12, C("white", 3))
        cv.p(cx1, 12, C("coolwhite", 0))
        cv.hline(px0 + 1, px0 + 4, 13, C("white", 2))

    # --- 5) Brass Finials: Left Turned Brass Sphere (x=5..8, y=6..10) & Right Brass Coach Lantern (x=21..28, y=1..10) ---
    # Left post: turned antique-brass ball finial sitting on 3/4 white cap
    cv.hline(6, 7, 6, C("cha", 1))
    cv.p(5, 7, C("cha", 2))
    cv.p(6, 7, C("yellow", 5))
    cv.p(7, 7, C("cha", 6))
    cv.p(8, 7, C("cha", 2))
    cv.p(5, 8, C("cha", 1))
    cv.p(6, 8, C("cha", 5))
    cv.p(7, 8, C("cha", 3))
    cv.p(8, 8, C("cha", 1))
    cv.hline(6, 7, 9, C("cha", 2))
    cv.hline(6, 7, 10, C("cha", 4))

    # Right latch post: Prominent Glowing Brass Coach Lantern Finial (y = 1..10)
    # Top ring & spire (y = 1..2)
    cv.hline(24, 25, 1, C("cha", 1))
    cv.p(23, 2, C("cha", 2))
    cv.p(24, 2, C("yellow", 5))
    cv.p(25, 2, C("cha", 5))
    cv.p(26, 2, C("cha", 1))
    # 3/4 Brass Pyramid Roof (y = 3..4)
    cv.p(22, 3, C("cha", 1))
    cv.p(23, 3, C("yellow", 5))
    cv.p(24, 3, C("cha", 6))
    cv.p(25, 3, C("cha", 5))
    cv.p(26, 3, C("cha", 3))
    cv.p(27, 3, C("cha", 1))

    cv.p(21, 4, C("cha", 1))
    cv.p(22, 4, C("cha", 5))
    cv.p(23, 4, C("yellow", 5))
    cv.p(24, 4, C("cha", 6))
    cv.p(25, 4, C("cha", 4))
    cv.p(26, 4, C("cha", 3))
    cv.p(27, 4, C("cha", 2))
    cv.p(28, 4, C("cha", 1))

    # Warm Glowing Glass Chamber (y = 5..7, x = 22..27)
    for ly in (5, 6, 7):
        cv.p(22, ly, C("cha", 1))
        cv.p(27, ly, C("cha", 1))
    cv.p(23, 5, C("yellow", 5))
    cv.p(24, 5, C("white", 6))
    cv.p(25, 5, C("yellow", 5))
    cv.p(26, 5, C("orange", 5))

    cv.p(23, 6, C("yellow", 5))
    cv.p(24, 6, C("white", 6))
    cv.p(25, 6, C("yellow", 5))
    cv.p(26, 6, C("cha", 6))

    cv.p(23, 7, C("orange", 5))
    cv.p(24, 7, C("yellow", 4))
    cv.p(25, 7, C("cha", 6))
    cv.p(26, 7, C("cha", 4))

    # Brass base tray & pedestal collar sitting on white 3/4 post cap (y = 8..10)
    cv.hline(22, 27, 8, C("cha", 2))
    cv.p(23, 8, C("cha", 5))
    cv.p(24, 8, C("yellow", 4))
    cv.hline(23, 26, 9, C("cha", 1))
    cv.p(24, 9, C("cha", 5))
    cv.p(25, 9, C("cha", 3))
    cv.hline(24, 25, 10, C("cha", 2))

    # --- 6) Ground Contact Shadow &Lush Garden Tufts (y = 29..31) ---
    for x in range(3, 10):
        cv.p(x, 30, C("ink", 0))
        cv.p(x, 31, C("stone", 1))
    for x in range(22, 29):
        cv.p(x, 30, C("ink", 0))
        cv.p(x, 31, C("stone", 1))
    for x in range(10, 22):
        cv.p(x, 31, C("stone", 1))

    _draw_grass_tuft(cv, 4, 30, variant=4)
    _draw_grass_tuft(cv, 9, 30, variant=2)
    _draw_grass_tuft(cv, 22, 30, variant=2)
    _draw_grass_tuft(cv, 27, 30, variant=3)

    return cv


# ============================================================================
# 6. fm-f18-str-stone-creek-bridge-h (4x3 = 64x48px) — 시골 돌무지 아치 다리(가로)
# ============================================================================
def _bridge_camber(x: int) -> int:
    """Gentle 3px vertical arch camber: 0 at crown (x=24..39), +3 at creek banks."""
    dx = abs(x - 31.5)
    if dx < 8.5:
        return 0
    if dx < 16.5:
        return 1
    if dx < 24.5:
        return 2
    return 3


def _draw_flagstone_deck_tile(
    cv: Canvas, x0: int, y0: int, w: int, h: int, ramp: str, seed: int
) -> None:
    """Smooth walkable 3/4 flagstone slab with soft mortar joint (no harsh black!)."""
    hi = 5 if ramp in ("stone", "ibushi", "concrete", "flagstone") else 4
    mid = hi - 1
    lo = hi - 2
    for dy in range(h):
        for dx in range(w):
            if dx == 0 or dy == 0:
                # Recessed sand/mortar joint
                col = C("flagstone", 2 if (dx + dy) > 0 else 1)
            elif dy == 1 and dx < w - 1:
                col = C(ramp, hi)
            elif dx == w - 1 or dy == h - 1:
                col = C(ramp, lo)
            else:
                n = _hnoise(x0 + dx, y0 + dy, seed) % 6
                col = C(ramp, hi if n == 0 else (lo if n == 5 else mid))
            cv.p(x0 + dx, y0 + dy, col)


def _draw_parapet_pier(cv: Canvas, x0: int, y_top: int, h: int) -> None:
    """Sturdy 6px-wide square stone parapet bollard with 3/4 sunlit capstone."""
    # North contour
    cv.hline(x0, x0 + 5, y_top, C("stone", 0))
    # 3/4 flat square stone cap (3px deep!)
    for dy in (1, 2, 3):
        cv.p(x0, y_top + dy, C("stone", 1))
        cv.p(x0 + 1, y_top + dy, C("stone", 6 if dy < 3 else 5))
        cv.p(x0 + 2, y_top + dy, C("concrete", 6 if dy == 1 else 5))
        cv.p(x0 + 3, y_top + dy, C("stone", 5 if dy < 3 else 4))
        cv.p(x0 + 4, y_top + dy, C("stone", 4 if dy == 1 else 3))
        cv.p(x0 + 5, y_top + dy, C("stone", 0))
    # Cap front overhang lip
    cv.p(x0, y_top + 4, C("stone", 0))
    cv.hline(x0 + 1, x0 + 4, y_top + 4, C("stone", 2))
    cv.p(x0 + 5, y_top + 4, C("stone", 0))
    # Coursed stone pier shaft below cap
    for dy in range(5, h):
        y = y_top + dy
        cv.p(x0, y, C("stone", 0))
        if dy == 5:
            cv.hline(x0 + 1, x0 + 4, y, C("stone", 1))
        elif dy == 8:
            cv.hline(x0 + 1, x0 + 4, y, C("stone", 1))
        else:
            cv.p(x0 + 1, y, C("ibushi", 5))
            cv.p(x0 + 2, y, C("stone", 4))
            cv.p(x0 + 3, y, C("stone", 3))
            cv.p(x0 + 4, y, C("stone", 2))
        cv.p(x0 + 5, y, C("stone", 0))
    cv.hline(x0, x0 + 5, y_top + h, C("stone", 0))


def build_stone_creek_bridge_h() -> Canvas:
    cv = Canvas(64, 48)
    # Row 0 (y=0..15) : Low mossy north stone parapet
    # Row 1 (y=16..31): Walkable rustic flagstone middle row (full x=0..63!)
    # Row 2 (y=32..47): Low mossy south stone parapet + stone voussoir arch + bank abutments

    # ========================================================================
    # A. Walkable Flagstone Middle Deck (Row 1: y = 14..31, full width x = 0..63)
    # ========================================================================
    for x in range(64):
        cy = _bridge_camber(x)
        y_deck_top = 14 + cy
        y_deck_bot = 31 + min(1, cy)
        for y in range(y_deck_top, y_deck_bot + 1):
            cv.p(x, y, C("flagstone", 3))

    # Hand-fitted irregular flagstone slabs in 3 horizontal lanes across x = 0..63
    lane1 = [
        (0, 7, "stone"), (7, 8, "ibushi"), (15, 7, "kinari"), (22, 8, "stone"),
        (30, 7, "concrete"), (37, 8, "ibushi"), (45, 7, "earth"), (52, 6, "stone"), (58, 6, "ibushi"),
    ]
    lane2 = [
        (0, 5, "ibushi"), (5, 8, "concrete"), (13, 8, "stone"), (21, 7, "earth"),
        (28, 8, "ibushi"), (36, 7, "kinari"), (43, 8, "stone"), (51, 7, "concrete"), (58, 6, "stone"),
    ]
    lane3 = [
        (0, 8, "stone"), (8, 7, "earth"), (15, 8, "ibushi"), (23, 7, "stone"),
        (30, 8, "flagstone"), (38, 7, "concrete"), (45, 8, "ibushi"), (53, 6, "kinari"), (59, 5, "stone"),
    ]
    for x0, w, rmp in lane1:
        cy = _bridge_camber(x0 + w // 2)
        _draw_flagstone_deck_tile(cv, x0, 15 + cy, w, 5, rmp, seed=401 + x0)
    for x0, w, rmp in lane2:
        cy = _bridge_camber(x0 + w // 2)
        _draw_flagstone_deck_tile(cv, x0, 20 + cy, w, 6, rmp, seed=501 + x0)
    for x0, w, rmp in lane3:
        cy = _bridge_camber(x0 + w // 2)
        _draw_flagstone_deck_tile(cv, x0, 26 + min(1, cy), w, 5, rmp, seed=601 + x0)

    # Keep outer bank approach ends (x = 0..1, x = 62..63) strictly bounded within Row 1 (y = 16..31)
    for end_x in (0, 1, 62, 63):
        for y in range(0, 16):
            cv.p(end_x, y, TRANSPARENT)
        for y in range(32, 37):
            cv.p(end_x, y, TRANSPARENT)
        cv.p(end_x, 16, C("stone", 0))
        cv.p(end_x, 31, C("stone", 0))
    for end_x in (0, 63):
        for y in range(17, 31):
            cv.p(end_x, y, C("stone", 4 if (y % 4 != 0) else 2))

    # ========================================================================
    # B. Row 0 (y = 1..16): Low Mossy North Stone Parapet
    # ========================================================================
    for x in range(2, 62):
        cy = _bridge_camber(x)
        yt = 4 + cy
        # North coping contour
        cv.p(x, yt, C("stone", 0))
        # 3/4 sunlit flat coping capstones (3px deep: yt+1 .. yt+3)
        is_joint = (x in (11, 16, 29, 34, 48, 52))
        cv.p(x, yt + 1, C("stone", 2 if is_joint else 6))
        cv.p(x, yt + 2, C("stone", 2 if is_joint else 5))
        cv.p(x, yt + 3, C("ibushi", 1 if is_joint else 4))
        # Coping overhang shadow
        cv.p(x, yt + 4, C("stone", 1))
        # South-facing inner parapet cobble courses (yt+5 .. yt+10)
        for dy in range(5, 11):
            y = yt + dy
            if dy == 8:
                cv.p(x, y, C("stone", 1))
            else:
                v_joint = ((x + (3 if dy > 8 else 0)) % 6 == 0)
                if v_joint:
                    cv.p(x, y, C("stone", 1))
                else:
                    rmp = "earth" if ((x // 6 + dy) % 4 == 0) else "stone"
                    cv.p(x, y, C(rmp, 4 if dy in (5, 9) else 3))
        # Subtle north curb contact line onto walkable deck (yt+11)
        cv.p(x, yt + 11, C("flagstone", 1))

    # Four sturdy north stone parapet bollards/piers
    for px in (2, 19, 39, 56):
        p_cy = _bridge_camber(px + 2)
        _draw_parapet_pier(cv, px, 2 + p_cy, 12)

    # ========================================================================
    # C. Row 2 (y = 29..47): South Stone Parapet + Arch Spandrel + Bank Abutments
    # ========================================================================
    # 1) Bank stone abutments (left x = 0..16, right x = 47..63, y = 35..47) + spandrel masonry
    # Arch intrados curve: open creek water under x = 16..47!
    def arch_intrados_y(x: int) -> float:
        # Semicircular/segmental arch spanning x = 15.5 .. 47.5 (half-span = 16px)
        dx = (x - 31.5) / 16.2
        if abs(dx) >= 1.0:
            return 49.0
        # Crown at y = 41.0, springing at y = 48.0
        return 48.2 - 7.2 * math.sqrt(max(0.0, 1.0 - dx * dx))

    # Fill spandrel wall & left/right creek bank stone abutments (y = 35..47)
    for x in range(0, 64):
        cy = min(2, _bridge_camber(x))
        y_spandrel_top = 36 + cy
        y_limit = int(math.floor(arch_intrados_y(x)))
        for y in range(y_spandrel_top, min(48, y_limit)):
            # Coursed river-stone masonry blocks
            course = (y - 36) // 4
            joint_y = ((y - 36) % 4 == 0)
            joint_x = ((x + course * 4) % 7 == 0)
            if x in (0, 63):
                cv.p(x, y, C("stone", 0))
            elif joint_y or joint_x:
                cv.p(x, y, C("stone", 0 if y >= 44 else 1))
            else:
                rmp = "ibushi" if ((x // 7 + course) % 3 == 0) else (
                    "earth" if ((x // 7 + course) % 4 == 1) else "stone"
                )
                shade = 2 if y >= 45 else (4 if ((y - 36) % 4 == 1) else 3)
                cv.p(x, y, C(rmp, shade))

    # Cool creek waterline moss/damp tint along bottom of left & right abutments (y = 45..47)
    for x in list(range(1, 15)) + list(range(49, 63)):
        if _hnoise(x, 45, 91) % 2 == 0:
            cv.p(x, 45, C("moss", 2))
        cv.p(x, 46, C("teal", 1) if (_hnoise(x, 46, 92) % 2 == 0) else C("moss", 1))
        cv.p(x, 47, C("ink", 0))

    # 2) Radial Stone Arch Voussoirs + Central Keystone + 3/4 Dark Barrel Vault Soffit!
    voussoir_joints = {19, 24, 29, 34, 39, 44}
    for x in range(16, 48):
        iy = arch_intrados_y(x)
        y_in = int(round(iy))
        is_vj = x in voussoir_joints
        for ry in range(y_in - 3, y_in):
            if 37 <= ry < 48:
                if 30 <= x <= 33:
                    # Prominent central wedged Keystone (x = 30..33)!
                    cv.p(x, ry, C("stone", 6 if ry == y_in - 3 else 5))
                elif is_vj:
                    cv.p(x, ry, C("stone", 1))
                else:
                    rmp = "ibushi" if ((x // 5) % 2 == 0) else "stone"
                    cv.p(x, ry, C(rmp, 5 if ry == y_in - 3 else 4))

        # Crisp arch rim contour + 2px recessed 3/4 dark barrel-vault soffit!
        if 38 <= y_in < 48:
            cv.p(x, y_in, C("stone", 0))
        if 39 <= y_in + 1 < 48:
            vault_c = C("ink", 0) if x < 34 else C("ibushi", 1)
            cv.p(x, y_in + 1, vault_c)
        if 40 <= y_in + 2 < 48 and x in (16, 17, 46, 47):
            cv.p(x, y_in + 2, C("ink", 0))

        # Guarantee clean transparent creek water opening below the vault!
        for clear_y in range(y_in + 2, 48):
            if 18 <= x <= 45 and 0 <= clear_y < 48:
                cv.p(x, clear_y, TRANSPARENT)

    # Crown keystone top accent extending up to stringcourse (x = 30..33, y = 37..40)
    cv.hline(30, 33, 37, C("stone", 0))
    for ky in (38, 39, 40):
        cv.p(29, ky, C("stone", 1))
        cv.p(30, ky, C("stone", 6 if ky == 38 else 5))
        cv.p(31, ky, C("kinari", 5 if ky == 38 else 4))
        cv.p(32, ky, C("stone", 5 if ky == 38 else 4))
        cv.p(33, ky, C("stone", 3))
        cv.p(34, ky, C("stone", 0))

    # 3) Low Mossy South Stone Parapet (x = 2..61, y = 29..37)
    for x in range(2, 62):
        cy = min(2, _bridge_camber(x))
        yt = 29 + cy
        # North inner curb edge against walkable deck
        cv.p(x, yt, C("stone", 1))
        # 3/4 sunlit flat coping capstones (3px deep: yt+1 .. yt+3)
        is_joint = (x in (12, 17, 29, 34, 47, 52))
        cv.p(x, yt + 1, C("stone", 2 if is_joint else 6))
        cv.p(x, yt + 2, C("concrete", 2 if is_joint else 5))
        cv.p(x, yt + 3, C("stone", 1 if is_joint else 4))
        # Exterior south parapet face (yt+4 .. yt+6) + projecting stringcourse ledge (yt+7)
        cv.p(x, yt + 4, C("stone", 1))
        vj = ((x + 2) % 6 == 0)
        cv.p(x, yt + 5, C("stone", 1 if vj else 4))
        cv.p(x, yt + 6, C("ibushi", 1 if vj else 3))
        # Projecting drip-ledge stringcourse + shadow line
        cv.p(x, yt + 7, C("stone", 5 if not vj else 3))
        cv.p(x, yt + 8, C("stone", 0))

    # Four matching south stone parapet bollards/piers
    for px in (2, 19, 39, 56):
        p_cy = min(2, _bridge_camber(px + 2))
        _draw_parapet_pier(cv, px, 27 + p_cy, 10)

    # ========================================================================
    # D. Moss Cushions & Crevice Flora on Parapets & Abutments
    # ========================================================================
    # North parapet moss cushions
    _draw_moss_pad(cv, 10, 7, 3, 2, seed=311)
    _draw_moss_pad(cv, 27, 6, 3, 2, seed=313)
    _draw_moss_pad(cv, 50, 7, 3, 2, seed=317)
    # South parapet & bank abutment moss cushions
    _draw_moss_pad(cv, 12, 32, 3, 2, seed=331)
    _draw_moss_pad(cv, 46, 32, 3, 2, seed=337)
    _draw_moss_pad(cv, 8, 42, 3, 2, seed=347)
    _draw_moss_pad(cv, 55, 42, 3, 2, seed=349)

    # Subtle crevice moss ticks along north curb of walkable deck (keeping middle clean!)
    for mx, my in ((9, 16), (26, 15), (49, 16), (13, 29), (45, 29)):
        cv.p(mx, my, C("moss", 3))
        cv.p(mx + 1, my, C("moss", 4))

    return cv


METADATA_V09 = [
    {
        "id": "fm-f18-fence-drystone-h",
        "name": "돌담 목초지 울타리(가로)",
        "type": "structure",
        "w": 3,
        "h": 2,
        "tags": [
            "farm-valley",
            "structure",
            "fence",
            "wall",
            "drystone",
            "pasture",
            "moss",
            "horizontal",
        ],
        "description": "넓은 3/4 시점 납작 강돌 머릿돌(capstones) 상판과 정교하게 맞물려 쌓은 무모르타르 자연석 남측 입면, 폭신한 이끼 군락과 남향 접지 그림자를 갖춘 가로형 시골 목초지 돌담 울타리.",
    },
    {
        "id": "fm-f18-fence-drystone-v",
        "name": "돌담 목초지 울타리(세로)",
        "type": "structure",
        "w": 1,
        "h": 3,
        "tags": [
            "farm-valley",
            "structure",
            "fence",
            "wall",
            "drystone",
            "pasture",
            "moss",
            "vertical",
        ],
        "description": "연속으로 이어지는 3/4 상단 강돌 머릿돌과 결속 기둥돌, 음영진 동측 호박돌 측면과 동향 투영 그림자 및 이끼 패드를 갖춘 세로형 시골 목초지 돌담 울타리.",
    },
    {
        "id": "fm-f18-fence-rose-arch-gate",
        "name": "장미 덩굴 나무 아치문",
        "type": "structure",
        "w": 3,
        "h": 3,
        "tags": [
            "farm-valley",
            "structure",
            "fence",
            "gate",
            "arch",
            "pergola",
            "rose",
            "garden",
        ],
        "description": "3/4 상단 서까래가 드러나는 순백 회칠 격자 퍼걸러 아치 위로 분홍·진홍 덩굴장미가 풍성하게 피어나고 중앙 보행 통로가 시원하게 열려 있는 정원 장미 덩굴 아치문.",
    },
    {
        "id": "fm-f18-fence-white-picket-h",
        "name": "하얀 피켓 정원 울타리",
        "type": "structure",
        "w": 3,
        "h": 1,
        "tags": [
            "farm-valley",
            "structure",
            "fence",
            "picket",
            "white",
            "garden",
            "horizontal",
        ],
        "description": "3/4 사각 기둥 캡 상판과 뾰족한 창끝 베벨을 살린 크림·순백 피켓 살대, 풀밭이 비치는 가로 레일 간격과 잔디선 접지 그림자를 갖춘 가로형 하얀 피켓 정원 울타리.",
    },
    {
        "id": "fm-f18-fence-white-picket-gate",
        "name": "하얀 피켓 정원 대문",
        "type": "structure",
        "w": 2,
        "h": 2,
        "tags": [
            "farm-valley",
            "structure",
            "fence",
            "gate",
            "picket",
            "lantern",
            "brass",
            "garden",
        ],
        "description": "몰딩된 3/4 사각 캡이 얹힌 한 쌍의 하얀 문기둥과 우측 기둥 위의 따뜻한 불빛이 감도는 황동 코치 랜턴 피니얼, 황동 빗장 걸쇠가 채워진 아치형 양개 피켓 정원 대문.",
    },
    {
        "id": "fm-f18-str-stone-creek-bridge-h",
        "name": "시골 돌무지 아치 다리(가로)",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "farm-valley",
            "structure",
            "bridge",
            "stone-bridge",
            "arch",
            "cobblestone",
            "creek",
            "horizontal",
        ],
        "description": "상·하단 행(0·2행)의 이끼 낀 낮은 돌 난간과 볼라드 기둥, 보행 가능한 중앙 행(1행)의 판석 포도, 그리고 하부 개울물이 비치는 쐐기돌(keystone) 홍예 석조 아치를 갖춘 가로형 시골 돌무지 아치 다리.",
    },
]

BUILDERS = [
    ("fm-f18-fence-drystone-h.png", build_fence_drystone_h, (48, 32)),
    ("fm-f18-fence-drystone-v.png", build_fence_drystone_v, (16, 48)),
    ("fm-f18-fence-rose-arch-gate.png", build_fence_rose_arch_gate, (48, 48)),
    ("fm-f18-fence-white-picket-h.png", build_fence_white_picket_h, (48, 16)),
    ("fm-f18-fence-white-picket-gate.png", build_fence_white_picket_gate, (32, 32)),
    ("fm-f18-str-stone-creek-bridge-h.png", build_stone_creek_bridge_h, (64, 48)),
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
        help="Destination path for meta_v09.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v09_farm_fences_bridges_") as tmp_str:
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
                f"black={rep.pure_black_pixels} adj_dl={rep.adj_oklab_dl:.2f}"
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
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V09, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V09)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
