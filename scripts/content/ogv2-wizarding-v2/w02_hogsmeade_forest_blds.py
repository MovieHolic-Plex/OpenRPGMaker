#!/usr/bin/env python3
"""OGv2 Wizarding v2 Worker WZ-W2 — Hogsmeade Shops, Forest Hut, Boathouse & Vehicles (1-Pass).

Generates 8 crisp 16px-grid 3/4 top-down `wizarding_world` RPG pixel-art sprites
strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(binary alpha 0/255, pv=0, av=0, pure_black=0, zero text/letters):
  1. wz-v2-bld-honeydukes.png        (96x96,   6x6, south entrance dx=2..3, dy=5)
  2. wz-v2-bld-three-broomsticks.png (112x112, 7x7, south entrance dx=3,    dy=6)
  3. wz-v2-bld-tome-scroll-shop.png  (80x96,   5x6, south entrance dx=2,    dy=5)
  4. wz-v2-bld-joke-shop.png         (80x96,   5x6, south entrance dx=2,    dy=5)
  5. wz-v2-bld-hagrid-hut.png        (80x80,   5x5, south entrance dx=2,    dy=4)
  6. wz-v2-bld-boathouse.png         (96x96,   6x6, south entrance dx=2..3, dy=5)
  7. wz-v2-prop-magic-boat.png       (32x48,   2x3)
  8. wz-v2-prop-thestral-carriage.png(80x48,   5x3)
"""
from __future__ import annotations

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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Hogsmeade & Wizarding Architectural Helpers
# ---------------------------------------------------------------------------


def draw_contact_shadow(
    cv: Canvas,
    x0: int,
    y_base: int,
    x1: int,
    right_ext: int = 2,
    y_top_right: int | None = None,
) -> None:
    """Opaque bottom-right contact shadow cast by top-left daylight."""
    c_deep = rc("ink", 0)
    c_edge = rc("kuro", 1)
    cv.hline(x0 + 1, x1 + right_ext - 1, y_base, c_deep)
    if y_base + 1 < cv.h:
        cv.hline(x0 + 2, x1 + right_ext, y_base + 1, c_edge)
    if y_top_right is not None:
        for y in range(y_top_right, y_base + 1):
            span = 1 if y < y_top_right + 10 else right_ext
            for dx in range(1, span + 1):
                cv.px(x1 + dx, y, c_deep if dx == 1 else c_edge)


