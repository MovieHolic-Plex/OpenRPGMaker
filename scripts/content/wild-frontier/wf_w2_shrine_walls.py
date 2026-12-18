#!/usr/bin/env python3
"""Wild-Frontier Wave 2 — Batch 1:
Shrine Interior Modular Walls, Abyss Ledges, 16-Mask Energy Barrier & 6 Hero Shrine Mechanisms.

Genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, strict binary alpha 0|255):

1. Shrine Interior Modular Wall & Abyss Kit (`tiledata/wild-frontier/walls/shrine-interior/`, 16 PNGs):
   - `wall-cap-mid.png`, `wall-cap-n.png`, `wall-cap-s.png`, `wall-cap-w.png`, `wall-cap-e.png`,
     `wall-cap-nw.png`, `wall-cap-ne.png`, `wall-cap-sw.png`, `wall-cap-se.png` (9 x 16x16)
   - `wall-face-plain.png`, `wall-face-rune-cyan.png`, `wall-face-rune-amber.png` (3 x 16x32)
   - `abyss-rim-n.png`, `abyss-rim-s.png`, `abyss-rim-w.png`, `abyss-rim-e.png` (4 x 16x16)

2. 16-Mask Cardinal Autotile Energy Barrier (`tiledata/wild-frontier/fences/shrine-glass-barrier/`, 16 PNGs):
   - `m_00.png` .. `m_15.png` (16 x 16x16, Bitmask N=1, E=2, S=4, W=8)

3. 6 Hero Shrine Structural Mechanisms (`tiledata/wild-frontier/props/shrine-interior/`, 6 PNGs):
   - `shrine-laser-gate-on.png`       (48x48, 3x3)
   - `shrine-laser-gate-off.png`      (48x48, 3x3)
   - `shrine-elevator-platform.png`   (48x32, 3x2)
   - `shrine-conveyor-h.png`          (48x16, 3x1)
   - `shrine-conveyor-v.png`          (32x32, 2x2)
   - `shrine-monk-barrier-cage.png`   (48x48, 3x3)

4. Verification & 4x Visual QA Sheet:
   - Verifies every generated PNG with `objectgen_v2.palette.verify_sprite`.
   - Renders 4x QA sheet `w2_b1_shrine_walls_4x.png` with an assembled mini shrine room
     diorama beside a 24x32 character from `FantasyPeople1.png` plus all 38 individual pieces.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
SHRINE_FLOOR_MASTER = WORKSPACE / "tiledata" / "wild-frontier" / "masters64" / "shrine-floor.png"

WALLS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "walls" / "shrine-interior"
BARRIER_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "fences" / "shrine-glass-barrier"
PROPS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "shrine-interior"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w2_vqa/w2_b1_shrine_walls_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    s = h.strip().lstrip("#")
    rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    if rgb == (0, 0, 0):
        raise ValueError(f"Pure black #000000 is forbidden: {h}")
    return (rgb[0], rgb[1], rgb[2], 255)


def load_ramps() -> Ramps:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {k: [hex_to_rgba(c) for c in v] for k, v in raw.items()}


def hash2d(x: int, y: int, seed: int = 29) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n & 0x7FFFFFFF) % 97


class Canvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, fill: RGBA = CLEAR) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[fill for _ in range(w)] for _ in range(h)]

    def clone(self) -> Canvas:
        out = Canvas(self.w, self.h)
        out.px = [row[:] for row in self.px]
        return out

    def set(self, x: int, y: int, c: RGBA | None) -> None:
        if c is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), CLEAR)
        im.putdata([c for row in self.px for c in row])
        return im


# ===========================================================================
# 1A. SHRINE INTERIOR 9-SLICE MODULAR WALL CAPS (9 x 16x16)
# ===========================================================================

def build_wall_cap_mid_canvas(ramps: Ramps) -> Canvas:
    """Build seamless 16x16 dark-slate upper wall cap with carved Sheikah geometric grooves."""
    cv = Canvas(16, 16)
    kuro = ramps["kuro"]
    asph = ramps["asphalt"]
    kawara = ramps["kawara"]
    pave = ramps["pavement"]
    tile = ramps["tile"]
    straw = ramps["straw"]
    teal = ramps["teal"]

    # Base honed dark-basalt upper stone texture (distinctly darker than walkable floor)
    for y in range(16):
        for x in range(16):
            h = hash2d(x, y, 53)
            in_core = (4 < x < 11) and (4 < y < 11)
            if in_core:
                col = kuro[2] if h < 45 else (kawara[1] if h < 72 else asph[1])
            else:
                col = asph[1] if h < 52 else (kuro[1] if h < 82 else kuro[2])
            cv.set(x, y, col)

    # Continuous multi-tile carved Sheikah grooves crossing borders cleanly at index 4 & 11
    for i in range(16):
        # Horizontal main grooves at y=4 and y=11 with 1px NW-lit stone bevel on y+1
        cv.set(i, 4, kuro[0])
        cv.set(i, 11, kuro[0])
        if i not in (4, 11):
            cv.set(i, 5, pave[1] if (i % 3 == 0) else kuro[2])
            cv.set(i, 12, kuro[2] if (i % 2 == 0) else asph[2])

        # Vertical grooves at x=4 and x=11 with 1px W-lit stone bevel on x+1
        cv.set(4, i, kuro[0])
        cv.set(11, i, kuro[0])
        if i not in (4, 11):
            cv.set(5, i, kawara[2] if (i % 4 in (1, 2)) else kuro[2])
            cv.set(12, i, kuro[2])

    # Recessed bronze/slate pin sockets at groove crossings (4,4), (11,4), (4,11), (11,11)
    for gx, gy in ((4, 4), (11, 4), (4, 11), (11, 11)):
        cv.set(gx, gy, tile[0])
        cv.set(gx + 1, gy + 1, straw[1] if (gx == gy) else kawara[2])

    # Subtle inner Sheikah stepped circuit square inside (6..9, 6..9)
    cv.hline(6, 9, 6, tile[0])
    cv.hline(6, 9, 9, kuro[0])
    cv.vline(6, 6, 9, tile[0])
    cv.vline(9, 6, 9, kuro[0])
    cv.set(7, 7, kawara[2])
    cv.set(8, 7, teal[0])
    cv.set(7, 8, tile[1])
    cv.set(8, 8, kuro[1])

    # Secondary outer cross-tile micro circuit ticks at border midpoints (x=7..8, y=7..8)
    for k in (0, 1, 14, 15):
        cv.set(7, k, tile[0])
        cv.set(8, k, kuro[2])
        cv.set(k, 7, tile[0])
        cv.set(k, 8, kuro[2])

    return cv


def apply_wall_cap_north(cv: Canvas, ramps: Ramps, x0: int = 0, x1: int = 15) -> None:
    """Apply sunlit 3/4 north bevelled coping along y=0..3 for x in [x0..x1]."""
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    kawara = ramps["kawara"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    teal = ramps["teal"]
    glass = ramps["glass"]

    for x in range(x0, x1 + 1):
        cv.set(x, 0, kuro[0])
        # Top-left sunlit coping bevel with antique bronze clasp inlays
        if x in (3, 4, 11, 12):
            cv.set(x, 1, cream[3] if x in (3, 11) else straw[3])
            cv.set(x, 2, straw[2])
        elif x in (7, 8):
            cv.set(x, 1, glass[3] if x == 7 else teal[2])
            cv.set(x, 2, kawara[3])
        else:
            cv.set(x, 1, ibushi[4] if (x % 2 == 0) else pave[3])
            cv.set(x, 2, kawara[2] if (x % 3 != 0) else kuro[3])
        cv.set(x, 3, kuro[0])


def apply_wall_cap_south(cv: Canvas, ramps: Ramps, x0: int = 0, x1: int = 15) -> None:
    """Apply 3/4 overhanging south cornice molding along y=12..15 (mates cleanly above wall-face)."""
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    kawara = ramps["kawara"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    flag = ramps["flagstone"]
    tile = ramps["tile"]
    teal = ramps["teal"]

    for x in range(x0, x1 + 1):
        cv.set(x, 12, kuro[0])
        # Sculpted upper cornice ridge (y=13) + shaded chamfered soffit (y=14..15)
        if x in (3, 4, 11, 12):
            cv.set(x, 13, cream[3] if x in (3, 11) else straw[3])
            cv.set(x, 14, straw[1] if x in (3, 11) else flag[1])
        elif x in (7, 8):
            cv.set(x, 13, ibushi[4])
            cv.set(x, 14, teal[1] if x == 7 else tile[1])
        else:
            cv.set(x, 13, pave[3] if (x % 2 == 0) else kawara[3])
            cv.set(x, 14, kuro[2] if (x % 2 == 0) else pave[1])
        cv.set(x, 15, kuro[0])


def apply_wall_cap_west(cv: Canvas, ramps: Ramps, y0: int = 0, y1: int = 15) -> None:
    """Apply sunlit 3/4 west bevelled coping along x=0..3 for y in [y0..y1]."""
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    kawara = ramps["kawara"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    teal = ramps["teal"]
    glass = ramps["glass"]

    for y in range(y0, y1 + 1):
        cv.set(0, y, kuro[0])
        if y in (3, 4, 11, 12):
            cv.set(1, y, cream[3] if y in (3, 11) else straw[3])
            cv.set(2, y, straw[2])
        elif y in (7, 8):
            cv.set(1, y, glass[3] if y == 7 else teal[2])
            cv.set(2, y, kawara[3])
        else:
            cv.set(1, y, ibushi[4] if (y % 2 == 0) else pave[3])
            cv.set(2, y, kawara[2] if (y % 3 != 0) else kuro[3])
        cv.set(3, y, kuro[0])


def apply_wall_cap_east(cv: Canvas, ramps: Ramps, y0: int = 0, y1: int = 15) -> None:
    """Apply shaded 3/4 east bevelled coping along x=12..15 for y in [y0..y1]."""
    kuro = ramps["kuro"]
    pave = ramps["pavement"]
    straw = ramps["straw"]
    flag = ramps["flagstone"]
    tile = ramps["tile"]
    teal = ramps["teal"]

    for y in range(y0, y1 + 1):
        cv.set(12, y, kuro[0])
        if y in (3, 4, 11, 12):
            cv.set(13, y, straw[2] if y in (3, 11) else flag[2])
            cv.set(14, y, straw[0] if y in (3, 11) else kuro[1])
        elif y in (7, 8):
            cv.set(13, y, teal[1] if y == 7 else tile[2])
            cv.set(14, y, tile[0])
        else:
            cv.set(13, y, pave[2] if (y % 2 == 0) else kuro[3])
            cv.set(14, y, kuro[1] if (y % 2 == 0) else pave[0])
        cv.set(15, y, kuro[0])


def build_wall_caps(ramps: Ramps) -> dict[str, Image.Image]:
    """Generate all 9 modular 16x16 Sheikah upper wall cap tiles with 0-seam corner miters."""
    mid = build_wall_cap_mid_canvas(ramps)
    kuro = ramps["kuro"]
    cream = ramps["cream"]
    straw = ramps["straw"]
    flag = ramps["flagstone"]
    glass = ramps["glass"]
    teal = ramps["teal"]
    ibushi = ramps["ibushi"]

    c_n = mid.clone()
    apply_wall_cap_north(c_n, ramps, 0, 15)

    c_s = mid.clone()
    apply_wall_cap_south(c_s, ramps, 0, 15)

    c_w = mid.clone()
    apply_wall_cap_west(c_w, ramps, 0, 15)

    c_e = mid.clone()
    apply_wall_cap_east(c_e, ramps, 0, 15)

    # NW corner: miter x=0..3, y=0..3 with carved bronze & cyan corner boss
    c_nw = mid.clone()
    apply_wall_cap_north(c_nw, ramps, 4, 15)
    apply_wall_cap_west(c_nw, ramps, 4, 15)
    for y in range(4):
        for x in range(4):
            c_nw.set(x, y, kuro[0])
    c_nw.set(1, 1, cream[4])
    c_nw.set(2, 1, cream[3])
    c_nw.set(3, 1, ibushi[4])
    c_nw.set(1, 2, cream[3])
    c_nw.set(2, 2, glass[4])
    c_nw.set(3, 2, straw[2])
    c_nw.set(1, 3, ibushi[4])
    c_nw.set(2, 3, straw[2])
    c_nw.set(3, 3, kuro[0])

    # NE corner: miter x=12..15, y=0..3
    c_ne = mid.clone()
    apply_wall_cap_north(c_ne, ramps, 0, 11)
    apply_wall_cap_east(c_ne, ramps, 4, 15)
    for y in range(4):
        for x in range(12, 16):
            c_ne.set(x, y, kuro[0])
    c_ne.set(12, 1, ibushi[4])
    c_ne.set(13, 1, straw[3])
    c_ne.set(14, 1, straw[2])
    c_ne.set(12, 2, straw[2])
    c_ne.set(13, 2, teal[2])
    c_ne.set(14, 2, flag[1])
    c_ne.set(12, 3, kuro[0])
    c_ne.set(13, 3, straw[2])
    c_ne.set(14, 3, kuro[1])

    # SW corner: miter x=0..3, y=12..15
    c_sw = mid.clone()
    apply_wall_cap_south(c_sw, ramps, 4, 15)
    apply_wall_cap_west(c_sw, ramps, 0, 11)
    for y in range(12, 16):
        for x in range(4):
            c_sw.set(x, y, kuro[0])
    c_sw.set(1, 12, ibushi[4])
    c_sw.set(2, 12, straw[2])
    c_sw.set(3, 12, kuro[0])
    c_sw.set(1, 13, cream[3])
    c_sw.set(2, 13, teal[2])
    c_sw.set(3, 13, straw[3])
    c_sw.set(1, 14, straw[2])
    c_sw.set(2, 14, straw[1])
    c_sw.set(3, 14, flag[1])

    # SE corner: miter x=12..15, y=12..15
    c_se = mid.clone()
    apply_wall_cap_south(c_se, ramps, 0, 11)
    apply_wall_cap_east(c_se, ramps, 0, 11)
    for y in range(12, 16):
        for x in range(12, 16):
            c_se.set(x, y, kuro[0])
    c_se.set(12, 12, kuro[0])
    c_se.set(13, 12, straw[2])
    c_se.set(14, 12, kuro[1])
    c_se.set(12, 13, straw[2])
    c_se.set(13, 13, teal[1])
    c_se.set(14, 13, flag[1])
    c_se.set(12, 14, flag[1])
    c_se.set(13, 14, straw[0])
    c_se.set(14, 14, kuro[1])

    return {
        "wall-cap-mid.png": mid.to_image(),
        "wall-cap-n.png": c_n.to_image(),
        "wall-cap-s.png": c_s.to_image(),
        "wall-cap-w.png": c_w.to_image(),
        "wall-cap-e.png": c_e.to_image(),
        "wall-cap-nw.png": c_nw.to_image(),
        "wall-cap-ne.png": c_ne.to_image(),
        "wall-cap-sw.png": c_sw.to_image(),
        "wall-cap-se.png": c_se.to_image(),
    }


# ===========================================================================
# 1B. 2-TILE TALL CARVED SHEIKAH TEMPLE WALL FACES (3 x 16x32)
# ===========================================================================

def build_wall_face(ramps: Ramps, variant: str) -> Image.Image:
    """Build 16x32 2-tile tall carved Sheikah temple wall (`plain` | `cyan` | `amber`)."""
    cv = Canvas(16, 32)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    kawara = ramps["kawara"]
    asph = ramps["asphalt"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    flag = ramps["flagstone"]
    tile = ramps["tile"]
    ink = ramps["ink"]

    glass = ramps["glass"]
    teal = ramps["teal"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]

    yellow = ramps["yellow"]
    orange = ramps["orange"]
    rooft = ramps["rooftile"]
    cha = ramps["cha"]

    # 1) Upper Top Cap Bevel & Overhang Cornice Shadow (y=0..3)
    for x in range(16):
        is_pilaster = x in (0, 1, 14, 15)
        cv.set(x, 0, pave[2] if (x % 2 == 0) else kuro[2])
        if x in (3, 4, 11, 12):
            cv.set(x, 1, cream[3] if x in (3, 11) else straw[3])
            cv.set(x, 2, straw[1])
        elif is_pilaster:
            cv.set(x, 1, ibushi[4] if x <= 1 else pave[3])
            cv.set(x, 2, kuro[2] if x <= 1 else kuro[1])
        else:
            cv.set(x, 1, ibushi[3] if (x % 2 == 0) else kawara[3])
            cv.set(x, 2, pave[2] if (x % 3 != 0) else kuro[2])
        cv.set(x, 3, kuro[0] if not is_pilaster else kuro[1])

    # 2) Upper Carved Basalt Ashlar Frieze (y=4..8)
    for y in range(4, 9):
        for x in range(16):
            h = hash2d(x, y, 77)
            if x in (0, 15):
                # Shared pilaster seam groove & bevel across adjacent wall tiles
                col = kuro[1] if x == 15 else pave[2]
            elif x == 7 and y in (4, 5, 8):
                col = kuro[0]
            elif y == 4:
                col = kawara[3] if x < 8 else pave[3]
            elif y in (6, 7) and 2 <= x <= 13:
                # Recessed Sheikah stepped fretwork band
                step_on = ((x + y) % 3 == 0)
                if variant == "cyan" and x in (5, 10) and y == 6:
                    col = teal[2]
                elif variant == "amber" and x in (5, 10) and y == 6:
                    col = orange[2]
                else:
                    col = tile[1] if step_on else kuro[1]
            else:
                col = kuro[3] if h < 45 else (kawara[2] if h < 75 else pave[2])
            cv.set(x, y, col)

    # 3) Upper Antique Bronze Stringcourse Molding (y=9..10)
    for x in range(16):
        if x in (0, 15):
            cv.set(x, 9, straw[2] if x == 0 else flag[1])
        elif x in (2, 13):
            cv.set(x, 9, cream[4] if x == 2 else straw[3])
        else:
            cv.set(x, 9, cream[3] if x < 8 else straw[3])
        cv.set(x, 10, kuro[0])

    # 4) Main Central Coffered Temple Panel (y=11..22)
    # Flanking fluted pilaster ribs (x=0..1 and x=14..15) guarantee seamless horizontal joins!
    for y in range(11, 23):
        # Left half-pilaster (x=0..1): sunlit East-facing rib next to seam
        cv.set(0, y, pave[2] if (y % 4 != 0) else straw[2])
        cv.set(1, y, ibushi[3] if (y % 3 != 0) else kawara[3])
        # Right half-pilaster (x=14..15): shaded West-facing rib before seam
        cv.set(14, y, kuro[2] if (y % 3 != 0) else pave[1])
        cv.set(15, y, kuro[1] if (y % 4 != 0) else flag[1])

        # Inner recessed basalt coffer field (x=2..13)
        for x in range(2, 14):
            if x == 2 or y == 11:
                # Recessed inner shadow along top & left of coffer
                col = kuro[0]
            elif x == 13 or y == 22:
                # Top-left light catching bottom & right inner bevel of coffer
                col = kawara[2] if (x == 13 and y < 22) else pave[2]
            else:
                h = hash2d(x, y, 109)
                col = kuro[1] if h < 55 else (asph[1] if h < 82 else kawara[1])
            cv.set(x, y, col)

    # Corner bronze rivets inside coffer (x=3,12; y=12,21)
    for rx, ry in ((3, 12), (12, 12), (3, 21), (12, 21)):
        cv.set(rx, ry, straw[2] if rx == 3 else flag[1])

    if variant == "plain":
        # Dormant carved Sheikah interlocking diamond & sanctuary tablet relief (x=4..11, y=13..20)
        cx_f, cy_f = 7.5, 16.5
        for y in range(13, 21):
            for x in range(4, 12):
                md = abs(x - cx_f) + abs(y - cy_f)
                if 3.2 <= md <= 4.2:
                    # Raised stone diamond bevel
                    NW = (x - cx_f) + (y - cy_f) < 0
                    cv.set(x, y, kawara[3] if NW else kuro[2])
                elif 1.8 <= md < 3.2:
                    cv.set(x, y, kuro[0] if md > 2.4 else tile[1])
                elif md < 1.8:
                    # Dormant carved inner eye boss
                    cv.set(x, y, ibushi[3] if (x <= 7 and y <= 16) else pave[2])
        # Horizontal dormant conduit channels extending to x=3 and x=12
        cv.set(3, 16, kuro[0])
        cv.set(3, 17, kawara[2])
        cv.set(12, 16, kuro[0])
        cv.set(12, 17, kawara[2])

    elif variant == "cyan":
        # Active Glowing Cyan Sheikah Eye & Circuit Conduit Relief!
        # Soft cyan stone bounce-light halo inside coffer
        for y in range(12, 22):
            for x in range(3, 13):
                d = math.hypot(x - 7.5, y - 16.2)
                if d <= 5.0:
                    cv.set(x, y, tile[1] if d > 3.9 else glass[1])

        # Horizontal glowing circuit conduits at y=16
        for x in (3, 4, 11, 12):
            cv.set(x, 16, glass[4] if x in (4, 11) else teal[2])
            cv.set(x, 17, tile[2])

        # Three upper Sheikah eyelashes (y=12..13 at x=5, 7..8, 10)
        cv.set(5, 13, glass[4])
        cv.set(10, 13, teal[3])
        cv.set(7, 12, glass[5])
        cv.set(8, 12, teal[4])

        # Iconic Sheikah Eye outer almond ring (y=14..18, x=5..10)
        eye_pts = [
            (6, 14, glass[5]), (7, 14, glass[6]), (8, 14, glass[6]), (9, 14, teal[4]),
            (5, 15, glass[5]), (6, 15, glass[3]), (9, 15, glass[3]), (10, 15, teal[4]),
            (4, 16, glass[5]), (5, 16, glass[6]), (10, 16, glass[6]), (11, 16, teal[3]),
            (5, 17, teal[4]), (6, 17, glass[3]), (9, 17, glass[3]), (10, 17, glass[4]),
            (6, 18, teal[3]), (7, 18, glass[5]), (8, 18, glass[5]), (9, 18, teal[3]),
        ]
        for ex, ey, ecol in eye_pts:
            cv.set(ex, ey, ecol)

        # Incandescent cyan pupil core (x=7..8, y=15..17)
        cv.set(7, 15, glass[6])
        cv.set(8, 15, glass[5])
        cv.set(7, 16, coolw[5])
        cv.set(8, 16, coolw[5])
        cv.set(7, 17, glass[5])
        cv.set(8, 17, teal[4])

        # Iconic lower Sheikah teardrop (x=7..8, y=19..21)
        cv.set(7, 19, blue[2])
        cv.set(8, 19, glass[3])
        cv.set(7, 20, glass[6])
        cv.set(8, 20, teal[4])
        cv.set(7, 21, teal[3])
        cv.set(8, 21, glass[4])

    elif variant == "amber":
        # Active Glowing Golden-Amber Sheikah Trial Rune & Circuit Relief!
        for y in range(12, 22):
            for x in range(3, 13):
                d = math.hypot(x - 7.5, y - 16.2)
                if d <= 5.0:
                    cv.set(x, y, cha[1] if d > 3.9 else cha[2])

        # Horizontal glowing amber circuit conduits at y=16
        for x in (3, 4, 11, 12):
            cv.set(x, 16, orange[3] if x in (4, 11) else orange[1])
            cv.set(x, 17, cha[2])

        # Three upper Sheikah eyelashes
        cv.set(5, 13, orange[3])
        cv.set(10, 13, rooft[4])
        cv.set(7, 12, orange[4])
        cv.set(8, 12, rooft[5])

        # Iconic Sheikah Eye outer almond ring in blazing amber-gold
        eye_pts = [
            (6, 14, orange[4]), (7, 14, orange[5]), (8, 14, yellow[4]), (9, 14, orange[4]),
            (5, 15, orange[4]), (6, 15, orange[2]), (9, 15, rooft[3]), (10, 15, orange[3]),
            (4, 16, orange[4]), (5, 16, orange[5]), (10, 16, yellow[4]), (11, 16, orange[3]),
            (5, 17, rooft[4]), (6, 17, orange[2]), (9, 17, rooft[3]), (10, 17, orange[3]),
            (6, 18, orange[3]), (7, 18, orange[4]), (8, 18, orange[4]), (9, 18, rooft[4]),
        ]
        for ex, ey, ecol in eye_pts:
            cv.set(ex, ey, ecol)

        # Incandescent golden pupil core
        cv.set(7, 15, orange[5])
        cv.set(8, 15, yellow[4])
        cv.set(7, 16, yellow[5])
        cv.set(8, 16, yellow[5])
        cv.set(7, 17, orange[4])
        cv.set(8, 17, rooft[5])

        # Iconic lower Sheikah teardrop
        cv.set(7, 19, cha[3])
        cv.set(8, 19, orange[2])
        cv.set(7, 20, yellow[4])
        cv.set(8, 20, orange[4])
        cv.set(7, 21, orange[3])
        cv.set(8, 21, rooft[4])

    else:
        raise ValueError(f"Unknown wall-face variant: {variant}")

    # 5) Lower Antique Bronze Stringcourse Ledge (y=23..24) with subtle bounce-light
    for x in range(16):
        if variant == "cyan" and 6 <= x <= 9:
            cv.set(x, 23, glass[4] if x in (7, 8) else cream[3])
        elif variant == "amber" and 6 <= x <= 9:
            cv.set(x, 23, orange[4] if x in (7, 8) else cream[4])
        elif x in (0, 15):
            cv.set(x, 23, straw[2] if x == 0 else flag[1])
        else:
            cv.set(x, 23, cream[3] if x < 8 else straw[3])
        cv.set(x, 24, kuro[0])

    # 6) Grounded 3/4 Battered Base Plinth (y=25..31)
    for x in range(16):
        # Projecting sunlit upper plinth shelf (y=25)
        if x in (0, 15):
            cv.set(x, 25, pave[2] if x == 0 else kuro[2])
        else:
            cv.set(x, 25, ibushi[4] if x < 8 else pave[3])

        # Sloped basalt plinth blocks (y=26..29) with block joints at x=3, 12 & central conduit vent
        for y in range(26, 30):
            if x in (3, 12):
                col = kuro[0] if y >= 28 else kuro[1]
            elif 6 <= x <= 9 and 27 <= y <= 29:
                # Recessed base plinth conduit vent
                if x in (7, 8) and y == 28:
                    col = (
                        teal[3]
                        if variant == "cyan"
                        else (orange[3] if variant == "amber" else tile[1])
                    )
                else:
                    col = kuro[0]
            elif x in (4, 10, 13):
                # Left sunlit bevel of plinth blocks
                col = kawara[3] if y == 26 else (pave[2] if y <= 28 else kuro[2])
            else:
                if y == 26:
                    col = pave[3] if x < 9 else kawara[2]
                elif y == 27:
                    col = kuro[3] if (x + y) % 2 == 0 else pave[2]
                elif y == 28:
                    col = kuro[2] if x < 10 else asph[1]
                else:
                    col = kuro[1]
            cv.set(x, y, col)

        # Crisp dark toe joint (y=30) + grounded floor contact shadow (y=31)
        cv.set(x, 30, kuro[0])
        cv.set(x, 31, ink[0] if (x % 2 == 0) else kuro[0])

    return cv.to_image()


# ===========================================================================
# 1C. ABYSS RIMS (4 x 16x16) — 3/4 Floor Edge Dropping into Blue-Slate Void
# ===========================================================================

def shrine_floor_pixel(x: int, y: int, ramps: Ramps) -> RGBA:
    """Exact honed dark-slate `shrine-floor` pixel matching `masters64/shrine-floor.png`."""
    c_seam = ramps["tarmac"][1]     # #3a3848
    c_slate_a = ramps["tarmac"][2]  # #434151
    c_slate_b = ramps["kuro"][3]    # #414257
    c_bevel = ramps["ibushi"][2]    # #464558

    if y in (4, 12) or x == 12 or (x == 4 and (y <= 4 or y >= 12)):
        return c_seam
    if (y in (5, 13) and 0 < x < 15) or (x == 13 and 0 < y < 15):
        return c_bevel
    h = hash2d(x, y, 301)
    in_center = (4 < x < 12) and (4 < y < 12)
    if in_center:
        return c_slate_b if h < 62 else c_slate_a
    return c_slate_a if h < 62 else c_slate_b


def sheikah_void_pixel(x: int, y: int, ramps: Ramps) -> RGBA:
    """Deep atmospheric blue-slate Sheikah void (zero #000000, seamless across borders)."""
    navy = ramps["navy"]
    glass = ramps["glass"]
    tile = ramps["tile"]
    kuro = ramps["kuro"]
    blue = ramps["blue"]

    # Periodic subtle deep-abyss vertical energy mist / depth strata
    wave = math.sin((x * 2 * math.pi) / 16.0) + 0.6 * math.cos((y * 2 * math.pi) / 16.0)
    if (x in (7, 8) and y % 4 == 2) or (y in (7, 8) and x % 8 == 4):
        return glass[1]
    if wave > 0.65:
        return tile[0]
    if wave > -0.15:
        return glass[0]
    if wave > -0.85:
        return navy[0]
    return blue[0] if ((x + y) % 2 == 0) else kuro[0]


def build_abyss_rims(ramps: Ramps) -> dict[str, Image.Image]:
    """Build 4 clean 3/4 Shrine floor edges dropping into dark blue-slate Sheikah void."""
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    kawara = ramps["kawara"]
    steel = ramps["steel"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    tarmac = ramps["tarmac"]
    tile = ramps["tile"]
    glass = ramps["glass"]
    teal = ramps["teal"]
    navy = ramps["navy"]

    # 1) abyss-rim-s.png (16x16): Walkable floor on N (y=0..3), 3/4 stone drop + void on S (y=4..15)
    cv_s = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            if y <= 2:
                cv_s.set(x, y, shrine_floor_pixel(x, y, ramps))
            elif y == 3:
                # Crisp sunlit 3/4 south stone & bronze floor curb lip
                if x in (3, 4, 11, 12):
                    cv_s.set(x, y, cream[3] if x in (3, 11) else straw[3])
                else:
                    cv_s.set(x, y, ibushi[4] if (x % 2 == 0) else steel[3])
            elif y == 4:
                cv_s.set(x, y, kuro[1] if x not in (4, 12) else kuro[0])
            elif 5 <= y <= 10:
                # 3/4 vertical carved under-slab substructure fading down into the void!
                is_rib = x in (3, 4, 11, 12)
                if y == 6 and not is_rib:
                    # Glowing recessed blue-cyan circuit band along slab under-face
                    cv_s.set(x, y, glass[4] if (x in (7, 8)) else (teal[2] if x % 2 == 0 else glass[2]))
                elif y == 7 and not is_rib:
                    cv_s.set(x, y, tile[1] if x % 2 == 0 else glass[1])
                elif is_rib:
                    if y <= 7:
                        cv_s.set(x, y, kawara[2] if x in (3, 11) else kuro[2])
                    elif y <= 9:
                        cv_s.set(x, y, tile[1] if x in (3, 11) else tile[0])
                    else:
                        cv_s.set(x, y, glass[1] if x in (3, 11) else navy[0])
                else:
                    if y == 5:
                        cv_s.set(x, y, kuro[2] if x % 2 == 0 else kawara[1])
                    elif y == 8:
                        cv_s.set(x, y, tile[0])
                    elif y == 9:
                        cv_s.set(x, y, glass[1] if x in (7, 8) else glass[0])
                    else:
                        cv_s.set(x, y, navy[0])
            else:
                cv_s.set(x, y, sheikah_void_pixel(x, y, ramps))

    # 2) abyss-rim-n.png (16x16): Void on N (y=0..3), sunlit N floor rim (y=4..6), floor on S (y=7..15)
    cv_n = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            if y <= 3:
                cv_n.set(x, y, sheikah_void_pixel(x, y, ramps))
            elif y == 4:
                cv_n.set(x, y, kuro[0])
            elif y == 5:
                # Sunlit NW-lit bevelled north floor curb with bronze anchor clips
                if x in (3, 4, 11, 12):
                    cv_n.set(x, y, cream[3] if x in (3, 11) else straw[3])
                elif x in (7, 8):
                    cv_n.set(x, y, glass[4] if x == 7 else teal[2])
                else:
                    cv_n.set(x, y, ibushi[4] if (x % 2 == 0) else steel[3])
            elif y == 6:
                cv_n.set(x, y, tarmac[1] if x not in (3, 4, 11, 12) else straw[1])
            else:
                cv_n.set(x, y, shrine_floor_pixel(x, y, ramps))

    # 3) abyss-rim-w.png (16x16): Void on W (x=0..3), sunlit W floor rim (x=4..6), floor on E (x=7..15)
    cv_w = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            if x <= 2:
                cv_w.set(x, y, sheikah_void_pixel(x, y, ramps))
            elif x == 3:
                # Subtle receding vertical slab face shadow on west drop
                cv_w.set(x, y, tile[0] if (y % 4 in (1, 2)) else navy[0])
            elif x == 4:
                cv_w.set(x, y, kuro[0])
            elif x == 5:
                if y in (3, 4, 11, 12):
                    cv_w.set(x, y, cream[3] if y in (3, 11) else straw[3])
                elif y in (7, 8):
                    cv_w.set(x, y, glass[4] if y == 7 else teal[2])
                else:
                    cv_w.set(x, y, ibushi[4] if (y % 2 == 0) else steel[3])
            elif x == 6:
                cv_w.set(x, y, tarmac[1] if y not in (3, 4, 11, 12) else straw[1])
            else:
                cv_w.set(x, y, shrine_floor_pixel(x, y, ramps))

    # 4) abyss-rim-e.png (16x16): Floor on W (x=0..8), shaded E rim (x=9..11), shadow+void on E (x=12..15)
    cv_e = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            if x <= 8:
                cv_e.set(x, y, shrine_floor_pixel(x, y, ramps))
            elif x == 9:
                cv_e.set(x, y, tarmac[1])
            elif x == 10:
                if y in (3, 4, 11, 12):
                    cv_e.set(x, y, straw[2] if y in (3, 11) else straw[1])
                elif y in (7, 8):
                    cv_e.set(x, y, teal[2] if y == 7 else glass[2])
                else:
                    cv_e.set(x, y, pave[2] if (y % 2 == 0) else kawara[2])
            elif x == 11:
                cv_e.set(x, y, kuro[0])
            elif x == 12:
                # 1px shaded east vertical thickness + cyan micro-conduit glint
                cv_e.set(x, y, glass[1] if y in (7, 8) else tile[0])
            elif x == 13:
                cv_e.set(x, y, kuro[0] if (y % 2 == 0) else navy[0])
            else:
                cv_e.set(x, y, sheikah_void_pixel(x, y, ramps))

    return {
        "abyss-rim-n.png": cv_n.to_image(),
        "abyss-rim-s.png": cv_s.to_image(),
        "abyss-rim-w.png": cv_w.to_image(),
        "abyss-rim-e.png": cv_e.to_image(),
    }


# ===========================================================================
# 2. 16-MASK CARDINAL AUTOTILE ENERGY BARRIER (`m_00.png` .. `m_15.png`)
#    Bitmask N=1, E=2, S=4, W=8. Dark-bronze Sheikah posts with translucent-
#    feeling dithered glowing cyan laser-grid panels (strictly binary alpha!).
# ===========================================================================

def build_energy_barrier_mask(mask: int, ramps: Ramps) -> Image.Image:
    """Build 16x16 cardinal autotile energy barrier for `mask` in 0..15."""
    cv = Canvas(16, 16)
    n = bool(mask & 1)
    e = bool(mask & 2)
    s = bool(mask & 4)
    w = bool(mask & 8)

    kuro = ramps["kuro"]
    pave = ramps["pavement"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    cha = ramps["cha"]
    flag = ramps["flagstone"]
    ink = ramps["ink"]

    glass = ramps["glass"]
    teal = ramps["teal"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]
    tile = ramps["tile"]

    def paint_ew_panel_col(x: int) -> None:
        """Paint 1 column (y=3..13) of horizontal dithered glowing cyan laser-grid barrier."""
        # Top plasma header beam (y=3..4): solid glowing cyan laser rail
        cv.set(x, 3, coolw[5] if (x % 4 == 1) else glass[6])
        cv.set(x, 4, glass[5] if (x % 2 == 0) else teal[4])

        # Translucent-feeling binary-alpha diamond laser-grid window (y=5..10):
        # (x + y) % 2 == 0 -> glowing cyan lattice pixel; (x + y) % 2 == 1 -> CLEAR (0,0,0,0)!
        # Note: at seam x=15 -> x'=0, (15 + y) % 2 != (0 + y) % 2 -> 100% seamless diagonal lattice!
        for y in range(5, 11):
            if (x + y) % 2 == 0:
                if (x - y) % 4 == 0:
                    col = coolw[5] if y <= 7 else glass[6]
                elif y in (5, 10):
                    col = teal[4]
                else:
                    col = glass[5] if ((x // 2 + y) % 2 == 0) else blue[3]
                cv.set(x, y, col)
            else:
                cv.set(x, y, CLEAR)

        # Lower emitter plasma rail (y=11) + dark-bronze projector base track (y=12..13)
        cv.set(x, 11, glass[5] if (x % 2 == 0) else teal[3])
        if x % 4 in (0, 3):
            cv.set(x, 12, straw[3] if (x % 4 == 0) else cha[4])
        else:
            cv.set(x, 12, pave[2])
        cv.set(x, 13, kuro[0] if (x % 2 == 0) else kuro[1])

    def paint_ns_panel_row(y: int, skip_top_overlap: bool = False) -> None:
        """Paint 1 row (x=6..9) of foreshortened 3/4 vertical laser-grid barrier."""
        # x=6: west dark-bronze projector rail edge
        if not skip_top_overlap:
            cv.set(6, y, straw[2] if (y % 3 != 0) else kuro[1])
        # x=7: bright continuous 3/4 top plasma crest of the N-S barrier
        cv.set(7, y, coolw[5] if (y % 4 == 1) else glass[6])
        # x=8: binary-dithered translucent vertical cyan grid wall (alternates across y=15 -> y'=0!)
        if y % 2 == 0:
            cv.set(8, y, glass[5] if (y % 4 == 0) else teal[4])
        elif not skip_top_overlap:
            cv.set(8, y, CLEAR)
        # x=9: shaded east dark-bronze base track & ground contact
        if not skip_top_overlap:
            cv.set(9, y, cha[3] if (y % 3 == 1) else kuro[0])

    def paint_bronze_post() -> None:
        """Paint 3/4 octagonal dark-bronze & kuro Sheikah emitter post at x=5..10, y=2..14."""
        # Grounded post base plinth (y=12..14, x=5..10)
        for x in range(5, 11):
            cv.set(x, 14, ink[0] if x in (6, 7, 8, 9) else kuro[0])
        cv.hline(5, 10, 13, kuro[0])
        cv.set(6, 13, straw[2])
        cv.set(7, 13, cha[3])
        cv.set(8, 13, cha[2])
        cv.set(9, 13, kuro[1])

        cv.set(5, 12, kuro[1])
        cv.set(6, 12, cream[3])
        cv.set(7, 12, straw[3])
        cv.set(8, 12, cha[4])
        cv.set(9, 12, flag[1])
        cv.set(10, 12, kuro[0])

        # Fluted dark-bronze & slate emitter shaft (y=5..11, x=5..10)
        for y in range(5, 12):
            is_collar = y in (6, 10)
            cv.set(5, y, kuro[1] if y < 10 else kuro[0])
            cv.set(6, y, cream[3] if is_collar else straw[3])
            # Central vertical glowing cyan emitter channel (x=7..8)
            if is_collar:
                cv.set(7, y, straw[4])
                cv.set(8, y, cha[4])
            else:
                cv.set(7, y, coolw[5] if y == 8 else glass[6])
                cv.set(8, y, glass[5] if y == 8 else teal[3])
            cv.set(9, y, cha[3] if is_collar else pave[1])
            cv.set(10, y, kuro[0])

        # Bevelled 3/4 top octagonal bronze cap with glowing cyan energy jewel (y=2..4, x=5..10)
        cv.hline(6, 9, 2, kuro[0])
        cv.set(5, 3, kuro[1])
        cv.set(6, 3, cream[4])
        cv.set(7, 3, coolw[5])
        cv.set(8, 3, glass[6])
        cv.set(9, 3, straw[3])
        cv.set(10, 3, kuro[0])

        cv.set(5, 4, kuro[1])
        cv.set(6, 4, straw[4])
        cv.set(7, 4, teal[4])
        cv.set(8, 4, straw[3])
        cv.set(9, 4, cha[3])
        cv.set(10, 4, kuro[0])

    # Pure straight horizontal (m_10 = E|W) & pure straight vertical (m_05 = N|S):
    # Include sleek mid-span bronze floor emitter clasps while preserving pure laser-grid continuity!
    if w and e and not n and not s:
        for x in range(16):
            paint_ew_panel_col(x)
        # Compact low-profile bronze mid-rail emitter clasp at x=7..8, y=11..13 (panel stays open!)
        cv.set(7, 3, coolw[5])
        cv.set(8, 3, coolw[5])
        cv.set(7, 11, coolw[5])
        cv.set(8, 11, glass[6])
        cv.set(7, 12, cream[3])
        cv.set(8, 12, straw[3])
        cv.set(7, 13, kuro[1])
        cv.set(8, 13, kuro[0])
        return cv.to_image()

    if n and s and not w and not e:
        for y in range(16):
            paint_ns_panel_row(y)
        # Compact bronze mid-spine stabilizer ring at y=7..8
        cv.set(6, 7, cream[3])
        cv.set(7, 7, coolw[5])
        cv.set(8, 7, glass[6])
        cv.set(9, 7, straw[2])
        cv.set(6, 8, straw[3])
        cv.set(9, 8, kuro[1])
        return cv.to_image()

    # General masks (corners, T-junctions, 4-way cross, end-posts, isolated pillar m_00):
    # 1) Paint North arm (y=0..2) before post so post stands cleanly in front of North beam
    if n:
        for y in range(0, 4):
            paint_ns_panel_row(y)

    # 2) Paint West & East horizontal laser-grid arms
    if w:
        for x in range(0, 6):
            paint_ew_panel_col(x)
    if e:
        for x in range(10, 16):
            paint_ew_panel_col(x)

    # 3) Paint central dark-bronze Sheikah emitter post
    paint_bronze_post()

    # Cleanly weld W/E top plasma beams into the post's cyan emitter jewel at y=3..4
    if w:
        cv.set(5, 3, glass[6])
        cv.set(5, 4, teal[4])
        cv.set(5, 11, teal[3])
    if e:
        cv.set(10, 3, glass[6])
        cv.set(10, 4, teal[4])
        cv.set(10, 11, teal[3])
    if n:
        cv.set(7, 2, glass[6])
        cv.set(8, 2, teal[4])

    # 4) Paint South arm (y=11..15) emerging forward from the post's south emitter face
    if s:
        # Weld top plasma beam smoothly from post cap jewel down the south spine
        for y in range(4, 12):
            cv.set(7, y, coolw[5] if (y % 4 == 1) else glass[6])
        for y in range(12, 16):
            paint_ns_panel_row(y)

    return cv.to_image()


def verify_barrier_seams(tiles: dict[int, Image.Image]) -> list[str]:
    """Verify strict 4-way boundary margins & E-W / N-S seam continuity across m_00..m_15."""
    errs: list[str] = []
    arrs = {m: np.array(im, dtype=np.uint8) for m, im in tiles.items()}

    for m, arr in arrs.items():
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        if not n and np.any(arr[0, :, 3] > 0):
            errs.append(f"m_{m:02d}: N=0 but row y=0 has opaque pixels")
        if not s and np.any(arr[15, :, 3] > 0):
            errs.append(f"m_{m:02d}: S=0 but row y=15 has opaque pixels")
        if not w and np.any(arr[:, 0, 3] > 0):
            errs.append(f"m_{m:02d}: W=0 but col x=0 has opaque pixels")
        if not e and np.any(arr[:, 15, 3] > 0):
            errs.append(f"m_{m:02d}: E=0 but col x=15 has opaque pixels")

    # All E=1 tiles share identical right column x=15; all W=1 tiles share identical left column x=0
    e_masks = [m for m in range(16) if (m & 2)]
    w_masks = [m for m in range(16) if (m & 8)]
    ref_e = arrs[e_masks[0]][:, 15, :]
    ref_w = arrs[w_masks[0]][:, 0, :]
    for m in e_masks[1:]:
        if not np.array_equal(arrs[m][:, 15, :], ref_e):
            errs.append(f"E border mismatch on m_{m:02d} vs m_{e_masks[0]:02d}")
    for m in w_masks[1:]:
        if not np.array_equal(arrs[m][:, 0, :], ref_w):
            errs.append(f"W border mismatch on m_{m:02d} vs m_{w_masks[0]:02d}")

    # Verify solid rails at y=3,4,11,12,13 connect opaque-to-opaque across E->W
    for ry in (3, 4, 11, 12, 13):
        if ref_e[ry, 3] != 255 or ref_w[ry, 3] != 255:
            errs.append(f"E-W rail break at row y={ry}")

    # All S=1 tiles share identical bottom row y=15; all N=1 tiles share identical top row y=0
    s_masks = [m for m in range(16) if (m & 4)]
    n_masks = [m for m in range(16) if (m & 1)]
    ref_s = arrs[s_masks[0]][15, :, :]
    ref_n = arrs[n_masks[0]][0, :, :]
    for m in s_masks[1:]:
        if not np.array_equal(arrs[m][15, :, :], ref_s):
            errs.append(f"S border mismatch on m_{m:02d} vs m_{s_masks[0]:02d}")
    for m in n_masks[1:]:
        if not np.array_equal(arrs[m][0, :, :], ref_n):
            errs.append(f"N border mismatch on m_{m:02d} vs m_{n_masks[0]:02d}")

    for rx in (6, 7, 9):
        if ref_s[rx, 3] != 255 or ref_n[rx, 3] != 255:
            errs.append(f"N-S rail break at col x={rx}")

    return errs


# ===========================================================================
# 3A & 3B. SHRINE LASER GATE ON / OFF (48x48, 3x3)
#          Locked 1:1 masonry frame & 5px-deep 3/4 oblique top lintel/caps,
#          vertical outer edges, >=26x32px clear Hero archway opening!
# ===========================================================================

def build_shrine_laser_gate(ramps: Ramps, active: bool) -> Image.Image:
    """Build 48x48 heavy 3/4 Sheikah stone arch portal with active/inactive cyan laser grid."""
    cv = Canvas(48, 48)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    kawara = ramps["kawara"]
    asph = ramps["asphalt"]
    tarmac = ramps["tarmac"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    cha = ramps["cha"]
    flag = ramps["flagstone"]
    tile = ramps["tile"]
    ink = ramps["ink"]

    glass = ramps["glass"]
    teal = ramps["teal"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]

    emitter_ys = (18, 25, 32, 39)

    # --- 1. Grounded Contact Shadows strictly under Left & Right Plinths (center x=11..36 CLEAR!) ---
    for x in range(1, 11):
        cv.set(x, 47, ink[0] if x < 9 else kuro[0])
    for x in range(37, 47):
        cv.set(x, 47, ink[0] if x < 45 else kuro[0])

    # --- 2. Overhead Central Arch Lintel (`x=11..36`, 5px-deep 3/4 top plane + carved fascia) ---
    # Back north outline (y=1) + 5px-deep 3/4 oblique top lintel plane (y=2..6):
    # top-left lit north stone bevel (y=2), sculpted horizontal basalt roof deck (y=3..5),
    # crisp sunlit front lip (y=6)!
    for x in range(11, 37):
        cv.set(x, 1, kuro[0])
        # y=2: Top-left lit north stone bevel with antique bronze tie-straps
        if x in (14, 15, 32, 33):
            cv.set(x, 2, cream[4] if x in (14, 32) else straw[3])
        else:
            cv.set(x, 2, ibushi[4] if x < 26 else pave[3])

        # y=3..5: Honed 3/4 horizontal lintel roof plane + central keystone top plate (x=20..27)
        for y in (3, 4, 5):
            if 20 <= x <= 27:
                if x in (20, 27):
                    col = straw[3] if x == 20 else cha[3]
                elif y == 4 and 22 <= x <= 25:
                    col = tile[1] if x < 24 else kuro[1]
                else:
                    col = ibushi[3] if y == 3 else pave[3]
            elif x in (14, 15, 32, 33):
                col = straw[3] if y == 3 else (straw[2] if y == 4 else cha[3])
            elif y == 4:
                # Longitudinal carved Sheikah roof groove
                col = kuro[1] if (x % 2 == 0) else tile[0]
            elif y == 5:
                col = ibushi[3] if x < 26 else pave[3]
            else:
                col = kawara[3] if ((x + y) % 3 != 0) else kuro[3]
            cv.set(x, y, col)

        # y=6: Crisp sunlit front lip of the 5px 3/4 top lintel
        if 20 <= x <= 27:
            cv.set(x, 6, cream[5] if x < 24 else cream[4])
        elif x < 20:
            cv.set(x, 6, cream[4] if (x % 3 != 0) else straw[4])
        else:
            cv.set(x, 6, straw[3] if (x % 3 != 0) else cha[4])

    # y=7..8: 2px deep under-lintel overhang shadow!
    for x in range(11, 37):
        cv.set(x, 7, kuro[0])
        cv.set(x, 8, kuro[0] if (20 <= x <= 27) else kuro[1])

    # y=9..13: Carved vertical front fascia of overhead arch lintel (arch soffit at y=13)
    for y in range(9, 14):
        for x in range(11, 37):
            if y == 13:
                cv.set(x, y, kuro[0])
                continue
            if 20 <= x <= 27:
                # Central Carved Bronze & Basalt Sheikah Keystone Tablet (locked 1:1 masonry!)
                if x in (20, 27):
                    col = cream[3] if x == 20 else cha[3]
                elif y == 9:
                    col = straw[3] if x < 24 else cha[4]
                elif y == 11 and x in (23, 24):
                    col = cream[4] if x == 23 else straw[3]
                elif (y in (10, 12) and 22 <= x <= 25) or (y == 11 and x in (21, 26)):
                    col = straw[2] if y == 10 else kuro[1]
                else:
                    col = kuro[2]
            elif y in (10, 11) and (13 <= x <= 18 or 29 <= x <= 34):
                # Recessed Sheikah stepped fretwork frieze flanking the keystone
                col = tile[1] if ((x + y) % 2 == 0) else kuro[1]
            else:
                col = pave[2] if ((x + y) % 3 != 0) else kawara[2]
            cv.set(x, y, col)

    # Small 1x2 bronze-and-stone arch corbel brackets at (x=11, y=14..15) & (x=36, y=14..15)
    # Leaving x=12..35 open from y=14..47 (24x34px) and x=11..36 open from y=16..47 (26x32px)!
    cv.set(11, 14, straw[3])
    cv.set(11, 15, kuro[0])
    cv.set(36, 14, cha[3])
    cv.set(36, 15, kuro[0])

    # --- 3. Left (x=1..10) & Right (x=37..46) Heavy 3/4 Sheikah Arch Towers ---
    def paint_tower(px0: int, is_left: bool) -> None:
        # A) Tower Cap (`x=px0..px0+9`, 10px wide, straight vertical outer edges!)
        #    y=0 back north rim + y=1..5 (5px-deep 3/4 oblique top cap plane) + y=6..7 (2px under-cap shadow)
        for dx in range(10):
            x = px0 + dx
            cv.set(x, 0, kuro[0])
            for y in range(1, 6):
                if dx == 0:
                    col = kuro[1] if is_left else kuro[0]
                elif dx == 9:
                    col = kuro[0]
                elif y == 1:
                    # Top-left lit north stone bevel
                    col = ibushi[5] if (dx < 5 and is_left) else (ibushi[4] if dx < 6 else pave[3])
                elif y == 5:
                    # Crisp sunlit front lip of 5px pillar cap
                    col = cream[4] if dx < 5 else (straw[3] if dx < 8 else cha[3])
                elif dx == 1:
                    # Top-left lit west inner bevel
                    col = ibushi[4] if is_left else pave[3]
                elif 3 <= dx <= 6 and 2 <= y <= 4:
                    # Carved bronze & basalt square cap socket (locked 1:1 masonry)
                    if y == 3 and dx in (4, 5):
                        col = tile[1] if dx == 4 else kuro[2]
                    elif y == 2 or dx == 3:
                        col = kuro[1]
                    else:
                        col = straw[3] if dx == 4 else straw[2]
                else:
                    col = kawara[3] if dx < 5 else (pave[3] if dx < 8 else kuro[3])
                cv.set(x, y, col)

            # 2px under-cap shadow (y=6..7) + antique bronze necking ring (y=8..9)
            cv.set(x, 6, kuro[0])
            cv.set(x, 7, kuro[1] if (0 < dx < 9 and dx < 5) else kuro[0])
            cv.set(x, 8, kuro[0] if dx in (0, 9) else (cream[3] if dx < 4 else (straw[3] if dx < 7 else cha[3])))
            cv.set(x, 9, kuro[0])

        # B) Main Carved Basalt Shaft (`y=10..40`, 9px wide: x=1..9 on left, x=38..46 on right)
        #    Outer edge x=1 (left) and x=46 (right) stay 100% straight vertical!
        sx0 = px0 if is_left else px0 + 1
        for y in range(10, 41):
            is_band = y in emitter_ys
            is_collar = (y - 1) in emitter_ys or (y + 1) in emitter_ys
            for dx in range(9):
                x = sx0 + dx
                if dx == 0:
                    col = kuro[1] if is_left else kuro[0]
                elif dx == 8:
                    col = kuro[0]
                elif dx == 1:
                    col = cream[3] if is_band else (ibushi[4] if is_left else pave[3])
                elif dx == 7:
                    col = cha[3] if is_band else (pave[1] if is_left else kuro[1])
                elif is_band:
                    col = straw[3] if dx < 5 else cha[3]
                elif is_collar and dx in (3, 4, 5):
                    col = kuro[1] if y < 39 else kuro[0]
                elif dx == 4 and 11 <= y <= 39:
                    # Vertical carved dark-slate Sheikah conduit flute
                    col = tile[1] if (y % 3 == 0) else kuro[1]
                else:
                    h = hash2d(x, y, 137)
                    if dx < 4:
                        col = kawara[3] if h < 38 else pave[2]
                    else:
                        col = kuro[3] if h < 48 else asph[1]
                cv.set(x, y, col)

        # Blend upper inner jamb (y=10..13) cleanly into lintel side haunch (x=10 on left, x=37 on right)
        jx = px0 + 9 if is_left else px0
        for y in range(10, 14):
            cv.set(jx, y, kuro[0] if y == 13 else (pave[2] if is_left else kuro[2]))

        # C) 4 Inner-Jamb Laser Emitter Nodes (`y_c in (18, 25, 32, 39)`)
        #    Fixed bronze/slate outer bezels at y_c-1 and y_c+1; active glowing cyan vs dark-slate core at y_c!
        tip_x = px0 + 9 if is_left else px0       # x=10 (left) / x=37 (right) protruding 1px inward
        mid_x = px0 + 8 if is_left else px0 + 1   # x=9  (left) / x=38 (right)
        root_x = px0 + 7 if is_left else px0 + 2  # x=8  (left) / x=39 (right)
        for cy_bar in emitter_ys:
            # Fixed 1:1 bronze & kuro housing collar
            cv.set(root_x, cy_bar - 1, cream[3] if is_left else straw[3])
            cv.set(mid_x, cy_bar - 1, straw[3])
            cv.set(tip_x, cy_bar - 1, straw[2] if is_left else cha[3])

            cv.set(root_x, cy_bar + 1, cha[3])
            cv.set(mid_x, cy_bar + 1, cha[2])
            cv.set(tip_x, cy_bar + 1, kuro[0])

            # Emitter lens aperture row (active glowing cyan vs deactivated dark-slate!)
            if active:
                cv.set(root_x, cy_bar, teal[4])
                cv.set(mid_x, cy_bar, glass[6])
                cv.set(tip_x, cy_bar, coolw[5])
            else:
                cv.set(root_x, cy_bar, kuro[1])
                cv.set(mid_x, cy_bar, tarmac[2])
                cv.set(tip_x, cy_bar, kuro[2])

        # D) Grounded 3/4 Stepped Stone & Bronze Plinth (`y=41..46`, x=px0..px0+9 + 1px outer toe)
        for dx in range(10):
            x = px0 + dx
            cv.set(x, 41, kuro[1] if dx == 0 and is_left else (kuro[0] if dx in (0, 9) else (ibushi[4] if dx < 5 else pave[3])))
            cv.set(x, 42, kuro[1] if dx == 0 and is_left else (kuro[0] if dx in (0, 9) else (cream[3] if dx < 4 else (straw[3] if dx < 7 else cha[3]))))
            cv.set(x, 43, kuro[0] if dx in (0, 9) else (kawara[3] if dx < 5 else kuro[3]))
            cv.set(x, 44, kuro[0] if dx in (0, 9) else (pave[2] if dx < 5 else kuro[2]))
            cv.set(x, 45, kuro[0] if dx in (0, 9) else (kuro[2] if dx < 5 else kuro[1]))
            cv.set(x, 46, kuro[0])

        outer_toe = px0 - 1 if is_left else px0 + 10
        if 0 <= outer_toe < 48:
            cv.set(outer_toe, 44, pave[2] if is_left else kuro[2])
            cv.set(outer_toe, 45, kuro[1])
            cv.set(outer_toe, 46, kuro[0])

    paint_tower(1, is_left=True)
    paint_tower(37, is_left=False)

    # --- 4. Archway Opening (`x=11..36`, `y=14..46`): Active Cyan Laser Bars vs 100% Open Walkway ---
    if active:
        # Subtle binary-dithered vertical energy-field harmonic threads across the 26x33px opening
        v_threads = (17, 23, 24, 30)
        for y in range(15, 43):
            for vx in v_threads:
                if (y % 2 == 0) and (y not in emitter_ys):
                    cv.set(vx, y, glass[5] if vx in (17, 23) else teal[4])
            # Sparse plasma grid spark nodes leaving >75% transparent background visibility
            for x in range(13, 35):
                if x not in v_threads and ((x + y) % 5 == 0) and 17 <= y <= 40:
                    cv.set(x, y, glass[3] if (y % 2 == 0) else blue[3])

        # 4 High-Intensity Horizontal Glowing Cyan Energy Laser Bars (y = 18, 25, 32, 39)
        for cy_bar in emitter_ys:
            for x in range(11, 37):
                is_flare = x in (11, 12, 35, 36) or (x in v_threads)
                # Blazing white-cyan beam core
                cv.set(x, cy_bar, coolw[5] if (is_flare or x % 3 != 1) else glass[6])
                # Crisp binary-alpha plasma corona above & below beam core
                if is_flare or ((x + cy_bar) % 2 == 0):
                    cv.set(x, cy_bar - 1, glass[6] if is_flare else glass[5])
                    cv.set(x, cy_bar + 1, teal[4] if is_flare else teal[3])

    return cv.to_image()


# ===========================================================================
# 3C. SHRINE ELEVATOR PLATFORM (48x32, 3x2)
# ===========================================================================

def build_shrine_elevator_platform(ramps: Ramps) -> Image.Image:
    """Build 48x32 hovering dark-slate & bronze octagonal Sheikah lift platform."""
    cv = Canvas(48, 32)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    pave = ramps["pavement"]
    kawara = ramps["kawara"]
    tarmac = ramps["tarmac"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    cha = ramps["cha"]
    flag = ramps["flagstone"]
    tile = ramps["tile"]
    ink = ramps["ink"]

    glass = ramps["glass"]
    teal = ramps["teal"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]
    navy = ramps["navy"]

    cx, top_cy = 23.5, 11.5
    rx, ry = 20.5, 8.8

    def oct_m(dx: float, dy: float) -> float:
        ax, ay = abs(dx), abs(dy)
        return max(ax, ay, (ax + ay) * 0.725)

    # --- 1. Hover Shadow & Cyan Anti-Gravity Underglow on Floor Below (y=24..31) ---
    for y in range(23, 32):
        for x in range(5, 43):
            dx = (x - 24.0) / 17.5
            dy = (y - 27.6) / 3.9
            om = oct_m(dx, dy)
            if om <= 1.0:
                if om <= 0.42:
                    col = teal[2] if om < 0.22 else blue[1]
                elif om <= 0.68:
                    col = navy[1] if ((x + y) % 2 == 0) else tile[0]
                else:
                    col = kuro[0] if om < 0.88 else ink[0]
                cv.set(x, y, col)

    # --- 2. Tapered Under-Chassis & Glowing Cyan Underside Thruster Rim (y=12..26) ---
    # Compute front boundary y_front(x) of top octagonal deck for each x
    front_y: dict[int, float] = {}
    for x in range(2, 46):
        dx = (x - cx) / rx
        if abs(dx) > 1.0:
            continue
        best = None
        for sy in range(100, 230):
            fy = sy * 0.1
            if oct_m(dx, (fy - top_cy) / ry) <= 1.0:
                best = fy
        if best is not None:
            front_y[x] = best

    # Tapered bottom propulsion pod beneath center (y=23..26)
    for y in range(22, 27):
        t = (y - 21.0) / 5.0
        hw = 15.5 * (1.0 - 0.48 * t)
        for x in range(int(cx - hw), int(cx + hw) + 2):
            off = x - cx
            if abs(off) <= hw:
                if y == 26 or abs(off) >= hw - 1.0:
                    col = kuro[0]
                elif y == 25 and abs(off) <= 6.5:
                    col = glass[5] if abs(off) <= 2.5 else teal[3]
                else:
                    col = kuro[1] if off < 0 else kuro[0]
                cv.set(x, y, col)

    # 3/4 Front Octagonal Fascia + Blazing Cyan Underside Thruster Rim (5.5px tall skirt)
    for x, fy in front_y.items():
        dx = (x - cx) / rx
        is_corner_rib = abs(abs(dx) - 0.38) < 0.048
        y_start = int(math.ceil(fy))
        y_end = int(math.floor(fy + 5.6))
        for y in range(y_start, min(27, y_end + 1)):
            roff = y - fy
            if abs(dx) >= 0.96:
                col = kuro[0]
            elif roff <= 1.1:
                # Upper bronze fascia collar just under deck rim
                col = cream[3] if dx < -0.38 else (straw[3] if dx < 0.38 else cha[3])
            elif is_corner_rib and roff < 4.6:
                col = straw[4] if dx < 0 else cha[3]
            elif 1.1 < roff <= 2.5:
                # Dark-basalt segmented housing
                col = pave[2] if dx < -0.38 else (kuro[2] if dx < 0.38 else kuro[1])
            elif 2.5 < roff <= 4.3:
                # Continuous Glowing Cyan Underside Anti-Gravity Rim!
                is_core = 3.0 <= roff <= 3.7
                if is_core:
                    col = coolw[5] if (abs(dx) < 0.32 or x % 4 == 0) else glass[6]
                else:
                    col = glass[5] if dx < 0.25 else teal[4]
            else:
                # Lower dark bevel lip framing the cyan rim
                col = tile[1] if dx < 0 else kuro[0]
            cv.set(x, y, col)

    # --- 3. Walkable Bevelled 3/4 Octagonal Top Deck (y=2..21) ---
    for y in range(2, 22):
        for x in range(2, 46):
            dx = (x - cx) / rx
            dy = (y - top_cy) / ry
            om = oct_m(dx, dy)
            if om > 1.0:
                continue
            light = -0.62 * dx - 0.58 * dy

            if om >= 0.94:
                # Outer crisp bevel contour
                col = ibushi[4] if light > 0.25 else (kuro[2] if light > -0.2 else kuro[0])
            elif om >= 0.83:
                # Bevelled antique-bronze & slate perimeter safety curb
                if light > 0.22:
                    col = cream[4] if om > 0.88 else straw[3]
                elif light > -0.18:
                    col = straw[3] if om > 0.88 else pave[3]
                else:
                    col = cha[3] if om > 0.88 else flag[1]
            elif 0.75 <= om < 0.83:
                # Recessed octagonal circuit trench around walkable platform
                is_bridge = abs(dx) < 0.08 or abs(dy) < 0.14
                if is_bridge:
                    col = straw[2]
                else:
                    col = glass[5] if light > 0.1 else teal[3]
            else:
                # Honed dark-slate walkable center deck with carved Sheikah Eye/Constellation sigil!
                r_c = math.hypot(dx * 1.15, dy * 1.15)
                if r_c <= 0.14:
                    col = coolw[5]
                elif r_c <= 0.25:
                    col = glass[5] if light > 0 else teal[4]
                elif 0.36 <= r_c <= 0.45:
                    # Outer carved ring of center sigil + cardinal circuit spokes
                    col = teal[3] if ((x + y) % 2 == 0) else tile[2]
                elif (abs(dx) < 0.045 or abs(dy) < 0.09) and r_c < 0.75:
                    col = tile[2] if ((x + y) % 2 == 0) else kuro[1]
                else:
                    h = hash2d(x, y, 211)
                    if light > 0.18:
                        col = kawara[3] if h < 42 else tarmac[3]
                    elif light > -0.20:
                        col = kuro[3] if h < 52 else tarmac[2]
                    else:
                        col = tarmac[1] if h < 48 else kuro[2]
            cv.set(x, y, col)

    # 4 Raised Bronze Corner Clasp Bollards at the 4 diagonal octagon vertices
    for bx, by, is_lit in ((9, 5, True), (38, 5, False), (9, 17, True), (38, 17, False)):
        cv.set(bx, by - 1, cream[4] if is_lit else straw[3])
        cv.set(bx + (1 if bx < 24 else -1), by - 1, straw[3] if is_lit else cha[3])
        cv.set(bx, by, glass[6] if is_lit else teal[4])
        cv.set(bx + (1 if bx < 24 else -1), by, kuro[1])

    return cv.to_image()


# ===========================================================================
# 3D. SHRINE CONVEYOR HORIZONTAL (48x16, 3x1)
# ===========================================================================

def build_shrine_conveyor_h(ramps: Ramps) -> Image.Image:
    """Build 48x16 horizontal glowing-chevron Sheikah conveyor belt with dark metal rails."""
    cv = Canvas(48, 16)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    steel = ramps["steel"]
    asph = ramps["asphalt"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    cha = ramps["cha"]
    tile = ramps["tile"]
    ink = ramps["ink"]

    glass = ramps["glass"]
    teal = ramps["teal"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]

    # Grounded SE contact shadow (y=15, x=2..47 and x=47, y=3..15)
    cv.hline(2, 47, 15, ink[0])
    cv.vline(47, 3, 15, kuro[0])

    # --- 1. North Dark-Metal Side Rail (y=1..3, x=1..46) ---
    for x in range(1, 47):
        is_stanchion = x in (3, 4, 15, 16, 31, 32, 43, 44)
        cv.set(x, 1, kuro[0])
        if is_stanchion:
            cv.set(x, 2, cream[3] if (x % 2 == 1) else straw[3])
            cv.set(x, 3, straw[2])
        elif x in (9, 23, 38):
            cv.set(x, 2, teal[3])
            cv.set(x, 3, steel[2])
        else:
            cv.set(x, 2, steel[4] if x < 36 else steel[3])
            cv.set(x, 3, kuro[1])

    # --- 2. Moving Horizontal Treaded Belt + Glowing Rightward (`>`) Cyan Chevrons (y=4..11) ---
    # 4 repeating rightward chevrons spaced every 10px across x=6..41
    chevron_tips = (12, 22, 32, 41)
    for y in range(4, 12):
        dy_mid = abs(y - 7.5)  # 0.5 at belt centerline (y=7,8) -> 3.5 at belt edges (y=4,11)
        d_shift = int(dy_mid - 0.5)  # 0 at y=7,8; 1 at y=6,9; 2 at y=5,10; 3 at y=4,11
        for x in range(1, 47):
            # Left curved cylindrical roller drum (x=1..4) & Right roller drum (x=43..46)
            if x <= 4:
                if x == 1:
                    col = kuro[0] if y in (4, 11) else kuro[1]
                elif x == 2:
                    col = steel[4] if y < 9 else steel[3]
                elif x == 3:
                    col = teal[3] if y in (7, 8) else steel[2]
                else:
                    col = kuro[0]
                cv.set(x, y, col)
                continue
            if x >= 43:
                if x == 43:
                    col = kuro[0]
                elif x == 44:
                    col = teal[2] if y in (7, 8) else steel[3]
                elif x == 45:
                    col = steel[2] if y < 8 else kuro[2]
                else:
                    col = kuro[0]
                cv.set(x, y, col)
                continue

            # Articulated dark-slate tread plates (x=5..42)
            if y == 4:
                base = kuro[0]  # Rail overhang shadow onto top of belt
            elif (x % 4) == 0:
                base = kuro[1]  # Vertical tread slat seam
            elif (x % 4) == 1:
                base = steel[2] if y < 9 else kuro[3]
            else:
                base = kuro[2] if ((x + y) % 2 == 0) else asph[1]

            # Overlay glowing rightward (`>`) Sheikah directional chevrons!
            col = base
            for tx in chevron_tips:
                cx_arm = tx - d_shift
                dx_arm = x - cx_arm
                if dx_arm == 0 and y not in (4, 11):
                    col = coolw[5] if d_shift <= 1 else glass[6]
                    break
                elif dx_arm == -1 and y not in (4, 11):
                    col = glass[6] if d_shift <= 1 else teal[4]
                    break
                elif dx_arm == -2 and d_shift <= 2:
                    col = teal[3] if d_shift <= 1 else glass[2]
                    break
                elif dx_arm == 1 and d_shift <= 1:
                    col = blue[2]
                    break
            cv.set(x, y, col)

    # --- 3. South 3/4 Dark-Metal Side Rail (top lip y=12 + front vertical skirt y=13..14) ---
    for x in range(1, 47):
        is_stanchion = x in (3, 4, 15, 16, 31, 32, 43, 44)
        if x in (1, 46):
            cv.set(x, 12, kuro[1])
            cv.set(x, 13, kuro[1])
            cv.set(x, 14, kuro[0])
        elif is_stanchion:
            cv.set(x, 12, cream[3] if (x % 2 == 1) else straw[3])
            cv.set(x, 13, cha[3] if (x % 2 == 0) else straw[2])
            cv.set(x, 14, kuro[0])
        elif x in (9, 23, 38):
            cv.set(x, 12, ibushi[4])
            cv.set(x, 13, glass[5])
            cv.set(x, 14, tile[0])
        else:
            cv.set(x, 12, steel[4] if x < 34 else steel[3])
            cv.set(x, 13, steel[2] if (x % 2 == 0) else kuro[2])
            cv.set(x, 14, kuro[0])

    return cv.to_image()


# ===========================================================================
# 3E. SHRINE CONVEYOR VERTICAL (32x32, 2x2)
# ===========================================================================

def build_shrine_conveyor_v(ramps: Ramps) -> Image.Image:
    """Build 32x32 vertical glowing-chevron Sheikah conveyor belt track."""
    cv = Canvas(32, 32)
    kuro = ramps["kuro"]
    ibushi = ramps["ibushi"]
    steel = ramps["steel"]
    asph = ramps["asphalt"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    cha = ramps["cha"]
    tile = ramps["tile"]
    ink = ramps["ink"]

    glass = ramps["glass"]
    teal = ramps["teal"]
    coolw = ramps["coolwhite"]
    blue = ramps["blue"]

    # Grounded SE contact shadow (x=30, y=3..31 and y=31, x=3..30)
    cv.vline(30, 3, 31, kuro[0])
    cv.hline(3, 30, 31, ink[0])

    # --- 1. West (x=2..6) & East (x=25..29) Heavy 3/4 Dark-Metal Guard Rails (y=1..30) ---
    for y in range(1, 31):
        is_br = y in (3, 4, 14, 15, 25, 26)
        is_pip = y in (9, 20)
        if y == 1 or y == 30:
            for x in list(range(2, 7)) + list(range(25, 30)):
                cv.set(x, y, kuro[0])
            continue
        if y >= 28:
            # 3/4 front vertical end-cap faces of the left & right side rail housings!
            for x in range(2, 7):
                cv.set(x, y, straw[2] if (y == 28 and 3 <= x <= 5) else kuro[1])
            for x in range(25, 30):
                cv.set(x, y, cha[2] if (y == 28 and 26 <= x <= 28) else kuro[1])
            cv.set(2, y, kuro[0])
            cv.set(6, y, kuro[0])
            cv.set(25, y, kuro[0])
            cv.set(29, y, kuro[0])
            continue

        # West Rail (x=2..6): outer bevel x=2, visible 3/4 top deck x=3..5, inner curb x=6
        cv.set(2, y, kuro[1])
        if is_br:
            cv.set(3, y, cream[3])
            cv.set(4, y, straw[3])
            cv.set(5, y, straw[2])
        elif is_pip:
            cv.set(3, y, steel[4])
            cv.set(4, y, glass[6])
            cv.set(5, y, teal[3])
        else:
            cv.set(3, y, ibushi[4])
            cv.set(4, y, steel[3])
            cv.set(5, y, steel[2])
        cv.set(6, y, kuro[0])

        # East Rail (x=25..29): inner sunlit wall x=25, visible 3/4 top deck x=26..28, outer x=29
        cv.set(25, y, steel[2] if not is_br else straw[2])
        if is_br:
            cv.set(26, y, straw[3])
            cv.set(27, y, cha[3])
            cv.set(28, y, cha[2])
        elif is_pip:
            cv.set(26, y, steel[3])
            cv.set(27, y, glass[5])
            cv.set(28, y, teal[2])
        else:
            cv.set(26, y, steel[3])
            cv.set(27, y, steel[2])
            cv.set(28, y, kuro[2])
        cv.set(29, y, kuro[0])

    # --- 2. Moving Vertical Belt Track (x=7..24, y=1..30) with North & 3/4 South Roller Drums ---
    chevron_ys = (10, 18, 26)
    for y in range(1, 31):
        for x in range(7, 25):
            # North curved roller drum wrap (y=1..3)
            if y == 1:
                cv.set(x, y, kuro[0])
                continue
            if y == 2:
                cv.set(x, y, steel[3] if x < 19 else steel[2])
                continue
            if y == 3:
                cv.set(x, y, teal[2] if 13 <= x <= 18 else kuro[1])
                continue

            # South 3/4 cylindrical front roller drum wrap (y=27..30)
            if y == 28:
                cv.set(x, y, steel[3] if (x % 3 != 0) else kuro[2])
                continue
            if y == 29:
                cv.set(x, y, teal[2] if 12 <= x <= 19 else kuro[1])
                continue
            if y == 30:
                cv.set(x, y, kuro[0])
                continue

            # Articulated horizontal dark-slate tread plates (y=4..27)
            if x == 7:
                base = kuro[0]  # Cast shadow from West guard rail onto belt!
            elif (y % 4) == 0:
                base = kuro[1]  # Horizontal tread slat joint
            elif (y % 4) == 1:
                base = steel[2] if x < 18 else kuro[3]
            else:
                base = kuro[2] if ((x + y) % 2 == 0) else asph[1]

            # Overlay 3 bold downward-pointing (`V`) glowing cyan Sheikah chevrons!
            dx_mid = abs(x - 15.5)  # 0.5 at belt center (x=15,16) -> 8.5 at belt edges
            d_shift = int((dx_mid - 0.5) * 0.65)
            col = base
            if 9 <= x <= 22:
                for ty in chevron_ys:
                    cy_arm = ty - d_shift
                    dy_arm = y - cy_arm
                    if dy_arm == 0:
                        col = coolw[5] if dx_mid <= 2.5 else glass[6]
                        break
                    elif dy_arm == -1:
                        col = glass[6] if dx_mid <= 2.5 else teal[4]
                        break
                    elif dy_arm == -2 and dx_mid <= 5.5:
                        col = teal[3] if dx_mid <= 2.5 else glass[2]
                        break
                    elif dy_arm == 1 and dx_mid <= 2.5:
                        col = blue[2]
                        break
            cv.set(x, y, col)

    return cv.to_image()


# ===========================================================================
# 3F. SHRINE MONK BARRIER CAGE (48x48, 3x3)
#     Volumetric 3/4 4-pillar Sheikah golden lattice sanctuary enclosure:
#     foreshortened octagonal top cornice roof ring (back & front edges),
#     2 recessed darker rear pillars behind an open interior floor space +
#     2 brighter foreground front pillars with grounded bronze plinths,
#     and delicate golden lattice bars wrapping the upper gallery while
#     leaving the bottom front entrance clearly open!
# ===========================================================================

def build_shrine_monk_barrier_cage(ramps: Ramps) -> Image.Image:
    """Build 48x48 3/4 volumetric 4-pillar Sheikah golden lattice sanctuary enclosure."""
    cv = Canvas(48, 48)
    kuro = ramps["kuro"]
    pave = ramps["pavement"]
    straw = ramps["straw"]
    cream = ramps["cream"]
    cha = ramps["cha"]
    ink = ramps["ink"]

    yellow = ramps["yellow"]
    orange = ramps["orange"]
    rooft = ramps["rooftile"]
    white = ramps["white"]

    # --- 1. Recessed Rear Upper Golden Lattice Gallery (`x=15..32, y=6..19`) ---
    # Airy vertical & diamond golden-amber gallery bars hanging between the 2 darker rear pillars
    # (`NW: x=10..14`, `NE: x=33..37`), leaving >70% open space inside the 3/4 roof oculus (`y=6..10`)
    # and leaving `y=20..47` 100% open across the interior sanctuary floor!
    rear_vbars = (17, 20, 23, 24, 27, 30)
    for y in range(6, 19):
        for x in range(15, 33):
            if y == 8:
                # Subtle recessed upper rear gallery transoms
                if (x % 2 == 1) or (x in rear_vbars):
                    cv.set(x, y, orange[3] if x < 25 else rooft[4])
            elif x in rear_vbars:
                if y < 11:
                    # Seen directly through the open 3/4 roof oculus!
                    if y % 2 == 0:
                        cv.set(x, y, orange[3] if x < 24 else rooft[4])
                else:
                    # Seen hanging in depth behind/below the foreground cornice!
                    cv.set(x, y, orange[4] if (y == 16 and x in (17, 20, 27, 30)) else (orange[3] if x < 24 else rooft[4]))
            elif 15 <= y <= 18 and ((x + y) % 4 == 0):
                cv.set(x, y, cha[4])

    # Delicate lower horizontal bronze tie-rail of the recessed rear upper gallery (`y=19, x=15..32`)
    for x in range(15, 33):
        cv.set(x, 19, orange[3] if (x in rear_vbars) else cha[4])
        if x in (17, 20, 27, 30):
            cv.set(x, 20, kuro[1])

    # --- 2. Two Recessed Darker Rear Pillars (`NW: x=10..14, y=4..34` & `NE: x=33..37, y=4..34`) ---
    # Separated by a full 2px 3D depth bay (`x=8..9` on left, `x=38..39` on right) from the front pillars,
    # and shaded 1-2 ramp steps darker than the foreground pillars!
    def paint_rear_pillar(px0: int, is_left: bool) -> None:
        # Grounded contact shadow at y=35 strictly under the 6px rear plinth (`x=9..14` / `x=33..38`)
        dx_span = range(-1, 5) if is_left else range(0, 6)
        for dx in dx_span:
            x = px0 + dx
            cv.set(x, 35, ink[0] if 0 <= dx <= 4 else kuro[0])

        # Recessed Grounded Rear Bronze Plinth (`y=30..34`, 5px shaft stepping to 6px base foot)
        for dx in range(5):
            x = px0 + dx
            cv.set(x, 30, kuro[0] if dx in (0, 4) else (straw[3] if dx == 1 else straw[2]))
            cv.set(x, 31, kuro[0] if dx in (0, 4) else (cha[4] if dx <= 2 else cha[3]))
            cv.set(x, 32, kuro[0] if dx in (0, 4) else (pave[2] if dx <= 2 else kuro[2]))
            cv.set(x, 33, kuro[0] if dx in (0, 4) else (cha[3] if dx == 1 else kuro[1]))
            cv.set(x, 34, kuro[0])
        # 1px outer plinth toe toward side bay (`x=9` on NW, `x=38` on NE)
        toe_x = px0 - 1 if is_left else px0 + 5
        cv.set(toe_x, 32, kuro[1] if is_left else kuro[0])
        cv.set(toe_x, 33, cha[3] if is_left else cha[2])
        cv.set(toe_x, 34, kuro[0])

        # Recessed Darker Rear Pillar Shaft (`y=5..29`, 5px wide)
        for y in range(5, 30):
            is_ring = y in (10, 16, 22, 27)
            for dx in range(5):
                x = px0 + dx
                if dx in (0, 4):
                    col = kuro[1] if (dx == 0 and is_left and y < 26) else kuro[0]
                elif is_ring:
                    col = straw[3] if dx == 1 else (cha[4] if dx == 2 else cha[3])
                elif dx == 2:
                    col = orange[4] if (y % 4 == 1) else (orange[3] if is_left else rooft[4])
                elif dx == 1:
                    col = straw[2] if is_left else pave[2]
                else:
                    col = cha[2] if is_left else kuro[1]
                cv.set(x, y, col)

        # Small rear corner golden finial above rear pillar cap (`y=1..2`)
        fx = px0 + 2
        cv.set(fx, 1, orange[4] if is_left else orange[3])
        cv.set(fx - 1, 2, kuro[1])
        cv.set(fx, 2, straw[3] if is_left else cha[4])
        cv.set(fx + 1, 2, kuro[0])

    paint_rear_pillar(10, is_left=True)
    paint_rear_pillar(33, is_left=False)

    # --- 3. Foreshortened Left (`x=8..9`) & Right (`x=38..39`) Side Upper Lattice Galleries (`y=7..22`) ---
    # Wraps the upper gallery across the 2px foreshortened side bays (`y=7..22`), while leaving
    # `y=23..45` completely open (`CLEAR`) so floor peeks cleanly between front & rear pillars!
    for y in range(7, 22):
        # West (left) side upper gallery lattice (`x=8..9`)
        if ((y + 0) % 3 == 0):
            cv.set(9, y, orange[4] if y >= 13 else yellow[4])
        if ((y + 1) % 3 == 0) and y >= 9:
            cv.set(8, y, yellow[4] if y < 16 else orange[4])

        # East (right) side upper gallery lattice (`x=38..39`)
        if ((y + 0) % 3 == 0):
            cv.set(38, y, rooft[5] if y >= 13 else orange[4])
        if ((y + 1) % 3 == 0) and y >= 9:
            cv.set(39, y, orange[4] if y < 16 else rooft[4])

    # Foreshortened angled lower side-gallery bronze rail sloping from rear `(y=19)` to front `(y=22)`
    cv.set(9, 20, straw[3])
    cv.set(9, 21, kuro[0])
    cv.set(8, 21, straw[4])
    cv.set(8, 22, kuro[0])

    cv.set(38, 20, cha[4])
    cv.set(38, 21, kuro[0])
    cv.set(39, 21, cha[4])
    cv.set(39, 22, kuro[0])

    # --- 4. Clearly Visible Foreshortened Octagonal Top Cornice Roof Ring (`y=2..14`) ---
    # A) Back (North) Cornice Beam (`y=2..5, x=10..37`)
    for x in range(10, 38):
        cv.set(x, 2, kuro[0])
        if x in (16, 23, 24, 31):
            cv.set(x, 3, yellow[4] if x <= 24 else orange[4])
        else:
            cv.set(x, 3, cream[4] if x < 24 else straw[3])
        cv.set(x, 4, orange[3] if (x % 3 == 1 and 13 <= x <= 34) else (straw[2] if x < 24 else cha[4]))
        if 13 <= x <= 34:
            cv.set(x, 5, kuro[0])

    # Octagonal inner back-corner chamfer brackets inside the roof oculus (`y=5..7`)
    for d in range(3):
        cv.set(13 + d, 7 - d, straw[3])
        cv.set(14 + d, 7 - d, kuro[0])
        cv.set(34 - d, 7 - d, cha[4])
        cv.set(33 - d, 7 - d, kuro[0])

    # B) Foreshortened Octagonal Left & Right Side Cornice Beams (`y=3..11`)
    #    Connecting Rear corners `(x=10..13, y=3)` forward-and-outward to Front corners `(x=2..7, y=11)`!
    for step in range(8):
        ry = 3 + step
        lx0 = 10 - step   # 10 -> 3
        rx0 = 34 + step   # 34 -> 41

        # Sunlit West 3/4 foreshortened side cornice beam
        cv.set(lx0 - 1, ry, kuro[1])
        cv.set(lx0, ry, cream[5] if step >= 4 else cream[4])
        cv.set(lx0 + 1, ry, yellow[4] if (step % 2 == 0) else straw[4])
        cv.set(lx0 + 2, ry, straw[3])
        cv.set(lx0 + 3, ry, kuro[0])

        # Shaded East 3/4 foreshortened side cornice beam
        cv.set(rx0 - 1, ry, kuro[0])
        cv.set(rx0, ry, straw[3])
        cv.set(rx0 + 1, ry, orange[4] if (step % 2 == 0) else straw[3])
        cv.set(rx0 + 2, ry, cha[4])
        cv.set(rx0 + 3, ry, kuro[0])

    # Octagonal inner front-corner chamfer brackets inside the roof oculus (`y=9..10`)
    cv.set(8, 9, cream[4])
    cv.set(9, 10, yellow[4])
    cv.set(39, 9, straw[3])
    cv.set(38, 10, orange[4])

    # C) Foreground (South) Grand Golden Cornice Beam (`y=11..14, x=3..44`)
    for x in range(3, 45):
        cv.set(x, 11, kuro[0])
        if x < 24:
            cv.set(x, 12, cream[5] if (x % 3 != 0) else yellow[5])
        else:
            cv.set(x, 12, cream[4] if (x % 3 != 0) else yellow[4])
        if x % 4 in (1, 2):
            cv.set(x, 13, yellow[5] if x < 26 else orange[4])
        else:
            cv.set(x, 13, straw[4] if x < 24 else cha[4])
        cv.set(x, 14, kuro[0])

    # Delicate Front Upper Corner Golden Lattice Brackets (`y=15..18` at `x=8..12` & `x=35..39`)
    for dx_s in range(5):
        max_dy = 3 - (dx_s * 3) // 4
        for dy_s in range(max_dy + 1):
            yl = 15 + dy_s
            xl = 8 + dx_s
            xr = 39 - dx_s
            if dy_s == max_dy:
                cv.set(xl, yl, yellow[5] if dx_s < 3 else orange[4])
                cv.set(xr, yl, orange[4] if dx_s < 3 else rooft[5])
            elif (dx_s + dy_s) % 2 == 0:
                cv.set(xl, yl, cream[4])
                cv.set(xr, yl, orange[4])

    # Compact Sculpted Sheikah Eye Keystone Crest on Front Cornice (`x=20..27, y=9..15`)
    # Sits below `y=8` so the Back Cornice (`y=2..5`) & open 3/4 Roof Oculus (`y=6..8`) read unmistakably!
    for y in range(9, 16):
        for x in range(20, 28):
            if (y in (9, 15)) and (x in (20, 27)):
                continue
            if y == 9 or y == 15 or x in (20, 27):
                col = kuro[1] if (x == 20 or (y == 9 and x < 24)) else kuro[0]
            elif y == 10:
                col = cream[5] if x < 24 else yellow[4]
            elif y == 12 and x in (23, 24):
                col = white[5] if x == 23 else yellow[5]
            elif (y in (11, 13) and 22 <= x <= 25) or (y == 12 and x in (21, 26)):
                col = yellow[5] if y <= 12 else orange[4]
            else:
                col = straw[3] if x < 24 else cha[4]
            cv.set(x, y, col)

    # --- 5. Two Brighter Foreground Front Pillars with Grounded Stepped Bronze Plinths ---
    #     SW Front Pillar: shaft `x=2..7`, stepped plinth `x=1..8` (`y=10..45`, shadow `y=46`)
    #     SE Front Pillar: shaft `x=40..45`, stepped plinth `x=39..46` (`y=10..45`, shadow `y=46`)
    def paint_front_pillar(px0: int, is_left: bool) -> None:
        # Foremost Sheikah golden horn finial crowning front pillar (`y=7..9`)
        fx = px0 + (2 if is_left else 3)
        cv.set(fx, 7, white[5] if is_left else yellow[5])
        cv.set(fx, 8, yellow[5])
        cv.set(fx + (1 if is_left else -1), 8, orange[4])
        cv.set(fx, 9, cream[5] if is_left else cream[4])
        cv.set(fx + (1 if is_left else -1), 9, straw[4])
        cv.set(fx - (1 if is_left else -1), 9, kuro[1] if is_left else kuro[0])

        # 3/4 Bevelled Foreground Pillar Capital (`y=10..14, x=px0..px0+5`)
        for y in range(10, 15):
            for dx in range(6):
                x = px0 + dx
                if y == 10 or y == 14 or dx in (0, 5):
                    col = kuro[1] if (dx == 0 and is_left and y < 14) else kuro[0]
                elif y == 11:
                    col = cream[5] if dx < 3 else yellow[4]
                elif y == 12 and dx in (2, 3):
                    col = white[5] if dx == 2 else yellow[5]
                else:
                    col = straw[4] if dx < 3 else orange[4]
                cv.set(x, y, col)

        # Bright Foreground Fluted Bronze & Golden-Lattice Pillar Shaft (`y=15..38, x=px0..px0+5`)
        for y in range(15, 39):
            is_collar = y in (19, 25, 31, 36)
            for dx in range(6):
                x = px0 + dx
                if dx == 0:
                    col = kuro[1] if is_left else kuro[0]
                elif dx == 5:
                    col = kuro[0]
                elif is_collar:
                    col = cream[5] if dx == 1 else (yellow[4] if dx in (2, 3) else cha[4])
                elif dx == 1:
                    col = cream[4] if is_left else straw[4]
                elif dx in (2, 3):
                    if (y % 3 == 0) and dx == 2:
                        col = white[5] if is_left else yellow[5]
                    else:
                        col = yellow[5] if dx == 2 else orange[4]
                else:
                    col = straw[3] if is_left else cha[4]
                cv.set(x, y, col)

        # Grounded 3/4 Stepped Bronze Plinth (`y=39..45, x=px0-1..px0+6`, 8px wide!) + shadow (`y=46`)
        bx0 = px0 - 1
        for dx in range(8):
            x = bx0 + dx
            cv.set(x, 46, ink[0] if 0 < dx < 7 else kuro[0])
            # Upper 3/4 bevelled bronze plinth cap (`y=39..40`, 8px wide)
            if dx in (0, 7):
                cv.set(x, 39, kuro[1] if (dx == 0 and is_left) else kuro[0])
                cv.set(x, 40, kuro[1] if (dx == 0 and is_left) else kuro[0])
                cv.set(x, 41, kuro[1] if (dx == 0 and is_left) else kuro[0])
                cv.set(x, 42, kuro[1] if (dx == 0 and is_left) else kuro[0])
                cv.set(x, 43, straw[3] if dx == 0 else cha[2])
                cv.set(x, 44, kuro[2] if dx == 0 else kuro[1])
                cv.set(x, 45, kuro[0])
            else:
                cv.set(x, 39, kuro[0])
                cv.set(x, 40, cream[5] if dx <= 3 else (cream[4] if dx <= 5 else straw[4]))
                cv.set(x, 41, straw[4] if dx <= 3 else (cha[4] if dx <= 5 else cha[3]))
                if dx in (3, 4):
                    cv.set(x, 42, yellow[5] if dx == 3 else orange[4])
                    cv.set(x, 43, straw[3] if dx == 3 else cha[4])
                else:
                    cv.set(x, 42, straw[3] if dx < 4 else cha[4])
                    cv.set(x, 43, pave[3] if dx < 4 else cha[3])
                cv.set(x, 44, straw[2] if dx < 4 else kuro[2])
                cv.set(x, 45, kuro[0])

    paint_front_pillar(2, is_left=True)
    paint_front_pillar(40, is_left=False)

    return cv.to_image()


# ===========================================================================
# 4. SEAM & VQA GEOMETRY VERIFICATION + 4x VISUAL QA SHEET
# ===========================================================================

def verify_vqa_redo_gates(props: dict[str, Image.Image]) -> list[str]:
    """Verify 48x48 laser-gate 1:1 masonry lock, >=24x28 clear Hero opening, and 4-pillar monk sanctuary."""
    errs: list[str] = []
    on_a = np.array(props["shrine-laser-gate-on.png"], dtype=np.uint8)
    off_a = np.array(props["shrine-laser-gate-off.png"], dtype=np.uint8)
    cage_a = np.array(props["shrine-monk-barrier-cage.png"], dtype=np.uint8)

    if on_a.shape != (48, 48, 4) or off_a.shape != (48, 48, 4):
        errs.append(f"Laser gates must be 48x48, got on={on_a.shape}, off={off_a.shape}")
        return errs

    # 1) Verify 5px-deep 3/4 top lintel & masonry frame are 100% locked 1:1 between ON and OFF
    diff_ys, diff_xs = np.where(np.any(on_a != off_a, axis=2))
    emitter_ys = {18, 25, 32, 39}
    for y, x in zip(diff_ys.tolist(), diff_xs.tolist()):
        in_opening = (11 <= x <= 36) and (14 <= y <= 46)
        in_emitter = (y in emitter_ys) and ((8 <= x <= 10) or (37 <= x <= 39))
        if not (in_opening or in_emitter):
            errs.append(f"Masonry/lintel 1:1 lock broken at (x={x}, y={y})")
            break

    # 2) Verify deactivated laser gate has completely transparent >=24x28 walkway (x=12..35, y=14..46 = 24x33!)
    walkway_alpha = off_a[14:47, 12:36, 3]
    if int(np.count_nonzero(walkway_alpha)) != 0:
        errs.append(
            f"shrine-laser-gate-off.png walkway (x=12..35, y=14..46) has "
            f"{int(np.count_nonzero(walkway_alpha))} non-transparent pixels"
        )

    # 3) Verify monk-barrier-cage leaves interior floor (x=15..32, y=21..47) & 30px front entrance (x=9..38, y=36..47) clear
    interior_alpha = cage_a[21:48, 15:33, 3]
    front_ent_alpha = cage_a[36:48, 9:39, 3]
    if int(np.count_nonzero(interior_alpha)) != 0 or int(np.count_nonzero(front_ent_alpha)) != 0:
        errs.append(
            f"shrine-monk-barrier-cage.png interior/entrance obstructed: "
            f"interior={int(np.count_nonzero(interior_alpha))}, front={int(np.count_nonzero(front_ent_alpha))}"
        )

    return errs


def verify_wall_kit_seams(
    caps: dict[str, Image.Image],
    faces: dict[str, Image.Image],
) -> list[str]:
    """Verify 9-slice wall-cap seam joins and horizontal wall-face tiling continuity."""
    errs: list[str] = []
    cap_a = {k: np.array(v, dtype=np.uint8) for k, v in caps.items()}

    # Check E-W adjacent pairs in a 3x3 wall-cap assembly
    ew_pairs = [
        ("wall-cap-nw.png", "wall-cap-n.png"),
        ("wall-cap-n.png", "wall-cap-n.png"),
        ("wall-cap-n.png", "wall-cap-ne.png"),
        ("wall-cap-w.png", "wall-cap-mid.png"),
        ("wall-cap-mid.png", "wall-cap-mid.png"),
        ("wall-cap-mid.png", "wall-cap-e.png"),
        ("wall-cap-sw.png", "wall-cap-s.png"),
        ("wall-cap-s.png", "wall-cap-s.png"),
        ("wall-cap-s.png", "wall-cap-se.png"),
    ]
    for left_k, right_k in ew_pairs:
        col_r = cap_a[left_k][:, 15, :3].astype(np.int16)
        col_l = cap_a[right_k][:, 0, :3].astype(np.int16)
        max_diff = int(np.max(np.abs(col_r - col_l)))
        if max_diff > 48:
            errs.append(f"Wall cap E-W high jump ({max_diff}) between {left_k} and {right_k}")

    # Check N-S adjacent pairs in a 3x3 wall-cap assembly
    ns_pairs = [
        ("wall-cap-nw.png", "wall-cap-w.png"),
        ("wall-cap-w.png", "wall-cap-sw.png"),
        ("wall-cap-n.png", "wall-cap-mid.png"),
        ("wall-cap-mid.png", "wall-cap-s.png"),
        ("wall-cap-ne.png", "wall-cap-e.png"),
        ("wall-cap-e.png", "wall-cap-se.png"),
    ]
    for top_k, bot_k in ns_pairs:
        row_b = cap_a[top_k][15, :, :3].astype(np.int16)
        row_t = cap_a[bot_k][0, :, :3].astype(np.int16)
        max_diff = int(np.max(np.abs(row_b - row_t)))
        if max_diff > 48:
            errs.append(f"Wall cap N-S high jump ({max_diff}) between {top_k} and {bot_k}")

    # Verify all 3 wall faces share identical x=0 and x=15 edge columns so any order tiles cleanly!
    face_a = {k: np.array(v, dtype=np.uint8) for k, v in faces.items()}
    ref_face = face_a["wall-face-plain.png"]
    for fk, arr in face_a.items():
        if not np.array_equal(arr[:, 0, :], ref_face[:, 0, :]):
            errs.append(f"{fk} left column x=0 differs from wall-face-plain.png")
        if not np.array_equal(arr[:, 15, :], ref_face[:, 15, :]):
            errs.append(f"{fk} right column x=15 differs from wall-face-plain.png")

    return errs


def make_floor_tile_image(ramps: Ramps, tx: int = 0, ty: int = 0) -> Image.Image:
    """Load real `shrine-floor` 16x16 subtile if present, else synthesize exact replica."""
    if SHRINE_FLOOR_MASTER.exists():
        m = Image.open(SHRINE_FLOOR_MASTER).convert("RGBA")
        sx = (tx % 4) * 16
        sy = (ty % 4) * 16
        return m.crop((sx, sy, sx + 16, sy + 16))
    cv = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            cv.set(x, y, shrine_floor_pixel(x, y, ramps))
    return cv.to_image()


def make_void_tile_image(ramps: Ramps) -> Image.Image:
    cv = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            cv.set(x, y, sheikah_void_pixel(x, y, ramps))
    return cv.to_image()


def build_qa_sheet(
    walls: dict[str, Image.Image],
    barriers: dict[int, Image.Image],
    props: dict[str, Image.Image],
    reports: dict[str, object],
    ramps: Ramps,
    out_path: Path,
) -> None:
    """Render 4x zoomed Visual QA sheet with assembled mini Shrine room + all 38 individual pieces."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 4
    w1, h1 = 448, 320  # 1x pixel canvas -> 1792x1280 at 4x nearest-neighbor

    kuro = ramps["kuro"]
    bg = Image.new("RGBA", (w1, h1), kuro[0])

    void_tile = make_void_tile_image(ramps)
    for gy in range(0, h1, 16):
        for gx in range(0, w1, 16):
            bg.paste(void_tile, (gx, gy))

    char_front: Image.Image | None = None
    char_back: Image.Image | None = None
    if CHARSET_PATH.exists():
        sheet = Image.open(CHARSET_PATH).convert("RGBA")
        # RM2000 row order: 0=Up(Back), 1=Right, 2=Down(Front), 3=Left
        char_front = sheet.crop((24, 64, 48, 96))
        char_back = sheet.crop((24, 0, 48, 32))

    # =========================================================================
    # LEFT PANEL (x=8..248, y=16..288): Assembled 15x17 Mini Shrine Trial Room!
    # Shows: 9-slice wall-caps + 2-tile carved plain/cyan/amber walls +
    #        shrine-floor platform + abyss chasm with n/s/w/e rims +
    #        hovering elevator platform over abyss + conveyors (H & V) +
    #        16-mask cyan energy barrier maze + 48x48 laser gates (ON & OFF) +
    #        48x48 volumetric 4-pillar monk sanctuary + 24x32 Hero standing
    #        directly inside BOTH the open 48x48 laser gate & monk sanctuary!
    # =========================================================================
    rx0, ry0 = 8, 16
    cols, rows = 15, 17

    def put_cell(im: Image.Image, cx: int, cy: int) -> None:
        bg.alpha_composite(im, (rx0 + cx * 16, ry0 + cy * 16))

    # 1) Upper Perimeter Wall Caps (rows 0..1 across top, cols 0 and 14 down sides)
    put_cell(walls["wall-cap-nw.png"], 0, 0)
    for c in range(1, cols - 1):
        put_cell(walls["wall-cap-n.png"], c, 0)
    put_cell(walls["wall-cap-ne.png"], cols - 1, 0)

    # Row 1: inner south overhanging cornice along cols 1..13, west/east wall thickness on cols 0,14
    put_cell(walls["wall-cap-w.png"], 0, 1)
    put_cell(walls["wall-cap-sw.png"], 1, 1)
    for c in range(2, cols - 2):
        put_cell(walls["wall-cap-s.png"], c, 1)
    put_cell(walls["wall-cap-se.png"], cols - 2, 1)
    put_cell(walls["wall-cap-e.png"], cols - 1, 1)

    # Side upper wall columns (cols 0 and 14, rows 2..15) + bottom cap strip (row 16)
    for r in range(2, rows - 1):
        put_cell(walls["wall-cap-w.png"], 0, r)
        put_cell(walls["wall-cap-e.png"], cols - 1, r)
    put_cell(walls["wall-cap-sw.png"], 0, rows - 1)
    for c in range(1, cols - 1):
        put_cell(walls["wall-cap-s.png"], c, rows - 1)
    put_cell(walls["wall-cap-se.png"], cols - 1, rows - 1)

    # 2) 2-Tile Tall Carved Sheikah North Wall Faces (rows 2..3 across cols 1..13)
    wall_seq = [
        "wall-face-plain.png",
        "wall-face-rune-cyan.png",
        "wall-face-plain.png",
        "wall-face-rune-cyan.png",
        "wall-face-plain.png",
        "wall-face-rune-amber.png",
        "wall-face-plain.png",
        "wall-face-rune-amber.png",
        "wall-face-plain.png",
        "wall-face-rune-cyan.png",
        "wall-face-plain.png",
        "wall-face-rune-cyan.png",
        "wall-face-plain.png",
    ]
    for idx, fname in enumerate(wall_seq):
        put_cell(walls[fname], 1 + idx, 2)

    # 3) Upper Sanctuary Terrace (rows 4..8) & Lower Trial Terrace (rows 11..15)
    for r in range(4, 8):
        put_cell(walls["abyss-rim-w.png"], 1, r)
        for c in range(2, cols - 2):
            put_cell(make_floor_tile_image(ramps, c, r), c, r)
        put_cell(walls["abyss-rim-e.png"], cols - 2, r)
    for c in range(2, cols - 2):
        put_cell(walls["abyss-rim-s.png"], c, 8)

    for c in range(1, cols - 1):
        put_cell(walls["abyss-rim-n.png"], c, 11)
        for r in range(12, 16):
            put_cell(make_floor_tile_image(ramps, c, r), c, r)

    # 4) Place Mechanisms & 16-Mask Energy Barrier inside the Assembled Shrine Room!
    # Left Upper Wing: Active 48x48 Laser Gate ON (cols 2..4, rows 4..6 -> 48x48)
    put_cell(props["shrine-laser-gate-on.png"], 2, 4)

    # Center Upper Terrace: 48x48 Volumetric 4-Pillar Monk Sanctuary (cols 6..8, rows 4..6)
    # with 24x32 Hero standing directly inside the open sanctuary floor!
    put_cell(props["shrine-monk-barrier-cage.png"], 6, 4)
    if char_front is not None:
        bg.alpha_composite(char_front, (rx0 + 6 * 16 + 12, ry0 + 4 * 16 + 15))

    # Right Upper Wing: Deactivated 48x48 Laser Gate OFF (cols 10..12, rows 4..6)
    # with 24x32 Hero standing directly inside the open >=24x28px laser gate archway!
    put_cell(props["shrine-laser-gate-off.png"], 10, 4)
    if char_front is not None:
        bg.alpha_composite(char_front, (rx0 + 10 * 16 + 12, ry0 + 4 * 16 + 16))

    # Central Abyss Chasm (rows 9..10): Hovering Octagonal Sheikah Elevator Platform bridging the void!
    put_cell(props["shrine-elevator-platform.png"], 6, 9)
    if char_back is not None:
        bg.alpha_composite(char_back, (rx0 + 7 * 16 - 4, ry0 + 8 * 16 + 6))

    # Lower Trial Terrace Left: 16-Mask Translucent Cyan Energy Barrier Enclosure (cols 3..5, rows 12..13)
    put_cell(barriers[6], 3, 12)
    put_cell(barriers[14], 4, 12)
    put_cell(barriers[12], 5, 12)
    put_cell(barriers[3], 3, 13)
    put_cell(barriers[11], 4, 13)
    put_cell(barriers[9], 5, 13)

    # Lower Trial Terrace Center-Right: Horizontal Conveyor (cols 6..8, row 13) + Vertical Conveyor (cols 10..11, rows 12..13)
    put_cell(props["shrine-conveyor-h.png"], 6, 13)
    put_cell(props["shrine-conveyor-v.png"], 10, 12)

    # =========================================================================
    # RIGHT PANEL (x=256..440, y=16..312): Complete Catalog of All 38 Individual Pieces!
    # =========================================================================
    cx0 = 258
    floor_mat = make_floor_tile_image(ramps, 0, 0)
    for gy in range(16, 312, 16):
        for gx in range(256, 444, 16):
            bg.paste(floor_mat, (gx, gy))

    # Section A (y=18..70): 9-Slice Wall Caps (3x3 exploded with 2px gap) + 3 Wall Faces + 4 Abyss Rims
    cap_grid = [
        ["wall-cap-nw.png", "wall-cap-n.png", "wall-cap-ne.png"],
        ["wall-cap-w.png", "wall-cap-mid.png", "wall-cap-e.png"],
        ["wall-cap-sw.png", "wall-cap-s.png", "wall-cap-se.png"],
    ]
    for gr in range(3):
        for gc in range(3):
            bg.alpha_composite(walls[cap_grid[gr][gc]], (cx0 + gc * 18, 20 + gr * 18))

    # 3 Wall Faces (16x32 each) at x = cx0 + 60
    for idx, fk in enumerate(("wall-face-plain.png", "wall-face-rune-cyan.png", "wall-face-rune-amber.png")):
        bg.alpha_composite(walls[fk], (cx0 + 60 + idx * 20, 20))

    # 4 Abyss Rims (16x16 each, arranged N/S/W/E at x = cx0 + 124)
    bg.alpha_composite(walls["abyss-rim-n.png"], (cx0 + 140, 18))
    bg.alpha_composite(walls["abyss-rim-w.png"], (cx0 + 122, 36))
    bg.alpha_composite(walls["abyss-rim-e.png"], (cx0 + 158, 36))
    bg.alpha_composite(walls["abyss-rim-s.png"], (cx0 + 140, 54))

    # Section B (y=86..120): All 16 Masks (`m_00`..`m_15`) of `shrine-glass-barrier` (8x2 grid + assembled 2x2!)
    for m in range(16):
        mc = m % 8
        mr = m // 8
        bg.alpha_composite(barriers[m], (cx0 + mc * 18, 86 + mr * 18))

    bg.alpha_composite(barriers[6], (cx0 + 148, 86))
    bg.alpha_composite(barriers[12], (cx0 + 164, 86))
    bg.alpha_composite(barriers[5], (cx0 + 148, 102))
    bg.alpha_composite(barriers[15], (cx0 + 164, 102))

    # Section C (y=136..308): All 6 Hero Shrine Structural Mechanisms (Standalone Catalog + Hero Scale!)
    bg.alpha_composite(props["shrine-laser-gate-on.png"], (cx0, 136))
    bg.alpha_composite(props["shrine-laser-gate-off.png"], (cx0 + 56, 136))
    bg.alpha_composite(props["shrine-elevator-platform.png"], (cx0 + 112, 144))

    bg.alpha_composite(props["shrine-conveyor-h.png"], (cx0, 204))
    bg.alpha_composite(props["shrine-conveyor-v.png"], (cx0 + 56, 200))
    if char_front is not None:
        bg.alpha_composite(char_front, (cx0 + 96, 200))

    bg.alpha_composite(props["shrine-monk-barrier-cage.png"], (cx0 + 126, 200))

    # Status strip showcase at bottom right (y=264..304): connected E-W/4-way barrier span beside 24x32 Hero
    bg.alpha_composite(barriers[0], (cx0, 268))
    bg.alpha_composite(barriers[2], (cx0 + 20, 268))
    bg.alpha_composite(barriers[10], (cx0 + 36, 268))
    bg.alpha_composite(barriers[15], (cx0 + 52, 268))
    bg.alpha_composite(barriers[8], (cx0 + 68, 268))
    if char_front is not None:
        bg.alpha_composite(char_front, (cx0 + 92, 260))

    # --- Upscale 4x Nearest-Neighbor & Render Crisp Labels ---
    qa4x = bg.resize((w1 * scale, h1 * scale), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(qa4x)

    def lbl(px1: int, py1: int, txt: str) -> None:
        lx, ly = px1 * scale, py1 * scale
        draw.text((lx + 1, ly + 1), txt, fill=(20, 18, 31, 255))
        draw.text((lx, ly), txt, fill=(252, 250, 244, 255))

    lbl(8, 4, "Wild-Frontier W2 B1: Shrine Room (24x32 Hero inside 48x48 Monk Sanctuary & Open 48x48 Laser Gate)")
    lbl(258, 8, "1. Wall Caps (9x 16x16), Faces (3x 16x32) & Abyss Rims (4x 16x16)")
    lbl(258, 75, "2. shrine-glass-barrier m_00..m_15 (16x 16x16, binary alpha 0|255) + Seam Join")
    lbl(258, 125, f"3. laser-gate-on 48x48 ({reports['shrine-laser-gate-on.png'].unique_colors}c) / off 48x48 ({reports['shrine-laser-gate-off.png'].unique_colors}c) / elevator ({reports['shrine-elevator-platform.png'].unique_colors}c)")
    lbl(258, 189, f"   conveyor-h ({reports['shrine-conveyor-h.png'].unique_colors}c) / conveyor-v ({reports['shrine-conveyor-v.png'].unique_colors}c) / Hero 24x32 / monk-cage 48x48 ({reports['shrine-monk-barrier-cage.png'].unique_colors}c)")
    lbl(258, 252, "   m_00 + connected E-W/4-way energy barrier span beside 24x32 Hero")

    qa4x.save(out_path)


def main() -> None:
    WALLS_DIR.mkdir(parents=True, exist_ok=True)
    BARRIER_DIR.mkdir(parents=True, exist_ok=True)
    PROPS_DIR.mkdir(parents=True, exist_ok=True)

    ramps = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)

    # 1. Generate Shrine Interior Modular Wall & Abyss Kit (16 PNGs)
    caps = build_wall_caps(ramps)
    faces = {
        "wall-face-plain.png": build_wall_face(ramps, "plain"),
        "wall-face-rune-cyan.png": build_wall_face(ramps, "cyan"),
        "wall-face-rune-amber.png": build_wall_face(ramps, "amber"),
    }
    abyss = build_abyss_rims(ramps)
    walls_all: dict[str, Image.Image] = {**caps, **faces, **abyss}

    # 2. Generate 16-Mask Cardinal Autotile Energy Barrier (16 PNGs)
    barriers: dict[int, Image.Image] = {
        m: build_energy_barrier_mask(m, ramps) for m in range(16)
    }

    # 3. Generate 6 Hero Shrine Structural Mechanisms (6 PNGs)
    props: dict[str, Image.Image] = {
        "shrine-laser-gate-on.png": build_shrine_laser_gate(ramps, active=True),
        "shrine-laser-gate-off.png": build_shrine_laser_gate(ramps, active=False),
        "shrine-elevator-platform.png": build_shrine_elevator_platform(ramps),
        "shrine-conveyor-h.png": build_shrine_conveyor_h(ramps),
        "shrine-conveyor-v.png": build_shrine_conveyor_v(ramps),
        "shrine-monk-barrier-cage.png": build_shrine_monk_barrier_cage(ramps),
    }

    expected_dims: dict[str, tuple[int, int]] = {
        **{k: (16, 16) for k in caps},
        **{k: (16, 32) for k in faces},
        **{k: (16, 16) for k in abyss},
        **{f"m_{m:02d}.png": (16, 16) for m in range(16)},
        "shrine-laser-gate-on.png": (48, 48),
        "shrine-laser-gate-off.png": (48, 48),
        "shrine-elevator-platform.png": (48, 32),
        "shrine-conveyor-h.png": (48, 16),
        "shrine-conveyor-v.png": (32, 32),
        "shrine-monk-barrier-cage.png": (48, 48),
    }

    all_outputs: list[tuple[str, Path, Image.Image]] = []
    for fname, im in walls_all.items():
        all_outputs.append((fname, WALLS_DIR / fname, im))
    for m, im in barriers.items():
        fname = f"m_{m:02d}.png"
        all_outputs.append((fname, BARRIER_DIR / fname, im))
    for fname, im in props.items():
        all_outputs.append((fname, PROPS_DIR / fname, im))

    reports: dict[str, object] = {}
    all_ok = True
    total_pv = 0
    total_av = 0
    total_black = 0

    print(f"Verifying {len(all_outputs)} generated Shrine assets against fable-city.json...")
    for key, out_p, im in all_outputs:
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        reports[key] = rep
        exp_w, exp_h = expected_dims[key]
        dim_ok = (rep.width == exp_w and rep.height == exp_h)
        ok = rep.ok and dim_ok and rep.opaque_pixels > 0
        total_pv += rep.palette_violations
        total_av += rep.alpha_violations
        total_black += rep.pure_black_pixels
        status = "PASS" if ok else "FAIL"
        rel_p = out_p.relative_to(WORKSPACE)
        print(
            f"{str(rel_p):66s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | {status}"
        )
        if not ok:
            all_ok = False
            print(f"  -> ERRORS: dim_ok={dim_ok}, rep.errors={rep.errors}")

    # Seam, autotile & VQA redo geometry checks
    wall_errs = verify_wall_kit_seams(caps, faces)
    barrier_errs = verify_barrier_seams(barriers)
    vqa_errs = verify_vqa_redo_gates(props)
    if wall_errs:
        all_ok = False
        for e in wall_errs:
            print(f"WALL SEAM FAIL: {e}")
    else:
        print("SEAM PASS | shrine-interior 9-slice wall-caps & 3 wall-faces (0 seam errors)")

    if barrier_errs:
        all_ok = False
        for e in barrier_errs:
            print(f"BARRIER SEAM FAIL: {e}")
    else:
        print("SEAM PASS | shrine-glass-barrier m_00..m_15 (0 boundary/seam mismatches across all 16 masks)")

    if vqa_errs:
        all_ok = False
        for e in vqa_errs:
            print(f"VQA GEOMETRY FAIL: {e}")
    else:
        print("VQA PASS  | 48x48 laser-gate 1:1 masonry lock, >=24x33 clear Hero walkway & 4-pillar monk sanctuary")

    build_qa_sheet(walls_all, barriers, props, reports, ramps, QA_SHEET_PATH)
    print(
        f"SUMMARY | assets={len(all_outputs)} | pv={total_pv} | av={total_av} | "
        f"pure_black={total_black} | qa_sheet={QA_SHEET_PATH}"
    )

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
