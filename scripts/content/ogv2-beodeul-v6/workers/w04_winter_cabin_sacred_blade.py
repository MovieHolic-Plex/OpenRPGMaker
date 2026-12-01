#!/usr/bin/env python3
"""Worker W04 — Chapter 4 Winter Shelter, Sacred Cave Blade & Hearth Memories (`beodeul-ogv2-v6`).

Produces 6 Carbon Medium 1-Pass sprites strictly locked to `fable-city.json`:
1. `bd-v6-bld-blizzard-log-shelter` (5x4 = 80x64, 8f, door at (2,3))
2. `bd-v6-sacred-cave-blade-shrine` (3x3 = 48x48, 12f)
3. `bd-v6-frozen-waterfall-cliff`   (3x4 = 48x64, 12f)
4. `bd-v6-lotus-ring-pedestal`      (1x2 = 16x32, 12f)
5. `bd-v6-hot-pot-hearth-table`     (2x2 = 32x32, 8f)
6. `bd-v6-party-camp-memory-log`    (3x2 = 48x32, 8f)

Zero off-palette pixels (`pv=0`), binary alpha (`av=0`), zero `#000000`,
material-native contours only, and deterministic byte-identical static cells.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from ogv2_craft_v6 import (  # noqa: E402
    Canvas,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
)


def _assert_static_cells(
    kit_id: str,
    frames: list[Canvas],
    animated_cells: set[tuple[int, int]],
) -> None:
    """Guarantee that every non-animated 16x16 cell is 100% byte-identical across all frames."""
    if len(frames) <= 1:
        return
    ref = frames[0]
    tw, th = ref.w // 16, ref.h // 16
    for cx in range(tw):
        for cy in range(th):
            if (cx, cy) in animated_cells:
                continue
            x0, y0 = cx * 16, cy * 16
            block0 = [ref.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
            for fi, fr in enumerate(frames[1:], start=1):
                block_f = [fr.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
                if block_f != block0:
                    raise AssertionError(
                        f"{kit_id}: cell ({cx},{cy}) mutated in frame {fi}; expected static"
                    )


# ==============================================================================
# 1. bd-v6-bld-blizzard-log-shelter (5x4 = 80x64, 8 frames, door at (2,3))
# ==============================================================================


def _draw_snow_pillow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top_fn,
    y_bot_fn,
    *,
    seed: int = 11,
    layered_creases: bool = False,
) -> None:
    """Sculpted alpine snow pillow with sunlit top-left crown, cool creases & soft edge contour."""
    for x in range(x0, x1 + 1):
        yt = int(round(y_top_fn(x)))
        yb = int(round(y_bot_fn(x)))
        if yb < yt:
            continue
        span = max(1, yb - yt)
        for y in range(yt, yb + 1):
            t = (y - yt) / span
            h = hash2d(x, y, seed)
            if y == yt:
                c = rc("coolwhite", 2) if x > (x0 + x1) // 2 + 8 else rc("white", 3)
            elif y == yb:
                c = rc("coolwhite", 1)
            elif y == yb - 1:
                c = rc("coolwhite", 3 if (h & 3) == 0 else 2)
            else:
                sun_bias = -0.18 * ((x - x0) / max(1, x1 - x0))
                val = 1.0 - t + sun_bias
                if val > 0.62:
                    c = rc("white", 6 if (h % 5 != 0) else 5)
                elif val > 0.36:
                    c = rc("white", 5 if (h & 1) == 0 else 4)
                elif val > 0.14:
                    c = rc("coolwhite", 4)
                else:
                    c = rc("coolwhite", 3)
                # Wind-drifted pillow layer creases on wide roofs
                if layered_creases:
                    crease1 = yt + int(round(5.0 + 1.1 * math.sin(x * 0.21 + 0.4)))
                    crease2 = yt + int(round(11.0 + 1.2 * math.sin(x * 0.18 + 2.1)))
                    if (y == crease1 and (x // 3) % 3 != 0) or (y == crease2 and (x // 4) % 3 != 1):
                        c = rc("coolwhite", 4 if x < 42 else 3)
            cv.px(x, y, c)


def build_blizzard_log_shelter() -> list[Canvas]:
    w, h, n_frames = 80, 64, 8
    base = Canvas(w, h)

    # 1. Ground contact shadow across 5-tile footprint
    draw_ground_shadow(base, 39.5, 59.0, 37.5, 4.2, outer=rc("coolwhite", 1), inner=rc("pavement", 0))
    base.hline(7, 73, 61, rc("pavement", 1))

    # 2. Snow-covered stone plinth foundation (x=8..71, y=53..60)
    fill_ashlar(base, 8, 53, 71, 60, ramp="stone", base=3, course_h=4, block_w=7, seed=401)

    # 3. Horizontal round-log cabin walls (x=9..70, y=32..56)
    for y in range(32, 57):
        log_idx = (y - 32) // 4
        ly = (y - 32) % 4
        for x in range(9, 71):
            lh = hash2d(x // 3, log_idx, 405)
            shade = 1 if x > 54 else 0
            if y < 35:
                shade += 1
            if ly == 0:
                c = rc("cedar", max(2, 4 - shade + (1 if (lh % 4 == 0 and x < 34) else 0)))
            elif ly == 1:
                c = rc("wood", max(2, 5 - shade - (lh & 1)))
            elif ly == 2:
                c = rc("wood", max(1, 3 - shade))
            else:
                c = rc("darkwood", max(1, 2 - (1 if shade > 0 else 0)))
            base.px(x, y, c)
    base.vline(8, 33, 56, rc("darkwood", 0))
    base.vline(71, 33, 56, rc("darkwood", 0))

    # 4. Interlocking saddle-notched round log ends (quoining) at left (x=5..10) & right (x=69..74)
    for log_idx in range(6):
        cy = 34 + log_idx * 4
        lx0 = 5 if log_idx % 2 == 0 else 6
        rx1 = 74 if log_idx % 2 == 0 else 73
        base.rect(lx0, cy - 1, 10, cy + 1, rc("darkwood", 2))
        base.hline(lx0, 10, cy - 2, rc("darkwood", 0))
        base.hline(lx0, 10, cy + 2, rc("darkwood", 0))
        base.vline(lx0 - 1, cy - 1, cy + 1, rc("darkwood", 0))
        base.rect(lx0, cy - 1, lx0 + 2, cy + 1, rc("cedar", 5))
        base.px(lx0 + 1, cy, rc("cedar", 3))
        base.px(lx0, cy - 1, rc("cedar", 6))

        base.rect(69, cy - 1, rx1, cy + 1, rc("darkwood", 1))
        base.hline(69, rx1, cy - 2, rc("darkwood", 0))
        base.hline(69, rx1, cy + 2, rc("darkwood", 0))
        base.vline(rx1 + 1, cy - 1, cy + 1, rc("darkwood", 0))
        base.rect(rx1 - 2, cy - 1, rx1, cy + 1, rc("cedar", 4))
        base.px(rx1 - 1, cy, rc("wood", 3))

    # 5. Main 3/4 Pitched Roof Structure & Thick Snow Blanket (x=3..76, y=13..35)
    base.rect(4, 31, 75, 34, rc("darkwood", 1))
    base.hline(4, 75, 34, rc("darkwood", 0))
    for rx in range(7, 74, 5):
        base.rect(rx, 33, rx + 1, 35, rc("wood", 3 if rx < 42 else 2))
        base.px(rx, 33, rc("cedar", 4))

    def _main_roof_top(x: int) -> float:
        if x < 9:
            return 14.0 + (9 - x) * 2.2
        if x > 70:
            return 14.0 + (x - 70) * 2.2
        return 13.3 + 0.6 * math.sin(x * 0.14)

    def _main_roof_bot(x: int) -> float:
        return 32.2 + 1.1 * math.sin(x * 0.45 + 0.7)

    _draw_snow_pillow(base, 3, 76, _main_roof_top, _main_roof_bot, seed=419, layered_creases=True)

    # 6. Stone Chimney emerging through right snow slope (x=58..69, y=10..26)
    fill_ashlar(base, 58, 12, 69, 25, ramp="ibushi", base=3, course_h=4, block_w=5, seed=411, contour=False)
    for y in range(13, 25):
        for x in range(59, 69):
            if hash2d(x, y, 412) % 6 == 0:
                base.px(x, y, rc("stone", 4 if x < 64 else 2))
    base.vline(58, 12, 25, rc("ibushi", 0))
    base.vline(69, 12, 25, rc("kuro", 0))
    # Corbel cap & snow rim at y=10..13 (smoke rises strictly in y=0..9 -> (3,0)/(4,0)!)
    base.rect(57, 11, 70, 13, rc("ibushi", 2))
    base.vline(57, 11, 13, rc("ibushi", 0))
    base.vline(70, 11, 13, rc("kuro", 0))
    base.hline(58, 69, 10, rc("white", 6))
    base.hline(58, 62, 11, rc("white", 5))
    base.hline(65, 69, 11, rc("coolwhite", 3))
    base.rect(61, 10, 66, 11, rc("kuro", 0))
    # Snow collar banked around chimney base on roof
    base.hline(57, 70, 25, rc("white", 5))
    base.hline(58, 69, 26, rc("coolwhite", 3))

    # 7. Central Entrance Gable Dormer / Porch Hood over (2,3) Door (x=27..52, y=17..38)
    for y in range(18, 37):
        half = int((y - 17) * 0.72)
        gx0, gx1 = 39 - half, 40 + half
        if y >= 21:
            for x in range(gx0 + 2, gx1 - 1):
                ly = (y - 21) % 3
                base.px(x, y, rc("wood", 4 if ly == 0 else (3 if ly == 1 else 1)))
        base.px(gx0 + 1, y, rc("darkwood", 0))
        base.px(gx0 + 2, y, rc("cedar", 4))
        base.px(gx1 - 1, y, rc("darkwood", 0))
        base.px(gx1 - 2, y, rc("wood", 2))
        for sy in range(y - 3, y + 1):
            base.px(gx0, sy, rc("white", 6 if sy < y - 1 else 4))
            base.px(gx0 - 1, sy + 1, rc("white", 5))
            base.px(gx1, sy, rc("coolwhite", 4 if sy < y - 1 else 2))
            base.px(gx1 + 1, sy + 1, rc("coolwhite", 3))
    base.hline(26, 53, 36, rc("darkwood", 1))
    base.hline(26, 53, 37, rc("darkwood", 0))
    # Warm round attic lantern window in central gable (x=37..42, y=25..30)
    base.rect(37, 25, 42, 30, rc("darkwood", 0))
    base.rect(38, 26, 41, 29, rc("orange", 4))
    base.px(39, 27, rc("yellow", 5))
    base.px(40, 27, rc("yellow", 4))
    base.hline(37, 42, 31, rc("white", 5))

    # 8. Sparkling Icicles hanging from main eaves & gable tips
    for ix in [6, 9, 13, 16, 20, 24, 27, 52, 55, 59, 64, 68, 72, 74]:
        ih = 2 + (hash2d(ix, 0, 431) % 4)
        ey = int(round(_main_roof_bot(ix)))
        for dy in range(ih):
            c = rc("white", 6) if dy == 0 else (rc("glass", 6) if dy == 1 else rc("glass", 5 - min(2, dy - 1)))
            base.px(ix, ey + dy, c)

    # 9. Sturdy Cabin Plank Door centered in cell (2,3) (x=32..47, y=48..63)
    base.rect(32, 38, 47, 60, rc("darkwood", 0))
    base.rect(33, 39, 34, 59, rc("wood", 3))
    base.vline(33, 39, 59, rc("cedar", 4))
    base.rect(45, 39, 46, 59, rc("wood", 2))
    base.rect(33, 39, 46, 40, rc("cedar", 4))
    fill_wood_planks(base, 35, 41, 44, 59, ramp="wood", base=3, plank_size=3, vertical=True, seed=440)
    base.hline(35, 39, 44, rc("steel", 2))
    base.px(36, 44, rc("steel", 4))
    base.hline(35, 39, 54, rc("steel", 2))
    base.px(36, 54, rc("steel", 4))
    base.rect(42, 49, 43, 51, rc("yellow", 4))
    base.px(42, 49, rc("yellow", 5))
    # Frost-rimmed glowing transom peep-window in upper door (x=37..42, y=42..45)
    base.rect(37, 42, 42, 45, rc("darkwood", 0))
    base.rect(38, 43, 41, 44, rc("orange", 5))
    base.px(39, 43, rc("yellow", 5))
    # Hanging brass storm lantern beside door post (x=30..32, y=42..45)
    base.px(31, 41, rc("steel", 2))
    base.rect(30, 42, 32, 45, rc("darkwood", 0))
    base.px(31, 43, rc("yellow", 5))
    base.px(31, 44, rc("orange", 4))
    # Swept granite threshold step at (2,3) entrance (x=32..47, y=59..62)
    fill_stone_top(base, 32, 59, 47, 62, ramp="stone", base=5, slab_w=6, slab_h=3, seed=445)
    base.hline(34, 45, 59, rc("orange", 3))

    # 10. Warm Orange Hearth-Glow Windows
    base.rect(50, 38, 65, 49, rc("darkwood", 0))
    base.frame(51, 39, 64, 48, rc("cedar", 3))
    for wy in range(40, 48):
        for wx in range(52, 64):
            dist = abs(wx - 57.5) + abs(wy - 44.5)
            if dist < 2.8:
                wc = rc("yellow", 5)
            elif dist < 5.0:
                wc = rc("yellow", 4) if wy < 45 else rc("orange", 5)
            elif dist < 7.2:
                wc = rc("orange", 4)
            else:
                wc = rc("red", 3)
            base.px(wx, wy, wc)
    base.vline(57, 40, 47, rc("darkwood", 1))
    base.vline(58, 40, 47, rc("darkwood", 0))
    base.hline(52, 63, 43, rc("darkwood", 1))
    base.hline(49, 66, 49, rc("wood", 3))
    base.hline(50, 65, 48, rc("white", 6))
    base.hline(49, 66, 49, rc("coolwhite", 4))

    base.rect(14, 36, 24, 43, rc("darkwood", 0))
    base.rect(15, 37, 23, 42, rc("orange", 4))
    base.rect(16, 38, 21, 40, rc("yellow", 4))
    base.px(17, 38, rc("yellow", 5))
    base.vline(19, 37, 42, rc("darkwood", 0))
    base.hline(15, 23, 39, rc("darkwood", 0))
    base.hline(13, 25, 43, rc("white", 5))

    # 11. Stacked Split Firewood under Left Eaves (x=9..28, y=44..58)
    base.vline(10, 45, 58, rc("darkwood", 1))
    base.vline(27, 45, 58, rc("darkwood", 1))
    base.hline(9, 28, 45, rc("cedar", 4))
    base.hline(9, 28, 44, rc("white", 6))
    base.rect(11, 46, 26, 58, rc("darkwood", 0))
    for row_i, ly in enumerate((56, 53, 50, 47)):
        stagger = 1 if row_i % 2 == 1 else 0
        for lx in range(11 + stagger, 25, 3):
            if lx + 2 > 26:
                break
            eh = hash2d(lx, row_i, 460)
            face_c = rc("cedar", 6 if eh % 3 == 0 else 5)
            core_c = rc("cream", 5) if eh % 2 == 0 else rc("cedar", 4)
            base.rect(lx, ly, lx + 1, ly + 1, face_c)
            base.px(lx, ly, core_c)
            base.px(lx + 2, ly + 1, rc("wood", 2))

    # 12. Snow-Banked Foundation Drifts + Leaning Snow Shovel
    _draw_snow_pillow(
        base,
        4,
        31,
        lambda x: 56.2 - 1.8 * math.sin((x - 4) / 27.0 * math.pi),
        lambda x: 60.6 + 0.5 * math.sin(x * 0.5),
        seed=471,
    )
    _draw_snow_pillow(
        base,
        48,
        75,
        lambda x: 55.4 - 2.2 * math.sin((x - 48) / 27.0 * math.pi),
        lambda x: 60.6 + 0.5 * math.cos(x * 0.5),
        seed=477,
    )
    base.line(69, 46, 68, 55, rc("cedar", 5))
    base.px(69, 46, rc("wood", 2))
    base.rect(67, 55, 70, 58, rc("steel", 3))
    base.hline(67, 70, 55, rc("steel", 5))
    base.frame(66, 55, 71, 59, rc("steel", 0))
    base.hline(67, 70, 59, rc("white", 6))

    # 13. 8-Frame Separated Cozy Smoke Puffs STRICTLY in (3,0) & (4,0) -> x=48..79, y=0..15!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = f / n_frames
        # 3 distinct separated round smoke puffs rising from chimney flue (anchor inn style!)
        for p_idx in range(3):
            u = (phase + p_idx / 3.0) % 1.0
            px_c = 63.5 + (u ** 1.15) * 11.5 + math.sin((u * 1.5 + phase) * 2.0 * math.pi) * 0.8
            py_c = 8.6 - u * 7.2
            rad = 1.45 if u < 0.30 else (1.95 if u < 0.72 else 1.25)
            x_min = max(48, int(math.floor(px_c - rad - 1)))
            x_max = min(79, int(math.ceil(px_c + rad + 1)))
            y_min = max(0, int(math.floor(py_c - rad - 1)))
            y_max = min(9, int(math.ceil(py_c + rad + 1)))
            for y in range(y_min, y_max + 1):
                for x in range(x_min, x_max + 1):
                    d2 = (x - px_c) ** 2 + (y - py_c) ** 2
                    if d2 > rad * rad:
                        continue
                    if u > 0.82 and (x + y + f) % 2 == 1 and d2 > 0.6:
                        continue
                    light = -(x - px_c) - (y - py_c)
                    if d2 > (rad - 0.55) ** 2 and light <= 0:
                        sc = rc("coolwhite", 1 if u < 0.65 else 2)
                    elif light > rad * 0.25:
                        sc = rc("white", 6 if u < 0.7 else 5)
                    else:
                        sc = rc("coolwhite", 4 if u < 0.6 else 3)
                    cv.px(x, y, sc)
        frames.append(cv)

    _assert_static_cells("bd-v6-bld-blizzard-log-shelter", frames, {(3, 0), (4, 0)})
    return frames


# ==============================================================================
# 2. bd-v6-sacred-cave-blade-shrine (3x3 = 48x48, 12 frames)
# ==============================================================================


def _draw_stalagmite(
    cv: Canvas,
    cx: int,
    base_y: int,
    height: int,
    half_w: int,
    *,
    lit_side: int,
    seed: int,
) -> None:
    """Faceted cavern stalagmite (`lit_side`: +1 if light shaft is to its right, -1 if to its left)."""
    for dy in range(height):
        y = base_y - dy
        t = dy / max(1, height - 1)
        hw = max(0, int(round(half_w * (1.0 - t ** 0.82))))
        for dx in range(-hw, hw + 1):
            x = cx + dx
            h = hash2d(x, y, seed)
            if dx == -hw or dx == hw or dy == height - 1:
                if (lit_side > 0 and dx == hw and t > 0.15) or (lit_side < 0 and dx == -hw and t > 0.15):
                    c = rc("kawara", 4 if t > 0.45 else 3)
                else:
                    c = rc("kuro", 0)
            else:
                towards_light = dx * lit_side
                if towards_light > 0:
                    c = rc("kawara", 3 + (1 if (h & 3) == 0 else 0))
                elif towards_light == 0:
                    c = rc("ibushi", 2 + (h & 1))
                else:
                    c = rc("kuro", 1 + (1 if (h & 3) == 0 else 0))
            cv.px(x, y, c)


def build_sacred_cave_blade_shrine() -> list[Canvas]:
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    # 1. Ground contact shadow & craggy fractured subterranean cave wall silhouette
    draw_ground_shadow(base, 23.5, 42.5, 21.5, 4.2, outer=rc("kuro", 1), inner=rc("kuro", 0))

    # Craggy faceted cave rim silhouette (jagged stepped rock boulders instead of smooth oval!)
    for y in range(1, 45):
        crag_l = int(round(2.0 + max(0.0, (20 - y) * 0.48) + ((hash2d(0, y // 3, 501) % 3) - 1) * 1.2))
        crag_r = int(round(45.0 - max(0.0, (20 - y) * 0.48) - ((hash2d(1, y // 3, 502) % 3) - 1) * 1.2))
        if y > 38:
            crag_l += (y - 38)
            crag_r -= (y - 38)
        crag_l = max(1, min(15, crag_l))
        crag_r = max(32, min(46, crag_r))
        for x in range(crag_l, crag_r + 1):
            if x in (crag_l, crag_r) or (y <= 2 and (x < 19 or x > 28)):
                base.px(x, y, rc("kuro", 0))
            elif x in (crag_l + 1, crag_r - 1) or y <= 4:
                # Thick outer fractured cavern rock arch rim
                base.px(x, y, rc("ibushi", 2 if x < 24 else 1))
            elif y < 29:
                wh = hash2d(x // 2, y // 3, 503)
                if abs(x - 23.5) > 13.5:
                    base.px(x, y, rc("ibushi", 2 if wh % 3 == 0 else 1))
                else:
                    base.px(x, y, rc("kuro", 1 if wh % 3 else 0))
            else:
                fh = hash2d(x // 4, y // 3, 507)
                if y % 4 == 0 or (x + (y // 4) * 3) % 7 == 0:
                    base.px(x, y, rc("kuro", 1))
                else:
                    base.px(x, y, rc("ibushi", 2 if fh % 3 == 0 else 1))

    # Jagged skylight cleft at ceiling crown (x=19..28, y=0..4)
    for y in range(0, 5):
        span = 5 - (y // 2)
        for x in range(24 - span, 24 + span):
            base.px(x, y, rc("coolwhite", 4) if abs(x - 23.5) < 2.5 else rc("kawara", 4))

    # 2. Hanging Cavern Stalactites along outer roof arch (100% static outer columns)
    for sx, sy0, sh, shw in [(6, 12, 7, 2), (10, 7, 9, 2), (13, 4, 8, 2), (34, 4, 8, 2), (37, 7, 9, 2), (41, 12, 7, 2)]:
        for dy in range(sh):
            y = sy0 + dy
            hw = max(0, int(round(shw * (1.0 - dy / max(1, sh)))))
            for dx in range(-hw, hw + 1):
                x = sx + dx
                if abs(dx) == hw or dy == sh - 1:
                    base.px(x, y, rc("kuro", 0))
                else:
                    lit = (sx < 24 and dx > 0) or (sx > 24 and dx < 0)
                    base.px(x, y, rc("kawara", 3) if lit else rc("ibushi", 1))

    # 3. Jagged Outer Stalagmites on Left (x=2..14) & Right (x=33..45) — 100% static outer columns!
    _draw_stalagmite(base, 6, 40, 17, 3, lit_side=1, seed=511)
    _draw_stalagmite(base, 11, 42, 13, 3, lit_side=1, seed=512)
    _draw_stalagmite(base, 4, 43, 9, 2, lit_side=1, seed=513)
    _draw_stalagmite(base, 41, 40, 17, 3, lit_side=-1, seed=514)
    _draw_stalagmite(base, 36, 42, 14, 3, lit_side=-1, seed=515)
    _draw_stalagmite(base, 43, 43, 9, 2, lit_side=-1, seed=516)

    for mx, my in [(8, 41), (9, 42), (12, 42), (13, 43), (34, 43), (35, 42), (39, 41)]:
        base.px(mx, my, rc("midori", 2))
        base.px(mx, my - 1, rc("moss", 2))

    # 4. Raised Stepped Ancient Stone Altar in Center (x=13..34, y=23..43)
    fill_stone_top(base, 13, 36, 34, 39, ramp="stone", base=4, slab_w=5, slab_h=3, seed=521)
    fill_ashlar(base, 13, 39, 34, 43, ramp="ibushi", base=3, course_h=3, block_w=5, seed=522)
    for cx in (13, 34):
        base.px(cx, 36, rc("kuro", 1))
        base.px(cx, 43, rc("kuro", 1))

    fill_stone_top(base, 15, 30, 32, 33, ramp="stone", base=5, slab_w=5, slab_h=3, seed=525)
    fill_ashlar(base, 15, 33, 32, 36, ramp="stone", base=3, course_h=3, block_w=5, seed=526)
    base.hline(21, 26, 34, rc("yellow", 3))
    base.px(23, 33, rc("yellow", 4))
    base.px(24, 33, rc("yellow", 4))
    base.px(23, 35, rc("yellow", 2))
    base.px(24, 35, rc("yellow", 2))

    # Sanctuary Heart-Stone (x=17..30, y=23..30)
    for y in range(23, 31):
        for x in range(17, 31):
            dx = (x - 23.5) / 7.2
            dy = (y - 27.2) / 4.6
            if dx * dx + dy * dy > 1.05:
                continue
            if dx * dx + dy * dy > 0.82:
                base.px(x, y, rc("stone", 0))
            elif y <= 26:
                base.px(x, y, rc("white", 5) if abs(x - 23.5) < 3.5 else rc("stone", 6 if x < 24 else 4))
            else:
                base.px(x, y, rc("stone", 4 if x < 23 else (3 if x < 26 else 2)))
    base.px(18, 26, rc("moss", 3))
    base.px(19, 27, rc("moss", 2))
    base.hline(21, 26, 27, rc("stone", 0))
    base.px(22, 26, rc("glass", 5))
    base.px(25, 26, rc("glass", 5))

    def _stamp_sacred_sword(cv: Canvas, glint_y: int | None = None) -> None:
        cv.vline(21, 18, 26, rc("steel", 0))
        cv.vline(26, 18, 26, rc("steel", 0))
        for by in range(18, 27):
            cv.px(22, by, rc("white", 6))
            cv.px(23, by, rc("glass", 5 if by % 2 == 0 else 6))
            cv.px(24, by, rc("coolwhite", 4))
            cv.px(25, by, rc("steel", 4))
        if glint_y is not None and 18 <= glint_y <= 25:
            cv.hline(22, 25, glint_y, rc("white", 6))
            cv.px(21, glint_y, rc("glass", 6))
            cv.px(26, glint_y, rc("glass", 6))

        cv.hline(18, 29, 16, rc("yellow", 4))
        cv.hline(19, 28, 17, rc("yellow", 3))
        cv.hline(20, 27, 18, rc("orange", 2))
        cv.px(18, 15, rc("yellow", 5))
        cv.px(19, 15, rc("white", 6))
        cv.px(28, 15, rc("yellow", 5))
        cv.px(29, 15, rc("yellow", 4))
        cv.px(17, 15, rc("yellow", 0))
        cv.px(30, 15, rc("yellow", 0))
        cv.hline(18, 20, 18, rc("yellow", 0))
        cv.hline(27, 29, 18, rc("yellow", 0))
        cv.rect(23, 15, 24, 17, rc("blue", 4))
        cv.px(23, 16, rc("glass", 6))
        cv.px(24, 17, rc("blue", 2))

        cv.vline(22, 11, 14, rc("navy", 0))
        cv.vline(25, 11, 14, rc("navy", 0))
        for gy in range(11, 15):
            if gy == 13:
                cv.px(23, gy, rc("yellow", 5))
                cv.px(24, gy, rc("yellow", 3))
            else:
                cv.px(23, gy, rc("blue", 4))
                cv.px(24, gy, rc("blue", 2))

        cv.hline(22, 25, 8, rc("yellow", 0))
        cv.rect(22, 9, 25, 10, rc("yellow", 4))
        cv.px(21, 9, rc("yellow", 0))
        cv.px(26, 9, rc("yellow", 0))
        cv.px(22, 9, rc("white", 6))
        cv.px(23, 9, rc("glass", 6))
        cv.px(24, 9, rc("yellow", 5))

    _stamp_sacred_sword(base)

    # 5. 12-Frame Heavenly Light Cone & Golden Dust Motes STRICTLY in dx=1 (x=16..31, y=0..30)!
    mote_anchors = [
        (18.2, 24.5, 0.00),
        (28.8, 23.5, 0.17),
        (19.5, 13.5, 0.34),
        (27.8, 12.0, 0.52),
        (20.5, 7.5, 0.69),
        (26.5, 6.5, 0.85),
    ]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        sway = 0.6 * math.sin(phase)

        # Wide fanning celestial light shaft from ceiling cleft (x=19..28, y=0) to altar (x=16..31, y=28)
        for y in range(0, 29):
            t = y / 28.0
            half_beam = 4.2 + t * 3.8
            beam_cx = 23.5 + sway * (0.25 + 0.75 * t)
            for x in range(16, 32):
                dist = abs(x - beam_cx)
                if dist > half_beam:
                    continue
                ray_wave = math.sin((x - beam_cx) * 1.15 + phase - y * 0.14)
                if y <= 23:
                    if dist < half_beam * 0.42 and ray_wave > -0.25:
                        cv.px(x, y, rc("coolwhite", 4 if y < 10 else 3))
                    elif dist < half_beam * 0.78 and ray_wave > -0.45:
                        cv.px(x, y, rc("kawara", 4 if y < 14 else 3))
                    else:
                        cv.px(x, y, rc("kawara", 2))
                else:
                    if dist < half_beam * 0.68 and cv.get(x, y) != rc("stone", 0):
                        cv.px(x, y, rc("cream", 6 if dist < 3.0 else 5))

        glint_y = 18 + (f % 8) if f < 8 else None
        _stamp_sacred_sword(cv, glint_y=glint_y)

        if f in (1, 2, 3):
            draw_sparkle(cv, 22, 19, 2 if f == 2 else 1, core=rc("white", 6), arm=rc("yellow", 5))
        elif f in (7, 8):
            draw_sparkle(cv, 23, 9, 1, core=rc("white", 6), arm=rc("glass", 6))

        # 6 floating golden & starlight motes around the sword inside (x=17..30, y=2..29)
        for mx0, my0, off in mote_anchors:
            u = ((f / n_frames) + off) % 1.0
            mx = max(17, min(30, int(round(mx0 + math.sin(phase + off * 9.0) * 1.0))))
            my = max(2, min(29, int(round(my0 - u * 5.5))))
            if 21 <= mx <= 26 and 8 <= my <= 26:
                continue
            if u < 0.85:
                mc = rc("white", 6) if (0.20 < u < 0.50) else rc("yellow", 5 if u < 0.70 else 4)
                cv.px(mx, my, mc)

        frames.append(cv)

    _assert_static_cells("bd-v6-sacred-cave-blade-shrine", frames, {(1, 0), (1, 1)})
    return frames


# ==============================================================================
# 3. bd-v6-frozen-waterfall-cliff (3x4 = 48x64, 12 frames)
# ==============================================================================


def _draw_ice_curtain(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    y_base: int,
    *,
    seed: int,
) -> None:
    """Sculpted tiered curtain of vertical pale-cyan & sapphire icicle ribs with pointed tips."""
    for x in range(x0, x1 + 1):
        col_h = hash2d(x, 0, seed)
        tip_len = 2 + (col_h % 5) + (2 if (x - x0) % 3 == 1 else 0)
        yb = y_base + tip_len
        yt = y_top + (1 if (x in (x0, x1)) else 0)
        rib = (x - x0) % 3
        for y in range(yt, yb + 1):
            if y == yt:
                c = rc("white", 6) if x < (x0 + x1) // 2 + 2 else rc("coolwhite", 5)
            elif y == yb:
                c = rc("glass", 5 if rib == 0 else 4)
            elif y >= y_base:
                c = rc("white", 6) if rib == 0 and y == y_base else rc("glass", 6 if rib == 0 else (4 if rib == 1 else 3))
            else:
                t = (y - yt) / max(1, y_base - yt)
                if x == x0:
                    c = rc("glass", 2)
                elif x == x1:
                    c = rc("blue", 1)
                elif rib == 0:
                    c = rc("white", 6) if (t < 0.35 or (y + x) % 5 == 0) else rc("glass", 6)
                elif rib == 1:
                    c = rc("coolwhite", 5) if t < 0.22 else rc("glass", 5 if (y % 4 != 0) else 4)
                else:
                    c = rc("glass", 3 if t < 0.6 else 2)
            cv.px(x, y, c)


def build_frozen_waterfall_cliff() -> list[Canvas]:
    w, h, n_frames = 48, 64, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow at cliff & plunge pool base
    draw_ground_shadow(base, 23.5, 58.5, 21.5, 4.0, outer=rc("coolwhite", 1), inner=rc("ibushi", 0))

    # 2. Sheer Staggered Mountain Crag Walls (x=2..45, y=3..59 — zero ruler-straight grid!)
    for y in range(3, 60):
        left_x = 3 + (3 if y < 7 else (1 if y < 12 else 0)) + (hash2d(0, y // 3, 601) % 3) - 1
        right_x = 44 - (3 if y < 7 else (1 if y < 12 else 0)) - (hash2d(1, y // 3, 602) % 3) + 1
        if y > 54:
            left_x += (y - 54)
            right_x -= (y - 54)
        left_x = max(2, left_x)
        right_x = min(45, right_x)
        # Organic stepped rock strata offset per tier so crevices jog naturally
        tier = y // 8
        jog = ((tier * 3) % 4) - 1
        for x in range(left_x, right_x + 1):
            if x == left_x:
                base.px(x, y, rc("ibushi", 0))
                continue
            if x == right_x:
                base.px(x, y, rc("kuro", 0))
                continue
            sx = x + jog
            strata_x = sx // 5
            sh = hash2d(strata_x, tier, 605)
            ph = hash2d(x, y, 607)
            if y % 8 == (strata_x % 3) and (ph & 3) != 0:
                idx = 1
            elif sx % 5 == 0:
                idx = 1 if x > 24 else 2
            elif sx % 5 == 1 and x < 30:
                idx = 4 + (1 if (sh % 3 == 0 and y < 38) else 0)
            else:
                idx = 3 if x < 24 else 2
                if (ph & 7) == 0:
                    idx += 1
                elif (ph & 7) == 1:
                    idx -= 1
            ramp_name = "kawara" if ((strata_x + tier) % 2 == 0) else "ibushi"
            base.px(x, y, rc(ramp_name, max(0, min(6, idx))))

    # Deep shadowed gorge channel behind the frozen waterfall (x=15..32, y=10..52)
    for y in range(10, 52):
        for x in range(15, 33):
            base.px(x, y, rc("navy", 0) if abs(x - 23.5) < 6.5 else rc("ibushi", 0))

    # 3. 3/4 Snow-Capped Cliff Crown & Frozen Upper Stream Channel (y=2..14)
    _draw_snow_pillow(
        base,
        4,
        17,
        lambda x: 3.0 + max(0, 9 - x) * 0.7,
        lambda x: 12.2 + 0.9 * math.sin(x * 0.6),
        seed=611,
    )
    _draw_snow_pillow(
        base,
        30,
        43,
        lambda x: 3.0 + max(0, x - 38) * 0.7,
        lambda x: 12.2 + 0.9 * math.cos(x * 0.6),
        seed=613,
    )
    for y in range(3, 13):
        for x in range(17, 31):
            if x in (17, 30):
                base.px(x, y, rc("coolwhite", 3))
            elif (x + y) % 5 == 0:
                base.px(x, y, rc("white", 6))
            else:
                base.px(x, y, rc("glass", 5 if x < 24 else 4))
    base.hline(17, 30, 3, rc("coolwhite", 2))

    # Asymmetric natural snow-draped crag ledges (staggered heights on left & right!)
    _draw_snow_pillow(
        base, 4, 13,
        lambda x: 20.5 + 0.25 * (x - 4),
        lambda x: 23.8 + 0.7 * math.sin(x * 0.8),
        seed=617,
    )
    _draw_snow_pillow(
        base, 34, 43,
        lambda x: 25.0 - 0.2 * (x - 34),
        lambda x: 28.0 + 0.6 * math.cos(x * 0.8),
        seed=618,
    )
    _draw_snow_pillow(
        base, 5, 14,
        lambda x: 36.2 - 0.2 * (x - 5),
        lambda x: 39.2 + 0.6 * math.sin(x * 0.7),
        seed=619,
    )
    _draw_snow_pillow(
        base, 33, 42,
        lambda x: 39.5 + 0.2 * (x - 33),
        lambda x: 42.5 + 0.6 * math.cos(x * 0.7),
        seed=620,
    )
    for ix, iy in [(6, 24), (10, 25), (36, 28), (40, 28), (8, 40), (38, 43)]:
        base.px(ix, iy, rc("glass", 6))
        base.px(ix, iy + 1, rc("glass", 4))

    # Frost-covered alpine dwarf-pine tuft on top-left shoulder
    for py, px0, px1 in [(3, 8, 9), (4, 7, 10), (5, 6, 11), (6, 7, 10), (7, 5, 12), (8, 6, 11)]:
        for px in range(px0, px1 + 1):
            if py in (3, 4, 7) and px <= (px0 + px1) // 2 + 1:
                base.px(px, py, rc("white", 6))
            else:
                base.px(px, py, rc("midori", 3 if px < 9 else 1))

    # 4. Three Tiered Curtains of Faceted Pale-Cyan & Sapphire Icicles (x=15..32, y=11..52)
    _draw_ice_curtain(base, 17, 30, 11, 22, seed=631)
    base.hline(16, 31, 26, rc("navy", 1))
    _draw_ice_curtain(base, 15, 32, 25, 37, seed=635)
    base.hline(16, 31, 42, rc("navy", 1))
    _draw_ice_curtain(base, 16, 31, 40, 50, seed=639)

    # 5. 3/4 Frozen Plunge Pool & Snow-Rimmed Boulders at Bottom (x=8..39, y=49..61)
    for y in range(49, 61):
        for x in range(8, 40):
            dx = (x - 23.5) / 15.5
            dy = (y - 55.0) / 5.5
            d2 = dx * dx + dy * dy
            if d2 > 1.08:
                continue
            if d2 > 0.72:
                if y < 55 or (x + y) % 3 != 0:
                    base.px(x, y, rc("white", 6 if x < 24 and y < 56 else 4))
                else:
                    base.px(x, y, rc("coolwhite", 3 if y < 59 else 1))
            else:
                if ((x + y * 2) % 9 == 0) or (y == 53 and 17 <= x <= 30):
                    base.px(x, y, rc("white", 6))
                elif (x - y) % 7 == 0:
                    base.px(x, y, rc("coolwhite", 5))
                elif d2 < 0.32:
                    base.px(x, y, rc("glass", 5))
                else:
                    base.px(x, y, rc("glass", 4 if x < 25 else 3))
    for x in range(11, 37):
        if base.get(x, 60)[3] != 0:
            base.px(x, 61, rc("ibushi", 0))

    # 6. 12-Frame Crystalline Ice Sparkles STRICTLY in (1,1)..(1,2) -> x=16..31, y=16..47!
    sparkle_tracks = [
        (19, 18, 0),
        (26, 20, 2),
        (22, 28, 5),
        (28, 31, 8),
        (18, 36, 1),
        (24, 39, 7),
    ]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        # Staggered diagonal ice-facet refraction glints along individual icicle ribs (never a flat bar!)
        band_y = int((f / n_frames) * 32)
        for rx, phase_shift in ((18, 0), (21, 9), (24, 18), (27, 5), (30, 14)):
            for dy in range(3):
                ry = 16 + ((band_y + phase_shift + dy) % 32)
                if 16 <= ry <= 47 and cv.get(rx, ry)[3] != 0:
                    cv.px(rx, ry, rc("white", 6) if dy < 2 else rc("glass", 6))

        for sx, sy0, f_off in sparkle_tracks:
            age = (f - f_off) % n_frames
            sy = sy0 + (age // 2)
            if age in (0, 1, 2, 3) and 17 <= sx <= 30 and 17 <= sy <= 46:
                draw_sparkle(
                    cv,
                    sx,
                    sy,
                    2 if age in (1, 2) else 1,
                    core=rc("white", 6),
                    arm=rc("glass", 6),
                )

        frames.append(cv)

    _assert_static_cells("bd-v6-frozen-waterfall-cliff", frames, {(1, 1), (1, 2)})
    return frames


# ==============================================================================
# 4. bd-v6-lotus-ring-pedestal (1x2 = 16x32, 12 frames)
# ==============================================================================


def build_lotus_ring_pedestal() -> list[Canvas]:
    w, h, n_frames = 16, 32, 12
    base = Canvas(w, h)

    # --- Bottom cell (0,1) y=16..31: 100% STATIC carved white-marble display column ---
    draw_ground_shadow(base, 7.5, 29.0, 6.2, 2.0, outer=rc("coolwhite", 1), inner=rc("stone", 0))

    base.rect(2, 27, 13, 29, rc("coolwhite", 0))
    base.hline(3, 12, 27, rc("white", 6))
    base.hline(3, 12, 28, rc("coolwhite", 3))
    base.px(3, 28, rc("white", 5))
    base.px(12, 28, rc("coolwhite", 2))
    base.hline(3, 12, 25, rc("coolwhite", 0))
    base.hline(4, 11, 25, rc("white", 5))
    base.hline(4, 11, 26, rc("yellow", 3))
    base.px(5, 26, rc("yellow", 5))
    base.px(3, 26, rc("coolwhite", 0))
    base.px(12, 26, rc("coolwhite", 0))

    # Slender fluted white-marble shaft (x=4..11, y=18..24)
    for y in range(18, 25):
        base.px(4, y, rc("coolwhite", 0))
        base.px(5, y, rc("white", 6))
        base.px(6, y, rc("coolwhite", 3))
        base.px(7, y, rc("white", 5))
        base.px(8, y, rc("white", 4))
        base.px(9, y, rc("coolwhite", 2))
        base.px(10, y, rc("coolwhite", 3))
        base.px(11, y, rc("coolwhite", 0))

    # Carved marble capital & gilt necking ring (x=3..12, y=15..17; y=15 is inside top cell, kept untouched!)
    base.hline(4, 11, 17, rc("yellow", 4))
    base.px(4, 17, rc("yellow", 1))
    base.px(11, 17, rc("yellow", 1))
    base.rect(3, 15, 12, 16, rc("coolwhite", 0))
    base.hline(4, 11, 15, rc("white", 6))
    base.hline(4, 11, 16, rc("coolwhite", 4))
    base.px(4, 16, rc("white", 5))

    # --- Top cell (0,0) y=0..15: Open Royal-Blue Velvet Ring Box & Mirrored-Lotus Silver Ring ---
    def _stamp_ring_box(cv: Canvas) -> None:
        # Upright hinged royal-blue velvet lid (x=4..11, y=5..9) — rich deep sapphire so silver lotus pops!
        cv.rect(4, 5, 11, 9, rc("navy", 0))
        cv.hline(5, 10, 5, rc("blue", 4))
        cv.rect(5, 6, 10, 8, rc("blue", 2))     # Rich royal-blue velvet inner cushion
        cv.hline(6, 9, 6, rc("blue", 3))        # Velvet sheen
        cv.px(5, 6, rc("yellow", 4))            # Brass corner accent
        cv.px(10, 6, rc("yellow", 3))

        # Plush royal-blue velvet lower box base (x=3..12, y=10..14)
        cv.rect(3, 10, 12, 14, rc("navy", 0))
        cv.rect(4, 10, 11, 12, rc("blue", 3))   # Velvet ring-cushion top plane
        cv.hline(5, 10, 11, rc("blue", 1))      # Velvet ring slot shadow
        cv.hline(4, 11, 13, rc("blue", 2))      # Front box face
        cv.px(4, 11, rc("blue", 4))
        # Tiny golden front clasp at (7..8, 13)
        cv.px(7, 13, rc("yellow", 5))
        cv.px(8, 13, rc("yellow", 3))

        # Delicate Silver Band & Sculpted Mirrored-Lotus Blossom (x=5..10, y=8..12)
        # Silver ring band loop nestled in blue velvet slot
        cv.px(5, 11, rc("white", 5))
        cv.px(10, 11, rc("coolwhite", 4))
        cv.px(6, 12, rc("white", 6))
        cv.px(7, 12, rc("coolwhite", 4))
        cv.px(8, 12, rc("coolwhite", 4))
        cv.px(9, 12, rc("coolwhite", 3))
        # Sculpted mirrored-lotus flower crowning the ring at (6..9, 8..10)
        cv.px(6, 9, rc("glass", 6))    # Left mirrored petal
        cv.px(9, 9, rc("glass", 5))    # Right mirrored petal
        cv.px(7, 10, rc("coolwhite", 5))
        cv.px(8, 10, rc("coolwhite", 4))
        cv.px(7, 9, rc("white", 6))    # Bright silver lotus heart
        cv.px(8, 9, rc("white", 6))
        cv.px(7, 8, rc("white", 6))    # Central lotus apex petal

    _stamp_ring_box(base)

    # 12-Frame Delicate Starlight Glint strictly in top cell (0,0) -> y=0..14!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        _stamp_ring_box(cv)

        # Crisp jewel starlight glint perched on the upper-left tip of the lotus so box & band stay 100% readable!
        if f == 0:
            cv.px(6, 7, rc("glass", 6))
        elif f == 1:
            draw_sparkle(cv, 6, 7, 1, core=rc("white", 6), arm=rc("glass", 6))
            cv.px(6, 6, rc("glass", 6))
        elif f == 2:
            # Canonical rep_frame=2: crisp jewel twinkle above-left of the lotus!
            draw_sparkle(cv, 5, 6, 2, core=rc("white", 6), arm=rc("glass", 6))
            cv.px(7, 8, rc("white", 6))
        elif f == 3:
            draw_sparkle(cv, 5, 6, 1, core=rc("white", 6), arm=rc("coolwhite", 5))
        elif f == 4:
            cv.px(5, 5, rc("glass", 5))

        # Secondary subtle glint on the right silver band rim + rising starlight mote (frames 6..10)
        if f in (6, 7, 8):
            draw_sparkle(
                cv,
                10,
                8,
                2 if f == 7 else 1,
                core=rc("white", 6),
                arm=rc("yellow", 5),
            )
        if 4 <= f <= 9:
            my = 4 - ((f - 4) // 2)
            mx = 8 + ((f - 4) % 2)
            if 1 <= my <= 4:
                cv.px(mx, my, rc("white", 6) if f < 7 else rc("glass", 5))

        frames.append(cv)

    _assert_static_cells("bd-v6-lotus-ring-pedestal", frames, {(0, 0)})
    return frames


# ==============================================================================
# 5. bd-v6-hot-pot-hearth-table (2x2 = 32x32, 8 frames)
# ==============================================================================


def _draw_wooden_stew_bowl(cv: Canvas, x0: int, y0: int) -> None:
    """5x4 turned wooden winter soup bowl brimming with creamy stew & carrot fleck."""
    cv.rect(x0 + 1, y0, x0 + 3, y0 + 3, rc("wood", 1))
    cv.hline(x0, x0 + 4, y0 + 1, rc("wood", 1))
    cv.hline(x0, x0 + 4, y0 + 2, rc("wood", 2))
    cv.px(x0, y0 + 1, rc("cedar", 4))
    cv.hline(x0 + 1, x0 + 3, y0 + 1, rc("cream", 6))
    cv.px(x0 + 2, y0 + 1, rc("orange", 4))
    cv.hline(x0 + 1, x0 + 3, y0 + 2, rc("cedar", 3))


def build_hot_pot_hearth_table() -> list[Canvas]:
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Ground contact shadow beneath cabin table (y=26..30)
    draw_ground_shadow(base, 15.5, 28.0, 13.5, 2.8, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Sturdy Hewn Oak Table Legs & Under-Table Cross-Stretcher (y=20..29 — 100% static!)
    base.rect(7, 22, 8, 26, rc("darkwood", 1))
    base.rect(23, 22, 24, 26, rc("darkwood", 1))
    base.hline(6, 25, 25, rc("darkwood", 2))
    base.hline(6, 25, 26, rc("darkwood", 0))
    base.rect(3, 21, 5, 29, rc("darkwood", 0))
    base.vline(4, 21, 28, rc("wood", 4))
    base.px(4, 21, rc("cedar", 4))
    base.rect(26, 21, 28, 29, rc("darkwood", 0))
    base.vline(27, 21, 28, rc("wood", 3))

    # 3. Thick Rustic Oak Tabletop (x=2..29, y=8..21) + Front Skirt Apron (y=20..22)
    fill_wood_planks(base, 2, 8, 29, 19, ramp="cedar", base=4, plank_size=3, vertical=False, seed=701)
    base.hline(3, 28, 9, rc("cedar", 6))
    base.vline(3, 9, 18, rc("cedar", 5))
    base.hline(3, 28, 19, rc("cedar", 5))
    base.rect(2, 20, 29, 22, rc("darkwood", 0))
    base.hline(3, 28, 20, rc("wood", 3))
    base.hline(3, 28, 21, rc("wood", 2))

    # 4. Woven Straw Trivet Mat in Center (x=10..21, y=11..17)
    for y in range(11, 18):
        for x in range(10, 22):
            if ((x - 15.5) / 6.2) ** 2 + ((y - 14.2) / 3.2) ** 2 <= 1.0:
                base.px(x, y, rc("straw", 3 if (x + y) % 2 == 0 else 2))

    # 5. Four Companion Wooden Bowls & Spoons around the Pot
    _draw_wooden_stew_bowl(base, 4, 9)
    base.line(9, 11, 9, 12, rc("cedar", 5))
    _draw_wooden_stew_bowl(base, 23, 9)
    base.line(22, 11, 22, 12, rc("cedar", 5))
    _draw_wooden_stew_bowl(base, 4, 14)
    base.line(9, 16, 9, 17, rc("cedar", 6))
    _draw_wooden_stew_bowl(base, 23, 14)
    base.line(22, 16, 22, 17, rc("cedar", 5))

    # 6. Central Forged Black Cast-Iron Dutch Oven / Hot Pot (x=9..22, y=8..16)
    def _stamp_pot_and_stew(cv: Canvas, f_idx: int) -> None:
        cv.rect(9, 11, 10, 13, rc("kuro", 0))
        cv.px(9, 11, rc("steel", 3))
        cv.rect(21, 11, 22, 13, rc("kuro", 0))
        cv.px(22, 11, rc("steel", 2))

        for y in range(8, 17):
            for x in range(10, 22):
                dx = (x - 15.5) / 5.8
                dy = (y - 12.2) / 4.2
                d2 = dx * dx + dy * dy
                if d2 > 1.04:
                    continue
                if y >= 14:
                    if d2 > 0.78 or y == 16:
                        cv.px(x, y, rc("kuro", 0))
                    elif x < 14:
                        cv.px(x, y, rc("steel", 2))
                    else:
                        cv.px(x, y, rc("kuro", 1))
                elif d2 > 0.74:
                    cv.px(x, y, rc("steel", 4) if (x < 15 and y <= 10) else rc("kuro", 0))
                else:
                    cv.px(x, y, rc("cream", 5 if (x + y) % 3 != 0 else 6))

        shift = 0 if (f_idx % 4) < 2 else 1
        cv.px(13, 10, rc("orange", 4))
        cv.px(14, 10, rc("orange", 5))
        cv.px(18, 12, rc("orange", 4))
        cv.px(16, 11, rc("brick", 3))
        cv.px(17, 11, rc("cha", 4))
        cv.px(12, 12, rc("brick", 4))
        cv.px(15, 10, rc("foliage", 5))
        cv.px(14 + shift, 12, rc("foliage", 4))
        cv.px(19, 11, rc("foliage", 4))
        b1x = 13 + (f_idx % 5)
        b1y = 11 + ((f_idx // 2) % 2)
        cv.px(b1x, b1y, rc("white", 6))
        if f_idx % 2 == 0:
            cv.px(18 - (f_idx // 2), 10, rc("white", 6))

    _stamp_pot_and_stew(base, 0)

    # 7. 8-Frame Parallel Curling White Steam Wisps STRICTLY in top row y=0..15!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        _stamp_pot_and_stew(cv, f)
        phase = 2.0 * math.pi * (f / n_frames)

        # Two separated parallel S-curling steam plumes (left at x~13, right at x~18 — never crossing!)
        for wisp_i, base_x in enumerate((12.8, 18.0)):
            for sy in range(1, 8):
                # sy=7 near pot rim -> sy=1 high in cabin air
                t = (7 - sy) / 6.0
                # Break wisp into gentle rising curls with breathing gaps
                gap_phase = (sy + f + wisp_i * 3) % 5
                if gap_phase == 0 and sy <= 3:
                    continue
                sway = math.sin(phase - t * 3.4 + wisp_i * 1.8) * 1.05
                sx = int(round(base_x + sway))
                if t < 0.45:
                    cv.px(sx, sy, rc("white", 6))
                    if sy >= 6:
                        cv.px(sx + 1, sy, rc("white", 4))
                elif t < 0.78:
                    cv.px(sx, sy, rc("white", 5))
                    if sy % 2 == 0:
                        cv.px(sx + (1 if wisp_i == 0 else -1), sy, rc("coolwhite", 3))
                else:
                    cv.px(sx, sy, rc("coolwhite", 4))

        frames.append(cv)

    _assert_static_cells("bd-v6-hot-pot-hearth-table", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 6. bd-v6-party-camp-memory-log (3x2 = 48x32, 8 frames)
# ==============================================================================


def _draw_mossy_camp_log(cv: Canvas, side: str) -> None:
    """Plump 3/4 mossy fallen oak log seat on left (`x=2..14`) or right (`x=33..45`) — 100% static."""
    if side == "left":
        x0, x1 = 2, 14
        for x in range(x0, x1 + 1):
            yc = 22.8 - (x - x0) * 0.25
            yt, yb = int(round(yc - 3.5)), int(round(yc + 3.5))
            for y in range(yt, yb + 1):
                if y == yt or y == yb or x == x1:
                    cv.px(x, y, rc("darkwood", 0))
                elif y == yt + 1:
                    cv.px(x, y, rc("cedar", 5) if x > 11 else rc("wood", 5))
                elif y == yt + 2:
                    cv.px(x, y, rc("cedar", 4) if (x % 3 == 0) else rc("wood", 4))
                elif y == yb - 1:
                    cv.px(x, y, rc("darkwood", 1))
                else:
                    cv.px(x, y, rc("wood", 3 if (x + y) % 2 == 0 else 2))
        cv.vline(13, 17, 21, rc("cedar", 5))
        cv.px(14, 19, rc("orange", 3))
        # Circular cut heartwood rings at outer bottom-left butt (x=2..5, y=20..26)
        cv.rect(2, 20, 5, 26, rc("darkwood", 0))
        cv.rect(3, 21, 4, 25, rc("cedar", 5))
        cv.px(3, 22, rc("cedar", 6))
        cv.px(4, 23, rc("wood", 3))
        for mx, my in [(5, 19), (6, 19), (6, 20), (7, 19), (10, 18), (11, 18)]:
            cv.px(mx, my, rc("moss", 4 if my == 18 else 3))
    else:
        x0, x1 = 33, 45
        for x in range(x0, x1 + 1):
            yc = 19.8 + (x - x0) * 0.25
            yt, yb = int(round(yc - 3.5)), int(round(yc + 3.5))
            for y in range(yt, yb + 1):
                if y == yt or y == yb or x == x0:
                    cv.px(x, y, rc("darkwood", 0))
                elif y == yt + 1:
                    cv.px(x, y, rc("cedar", 5) if x < 36 else rc("wood", 4))
                elif y == yt + 2:
                    cv.px(x, y, rc("wood", 4 if (x % 3 == 0) else 3))
                elif y == yb - 1:
                    cv.px(x, y, rc("darkwood", 1))
                else:
                    cv.px(x, y, rc("wood", 2))
        cv.vline(34, 17, 21, rc("cedar", 5))
        cv.px(33, 19, rc("orange", 3))
        cv.rect(42, 20, 45, 26, rc("darkwood", 0))
        cv.rect(43, 21, 44, 25, rc("cedar", 4))
        cv.px(43, 22, rc("cedar", 5))
        cv.px(44, 23, rc("wood", 3))
        for mx, my in [(36, 18), (37, 18), (39, 19), (40, 19), (40, 20), (41, 20)]:
            cv.px(mx, my, rc("moss", 3 if (mx & 1) else 4))


def build_party_camp_memory_log() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadows for left log, central campfire ring, and right log
    draw_ground_shadow(base, 8.5, 25.0, 7.0, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 23.5, 25.0, 7.0, 3.4, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(base, 39.0, 25.0, 7.0, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    for gx, gy in [(3, 27), (12, 26), (35, 26), (44, 27)]:
        base.px(gx, gy, rc("foliage", 2))
        base.px(gx, gy - 1, rc("foliage", 4))

    # 2. Left Mossy Fallen Log + Vanguard's Cloak & Sword + Mage's Crescent Staff (x=1..15 — 100% STATIC!)
    _draw_mossy_camp_log(base, "left")

    # (a) Mage's Crescent Arcane Staff leaning at left end of log (x=2..8, y=4..25)
    base.line(3, 25, 6, 8, rc("wood", 1))
    base.line(4, 25, 7, 8, rc("cedar", 4))
    base.px(6, 4, rc("yellow", 5))
    base.px(7, 4, rc("yellow", 4))
    base.px(5, 5, rc("yellow", 5))
    base.px(8, 5, rc("yellow", 3))
    base.px(5, 6, rc("yellow", 4))
    base.px(5, 7, rc("yellow", 3))
    base.px(6, 8, rc("yellow", 4))
    base.px(7, 8, rc("yellow", 3))
    base.px(7, 6, rc("red", 5))
    base.px(7, 7, rc("red", 3))
    base.px(5, 10, rc("red", 4))
    base.px(4, 11, rc("red", 3))

    # (b) Vanguard's Royal-Blue & White-Trimmed Travel Cloak folded across left log (x=6..11, y=17..24)
    base.rect(6, 18, 11, 24, rc("navy", 0))
    base.rect(7, 18, 10, 23, rc("blue", 3))
    base.vline(7, 18, 22, rc("blue", 4))
    base.hline(7, 10, 17, rc("white", 6))
    base.px(8, 18, rc("yellow", 5))

    # (c) Vanguard's Blue-Hilted Silver Longsword leaning against inner-left log (x=10..15, y=7..26)
    for step in range(15):
        sy = 12 + step
        sx = 12 - (step // 6)
        base.px(sx - 1, sy, rc("steel", 0))
        base.px(sx, sy, rc("white", 6) if step < 8 else rc("coolwhite", 5))
        base.px(sx + 1, sy, rc("glass", 5) if step % 3 == 0 else rc("steel", 4))
        base.px(sx + 2, sy, rc("steel", 0))
    base.hline(10, 15, 11, rc("yellow", 4))
    base.px(10, 11, rc("yellow", 5))
    base.px(15, 11, rc("yellow", 3))
    base.hline(11, 14, 12, rc("orange", 2))
    base.px(12, 11, rc("blue", 4))
    base.px(12, 9, rc("blue", 4))
    base.px(13, 9, rc("blue", 2))
    base.px(12, 10, rc("blue", 4))
    base.px(13, 10, rc("navy", 1))
    base.rect(12, 7, 13, 8, rc("yellow", 5))

    # 3. Right Mossy Fallen Log + Priest's Gold-Cross Tome & Dwarf's Crescent Battleaxe (x=32..46 — 100% STATIC!)
    _draw_mossy_camp_log(base, "right")

    # (d) Priest's Dark Scripture Tome with Gleaming Gold Cross resting on right log (x=33..39, y=14..19)
    base.rect(33, 14, 39, 19, rc("navy", 0))
    base.rect(34, 14, 38, 17, rc("navy", 2))
    base.hline(34, 38, 18, rc("cream", 6))
    base.vline(36, 14, 17, rc("yellow", 5))
    base.hline(35, 37, 15, rc("yellow", 5))
    base.px(33, 18, rc("yellow", 3))

    # (e) Dwarf Warrior's Double-Bitted Crescent Battleaxe leaning against right log (x=38..46, y=6..26)
    for step in range(21):
        hy = 26 - step
        hx = 40 + (step // 9)
        base.px(hx, hy, rc("wood", 4))
        base.px(hx + 1, hy, rc("darkwood", 1))
    base.px(42, 6, rc("yellow", 5))
    # Flared double-crescent steel blades (wider horns at y=8..9 & y=13..14, pinched socket waist at y=11)
    blade_profile = {
        8: (38, 40, 44, 46),
        9: (38, 41, 43, 46),
        10: (39, 41, 43, 45),
        11: (40, 41, 43, 44),
        12: (39, 41, 43, 45),
        13: (38, 41, 43, 46),
        14: (38, 40, 44, 46),
    }
    for ay, (lx0, lx1, rx0, rx1) in blade_profile.items():
        base.px(lx0 - 1 if lx0 > 38 else lx0, ay, rc("steel", 0))
        for ax in range(lx0, lx1 + 1):
            if ax == lx0:
                base.px(ax, ay, rc("white", 6) if ay <= 12 else rc("coolwhite", 4))
            elif ax == lx0 + 1:
                base.px(ax, ay, rc("steel", 5))
            else:
                base.px(ax, ay, rc("steel", 3))
        for ax in range(rx0, rx1 + 1):
            if ax == rx1:
                base.px(ax, ay, rc("steel", 5) if ay <= 11 else rc("steel", 4))
            elif ax == rx1 - 1:
                base.px(ax, ay, rc("steel", 3))
            else:
                base.px(ax, ay, rc("steel", 2))
    for ax in (38, 39, 45, 46):
        base.px(ax, 7, rc("steel", 0))
        base.px(ax, 15, rc("steel", 0))
    base.rect(41, 10, 43, 12, rc("yellow", 4))
    base.px(42, 11, rc("yellow", 2))

    # 4. Central Stone-Ring Campfire Base (strictly inside dx=1: x=17..30, y=19..28)
    for y in range(20, 28):
        for x in range(18, 30):
            if ((x - 23.5) / 6.0) ** 2 + ((y - 24.0) / 3.8) ** 2 <= 1.0:
                base.px(x, y, rc("soil", 1 if y > 24 else 2))

    cobbles = [
        (18, 23), (20, 21), (24, 20), (27, 21),
        (29, 23), (27, 26), (23, 27), (19, 26),
    ]
    for cx, cy in cobbles:
        base.rect(cx - 1, cy - 1, cx + 1, cy + 1, rc("stone", 0))
        base.rect(cx - 1, cy - 1, cx, cy, rc("stone", 4))
        base.px(cx, cy - 1, rc("stone", 5))
        ix = cx + (1 if cx < 23 else (-1 if cx > 24 else 0))
        iy = cy + (1 if cy < 23 else (-1 if cy > 25 else 0))
        base.px(ix, iy, rc("cedar", 5))

    base.line(20, 25, 27, 22, rc("darkwood", 1))
    base.line(20, 22, 27, 25, rc("wood", 2))
    base.rect(22, 22, 25, 24, rc("red", 3))
    base.hline(23, 24, 23, rc("orange", 5))

    # 5. 8-Frame Dancing Campfire Flame & Rising Embers STRICTLY in dx=1 (x=16..31)!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        pulse = 1 if (f % 4 in (1, 2)) else 0
        cv.rect(22, 22, 25, 24, rc("orange", 4 + pulse))
        cv.hline(23, 24, 23, rc("yellow", 5))

        eff_h = 11 + int(round(1.4 * math.sin(phase)))
        for dy in range(eff_h):
            t = dy / max(1.0, eff_h - 1.0)
            y = 22 - dy
            sway = math.sin(phase - t * 2.5) * (1.4 * (t ** 1.15))
            fcx = 23.5 + sway
            hw = 3.8 * ((1.0 - t) ** 0.65) + (0.45 * math.sin(phase * 2.0 + t * 4.0) if t > 0.3 else 0.0)
            xa = max(17, int(math.floor(fcx - hw - 0.5)))
            xb = min(30, int(math.ceil(fcx + hw + 0.5)))
            for x in range(xa, xb + 1):
                dist = abs(x - fcx)
                if dist > hw + 0.25:
                    continue
                if dist > hw - 0.65 and t > 0.18:
                    fc = rc("maple", 2) if t > 0.72 else rc("red", 3)
                elif dist < hw * 0.35 and t < 0.45:
                    fc = rc("white", 6) if t < 0.22 else rc("yellow", 5)
                elif dist < hw * 0.65 and t < 0.72:
                    fc = rc("yellow", 4)
                else:
                    fc = rc("orange", 4 if t < 0.8 else 3)
                cv.px(x, y, fc)

        for s_i in range(2):
            u = ((f / n_frames) + s_i * 0.5) % 1.0
            sy = int(round(11.0 - u * 7.0))
            sx = int(round(23.5 + math.sin(phase + s_i * 2.7) * 2.2))
            if 18 <= sx <= 29 and 3 <= sy <= 11 and u < 0.82:
                cv.px(sx, sy, rc("yellow", 5) if u < 0.45 else rc("orange", 4))

        frames.append(cv)

    _assert_static_cells("bd-v6-party-camp-memory-log", frames, {(1, 0), (1, 1)})
    return frames


# ==============================================================================
# Batch Entry Point + Optional 4x QA Contact Sheet
# ==============================================================================


def _write_qa_sheet(qa_path: Path, built: list[tuple[str, list[Canvas]]]) -> None:
    """Render a 4x NEAREST contact sheet showing rep frame + key animation frames on dark slate."""
    scale = 4
    pad = 12
    row_imgs: list[Image.Image] = []
    for _kit_id, frames in built:
        n = len(frames)
        sample_idxs = [2 % n, 0, n // 2, (3 * n) // 4]
        tiles = [
            frames[i].to_image().resize((frames[i].w * scale, frames[i].h * scale), Image.Resampling.NEAREST)
            for i in sample_idxs
        ]
        rw = sum(im.width for im in tiles) + pad * (len(tiles) + 1)
        rh = max(im.height for im in tiles) + pad * 2
        row = Image.new("RGBA", (rw, rh), (30, 32, 44, 255))
        ox = pad
        for im in tiles:
            for cy in range(0, im.height, 8):
                for cx in range(0, im.width, 8):
                    bg = (44, 47, 62, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (36, 39, 52, 255)
                    row.paste(
                        bg,
                        (ox + cx, pad + cy, min(ox + im.width, ox + cx + 8), min(pad + im.height, pad + cy + 8)),
                    )
            row.alpha_composite(im, (ox, pad))
            ox += im.width + pad
        row_imgs.append(row)

    total_w = max(r.width for r in row_imgs)
    total_h = sum(r.height for r in row_imgs) + pad
    sheet = Image.new("RGBA", (total_w, total_h), (22, 24, 34, 255))
    oy = 0
    for r in row_imgs:
        sheet.paste(r, (0, oy))
        oy += r.height
    qa_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(qa_path)


def build_all() -> None:
    specs = [
        ("bd-v6-bld-blizzard-log-shelter", build_blizzard_log_shelter),
        ("bd-v6-sacred-cave-blade-shrine", build_sacred_cave_blade_shrine),
        ("bd-v6-frozen-waterfall-cliff", build_frozen_waterfall_cliff),
        ("bd-v6-lotus-ring-pedestal", build_lotus_ring_pedestal),
        ("bd-v6-hot-pot-hearth-table", build_hot_pot_hearth_table),
        ("bd-v6-party-camp-memory-log", build_party_camp_memory_log),
    ]
    built: list[tuple[str, list[Canvas]]] = []
    for kit_id, fn in specs:
        frames = fn()
        save_png_kit(kit_id, frames, rep_frame=2)
        built.append((kit_id, frames))

    if "--qa" in sys.argv:
        idx = sys.argv.index("--qa")
        if idx + 1 < len(sys.argv):
            _write_qa_sheet(Path(sys.argv[idx + 1]), built)


if __name__ == "__main__":
    build_all()