def draw_ashlar_masonry(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "stone",
    course_h: int = 5,
    block_w: int = 8,
    seed: int = 31,
) -> None:
    """Dressed castle/Tudor stone masonry with top-left light and staggered mortar."""
    span_w = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        ry = y - y0
        row_i = ry // course_h
        in_r = ry % course_h
        stagger = (row_i % 2) * (block_w // 2)
        for x in range(x0, x1 + 1):
            rx = x - x0
            col_i = (rx + stagger) // block_w
            in_c = (rx + stagger) % block_w
            h = _hash2(col_i, row_i, seed)
            base = 4 if (x - x0) < span_w * 0.60 else 3
            if h < 48:
                base -= 1
            elif h > 208:
                base += 1
            if in_r == course_h - 1 or in_c == block_w - 1:
                idx = max(1, base - 2)
            elif in_r == 0 and in_c > 0 and h > 90:
                idx = min(6, base + 1)
            else:
                idx = max(1, min(5, base))
            cv.px(x, y, rc(ramp, idx))


def draw_slate_roof_slope(
    cv: Canvas,
    y0: int,
    y1: int,
    x_left_top: int,
    x_right_top: int,
    flare: int,
    *,
    ramp: str = "kawara",
    seed: int = 41,
    sag_mid: bool = False,
) -> None:
    """3/4 pitched slate roof slope with staggered courses and top-left sunlight."""
    span_y = max(1, y1 - y0)
    mid_x = (x_left_top + x_right_top) // 2
    for y in range(y0, y1 + 1):
        t = (y - y0) / span_y
        off = int(round(t * flare))
        lx = x_left_top - off
        rx = x_right_top + off
        for x in range(lx, rx + 1):
            sag = 1 if (sag_mid and abs(x - mid_x) < (rx - lx) // 4 and y <= y0 + 2) else 0
            ry = max(0, y + sag - y0)
            course = ry // 4
            in_c = ry % 4
            stag = (course % 2) * 3
            sh_x = (x + stag) % 6
            h = _hash2(x // 5, course, seed)
            sun = 1 if x < mid_x + 4 else 0
            if ry <= 1:
                c = rc(ramp, 5 if (x % 4 != 0 and ry == 0) else 3)
            elif in_c == 3 or sh_x == 5:
                c = rc(ramp, 1 + (1 if sun and h > 165 else 0))
            elif in_c == 0 and h > 85:
                c = rc(ramp, 5 if sun else 4)
            else:
                idx = (4 if sun else 3) + (1 if h > 215 else (-1 if h < 45 else 0))
                c = rc(ramp, idx)
            cv.px(x, y, c)
        cv.px(lx, y, rc("ink", 0))
        cv.px(rx, y, rc("ink", 0))


def draw_snow_eaves(cv: Canvas, x0: int, x1: int, y_eave: int, seed: int = 17) -> None:
    """Scalloped Hogsmeade snowdrift along roof eaves or ridge."""
    mid = (x0 + x1) // 2
    for x in range(x0, x1 + 1):
        h = _hash2(x // 3, y_eave, seed)
        thick = 2 + (1 if h > 110 else 0) + (1 if h > 205 else 0)
        sun = x < mid + 6
        for dy in range(thick):
            y = y_eave - thick + 1 + dy
            if dy == 0:
                c = rc("white", 6) if sun else rc("coolwhite", 5)
            elif dy == thick - 1:
                c = rc("coolwhite", 3 if not sun else 4)
            else:
                c = rc("white", 5) if sun else rc("coolwhite", 4)
            cv.px(x, y, c)
        # Occasional tiny glint icicle below eave
        if _hash2(x, y_eave + 3, seed + 5) > 232 and x0 + 3 < x < x1 - 3:
            cv.px(x, y_eave + 1, rc("glass", 6))
            if _hash2(x, y_eave + 7, seed + 9) > 160:
                cv.px(x, y_eave + 2, rc("coolwhite", 4))


def draw_snow_gable_verge(
    cv: Canvas,
    cx: int,
    y_peak: int,
    half_w: int,
    height: int,
    *,
    fill_ramp: str,
    fill_light: int,
    fill_dark: int,
    trim_c: Color,
    outline_c: Color,
    snow_top: bool = True,
) -> None:
    """Front-facing triangular gable dormer/cross-gable with optional snow-dusted vergeboards."""
    for dy in range(height + 1):
        y = y_peak + dy
        span = int(round((dy / max(1, height)) * half_w))
        lx, rx = cx - span, cx + span
        for x in range(lx, rx + 1):
            h = _hash2(x // 3, y // 3, 99)
            idx = fill_light if x <= cx else fill_dark
            if h < 45:
                idx = max(1, idx - 1)
            cv.px(x, y, rc(fill_ramp, idx))
        # Bargeboard trim
        cv.px(lx, y, outline_c)
        cv.px(rx, y, outline_c)
        if span >= 1:
            cv.px(lx + 1, y, trim_c)
            cv.px(rx - 1, y, trim_c)
        if snow_top and dy >= 1:
            cv.px(lx, y - 1, rc("white", 6))
            cv.px(lx + 1, y - 1, rc("coolwhite", 5))
            cv.px(rx, y - 1, rc("coolwhite", 5))
            cv.px(rx - 1, y - 1, rc("coolwhite", 4))
    if snow_top:
        cv.hline(cx - 1, cx + 1, y_peak - 1, rc("white", 6))


def draw_wall_lantern(cv: Canvas, cx: int, y_top: int, brass: bool = False) -> None:
    """Warm wrought-iron or brass wizard wall lantern."""
    frame_c = rc("yellow", 2) if brass else rc("kuro", 1)
    cap_c = rc("yellow", 4) if brass else rc("kuro", 2)
    cv.px(cx, y_top, rc("ink", 0))
    cv.hline(cx - 1, cx + 1, y_top + 1, cap_c)
    cv.rect(cx - 1, y_top + 2, cx + 1, y_top + 5, rc("orange", 4))
    cv.vline(cx - 1, y_top + 2, y_top + 5, frame_c)
    cv.vline(cx + 1, y_top + 2, y_top + 5, frame_c)
    cv.px(cx, y_top + 2, rc("white", 6))
    cv.px(cx, y_top + 3, rc("yellow", 5))
    cv.px(cx, y_top + 4, rc("yellow", 4))
    cv.px(cx, y_top + 6, frame_c)


def draw_chimney_smoke(cv: Canvas, x0: int, y_top: int, count: int = 4) -> None:
    """Crisp binary-alpha curling Hogsmeade woodsmoke puffs."""
    pts = [(0, -1, 1.2), (2, -3, 1.6), (4, -5, 1.4), (7, -6, 1.1)][:count]
    for i, (dx, dy, r) in enumerate(pts):
        cx, cy = x0 + dx, y_top + dy
        if cy >= 0:
            cv.disc(cx, cy, r, rc("coolwhite", 4 if i % 2 == 0 else 5))
            cv.px(int(cx - 0.5), int(cy - 0.5), rc("white", 6))


def draw_candy_jar(cv: Canvas, cx: int, y_bot: int, candy_ramp: str) -> None:
    """4x6 glowing glass sweet jar inside Honeydukes bay window."""
    cv.hline(cx - 1, cx + 1, y_bot - 4, rc("glass", 6))  # glass lid
    cv.rect(cx - 1, y_bot - 3, cx + 1, y_bot, rc(candy_ramp, 4))
    cv.px(cx - 1, y_bot - 3, rc("white", 6))
    cv.px(cx - 1, y_bot - 2, rc(candy_ramp, 5))
    cv.px(cx + 1, y_bot - 1, rc(candy_ramp, 2))
    cv.px(cx, y_bot, rc(candy_ramp, 3))


def draw_oak_barrel(cv: Canvas, x0: int, y0: int, w: int = 8, h: int = 10, snow: bool = True) -> None:
    """3/4 wooden tavern barrel with iron hoops and rounded top lid."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Barrel body with stave shading
    for y in range(y0 + 2, y1 + 1):
        bulge = 1 if (y0 + 4 <= y <= y1 - 2) else 0
        lx, rx = x0 - bulge, x1 + bulge
        for x in range(lx, rx + 1):
            rel = (x - lx) / max(1, rx - lx)
            idx = 5 if rel < 0.28 else (4 if rel < 0.58 else (3 if rel < 0.82 else 2))
            if (x - x0) % 3 == 0 and lx < x < rx:
                idx = max(1, idx - 1)
            cv.px(x, y, rc("wood", idx))
        cv.px(lx, y, rc("darkwood", 0))
        cv.px(rx, y, rc("darkwood", 0))
    # Iron hoops
    for hy in (y0 + 4, y1 - 2):
        cv.hline(x0 - 1, x1 + 1, hy, rc("steel", 2))
        cv.hline(x0, x0 + 2, hy, rc("steel", 4))
    # 3/4 elliptical top lid
    cv.rect(x0 + 1, y0, x1 - 1, y0 + 2, rc("cedar", 4))
    cv.hline(x0 + 1, x1 - 1, y0, rc("darkwood", 1))
    cv.hline(x0, x1, y0 + 1, rc("cedar", 5))
    cv.px(x0, y0 + 1, rc("darkwood", 1))
    cv.px(x1, y0 + 1, rc("darkwood", 1))
    cv.hline(x0 + 1, x1 - 1, y0 + 2, rc("darkwood", 2))
    cv.hline(x0 + 1, x1 - 1, y1, rc("darkwood", 0))
    if snow:
        cv.hline(x0 + 1, x0 + w // 2, y0, rc("white", 6))
        cv.hline(x0 + 2, x0 + w // 2 + 1, y0 + 1, rc("coolwhite", 5))


# ---------------------------------------------------------------------------
# 1. wz-v2-bld-honeydukes.png (96x96, 6x6, south entrance dx=2..3, dy=5)
# ---------------------------------------------------------------------------


def make_honeydukes() -> Canvas:
    cv = Canvas(96, 96)

    # Contact shadow along base & right side
    draw_contact_shadow(cv, 7, 94, 88, right_ext=2, y_top_right=52)

    # --- Crooked Left-Rear Brick & Stone Chimney (x=15..23, y=2..14) ---
    for y in range(4, 15):
        tilt = 1 if y < 8 else 0
        cv.hline(15 + tilt, 22 + tilt, y, rc("pink", 2 if y % 2 == 0 else 3))
        cv.px(15 + tilt, y, rc("pink", 0))
        cv.px(16 + tilt, y, rc("pink", 4))
        cv.px(22 + tilt, y, rc("pink", 0))
    cv.hline(15, 24, 4, rc("white", 6))  # snow rim on chimney
    cv.hline(15, 24, 5, rc("coolwhite", 4))
    cv.rect(17, 2, 19, 3, rc("rooftile", 4))
    cv.rect(21, 2, 22, 3, rc("rooftile", 3))
    # Sweet pastel steam puffs
    cv.disc(18, 0, 1.0, rc("pink", 5))
    cv.px(20, 1, rc("white", 6))

    # --- Steep 3/4 Slate Roof Slope (y=9..38, ~33% visible top plane) ---
    draw_slate_roof_slope(cv, 9, 38, 12, 83, flare=7, ramp="kawara", seed=53)
    # Heavy snowdrifts along top ridge & side eaves
    draw_snow_eaves(cv, 12, 83, 12, seed=11)
    draw_snow_eaves(cv, 5, 90, 38, seed=29)
    # Extra diagonal snow patches across roof slates
    for sx, sy, sw in [(14, 21, 9), (18, 28, 12), (68, 23, 10), (72, 31, 11)]:
        cv.hline(sx, sx + sw, sy, rc("white", 5 if sx < 48 else 4))
        cv.hline(sx + 1, sx + sw - 1, sy - 1, rc("white", 6) if sx < 48 else rc("coolwhite", 5))
        cv.hline(sx + 1, sx + sw, sy + 1, rc("coolwhite", 4))

    # --- Central Whimsical Front Gable Dormer (peak at x=47, y=5..36) ---
    draw_snow_gable_verge(
        cv,
        47,
        6,
        21,
        30,
        fill_ramp="kinari",
        fill_light=5,
        fill_dark=4,
        trim_c=rc("teal", 4),
        outline_c=rc("teal", 0),
        snow_top=True,
    )
    # Finial candy-ball atop gable peak
    cv.disc(47, 4, 1.5, rc("pink", 4))
    cv.px(46, 3, rc("white", 6))

    # --- Upper Story Mint-Teal & Pastel-Rose Timber Facade (x=7..88, y=39..60) ---
    for y in range(39, 61):
        for x in range(7, 89):
            sun = x < 52
            h = _hash2(x // 4, y // 4, 61)
            if 27 <= x <= 67:
                c = rc("kinari", 5 if sun else 4)
            else:
                c = rc("pink", (5 if h > 80 else 4) if sun else 4)
            cv.px(x, y, c)

    # Mint-teal timber framing posts, beams, and diagonal braces
    for vx in [7, 8, 26, 27, 67, 68, 87, 88]:
        cv.vline(vx, 39, 60, rc("teal", 2 if vx % 2 == 1 else 3))
    cv.vline(6, 39, 93, rc("teal", 0))
    cv.vline(89, 39, 93, rc("teal", 0))
    cv.hline(7, 88, 39, rc("teal", 1))
    cv.hline(7, 88, 40, rc("teal", 3))
    cv.hline(7, 88, 59, rc("teal", 2))
    cv.hline(7, 88, 60, rc("teal", 0))
    # Diagonal whimsical timber braces in outer rose bays
    cv.line(9, 41, 25, 58, rc("teal", 2))
    cv.line(9, 42, 24, 58, rc("teal", 4))
    cv.line(86, 41, 69, 58, rc("teal", 2))
    cv.line(86, 42, 70, 58, rc("teal", 3))

    # Small side diamond windows in outer bays (x=14..20, x=75..81, y=45..52)
    for wx in (14, 75):
        cv.rect(wx, 45, wx + 6, 52, rc("yellow", 4))
        cv.frame(wx, 45, wx + 6, 52, rc("teal", 1))
        cv.px(wx + 2, 47, rc("white", 6))
        cv.px(wx + 3, 49, rc("pink", 4))
        cv.hline(wx - 1, wx + 7, 53, rc("teal", 3))

    # Central gable arched sweet-parlor window (x=37..57, y=18..33)
    cv.rect(38, 20, 56, 33, rc("yellow", 4))
    cv.hline(40, 54, 18, rc("teal", 1))
    cv.hline(39, 55, 19, rc("yellow", 5))
    cv.frame(37, 20, 57, 33, rc("teal", 1))
    cv.vline(47, 19, 33, rc("teal", 2))
    cv.hline(38, 56, 26, rc("teal", 2))
    for gx, gy in [(40, 22), (49, 22), (41, 28), (50, 28)]:
        cv.rect(gx, gy, gx + 2, gy + 2, rc("yellow", 5))
        cv.px(gx, gy, rc("white", 6))
    # Pastel flower/snow window-box under upper window
    cv.rect(36, 34, 58, 36, rc("pink", 3))
    cv.hline(36, 58, 33, rc("white", 6))

    # --- Giant Swirl Lollipop & Bonbon Shop Emblem (x=32..63, y=42..58 — ZERO TEXT!) ---
    # Ornate mint-and-gold backing cartouche
    cv.rect(33, 44, 62, 56, rc("pink", 1))
    cv.frame(33, 44, 62, 56, rc("yellow", 4))
    cv.frame(32, 43, 63, 57, rc("teal", 0))
    # Left & right wrapped bonbon candies on plaque
    for bx in (38, 57):
        cv.disc(bx, 50, 2.2, rc("teal", 4))
        cv.px(bx - 1, 49, rc("white", 6))
        cv.vline(bx - 3, 49, 51, rc("yellow", 5))
        cv.vline(bx + 3, 49, 51, rc("yellow", 5))
    # Center giant spiral pink-and-cream lollipop + diagonal white stick!
    cv.line(47, 51, 52, 57, rc("white", 6))
    cv.line(48, 51, 53, 57, rc("cream", 4))
    cv.disc(47, 49, 5.2, rc("pink", 4))
    cv.disc(47, 49, 3.8, rc("white", 6))
    cv.disc(47, 49, 2.5, rc("pink", 3))
    cv.disc(47, 49, 1.2, rc("yellow", 5))
    # Spiral candy arms
    for sx, sy in [(45, 46), (48, 45), (50, 48), (49, 51), (45, 51), (44, 48)]:
        cv.px(sx, sy, rc("pink", 4))

    # --- Striped Mint-Teal & Pastel-Rose Scalloped Shop Awning (x=5..90, y=61..69) ---
    for y in range(61, 69):
        in_y = y - 61
        inset = (7 - in_y) // 3
        for x in range(5 + inset, 91 - inset):
            stripe = ((x - 5) // 5) % 2
            sun = x < 54
            if stripe == 0:
                idx = 5 if in_y < 2 else (4 if sun else 3)
                c = rc("teal", idx)
            else:
                idx = 5 if in_y < 2 else (4 if sun else 3)
                c = rc("pink", idx) if in_y >= 5 else rc("white", 6 if sun else 5)
            cv.px(x, y, c)
        cv.px(5 + inset, y, rc("teal", 0))
        cv.px(90 - inset, y, rc("teal", 0))
    # Scalloped fringe at y=69..70
    for x in range(5, 91):
        stripe = ((x - 5) // 5) % 2
        if (x % 5) in (1, 2, 3):
            cv.px(x, 69, rc("teal", 3) if stripe == 0 else rc("pink", 4))
            cv.px(x, 70, rc("teal", 0) if stripe == 0 else rc("pink", 1))
        else:
            cv.px(x, 69, rc("ink", 1))
    # Light snow dusting along top crease of awning
    cv.hline(8, 52, 61, rc("white", 6))
    cv.hline(53, 87, 61, rc("coolwhite", 5))

    # --- Ground Floor Whimsical Storefront (x=7..88, y=70..93) ---
    cv.rect(7, 70, 88, 91, rc("teal", 2))
    # Pastel-rose decorative wainscot panels under bay windows
    for wx0, wx1 in [(9, 33), (62, 86)]:
        cv.rect(wx0, 86, wx1, 91, rc("pink", 3))
        cv.frame(wx0, 86, wx1, 91, rc("teal", 0))
        cv.rect(wx0 + 2, 87, wx1 - 2, 90, rc("pink", 4))
    # Fluted mint pilasters with brass capitals
    for px0 in [7, 34, 60, 87]:
        cv.rect(px0, 70, px0 + 1, 91, rc("teal", 3))
        cv.vline(px0, 70, 91, rc("teal", 4))
        cv.hline(px0, px0 + 1, 71, rc("yellow", 4))
        cv.hline(px0, px0 + 1, 85, rc("yellow", 4))

    # --- Left & Right Glowing Candy-Jar Bay Windows (x=9..33 and x=62..86, y=71..85) ---
    jar_colors_l = ["pink", "teal", "yellow", "red", "green"]
    jar_colors_r = ["orange", "pink", "blue", "teal", "red"]
    for side_i, (wx0, wx1, jars) in enumerate([(9, 33, jar_colors_l), (62, 86, jar_colors_r)]):
        cv.rect(wx0, 71, wx1, 85, rc("orange", 3))
        cv.rect(wx0 + 1, 72, wx1 - 1, 84, rc("yellow", 4))
        cv.rect(wx0 + 3, 72, wx1 - 3, 76, rc("yellow", 5))
        # Wooden display shelf at y=78
        cv.hline(wx0 + 1, wx1 - 1, 78, rc("cedar", 3))
        # Top row & bottom row of colorful candy jars!
        for j_idx, cramp in enumerate(jars):
            jx = wx0 + 3 + j_idx * 4 + (1 if j_idx >= 2 else 0)
            draw_candy_jar(cv, jx, 77, cramp)
            draw_candy_jar(cv, jx, 84, jars[(j_idx + 2) % len(jars)])
        # Bay window vertical muntins & frame
        cv.frame(wx0, 71, wx1, 85, rc("teal", 0))
        cv.vline(wx0 + 5, 71, 85, rc("teal", 1))
        cv.vline(wx1 - 5, 71, 85, rc("teal", 1))
        # Window sill with snow tuft
        cv.hline(wx0 - 1, wx1 + 1, 85, rc("teal", 4))
        cv.hline(wx0, wx0 + 8, 85, rc("white", 6))

    # --- Double Doors at dx=2..3 (x=36..59, y=71..93, tile span x=32..63) ---
    cv.rect(36, 71, 59, 93, rc("teal", 0))
    # Stained-glass candy transom above doors (y=71..74)
    cv.rect(37, 72, 58, 74, rc("yellow", 5))
    for tx in range(38, 58, 4):
        cv.rect(tx, 72, tx + 1, 74, rc("pink", 4) if (tx // 4) % 2 == 0 else rc("teal", 4))
    cv.hline(37, 58, 75, rc("teal", 1))
    # Left leaf (x=37..47) & Right leaf (x=48..58)
    for lx0, lx1 in [(37, 47), (48, 58)]:
        cv.rect(lx0, 76, lx1, 92, rc("teal", 3))
        cv.vline(lx0, 76, 92, rc("teal", 4))
        cv.vline(lx1, 76, 92, rc("teal", 1))
        # Glazed warm window pane in upper door leaf
        cv.rect(lx0 + 2, 78, lx1 - 2, 84, rc("yellow", 4))
        cv.rect(lx0 + 3, 79, lx1 - 3, 82, rc("yellow", 5))
        cv.px(lx0 + 3, 79, rc("white", 6))
        cv.frame(lx0 + 1, 77, lx1 - 1, 85, rc("teal", 1))
        # Pastel-rose lower recessed panel
        cv.rect(lx0 + 2, 87, lx1 - 2, 91, rc("pink", 3))
        cv.hline(lx0 + 2, lx1 - 2, 87, rc("pink", 4))
    # Center seam & gleaming brass door handles
    cv.vline(47, 76, 92, rc("teal", 0))
    cv.vline(46, 85, 87, rc("yellow", 5))
    cv.vline(49, 85, 87, rc("yellow", 5))

    # Stone plinth & welcoming checkerboard candy-stone doorstep across dx=2..3
    cv.rect(6, 92, 89, 93, rc("stone", 3))
    cv.hline(6, 89, 92, rc("stone", 5))
    for x in range(33, 63):
        c = rc("pink", 4) if ((x // 3) % 2 == 0) else rc("cream", 5)
        cv.px(x, 93, c)
        cv.px(x, 94, rc("stone", 2))

    # Flanking brass wall lanterns
    draw_wall_lantern(cv, 34, 73, brass=True)
    draw_wall_lantern(cv, 61, 73, brass=True)

    return cv


# ---------------------------------------------------------------------------
# 2. wz-v2-bld-three-broomsticks.png (112x112, 7x7, south entrance dx=3, dy=6)
# ---------------------------------------------------------------------------


def make_three_broomsticks() -> Canvas:
    cv = Canvas(112, 112)

    draw_contact_shadow(cv, 8, 110, 103, right_ext=3, y_top_right=58)

    # --- Two Smoking Stone Chimneys ---
    # Left tall crooked stone chimney (x=15..23, y=3..20)
    for y in range(5, 20):
        tilt = 1 if y < 11 else 0
        draw_ashlar_masonry(cv, 15 + tilt, y, 22 + tilt, y, ramp="stone", course_h=3, block_w=4, seed=13 + y)
        cv.px(15 + tilt, y, rc("stone", 0))
        cv.px(22 + tilt, y, rc("stone", 0))
    cv.hline(15, 24, 5, rc("white", 6))
    cv.rect(17, 3, 19, 4, rc("brick", 3))
    cv.rect(21, 3, 22, 4, rc("brick", 2))
    draw_chimney_smoke(cv, 18, 3, count=3)

    # Right-rear stout stone chimney (x=85..93, y=6..22)
    draw_ashlar_masonry(cv, 85, 8, 92, 22, ramp="stone", course_h=3, block_w=4, seed=77)
    cv.vline(85, 8, 22, rc("stone", 0))
    cv.vline(92, 8, 22, rc("stone", 0))
    cv.hline(84, 93, 7, rc("coolwhite", 5))
    cv.rect(87, 5, 90, 6, rc("brick", 3))
    draw_chimney_smoke(cv, 88, 5, count=3)

    # --- Crooked Dark Slate Multi-Gable Roofs (y=12..47, ~34% visible top plane) ---
    draw_slate_roof_slope(cv, 14, 46, 13, 98, flare=8, ramp="ibushi", seed=88, sag_mid=True)
    draw_snow_eaves(cv, 13, 98, 17, seed=31)
    draw_snow_eaves(cv, 5, 106, 46, seed=47)

    # Prominent Left Steep Cross-Gable (peak x=29, y=10..46)
    draw_snow_gable_verge(
        cv,
        29,
        10,
        19,
        36,
        fill_ramp="cream",
        fill_light=4,
        fill_dark=3,
        trim_c=rc("darkwood", 3),
        outline_c=rc("darkwood", 0),
        snow_top=True,
    )
    # Smaller Right Crooked Dormer Gable (peak x=83, y=19..46)
    draw_snow_gable_verge(
        cv,
        83,
        19,
        14,
        27,
        fill_ramp="cream",
        fill_light=4,
        fill_dark=3,
        trim_c=rc("darkwood", 3),
        outline_c=rc("darkwood", 0),
        snow_top=True,
    )
    # Extra snowdrifts in roof valleys
    for sx, sy, sw in [(46, 28, 14), (50, 36, 18), (64, 32, 11)]:
        cv.hline(sx, sx + sw, sy, rc("coolwhite", 5))
        cv.hline(sx + 1, sx + sw - 2, sy - 1, rc("white", 6))

    # --- Upper Jettying Half-Timbered Tavern Story (x=7..104, y=47..74) ---
    for y in range(47, 75):
        for x in range(7, 105):
            sun = x < 60
            h = _hash2(x // 4, y // 4, 103)
            idx = (4 if h > 70 else 3) if sun else (3 if h > 90 else 2)
            cv.px(x, y, rc("cream", idx))

    # Crooked heavy oak half-timbering posts, jetty bressummer, & X-braces
    cv.rect(6, 72, 105, 75, rc("darkwood", 2))
    cv.hline(6, 105, 72, rc("wood", 4))
    cv.hline(6, 105, 75, rc("darkwood", 0))
    # Corbel brackets under jetty overhang
    for cx in range(10, 103, 12):
        cv.rect(cx, 75, cx + 2, 77, rc("darkwood", 1))
        cv.px(cx, 76, rc("wood", 3))
    for vx in [7, 8, 29, 47, 48, 64, 65, 83, 103, 104]:
        cv.vline(vx, 47, 72, rc("darkwood", 2 if vx % 2 == 0 else 3))
    cv.vline(6, 47, 74, rc("darkwood", 0))
    cv.vline(105, 47, 74, rc("darkwood", 0))
    # Timber framing inside left cross-gable & upper panels
    cv.hline(14, 44, 34, rc("darkwood", 2))
    cv.vline(29, 13, 34, rc("darkwood", 2))
    cv.line(9, 48, 20, 71, rc("darkwood", 2))
    cv.line(46, 48, 36, 71, rc("darkwood", 2))
    cv.line(66, 48, 75, 71, rc("darkwood", 2))
    cv.line(102, 48, 93, 71, rc("darkwood", 2))

    # Attic round bullseye window in left gable (cx=29, cy=25)
    cv.disc(29, 25, 4.0, rc("darkwood", 1))
    cv.disc(29, 25, 2.8, rc("orange", 4))
    cv.px(28, 24, rc("yellow", 5))
    cv.px(29, 24, rc("white", 6))

    # Upper Warm Golden Leaded Casement Windows
    for wx0, wx1, wy0, wy1 in [(16, 41, 51, 66), (51, 61, 52, 65), (73, 94, 52, 66)]:
        cv.rect(wx0, wy0, wx1, wy1, rc("orange", 4))
        cv.rect(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 3, rc("yellow", 4))
        # Diamond leaded muntin grid + bright hearth glints
        for y in range(wy0 + 1, wy1):
            for x in range(wx0 + 1, wx1):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    cv.px(x, y, rc("darkwood", 2))
                elif (y - wy0) < 5 and (x + y) % 5 == 1:
                    cv.px(x, y, rc("yellow", 5))
        cv.frame(wx0, wy0, wx1, wy1, rc("darkwood", 0))
        if wx1 - wx0 > 14:
            mid = (wx0 + wx1) // 2
            cv.vline(mid, wy0, wy1, rc("darkwood", 1))
        cv.hline(wx0 - 1, wx1 + 1, wy1 + 1, rc("wood", 4))
        cv.hline(wx0, wx0 + 7, wy1 + 1, rc("white", 6))

    # --- Ground Floor Rugged Stone & Timber Tavern Facade (x=9..102, y=76..109) ---
    draw_ashlar_masonry(cv, 9, 76, 102, 108, ramp="stone", course_h=5, block_w=8, seed=141)
    cv.vline(8, 76, 109, rc("stone", 0))
    cv.vline(103, 76, 109, rc("stone", 0))

    # Ground-floor projecting warm golden leaded bay windows (left x=13..42, right x=70..98)
    for wx0, wx1 in [(13, 42), (70, 98)]:
        # Mini snow-dusted pent roof above bay window
        for py in range(76, 80):
            cv.hline(wx0 - 1, wx1 + 1, py, rc("ibushi", 3 if py > 77 else 4))
        cv.hline(wx0 - 1, wx1 + 1, 76, rc("white", 6))
        cv.hline(wx0, wx1, 77, rc("coolwhite", 5))
        # Glowing tavern window panes
        cv.rect(wx0, 80, wx1, 97, rc("orange", 4))
        cv.rect(wx0 + 2, 81, wx1 - 2, 93, rc("yellow", 4))
        cv.rect(wx0 + 4, 82, wx1 - 5, 88, rc("yellow", 5))
        for y in range(81, 97):
            for x in range(wx0 + 1, wx1):
                if (x + y) % 5 == 0:
                    cv.px(x, y, rc("darkwood", 2))
        # Silhouette of warm butterbeer mugs on inner sill!
        for mx in range(wx0 + 5, wx1 - 5, 7):
            cv.rect(mx, 93, mx + 2, 96, rc("orange", 3))
            cv.hline(mx, mx + 2, 92, rc("white", 6))  # frothy foam head!
        cv.frame(wx0, 80, wx1, 97, rc("darkwood", 0))
        cv.vline(wx0 + 7, 80, 97, rc("darkwood", 1))
        cv.vline(wx1 - 7, 80, 97, rc("darkwood", 1))
        # Timber & stone bay base
        cv.rect(wx0, 98, wx1, 107, rc("darkwood", 2))
        cv.frame(wx0, 98, wx1, 107, rc("darkwood", 0))

    # --- Hanging Wooden Sign with 3 Crossed Broomsticks Icon (x=65..82, y=64..79 — ZERO TEXT!) ---
    # Wrought-iron bracket arm & chains
    cv.hline(64, 83, 64, rc("kuro", 1))
    cv.px(83, 63, rc("kuro", 2))
    cv.vline(68, 65, 66, rc("steel", 3))
    cv.vline(79, 65, 66, rc("steel", 3))
    # Carved oak sign board (x=66..81, y=67..79)
    cv.rect(66, 67, 81, 79, rc("darkwood", 2))
    cv.rect(67, 68, 80, 78, rc("wood", 3))
    cv.frame(66, 67, 81, 79, rc("darkwood", 0))
    # Brass corner studs
    for sx, sy in [(67, 68), (80, 68), (67, 78), (80, 78)]:
        cv.px(sx, sy, rc("yellow", 4))
    # 3 Crossed Broomsticks Emblem (center x=73..74, y=73):
    # Broom 1: diagonal top-left handle -> bottom-right golden bristles
    cv.line(69, 69, 76, 76, rc("cedar", 6))
    cv.rect(75, 75, 78, 77, rc("yellow", 4))
    cv.px(77, 76, rc("yellow", 5))
    # Broom 2: diagonal top-right handle -> bottom-left golden bristles
    cv.line(78, 69, 71, 76, rc("cedar", 6))
    cv.rect(69, 75, 72, 77, rc("yellow", 4))
    cv.px(70, 76, rc("yellow", 5))
    # Broom 3: vertical center handle -> top golden bristles!
    cv.vline(74, 71, 77, rc("cream", 5))
    cv.rect(73, 69, 75, 71, rc("yellow", 5))
    cv.px(74, 69, rc("white", 6))

    # --- Entrance Porch & Oak Tavern Door at dx=3 (x=48..63, y=96..111) ---
    # Snow-capped timber porch gable (peak x=55, y=70..81)
    draw_snow_gable_verge(
        cv,
        55,
        70,
        11,
        11,
        fill_ramp="darkwood",
        fill_light=3,
        fill_dark=2,
        trim_c=rc("wood", 4),
        outline_c=rc("darkwood", 0),
        snow_top=True,
    )
    # Porch timber posts
    cv.rect(45, 81, 47, 108, rc("darkwood", 2))
    cv.vline(45, 81, 108, rc("wood", 4))
    cv.rect(64, 81, 66, 108, rc("darkwood", 1))
    # Heavy arched oak tavern door (x=49..62, y=82..108)
    cv.rect(48, 82, 63, 108, rc("darkwood", 0))
    for y in range(83, 108):
        for x in range(49, 63):
            plank = (x - 49) % 3
            idx = 4 if (x < 56 and plank != 2) else (3 if plank != 2 else 2)
            cv.px(x, y, rc("wood", idx))
    # Warm arched peep window in door
    cv.rect(53, 86, 58, 91, rc("yellow", 5))
    cv.frame(52, 85, 59, 92, rc("darkwood", 1))
    cv.vline(55, 86, 91, rc("darkwood", 2))
    # Iron strap hinges & brass ring handle
    cv.hline(49, 55, 95, rc("kuro", 1))
    cv.hline(49, 55, 103, rc("kuro", 1))
    cv.rect(59, 97, 60, 99, rc("yellow", 5))

    # Flanking glowing iron tavern lanterns
    draw_wall_lantern(cv, 44, 84, brass=False)
    draw_wall_lantern(cv, 67, 84, brass=False)

    # Welcoming cobblestone threshold step at dx=3 (x=46..65, y=108..110)
    cv.rect(46, 108, 65, 110, rc("stone", 4))
    cv.hline(46, 65, 108, rc("stone", 5))
    cv.hline(46, 65, 110, rc("stone", 1))

    # --- Wooden Butterbeer Barrels Outside (Left cluster + Right pair) ---
    draw_oak_barrel(cv, 10, 98, 8, 11, snow=True)
    draw_oak_barrel(cv, 19, 100, 8, 10, snow=True)
    draw_oak_barrel(cv, 14, 91, 8, 9, snow=True)
    draw_oak_barrel(cv, 86, 99, 8, 11, snow=True)
    draw_oak_barrel(cv, 95, 100, 8, 10, snow=True)

    return cv


# ---------------------------------------------------------------------------
# 3. wz-v2-bld-tome-scroll-shop.png (80x96, 5x6, south entrance dx=2, dy=5)
# ---------------------------------------------------------------------------


def make_tome_scroll_shop() -> Canvas:
    cv = Canvas(80, 96)

    draw_contact_shadow(cv, 6, 94, 72, right_ext=2, y_top_right=50)

    # Right-rear stone & brick chimney (x=57..64, y=3..15)
    draw_ashlar_masonry(cv, 57, 5, 64, 15, ramp="brick", course_h=3, block_w=4, seed=21)
    cv.vline(57, 5, 15, rc("brick", 0))
    cv.vline(64, 5, 15, rc("brick", 0))
    cv.hline(56, 65, 4, rc("white", 6))
    cv.rect(59, 2, 62, 3, rc("rooftile", 3))

    # --- Snow-Dusted Steep Slate Gable Roof (y=8..38, ~32% visible top plane) ---
    draw_slate_roof_slope(cv, 9, 38, 10, 69, flare=5, ramp="kawara", seed=64)
    draw_snow_eaves(cv, 10, 69, 12, seed=19)
    draw_snow_eaves(cv, 5, 74, 38, seed=73)

    # Victorian Pedimented Front Gable Dormer (peak x=39, y=6..36)
    draw_snow_gable_verge(
        cv,
        39,
        7,
        16,
        29,
        fill_ramp="midori",
        fill_light=3,
        fill_dark=2,
        trim_c=rc("yellow", 4),
        outline_c=rc("green", 0),
        snow_top=True,
    )
    # Brass finial spire on gable apex
    cv.vline(39, 3, 5, rc("yellow", 5))
    cv.px(39, 4, rc("white", 6))

    # --- Upper Victorian Forest-Green & Dressed Stone Story (x=7..72, y=39..62) ---
    draw_ashlar_masonry(cv, 8, 39, 71, 61, ramp="stone", course_h=5, block_w=8, seed=52)
    # Dark forest-green fluted pilasters & brass trim
    for px0 in [7, 8, 22, 56, 71, 72]:
        cv.vline(px0, 39, 62, rc("green", 1 if px0 % 2 == 0 else 2))
    cv.vline(6, 39, 93, rc("green", 0))
    cv.vline(73, 39, 93, rc("green", 0))

    # Gable arched scholar window (x=33..45, y=18..32)
    cv.rect(34, 19, 44, 32, rc("yellow", 4))
    cv.frame(33, 19, 45, 32, rc("green", 0))
    cv.hline(35, 43, 18, rc("yellow", 4))
    cv.vline(39, 19, 32, rc("midori", 2))
    cv.hline(34, 44, 25, rc("midori", 2))
    cv.px(36, 21, rc("white", 6))

    # Flanking upper arched library windows showing bookshelves (x=11..20, x=59..68, y=43..56)
    for wx0 in (11, 59):
        cv.rect(wx0, 44, wx0 + 8, 56, rc("orange", 3))
        cv.hline(wx0 + 1, wx0 + 7, 43, rc("yellow", 4))
        # Tiny colorful book spines on upper shelves
        for sy in (47, 52):
            cv.hline(wx0 + 1, wx0 + 7, sy, rc("darkwood", 2))
            for bx, bramp in enumerate(["red", "blue", "yellow", "green", "pink", "teal"]):
                cv.vline(wx0 + 1 + bx, sy - 2, sy - 1, rc(bramp, 3))
        cv.frame(wx0, 44, wx0 + 8, 56, rc("green", 0))
        cv.hline(wx0 - 1, wx0 + 9, 57, rc("stone", 5))

    # --- Feather Quill & Unrolled Scroll Emblem (x=25..54, y=43..59 — ZERO TEXT!) ---
    cv.rect(26, 44, 53, 58, rc("green", 1))
    cv.frame(26, 44, 53, 58, rc("yellow", 4))
    cv.frame(25, 43, 54, 59, rc("green", 0))
    # Unrolled parchment scroll across plaque (x=30..45, y=48..55)
    cv.rect(31, 49, 44, 54, rc("cream", 5))
    cv.vline(30, 48, 55, rc("cream", 3))  # left rolled scroll cylinder
    cv.vline(31, 48, 55, rc("cream", 6))
    cv.vline(44, 48, 55, rc("cream", 4))  # right rolled scroll cylinder
    cv.vline(45, 48, 55, rc("cream", 2))
    # Brass inkwell at x=47..49, y=52..55
    cv.rect(47, 53, 49, 55, rc("yellow", 4))
    cv.px(48, 52, rc("yellow", 5))
    # Crisp Diagonal White & Gold Feather Quill poised from inkwell up-left!
    cv.line(48, 52, 37, 45, rc("yellow", 5))  # golden rachis shaft
    for qx, qy in [(45, 49), (44, 48), (43, 47), (41, 46), (40, 46), (39, 45)]:
        cv.hline(qx - 1, qx + 2, qy, rc("white", 6))
        cv.px(qx + 2, qy + 1, rc("coolwhite", 4))

    # --- Victorian Forest-Green & Brass Entablature Cornice (x=5..74, y=61..66) ---
    cv.rect(5, 61, 74, 66, rc("green", 1))
    cv.hline(5, 74, 61, rc("white", 6))  # thin snow line on cornice ledge
    cv.hline(5, 74, 62, rc("yellow", 4))  # brass top molding
    for dx in range(7, 73, 3):
        cv.px(dx, 64, rc("yellow", 5 if dx < 45 else 3))  # brass dentils
    cv.hline(5, 74, 66, rc("green", 0))

    # --- Ground Floor Storefront (x=7..72, y=67..93) ---
    cv.rect(7, 67, 72, 91, rc("green", 1))
    for px0 in [7, 31, 48, 71]:
        cv.rect(px0, 67, px0 + 1, 91, rc("green", 2))
        cv.px(px0, 68, rc("yellow", 5))
        cv.px(px0, 86, rc("yellow", 4))

    # Left Bay Window: Stacked Leather Grimoires (x=9..30, y=68..85)
    cv.rect(9, 68, 30, 85, rc("orange", 3))
    cv.rect(10, 69, 29, 84, rc("yellow", 4))
    cv.rect(11, 70, 26, 75, rc("yellow", 5))
    cv.hline(10, 29, 78, rc("darkwood", 2))  # upper shelf
    # Stacked thick grimoires with gold spine bands!
    # Stack 1 (x=12..18, y=79..84)
    cv.rect(12, 82, 18, 84, rc("maple", 3))
    cv.px(14, 83, rc("yellow", 5))
    cv.rect(13, 80, 18, 81, rc("navy", 3))
    cv.px(15, 80, rc("cream", 6))
    # Stack 2 (x=21..27, y=79..84) + upright open tome on top shelf!
    cv.rect(21, 81, 27, 84, rc("green", 2))
    cv.hline(22, 26, 82, rc("yellow", 5))
    cv.rect(22, 79, 26, 80, rc("red", 3))
    # Open book on lectern on upper shelf (x=15..24, y=73..77)
    cv.rect(15, 74, 24, 77, rc("maple", 2))
    cv.rect(16, 73, 19, 76, rc("cream", 6))
    cv.rect(20, 73, 23, 76, rc("cream", 5))
    cv.frame(9, 68, 30, 85, rc("green", 0))
    cv.vline(14, 68, 85, rc("green", 1))
    cv.vline(25, 68, 85, rc("green", 1))

    # Right Bay Window: Tied Parchment Scrolls & Brass Astrolabe (x=49..70, y=68..85)
    cv.rect(49, 68, 70, 85, rc("orange", 3))
    cv.rect(50, 69, 69, 84, rc("yellow", 4))
    cv.hline(50, 69, 78, rc("darkwood", 2))
    # Brass armillary/astrolabe sphere on upper shelf (cx=59, cy=74)
    cv.disc(59, 74, 2.5, rc("yellow", 5))
    cv.disc(59, 74, 1.3, rc("orange", 3))
    cv.px(59, 74, rc("white", 6))
    cv.hline(57, 61, 77, rc("yellow", 3))
    # Pyramid of tied scroll rolls on lower shelf (x=52..67, y=80..84)
    for sx, sy in [(52, 82), (56, 82), (60, 82), (64, 82), (54, 80), (58, 80), (62, 80)]:
        cv.rect(sx, sy, sx + 2, sy + 1, rc("cream", 6))
        cv.px(sx + 1, sy, rc("red", 4))  # crimson wax seal / ribbon!
    cv.frame(49, 68, 70, 85, rc("green", 0))
    cv.vline(54, 68, 85, rc("green", 1))
    cv.vline(65, 68, 85, rc("green", 1))

    # Forest-green & brass wainscot panels below bay windows
    for wx0, wx1 in [(9, 30), (49, 70)]:
        cv.hline(wx0, wx1, 86, rc("yellow", 4))
        cv.rect(wx0, 87, wx1, 91, rc("midori", 2))
        cv.frame(wx0 + 2, 88, wx1 - 2, 90, rc("yellow", 3))

    # --- Victorian Door at dx=2 (x=33..46, y=68..92, tile x=32..47) ---
    cv.rect(33, 68, 46, 92, rc("green", 0))
    # Arched brass-mullioned fanlight (y=69..72)
    cv.rect(34, 69, 45, 72, rc("yellow", 5))
    cv.px(39, 72, rc("green", 1))
    cv.line(39, 72, 35, 69, rc("green", 1))
    cv.line(40, 72, 44, 69, rc("green", 1))
    cv.hline(34, 45, 73, rc("yellow", 4))
    # Door body
    cv.rect(34, 74, 45, 91, rc("green", 2))
    cv.rect(36, 76, 43, 83, rc("yellow", 4))
    cv.rect(37, 77, 42, 81, rc("yellow", 5))
    cv.px(37, 77, rc("white", 6))
    cv.frame(35, 75, 44, 84, rc("green", 0))
    # Brass mail slot & handle & kickplate
    cv.hline(37, 42, 87, rc("yellow", 4))
    cv.vline(43, 84, 86, rc("yellow", 5))
    cv.hline(34, 45, 91, rc("yellow", 4))

    # Stone plinth & doorstep at dx=2
    cv.rect(6, 92, 73, 93, rc("stone", 3))
    cv.hline(6, 73, 92, rc("stone", 5))
    cv.rect(32, 92, 47, 94, rc("stone", 5))
    cv.hline(32, 47, 94, rc("stone", 2))

    draw_wall_lantern(cv, 31, 71, brass=True)
    draw_wall_lantern(cv, 48, 71, brass=True)

    return cv


# ---------------------------------------------------------------------------
# 4. wz-v2-bld-joke-shop.png (80x96, 5x6, south entrance dx=2, dy=5)
# ---------------------------------------------------------------------------


def make_joke_shop() -> Canvas:
    cv = Canvas(80, 96)

    draw_contact_shadow(cv, 6, 94, 72, right_ext=2, y_top_right=50)

    # --- Whimsical Crooked Zig-Zag Chimney (x=12..21, y=2..17) ---
    for y in range(4, 17):
        jag = -1 if y < 8 else (1 if y < 12 else 0)
        bx0, bx1 = 13 + jag, 19 + jag
        cv.hline(bx0, bx1, y, rc("pink", 1 if y % 2 == 0 else 2))
        cv.px(bx0, y, rc("ink", 0))
        cv.px(bx0 + 1, y, rc("orange", 4) if y % 3 == 0 else rc("pink", 3))
        cv.px(bx1, y, rc("ink", 0))
    cv.hline(11, 19, 4, rc("yellow", 4))  # flared brass chimney crown
    cv.rect(13, 2, 17, 3, rc("orange", 4))
    # Firework sparks popping above crooked chimney!
    for sx, sy, c in [
        (15, 0, rc("white", 6)),
        (12, 1, rc("yellow", 5)),
        (18, 0, rc("pink", 4)),
        (10, 2, rc("orange", 5)),
        (20, 2, rc("teal", 4)),
    ]:
        cv.px(sx, sy, c)

    # --- Steep Purple-Slate 3/4 Roof (y=9..38, ~31% visible top plane) ---
    for y in range(9, 39):
        t = (y - 9) / 29.0
        off = int(round(t * 5))
        lx, rx = 10 - off, 69 + off
        for x in range(lx, rx + 1):
            ry = y - 9
            course = ry // 4
            in_c = ry % 4
            stag = (course % 2) * 3
            sh_x = (x + stag) % 6
            h = _hash2(x // 4, course, 199)
            sun = x < 43
            if ry <= 1:
                c = rc("yellow", 4 if x % 3 != 0 else 3)  # gilded ridge crest!
            elif in_c == 3 or sh_x == 5:
                c = rc("ink", 0 if not sun else 1)
            elif in_c == 0 and h > 90:
                c = rc("pink", 2 if sun else 1)
            else:
                c = rc("rooftile", 1) if sun else rc("ink", 2)
            cv.px(x, y, c)
        cv.px(lx, y, rc("ink", 0))
        cv.px(rx, y, rc("ink", 0))
    draw_snow_eaves(cv, 5, 74, 38, seed=91)

    # Ornate Curled Dutch-Victorian Gable (peak x=39, y=6..36)
    draw_snow_gable_verge(
        cv,
        39,
        7,
        17,
        29,
        fill_ramp="pink",
        fill_light=2,
        fill_dark=1,
        trim_c=rc("orange", 4),
        outline_c=rc("ink", 0),
        snow_top=False,
    )
    # Golden volute curls & starburst finial on gable peak
    cv.disc(39, 5, 1.8, rc("yellow", 5))
    cv.px(39, 3, rc("white", 6))
    for gx, gy in [(31, 18), (47, 18), (25, 28), (53, 28)]:
        cv.disc(gx, gy, 1.4, rc("yellow", 4))

    # Gable bullseye stained-glass wheel window (cx=39, cy=22)
    cv.disc(39, 22, 5.2, rc("yellow", 4))
    cv.disc(39, 22, 3.8, rc("orange", 4))
    cv.disc(39, 22, 2.0, rc("yellow", 5))
    cv.px(39, 22, rc("white", 6))

    # --- Upper Vibrant Plum-Purple & Amber Facade (x=7..72, y=39..62) ---
    for y in range(39, 63):
        for x in range(7, 73):
            sun = x < 44
            stripe = ((x - 7) // 6) % 2
            c = rc("pink", (2 if stripe == 0 else 1) if sun else 1)
            if y % 6 == 0:
                c = rc("ink", 2)
            cv.px(x, y, c)
    cv.vline(6, 39, 93, rc("ink", 0))
    cv.vline(73, 39, 93, rc("ink", 0))
    # Amber-gold pilasters
    for px0 in [7, 24, 55, 71]:
        cv.rect(px0, 39, px0 + 1, 62, rc("orange", 4))
        cv.vline(px0, 39, 62, rc("yellow", 4))

    # Twin arched whimsical upper windows (x=11..21 and x=58..68, y=43..57)
    for wx0 in (11, 58):
        cv.rect(wx0, 45, wx0 + 10, 57, rc("orange", 4))
        cv.hline(wx0 + 2, wx0 + 8, 43, rc("yellow", 4))
        cv.hline(wx0 + 1, wx0 + 9, 44, rc("yellow", 5))
        cv.rect(wx0 + 2, 46, wx0 + 8, 52, rc("yellow", 5))
        # Colorful firework pinwheel silhouette in window
        cv.disc(wx0 + 5, 51, 2.2, rc("pink", 3))
        cv.px(wx0 + 5, 51, rc("white", 6))
        cv.frame(wx0, 45, wx0 + 10, 57, rc("ink", 0))
        cv.hline(wx0 - 1, wx0 + 11, 58, rc("orange", 4))

    # --- Radiant Starburst Emblem Above Bay/Storefront (x=27..52, y=41..60 — ZERO TEXT!) ---
    cv.disc(39.5, 50.5, 9.5, rc("ink", 0))
    cv.disc(39.5, 50.5, 8.2, rc("pink", 0))
    cv.disc(39.5, 50.5, 7.2, rc("rooftile", 1))
    # 8-ray golden-amber starburst!
    rays = [
        (39, 42), (40, 42), (39, 59), (40, 59),
        (31, 50), (31, 51), (48, 50), (48, 51),
        (33, 44), (46, 44), (33, 57), (46, 57),
    ]
    for rx, ry in rays:
        cv.line(39, 50, rx, ry, rc("orange", 4))
    for rx, ry in [(39, 43), (39, 58), (32, 50), (47, 50), (34, 45), (45, 45), (34, 56), (45, 56)]:
        cv.line(39, 50, rx, ry, rc("yellow", 5))
    cv.disc(39.5, 50.5, 3.0, rc("orange", 5))
    cv.disc(39.5, 50.5, 1.8, rc("yellow", 5))
    cv.rect(39, 50, 40, 51, rc("white", 6))
    # Sparkle dots around starburst rim
    for sx, sy in [(35, 47), (44, 47), (35, 54), (44, 54)]:
        cv.px(sx, sy, rc("pink", 5))

    # --- Ornate Amber & Plum Entablature Cornice (x=5..74, y=62..66) ---
    cv.rect(5, 62, 74, 66, rc("orange", 3))
    cv.hline(5, 74, 62, rc("yellow", 5))
    for x in range(6, 74, 4):
        cv.rect(x, 63, x + 1, 65, rc("pink", 1))
    cv.hline(5, 74, 66, rc("ink", 0))

    # --- Ground Floor Ornate Victorian Shopfront (x=7..72, y=67..93) ---
    cv.rect(7, 67, 72, 91, rc("pink", 1))
    # Barber-pole spiral amber & plum columns!
    for px0 in [7, 31, 48, 71]:
        for y in range(67, 92):
            c = rc("yellow", 4) if ((y + px0) // 2) % 2 == 0 else rc("pink", 2)
            cv.hline(px0, px0 + 1, y, c)
        cv.hline(px0, px0 + 1, 67, rc("yellow", 5))
        cv.hline(px0, px0 + 1, 91, rc("yellow", 4))

    # Left & Right Glowing Amber Bay Windows with Fireworks & Trick Boxes (x=9..30, x=49..70)
    for side_i, (wx0, wx1) in enumerate([(9, 30), (49, 70)]):
        cv.rect(wx0, 68, wx1, 85, rc("orange", 4))
        cv.rect(wx0 + 1, 69, wx1 - 1, 83, rc("yellow", 4))
        cv.rect(wx0 + 2, 70, wx1 - 3, 76, rc("yellow", 5))
        cv.hline(wx0 + 1, wx1 - 1, 78, rc("pink", 1))
        # Upright striped firework rockets!
        for rx, rramp in [(wx0 + 4, "red"), (wx0 + 9, "teal"), (wx0 + 15, "pink")]:
            cv.vline(rx, 73, 77, rc("cedar", 4))  # stick
            cv.rect(rx - 1, 71, rx + 1, 75, rc(rramp, 4))
            cv.hline(rx - 1, rx + 1, 73, rc("white", 6))
            cv.px(rx, 70, rc("yellow", 5))  # nosecone
            # Colorful joke boxes & glowing orbs on bottom shelf
            cv.rect(rx - 1, 80, rx + 2, 84, rc(rramp, 3))
            cv.hline(rx - 1, rx + 2, 82, rc("yellow", 5))
        cv.frame(wx0, 68, wx1, 85, rc("ink", 0))
        cv.vline(wx0 + 6, 68, 85, rc("pink", 0))
        cv.vline(wx1 - 6, 68, 85, rc("pink", 0))
        # Ornate amber & plum dado panel below window
        cv.rect(wx0, 86, wx1, 91, rc("pink", 0))
        cv.rect(wx0 + 2, 87, wx1 - 2, 90, rc("orange", 4))
        cv.rect(wx0 + 4, 88, wx1 - 4, 89, rc("yellow", 5))

    # --- Ornate Door at dx=2 (x=33..46, y=68..92, tile x=32..47) ---
    cv.rect(33, 68, 46, 92, rc("ink", 0))
    # Starburst fanlight
    cv.rect(34, 69, 45, 73, rc("orange", 4))
    cv.rect(37, 70, 42, 72, rc("yellow", 5))
    cv.px(39, 71, rc("white", 6))
    cv.hline(34, 45, 74, rc("yellow", 4))
    # Plum & gold double-panel door
    cv.rect(34, 75, 45, 91, rc("pink", 2))
    cv.vline(34, 75, 91, rc("pink", 3))
    cv.rect(36, 77, 43, 83, rc("yellow", 5))
    cv.frame(35, 76, 44, 84, rc("orange", 3))
    cv.disc(39.5, 80, 1.5, rc("pink", 3))
    cv.rect(36, 86, 43, 90, rc("orange", 4))
    cv.vline(43, 84, 86, rc("yellow", 5))

    # Festive plum & gold mosaic threshold at dx=2
    cv.rect(6, 92, 73, 93, rc("stone", 2))
    for x in range(32, 48):
        cv.px(x, 92, rc("yellow", 5) if (x // 2) % 2 == 0 else rc("pink", 2))
        cv.px(x, 93, rc("orange", 3) if (x // 2) % 2 == 0 else rc("ink", 1))
        cv.px(x, 94, rc("ink", 0))

    draw_wall_lantern(cv, 31, 71, brass=True)
    draw_wall_lantern(cv, 48, 71, brass=True)

    return cv


# ---------------------------------------------------------------------------
# 5. wz-v2-bld-hagrid-hut.png (80x80, 5x5, south entrance dx=2, dy=4)
# ---------------------------------------------------------------------------


def make_hagrid_hut() -> Canvas:
    cv = Canvas(80, 80)

    # Octagonal base contact shadow (curved/stepped for octagonal footprint!)
    cv.hline(12, 68, 73, rc("ink", 0))
    cv.hline(23, 57, 76, rc("ink", 0))
    cv.hline(24, 58, 77, rc("kuro", 1))
    for x in range(12, 24):
        sy = 72 + (x - 12) // 3
        cv.px(x, sy, rc("ink", 0))
        cv.px(x, sy + 1, rc("kuro", 1))
    for x in range(57, 70):
        sy = 76 - (x - 57) // 3
        cv.px(x, sy, rc("ink", 0))
        cv.px(x, sy + 1, rc("kuro", 1))

    # --- Smoking Rugged Cobble Chimney on Right Slope (x=54..63, y=4..24) ---
    for y in range(6, 24):
        for x in range(55, 63):
            h = _hash2(x // 2, y // 2, 303)
            idx = 4 if x < 58 else (3 if x < 61 else 2)
            if h < 60:
                idx = max(1, idx - 1)
            cv.px(x, y, rc("stone", idx))
        cv.px(54, y, rc("stone", 0))
        cv.px(63, y, rc("stone", 0))
    cv.hline(54, 63, 5, rc("stone", 5))
    cv.rect(57, 4, 60, 5, rc("flagstone", 2))
    draw_chimney_smoke(cv, 58, 4, count=3)

    # --- Steep Weathered Slate-and-Moss Conical/Octagonal Roof (y=5..43) ---
    apex_x, apex_y = 39, 5
    # Iron rustic finial
    cv.vline(apex_x, 2, 5, rc("kuro", 1))
    cv.hline(apex_x - 1, apex_x + 1, 3, rc("steel", 3))

    for y in range(apex_y, 44):
        t = (y - apex_y) / 35.0
        half_w = int(round(2 + (t ** 0.92) * 31))
        lx, rx = apex_x - half_w, apex_x + half_w
        for x in range(lx, rx + 1):
            # 3/4 conical/octagonal eave curve: side edges end higher (y~36), front center drops to y=43!
            rel_x = (x - apex_x) / max(1.0, float(half_w))
            eave_y = int(round(42.5 - 6.5 * (rel_x * rel_x)))
            if y > eave_y:
                continue
            # Determine octagonal facet (left sunlit, center medium, right shaded)
            if rel_x < -0.36:
                facet_base = 4
            elif rel_x <= 0.36:
                facet_base = 3
            else:
                facet_base = 2

            course = (y - apex_y) // 3
            in_c = (y - apex_y) % 3
            h = _hash2((x - lx) // 4, course, 409)
            mh = _hash2(x // 3, y // 3, 555)

            # Lush moss patches scattered over weathered slate
            if mh > 205 and y > 14:
                m_idx = (4 if rel_x < 0.1 else 3) + (1 if mh > 238 else 0)
                c = rc("moss", m_idx)
            elif mh > 188 and y > 24:
                c = rc("moss", 2)
            elif in_c == 2 or ((x + (course % 2) * 2) % 5 == 0 and y > 10):
                c = rc("ibushi", max(1, facet_base - 1))
            else:
                idx = facet_base + (1 if (in_c == 0 and h > 110) else 0)
                c = rc("ibushi", idx) if h % 2 == 0 else rc("flagstone", min(5, idx))

            if y == eave_y:
                c = rc("ink", 0)
            elif y == eave_y - 1 and mh > 150:
                c = rc("moss", 3 if rel_x < 0.2 else 2)
            cv.px(x, y, c)

            if x == lx or x == rx:
                cv.px(x, y, rc("ink", 0))
            # Subtle octagonal hip ridge lines!
            if y > 9 and abs(abs(rel_x) - 0.36) < 0.045:
                cv.px(x, y, rc("ibushi", 5 if rel_x < 0 else 2))

    # --- Octagonal Rugged Fieldstone Cottage Walls (x=11..68, y=37..75) ---
    for x in range(11, 69):
        # Stepped octagonal bottom edge & top under-eave shadow
        if x < 24:
            y_bot = 71 + (x - 11) // 3
            facet = 0  # left sunlit facet
        elif x <= 55:
            y_bot = 75
            facet = 1  # center front facet
        else:
            y_bot = 75 - (x - 55) // 3
            facet = 2  # right shaded facet

        # Start just below the conical roof pixels
        y_start = 36
        while y_start < 45 and cv.get(x, y_start) != TRANSPARENT:
            y_start += 1

        for y in range(y_start, y_bot + 1):
            row_i = y // 4
            in_r = y % 4
            stag = (row_i % 2) * 3
            col_i = (x + stag) // 6
            in_c = (x + stag) % 6
            h = _hash2(col_i, row_i, 613)

            base = 4 if facet == 0 else (3 if facet == 1 else 2)
            if y <= y_start + 1:
                c = rc("stone", 1)  # deep eave shadow
            elif y >= y_bot - 2 and _hash2(x, y, 701) > 155:
                c = rc("moss", 2 if facet == 2 else 3)
            elif in_r == 3 or in_c == 5:
                c = rc("stone", 1)  # mortar joint
            else:
                idx = base + (1 if (in_r == 0 and h > 100) else (-1 if h < 50 else 0))
                ramp = "stone" if h % 3 != 0 else "flagstone"
                c = rc(ramp, max(1, min(5, idx)))
            cv.px(x, y, c)

        cv.px(x, y_bot, rc("stone", 0))
        if x in (11, 68):
            cv.vline(x, y_start, y_bot, rc("stone", 0))
        # Vertical octagonal corner quoins at x=24 and x=55
        if x in (24, 55):
            for y in range(y_start + 2, y_bot):
                if (y // 4) % 2 == 0:
                    cv.px(x, y, rc("stone", 5 if x == 24 else 2))

    # Deep-set small glowing windows on angled facets (left x=14..21, right x=58..64, y=48..57)
    for wx0, wx1 in [(14, 21), (58, 64)]:
        cv.hline(wx0 - 1, wx1 + 1, 47, rc("wood", 3))  # heavy timber lintel
        cv.rect(wx0, 48, wx1, 56, rc("orange", 4))
        cv.rect(wx0 + 1, 49, wx1 - 1, 54, rc("yellow", 5))
        cv.px(wx0 + 1, 49, rc("white", 6))
        cv.vline((wx0 + wx1) // 2, 48, 56, rc("darkwood", 1))
        cv.hline(wx0, wx1, 52, rc("darkwood", 1))
        cv.frame(wx0, 48, wx1, 56, rc("darkwood", 0))
        cv.hline(wx0 - 1, wx1 + 1, 57, rc("stone", 5 if wx0 < 40 else 3))

    # --- Heavy Arched Timber Door at dx=2 (x=33..46, y=49..74, tile x=32..47) ---
    # Stone voussoir arch around door
    cv.rect(31, 49, 48, 74, rc("stone", 4))
    cv.hline(33, 46, 47, rc("stone", 5))
    cv.hline(32, 47, 48, rc("stone", 4))
    # Door cavity & thick oak planks
    cv.rect(33, 49, 46, 74, rc("darkwood", 0))
    for y in range(50, 74):
        for x in range(34, 46):
            if y == 50 and (x in (34, 45)):
                continue
            plank = (x - 34) % 3
            idx = 4 if (x < 40 and plank != 2) else (3 if plank != 2 else 1)
            cv.px(x, y, rc("wood", idx))
    # Heavy wrought-iron strap hinges & ring knocker
    cv.hline(34, 41, 55, rc("kuro", 1))
    cv.hline(34, 41, 67, rc("kuro", 1))
    cv.px(35, 55, rc("steel", 4))
    cv.px(35, 67, rc("steel", 4))
    cv.frame(42, 60, 44, 62, rc("steel", 4))

    # Rough stone doorstep at dx=2 (x=31..48, y=74..76)
    cv.rect(31, 74, 48, 76, rc("flagstone", 4))
    cv.hline(31, 48, 74, rc("stone", 5))
    cv.hline(31, 48, 76, rc("stone", 0))

    # --- Hanging Iron Lantern beside door (x=27..29, y=49..56) ---
    cv.hline(27, 30, 49, rc("kuro", 1))
    draw_wall_lantern(cv, 28, 49, brass=False)

    # --- Stacked Split Firewood Pile on Right (x=52..71, y=62..74) ---
    # Rustic slanted wooden rain-cover board over logs
    cv.line(52, 61, 71, 63, rc("wood", 4))
    cv.line(52, 62, 71, 64, rc("darkwood", 1))
    log_centers = [
        (54, 72), (58, 72), (62, 72), (66, 72), (69, 71),
        (55, 69), (59, 69), (63, 69), (67, 69),
        (57, 66), (61, 66), (65, 66),
    ]
    for lx, ly in log_centers:
        cv.rect(lx - 1, ly - 1, lx + 1, ly + 1, rc("darkwood", 1))
        cv.rect(lx - 1, ly - 1, lx, ly, rc("cedar", 5))
        cv.px(lx, ly, rc("cedar", 6))

    # --- Giant Orange Patch Pumpkins by Left Wall (x=8..22, y=65..74) ---
    for px, py, pr in [(13, 70, 3.8), (20, 72, 2.8)]:
        cv.disc(px, py, pr + 0.6, rc("orange", 1))
        cv.disc(px, py, pr, rc("orange", 4))
        cv.vline(int(px - 1), int(py - pr + 1), int(py + pr - 1), rc("orange", 5))
        cv.vline(int(px + 1), int(py - pr + 1), int(py + pr - 1), rc("orange", 3))
        cv.vline(int(px), int(py - pr - 1), int(py - pr), rc("moss", 3))

    return cv


# ---------------------------------------------------------------------------
# 6. wz-v2-bld-boathouse.png (96x96, 6x6, south entrance dx=2..3, dy=5)
# ---------------------------------------------------------------------------


def make_boathouse() -> Canvas:
    cv = Canvas(96, 96)

    draw_contact_shadow(cv, 9, 94, 86, right_ext=2, y_top_right=52)

    # --- Steep Castle Slate Roof (y=8..44, ~38% visible roof height) ---
    draw_slate_roof_slope(cv, 10, 43, 16, 79, flare=6, ramp="kawara", seed=212)
    # Gilded/verdigris ridge cresting along roof top
    for x in range(16, 80):
        cv.px(x, 9, rc("teal", 4) if x % 3 == 0 else rc("kawara", 6))
        if x % 6 == 0:
            cv.px(x, 8, rc("teal", 5))

    # --- Flanking Octagonal Gothic Turret Buttresses & Spirelets (x=8..17, x=78..87) ---
    for side_i, tx0 in enumerate((8, 78)):
        tx_mid = tx0 + 4
        # Conical slate turret spirelet (y=11..25)
        for y in range(11, 26):
            span = int(round(((y - 11) / 14.0) * 5))
            for x in range(tx_mid - span, tx_mid + span + 1):
                sun = x <= tx_mid
                cv.px(x, y, rc("kawara", 5 if sun else 2))
            cv.px(tx_mid - span, y, rc("ink", 0))
            cv.px(tx_mid + span, y, rc("ink", 0))
        cv.vline(tx_mid, 8, 10, rc("stone", 5))  # stone spire finial
        # Battlemented turret cornice (y=26..28)
        cv.rect(tx0, 26, tx0 + 9, 28, rc("stone", 5 if side_i == 0 else 4))
        cv.hline(tx0, tx0 + 9, 28, rc("stone", 1))
        # Ashlar stone buttress shaft (y=29..83)
        draw_ashlar_masonry(cv, tx0 + 1, 29, tx0 + 8, 83, ramp="stone", course_h=5, block_w=5, seed=40 + side_i)
        cv.vline(tx0, 26, 83, rc("stone", 0))
        cv.vline(tx0 + 9, 26, 83, rc("stone", 0))
        # Stepped buttress water-table ledges
        for ly in (46, 66):
            cv.hline(tx0, tx0 + 9, ly, rc("stone", 5))
            cv.hline(tx0, tx0 + 9, ly + 1, rc("stone", 2))

    # --- Central Steep Gothic Stone Gable (peak x=47, y=5..43) ---
    draw_snow_gable_verge(
        cv,
        47,
        6,
        21,
        37,
        fill_ramp="stone",
        fill_light=4,
        fill_dark=3,
        trim_c=rc("stone", 6),
        outline_c=rc("stone", 0),
        snow_top=False,
    )
    # Gothic stone crockets along gable raking coping + cross finial at (47, 2..5)
    cv.vline(47, 2, 5, rc("stone", 6))
    cv.hline(45, 49, 3, rc("stone", 5))
    for step in range(6, 36, 6):
        span = int(round((step / 37.0) * 21))
        cv.px(47 - span - 1, 6 + step, rc("stone", 5))
        cv.px(47 + span + 1, 6 + step, rc("stone", 4))

    # --- Main Castle Ashlar Facade (x=18..77, y=43..83) ---
    draw_ashlar_masonry(cv, 18, 43, 77, 83, ramp="stone", course_h=5, block_w=8, seed=808)
    # Damp mossy waterline stones near bottom (y=77..83)
    for y in range(77, 84):
        for x in range(10, 86):
            if _hash2(x, y, 909) > 165:
                cv.px(x, y, rc("moss", 2 if y > 80 else 3))

    # Gothic Rose / Trefoil Stained-Glass Window in Gable (cx=47, cy=28)
    cv.disc(47.5, 28, 6.2, rc("stone", 1))
    cv.disc(47.5, 28, 4.8, rc("glass", 4))
    cv.disc(47.5, 28, 2.5, rc("yellow", 5))
    cv.hline(43, 52, 28, rc("stone", 2))
    cv.vline(47, 23, 33, rc("stone", 2))
    cv.px(46, 26, rc("glass", 6))
    cv.px(47, 28, rc("white", 6))

    # Flanking Pointed-Arch Lancet Windows (left x=21..28, right x=67..74, y=48..67)
    for wx0 in (21, 67):
        wmid = wx0 + 3
        for y in range(48, 68):
            arch_in = max(0, 52 - y)
            if arch_in > 3:
                continue
            cv.hline(wx0 + arch_in, wx0 + 7 - arch_in, y, rc("stone", 0))
            if arch_in < 3 and y < 67:
                cv.hline(wx0 + arch_in + 1, wx0 + 6 - arch_in, y, rc("orange", 4))
                if y < 58:
                    cv.hline(wx0 + arch_in + 1, wx0 + 5 - arch_in, y, rc("yellow", 5))
        cv.vline(wmid + 1, 50, 66, rc("stone", 1))
        cv.hline(wx0, wx0 + 7, 58, rc("stone", 1))
        cv.hline(wx0 - 1, wx0 + 8, 68, rc("stone", 5))

    # --- Wide Gothic Pointed-Arch Boathouse Doorway at dx=2..3 (x=34..61, y=48..83) ---
    for y in range(48, 84):
        dy = y - 48
        if dy < 13:
            half_span = int(round(3 + (dy / 13.0) * 11))
        else:
            half_span = 14
        lx, rx = 47 - half_span, 48 + half_span
        # Molded Gothic stone arch orders (2px thick outer + inner stone trim)
        cv.hline(lx - 2, rx + 2, y, rc("stone", 5 if dy < 8 else 4))
        cv.px(lx - 2, y, rc("stone", 1))
        cv.px(rx + 2, y, rc("stone", 1))
        cv.hline(lx, rx, y, rc("stone", 0))
        # Deep vaulted boathouse interior & dark enchanted lake water channel
        if lx + 1 <= rx - 1:
            if y < 74:
                c_in = rc("navy", 0) if y < 62 else rc("navy", 1)
                cv.hline(lx + 1, rx - 1, y, c_in)
            else:
                # Shimmering dark water inside boathouse arch
                for x in range(lx + 1, rx):
                    wc = rc("glass", 2 if (x + y) % 5 != 0 else 4)
                    cv.px(x, y, wc)

    # Interior hanging lantern reflection inside the Gothic vault (cx=47, y=54..61 + water ripple)
    cv.vline(47, 51, 54, rc("kuro", 2))
    cv.rect(46, 55, 48, 58, rc("orange", 4))
    cv.px(47, 56, rc("yellow", 5))
    cv.px(47, 55, rc("white", 6))
    cv.hline(46, 48, 77, rc("yellow", 4))
    cv.px(47, 80, rc("orange", 3))

    # Open oak & wrought-iron boathouse gates folded at archway sides (x=34..38 and x=57..61, y=60..83)
    for gx0, gx1 in [(34, 38), (57, 61)]:
        cv.rect(gx0, 60, gx1, 83, rc("darkwood", 2))
        cv.vline(gx0 if gx0 < 47 else gx1, 60, 83, rc("darkwood", 0))
        cv.vline(gx1 if gx0 < 47 else gx0, 60, 83, rc("wood", 4))
        for hy in (64, 72, 80):
            cv.hline(gx0, gx1, hy, rc("steel", 3))
    # Raised iron portcullis spikes peeking under the pointed arch (y=56..60)
    for px in range(39, 57, 3):
        cv.vline(px, 55, 59, rc("steel", 2))
        cv.px(px, 60, rc("steel", 4))

    # Iron Wall Lanterns flanking Gothic archway
    draw_wall_lantern(cv, 30, 58, brass=False)
    draw_wall_lantern(cv, 65, 58, brass=False)

    # --- Wooden Dock Apron Across Base & dx=2..3 (x=12..83, y=84..93) ---
    for y in range(84, 92):
        for x in range(12, 84):
            plank_col = (x - 12) % 4
            sun = x < 54
            if plank_col == 3:
                c = rc("darkwood", 1)
            elif y == 84:
                c = rc("cedar", 5 if sun else 4)
            else:
                idx = (4 if sun else 3) + (1 if _hash2(x // 4, y, 717) > 190 else 0)
                c = rc("wood", idx)
            cv.px(x, y, c)
    # Front fascia beam of wooden dock + timber pilings at water edge (y=91..94)
    cv.hline(12, 83, 91, rc("cedar", 4))
    cv.hline(12, 83, 92, rc("darkwood", 2))
    cv.hline(12, 83, 93, rc("darkwood", 0))
    for px in [15, 29, 65, 79]:
        cv.rect(px, 91, px + 2, 94, rc("darkwood", 1))
        cv.vline(px, 91, 94, rc("wood", 3))

    # Mooring bollards with coiled hemp rope on outer dock wings (leaving dx=2..3 clear!)
    for bx in (20, 73):
        cv.rect(bx, 80, bx + 2, 86, rc("darkwood", 2))
        cv.hline(bx, bx + 2, 80, rc("cedar", 5))
        cv.hline(bx - 1, bx + 3, 83, rc("straw", 4))
        cv.hline(bx - 1, bx + 3, 84, rc("straw", 3))

    return cv


# ---------------------------------------------------------------------------
# 7. wz-v2-prop-magic-boat.png (32x48, 2x3) — Enchanted Wooden Rowboat (3/4)
# ---------------------------------------------------------------------------


def make_magic_boat() -> Canvas:
    cv = Canvas(32, 48)

    # Boat oriented bow-up-left to stern-down-right in 3/4 view so BOTH
    # open interior (thwarts + ribs) and clinker-built mahogany port hull show clearly!
    # Hull centerline shifts gently from cx=14.5 at prow (y=9) to cx=17.0 at stern (y=41).
    for y in range(9, 44):
        t = (y - 9) / 34.0
        cx = 14.5 + t * 2.5
        # Boat beam profile: pointed prow -> wide midships -> tapered transom stern
        if t < 0.25:
            beam = 1.5 + (t / 0.25) * 7.5
        elif t < 0.78:
            beam = 9.0 + math.sin(((t - 0.25) / 0.53) * math.pi) * 1.4
        else:
            beam = 9.0 - ((t - 0.78) / 0.22) * 3.2

        lx = int(round(cx - beam))
        rx = int(round(cx + beam * 0.88))

        # Contact shadow below/right of hull
        if y >= 15:
            cv.px(rx + 1, y + 1, rc("ink", 0))
            if y >= 28:
                cv.px(rx + 2, y + 1, rc("kuro", 1))

        # Visible outer clinker-built mahogany hull depth on left/bottom-front side
        hull_drop = 5 if y > 16 else max(2, (y - 9) // 2)
        for dy in range(1, hull_drop + 1):
            hy = y + dy
            if hy >= 46:
                break
            strake = dy % 2
            c_hull = rc("floorwood", 3 if strake == 0 else 2) if dy < hull_drop else rc("darkwood", 0)
            cv.px(lx, hy, c_hull)
            cv.px(rx, hy, rc("darkwood", 1 if dy < hull_drop else 0))

        # Interior cavity (floorboards & hull ribs)
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.px(x, y, rc("cedar", 5 if x == lx else 3))  # brass/cedar gunwale
            elif x == lx + 1:
                cv.px(x, y, rc("darkwood", 1))
            elif x == rx - 1:
                cv.px(x, y, rc("floorwood", 3))
            else:
                # Interior floorboards + curved ribs every 4px
                if y % 4 == 0:
                    c = rc("wood", 4 if x < cx else 3)
                else:
                    c = rc("floorwood", 2 if ((x + y) % 3 == 0) else 1)
                cv.px(x, y, c)

    # Outer clinker-built mahogany strakes across the stern transom & lower hull band (y=38..45)
    for y in range(39, 45):
        lx = 10 + (y - 39) // 2
        rx = 23 - (y - 39) // 3
        for x in range(lx, rx + 1):
            if y == 44:
                cv.px(x, y, rc("darkwood", 0))
            elif y == 39:
                cv.px(x, y, rc("cedar", 5 if x < 17 else 4))  # stern gunwale rail
            else:
                idx = 4 if (x < 16 and y % 2 == 0) else (3 if y % 2 == 0 else 2)
                cv.px(x, y, rc("floorwood", idx))
        cv.px(lx - 1, y, rc("darkwood", 0))
        cv.px(rx + 1, y, rc("darkwood", 0))
    cv.hline(11, 23, 45, rc("ink", 0))

    # 3 Sturdy Wooden Thwarts (Rowboat Bench Seats) across interior!
    for ty, lx, rx in [(18, 9, 21), (26, 8, 24), (34, 9, 24)]:
        cv.hline(lx, rx, ty, rc("cedar", 5))
        cv.hline(lx, rx, ty + 1, rc("wood", 4))
        cv.hline(lx + 1, rx - 1, ty + 2, rc("darkwood", 1))
        cv.px(lx, ty, rc("yellow", 4))  # brass knee bracket
        cv.px(rx, ty, rc("yellow", 3))

    # Pair of Stowed Wooden Oars resting along interior sides
    cv.line(10, 17, 12, 37, rc("cedar", 6))
    cv.rect(11, 34, 13, 38, rc("cedar", 5))
    cv.line(20, 17, 22, 37, rc("cedar", 4))

    # --- Raised Curved Swan-Neck Prow & Glowing Golden Lantern (x=8..17, y=2..14) ---
    # Curved mahogany stempost sweeping up and forward-left
    prow_pts = [(14, 11), (14, 10), (13, 9), (13, 8), (13, 7), (12, 6), (12, 5), (13, 4), (14, 3), (15, 4)]
    for px, py in prow_pts:
        cv.px(px, py, rc("floorwood", 4))
        cv.px(px + 1, py, rc("darkwood", 1))
    cv.px(14, 3, rc("yellow", 5))  # gilded scroll finial tip
    cv.px(15, 3, rc("yellow", 4))

    # Curved brass lantern hook extending forward from prow to (10, 5)
    cv.hline(10, 12, 4, rc("yellow", 4))
    cv.px(9, 5, rc("yellow", 5))
    cv.px(9, 6, rc("kuro", 2))

    # Glowing Golden Lantern suspended at (x=7..11, y=7..13)
    cv.hline(8, 10, 7, rc("yellow", 4))  # brass lantern roof
    cv.rect(8, 8, 10, 11, rc("orange", 4))
    cv.vline(7, 8, 11, rc("kuro", 1))
    cv.vline(11, 8, 11, rc("kuro", 1))
    cv.rect(8, 8, 9, 10, rc("yellow", 5))
    cv.px(9, 9, rc("white", 6))  # dazzling magic flame core
    cv.hline(8, 10, 12, rc("yellow", 3))
    cv.px(9, 13, rc("yellow", 4))

    # Warm lantern light cast onto bow gunwale & foredeck
    cv.px(12, 11, rc("yellow", 5))
    cv.px(13, 12, rc("yellow", 4))
    cv.px(14, 13, rc("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 8. wz-v2-prop-thestral-carriage.png (80x48, 5x3) — Horseless Wizard Coach
# ---------------------------------------------------------------------------


def _draw_spoked_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    r: float,
    *,
    shaded: bool = False,
) -> None:
    """Crisp Victorian gilded & iron-tired spoked carriage wheel."""
    tire_c = rc("kuro", 0 if shaded else 1)
    rim_c = rc("yellow", 2 if shaded else 4)
    spoke_c = rc("cedar", 2 if shaded else 5)
    # 8 radial spokes first
    r_in = max(2.0, r - 1.6)
    for angle_deg in range(0, 360, 45):
        rad = math.radians(angle_deg)
        x1 = int(round(cx + math.cos(rad) * r_in))
        y1 = int(round(cy + math.sin(rad) * r_in))
        cv.line(cx, cy, x1, y1, spoke_c)
    # Outer iron tire & inner gilded felloe ring
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x - cx, y - cy)
            if r - 0.85 <= d <= r + 0.55:
                cv.px(x, y, tire_c if d >= r - 0.15 else rim_c)
            elif r - 1.75 <= d < r - 0.85:
                cv.px(x, y, rim_c)
    # Gleaming brass axle hub
    cv.disc(cx, cy, 1.6, rc("orange", 2 if shaded else 3))
    cv.px(cx, cy, rc("yellow", 4 if shaded else 5))
    if not shaded:
        cv.px(cx - 1, cy - 1, rc("white", 6))


def make_thestral_carriage() -> Canvas:
    cv = Canvas(80, 48)

    # Ground contact shadow underneath wheels & chassis
    cv.hline(12, 68, 45, rc("ink", 0))
    cv.hline(14, 69, 46, rc("kuro", 1))

    # --- Far-Side (Background) Spoked Wheels Peeking Higher/Left for True 3/4 Depth! ---
    _draw_spoked_wheel(cv, 16, 35, 6.2, shaded=True)
    _draw_spoked_wheel(cv, 55, 33, 8.2, shaded=True)

    # --- Horseless Curved Pulling Shafts Extending Left (x=2..18, y=26..34) ---
    # Far-side shaft (higher, darker)
    cv.line(4, 27, 17, 30, rc("darkwood", 2))
    cv.px(3, 27, rc("yellow", 3))
    # Near-side shaft (curving gracefully with brass tip & empty magic harness ring!)
    cv.line(2, 30, 18, 33, rc("darkwood", 4))
    cv.line(3, 31, 18, 34, rc("navy", 0))
    cv.rect(2, 29, 3, 30, rc("yellow", 5))  # brass shaft tip
    # Floating silver-blue invisible-mount harness ring at x=7..8, y=28..32
    cv.frame(7, 28, 9, 31, rc("coolwhite", 4))
    cv.px(7, 28, rc("white", 6))

    # --- Undercarriage Leaf-Springs & Perch Bar (x=15..66, y=32..37) ---
    cv.hline(17, 62, 34, rc("kuro", 2))
    cv.hline(18, 61, 35, rc("navy", 0))
    # Curved elliptical steel/gold leaf springs over front & rear axles
    for sx0, sx1, sy in [(14, 24, 34), (52, 66, 33)]:
        cv.hline(sx0 + 2, sx1 - 2, sy - 1, rc("yellow", 3))
        cv.hline(sx0, sx1, sy, rc("steel", 3))
        cv.hline(sx0 + 2, sx1 - 2, sy + 1, rc("kuro", 1))

    # --- Elevated Front Driver's Box & Footboard (x=13..27, y=15..32) ---
    # Curved iron dashboard / splashboard at front (x=13..17, y=22..31)
    cv.line(13, 22, 16, 31, rc("navy", 2))
    cv.line(14, 22, 17, 31, rc("navy", 0))
    cv.px(13, 21, rc("yellow", 5))  # brass grab-rail tip
    cv.hline(16, 25, 31, rc("kuro", 1))
    # Quilted crimson-velvet empty driver's bench (3/4 top cushion visible!)
    cv.rect(18, 16, 26, 20, rc("red", 3))  # 3/4 top seat surface
    cv.hline(18, 26, 16, rc("red", 4))
    cv.rect(18, 21, 26, 29, rc("navy", 1))  # seat box base
    cv.frame(18, 21, 26, 29, rc("navy", 0))
    cv.frame(19, 22, 25, 28, rc("yellow", 3))  # gold filigree box trim

    # --- Glossy Dark Navy/Kuro Coach Cabin + 3/4 Domed Roof (x=26..68, y=5..35) ---
    # 1) Ornate Brass Roof Luggage Rail along very top (x=28..65, y=4..6)
    cv.hline(28, 65, 4, rc("yellow", 4))
    for rx in range(29, 66, 4):
        cv.vline(rx, 4, 6, rc("yellow", 3))
    cv.px(28, 4, rc("yellow", 5))
    cv.px(65, 4, rc("yellow", 5))

    # 2) Clearly Visible 3/4 Domed Lacquered Coach Roof Plane (y=6..15, ~33% of cabin height!)
    for y in range(6, 16):
        inset = 2 if y == 6 else (1 if y in (7, 8) else 0)
        lx, rx = 26 + inset, 67 - inset
        for x in range(lx, rx + 1):
            if y == 6:
                c = rc("navy", 0)
            elif y in (7, 8):
                c = rc("navy", 4 if x < 52 else 3)  # bright glossy top-left lacquer highlight!
            elif y == 9 and 30 <= x <= 48:
                c = rc("coolwhite", 3)  # crisp specular lacquer sheen
            elif y < 13:
                c = rc("navy", 3 if x < 54 else 2)
            else:
                c = rc("navy", 2 if x < 50 else 1)
            cv.px(x, y, c)
        cv.px(lx, y, rc("navy", 0))
        cv.px(rx, y, rc("navy", 0))
    # Gold cornice molding separating 3/4 roof plane from vertical cabin side!
    cv.hline(26, 67, 15, rc("yellow", 4))
    cv.hline(27, 50, 15, rc("yellow", 5))

    # 3) Curved Victorian Brougham/Landau Cabin Facade (y=16..35)
    for y in range(16, 36):
        # Graceful boat-curve taper at lower cabin corners
        taper_l = max(0, (y - 29))
        taper_r = max(0, (y - 27) // 1)
        lx, rx = 26 + taper_l, 68 - taper_r
        for x in range(lx, rx + 1):
            if y == 35 or x == lx or x == rx:
                c = rc("navy", 0)
            elif y == 27:
                c = rc("yellow", 4 if x < 54 else 3)  # gold waist-band molding!
            elif y < 27:
                c = rc("navy", 2 if x < 48 else 1)
            else:
                # Glossy kuro-navy lower lacquered belly
                c = rc("kuro", 2 if (x < 48 and y < 32) else 1)
            cv.px(x, y, c)

    # Central cabin door seam & gold filigree scrollwork + emblem (ZERO text!)
    cv.vline(46, 16, 34, rc("navy", 0))
    cv.px(44, 28, rc("yellow", 5))  # brass door handle
    # Gold filigree corner scrolls & center door medallion (x=39..53, y=29..33)
    for fx, fy in [(30, 29), (31, 30), (32, 29), (61, 29), (60, 30), (59, 29)]:
        cv.px(fx, fy, rc("yellow", 4))
    cv.disc(46, 31, 2.1, rc("yellow", 4))
    cv.px(46, 31, rc("yellow", 5))
    cv.px(45, 30, rc("white", 6))

    # 4) Twin Beveled Windows with Crimson Velvet Curtains! (x=29..43 and x=49..63, y=17..25)
    for wx0, wx1 in [(29, 43), (49, 63)]:
        cv.rect(wx0, 17, wx1, 25, rc("glass", 0))
        cv.rect(wx0 + 3, 18, wx1 - 3, 24, rc("glass", 1))
        # Subtle warm interior candle glow
        cv.rect(wx0 + 5, 20, wx1 - 5, 23, rc("orange", 2))
        cv.px((wx0 + wx1) // 2, 21, rc("yellow", 4))
        # Draped Crimson Velvet Curtains on left & right of each window + gold tiebacks!
        for cy in range(18, 25):
            span = 4 if cy < 20 else (3 if cy < 23 else 2)
            cv.hline(wx0 + 1, wx0 + span, cy, rc("red", 3 if cy < 22 else 2))
            cv.px(wx0 + span, cy, rc("red", 4))
            cv.hline(wx1 - span, wx1 - 1, cy, rc("red", 2 if cy < 22 else 1))
            cv.px(wx1 - span, cy, rc("red", 3))
        cv.px(wx0 + 2, 22, rc("yellow", 5))  # gold curtain tassel
        cv.px(wx1 - 2, 22, rc("yellow", 4))
        # Gold window frame
        cv.frame(wx0, 17, wx1, 25, rc("yellow", 3))
        cv.hline(wx0, wx1, 17, rc("yellow", 5))

    # Brass folding boarding step below door (x=44..48, y=35..38)
    cv.vline(45, 35, 38, rc("steel", 3))
    cv.vline(47, 35, 38, rc("steel", 2))
    cv.hline(44, 48, 38, rc("yellow", 4))

    # --- Glowing Brass Coach Lamps (Front Far, Front Near, & Rear Tail Lamp) ---
    # Far-side front lamp peeking at (x=24..26, y=11..15)
    cv.rect(24, 12, 26, 14, rc("orange", 4))
    cv.px(25, 11, rc("yellow", 4))
    cv.px(25, 13, rc("yellow", 5))
    # Foreground ornate brass coach lamp at (x=23..27, y=15..22)
    cv.px(25, 14, rc("yellow", 5))  # finial
    cv.hline(23, 27, 15, rc("yellow", 4))
    cv.rect(23, 16, 27, 20, rc("orange", 4))
    cv.frame(23, 16, 27, 20, rc("yellow", 2))
    cv.rect(24, 17, 26, 19, rc("yellow", 5))
    cv.px(25, 17, rc("white", 6))  # dazzling lamp flame
    cv.vline(25, 21, 22, rc("yellow", 3))
    # Rear brass tail lantern at (x=68..71, y=17..22)
    cv.hline(68, 71, 17, rc("yellow", 4))
    cv.rect(69, 18, 71, 21, rc("orange", 4))
    cv.px(70, 19, rc("yellow", 5))
    cv.px(70, 22, rc("yellow", 2))

    # --- Detailed Near-Side Spoked Wheels (Smaller Front r=7, Larger Rear r=9.2) ---
    _draw_spoked_wheel(cv, 20, 37, 6.8, shaded=False)
    _draw_spoked_wheel(cv, 59, 35, 9.0, shaded=False)

    return cv


# ---------------------------------------------------------------------------
# Entrypoint: Stage -> Verify All 8 -> Copy ONLY When All 8 Pass
# ---------------------------------------------------------------------------


SPRITES = [
    ("wz-v2-bld-honeydukes.png", (96, 96), make_honeydukes),
    ("wz-v2-bld-three-broomsticks.png", (112, 112), make_three_broomsticks),
    ("wz-v2-bld-tome-scroll-shop.png", (80, 96), make_tome_scroll_shop),
    ("wz-v2-bld-joke-shop.png", (80, 96), make_joke_shop),
    ("wz-v2-bld-hagrid-hut.png", (80, 80), make_hagrid_hut),
    ("wz-v2-bld-boathouse.png", (96, 96), make_boathouse),
    ("wz-v2-prop-magic-boat.png", (32, 48), make_magic_boat),
    ("wz-v2-prop-thestral-carriage.png", (80, 48), make_thestral_carriage),
]


def main() -> int:
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_dir = Path(tmpdir)
        staged_files: list[tuple[Path, str]] = []

        for filename, expected_size, builder in SPRITES:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
            )
            stage_path = tmp_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL({rep.errors})"
            print(
                f"{status} | {filename:34s} | {rep.width:3d}x{rep.height:<3d} | "
                f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
                f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
                f"sha256={rep.pixel_sha256}"
            )
            if not rep.ok:
                all_ok = False
            staged_files.append((stage_path, filename))

        if not all_ok:
            print("ABORT: One or more sprites failed verification; nothing copied.", file=sys.stderr)
            return 1

        OUT_DIR.mkdir(parents=True, exist_ok=True)
        for stage_path, filename in staged_files:
            shutil.copy2(stage_path, OUT_DIR / filename)
        print(f"COPIED: All {len(staged_files)} verified sprites -> {OUT_DIR}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
