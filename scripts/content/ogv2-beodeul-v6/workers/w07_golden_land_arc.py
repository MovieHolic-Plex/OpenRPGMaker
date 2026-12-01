#!/usr/bin/env python3
"""Worker W07 — Chapter 6 (The Golden Land Arc) for `beodeul-ogv2-v6`.

Produces 6 pure-1-pass 12-frame pixel-art kits strictly locked to `fable-city.json`
(`pv=0, av=0, pure_black=0`):
1. `bd-v6-bld-golden-villa-manor`      (5x5 = 80x80px, 12f, door at (2,4))
2. `bd-v6-golden-petrified-citizens`   (3x2 = 48x32px, 12f)
3. `bd-v6-golden-tree-park`            (3x4 = 48x64px, 12f)
4. `bd-v6-golden-fountain-plaza`       (3x3 = 48x48px, 12f)
5. `bd-v6-city-barrier-crystal-spire`  (2x3 = 32x48px, 12f)
6. `bd-v6-memory-bracelet-lectern`     (2x2 = 32x32px, 12f)

Craftsmanship principles:
- High-contrast S-curve metallic gold sculpting (`cha[0..6]`, `yellow[0..5]`,
  `orange[1..5]`, `straw[1..5]`, `rooftile[4..6]`, `white[6]` razor highlights) —
  never flat monotone yellow.
- Material-native dark contours (`yellow[0]`, `cha[0]`, `stone[0]`, `teal[0]`) —
  never black sticker outlines.
- Byte-identical stationary 16x16 cells across all 12 frames verified before saving.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft_v6 import (  # noqa: E402
    Canvas,
    Color,
    TRANSPARENT,
    draw_ground_shadow,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Shared Metallic Gold & Cell-Safety Helpers
# ==============================================================================


def _px_in_cells(
    cv: Canvas,
    x: int,
    y: int,
    c: Color,
    allowed_cells: set[tuple[int, int]],
) -> None:
    """Plot pixel `(x, y)` ONLY if `(x // 16, y // 16)` belongs to `allowed_cells`."""
    if 0 <= x < cv.w and 0 <= y < cv.h and (x // 16, y // 16) in allowed_cells:
        cv.px(x, y, c)


def _sparkle_in_cells(
    cv: Canvas,
    cx: int,
    cy: int,
    strength: int,
    allowed_cells: set[tuple[int, int]],
    *,
    core: Color | None = None,
    arm: Color | None = None,
    tip: Color | None = None,
) -> None:
    """Crisp metallic star glint strictly clipped to `allowed_cells`."""
    if strength <= 0:
        return
    c0 = core or rc("white", 6)
    c1 = arm or rc("yellow", 5)
    c2 = tip or rc("orange", 4)
    _px_in_cells(cv, cx, cy, c0, allowed_cells)
    if strength >= 2:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            _px_in_cells(cv, cx + dx, cy + dy, c1, allowed_cells)
    if strength >= 3:
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            _px_in_cells(cv, cx + dx, cy + dy, c2, allowed_cells)
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            _px_in_cells(cv, cx + dx, cy + dy, c1, allowed_cells)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            _px_in_cells(cv, cx + dx, cy + dy, c0, allowed_cells)
        _px_in_cells(cv, cx, cy, c0, allowed_cells)


def _assert_static_cells(
    kit_id: str,
    frames: list[Canvas],
    anim_cells: set[tuple[int, int]],
) -> None:
    """Guarantee non-animated 16x16 tiles are 100% byte-identical across all frames."""
    ref = frames[0]
    tw, th = ref.w // 16, ref.h // 16
    for ty in range(th):
        for tx in range(tw):
            if (tx, ty) in anim_cells:
                continue
            x0, y0 = tx * 16, ty * 16
            tile0 = [ref.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
            for fi, fr in enumerate(frames[1:], start=1):
                tile_f = [fr.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
                if tile_f != tile0:
                    raise AssertionError(
                        f"{kit_id}: static cell ({tx},{ty}) mutated at frame {fi}"
                    )


def _gold_tone(level: int, *, warm: bool = False, antique: bool = False) -> Color:
    """Rich 9-step metallic gold ramp combining deep bronze shadows & bright speculars.

    level 0..8:
      0: deepest bronze-plum contour (`cha[0]` / `yellow[0]`)
      1: dark bronze recess (`cha[2]` / `orange[1]`)
      2: antique bronze-gold shadow (`yellow[1]` / `orange[2]`)
      3: burnished rich amber-gold (`rooftile[4]` / `yellow[2]`)
      4: pure mid-gold (`yellow[3]` / `orange[4]`)
      5: sunlit warm gold (`rooftile[5]` / `straw[4]`)
      6: bright gleaming gold (`yellow[4]` / `orange[5]`)
      7: pale specular gold (`yellow[5]` / `rooftile[6]`)
      8: razor-white metallic glint (`white[6]`)
    """
    lv = max(0, min(8, level))
    if antique:
        table = [
            rc("cha", 0),
            rc("cha", 2),
            rc("yellow", 1),
            rc("straw", 2),
            rc("straw", 3),
            rc("yellow", 3),
            rc("straw", 4),
            rc("straw", 5),
            rc("white", 6),
        ]
        return table[lv]
    if warm:
        table = [
            rc("yellow", 0),
            rc("orange", 1),
            rc("orange", 2),
            rc("rooftile", 4),
            rc("orange", 4),
            rc("rooftile", 5),
            rc("orange", 5),
            rc("rooftile", 6),
            rc("white", 6),
        ]
        return table[lv]
    table = [
        rc("yellow", 0),
        rc("cha", 2),
        rc("yellow", 1),
        rc("yellow", 2),
        rc("yellow", 3),
        rc("orange", 4),
        rc("yellow", 4),
        rc("yellow", 5),
        rc("white", 6),
    ]
    return table[lv]


def _fill_gold_ashlar(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    course_h: int = 5,
    block_w: int = 8,
    seed: int = 23,
) -> None:
    """Coursed stone masonry transmuted into gleaming solid gold with diagonal sheen."""
    xa, xb = min(x0, x1), max(x0, x1)
    ya, yb = min(y0, y1), max(y0, y1)
    span_x = max(1, xb - xa)
    for y in range(ya, yb + 1):
        course = (y - ya) // course_h
        ry = (y - ya) % course_h
        stagger = (block_w // 2) if (course % 2 == 1) else 0
        for x in range(xa, xb + 1):
            bx = (x - xa + stagger) // block_w
            rx = (x - xa + stagger) % block_w
            bh = hash2d(bx, course, seed)
            ph = hash2d(x, y, seed + 19)
            # Directional falloff + diagonal metallic reflection wave
            x_frac = (x - xa) / span_x
            diag = (x - xa) * 0.7 + (y - ya) * 0.9
            sheen = 1 if (14 <= (diag % 26) <= 18) else (-1 if (3 <= (diag % 26) <= 6) else 0)
            base_lv = 5 if x_frac < 0.34 else (4 if x_frac < 0.70 else 3)
            warm_block = (bh % 3 == 0)
            antique_block = (bh % 4 == 1)

            if ry == course_h - 1 or rx == 0:
                # Mortar joint turned into recessed antique bronze-gold seam
                lv = max(1, base_lv - 2)
                c = _gold_tone(lv, warm=True)
            elif ry == 0:
                # Top sunlit gold bevel of each ashlar block
                lv = min(7, base_lv + 1 + max(0, sheen))
                if rx == 1 and x_frac < 0.45 and (bh % 3 == 0):
                    lv = 8
                c = _gold_tone(lv, warm=warm_block, antique=antique_block)
            else:
                lv = base_lv + sheen + ((bh % 3) - 1) * 0
                if (bh % 5) == 0:
                    lv += 1
                elif (bh % 5) == 4:
                    lv -= 1
                if (ph & 15) == 0:
                    lv += 1
                lv = max(2, min(7, lv))
                c = _gold_tone(lv, warm=warm_block, antique=antique_block)
            cv.px(x, y, c)


# ==============================================================================
# 1. `bd-v6-bld-golden-villa-manor` (5x5 = 80x80px, 12f, door at (2,4))
# ==============================================================================


def _draw_golden_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    has_flowerbox: bool = False,
) -> None:
    """Arched noble manor window transmuted frame, glass & flowers into solid gold."""
    w = x1 - x0 + 1
    cx = (x0 + x1) * 0.5
    # Outer arched stone-gold surround
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y < y0 + 3:
                dy = (y0 + 3) - y
                if abs(x - cx) > (w * 0.5 - dy * 0.75):
                    continue
            is_left = x <= cx
            is_border = (
                x == x0
                or x == x1
                or y == y0
                or y == y1
                or (y < y0 + 3 and abs(x - cx) >= (w * 0.5 - ((y0 + 3) - y) * 0.75 - 1.1))
            )
            if is_border:
                cv.px(x, y, _gold_tone(6 if is_left else 2, warm=not is_left))
            else:
                # Mirror-burnished golden panes with diagonal metallic reflection
                d = (x - x0) + (y - y0)
                if d in (3, 4):
                    cv.px(x, y, rc("white", 6) if d == 3 else rc("yellow", 5))
                elif d in (5, 9, 10):
                    cv.px(x, y, rc("straw", 4))
                elif d < 8:
                    cv.px(x, y, rc("yellow", 3))
                else:
                    cv.px(x, y, rc("orange", 2) if (x + y) % 2 == 0 else rc("yellow", 2))

    # Recessed inner shadow under arch & right jamb
    cv.vline(x0 + 1, y0 + 3, y1 - 1, rc("cha", 2))
    cv.hline(x0 + 2, x1 - 2, y0 + 1, rc("cha", 1))
    # Central mullion & transom in raised gold
    mx = (x0 + x1) // 2
    ty = y0 + (y1 - y0) // 2 - 1
    cv.vline(mx, y0 + 2, y1 - 1, rc("yellow", 4))
    cv.hline(x0 + 1, x1 - 1, ty, rc("yellow", 4))
    cv.px(mx, ty, rc("white", 6))

    # Projecting windowsill
    cv.hline(x0 - 1, x1 + 1, y1, rc("yellow", 5))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, rc("orange", 2))
    cv.px(x0 - 1, y1, rc("white", 6))

    if has_flowerbox:
        # Sculpted golden planter & petrified golden blossoms
        cv.rect(x0, y1 + 1, x1, y1 + 3, rc("orange", 3))
        cv.hline(x0, x1, y1 + 1, rc("yellow", 4))
        cv.hline(x0, x1, y1 + 3, rc("cha", 1))
        for fx in range(x0, x1 + 1):
            fh = hash2d(fx, y1, 91)
            if fh % 2 == 0:
                cv.px(fx, y1 - 1, rc("yellow", 5) if fh % 4 == 0 else rc("orange", 4))
            cv.px(fx, y1, rc("rooftile", 5) if fh % 3 == 0 else rc("straw", 3))
        cv.px(x0 + 2, y1 - 1, rc("white", 6))
        cv.px(x1 - 2, y1 - 1, rc("yellow", 5))


def _draw_dormer_gable(cv: Canvas, cx: int, top_y: int) -> None:
    """3/4 projecting roof dormer with receding ridge & golden finial."""
    # Northward ridge connecting dormer peak back into main roof slope
    cv.vline(cx - 1, top_y - 3, top_y + 1, rc("yellow", 5))
    cv.vline(cx, top_y - 3, top_y + 1, rc("orange", 3))
    # Triangular gable face + overhanging golden eaves
    for dy in range(0, 9):
        y = top_y + dy
        hw = 1 + (dy * 6) // 8
        # Dark under-eave shadow outside
        cv.px(cx - hw - 1, y, rc("yellow", 0))
        cv.px(cx + hw + 1, y, rc("cha", 0))
        # Bright sunlit left rake & warm right rake
        cv.px(cx - hw, y, rc("yellow", 5) if dy < 5 else rc("yellow", 4))
        cv.px(cx + hw, y, rc("orange", 4) if dy < 5 else rc("orange", 2))
        for x in range(cx - hw + 1, cx + hw):
            cv.px(x, y, rc("yellow", 3) if x < cx else rc("orange", 3))
    # Tiny arched golden louver window inside dormer (`top_y+4 .. top_y+9`)
    cv.rect(cx - 2, top_y + 4, cx + 2, top_y + 9, rc("cha", 2))
    cv.hline(cx - 1, cx + 1, top_y + 3, rc("cha", 2))
    for ly in (top_y + 5, top_y + 7):
        cv.hline(cx - 1, cx + 1, ly, rc("yellow", 4))
    cv.vline(cx - 2, top_y + 4, top_y + 9, rc("yellow", 5))
    cv.hline(cx - 4, cx + 4, top_y + 10, rc("yellow", 5))
    cv.hline(cx - 4, cx + 4, top_y + 11, rc("cha", 1))
    # Finial spike
    cv.px(cx, top_y - 2, rc("white", 6))
    cv.px(cx, top_y - 1, rc("yellow", 5))


def build_golden_villa_manor() -> None:
    """1. `bd-v6-bld-golden-villa-manor` (80x80px, 12f, door at (2,4))."""
    kit_id = "bd-v6-bld-golden-villa-manor"
    base = Canvas(80, 80)

    # 1. Grounded contact shadow along manor perimeter (`y=72..78`)
    draw_ground_shadow(
        base, 40.5, 74.5, 37.5, 4.2, outer=rc("pavement", 1), inner=rc("pavement", 0)
    )
    base.rect(7, 75, 74, 77, rc("pavement", 0))
    base.hline(8, 75, 78, rc("pavement", 1))

    # 2. Twin Pure-Gold Chimneys at top-left & top-right (`y=2..13`)
    for ch_x, sunlit_bias in ((13, 1), (62, 0)):
        # Chimney shaft
        for y in range(4, 14):
            for x in range(ch_x, ch_x + 6):
                if x == ch_x:
                    c = rc("yellow", 0)
                elif x == ch_x + 5:
                    c = rc("cha", 0)
                elif x <= ch_x + 2:
                    c = rc("yellow", 4 + sunlit_bias) if y % 3 != 0 else rc("orange", 3)
                else:
                    c = rc("orange", 2 + sunlit_bias) if y % 3 != 0 else rc("cha", 2)
                base.px(x, y, c)
        # Crown cornice & top opening
        base.rect(ch_x - 1, 2, ch_x + 6, 4, rc("yellow", 4))
        base.hline(ch_x - 1, ch_x + 5, 2, rc("yellow", 5))
        base.px(ch_x, 2, rc("white", 6))
        base.hline(ch_x + 1, ch_x + 4, 3, rc("cha", 1))
        base.hline(ch_x - 1, ch_x + 6, 4, rc("orange", 2))

    # 3. Coursed Golden Ashlar Manor Facade (`x=6..73, y=31..74`)
    _fill_gold_ashlar(base, 7, 31, 72, 74, course_h=5, block_w=8, seed=31)
    # Material-native contour: sunlit left (`yellow[0]`), shaded right (`cha[0]`)
    base.vline(6, 31, 74, rc("yellow", 0))
    base.vline(73, 31, 74, rc("cha", 0))

    # Raised corner quoins (`x=7..10` sunlit bright gold, `x=69..72` antique bronze-gold)
    for qy in range(32, 73, 5):
        qw_l = 4 if (qy // 5) % 2 == 0 else 3
        base.rect(7, qy, 7 + qw_l, min(72, qy + 3), rc("yellow", 4))
        base.hline(7, 7 + qw_l, qy, rc("yellow", 5))
        base.px(7, qy, rc("white", 6) if qy < 52 else rc("yellow", 5))
        base.hline(7, 7 + qw_l, min(73, qy + 4), rc("orange", 2))

        qw_r = 4 if (qy // 5) % 2 == 0 else 3
        base.rect(72 - qw_r, qy, 72, min(72, qy + 3), rc("orange", 2))
        base.hline(72 - qw_r, 72, qy, rc("yellow", 3))
        base.hline(72 - qw_r, 72, min(73, qy + 4), rc("cha", 1))

    # Molded inter-story stringcourse cornice (`y=50..52`) & foundation plinth (`y=71..75`)
    base.hline(6, 73, 50, rc("yellow", 5))
    base.hline(6, 73, 51, rc("orange", 3))
    base.hline(6, 73, 52, rc("cha", 2))

    base.rect(5, 71, 74, 75, rc("yellow", 2))
    base.hline(5, 74, 71, rc("yellow", 5))
    base.hline(6, 32, 72, rc("yellow", 4))
    base.hline(47, 73, 72, rc("orange", 3))
    base.hline(5, 74, 74, rc("cha", 2))
    base.hline(5, 74, 75, rc("cha", 0))
    base.vline(5, 71, 75, rc("yellow", 0))
    base.vline(74, 71, 75, rc("cha", 0))

    # Cast under-eave shadow directly below roof (`y=32..34`)
    base.hline(7, 72, 32, rc("cha", 1))
    base.hline(7, 72, 33, rc("cha", 2))

    # 4. Grand 3/4 Shingled Pure-Gold Hip Roof (`y=4..32`, `x=3..76`)
    # Top ridge crest (`x=14..65, y=4..6`)
    for y in range(4, 32):
        t = (y - 4) / 27.0
        inset = int(round((1.0 - t) * 10.0))
        rx0 = 3 + inset
        rx1 = 76 - inset
        shingle_row = (y - 4) // 3
        shingle_ry = (y - 4) % 3
        stagger = 3 if (shingle_row % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x == rx0:
                base.px(x, y, rc("yellow", 0))
                continue
            if x == rx1:
                base.px(x, y, rc("cha", 0))
                continue
            # Hip diagonal ridge lines near left (`x - rx0 <= 2`) & right (`rx1 - x <= 2`)
            if x - rx0 == 1:
                base.px(x, y, rc("white", 6) if y % 4 == 0 else rc("yellow", 5))
                continue
            if rx1 - x == 1:
                base.px(x, y, rc("rooftile", 5))
                continue

            sx = (x + stagger) % 6
            sh = hash2d((x + stagger) // 6, shingle_row, 77)
            # Diagonal metallic sheen sweeping across roof shingles
            diag_band = (x * 3 + y * 5) % 44
            is_glint_band = 8 <= diag_band <= 14
            is_left_half = x < 40

            if shingle_ry == 2:
                # Scalloped shingle bottom lip shadow
                if sx in (0, 5):
                    c = rc("cha", 2) if not is_left_half else rc("orange", 2)
                else:
                    c = rc("rooftile", 6) if (is_left_half and is_glint_band) else (
                        rc("yellow", 4) if is_left_half else rc("rooftile", 4)
                    )
            elif sx == 0:
                # Vertical shingle overlap seam
                c = rc("orange", 2) if is_left_half else rc("cha", 2)
            else:
                if is_glint_band:
                    c = rc("yellow", 5) if is_left_half else rc("rooftile", 6)
                elif is_left_half:
                    c = rc("yellow", 4) if (sh % 3 != 0) else rc("rooftile", 5)
                else:
                    c = rc("rooftile", 5) if (sh % 3 == 0) else rc("orange", 3)
            base.px(x, y, c)

    # Ornate Golden Roof Cresting Ridge (`x=13..66, y=3..5`)
    base.hline(14, 65, 4, rc("yellow", 5))
    base.hline(14, 65, 5, rc("orange", 3))
    for rx in range(15, 65, 4):
        base.px(rx, 3, rc("white", 6) if rx < 40 else rc("yellow", 5))
        base.px(rx + 1, 3, rc("yellow", 4))
    # Overhanging golden roof eave molding (`y=31..32`)
    base.hline(3, 76, 31, rc("yellow", 5))
    base.hline(4, 39, 30, rc("rooftile", 6))
    base.hline(3, 76, 32, rc("cha", 1))
    base.px(3, 31, rc("yellow", 0))
    base.px(76, 31, rc("cha", 0))

    # 5. Central Projecting Front Pediment Gable (`x=27..52, y=9..33`) + Northward Ridge (`y=4..10`)
    # Receding central ridge running north to main crest (`requireGableFront` 3/4 readability)
    for ry in range(4, 11):
        base.px(38, ry, rc("yellow", 0))
        base.px(39, ry, rc("white", 6) if ry < 8 else rc("yellow", 5))
        base.px(40, ry, rc("yellow", 4))
        base.px(41, ry, rc("orange", 2))

    for py in range(10, 32):
        dy = py - 10
        hw = 1 + (dy * 12) // 21
        lx, rx = 39 - hw, 40 + hw
        base.px(lx - 1, py, rc("yellow", 0))
        base.px(rx + 1, py, rc("cha", 0))
        # Sculpted double-rake golden pediment cornice
        base.px(lx, py, rc("white", 6) if dy % 4 == 0 else rc("yellow", 5))
        base.px(lx + 1, py, rc("yellow", 4))
        base.px(rx, py, rc("orange", 3))
        base.px(rx - 1, py, rc("rooftile", 5))
        for x in range(lx + 2, rx - 1):
            # Tympanum recessed golden masonry
            c = rc("yellow", 3) if x < 40 else rc("orange", 3)
            if (x + py) % 5 == 0:
                c = rc("straw", 4) if x < 40 else rc("rooftile", 4)
            base.px(x, py, c)
    # Sunburst crest relief on central tympanum (`cx=39..40, cy=23`)
    base.disc(39.5, 23.0, 3.6, rc("cha", 2))
    base.disc(39.5, 23.0, 2.6, rc("yellow", 5))
    base.px(39, 22, rc("white", 6))
    base.px(40, 23, rc("orange", 4))
    # Pediment horizontal base cornice (`y=31..32`)
    base.hline(27, 52, 31, rc("yellow", 5))
    base.hline(28, 42, 31, rc("white", 6))
    base.hline(27, 52, 32, rc("cha", 1))
    # Apex finial on central gable
    base.vline(39, 7, 9, rc("white", 6))
    base.vline(40, 8, 9, rc("yellow", 4))

    # 6. Left & Right Dormer Gables centered in `(1,1)` (`cx=23`) and `(3,1)` (`cx=56`)
    _draw_dormer_gable(base, 23, 17)
    _draw_dormer_gable(base, 56, 17)

    # 7. Noble Manor Windows (2F & 1F)
    _draw_golden_window(base, 13, 36, 22, 46, has_flowerbox=False)
    _draw_golden_window(base, 57, 36, 66, 46, has_flowerbox=False)
    _draw_golden_window(base, 13, 55, 22, 66, has_flowerbox=True)
    _draw_golden_window(base, 57, 55, 66, 66, has_flowerbox=True)

    # 2F Central French Portal (`x=34..45, y=35..47`) behind balcony
    _draw_golden_window(base, 34, 35, 45, 47, has_flowerbox=False)

    # 8. Projecting 3/4 Golden Balustrade Balcony (`x=27..52, y=45..53`)
    # Top handrail
    base.hline(27, 52, 45, rc("yellow", 5))
    base.hline(28, 38, 45, rc("white", 6))
    base.hline(27, 52, 46, rc("orange", 3))
    # Turned golden balusters (`y=47..49`)
    base.rect(28, 47, 51, 49, rc("cha", 2))
    for bx in range(28, 52, 3):
        base.vline(bx, 46, 49, rc("yellow", 4) if bx < 41 else rc("rooftile", 5))
        base.px(bx, 47, rc("yellow", 5) if bx < 41 else rc("yellow", 4))
    base.vline(27, 45, 51, rc("yellow", 0))
    base.vline(52, 45, 51, rc("cha", 0))
    # Balcony floor slab & carved corbels (`y=50..54`)
    base.hline(27, 52, 50, rc("yellow", 5))
    base.hline(27, 52, 51, rc("orange", 3))
    base.hline(27, 52, 52, rc("cha", 1))
    for cor_x in (29, 35, 44, 50):
        base.rect(cor_x, 52, cor_x + 1, 54, rc("yellow", 4) if cor_x < 40 else rc("orange", 3))
        base.px(cor_x, 55, rc("cha", 2))

    # 9. Fluted Pure-Gold Portico Columns (`x=28..31` & `x=48..51`, `y=53..74`)
    for col_x, sunlit in ((28, True), (48, False)):
        # Column shaft with fluting
        for y in range(55, 73):
            base.px(col_x, y, rc("yellow", 0) if sunlit else rc("cha", 1))
            base.px(col_x + 1, y, rc("yellow", 5) if sunlit else rc("yellow", 4))
            base.px(col_x + 2, y, rc("yellow", 3) if sunlit else rc("orange", 3))
            base.px(col_x + 3, y, rc("orange", 2) if sunlit else rc("cha", 2))
        # Capital & plinth base
        base.rect(col_x - 1, 53, col_x + 4, 54, rc("yellow", 5) if sunlit else rc("yellow", 4))
        base.hline(col_x - 1, col_x + 4, 55, rc("orange", 2))
        base.rect(col_x - 1, 72, col_x + 4, 74, rc("yellow", 4) if sunlit else rc("orange", 3))
        base.hline(col_x - 1, col_x + 4, 72, rc("yellow", 5))

    # 10. Grand Golden Arched Double Doors at `(2,4)` (`x=33..46, y=56..77`)
    # Molded golden archivolt (`x=32..47, y=55..75`)
    for y in range(55, 76):
        for x in range(32, 48):
            if y < 60:
                dy = 60 - y
                if (x - 39.5) ** 2 + (dy * 1.35) ** 2 > 8.3 ** 2:
                    continue
            is_arch_ring = (
                x in (32, 33, 46, 47)
                or (y < 60 and (x - 39.5) ** 2 + ((60 - y) * 1.35) ** 2 >= 6.4 ** 2)
            )
            if is_arch_ring:
                base.px(x, y, rc("yellow", 5) if x < 40 else rc("orange", 3))
            else:
                # Double golden door leaves (`x=34..39` left, `x=40..45` right)
                base.px(x, y, rc("yellow", 3) if x < 40 else rc("rooftile", 4))

    # Keystone at arch top (`x=39..40, y=54..56`)
    base.rect(39, 54, 40, 56, rc("yellow", 5))
    base.px(39, 54, rc("white", 6))

    # Recessed center door seam & arch shadow
    base.vline(39, 58, 74, rc("yellow", 4))
    base.vline(40, 58, 74, rc("cha", 1))
    base.hline(34, 45, 61, rc("cha", 2))
    base.hline(34, 45, 62, rc("yellow", 5))

    # Embossed pure-gold door panels & ring knockers
    for dx0, dx1, bright in ((35, 38, True), (41, 44, False)):
        for py0, py1 in ((63, 67), (69, 73)):
            base.frame(dx0, py0, dx1, py1, rc("yellow", 5) if bright else rc("yellow", 4))
            base.hline(dx0 + 1, dx1, py1, rc("cha", 2))
            base.vline(dx1, py0 + 1, py1, rc("cha", 2))
    # Golden lion-ring knockers (`y=67..68`)
    base.px(37, 67, rc("white", 6))
    base.px(37, 68, rc("orange", 4))
    base.px(42, 67, rc("yellow", 5))
    base.px(42, 68, rc("cha", 2))

    # Stepped golden entrance threshold inside `(2,4)` (`x=32..47, y=75..78`)
    base.rect(31, 75, 48, 76, rc("yellow", 4))
    base.hline(32, 43, 75, rc("yellow", 5))
    base.px(33, 75, rc("white", 6))
    base.rect(32, 77, 47, 77, rc("orange", 3))
    base.hline(32, 47, 78, rc("cha", 1))

    # 11. 12-Frame Travelling Sun-Glint Sparkles strictly inside `(1,1)` & `(3,1)`
    anim_cells = {(1, 1), (3, 1)}
    left_glints = [
        (18, 26), (20, 23), (23, 17), (26, 21), (29, 25), (21, 28),
        (19, 20), (24, 24), (28, 19), (22, 21), (26, 28), (18, 29),
    ]
    right_glints = [
        (51, 24), (54, 20), (56, 17), (59, 22), (61, 26), (53, 28),
        (50, 21), (55, 25), (60, 19), (57, 22), (61, 29), (52, 26),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        # Subtle travelling diagonal sun-sheen inside `(1,1)` and `(3,1)` roof pixels
        band_phase = f * 3
        for cx_tile in (1, 3):
            tx0, ty0 = cx_tile * 16, 16
            for y in range(ty0, ty0 + 16):
                for x in range(tx0, tx0 + 16):
                    cur = cv.get(x, y)
                    if cur[3] == 0 or cur in (rc("yellow", 0), rc("cha", 0), rc("cha", 1)):
                        continue
                    d = (x - tx0) + (y - ty0)
                    if (d - band_phase) % 18 in (0, 1):
                        cv.px(x, y, rc("yellow", 5) if (d - band_phase) % 18 == 1 else rc("white", 6))

        # Crisp star glints on left dormer/shingles `(1,1)` and right dormer/shingles `(3,1)`
        lx1, ly1 = left_glints[f]
        lx2, ly2 = left_glints[(f + 5) % 12]
        _sparkle_in_cells(cv, lx1, ly1, 3 if f % 2 == 0 else 2, anim_cells)
        _sparkle_in_cells(cv, lx2, ly2, 1 if f % 2 == 0 else 2, anim_cells)

        rx1, ry1 = right_glints[(f + 3) % 12]
        rx2, ry2 = right_glints[(f + 8) % 12]
        _sparkle_in_cells(cv, rx1, ry1, 2 if f % 2 == 0 else 3, anim_cells)
        _sparkle_in_cells(cv, rx2, ry2, 2 if f % 3 == 0 else 1, anim_cells)

        frames.append(cv)

    _assert_static_cells(kit_id, frames, anim_cells)
    save_png_kit(kit_id, frames, rep_frame=2)


# ==============================================================================
# 2. `bd-v6-golden-petrified-citizens` (3x2 = 48x32px, 12f)
# ==============================================================================


def _sculpt_gold_figure_knight(cv: Canvas) -> None:
    """Left figure (`x=5..22, y=4..27`): City Guard Knight frozen mid-sword-draw in gold."""
    # Flowing knight cape billowing left (`x=5..12, y=11..25`)
    cape_pts = [(12, 11), (6, 14), (5, 22), (9, 25), (13, 24)]
    cv.poly(cape_pts, rc("orange", 2))
    for y in range(12, 25):
        for x in range(5, 13):
            if cv.get(x, y)[3] == 0:
                continue
            if x == 5 or y == 25:
                cv.px(x, y, rc("cha", 0))
            elif (x + y) % 3 == 0:
                cv.px(x, y, rc("rooftile", 4))
            elif x <= 7:
                cv.px(x, y, rc("yellow", 3))
    cv.line(11, 11, 6, 15, rc("yellow", 4))
    cv.line(9, 15, 7, 23, rc("cha", 2))

    # Armored greaves & planted boots (`x=9..18, y=20..26`)
    # Left leg (`x=9..12`)
    cv.rect(9, 20, 12, 26, rc("yellow", 3))
    cv.vline(9, 20, 26, rc("yellow", 0))
    cv.vline(10, 20, 25, rc("yellow", 5))
    cv.vline(12, 21, 26, rc("cha", 2))
    cv.hline(9, 12, 26, rc("cha", 0))
    # Right leg (`x=14..17`) braced forward
    cv.rect(14, 20, 17, 26, rc("orange", 3))
    cv.vline(14, 20, 25, rc("yellow", 4))
    cv.vline(17, 20, 26, rc("cha", 0))
    cv.hline(14, 18, 26, rc("cha", 0))
    cv.px(15, 22, rc("white", 6))  # Knee poleyn specular

    # Armored torso, tassets & belt (`x=10..17, y=11..20`)
    cv.rect(10, 11, 17, 19, rc("yellow", 3))
    cv.vline(10, 11, 19, rc("yellow", 0))
    cv.vline(17, 11, 19, rc("cha", 1))
    # Breastplate bright specular ridge & chest bevel
    cv.rect(11, 12, 13, 16, rc("yellow", 5))
    cv.px(12, 13, rc("white", 6))
    cv.rect(14, 12, 16, 16, rc("orange", 3))
    cv.hline(10, 17, 17, rc("cha", 2))  # Sword belt
    cv.px(13, 17, rc("yellow", 5))      # Belt buckle
    # Tassets (`y=18..19`)
    cv.hline(11, 13, 18, rc("yellow", 4))
    cv.hline(14, 16, 18, rc("orange", 2))

    # Scabbard at left hip (`x=7..11, y=17..23`) + left gauntlet gripping hilt/scabbard
    cv.line(11, 17, 7, 23, rc("cha", 1))
    cv.line(11, 18, 8, 23, rc("yellow", 4))
    cv.rect(9, 16, 11, 18, rc("yellow", 5))  # Left gauntlet

    # Layered golden pauldrons (`x=8..11` & `x=15..19`, `y=10..13`)
    cv.rect(8, 10, 11, 12, rc("yellow", 5))
    cv.px(9, 10, rc("white", 6))
    cv.hline(8, 11, 13, rc("orange", 2))
    cv.rect(15, 10, 19, 12, rc("yellow", 4))
    cv.px(16, 10, rc("yellow", 5))
    cv.hline(15, 19, 13, rc("cha", 2))

    # Visored Knight Helmet & Plume (`x=10..16, y=4..10`)
    cv.rect(11, 5, 15, 10, rc("yellow", 3))
    cv.hline(12, 14, 4, rc("yellow", 5))
    cv.px(12, 5, rc("white", 6))
    cv.px(13, 5, rc("yellow", 5))
    cv.vline(10, 6, 9, rc("yellow", 0))
    cv.vline(16, 6, 9, rc("cha", 0))
    # Helmet visor slit (`y=7..8`)
    cv.hline(12, 15, 7, rc("cha", 0))
    cv.hline(12, 15, 8, rc("yellow", 4))
    # Sweeping helmet crest plume (`x=8..12, y=3..6`)
    cv.line(12, 3, 9, 5, rc("orange", 4))
    cv.line(11, 3, 8, 6, rc("yellow", 5))
    cv.px(11, 3, rc("white", 6))

    # Raised right arm & gleaming half-drawn golden broadsword (`x=16..22, y=5..15`)
    # Gauntlet & hilt at `(16..18, 11..14)`
    cv.rect(17, 11, 19, 13, rc("yellow", 4))
    cv.hline(16, 20, 11, rc("orange", 4))  # Crossguard
    cv.px(16, 11, rc("white", 6))
    # Diagonal sword blade gleaming into cell `(1,0)` (`x=18..22, y=5..10`)
    BladePts = [(18, 10), (19, 9), (20, 8), (21, 7), (22, 6), (22, 5)]
    for bx, by in BladePts:
        cv.px(bx, by, rc("white", 6) if by <= 7 else rc("yellow", 5))
        cv.px(bx - 1, by, rc("yellow", 4))
        cv.px(bx + 1, by + 1, rc("cha", 1))
    cv.px(22, 4, rc("yellow", 5))


def _sculpt_gold_figure_noble(cv: Canvas) -> None:
    """Right figure (`x=24..42, y=3..27`): Cloaked City Lord reaching forward in solid gold."""
    # 1. Flowing Aristocratic Mantle billowing right (`x=31..42, y=10..25`)
    mantle_pts = [(31, 10), (38, 11), (42, 19), (41, 25), (35, 24)]
    cv.poly(mantle_pts, rc("orange", 2))
    for y in range(11, 26):
        for x in range(34, 43):
            if cv.get(x, y)[3] == 0:
                continue
            if x >= 41 or y >= 24:
                cv.px(x, y, rc("cha", 0))
            elif (x - y) % 4 == 0:
                cv.px(x, y, rc("cha", 2))
            elif (x - y) % 4 == 1:
                cv.px(x, y, rc("rooftile", 5))
            else:
                cv.px(x, y, rc("orange", 3))

    # 2. Noble Boots planted in mid-stride (`x=29..37, y=21..26`)
    # Forward left boot (`x=29..32, y=21..26`)
    cv.rect(30, 21, 32, 26, rc("yellow", 3))
    cv.px(29, 25, rc("yellow", 4))
    cv.px(29, 26, rc("cha", 0))
    cv.vline(30, 21, 25, rc("yellow", 5))
    cv.hline(30, 32, 26, rc("cha", 0))
    # Back right boot (`x=34..37, y=21..26`)
    cv.rect(34, 21, 36, 26, rc("orange", 2))
    cv.vline(34, 21, 25, rc("yellow", 3))
    cv.vline(37, 22, 26, rc("cha", 0))
    cv.hline(34, 37, 26, rc("cha", 0))

    # 3. Tailored Noble Tunic / Surcoat (`x=29..37, y=10..22`)
    tunic_pts = [(30, 10), (37, 10), (38, 21), (34, 22), (29, 21), (30, 15)]
    cv.poly(tunic_pts, rc("yellow", 3))
    for y in range(10, 23):
        for x in range(29, 39):
            if cv.get(x, y) != rc("yellow", 3):
                continue
            if x <= 30 and y >= 15:
                cv.px(x, y, rc("yellow", 0))
            elif x <= 32:
                cv.px(x, y, rc("yellow", 5) if y < 17 else rc("yellow", 4))
            elif x == 33:
                cv.px(x, y, rc("orange", 3))
            elif x == 34:
                cv.px(x, y, rc("cha", 2))  # Center tunic placket seam
            elif x <= 36:
                cv.px(x, y, rc("rooftile", 5) if y < 18 else rc("orange", 3))
            else:
                cv.px(x, y, rc("cha", 2))
    # Sash belt & hem trim (`y=16`, `y=21`)
    cv.hline(30, 36, 16, rc("orange", 4))
    cv.px(32, 16, rc("white", 6))
    cv.hline(29, 37, 21, rc("yellow", 4))

    # 4. Fur-trimmed High Collar & Sovereign Chain (`x=29..38, y=9..12`)
    cv.hline(30, 37, 9, rc("straw", 5))
    cv.hline(29, 38, 10, rc("yellow", 4))
    cv.px(30, 9, rc("white", 6))
    cv.px(38, 10, rc("cha", 1))
    # Medallion on chest (`x=31..33, y=12..13`)
    cv.px(32, 12, rc("white", 6))
    cv.px(31, 13, rc("yellow", 5))
    cv.px(33, 13, rc("orange", 4))

    # 5. Organic Sculpted Human Head & Swept Hair (`x=31..36, y=3..9`)
    # Swept aristocratic hair crown & back locks (`x=31..37, y=3..7`)
    cv.hline(32, 35, 3, rc("yellow", 5))
    cv.px(32, 3, rc("white", 6))
    cv.hline(31, 36, 4, rc("yellow", 4))
    cv.px(31, 4, rc("yellow", 5))
    cv.vline(36, 4, 7, rc("orange", 3))
    cv.vline(37, 5, 7, rc("cha", 1))  # Flowing hair lock at nape
    # Tapered 3/4 face & chin (`x=31..35, y=5..8`) facing left
    cv.rect(31, 5, 35, 7, rc("yellow", 4))
    cv.px(30, 6, rc("yellow", 5))     # Nose bridge in 3/4 profile!
    cv.px(31, 5, rc("white", 6))      # Sunlit forehead
    cv.px(32, 6, rc("cha", 2))        # Eye shadow
    cv.px(34, 6, rc("orange", 3))     # Cheekbone
    cv.hline(32, 34, 8, rc("yellow", 3))  # Tapered jawline
    cv.px(31, 8, rc("yellow", 0))
    cv.px(33, 9, rc("orange", 3))     # Neck

    # 6. Outstretched Left Arm & Open Pleading Hand (`x=24..30, y=11..15`)
    # Sloped upper arm -> forearm -> open fingers reaching toward the knight!
    cv.line(30, 11, 26, 13, rc("yellow", 5))
    cv.line(30, 12, 26, 14, rc("yellow", 4))
    cv.line(30, 13, 27, 14, rc("orange", 3))
    cv.px(27, 12, rc("white", 6))     # Embroidered cuff glint
    # Sculpted open golden hand (`x=24..26, y=12..15`)
    cv.px(25, 11, rc("yellow", 5))    # Raised thumb
    cv.px(24, 12, rc("white", 6))     # Index finger
    cv.px(25, 12, rc("yellow", 5))
    cv.px(24, 13, rc("yellow", 4))    # Middle/ring fingers
    cv.px(25, 13, rc("orange", 4))
    cv.px(25, 14, rc("cha", 1))

    # 7. Right Arm & Golden Noble Cane (`x=36..40, y=13..26`)
    cv.rect(36, 12, 38, 16, rc("orange", 3))
    cv.px(37, 15, rc("yellow", 5))    # Gloved right hand on cane pommel
    cv.px(38, 14, rc("white", 6))
    cv.vline(38, 15, 26, rc("yellow", 4))
    cv.vline(39, 15, 26, rc("cha", 1))


def build_golden_petrified_citizens() -> None:
    """2. `bd-v6-golden-petrified-citizens` (48x32px, 12f)."""
    kit_id = "bd-v6-golden-petrified-citizens"
    base = Canvas(48, 32)

    # 1. Grounded contact shadow & 3/4 courtyard flagstone plinth (`x=3..44, y=22..30`)
    draw_ground_shadow(
        base, 24.0, 27.0, 21.5, 3.8, outer=rc("pavement", 1), inner=rc("pavement", 0)
    )
    # Beveled stone plaza dais (`x=4..43, y=23..29`) with creeping gold transmutation veins
    for y in range(23, 30):
        for x in range(4, 44):
            if (y == 23 or y == 29) and (x in (4, 43)):
                continue
            if y == 29 or x == 43:
                base.px(x, y, rc("stone", 0))
            elif x == 4:
                base.px(x, y, rc("stone", 1))
            elif y <= 26:
                # Top 3/4 flagstone plane (`lane` + creeping gold veins near boots)
                slab_seam = ((x + (4 if y >= 25 else 0)) % 9 == 0) or (y == 25)
                dist_k = abs(x - 13) + abs(y - 25) * 2
                dist_n = abs(x - 34) + abs(y - 25) * 2
                if min(dist_k, dist_n) <= 5 and (x + y) % 2 == 0:
                    base.px(x, y, rc("straw", 4) if y == 24 else rc("yellow", 3))
                elif slab_seam:
                    base.px(x, y, rc("lane", 1))
                else:
                    base.px(x, y, rc("lane", 4 if x < 26 else 3))
            else:
                # Front vertical curb face (`y=27..28`)
                if y == 27:
                    base.px(x, y, rc("stone", 5) if x < 28 else rc("stone", 4))
                else:
                    base.px(x, y, rc("stone", 3) if x % 9 != 0 else rc("stone", 1))

    # Shadows directly beneath knight & nobleman boots
    base.ellipse(13.0, 26.0, 5.5, 1.5, rc("cha", 1))
    base.ellipse(34.5, 26.0, 6.0, 1.5, rc("cha", 1))

    # 2. Sculpt the two solid-gold transmuted figures
    _sculpt_gold_figure_knight(base)
    _sculpt_gold_figure_noble(base)

    # 3. 12-Frame Sequential Metallic Star Glints strictly in `(1,0)` and `(1,1)` (`x=16..31`)
    anim_cells = {(1, 0), (1, 1)}
    # Key specular landmarks inside `x=16..31, y=0..31`:
    # - Knight sword tip `(22, 5)`, mid-blade `(19, 9)`, crossguard `(17, 11)`, pauldron `(17, 10)`
    # - Noble outstretched fingertips `(24, 12)`, cuff `(27, 13)`, collar `(30, 9)`, chest `(31, 14)`, robe `(30, 19)`
    glint_sites = [
        (22, 5),
        (19, 9),
        (17, 11),
        (24, 12),
        (27, 13),
        (30, 9),
        (30, 18),
        (20, 7),
        (25, 14),
        (18, 12),
        (29, 11),
        (26, 25),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        # Travelling metallic sheen along the knight's drawn golden sword (`x=18..22`)
        sword_idx = f % 6
        if sword_idx < 5:
            sx, sy = 18 + sword_idx, 10 - sword_idx
            _px_in_cells(cv, sx, sy, rc("white", 6), anim_cells)
            _px_in_cells(cv, sx - 1, sy, rc("yellow", 5), anim_cells)

        # Primary & secondary sequential star glints
        gx1, gy1 = glint_sites[f]
        gx2, gy2 = glint_sites[(f + 5) % 12]
        gx3, gy3 = glint_sites[(f + 9) % 12]
        _sparkle_in_cells(cv, gx1, gy1, 3 if f % 3 == 0 else 2, anim_cells)
        _sparkle_in_cells(cv, gx2, gy2, 2 if f % 2 == 0 else 1, anim_cells)
        _sparkle_in_cells(cv, gx3, gy3, 1, anim_cells)

        frames.append(cv)

    _assert_static_cells(kit_id, frames, anim_cells)
    save_png_kit(kit_id, frames, rep_frame=2)


# ==============================================================================
# 3. `bd-v6-golden-tree-park` (3x4 = 48x64px, 12f)
# ==============================================================================


def _draw_gold_leaf_bough(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    light_bias: int = 0,
    seed: int = 53,
) -> None:
    """Multi-lobed jagged metallic gold leaf cluster (zero smooth lollipop circles!)."""
    sub_lobes = [
        (0.0, 0.0, rx, ry),
        (-rx * 0.56, ry * 0.16, rx * 0.72, ry * 0.72),
        (rx * 0.56, ry * 0.20, rx * 0.70, ry * 0.70),
        (-rx * 0.28, -ry * 0.48, rx * 0.68, ry * 0.66),
        (rx * 0.32, -ry * 0.36, rx * 0.64, ry * 0.64),
        (0.0, ry * 0.44, rx * 0.66, ry * 0.58),
    ]
    pts: set[tuple[int, int]] = set()
    bx = int(rx * 1.45) + 3
    by = int(ry * 1.45) + 3
    for y in range(cy - by, cy + by + 1):
        for x in range(cx - bx, cx + bx + 1):
            # Organic leaf-tuft serration so outer edge has crisp 2-3px leaf tips
            ang_hash = hash2d((x - cx) // 2, (y - cy) // 2, seed)
            jag = ((ang_hash % 5) - 2) * 0.09
            for lx, ly, lrx, lry in sub_lobes:
                d = ((x - (cx + lx)) / max(1.0, lrx)) ** 2 + ((y - (cy + ly)) / max(1.0, lry)) ** 2
                if d <= 1.0 + jag:
                    pts.add((x, y))
                    break

    for x, y in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx_n = (x - cx) / max(1.0, rx)
        dy_n = (y - cy) / max(1.0, ry)
        if is_edge:
            # Material-native golden bronze contour (`yellow[0]` top-left, `cha[0]` bottom-right)
            if dx_n + dy_n < -0.15:
                cv.px(x, y, rc("yellow", 0))
            elif dy_n > 0.35:
                cv.px(x, y, rc("cha", 0))
            else:
                cv.px(x, y, rc("cha", 1))
            continue

        # 3/4 top-left sunlit crown vs deep bronze-gold underside leaf pockets
        light = -dx_n * 0.62 - dy_n * 0.88 + light_bias * 0.25
        tuft_h = hash2d(x // 2, y // 2, seed + 7)
        px_h = hash2d(x, y, seed + 29)
        tuft_mod = ((tuft_h % 5) - 2) * 0.14

        val = light + tuft_mod
        if val > 0.62:
            c = rc("white", 6) if (px_h % 7 == 0) else rc("yellow", 5)
        elif val > 0.30:
            c = rc("yellow", 4) if (tuft_h % 2 == 0) else rc("rooftile", 6)
        elif val > 0.0:
            c = rc("yellow", 3) if (tuft_h % 3 != 0) else rc("rooftile", 5)
        elif val > -0.34:
            c = rc("orange", 3) if (tuft_h % 2 == 0) else rc("yellow", 2)
        elif val > -0.65:
            c = rc("orange", 2) if (px_h % 3 != 0) else rc("rooftile", 4)
        else:
            c = rc("cha", 2) if (px_h % 2 == 0) else rc("yellow", 1)
        cv.px(x, y, c)


def build_golden_tree_park() -> None:
    """3. `bd-v6-golden-tree-park` (48x64px, 12f)."""
    kit_id = "bd-v6-golden-tree-park"
    base = Canvas(48, 64)

    # 1. Compact Park Stone Planter Curb centered at `(1,3)` (`x=14..33, y=50..61`, static)
    # Keeping `(0,3)` (`x=0..15`) and `(2,3)` (`x=32..47`) clean & walkable!
    draw_ground_shadow(
        base, 24.0, 58.0, 11.2, 3.4, outer=rc("pavement", 1), inner=rc("pavement", 0)
    )
    # Octagonal/chamfered stone curb (`x=15..32, y=51..60`)
    for y in range(51, 61):
        for x in range(15, 33):
            if (y in (51, 60)) and (x in (15, 16, 31, 32)):
                continue
            if (y in (52, 59)) and (x in (15, 32)):
                continue
            if y == 60 or x == 32:
                base.px(x, y, rc("stone", 0))
            elif x == 15 or y == 51:
                base.px(x, y, rc("stone", 1))
            elif y <= 55:
                # Top curb rim vs dark planter soil inside
                if 18 <= x <= 29 and 53 <= y <= 55:
                    base.px(x, y, rc("soil", 1 if (x + y) % 2 == 0 else 2))
                else:
                    base.px(x, y, rc("stone", 6 if x < 24 else 5))
            else:
                # Front vertical stone blocks (`y=56..59`)
                if y == 56:
                    base.px(x, y, rc("stone", 5 if x < 25 else 4))
                elif (x - 15) % 6 == 0:
                    base.px(x, y, rc("stone", 2))
                else:
                    base.px(x, y, rc("stone", 4 if x < 24 else 3))

    # Fallen solid-gold leaves resting on planter soil & curb lip (`y=53..60`)
    for lx, ly, lc in (
        (18, 54, rc("yellow", 5)),
        (19, 55, rc("orange", 4)),
        (28, 54, rc("yellow", 4)),
        (29, 55, rc("rooftile", 5)),
        (21, 56, rc("yellow", 5)),
        (16, 59, rc("yellow", 4)),
        (30, 60, rc("orange", 4)),
    ):
        base.px(lx, ly, lc)

    # 2. Furrowed Metallic Bronze-Gold Trunk & Root Flare (`x=17..30, y=34..55`)
    for y in range(35, 56):
        t = (y - 35) / 20.0
        flare = 2.4 * (max(0.0, t - 0.65) / 0.35) ** 1.5
        lx = int(round(20.5 - flare + 0.5 * math.sin(y * 0.35)))
        rx = int(round(27.0 + flare + 0.4 * math.cos(y * 0.3)))
        for x in range(lx, rx + 1):
            if x == lx:
                base.px(x, y, rc("yellow", 0))
            elif x == rx:
                base.px(x, y, rc("cha", 0))
            else:
                # Vertical metallic bark furrows catching pure-gold light on left
                rel = (x - lx) / max(1.0, rx - lx)
                furrow = hash2d(x, y // 3, 67) % 4
                if rel < 0.32:
                    c = rc("yellow", 5) if furrow == 0 else rc("yellow", 4)
                elif rel < 0.58:
                    c = rc("cha", 2) if furrow == 1 else rc("orange", 3)
                elif rel < 0.80:
                    c = rc("cha", 4) if furrow == 0 else rc("yellow", 2)
                else:
                    c = rc("cha", 2)
                # Under-canopy cast shadow (`y=35..40`)
                if y <= 39:
                    c = rc("cha", 1) if rel >= 0.45 else rc("yellow", 2)
                base.px(x, y, c)

    # Forked golden primary limbs reaching into canopy (`y=30..38`)
    for i in range(8):
        # Left limb
        base.rect(20 - i, 37 - i, 22 - i, 38 - i, rc("yellow", 3))
        base.px(20 - i, 37 - i, rc("yellow", 5))
        base.px(22 - i, 38 - i, rc("cha", 1))
        # Right limb
        base.rect(25 + i, 37 - i, 27 + i, 38 - i, rc("orange", 2))
        base.px(25 + i, 37 - i, rc("yellow", 3))
        base.px(27 + i, 38 - i, rc("cha", 0))

    # 3. Multi-Lobed Burnished Pure-Gold Canopy (`y=2..41, x=3..44`)
    # Back/lower shadow boughs first -> mid boughs -> sunlit crown boughs on top!
    boughs = [
        # Lower-back shaded gold boughs
        (12, 32, 8, 7, -2, 101),
        (35, 33, 8, 7, -3, 103),
        (24, 34, 10, 6, -2, 107),
        # Mid-tier wide lateral boughs
        (10, 23, 8, 8, 0, 109),
        (37, 24, 8, 8, -2, 113),
        (29, 25, 9, 8, -1, 127),
        # Upper-mid & sunlit top-left crown boughs
        (17, 23, 9, 8, 1, 131),
        (31, 15, 8, 7, 0, 137),
        (16, 14, 8, 7, 2, 139),
        (22, 9, 7, 6, 2, 149),
        (27, 10, 6, 6, 1, 157),
    ]
    for bcx, bcy, brx, bry, bias, bseed in boughs:
        _draw_gold_leaf_bough(base, bcx, bcy, brx, bry, light_bias=bias, seed=bseed)

    # Sculpted serrated pure-gold leaf-tuft sprigs around outer crown silhouette
    # (matching Beodeul birch/keyaki jagged foliage silhouette — zero smooth dome!)
    leaf_sprigs = [
        (22, 2, True), (25, 2, True), (19, 3, True), (28, 4, False),
        (13, 6, True), (10, 10, True), (6, 15, True), (3, 21, True),
        (33, 7, False), (38, 12, False), (42, 18, False), (44, 24, False),
        (5, 31, False), (11, 38, False), (37, 38, False), (42, 33, False),
    ]
    for sx, sy, sunlit in leaf_sprigs:
        c_out = rc("yellow", 0) if sunlit else rc("cha", 0)
        c_in = rc("yellow", 5) if sunlit else rc("orange", 3)
        base.px(sx, sy, c_out)
        base.px(sx + (1 if sx < 24 else -1), sy + 1, c_in)
        base.px(sx, sy + 1, c_in if sunlit else rc("rooftile", 4))

    # Extra crisp golden leaf-cluster highlights along sunlit upper-left ridges
    for hx, hy in (
        (20, 4), (22, 4), (24, 5), (14, 9), (15, 10),
        (9, 17), (10, 18), (15, 19), (16, 20), (26, 10),
    ):
        base.px(hx, hy, rc("white", 6))
        base.px(hx + 1, hy + 1, rc("yellow", 5))

    # 4. 12-Frame Shimmering Crown Sparkles strictly confined to `(1,1)` & `(1,2)` (`x=16..31, y=16..47`)
    anim_cells = {(1, 1), (1, 2)}
    crown_glints = [
        (19, 19),
        (26, 22),
        (22, 28),
        (18, 33),
        (28, 18),
        (24, 24),
        (20, 31),
        (27, 29),
        (22, 18),
        (29, 25),
        (19, 26),
        (25, 34),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()

        # Gentle golden leaf-cluster shimmer inside `(1,1)` (`y=16..31`)
        for sy in range(17, 36):
            for sx in range(17, 31):
                cur = cv.get(sx, sy)
                if cur in (rc("yellow", 4), rc("yellow", 5)) and ((sx * 3 + sy * 5 + f * 2) % 23 == 0):
                    _px_in_cells(cv, sx, sy, rc("white", 6), anim_cells)

        # Tiny glinting golden leaf mote drifting slowly from `y=36` to `y=45` inside `(1,2)`
        mote_t = f / 12.0
        mx = 22 + int(round(math.sin(mote_t * 2.0 * math.pi) * 3.0))
        my = 36 + int(mote_t * 9.0)
        if f < 10:
            _px_in_cells(cv, mx, my, rc("yellow", 5) if f % 2 == 0 else rc("white", 6), anim_cells)
            _px_in_cells(cv, mx + 1, my, rc("orange", 4), anim_cells)

        # Crisp star sparkles across center crown `(1,1),(1,2)`
        gx1, gy1 = crown_glints[f]
        gx2, gy2 = crown_glints[(f + 4) % 12]
        gx3, gy3 = crown_glints[(f + 8) % 12]
        _sparkle_in_cells(cv, gx1, gy1, 3 if f % 2 == 0 else 2, anim_cells)
        _sparkle_in_cells(cv, gx2, gy2, 2 if f % 3 == 0 else 1, anim_cells)
        _sparkle_in_cells(cv, gx3, gy3, 1, anim_cells)

        frames.append(cv)

    _assert_static_cells(kit_id, frames, anim_cells)
    save_png_kit(kit_id, frames, rep_frame=2)


# ==============================================================================
# 4. `bd-v6-golden-fountain-plaza` (3x3 = 48x48px, 12f)
# ==============================================================================


def _oct_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
    """Octagonal 3/4 radial metric (`<= 1.0` inside chamfered octagon)."""
    ax = abs(x - cx) / max(0.5, rx)
    ay = abs(y - cy) / max(0.5, ry)
    return max(ax, ay, (ax + ay) * 0.735)


def build_golden_fountain_plaza() -> None:
    """4. `bd-v6-golden-fountain-plaza` (48x48px, 12f)."""
    kit_id = "bd-v6-golden-fountain-plaza"
    base = Canvas(48, 48)

    # 1. Grounded contact shadow shifted down-right (`y=30..46`)
    draw_ground_shadow(
        base, 24.5, 36.5, 20.5, 9.2, outer=rc("pavement", 1), inner=rc("pavement", 0)
    )

    # 2. Octagonal Pure-Gold Outer Basin (`x=4..43, y=21..44`)
    cx, top_cy = 23.5, 29.0
    rx_out, ry_out = 19.8, 8.8
    rx_in, ry_in = 16.0, 6.4

    # 2a. Vertical front octagonal basin wall extruded downward (`y=29..44`)
    for y in range(29, 45):
        for x in range(4, 44):
            # Extrude from top octagon bottom arc (`dy` from `top_cy`)
            # Find whether `x` is within outer octagon width and below its front rim
            # Compute top octagon front y at this x:
            ax = abs(x - cx) / rx_out
            if ax > 1.0:
                continue
            ay_max = min(1.0, (1.0 / 0.735) - ax)
            rim_front_y = top_cy + ay_max * ry_out
            wall_bot_y = rim_front_y + 7.0
            if rim_front_y <= y <= wall_bot_y:
                vy = y - int(round(rim_front_y))
                is_bot = y >= wall_bot_y - 0.95
                if x == 4 or (ax > 0.95 and x < cx):
                    base.px(x, y, rc("yellow", 0))
                elif x == 43 or (ax > 0.95 and x > cx) or is_bot:
                    base.px(x, y, rc("cha", 0))
                else:
                    # Four front octagonal facets (`<14`, `14..23`, `24..33`, `>33`)
                    facet_seam = x in (13, 23, 33)
                    if facet_seam:
                        base.px(x, y, rc("yellow", 5) if x == 13 else rc("cha", 2))
                    elif vy == 1:
                        # Under-lip shadow beneath overhanging rim
                        base.px(x, y, rc("cha", 2) if x > 23 else rc("orange", 2))
                    elif 3 <= vy <= 5 and (x % 10 not in (0, 1)):
                        # Recessed golden relief panel on each octagonal facet
                        if x < 14:
                            base.px(x, y, rc("yellow", 4))
                        elif x < 24:
                            base.px(x, y, rc("yellow", 3))
                        elif x < 34:
                            base.px(x, y, rc("orange", 3))
                        else:
                            base.px(x, y, rc("cha", 3))
                    else:
                        if x < 14:
                            base.px(x, y, rc("yellow", 5))
                        elif x < 24:
                            base.px(x, y, rc("rooftile", 5))
                        elif x < 34:
                            base.px(x, y, rc("orange", 2))
                        else:
                            base.px(x, y, rc("cha", 2))

    # 2b. Top 3/4 Octagonal Rim & Inner Basin Wall + Solid-Gold Pool (`y=20..38`)
    for y in range(20, 39):
        for x in range(4, 44):
            d_out = _oct_dist(x, y, cx, top_cy, rx_out, ry_out)
            if d_out > 1.0:
                continue
            d_in = _oct_dist(x, y, cx, top_cy, rx_in, ry_in)
            if d_in >= 1.0:
                # Top broad octagonal golden coping rim
                if d_out > 0.93:
                    base.px(x, y, rc("yellow", 0) if (x + y < 52) else rc("cha", 0))
                else:
                    diag = (x * 2 + y * 3) % 19
                    if diag in (2, 3) and x < 30:
                        base.px(x, y, rc("white", 6) if diag == 2 else rc("yellow", 5))
                    elif x < 20 and y < 30:
                        base.px(x, y, rc("yellow", 5))
                    elif x < 32:
                        base.px(x, y, rc("yellow", 4) if y >= 32 else rc("straw", 4))
                    else:
                        base.px(x, y, rc("rooftile", 5) if y < 29 else rc("orange", 3))
            else:
                # Inside basin: visible back inner golden wall (`y < 25`) vs solid-gold pool surface
                d_pool = _oct_dist(x, y, cx, top_cy + 1.8, rx_in, ry_in * 0.88)
                if y < 25 and d_pool > 0.92:
                    base.px(x, y, rc("cha", 2) if x > 22 else rc("orange", 2))
                else:
                    # Sculpted solid-gold transmuted water surface with frozen concentric ripples!
                    ell_r = math.sqrt(((x - cx) / 14.5) ** 2 + ((y - (top_cy + 1.2)) / 5.2) ** 2)
                    if 0.42 <= ell_r <= 0.50 or 0.74 <= ell_r <= 0.82:
                        # Frozen raised solid-gold ripple crest!
                        base.px(x, y, rc("yellow", 5) if x < 28 else rc("rooftile", 6))
                    elif 0.51 <= ell_r <= 0.57 or 0.83 <= ell_r <= 0.89:
                        # Ripple shadow trough
                        base.px(x, y, rc("orange", 2))
                    else:
                        sheen = (x - y * 2) % 13
                        if sheen in (0, 1):
                            base.px(x, y, rc("straw", 5) if x < 26 else rc("yellow", 4))
                        else:
                            base.px(x, y, rc("yellow", 3) if x < 25 else rc("rooftile", 4))

    # Crisp specular catchlight on front-left rim corner
    base.hline(12, 21, 36, rc("white", 6))

    # 3. Central Tiered Golden Pedestal, Upper Bowl & Spout (`x=13..34, y=7..30`)
    # Lower fluted column rising from pool (`x=20..27, y=18..30`)
    base.ellipse(23.5, 29.5, 5.2, 2.0, rc("yellow", 4))
    base.ring_ellipse(23.5, 29.5, 5.2, 2.0, 1.0, rc("yellow", 5))
    for y in range(18, 30):
        base.px(20, y, rc("yellow", 0))
        base.px(21, y, rc("yellow", 5))
        base.px(22, y, rc("white", 6) if y % 3 == 0 else rc("yellow", 4))
        base.px(23, y, rc("yellow", 3))
        base.px(24, y, rc("orange", 3))
        base.px(25, y, rc("orange", 2))
        base.px(26, y, rc("cha", 2))
        base.px(27, y, rc("cha", 0))
    # Under-bowl shadow collar
    base.hline(20, 27, 19, rc("cha", 1))

    # Scalloped Upper Golden Basin (`x=14..33, y=13..18`)
    for y in range(13, 19):
        for x in range(14, 34):
            d = ((x - 23.5) / 9.8) ** 2 + ((y - 15.2) / 2.9) ** 2
            if d > 1.0:
                continue
            if y >= 17:
                base.px(x, y, rc("cha", 1) if y == 18 else (rc("yellow", 4) if x < 23 else rc("orange", 2)))
            elif d > 0.72:
                base.px(x, y, rc("yellow", 5) if x < 24 else rc("rooftile", 5))
            else:
                base.px(x, y, rc("yellow", 3) if x < 24 else rc("orange", 3))
    base.px(16, 15, rc("white", 6))

    # Top Spout Finial (`x=21..26, y=7..14`)
    for y in range(9, 15):
        base.px(21, y, rc("yellow", 0))
        base.px(22, y, rc("white", 6) if y <= 11 else rc("yellow", 5))
        base.px(23, y, rc("yellow", 4))
        base.px(24, y, rc("orange", 3))
        base.px(25, y, rc("cha", 2))
    # Golden orb crown at spout apex (`y=6..8`)
    base.disc(23.5, 7.5, 2.2, rc("yellow", 4))
    base.px(22, 7, rc("white", 6))
    base.px(23, 6, rc("yellow", 5))
    base.px(25, 8, rc("orange", 2))

    # 4. Parabolic Water Jets & Mid-Air Droplets FROZEN SOLID into Gleaming Gold (`y=2..29`)
    # High central crown jets arching left & right from `(23.5, 6)`
    jet_arcs = [
        # (start_x, peak_dx, end_dx, peak_y, end_y)
        (23.0, -5.0, -9.5, 3.0, 15.0),
        (24.0, 5.0, 9.5, 3.0, 15.0),
        (22.5, -2.5, -5.0, 2.0, 14.0),
        (24.5, 2.5, 5.0, 2.0, 14.0),
    ]
    for sx, pdx, edx, py, ey in jet_arcs:
        for step in range(18):
            t = step / 17.0
            # Quadratic Bezier from `(sx, 6.5)` via `(sx+pdx, py)` to `(sx+edx, ey)`
            u = 1.0 - t
            jx = int(round(u * u * sx + 2 * u * t * (sx + pdx) + t * t * (sx + edx)))
            jy = int(round(u * u * 6.5 + 2 * u * t * py + t * t * ey))
            base.px(jx, jy, rc("yellow", 5) if t < 0.55 else rc("yellow", 4))
            base.px(jx, jy + 1, rc("orange", 3) if jx < 24 else rc("rooftile", 4))
            if step in (4, 5, 6):
                base.px(jx, jy, rc("white", 6))

    # Cascading solid-gold ribbons pouring from upper bowl (`y=16..29`) into lower pool
    for rx_stream, bright in ((15, True), (19, True), (28, False), (32, False)):
        for sy in range(16, 29):
            spread = (sy - 16) // 5 * (-1 if rx_stream < 24 else 1)
            px_x = rx_stream + spread
            base.px(px_x, sy, rc("yellow", 5) if (bright and sy % 3 != 0) else rc("yellow", 4))
            base.px(px_x + 1, sy, rc("orange", 3) if bright else rc("orange", 2))
        # Frozen splash crown where golden stream meets golden pool (`y=28..29`)
        sp_x = rx_stream + (-2 if rx_stream < 24 else 2)
        base.px(sp_x - 1, 28, rc("yellow", 5))
        base.px(sp_x, 29, rc("white", 6) if bright else rc("yellow", 5))
        base.px(sp_x + 1, 28, rc("orange", 4))

    # Suspended motionless solid-gold droplets in mid-air!
    frozen_droplets = [
        (11, 13, True), (9, 18, True), (12, 22, False),
        (36, 13, True), (38, 18, False), (35, 22, False),
        (18, 3, True), (29, 3, True), (23, 2, True),
    ]
    for dx, dy, hi in frozen_droplets:
        base.px(dx, dy, rc("white", 6) if hi else rc("yellow", 5))
        base.px(dx, dy + 1, rc("orange", 4))

    # 5. 12-Frame Metallic Glints across Center Spout `(1,0),(1,1)` (`x=16..31, y=0..31`)
    # Jets & droplets stay 100% motionless while crisp `white[6]` glints shimmer over them!
    anim_cells = {(1, 0), (1, 1)}
    spout_glints = [
        (23, 2),
        (19, 5),
        (28, 5),
        (22, 8),
        (17, 14),
        (30, 15),
        (21, 21),
        (27, 23),
        (18, 28),
        (29, 28),
        (23, 12),
        (24, 26),
    ]

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()

        # Descending specular glint wave along the frozen central arcs (`y=2..30`)
        wave_y = 2 + int((f / 12.0) * 28.0)
        for wy in range(max(2, wave_y - 2), min(31, wave_y + 3)):
            for wx in range(16, 32):
                cur = cv.get(wx, wy)
                if cur in (rc("yellow", 4), rc("yellow", 5), rc("rooftile", 5)):
                    _px_in_cells(
                        cv,
                        wx,
                        wy,
                        rc("white", 6) if wy == wave_y else rc("yellow", 5),
                        anim_cells,
                    )

        gx1, gy1 = spout_glints[f]
        gx2, gy2 = spout_glints[(f + 4) % 12]
        gx3, gy3 = spout_glints[(f + 8) % 12]
        _sparkle_in_cells(cv, gx1, gy1, 3 if f % 2 == 0 else 2, anim_cells)
        _sparkle_in_cells(cv, gx2, gy2, 2, anim_cells)
        _sparkle_in_cells(cv, gx3, gy3, 1, anim_cells)

        frames.append(cv)

    _assert_static_cells(kit_id, frames, anim_cells)
    save_png_kit(kit_id, frames, rep_frame=2)


# ==============================================================================
# 5. `bd-v6-city-barrier-crystal-spire` (2x3 = 32x48px, 12f)
# ==============================================================================


def _draw_crystal_spire_tip(cv: Canvas, y_min: int = 3, y_max: int = 28) -> None:
    """Faceted 3D hexagonal teal-and-gold crystal conductor spire (`x=9..22, y=3..28`)."""
    for y in range(max(3, y_min), min(28, y_max) + 1):
        # Taper from half-width 0.8 at y=3 -> 6.0 at y=18 -> 4.2 at y=28
        if y <= 18:
            hw = 0.6 + (y - 3) * (5.4 / 15.0)
        else:
            hw = 6.0 - (y - 18) * (1.8 / 10.0)
        lx = int(round(15.5 - hw))
        rx = int(round(15.5 + hw))
        span = max(1, rx - lx)
        for x in range(lx, rx + 1):
            if x == lx:
                cv.px(x, y, rc("teal", 0) if y > 8 else rc("teal", 1))
                continue
            if x == rx:
                cv.px(x, y, rc("glass", 0))
                continue
            rel = (x - lx) / span
            diag = (x + y) % 9
            if rel < 0.34:
                # Sunlit left crystal facet
                if rel < 0.18 or diag == 0:
                    c = rc("white", 6) if y < 14 and diag == 0 else rc("glass", 6)
                else:
                    c = rc("teal", 5)
            elif rel < 0.68:
                # Translucent central facet with internal golden mana conductor vein
                if x in (15, 16) and y % 4 in (0, 1) and 7 <= y <= 25:
                    c = rc("yellow", 5) if x == 15 else rc("yellow", 4)
                elif diag in (2, 3):
                    c = rc("glass", 5)
                else:
                    c = rc("teal", 4 if y < 18 else 3)
            else:
                # Shaded right crystal facet
                c = rc("teal", 2) if diag != 5 else rc("glass", 3)
            cv.px(x, y, c)

    # Crisp ridge highlight down crystal facet seam (`x=13..14`)
    for y in range(max(5, y_min), min(25, y_max) + 1):
        if y <= 18:
            fx = 15 - (y - 4) // 6
        else:
            fx = 13 + (y - 18) // 6
        if y_min <= y <= y_max:
            cv.px(fx, y, rc("white", 6) if y < 12 else rc("glass", 6))


def build_city_barrier_crystal_spire() -> None:
    """5. `bd-v6-city-barrier-crystal-spire` (32x48px, 12f)."""
    kit_id = "bd-v6-city-barrier-crystal-spire"
    base = Canvas(32, 48)

    # 1. Grounded contact shadow (`y=42..46`, static)
    draw_ground_shadow(
        base, 16.0, 44.0, 13.0, 3.0, outer=rc("pavement", 1), inner=rc("pavement", 0)
    )

    # 2. Stepped White-Ashlar Plinth (`x=4..27, y=30..45`, 100% static)
    # Wide lower white-ashlar base step (`x=4..27, y=39..45`)
    for y in range(39, 46):
        for x in range(4, 28):
            if x == 4 or y == 39:
                c = rc("stone", 1) if x < 27 else rc("stone", 0)
            elif x == 27 or y == 45:
                c = rc("stone", 0)
            elif y <= 41:
                # 3/4 bright white-limestone top ledge
                c = rc("white", 6) if (y == 40 and x < 18) else rc("white", 4 if x < 20 else 3)
            else:
                # Ashlar front courses (`y=42..44`)
                seam = (x - 4 + (3 if y == 44 else 0)) % 6 == 0 or y == 43
                if seam:
                    c = rc("white", 1)
                else:
                    c = rc("white", 4 if x < 17 else 2)
            base.px(x, y, c)

    # Golden corner clasps on lower plinth (`x=4..6` & `x=25..27`, `y=40..44`)
    for gx0, bright in ((4, True), (25, False)):
        base.rect(gx0, 40, gx0 + 2, 44, rc("yellow", 4 if bright else 2))
        base.hline(gx0, gx0 + 2, 40, rc("yellow", 5 if bright else 3))
        base.hline(gx0, gx0 + 2, 44, rc("cha", 1))

    # Upper carved white-ashlar pedestal (`x=7..24, y=30..39`)
    for y in range(30, 40):
        for x in range(7, 25):
            if x == 7:
                c = rc("stone", 1)
            elif x == 24 or y == 39:
                c = rc("stone", 0)
            elif y <= 32:
                c = rc("white", 6) if (y == 31 and x < 18) else rc("white", 5 if x < 18 else 3)
            else:
                c = rc("white", 4 if x < 16 else 2)
            base.px(x, y, c)

    # Mage-Association Golden Containment Seal Plaque on front face (`x=10..21, y=33..38`)
    base.frame(10, 33, 21, 38, rc("yellow", 4))
    base.hline(10, 17, 33, rc("yellow", 5))
    base.hline(10, 21, 38, rc("orange", 2))
    base.rect(11, 34, 20, 37, rc("teal", 1))
    # Glowing cyan-gold barrier rune inside plaque
    base.hline(13, 18, 35, rc("teal", 4))
    base.hline(14, 17, 36, rc("glass", 6))
    base.px(15, 35, rc("white", 6))
    base.px(12, 34, rc("yellow", 4))
    base.px(19, 34, rc("yellow", 4))

    # 3. Golden Conductor Prongs / Cradle (`x=7..24, y=22..31`, static)
    # Pedestal collar ring (`x=10..21, y=28..30`)
    base.rect(10, 28, 21, 30, rc("yellow", 3))
    base.hline(10, 18, 28, rc("yellow", 5))
    base.hline(10, 21, 30, rc("cha", 1))
    # Left & right curved tuning-fork golden prongs (`y=21..29`)
    for dy in range(9):
        y = 29 - dy
        spread = 5 + (dy * 3) // 8
        lx, rx = 15 - spread, 16 + spread
        base.px(lx - 1, y, rc("yellow", 0))
        base.px(lx, y, rc("white", 6) if dy >= 7 else rc("yellow", 5))
        base.px(lx + 1, y, rc("orange", 3))

        base.px(rx - 1, y, rc("yellow", 4) if dy >= 7 else rc("orange", 3))
        base.px(rx, y, rc("orange", 2))
        base.px(rx + 1, y, rc("cha", 0))

    # 4. Faceted Teal-and-Gold Crystal Conductor Spire (`x=9..22, y=3..28`)
    _draw_crystal_spire_tip(base, y_min=3, y_max=28)

    # Static lower golden resonance band around crystal waist (`y=19..21` in cell row 1)
    for x in range(9, 23):
        base.px(x, 20, rc("yellow", 5) if x < 16 else rc("orange", 4))
        if x in (9, 22):
            base.px(x, 19, rc("yellow", 4))
        else:
            base.px(x, 21, rc("cha", 2))
    base.px(11, 20, rc("white", 6))

    # 5. 12-Frame Pulsing Golden-Cyan Barrier Rings strictly in `(0,0),(1,0)` (`y=0..15`)
    anim_cells = {(0, 0), (1, 0)}

    def _draw_barrier_ring_3d(
        cv: Canvas,
        cy_f: float,
        rx_f: float,
        ry_f: float,
        bright_gold: bool,
        front_half: bool,
    ) -> None:
        for deg in range(0, 360, 5):
            rad = math.radians(deg)
            sin_v = math.sin(rad)
            if front_half and sin_v < 0:
                continue
            if (not front_half) and sin_v >= 0:
                continue
            px_x = int(round(15.5 + math.cos(rad) * rx_f))
            px_y = int(round(cy_f + sin_v * ry_f))
            if not (0 <= px_y <= 15 and 0 <= px_x < 32):
                continue
            if not front_half:
                c = rc("teal", 3) if deg % 20 == 0 else rc("yellow", 3)
            else:
                if abs(math.cos(rad)) < 0.35:
                    c = rc("white", 6) if bright_gold else rc("glass", 6)
                elif bright_gold:
                    c = rc("yellow", 5) if px_x < 16 else rc("yellow", 4)
                else:
                    c = rc("teal", 5) if px_x < 16 else rc("glass", 5)
            _px_in_cells(cv, px_x, px_y, c, anim_cells)

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        # Two staggered barrier rings rising smoothly from `y=14.5` to `y=2.0`
        t1 = (f / 12.0) % 1.0
        t2 = ((f + 6) / 12.0) % 1.0
        rings = [
            (14.5 - t1 * 12.2, 8.8 * (1.0 - 0.35 * t1), 2.3, True),
            (14.5 - t2 * 12.2, 8.8 * (1.0 - 0.35 * t2), 2.3, False),
        ]

        # Back halves of barrier rings behind crystal tip
        for r_cy, r_rx, r_ry, is_gold in rings:
            _draw_barrier_ring_3d(cv, r_cy, r_rx, r_ry, is_gold, front_half=False)

        # Re-render crystal spire tip (`y=3..15`) cleanly in front of back arcs!
        _draw_crystal_spire_tip(cv, y_min=3, y_max=15)

        # Pulsing apex beacon at spire tip `(15..16, 2..4)`
        pulse = (math.sin(2.0 * math.pi * f / 12.0) + 1.0) * 0.5
        if pulse > 0.55:
            _sparkle_in_cells(
                cv, 15, 3, 2 if pulse > 0.8 else 1, anim_cells,
                core=rc("white", 6), arm=rc("glass", 6), tip=rc("teal", 4)
            )
        else:
            _px_in_cells(cv, 15, 3, rc("glass", 6), anim_cells)

        # Front halves of barrier rings in front of crystal tip
        for r_cy, r_rx, r_ry, is_gold in rings:
            _draw_barrier_ring_3d(cv, r_cy, r_rx, r_ry, is_gold, front_half=True)

        # Orbiting golden-cyan rune motes in `y=1..14`
        ang = 2.0 * math.pi * (f / 12.0)
        for m_i, m_y in ((0, 6), (1, 11)):
            mx = int(round(15.5 + math.cos(ang + m_i * math.pi) * 9.5))
            my = m_y + int(round(math.sin(ang * 2 + m_i) * 1.2))
            if 1 <= my <= 14:
                _px_in_cells(
                    cv, mx, my, rc("yellow", 5) if m_i == 0 else rc("glass", 6), anim_cells
                )

        frames.append(cv)

    _assert_static_cells(kit_id, frames, anim_cells)
    save_png_kit(kit_id, frames, rep_frame=2)


# ==============================================================================
# 6. `bd-v6-memory-bracelet-lectern` (2x2 = 32x32px, 12f)
# ==============================================================================


def _draw_tablet_and_bracelet(cv: Canvas) -> None:
    """Slanted ancient stone tablet (`y=12..18`) & gleaming Golden Bracelet (`y=12..16`)."""
    # Slanted 3/4 dark-slate / stone tablet (`x=6..25, y=12..18`)
    for y in range(12, 19):
        inset = (18 - y) // 3
        lx, rx = 6 + inset, 25 - inset
        for x in range(lx, rx + 1):
            if x == lx or y == 12:
                cv.px(x, y, rc("tile", 1))
            elif x == rx or y == 18:
                cv.px(x, y, rc("tile", 0))
            elif y == 17:
                # Front bevel thickness of slanted stone tablet
                cv.px(x, y, rc("tile", 5 if x < 17 else 4))
            else:
                # Engraved slate surface with subtle glowing century-script lines
                if y in (14, 16) and (lx + 2 <= x <= rx - 2) and (x % 3 != 0):
                    cv.px(x, y, rc("glass", 5) if x < 16 else rc("teal", 4))
                else:
                    cv.px(x, y, rc("tile", 3 if x < 16 else 2))

    # Golden corner brackets clamping the tablet (`y=16..18`)
    for gx in (6, 24):
        cv.rect(gx, 16, gx + 1, 18, rc("yellow", 4 if gx < 16 else 3))
        cv.px(gx, 16, rc("yellow", 5))

    # Gleaming Golden Bracelet of Sovereignty resting at `(11..20, 12..16)`
    # Note: pixels at `y=16` stay static in `(0,1)/(1,1)`; pixels at `y=12..15` are redrawn cleanly!
    # Cast shadow on tablet around bracelet
    cv.ring_ellipse(16.0, 14.8, 5.2, 2.3, 1.3, rc("cha", 1))
    # Sculpted 3D golden cuff/torus (`cx=15.5, cy=14.2, rx=4.8, ry=2.1`)
    for y in range(12, 17):
        for x in range(11, 21):
            d_out = ((x - 15.5) / 4.8) ** 2 + ((y - 14.2) / 2.2) ** 2
            d_in = ((x - 15.5) / 2.7) ** 2 + ((y - 14.1) / 1.0) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                if y == 16:
                    cv.px(x, y, rc("orange", 3) if x < 16 else rc("cha", 2))
                elif y <= 13:
                    cv.px(x, y, rc("yellow", 5) if x < 16 else rc("yellow", 4))
                else:
                    cv.px(x, y, rc("white", 6) if x in (12, 13) else (rc("yellow", 4) if x < 17 else rc("orange", 4)))
    # Sovereign crimson-amber clasp gem on front of bracelet (`x=15..16, y=15`)
    cv.px(15, 15, rc("red", 4))
    cv.px(16, 15, rc("yellow", 5))
    cv.px(12, 13, rc("white", 6))


def build_memory_bracelet_lectern() -> None:
    """6. `bd-v6-memory-bracelet-lectern` (32x32px, 12f)."""
    kit_id = "bd-v6-memory-bracelet-lectern"
    base = Canvas(32, 32)

    # 1. Carved Stone Pedestal / Altar (`x=4..27, y=16..30`, 100% static in `(0,1),(1,1)`)
    draw_ground_shadow(
        base, 16.0, 28.2, 12.5, 2.6, outer=rc("pavement", 1), inner=rc("pavement", 0)
    )

    # Stepped plinth base (`x=5..26, y=26..29`)
    for y in range(26, 30):
        for x in range(5, 27):
            if x == 5:
                base.px(x, y, rc("stone", 1))
            elif x == 26 or y == 29:
                base.px(x, y, rc("stone", 0))
            elif y == 26:
                base.px(x, y, rc("stone", 6 if x < 17 else 5))
            else:
                base.px(x, y, rc("stone", 4 if x < 16 else 3))

    # Carved lectern column & gothic recessed arch panels (`x=7..24, y=17..26`)
    for y in range(17, 26):
        for x in range(7, 25):
            if x == 7:
                base.px(x, y, rc("stone", 1))
            elif x == 24:
                base.px(x, y, rc("stone", 0))
            elif y == 17:
                base.px(x, y, rc("stone", 6 if x < 17 else 5))
            elif y == 18:
                base.px(x, y, rc("stone", 2))  # Under-lectern shadow molding
            elif (10 <= x <= 14 or 17 <= x <= 21) and 20 <= y <= 24:
                # Recessed carved niches with golden inlay
                if y == 20 and x in (10, 14, 17, 21):
                    base.px(x, y, rc("stone", 4))
                elif x in (12, 19) and y in (21, 22):
                    base.px(x, y, rc("yellow", 4 if x == 12 else 3))
                else:
                    base.px(x, y, rc("stone", 2 if x < 16 else 1))
            else:
                base.px(x, y, rc("stone", 5 if x < 16 else 3))

    # Lectern desk lip at `y=16..18`
    base.hline(5, 26, 18, rc("stone", 5))
    base.hline(5, 16, 18, rc("stone", 6))
    base.px(5, 18, rc("stone", 1))
    base.px(26, 18, rc("stone", 0))

    # 2. Slanted Engraved Stone Tablet & Golden Bracelet of Sovereignty (`y=12..18`)
    _draw_tablet_and_bracelet(base)

    # 3. 12-Frame Intertwining Blue-and-Gold Memory Threads in `(0,0),(1,0)` (`y=0..15`)
    anim_cells = {(0, 0), (1, 0)}

    frames: list[Canvas] = []
    for f in range(12):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 12.0)

        # Sample double-helix from `y=14` up to `y=1` with z-sorting (`cos` depth)
        for y in range(14, 0, -1):
            t = (14 - y) / 13.0  # 0.0 at bracelet -> 1.0 at top
            # Trumpet-shaped spiral radius expanding gently then tapering at very top
            radius = 2.2 + 4.8 * math.sin(t * math.pi * 0.82)
            theta_gold = t * 2.3 * math.pi - phase
            theta_blue = theta_gold + math.pi

            xg = 15.5 + math.cos(theta_gold) * radius
            zg = math.sin(theta_gold)
            xb = 15.5 + math.cos(theta_blue) * radius
            zb = math.sin(theta_blue)

            # Strand definitions: (z_depth, x_pos, is_gold)
            strands = sorted([(zg, xg, True), (zb, xb, False)], key=lambda item: item[0])
            for z_val, x_f, is_gold in strands:
                ix = int(round(x_f))
                if not (0 <= y <= 15):
                    continue
                # Keep `y=14..15` inside bracelet hole (`13 <= ix <= 18`) so front gold rim stays clean
                if y >= 14 and not (13 <= ix <= 18):
                    continue
                if is_gold:
                    if z_val > 0.25:
                        c_main = rc("white", 6) if (y + f) % 5 == 0 else rc("yellow", 5)
                        c_edge = rc("orange", 4)
                    else:
                        c_main = rc("yellow", 4)
                        c_edge = rc("orange", 3)
                else:
                    if z_val > 0.25:
                        c_main = rc("white", 6) if (y + f) % 6 == 0 else rc("glass", 6)
                        c_edge = rc("glass", 5)
                    else:
                        c_main = rc("glass", 5)
                        c_edge = rc("blue", 4)

                _px_in_cells(cv, ix, y, c_main, anim_cells)
                if t < 0.85 and (y <= 13):
                    _px_in_cells(cv, ix + (1 if z_val >= 0 else -1), y, c_edge, anim_cells)

        # Re-stamp front lip of Golden Bracelet at `y=15` so threads emerge FROM inside the ring!
        for x in range(12, 20):
            if x == 15:
                _px_in_cells(cv, x, 15, rc("red", 4), anim_cells)
            elif x == 16:
                _px_in_cells(cv, x, 15, rc("yellow", 5), anim_cells)
            else:
                _px_in_cells(cv, x, 15, rc("yellow", 4) if x < 16 else rc("orange", 4), anim_cells)

        # Floating memory-rune motes & glint on bracelet (`y=2..14`)
        for m_i in range(3):
            prog = ((f / 12.0) + m_i / 3.0) % 1.0
            my = 12 - int(prog * 10.0)
            mx = int(round(15.5 + math.sin(phase + m_i * 2.1) * 7.2))
            if 1 <= my <= 12:
                _px_in_cells(
                    cv,
                    mx,
                    my,
                    rc("yellow", 5) if m_i % 2 == 0 else rc("glass", 6),
                    anim_cells,
                )

        if f % 3 == 0:
            _sparkle_in_cells(cv, 12, 13, 2, anim_cells)
        elif f % 3 == 1:
            _sparkle_in_cells(cv, 19, 13, 1, anim_cells)

        frames.append(cv)

    _assert_static_cells(kit_id, frames, anim_cells)
    save_png_kit(kit_id, frames, rep_frame=2)


# ==============================================================================
# Batch Entrypoint
# ==============================================================================


def build_all() -> None:
    build_golden_villa_manor()
    build_golden_petrified_citizens()
    build_golden_tree_park()
    build_golden_fountain_plaza()
    build_city_barrier_crystal_spire()
    build_memory_bracelet_lectern()


if __name__ == "__main__":
    build_all()
