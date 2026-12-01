#!/usr/bin/env python3
"""Wave 03: Steampunk v4 High-Density Infill Buildings & Yard Clutter (8 pieces).

Eliminates building-row gaps (4w & 5w flush red-brick infill buildings) and packs
courtyards, alleys, rowhouse yards, and quaysides with crates/barrels, handcarts,
canteen benches, stone-curbed rose flowerbeds, 1w niche planters, and overhead pipe bridges.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-steampunk-v2"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from common import ALLOWED_RGB, Canvas, R, RGBA, TRANSPARENT, hash2d, verify_sprite  # noqa: E402

OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v4-viaduct-boiler" / "pieces"


def _brick_wall(c: Canvas, x0: int, y0: int, w: int, h: int, seed: int = 11) -> None:
    for dy in range(h):
        y = y0 + dy
        row = dy // 3
        mortar_h = (dy % 3 == 2)
        shift = 3 if (row % 2 == 1) else 0
        for dx in range(w):
            x = x0 + dx
            if dy == 0 or dy == h - 1:
                c.set(x, y, R("brick", 0))
                continue
            if dx == 0 or dx == w - 1:
                c.set(x, y, R("oxblood_brick", 2))
                continue
            mortar_v = ((dx + shift) % 6 == 0)
            if mortar_h or mortar_v:
                c.set(x, y, R("soot_mortar", 3))
            else:
                hv = hash2d(x // 3, row, seed) % 7
                if hv in (0, 1):
                    c.set(x, y, R("brick", 4))
                elif hv == 2:
                    c.set(x, y, R("oxblood_brick", 6))
                elif hv == 6:
                    c.set(x, y, R("brick", 2))
                else:
                    c.set(x, y, R("brick", 3))


def _slate_roof(c: Canvas, x0: int, y0: int, w: int, h: int, verdigris: bool = False, seed: int = 19) -> None:
    ramp = "verdigris_mint" if verdigris else "welsh_blue_slate"
    for dy in range(h):
        y = y0 + dy
        t = dy / max(1, h - 1)
        course = (dy % 4 == 3)
        for dx in range(w):
            x = x0 + dx
            if dy == 0:
                c.set(x, y, R("kuro", 0))
            elif dy <= 2:
                c.set(x, y, R("stone", 5 if dy == 1 else 3))
            elif dy == h - 1:
                c.set(x, y, R("kuro", 0))
            elif course:
                c.set(x, y, R(ramp, 2))
            else:
                shingle_v = ((dx + (3 if (dy // 4) % 2 else 0)) % 6 == 0)
                if shingle_v:
                    c.set(x, y, R(ramp, 3))
                else:
                    base = 8 - int(t * 3.2)
                    hv = hash2d(dx // 3, dy // 4, seed) % 5
                    idx = max(3, min(10, base + (1 if hv == 0 else (-1 if hv == 4 else 0))))
                    c.set(x, y, R(ramp, idx))


def _chimney_with_steam(c: Canvas, x0: int, y0: int, h: int) -> None:
    for dy in range(h):
        y = y0 + dy
        for dx in range(9):
            x = x0 + dx
            if dx in (0, 8) or dy == 0:
                c.set(x, y, R("kuro", 0))
            elif dy in (1, 2):
                c.set(x, y, R("stone", 4 if dx < 6 else 2))
            else:
                c.set(x, y, R("brick", 4 if dx < 5 else 2))
    # Puff of billowing white steam drifting right
    blobs = [(x0 + 5, y0 - 2, 3), (x0 + 9, y0 - 4, 4), (x0 + 14, y0 - 6, 3)]
    for bx, by, br in blobs:
        for yy in range(by - br, by + br + 1):
            for xx in range(bx - br, bx + br + 1):
                d = math.hypot(xx - bx, yy - by)
                if d <= br + 0.3:
                    col = R("coolwhite", 5) if (xx - bx + yy - by) < 0 else R("coal_smoke_haze", 9)
                    if d >= br - 0.5:
                        col = R("coal_smoke_haze", 5)
                    c.set(xx, yy, col)


def _sash_window(c: Canvas, x0: int, y0: int, w: int, h: int, warm: bool = False, flowerbox: bool = False) -> None:
    # Stone lintel & sill
    c.fill_rect(x0 - 1, y0 - 2, w + 2, 2, R("stone", 4))
    c.hline(x0 - 1, x0 + w, y0 - 3, R("kuro", 0))
    c.fill_rect(x0, y0, w, h, R("kuro", 0))
    for dy in range(1, h - 1):
        for dx in range(1, w - 1):
            if dx == w // 2 or dy == h // 2:
                c.set(x0 + dx, y0 + dy, R("portland_ivory", 8))
            elif warm:
                c.set(x0 + dx, y0 + dy, R("gaslight_amber", 11 if (dx + dy) % 3 else 9))
            else:
                glint = (dx + dy) in (3, 4)
                c.set(x0 + dx, y0 + dy, R("coolwhite", 4) if glint else R("welsh_blue_slate", 6 if dy < h // 2 else 4))
    if flowerbox:
        c.fill_rect(x0 - 1, y0 + h, w + 2, 3, R("wood", 2))
        c.stroke_rect(x0 - 1, y0 + h, w + 2, 3, R("kuro", 0))
        for dx in range(0, w):
            c.set(x0 + dx, y0 + h - 1, R("english_ivy", 7 if dx % 2 == 0 else 5))
            if dx % 3 == 1:
                c.set(x0 + dx, y0 + h - 2, R("rose_petal", 9))
    else:
        c.fill_rect(x0 - 1, y0 + h, w + 2, 2, R("stone", 3))


def gen_rowhouse_narrow_4w() -> Image.Image:
    """4x7 (64x112): Zero-gap 4-tile narrow Victorian red-brick townhouse (door dx=1, dy=6)."""
    c = Canvas(64, 112)
    # Chimney + steam at top (y=2..18)
    _chimney_with_steam(c, 8, 6, 12)
    # Steep Welsh blue-slate roof (y=14..50)
    _slate_roof(c, 0, 14, 64, 36, verdigris=False, seed=41)
    # Dormer window centered on roof (x=22..41, y=22..38)
    c.fill_rect(21, 22, 22, 17, R("kuro", 0))
    for i in range(6):
        c.hline(21 + i, 42 - i, 21 - i // 2, R("stone", 4))
    _sash_window(c, 24, 25, 16, 12, warm=True, flowerbox=False)
    # Stone cornice (y=50..53)
    c.fill_rect(0, 50, 64, 4, R("stone", 4))
    c.hline(0, 63, 50, R("stone", 6))
    c.hline(0, 63, 53, R("kuro", 0))
    # 2-story brick facade (y=54..105) + stone plinth (y=105..111)
    _brick_wall(c, 0, 54, 64, 52, seed=43)
    c.hline(0, 63, 78, R("stone", 3))
    c.fill_rect(0, 105, 64, 7, R("stone", 2))
    c.hline(0, 63, 105, R("stone", 4))
    c.hline(0, 63, 111, R("kuro", 0))
    # Upper floor twin sash windows
    _sash_window(c, 8, 59, 16, 14, warm=False, flowerbox=True)
    _sash_window(c, 38, 59, 16, 14, warm=False, flowerbox=True)
    # Ground floor: green door at dx=1 (x=16..31, y=82..109) + parlor window on right
    c.fill_rect(15, 79, 18, 3, R("stone", 5))
    c.fill_rect(16, 82, 16, 28, R("kuro", 0))
    for dy in range(1, 27):
        for dx in range(1, 15):
            panel = (4 <= dy <= 11 or 15 <= dy <= 23) and (3 <= dx <= 12)
            c.set(16 + dx, 82 + dy, R("british_racing_green", 4 if panel else 6))
    c.set(28, 96, R("gilded_brass", 10))
    c.fill_rect(15, 109, 18, 2, R("stone", 4))
    _sash_window(c, 38, 84, 18, 15, warm=True, flowerbox=True)
    return c.im


def gen_brick_annex_5w() -> Image.Image:
    """5x7 (80x112): Zero-gap 5-tile red-brick & verdigris workshop/warehouse annex (door dx=2, dy=6)."""
    c = Canvas(80, 112)
    _chimney_with_steam(c, 54, 6, 12)
    _slate_roof(c, 0, 14, 80, 34, verdigris=True, seed=57)
    # Skylight strip on verdigris roof
    c.fill_rect(12, 24, 34, 9, R("kuro", 0))
    for dx in range(1, 33):
        for dy in range(1, 8):
            c.set(12 + dx, 24 + dy, R("kuro", 1) if dx % 6 == 0 else R("gaslight_amber", 10 if dy < 5 else 8))
    # Cornice & brick body
    c.fill_rect(0, 48, 80, 4, R("stone", 4))
    c.hline(0, 79, 51, R("kuro", 0))
    _brick_wall(c, 0, 52, 80, 53, seed=61)
    c.fill_rect(0, 105, 80, 7, R("stone", 2))
    c.hline(0, 79, 105, R("stone", 4))
    c.hline(0, 79, 111, R("kuro", 0))
    # Copper vertical downpipe along right edge
    for y in range(48, 110):
        c.set(74, y, R("burnished_copper", 2))
        c.set(75, y, R("burnished_copper", 8))
        c.set(76, y, R("burnished_copper", 5))
        c.set(77, y, R("kuro", 0))
    # Upper arched workshop windows
    _sash_window(c, 10, 58, 22, 14, warm=True, flowerbox=False)
    _sash_window(c, 44, 58, 22, 14, warm=False, flowerbox=False)
    # Central iron door at dx=2 (x=32..47, y=81..109) + side windows + warm wall lamp
    c.fill_rect(31, 78, 18, 3, R("stone", 5))
    c.fill_rect(32, 81, 16, 28, R("kuro", 0))
    for dy in range(1, 27):
        for dx in range(1, 15):
            col = R("gunmetal_blue", 2 if dx == 7 else (5 if (dx + dy) % 5 == 0 else 4))
            c.set(32 + dx, 81 + dy, col)
    _sash_window(c, 8, 84, 18, 14, warm=True, flowerbox=False)
    _sash_window(c, 52, 84, 16, 14, warm=False, flowerbox=False)
    # Small warm lantern above door
    c.fill_rect(38, 72, 4, 5, R("gaslight_amber", 11))
    c.stroke_rect(37, 71, 6, 7, R("kuro", 0))
    return c.im


def _draw_crate(c: Canvas, x0: int, y0: int, w: int, h: int, ramp: str = "wood") -> None:
    top_h = max(3, h // 4)
    c.fill_rect(x0, y0, w, h, R("kuro", 0))
    # Top 3/4 plane
    for dy in range(1, top_h):
        for dx in range(1, w - 1):
            c.set(x0 + dx, y0 + dy, R(ramp, 5 if dx % 4 != 0 else 4))
    c.hline(x0 + 1, x0 + w - 2, y0 + top_h, R("kuro", 0))
    # Front plank face with diagonal cross-brace
    for dy in range(top_h + 1, h - 1):
        for dx in range(1, w - 1):
            frame = dx in (1, 2, w - 3, w - 2) or dy in (top_h + 1, h - 2)
            diag = abs((dx - 1) - int((dy - top_h - 1) * (w - 3) / max(1, h - top_h - 3))) <= 1
            if frame or diag:
                c.set(x0 + dx, y0 + dy, R(ramp, 4))
            else:
                c.set(x0 + dx, y0 + dy, R(ramp, 2 if dy % 3 == 0 else 3))


def _draw_barrel(c: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    for dy in range(h):
        for dx in range(w):
            if (dy in (0, h - 1)) and (dx in (0, w - 1)):
                continue
            if dx in (0, w - 1) or dy in (0, h - 1):
                c.set(x0 + dx, y0 + dy, R("kuro", 0))
            elif dy <= 3:
                c.set(x0 + dx, y0 + dy, R("cedar", 4 if dx < w - 3 else 3))
            elif dy == 4 or dy in (h // 2, h - 4):
                c.set(x0 + dx, y0 + dy, R("pewter_zinc", 6 if dx < w // 2 else 3))
            else:
                c.set(x0 + dx, y0 + dy, R("wood", 4 if 2 <= dx <= w // 2 else (2 if dx >= w - 3 else 3)))


def gen_crate_barrel_yard() -> Image.Image:
    """3x2 (48x32): Dense industrial shipping crate & iron-hooped barrel cluster."""
    c = Canvas(48, 32)
    # Ground shadow
    c.fill_rect(2, 26, 44, 5, R("asphalt", 0))
    # Back tall crate + side crate + stacked small crate + two barrels
    _draw_crate(c, 3, 4, 18, 24, "wood")
    _draw_crate(c, 20, 10, 15, 19, "cedar")
    _draw_crate(c, 8, 14, 13, 15, "teak_varnish")
    _draw_barrel(c, 33, 12, 12, 17)
    _draw_barrel(c, 25, 15, 11, 15)
    return c.im


def gen_handcart_tools() -> Image.Image:
    """2x2 (32x32): Two-wheeled stevedore timber handcart loaded with copper pipe coil & crate."""
    c = Canvas(32, 32)
    c.fill_rect(3, 25, 26, 4, R("asphalt", 0))
    # Cart bed & side rails
    c.fill_rect(3, 14, 21, 9, R("kuro", 0))
    c.fill_rect(4, 15, 19, 7, R("wood", 3))
    c.hline(4, 22, 15, R("wood", 5))
    # Handles extending right
    c.hline(23, 30, 16, R("kuro", 0))
    c.hline(23, 30, 17, R("wood", 4))
    c.hline(23, 29, 20, R("wood", 2))
    # Cargo: crate + burnished copper pipe ring on bed
    _draw_crate(c, 5, 6, 11, 11, "cedar")
    for yy in range(8, 16):
        for xx in range(15, 23):
            d = math.hypot(xx - 18.5, yy - 11.5)
            if 1.5 <= d <= 3.6:
                c.set(xx, yy, R("burnished_copper", 8 if xx < 19 else 4))
    # Spoked iron wheel at bottom center
    cx, cy, r = 13, 23, 5
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = math.hypot(xx - cx, yy - cy)
            if d <= r + 0.4:
                if d >= r - 1.0:
                    c.set(xx, yy, R("kuro", 0))
                elif d >= r - 2.0 or xx == cx or yy == cy:
                    c.set(xx, yy, R("pewter_zinc", 6))
                elif d <= 1.3:
                    c.set(xx, yy, R("burnished_copper", 7))
    return c.im


def gen_picnic_table_pair() -> Image.Image:
    """4x2 (64x32): Twin sturdy timber canteen picnic tables & benches (Image 1 Foreman Canteen yard)."""
    c = Canvas(64, 32)
    for ox in (2, 34):
        c.fill_rect(ox, 25, 28, 5, R("asphalt", 0))
        # Back bench
        c.fill_rect(ox + 2, 8, 24, 4, R("kuro", 0))
        c.fill_rect(ox + 3, 9, 22, 2, R("wood", 4))
        # Table top (3/4 plane)
        c.fill_rect(ox + 1, 11, 26, 9, R("kuro", 0))
        for dy in range(1, 8):
            for dx in range(1, 25):
                c.set(ox + 1 + dx, 11 + dy, R("cedar", 3 if dy in (3, 6) else (5 if dy <= 2 else 4)))
        # Table legs
        c.fill_rect(ox + 4, 20, 3, 7, R("wood", 1))
        c.fill_rect(ox + 21, 20, 3, 7, R("wood", 1))
        # Front bench
        c.fill_rect(ox, 20, 28, 5, R("kuro", 0))
        c.fill_rect(ox + 1, 21, 26, 3, R("teak_varnish", 6))
        c.hline(ox + 1, ox + 26, 23, R("wood", 2))
        c.fill_rect(ox + 3, 25, 3, 4, R("kuro", 0))
        c.fill_rect(ox + 22, 25, 3, 4, R("kuro", 0))
    return c.im


def gen_shrub_flowerbed_3w() -> Image.Image:
    """3x2 (48x32): Raised dressed-stone curb flowerbed with lush boxwood shrubs & roses."""
    c = Canvas(48, 32)
    c.fill_rect(1, 27, 46, 4, R("asphalt", 0))
    # Stone planter curb (y=18..29)
    c.fill_rect(2, 18, 44, 12, R("kuro", 0))
    c.fill_rect(3, 19, 42, 3, R("stone", 5))
    for dy in range(22, 29):
        for dx in range(3, 45):
            joint = (dx % 8 == 0) or (dy == 25)
            c.set(dx, dy, R("stone", 1 if joint else 3))
    # Billowing green shrub mounds (y=4..21)
    lobes = [(11, 14, 8, 7), (24, 12, 10, 8), (37, 14, 8, 7), (17, 16, 7, 6), (31, 16, 7, 6)]
    for y in range(3, 22):
        for x in range(3, 45):
            best = 99.0
            for lx, ly, rx, ry in lobes:
                d = math.hypot((x - lx) / rx, (y - ly) / ry)
                if d < best:
                    best = d
            if best <= 1.0:
                if best >= 0.86:
                    c.set(x, y, R("english_ivy", 0))
                else:
                    lit = (y < 12) or (x < 24 and y < 15)
                    hv = hash2d(x, y, 71) % 7
                    if hv == 0 and y >= 8:
                        c.set(x, y, R("rose_petal", 10 if lit else 7))
                    elif hv == 1 and y >= 10:
                        c.set(x, y, R("crimson_enamel", 9))
                    else:
                        c.set(x, y, R("english_ivy", (9 if hv < 4 else 7) if lit else (5 if hv < 5 else 3)))
    return c.im


def gen_shrub_planter_1w() -> Image.Image:
    """1x2 (16x32): 1-tile stone pot with boxwood bush & crimson blossoms for 1-tile building niches."""
    c = Canvas(16, 32)
    c.fill_rect(2, 28, 12, 3, R("asphalt", 0))
    # Stone pot (y=19..29)
    c.fill_rect(2, 19, 12, 11, R("kuro", 0))
    c.fill_rect(3, 20, 10, 2, R("stone", 5))
    c.fill_rect(4, 22, 8, 7, R("stone", 3))
    c.vline(4, 22, 28, R("stone", 4))
    c.vline(11, 22, 28, R("stone", 2))
    # Round bush crown (cx=7.5, cy=13, r=6.5)
    for y in range(6, 21):
        for x in range(1, 15):
            d = math.hypot(x - 7.5, y - 13.0)
            if d <= 6.4:
                if d >= 5.4:
                    c.set(x, y, R("english_ivy", 0))
                elif (x, y) in ((5, 11), (10, 13), (7, 15)):
                    c.set(x, y, R("rose_petal", 10))
                elif (x, y) in ((9, 10), (5, 15)):
                    c.set(x, y, R("crimson_enamel", 9))
                else:
                    lit = (x + y) < 20
                    c.set(x, y, R("english_ivy", 8 if lit else 4))
    return c.im


def gen_overhead_pipe_bridge_4w() -> Image.Image:
    """4x3 (64x48): Passable overhead steel truss gantry carrying twin copper & verdigris steam pipes."""
    c = Canvas(64, 48)
    # Upper copper steam pipe (y=6..13)
    for y in range(6, 14):
        idx = {6: 0, 7: 5, 8: 10, 9: 8, 10: 6, 11: 4, 12: 2, 13: 0}[y]
        col = R("kuro", 0) if idx == 0 else R("burnished_copper", idx)
        c.hline(0, 63, y, col)
    # Lower verdigris pipe (y=15..21)
    for y in range(15, 22):
        idx = {15: 0, 16: 5, 17: 9, 18: 7, 19: 5, 20: 2, 21: 0}[y]
        col = R("kuro", 0) if idx == 0 else R("verdigris_mint", idx)
        c.hline(0, 63, y, col)
    # Steel lattice truss beam underneath (y=22..30) — rows y=31..47 kept transparent so streets walk freely!
    c.hline(0, 63, 22, R("kuro", 0))
    c.hline(0, 63, 23, R("pewter_zinc", 7))
    c.hline(0, 63, 29, R("pewter_zinc", 4))
    c.hline(0, 63, 30, R("kuro", 0))
    for x in range(0, 64):
        if x % 8 in (0, 7):
            c.vline(x, 5, 30, R("pewter_zinc", 3 if x % 8 == 7 else 6))
        diag = (x % 8)
        yy = 24 + (diag if (x // 8) % 2 == 0 else (7 - diag)) * 5 // 7
        c.set(x, yy, R("gunmetal_blue", 6))
        c.set(x, min(29, yy + 1), R("kuro", 0))
    # Central brass valve wheel & white steam wisp at top
    cx, cy, r = 32, 13, 6
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = math.hypot(xx - cx, yy - cy)
            if r - 1.5 <= d <= r or (d <= r and (xx == cx or yy == cy)):
                c.set(xx, yy, R("kuro", 0) if d >= r - 0.6 else R("gilded_brass", 10))
    return c.im


def gen_pipe_cross_valve() -> Image.Image:
    """3x2 (48x32): 4-way/3-way Boiler Main Junction — receives horizontal pipe from WEST (x=0..18, y=6..15),
    sends horizontal branch EAST (x=18..47, y=6..15) through a 6-spoke brass valve wheel into Shed 1,
    AND drops vertical manifold SOUTH (x=9..18, y=15..31) down to Sheds 2 & 3!
    Matches w01 exact HP_COPPER_IDX / VP_COPPER_IDX profile at y=6..15 and x=9..18!
    """
    w01_tee = Image.open(OUT_DIR / "sp-v4-pipe-tee-valve.png").convert("RGBA")
    w01_h = Image.open(OUT_DIR / "sp-v4-pipe-h-2w.png").convert("RGBA")
    w01_se = Image.open(OUT_DIR / "sp-v4-pipe-elbow-se.png").convert("RGBA")
    im = Image.new("RGBA", (48, 32), TRANSPARENT)
    # Left 32x32: start from elbow-se (receives west x=0..18, y=6..15 and drops south x=9..18, y=15..31)
    im.paste(w01_se, (0, 0))
    # Right 30x32 (x=18..47): copy east horizontal pipe + 6-spoke gilded_brass valve wheel from tee-valve!
    east_branch = w01_tee.crop((18, 0, 48, 32))
    im.paste(east_branch, (18, 0), east_branch)
    # Smooth continuous horizontal pipe top across x=8..19, y=6..15 using w01_h profile
    horiz_seg = w01_h.crop((6, 6, 20, 16))
    im.paste(horiz_seg, (6, 6))
    return im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [
        ("sp-v4-rowhouse-narrow-4w.png", gen_rowhouse_narrow_4w),
        ("sp-v4-brick-annex-5w.png", gen_brick_annex_5w),
        ("sp-v4-crate-barrel-yard.png", gen_crate_barrel_yard),
        ("sp-v4-handcart-tools.png", gen_handcart_tools),
        ("sp-v4-picnic-table-pair.png", gen_picnic_table_pair),
        ("sp-v4-shrub-flowerbed-3w.png", gen_shrub_flowerbed_3w),
        ("sp-v4-shrub-planter-1w.png", gen_shrub_planter_1w),
        ("sp-v4-overhead-pipe-bridge-4w.png", gen_overhead_pipe_bridge_4w),
        ("sp-v4-pipe-cross-valve.png", gen_pipe_cross_valve),
    ]
    for fname, fn in jobs:
        im = fn()
        out_p = OUT_DIR / fname
        im.save(out_p, format="PNG")
        rep = verify_sprite(out_p, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok:
            raise RuntimeError(f"{fname} failed verify: {rep.errors}")
        print(f"[PASS] {fname:34s} {im.width:3d}x{im.height:<3d} colors={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations}")


if __name__ == "__main__":
    main()
