#!/usr/bin/env python3
"""Worker W18 — occult-zombie theme: 6 low-contrast 4x4 terrains + 8 K-Occult & Quarantine flagship buildings."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from _pal import Canvas, RAMPS, TRANSPARENT, c, verify_and_publish  # noqa: E402
from objectgen_v2.palette import verify_sprite  # noqa: E402

# ---------------------------------------------------------------------------
# Crisp 9x10 Hangul Pixel Font (strictly 9w x 10h per syllable)
# ---------------------------------------------------------------------------
HANGUL_9X10: dict[str, tuple[str, ...]] = {
    "세": (
        "......#.#",
        ".#....#.#",
        ".#....#.#",
        "#.#...#.#",
        "#.#.###.#",
        "#.#...#.#",
        "#..#..#.#",
        "#..#..#.#",
        "......#.#",
        "......#.#",
    ),
    "광": (
        ".#####.#.",
        ".....#.#.",
        ".....#.#.",
        "...#...##",
        "######.#.",
        ".......#.",
        "...###...",
        "..#...#..",
        "..#...#..",
        "...###...",
    ),
    "병": (
        "#...#...#",
        "#...#.###",
        "#####...#",
        "#...#.###",
        "#####...#",
        "........#",
        "...###...",
        "..#...#..",
        "..#...#..",
        "...###...",
    ),
    "원": (
        "..###..#.",
        ".#...#.#.",
        ".#...#.#.",
        "..###..#.",
        "######.#.",
        "...#.###.",
        "...#...#.",
        ".#.......",
        ".#.......",
        ".#######.",
    ),
    "천": (
        "..##...#.",
        "#####..#.",
        "..#....#.",
        ".#.#.###.",
        "#...#..#.",
        ".......#.",
        ".......#.",
        ".#.......",
        ".#.......",
        ".#######.",
    ),
    "지": (
        ".......#.",
        "#####..#.",
        "..#....#.",
        "..#....#.",
        ".#.#...#.",
        ".#.#...#.",
        "#...#..#.",
        "#...#..#.",
        ".......#.",
        ".......#.",
    ),
    "신": (
        "..#....#.",
        "..#....#.",
        ".#.#...#.",
        ".#.#...#.",
        "#...#..#.",
        "#...#..#.",
        ".......#.",
        ".#.......",
        ".#.......",
        ".#######.",
    ),
    "당": (
        "#####.#..",
        "#.....#..",
        "#.....###",
        "#.....#..",
        "#####.#..",
        "......#..",
        "...###...",
        "..#...#..",
        "..#...#..",
        "...###...",
    ),
    "우": (
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
        ".........",
        "#########",
        "....#....",
        "....#....",
        "....#....",
        "....#....",
    ),
    "리": (
        "#####..#.",
        "....#..#.",
        "....#..#.",
        "#####..#.",
        "#......#.",
        "#......#.",
        "#......#.",
        "#####..#.",
        ".......#.",
        ".......#.",
    ),
    "마": (
        "......#..",
        "#####.#..",
        "#...#.#..",
        "#...#.#..",
        "#...#.###",
        "#...#.#..",
        "#...#.#..",
        "#####.#..",
        "......#..",
        "......#..",
    ),
    "트": (
        ".#######.",
        ".#.......",
        ".#.......",
        ".######..",
        ".#.......",
        ".#.......",
        ".#######.",
        ".........",
        "#########",
        ".........",
    ),
    "격": (
        "#####...#",
        "....#.###",
        "....#...#",
        "....#.###",
        "........#",
        "........#",
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
    ),
    "구": (
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
        ".........",
        "#########",
        "....#....",
        "....#....",
        "....#....",
        "....#....",
    ),
    "역": (
        ".###....#",
        "#...#.###",
        "#...#...#",
        "#...#.###",
        ".###....#",
        "........#",
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
    ),
    "대": (
        ".....#..#",
        "####.#..#",
        "#....#..#",
        "#....#..#",
        "#....####",
        "#....#..#",
        "#....#..#",
        "####.#..#",
        ".....#..#",
        ".....#..#",
    ),
    "피": (
        "........#",
        "######..#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        "######..#",
        "........#",
        "........#",
    ),
    "소": (
        "....#....",
        "....#....",
        "...#.#...",
        "..#...#..",
        ".#.....#.",
        "....#....",
        "....#....",
        "....#....",
        "#########",
        ".........",
    ),
}


def draw_hangul(
    cv: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: tuple[int, int, int, int],
    sh: tuple[int, int, int, int] | None = None,
    spacing: int = 2,
) -> None:
    cx = x0
    for ch in text:
        glyph = HANGUL_9X10[ch]
        assert len(glyph) == 10 and all(len(r) == 9 for r in glyph), f"Bad glyph {ch}"
        if sh is not None:
            for gy, row in enumerate(glyph):
                for gx, pix in enumerate(row):
                    if pix == "#":
                        cv.px(cx + gx + 1, y0 + gy + 1, sh)
        for gy, row in enumerate(glyph):
            for gx, pix in enumerate(row):
                if pix == "#":
                    cv.px(cx + gx, y0 + gy, fg)
        cx += 9 + spacing


def draw_talisman(cv: Canvas, x: int, y: int, w: int = 3, h: int = 6, tilted: bool = False) -> None:
    """Draw a miniature Korean yellow occult talisman (부적) with red cinnabar strokes."""
    for dy in range(h):
        dx_off = (dy // 3) if tilted else 0
        for dx in range(w):
            col = c("yellow", 4 if (dx + dy) % 2 == 0 else 3)
            if dy in (1, 3, h - 2) and dx == w // 2:
                col = c("red", 3)
            elif dy == 2 and w >= 3 and dx in (0, w - 1):
                col = c("red", 2)
            cv.px(x + dx + dx_off, y + dy, col)


def wpx(cv: Canvas, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    """Toroidal 64x64 wrap pixel write for seamless 4x4 ground tiles."""
    cv.px(x % cv.w, y % cv.h, col)


def wrect(cv: Canvas, x: int, y: int, w: int, h: int, col: tuple[int, int, int, int]) -> None:
    for dy in range(h):
        for dx in range(w):
            wpx(cv, x + dx, y + dy, col)


# ===========================================================================
# PART A — 6 Seamless 4x4 Low-Contrast Ground Tiles (place="ground")
# ===========================================================================


def build_ter_alley_asphalt() -> Canvas:
    """oz-ter-alley-asphalt: 음산한 골목 젖은 아스팔트 바닥 (ONLY tarmac[0..3], dL <= 14)."""
    cv = Canvas(4, 4, c("tarmac", 1))
    # Organic staggered asphalt aggregate runs (3-5px horizontal clusters, zero vertical striping)
    for row in range(32):
        gy = row * 2
        row_shift = (row * 19 + (row // 3) * 7) % 64
        for k in range(16):
            gx = (k * 4 + row_shift) % 64
            h = (row * 37 + k * 23 + (row ^ k) * 11) % 17
            if h in (0, 1, 2, 3):
                wrect(cv, gx, gy, 3, 2, c("tarmac", 2))
            elif h == 4:
                wrect(cv, gx + 1, gy, 2, 1, c("tarmac", 3))
            elif h in (5, 6):
                wrect(cv, gx, gy, 3, 2, c("tarmac", 0))

    # Wet rain puddle depressions (dark tarmac[0] core with soft tarmac[2..3] rim glints)
    puddles = [(11, 13, 9, 5), (43, 27, 11, 5), (19, 47, 11, 5), (51, 57, 8, 4)]
    for px0, py0, rx, ry in puddles:
        for dy in range(-ry - 1, ry + 2):
            for dx in range(-rx - 1, rx + 2):
                d2 = (dx / rx) ** 2 + (dy / ry) ** 2
                if d2 <= 0.72:
                    wpx(cv, px0 + dx, py0 + dy, c("tarmac", 0))
                elif d2 <= 1.05:
                    rim = c("tarmac", 2 if dy < 0 else 1)
                    wpx(cv, px0 + dx, py0 + dy, rim)
        wrect(cv, px0 - rx // 2, py0 - ry + 1, 3, 1, c("tarmac", 3))

    # Meandering toroidal crack hairline
    cx = 26
    for step in range(64):
        wpx(cv, cx, step, c("tarmac", 0))
        d = ((step * 13 + 5) % 7)
        if d in (0, 1):
            cx = (cx + 1) % 64
        elif d in (2, 3):
            cx = (cx - 1) % 64
    return cv


def build_ter_quarantine_pave() -> Canvas:
    """oz-ter-quarantine-pave: 격리 구역 회색 보도블록 바닥 (ONLY lane[0..4], dL <= 14)."""
    cv = Canvas(4, 4, c("lane", 2))
    # Beodeul 8px course height (2 courses per 16px tile), 16px wide staggered concrete blocks
    for row in range(8):
        y0 = row * 8
        stagger = 8 if (row % 2 == 1) else 0
        for col_i in range(4):
            x0 = (col_i * 16 + stagger) % 64
            tone = 3 if ((row * 3 + col_i * 5) % 3 == 0) else 2
            if (row + col_i) % 5 == 0:
                tone = 1
            wrect(cv, x0 + 1, y0 + 1, 15, 7, c("lane", tone))
            # Soft partial top-edge highlight (~6% of pixels, never a 4-sided box)
            if (row + col_i) % 2 == 0:
                wrect(cv, x0 + 2, y0 + 1, 8, 1, c("lane", min(4, tone + 1)))
            # Subtle weathering cluster inside paver
            if (row * 7 + col_i) % 4 == 1:
                wrect(cv, x0 + 5, y0 + 4, 4, 2, c("lane", max(1, tone - 1)))
            # 1px mortar lines (only 1-2 fine steps darker)
            wrect(cv, x0, y0, 16, 1, c("lane", 1))
            wrect(cv, x0, y0, 1, 8, c("lane", 1))
            # Corner joint pin & occasional dark crack
            wpx(cv, x0, y0, c("lane", 0))
            if (row == 3 and col_i == 1) or (row == 6 and col_i == 3):
                wpx(cv, x0 + 7, y0 + 1, c("lane", 0))
                wpx(cv, x0 + 8, y0 + 2, c("lane", 1))
                wpx(cv, x0 + 8, y0 + 3, c("lane", 1))
    return cv


def build_ter_shrine_earth() -> Canvas:
    """oz-ter-shrine-earth: 무당집 뒷산 황토 마당 바닥 (ONLY earth[0..3], dL <= 14 -> earth[1..3] = 10.0 dL)."""
    cv = Canvas(4, 4, c("earth", 2))
    # Tamped hwangto courtyard with broom-sweep arcs and foot-worn hollows
    for y in range(64):
        for x in range(64):
            # Gentle toroidal wave + clustered grain
            bx = x // 4
            by = y // 2
            v = (bx * 17 + by * 31 + ((x + y // 2) // 6) * 13) % 19
            if v in (0, 1, 2, 3):
                cv.px(x, y, c("earth", 1))
            elif v in (4, 5, 6):
                cv.px(x, y, c("earth", 3))

    # Swept curved broom marks (3-6px horizontal ribbons)
    sweeps = [
        (6, 8, 14, 1), (26, 10, 12, 3), (46, 14, 14, 1),
        (12, 26, 16, 3), (36, 28, 14, 1), (4, 42, 15, 1),
        (28, 46, 16, 3), (50, 52, 12, 1), (18, 58, 14, 3),
    ]
    for sx, sy, sw, idx in sweeps:
        wrect(cv, sx, sy, sw, 2, c("earth", idx))
        wrect(cv, sx + 2, sy + 2, sw - 4, 1, c("earth", 2))

    # Small dry clay pebble clusters (2x2)
    for px0, py0 in [(14, 18), (40, 20), (22, 36), (54, 38), (8, 54), (44, 60)]:
        wrect(cv, px0, py0, 3, 2, c("earth", 3))
        wrect(cv, px0 + 1, py0 + 2, 2, 1, c("earth", 1))
    return cv


def build_ter_ward_tile() -> Canvas:
    """oz-ter-ward-tile: 폐병원 스산한 청회색 리놀륨 실내 타일 (ONLY coolwhite[1..3], dL <= 14 -> coolwhite[1..2] = 11.5 dL)."""
    cv = Canvas(4, 4, c("coolwhite", 2))
    # Crisp 16x16 hospital ward PVC vinyl floor grid + sparse varied scuff marks
    for ty in range(4):
        for tx in range(4):
            x0, y0 = tx * 16, ty * 16
            wrect(cv, x0, y0, 16, 1, c("coolwhite", 1))
            wrect(cv, x0, y0, 1, 16, c("coolwhite", 1))
    # Non-repetitive worn linoleum scuffs & subtle stretcher wheel tracks
    scuffs = [
        (5, 6, 3, 1), (22, 11, 4, 1), (53, 5, 3, 2),
        (9, 25, 4, 1), (38, 22, 3, 1), (41, 23, 2, 1),
        (20, 41, 5, 1), (52, 37, 3, 1), (7, 56, 3, 1), (36, 53, 4, 2),
    ]
    for sx, sy, sw, sh in scuffs:
        wrect(cv, sx, sy, sw, sh, c("coolwhite", 1))
    return cv


def build_ter_shrine_wood() -> Canvas:
    """oz-ter-shrine-wood: 신당 고목 마루 실내 바닥 (ONLY darkwood[3..5] + wood[2..3], dL <= 16 -> 14.2 dL)."""
    # Ordered by Oklab L: darkwood[3](31.9), wood[2](33.5), darkwood[4](38.6), wood[3](40.5), darkwood[5](46.1)
    shades = [c("darkwood", 3), c("wood", 2), c("darkwood", 4), c("wood", 3), c("darkwood", 5)]
    cv = Canvas(4, 4, shades[2])
    # 8px plank height (8 courses in 64px), 32px plank length staggered by 16px
    for row in range(8):
        y0 = row * 8
        stagger = (row * 16 + (row // 2) * 8) % 64
        for p in range(2):
            x0 = (p * 32 + stagger) % 64
            base_idx = 2 if (row + p) % 2 == 0 else 3
            wrect(cv, x0, y0, 32, 8, shades[base_idx])
            # Upper plank sheen (partial, soft)
            wrect(cv, x0 + 3, y0 + 1, 20, 1, shades[min(4, base_idx + 1)])
            # Woodgrain horizontal streak inside plank
            wrect(cv, x0 + 6, y0 + 4, 18, 1, shades[base_idx - 1])
            if (row + p) % 3 == 0:
                wrect(cv, x0 + 12, y0 + 5, 10, 1, shades[1])
            # Horizontal plank seam (soft step: shades[1] then shades[0] groove)
            wrect(cv, x0, y0 + 7, 32, 1, shades[0 if row % 2 == 0 else 1])
            # Vertical butt-joint + dowel nails
            wrect(cv, x0, y0, 1, 8, shades[0])
            wpx(cv, x0 + 2, y0 + 2, shades[1])
            wpx(cv, x0 + 2, y0 + 5, shades[1])
    return cv


def build_ter_stagnant_canal() -> Canvas:
    """oz-ter-stagnant-canal: 오염된 검푸른 배수로 물 (ONLY navy[0..2], dL <= 14 -> 13.9 dL, blocked)."""
    cv = Canvas(4, 4, c("navy", 1))
    # Slow horizontal stagnant water troughs (navy[0]) and murky oil-slick ripples (navy[2])
    for y in range(64):
        band = (y // 4) % 4
        shift = ((y // 2) * 7) % 64
        for x in range(64):
            wx = (x + shift) % 64
            if band == 0 and (wx % 16) < 9:
                cv.px(x, y, c("navy", 0))
            elif band == 2 and (wx % 16) < 7:
                cv.px(x, y, c("navy", 2))
            elif ((wx // 4 + y // 3) % 7) == 0:
                cv.px(x, y, c("navy", 0))

    # Crisp horizontal ripple highlights (navy[2] buffered by navy[1] so 0 and 2 rarely touch)
    ripples = [
        (6, 6, 12), (34, 8, 10), (18, 22, 14), (48, 24, 11),
        (8, 38, 13), (38, 40, 12), (22, 54, 15), (50, 58, 10),
    ]
    for rx, ry, rw in ripples:
        wrect(cv, rx - 1, ry - 1, rw + 2, 3, c("navy", 1))
        wrect(cv, rx, ry, rw, 1, c("navy", 2))
    return cv


# ===========================================================================
# PART B — 8 K-Occult & Zombie Quarantine Flagship Buildings & Structures
# ===========================================================================


def build_bld_abandoned_hospital() -> Canvas:
    """oz-bld-abandoned-hospital (9x9 = 144x144): 세광병원 — 판자 못질 창문·붉은 부적·옥상 물탱크·깨진 응급실."""
    cv = Canvas(9, 9)
    # Contact shadow at base & right
    cv.rect(8, 138, 140, 143, c("asphalt", 0))
    cv.rect(136, 20, 141, 141, c("asphalt", 0))

    # --- 3/4 Recessed Rooftop (y=12..45) ---
    cv.outline_box(6, 12, 137, 46, c("pavement", 2), c("concrete", 0), hi=c("concrete", 5), sh=c("concrete", 1))
    # Parapet side walls (3px thick)
    cv.rect(6, 12, 10, 45, c("concrete", 4))
    cv.vline(6, 12, 45, c("concrete", 0))
    cv.rect(133, 12, 137, 45, c("concrete", 3))
    cv.vline(136, 12, 45, c("concrete", 0))
    # Front parapet cornice & grime lip
    cv.rect(5, 42, 138, 46, c("concrete", 4))
    cv.hline(5, 138, 42, c("concrete", 6))
    cv.hline(5, 138, 45, c("concrete", 0))

    # Weathered gravel & moss/rust stains on roof deck
    for ry in range(16, 41, 3):
        for rx in range(12, 131, 5):
            if (rx * 7 + ry * 3) % 5 == 0:
                cv.rect(rx, ry, rx + 3, ry + 2, c("pavement", 1))
            elif (rx + ry) % 9 == 0:
                cv.rect(rx, ry, rx + 2, ry + 2, c("moss", 2))
    # Eerie dark blood/rust drag mark on roof
    cv.rect(44, 28, 56, 31, c("aka", 1))
    cv.rect(48, 30, 53, 33, c("red", 1))

    # Rooftop Staircase Penthouse (left: x=13..39, y=3..29)
    cv.rect(15, 10, 42, 31, c("pavement", 0))  # roof shadow
    cv.outline_box(13, 4, 39, 29, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5))
    cv.outline_box(12, 3, 40, 9, c("concrete", 4), c("concrete", 0), hi=c("concrete", 6))
    # Rusted steel bulkhead door + vents
    cv.outline_box(27, 13, 35, 28, c("steel", 2), c("steel", 0))
    cv.px(33, 20, c("aka", 4))
    for vy in (13, 16, 19):
        cv.hline(16, 24, vy, c("concrete", 1))

    # Twin Rooftop HVAC Exhaust Units (center: x=50..88, y=14..29)
    for hx in (50, 70):
        cv.rect(hx + 2, 16, hx + 18, 31, c("pavement", 0))
        cv.outline_box(hx, 14, hx + 16, 29, c("steel", 4), c("steel", 1), hi=c("steel", 6))
        cv.ellipse_fill(hx + 7, 21, 4, 4, c("steel", 1))
        cv.hline(hx + 4, hx + 11, 21, c("steel", 4))
        cv.vline(hx + 7, 18, 25, c("steel", 4))
        cv.px(hx + 13, 17, c("red", 3))
    cv.outline_box(52, 32, 84, 37, c("steel", 3), c("steel", 1), hi=c("steel", 5))

    # Iconic Korean Blue/Teal Cylindrical Rooftop Water Tank (right: x=96..126, y=4..34)
    cv.rect(98, 26, 129, 36, c("pavement", 0))
    # Steel legs
    for lx in (99, 110, 121):
        cv.rect(lx, 27, lx + 3, 35, c("steel", 1))
    # Tank body cylinder
    cv.rect(97, 9, 125, 29, c("teal", 2))
    cv.rect(99, 9, 108, 29, c("teal", 3))
    cv.rect(101, 9, 105, 29, c("teal", 4))
    cv.rect(118, 9, 125, 29, c("teal", 1))
    cv.vline(97, 9, 29, c("teal", 0))
    cv.vline(124, 9, 29, c("teal", 0))
    # Rib bands
    for by in (15, 22, 28):
        cv.hline(97, 125, by, c("teal", 1))
    # Top dome ellipse + manhole cap
    cv.ellipse_fill(111, 9, 14, 4, c("teal", 3))
    cv.ellipse_fill(109, 8, 9, 2.5, c("teal", 4))
    cv.outline_box(108, 4, 115, 8, c("teal", 2), c("teal", 0), hi=c("teal", 4))
    # Steel inspection ladder + feed pipe
    for ly in range(9, 34, 3):
        cv.hline(112, 116, ly, c("steel", 5))
    cv.vline(112, 9, 34, c("steel", 2))
    cv.vline(115, 9, 34, c("steel", 2))

    # --- Main Hospital Facade (y=46..139) ---
    cv.outline_box(6, 46, 137, 140, c("coolwhite", 2), c("concrete", 0))
    # Tile grid courses & vertical concrete pilasters
    for wy in range(50, 95, 6):
        cv.hline(7, 136, wy, c("coolwhite", 1))
    for px0 in (6, 38, 70, 102, 132):
        cv.rect(px0, 46, px0 + 5, 95, c("concrete", 3))
        cv.vline(px0 + 1, 46, 95, c("concrete", 4))
    # Floor ledge between 3F and 2F
    cv.rect(6, 69, 137, 72, c("concrete", 3))
    cv.hline(6, 137, 69, c("concrete", 5))

    # 3F & 2F Hospital Windows (4 bays x 2 floors: broken glass + nailed planks + red/yellow talismans)
    bays = [13, 45, 77, 109]
    for floor_i, wy0 in enumerate((50, 74)):
        for b_i, wx0 in enumerate(bays):
            cv.outline_box(wx0, wy0, wx0 + 22, wy0 + 16, c("glass", 0), c("steel", 1))
            # Center mullion
            cv.vline(wx0 + 11, wy0 + 1, wy0 + 15, c("steel", 3))
            cv.hline(wx0 + 1, wx0 + 21, wy0 + 15, c("concrete", 4))  # sill
            # Grime drip below sill
            cv.vline(wx0 + 4, wy0 + 16, wy0 + 19, c("concrete", 2))
            # Jagged broken glass shards around window edges
            for gx in (wx0 + 2, wx0 + 3, wx0 + 8, wx0 + 13, wx0 + 18):
                cv.px(gx, wy0 + 2, c("glass", 3))
                cv.px(gx, wy0 + 3, c("glass", 2))
            if (floor_i + b_i) % 2 == 0:
                # Eerie red emergency glow / blood smear inside dark ward
                cv.rect(wx0 + 13, wy0 + 8, wx0 + 18, wy0 + 13, c("red", 1))
                cv.px(wx0 + 15, wy0 + 9, c("red", 3))
            # Nailed wooden barricade planks across window
            for py_off, tilt in ((4, 1), (10, -1)):
                for dx in range(20):
                    py = wy0 + py_off + (dx * tilt) // 7
                    cv.hline(wx0 + 1 + dx, wx0 + 2 + dx, py, c("cedar", 4))
                    cv.hline(wx0 + 1 + dx, wx0 + 2 + dx, py + 1, c("cedar", 2))
                cv.px(wx0 + 2, wy0 + py_off, c("kuro", 1))
                cv.px(wx0 + 19, wy0 + py_off + (2 if tilt > 0 else -2), c("kuro", 1))
            # Red & yellow occult talismans (붉은 부적 / 노란 부적) sealing the ward windows!
            if (floor_i, b_i) in ((0, 1), (0, 3), (1, 0), (1, 2)):
                # Crimson blood-talisman strip
                tx, ty = wx0 + 9, wy0 + 5
                cv.rect(tx, ty, tx + 4, ty + 8, c("red", 3))
                cv.vline(tx + 1, ty + 1, ty + 7, c("yellow", 4))
                cv.px(tx + 2, ty + 3, c("yellow", 5))
            else:
                draw_talisman(cv, wx0 + 15, wy0 + 5, 3, 7)

    # Extra red talisman cluster on central pilaster
    for ty in (54, 62, 78):
        cv.rect(71, ty, 74, ty + 6, c("red", 3))
        cv.px(72, ty + 2, c("yellow", 4))
        cv.px(72, ty + 4, c("yellow", 4))

    # --- Bold Hospital Fascia Signboard (`세광병원`, y=93..109, 16px tall) ---
    cv.outline_box(8, 93, 135, 109, c("teal", 0), c("steel", 0), hi=c("steel", 4), sh=c("teal", 1))
    cv.rect(10, 95, 133, 107, c("navy", 0))
    # White badge + Red Cross `[+]` on left (x=15..29, y=96..106)
    cv.outline_box(15, 96, 27, 106, c("white", 5), c("steel", 2))
    cv.rect(20, 97, 22, 105, c("red", 3))
    cv.rect(17, 100, 25, 102, c("red", 3))
    # Crisp 9x10 Hangul: 세광병원 (4 chars * 9 + 3 * 3 = 45px wide -> x=42..87)
    draw_hangul(cv, 38, 96, "세광병원", c("white", 6), sh=c("teal", 2), spacing=3)
    # Cracked/bloodied sign corner on right + hanging broken wire
    cv.rect(116, 96, 128, 105, c("kuro", 1))
    cv.vline(116, 95, 104, c("steel", 3))
    cv.rect(120, 99, 125, 104, c("red", 2))
    cv.vline(123, 108, 114, c("kuro", 1))

    # --- 1F Shattered Emergency Entrance & Quarantined Lobby (y=109..140) ---
    cv.rect(7, 109, 136, 139, c("concrete", 2))
    # Side boarded ground-floor windows
    for sx in (12, 104):
        cv.outline_box(sx, 114, sx + 24, 132, c("glass", 0), c("steel", 1))
        cv.rect(sx + 2, 117, sx + 22, 121, c("cedar", 3))
        cv.rect(sx + 2, 124, sx + 22, 128, c("cedar", 4))
        draw_talisman(cv, sx + 10, 118, 3, 7)
        draw_talisman(cv, sx + 15, 119, 3, 7, tilted=True)

    # Center Emergency Room Canopy & Broken Sliding Doors (x=42..98, y=110..139)
    cv.outline_box(40, 110, 100, 116, c("red", 2), c("red", 0), hi=c("red", 4))
    # Mini red-cross bars on ER canopy
    for mx in (46, 90):
        cv.rect(mx, 111, mx + 5, 115, c("white", 5))
        cv.px(mx + 2, 112, c("red", 3))
        cv.px(mx + 2, 113, c("red", 3))
    cv.hline(56, 84, 112, c("white", 6))
    cv.hline(58, 82, 114, c("yellow", 4))

    # ER double sliding door frame (half-open & shattered!)
    cv.outline_box(43, 116, 97, 138, c("ink", 0), c("steel", 2))
    cv.vline(70, 116, 138, c("steel", 4))
    # Left pane: cracked glass + nailed cross-plank + red talismans
    cv.rect(45, 118, 62, 136, c("glass", 1))
    cv.hline(47, 56, 121, c("glass", 4))
    cv.vline(51, 120, 128, c("glass", 3))
    for dx in range(18):
        cv.rect(45 + dx, 122 + dx // 3, 47 + dx, 125 + dx // 3, c("cedar", 3))
    cv.rect(53, 120, 56, 127, c("red", 3))
    cv.px(54, 122, c("yellow", 4))
    # Center-right gaping dark breach + overturned white hospital stretcher inside
    cv.rect(63, 118, 86, 137, c("ink", 0))
    cv.rect(66, 128, 80, 132, c("coolwhite", 3))
    cv.rect(68, 129, 75, 131, c("red", 2))  # bloodstained sheet
    cv.vline(67, 132, 136, c("steel", 4))
    cv.vline(78, 132, 136, c("steel", 4))
    # Right glass remnants
    cv.rect(86, 118, 95, 126, c("glass", 2))
    cv.rect(89, 126, 95, 134, c("glass", 1))

    # Concrete entrance steps + dark blood smear leading out
    cv.outline_box(38, 136, 102, 141, c("concrete", 3), c("concrete", 0), hi=c("concrete", 5))
    cv.rect(65, 135, 74, 139, c("red", 1))
    cv.rect(68, 138, 76, 141, c("aka", 1))
    return cv


def build_bld_shaman_shrine() -> Canvas:
    """oz-bld-shaman-shrine (6x6 = 96x96): 만장 오색 깃발·붉은 등롱·기와 점집(`천지신당` 한글 현판·장독대)."""
    cv = Canvas(6, 6)
    cv.rect(8, 90, 92, 95, c("asphalt", 0))

    # --- Curved Korean Giwa Tiled Roof (x=10..90, y=10..42) ---
    # Stepped curved roof silhouette (narrower at ridge, flared eave tips!)
    for ry in range(11, 41):
        t = (ry - 11) / 29.0
        flare = int((t ** 1.5) * 8)
        lx = 16 - flare
        rx = 84 + flare
        cv.hline(lx, rx, ry, c("kawara", 2))

    # Vertical giwa tile ribs (su-giwa & am-giwa courses)
    for ry in range(14, 39):
        t = (ry - 11) / 29.0
        flare = int((t ** 1.5) * 8)
        lx, rx = 17 - flare, 83 + flare
        for gx in range(lx, rx):
            col_mod = (gx - 50) % 5
            row_mod = (ry - 14) % 4
            if col_mod == 0:
                # Raised round su-giwa ridge
                shade = 5 if ry < 24 else 4
                cv.px(gx, ry, c("kawara", shade if row_mod != 3 else 2))
            elif row_mod == 3:
                cv.px(gx, ry, c("kawara", 1))
            else:
                cv.px(gx, ry, c("kawara", 3 if ry < 26 else 2))

    # Main top ridge (용마루) & upturned corner finials (망와)
    cv.outline_box(15, 9, 85, 14, c("kawara", 4), c("kawara", 0), hi=c("kawara", 6))
    for mx in range(20, 82, 6):
        cv.vline(mx, 10, 13, c("kawara", 2))
    # Upturned eave horns left & right
    cv.outline_box(13, 6, 19, 13, c("kawara", 4), c("kawara", 0), hi=c("kawara", 6))
    cv.outline_box(81, 6, 87, 13, c("kawara", 4), c("kawara", 0), hi=c("kawara", 6))
    # Moss patches on aged giwa
    for mx, my in ((28, 22), (66, 26), (58, 19)):
        cv.rect(mx, my, mx + 5, my + 2, c("moss", 3))
        cv.px(mx + 1, my, c("moss", 4))

    # Front eave drip-edge (막새기와) & wooden rafters (서까래)
    cv.hline(8, 92, 39, c("kawara", 0))
    cv.hline(8, 92, 40, c("kawara", 5))
    cv.rect(10, 41, 90, 44, c("darkwood", 1))
    for sx in range(12, 89, 4):
        cv.rect(sx, 41, sx + 2, 43, c("wood", 5))
    # Dancheong green-red-gold eave beam
    cv.hline(13, 87, 44, c("midori", 4))
    cv.hline(13, 87, 45, c("red", 3))

    # --- Tall Bamboo Pole & Five-Color Shaman Flags (오색 만장기, left x=2..17, y=1..88) ---
    cv.vline(5, 2, 88, c("straw", 4))
    cv.vline(6, 2, 88, c("straw", 2))
    for knot_y in range(8, 86, 10):
        cv.hline(5, 7, knot_y, c("wood", 2))
    # Brass trident/bell finial at pole tip
    cv.rect(4, 1, 8, 3, c("yellow", 4))
    cv.px(6, 0, c("yellow", 5))
    # 5 fluttering shamanic cloth flags: white, blue, yellow, red, green
    flag_specs = [
        (5, c("white", 5), c("white", 3)),
        (14, c("blue", 4), c("blue", 2)),
        (23, c("yellow", 4), c("yellow", 2)),
        (32, c("red", 4), c("red", 2)),
        (41, c("green", 4), c("green", 2)),
    ]
    for fy, fhi, fsh in flag_specs:
        cv.rect(7, fy, 17, fy + 6, fhi)
        cv.rect(13, fy + 1, 19, fy + 7, fsh)
        cv.hline(7, 17, fy + 6, c("ink", 0))
        # Vertical talisman stripe on flag
        cv.vline(10, fy + 1, fy + 5, c("red", 3) if fhi != c("red", 4) else c("yellow", 4))

    # --- Shrine Walls & Stone Terrace (x=14..86, y=46..91) ---
    cv.outline_box(14, 46, 86, 87, c("cream", 4), c("darkwood", 1))
    # Timber pillars
    for px0 in (14, 32, 66, 82):
        cv.rect(px0, 46, px0 + 4, 86, c("wood", 2))
        cv.vline(px0 + 1, 46, 86, c("wood", 3))

    # --- Ornate Signboard Plaque (`천지신당`, x=24..76, y=45..59, 14px tall) ---
    cv.outline_box(23, 45, 77, 59, c("darkwood", 1), c("wood", 4), hi=c("yellow", 3), sh=c("darkwood", 0))
    cv.rect(25, 47, 75, 57, c("darkwood", 0))
    # Crisp 9x10 Hangul: 천지신당 (4*9 + 3*2 = 42px -> x=29..71)
    draw_hangul(cv, 29, 47, "천지신당", c("yellow", 5), sh=c("red", 2), spacing=2)

    # --- Glowing Red Shaman Lanterns (卍 / 태극 등롱) left & right ---
    for lx in (19, 71):
        cv.vline(lx + 4, 45, 58, c("darkwood", 1))
        cv.outline_box(lx + 2, 57, lx + 7, 59, c("darkwood", 1), c("darkwood", 0))
        cv.ellipse_fill(lx + 4, 64, 4.5, 5.5, c("red", 3))
        cv.ellipse_fill(lx + 4, 64, 3.0, 4.0, c("red", 4))
        # Bright golden core + crisp 卍 / taegeuk pixel motif
        cv.rect(lx + 3, 62, lx + 6, 67, c("yellow", 4))
        if lx < 50:
            # 卍 mark in red/darkwood
            cv.px(lx + 4, 64, c("red", 2))
            cv.px(lx + 3, 63, c("red", 2))
            cv.px(lx + 5, 65, c("red", 2))
        else:
            # 태극 red/blue swirl
            cv.rect(lx + 3, 62, lx + 6, 64, c("red", 3))
            cv.rect(lx + 3, 64, lx + 6, 66, c("blue", 3))
        cv.outline_box(lx + 2, 69, lx + 7, 71, c("darkwood", 1), c("darkwood", 0))
        cv.vline(lx + 4, 71, 74, c("yellow", 4))

    # --- Center Lattice Doors with Candlelight Glow & Geumjul ---
    cv.outline_box(36, 61, 64, 86, c("orange", 4), c("wood", 1))
    cv.rect(38, 63, 62, 84, c("yellow", 4))
    # Shrine altar candle glow silhouette inside
    cv.rect(46, 74, 54, 84, c("red", 2))
    cv.px(48, 71, c("yellow", 5))
    cv.px(52, 71, c("yellow", 5))
    # Wooden changhoji lattice grid + center door split
    cv.vline(49, 61, 86, c("wood", 1))
    cv.vline(50, 61, 86, c("wood", 2))
    for gx in range(40, 62, 4):
        cv.vline(gx, 62, 85, c("wood", 3))
    for gy in range(65, 85, 4):
        cv.hline(37, 63, gy, c("wood", 3))
    # Sacred straw rope (금줄) + talismans draped across lintel
    for dx in range(28):
        ry = 61 + (1 if 6 < dx < 22 else 0)
        cv.px(36 + dx, ry, c("straw", 4 if dx % 2 == 0 else 2))
        if dx in (5, 11, 17, 23):
            cv.vline(36 + dx, ry + 1, ry + 5, c("white", 5))
    draw_talisman(cv, 33, 68, 3, 6)
    draw_talisman(cv, 66, 68, 3, 6)

    # --- Stone Foundation, Center Steps & Right Jangdokdae (장독대 옹기 항아리) ---
    cv.outline_box(12, 85, 88, 92, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.outline_box(40, 86, 60, 93, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    cv.hline(41, 59, 89, c("stone", 2))

    # Jangdokdae raised stone platform + 3 glazed dark Onggi jars on right (x=68..91, y=75..91)
    cv.outline_box(68, 83, 92, 91, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    jars = [(70, 75, 4, 5), (78, 73, 5, 6), (86, 76, 3.5, 4.5)]
    for jx, jy, jrx, jry in jars:
        cv.ellipse_fill(jx + 2, jy + 5, jrx, jry, c("darkwood", 2))
        cv.ellipse_fill(jx + 1, jy + 4, jrx - 1, jry - 1, c("cha", 3))
        cv.rect(jx, jy + 2, jx + 2, jy + 5, c("cha", 5))  # shiny glaze highlight
        # Lid
        cv.outline_box(int(jx - jrx + 2), jy - 1, int(jx + jrx + 3), jy + 2, c("darkwood", 3), c("darkwood", 0), hi=c("cha", 5))
    return cv


def build_bld_looted_mart() -> Canvas:
    """oz-bld-looted-mart (7x6 = 112x96): 반쯤 내려온 셔터·깨진 유리·`우리마트` 한글 간판·엎어진 카트."""
    cv = Canvas(7, 6)
    cv.rect(6, 90, 108, 95, c("asphalt", 0))

    # --- 3/4 Commercial Flat Roof (x=5..106, y=6..31) ---
    cv.outline_box(5, 6, 106, 32, c("asphalt", 3), c("asphalt", 0), hi=c("concrete", 5))
    # Tar-paper seam grid & weathered gravel flecks on 3/4 roof deck
    for tx in (38, 62):
        cv.vline(tx, 8, 28, c("asphalt", 2))
    cv.hline(9, 102, 18, c("asphalt", 2))
    for ry in range(9, 27, 3):
        for rx in range(11, 100, 6):
            if (rx * 5 + ry * 3) % 4 == 0:
                cv.rect(rx, ry, rx + 3, ry + 2, c("asphalt", 2))
            elif (rx + ry) % 11 == 0:
                cv.rect(rx, ry, rx + 2, ry + 2, c("moss", 2))
    cv.rect(5, 6, 9, 31, c("concrete", 4))
    cv.rect(102, 6, 106, 31, c("concrete", 3))
    cv.rect(4, 28, 107, 32, c("concrete", 4))
    cv.hline(4, 107, 28, c("concrete", 6))
    cv.hline(4, 107, 31, c("concrete", 0))

    # Rooftop small storage box (left) & twin refrigeration condenser units (right)
    cv.rect(12, 8, 32, 23, c("asphalt", 1))
    cv.outline_box(10, 3, 30, 21, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    cv.outline_box(20, 9, 27, 20, c("steel", 2), c("steel", 0))
    for cx0 in (64, 82):
        cv.rect(cx0 + 2, 11, cx0 + 16, 24, c("asphalt", 1))
        cv.outline_box(cx0, 9, cx0 + 14, 22, c("white", 4), c("steel", 1), hi=c("white", 6))
        cv.ellipse_fill(cx0 + 6, 15, 4, 4, c("steel", 1))
        cv.hline(cx0 + 3, cx0 + 10, 15, c("steel", 4))
        cv.px(cx0 + 11, 12, c("green", 3))

    # --- 2F Upper Transom Windows & Torn Sale Banners (y=32..43) ---
    cv.outline_box(5, 32, 106, 91, c("cream", 4), c("concrete", 0))
    for wx in (10, 42, 74):
        cv.outline_box(wx, 34, wx + 26, 42, c("glass", 1), c("steel", 1))
        cv.vline(wx + 13, 35, 41, c("steel", 3))
        # Yellow/red discount flyer taped inside
        cv.rect(wx + 3, 36, wx + 9, 40, c("yellow", 4))
        cv.rect(wx + 16, 36, wx + 22, 40, c("red", 3))

    # --- Iconic Korean Neighborhood Supermarket Fascia (`우리마트`, y=43..59, 16px tall) ---
    cv.outline_box(4, 43, 107, 59, c("green", 2), c("green", 0), hi=c("yellow", 4), sh=c("yellow", 3))
    cv.rect(6, 45, 105, 57, c("green", 1))
    # Red/yellow mart cart/basket emblem on left (x=11..24, y=46..56)
    cv.outline_box(11, 46, 23, 56, c("yellow", 4), c("orange", 2))
    cv.rect(14, 49, 20, 53, c("red", 3))
    cv.hline(13, 21, 49, c("red", 4))
    cv.px(15, 54, c("kuro", 1))
    cv.px(19, 54, c("kuro", 1))
    # Crisp 9x10 Hangul: 우리마트 (4*9 + 3*3 = 45px -> x=32..77)
    draw_hangul(cv, 32, 46, "우리마트", c("white", 6), sh=c("green", 0), spacing=3)
    # Right sub-badge (24시 / cracked dark corner)
    cv.outline_box(85, 47, 101, 55, c("yellow", 4), c("orange", 2))
    cv.rect(88, 49, 98, 53, c("red", 3))
    # Diagonal crack/scorch scar across right sign
    for d in range(8):
        cv.px(92 + d, 45 + d, c("kuro", 1))

    # Striped green-white store awning (y=59..64) — torn on right!
    for ax in range(4, 107):
        stripe = c("green", 3) if ((ax // 5) % 2 == 0) else c("white", 5)
        end_y = 64 if ax < 84 or (ax % 7 < 4) else 62
        cv.vline(ax, 59, end_y, stripe)
    cv.hline(4, 107, 59, c("green", 1))

    # --- 1F Looted Storefront (y=64..91) ---
    # Left Bay (x=9..52): Half-pulled corrugated steel shutter (반쯤 내려온 셔터, crooked!)
    cv.outline_box(9, 64, 52, 89, c("ink", 0), c("steel", 1))
    # Dark ransacked interior shelves & toppled boxes visible below shutter
    cv.rect(12, 78, 49, 88, c("darkwood", 1))
    cv.rect(15, 81, 24, 86, c("cedar", 3))
    cv.rect(32, 83, 41, 88, c("orange", 3))
    # Corrugated steel shutter (jammed crookedly from y=65 down to y=77..81)
    for sx in range(10, 51):
        bot_y = 77 + ((sx - 10) // 10)
        for sy in range(65, bot_y):
            rib = c("steel", 4 if (sy % 3 == 0) else (2 if sy % 3 == 2 else 3))
            cv.px(sx, sy, rib)
        cv.px(sx, bot_y, c("steel", 1))
    # Red graffiti / warning spray X on shutter
    for d in range(9):
        cv.px(24 + d, 67 + d, c("red", 3))
        cv.px(32 - d, 67 + d, c("red", 3))

    # Right Bay (x=56..101): Shattered plate-glass window & looted shelves
    cv.outline_box(56, 64, 101, 89, c("ink", 0), c("steel", 2))
    cv.vline(78, 64, 89, c("steel", 3))
    # Empty ransacked shelving inside
    for sy in (71, 77, 83):
        cv.hline(59, 98, sy, c("steel", 2))
    cv.rect(62, 68, 66, 71, c("blue", 3))
    cv.rect(84, 74, 89, 77, c("yellow", 3))
    # Jagged cyan/blue glass shards clinging to top/sides/bottom of broken frame
    for gx in range(57, 100):
        if gx == 78:
            continue
        top_len = 2 + ((gx * 5) % 5)
        cv.vline(gx, 65, 65 + top_len, c("glass", 4 if gx % 3 == 0 else 2))
        if gx % 4 in (0, 1):
            bot_len = 1 + (gx % 3)
            cv.vline(gx, 88 - bot_len, 88, c("glass", 5 if gx % 2 == 0 else 3))

    # Sidewalk Apron + Spilled Produce Crates + Overturned Shopping Cart!
    cv.rect(5, 88, 106, 92, c("concrete", 3))
    # Spilled orange/green produce crates on left-front
    cv.outline_box(8, 83, 20, 92, c("orange", 3), c("orange", 1), hi=c("orange", 5))
    cv.outline_box(19, 85, 29, 93, c("green", 3), c("green", 1), hi=c("green", 4))
    cv.px(29, 91, c("orange", 4))
    cv.px(32, 92, c("red", 4))

    # Overturned Metal Shopping Cart (엎어진 카트, x=64..88, y=80..94)
    cv.rect(65, 91, 88, 95, c("asphalt", 0))
    # Wire basket lying on its side (x=68..85, y=81..92)
    cv.outline_box(68, 81, 85, 92, c("steel", 2), c("steel", 5))
    for wx in range(70, 84, 3):
        cv.vline(wx, 82, 91, c("steel", 5))
    for wy in (84, 87, 90):
        cv.hline(69, 84, wy, c("steel", 4))
    # Red push-handle bar on left + caster wheels sticking out on right
    cv.vline(66, 82, 91, c("red", 4))
    cv.hline(66, 69, 83, c("steel", 4))
    cv.hline(66, 69, 89, c("steel", 4))
    cv.rect(85, 82, 88, 85, c("kuro", 1))
    cv.px(86, 83, c("steel", 4))
    cv.rect(85, 89, 88, 92, c("kuro", 1))
    cv.px(86, 90, c("steel", 4))
    return cv


def build_bld_old_redbrick_villa() -> Canvas:
    """oz-bld-old-redbrick-villa (6x7 = 96x112): 계량기·방범창·옥상 녹색 방수층·빨래줄·노란 부적 봉인 다세대 적벽돌 빌라."""
    cv = Canvas(6, 7)
    cv.rect(7, 106, 91, 111, c("asphalt", 0))
    cv.rect(88, 14, 92, 108, c("asphalt", 0))

    # --- 3/4 Korean Green Urethane Waterproof Rooftop (옥상 녹색 방수층, x=6..89, y=8..36) ---
    cv.outline_box(6, 8, 89, 37, c("green", 2), c("brick", 0))
    # Brick parapet walls (left, back, right, front)
    cv.rect(6, 8, 10, 35, c("brick", 3))
    cv.rect(85, 8, 89, 35, c("brick", 2))
    cv.rect(6, 8, 89, 11, c("brick", 3))
    cv.hline(6, 89, 8, c("concrete", 5))
    # Green urethane floor texture (midori/green subtle wear patches)
    cv.rect(10, 11, 85, 34, c("midori", 4))
    for gy in range(13, 33, 4):
        for gx in range(12, 83, 7):
            if (gx + gy) % 3 == 0:
                cv.rect(gx, gy, gx + 4, gy + 2, c("green", 3))
            elif (gx * 3 + gy) % 5 == 0:
                cv.rect(gx, gy, gx + 3, gy + 2, c("midori", 3))
    # Front brick parapet + concrete coping slab
    cv.brick_course(6, 32, 89, 37, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=3, brick_w=6)
    cv.hline(5, 90, 31, c("concrete", 5))
    cv.hline(5, 90, 37, c("brick", 0))

    # Left Rooftop Stair Penthouse (옥탑 계단실, x=11..33, y=2..24)
    cv.rect(13, 18, 36, 26, c("midori", 2))
    cv.brick_course(11, 5, 33, 24, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=4, brick_w=6)
    cv.outline_box(10, 2, 34, 6, c("concrete", 4), c("concrete", 0), hi=c("concrete", 6))
    cv.outline_box(22, 10, 29, 23, c("steel", 3), c("steel", 0), hi=c("steel", 5))

    # Right Rooftop Clothesline (빨래줄) & Red Kimchi Rubber Tub
    cv.vline(42, 9, 28, c("steel", 4))
    cv.vline(78, 9, 28, c("steel", 4))
    cv.hline(42, 79, 13, c("steel", 5))
    # Flapping shirts/towels on clothesline
    cv.rect(47, 14, 53, 22, c("white", 5))
    cv.rect(45, 14, 55, 17, c("white", 6))  # shirt sleeves
    cv.rect(58, 14, 63, 21, c("pink", 3))
    cv.rect(67, 14, 73, 23, c("blue", 4))
    # Red rubber tub (고무대야) on green roof
    cv.ellipse_fill(41, 28, 4, 2.5, c("red", 3))
    cv.ellipse_fill(41, 27, 3, 1.5, c("red", 1))

    # --- 3F / 2F / 1F Red-Brick Villa Facade (x=6..89, y=38..107) ---
    cv.brick_course(6, 38, 89, 106, ramp="brick", base_i=3, mortar_i=1, hi_i=4, row_h=4, brick_w=7)
    cv.vline(6, 38, 106, c("brick", 0))
    cv.vline(88, 38, 106, c("brick", 0))
    # Concrete floor slab bands
    for sy in (59, 81):
        cv.rect(6, sy, 89, sy + 3, c("concrete", 4))
        cv.hline(6, 89, sy, c("concrete", 5))

    # Vertical silver city-gas pipe running up left-center wall (x=36)
    cv.vline(36, 38, 104, c("steel", 4))
    cv.vline(37, 38, 104, c("steel", 2))

    # Helper for aluminum security-bar window (방범창)
    def draw_barred_window(wx: int, wy: int, ww: int = 22, wh: int = 15) -> None:
        cv.outline_box(wx, wy, wx + ww, wy + wh, c("glass", 0), c("concrete", 4))
        cv.vline(wx + ww // 2, wy + 1, wy + wh - 1, c("steel", 3))
        # Curtain glimmer inside
        cv.rect(wx + 2, wy + 2, wx + 7, wy + wh - 2, c("glass", 2))
        # Protruding silver aluminum security cage (방범창)
        cv.outline_box(wx - 1, wy + 1, wx + ww + 1, wy + wh, TRANSPARENT, c("steel", 5))
        for bx in range(wx + 2, wx + ww - 1, 3):
            cv.vline(bx, wy + 1, wy + wh - 1, c("steel", 5))
        cv.hline(wx, wx + ww, wy + wh // 2, c("steel", 4))
        cv.hline(wx - 1, wx + ww + 1, wy + wh, c("concrete", 3))

    # 3F left & right windows + 2F left window (normal barred windows)
    draw_barred_window(11, 42)
    draw_barred_window(60, 42)
    draw_barred_window(11, 64)

    # --- 2F Right Window: CURSED / SEALED WITH YELLOW TALISMANS (한 칸에 노란 부적 봉인!) ---
    cx0, cy0 = 60, 64
    cv.outline_box(cx0, cy0, cx0 + 22, cy0 + 15, c("ink", 0), c("darkwood", 1))
    # Boarded dark planks + ominous red eye/curse slit
    cv.rect(cx0 + 2, cy0 + 2, cx0 + 20, cy0 + 13, c("darkwood", 1))
    cv.hline(cx0 + 2, cx0 + 20, cy0 + 5, c("wood", 2))
    cv.hline(cx0 + 2, cx0 + 20, cy0 + 10, c("wood", 2))
    cv.rect(cx0 + 9, cy0 + 7, cx0 + 13, cy0 + 9, c("red", 3))
    # Ring of dense yellow occult talismans plastered all around & across the window!
    talisman_coords = [
        (cx0 - 2, cy0 - 1), (cx0 + 3, cy0 - 2), (cx0 + 9, cy0 - 2), (cx0 + 15, cy0 - 2), (cx0 + 20, cy0 - 1),
        (cx0 - 2, cy0 + 7), (cx0 + 4, cy0 + 4), (cx0 + 10, cy0 + 3), (cx0 + 15, cy0 + 5), (cx0 + 20, cy0 + 7),
        (cx0 + 2, cy0 + 10), (cx0 + 8, cy0 + 10), (cx0 + 14, cy0 + 10),
    ]
    for tx, ty in talisman_coords:
        draw_talisman(cv, tx, ty, 3, 6)
    # Dark soot/blood stain dripping under the sealed window
    cv.vline(cx0 + 11, cy0 + 15, cy0 + 20, c("aka", 0))
    cv.vline(cx0 + 12, cy0 + 15, cy0 + 18, c("red", 1))

    # --- 1F Wall: Electric/Gas Meter Boxes (계량기), Villa Entrance & Semi-Basement (반지하) ---
    # 4 silver electric meter boxes (x=10..33, y=85..93)
    for mx in (10, 16, 22, 28):
        cv.outline_box(mx, 85, mx + 5, 93, c("steel", 4), c("steel", 1), hi=c("steel", 6))
        cv.rect(mx + 1, 87, mx + 4, 89, c("glass", 3))
        cv.px(mx + 2, 90, c("red", 3))

    # Semi-basement barred low windows (반지하 방범창, y=97..105)
    for bx0 in (11, 62):
        cv.outline_box(bx0, 97, bx0 + 20, 105, c("ink", 0), c("concrete", 3))
        for gx in range(bx0 + 3, bx0 + 19, 3):
            cv.vline(gx, 98, 104, c("steel", 4))

    # Center Granite Arch Entrance & Stainless Intercom Door (x=38..58, y=83..107)
    cv.outline_box(38, 83, 58, 107, c("stone", 4), c("stone", 1), hi=c("stone", 6))
    cv.outline_box(41, 87, 55, 105, c("steel", 5), c("steel", 1))
    cv.vline(48, 87, 105, c("steel", 2))
    cv.rect(43, 89, 47, 98, c("glass", 2))
    cv.rect(49, 89, 53, 98, c("glass", 2))
    # Intercom keypad + villa unit number plate (`102동` / blue street address plate)
    cv.rect(39, 92, 41, 96, c("steel", 2))
    cv.rect(55, 85, 58, 89, c("blue", 3))
    cv.px(56, 86, c("white", 6))
    # Entrance granite steps
    cv.outline_box(36, 104, 60, 108, c("stone", 4), c("stone", 0), hi=c("stone", 6))
    return cv


def build_bld_military_checkpoint() -> Canvas:
    """oz-bld-military-checkpoint (7x5 = 112x80): 모래주머니 벙커·차단봉·`격리구역` 한글 표지판 군 방역 검문소."""
    cv = Canvas(7, 5)
    cv.rect(4, 73, 108, 78, c("asphalt", 0))

    # --- Left/Center Olive-Drab Guard Bunker & Recessed 3/4 Roof (x=5..63, y=7..64) ---
    # Radio whip antenna + rooftop tripod floodlight
    cv.vline(14, 1, 13, c("steel", 4))
    cv.px(14, 1, c("red", 4))
    cv.outline_box(46, 2, 55, 8, c("yellow", 5), c("steel", 1), hi=c("white", 6))
    cv.vline(50, 8, 13, c("steel", 3))

    # 3/4 Recessed Bunker Roof Deck (y=8..24) with corrugated steel & rooftop sandbags
    cv.outline_box(5, 8, 63, 24, c("steel", 3), c("moss", 0), hi=c("steel", 5))
    cv.rect(5, 8, 8, 22, c("moss", 3))
    cv.rect(60, 8, 63, 22, c("moss", 2))
    for rx in range(9, 59, 4):
        cv.vline(rx, 10, 21, c("steel", 2))
    # Mottled woodland camo netting draped over front roof lip (y=18..25)
    cv.rect(5, 20, 63, 24, c("moss", 3))
    cv.hline(5, 63, 20, c("moss", 4))
    cv.hline(5, 63, 23, c("moss", 0))
    for cx0, cy0 in ((9, 13), (22, 15), (35, 12), (28, 20), (48, 19)):
        cv.rect(cx0, cy0, cx0 + 7, cy0 + 4, c("foliage", 2))
        cv.rect(cx0 + 2, cy0 + 1, cx0 + 5, cy0 + 3, c("earth", 1))
    # Two rooftop sandbags weighing down camo net
    cv.outline_box(16, 10, 25, 14, c("straw", 3), c("straw", 0), hi=c("straw", 4))
    cv.outline_box(25, 10, 34, 14, c("straw", 3), c("straw", 0), hi=c("straw", 4))

    # Bunker Body (x=7..61, y=24..64)
    cv.outline_box(7, 24, 61, 64, c("moss", 2), c("moss", 0))
    for vx in range(11, 59, 6):
        cv.vline(vx, 39, 58, c("moss", 1))

    # --- High-Contrast Military Warning Fascia (`격리구역`, x=8..60, y=24..38, 14px tall) ---
    cv.outline_box(8, 24, 60, 38, c("kuro", 1), c("yellow", 4))
    # Diagonal yellow/black hazard ticks on top & bottom borders
    for hx in range(9, 59, 4):
        cv.hline(hx, hx + 2, 24, c("kuro", 0))
        cv.hline(hx, hx + 2, 37, c("kuro", 0))
    # Crisp 9x10 Hangul: 격리구역 (4*9 + 3*2 = 42px -> x=13..55)
    draw_hangul(cv, 13, 26, "격리구역", c("yellow", 5), sh=c("orange", 1), spacing=2)

    # Firing slit / armored observation window + olive steel door
    cv.outline_box(12, 41, 38, 51, c("glass", 1), c("steel", 1), hi=c("steel", 4))
    cv.hline(14, 36, 44, c("glass", 4))
    cv.vline(25, 42, 50, c("steel", 2))
    cv.outline_box(42, 40, 56, 60, c("moss", 3), c("moss", 0), hi=c("moss", 4))
    cv.px(44, 50, c("steel", 5))

    # --- Curved 3/4 Stacked Sandbag Barricade (모래주머니 벙커, x=4..64, y=55..75) ---
    for row in range(4):
        sy = 56 + row * 4
        stag = 4 if (row % 2 == 1) else 0
        for bx in range(4 + stag, 60, 9):
            cv.outline_box(bx, sy, bx + 9, sy + 5, c("straw", 3), c("straw", 0), hi=c("straw", 4))
            cv.px(bx + 4, sy + 2, c("straw", 2))

    # --- Right Inspection Lane: Boom Barrier Gate (차단봉), Biohazard Drum & Cones (x=62..109) ---
    # Heavy yellow-and-black striped gate pedestal (x=62..72, y=46..72)
    cv.outline_box(62, 46, 72, 72, c("yellow", 4), c("kuro", 0), hi=c("yellow", 5))
    for hy in range(50, 70, 5):
        cv.rect(63, hy, 71, hy + 2, c("kuro", 1))
    # Red blinking beacon on pedestal top
    cv.outline_box(65, 42, 69, 46, c("red", 4), c("red", 1), hi=c("red", 5))

    # Horizontal Red-White Boom Barrier Arm (차단봉, x=68..108, y=52..57)
    cv.outline_box(68, 52, 108, 57, c("white", 6), c("steel", 0))
    for sx in range(70, 106, 6):
        cv.rect(sx, 53, sx + 3, 56, c("red", 3))
    # End support rest post on far right
    cv.outline_box(102, 56, 106, 72, c("yellow", 3), c("kuro", 0))
    # Hanging STOP / Biohazard warning sign under boom arm
    cv.outline_box(83, 57, 93, 65, c("yellow", 4), c("kuro", 1))
    cv.rect(86, 59, 90, 63, c("kuro", 1))
    cv.px(88, 61, c("yellow", 5))

    # Yellow biohazard steel drum + orange traffic cones
    cv.ellipse_fill(77, 67, 5, 6, c("yellow", 3))
    cv.rect(72, 61, 82, 72, c("yellow", 3))
    cv.vline(72, 61, 72, c("yellow", 1))
    cv.vline(81, 61, 72, c("yellow", 1))
    cv.hline(72, 82, 65, c("kuro", 1))
    cv.ellipse_fill(77, 61, 5, 2, c("yellow", 4))
    cv.rect(75, 67, 79, 70, c("red", 3))

    for cx0, cy0 in ((90, 66), (98, 68)):
        cv.rect(cx0 - 1, cy0 + 6, cx0 + 6, cy0 + 8, c("kuro", 1))
        cv.rect(cx0, cy0 + 3, cx0 + 5, cy0 + 6, c("orange", 3))
        cv.rect(cx0 + 1, cy0 + 2, cx0 + 4, cy0 + 3, c("white", 6))
        cv.rect(cx0 + 1, cy0, cx0 + 4, cy0 + 2, c("orange", 4))
    return cv


def build_bld_subway_shelter_entrance() -> Canvas:
    """oz-bld-subway-shelter-entrance (5x5 = 80x80): 모래주머니·발전기·지하철 계단 캐노피(`대피소` 한글 표지)."""
    cv = Canvas(5, 5)
    cv.rect(6, 72, 76, 77, c("asphalt", 0))

    # --- 3/4 Subway Glass & Dark-Steel Canopy Roof (x=10..68, y=5..26) ---
    cv.outline_box(10, 5, 68, 26, c("steel", 2), c("steel", 0), hi=c("steel", 5))
    # 4 blue-tinted skylight glass bays on 3/4 canopy roof
    for gx in (13, 27, 41, 55):
        cv.outline_box(gx, 8, gx + 11, 23, c("glass", 2), c("steel", 1))
        # Diagonal glass reflection
        for d in range(7):
            cv.px(gx + 2 + d, 10 + d, c("glass", 5))
            cv.px(gx + 3 + d, 10 + d, c("glass", 4))
    # Cracked skylight & grime on 3rd bay
    cv.vline(46, 9, 20, c("kuro", 1))

    # --- Front Civil-Defense Shelter Signboard (`대피소`, x=10..68, y=25..39, 14px tall) ---
    cv.outline_box(9, 25, 69, 39, c("blue", 1), c("steel", 0), hi=c("steel", 5), sh=c("navy", 0))
    cv.rect(11, 27, 67, 37, c("navy", 1))
    # Korean Civil Defense / Shelter yellow-blue triangle-in-circle badge (민방위 대피소 표지)
    cv.ellipse_fill(18, 32, 4.5, 4.5, c("yellow", 4))
    cv.rect(16, 31, 21, 34, c("blue", 2))
    cv.px(18, 29, c("blue", 2))
    cv.hline(17, 20, 30, c("blue", 2))
    # Crisp 9x10 Hangul: 대피소 (3*9 + 2*2 = 31px -> x=28..59)
    draw_hangul(cv, 28, 27, "대피소", c("white", 6), sh=c("navy", 0), spacing=2)

    # --- Descending Subway Stairwell & Side Glass Walls (x=12..66, y=39..70) ---
    cv.outline_box(12, 39, 66, 68, c("concrete", 1), c("steel", 0))
    # Left & right canopy support pillars
    cv.rect(12, 39, 17, 68, c("steel", 3))
    cv.vline(13, 39, 68, c("steel", 5))
    cv.rect(61, 39, 66, 68, c("steel", 3))
    cv.vline(62, 39, 68, c("steel", 5))

    # Descending concrete steps into dark underground refuge!
    cv.rect(17, 39, 61, 67, c("ink", 0))
    step_tones = [c("concrete", 4), c("concrete", 3), c("concrete", 2), c("concrete", 1), c("pavement", 1), c("asphalt", 1)]
    for i, st_col in enumerate(step_tones):
        sy = 65 - i * 4
        inset = i * 2
        cv.rect(18 + inset, sy, 60 - inset, sy + 3, st_col)
        cv.hline(18 + inset, 60 - inset, sy, c("concrete", max(1, 5 - i)))
    # Center & side stainless handrails descending
    for d in range(18):
        cv.px(39, 44 + d, c("steel", 5))
        cv.px(19 + d // 3, 64 - d, c("steel", 5))
        cv.px(58 - d // 3, 64 - d, c("steel", 5))
    # Warm emergency work-light glowing deep inside stairwell
    cv.rect(36, 41, 42, 44, c("orange", 4))
    cv.rect(37, 42, 41, 43, c("yellow", 5))

    # --- Perimeter Sandbags (left & right) + Portable Diesel Generator (발전기) ---
    for s_group_x in (4, 48):
        for r in range(3):
            sy = 62 + r * 4
            for b in range(2):
                bx = s_group_x + b * 8 + (r % 2) * 2
                cv.outline_box(bx, sy, bx + 8, sy + 5, c("straw", 3), c("straw", 0), hi=c("straw", 4))

    # Red/Black Portable Diesel Generator on far right (x=63..78, y=54..73) + cable into stairwell
    cv.outline_box(63, 55, 78, 72, c("red", 3), c("kuro", 0), hi=c("red", 5), sh=c("red", 1))
    # Black tubular roll-cage bars around generator without erasing red housing
    cv.hline(64, 77, 57, c("kuro", 1))
    cv.hline(64, 77, 70, c("kuro", 1))
    cv.vline(64, 56, 71, c("kuro", 1))
    cv.vline(76, 56, 71, c("kuro", 1))
    # Engine recoil starter & control panel gauges
    cv.outline_box(66, 60, 72, 67, c("steel", 2), c("kuro", 0), hi=c("steel", 4))
    cv.px(69, 63, c("white", 5))
    cv.px(74, 60, c("green", 4))
    cv.px(74, 63, c("yellow", 5))
    # Fuel cap + exhaust muffler pipe on top
    cv.rect(66, 53, 70, 55, c("kuro", 1))
    cv.rect(73, 51, 76, 55, c("steel", 4))
    # Power cable snaking across threshold down stairs
    cv.hline(52, 64, 68, c("yellow", 4))
    cv.vline(52, 56, 69, c("yellow", 4))
    return cv


def build_bld_decon_medical_tent() -> Canvas:
    """oz-bld-decon-medical-tent (6x5 = 96x80): 노란 방역 에어텐트·산소통·생물재해 표식 야전 진료소."""
    cv = Canvas(6, 5)
    cv.rect(6, 72, 92, 77, c("asphalt", 0))

    # --- 3/4 Vaulted Hazmat Yellow Inflatable Air-Tent (x=12..80, y=8..72) ---
    # Curved vaulted roof top (y=8..36) with segmented pneumatic pillows
    for ry in range(9, 37):
        inset = max(0, (22 - ry) // 2) if ry < 22 else 0
        shade = 5 if ry < 17 else (4 if ry < 28 else 3)
        if ry in (18, 28):
            shade = 2  # horizontal quilted air-baffle seam on vault
        cv.hline(13 + inset, 79 - inset, ry, c("yellow", shade))
    cv.hline(19, 73, 8, c("kuro", 1))

    # Front & side tent canvas wall (y=36..71)
    cv.outline_box(13, 36, 79, 71, c("yellow", 3), c("yellow", 0))
    cv.rect(14, 37, 78, 42, c("yellow", 4))
    cv.hline(13, 79, 36, c("kuro", 1))  # eave air-beam tube
    # Dark grey PVC ground skirt + yellow-black decon threshold
    cv.rect(12, 67, 80, 72, c("steel", 2))
    cv.hline(12, 80, 71, c("kuro", 0))

    # 5 Curved Pneumatic Dark-Grey Air-Rib Arches following the 3/4 vault!
    for rx in (13, 29, 45, 61, 76):
        for ry in range(9, 71):
            arch_shift = 0
            if ry < 22:
                arch_shift = ((22 - ry) // 3) * (1 if rx < 45 else (-1 if rx > 45 else 0))
            if rx in (13, 76) and ry < 14:
                continue
            cv.rect(rx + arch_shift, ry, rx + arch_shift + 3, ry + 1, c("kuro", 2))
            cv.px(rx + arch_shift + 1, ry, c("steel", 4))
        cv.px(rx + 1, 72, c("orange", 4))

    # Rooftop air-filtration duct & red medical cross patch on roof slope
    cv.outline_box(33, 14, 43, 23, c("white", 6), c("red", 2))
    cv.rect(37, 15, 39, 22, c("red", 3))
    cv.rect(34, 18, 42, 20, c("red", 3))
    cv.outline_box(50, 14, 59, 22, c("steel", 4), c("steel", 1), hi=c("steel", 6))

    # Left Bay (x=17..28): Clear Vinyl Window + Biohazard (☣) Warning Placard
    cv.outline_box(17, 41, 28, 53, c("glass", 3), c("steel", 1))
    cv.hline(19, 25, 44, c("glass", 5))
    # Crisp Biohazard trefoil placard (x=18..27, y=55..64)
    cv.outline_box(18, 55, 27, 64, c("orange", 4), c("kuro", 0))
    # 3-ring biohazard pixel icon in kuro[0]
    cv.rect(21, 57, 24, 59, c("kuro", 0))
    cv.rect(19, 60, 22, 62, c("kuro", 0))
    cv.rect(23, 60, 26, 62, c("kuro", 0))
    cv.px(22, 59, c("yellow", 5))

    # Center Airlock Decon Entrance (x=32..60, y=39..72)
    cv.outline_box(32, 39, 60, 72, c("ink", 0), c("kuro", 1))
    # Rolled-up yellow outer flap at top + parted translucent blue decon curtains
    cv.outline_box(33, 39, 59, 44, c("yellow", 4), c("yellow", 1), hi=c("yellow", 5))
    cv.rect(34, 44, 41, 70, c("glass", 2))
    cv.rect(51, 44, 58, 70, c("glass", 2))
    # Overhead decon mist shower bar + bright sterile interior light + stretcher
    cv.hline(41, 51, 46, c("steel", 5))
    cv.px(46, 47, c("glass", 6))
    cv.rect(42, 60, 50, 64, c("white", 5))
    # Yellow-black hazard threshold ramp
    cv.outline_box(31, 69, 61, 74, c("yellow", 4), c("kuro", 0))
    for hx in range(33, 59, 4):
        cv.rect(hx, 70, hx + 2, 73, c("kuro", 1))

    # Right Bay (x=64..75): Red Cross Medical Patch & Clear Window
    cv.outline_box(64, 41, 75, 52, c("white", 6), c("steel", 1))
    cv.rect(68, 43, 71, 50, c("red", 3))
    cv.rect(66, 45, 73, 48, c("red", 3))
    cv.outline_box(64, 55, 75, 64, c("glass", 3), c("steel", 1))

    # --- Exterior Equipment: Left Red Biohazard Waste Bin & Right Oxygen Cylinders (산소통) ---
    cv.outline_box(3, 52, 12, 72, c("red", 3), c("red", 0), hi=c("red", 4))
    cv.outline_box(2, 50, 13, 54, c("red", 4), c("red", 0), hi=c("red", 5))
    cv.rect(5, 58, 10, 63, c("yellow", 4))
    cv.px(7, 60, c("kuro", 0))

    # Twin Tall Pressurized Oxygen Cylinders on Steel Rack (산소통, x=81..93, y=38..73)
    cv.outline_box(80, 68, 94, 73, c("steel", 2), c("steel", 0))
    for ox in (82, 88):
        cv.rect(ox, 43, ox + 5, 69, c("teal", 3))
        cv.vline(ox + 1, 43, 69, c("teal", 4))
        cv.vline(ox + 4, 43, 69, c("teal", 1))
        cv.ellipse_fill(ox + 2, 43, 2.5, 3, c("teal", 4))
        # Brass valve + white pressure gauge dial
        cv.rect(ox + 1, 38, ox + 4, 41, c("yellow", 4))
        cv.rect(ox + 2, 36, ox + 4, 38, c("white", 6))
    # Rack strap + yellow oxygen supply hose feeding into tent wall
    cv.hline(81, 94, 55, c("steel", 4))
    cv.hline(78, 83, 52, c("yellow", 4))
    return cv


def build_bld_sealed_ancestral_shrine() -> Canvas:
    """oz-bld-sealed-ancestral-祠 (5x5 = 80x80): 금줄·수십 장 노란 부적으로 봉인된 산속 폐사당(목문·기와지붕)."""
    cv = Canvas(5, 5)
    cv.rect(8, 72, 74, 77, c("asphalt", 0))

    # --- Aged Mountain Giwa Roof Overgrown with Moss (x=6..74, y=6..36) ---
    for ry in range(8, 35):
        t = (ry - 8) / 26.0
        flare = int((t ** 1.4) * 7)
        lx, rx = 13 - flare, 67 + flare
        for gx in range(lx, rx):
            col_mod = (gx - 40) % 5
            row_mod = (ry - 8) % 4
            if col_mod == 0:
                cv.px(gx, ry, c("ibushi", 4 if ry < 21 else 3))
            elif row_mod == 3:
                cv.px(gx, ry, c("ibushi", 0))
            else:
                cv.px(gx, ry, c("ibushi", 2 if ry < 22 else 1))

    # Heavy weathered ridge beam (용마루) — cracked on right!
    cv.outline_box(11, 5, 69, 10, c("ibushi", 3), c("ibushi", 0), hi=c("ibushi", 5))
    cv.outline_box(9, 3, 15, 9, c("ibushi", 4), c("ibushi", 0))
    cv.outline_box(65, 4, 71, 9, c("ibushi", 2), c("ibushi", 0))  # chipped right horn
    # Thick mountain moss & creeping vine clusters on old tiles
    for mx, my, mw in ((16, 15, 8), (48, 12, 9), (54, 24, 10), (20, 27, 7)):
        cv.rect(mx, my, mx + mw, my + 3, c("moss", 2))
        cv.rect(mx + 1, my, mx + mw - 2, my + 2, c("moss", 3))
        cv.px(mx + 2, my, c("foliage", 4))

    # Dark timber eave & rafters (처마·서까래)
    cv.hline(6, 74, 34, c("ibushi", 0))
    cv.rect(8, 35, 72, 38, c("darkwood", 1))
    for sx in range(10, 70, 4):
        cv.rect(sx, 35, sx + 2, 37, c("wood", 4))

    # --- Shrine Timber Frame, Cracked Mud Walls & Ancestral Plaque (`祠`) ---
    cv.outline_box(13, 38, 67, 67, c("earth", 1), c("darkwood", 0))
    # Cracked mud-plaster side walls (x=17..26, x=54..63)
    cv.rect(17, 40, 26, 65, c("stone", 3))
    cv.rect(54, 40, 63, 65, c("stone", 3))
    cv.vline(20, 45, 56, c("stone", 1))
    cv.vline(58, 48, 60, c("stone", 1))
    # Heavy darkwood pillars & lintel
    for px0 in (13, 25, 51, 63):
        cv.rect(px0, 38, px0 + 4, 67, c("darkwood", 2))
        cv.vline(px0 + 1, 38, 67, c("wood", 2))
    cv.rect(13, 38, 67, 42, c("darkwood", 2))

    # Small faded ancestral tablet plaque (`祠` seal) under eaves (x=33..47, y=37..44)
    cv.outline_box(33, 37, 47, 44, c("darkwood", 0), c("wood", 3))
    cv.rect(38, 39, 42, 42, c("yellow", 3))
    cv.px(40, 40, c("darkwood", 0))

    # --- Heavy Wooden Double Shrine Doors (`사당 목문`, x=29..51, y=44..67) ---
    cv.outline_box(29, 44, 51, 67, c("wood", 1), c("darkwood", 0))
    for vx in range(31, 50, 3):
        cv.vline(vx, 45, 66, c("darkwood", 2))
    # Eerie crimson-purple spirit crack glowing faintly down the center seam!
    cv.vline(39, 45, 66, c("darkwood", 0))
    cv.vline(40, 48, 63, c("red", 2))
    cv.vline(40, 52, 58, c("red", 4))
    # Brass door ring knockers
    cv.rect(36, 54, 38, 56, c("yellow", 3))
    cv.rect(42, 54, 44, 56, c("yellow", 3))

    # --- Thick Criss-Cross Sacred Straw Rope (`금줄`) & DOZENS of Yellow Talismans! ---
    # Upper horizontal geumjul across pillars (y=43..45) + white hanji tufts
    for gx in range(13, 67):
        gy = 44 + (1 if 24 < gx < 56 else 0)
        cv.px(gx, gy, c("straw", 4 if gx % 2 == 0 else 2))
        if gx in (19, 31, 49, 60):
            cv.vline(gx, gy + 1, gy + 5, c("white", 5))
    # X-crossed geumjul ropes binding the double doors shut!
    for d in range(22):
        cv.px(29 + d, 46 + (d * 18) // 22, c("straw", 4 if d % 2 == 0 else 2))
        cv.px(50 - d, 46 + (d * 18) // 22, c("straw", 4 if d % 2 == 0 else 2))

    # Dozens of overlapping yellow occult talismans (수십 장의 노란 부적) plastered everywhere!
    shrine_talismans = [
        # Lintel & pillars
        (14, 46), (15, 53), (14, 60),
        (25, 45), (26, 52), (25, 59),
        (51, 45), (52, 52), (51, 59),
        (63, 46), (64, 53), (63, 60),
        # Dense seal cluster across doors & side walls
        (29, 45), (33, 46), (37, 45), (42, 46), (46, 45),
        (30, 52), (34, 51), (38, 50), (41, 51), (46, 52),
        (31, 58), (35, 59), (39, 58), (43, 59), (47, 58),
        (20, 49), (21, 56), (56, 50), (58, 57),
    ]
    for idx, (tx, ty) in enumerate(shrine_talismans):
        draw_talisman(cv, tx, ty, 3, 5, tilted=(idx % 4 == 1))

    # --- Mossy Granite Foundation, Steps & Ritual Burnt Incense Bowl (y=66..76) ---
    cv.outline_box(10, 66, 70, 74, c("stone", 3), c("stone", 0), hi=c("stone", 5))
    cv.rect(12, 68, 20, 72, c("moss", 2))
    cv.rect(58, 69, 67, 73, c("moss", 2))
    cv.outline_box(28, 68, 52, 76, c("stone", 4), c("stone", 0), hi=c("stone", 5))
    cv.hline(29, 51, 71, c("stone", 2))
    # Small brass ritual offering bowl + red candle stub on step
    cv.outline_box(22, 70, 27, 74, c("yellow", 3), c("wood", 1), hi=c("yellow", 5))
    cv.vline(54, 69, 73, c("red", 3))
    cv.px(54, 68, c("yellow", 5))
    return cv


# ===========================================================================
# Main Verification, Strict Constraint Checks & 3x Preview Sheet
# ===========================================================================


def assert_strict_terrain_specs(items: list[dict]) -> None:
    """Enforce exact per-terrain ramp & dL caps specified in W18 brief."""
    rules = {
        "oz-ter-alley-asphalt": ({c("tarmac", i)[:3] for i in range(0, 4)}, 14.0),
        "oz-ter-quarantine-pave": ({c("lane", i)[:3] for i in range(0, 5)}, 14.0),
        "oz-ter-shrine-earth": ({c("earth", i)[:3] for i in range(0, 4)}, 14.0),
        "oz-ter-ward-tile": ({c("coolwhite", i)[:3] for i in range(1, 4)}, 14.0),
        "oz-ter-shrine-wood": (
            {c("darkwood", i)[:3] for i in range(3, 6)} | {c("wood", i)[:3] for i in range(2, 4)},
            16.0,
        ),
        "oz-ter-stagnant-canal": ({c("navy", i)[:3] for i in range(0, 3)}, 14.0),
    }
    tmp_dir = Path("/tmp/w18_strict_check")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for it in items:
        pid = it["id"]
        if pid not in rules:
            continue
        allowed_subset, max_dl = rules[pid]
        p = tmp_dir / f"{pid}.png"
        it["canvas"].save(p)
        rep = verify_sprite(p, allowed_subset, forbid_pure_black=True, max_oklab_dl=max_dl, max_adj_dl=3.2)
        assert rep.ok, f"Strict terrain check failed for {pid}: {rep.errors}"
        assert rep.opaque_pixels == 64 * 64, f"{pid} must be 100% opaque ground"
        print(
            f"[STRICT-GROUND] {pid:26s} colors={rep.unique_colors} "
            f"dL={rep.oklab_dl_span:.2f}<={max_dl:.0f} adj={rep.adj_oklab_dl:.2f}<=3.2"
        )


def render_preview_3x(items: list[dict], out_path: Path) -> None:
    """Render crisp 3x NEAREST preview contact sheet to /tmp/preview_w18.png."""
    scale = 3
    pad = 16
    label_h = 18
    cols = 4
    scaled: list[tuple[str, Image.Image]] = []
    for it in items:
        im = it["canvas"].im
        s_im = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        scaled.append((it["id"], s_im))

    rows: list[list[tuple[str, Image.Image]]] = [scaled[i : i + cols] for i in range(0, len(scaled), cols)]
    row_heights = [max(im.height for _, im in r) + label_h + pad for r in rows]
    col_widths = [0] * cols
    for r in rows:
        for ci, (_, im) in enumerate(r):
            col_widths[ci] = max(col_widths[ci], im.width + pad)

    total_w = sum(col_widths) + pad
    total_h = sum(row_heights) + pad
    sheet = Image.new("RGBA", (total_w, total_h), (28, 26, 38, 255))
    draw = ImageDraw.Draw(sheet)

    cy = pad
    for r, rh in zip(rows, row_heights):
        cx = pad
        for ci, (pid, im) in enumerate(r):
            cw = col_widths[ci]
            # Subtle checker backdrop behind sprite
            bx = cx + (cw - pad - im.width) // 2
            by = cy + label_h
            draw.rectangle([bx - 2, by - 2, bx + im.width + 1, by + im.height + 1], outline=(70, 68, 88, 255))
            sheet.alpha_composite(im, (bx, by))
            draw.text((cx + 2, cy + 2), pid, fill=(230, 226, 208, 255))
            cx += cw
        cy += rh

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    print(f"[PREVIEW] Wrote 3x contact sheet -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "oz-ter-alley-asphalt",
            "name": "음산한 골목 젖은 아스팔트 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["occult-zombie", "terrain", "asphalt", "alley", "wet"],
            "description": "빗물 웅덩이와 미세 균열이 얽힌 음산한 뒷골목 젖은 아스팔트 바닥",
            "canvas": build_ter_alley_asphalt(),
        },
        {
            "id": "oz-ter-quarantine-pave",
            "name": "격리 구역 회색 보도블록 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["occult-zombie", "terrain", "pavement", "quarantine", "sidewalk"],
            "description": "격리 통제선 아래 깔린 낡은 한국식 회색 인터로킹 보도블록 바닥",
            "canvas": build_ter_quarantine_pave(),
        },
        {
            "id": "oz-ter-shrine-earth",
            "name": "무당집 뒷산 황토 마당 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["occult-zombie", "terrain", "earth", "shrine", "courtyard"],
            "description": "비질 자국과 잔자갈이 남은 무당집 뒷산 다져진 황토 마당 바닥",
            "canvas": build_ter_shrine_earth(),
        },
        {
            "id": "oz-ter-ward-tile",
            "name": "폐병원 스산한 청회색 리놀륨 실내 타일",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["occult-zombie", "terrain", "indoor", "hospital", "linoleum"],
            "description": "들것 바퀴 흔적이 스민 폐병원의 스산한 청회색 리놀륨 실내 바닥 타일",
            "canvas": build_ter_ward_tile(),
        },
        {
            "id": "oz-ter-shrine-wood",
            "name": "신당 고목 마루 실내 바닥",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "tags": ["occult-zombie", "terrain", "indoor", "wood", "shrine"],
            "description": "세월의 결과 촛농 그을음이 밴 신당 고목 우물마루 실내 바닥",
            "canvas": build_ter_shrine_wood(),
        },
        {
            "id": "oz-ter-stagnant-canal",
            "name": "오염된 검푸른 배수로 물",
            "type": "terrain",
            "w": 4,
            "h": 4,
            "place": "ground",
            "passage": "blocked",
            "tags": ["occult-zombie", "terrain", "water", "canal", "blocked"],
            "description": "탁한 물결이 고여 흐르지 않는 오염된 검푸른 방역 배수로 물",
            "canvas": build_ter_stagnant_canal(),
        },
        {
            "id": "oz-bld-abandoned-hospital",
            "name": "폐쇄된 세광병원 본관",
            "type": "building",
            "w": 9,
            "h": 9,
            "tags": ["occult-zombie", "building", "hospital", "quarantine", "talisman", "korean"],
            "description": "판자로 못질된 병실 창문과 붉은 부적, 파란 옥상 물탱크, 깨진 응급실 현관과 선명한 세광병원 간판이 있는 폐병원",
            "canvas": build_bld_abandoned_hospital(),
        },
        {
            "id": "oz-bld-shaman-shrine",
            "name": "천지신당 무당 점집",
            "type": "building",
            "w": 6,
            "h": 6,
            "tags": ["occult-zombie", "building", "shaman", "shrine", "occult", "korean"],
            "description": "오색 만장기 대나무 장대와 붉은 만(卍)/태극 등롱, 장독대, 천지신당 한글 현판이 걸린 기와 점집",
            "canvas": build_bld_shaman_shrine(),
        },
        {
            "id": "oz-bld-looted-mart",
            "name": "약탈당한 우리마트",
            "type": "building",
            "w": 7,
            "h": 6,
            "tags": ["occult-zombie", "building", "mart", "looted", "zombie", "korean"],
            "description": "비틀려 반쯤 내려온 셔터와 깨진 통유리, 엎어진 쇼핑카트와 우리마트 한글 간판이 있는 약탈당한 동네 마트",
            "canvas": build_bld_looted_mart(),
        },
        {
            "id": "oz-bld-old-redbrick-villa",
            "name": "부적 봉인된 적벽돌 다세대 빌라",
            "type": "building",
            "w": 6,
            "h": 7,
            "tags": ["occult-zombie", "building", "villa", "redbrick", "talisman", "korean"],
            "description": "옥상 녹색 우레탄 방수층과 빨래줄, 전기 계량기함, 방범창, 한 세대 창문을 노란 부적으로 겹겹이 봉인한 낡은 한국 다세대 적벽돌 빌라",
            "canvas": build_bld_old_redbrick_villa(),
        },
        {
            "id": "oz-bld-military-checkpoint",
            "name": "군 방역 격리구역 검문소",
            "type": "structure",
            "w": 7,
            "h": 5,
            "tags": ["occult-zombie", "structure", "military", "checkpoint", "quarantine", "korean"],
            "description": "모래주머니 벙커와 위장막 초소, 적백 차단봉, 격리구역 한글 경고판이 설치된 군 방역 검문소",
            "canvas": build_bld_military_checkpoint(),
        },
        {
            "id": "oz-bld-subway-shelter-entrance",
            "name": "지하철 대피소 계단 입구",
            "type": "structure",
            "w": 5,
            "h": 5,
            "tags": ["occult-zombie", "structure", "subway", "shelter", "quarantine", "korean"],
            "description": "모래주머니 바리케이드와 휴대용 발전기가 둘러싼 지하철 대피소 계단 캐노피와 선명한 대피소 한글 표지판",
            "canvas": build_bld_subway_shelter_entrance(),
        },
        {
            "id": "oz-bld-decon-medical-tent",
            "name": "야전 제독 방역 에어텐트",
            "type": "building",
            "w": 6,
            "h": 5,
            "tags": ["occult-zombie", "building", "tent", "medical", "decon", "biohazard"],
            "description": "공기주입식 노란 방역 에어텐트와 외부 고압 산소통, 생물재해(☣) 및 적십자 표식이 붙은 야전 진료소",
            "canvas": build_bld_decon_medical_tent(),
        },
        {
            "id": "oz-bld-sealed-ancestral-祠",
            "name": "금줄과 부적으로 봉인된 산속 폐사당",
            "type": "building",
            "w": 5,
            "h": 5,
            "tags": ["occult-zombie", "building", "ancestral", "shrine", "talisman", "sealed"],
            "description": "이끼 낀 기와지붕 아래 사당 목문이 굵은 금줄과 수십 장의 노란 부적으로 겹겹이 봉인된 산속 폐사당",
            "canvas": build_bld_sealed_ancestral_shrine(),
        },
    ]

    assert_strict_terrain_specs(items)
    verify_and_publish("w18", "occult-zombie", items)
    render_preview_3x(items, Path("/tmp/preview_w18.png"))


if __name__ == "__main__":
    main()
