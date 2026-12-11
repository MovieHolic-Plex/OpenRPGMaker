#!/usr/bin/env python3
"""Strict 1-pass pixel-art generator for cyberpunk_city / cp02_corp_clinic_netrunner / cp02_b09.

Produces 10 luxury penthouse / sky-lounge / gallery 3/4 top-down RPG objects
strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, no #000000).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def _load_ramps(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in palette ramp {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(arr):
        idx = len(arr) - 1
    return arr[idx]


CLEAR = (0, 0, 0, 0)


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px_data: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_data[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_data[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int] | None,
        outline: tuple[int, int, int, int] | None = None,
        rounded: bool = False,
    ) -> None:
        if fill is not None:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if rounded and x in (x0, x1) and y in (y0, y1):
                        continue
                    self.px(x, y, fill)
        if outline is not None:
            for x in range(x0 + (1 if rounded else 0), x1 + 1 - (1 if rounded else 0)):
                self.px(x, y0, outline)
                self.px(x, y1, outline)
            for y in range(y0 + (1 if rounded else 0), y1 + 1 - (1 if rounded else 0)):
                self.px(x0, y, outline)
                self.px(x1, y, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def save(self, path: Path) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[tuple[int, int, int, int]] = []
        for row in self.px_data:
            for r, g, b, a in row:
                assert a in (0, 255), f"Invalid alpha {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation {(r, g, b)}"
                    assert (r, g, b) != (0, 0, 0), "Pure black violation"
                flat.append((r, g, b, a))
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w02-lux-sofa.png — 64x48 (4x3, Class A)
# Opulent deep-navy sectional lounge sofa with gold piping and accent pillows.
# ---------------------------------------------------------------------------
def gen_lux_sofa() -> Canvas:
    cv = Canvas(64, 48)
    OUT = C("navy", 0)
    OUT_DK = C("kuro", 0)
    NV1, NV2, NV3, NV4, NV5 = C("navy", 1), C("navy", 2), C("navy", 3), C("navy", 4), C("navy", 5)
    GD1, GD2, GD3, GD4, GD5 = C("yellow", 1), C("yellow", 2), C("yellow", 3), C("yellow", 4), C("yellow", 5)
    PK1, PK2, PK3, PK4 = C("pink", 1), C("pink", 2), C("pink", 3), C("pink", 4)
    CR2, CR3, CR4, CR5 = C("cream", 2), C("cream", 3), C("cream", 4), C("cream", 5)

    # Ambient underglow & floating dark-steel/gold plinth
    # Chaise plinth (left wing x=3..24, y=42..45) & main wing plinth (x=25..60, y=28..31)
    cv.rect(4, 43, 23, 45, OUT_DK)
    cv.hline(5, 22, 44, C("teal", 3))
    cv.hline(7, 20, 44, C("glass", 5))
    cv.rect(4, 45, 7, 45, GD3)
    cv.rect(20, 45, 23, 45, GD3)

    cv.rect(25, 29, 59, 31, OUT_DK)
    cv.hline(26, 58, 30, C("teal", 3))
    cv.hline(29, 55, 30, C("glass", 5))
    cv.rect(38, 31, 41, 31, GD3)
    cv.rect(56, 31, 59, 31, GD3)

    # Main L-shape silhouette body
    cv.box(2, 3, 61, 29, NV2, OUT, rounded=True)
    cv.box(2, 13, 25, 43, NV2, OUT, rounded=True)
    # Clean L-join interior
    cv.rect(3, 13, 24, 28, NV2)

    # Backrest 3/4 top face (x=3..60, y=4..8)
    cv.rect(3, 4, 60, 8, NV3)
    cv.hline(4, 59, 4, NV4)
    cv.hline(4, 45, 5, NV4)
    cv.hline(10, 32, 4, NV5)
    # Backrest cushion division seams
    for sx in (24, 42):
        cv.vline(sx, 4, 13, NV1)
        cv.vline(sx + 1, 4, 8, NV4)
    # Gold piping along front top ridge of backrest
    cv.hline(3, 60, 8, GD3)
    cv.hline(4, 42, 8, GD4)
    # Front inner vertical face of backrest (y=9..13)
    cv.rect(8, 9, 54, 11, NV2)
    cv.rect(8, 12, 54, 13, NV1)

    # Left Armrest (x=2..8, y=5..43)
    cv.box(2, 5, 8, 43, NV3, OUT, rounded=True)
    cv.vline(3, 6, 36, NV4)
    cv.vline(4, 6, 35, NV4)
    cv.vline(7, 6, 36, NV2)
    cv.vline(8, 7, 36, GD3)  # inner gold piping
    cv.hline(3, 7, 36, GD4)  # front cap gold piping
    cv.rect(3, 37, 7, 42, NV2)
    cv.rect(4, 38, 6, 41, NV1)
    cv.hline(3, 7, 42, GD3)

    # Right Armrest (x=55..61, y=5..29)
    cv.box(55, 5, 61, 29, NV3, OUT, rounded=True)
    cv.vline(56, 6, 22, NV4)
    cv.vline(55, 7, 22, GD3)
    cv.hline(56, 60, 22, GD4)
    cv.rect(56, 23, 60, 28, NV2)
    cv.rect(57, 24, 59, 27, NV1)
    cv.hline(56, 60, 28, GD3)

    # Chaise Lounge Seat Cushion (x=9..24, y=13..36 top, y=37..42 front)
    cv.rect(9, 14, 24, 35, NV3)
    cv.rect(10, 15, 22, 33, NV3)
    cv.hline(10, 22, 15, NV4)
    cv.vline(10, 15, 33, NV4)
    cv.vline(24, 14, 35, NV1)
    # Tufted velvet dimples on chaise
    for tx, ty in ((13, 20), (19, 20), (13, 26), (19, 26), (12, 32)):
        cv.px(tx, ty, OUT)
        cv.px(tx - 1, ty - 1, NV4)
        cv.px(tx + 1, ty, GD3)
    #Chaise front skirt & gold piping
    cv.hline(9, 24, 36, GD4)
    cv.rect(9, 37, 24, 41, NV2)
    cv.hline(9, 24, 40, NV1)
    cv.hline(9, 24, 42, GD3)
    cv.vline(25, 29, 42, OUT)

    # Seat 2 (x=25..39) & Seat 3 (x=40..54), top y=14..22, front y=23..28
    for x0, x1 in ((25, 39), (40, 54)):
        cv.rect(x0, 14, x1, 22, NV3)
        cv.hline(x0 + 1, x1 - 1, 14, NV4)
        cv.vline(x0 + 1, 14, 21, NV4)
        cv.vline(x0, 14, 28, OUT)
        for tx in (x0 + 4, x1 - 4):
            cv.px(tx, 18, OUT)
            cv.px(tx - 1, 17, NV4)
            cv.px(tx + 1, 18, GD3)
        cv.hline(x0 + 1, x1, 22, GD4)
        cv.rect(x0 + 1, 23, x1, 27, NV2)
        cv.hline(x0 + 1, x1, 26, NV1)
        cv.hline(x0 + 1, x1, 28, GD3)

    # Cashmere cream & gold throw blanket draped over lower-right of chaise (x=15..24, y=28..41)
    cv.box(15, 28, 23, 40, CR4, C("cream", 1), rounded=True)
    cv.rect(16, 29, 22, 35, CR5)
    cv.hline(16, 22, 31, GD3)
    cv.hline(16, 22, 34, GD4)
    cv.rect(16, 36, 22, 39, CR3)
    cv.hline(16, 22, 38, GD3)
    for fx in range(16, 23, 2):
        cv.px(fx, 41, GD4)

    # Opulent Accent Pillows
    # Left corner gold silk pillow (x=9..16, y=9..15)
    cv.box(9, 9, 16, 15, GD4, GD1, rounded=True)
    cv.rect(10, 10, 14, 13, GD5)
    cv.hline(10, 15, 14, GD3)
    # Overlapping neon-magenta velvet throw pillow (x=14..21, y=10..16)
    cv.box(14, 10, 21, 16, PK3, PK1, rounded=True)
    cv.rect(15, 11, 19, 13, PK4)
    cv.hline(15, 20, 15, PK2)
    # Right corner gold pillow (x=47..54, y=9..15) + magenta lumbar pillow (x=42..48, y=11..16)
    cv.box(47, 9, 54, 15, GD4, GD1, rounded=True)
    cv.rect(48, 10, 52, 13, GD5)
    cv.box(42, 11, 48, 16, PK3, PK1, rounded=True)
    cv.rect(43, 12, 46, 14, PK4)

    return cv


# ---------------------------------------------------------------------------
# 2. cp-w02-lux-bar.png — 64x32 (4x2, Class A)
# Polished black-veined marble home bar with glowing chilled wine display.
# ---------------------------------------------------------------------------
def gen_lux_bar() -> Canvas:
    cv = Canvas(64, 32)
    OUT = C("kuro", 0)
    KR1, KR2, KR3, KR4 = C("kuro", 1), C("kuro", 2), C("kuro", 3), C("kuro", 4)
    GD1, GD2, GD3, GD4, GD5 = C("yellow", 1), C("yellow", 2), C("yellow", 3), C("yellow", 4), C("yellow", 5)

    # Recessed LED toe-kick base (x=4..59, y=28..30)
    cv.rect(4, 28, 59, 30, OUT)
    cv.hline(6, 57, 29, C("teal", 4))
    cv.hline(12, 51, 29, C("glass", 6))
    cv.hline(7, 56, 30, C("glass", 2))

    # Main Island Body (x=3..60, y=14..28)
    cv.box(3, 14, 60, 28, KR1, OUT)

    # Top Polished Nero-Marquina Marble Counter Slab (x=2..61, y=2..14)
    cv.box(2, 2, 61, 14, KR2, OUT, rounded=True)
    cv.rect(3, 3, 60, 6, KR3)
    cv.hline(4, 48, 3, KR4)
    # Marble veining (diagonal white/silver & fine gold veins)
    veins_w = [
        (5, 4, 12, 11), (11, 11, 16, 12),
        (19, 3, 26, 9), (26, 9, 29, 12),
        (43, 4, 51, 11), (54, 3, 59, 8),
    ]
    for x0, y0, x1, y1 in veins_w:
        cv.line(x0, y0, x1, y1, C("coolwhite", 3))
    cv.line(14, 4, 21, 11, GD3)
    cv.line(46, 7, 53, 12, GD3)
    cv.px(8, 7, C("coolwhite", 5))
    cv.px(23, 6, C("coolwhite", 5))
    cv.px(48, 8, C("coolwhite", 5))

    # Waterfall marble overhang front lip + brushed gold inlay
    cv.hline(3, 60, 12, KR4)
    cv.hline(3, 60, 13, GD4)
    cv.hline(45, 60, 13, GD3)
    cv.hline(3, 60, 14, OUT)

    # Countertop Luxury Barware
    # 1) Recessed glowing cyan ice well with chilled champagne bottles (x=27..42, y=4..10)
    cv.box(27, 4, 42, 10, C("glass", 3), GD2)
    cv.rect(28, 5, 41, 9, C("glass", 5))
    for ix, iy in ((29, 6), (34, 8), (36, 6), (40, 8), (31, 9)):
        cv.px(ix, iy, C("white", 6))
    # Two chilled bottles sticking up from ice trough
    for bx in (30, 37):
        cv.rect(bx, 2, bx + 2, 7, C("foliage", 2))
        cv.vline(bx, 3, 7, C("foliage", 4))
        cv.rect(bx, 1, bx + 2, 2, GD4)
        cv.px(bx + 1, 1, GD5)

    # 2) Left brushed-gold cocktail shaker & citrus garnish board
    cv.box(8, 3, 11, 9, GD3, GD1)
    cv.vline(9, 4, 8, GD5)
    cv.px(9, 2, GD4)
    cv.px(10, 2, GD3)
    cv.box(14, 6, 21, 10, C("cedar", 3), OUT)
    cv.rect(16, 7, 18, 8, C("orange", 4))
    cv.px(17, 7, GD5)

    # 3) Right crystal cocktail glasses
    for gx, col in ((48, C("orange", 4)), (53, C("pink", 4))):
        cv.hline(gx, gx + 2, 5, C("glass", 6))
        cv.hline(gx, gx + 2, 6, col)
        cv.px(gx + 1, 7, C("glass", 5))
        cv.px(gx + 1, 8, C("glass", 4))
        cv.hline(gx, gx + 2, 9, C("glass", 6))

    # Front Fluted Pilasters (left x=3..10, right x=53..60, center x=31..32)
    for px0, px1 in ((3, 10), (53, 60)):
        cv.rect(px0 + 1, 15, px1 - 1, 27, KR2)
        for fx in range(px0 + 1, px1, 2):
            cv.vline(fx, 15, 27, KR1)
        cv.vline(px1 if px0 < 20 else px0, 15, 27, GD3)
    cv.rect(31, 15, 32, 27, GD3)
    cv.vline(31, 15, 27, GD4)

    # Left Chilled Wine Display Bay (Cool Cyan Backlight, x=11..30, y=15..27)
    cv.box(11, 15, 30, 27, C("glass", 1), OUT)
    cv.hline(12, 29, 16, C("glass", 6))
    cv.hline(12, 29, 17, C("teal", 4))
    for ry in (20, 24):
        cv.hline(12, 29, ry, C("cedar", 3))
        for bx in (13, 17, 21, 25):
            cv.rect(bx, ry - 2, bx + 2, ry - 1, C("teal", 2))
            cv.px(bx + 1, ry - 2, C("glass", 6))
            cv.px(bx + 1, ry - 1, GD4)
    # Diagonal glass sheen
    cv.line(13, 25, 20, 18, C("glass", 5))
    cv.line(16, 25, 21, 20, C("glass", 4))

    # Right Vintage Wine Display Bay (Warm Amber/Magenta Glow, x=33..52, y=15..27)
    cv.box(33, 15, 52, 27, C("ink", 0), OUT)
    cv.hline(34, 51, 16, GD5)
    cv.hline(34, 51, 17, C("pink", 3))
    for ry in (20, 24):
        cv.hline(34, 51, ry, GD2)
        for bx in (35, 39, 43, 47):
            cv.rect(bx, ry - 2, bx + 2, ry - 1, C("maple", 2))
            cv.px(bx + 1, ry - 2, C("red", 4))
            cv.px(bx + 1, ry - 1, GD5)
    cv.line(36, 25, 43, 18, C("pink", 4))
    cv.line(39, 25, 44, 20, GD4)

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w02-lux-bed.png — 48x48 (3x3, Class A)
# Sleek floating-frame luxury bed glowing softly cyan underneath crisp silk linens.
# ---------------------------------------------------------------------------
def gen_lux_bed() -> Canvas:
    cv = Canvas(48, 48)
    OUT = C("kuro", 0)
    KR1, KR2, KR3 = C("kuro", 1), C("kuro", 2), C("kuro", 3)
    GD2, GD3, GD4, GD5 = C("yellow", 2), C("yellow", 3), C("yellow", 4), C("yellow", 5)
    CW2, CW3, CW4, CW5 = C("coolwhite", 2), C("coolwhite", 3), C("coolwhite", 4), C("coolwhite", 5)
    WH5, WH6 = C("white", 5), C("white", 6)
    NV1, NV2, NV3, NV4 = C("navy", 1), C("navy", 2), C("navy", 3), C("navy", 4)

    # 1) Soft Luminous Cyan Floating Underlight Halo (x=5..42, y=38..46)
    cv.box(6, 41, 41, 46, C("glass", 1), None, rounded=True)
    cv.box(7, 41, 40, 45, C("glass", 3), None, rounded=True)
    cv.rect(8, 41, 39, 44, C("teal", 4))
    cv.rect(10, 41, 37, 43, C("teal", 5))
    cv.hline(11, 36, 42, C("glass", 6))
    cv.hline(15, 32, 42, WH6)
    # Side underglow spill
    for sy in range(36, 43):
        cv.px(5, sy, C("glass", 2))
        cv.px(6, sy, C("teal", 4))
        cv.px(41, sy, C("teal", 4))
        cv.px(42, sy, C("glass", 2))

    # 2) Wide Architectural Headboard & Floating Side Nightstands (x=1..46, y=2..16)
    cv.box(1, 2, 46, 15, KR2, OUT, rounded=True)
    cv.hline(2, 45, 3, KR3)
    cv.hline(2, 45, 4, GD3)
    # Neon ambient light strip embedded in headboard crown
    cv.hline(9, 38, 5, C("glass", 6))
    cv.hline(3, 8, 5, C("pink", 4))
    cv.hline(39, 44, 5, C("pink", 4))
    # Channel-tufted velvet headboard panels (x=8..39, y=6..14)
    cv.rect(8, 6, 39, 13, NV2)
    for cx in range(11, 39, 4):
        cv.vline(cx, 6, 13, NV1)
        cv.vline(cx - 1, 6, 12, NV3)

    # Integrated Left & Right Floating Nightstand Wings (x=1..7 & x=40..46, y=8..18)
    for nx0, nx1, is_left in ((1, 7, True), (40, 46, False)):
        cv.box(nx0, 8, nx1, 18, KR2, OUT)
        cv.rect(nx0 + 1, 9, nx1 - 1, 13, KR3)
        cv.hline(nx0 + 1, nx1 - 1, 14, GD3)
        cv.hline(nx0 + 1, nx1 - 1, 18, C("teal", 4))
        if is_left:
            # Mini warm bedside orb lamp
            cv.rect(3, 8, 5, 10, GD5)
            cv.px(4, 9, WH6)
            cv.hline(3, 5, 11, GD3)
        else:
            # Mini cyan holo-clock
            cv.rect(42, 9, 44, 11, C("glass", 6))
            cv.hline(42, 44, 12, KR1)

    # 3) Floating Bed Platform & Crisp Silk King Mattress (x=7..40, y=13..41)
    cv.box(7, 13, 40, 41, CW4, OUT, rounded=True)

    # Fitted ivory-white top sheet zone (y=13..20)
    cv.rect(8, 13, 39, 20, WH5)
    cv.hline(9, 38, 13, WH6)

    # Four Layered Luxury Pillows
    for px0, px1 in ((10, 22), (25, 37)):
        # Crisp white silk back pillow
        cv.box(px0, 11, px1, 17, WH5, CW2, rounded=True)
        cv.rect(px0 + 1, 12, px1 - 2, 14, WH6)
        # Front deep-navy & gold silk accent bolster
        cv.box(px0 + 2, 15, px1 - 2, 19, NV3, NV1, rounded=True)
        cv.hline(px0 + 3, px1 - 3, 16, NV4)
        cv.vline((px0 + px1) // 2, 15, 19, GD4)

    # Crisp Folded-Back White Silk Duvet Cuff (y=20..22)
    cv.rect(8, 20, 39, 22, WH6)
    cv.hline(8, 39, 22, CW3)

    # Quilted Pearl-Silk Comforter Top Plane (y=23..34)
    cv.rect(8, 23, 39, 34, CW4)
    cv.rect(9, 23, 34, 31, CW5)
    # Subtle box-quilting lines
    for qx in (15, 23, 31):
        cv.vline(qx, 23, 34, CW3)
    cv.hline(8, 39, 27, CW3)

    # Opulent Deep-Navy & Gold Silk Bed Runner (y=28..32)
    cv.rect(8, 28, 39, 32, NV2)
    cv.hline(8, 39, 28, GD4)
    cv.hline(8, 39, 29, NV3)
    cv.hline(8, 39, 32, GD3)
    for rx in range(11, 38, 4):
        cv.px(rx, 30, GD4)

    # Front Vertical Overhang & Sleek Floating Dark-Titanium Frame (y=35..41)
    cv.hline(8, 39, 35, CW5)
    cv.hline(8, 39, 36, CW3)
    cv.hline(8, 39, 37, CW2)
    cv.rect(8, 38, 39, 40, KR2)
    cv.hline(8, 39, 38, GD4)
    cv.hline(26, 39, 38, GD3)
    cv.hline(8, 39, 40, KR1)
    cv.hline(8, 39, 41, OUT)

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w02-lux-bath.png — 48x32 (3x2, Class A)
# Sunken white acrylic jacuzzi tub with glowing aqua underwater LED jets.
# ---------------------------------------------------------------------------
def gen_lux_bath() -> Canvas:
    cv = Canvas(48, 32)
    OUT = C("kuro", 0)
    WH3, WH4, WH5, WH6 = C("white", 3), C("white", 4), C("white", 5), C("white", 6)
    CW1, CW2, CW3, CW4, CW5 = (
        C("coolwhite", 1),
        C("coolwhite", 2),
        C("coolwhite", 3),
        C("coolwhite", 4),
        C("coolwhite", 5),
    )
    GD2, GD3, GD4, GD5 = C("yellow", 2), C("yellow", 3), C("yellow", 4), C("yellow", 5)

    # Outer Jacuzzi Spa Unit Footprint (x=2..45, y=2..30)
    cv.box(2, 2, 45, 30, WH5, OUT, rounded=True)

    # 3/4 Top Acrylic Deck (x=3..44, y=3..20)
    cv.rect(3, 3, 44, 20, WH5)
    cv.hline(4, 43, 3, WH6)
    cv.vline(3, 4, 19, WH6)
    cv.hline(3, 44, 20, WH6)  # crisp front rim catchlight

    # Waterproof Navy Velvet Spa Headrest Pillows on Left & Right Rims
    for hx0, hx1 in ((4, 6), (41, 43)):
        cv.box(hx0, 8, hx1, 16, C("navy", 3), C("navy", 0))
        cv.vline(hx0, 9, 15, C("navy", 4))

    # Sunken Whirlpool Basin (x=8..39, y=6..18)
    cv.box(8, 6, 39, 18, CW3, CW1, rounded=True)
    # Inner Acrylic Step Bench submerged around perimeter
    cv.rect(9, 7, 38, 9, C("glass", 5))
    cv.rect(9, 8, 11, 17, C("glass", 5))
    cv.rect(36, 8, 38, 17, C("glass", 5))

    # Deep Glowing Aqua Whirlpool Water (x=11..36, y=9..17)
    cv.rect(11, 9, 36, 17, C("teal", 3))
    cv.rect(12, 10, 35, 16, C("teal", 4))
    cv.rect(15, 11, 32, 15, C("glass", 5))

    # Underwater Glowing Aqua LED Jets & Shimmering Bubble Plumes
    jets = [(10, 11), (10, 15), (37, 11), (37, 15), (17, 8), (30, 8)]
    for jx, jy in jets:
        cv.px(jx, jy, WH6)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if 9 <= jx + dx <= 38 and 7 <= jy + dy <= 17:
                cv.px(jx + dx, jy + dy, C("glass", 6))

    # Frothy whirlpool caustics & surface sparkles
    cv.hline(14, 20, 11, C("glass", 6))
    cv.hline(27, 33, 15, C("glass", 6))
    cv.hline(19, 28, 13, C("teal", 5))
    for bx, by in ((13, 12), (16, 15), (22, 12), (25, 14), (31, 11), (34, 14)):
        cv.px(bx, by, WH6)

    # Brushed-Gold Waterfall Faucet & Digital Touch Panel (x=19..29, y=2..7)
    cv.box(19, 2, 25, 5, GD3, C("yellow", 1))
    cv.rect(20, 3, 24, 4, GD5)
    # Waterfall aqua stream pouring into tub
    cv.rect(21, 5, 23, 8, C("glass", 6))
    cv.vline(22, 5, 8, WH6)
    # Digital spa controller pad (x=27..32, y=3..5)
    cv.rect(27, 3, 32, 5, C("kuro", 1))
    cv.px(28, 4, C("teal", 5))
    cv.px(30, 4, C("pink", 4))
    cv.px(31, 4, GD4)

    # Front Architectural Skirt & Neon Mood Cove (x=3..44, y=21..29)
    cv.hline(3, 44, 21, CW4)
    cv.hline(3, 44, 22, CW3)
    cv.hline(3, 44, 23, CW1)
    # Recessed dark-titanium mood-light channel (y=24..27)
    cv.rect(4, 24, 43, 27, C("kuro", 1))
    # Glowing neon cyan center + neon magenta side mood wings
    cv.hline(5, 11, 25, C("pink", 4))
    cv.hline(5, 11, 26, C("pink", 3))
    cv.hline(12, 35, 25, C("glass", 6))
    cv.hline(12, 35, 26, C("teal", 4))
    cv.hline(36, 42, 25, C("pink", 4))
    cv.hline(36, 42, 26, C("pink", 3))
    # Lower acrylic/marble plinth (y=28..29)
    cv.hline(3, 44, 28, CW4)
    cv.hline(3, 44, 29, CW2)

    return cv


# ---------------------------------------------------------------------------
# 5. cp-w02-lux-aqua.png — 64x48 (4x3, Class A)
# Illuminated glass wall aquarium glowing with neon cyan jellyfish and corals.
# ---------------------------------------------------------------------------
def gen_lux_aqua() -> Canvas:
    cv = Canvas(64, 48)
    OUT = C("kuro", 0)
    KR1, KR2, KR3 = C("kuro", 1), C("kuro", 2), C("kuro", 3)
    GD2, GD3, GD4, GD5 = C("yellow", 2), C("yellow", 3), C("yellow", 4), C("yellow", 5)
    WH6 = C("white", 6)

    # 1) Top Architectural Lighting Hood (x=2..61, y=2..11)
    cv.box(2, 2, 61, 11, KR2, OUT, rounded=True)
    cv.rect(3, 3, 60, 7, KR3)
    cv.hline(4, 50, 3, C("steel", 4))
    # Recessed glowing LED light slots on 3/4 top hood plane
    for lx0, lx1 in ((7, 20), (25, 38), (43, 56)):
        cv.box(lx0, 4, lx1, 6, C("glass", 5), KR1)
        cv.hline(lx0 + 1, lx1 - 1, 5, C("glass", 6))
    # Front hood fascia & brushed-gold trim
    cv.rect(3, 8, 60, 10, KR1)
    cv.hline(3, 60, 8, KR2)
    cv.hline(3, 60, 11, GD4)
    cv.hline(42, 60, 11, GD3)

    # 2) Panoramic Glass Tank (x=3..60, y=12..35)
    cv.box(3, 12, 60, 35, C("navy", 0), C("glass", 0))
    # Abyssal water depth bands
    cv.rect(5, 13, 58, 18, C("glass", 2))
    cv.rect(5, 19, 58, 25, C("blue", 1))
    cv.rect(5, 26, 58, 33, C("navy", 1))
    # Shimmering 3/4 top water meniscus plane (y=12..14)
    cv.hline(5, 58, 12, C("glass", 6))
    cv.hline(5, 58, 13, C("teal", 4))
    for mx in range(8, 57, 6):
        cv.hline(mx, mx + 2, 13, WH6)
    # Thick vertical side glass refraction columns
    cv.vline(4, 12, 34, C("glass", 6))
    cv.vline(5, 12, 34, C("glass", 4))
    cv.vline(58, 12, 34, C("glass", 3))
    cv.vline(59, 12, 34, C("glass", 5))

    # Reef seabed & volcanic substrate (y=32..34)
    cv.rect(6, 33, 57, 34, KR1)
    for sx in range(7, 56, 3):
        cv.px(sx, 33, C("teal", 2))

    # Holo-Corals along the reef bed
    # Neon magenta branching staghorn corals (left & right-center)
    for cx in (10, 39):
        cv.line(cx, 33, cx, 27, C("pink", 3))
        cv.line(cx, 30, cx - 3, 27, C("pink", 4))
        cv.line(cx, 29, cx + 3, 26, C("pink", 4))
        cv.line(cx + 2, 33, cx + 4, 29, C("pink", 3))
        for tx, ty in ((cx, 26), (cx - 3, 26), (cx + 3, 25), (cx + 4, 28)):
            cv.px(tx, ty, C("pink", 5))

    # Glowing golden-amber sea fan coral (x=22..28, y=27..33)
    for dx in (-2, 0, 2):
        cv.line(25, 33, 25 + dx, 28, C("orange", 4))
        cv.px(25 + dx, 27, GD5)
    cv.px(23, 29, GD4)
    cv.px(27, 29, GD4)

    # Luminous emerald-cyan tube corals (x=51..56, y=27..33)
    for tx, th in ((51, 29), (53, 27), (55, 28)):
        cv.vline(tx, th, 33, C("teal", 3))
        cv.px(tx, th, C("teal", 5))
        cv.px(tx, th - 1, WH6)

    # 3 Bioluminescent Neon Cyan Jellyfish
    def draw_jelly(cx: int, cy: int, wide: bool = False) -> None:
        rx = 4 if wide else 3
        # Glowing bell dome
        cv.fill_ellipse(cx, cy, rx, 2.4, C("teal", 4))
        cv.fill_ellipse(cx, cy - 0.5, rx - 1, 1.6, C("glass", 6))
        cv.rect(cx - 1, cy - 1, cx + 1, cy, WH6)
        cv.hline(cx - rx, cx + rx, cy + 1, C("teal", 5))
        # Frilled magenta/cyan bell margin
        for fx in range(cx - rx + 1, cx + rx, 2):
            cv.px(fx, cy + 2, C("pink", 4))
        # Flowing bioluminescent tentacles
        offsets = (-2, -1, 0, 1, 2) if wide else (-2, 0, 2)
        for idx, ox in enumerate(offsets):
            tcol = C("teal", 5) if idx % 2 == 0 else C("pink", 4)
            length = 7 if idx % 2 == 0 else 6
            for dy in range(3, 3 + length):
                sway = 1 if ((dy + idx) % 4 in (1, 2)) else 0
                cv.px(cx + ox + sway, cy + dy, tcol if dy < 7 else C("glass", 4))

    draw_jelly(17, 19, wide=False)
    draw_jelly(32, 17, wide=True)
    draw_jelly(47, 20, wide=False)

    # Micro bubbles & subtle glass specular streaks
    for bx, by in ((13, 16), (24, 22), (25, 18), (38, 21), (42, 16), (53, 23)):
        cv.px(bx, by, WH6)
    cv.line(7, 22, 11, 18, C("glass", 5))
    cv.line(51, 19, 55, 15, C("glass", 5))

    # 3) Lower Architectural Cabinet Base (x=2..61, y=36..46)
    cv.box(2, 36, 61, 46, KR1, OUT, rounded=True)
    cv.hline(3, 60, 36, GD4)
    cv.hline(40, 60, 36, GD3)
    # 4 recessed dark-steel cabinet panels with gold handles
    for dx0, dx1 in ((4, 16), (17, 29), (34, 46), (47, 59)):
        cv.box(dx0, 38, dx1, 43, KR2, OUT)
        cv.hline(dx0 + 4, dx1 - 4, 39, GD4)
    # Center cyan telemetry readout (x=30..33, y=38..43)
    cv.box(30, 38, 33, 43, OUT, KR2)
    cv.rect(31, 39, 32, 40, C("teal", 5))
    cv.rect(31, 41, 32, 42, C("pink", 4))
    # Cyan floor underglow
    cv.hline(5, 58, 45, C("teal", 4))
    cv.hline(14, 49, 45, C("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w02-lux-art.png — 32x48 (2x3, Class A)
# Gallery plinth projecting a shimmering golden geometric holographic sculpture.
# ---------------------------------------------------------------------------
def gen_lux_art() -> Canvas:
    cv = Canvas(32, 48)
    OUT = C("kuro", 0)
    KR1, KR2, KR3 = C("kuro", 1), C("kuro", 2), C("kuro", 3)
    GD0, GD1, GD2, GD3, GD4, GD5 = (
        C("yellow", 0),
        C("yellow", 1),
        C("yellow", 2),
        C("yellow", 3),
        C("yellow", 4),
        C("yellow", 5),
    )
    OR2, OR3, OR4 = C("orange", 2), C("orange", 3), C("orange", 4)
    WH6 = C("white", 6)

    # 1) Gallery Obsidian & Smoked-Glass Plinth (x=4..27, y=25..46)
    # Stepped base (x=4..27, y=42..46)
    cv.box(4, 42, 27, 46, KR2, OUT, rounded=True)
    cv.hline(5, 26, 43, KR3)
    cv.hline(5, 26, 45, C("teal", 4))
    cv.hline(9, 22, 45, C("glass", 6))

    # Vertical display column (x=6..25, y=31..42)
    cv.box(6, 31, 25, 42, KR1, OUT)
    cv.rect(7, 32, 11, 41, KR2)
    # Brushed gold vertical inlay strips
    cv.vline(8, 32, 41, GD4)
    cv.vline(23, 32, 41, GD3)
    # Illuminated museum placard (x=12..19, y=35..38)
    cv.box(12, 35, 19, 38, OUT, GD3)
    cv.hline(13, 18, 36, C("glass", 6))
    cv.hline(13, 16, 37, GD4)

    # 3/4 Top Emitter Deck (x=5..26, y=25..31)
    cv.box(5, 25, 26, 31, KR2, OUT, rounded=True)
    cv.rect(6, 26, 25, 28, KR3)
    cv.hline(6, 25, 31, GD4)
    cv.hline(17, 25, 31, GD3)
    # Recessed Holographic Projector Lens
    cv.box(9, 27, 22, 30, C("teal", 3), GD3)
    cv.rect(11, 28, 20, 29, C("glass", 6))
    cv.hline(13, 18, 28, WH6)

    # 2) Projection Light Rays rising from lens (y=19..27)
    for rx, col in ((11, C("glass", 3)), (13, C("teal", 4)), (16, C("glass", 5)), (18, C("teal", 4)), (20, C("glass", 3))):
        for ry in range(20, 28, 2):
            cv.px(rx, ry, col)

    # 3) Shimmering Golden Geometric Holographic Sculpture (Octahedron + Orbit Ring, y=2..23)
    # Back arc of cyan holographic orbital ring
    back_ring = [(6, 14), (7, 12), (9, 11), (22, 9), (24, 10), (25, 12)]
    for x, y in back_ring:
        cv.px(x, y, C("teal", 4))

    # Faceted 3D Golden Octahedron (apex (15,2)-(16,2), equator y=12, nadir (15,22)-(16,22))
    for y in range(3, 22):
        if y <= 12:
            half = int(round((y - 2) * 0.72))
        else:
            half = int(round((22 - y) * 0.72))
        x_left = 15 - half
        x_right = 16 + half
        for x in range(x_left, x_right + 1):
            is_edge = x in (x_left, x_right)
            if y <= 12:
                if x <= 15:
                    col = GD5 if (x + y) % 3 != 0 else GD4
                else:
                    col = GD3 if (x - y) % 3 != 0 else OR4
            else:
                if x <= 15:
                    col = GD3 if y < 18 else OR3
                else:
                    col = OR2 if y < 18 else GD1
            if is_edge:
                col = GD4 if (x <= 15 and y <= 12) else GD1
            cv.px(x, y, col)

    # Crisp geometric facet ridges & vertex sparkles
    cv.vline(15, 2, 22, GD5)
    cv.vline(16, 3, 21, GD3)
    cv.hline(8, 15, 12, WH6)
    cv.hline(16, 23, 12, GD4)
    # Outer crisp contour of golden crystal (dark bronze/gold, zero pure black)
    cv.line(15, 2, 7, 12, GD2)
    cv.line(16, 2, 24, 12, GD1)
    cv.line(7, 12, 15, 22, GD1)
    cv.line(24, 12, 16, 22, GD0)
    cv.px(15, 2, WH6)
    cv.px(16, 2, GD5)
    cv.px(12, 8, WH6)
    cv.px(13, 7, WH6)

    # Front arc of cyan-gold holographic orbital ring passing across crystal
    front_ring = [
        (5, 15), (6, 16), (8, 17), (10, 17), (12, 17), (14, 16),
        (16, 16), (18, 15), (20, 15), (22, 14), (24, 13), (26, 12),
    ]
    for idx, (x, y) in enumerate(front_ring):
        cv.px(x, y, WH6 if idx in (5, 6) else C("glass", 6))
        if idx % 2 == 0:
            cv.px(x, y + 1, C("teal", 4))

    # Floating golden holographic micro-satellite diamonds
    for sx, sy in ((6, 6), (25, 5), (25, 19)):
        cv.px(sx, sy, WH6)
        cv.px(sx - 1, sy, GD4)
        cv.px(sx + 1, sy, GD3)
        cv.px(sx, sy - 1, GD5)
        cv.px(sx, sy + 1, OR3)

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w02-lux-piano.png — 48x48 (3x3, Class A)
# Futuristic clear acrylic grand piano with illuminated glowing keys.
# ---------------------------------------------------------------------------
def gen_lux_piano() -> Canvas:
    cv = Canvas(48, 48)
    OUT = C("glass", 0)
    DK = C("kuro", 0)
    GL2, GL3, GL4, GL5, GL6 = (
        C("glass", 2),
        C("glass", 3),
        C("glass", 4),
        C("glass", 5),
        C("glass", 6),
    )
    GD1, GD2, GD3, GD4, GD5 = (
        C("yellow", 1),
        C("yellow", 2),
        C("yellow", 3),
        C("yellow", 4),
        C("yellow", 5),
    )
    WH5, WH6 = C("white", 5), C("white", 6)

    # 1) Back & Front Clear-Acrylic Pillar Legs + Center Brushed-Gold Pedal Lyre
    # Left & Right front acrylic legs (x=6..9 & x=38..41, y=31..41)
    for lx in (6, 38):
        cv.box(lx, 31, lx + 3, 41, GL4, OUT)
        cv.vline(lx + 1, 32, 39, GL6)
        cv.vline(lx + 2, 32, 39, C("teal", 4))
        cv.rect(lx, 40, lx + 3, 41, GD4)
    # Rear bass leg peeking on left (x=10..12, y=28..35)
    cv.box(10, 28, 12, 35, GL3, OUT)
    cv.hline(10, 12, 35, GD3)

    # Center Brushed-Gold Pedal Lyre (x=21..26, y=31..39)
    cv.box(21, 31, 26, 38, GD3, GD1)
    cv.vline(22, 32, 37, GD5)
    cv.vline(25, 32, 37, GD4)
    cv.rect(23, 32, 24, 36, GL2)

    # 2) S-Curved Grand Piano Body (3/4 Top View, y=2..24)
    curve_bounds: dict[int, tuple[int, int]] = {
        2: (10, 19),
        3: (7, 22),
        4: (5, 24),
        5: (5, 25),
        6: (5, 25),
        7: (5, 26),
        8: (5, 26),
        9: (5, 27),
        10: (5, 28),
        11: (5, 30),
        12: (5, 33),
        13: (5, 37),
        14: (5, 40),
        15: (5, 41),
        16: (5, 42),
        17: (5, 42),
        18: (5, 42),
        19: (5, 42),
        20: (5, 42),
        21: (5, 42),
        22: (5, 42),
        23: (5, 42),
    }

    # Fill translucent clear-acrylic interior & icy refractive rim
    for y, (x0, x1) in curve_bounds.items():
        for x in range(x0, x1 + 1):
            cv.px(x, y, GL3 if (x + y) % 5 != 0 else GL4)
        cv.px(x0, y, OUT)
        cv.px(x1, y, OUT)
        if x0 + 1 < x1:
            cv.px(x0 + 1, y, GL6)
            cv.px(x1 - 1, y, GL5)
    for x in range(10, 20):
        cv.px(x, 2, OUT)
        cv.px(x, 3, GL6)
    # Trace smooth S-curve outline transitions so there are no gaps
    prev_x1 = curve_bounds[2][1]
    for y in range(3, 24):
        cur_x1 = curve_bounds[y][1]
        if cur_x1 > prev_x1 + 1:
            cv.hline(prev_x1, cur_x1, y - 1, OUT)
            cv.hline(prev_x1, cur_x1 - 1, y, GL6)
        prev_x1 = cur_x1

    # Gleaming Brushed-Gold Cast-Iron Harp & Strings visible inside Clear Acrylic Lid!
    for y in range(5, 20):
        hx1 = min(curve_bounds[y][1] - 3, 22 + max(0, (y - 10) * 2))
        for x in range(8, hx1 + 1):
            if y in (5, 19) or x == 8:
                cv.px(x, y, GD4)
            elif (x - 8) % 2 == 0:
                cv.px(x, y, GD3)
            else:
                cv.px(x, y, C("orange", 3))
    # Diagonal gold overstrung bass bridge & harp soundholes
    cv.line(9, 6, 29, 19, GD5)
    cv.line(9, 7, 28, 19, GD4)
    for sx, sy in ((20, 8), (24, 12), (33, 16), (37, 17)):
        cv.rect(sx, sy, sx + 1, sy + 1, GL2)
        cv.px(sx - 1, sy, GD5)

    # Neon-Cyan Auto-Player Optical Solenoid Bar inside piano (x=8..39, y=20..21)
    cv.hline(8, 39, 20, C("teal", 5))
    cv.hline(8, 39, 21, GL5)
    for ax in range(9, 39, 4):
        cv.px(ax, 20, WH6)

    # Glossy Clear-Acrylic Lid Diagonal Specular Reflections
    cv.line(9, 14, 19, 4, WH6)
    cv.line(12, 15, 21, 6, GL6)
    cv.line(25, 19, 33, 13, WH6)

    # Floating Holographic Sheet-Music Stand (x=15..32, y=16..20)
    cv.box(15, 16, 32, 20, GL5, GL2)
    cv.hline(16, 31, 17, WH6)
    for mx in range(17, 31, 2):
        cv.px(mx, 18, GD5 if mx % 4 == 1 else C("pink", 4))
    cv.hline(16, 31, 20, GD4)

    # 3) Illuminated Self-Playing Keybed & Front Acrylic Rim (x=4..43, y=23..31)
    cv.box(4, 23, 43, 31, GL4, OUT)
    # Left & Right Acrylic/Gold Cheek Blocks
    for cx0, cx1 in ((4, 7), (40, 43)):
        cv.box(cx0, 23, cx1, 31, C("kuro", 2), DK)
        cv.hline(cx0 + 1, cx1 - 1, 24, GL6)
        cv.hline(cx0 + 1, cx1 - 1, 30, GD4)

    # Self-Playing Glowing Keyboard (x=8..39, y=24..28)
    active_cyan = {11, 16, 22, 28, 34}
    active_pink = {14, 25, 31}
    for kx in range(8, 40):
        if kx in active_cyan:
            kcol = GL6
            tip = C("teal", 5)
        elif kx in active_pink:
            kcol = C("pink", 5)
            tip = C("pink", 4)
        else:
            kcol = WH6 if kx % 2 == 0 else WH5
            tip = C("coolwhite", 4)
        cv.vline(kx, 24, 27, kcol)
        cv.px(kx, 28, tip)
    # Ebony black keys in 2-3 musical pattern (y=24..26)
    for octave_x in (9, 20, 31):
        for off in (0, 2, 5, 7, 9):
            bx = octave_x + off
            if bx < 39:
                cv.vline(bx, 24, 25, C("teal", 4) if bx in (14, 25, 36) else DK)

    # Front Acrylic & Gold Keybed Apron (y=29..31)
    cv.hline(8, 39, 29, GD4)
    cv.hline(8, 39, 30, GL5)
    cv.hline(5, 42, 31, OUT)

    # 4) Matching Velvet & Clear-Acrylic Floating Duet Bench (x=13..34, y=37..46)
    cv.box(13, 37, 34, 42, C("navy", 3), DK, rounded=True)
    cv.hline(14, 33, 38, C("navy", 4))
    for tx in (18, 23, 29):
        cv.px(tx, 39, C("navy", 1))
        cv.px(tx - 1, 38, C("navy", 5))
    cv.hline(14, 33, 41, GD4)
    # Glowing clear-acrylic bench slab legs
    for blx in (14, 31):
        cv.box(blx, 42, blx + 2, 46, GL5, OUT)
        cv.vline(blx + 1, 42, 45, WH6)
    cv.hline(17, 30, 45, C("teal", 4))

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w02-lux-fire.png — 48x32 (3x2, Class A)
# Sleek linear glass hearth displaying a crisp ribbon of golden-orange flame.
# ---------------------------------------------------------------------------
def gen_lux_fire() -> Canvas:
    cv = Canvas(48, 32)
    OUT = C("kuro", 0)
    KR1, KR2, KR3, KR4 = C("kuro", 1), C("kuro", 2), C("kuro", 3), C("kuro", 4)
    GD2, GD3, GD4, GD5 = C("yellow", 2), C("yellow", 3), C("yellow", 4), C("yellow", 5)
    OR2, OR3, OR4, OR5 = C("orange", 2), C("orange", 3), C("orange", 4), C("orange", 5)
    RD2, RD3, RD4 = C("red", 2), C("red", 3), C("red", 4)
    WH6 = C("white", 6)

    # 1) 3/4 Top Polished Marble & Titanium Mantel Cap (x=2..45, y=2..9)
    cv.box(2, 2, 45, 9, KR2, OUT, rounded=True)
    cv.rect(3, 3, 44, 6, KR3)
    cv.hline(4, 36, 3, KR4)
    # Subtle marble veins on top cap
    cv.line(6, 4, 12, 8, C("coolwhite", 3))
    cv.line(33, 3, 40, 8, C("coolwhite", 2))
    # Linear heat exhaust vent slot
    cv.box(10, 5, 37, 6, OUT, KR1)
    for vx in range(12, 36, 3):
        cv.px(vx, 5, OR2)
    # Brushed-gold mantel cornice trim
    cv.hline(3, 44, 9, GD4)
    cv.hline(32, 44, 9, GD3)

    # 2) Panoramic Tempered-Glass Firebox (x=2..45, y=10..22)
    cv.box(2, 10, 45, 22, C("ink", 0), OUT)
    # Left & Right structural dark-steel & gold mullions (x=2..5 & x=42..45)
    for mx0, mx1 in ((2, 5), (42, 45)):
        cv.box(mx0, 10, mx1, 22, KR2, OUT)
        cv.vline(mx0 + 1, 11, 21, KR3)
        cv.vline(mx1 if mx0 < 10 else mx0, 10, 22, GD3)

    # Glass enclosure top/side refractive edges
    cv.hline(6, 41, 10, C("glass", 4))
    cv.vline(6, 10, 21, C("glass", 5))
    cv.vline(41, 10, 21, C("glass", 4))

    # Glowing Crushed-Obsidian & Ember Bed (x=7..40, y=20..21)
    for x in range(7, 41):
        ecol = OR4 if x % 3 == 0 else (RD4 if x % 2 == 0 else GD4)
        cv.px(x, 20, ecol)
        cv.px(x, 21, RD3 if x % 2 == 0 else OR3)

    # Crisp Dancing Ribbon of Golden-Orange Plasma Flame (x=8..39, y=12..19)
    flame_heights = [
        2, 4, 6, 4, 3, 7, 5, 3, 6, 8, 6, 4, 7, 5, 4, 8,
        6, 4, 7, 6, 3, 6, 8, 5, 4, 7, 5, 3, 6, 5, 4, 2,
    ]
    for idx, fh in enumerate(flame_heights):
        x = 8 + idx
        top_y = max(11, 20 - fh)
        for y in range(top_y, 20):
            depth = 19 - y  # 0 at base, fh-1 at tip
            if y == 19:
                col = WH6 if idx % 3 == 1 else GD5
            elif y == 18:
                col = GD5 if fh >= 5 else GD4
            elif depth >= fh - 1:
                col = RD2 if fh <= 3 else RD4
            elif depth == fh - 2:
                col = OR3
            else:
                col = OR5 if (x + y) % 2 == 0 else GD4
            cv.px(x, y, col)

    # Tempered glass front specular streak
    cv.line(9, 17, 14, 12, C("glass", 5))
    cv.line(34, 16, 38, 12, C("glass", 5))

    # 3) Cantilevered Dark-Marble Hearth Ledge & Base (x=1..46, y=23..30)
    cv.box(1, 23, 46, 30, KR1, OUT, rounded=True)
    # 3/4 Hearth top ledge bathed in warm golden-orange firelight!
    cv.hline(2, 45, 23, KR3)
    cv.hline(8, 39, 23, OR4)
    cv.hline(12, 35, 23, GD4)
    cv.hline(2, 45, 24, KR2)
    cv.hline(9, 38, 24, OR2)
    cv.hline(2, 45, 25, GD3)

    # Lower recessed base cabinet (y=26..29)
    cv.rect(3, 26, 44, 28, KR2)
    cv.hline(3, 44, 28, KR1)
    # Smart plasma controller status LEDs on right
    cv.px(39, 27, C("teal", 5))
    cv.px(41, 27, GD5)
    cv.hline(5, 42, 29, OUT)

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w02-lux-lamp.png — 32x48 (2x3, Class A)
# Minimalist brushed-gold sweeping arc floor lamp with warm glowing globe.
# ---------------------------------------------------------------------------
def gen_lux_lamp() -> Canvas:
    cv = Canvas(32, 48)
    OUT = C("kuro", 0)
    KR1, KR2, KR3, KR4 = C("kuro", 1), C("kuro", 2), C("kuro", 3), C("kuro", 4)
    GD0, GD1, GD2, GD3, GD4, GD5 = (
        C("yellow", 0),
        C("yellow", 1),
        C("yellow", 2),
        C("yellow", 3),
        C("yellow", 4),
        C("yellow", 5),
    )
    OR2, OR3, OR4 = C("orange", 2), C("orange", 3), C("orange", 4)
    WH6 = C("white", 6)

    # 1) Sculpted Nero-Marble Counterweight Base (x=4..15, y=33..46)
    # 3/4 Top face of block/cylinder base (y=33..37)
    cv.box(4, 33, 15, 46, KR2, OUT, rounded=True)
    cv.rect(5, 34, 14, 37, KR3)
    cv.hline(6, 12, 34, KR4)
    # Front vertical shading of marble monolith (y=38..45)
    cv.rect(5, 38, 7, 44, KR3)
    cv.rect(8, 38, 11, 44, KR2)
    cv.rect(12, 38, 14, 44, KR1)
    # Crisp white marble mineral veining
    cv.line(6, 35, 10, 37, C("coolwhite", 4))
    cv.line(10, 38, 13, 43, C("coolwhite", 3))
    cv.line(5, 41, 8, 44, C("coolwhite", 2))
    # Brushed-gold plinth ring & cyan smart-dimmer collar
    cv.hline(5, 14, 45, GD3)
    cv.hline(5, 9, 45, GD4)
    cv.box(7, 34, 11, 36, GD4, GD1)
    cv.hline(8, 10, 36, C("teal", 5))

    # 2) Vertical & Sweeping Brushed-Gold Arc Stem
    # Vertical shaft rising from marble base (x=8..10, y=15..34)
    cv.vline(7, 15, 33, GD0)
    cv.vline(8, 14, 34, GD5)
    cv.vline(9, 14, 34, GD3)
    cv.vline(10, 16, 33, GD0)
    # Telescopic gold collar joint at y=24..26
    cv.rect(7, 24, 10, 26, GD4)
    cv.hline(7, 10, 24, WH6)
    cv.hline(7, 10, 26, GD1)

    # Smooth Sweeping Parabolic Gold Arch from (8,14) over crown (17,3) down to (24,11)
    arc_pts = [
        (8, 13), (9, 11), (9, 10), (10, 8), (11, 7), (12, 6),
        (13, 5), (15, 4), (17, 4), (19, 4), (21, 5), (22, 6),
        (23, 8), (24, 10), (24, 11),
    ]
    # Dark bronze contour behind arc
    for ax, ay in arc_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(ax + dx, ay + dy, GD0)
    # Gleaming top-left lit gold metal core
    for idx, (ax, ay) in enumerate(arc_pts):
        cv.px(ax, ay, GD5 if idx < 10 else GD4)
        if ay <= 6:
            cv.px(ax, ay + 1, GD3)
        else:
            cv.px(ax + (1 if ax < 16 else -1), ay, GD3)
    cv.hline(15, 19, 4, WH6)

    # 3) Warm Glowing Opal Globe & Perforated Brushed-Gold Shade Cap (x=18..29, y=11..23)
    # Lower glowing opal glass sphere (cx=23.5, cy=17.5, rx=5.2, ry=5.0)
    cv.fill_ellipse(23.5, 17.5, 5.3, 5.1, OR3)
    cv.fill_ellipse(23.5, 17.5, 4.5, 4.3, GD4)
    cv.fill_ellipse(23.2, 17.2, 3.6, 3.5, C("cream", 5))
    cv.fill_ellipse(23.0, 17.0, 2.5, 2.4, GD5)
    cv.rect(21, 16, 24, 18, WH6)
    # Warm bronze contour only on outer rim so globe stays luminous
    for gx in range(20, 28):
        cv.px(gx, 23, GD1)
    cv.px(18, 17, GD1)
    cv.px(18, 18, GD1)
    cv.px(29, 17, GD1)
    cv.px(29, 18, GD1)

    # Brushed-gold upper dome cap fitting snugly over globe (y=11..15)
    cv.hline(22, 25, 11, GD0)
    cv.hline(20, 27, 12, GD4)
    cv.hline(21, 24, 12, GD5)
    cv.hline(19, 28, 13, GD3)
    cv.hline(19, 23, 13, GD5)
    cv.hline(18, 29, 14, GD3)
    cv.hline(19, 28, 15, GD2)
    # Perforated light pinholes in gold cap
    for px_x in (21, 24, 26):
        cv.px(px_x, 13, WH6)
    # Outline cap edges
    cv.px(19, 12, GD0)
    cv.px(28, 12, GD0)
    cv.px(18, 13, GD0)
    cv.px(29, 13, GD0)

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w02-lux-rug.png — 64x32 (4x2, Class C, decal=true)
# Walkable plush dark cream-and-gold geometric luxury penthouse rug.
# ---------------------------------------------------------------------------
def gen_lux_rug() -> Canvas:
    cv = Canvas(64, 32)
    CR0, CR1, CR2, CR3, CR4, CR5 = (
        C("cream", 0),
        C("cream", 1),
        C("cream", 2),
        C("cream", 3),
        C("cream", 4),
        C("cream", 5),
    )
    ST1, ST2, ST3, ST4 = C("straw", 1), C("straw", 2), C("straw", 3), C("straw", 4)
    GD2, GD3, GD4 = C("yellow", 2), C("yellow", 3), C("yellow", 4)

    # Fine gold-and-cream woven tassels on left (x=0..1) and right (x=62..63)
    for y in range(2, 30):
        if y % 2 == 0:
            cv.px(0, y, CR4)
            cv.px(1, y, GD3)
            cv.px(62, y, GD3)
            cv.px(63, y, CR3)
        else:
            cv.px(1, y, CR2)
            cv.px(62, y, CR2)

    # Main Plush Rug Body (x=2..61, y=1..30)
    cv.box(2, 1, 61, 30, CR2, CR1)
    # Subtle 1px grounded plush thickness at south edge
    cv.hline(2, 61, 30, CR0)
    cv.hline(3, 60, 2, CR3)

    # Calm woven wool pile micro-texture across field (walkable low-contrast figure-ground)
    for y in range(2, 29):
        for x in range(3, 61):
            v = (x * 7 + y * 13) % 11
            if v in (0, 1, 2):
                cv.px(x, y, CR3)
            elif v == 3:
                cv.px(x, y, ST3)
            else:
                cv.px(x, y, CR2)

    # Outer Art-Deco Gold-Thread Double Geometric Frame (x=5..58, y=4..27)
    cv.box(5, 4, 58, 27, None, GD3)
    cv.hline(5, 58, 4, GD4)
    cv.box(6, 5, 57, 26, None, ST2)
    cv.box(8, 7, 55, 24, None, GD3)

    # Stepped Art-Deco Corner Frets
    for cx, cy, sx, sy in ((5, 4, 1, 1), (58, 4, -1, 1), (5, 27, 1, -1), (58, 27, -1, -1)):
        cv.rect(cx + sx * 1, cy + sy * 1, cx + sx * 5, cy + sy * 4, CR1)
        cv.box(cx + sx * 1, cy + sy * 1, cx + sx * 5, cy + sy * 4, None, GD4)
        cv.px(cx + sx * 3, cy + sy * 2, GD4)

    # Left & Right Symmetrical Art-Deco Chevron/Key Motifs (x=11..19 & x=44..52, y=10..21)
    for wx0, wx1 in ((11, 19), (44, 52)):
        cv.box(wx0, 10, wx1, 21, CR1, GD3)
        cv.box(wx0 + 2, 12, wx1 - 2, 19, CR3, GD4)
        mid_x = (wx0 + wx1) // 2
        cv.vline(mid_x, 10, 21, GD4)
        cv.hline(wx0, wx1, 15, GD4)
        cv.hline(wx0, wx1, 16, GD3)

    # Central Interlocking Gold Geometric Octagonal Medallion (x=23..40, y=8..23)
    cv.box(23, 9, 40, 22, CR1, GD4, rounded=True)
    cv.box(25, 10, 38, 21, CR3, GD3)
    # Inner gold diamond & compass star
    cx0, cy0 = 31, 15
    for r, col in ((6, GD3), (4, CR1), (3, GD4), (1, CR5)):
        for dy in range(-r, r + 1):
            span = (r - abs(dy)) * 2
            cv.hline(cx0 - span // 2, cx0 + 1 + span // 2, cy0 + dy, col)
    # Horizontal gold thread linking wings to center medallion
    cv.hline(20, 22, 15, GD4)
    cv.hline(20, 22, 16, GD3)
    cv.hline(41, 43, 15, GD4)
    cv.hline(41, 43, 16, GD3)

    return cv


# ---------------------------------------------------------------------------
# Preview Contact Sheet Builder (5x2 grid, 4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
def build_preview_4x(items: list[tuple[str, Image.Image]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), C("kuro", 0))
    draw = ImageDraw.Draw(sheet)

    for idx, (filename, im) in enumerate(items):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=C("kuro", 1),
            outline=C("kuro", 3),
        )
        # Checkerboard stage so binary transparency is clear
        st_x0, st_y0, st_x1, st_y1 = x0 + 12, y0 + 28, x0 + cell_w - 13, y0 + cell_h - 13
        tile = 12
        for ty in range(st_y0, st_y1, tile):
            for tx in range(st_x0, st_x1, tile):
                cc = C("kuro", 2) if ((tx // tile) + (ty // tile)) % 2 == 0 else C("kuro", 1)
                draw.rectangle([tx, ty, min(tx + tile - 1, st_x1), min(ty + tile - 1, st_y1)], fill=cc)
        draw.rectangle([st_x0, st_y0, st_x1, st_y1], outline=C("kuro", 4))

        w, h = im.size
        stem = filename.replace(".png", "")
        draw.text((x0 + 14, y0 + 11), f"{idx + 1}. {stem} ({w}x{h})", fill=C("coolwhite", 5))

        # 4x NEAREST main sprite centered
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = st_x0 + ((st_x1 - st_x0 + 1) - im4.width) // 2
        py = st_y0 + ((st_y1 - st_y0 + 1) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset badge in top-right corner of stage
        in_x = st_x1 - w - 8
        in_y = st_y0 + 6
        draw.rectangle(
            [in_x - 3, in_y - 3, in_x + w + 2, in_y + h + 2],
            fill=C("kuro", 0),
            outline=C("yellow", 3),
        )
        sheet.alpha_composite(im, (in_x, in_y))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("cp-w02-lux-sofa.png", (64, 48), gen_lux_sofa),
        ("cp-w02-lux-bar.png", (64, 32), gen_lux_bar),
        ("cp-w02-lux-bed.png", (48, 48), gen_lux_bed),
        ("cp-w02-lux-bath.png", (48, 32), gen_lux_bath),
        ("cp-w02-lux-aqua.png", (64, 48), gen_lux_aqua),
        ("cp-w02-lux-art.png", (32, 48), gen_lux_art),
        ("cp-w02-lux-piano.png", (48, 48), gen_lux_piano),
        ("cp-w02-lux-fire.png", (48, 32), gen_lux_fire),
        ("cp-w02-lux-lamp.png", (32, 48), gen_lux_lamp),
        ("cp-w02-lux-rug.png", (64, 32), gen_lux_rug),
    ]
    rendered: list[tuple[str, Image.Image]] = []
    for fname, (ew, eh), fn in specs:
        cv = fn()
        assert (cv.w, cv.h) == (ew, eh), f"{fname}: expected {ew}x{eh}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / fname
        im = cv.save(out_p)
        rendered.append((fname, im))
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({ew}x{eh})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)} (5x2 4x+1x contact sheet)")


if __name__ == "__main__":
    main()
