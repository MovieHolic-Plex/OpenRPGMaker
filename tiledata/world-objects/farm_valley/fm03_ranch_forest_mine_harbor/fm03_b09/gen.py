#!/usr/bin/env python3
"""1-Pass generator for farm_valley / fm03_ranch_forest_mine_harbor / fm03_b09 (10 items).

Theme: 천문 언덕·풍경 전망대·시골 공원 (Stardew Valley / Harvest Moon vibe)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, pure_black=0)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


RAMPS = _load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    seq = RAMPS[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(seq):
        idx = len(seq) - 1
    return seq[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px_grid: list[list[RGBA]] = [[CLEAR] * w for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_grid[y][x] = col

    def under_px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px_grid[y][x][3] == 0:
            self.px_grid[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_grid[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def under_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.under_px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def under_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.under_px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            sy = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i]))
                xb = int(math.floor(xs[i + 1]))
                self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: list[RGBA] = [col for row in self.px_grid for col in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ---------------------------------------------------------------------------
# 1. fm-w03-obs-scope.png — 32x32 (2x2, Class A)
#    언덕 전망대 동전 투입 쌍안 망원경
# ---------------------------------------------------------------------------
def draw_scope() -> Canvas:
    cv = Canvas(32, 32)

    # Bottom-right drop shadow
    cv.under_ellipse(18.0, 27.2, 8.2, 2.2, c("asphalt", 1))
    cv.under_ellipse(16.0, 26.5, 6.8, 2.0, c("pavement", 0))

    # Octagonal stone plinth base (x=8..23, y=21..28) with 4px 3/4 top face
    cv.hline(10, 21, 21, c("stone", 0))
    cv.hline(9, 22, 22, c("stone", 5))
    cv.hline(16, 22, 22, c("stone", 4))
    cv.px(8, 22, c("stone", 0))
    cv.px(23, 22, c("stone", 0))

    cv.hline(9, 16, 23, c("stone", 6))
    cv.hline(17, 22, 23, c("stone", 4))
    cv.px(8, 23, c("stone", 0))
    cv.px(23, 23, c("stone", 0))

    # Front lip bevel at y=24
    cv.hline(9, 15, 24, c("stone", 6))
    cv.hline(16, 22, 24, c("stone", 5))
    cv.px(8, 24, c("stone", 0))
    cv.px(23, 24, c("stone", 0))

    # Vertical stone plinth front face (y=25..27)
    for y in range(25, 28):
        cv.px(8, y, c("stone", 0))
        cv.px(9, y, c("stone", 2))
        cv.hline(10, 13, y, c("stone", 4))
        cv.hline(14, 18, y, c("stone", 3))
        cv.hline(19, 21, y, c("stone", 2))
        cv.px(22, y, c("stone", 1))
        cv.px(23, y, c("stone", 0))
    cv.vline(15, 25, 27, c("stone", 2))  # masonry seam
    cv.px(8, 27, CLEAR)
    cv.px(23, 27, CLEAR)
    cv.px(9, 27, c("stone", 0))
    cv.px(22, 27, c("stone", 0))
    cv.hline(10, 21, 28, c("stone", 0))
    # Subtle moss tuft at plinth corner
    cv.px(20, 27, c("moss", 2))
    cv.px(21, 26, c("moss", 3))

    # Cast-iron flange & anchor bolts on stone top (x=11..20, y=21..23)
    cv.hline(12, 19, 21, c("steel", 1))
    cv.hline(11, 20, 22, c("steel", 3))
    cv.hline(12, 19, 23, c("steel", 2))
    for bx in (12, 19):
        cv.px(bx, 22, c("steel", 6))

    # Stout brushed-steel pedestal post (x=13..18, y=12..22)
    for y in range(12, 23):
        cv.px(13, y, c("steel", 0))
        cv.px(14, y, c("steel", 5))
        cv.px(15, y, c("steel", 6))
        cv.px(16, y, c("steel", 4))
        cv.px(17, y, c("steel", 2))
        cv.px(18, y, c("steel", 0))
    cv.hline(14, 17, 13, c("steel", 2))  # collar shadow

    # Coin mechanism box on front-right of post (x=14..21, y=15..21)
    cv.rect(14, 15, 21, 21, c("steel", 0))
    # 3px 3/4 top cap (y=15..17)
    cv.hline(15, 20, 15, c("steel", 0))
    cv.hline(15, 18, 16, c("steel", 6))
    cv.hline(19, 20, 16, c("steel", 5))
    cv.hline(15, 20, 17, c("white", 5))
    # Front face (y=18..20)
    cv.rect(15, 18, 20, 20, c("steel", 3))
    cv.vline(15, 18, 20, c("steel", 4))
    cv.px(16, 18, c("cha", 6))   # brass coin plate
    cv.px(17, 18, c("cha", 5))
    cv.px(18, 18, c("kuro", 0))  # coin slot
    cv.px(16, 19, c("red", 4))   # coin return button
    cv.hline(18, 19, 20, c("kuro", 1))  # coin return chute

    # U-Yoke swivel cradle (x=10..21, y=10..13)
    cv.hline(11, 20, 12, c("steel", 2))
    cv.hline(12, 19, 13, c("steel", 1))
    cv.vline(11, 10, 12, c("steel", 4))
    cv.vline(10, 10, 12, c("steel", 0))
    cv.vline(20, 10, 12, c("steel", 2))
    cv.vline(21, 10, 12, c("steel", 0))
    # Brass tension wheel on right yoke arm
    cv.px(21, 11, c("cha", 6))
    cv.px(22, 11, c("cha", 4))

    # Twin Binocular Scenic Viewer Head (x=4..26, y=3..11)
    # 5px+ deep 3/4 brushed-metal top housing (y=4..8) + twin barrels
    cv.hline(8, 22, 3, c("steel", 0))
    # Far/left barrel top (y=4..5)
    cv.hline(7, 22, 4, c("steel", 5))
    cv.hline(9, 17, 4, c("white", 6))  # bright top-left sheen
    cv.hline(7, 23, 5, c("steel", 4))
    # Central recessed bridge (y=6)
    cv.hline(8, 23, 6, c("steel", 2))
    # Near/front barrel top (y=7..8)
    cv.hline(6, 23, 7, c("white", 5))
    cv.hline(8, 16, 7, c("white", 6))
    cv.hline(6, 23, 8, c("steel", 5))
    # Front barrel vertical curvature & bottom shadow (y=9..10)
    cv.hline(6, 23, 9, c("steel", 3))
    cv.hline(7, 22, 10, c("steel", 1))
    cv.hline(8, 21, 11, c("steel", 0))

    # Central brass focus knob on bridge (x=14..17, y=4..6)
    cv.rect(14, 5, 16, 6, c("cha", 5))
    cv.hline(14, 15, 4, c("cha", 7))
    cv.px(16, 4, c("cha", 5))

    # Twin objective lens hoods on left/front (x=4..8, y=4..10)
    # Back lens hood
    cv.rect(5, 4, 7, 7, c("kuro", 1))
    cv.px(5, 5, c("glass", 3))
    cv.px(6, 5, c("glass", 6))
    cv.px(5, 6, c("glass", 2))
    cv.px(6, 6, c("glass", 4))
    # Front lens hood
    cv.rect(4, 7, 7, 10, c("kuro", 1))
    cv.px(5, 8, c("white", 6))
    cv.px(6, 8, c("glass", 5))
    cv.px(5, 9, c("glass", 4))
    cv.px(6, 9, c("glass", 2))

    # Twin rubberized eyepiece cups on viewer end (x=23..26, y=4..9)
    cv.rect(23, 4, 25, 6, c("kuro", 1))
    cv.px(24, 5, c("kuro", 3))
    cv.rect(23, 7, 26, 9, c("kuro", 1))
    cv.px(24, 8, c("kuro", 3))
    cv.px(25, 8, c("glass", 4))

    # Dual aiming handles curving down on viewer side (x=22..26, y=10..13)
    cv.line(22, 10, 21, 13, c("steel", 3))
    cv.px(21, 13, c("kuro", 1))
    cv.line(25, 10, 25, 13, c("steel", 4))
    cv.px(26, 11, c("steel", 1))
    cv.px(25, 13, c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 2. fm-w03-obs-bench.png — 48x32 (3x2, Class A)
#    전망대 통나무 파노라마 벤치 (Strict 3/4 rectangular top + front, NO trapezoid)
# ---------------------------------------------------------------------------
def draw_bench() -> Canvas:
    cv = Canvas(48, 32)

    # Opaque ground shadow offset bottom-right
    cv.under_rect(6, 26, 45, 29, c("asphalt", 1))
    cv.under_rect(5, 27, 46, 28, c("asphalt", 1))

    # Three stout notched log stump legs (x=6..11, 21..26, 36..41, y=22..28)
    for lx in (6, 21, 36):
        # Flat stone pad under stump
        cv.hline(lx, lx + 5, 28, c("stone", 0))
        cv.hline(lx, lx + 5, 27, c("stone", 3))
        cv.px(lx, 27, c("stone", 1))
        cv.px(lx + 1, 27, c("stone", 5))
        cv.px(lx + 5, 27, c("stone", 1))
        # Bark stump cylinder (y=22..26)
        for y in range(22, 27):
            cv.px(lx, y, c("darkwood", 1))
            cv.px(lx + 1, y, c("wood", 4))
            cv.px(lx + 2, y, c("cedar", 4))
            cv.px(lx + 3, y, c("wood", 3))
            cv.px(lx + 4, y, c("wood", 2))
            cv.px(lx + 5, y, c("darkwood", 0))
        # Bark furrow lines
        cv.vline(lx + 2, 24, 26, c("wood", 2))
        cv.px(lx + 4, 26, c("moss", 3))

    # Three vertical rear timber supports connecting seat to backrest (y=12..15)
    for px0 in (7, 22, 37):
        for y in range(12, 15):
            cv.px(px0, y, c("darkwood", 1))
            cv.px(px0 + 1, y, c("wood", 4))
            cv.px(px0 + 2, y, c("wood", 2))
            cv.px(px0 + 3, y, c("darkwood", 1))

    # Split-log backrest rail (x=4..43, y=4..13) — parallel edges, vertical ends!
    cv.hline(5, 42, 4, c("darkwood", 1))
    # 4px deep 3/4 rounded bark/heartwood top face (y=5..8)
    cv.hline(5, 42, 5, c("wood", 4))
    cv.hline(6, 28, 5, c("cedar", 4))
    cv.hline(5, 42, 6, c("cha", 6))
    cv.hline(7, 26, 6, c("cha", 7))
    cv.hline(5, 42, 7, c("cha", 6))
    for gx in (12, 13, 25, 26, 34, 35):
        cv.px(gx, 7, c("cedar", 5))
    # Crisp 1px front bevel highlight at y=8
    cv.hline(5, 35, 8, c("cha", 7))
    cv.hline(36, 42, 8, c("cha", 6))

    # Front vertical face of backrest (y=9..12)
    cv.hline(5, 42, 9, c("cha", 5))
    cv.hline(5, 42, 10, c("cha", 4))
    cv.hline(5, 42, 11, c("wood", 4))
    cv.hline(5, 42, 12, c("wood", 2))  # rough bark lower rim
    cv.hline(5, 42, 13, c("darkwood", 1))
    # Woodgrain ripples & knots on backrest front
    for kx in (14, 30):
        cv.hline(kx, kx + 3, 10, c("wood", 3))
        cv.px(kx + 1, 9, c("cha", 6))
    # Wrought-iron strap brackets on backrest
    for bx in (8, 23, 38):
        cv.vline(bx, 9, 12, c("steel", 1))
        cv.vline(bx + 1, 9, 12, c("steel", 3))
        cv.px(bx, 10, c("steel", 5))

    # Vertical end-grain log caps on backrest ends (x=4..5 and x=42..43)
    cv.vline(4, 5, 12, c("darkwood", 1))
    cv.vline(43, 5, 12, c("darkwood", 1))
    cv.vline(5, 6, 11, c("cedar", 5))
    cv.px(5, 9, c("wood", 3))
    cv.vline(42, 6, 11, c("wood", 3))
    cv.px(42, 8, c("cedar", 4))

    # Deep Split-Log Seat Slab (x=3..44, y=14..23) — 6px deep parallel 3/4 top!
    cv.hline(4, 43, 14, c("darkwood", 1))
    # Back half-log plank (y=15..16)
    cv.hline(4, 43, 15, c("cha", 5))
    for px0 in (7, 22, 37):  # subtle post cast shadow
        cv.hline(px0, px0 + 4, 15, c("wood", 3))
    cv.hline(4, 43, 16, c("cha", 6))
    for gx in range(8, 40, 7):
        cv.hline(gx, gx + 2, 16, c("cedar", 5))
    # Center split-plank seam at y=17
    cv.hline(4, 43, 17, c("wood", 2))
    # Front half-log plank (y=18..20)
    cv.hline(4, 43, 18, c("cha", 6))
    cv.hline(6, 30, 18, c("cha", 7))
    cv.hline(4, 43, 19, c("cha", 6))
    for gx in (11, 20, 29, 36):
        cv.hline(gx, gx + 2, 19, c("cha", 5))
    # Crisp 1px front lip highlight at y=20
    cv.hline(4, 34, 20, c("cha", 7))
    cv.hline(35, 43, 20, c("cha", 6))

    # Front vertical thickness & bark underside (y=21..23)
    cv.hline(4, 43, 21, c("cha", 4))
    for gx in range(7, 42, 6):
        cv.hline(gx, gx + 1, 21, c("wood", 3))
    cv.hline(4, 43, 22, c("wood", 2))
    for bx in range(5, 43, 3):
        cv.px(bx, 22, c("wood", 1))
    cv.hline(4, 43, 23, c("darkwood", 1))

    # Vertical outer end-caps of seat (x=3..4 and x=43..44)
    cv.vline(3, 15, 22, c("darkwood", 1))
    cv.vline(44, 15, 22, c("darkwood", 1))
    cv.vline(4, 16, 21, c("cedar", 5))
    cv.px(4, 19, c("wood", 3))
    cv.vline(43, 16, 21, c("wood", 3))
    cv.px(43, 18, c("cedar", 4))

    # Charming fallen autumn maple leaf detail on right seat corner
    cv.px(38, 18, c("aka", 5))
    cv.px(39, 18, c("aka", 6))
    cv.px(39, 19, c("maple", 4))

    return cv


# ---------------------------------------------------------------------------
# 3. fm-w03-obs-map.png — 48x32 (3x2, Class A)
#    전망대 마을 전경 지붕 안내 지도판
# ---------------------------------------------------------------------------
def draw_map() -> Canvas:
    cv = Canvas(48, 32)

    # Bottom-right drop shadow
    cv.under_rect(7, 27, 44, 30, c("asphalt", 1))
    cv.under_rect(6, 28, 45, 29, c("asphalt", 1))

    # Lower horizontal timber tie-beam between posts (x=11..36, y=24..26)
    cv.hline(11, 36, 24, c("cha", 5))
    cv.hline(11, 36, 25, c("wood", 3))
    cv.hline(11, 36, 26, c("darkwood", 1))

    # Two stout timber posts & river-stone collars (x=7..11, 36..40)
    for px0 in (7, 36):
        for y in range(12, 25):
            cv.px(px0, y, c("darkwood", 1))
            cv.px(px0 + 1, y, c("cha", 5))
            cv.px(px0 + 2, y, c("wood", 4))
            cv.px(px0 + 3, y, c("wood", 2))
            cv.px(px0 + 4, y, c("darkwood", 1))
        # River-stone plinth base (x=px0-1 .. px0+5, y=24..29)
        sx0, sx1 = px0 - 1, px0 + 5
        cv.hline(sx0 + 1, sx1 - 1, 24, c("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, 25, c("stone", 5))
        cv.px(sx0 + 1, 25, c("stone", 6))
        cv.px(sx0, 25, c("stone", 0))
        cv.px(sx1, 25, c("stone", 0))
        for y in range(26, 29):
            cv.px(sx0, y, c("stone", 0))
            cv.px(sx0 + 1, y, c("stone", 4))
            cv.hline(sx0 + 2, sx0 + 3, y, c("stone", 3))
            cv.hline(sx0 + 4, sx1 - 1, y, c("stone", 2))
            cv.px(sx1, y, c("stone", 0))
        cv.vline(sx0 + 3, 26, 28, c("stone", 1))
        cv.hline(sx0 + 1, sx1 - 1, 29, c("stone", 0))
        cv.px(sx1 - 1, 28, c("moss", 3))
        cv.px(sx1 - 2, 28, c("moss", 4))

    # Angled Timber Trail Map Plaque (x=8..39, y=12..23)
    cv.rect(8, 12, 39, 22, c("darkwood", 1))
    cv.rect(9, 13, 38, 20, c("wood", 4))
    cv.hline(9, 38, 13, c("wood", 2))  # inner shadow under roof

    # Illustrated Valley Panorama Map Canvas (x=10..30, y=14..20)
    cv.rect(10, 14, 30, 20, c("straw", 5))
    cv.hline(10, 30, 14, c("yellow", 5))
    # Green hills & pine ridges across top of map
    cv.hline(10, 30, 14, c("foliage", 5))
    cv.hline(11, 18, 15, c("green", 4))
    cv.hline(22, 29, 15, c("foliage", 4))
    cv.hline(10, 15, 16, c("green", 3))
    cv.hline(25, 30, 16, c("moss", 4))
    # Winding blue river from upper-center to lower-right
    for rx, ry in ((19, 14), (19, 15), (18, 16), (18, 17), (19, 17), (20, 18), (22, 19), (23, 20), (24, 20)):
        cv.px(rx, ry, c("blue", 4))
    cv.px(19, 16, c("blue", 5))
    cv.px(21, 18, c("blue", 5))
    # Tiny village roofs & white hilltop gazebo icon
    cv.px(24, 16, c("red", 4))
    cv.px(25, 16, c("red", 3))
    cv.px(24, 17, c("straw", 4))
    cv.px(12, 15, c("white", 6))  # hilltop gazebo icon
    # Dotted hiking trail & bright red "YOU ARE HERE" marker
    for tx, ty in ((13, 17), (15, 18), (17, 19), (20, 19)):
        cv.px(tx, ty, c("aka", 4))
    cv.px(15, 18, c("red", 4))
    cv.px(14, 18, c("white", 6))

    # Divider & Map Legend Column (x=31..37, y=14..20)
    cv.vline(31, 14, 20, c("wood", 3))
    cv.rect(32, 14, 37, 20, c("kinari", 5))
    cv.hline(33, 36, 15, c("blue", 3))   # header bar
    cv.px(33, 17, c("red", 4))
    cv.hline(35, 36, 17, c("wood", 3))
    cv.px(33, 19, c("green", 4))
    cv.hline(35, 36, 19, c("wood", 3))

    # Protruding 2px front reading ledge (x=7..40, y=21..23)
    cv.px(7, 21, c("darkwood", 1))
    cv.px(40, 21, c("darkwood", 1))
    cv.hline(8, 34, 21, c("cha", 7))
    cv.hline(35, 39, 21, c("cha", 6))
    cv.px(7, 22, c("darkwood", 1))
    cv.px(40, 22, c("darkwood", 1))
    cv.hline(8, 39, 22, c("cha", 4))
    cv.hline(8, 39, 23, c("darkwood", 1))

    # Cedar Shingle Shelter Roof (x=3..44, y=2..13) — 8px deep 3/4 shingle slope!
    cv.hline(4, 43, 2, c("darkwood", 1))
    # Ridge beam cap (y=3..4)
    cv.hline(4, 32, 3, c("cha", 7))
    cv.hline(33, 43, 3, c("cha", 6))
    cv.hline(4, 43, 4, c("cha", 5))

    # Three overlapped cedar shingle courses (y=5..10)
    courses = [
        (5, 6, 0),
        (7, 8, 2),
        (9, 10, 1),
    ]
    for y_top, y_bot, phase in courses:
        for x in range(4, 44):
            sun = x < 28
            base_top = c("cha", 6) if sun else c("cha", 5)
            base_bot = c("cha", 5) if sun else c("cha", 4)
            if (x + phase) % 4 == 0:
                cv.px(x, y_top, c("wood", 3))
                cv.px(x, y_bot, c("wood", 2))
            else:
                cv.px(x, y_top, base_top)
                cv.px(x, y_bot, base_bot)
        # Subtle course shadow step
        for x in range(4, 44):
            if (x + phase) % 4 != 0 and y_bot < 10:
                cv.px(x, y_bot, c("aka", 5) if x < 24 else c("cha", 4))

    # Sunlit left-top highlight flecks & cozy green roof moss patch on right
    cv.hline(5, 15, 5, c("cha", 7))
    for mx, my in ((37, 8), (38, 8), (39, 9), (40, 9), (41, 9), (38, 10), (39, 10)):
        cv.px(mx, my, c("moss", 4) if my == 8 else c("moss", 3))

    # Crisp cedar eave trim (y=11) & deep overhang fascia shadow (y=12..13)
    cv.hline(4, 33, 11, c("cha", 7))
    cv.hline(34, 43, 11, c("cha", 5))
    cv.hline(4, 43, 12, c("wood", 2))
    cv.hline(5, 42, 13, c("darkwood", 1))
    # Vertical roof end trims (NO trapezoid)
    cv.vline(3, 3, 12, c("darkwood", 1))
    cv.vline(44, 3, 12, c("darkwood", 1))

    return cv


# ---------------------------------------------------------------------------
# 4. fm-w03-obs-rail.png — 64x32 (4x2, Class A)
#    전망대 통나무 안전 난간 (가로)
# ---------------------------------------------------------------------------
def draw_rail() -> Canvas:
    cv = Canvas(64, 32)

    # Ground shadow along cliff overlook edge
    cv.under_rect(3, 26, 61, 28, c("asphalt", 1))
    for px0 in (4, 21, 37, 54):
        cv.under_rect(px0 - 1, 26, px0 + 7, 29, c("asphalt", 1))

    # Upper Heavy Peeled-Log Guardrail (x=1..62, y=9..15)
    cv.hline(2, 61, 9, c("darkwood", 1))
    cv.hline(2, 61, 10, c("cedar", 6))
    cv.hline(2, 61, 11, c("cha", 6))
    cv.hline(2, 61, 12, c("cha", 5))
    cv.hline(2, 61, 13, c("wood", 4))
    cv.hline(2, 61, 14, c("wood", 2))
    cv.hline(2, 61, 15, c("darkwood", 1))
    # Weathered bark/grain checks along upper rail
    for gx in (12, 13, 16, 30, 46, 47, 50):
        cv.px(gx, 10, c("straw", 5))
        cv.px(gx + 1, 12, c("wood", 4))
        cv.px(gx, 14, c("wood", 1))
    # End-grain caps at x=1..2 and x=61..62
    cv.vline(1, 10, 14, c("darkwood", 1))
    cv.vline(62, 10, 14, c("darkwood", 1))
    cv.vline(2, 10, 14, c("cedar", 5))
    cv.px(2, 12, c("wood", 3))
    cv.vline(61, 10, 14, c("wood", 3))
    cv.px(61, 11, c("cedar", 4))

    # Lower Seasoned Log Rail (x=1..62, y=18..23)
    cv.hline(2, 61, 18, c("darkwood", 1))
    cv.hline(2, 61, 19, c("cedar", 5))
    cv.hline(2, 61, 20, c("cha", 5))
    cv.hline(2, 61, 21, c("wood", 3))
    cv.hline(2, 61, 22, c("wood", 1))
    cv.hline(2, 61, 23, c("darkwood", 1))
    cv.vline(1, 19, 22, c("darkwood", 1))
    cv.vline(62, 19, 22, c("darkwood", 1))
    cv.vline(2, 19, 22, c("cedar", 4))
    cv.vline(61, 19, 22, c("wood", 3))

    # Four Stout Bark-On Log Posts (x=4..9, 21..26, 37..42, 54..59, y=5..28)
    for px0 in (4, 21, 37, 54):
        # 4px deep 3/4 end-grain top cap (y=5..8)
        cv.hline(px0 + 1, px0 + 4, 5, c("darkwood", 1))
        cv.px(px0, 6, c("darkwood", 1))
        cv.px(px0 + 5, 6, c("darkwood", 1))
        cv.hline(px0 + 1, px0 + 4, 6, c("straw", 5))
        cv.px(px0 + 4, 6, c("cedar", 5))

        cv.px(px0, 7, c("darkwood", 1))
        cv.px(px0 + 5, 7, c("darkwood", 1))
        cv.hline(px0 + 1, px0 + 4, 7, c("cedar", 5))
        cv.px(px0 + 2, 7, c("wood", 4))  # heartwood pith ring

        cv.px(px0, 8, c("darkwood", 1))
        cv.px(px0 + 5, 8, c("darkwood", 1))
        cv.hline(px0 + 1, px0 + 3, 8, c("cedar", 6))
        cv.px(px0 + 4, 8, c("cha", 5))

        # Bark collar & vertical bark-on shaft (y=9..25)
        for y in range(9, 26):
            cv.px(px0, y, c("darkwood", 1))
            cv.px(px0 + 1, y, c("wood", 5))
            cv.px(px0 + 2, y, c("cedar", 4))
            cv.px(px0 + 3, y, c("wood", 3))
            cv.px(px0 + 4, y, c("wood", 2))
            cv.px(px0 + 5, y, c("darkwood", 0))
            if (y + px0) % 3 == 0:
                cv.px(px0 + 2, y, c("wood", 4))
                cv.px(px0 + 3, y, c("wood", 1))
        cv.hline(px0 + 1, px0 + 4, 9, c("wood", 2))

        # Cast rail shadows just to the right of each post
        if px0 + 7 < 62:
            for ry in (10, 11, 12):
                cv.px(px0 + 6, ry, c("wood", 4))
            for ry in (19, 20):
                cv.px(px0 + 6, ry, c("wood", 4))

        # Wrought-iron strap brackets & silver bolt heads on post joints
        for jy in (11, 20):
            cv.hline(px0 + 1, px0 + 4, jy, c("steel", 2))
            cv.px(px0 + 1, jy, c("steel", 4))
            cv.px(px0 + 2, jy, c("steel", 6))
            cv.hline(px0 + 1, px0 + 4, jy + 1, c("steel", 1))

        # Rugged cliff-edge stone collar footing (y=24..28)
        sx0, sx1 = px0 - 1, px0 + 6
        cv.hline(sx0 + 1, sx1 - 1, 24, c("stone", 4))
        cv.px(sx0 + 1, 24, c("stone", 5))
        for y in range(25, 28):
            cv.px(sx0, y, c("stone", 0))
            cv.px(sx0 + 1, y, c("stone", 4))
            cv.hline(sx0 + 2, sx0 + 3, y, c("stone", 3))
            cv.hline(sx0 + 4, sx1 - 1, y, c("stone", 2))
            cv.px(sx1, y, c("stone", 0))
        cv.vline(sx0 + 3, 25, 27, c("stone", 1))
        cv.hline(sx0 + 1, sx1 - 1, 28, c("stone", 0))
        # Weathered moss tufts on stone footing
        cv.px(sx0 + 1, 27, c("moss", 3))
        cv.px(sx0 + 2, 26, c("moss", 4))

    # Small brass scenic vista emblem plaque centered on middle span (x=29..34, y=10..14)
    cv.rect(29, 10, 34, 14, c("wood", 1))
    cv.rect(30, 11, 33, 13, c("cha", 6))
    cv.px(30, 11, c("cha", 7))
    cv.hline(31, 32, 12, c("green", 3))  # mountain vista icon

    return cv


# ---------------------------------------------------------------------------
# 5. fm-w03-obs-kite.png — 32x32 (2x2, Class A)
#    언덕 잔디밭 알록달록 연·바람개비
# ---------------------------------------------------------------------------
def draw_kite() -> Canvas:
    cv = Canvas(32, 32)

    # Bottom-right drop shadows under wooden spool crate & resting diamond kite
    cv.under_rect(4, 24, 16, 27, c("asphalt", 1))
    cv.under_ellipse(21.5, 22.5, 7.2, 3.8, c("asphalt", 1))

    # Rustic Wooden Kite-Reel & Pinwheel Crate (x=3..15, y=14..25) — Class A 5px top!
    cv.rect(3, 14, 15, 25, c("darkwood", 1))
    # 5px deep 3/4 rectangular top rim & open tray (y=14..18)
    cv.hline(4, 14, 14, c("darkwood", 1))
    cv.hline(4, 14, 15, c("cha", 6))
    cv.rect(5, 15, 13, 17, c("wood", 1))  # tray interior recess
    cv.vline(4, 15, 18, c("cha", 7))
    cv.vline(14, 15, 18, c("cha", 5))
    # Grassy turf pocket on left of tray + wound white kite-string spool on right
    cv.rect(5, 15, 7, 17, c("foliage", 3))
    cv.px(6, 15, c("green", 4))
    # Kite-string spool (x=8..13, y=15..17)
    cv.vline(8, 15, 17, c("cha", 5))
    cv.vline(13, 15, 17, c("cha", 4))
    cv.rect(9, 15, 12, 17, c("white", 5))
    cv.hline(9, 12, 15, c("white", 6))
    cv.hline(9, 12, 17, c("coolwhite", 3))
    # Crisp front top rim at y=18
    cv.hline(4, 11, 18, c("cha", 7))
    cv.hline(12, 14, 18, c("cha", 6))

    # Front vertical slatted crate face (y=19..24)
    cv.rect(4, 19, 14, 24, c("cha", 4))
    cv.hline(4, 14, 19, c("cha", 5))
    cv.hline(4, 14, 22, c("wood", 2))  # slat seam
    cv.vline(4, 19, 24, c("cha", 6))   # left corner batten highlight
    cv.vline(14, 19, 24, c("wood", 3))  # right corner batten
    cv.px(5, 20, c("steel", 3))
    cv.px(13, 20, c("steel", 2))
    cv.px(5, 23, c("steel", 3))
    cv.px(13, 23, c("steel", 2))
    # Grass tuft tucked at crate base
    cv.px(3, 25, c("foliage", 2))
    cv.px(4, 25, c("green", 4))
    cv.px(5, 26, c("foliage", 4))

    # Pinwheel wooden dowel sticks rising from crate
    cv.vline(6, 7, 16, c("cha", 6))
    cv.vline(7, 8, 16, c("wood", 2))
    cv.vline(13, 9, 15, c("cha", 6))

    # Pinwheel 2 (back-right, center=(13, 8))
    # Top-left pink vane
    cv.rect(10, 5, 12, 7, c("pink", 4))
    cv.px(10, 5, c("pink", 5))
    cv.px(12, 7, c("pink", 2))
    # Top-right yellow vane
    cv.rect(14, 5, 16, 7, c("yellow", 5))
    cv.px(14, 6, c("cha", 6))
    # Bottom-right teal vane
    cv.rect(14, 9, 16, 11, c("teal", 4))
    cv.px(16, 10, c("teal", 5))
    cv.px(14, 9, c("teal", 2))
    # Bottom-left orange vane
    cv.rect(10, 9, 12, 11, c("aka", 6))
    cv.px(11, 11, c("aka", 4))
    cv.px(13, 8, c("white", 6))  # hub

    # Pinwheel 1 (hero front-left, center=(6, 6), radius ~5px)
    # Top-left bright red curved vane
    for px_xy in ((2, 2), (3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (5, 3), (3, 4), (4, 4), (5, 4), (5, 5)):
        cv.px(px_xy[0], px_xy[1], c("red", 4))
    cv.hline(2, 4, 2, c("red", 5))
    cv.px(5, 4, c("red", 2))
    cv.px(4, 5, c("red", 2))
    # Top-right sunny yellow curved vane
    for px_xy in ((7, 2), (8, 2), (9, 2), (7, 3), (8, 3), (9, 3), (10, 3), (7, 4), (8, 4), (9, 4), (7, 5)):
        cv.px(px_xy[0], px_xy[1], c("yellow", 5))
    cv.hline(8, 10, 3, c("cha", 7))
    cv.px(7, 4, c("cha", 5))
    cv.px(8, 5, c("cha", 5))
    # Bottom-right sky blue curved vane
    for px_xy in ((7, 7), (7, 8), (8, 8), (9, 8), (10, 8), (7, 9), (8, 9), (9, 9), (10, 9), (8, 10), (9, 10)):
        cv.px(px_xy[0], px_xy[1], c("blue", 4))
    cv.hline(8, 10, 8, c("blue", 5))
    cv.px(7, 8, c("blue", 2))
    # Bottom-left spring green curved vane
    for px_xy in ((5, 7), (2, 8), (3, 8), (4, 8), (5, 8), (2, 9), (3, 9), (4, 9), (5, 9), (3, 10), (4, 10)):
        cv.px(px_xy[0], px_xy[1], c("green", 4))
    cv.hline(2, 4, 8, c("green", 5))
    cv.px(5, 8, c("green", 2))
    # Crisp pearl hub at (6, 6)
    cv.px(6, 6, c("white", 6))
    cv.px(6, 5, c("steel", 3))
    cv.px(6, 7, c("steel", 2))

    # Resting Foreshortened 3/4 Diamond Kite (center=(21, 17), rx=8, ry=6)
    cx, cy = 21, 17
    for y in range(11, 24):
        dy = abs(y - cy)
        half_w = int(round((6 - dy) * 8.0 / 6.0))
        if half_w < 0:
            continue
        x0, x1 = cx - half_w, cx + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or dy == 6:
                cv.px(x, y, c("navy", 1))
            elif x == cx or y == cy:
                cv.px(x, y, c("straw", 5))  # bamboo cross-spars
            elif x < cx and y < cy:
                cv.px(x, y, c("red", 5) if (x + y) < 33 else c("red", 4))
            elif x > cx and y < cy:
                cv.px(x, y, c("yellow", 5) if y < 15 else c("cha", 6))
            elif x < cx and y > cy:
                cv.px(x, y, c("blue", 5) if x < 18 else c("blue", 4))
            else:
                cv.px(x, y, c("green", 4) if y < 20 else c("green", 3))
    cv.px(cx, cy, c("white", 6))  # center knot

    # White bridle string from kite center to spool
    cv.line(11, 16, 17, 15, c("white", 5))
    cv.line(17, 15, 20, 16, c("white", 4))

    # Curving kite ribbon tail with colorful bows (y=23..29)
    for tx, ty in ((21, 24), (22, 25), (23, 26), (22, 27), (20, 28), (21, 29), (23, 29), (25, 29), (27, 28)):
        cv.px(tx, ty, c("kinari", 4))
    # Bow 1 (red) at (23, 25)
    cv.px(22, 24, c("red", 5))
    cv.px(23, 25, c("white", 6))
    cv.px(24, 26, c("red", 4))
    # Bow 2 (blue) at (19, 28)
    cv.px(18, 27, c("blue", 5))
    cv.px(19, 28, c("white", 6))
    cv.px(20, 29, c("blue", 4))
    # Bow 3 (yellow) at (27, 28)
    cv.px(26, 27, c("yellow", 5))
    cv.px(27, 28, c("cha", 7))
    cv.px(28, 29, c("cha", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. fm-w03-obs-camp.png — 32x32 (2x2, Class A)
#    별보기 언덕 휴대용 천체 망원경 (beside thermos and plaid blanket)
# ---------------------------------------------------------------------------
def draw_camp() -> Canvas:
    cv = Canvas(32, 32)

    # Bottom-right drop shadow under blanket
    cv.under_rect(4, 27, 29, 29, c("asphalt", 1))

    # Thick Quilted Plaid Stargazing Blanket (x=2..28, y=17..28)
    cv.rect(3, 18, 27, 28, c("navy", 0))
    # Woven navy & berry-red tartan surface (x=7..26, y=19..26)
    for y in range(19, 27):
        for x in range(7, 27):
            rx = (x - 7) % 5
            ry = (y - 19) % 4
            if rx in (2, 3) and ry in (1, 2):
                col = c("red", 4)
            elif rx in (2, 3) or ry in (1, 2):
                col = c("red", 2) if (rx + ry) % 2 == 0 else c("navy", 3)
            elif rx == 0 or ry == 0:
                col = c("blue", 3)
            else:
                col = c("navy", 2)
            cv.px(x, y, col)
    # Plump rolled wool bolster pillow along left edge (x=2..7, y=17..26)
    cv.rect(2, 17, 7, 26, c("navy", 0))
    for y in range(18, 26):
        stripe = (y % 4) in (1, 2)
        cv.px(3, y, c("red", 4) if stripe else c("navy", 4))
        cv.px(4, y, c("red", 5) if stripe else c("blue", 4))
        cv.px(5, y, c("red", 3) if stripe else c("navy", 3))
        cv.px(6, y, c("red", 2) if stripe else c("navy", 2))
    # 2px thick folded front blanket edge (y=27..28) & cream fringe tassels on right (x=28)
    for x in range(4, 27):
        cv.px(x, 27, c("red", 2) if (x % 5) in (1, 2) else c("navy", 1))
        cv.px(x, 28, c("navy", 0))
    for y in range(20, 27, 2):
        cv.px(28, y, c("kinari", 5))
        cv.px(28, y + 1, c("straw", 3))

    # Ash-Oak Wooden Tripod (x=7..21, y=12..26) with clear 3/4 leg depth offset
    # Contact shadows on blanket
    for sx, sy in ((8, 25), (14, 21), (20, 26)):
        cv.px(sx, sy, c("navy", 0))
        cv.px(sx + 1, sy, c("navy", 0))
    # Rear leg (shorter & darker, y=13..20)
    cv.vline(14, 13, 20, c("wood", 2))
    cv.px(14, 20, c("kuro", 1))
    # Accessory spreader tray (x=11..17, y=18..19)
    cv.hline(11, 17, 18, c("steel", 4))
    cv.hline(12, 16, 19, c("steel", 2))
    cv.px(14, 17, c("white", 6))  # spare eyepiece on tray
    # Front-left leg (13, 13) -> (7, 25)
    cv.line(13, 13, 7, 24, c("cha", 6))
    cv.line(13, 14, 8, 24, c("wood", 3))
    cv.px(7, 25, c("kuro", 1))
    # Front-right leg (15, 13) -> (20, 25)
    cv.line(15, 13, 20, 25, c("cha", 5))
    cv.line(14, 14, 19, 25, c("wood", 2))
    cv.px(20, 25, c("kuro", 1))

    # Alt-azimuth mount head (x=12..16, y=10..13)
    cv.rect(12, 10, 16, 13, c("kuro", 1))
    cv.rect(13, 11, 15, 12, c("kuro", 3))
    cv.px(16, 11, c("cha", 7))  # brass slow-motion knob

    # White Refractor Telescope Tube (angled lower-left (7, 10) to upper-right (24, 4))
    # 5px-thick 3/4 cylindrical optical tube
    for dx in range(0, 17):
        x = 7 + dx
        yc = int(round(10.0 - dx * 6.0 / 16.0))
        cv.px(x, yc - 2, c("tile", 0))         # top outline
        cv.px(x, yc - 1, c("white", 6))        # bright specular top face
        cv.px(x, yc, c("white", 5))            # broad white 3/4 top/upper cylinder
        cv.px(x, yc + 1, c("coolwhite", 3))    # cylinder mid-tone
        cv.px(x, yc + 2, c("coolwhite", 1))    # cylinder lower shadow
        cv.px(x, yc + 3, c("kuro", 1))         # bottom outline

    # Mounting ring clamp around middle of tube (x=13..15)
    for rx, ry in ((14, 6), (14, 7), (14, 8), (14, 9)):
        cv.px(rx, ry, c("kuro", 2))
    cv.px(14, 6, c("steel", 5))

    # Dew Shield & Deep Sapphire Objective Lens at upper-right (x=21..26, y=2..8)
    cv.vline(21, 2, 7, c("kuro", 2))  # black trim ring
    for y in range(2, 8):
        for x in range(22, 26):
            if y == 2 or y == 7 or x == 25:
                cv.px(x, y, c("kuro", 1))
            elif y == 3:
                cv.px(x, y, c("white", 6))
            elif y == 4:
                cv.px(x, y, c("white", 5))
            else:
                cv.px(x, y, c("coolwhite", 3))
    # Angled 3/4 objective lens opening (x=24..25, y=3..6)
    cv.px(24, 3, c("white", 6))
    cv.px(25, 3, c("glass", 5))
    cv.px(24, 4, c("glass", 6))
    cv.px(25, 4, c("glass", 4))
    cv.px(24, 5, c("glass", 3))
    cv.px(25, 5, c("glass", 2))
    cv.px(25, 6, c("kuro", 1))

    # Mini Finder Scope on top (x=10..15, y=3..5)
    cv.px(11, 6, c("kuro", 2))
    cv.px(14, 5, c("kuro", 2))
    cv.line(10, 5, 15, 3, c("white", 6))
    cv.line(10, 6, 15, 4, c("coolwhite", 2))
    cv.px(10, 5, c("kuro", 1))
    cv.px(15, 3, c("glass", 5))

    # Focuser & 90-degree Star Diagonal Eyepiece at lower-left (x=4..8, y=7..12)
    cv.rect(6, 9, 8, 12, c("kuro", 1))
    cv.px(7, 12, c("steel", 6))  # silver focus wheel
    cv.rect(5, 7, 6, 10, c("kuro", 2))
    cv.px(5, 7, c("glass", 5))   # eyepiece lens

    # Red Stainless Thermos & Warm Cocoa Mug on right corner of blanket (x=19..26, y=17..25)
    # Thermos (x=23..26, y=17..25)
    cv.hline(24, 25, 17, c("white", 6))   # silver cup-lid top cap
    cv.hline(23, 26, 18, c("steel", 5))
    cv.px(23, 18, c("steel", 6))
    for y in range(19, 25):
        cv.px(23, y, c("red", 5))
        cv.px(24, y, c("red", 4))
        cv.px(25, y, c("red", 2))
        cv.px(26, y, c("red", 0))
    cv.hline(23, 26, 25, c("red", 0))
    # Tiny cream enamel mug (x=18..21, y=22..25)
    cv.rect(18, 22, 20, 25, c("cream", 1))
    cv.px(19, 22, c("wood", 2))   # hot cocoa inside
    cv.hline(18, 20, 23, c("cream", 6))
    cv.hline(18, 20, 24, c("cream", 4))
    cv.px(21, 23, c("cream", 5))  # mug handle

    return cv


# ---------------------------------------------------------------------------
# 7. fm-w03-obs-gazebo.png — 64x64 (4x4, Class A)
#    언덕 위 팔각 백색 목조 전망 정자 (green shingle cupola roof)
# ---------------------------------------------------------------------------
def draw_gazebo() -> Canvas:
    cv = Canvas(64, 64)

    # 1. Ground drop shadow (bottom-right)
    cv.under_poly(
        [(10, 50), (19, 45), (50, 45), (61, 51), (61, 56), (50, 61), (19, 61), (10, 56)],
        c("asphalt", 1),
    ) if hasattr(cv, "under_poly") else None
    cv.under_ellipse(35.0, 54.0, 26.0, 7.5, c("asphalt", 1))
    cv.under_rect(23, 57, 43, 62, c("asphalt", 1))

    # 2. Octagonal Raised Wooden Deck & Fieldstone Foundation (x=6..57, y=38..58)
    deck_pts = [
        (16, 38), (47, 38),
        (57, 43), (57, 48),
        (47, 53), (16, 53),
        (6, 48), (6, 43),
    ]
    cv.poly(deck_pts, c("floorwood", 4))

    # Horizontal deck plank seams, top-left warm lighting, and back interior shading
    for y in range(38, 54):
        for x in range(6, 58):
            if cv.get(x, y)[3] == 0:
                continue
            if y < 42:
                col = c("floorwood", 2)
            elif (y - 38) % 3 == 0:
                col = c("floorwood", 2)
            elif y >= 47 and 18 <= x <= 44:
                col = c("cha", 6) if (x + y) % 7 != 0 else c("floorwood", 5)
            else:
                col = c("floorwood", 4) if x < 42 else c("floorwood", 3)
            cv.px(x, y, col)

    # Front octagonal deck edge y(x) for x in 6..57
    def front_deck_y(x: int) -> int:
        if x < 16:
            return 48 + (x - 6) // 2
        if x > 47:
            return 53 - (x - 47) // 2
        return 53

    # White deck fascia trim + 4px river-stone foundation wall below front octagon
    for x in range(6, 58):
        fy = front_deck_y(x)
        trim_col = c("white", 5) if x < 38 else c("coolwhite", 3)
        cv.px(x, fy, trim_col)
        for dy in range(1, 5):
            y = fy + dy
            if dy == 4:
                cv.px(x, y, c("stone", 0))
            else:
                mortar = ((x + dy * 2) % 5 == 0) or (dy == 2 and x % 3 == 0)
                if mortar:
                    cv.px(x, y, c("stone", 1))
                elif x < 16:
                    cv.px(x, y, c("stone", 5) if dy == 1 else c("stone", 4))
                elif x <= 47:
                    cv.px(x, y, c("stone", 4) if dy == 1 else c("stone", 3))
                else:
                    cv.px(x, y, c("stone", 2))
        # Moss tufts on stone foundation
        if x in (10, 11, 18, 19, 44, 45, 51, 52):
            cv.px(x, fy + 3, c("moss", 3))
            if x % 2 == 0:
                cv.px(x, fy + 2, c("moss", 4))
    cv.vline(6, 43, 52, c("stone", 0))
    cv.vline(57, 43, 52, c("stone", 0))

    # 3. Rear Interior Posts & Shaded Back Balustrade (drawn before foreground for true 3D depth)
    # Rear balustrade top rail (y=34) & lower rail (y=38) across x=18..45
    cv.hline(18, 45, 34, c("coolwhite", 4))
    cv.hline(18, 45, 35, c("coolwhite", 2))
    cv.hline(18, 45, 38, c("coolwhite", 2))
    for bx in range(20, 45, 3):
        cv.vline(bx, 35, 37, c("coolwhite", 3))
    # Angled back-left & back-right railings
    for dx in range(0, 8):
        lx = 8 + dx
        rx = 55 - dx
        ry = 38 - dx // 2
        cv.px(lx, ry, c("coolwhite", 4))
        cv.px(rx, ry, c("coolwhite", 2))
        if dx % 2 == 1:
            cv.vline(lx, ry + 1, ry + 3, c("coolwhite", 3))
            cv.vline(rx, ry + 1, ry + 3, c("coolwhite", 2))
    # Rear octagonal posts (x=16..18 and x=45..47, y=25..39)
    for px0 in (16, 45):
        for y in range(25, 40):
            cv.px(px0, y, c("coolwhite", 0))
            cv.px(px0 + 1, y, c("coolwhite", 3))
            cv.px(px0 + 2, y, c("coolwhite", 1))

    # 4. Foreground Balustrade Railings (flanking open entrance x=25..38)
    # Front-left straight railing (x=18..23, y=45..52) & front-right (x=40..45, y=45..52)
    for rx0, rx1, sun in ((18, 23, True), (40, 45, False)):
        cv.hline(rx0, rx1, 45, c("coolwhite", 0))
        cv.hline(rx0, rx1, 46, c("white", 6) if sun else c("white", 5))
        cv.hline(rx0, rx1, 47, c("white", 4) if sun else c("coolwhite", 3))
        cv.hline(rx0, rx1, 51, c("white", 4) if sun else c("coolwhite", 3))
        cv.hline(rx0, rx1, 52, c("coolwhite", 1))
        for bx in range(rx0 + 1, rx1, 2):
            cv.vline(bx, 48, 50, c("white", 5) if sun else c("coolwhite", 3))

    # Angled front-left railing (x=9..14) & front-right railing (x=49..54)
    for x in range(9, 15):
        by = front_deck_y(x)
        ry = by - 7
        cv.px(x, ry - 1, c("coolwhite", 0))
        cv.px(x, ry, c("white", 6))
        cv.px(x, ry + 1, c("white", 4))
        cv.px(x, by - 2, c("white", 4))
        if x % 2 == 1:
            cv.vline(x, ry + 2, by - 3, c("white", 5))
    for x in range(49, 55):
        by = front_deck_y(x)
        ry = by - 7
        cv.px(x, ry - 1, c("coolwhite", 0))
        cv.px(x, ry, c("white", 4))
        cv.px(x, ry + 1, c("coolwhite", 2))
        cv.px(x, by - 2, c("coolwhite", 3))
        if x % 2 == 0:
            cv.vline(x, ry + 2, by - 3, c("coolwhite", 3))

    # 5. Six Foreground & Side White Timber Columns
    def draw_white_post(px0: int, w: int, y_top: int, y_bot: int, bright: bool) -> None:
        for y in range(y_top, y_bot + 1):
            cv.px(px0, y, c("coolwhite", 0))
            cv.px(px0 + w - 1, y, c("coolwhite", 0))
            if w == 4:
                cv.px(px0 + 1, y, c("white", 6) if bright else c("white", 5))
                cv.px(px0 + 2, y, c("white", 4) if bright else c("coolwhite", 3))
            else:
                cv.px(px0 + 1, y, c("white", 5) if bright else c("coolwhite", 3))
        # Base plinth molding
        cv.hline(px0, px0 + w - 1, y_bot, c("coolwhite", 1))
        cv.hline(px0 + 1, px0 + w - 2, y_bot - 1, c("white", 6) if bright else c("white", 4))

    draw_white_post(6, 3, 22, 48, True)     # far-left post
    draw_white_post(55, 3, 22, 48, False)   # far-right post
    draw_white_post(15, 4, 24, 53, True)    # front-left corner post
    draw_white_post(45, 4, 24, 53, False)   # front-right corner post
    draw_white_post(23, 3, 24, 53, True)    # entrance left post
    draw_white_post(38, 3, 24, 53, False)   # entrance right post

    # Decorative Victorian/country gingerbread corbel arches under eaves (y=25..29)
    # Entrance archway spandrels (x=26..37)
    cv.hline(26, 37, 25, c("white", 5))
    cv.hline(26, 29, 26, c("white", 6))
    cv.hline(34, 37, 26, c("white", 4))
    cv.hline(26, 28, 27, c("white", 4))
    cv.hline(35, 37, 27, c("coolwhite", 3))
    cv.px(26, 28, c("white", 5))
    cv.px(37, 28, c("coolwhite", 3))
    # Side bay brackets (x=19..22 and x=41..44)
    for sx0, sx1 in ((19, 22), (41, 44)):
        cv.hline(sx0, sx1, 25, c("white", 5))
        cv.px(sx0, 26, c("white", 6))
        cv.px(sx1, 26, c("coolwhite", 3))
        cv.px(sx0, 27, c("white", 4))
        cv.px(sx1, 27, c("coolwhite", 2))

    # 6. Welcoming Front Cedar Entrance Steps & Low White Newel Posts (x=22..41, y=50..61)
    steps = [
        (53, 55, c("cha", 6), c("floorwood", 3)),
        (56, 58, c("cha", 6), c("wood", 3)),
        (59, 61, c("cha", 7), c("wood", 2)),
    ]
    for y_tread, y_riser, col_tread, col_riser in steps:
        cv.rect(25, y_tread, 38, y_tread + 1, col_tread)
        cv.hline(25, 32, y_tread, c("cha", 7))
        cv.hline(25, 38, y_riser, col_riser)
    cv.hline(24, 39, 61, c("darkwood", 1))
    # Low white stair newel posts with ball finials (x=22..24 and x=39..41)
    for nx, bright in ((22, True), (39, False)):
        for y in range(51, 61):
            cv.px(nx, y, c("coolwhite", 0))
            cv.px(nx + 1, y, c("white", 6) if bright else c("white", 5))
            cv.px(nx + 2, y, c("coolwhite", 2))
        cv.px(nx + 1, 49, c("white", 6))  # finial ball
        cv.hline(nx, nx + 2, 50, c("white", 5))
        cv.hline(nx, nx + 2, 61, c("coolwhite", 0))

    # 7. Broad 3/4 Octagonal Green Shingle Roof (x=2..61, y=9..25) — 16px tall!
    # Four distinct facets radiating from cupola base (x=25..38, y=10)
    left_facet = [(25, 10), (28, 11), (15, 23), (3, 19)]
    center_facet = [(28, 11), (35, 11), (48, 23), (15, 23)]
    right_facet = [(35, 11), (38, 10), (60, 19), (48, 23)]

    cv.poly(left_facet, c("green", 4))
    cv.poly(center_facet, c("foliage", 4))
    cv.poly(right_facet, c("foliage", 2))

    # Scalloped overlapping shingle texture across each facet
    for y in range(10, 24):
        course = (y - 10) % 3
        phase = ((y - 10) // 3) * 2
        for x in range(2, 62):
            cur = cv.get(x, y)
            if cur[3] == 0:
                continue
            # Determine facet
            hip_l = 28.0 - (y - 11) * 13.0 / 12.0
            hip_r = 35.0 + (y - 11) * 13.0 / 12.0
            is_gap = ((x + phase) % 4 == 0)
            if x < hip_l:
                # Sunlit left facet
                if course == 2:
                    col = c("green", 3) if not is_gap else c("foliage", 2)
                elif y < 16:
                    col = c("green", 5) if not is_gap else c("green", 3)
                else:
                    col = c("foliage", 5) if not is_gap else c("green", 3)
            elif x <= hip_r:
                # Broad center front facet
                sun_bias = x < 32
                if course == 2:
                    col = c("foliage", 3) if sun_bias else c("foliage", 2)
                elif is_gap:
                    col = c("foliage", 2)
                else:
                    col = c("foliage", 5) if (sun_bias and y < 17) else c("foliage", 4)
            else:
                # Shaded cool pine right facet
                if course == 2 or is_gap:
                    col = c("foliage", 1)
                else:
                    col = c("midori", 3) if y < 16 else c("foliage", 2)
            cv.px(x, y, col)

    # Crisp roof outlines & hip ridge highlights
    cv.line(25, 10, 3, 19, c("foliage", 0))
    cv.line(38, 10, 60, 19, c("foliage", 0))
    cv.line(28, 11, 15, 23, c("foliage", 6))   # sunlit left hip ridge
    cv.line(35, 11, 48, 23, c("midori", 5))    # right hip ridge

    # Crisp 2px white-painted octagonal eave fascia trim + 1px dark eave shadow
    def draw_eave_segment(x0: int, y0: int, x1: int, y1: int, hi: RGBA, lo: RGBA) -> None:
        steps_n = max(abs(x1 - x0), 1)
        for i in range(steps_n + 1):
            x = x0 + int(round(i * (x1 - x0) / steps_n))
            y = y0 + int(round(i * (y1 - y0) / steps_n))
            cv.px(x, y, c("foliage", 0))
            cv.px(x, y + 1, hi)
            cv.px(x, y + 2, lo)
            cv.px(x, y + 3, c("darkwood", 1))

    draw_eave_segment(3, 19, 15, 23, c("white", 6), c("white", 4))
    draw_eave_segment(15, 23, 48, 23, c("white", 6), c("coolwhite", 3))
    draw_eave_segment(48, 23, 60, 19, c("white", 4), c("coolwhite", 2))
    cv.vline(2, 19, 21, c("coolwhite", 0))
    cv.vline(61, 19, 21, c("coolwhite", 0))

    # 8. Octagonal White Cupola Turret & Green Shingle Cap + Brass Weathervane (x=23..40, y=1..12)
    # White louvered cupola base (x=25..38, y=8..11)
    cv.rect(25, 8, 38, 11, c("coolwhite", 0))
    cv.rect(26, 9, 28, 11, c("white", 6))
    cv.rect(29, 9, 34, 11, c("white", 5))
    cv.rect(35, 9, 37, 11, c("coolwhite", 3))
    # Dark green louver slats inside cupola windows
    for lx in (27, 30, 33, 36):
        cv.vline(lx, 9, 10, c("foliage", 1))
    cv.hline(25, 38, 12, c("coolwhite", 2))

    # Miniature pitched green shingle cupola roof (x=23..40, y=4..8)
    cv.poly([(31, 4), (32, 4), (40, 8), (23, 8)], c("foliage", 4))
    cv.poly([(31, 4), (28, 8), (23, 8)], c("green", 5))
    cv.poly([(32, 4), (40, 8), (35, 8)], c("foliage", 2))
    cv.line(31, 4, 23, 8, c("foliage", 0))
    cv.line(32, 4, 40, 8, c("foliage", 0))
    cv.hline(23, 40, 8, c("white", 6))  # cupola white eave molding
    cv.hline(34, 40, 8, c("coolwhite", 3))

    # Golden brass finial spire & tiny weathervane (x=29..34, y=1..4)
    cv.vline(31, 1, 4, c("cha", 7))
    cv.vline(32, 2, 4, c("cha", 5))
    cv.hline(29, 34, 2, c("cha", 6))
    cv.px(29, 2, c("yellow", 5))  # sunlit arrow tip

    return cv


# ---------------------------------------------------------------------------
# 8. fm-w03-obs-sundl.png — 32x32 (2x2, Class A)
#    공원 화단 황동 해시계 석조 받침
# ---------------------------------------------------------------------------
def draw_sundl() -> Canvas:
    cv = Canvas(32, 32)

    # Bottom-right drop shadow
    cv.under_ellipse(18.0, 27.2, 8.2, 2.2, c("asphalt", 1))

    # Carved Stepped Stone Plinth Base (x=7..24, y=21..28)
    cv.hline(9, 22, 21, c("stone", 0))
    cv.hline(8, 23, 22, c("stone", 5))
    cv.hline(8, 15, 22, c("stone", 6))
    cv.px(7, 22, c("stone", 0))
    cv.px(24, 22, c("stone", 0))
    # Crisp 3/4 step front bevel at y=23
    cv.hline(8, 16, 23, c("stone", 6))
    cv.hline(17, 23, 23, c("stone", 4))
    cv.px(7, 23, c("stone", 0))
    cv.px(24, 23, c("stone", 0))

    # Front vertical masonry face of base (y=24..27)
    for y in range(24, 28):
        cv.px(7, y, c("stone", 0))
        cv.hline(8, 11, y, c("stone", 4))
        cv.hline(12, 16, y, c("stone", 3))
        cv.hline(17, 21, y, c("stone", 2))
        cv.hline(22, 23, y, c("stone", 1))
        cv.px(24, y, c("stone", 0))
    cv.vline(14, 24, 27, c("stone", 2))
    cv.hline(8, 23, 28, c("stone", 0))

    # Velvety green moss creeping up base + tiny flowerbed buds at corners
    for mx, my in ((18, 26), (19, 25), (19, 26), (20, 26), (20, 27), (21, 27), (9, 27), (10, 27)):
        cv.px(mx, my, c("moss", 4) if my == 25 else c("moss", 3))
    # Left flowerbed tuft
    cv.px(5, 26, c("foliage", 3))
    cv.px(6, 27, c("green", 4))
    cv.px(6, 25, c("yellow", 5))
    # Right flowerbed tuft
    cv.px(25, 27, c("foliage", 3))
    cv.px(26, 27, c("green", 3))
    cv.px(25, 26, c("pink", 5))

    # Classical Waisted Fluted Stone Baluster Pillar (x=9..22, y=13..21)
    # Lower torus molding (y=20..21)
    cv.hline(9, 22, 21, c("stone", 2))
    cv.hline(10, 15, 21, c("stone", 4))
    cv.hline(9, 22, 20, c("stone", 3))
    cv.hline(10, 15, 20, c("stone", 5))
    cv.px(9, 20, c("stone", 0))
    cv.px(22, 20, c("stone", 0))

    # Fluted column shaft (x=10..21, y=14..19)
    shaft_tones = [
        c("stone", 0), c("stone", 5), c("stone", 6), c("stone", 4),
        c("stone", 5), c("stone", 3), c("stone", 4), c("stone", 2),
        c("stone", 3), c("stone", 2), c("stone", 1), c("stone", 0),
    ]
    for y in range(14, 20):
        for i, col in enumerate(shaft_tones):
            cv.px(10 + i, y, col)
    # Moss patch clinging to shaded right flutes
    cv.px(17, 17, c("moss", 4))
    cv.px(18, 17, c("moss", 3))
    cv.px(18, 18, c("moss", 2))
    cv.px(19, 18, c("moss", 3))

    # Upper necking shadow under overhanging stone capital (y=13)
    cv.hline(9, 22, 13, c("stone", 1))
    cv.px(9, 13, c("stone", 0))
    cv.px(22, 13, c("stone", 0))

    # Stone Capital Table (x=7..24, y=5..12) — 6px deep 3/4 top surface (y=5..10)!
    cv.hline(9, 22, 4, c("stone", 0))
    for y in range(5, 11):
        cv.px(7, y, c("stone", 0))
        cv.px(24, y, c("stone", 0))
        for x in range(8, 24):
            cv.px(x, y, c("stone", 5) if x < 17 else c("stone", 4))
    cv.px(7, 5, CLEAR)
    cv.px(24, 5, CLEAR)
    cv.px(8, 5, c("stone", 0))
    cv.px(23, 5, c("stone", 0))
    # Crisp 1px front bevel highlight at y=10
    cv.hline(8, 17, 10, c("stone", 6))
    cv.hline(18, 23, 10, c("stone", 4))
    # Carved 2px front stone cornice (y=11..12)
    cv.px(7, 11, c("stone", 0))
    cv.px(24, 11, c("stone", 0))
    cv.hline(8, 15, 11, c("stone", 4))
    cv.hline(16, 23, 11, c("stone", 2))
    cv.px(21, 11, c("moss", 3))  # moss on capital corner
    cv.px(22, 10, c("moss", 4))
    cv.hline(8, 23, 12, c("stone", 0))

    # Patinated Bronze & Verdigris Elliptical Sundial Plate (x=9..22, y=5..9)
    cv.ellipse(15.5, 7.2, 6.2, 2.5, c("cha", 4))
    cv.ellipse(15.5, 7.2, 5.0, 1.8, c("cha", 5))
    # Sunlit bronze bezel highlights & verdigris teal patina flecks
    cv.hline(11, 16, 9, c("cha", 7))
    cv.px(10, 7, c("cha", 6))
    cv.px(11, 6, c("teal", 4))   # verdigris patina
    cv.px(20, 8, c("teal", 3))
    cv.px(19, 6, c("moss", 3))
    # Radial hour ticks on dial
    for hx, hy in ((12, 7), (15, 6), (18, 6), (19, 8), (13, 8)):
        cv.px(hx, hy, c("yellow", 5) if hx < 16 else c("cha", 2))

    # Cast time-shadow line across bronze dial toward upper-right
    cv.line(15, 7, 20, 6, c("cha", 1))

    # Triangular Bronze Gnomon Fin rising from center (x=14..17, y=2..8)
    cv.poly([(15, 2), (14, 7), (17, 7)], c("cha", 6))
    cv.vline(15, 2, 7, c("cha", 7))
    cv.px(15, 2, c("yellow", 5))   # bright sunlit apex glint
    cv.line(16, 4, 17, 7, c("cha", 3))  # shaded gnomon thickness
    cv.px(16, 6, c("teal", 3))

    return cv


# ---------------------------------------------------------------------------
# 9. fm-w03-obs-stone.png — 32x32 (2x2, Class A)
#    마을 소원 비는 돌탑·작은 지장석
# ---------------------------------------------------------------------------
def draw_stone() -> Canvas:
    cv = Canvas(32, 32)

    # Bottom-right drop shadow
    cv.under_ellipse(17.5, 27.0, 11.0, 2.5, c("asphalt", 1))

    def draw_cobble(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: str,
        i_out: int,
        i_shd: int,
        i_mid: int,
        i_top: int,
        i_hi: int,
    ) -> None:
        """Render a 3/4 smooth river cobble with distinct top plane + dark base seam."""
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 > 1.0:
                    continue
                # Check if boundary pixel
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + ox - cx) / rx
                    eny = (y + oy - cy) / ry
                    if enx * enx + eny * eny > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    cv.px(x, y, c(ramp, i_out))
                elif ny < -0.22 and nx < 0.28:
                    cv.px(x, y, c(ramp, i_hi))   # top-left sunlit plane
                elif ny < 0.22:
                    cv.px(x, y, c(ramp, i_top))  # 3/4 upper top surface
                elif ny < 0.62 and nx < 0.45:
                    cv.px(x, y, c(ramp, i_mid))  # front belly
                else:
                    cv.px(x, y, c(ramp, i_shd))  # lower/right curvature

    # Wide flat foundation river boulder & anchor pebbles (y=20..28)
    draw_cobble(13.5, 23.8, 8.2, 3.8, "ibushi", 0, 2, 4, 5, 6)
    draw_cobble(6.5, 25.8, 2.8, 2.0, "soil", 0, 2, 3, 4, 5)
    draw_cobble(19.5, 26.2, 3.0, 1.9, "stone", 0, 2, 3, 5, 6)

    # Soft ridge moss tufts tucked into foundation crevices
    for mx, my in ((8, 26), (9, 25), (9, 26), (16, 26), (17, 25), (17, 26)):
        cv.px(mx, my, c("moss", 4) if my == 25 else c("moss", 3))

    # 5-Tier Balanced River-Stone Cairn (x=7..20, y=3..22)
    # Tier 1: wide grey river granite
    draw_cobble(13.5, 19.0, 6.4, 3.1, "stone", 0, 2, 3, 5, 6)
    # Tier 2: plump warm sandstone cobble (with braided red wish cord!)
    draw_cobble(13.8, 14.8, 5.2, 2.7, "cedar", 0, 2, 4, 5, 6)
    cv.hline(10, 17, 15, c("red", 4))
    cv.hline(10, 13, 15, c("red", 5))
    cv.px(14, 16, c("red", 5))  # wish cord knot & tassel
    cv.px(15, 16, c("red", 3))
    # Tier 3: blue-slate cobble offset slightly left
    draw_cobble(13.0, 11.2, 4.3, 2.3, "ibushi", 0, 2, 4, 6, 7)
    # Tier 4: pale river quartz stone offset slightly right
    draw_cobble(13.8, 8.0, 3.4, 1.9, "white", 0, 2, 4, 5, 6)
    # Tier 5: crowning balanced wish pebble
    draw_cobble(13.3, 5.3, 2.3, 1.5, "stone", 0, 2, 4, 5, 6)
    cv.px(13, 5, c("white", 6))

    # Miniature Roadside Wish Jizo / Marker Stone nestled on the right (x=20..27, y=15..27)
    # Body stone (x=20..27, y=20..27)
    draw_cobble(23.5, 23.5, 3.6, 3.5, "stone", 0, 2, 3, 4, 5)
    # Little red wish bib tied around neck (x=21..25, y=20..22)
    cv.hline(21, 25, 20, c("red", 4))
    cv.hline(22, 25, 21, c("red", 5))
    cv.px(23, 22, c("red", 4))
    cv.px(24, 22, c("red", 3))
    # Moss speck on jizo shoulder
    cv.px(25, 23, c("moss", 4))
    cv.px(26, 24, c("moss", 3))
    # Smooth round carved head (x=21..26, y=15..19)
    draw_cobble(23.5, 17.3, 2.9, 2.4, "stone", 0, 2, 4, 5, 6)
    # Serene closed eyes
    cv.px(22, 18, c("stone", 1))
    cv.px(24, 18, c("stone", 1))

    return cv


# ---------------------------------------------------------------------------
# 10. fm-w03-obs-daisy.png — 32x32 (2x2, Class C, decal=true)
#     언덕 초원 데이지·민들레 꽃무더기(바닥) — Walkable meadow decal
# ---------------------------------------------------------------------------
def draw_daisy() -> Canvas:
    cv = Canvas(32, 32)

    def leaf_patch(cx: float, cy: float, rx: float, ry: float, seed: int) -> None:
        """Organic low-profile meadow dandelion/clover rosette cluster."""
        x0 = int(math.floor(cx - rx - 2))
        x1 = int(math.ceil(cx + rx + 2))
        y0 = int(math.floor(cy - ry - 2))
        y1 = int(math.ceil(cy + ry + 2))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = x - cx
                dy = y - cy
                ang = math.atan2(dy, dx)
                lobe = 1.0 + 0.22 * math.cos(5.0 * ang + seed)
                d = math.hypot(dx / (rx * lobe), dy / (ry * lobe))
                if d > 1.0:
                    continue
                if d > 0.80:
                    cv.under_px(x, y, c("foliage", 2))
                elif (x + y + seed) % 3 == 0:
                    cv.px(x, y, c("green", 3) if dy < 0 else c("foliage", 3))
                elif dy < -0.5 and dx < 1.5:
                    cv.px(x, y, c("foliage", 4))
                else:
                    cv.px(x, y, c("lawn", 3))

    # Three natural interconnected meadow foliage clusters + two tiny side sprouts
    leaf_patch(11.0, 17.5, 7.2, 5.8, 1)
    leaf_patch(21.5, 10.0, 6.4, 4.8, 3)
    leaf_patch(22.0, 23.0, 5.8, 4.4, 5)
    leaf_patch(7.0, 5.5, 2.8, 2.2, 2)
    leaf_patch(5.5, 26.0, 2.6, 2.0, 4)

    # Extra jagged dandelion leaf tips in spring green
    for lx, ly in (
        (4, 15), (5, 14), (17, 19), (15, 10), (27, 8), (28, 11),
        (16, 25), (27, 22), (10, 12), (19, 17), (13, 24),
    ):
        cv.px(lx, ly, c("green", 4))
        cv.under_px(lx + 1, ly + 1, c("foliage", 2))

    def daisy_large(cx: int, cy: int) -> None:
        """Crisp 5x4 foreshortened 3/4 bright white meadow daisy."""
        # Soft leaf shadow cradle
        for sx, sy in ((cx, cy + 2), (cx + 1, cy + 2), (cx + 2, cy + 1)):
            cv.px(sx, sy, c("foliage", 2))
        # Outer white petals (top-left bright white[6], bottom-right coolwhite[4])
        for ox, oy in ((-1, -1), (0, -2), (1, -1), (-2, 0), (-1, 0)):
            cv.px(cx + ox, cy + oy, c("white", 6))
        for ox, oy in ((2, 0), (1, 0), (-1, 1), (0, 1), (1, 1)):
            cv.px(cx + ox, cy + oy, c("coolwhite", 4) if (ox + oy) > 1 else c("white", 5))
        # Golden pollen button center
        cv.px(cx, cy, c("cha", 7))
        cv.px(cx, cy - 1, c("yellow", 5))

    def daisy_small(cx: int, cy: int) -> None:
        """Crisp 3x3 cross meadow daisy."""
        cv.px(cx, cy - 1, c("white", 6))
        cv.px(cx - 1, cy, c("white", 6))
        cv.px(cx + 1, cy, c("white", 5))
        cv.px(cx, cy + 1, c("coolwhite", 4))
        cv.px(cx, cy, c("cha", 6))

    def dandelion_gold(cx: int, cy: int, big: bool = True) -> None:
        """Sunny layered yellow dandelion flower head."""
        if big:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)):
                col = c("yellow", 5) if (ox + oy) <= 0 else c("cha", 6)
                cv.px(cx + ox, cy + oy, col)
            cv.px(cx, cy, c("cha", 7))
            cv.px(cx + 1, cy + 1, c("cha", 5))
        else:
            cv.px(cx, cy - 1, c("yellow", 5))
            cv.px(cx - 1, cy, c("yellow", 5))
            cv.px(cx + 1, cy, c("cha", 6))
            cv.px(cx, cy + 1, c("cha", 5))
            cv.px(cx, cy, c("cha", 7))

    def puffball(cx: int, cy: int) -> None:
        """Delicate airy dandelion seed-clock puffball (binary alpha filigree)."""
        cv.px(cx, cy, c("white", 6))
        for ox, oy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cv.px(cx + ox, cy + oy, c("coolwhite", 4))
        for ox, oy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            cv.px(cx + ox, cy + oy, c("white", 5))

    # Scatter bright white daisies
    daisy_large(9, 15)
    daisy_large(21, 9)
    daisy_large(21, 22)
    daisy_small(6, 19)
    daisy_small(15, 21)
    daisy_small(7, 5)

    # Scatter sunny yellow dandelions
    dandelion_gold(14, 13, big=True)
    dandelion_gold(25, 11, big=True)
    dandelion_gold(11, 21, big=False)
    dandelion_gold(18, 12, big=False)
    dandelion_gold(25, 24, big=True)

    # Scatter 2 fluffy dandelion clock seed puffballs
    puffball(17, 7)
    puffball(5, 26)

    return cv


# ---------------------------------------------------------------------------
# Batch Orchestration & 5x2 Preview Sheet (4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, str, callable]] = [
    ("fm-w03-obs-scope.png", "32x32 Scenic Scope", draw_scope),
    ("fm-w03-obs-bench.png", "48x32 Log Bench", draw_bench),
    ("fm-w03-obs-map.png", "48x32 Trail Map", draw_map),
    ("fm-w03-obs-rail.png", "64x32 Timber Rail", draw_rail),
    ("fm-w03-obs-kite.png", "32x32 Kite & Pinwheels", draw_kite),
    ("fm-w03-obs-camp.png", "32x32 Stargaze Camp", draw_camp),
    ("fm-w03-obs-gazebo.png", "64x64 Hilltop Gazebo", draw_gazebo),
    ("fm-w03-obs-sundl.png", "32x32 Bronze Sundial", draw_sundl),
    ("fm-w03-obs-stone.png", "32x32 Wish Cairn", draw_stone),
    ("fm-w03-obs-daisy.png", "32x32 Meadow Daisies", draw_daisy),
]


def build_preview_4x(saved_paths: list[Path], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 304, 324
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 31, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(saved_paths):
        col_i, row_i = idx % cols, idx // cols
        x0, y0 = col_i * cell_w, row_i * cell_h
        # Card stage with subtle checkerboard
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(40, 46, 58, 255), outline=(74, 84, 104, 255))
        for cy in range(sy0 + 1, sy1, 16):
            for cx in range(sx0 + 1, sx1, 16):
                if ((cx - sx0) // 16 + (cy - sy0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 1), min(cy + 15, sy1 - 1)],
                        fill=(46, 53, 66, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 7), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(232, 238, 248, 255))

        # 4x NEAREST main render centered in cell
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x native inset box in top-right corner of cell stage
        ix0 = sx1 - w - 10
        iy0 = sy0 + 6
        draw.rectangle(
            [ix0 - 3, iy0 - 3, ix0 + w + 2, iy0 + h + 2],
            fill=(24, 28, 36, 255),
            outline=(110, 124, 148, 255),
        )
        sheet.alpha_composite(im, (ix0, iy0))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for fname, _desc, fn in ITEMS:
        cv = fn()
        out_p = PIECES_DIR / fname
        cv.save(out_p)
        saved.append(out_p)
        print(f"WROTE {out_p.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(saved, preview_path)
    print(f"WROTE {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
