#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c08_b09
(크리에이티브·디자인·스타트업 보드·장비 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0px)
Perspective: Strict Form-Class A/B/C 3/4 Orthographic top-down RPG pixel art.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

with PALETTE_PATH.open("r", encoding="utf-8") as f:
    PALETTE_DATA = json.load(f)

RAMPS: dict[str, list[str]] = PALETTE_DATA["ramps"]


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB: set[tuple[int, int, int]] = set()
for _ramp in RAMPS.values():
    for _hx in _ramp:
        _rgba = hex_to_rgba(_hx)
        ALLOWED_RGB.add(_rgba[:3])


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    """Return exact locked RGBA color from fable-city.json."""
    arr = RAMPS[ramp]
    idx = max(0, min(len(arr) - 1, idx))
    return hex_to_rgba(arr[idx])


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def verify_and_save(self, out_path: Path) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, "PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c08-moodboard-wall (3x2 = 48x32, Class B)
# Large office pinboard covered in pinned UI wireframes, fabric swatches,
# photography prints, and red yarn links
# ---------------------------------------------------------------------------
def draw_moodboard_wall() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Subtle wall drop shadow (bottom-right, top-left light)
    cv.vline(46, 4, 28, c("pavement", 1))
    cv.hline(4, 46, 29, c("pavement", 0))
    cv.hline(5, 45, 30, c("pavement", 1))

    # Slim 2px Class-B warm oak wall frame (x=2..45, y=2..27) — no bloated 5px slab
    cv.box_outline(2, 2, 45, 27, c("wood", 1))
    cv.hline(3, 44, 2, c("cedar", 5))  # top 1px lit wood edge
    cv.hline(3, 44, 3, c("cedar", 4))  # slim 2nd frame pixel
    cv.vline(2, 3, 26, c("cedar", 4))  # lit left frame edge
    cv.vline(3, 3, 26, c("cedar", 5))
    cv.vline(44, 3, 26, c("cedar", 3))
    cv.vline(45, 3, 27, c("wood", 1))

    # Cork / warm linen pinboard surface (x=4..43, y=4..25)
    cv.rect(4, 4, 43, 25, c("straw", 3))
    cv.hline(4, 43, 4, c("soil", 2))
    cv.vline(4, 4, 25, c("soil", 2))
    cork_light = [
        (6, 6), (14, 5), (26, 6), (37, 5), (9, 13), (20, 12),
        (33, 13), (17, 21), (29, 22), (40, 20),
    ]
    cork_dark = [
        (11, 8), (23, 9), (35, 8), (7, 19), (18, 16), (31, 18), (41, 14),
    ]
    for cx, cy in cork_light:
        cv.p(cx, cy, c("straw", 4))
        cv.p(cx + 1, cy, c("straw", 4))
    for cx, cy in cork_dark:
        cv.p(cx, cy, c("straw", 2))
        cv.p(cx, cy + 1, c("straw", 2))

    # --- Pinned Card 1: Desktop/Mobile UI Wireframe Sheet (x=5..15, y=5..14) ---
    cv.rect(6, 6, 16, 15, c("soil", 2))
    cv.rect(5, 5, 15, 14, c("white", 6))
    cv.hline(6, 14, 6, c("blue", 4))
    cv.p(6, 6, c("blue", 5))
    cv.rect(6, 8, 10, 11, c("coolwhite", 4))
    cv.p(7, 9, c("blue", 3))
    cv.p(9, 10, c("blue", 4))
    cv.hline(12, 14, 8, c("coolwhite", 2))
    cv.hline(12, 14, 10, c("coolwhite", 3))
    cv.hline(6, 10, 13, c("coolwhite", 3))
    cv.hline(12, 14, 13, c("orange", 4))

    # Overlapping Mobile App Wireframe Card (x=13..18, y=11..19)
    cv.rect(14, 12, 19, 20, c("soil", 2))
    cv.rect(13, 11, 18, 19, c("coolwhite", 5))
    cv.hline(14, 17, 12, c("teal", 4))
    cv.rect(14, 14, 17, 15, c("white", 6))
    cv.hline(14, 17, 17, c("coolwhite", 2))
    cv.hline(14, 16, 18, c("blue", 4))

    # --- Pinned Card 2: Sunset Architecture Polaroid Print (x=20..28, y=5..13) ---
    cv.rect(21, 6, 29, 14, c("soil", 2))
    cv.rect(20, 5, 28, 13, c("white", 6))
    cv.hline(21, 27, 6, c("orange", 5))
    cv.hline(21, 27, 7, c("orange", 4))
    cv.hline(21, 27, 8, c("pink", 4))
    cv.rect(22, 7, 24, 11, c("navy", 2))
    cv.rect(25, 8, 26, 11, c("navy", 3))
    cv.hline(21, 27, 11, c("teal", 4))
    cv.p(23, 8, c("yellow", 5))

    # --- Pinned Card 3: Botanical / Interior Photo Print (x=31..41, y=5..13) ---
    cv.rect(32, 6, 42, 14, c("soil", 2))
    cv.rect(31, 5, 41, 13, c("white", 6))
    cv.rect(32, 6, 40, 11, c("cream", 5))
    cv.rect(35, 9, 37, 11, c("brick", 4))
    cv.p(35, 9, c("brick", 5))
    for fx, fy, fc in [
        (34, 7, 4), (35, 7, 5), (36, 6, 5), (37, 7, 4),
        (38, 7, 3), (34, 8, 3), (36, 8, 4), (38, 8, 4),
    ]:
        cv.p(fx, fy, c("foliage", fc))
    cv.hline(33, 38, 12, c("coolwhite", 3))

    # --- Fabric Swatches (Bottom-left x=6..13, y=17..24) ---
    cv.rect(6, 17, 10, 23, c("midori", 4))
    cv.vline(6, 17, 22, c("midori", 5))
    cv.p(8, 19, c("midori", 6))
    cv.p(9, 21, c("midori", 3))
    cv.rect(9, 18, 13, 23, c("brick", 4))
    cv.hline(9, 13, 18, c("brick", 5))
    cv.p(11, 20, c("brick", 5))
    cv.p(12, 21, c("brick", 3))
    for fx in range(9, 14, 2):
        cv.p(fx, 24, c("brick", 5))

    # --- Center Swatches & Mustard/Indigo Chips (x=20..27, y=16..24) ---
    cv.rect(20, 16, 25, 22, c("navy", 3))
    cv.hline(20, 25, 16, c("navy", 4))
    cv.p(22, 18, c("navy", 4))
    cv.p(24, 20, c("navy", 2))
    cv.rect(23, 18, 27, 24, c("yellow", 3))
    cv.hline(23, 27, 18, c("yellow", 4))
    cv.p(25, 20, c("yellow", 5))

    # --- Pantone Color Strip Cards (x=29..33 & x=35..41, y=15..24) ---
    cv.rect(30, 16, 34, 24, c("soil", 2))
    cv.rect(29, 15, 33, 23, c("white", 6))
    cv.rect(30, 16, 32, 17, c("pink", 3))
    cv.rect(30, 18, 32, 19, c("pink", 4))
    cv.rect(30, 20, 32, 21, c("pink", 5))

    cv.rect(36, 16, 42, 24, c("soil", 2))
    cv.rect(35, 15, 41, 23, c("white", 6))
    cv.rect(36, 16, 38, 18, c("teal", 3))
    cv.rect(36, 19, 38, 21, c("teal", 5))
    cv.vline(39, 17, 21, c("kuro", 2))
    cv.vline(40, 18, 21, c("orange", 4))
    cv.p(39, 16, c("orange", 4))

    # --- Red Yarn Links connecting design insights across the board ---
    cv.line(10, 5, 24, 5, c("red", 3))
    cv.line(24, 5, 22, 16, c("red", 4))
    cv.line(10, 5, 8, 17, c("red", 4))
    cv.line(22, 16, 31, 15, c("red", 3))
    cv.line(31, 15, 36, 5, c("red", 4))
    cv.line(36, 5, 38, 15, c("red", 3))

    # Bright pushpins on top of yarn knots
    cv.p(10, 5, c("red", 5))
    cv.p(15, 11, c("teal", 5))
    cv.p(24, 5, c("yellow", 5))
    cv.p(36, 5, c("red", 5))
    cv.p(8, 17, c("yellow", 5))
    cv.p(22, 16, c("red", 5))
    cv.p(31, 15, c("blue", 5))
    cv.p(38, 15, c("yellow", 5))

    # --- Protruding Bottom Studio Ledge / Tray (x=2..45, y=26..28) ---
    cv.hline(2, 45, 26, c("cedar", 6))
    cv.hline(2, 45, 27, c("cedar", 4))
    cv.hline(2, 45, 28, c("wood", 1))
    cv.p(2, 26, c("wood", 1))
    cv.p(45, 26, c("wood", 1))

    # Props resting on bottom ledge
    cv.hline(7, 8, 25, c("red", 4))
    cv.hline(9, 10, 25, c("yellow", 4))
    cv.hline(11, 12, 25, c("teal", 4))
    cv.p(13, 25, c("blue", 4))
    cv.hline(26, 27, 25, c("orange", 4))
    cv.hline(29, 30, 25, c("teal", 5))
    cv.hline(37, 42, 25, c("steel", 5))
    cv.p(37, 25, c("red", 4))

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c08-3d-printer-bench (3x2 = 48x32, Class A)
# Maker-office bench holding two enclosed glowing 3D printers,
# colorful filament spools, and prototype figurines
# ---------------------------------------------------------------------------
def draw_3d_printer_bench() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow
    cv.hline(3, 46, 30, c("asphalt", 0))
    cv.hline(4, 45, 29, c("asphalt", 1))

    # --- Class A Maker Workbench (strictly vertical outer sides x=2..45) ---
    # 8px deep 3/4 horizontal butcher-block oak tabletop (y=12..19)
    cv.hline(2, 45, 12, c("wood", 1))
    cv.rect(3, 13, 44, 18, c("cedar", 4))
    cv.hline(3, 44, 13, c("cedar", 5))
    cv.hline(3, 30, 14, c("cedar", 5))
    for gx, gy in [(6, 18), (16, 18), (27, 18), (36, 15), (41, 17)]:
        cv.p(gx, gy, c("cedar", 3))
    cv.vline(2, 12, 20, c("wood", 1))
    cv.vline(45, 12, 20, c("wood", 1))
    # Crisp 1px front highlight bevel + 1px front lip + 1px eave shadow
    cv.hline(3, 44, 19, c("cedar", 6))
    cv.hline(3, 44, 20, c("cedar", 3))
    cv.hline(3, 44, 21, c("wood", 0))

    # Lower Steel Workbench Legs & Storage Shelf (x=2..45, y=21..29)
    cv.rect(2, 21, 4, 29, c("kuro", 2))
    cv.vline(2, 21, 29, c("kuro", 0))
    cv.vline(3, 22, 29, c("kuro", 3))
    cv.rect(43, 21, 45, 29, c("kuro", 1))
    cv.vline(45, 21, 29, c("kuro", 0))
    cv.rect(23, 21, 24, 29, c("kuro", 2))

    cv.rect(5, 22, 22, 27, c("kuro", 1))
    cv.rect(25, 22, 42, 27, c("kuro", 1))
    cv.hline(4, 43, 28, c("kuro", 3))
    cv.hline(4, 43, 29, c("kuro", 0))

    # Left under-bench: Steel tool drawer + boxed filament spools
    cv.rect(5, 22, 22, 24, c("kuro", 3))
    cv.hline(11, 16, 23, c("steel", 5))
    cv.rect(6, 25, 10, 27, c("orange", 3))
    cv.hline(7, 9, 26, c("white", 5))
    cv.rect(12, 25, 16, 27, c("teal", 3))
    cv.hline(13, 15, 26, c("white", 5))
    cv.rect(18, 25, 21, 27, c("coolwhite", 4))

    # Right under-bench: Maker organizer parts bins
    for bx, bramp in [(26, "blue"), (31, "yellow"), (36, "red")]:
        cv.rect(bx, 23, bx + 4, 27, c(bramp, 3))
        cv.hline(bx, bx + 4, 23, c(bramp, 4))
        cv.hline(bx + 1, bx + 3, 24, c("kuro", 1))

    # --- Enclosed CoreXY 3D Printers sitting cleanly ON the bench (y=1..16, leaving 3px oak apron in front!) ---
    def draw_printer(x0: int, accent_ramp: str, print_ramp: str, warm_glow: bool) -> None:
        x1 = x0 + 13  # 14px wide, y=1..16
        cv.vline(x1 + 1, 13, 16, c("cedar", 2))
        cv.hline(x0 + 1, x1 + 1, 17, c("cedar", 2))

        # 4px deep 3/4 Top Lid (y=1..4)
        cv.box_outline(x0, 1, x1, 16, c("kuro", 0))
        cv.rect(x0 + 1, 2, x1 - 1, 4, c("kuro", 3))
        cv.rect(x0 + 3, 2, x1 - 3, 3, c("glass", 4 if warm_glow else 3))
        cv.hline(x0 + 3, x1 - 4, 2, c("glass", 5))
        cv.hline(x0 + 1, x1 - 1, 4, c("steel", 4))
        cv.p(x0 + 1, 4, c(accent_ramp, 4))
        cv.p(x1 - 1, 4, c(accent_ramp, 4))
        cv.hline(x0 + 1, x1 - 1, 5, c("kuro", 1))

        # Front vertical pillars (y=6..13)
        cv.vline(x0 + 1, 6, 13, c(accent_ramp, 4))
        cv.vline(x1 - 1, 6, 13, c(accent_ramp, 3))

        # Glowing Enclosed Build Chamber Window (x0+2..x1-2, y=6..13)
        bg_top = c("yellow", 5) if warm_glow else c("glass", 6)
        bg_mid = c("cream", 5) if warm_glow else c("glass", 5)
        bg_low = c("cream", 3) if warm_glow else c("glass", 3)
        cv.hline(x0 + 2, x1 - 2, 6, bg_top)
        cv.rect(x0 + 2, 7, x1 - 2, 10, bg_mid)
        cv.rect(x0 + 2, 11, x1 - 2, 12, bg_low)

        # CoreXY X-gantry rail + hotend extruder
        cv.hline(x0 + 2, x1 - 2, 8, c("kuro", 2))
        hx = x0 + 6
        cv.rect(hx, 7, hx + 1, 9, c("kuro", 1))
        cv.p(hx, 7, c(accent_ramp, 4))
        cv.p(hx, 9, c("orange", 5))

        # Heated print bed + glowing printed model inside
        cv.hline(x0 + 3, x1 - 3, 13, c("kuro", 2))
        cv.rect(hx - 1, 10, hx + 2, 12, c(print_ramp, 4))
        cv.p(hx, 10, c(print_ramp, 5))
        cv.p(hx + 2, 12, c(print_ramp, 3))

        cv.vline(x1 - 2, 9, 10, c("kuro", 2))
        cv.p(x0 + 3, 7, c("white", 6))
        cv.p(x0 + 4, 8, c("white", 6))

        # Lower Base Bezel & Touchscreen (y=14..15)
        cv.rect(x0 + 1, 14, x1 - 1, 15, c("kuro", 2))
        cv.hline(x0 + 2, x0 + 4, 14, c("green", 4))
        cv.rect(x1 - 5, 14, x1 - 3, 15, c("blue", 4))
        cv.p(x1 - 5, 14, c("glass", 6))
        cv.p(x1 - 2, 15, c(accent_ramp, 4))

    draw_printer(4, "orange", "teal", warm_glow=True)
    draw_printer(19, "blue", "orange", warm_glow=False)

    # --- Right Maker Zone: Filament Spool Rack + Finished Prototype Figurines (x=34..44) ---
    cv.vline(35, 4, 13, c("kuro", 1))
    cv.vline(43, 4, 13, c("kuro", 1))
    cv.hline(35, 43, 7, c("steel", 3))

    for sx, sramp in [(36, "yellow"), (39, "pink"), (41, "foliage")]:
        cv.rect(sx, 3, sx + 1, 9, c(sramp, 4))
        cv.p(sx, 3, c(sramp, 5))
        cv.p(sx + 1, 9, c(sramp, 2))
        cv.p(sx, 6, c("kuro", 2))

    # Finished Prototype Figurines on front-right oak deck (y=13..17)
    cv.p(38, 17, c("cedar", 2))
    cv.rect(35, 14, 37, 17, c("white", 5))
    cv.hline(35, 36, 13, c("white", 6))
    cv.p(36, 14, c("blue", 4))
    cv.hline(35, 37, 17, c("blue", 3))

    cv.p(43, 17, c("cedar", 2))
    cv.hline(39, 42, 17, c("red", 3))
    cv.hline(39, 42, 16, c("red", 4))
    cv.rect(40, 14, 41, 15, c("red", 5))
    cv.p(40, 15, c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c08-sample-material (3x3 = 48x48, Class A)
# Design studio shelving organized with marble tiles, wood planks,
# textile binders, and architectural scale models
# ---------------------------------------------------------------------------
def draw_sample_material() -> Canvas:
    cv = Canvas(3, 3)  # 48x48

    # Ground contact shadow
    cv.hline(3, 46, 46, c("asphalt", 0))
    cv.hline(4, 45, 45, c("wood", 0))

    # --- Class A Tall Studio Material Shelving (x=2..45, y=4..45) ---
    cv.box_outline(2, 4, 45, 45, c("wood", 0))

    # 6px deep 3/4 Horizontal Top Roof Surface (y=4..9) + 1px front bevel (y=10) + fascia (y=11)
    cv.rect(3, 5, 44, 9, c("cedar", 4))
    cv.hline(3, 44, 5, c("cedar", 5))
    cv.hline(3, 30, 6, c("cedar", 5))
    cv.hline(3, 44, 10, c("cedar", 6))
    cv.hline(3, 44, 11, c("cedar", 3))

    # Strictly vertical left/right oak side walls & center divider
    cv.rect(3, 11, 4, 44, c("cedar", 4))
    cv.vline(3, 11, 44, c("cedar", 5))
    cv.rect(43, 11, 44, 44, c("cedar", 3))
    cv.rect(23, 12, 24, 43, c("cedar", 4))
    cv.vline(24, 12, 43, c("cedar", 3))

    # Top-of-cabinet props sitting on the 3/4 roof deck (y=1..7):
    # 1) Small architectural cantilever pavilion study model (x=6..15, y=2..7)
    cv.hline(6, 15, 7, c("wood", 2))
    cv.rect(7, 4, 10, 6, c("white", 5))
    cv.p(8, 5, c("navy", 2))
    cv.rect(11, 5, 14, 6, c("glass", 5))
    cv.hline(6, 15, 3, c("white", 6))
    cv.hline(6, 15, 2, c("coolwhite", 4))
    # 2) Stacked stone/terrazzo cylinder cores (x=20..26, y=3..7)
    cv.rect(20, 4, 22, 7, c("concrete", 4))
    cv.hline(20, 22, 3, c("concrete", 6))
    cv.rect(24, 5, 26, 7, c("brick", 4))
    cv.hline(24, 26, 4, c("brick", 5))
    # 3) Ceramic pot with clustered green plant (x=34..40, y=1..7)
    cv.rect(35, 5, 39, 7, c("white", 5))
    cv.vline(39, 5, 7, c("coolwhite", 3))
    for fx, fy, fi in [
        (34, 3, 4), (35, 2, 5), (36, 1, 6), (37, 2, 5), (38, 1, 5),
        (39, 2, 4), (40, 3, 3), (35, 4, 3), (37, 4, 4), (39, 4, 2),
    ]:
        cv.p(fx, fy, c("foliage", fi))

    # Dark recessed interior backwalls for 3 shelf tiers
    for y_top, y_bot in [(12, 21), (24, 33), (36, 43)]:
        cv.rect(5, y_top, 22, y_bot, c("wood", 1))
        cv.rect(25, y_top, 42, y_bot, c("wood", 1))
        cv.hline(5, 22, y_top, c("darkwood", 0))
        cv.hline(25, 42, y_top, c("darkwood", 0))

    # Horizontal 3/4 shelf dividers
    for sy in (22, 34):
        cv.hline(5, 22, sy, c("cedar", 5))
        cv.hline(25, 42, sy, c("cedar", 5))
        cv.hline(5, 42, sy + 1, c("cedar", 3))
    cv.hline(3, 44, 44, c("cedar", 3))

    # --- TIER 1 (y=12..21): Marble/Stone Tile Boards (Left) & Detailed Scale Building Model (Right) ---
    slabs = [
        (6, 8, "white", 5, 6, ("concrete", 3)),
        (10, 12, "kuro", 2, 4, ("white", 4)),
        (14, 16, "midori", 4, 6, ("white", 6)),
        (18, 21, "cream", 4, 6, ("straw", 3)),
    ]
    for sx0, sx1, sr, c_front, c_top, vein in slabs:
        cv.rect(sx0, 14, sx1, 21, c(sr, c_front))
        cv.hline(sx0, sx1, 13, c(sr, c_top))
        cv.p(sx0 + 1, 16, c(*vein))
        cv.p(sx0, 18, c(*vein))
        cv.p(sx1, 19, c(*vein))

    # Right bay (x=26..41): Crisp 2-story Modernist Courtyard Villa Scale Model on balsa base
    cv.hline(26, 41, 21, c("straw", 4))
    # Left 2-story white-foam tower wing (x=27..32, y=14..20)
    cv.rect(27, 14, 32, 15, c("white", 6))     # 3/4 flat roof
    cv.rect(27, 16, 32, 20, c("white", 5))
    cv.vline(32, 16, 20, c("coolwhite", 3))
    cv.rect(28, 17, 30, 18, c("glass", 3))     # glazed upper window
    cv.p(28, 17, c("glass", 5))
    cv.p(29, 20, c("kuro", 2))                 # entrance door
    # Right timber-louvre atrium wing (x=33..38, y=16..20)
    cv.hline(33, 38, 16, c("cedar", 6))        # roof top
    cv.rect(33, 17, 38, 20, c("cedar", 4))
    cv.rect(34, 18, 37, 19, c("glass", 4))     # ribbon window
    # Miniature green scale trees around villa
    cv.p(39, 18, c("foliage", 6))
    cv.rect(39, 19, 40, 20, c("foliage", 4))

    # --- TIER 2 (y=24..33): Wood Veneer Planks (Left) & Textile Swatch Binders (Right) ---
    planks = [
        (6, 8, "darkwood", 3, 5),
        (9, 11, "floorwood", 3, 5),
        (12, 14, "cream", 4, 6),
        (15, 17, "aka", 4, 6),
        (18, 21, "stone", 3, 5),
    ]
    for px0, px1, pr, pf, pt in planks:
        cv.rect(px0, 26, px1, 33, c(pr, pf))
        cv.hline(px0, px1, 25, c(pr, pt))
        cv.vline(px0, 26, 33, c(pr, pt))
        cv.p(px0 + 1, 28, c("white", 6))

    binders = [
        (26, 27, "navy"),
        (29, 30, "teal"),
        (32, 33, "orange"),
        (35, 36, "pink"),
        (38, 39, "yellow"),
        (40, 41, "blue"),
    ]
    for bx0, bx1, br in binders:
        cv.rect(bx0, 26, bx1, 33, c(br, 3))
        cv.hline(bx0, bx1, 25, c("cream", 5))
        cv.vline(bx0, 26, 33, c(br, 4))
        cv.p(bx0, 28, c("white", 6))
        cv.p(bx0, 31, c("kuro", 1))

    # --- TIER 3 (y=36..43): Flat Sample Drawers (Left) & 3/4 Cylindrical Fabric Rolls (Right) ---
    cv.rect(5, 36, 22, 39, c("cedar", 4))
    cv.hline(5, 22, 36, c("cedar", 5))
    cv.hline(11, 16, 38, c("steel", 5))
    cv.p(7, 38, c("teal", 4))
    cv.hline(5, 22, 39, c("wood", 1))

    cv.rect(5, 40, 22, 43, c("cedar", 4))
    cv.hline(11, 16, 41, c("steel", 5))
    cv.p(7, 41, c("orange", 4))

    # Right bay (x=26..41): Stacked 3/4 cylindrical fabric/carpet sample bolts receding back!
    def fabric_bolt(fx: int, fy: int, fr: str) -> None:
        # Receding top cylinder body (2px up-right)
        cv.hline(fx + 1, fx + 2, fy - 1, c(fr, 5))
        cv.p(fx + 2, fy, c(fr, 3))
        # Front 2x2 circular rolled end with inner kraft core dot
        cv.rect(fx, fy, fx + 1, fy + 1, c(fr, 4))
        cv.p(fx, fy, c(fr, 5))
        cv.p(fx + 1, fy + 1, c("straw", 4))

    # Bottom layer of fabric bolts
    for rx, rr in [(26, "pink"), (30, "midori"), (34, "blue"), (38, "orange")]:
        fabric_bolt(rx, 42, rr)
    # Upper stacked layer of fabric bolts
    for rx, rr in [(27, "teal"), (31, "brick"), (35, "straw"), (39, "yellow")]:
        fabric_bolt(rx, 39, rr)

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c08-arch-model-table (3x2 = 48x32, Class A)
# Minimalist white pedestal table displaying a detailed miniature
# white-foam architectural city block scale model
# ---------------------------------------------------------------------------
def draw_arch_model_table() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow under recessed pedestal
    cv.hline(7, 42, 30, c("asphalt", 0))
    cv.hline(8, 41, 29, c("coolwhite", 1))

    # --- Minimalist Gallery Pedestal Base (x=8..39, y=22..28) ---
    cv.box_outline(8, 21, 39, 28, c("coolwhite", 1))
    cv.rect(9, 22, 23, 27, c("coolwhite", 4))
    cv.rect(24, 22, 38, 27, c("coolwhite", 3))
    cv.vline(23, 22, 27, c("coolwhite", 2))
    cv.hline(9, 38, 22, c("coolwhite", 2))
    cv.hline(9, 38, 28, c("steel", 3))

    # Exhibition spec plaque on left pedestal panel
    cv.rect(12, 24, 18, 26, c("kuro", 2))
    cv.hline(13, 17, 25, c("white", 5))

    # --- Class A Wide 3/4 Display Table Plinth (x=2..45, y=8..21, strictly vertical sides!) ---
    cv.box_outline(2, 8, 45, 21, c("coolwhite", 1))
    cv.rect(3, 9, 44, 18, c("coolwhite", 5))
    cv.hline(3, 44, 19, c("white", 6))
    cv.hline(3, 44, 20, c("coolwhite", 3))
    cv.vline(3, 9, 20, c("white", 6))

    # --- Cork / Balsa Architectural Site Baseboard (x=5..42, y=9..18) ---
    cv.rect(5, 9, 42, 17, c("cream", 4))
    cv.hline(5, 42, 18, c("cedar", 3))

    # Miniature Urban Street Grid & Waterfront Canal
    cv.hline(5, 42, 14, c("concrete", 3))
    cv.hline(5, 31, 15, c("concrete", 4))
    cv.vline(13, 9, 17, c("concrete", 3))
    cv.vline(14, 9, 17, c("concrete", 4))
    cv.vline(30, 9, 17, c("concrete", 3))
    cv.rect(31, 15, 42, 17, c("glass", 5))
    cv.hline(32, 39, 16, c("glass", 6))

    def foam_block(x0: int, y0: int, x1: int, y1: int, roof_h: int = 2, glass_roof: bool = False) -> None:
        cv.vline(x1 + 1, max(9, y0 + 2), min(17, y1), c("cream", 2))
        cv.rect(x0, y0 + roof_h, x1, y1, c("white", 4))
        cv.vline(x0, y0 + roof_h, y1, c("white", 5))
        cv.vline(x1, y0 + roof_h, y1, c("coolwhite", 2))
        for fy in range(y0 + roof_h + 1, y1, 2):
            for fx in range(x0 + 1, x1, 2):
                cv.p(fx, fy, c("coolwhite", 2))
        if glass_roof:
            cv.rect(x0, y0, x1, y0 + roof_h - 1, c("glass", 5))
            cv.hline(x0, x1 - 1, y0, c("glass", 6))
        else:
            cv.rect(x0, y0, x1, y0 + roof_h - 1, c("white", 6))

    # West District
    foam_block(6, 6, 11, 12, roof_h=2)
    foam_block(6, 10, 8, 13, roof_h=2)
    cv.p(10, 13, c("foliage", 5))

    # Central CBD District: Hero White-Foam Skyscraper + Terraced Mid-Rise
    foam_block(22, 4, 28, 12, roof_h=3)
    cv.box_outline(16, 1, 21, 13, c("coolwhite", 2))
    cv.rect(16, 1, 21, 3, c("white", 6))
    cv.rect(18, 1, 19, 2, c("coolwhite", 4))
    cv.p(18, 1, c("white", 6))
    cv.rect(16, 4, 20, 13, c("white", 5))
    cv.vline(21, 4, 13, c("coolwhite", 3))
    for fy in range(5, 13, 2):
        cv.p(17, fy, c("coolwhite", 2))
        cv.p(19, fy, c("coolwhite", 2))
    foam_block(23, 9, 28, 13, roof_h=2)

    # East Waterfront District: Glass Atrium Pavilion
    foam_block(33, 5, 40, 12, roof_h=3, glass_roof=True)
    foam_block(32, 9, 36, 13, roof_h=2)

    # Miniature sponge-green street trees
    for tx, ty in [(7, 16), (11, 16), (15, 13), (22, 13), (29, 13), (38, 13), (20, 16)]:
        cv.p(tx, ty, c("foliage", 5))
        if ty + 1 <= 17:
            cv.p(tx, ty + 1, c("foliage", 3))

    cv.hline(6, 12, 17, c("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c08-ux-usability-lab (3x2 = 48x32, Class B)
# Tech-team testing counter lined with charging docks holding smartphones,
# tablets, VR headset, and test laptop
# ---------------------------------------------------------------------------
def draw_ux_usability_lab() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow
    cv.hline(3, 46, 30, c("asphalt", 0))

    # --- Class B Lower Counter (Class-A 7px deep 3/4 deck + dark tech storage cabinet) ---
    cv.box_outline(2, 11, 45, 29, c("kuro", 0))
    cv.rect(3, 12, 44, 17, c("coolwhite", 4))
    cv.hline(3, 44, 12, c("coolwhite", 5))
    # Recessed dark USB-PD power & cable channel across back of counter
    cv.hline(5, 42, 13, c("kuro", 1))
    for lx in (15, 19, 24, 31, 39):
        cv.p(lx, 13, c("green", 5))
    # Crisp 1px bright front bevel + 1px dark trim + 1px eave shadow
    cv.hline(3, 44, 18, c("white", 6))
    cv.hline(3, 44, 19, c("kuro", 3))
    cv.hline(3, 44, 20, c("kuro", 0))

    # Lower Dark-Slate Tech Cabinet Front (y=21..28)
    cv.rect(3, 21, 44, 28, c("kuro", 2))
    cv.vline(16, 21, 28, c("kuro", 0))
    cv.vline(31, 21, 28, c("kuro", 0))

    # Left Cabinet Bay: Locked QA device drawer
    cv.rect(4, 22, 15, 27, c("kuro", 3))
    cv.hline(8, 11, 23, c("steel", 5))
    cv.hline(5, 7, 26, c("teal", 4))

    # Center Cabinet Bay: Rack-mounted 12-port USB-C Smart Charging Hub
    cv.rect(18, 22, 29, 27, c("kuro", 1))
    for px in range(19, 29, 2):
        cv.p(px, 23, c("green", 5))
        cv.p(px, 25, c("teal", 4))
    cv.hline(19, 22, 26, c("blue", 4))

    # Right Cabinet Bay: Coiled test cables & spare cases
    cv.rect(32, 22, 43, 27, c("kuro", 1))
    cv.rect(33, 24, 35, 27, c("orange", 4))
    cv.rect(37, 23, 38, 27, c("teal", 3))
    cv.rect(39, 23, 40, 27, c("blue", 3))
    cv.rect(41, 24, 42, 27, c("coolwhite", 4))

    # --- Slim Upper Class-B Devices in Charging Docks (1px slim bezels!) ---

    # 1. Left: Open Usability Test Laptop on Riser (x=4..13, y=4..16)
    cv.box_outline(4, 4, 13, 11, c("kuro", 1))
    cv.rect(5, 5, 12, 10, c("navy", 1))
    cv.hline(5, 12, 5, c("blue", 4))
    cv.rect(6, 7, 8, 9, c("green", 4))
    cv.p(7, 8, c("yellow", 5))
    cv.p(8, 8, c("red", 4))  # UX eye-tracking hotspot
    cv.hline(10, 11, 7, c("white", 6))
    cv.hline(10, 11, 9, c("teal", 4))
    cv.rect(4, 12, 13, 15, c("steel", 5))
    cv.rect(5, 12, 12, 13, c("kuro", 2))
    cv.hline(4, 13, 16, c("steel", 3))
    cv.p(14, 15, c("coolwhite", 2))

    # 2. Center-Left: Brushed Aluminum Multi-Phone Charging Dock (x=15..25, y=6..16)
    # Two distinct 4px-wide smartphones with crisp 2px-wide glowing app UI screens!
    cv.rect(15, 14, 25, 15, c("steel", 4))
    cv.hline(15, 25, 16, c("kuro", 2))
    # Smartphone 1 (iOS Light App UI, x=15..18, y=7..13 -> 2px wide screen x=16..17)
    cv.box_outline(15, 7, 18, 13, c("kuro", 1))
    cv.rect(16, 8, 17, 12, c("white", 6))
    cv.hline(16, 17, 8, c("blue", 4))   # app navbar
    cv.p(16, 10, c("orange", 4))        # UI button
    cv.p(17, 11, c("coolwhite", 3))
    # Smartphone 2 (Android Flagship Dark Mode UI, x=20..24, y=6..13 -> 3px wide screen x=21..23!)
    cv.box_outline(20, 6, 24, 13, c("kuro", 0))
    cv.rect(21, 7, 23, 12, c("navy", 1))
    cv.hline(21, 23, 7, c("teal", 4))
    cv.p(21, 10, c("green", 4))
    cv.p(22, 9, c("green", 5))
    cv.p(23, 8, c("green", 5))          # mini sparkline on phone!
    cv.hline(21, 22, 11, c("pink", 4))

    # 3. Center-Right: Angled Tablet Prototype Dock + Stylus (x=27..35, y=5..15)
    cv.box_outline(27, 5, 34, 13, c("kuro", 1))
    cv.rect(28, 6, 33, 12, c("white", 6))
    cv.hline(28, 33, 6, c("teal", 4))
    cv.rect(28, 8, 30, 10, c("blue", 4))
    cv.rect(31, 9, 32, 11, c("orange", 4))
    cv.hline(27, 34, 14, c("steel", 4))
    cv.hline(27, 34, 15, c("kuro", 2))
    cv.vline(35, 10, 14, c("white", 6))  # Stylus pen
    cv.p(35, 9, c("steel", 4))

    # 4. Right: Sculpted White-and-Obsidian VR / MR Headset on Stand (x=37..44, y=5..16)
    cv.rect(38, 14, 42, 16, c("kuro", 2))
    cv.hline(38, 42, 14, c("steel", 4))
    cv.vline(40, 11, 13, c("kuro", 2))
    cv.hline(38, 42, 5, c("coolwhite", 4))
    cv.p(37, 6, c("white", 5))
    cv.p(43, 6, c("coolwhite", 3))
    cv.rect(37, 7, 43, 8, c("white", 6))
    cv.rect(37, 9, 43, 10, c("kuro", 0))
    cv.hline(38, 40, 9, c("glass", 5))
    cv.p(42, 10, c("teal", 5))
    cv.p(43, 15, c("white", 6))
    cv.p(44, 16, c("coolwhite", 3))

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c08-kpi-dashboard-tv (3x2 = 48x32, Class B)
# Wall-mounted ultra-slim office status screen glowing with upward green
# growth curves, DAU counters, and map dots
# ---------------------------------------------------------------------------
def draw_kpi_dashboard_tv() -> Canvas:
    cv = Canvas(3, 2)  # 48x32

    # Subtle wall drop shadow
    cv.vline(46, 4, 27, c("pavement", 1))
    cv.hline(4, 46, 28, c("pavement", 0))

    # --- Class B Ultra-Slim 1-2px OLED Wall Bezel (x=2..45, y=2..27) ---
    cv.box_outline(2, 2, 45, 27, c("kuro", 0))
    cv.hline(3, 44, 2, c("steel", 4))
    cv.box_outline(3, 3, 44, 26, c("kuro", 2))
    cv.p(24, 27, c("green", 5))

    # Telemetry mini-PC bracket centered underneath
    cv.rect(20, 28, 27, 29, c("kuro", 2))
    cv.hline(20, 27, 29, c("kuro", 0))
    cv.p(22, 28, c("teal", 5))
    cv.p(24, 30, c("kuro", 3))

    # --- Dark-Mode Startup KPI Dashboard Canvas (x=4..43, y=4..25) ---
    cv.rect(4, 4, 43, 25, c("navy", 0))

    # Top 3 KPI Metric Cards (y=5..8)
    cv.rect(5, 5, 16, 8, c("navy", 1))
    cv.p(6, 6, c("green", 5))
    cv.hline(8, 12, 6, c("white", 6))
    cv.hline(8, 10, 7, c("coolwhite", 3))
    cv.hline(13, 15, 7, c("green", 4))

    cv.rect(18, 5, 29, 8, c("navy", 1))
    cv.p(19, 6, c("yellow", 5))
    cv.hline(21, 26, 6, c("white", 6))
    cv.hline(21, 24, 7, c("yellow", 4))
    cv.hline(26, 28, 7, c("green", 4))

    cv.rect(31, 5, 42, 8, c("navy", 1))
    cv.p(32, 6, c("teal", 5))
    cv.hline(34, 39, 6, c("white", 6))
    cv.hline(34, 41, 7, c("teal", 4))

    # --- Main Left Panel: Glowing Upward Green Growth Curve (x=5..26, y=10..24) ---
    cv.rect(5, 10, 26, 24, c("kuro", 1))
    for gy in (13, 17, 21):
        cv.hline(6, 25, gy, c("navy", 1))
    for gx in (10, 15, 20):
        cv.vline(gx, 11, 23, c("navy", 1))

    curve_y = [22, 22, 21, 20, 20, 19, 18, 19, 18, 17, 16, 15, 16, 14, 13, 13, 12, 11, 11, 10]
    sec_y =   [23, 23, 22, 22, 21, 21, 21, 21, 20, 20, 19, 19, 19, 18, 18, 17, 17, 16, 16, 16]

    for i, cy in enumerate(curve_y):
        x = 6 + i
        for fy in range(cy + 1, 24):
            tone = 2 if fy <= cy + 3 else 1
            cv.p(x, fy, c("green", tone))

    for i, sy in enumerate(sec_y):
        cv.p(6 + i, sy, c("blue", 4))

    for i, cy in enumerate(curve_y):
        x = 6 + i
        cv.p(x, cy, c("green", 5) if i >= 12 else c("green", 4))
        if i > 0 and abs(curve_y[i] - curve_y[i - 1]) > 1:
            cv.p(x, min(curve_y[i], curve_y[i - 1]) + 1, c("green", 4))
    cv.p(25, 10, c("white", 6))
    cv.p(19, 14, c("green", 5))

    # --- Right Top Panel: Global Active User Map & Hotspots (x=28..42, y=10..18) ---
    cv.rect(28, 10, 42, 18, c("kuro", 1))
    # Clear two-tone continent silhouettes
    for mx, my in [
        (29, 11), (30, 11), (29, 12), (30, 12), (30, 13), (31, 14), (31, 15), (31, 16),
        (34, 11), (35, 11), (34, 12), (35, 12), (34, 13), (35, 14), (35, 15), (35, 16),
        (36, 11), (37, 11), (38, 11), (39, 11), (37, 12), (38, 12), (39, 12), (40, 12),
        (37, 13), (38, 13), (39, 13), (40, 13), (38, 14), (40, 16), (41, 16),
    ]:
        cv.p(mx, my, c("navy", 2))
    # Glowing Live User Map Dots
    cv.p(30, 12, c("green", 5))
    cv.p(31, 15, c("teal", 5))
    cv.p(34, 12, c("yellow", 5))
    cv.p(39, 13, c("green", 5))
    cv.p(40, 12, c("white", 6))
    cv.p(38, 14, c("orange", 4))

    # --- Right Bottom Panel: Conversion Funnel & Server Load Bars (x=28..42, y=20..24) ---
    cv.rect(28, 20, 42, 24, c("kuro", 1))
    cv.hline(29, 41, 21, c("navy", 2))
    cv.hline(29, 39, 21, c("green", 4))
    cv.hline(29, 41, 22, c("navy", 2))
    cv.hline(29, 37, 22, c("teal", 4))
    cv.hline(29, 41, 23, c("navy", 2))
    cv.hline(29, 35, 23, c("orange", 4))

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c08-whiteboard-cube (2x2 = 32x32, Class A)
# High circular stand-up meeting table holding scattered notebooks,
# coffee cups, and colorful dry-erase markers
# ---------------------------------------------------------------------------
def draw_whiteboard_cube() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Ground elliptical contact shadow
    for y, (x0, x1) in [
        (26, (9, 23)),
        (27, (7, 25)),
        (28, (7, 26)),
        (29, (8, 25)),
        (30, (11, 22)),
    ]:
        cv.hline(x0, x1, y, c("asphalt", 0))

    # --- Weighted 3/4 Circular Brushed-Steel Floor Base ---
    base_rows = [
        (25, 11, 20),
        (26, 8, 23),
        (27, 7, 24),
        (28, 8, 23),
        (29, 11, 20),
    ]
    for y, x0, x1 in base_rows:
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or x == x1:
                col = c("steel", 1)
            elif y == 25:
                col = c("steel", 3)
            elif x < 14:
                col = c("steel", 5)
            elif x < 18:
                col = c("steel", 4)
            else:
                col = c("steel", 3)
            cv.p(x, y, col)

    # --- High Stand-Up Cylindrical Pedestal Column + Footrest Ring ---
    cv.hline(11, 20, 22, c("steel", 2))
    cv.p(10, 23, c("steel", 3))
    cv.p(21, 23, c("steel", 1))

    for y in range(18, 27):
        cv.p(14, y, c("steel", 2))
        cv.p(15, y, c("steel", 5))
        cv.p(16, y, c("steel", 3))
        cv.p(17, y, c("steel", 1))
    cv.hline(14, 17, 18, c("steel", 0))
    cv.hline(14, 17, 19, c("steel", 1))

    cv.hline(11, 15, 24, c("steel", 5))
    cv.hline(16, 20, 24, c("steel", 3))

    # --- Hand-Crafted Smooth Pixel-Art 3/4 Elliptical Tabletop (28px wide, y=4..18) ---
    # Exact row spans for upper top surface (y=4..15): silky pixel-art oval!
    top_spans = {
        4:  (11, 20),
        5:  (8, 23),
        6:  (6, 25),
        7:  (4, 27),
        8:  (3, 28),
        9:  (2, 29),
        10: (2, 29),
        11: (3, 28),
        12: (4, 27),
        13: (6, 25),
        14: (8, 23),
        15: (11, 20),
    }
    # First paint the 2px warm birch-oak lower slab rim shifted +2px down (y=10..17)
    for ty in range(9, 16):
        x0, x1 = top_spans[ty]
        for dy_off in (1, 2):
            ry = ty + dy_off
            for x in range(x0, x1 + 1):
                if dy_off == 2 and (ty >= 13 or x == x0 or x == x1):
                    cv.p(x, ry, c("wood", 1))
                elif x == x0 or x == x1:
                    cv.p(x, ry, c("wood", 1))
                elif x < 13:
                    cv.p(x, ry, c("cedar", 5))
                elif x < 20:
                    cv.p(x, ry, c("cedar", 4))
                else:
                    cv.p(x, ry, c("cedar", 3))
    cv.hline(11, 20, 18, c("wood", 1))  # crisp bottom rim outline

    # Now paint the matte-white dry-erase top ellipse (y=4..15)
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (y == 4) or (x == x0) or (x == x1) or (
                y > 4 and (x < top_spans[y - 1][0] or x > top_spans[y - 1][1])
            )
            is_front_bevel = (y == 15) or (
                y < 15 and (x < top_spans[y + 1][0] or x > top_spans[y + 1][1])
            )
            if is_front_bevel and y >= 10:
                cv.p(x, y, c("white", 6))  # bright 1px front bevel!
            elif is_edge and y <= 9:
                cv.p(x, y, c("coolwhite", 1))  # crisp colored upper rim outline
            elif x + y < 23:
                cv.p(x, y, c("white", 6))
            elif x + y < 29:
                cv.p(x, y, c("white", 5))
            else:
                cv.p(x, y, c("coolwhite", 4))

    # --- Props & Writeable Scrum Sketches on the 3/4 Tabletop ---
    # 1) Sketched agile sprint mini-flowchart drawn right on the whiteboard table
    cv.rect(14, 8, 15, 9, c("blue", 4))
    cv.p(16, 8, c("blue", 3))
    cv.rect(17, 8, 18, 9, c("teal", 4))

    # 2) Open Dark-Navy Grid Notebook (left, x=6..11, y=7..10)
    cv.hline(7, 11, 11, c("coolwhite", 3))
    cv.rect(6, 7, 11, 10, c("navy", 2))
    cv.rect(7, 8, 8, 9, c("white", 6))
    cv.rect(9, 8, 10, 9, c("coolwhite", 5))
    cv.p(9, 8, c("blue", 4))

    # 3) Sticky Notes (yellow & coral-pink)
    cv.rect(12, 5, 14, 6, c("yellow", 4))
    cv.p(12, 5, c("yellow", 5))
    cv.rect(16, 12, 18, 13, c("pink", 4))
    cv.p(16, 12, c("pink", 5))

    # 4) Terracotta ceramic coffee mug (upper-right, x=21..23, y=6..9)
    cv.p(24, 9, c("coolwhite", 2))
    cv.rect(21, 7, 23, 9, c("brick", 4))
    cv.p(21, 7, c("brick", 5))
    cv.hline(21, 23, 6, c("white", 6))
    cv.p(22, 6, c("darkwood", 1))
    cv.p(24, 8, c("brick", 4))

    # 5) Paper coffee cup with kraft sleeve (lower-left, x=9..11, y=11..13)
    cv.p(12, 13, c("coolwhite", 2))
    cv.hline(9, 11, 11, c("white", 6))
    cv.hline(9, 11, 12, c("cedar", 4))
    cv.hline(9, 11, 13, c("white", 5))

    # 6) Colorful Dry-Erase Markers (red, green, blue)
    cv.hline(20, 22, 11, c("red", 4))
    cv.p(23, 11, c("kuro", 1))
    cv.hline(20, 22, 13, c("green", 4))
    cv.p(19, 13, c("kuro", 1))
    cv.hline(13, 15, 14, c("blue", 4))
    cv.p(12, 14, c("kuro", 1))

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c08-studio-book-cart (2x2 = 32x32, Class C)
# Mustard-yellow wheeled steel studio book trolley packed with
# art monographs, typography books, and sketchbooks
# ---------------------------------------------------------------------------
def draw_studio_book_cart() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # --- Class C Ground Contact Shadow & Offset Swivel Casters ---
    cv.hline(4, 28, 30, c("asphalt", 0))
    cv.hline(7, 10, 29, c("asphalt", 1))
    cv.hline(22, 25, 29, c("asphalt", 1))

    # Rear caster wheels (higher & darker for 3/4 depth offset! x=7..8 and x=23..24)
    for wx in (7, 23):
        cv.p(wx, 26, c("steel", 3))
        cv.rect(wx, 27, wx + 1, 28, c("kuro", 1))

    # Front caster wheels (lower & brighter chrome forks, x=4..5 and x=26..27)
    for wx in (4, 26):
        cv.hline(wx, wx + 1, 27, c("steel", 5))
        cv.rect(wx, 28, wx + 1, 29, c("kuro", 2))
        cv.p(wx, 28, c("kuro", 4))

    # Rear horizontal push crossbar & tray back rails
    cv.hline(5, 26, 5, c("yellow", 2))
    cv.hline(5, 26, 13, c("yellow", 1))
    cv.hline(5, 26, 23, c("yellow", 1))

    # --- UPPER SHELF CONTENTS: Art Monographs, Typography Books & Sketchbook ---
    upper_books = [
        (6, 8, 5, "red", 4, 3, c("white", 6)),
        (9, 10, 6, "navy", 4, 2, c("yellow", 4)),
        (11, 13, 5, "coolwhite", 5, 4, c("kuro", 1)),
        (14, 15, 6, "teal", 4, 3, c("white", 6)),
        (16, 18, 5, "orange", 4, 3, c("kuro", 1)),
    ]
    for bx0, bx1, ty, br, bhi, bmid, mark in upper_books:
        cv.hline(bx0, bx1, ty, c(br, bhi))
        cv.hline(bx0, bx1, ty + 1, c("cream", 6))
        cv.rect(bx0, ty + 2, bx1, 13, c(br, bmid))
        cv.vline(bx0, ty + 2, 13, c(br, bhi))
        cv.p(bx0 + 1 if bx1 > bx0 else bx0, ty + 4, mark)

    # Flat-stacked black spiral sketchbook + swatch cards (x=19..25, y=8..13)
    cv.rect(19, 9, 25, 11, c("kuro", 2))
    cv.hline(19, 25, 8, c("steel", 5))
    cv.p(20, 8, c("kuro", 1))
    cv.p(22, 8, c("kuro", 1))
    cv.p(24, 8, c("kuro", 1))
    cv.hline(19, 25, 12, c("cream", 5))
    cv.hline(19, 25, 13, c("blue", 3))
    cv.hline(20, 21, 10, c("pink", 4))
    cv.hline(22, 23, 10, c("yellow", 5))

    # --- LOWER SHELF CONTENTS: Large Folios & Sketchbooks ---
    cv.rect(6, 17, 15, 18, c("white", 5))
    cv.hline(8, 12, 17, c("blue", 4))
    cv.hline(6, 15, 19, c("white", 6))
    cv.hline(6, 15, 20, c("navy", 3))
    cv.hline(6, 15, 21, c("cream", 5))
    cv.hline(6, 15, 22, c("brick", 4))
    cv.hline(6, 15, 23, c("brick", 3))

    lower_books = [
        (17, 18, "midori", 4, 3),
        (19, 20, "straw", 4, 3),
        (21, 22, "pink", 4, 3),
        (23, 25, "blue", 4, 2),
    ]
    for lx0, lx1, lr, lhi, lmid in lower_books:
        cv.hline(lx0, lx1, 17, c("cream", 5))
        cv.rect(lx0, 18, lx1, 23, c(lr, lmid))
        cv.vline(lx0, 18, 23, c(lr, lhi))

    # --- Slender Mustard-Yellow Tubular Steel Side Loops & Shelf Lips ---
    cv.hline(4, 6, 3, c("yellow", 5))
    cv.p(3, 4, c("yellow", 5))
    cv.p(6, 4, c("yellow", 2))
    cv.vline(3, 5, 26, c("yellow", 4))
    cv.vline(4, 5, 26, c("yellow", 3))
    cv.vline(2, 5, 25, c("yellow", 0))

    cv.hline(25, 27, 3, c("yellow", 4))
    cv.p(28, 4, c("yellow", 3))
    cv.vline(27, 5, 26, c("yellow", 3))
    cv.vline(28, 5, 26, c("orange", 2))
    cv.vline(29, 5, 25, c("yellow", 0))

    cv.hline(4, 27, 14, c("yellow", 5))
    cv.hline(4, 27, 15, c("yellow", 3))
    cv.hline(5, 26, 16, c("yellow", 0))

    cv.hline(4, 27, 24, c("yellow", 4))
    cv.hline(4, 27, 25, c("orange", 3))
    cv.hline(4, 27, 26, c("yellow", 0))

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c08-light-table-des (2x2 = 32x32, Class A)
# Brightly backlit tilted illustrator light table with inked storyboard
# sheets, marker cups, and ruler
# ---------------------------------------------------------------------------
def draw_light_table_des() -> Canvas:
    cv = Canvas(2, 2)  # 32x32

    # Ground contact shadow
    cv.hline(3, 29, 30, c("asphalt", 0))

    # --- Under-Desk Steel H-Legs & Supply Drawer Unit (x=3..28, y=19..29) ---
    cv.rect(3, 19, 5, 29, c("kuro", 3))
    cv.vline(3, 19, 29, c("kuro", 0))
    cv.vline(4, 20, 28, c("steel", 3))  # crisp brushed-steel highlight on left leg

    cv.rect(26, 19, 28, 29, c("kuro", 2))
    cv.vline(28, 19, 29, c("kuro", 0))

    # Steel footrest crossbar + drafting tilt quadrant brace
    cv.hline(6, 16, 26, c("steel", 4))
    cv.hline(6, 16, 27, c("kuro", 1))
    cv.line(6, 19, 10, 23, c("steel", 3))

    # Right under-desk 2-drawer oak supply box (x=17..26, y=19..25)
    cv.box_outline(17, 19, 26, 25, c("wood", 0))
    cv.rect(18, 20, 25, 21, c("cedar", 4))
    cv.hline(20, 23, 21, c("steel", 5))
    cv.hline(18, 25, 22, c("wood", 1))
    cv.rect(18, 23, 25, 24, c("cedar", 3))
    cv.hline(20, 23, 24, c("steel", 5))

    # --- Class A Tilted 3/4 Drafting & Lightbox Top (x=2..29, y=3..18 — strictly vertical sides!) ---
    cv.box_outline(2, 3, 29, 18, c("wood", 0))
    cv.rect(3, 4, 28, 16, c("cedar", 4))
    cv.hline(3, 28, 4, c("cedar", 5))
    cv.vline(3, 4, 16, c("cedar", 5))

    # Front raised pencil-stop ledge (y=16) + front fascia (y=17)
    cv.hline(3, 28, 16, c("cedar", 6))
    cv.hline(3, 28, 17, c("cedar", 3))

    # Clamp-mounted Architect LED Task Lamp on top-left corner (x=4..10, y=1..4)
    cv.rect(4, 2, 5, 4, c("kuro", 2))
    cv.hline(5, 9, 1, c("steel", 5))
    cv.hline(7, 10, 2, c("yellow", 5))  # warm LED lamp bar

    # --- Glowing Backlit LED Glass Lightbox Pad (x=5..22, y=5..14) ---
    cv.box_outline(4, 5, 23, 15, c("kuro", 2))
    cv.rect(5, 6, 22, 14, c("glass", 6))
    cv.rect(6, 7, 21, 13, c("white", 6))
    cv.p(5, 14, c("teal", 5))
    cv.hline(19, 21, 14, c("coolwhite", 4))

    # --- Inked Manga / Animation Storyboard Sheets taped to the Lightbox ---
    cv.p(7, 7, c("pink", 4))
    cv.p(13, 7, c("pink", 4))
    cv.box_outline(8, 8, 12, 10, c("ink", 2))
    cv.p(10, 9, c("blue", 4))
    cv.p(9, 9, c("ink", 1))
    cv.hline(8, 10, 12, c("ink", 2))
    cv.hline(11, 12, 12, c("blue", 4))

    cv.p(20, 7, c("teal", 4))
    cv.box_outline(15, 8, 19, 10, c("ink", 2))
    cv.p(17, 9, c("ink", 1))
    cv.box_outline(15, 11, 19, 13, c("ink", 2))
    cv.p(16, 12, c("blue", 5))
    cv.p(18, 12, c("ink", 2))

    # --- Right-Side Illustrator Tool Caddy: Marker Cup, Ink Pot & Metal Ruler ---
    cv.rect(25, 6, 27, 10, c("kuro", 2))
    cv.vline(25, 6, 10, c("steel", 4))
    cv.vline(25, 3, 5, c("pink", 4))
    cv.p(25, 2, c("pink", 5))
    cv.vline(26, 2, 5, c("yellow", 4))
    cv.p(26, 2, c("yellow", 5))
    cv.vline(27, 3, 5, c("teal", 4))
    cv.p(28, 4, c("blue", 4))
    cv.p(28, 5, c("blue", 3))

    cv.rect(25, 12, 27, 14, c("kuro", 1))
    cv.p(26, 11, c("red", 4))

    cv.hline(7, 19, 15, c("steel", 5))
    for rx in range(8, 19, 2):
        cv.p(rx, 15, c("steel", 3))

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c08-award-trophy-shf (2x3 = 32x48, Class A)
# Illuminated oak-and-glass office display case showcasing golden design
# trophies, patent plaques, and press clippings
# ---------------------------------------------------------------------------
def draw_award_trophy_shf() -> Canvas:
    cv = Canvas(2, 3)  # 32x48

    # Ground contact shadow
    cv.hline(3, 30, 46, c("asphalt", 0))

    # --- Class A Tall Oak-and-Glass Display Case (x=2..29, y=2..45) ---
    cv.box_outline(2, 2, 29, 45, c("wood", 0))

    # 6px deep 3/4 Horizontal Honey-Oak Top Crown (y=2..7) + 1px bevel (y=8) + fascia (y=9)
    cv.rect(3, 3, 28, 7, c("cedar", 4))
    cv.hline(3, 28, 3, c("cedar", 5))
    cv.hline(3, 20, 4, c("cedar", 5))
    cv.p(11, 5, c("cedar", 3))
    cv.p(23, 6, c("cedar", 3))
    cv.hline(3, 28, 8, c("cedar", 6))
    cv.hline(3, 28, 9, c("cedar", 3))

    cv.vline(3, 10, 34, c("cedar", 5))
    cv.vline(28, 10, 34, c("cedar", 3))

    # --- Illuminated Deep-Navy Display Vitrine Interior (x=4..27, y=10..34) ---
    cv.rect(4, 10, 27, 34, c("navy", 0))
    for lx in (8, 15, 23):
        cv.hline(lx - 1, lx + 1, 10, c("yellow", 5))
        cv.rect(lx - 2, 11, lx + 2, 13, c("navy", 1))
        cv.p(lx, 11, c("navy", 2))

    for gy in (18, 27):
        cv.hline(4, 27, gy, c("glass", 5))
        cv.hline(4, 27, gy + 1, c("navy", 1))

    # --- SHELF 1: Golden Design Trophies ---
    cv.rect(6, 16, 9, 17, c("kuro", 2))
    cv.rect(6, 13, 9, 15, c("red", 4))
    cv.p(6, 13, c("red", 5))
    cv.p(8, 14, c("yellow", 5))

    cv.rect(13, 16, 18, 17, c("darkwood", 3))
    cv.hline(14, 17, 16, c("yellow", 4))
    cv.vline(15, 14, 15, c("yellow", 4))
    cv.vline(16, 14, 15, c("orange", 3))
    cv.rect(13, 11, 18, 13, c("yellow", 4))
    cv.vline(14, 11, 13, c("yellow", 5))
    cv.p(14, 11, c("white", 6))
    cv.p(12, 12, c("yellow", 3))
    cv.p(19, 12, c("orange", 3))

    cv.hline(22, 25, 17, c("kuro", 2))
    cv.rect(22, 13, 24, 16, c("glass", 5))
    cv.vline(22, 12, 16, c("white", 6))
    cv.vline(24, 13, 16, c("glass", 3))

    # --- SHELF 2: Engraved Patent Plaques ---
    cv.rect(6, 20, 12, 26, c("darkwood", 3))
    cv.rect(7, 21, 11, 25, c("yellow", 4))
    cv.hline(7, 11, 21, c("yellow", 5))
    cv.hline(8, 10, 22, c("orange", 2))
    cv.hline(8, 10, 24, c("orange", 3))
    cv.p(10, 25, c("red", 4))

    cv.rect(19, 20, 25, 26, c("kuro", 2))
    cv.rect(20, 21, 24, 25, c("coolwhite", 5))
    cv.hline(21, 23, 22, c("steel", 2))
    cv.hline(21, 23, 24, c("steel", 3))
    cv.p(21, 25, c("blue", 4))

    # --- SHELF 3: Press Clippings & Feature Magazine Frame ---
    cv.box_outline(6, 29, 14, 34, c("kuro", 3))
    cv.rect(7, 30, 13, 33, c("white", 6))
    cv.hline(7, 13, 30, c("blue", 3))
    cv.rect(7, 31, 9, 33, c("teal", 4))
    cv.hline(11, 12, 31, c("coolwhite", 2))
    cv.hline(11, 12, 33, c("coolwhite", 2))

    cv.rect(18, 29, 24, 34, c("cream", 5))
    cv.hline(19, 23, 30, c("straw", 2))
    cv.hline(19, 22, 32, c("straw", 3))
    cv.p(23, 33, c("yellow", 4))
    cv.rect(25, 32, 26, 34, c("glass", 6))

    # Front Glass Door Seam, Brass Lock & Diagonal Specular Glints
    cv.vline(15, 10, 34, c("glass", 2))
    cv.p(15, 23, c("yellow", 4))
    cv.p(16, 23, c("steel", 4))
    for gx, gy in [(5, 12), (6, 13), (5, 14), (25, 11), (26, 12), (6, 22), (7, 23)]:
        cv.p(gx, gy, c("glass", 6))

    # --- Lower Solid Honey-Oak Credenza Cabinet Base (y=35..44) ---
    cv.hline(3, 28, 35, c("cedar", 6))
    cv.rect(3, 36, 28, 43, c("cedar", 4))
    cv.vline(3, 36, 43, c("cedar", 5))
    cv.vline(15, 36, 43, c("wood", 1))
    cv.vline(16, 36, 43, c("cedar", 5))
    cv.vline(13, 38, 40, c("yellow", 4))
    cv.vline(18, 38, 40, c("yellow", 4))
    cv.hline(3, 28, 44, c("wood", 1))

    return cv


# ---------------------------------------------------------------------------
# Batch Registry & 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c08-moodboard-wall", "무드보드 월", "3x2", "B", draw_moodboard_wall),
    ("mo2k-c08-3d-printer-bench", "3D프린터 작업대", "3x2", "A", draw_3d_printer_bench),
    ("mo2k-c08-sample-material", "자재 샘플 선반", "3x3", "A", draw_sample_material),
    ("mo2k-c08-arch-model-table", "도시 모형 전시대", "3x2", "A", draw_arch_model_table),
    ("mo2k-c08-ux-usability-lab", "UX 디바이스 바", "3x2", "B", draw_ux_usability_lab),
    ("mo2k-c08-kpi-dashboard-tv", "KPI 대시보드 TV", "3x2", "B", draw_kpi_dashboard_tv),
    ("mo2k-c08-whiteboard-cube", "스탠드업 테이블", "2x2", "A", draw_whiteboard_cube),
    ("mo2k-c08-studio-book-cart", "스튜디오 북카트", "2x2", "C", draw_studio_book_cart),
    ("mo2k-c08-light-table-des", "라이트박스 데스크", "2x2", "A", draw_light_table_des),
    ("mo2k-c08-award-trophy-shf", "수상 트로피 진열장", "2x3", "A", draw_award_trophy_shf),
]


def build_preview_4x(rendered: list[tuple[str, str, str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 286
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 | c08_b09 (Creative / Design / Startup Studio 10) | 4x + 1x QA Sheet [fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, _ko, dim_str, fclass, img) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        cx0 = pad + col_i * cell_w
        cy0 = header_h + pad + row_i * cell_h

        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(42, 40, 56, 255),
            outline=(76, 74, 90, 255),
        )

        up_w, up_h = img.width * scale, img.height * scale
        sx0 = cx0 + (cell_w - up_w) // 2
        sy0 = cy0 + 54 + (196 - up_h) // 2

        for ty in range(0, up_h, 16):
            for tx in range(0, up_w, 16):
                chk = (52, 50, 68, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (46, 44, 60, 255)
                draw.rectangle(
                    [sx0 + tx, sy0 + ty, min(sx0 + up_w - 1, sx0 + tx + 15), min(sy0 + up_h - 1, sy0 + ty + 15)],
                    fill=chk,
                )

        for gx in range(0, up_w + 1, 16 * scale):
            draw.line([(sx0 + gx, sy0), (sx0 + gx, sy0 + up_h)], fill=(70, 68, 88, 255))
        for gy in range(0, up_h + 1, 16 * scale):
            draw.line([(sx0, sy0 + gy), (sx0 + up_w, sy0 + gy)], fill=(70, 68, 88, 255))

        up_img = img.resize((up_w, up_h), resample=Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (sx0, sy0))

        # 1x actual-size preview cleanly framed in top-right header strip
        ix0 = cx0 + cell_w - img.width - 14
        iy0 = cy0 + 8
        draw.rectangle(
            [ix0 - 2, iy0 - 2, ix0 + img.width + 1, iy0 + img.height + 1],
            fill=(32, 30, 44, 255),
            outline=(64, 62, 80, 255),
        )
        sheet.alpha_composite(img, (ix0, iy0))

        short_id = item_id.replace("mo2k-c08-", "")
        draw.text((cx0 + 12, cy0 + 12), f"{idx+1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        badge_col = (104, 188, 116, 255) if fclass == "A" else ((108, 188, 160, 255) if fclass == "B" else (236, 208, 96, 255))
        draw.text(
            (cx0 + 12, cy0 + cell_h - 24),
            f"{dim_str} ({img.width}x{img.height}px) | Class {fclass}",
            fill=badge_col,
            font=font,
        )

    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, str, Image.Image]] = []
    for item_id, ko, dim_str, fclass, fn in ITEMS:
        cv = fn()
        out_file = PIECES_DIR / f"{item_id}.png"
        cv.verify_and_save(out_file)
        rendered.append((item_id, ko, dim_str, fclass, cv.img))
        print(f"[OK] {out_file.name} ({cv.w}x{cv.h}, Class {fclass})")

    build_preview_4x(rendered)
    print(f"[OK] QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
