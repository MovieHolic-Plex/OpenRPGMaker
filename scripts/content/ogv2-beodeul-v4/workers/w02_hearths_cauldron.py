#!/usr/bin/env python3
"""Worker W02 — Hearths, Bonfire, Forge, Swaying Lantern, Witch Cauldron & Smoke Plume.

Produces 6 animated multi-frame pixel-art kits for `beodeul-ogv2-v4` (Pack B):
1. `bd-v4-campfire-kettle`  (2x2 = 32x32px,  8f, land)
2. `bd-v4-bonfire-great`    (2x2 = 32x32px,  8f, land)
3. `bd-v4-forge-furnace`    (2x2 = 32x32px,  8f, land)
4. `bd-v4-lantern-sway`     (1x2 = 16x32px, 12f, land — static bottom tile y=16..31)
5. `bd-v4-cauldron-witch`   (2x2 = 32x32px, 12f, land)
6. `bd-v4-smoke-plume`      (1x2 = 16x32px, 12f, passable+star upper stamp, no shadow)

Locked 100% to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft import (  # noqa: E402
    Canvas,
    Color,
    draw_flame,
    draw_ground_shadow,
    fill_ashlar,
    fill_stone_top,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Shared Hearth & Pyre Micro-Sculpting Helpers
# ==============================================================================


def _draw_cobblestone(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    ramp: str = "stone",
    seed: int = 11,
    warm_side: int = 0,
) -> None:
    """Sculpt one rounded 3/4 river cobblestone with material contour & optional inner firelight."""
    pts: set[tuple[int, int]] = set()
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(0.8, rx)
            ny = (y - cy) / max(0.8, ry)
            wobble = ((hash2d(x, y, seed) & 7) - 3) * 0.04
            if nx * nx + ny * ny <= 1.0 + wobble:
                pts.add((x, y))

    for x, y in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - cx) / max(0.8, rx)
        ny = (y - cy) / max(0.8, ry)
        if is_edge:
            # Sunlit top-left gets softer dark stone contour; bottom-right gets deepest contour
            c_idx = 1 if (nx + ny < -0.25) else 0
            cv.px(x, y, rc(ramp, c_idx))
            continue

        light = -nx * 0.62 - ny * 0.78
        grain = ((hash2d(x, y, seed + 5) % 3) - 1) * 0.16
        val = light + grain
        if val > 0.35:
            idx = 5
        elif val > 0.02:
            idx = 4
        elif val > -0.35:
            idx = 3
        else:
            idx = 2

        # Inner side facing fire pit receives subtle warm reflection
        if warm_side != 0 and (nx * warm_side > 0.25 or (warm_side == 2 and ny < -0.15)):
            cv.px(x, y, rc("cha", min(5, idx)))
        else:
            cv.px(x, y, rc(ramp, idx))


def _draw_split_log(
    cv: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    radius: float,
    *,
    bark_ramp: str = "wood",
    end_at_start: bool = True,
    end_at_end: bool = False,
    char_center: tuple[float, float] | None = None,
    seed: int = 23,
) -> None:
    """Draw a 3/4 cylindrical split firewood log with bark grain, heartwood ring end, and char."""
    dx = x1 - x0
    dy = y1 - y0
    seg_len2 = max(1.0, dx * dx + dy * dy)
    xmin = int(math.floor(min(x0, x1) - radius - 2))
    xmax = int(math.ceil(max(x0, x1) + radius + 2))
    ymin = int(math.floor(min(y0, y1) - radius - 2))
    ymax = int(math.ceil(max(y0, y1) + radius + 2))

    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            t = ((x - x0) * dx + (y - y0) * dy) / seg_len2
            if t < 0.0 or t > 1.0:
                continue
            px_proj = x0 + t * dx
            py_proj = y0 + t * dy
            dist = math.hypot(x - px_proj, y - py_proj)
            if dist <= radius:
                # Signed cross-axis offset (-1 = top-left lit side, +1 = shaded bottom side)
                cross = ((x - px_proj) * (-dy) + (y - py_proj) * dx) / math.sqrt(seg_len2)
                if dy < 0:
                    cross = -cross
                pts[(x, y)] = (t, (y - py_proj) / max(0.8, radius))

    for (x, y), (t, v_off) in pts.items():
        is_edge = any(
            (x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Exposed cut end-grain disk
        if (end_at_start and t < 0.16) or (end_at_end and t > 0.84):
            ex = x0 if (end_at_start and t < 0.16) else x1
            ey = y0 if (end_at_start and t < 0.16) else y1
            ed = math.hypot(x - ex, y - ey)
            if ed > radius * 0.78 or is_edge:
                cv.px(x, y, rc(bark_ramp, 0))
            elif ed < 0.75:
                cv.px(x, y, rc("cedar", 3))
            else:
                ring_idx = 5 if int(ed * 2.0) % 2 == 0 else 4
                cv.px(x, y, rc("cedar", ring_idx))
            continue

        if is_edge:
            cv.px(x, y, rc(bark_ramp, 0))
            continue

        # Charred middle zone near flames
        if char_center is not None:
            cd = math.hypot(x - char_center[0], y - char_center[1])
            if cd < 3.6:
                cv.px(x, y, rc("kuro", 1 if (hash2d(x, y, seed) & 3) else 2))
                continue

        grain = (hash2d(x, y, seed) % 3) - 1
        if v_off < -0.22:
            # Split golden cedar heartwood strip on upper face or sunlit bark
            if (seed & 1) == 0 and 0.22 < t < 0.78:
                cv.px(x, y, rc("cedar", 4 + max(0, grain)))
            else:
                cv.px(x, y, rc(bark_ramp, 4 + max(0, grain)))
        elif v_off < 0.28:
            cv.px(x, y, rc(bark_ramp, 3 + grain))
        else:
            cv.px(x, y, rc(bark_ramp, 1 + max(0, grain)))


# ==============================================================================
# 1. `bd-v4-campfire-kettle` (32x32, 8 frames, land)
# ==============================================================================


def build_campfire_kettle() -> list[Canvas]:
    """Ring of 10 individually shaded river cobblestones, crossed split firewood logs
    with glowing ember bed, wrought-iron A-frame tripod suspending a rounded cast-iron
    stew kettle with bubbling golden-brown stew, 8-frame licking flames & curling steam.
    """
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow & scorched ash pit
    draw_ground_shadow(base, 15.5, 25.4, 13.6, 5.6)
    base.ellipse(15.5, 24.8, 10.2, 3.9, rc("asphalt", 1))
    base.ellipse(15.5, 24.8, 8.6, 3.1, rc("soil", 0))
    for y in range(21, 29):
        for x in range(6, 26):
            if ((x - 15.5) / 9.2) ** 2 + ((y - 24.8) / 3.4) ** 2 <= 1.0:
                hv = hash2d(x, y, 107)
                if (hv & 7) == 0:
                    base.px(x, y, rc("asphalt", 2))
                elif (hv & 11) == 0:
                    base.px(x, y, rc("pavement", 2))

    # 2. Back 5 river cobblestones (upper arc of 10-stone ring)
    back_stones = [
        (5.4, 23.6, 2.5, 1.9, "stone", 11, 1),
        (9.2, 21.3, 2.6, 1.8, "flagstone", 17, 2),
        (15.5, 20.4, 2.8, 1.8, "stone", 23, 2),
        (21.8, 21.3, 2.6, 1.8, "flagstone", 29, 2),
        (25.6, 23.6, 2.5, 1.9, "stone", 37, -1),
    ]
    for sx, sy, srx, sry, sramp, sseed, wside in back_stones:
        _draw_cobblestone(base, sx, sy, srx, sry, ramp=sramp, seed=sseed, warm_side=wside)

    # 3. Back iron tripod leg descending behind kettle & fire
    for y in range(4, 22):
        lx = 15 + ((y - 4) * 2) // 18
        base.px(lx, y, rc("kuro", 0))
        base.px(lx + 1, y, rc("steel", 2 if y < 14 else 1))

    # 4. Crossed split firewood logs & central glowing coal bed
    _draw_split_log(
        base, 7.5, 26.2, 22.5, 22.4, 1.7,
        bark_ramp="darkwood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 24.3), seed=41,
    )
    _draw_split_log(
        base, 23.5, 26.2, 8.5, 22.4, 1.7,
        bark_ramp="wood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 24.3), seed=53,
    )
    _draw_split_log(
        base, 11.5, 27.0, 19.8, 21.8, 1.5,
        bark_ramp="wood", end_at_start=True, end_at_end=False,
        char_center=(15.5, 24.4), seed=67,
    )
    # Static dark-red coal bed core
    base.ellipse(15.5, 24.4, 4.8, 1.8, rc("maple", 1))
    base.ellipse(15.5, 24.4, 3.6, 1.3, rc("red", 2))

    # 5. Static cast-iron stew kettle canvas (suspended at cx=15.5, y=10..19)
    kettle_cv = Canvas(w, h)
    # Arched wire bail handle & side ears
    for ang_i in range(19):
        ang = math.pi * (ang_i / 18.0)
        hx = int(round(15.5 - 4.6 * math.cos(ang)))
        hy = int(round(12.2 - 3.6 * math.sin(ang)))
        kettle_cv.px(hx, hy, rc("steel", 4 if hx <= 15 else 2))
        if hy > 9:
            kettle_cv.px_if_empty(hx, hy + 1, rc("kuro", 0))
    kettle_cv.rect(9, 12, 10, 13, rc("kuro", 1))
    kettle_cv.px(9, 12, rc("steel", 4))
    kettle_cv.rect(21, 12, 22, 13, rc("kuro", 0))
    kettle_cv.px(21, 12, rc("steel", 2))

    # Rounded cast-iron kettle belly (cx=15.5, cy=15.8, rx=5.9, ry=4.3)
    k_pts: set[tuple[int, int]] = set()
    for y in range(11, 21):
        for x in range(9, 23):
            nx = (x - 15.5) / 5.9
            ny = (y - 15.8) / 4.3
            if nx * nx + ny * ny <= 1.0:
                k_pts.add((x, y))
    for x, y in k_pts:
        is_edge = any(
            (x + dx, y + dy) not in k_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - 15.5) / 5.9
        ny = (y - 15.8) / 4.3
        if is_edge:
            kettle_cv.px(x, y, rc("kuro", 0))
        elif ny > 0.50 and abs(nx) < 0.74:
            # Warm firelight underglow on bottom iron curve
            kettle_cv.px(x, y, rc("aka", 3 if ny > 0.70 else 2))
        elif nx < -0.25 and ny < 0.22:
            kettle_cv.px(x, y, rc("steel", 5 if (nx < -0.45 and ny < -0.05) else 4))
        elif nx < 0.18 and ny < 0.35:
            kettle_cv.px(x, y, rc("kuro", 3))
        elif nx < 0.55:
            kettle_cv.px(x, y, rc("kuro", 2))
        else:
            kettle_cv.px(x, y, rc("kuro", 1))

    # Rolled iron lip & bubbling golden-brown stew surface (cx=15.5, cy=12.4)
    kettle_cv.ellipse(15.5, 12.4, 5.3, 2.2, rc("kuro", 0))
    kettle_cv.ring_ellipse(15.5, 12.4, 5.1, 2.0, 1.1, rc("steel", 3))
    for x in range(11, 16):
        kettle_cv.px(x, 11, rc("steel", 5 if x < 14 else 4))
    # Rich golden-brown stew surface inside rim (y=11..13)
    kettle_cv.ellipse(15.5, 12.5, 4.1, 1.4, rc("cha", 4))
    kettle_cv.hline(12, 19, 12, rc("orange", 4))
    kettle_cv.hline(13, 18, 13, rc("cha", 5))
    kettle_cv.px(13, 12, rc("orange", 5))   # carrot chunk
    kettle_cv.px(17, 12, rc("foliage", 4))  # herb fleck
    kettle_cv.px(15, 12, rc("cha", 6))

    # 6. Static foreground: front 5 cobblestones + front A-frame iron tripod legs + chain
    fg_front = Canvas(w, h)
    front_stones = [
        (5.2, 26.5, 2.7, 2.0, "flagstone", 71, 1),
        (9.6, 28.2, 2.8, 2.0, "stone", 79, 2),
        (15.5, 28.9, 3.0, 2.0, "flagstone", 83, 2),
        (21.4, 28.2, 2.8, 2.0, "stone", 89, 2),
        (25.8, 26.5, 2.7, 2.0, "flagstone", 97, -1),
    ]
    for sx, sy, srx, sry, sramp, sseed, wside in front_stones:
        _draw_cobblestone(fg_front, sx, sy, srx, sry, ramp=sramp, seed=sseed, warm_side=wside)

    # Left & right iron A-frame legs meeting at apex (15..16, 3)
    for step in range(25):
        t = step / 24.0
        lx = int(round(15.0 - t * 11.2))
        rx_leg = int(round(16.0 + t * 11.2))
        ly = int(round(3.0 + t * 24.0))
        # Left leg (sunlit top-left edge + dark iron underside)
        fg_front.px(lx, ly, rc("steel", 4 if step < 16 else 3))
        fg_front.px(lx + 1, ly, rc("kuro", 0))
        # Right leg (lit inner edge + shaded outer contour)
        fg_front.px(rx_leg - 1, ly, rc("steel", 3 if step < 14 else 2))
        fg_front.px(rx_leg, ly, rc("kuro", 0))
    # Tripod feet pads
    fg_front.hline(3, 5, 27, rc("kuro", 0))
    fg_front.px(4, 26, rc("steel", 3))
    fg_front.hline(26, 28, 27, rc("kuro", 0))
    fg_front.px(27, 26, rc("steel", 2))

    # Apex forged iron ring & suspension chain (y=2..8)
    fg_front.rect(14, 3, 17, 4, rc("kuro", 1))
    fg_front.hline(14, 16, 2, rc("steel", 5))
    fg_front.px(17, 2, rc("kuro", 0))
    fg_front.px(13, 3, rc("kuro", 0))
    fg_front.px(18, 3, rc("kuro", 0))
    for cy in range(5, 9):
        fg_front.px(15, cy, rc("steel", 4 if (cy % 2 == 1) else 2))
        fg_front.px(16, cy, rc("kuro", 0))

    # 7. Render 8 animated frames
    frames: list[Canvas] = []
    bubble_coords = [(13, 12), (16, 12), (18, 12), (14, 13), (17, 13), (15, 12), (13, 12), (16, 13)]
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Breathing glowing embers on coal bed
        ember_r = 3.8 + 0.5 * math.sin(phase)
        cv.ellipse(15.5, 24.5, ember_r, 1.4, rc("orange", 4))
        cv.ellipse(15.5 + 0.5 * math.cos(phase), 24.5, 2.3, 0.9, rc("yellow", 4))
        cv.px(15 + (f % 2), 24, rc("yellow", 5))

        # Multi-licking campfire flames under kettle (y=18..25)
        draw_flame(cv, 13, 25, 6, 7, f, n_frames, style="fire", seed=101)
        draw_flame(cv, 18, 25, 6, 7, (f + 3) % n_frames, n_frames, style="fire", seed=131)
        draw_flame(cv, 15, 25, 8, 8, (f + 1) % n_frames, n_frames, style="fire", seed=157)

        # Blit suspended kettle over inner flames
        cv.blit(kettle_cv)

        # Dynamic firelight shimmer on bottom of kettle + small side flame lick
        glint_x = 15 + int(round(math.sin(phase) * 1.5))
        cv.hline(glint_x - 1, glint_x + 1, 19, rc("orange", 4))
        cv.px(glint_x, 18, rc("aka", 4))
        lick_x = 11 if (f % 4 < 2) else 20
        cv.px(lick_x, 19, rc("orange", 4))
        cv.px(lick_x, 18, rc("red", 3))

        # Bubbling golden-brown stew surface animation
        bx1, by1 = bubble_coords[f]
        bx2, by2 = bubble_coords[(f + 3) % n_frames]
        cv.px(bx1, by1, rc("cream", 5))
        cv.px(bx1 + 1, by1, rc("orange", 5))
        cv.px(bx2, by2, rc("yellow", 4))

        # Blit front cobblestones & front tripod legs
        cv.blit(fg_front)

        # Curling white/cream steam puffs rising from stew & weaving past tripod apex
        for p_i, side in enumerate((-1.0, 1.0, -0.6)):
            prog = ((f / n_frames) + p_i / 3.0) % 1.0
            sy = int(round(10.8 - prog * 9.2))
            sx = int(round(15.5 + side * (1.5 + prog * 2.1) + math.sin(prog * 4.8 + phase) * 0.8))
            if prog < 0.35:
                cv.px(sx, sy, rc("cream", 6))
                cv.px(sx + (1 if side > 0 else -1), sy, rc("cream", 4))
                cv.px(sx, sy - 1, rc("white", 5))
            elif prog < 0.75:
                cv.px(sx, sy, rc("white", 6))
                cv.px(sx - 1, sy, rc("white", 5))
                cv.px(sx, sy + 1, rc("coolwhite", 3))
                cv.px(sx + 1, sy, rc("coolwhite", 4))
            else:
                cv.px(sx, sy, rc("coolwhite", 4))
                cv.px(sx, sy - 1, rc("white", 5))

        # Re-stamp apex collar highlight so wrought-iron joint stays crisp
        cv.hline(14, 16, 2, rc("steel", 5))
        cv.px(15, 3, rc("kuro", 1))
        cv.px(16, 3, rc("kuro", 0))

        frames.append(cv)

    return frames


# ==============================================================================
# 2. `bd-v4-bonfire-great` (32x32, 8 frames, land)
# ==============================================================================


def build_bonfire_great() -> list[Canvas]:
    """Wide scorched ash & stone ring, stacked criss-cross log-cabin cordwood pyre
    with bright end-grain rings and glowing ember crevices, towering multi-tongued
    8-frame roaring bonfire + swirling ember sparks.
    """
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Wide contact shadow & scorched ash ring
    draw_ground_shadow(base, 15.5, 25.8, 14.4, 5.8)
    base.ellipse(15.5, 25.2, 12.2, 4.7, rc("asphalt", 1))
    base.ellipse(15.5, 25.2, 10.6, 3.9, rc("asphalt", 0))
    for y in range(20, 30):
        for x in range(3, 29):
            d = ((x - 15.5) / 11.8) ** 2 + ((y - 25.2) / 4.5) ** 2
            if d <= 1.0:
                hv = hash2d(x, y, 211)
                if d > 0.72 and (hv & 3) == 0:
                    base.px(x, y, rc("pavement", 2))
                elif (hv & 9) == 0:
                    base.px(x, y, rc("soil", 1))
                elif (hv & 15) == 0:
                    base.px(x, y, rc("stone", 2))

    # 2. Back 6 fieldstones around pyre perimeter
    for ang_deg, sramp, sseed in [
        (-162, "stone", 201),
        (-134, "flagstone", 207),
        (-105, "stone", 213),
        (-75, "flagstone", 219),
        (-46, "stone", 223),
        (-18, "flagstone", 229),
    ]:
        rad = math.radians(ang_deg)
        sx = 15.5 + 12.2 * math.cos(rad)
        sy = 25.2 + 4.7 * math.sin(rad)
        _draw_cobblestone(base, sx, sy, 2.5, 1.8, ramp=sramp, seed=sseed, warm_side=2)

    # 3. Criss-cross log-cabin cordwood pyre (`井` structure)
    # Tier 1: heavy bottom horizontal logs (back & front)
    _draw_split_log(
        base, 6.5, 23.2, 24.5, 23.2, 1.8,
        bark_ramp="darkwood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 23.0), seed=241,
    )
    _draw_split_log(
        base, 6.0, 26.2, 25.0, 26.2, 1.9,
        bark_ramp="wood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 25.5), seed=251,
    )

    # Tier 2: three crosswise front-to-back cordwood logs with round end-grain faces
    for lx, lseed in ((9.5, 263), (15.5, 271), (21.5, 277)):
        _draw_split_log(
            base, lx - 0.6, 20.5, lx + 0.4, 25.2, 1.7,
            bark_ramp="darkwood", end_at_start=False, end_at_end=True,
            char_center=(15.5, 22.5), seed=lseed,
        )
        # Crisp concentric end-grain ring at front end (lx + 0.4, 25.2)
        ecx, ecy = int(round(lx + 0.3)), 25
        base.disc(ecx, ecy, 1.8, rc("darkwood", 0))
        base.disc(ecx, ecy, 1.2, rc("cedar", 5))
        base.px(ecx - 1, ecy - 1, rc("cedar", 6))
        base.px(ecx, ecy, rc("wood", 3))

    # Tier 3: second horizontal cordwood beam + angled teepee logs at crown
    _draw_split_log(
        base, 7.5, 21.6, 23.5, 21.6, 1.6,
        bark_ramp="wood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 21.5), seed=283,
    )
    _draw_split_log(
        base, 8.8, 21.2, 14.5, 16.5, 1.5,
        bark_ramp="cedar", end_at_start=True, end_at_end=False,
        char_center=(14.5, 18.0), seed=293,
    )
    _draw_split_log(
        base, 22.2, 21.2, 16.5, 16.5, 1.5,
        bark_ramp="wood", end_at_start=True, end_at_end=False,
        char_center=(16.5, 18.0), seed=307,
    )

    # Base glowing furnace crevices inside cordwood stack
    for cx_crev, cy_crev in ((12.5, 23.8), (18.5, 23.8), (15.5, 22.5), (12.5, 20.8), (18.5, 20.8)):
        base.ellipse(cx_crev, cy_crev, 2.0, 1.1, rc("red", 3))
        base.px(int(cx_crev), int(cy_crev), rc("orange", 4))

    # 4. Foreground cordwood log-cabin front beams, bright end-grain rings & front stones
    fg_front = Canvas(w, h)
    # Front lower horizontal log beam (y=25..26, x=6..25) with split cedar end-grains
    _draw_split_log(
        fg_front, 6.2, 25.8, 24.8, 25.8, 1.5,
        bark_ramp="wood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 24.8), seed=251,
    )
    # Second-tier side log ends & cross-log circular end-grains jutting forward
    for ex_side, ey_side in ((7, 22), (24, 22)):
        fg_front.disc(ex_side, ey_side, 1.6, rc("darkwood", 0))
        fg_front.disc(ex_side, ey_side, 1.1, rc("cedar", 5))
        fg_front.px(ex_side, ey_side, rc("wood", 3))
    for lx in (9.5, 15.5, 21.5):
        ecx, ecy = int(round(lx + 0.3)), 24
        fg_front.disc(ecx, ecy, 1.8, rc("darkwood", 0))
        fg_front.disc(ecx, ecy, 1.2, rc("cedar", 5))
        fg_front.px(ecx - 1, ecy - 1, rc("cedar", 6))
        fg_front.px(ecx, ecy, rc("wood", 3))

    for ang_deg, sramp, sseed in [
        (16, "stone", 311),
        (46, "flagstone", 317),
        (76, "stone", 331),
        (104, "flagstone", 337),
        (134, "stone", 347),
        (164, "flagstone", 353),
    ]:
        rad = math.radians(ang_deg)
        sx = 15.5 + 12.4 * math.cos(rad)
        sy = 25.6 + 4.9 * math.sin(rad)
        _draw_cobblestone(fg_front, sx, sy, 2.6, 1.9, ramp=sramp, seed=sseed, warm_side=2)

    # 5. Render 8 roaring bonfire frames
    frames: list[Canvas] = []
    spark_seeds = [
        (11.0, 0.00, 2.6),
        (19.5, 0.18, -2.4),
        (15.0, 0.35, 1.8),
        (8.5, 0.52, 2.1),
        (22.0, 0.68, -2.0),
        (16.5, 0.84, -1.5),
    ]
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Outer & secondary roaring multi-tongued bonfire spires
        draw_flame(cv, 9, 22, 6, 13, (f + 2) % n_frames, n_frames, style="fire", seed=401)
        draw_flame(cv, 22, 22, 6, 13, (f + 5) % n_frames, n_frames, style="fire", seed=419)
        draw_flame(cv, 12, 22, 8, 17, (f + 1) % n_frames, n_frames, style="fire", seed=433)
        draw_flame(cv, 19, 22, 8, 16, (f + 6) % n_frames, n_frames, style="fire", seed=449)
        # Towering central bonfire column reaching y=2..4
        draw_flame(cv, 15, 22, 11, 20, f, n_frames, style="fire", seed=463)

        # Intense white-hot heart (`white[6]` / `yellow[5]`) at base of blaze (y=17..21)
        core_sway = 0.8 * math.sin(phase)
        cv.ellipse(15.5 + core_sway * 0.5, 19.6, 3.8, 2.5, rc("yellow", 4))
        cv.ellipse(15.5 + core_sway * 0.7, 19.9, 2.6, 1.8, rc("yellow", 5))
        cv.ellipse(15.5 + core_sway * 0.8, 20.2, 1.6, 1.2, rc("white", 6))
        cv.px(int(round(15.5 + core_sway)), 17, rc("white", 6))

        # Detached upper flame lick pinching off near crown (y=2..6)
        pinch_prog = ((f + 1) % 4) / 4.0
        px_lick = int(round(15.5 + math.sin(phase * 2.0) * 2.5))
        py_lick = int(round(6.0 - pinch_prog * 4.0))
        cv.px(px_lick, py_lick, rc("orange", 4 if pinch_prog < 0.5 else 3))
        cv.px(px_lick, py_lick + 1, rc("yellow", 4) if pinch_prog < 0.5 else rc("red", 3))

        # Swirling rising ember sparks
        for sx0, p_off, amp in spark_seeds:
            prog = ((f / n_frames) + p_off) % 1.0
            sy = int(round(18.0 - prog * 16.5))
            sx = int(round(sx0 + math.sin(prog * 5.8 + phase) * amp))
            if 1 <= sy <= 18 and 2 <= sx <= 29:
                if prog < 0.35:
                    cv.px(sx, sy, rc("white", 6))
                elif prog < 0.70:
                    cv.px(sx, sy, rc("yellow", 5))
                else:
                    cv.px(sx, sy, rc("orange", 4))

        # Restore crisp front cordwood beams, end-grain rings & front stones
        cv.blit(fg_front)

        # Glowing ember crevices shining BETWEEN the stacked cordwood logs (y=23..25)
        for i_c, (cx_c, cy_c) in enumerate(((12, 24), (13, 24), (18, 24), (19, 24))):
            pulse = math.sin(phase + i_c * 1.3)
            cv.px(cx_c, cy_c, rc("white", 6) if pulse > 0.45 else rc("yellow", 5))
            cv.px(cx_c, cy_c - 1, rc("orange", 5 if pulse > 0 else 4))
            cv.px(cx_c, cy_c + 1, rc("red", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 3. `bd-v4-forge-furnace` (32x32, 8 frames, land)
# ==============================================================================


def build_forge_furnace() -> list[Canvas]:
    """Heavy 3/4 blacksmith masonry stone & brick forge, stepped chimney hood on upper half,
    side leather bellows & iron tool hook + quench barrel, arched coal firebox glowing
    intense orange-yellow across 8 frames + puffing chimney smoke & sparks at top.
    """
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Grounded contact shadow
    draw_ground_shadow(base, 15.8, 27.6, 14.8, 4.0)

    # 2. Left accessory: iron-hooped wooden quench tub (x=1..5, y=22..29) + leaning poker
    base.line(4, 16, 2, 23, rc("kuro", 1))
    base.px(4, 15, rc("wood", 4))
    base.rect(1, 23, 5, 28, rc("darkwood", 2))
    base.vline(2, 23, 28, rc("wood", 4))
    base.vline(3, 23, 28, rc("wood", 3))
    base.frame(1, 23, 5, 29, rc("darkwood", 0))
    base.hline(1, 5, 25, rc("steel", 3))
    base.px(2, 25, rc("steel", 5))
    base.hline(1, 5, 27, rc("steel", 2))
    # Quench water ellipse at top of tub
    base.hline(1, 5, 22, rc("darkwood", 1))
    base.hline(2, 4, 22, rc("wood", 4))
    base.hline(2, 4, 23, rc("glass", 4))
    base.px(2, 23, rc("glass", 6))

    # 3. Main 3/4 masonry stone forge hearth (x=5..24, y=14..29)
    # Heavy stone plinth base (y=28..29)
    base.rect(4, 28, 25, 29, rc("ibushi", 2))
    base.hline(5, 24, 28, rc("ibushi", 4))
    base.frame(4, 28, 25, 29, rc("ibushi", 0))

    # Front ashlar masonry wall (x=5..24, y=18..28)
    fill_ashlar(base, 5, 18, 24, 28, ramp="ibushi", base=3, course_h=4, block_w=6, seed=31)
    # Warm weathered stone accent blocks
    for bx, by in ((6, 19), (7, 19), (21, 23), (22, 23), (6, 25)):
        base.px(bx, by, rc("stone", 4))

    # Visible 3/4 horizontal hearth stone deck top plane (x=4..25, y=14..18)
    fill_stone_top(base, 4, 14, 25, 18, ramp="ibushi", base=4, slab_w=6, slab_h=3, seed=19)

    # 4. Stepped chimney hood & upper flue stack (y=4..15) — cohesive 3D sloped masonry
    # Hood step 1 (x=7..22, y=12..15) with wrought-iron tie band & rivets
    fill_ashlar(
        base, 7, 12, 22, 15, ramp="ibushi", base=3, course_h=3, block_w=5, seed=47, contour=False
    )
    base.frame(7, 12, 22, 15, rc("ibushi", 0))
    base.hline(8, 16, 12, rc("ibushi", 5))
    base.hline(7, 22, 14, rc("kuro", 1))
    base.hline(8, 21, 13, rc("steel", 2))
    for rx_riv in (9, 12, 17, 20):
        base.px(rx_riv, 14, rc("steel", 5))

    # Hood step 2 (x=8..21, y=9..12)
    fill_ashlar(
        base, 8, 9, 21, 12, ramp="ibushi", base=3, course_h=3, block_w=5, seed=59, contour=False
    )
    base.frame(8, 9, 21, 12, rc("ibushi", 0))
    base.hline(9, 16, 9, rc("ibushi", 5))
    base.vline(9, 9, 11, rc("ibushi", 4))

    # Chimney shaft (x=9..20, y=6..9)
    fill_ashlar(
        base, 9, 6, 20, 9, ramp="ibushi", base=2, course_h=3, block_w=5, seed=73, contour=False
    )
    base.frame(9, 6, 20, 9, rc("ibushi", 0))
    base.vline(10, 6, 8, rc("ibushi", 4))

    # 3/4 Chimney crown coping & dark flue mouth (x=8..21, y=4..6)
    fill_stone_top(base, 8, 4, 21, 6, ramp="ibushi", base=5, slab_w=5, slab_h=3, seed=83)
    base.rect(11, 5, 18, 5, rc("kuro", 0))
    base.hline(12, 17, 4, rc("ibushi", 2))

    # 5. Right accessory: hanging tongs on hood + 3/4 leather blacksmith bellows (x=24..30)
    # Iron hook & hanging tongs (x=22..23, y=12..17)
    base.px(23, 12, rc("steel", 4))
    base.vline(23, 13, 16, rc("kuro", 1))
    base.px(22, 16, rc("steel", 3))
    base.px(23, 17, rc("steel", 3))

    # Wooden bellows cradle & tuyere iron pipe entering side of furnace
    base.rect(25, 25, 29, 28, rc("darkwood", 2))
    base.hline(25, 29, 25, rc("wood", 4))
    base.frame(25, 25, 29, 28, rc("darkwood", 0))
    # Iron tuyere nozzle at (24..25, 23..24)
    base.rect(24, 23, 25, 24, rc("steel", 3))
    base.px(24, 23, rc("steel", 5))
    base.px(25, 24, rc("kuro", 0))

    #Static base of bellows chamber (animated paddle overlay handled per frame)
    # 6. Arched firebrick coal mouth (x=8..21, y=18..28)
    # Brick arch surround
    for y in range(18, 27):
        for x in range(8, 22):
            dx = (x - 14.5) / 6.5
            dy = (y - 23.5) / 5.2
            if y < 23:
                d = dx * dx + dy * dy
                if 0.42 <= d <= 1.05:
                    ang = math.atan2(y - 23.5, x - 14.5)
                    voussoir = int((ang + math.pi) * 5.0)
                    b_idx = 4 if (voussoir % 2 == 0) else 3
                    if x < 14 and y < 21:
                        b_idx += 1
                    base.px(x, y, rc("brick", b_idx))
                elif 1.05 < d <= 1.28:
                    base.px(x, y, rc("brick", 0))
            else:
                if abs(x - 14.5) >= 4.5 and abs(x - 14.5) <= 6.3:
                    b_idx = 4 if ((y + (1 if x < 14 else 0)) % 2 == 0) else 2
                    base.px(x, y, rc("brick", b_idx))
                elif abs(x - 14.5) > 6.3 and abs(x - 14.5) <= 7.0:
                    base.px(x, y, rc("brick", 0))

    # Keystone at arch crown (14..15, 18..19) + soot smudge above
    base.rect(14, 18, 15, 19, rc("brick", 5))
    base.hline(12, 17, 17, rc("ibushi", 1))
    # Dark firebox interior recess
    for y in range(20, 27):
        for x in range(10, 20):
            if y == 20 and (x <= 11 or x >= 18):
                continue
            base.px(x, y, rc("kuro", 0 if y == 20 else 1))

    # Protruding cast-iron coal apron tray & side anthracite lumps (x=7..22, y=26..28)
    base.rect(7, 26, 22, 28, rc("kuro", 1))
    base.hline(8, 21, 26, rc("steel", 3))
    base.hline(8, 21, 27, rc("kuro", 2))
    base.frame(7, 26, 22, 28, rc("kuro", 0))
    for cx_coal in (9, 10, 19, 20):
        base.px(cx_coal, 25, rc("kuro", 0))
        base.px(cx_coal, 26, rc("kuro", 2))

    # 7. Render 8 forge frames
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        blast = 0.5 + 0.5 * math.sin(phase)  # 0..1 bellows air blast cycle

        # Side leather & oak bellows subtle pumping (top paddle dips 1px on blast)
        dip = 1 if f in (1, 2, 3) else 0
        # Pleated leather body
        for by in range(20 + dip, 25):
            pleat_c = rc("cream", 3 if (by % 2 == 0) else 1)
            cv.hline(25, 29, by, pleat_c)
            cv.px(25, by, rc("soil", 1))
            cv.px(30, by, rc("soil", 0))
        # Top oak paddle board + brass studs
        cv.hline(25, 30, 19 + dip, rc("wood", 0))
        cv.hline(25, 29, 20 + dip, rc("cedar", 5))
        cv.hline(26, 30, 21 + dip, rc("wood", 3))
        cv.px(30, 20 + dip, rc("wood", 5))  # handle tip
        cv.px(27, 20 + dip, rc("yellow", 4))

        # Intense glowing coal bed & roaring forge flames inside brick arch (x=10..19, y=20..26)
        cv.ellipse(14.5, 25.0, 4.8, 1.6, rc("red", 3))
        cv.ellipse(14.5, 24.8, 4.0, 1.4, rc("orange", 4))
        cv.ellipse(14.5, 24.6, 3.0 + 0.7 * blast, 1.2, rc("yellow", 4))
        if blast > 0.35:
            cv.ellipse(14.5, 24.6, 2.0 + 0.5 * blast, 0.9, rc("yellow", 5))
            cv.hline(14, 15, 24, rc("white", 6))
            if blast > 0.75:
                cv.hline(13, 16, 24, rc("white", 6))
                cv.hline(14, 15, 23, rc("white", 6))

        # Three fierce compact forge tongues licking inside firebox
        for tx, t_off in ((12, 0), (15, 2), (17, 5)):
            th = 3 + int(round(blast * 2.0)) + ((f + t_off) % 2)
            for dy in range(th):
                ty = 25 - dy
                if ty < 20:
                    break
                if dy == 0:
                    c_fl = rc("white", 6) if blast > 0.5 else rc("yellow", 5)
                elif dy < th - 1:
                    c_fl = rc("yellow", 5 if dy == 1 else 4)
                else:
                    c_fl = rc("orange", 4 if blast > 0.4 else 3)
                cv.px(tx, ty, c_fl)

        # Warm firelight reflection pulsing on coal apron & inner brick jambs
        apron_c = rc("orange", 4 if blast > 0.55 else 3)
        cv.hline(12, 17, 26, apron_c)
        cv.px(9, 23, rc("brick", 5 if blast > 0.5 else 4))
        cv.px(20, 23, rc("brick", 5 if blast > 0.5 else 4))

        # Popping forge sparks at mouth
        sp_x = 12 + ((f * 3) % 6)
        sp_y = 22 - (f % 2)
        cv.px(sp_x, sp_y, rc("yellow", 5))

        # Puffing chimney smoke & forge sparks rising from flue (y=0..5)
        for p_i in range(3):
            prog = ((f / n_frames) + p_i / 3.0) % 1.0
            sy = 5.0 - prog * 5.2
            sx = 14.5 + prog * 2.2 + math.sin(prog * 4.5 + phase) * 0.9
            pr = 1.6 + prog * 1.1
            ix0, ix1 = int(math.floor(sx - pr)), int(math.ceil(sx + pr))
            iy0, iy1 = int(math.floor(sy - pr * 0.75)), int(math.ceil(sy + pr * 0.75))
            for py in range(max(0, iy0), min(5, iy1) + 1):
                for px_s in range(max(0, ix0), min(w - 1, ix1) + 1):
                    d = ((px_s - sx) / pr) ** 2 + ((py - sy) / (pr * 0.8)) ** 2
                    if d <= 1.0:
                        if py >= 4 and prog < 0.45:
                            # Warm flue underglow on fresh smoke
                            cv.px(px_s, py, rc("aka", 3) if px_s >= sx else rc("ibushi", 3))
                        elif px_s < sx - 0.3 and py <= sy:
                            cv.px(px_s, py, rc("ibushi", 6 if prog > 0.4 else 5))
                        elif px_s > sx + 0.4 or py > sy + 0.3:
                            cv.px(px_s, py, rc("ibushi", 2))
                        else:
                            cv.px(px_s, py, rc("ibushi", 4))

        # Tiny glowing chimney spark
        ch_prog = ((f + 2) % n_frames) / n_frames
        if ch_prog < 0.75:
            csx = int(round(14.0 + ch_prog * 3.0 + math.cos(phase) * 1.0))
            csy = int(round(4.5 - ch_prog * 4.2))
            if 0 <= csy <= 4:
                cv.px(csx, csy, rc("orange", 5 if ch_prog < 0.4 else 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 4. `bd-v4-lantern-sway` (16x32, 12 frames, land — bottom tile y=16..31 static!)
# ==============================================================================


def build_lantern_sway() -> list[Canvas]:
    """Stepped stone base & wrought-iron street-lamp post (`kuro`/`steel`, contour `kuro[0]`)
    with curved scroll arm at top (`x=3..13, y=2..8`); suspended glazed iron lantern
    pendulating smoothly `-1..0..+1` px across 12 frames (`sin` wave) with warm glowing
    amber panes. Bottom tile (`y=16..31`) is 100% static across all 12 frames.
    """
    w, h, n_frames = 16, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow & stepped stone pedestal (strictly inside y=24..30)
    draw_ground_shadow(base, 5.2, 28.8, 4.8, 2.0)

    # Wide stone plinth foot (x=1..7, y=28..29)
    base.rect(1, 28, 7, 29, rc("stone", 3))
    base.hline(2, 6, 28, rc("stone", 5))
    base.px(1, 28, rc("stone", 1))
    base.px(7, 28, rc("stone", 0))
    base.hline(1, 7, 29, rc("stone", 0))

    # Carved stone pedestal die + 3/4 sunlit bevel cap (x=2..6, y=24..27)
    base.rect(2, 24, 6, 27, rc("stone", 3))
    base.hline(2, 6, 24, rc("stone", 1))
    base.hline(3, 5, 24, rc("stone", 6))
    base.vline(2, 25, 27, rc("stone", 0))
    base.vline(3, 25, 27, rc("stone", 4))
    base.vline(5, 25, 27, rc("stone", 2))
    base.vline(6, 25, 27, rc("stone", 0))

    # 2. Fluted cast-iron base collar & mid-post ring (y=16..23)
    base.rect(2, 21, 6, 23, rc("kuro", 2))
    base.hline(3, 5, 21, rc("steel", 4))
    base.vline(2, 21, 23, rc("kuro", 0))
    base.vline(3, 22, 23, rc("steel", 3))
    base.vline(6, 21, 23, rc("kuro", 0))
    base.hline(2, 6, 23, rc("kuro", 0))

    # Decorative collar at top of bottom tile (y=16..17)
    base.rect(2, 16, 6, 17, rc("kuro", 2))
    base.hline(3, 5, 16, rc("steel", 4))
    base.px(2, 16, rc("kuro", 0))
    base.px(6, 16, rc("kuro", 0))
    base.px(2, 17, rc("kuro", 0))
    base.px(3, 17, rc("steel", 3))
    base.px(6, 17, rc("kuro", 0))

    # 3. Slender wrought-iron vertical post shaft (x=3..5, y=3..20)
    for y in range(3, 21):
        if y in (16, 17):
            continue
        base.px(3, y, rc("kuro", 0))
        base.px(4, y, rc("steel", 4 if y < 14 else 3))
        base.px(5, y, rc("kuro", 0))

    # Spearhead post finial (x=3..5, y=1..3)
    base.px(4, 1, rc("steel", 5))
    base.px(3, 2, rc("kuro", 0))
    base.px(4, 2, rc("steel", 4))
    base.px(5, 2, rc("kuro", 0))
    base.hline(3, 5, 3, rc("kuro", 1))
    base.px(4, 3, rc("steel", 5))

    # 4. Curved wrought-iron scroll arm at top (`x=3..13, y=2..8`)
    # Upper arched arm sweeping from post (5, 4) over (7..10, 2) to curl tip (13, 4..5)
    arm_top = [(5, 4), (6, 3), (7, 2), (8, 2), (9, 2), (10, 2), (11, 3), (12, 4), (13, 4)]
    for ax, ay in arm_top:
        base.px(ax, ay, rc("steel", 4 if ax <= 10 else 3))
        base.px(ax, ay + 1, rc("kuro", 0))
    # Decorative scroll curl tip at right end (12..13, 5..6)
    base.px(13, 5, rc("kuro", 1))
    base.px(12, 6, rc("kuro", 0))
    base.px(11, 5, rc("steel", 3))
    # Lower S-scroll brace under arm (5..9, 4..8)
    for bx, by, bc in [
        (5, 8, rc("steel", 3)),
        (6, 8, rc("kuro", 0)),
        (6, 7, rc("steel", 3)),
        (7, 7, rc("kuro", 0)),
        (7, 6, rc("steel", 3)),
        (8, 6, rc("kuro", 0)),
        (8, 5, rc("steel", 4)),
        (9, 4, rc("kuro", 1)),
    ]:
        base.px(bx, by, bc)
    # Suspension hook eye at (10, 4..5)
    base.px(10, 4, rc("steel", 4))
    base.px(10, 5, rc("kuro", 0))

    # 5. Render 12 frames of smooth sinusoidal lantern pendulum (`dx` in -1..0..+1, y <= 15)
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        theta = 2.0 * math.pi * (f / n_frames)
        swing = math.sin(theta)  # smooth -1.0 .. +1.0
        vel = math.cos(theta)    # angular velocity for subtle chain/finial follow-through

        # Lantern center `lcx` in {9, 10, 11}
        if swing > 0.35:
            lcx = 11
        elif swing < -0.35:
            lcx = 9
        else:
            lcx = 10

        # Chain links from hook (10, 5) down to lantern cap (lcx, 8)
        chain_x6 = 10 + (1 if swing > 0.80 else (-1 if swing < -0.80 else 0))
        cv.px(chain_x6, 6, rc("steel", 4))
        cv.px(lcx, 7, rc("kuro", 1) if (f % 2) else rc("steel", 3))

        # 3/4 Pitched iron lantern roof cap (y=8..10, width up to 7px: lcx-3..lcx+3 -> x=6..14)
        # Chimney vent ring (y=8)
        cv.px(lcx - 1, 8, rc("kuro", 0))
        cv.px(lcx, 8, rc("steel", 5))
        cv.px(lcx + 1, 8, rc("kuro", 0))
        # Sloped roof dome (y=9)
        cv.px(lcx - 2, 9, rc("kuro", 0))
        cv.px(lcx - 1, 9, rc("steel", 5))
        cv.px(lcx, 9, rc("steel", 4))
        cv.px(lcx + 1, 9, rc("kuro", 2))
        cv.px(lcx + 2, 9, rc("kuro", 0))
        # Flared eaves brim (y=10, x=lcx-3..lcx+3, min x=6 so post x=3..5 is untouched)
        cv.px(lcx - 3, 10, rc("kuro", 0))
        cv.px(lcx - 2, 10, rc("steel", 4))
        cv.px(lcx - 1, 10, rc("orange", 3))  # warm underside glow on iron eaves
        cv.px(lcx, 10, rc("orange", 4))
        cv.px(lcx + 1, 10, rc("kuro", 2))
        cv.px(lcx + 2, 10, rc("kuro", 1))
        cv.px(lcx + 3, 10, rc("kuro", 0))

        # Glazed iron lantern body (y=11..13, x=lcx-2..lcx+2)
        wick_shift = 1 if vel < -0.55 else (-1 if vel > 0.55 else 0)
        flicker_hot = (f % 3) != 1
        for gy in range(11, 14):
            # Iron corner mullions
            cv.px(lcx - 2, gy, rc("kuro", 1 if gy == 11 else 0))
            cv.px(lcx + 2, gy, rc("kuro", 0))
            # Glowing warm amber panes (3x3 window)
            for gx in range(lcx - 1, lcx + 2):
                if gy == 12 and gx == lcx:
                    cv.px(gx, gy, rc("white", 6) if flicker_hot else rc("yellow", 5))
                elif gy == 12 or (gy == 11 and gx == lcx + wick_shift):
                    cv.px(gx, gy, rc("yellow", 5))
                elif gy == 11:
                    cv.px(gx, gy, rc("yellow", 4))
                else:
                    cv.px(gx, gy, rc("orange", 4 if gx != lcx else 5))

        # Warm amber reflection on upper post (y=11..13 <= 15!) when lantern swings near post
        if lcx <= 10:
            cv.px(5, 11, rc("orange", 2 if lcx == 10 else 3))
            cv.px(5, 12, rc("orange", 3 if lcx == 10 else 4))
            cv.px(5, 13, rc("orange", 2 if lcx == 10 else 3))

        # Molded iron bottom tray (y=14) & pendant drop finial (y=15)
        cv.px(lcx - 2, 14, rc("kuro", 0))
        cv.px(lcx - 1, 14, rc("steel", 3))
        cv.px(lcx, 14, rc("orange", 3))
        cv.px(lcx + 1, 14, rc("kuro", 2))
        cv.px(lcx + 2, 14, rc("kuro", 0))

        finial_lag = -1 if (lcx == 10 and vel > 0.45) else (1 if (lcx == 10 and vel < -0.45) else 0)
        cv.px(lcx + finial_lag, 15, rc("kuro", 0))

        frames.append(cv)

    # Guarantee bottom tile (y=16..31) is 100% static across all 12 frames
    ref_bottom = [row[:] for row in frames[0].buf[16:32]]
    for idx, cv in enumerate(frames[1:], start=1):
        if cv.buf[16:32] != ref_bottom:
            raise AssertionError(f"bd-v4-lantern-sway frame {idx} mutated bottom tile y=16..31")

    return frames


# ==============================================================================
# 5. `bd-v4-cauldron-witch` (32x32, 12 frames, land)
# ==============================================================================


def build_cauldron_witch() -> list[Canvas]:
    """Stone hearth base & glowing wood fire under a fat, belly-rounded cast-iron
    alchemy cauldron with twin ring handles and rolled lip showing an elliptical
    3/4 surface of vivid emerald/lime potion where 4 bubbles swell, pop, and release
    curling green/pale-yellow vapor wisps across 12 frames.
    """
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow & circular stone hearth ring
    draw_ground_shadow(base, 15.5, 26.8, 13.6, 4.8)
    base.ellipse(15.5, 26.2, 11.4, 4.2, rc("asphalt", 1))
    base.ellipse(15.5, 26.2, 9.6, 3.4, rc("soil", 0))

    # Back hearth stones
    for sx, sy, sramp, sseed in [
        (5.2, 25.0, "stone", 501),
        (9.5, 23.4, "flagstone", 509),
        (21.5, 23.4, "stone", 517),
        (25.8, 25.0, "flagstone", 523),
    ]:
        _draw_cobblestone(base, sx, sy, 2.3, 1.6, ramp=sramp, seed=sseed, warm_side=2)

    # Crossed split firewood logs under cauldron (y=24..28)
    _draw_split_log(
        base, 7.2, 27.2, 23.2, 24.4, 1.5,
        bark_ramp="wood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 25.8), seed=541,
    )
    _draw_split_log(
        base, 23.8, 27.2, 7.8, 24.4, 1.5,
        bark_ramp="darkwood", end_at_start=True, end_at_end=True,
        char_center=(15.5, 25.8), seed=547,
    )

    # 2. Fat, belly-rounded cast-iron cauldron static layer (`cauldron_cv`)
    cauldron_cv = Canvas(w, h)

    # Twin forged iron ring handles on side bosses (left x=3..5, right x=26..28, y=15..20)
    for hy in range(15, 21):
        cauldron_cv.px(3, hy, rc("steel", 4 if hy < 18 else 2))
        if hy in (15, 20):
            cauldron_cv.px(4, hy, rc("kuro", 0))
    cauldron_cv.ring_ellipse(4.5, 17.5, 2.0, 2.6, 1.1, rc("kuro", 1))
    cauldron_cv.px(3, 16, rc("steel", 5))
    cauldron_cv.px(3, 17, rc("steel", 4))
    cauldron_cv.px(4, 15, rc("steel", 4))
    cauldron_cv.px(4, 20, rc("kuro", 0))

    cauldron_cv.ring_ellipse(26.5, 17.5, 2.0, 2.6, 1.1, rc("kuro", 0))
    cauldron_cv.px(27, 16, rc("steel", 3))
    cauldron_cv.px(28, 17, rc("steel", 2))
    cauldron_cv.px(27, 15, rc("steel", 3))

    # Belly-rounded cast-iron body (y=13..25, bulging out to rx=10.3 at y=18..19)
    belly_pts: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(13, 26):
        if y == 13:
            rx_row = 8.4
        elif y == 14:
            rx_row = 8.9
        else:
            ny_b = (y - 18.6) / 6.8
            rx_row = 10.3 * math.sqrt(max(0.0, 1.0 - 0.72 * ny_b * ny_b))
        for x in range(4, 28):
            nx = (x - 15.5) / max(1.0, rx_row)
            if abs(nx) <= 1.0:
                belly_pts[(x, y)] = (nx, (y - 18.6) / 6.8)

    for (x, y), (nx, ny) in belly_pts.items():
        is_edge = any(
            (x + dx, y + dy) not in belly_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge and y >= 14:
            cauldron_cv.px(x, y, rc("kuro", 0))
            continue
        if y == 14 and abs(nx) < 0.92:
            # Decorative forged neck band with rivets
            cauldron_cv.px(x, y, rc("steel", 4) if (x in (9, 13, 18, 22)) else rc("kuro", 1))
            continue
        if ny > 0.62 and abs(nx) < 0.72:
            # Warm hearth fire underglow on lower iron belly
            cauldron_cv.px(x, y, rc("aka", 3 if ny > 0.78 else 2))
        elif nx < -0.35 and -0.45 < ny < 0.25:
            # Crisp metallic sheen on upper-left belly
            cauldron_cv.px(x, y, rc("steel", 5 if (nx < -0.55 and ny < -0.05) else 4))
        elif nx < 0.08 and ny < 0.40:
            cauldron_cv.px(x, y, rc("kuro", 3))
        elif nx < 0.50:
            cauldron_cv.px(x, y, rc("kuro", 2))
        else:
            cauldron_cv.px(x, y, rc("kuro", 1))

    # Three stout curved cast-iron claw feet gripping hearth (left, center-front, right)
    # Left foot (x=7..9, y=24..27)
    cauldron_cv.rect(7, 24, 9, 27, rc("kuro", 1))
    cauldron_cv.vline(7, 24, 27, rc("steel", 3))
    cauldron_cv.vline(9, 24, 27, rc("kuro", 0))
    cauldron_cv.hline(6, 9, 27, rc("kuro", 0))
    cauldron_cv.px(7, 27, rc("steel", 3))
    # Right foot (x=22..24, y=24..27)
    cauldron_cv.rect(22, 24, 24, 27, rc("kuro", 1))
    cauldron_cv.vline(22, 24, 26, rc("steel", 2))
    cauldron_cv.vline(24, 24, 27, rc("kuro", 0))
    cauldron_cv.hline(22, 25, 27, rc("kuro", 0))
    # Front-center claw foot (x=14..17, y=25..28)
    cauldron_cv.rect(14, 25, 17, 28, rc("kuro", 1))
    cauldron_cv.vline(14, 25, 27, rc("steel", 3))
    cauldron_cv.vline(17, 25, 28, rc("kuro", 0))
    cauldron_cv.hline(14, 17, 28, rc("kuro", 0))

    # Thick rolled 3/4 iron cauldron lip (cx=15.5, cy=12.0, rx=9.6, ry=3.4)
    for y in range(8, 16):
        for x in range(5, 27):
            d_out = ((x - 15.5) / 9.6) ** 2 + ((y - 12.0) / 3.4) ** 2
            d_in = ((x - 15.5) / 7.8) ** 2 + ((y - 12.2) / 2.3) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                if d_out > 0.80:
                    cauldron_cv.px(x, y, rc("kuro", 0))
                elif y <= 11 and x < 17:
                    cauldron_cv.px(x, y, rc("steel", 5 if x < 13 else 4))
                elif y >= 14 and 11 <= x <= 20:
                    # Subtle green alchemy glow on front lip + metallic highlight
                    cauldron_cv.px(x, y, rc("midori", 4) if y == 14 else rc("kuro", 2))
                else:
                    cauldron_cv.px(x, y, rc("kuro", 3 if x < 16 else 2))
            elif d_in < 1.0:
                # Inner iron wall above potion meniscus
                cauldron_cv.px(x, y, rc("kuro", 0 if y < 11 else 1))

    # Front low hearth stones (static foreground so bottom ring stays crisp)
    fg_stones = Canvas(w, h)
    for sx, sy, sramp, sseed in [
        (5.4, 27.5, "flagstone", 557),
        (10.5, 28.8, "stone", 563),
        (20.5, 28.8, "flagstone", 569),
        (25.6, 27.5, "stone", 577),
    ]:
        _draw_cobblestone(fg_stones, sx, sy, 2.4, 1.6, ramp=sramp, seed=sseed, warm_side=2)

    # 3. Render 12 frames of hearth fire, swirling potion, 4 popping bubbles & vapor wisps
    frames: list[Canvas] = []
    bubbles = [
        (12, 12, 0),
        (18, 13, 3),
        (15, 11, 6),
        (20, 12, 9),
    ]
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Glowing wood fire & licking flames underneath cauldron (y=23..28)
        cv.ellipse(15.5, 26.2, 5.8, 1.8, rc("red", 3))
        cv.ellipse(15.5 + 0.5 * math.sin(phase), 26.0, 4.2, 1.3, rc("orange", 4))
        cv.ellipse(15.5 - 0.4 * math.cos(phase), 26.0, 2.4, 0.9, rc("yellow", 5))
        for lx, l_off in ((11, 0), (13, 4), (18, 7), (20, 2)):
            lh = 2 + ((f + l_off) % 3)
            for dy in range(lh):
                cv.px(lx, 26 - dy, rc("yellow", 4) if dy == 0 else rc("orange", 4))

        # Blit cauldron body over hearth flames
        cv.blit(cauldron_cv)

        # Flickering warm firelight on cauldron bottom curve (y=24..25)
        warm_x = 15 + int(round(math.sin(phase) * 2.0))
        cv.hline(warm_x - 2, warm_x + 2, 24, rc("orange", 3))
        cv.px(warm_x, 24, rc("orange", 4))

        # Elliptical 3/4 vivid emerald/lime potion surface (cx=15.5, cy=12.4, rx=7.6, ry=2.1)
        for y in range(10, 15):
            for x in range(8, 24):
                nx = (x - 15.5) / 7.6
                ny = (y - 12.4) / 2.1
                r2 = nx * nx + ny * ny
                if r2 > 1.0:
                    continue
                ang = math.atan2(ny, nx)
                swirl = math.sin(ang * 2.0 - phase + math.sqrt(r2) * 4.2)
                if r2 > 0.76:
                    cv.px(x, y, rc("green", 2 if swirl < 0 else 3))
                elif r2 < 0.18:
                    cv.px(x, y, rc("foliage", 6) if swirl > -0.2 else rc("green", 4))
                elif swirl > 0.35:
                    cv.px(x, y, rc("foliage", 6 if r2 < 0.48 else 5))
                elif swirl > -0.25:
                    cv.px(x, y, rc("green", 4))
                else:
                    cv.px(x, y, rc("green", 3))

        # 4 staggered alchemy bubbles that swell, gloss, pop, and ripple
        for bx, by, b_off in bubbles:
            age = (f + b_off) % n_frames
            if age in (0, 1):
                # Nascent submerged lime spot
                cv.px(bx, by, rc("foliage", 6))
            elif age in (2, 3, 4):
                # Medium 2x2 emerald dome
                cv.px(bx, by, rc("green", 4))
                cv.px(bx + 1, by, rc("green", 2))
                cv.px(bx, by - 1, rc("yellow", 5) if age == 4 else rc("foliage", 6))
                cv.px(bx + 1, by - 1, rc("green", 4))
            elif age in (5, 6, 7):
                # Swollen 3x3 glossy potion bubble
                cv.rect(bx - 1, by - 2, bx + 1, by, rc("green", 3))
                cv.px(bx - 1, by, rc("green", 1))
                cv.px(bx + 1, by, rc("green", 1))
                cv.px(bx, by - 1, rc("foliage", 5))
                cv.px(bx - 1, by - 1, rc("foliage", 6))
                cv.px(bx, by - 2, rc("foliage", 6))
                cv.px(bx - 1, by - 2, rc("white", 6) if age == 7 else rc("yellow", 5))
            elif age == 8:
                # POP! Splash droplets & open ring
                cv.px(bx - 1, by, rc("foliage", 6))
                cv.px(bx + 1, by, rc("foliage", 6))
                cv.px(bx - 2, by - 2, rc("yellow", 5))
                cv.px(bx + 2, by - 2, rc("green", 5))
                cv.px(bx, by - 3, rc("yellow", 5))
            elif age in (9, 10):
                # Expanding ripple on brew surface
                cv.px(bx - 2, by, rc("green", 5))
                cv.px(bx + 2, by, rc("green", 5))
                cv.px(bx, by - 1, rc("foliage", 5))

        # Curling green & pale-yellow alchemy vapor wisps rising above cauldron (y=1..10)
        for w_i, (base_x, curl_dir) in enumerate(((12.0, -1.0), (15.8, 1.0), (19.2, -1.0))):
            prog = ((f / n_frames) + w_i / 3.0) % 1.0
            # Draw connected 4-step curling vapor tendril from tail up to head
            for seg in range(4):
                s_prog = max(0.0, prog - seg * 0.08)
                vy = 10.0 - s_prog * 7.8
                vx = base_x + curl_dir * math.sin(s_prog * 5.2 + phase * 0.5) * 1.8
                ix, iy = int(round(vx)), int(round(vy))
                if iy < 1 or iy > 10:
                    continue
                if seg == 0:
                    cv.px(ix, iy, rc("yellow", 5) if prog < 0.55 else rc("midori", 6))
                    if prog < 0.72:
                        cv.px(ix + int(curl_dir), iy, rc("foliage", 6))
                elif seg in (1, 2):
                    cv.px(ix, iy, rc("foliage", 6 if prog < 0.45 else 5))
                    if seg == 1 and prog < 0.65:
                        cv.px(ix - int(curl_dir), iy, rc("green", 4))
                else:
                    if prog < 0.80:
                        cv.px(ix, iy, rc("midori", 4))

        cv.blit(fg_stones)
        frames.append(cv)

    return frames


# ==============================================================================
# 6. `bd-v4-smoke-plume` (16x32, 12 frames, passable+star upper stamp, NO shadow)
# ==============================================================================


def build_smoke_plume() -> list[Canvas]:
    """Pure billowing 3/4 pixel-art smoke column rising from bottom-center (`y=29`)
    to top (`y=2`) in 5 layered cloud puffs (`ibushi[2..6]`, `coolwhite[3..5]`,
    shaded undersides `pavement[1..2]`) scrolling & expanding seamlessly across 12 frames.
    Zero ground shadow so map authors can stamp it atop any chimney, ruin, or battlefield.
    """
    w, h, n_frames = 16, 32, 12
    frames: list[Canvas] = []

    def _puff_state(u: float, breeze: float) -> tuple[float, float, float]:
        """Deterministic puff center `(cx, cy)` & base radius `r` for normalized age `u`."""
        cy = 28.8 - u * 25.4
        # Balanced S-curve column sway so BOTH left and right sides scallop organically
        cx = 7.8 + math.sin(u * 6.2831853 * 1.5 - 0.6) * (1.85 * min(1.0, u * 1.8)) + breeze * (0.4 * u)
        if u < 0.14:
            r = 1.7 + (u / 0.14) * 1.15
        elif u < 0.68:
            t_mid = (u - 0.14) / 0.54
            r = 2.85 + math.sin(t_mid * math.pi * 0.85) * 1.65
        elif u <= 1.06:
            t_top = (u - 0.68) / 0.38
            r = max(0.95, 3.95 * (1.0 - 0.78 * (t_top ** 1.15)))
        else:
            r = 0.0
        return cx, cy, r

    for f in range(n_frames):
        cv = Canvas(w, h)
        phase = 2.0 * math.pi * (f / n_frames)
        breeze = math.sin(phase)

        # Collect 5 scrolling puffs + anchored throat puff so f=11 -> f=0 is 100% seamless!
        # Notice u_k(f=12) == ((k + 1) / 5.0), matching puff k+1 at f=0 identically!
        puffs: list[tuple[float, float, float, float]] = []
        # Anchored chimney/source throat wisp at y=28..29
        puffs.append((8.0 + 0.25 * breeze, 28.7, 1.95, 0.0))
        for k in range(6):
            u = (k + (f / n_frames)) / 5.0
            if u > 1.06:
                continue
            cx, cy, r = _puff_state(u, breeze)
            if r > 0.8:
                puffs.append((cx, cy, r, u))

        # Expand each puff into multi-lobed cloud cluster & record dominant puff per pixel
        owner: dict[tuple[int, int], tuple[int, float, float, float, float]] = {}
        for p_idx, (pcx, pcy, pr, pu) in enumerate(puffs):
            lobes = [
                (0.0, 0.0, pr),
                (-pr * 0.52, pr * 0.12, pr * 0.74),
                (pr * 0.52, pr * 0.16, pr * 0.72),
                (-pr * 0.22, -pr * 0.44, pr * 0.72),
                (pr * 0.28, -pr * 0.34, pr * 0.66),
            ]
            for y in range(2, 30):
                for x in range(1, 15):
                    inside = False
                    for lx, ly, lr in lobes:
                        if (x - (pcx + lx)) ** 2 + (y - (pcy + ly)) ** 2 <= lr * lr:
                            inside = True
                            break
                    if inside:
                        # Younger/lower puffs overlap into undersides, creating 3/4 billow folds,
                        # OR upper sunlit crowns bulge over. Let higher-index rising puffs own
                        # upper billowing faces (`pu` ascending from throat -> crown):
                        owner[(x, y)] = (p_idx, pcx, pcy, pr, pu)

        # Ensure continuous column stem at y=28..29 (4px chimney throat x=6..9)
        throat_shift = 1 if breeze > 0.65 else (-1 if breeze < -0.65 else 0)
        for tx in range(6 + throat_shift, 10 + throat_shift):
            if 1 <= tx <= 14:
                owner.setdefault((tx, 29), (0, 8.0 + throat_shift * 0.5, 28.7, 2.0, 0.0))
                owner.setdefault((tx, 28), (0, 8.0 + throat_shift * 0.5, 28.2, 2.2, 0.02))

        # Shade unified volumetric 3/4 smoke column with internal puff creases & soft edges
        for (x, y), (p_idx, pcx, pcy, pr, pu) in owner.items():
            is_outer = any(
                (x + dx, y + dy) not in owner for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            # Detect internal puff-to-puff overlap crease
            has_upper_diff = (x, y - 1) in owner and owner[(x, y - 1)][0] != p_idx
            nx = (x - pcx) / max(1.2, pr * 1.25)
            ny = (y - pcy) / max(1.2, pr * 1.15)
            light = -nx * 0.62 - ny * 0.78

            if is_outer:
                if pu > 0.82 and light > -0.15:
                    # Airy dissipating top cloudlet edge
                    cv.px(x, y, rc("coolwhite", 3 if light > 0.2 else 2))
                elif light > 0.15:
                    # Sunlit upper-left puff contour (soft pale slate, never dark sticker)
                    cv.px(x, y, rc("ibushi", 4 if pu > 0.45 else 3))
                elif light > -0.30:
                    cv.px(x, y, rc("ibushi", 2))
                else:
                    # Shaded bottom-right puff underside
                    cv.px(x, y, rc("pavement", 1 if y > 18 else 2))
                continue

            if has_upper_diff and light < 0.22:
                # Volumetric fold shadow tucked between two layered smoke puffs
                cv.px(x, y, rc("pavement", 2) if light < -0.15 else rc("ibushi", 3))
                continue

            if light > 0.36:
                cv.px(x, y, rc("coolwhite", 5 if pu > 0.25 else 4))
            elif light > 0.08:
                cv.px(x, y, rc("ibushi", 6) if ((x + y) & 1) == 0 else rc("coolwhite", 4))
            elif light > -0.22:
                cv.px(x, y, rc("ibushi", 5 if pu > 0.5 else 4))
            elif light > -0.48:
                cv.px(x, y, rc("ibushi", 3))
            else:
                cv.px(x, y, rc("pavement", 2 if pu > 0.35 else 1))

        # Subtle detached dissipating wisp mote near y=2..4
        if 0.65 <= ((f / n_frames) + 0.25) % 1.0 <= 0.95:
            wx = int(round(8.5 + math.sin(phase) * 2.2))
            cv.px(wx, 2, rc("coolwhite", 4))
            cv.px(wx + 1, 2, rc("ibushi", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> None:
    save_png_kit("bd-v4-campfire-kettle", build_campfire_kettle(), rep_frame=2)
    save_png_kit("bd-v4-bonfire-great", build_bonfire_great(), rep_frame=2)
    save_png_kit("bd-v4-forge-furnace", build_forge_furnace(), rep_frame=2)
    save_png_kit("bd-v4-lantern-sway", build_lantern_sway(), rep_frame=2)
    save_png_kit("bd-v4-cauldron-witch", build_cauldron_witch(), rep_frame=2)
    save_png_kit("bd-v4-smoke-plume", build_smoke_plume(), rep_frame=2)


if __name__ == "__main__":
    build_all()
