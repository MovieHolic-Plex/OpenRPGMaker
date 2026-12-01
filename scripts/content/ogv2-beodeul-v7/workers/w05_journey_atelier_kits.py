#!/usr/bin/env python3
"""Worker W05 — 22 Multi-Frame 3/4 World Kits (`bd-v7-kit-*`) for Axis 1 & Axis 5:
Thousand-Year Mage Journey Deepening + Quill Magic Atelier & Grand Starlight Library.

Strictly locked to `fable-city.json` (`pv=0, av=0, #000000=0px`):
- Material-native dark contours (`stone[0]`, `wood[0]`, `steel[0]`, `ibushi[0]`,
  `foliage[0]`, `midori[0]`, `kuro[0]`, `cha[0]`, `navy[0]`) — zero `#000000` outlines.
- Crisp 3/4 top-left daylight: bright top planes (`idx 5..6`), warm/mid front faces
  (`idx 3..4`), shaded right/under bevels (`idx 1..2`), two-step contact shadows.
- Stationary stone/wood 16x16 cells cloned via `base.clone()` and verified byte-identical
  across frames via `_assert_static_cells` so non-animated cells never shimmer.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from ogv2_craft_v7 import (  # noqa: E402
    BATCH_DIR,
    Canvas,
    Color,
    TRANSPARENT,
    draw_flame,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_v7_piece,
    scatter_moss,
)


def _assert_static_cells(
    kit_id: str,
    frames: list[Canvas],
    animated_cells: set[tuple[int, int]],
) -> None:
    """Guarantee all non-animated 16x16 cells are 100% byte-identical across every frame."""
    if len(frames) <= 1:
        return
    ref = frames[0]
    cols = ref.w // 16
    rows = ref.h // 16
    for cy in range(rows):
        for cx in range(cols):
            if (cx, cy) in animated_cells:
                continue
            x0, y0 = cx * 16, cy * 16
            ref_patch = [ref.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
            for f_idx, fr in enumerate(frames[1:], start=1):
                cur_patch = [fr.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
                if cur_patch != ref_patch:
                    raise AssertionError(
                        f"{kit_id}: cell ({cx},{cy}) mutated in frame {f_idx} "
                        f"(allowed={sorted(animated_cells)})"
                    )


def _brass_post(cv: Canvas, x0: int, y0: int, y1: int, w: int = 3) -> None:
    """Vertical 3/4 shaded brass rod/post."""
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for dx in range(w):
            c = rc("yellow", 5 if dx == 0 else (3 if dx == 1 else 1))
            cv.px(x0 + dx, y, c)
    cv.hline(x0, x0 + w - 1, min(y0, y1), rc("yellow", 5))
    cv.hline(x0, x0 + w - 1, max(y0, y1), rc("yellow", 0))


# ==============================================================================
# 1. bd-v7-kit-quill-circle-easel (2x2 = 32x32, 12f)
#    깃펜 마법진 야외 제도대 — 잉크병과 금빛 발광 원형 마법진이 스스로 그려지는 석재 제도판
#    Static cells: (0,1),(1,1). Animated cells: (0,0),(1,0) [y=1..15].
# ==============================================================================


def build_quill_circle_easel() -> list[Canvas]:
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 28.0, 12.5, 3.2)

    # Carved cedar tripod easel legs & horizontal ink tray shelf (y=16..30)
    fill_wood_planks(base, 6, 19, 8, 29, ramp="wood", base=4, vertical=True, seed=11)
    fill_wood_planks(base, 23, 19, 25, 29, ramp="wood", base=3, vertical=True, seed=12)
    fill_wood_planks(base, 14, 20, 17, 28, ramp="darkwood", base=3, vertical=True, seed=13)
    # Crossbar tray at y=21..24
    fill_wood_planks(base, 5, 21, 26, 24, ramp="cedar", base=4, plank_size=3, seed=14)
    base.hline(6, 25, 21, rc("cedar", 6))
    # Brass corner clamps on tray
    base.rect(5, 21, 6, 23, rc("yellow", 4))
    base.rect(25, 21, 26, 23, rc("yellow", 3))

    # Lapis & gold ink bottles + rolled vellum on lower tray (y=17..21, strictly y>=16)
    # Lapis bottle at x=7..10, y=17..20
    base.rect(7, 18, 10, 20, rc("blue", 3))
    base.px(8, 18, rc("glass", 6))
    base.rect(8, 17, 9, 17, rc("yellow", 4))
    # Gold ink bottle at x=11..13, y=18..20
    base.rect(11, 18, 13, 20, rc("yellow", 4))
    base.px(11, 18, rc("white", 6))
    base.px(12, 17, rc("cha", 2))
    # Rolled parchment scrolls on right side of tray (x=19..24, y=18..20)
    base.rect(19, 18, 24, 20, rc("cream", 5))
    base.hline(19, 24, 20, rc("cream", 2))
    base.px(21, 18, rc("red", 4))
    base.px(21, 19, rc("red", 3))

    # Lower stone lip of the angled 3/4 drafting tablet (y=16..18)
    fill_ashlar(base, 4, 16, 27, 18, ramp="stone", base=3, course_h=3, block_w=7, seed=15)
    base.hline(5, 26, 16, rc("stone", 6))

    # Upper slanted 3/4 slate-and-limestone drafting slab (y=3..15)
    fill_stone_top(base, 4, 3, 27, 15, ramp="coolwhite", base=4, slab_w=8, slab_h=4, seed=16)
    # Recessed dark slate drafting surface inside stone frame (x=6..25, y=4..14)
    base.rect(6, 4, 25, 14, rc("kawara", 2))
    base.hline(6, 25, 4, rc("kawara", 1))
    base.vline(6, 4, 14, rc("kawara", 1))
    base.hline(6, 25, 14, rc("kawara", 4))
    # Brass corner clips holding tablet
    for cx, cy in ((5, 4), (26, 4), (5, 14), (26, 14)):
        base.px(cx, cy, rc("yellow", 4))

    frames: list[Canvas] = []
    # Precompute 12-point elliptical magic circle on tablet (cx=15.5, cy=9.2, rx=7.2, ry=3.8)
    ring_pts: list[tuple[int, int]] = []
    for k in range(24):
        ang = -math.pi / 2 + 2.0 * math.pi * (k / 24.0)
        px_x = int(round(15.5 + 7.2 * math.cos(ang)))
        px_y = int(round(9.2 + 3.6 * math.sin(ang)))
        ring_pts.append((px_x, max(5, min(13, px_y))))

    for f in range(n_frames):
        cv = base.clone()
        # Self-drawing golden rune arc: reveals progressively and pulses at completion
        lit_count = 6 + int(round((f / (n_frames - 1)) * 18))
        for idx_p, (rx_p, ry_p) in enumerate(ring_pts):
            if idx_p <= lit_count:
                is_head = idx_p >= lit_count - 1
                cv.px(
                    rx_p,
                    ry_p,
                    rc("white", 6) if is_head else (rc("yellow", 5) if idx_p % 2 == 0 else rc("yellow", 4)),
                )
            else:
                # Faint chalk guide dot
                if idx_p % 3 == 0:
                    cv.px(rx_p, ry_p, rc("kawara", 3))

        # Inner star-triangle sigil lines inside y=6..12
        if f >= 3:
            c_in = rc("yellow", 5 if f >= 9 else 3)
            cv.hline(12, 19, 8, c_in)
            cv.hline(12, 19, 10, rc("glass", 5 if f >= 8 else 3))
            cv.px(15, 7, rc("white", 6) if f % 2 == 0 else rc("yellow", 5))
            cv.px(16, 11, rc("yellow", 4))

        # Levitating white-and-azure feather quill nib tracing the active point!
        nib_x, nib_y = ring_pts[min(len(ring_pts) - 1, lit_count)]
        nib_y = max(6, min(13, nib_y))
        # Gold nib at (nib_x, nib_y), feather shaft slanting up-right to (nib_x+4, nib_y-5)
        cv.px(nib_x, nib_y, rc("yellow", 5))
        for step in range(1, 6):
            qx = min(29, nib_x + step)
            qy = max(1, nib_y - step)
            cv.px(qx, qy, rc("white", 6) if step >= 2 else rc("yellow", 4))
            if step >= 2 and qy - 1 >= 1:
                cv.px(qx, qy - 1, rc("glass", 6) if step in (3, 4) else rc("coolwhite", 4))
            if step in (3, 4) and qx + 1 <= 29:
                cv.px(qx + 1, qy, rc("blue", 4))

        # Tiny golden ink sparkle near nib (strictly y=1..14)
        if f % 3 == 0 and nib_y - 1 >= 2:
            draw_sparkle(cv, max(3, nib_x - 1), max(2, nib_y - 2), 1, core=rc("white", 6), arm=rc("yellow", 4))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-quill-circle-easel", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 2. bd-v7-kit-celestial-armillary (3x3 = 48x48, 12f)
#    대형 황동 천구의 관측대 — 회전하는 세 겹 황동 궤도 고리와 중심 푸른 별수정
#    Static cells: (0,2),(1,2),(2,2). Animated cells: rows 0..1 [y=1..31].
# ==============================================================================


def build_celestial_armillary() -> list[Canvas]:
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 23.5, 43.0, 17.5, 3.8)

    # Stepped octagonal white-marble & slate observatory plinth (y=32..45)
    fill_stone_top(base, 8, 39, 39, 44, ramp="stone", base=4, slab_w=8, slab_h=3, seed=21)
    fill_ashlar(base, 11, 33, 36, 40, ramp="white", base=4, course_h=4, block_w=7, seed=22)
    fill_stone_top(base, 10, 32, 37, 34, ramp="white", base=5, slab_w=7, slab_h=2, seed=23)
    # Brass degree plaque & corner bolts on pedestal front
    base.rect(18, 35, 29, 39, rc("navy", 1))
    base.frame(18, 35, 29, 39, rc("yellow", 3))
    base.hline(20, 27, 37, rc("yellow", 5))
    for bx in (12, 35):
        base.rect(bx, 35, bx + 1, 38, rc("yellow", 3))

    # Static heavy brass cradle yoke & meridian base arc in y=27..31
    _brass_post(base, 22, 28, 31, w=4)
    for dx in range(-13, 14):
        arc_y = int(round(29.5 - 3.0 * (1.0 - (dx / 13.0) ** 2)))
        y_draw = max(25, min(31, 31 - (29 - arc_y)))
        base.px(24 + dx, y_draw, rc("yellow", 3 if dx > 0 else 4))
        if y_draw + 1 <= 31:
            base.px(24 + dx, y_draw + 1, rc("cha", 1))

    # Fixed outer meridian ring silhouette (cx=23.5, cy=16.5, rx=14.5, ry=13.0, clamped y=2..30)
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        mx = int(round(23.5 + 14.5 * math.cos(rad)))
        my = int(round(16.5 + 12.8 * math.sin(rad)))
        if 2 <= my <= 30:
            c_mer = rc("yellow", 5) if (mx < 22 and my < 16) else (rc("yellow", 3) if mx < 28 else rc("cha", 2))
            base.px(mx, my, c_mer)
            if 3 <= my <= 29:
                base.px(mx + (1 if mx < 24 else -1), my, rc("yellow", 2 if mx >= 24 else 4))
    # Finial pointer at zenith (y=1..3)
    base.vline(23, 1, 3, rc("yellow", 5))
    base.vline(24, 1, 3, rc("yellow", 3))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)

        # Ring 1: Ecliptic brass band tilting & precessing
        rx1 = 12.5
        ry1 = max(2.2, abs(9.5 * math.sin(ph)))
        tilt1 = 0.38 * math.cos(ph)
        # Ring 2: Equatorial brass band counter-rotating
        rx2 = max(2.5, abs(11.0 * math.cos(ph + 0.7)))
        ry2 = 10.5
        tilt2 = -0.32 * math.sin(ph)
        # Ring 3: Inner colure golden hoop
        rx3 = 7.5
        ry3 = max(2.0, abs(6.8 * math.sin(ph * 2.0 + 0.4)))

        # Back halves first (sin(t) < 0)
        for step in range(48):
            t = 2.0 * math.pi * (step / 48.0)
            if math.sin(t) < 0:
                x1 = int(round(23.5 + rx1 * math.cos(t)))
                y1 = int(round(16.5 + ry1 * math.sin(t) + tilt1 * rx1 * math.cos(t)))
                if 3 <= y1 <= 29:
                    cv.px(x1, y1, rc("cha", 3))
                x2 = int(round(23.5 + rx2 * math.cos(t)))
                y2 = int(round(16.5 + ry2 * math.sin(t) + tilt2 * rx2 * math.cos(t)))
                if 3 <= y2 <= 29:
                    cv.px(x2, y2, rc("yellow", 2))

        # Central levitating azure star-crystal core at (23..24, 15..17)
        pulse = (f % 4 == 0)
        cv.disc(23.5, 16.5, 3.3, rc("navy", 1))
        cv.disc(23.5, 16.5, 2.5, rc("blue", 4))
        cv.rect(23, 15, 24, 17, rc("glass", 5))
        cv.px(23, 15, rc("white", 6))
        cv.px(23, 16, rc("white", 6) if pulse else rc("glass", 6))
        if f % 3 == 0:
            draw_sparkle(cv, 23, 15, 2, core=rc("white", 6), arm=rc("glass", 6))

        # Front halves of the 3 brass rings + orbital planet beads
        for step in range(48):
            t = 2.0 * math.pi * (step / 48.0)
            if math.sin(t) >= 0:
                x1 = int(round(23.5 + rx1 * math.cos(t)))
                y1 = int(round(16.5 + ry1 * math.sin(t) + tilt1 * rx1 * math.cos(t)))
                if 3 <= y1 <= 30:
                    cv.px(x1, y1, rc("yellow", 5 if x1 < 24 else 3))
                x2 = int(round(23.5 + rx2 * math.cos(t)))
                y2 = int(round(16.5 + ry2 * math.sin(t) + tilt2 * rx2 * math.cos(t)))
                if 3 <= y2 <= 30:
                    cv.px(x2, y2, rc("yellow", 4 if x2 < 25 else 2))
            x3 = int(round(23.5 + rx3 * math.cos(t)))
            y3 = int(round(16.5 + ry3 * math.sin(t)))
            if 4 <= y3 <= 29 and (math.sin(t) >= 0 or step % 2 == 0):
                cv.px(x3, y3, rc("orange", 5 if math.sin(t) >= 0 else 3))

        # Orbiting silver-cyan moon bead on Ring 1
        bx = int(round(23.5 + rx1 * math.cos(ph)))
        by = max(4, min(29, int(round(16.5 + ry1 * math.sin(ph) + tilt1 * rx1 * math.cos(ph)))))
        cv.rect(bx, by, min(45, bx + 1), min(30, by + 1), rc("glass", 6))
        cv.px(bx, by, rc("white", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-celestial-armillary",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1)},
    )
    return frames


# ==============================================================================
# 3. bd-v7-kit-skyship-mooring-mast (3x4 = 48x64, 8f)
#    마도 비행정 계류 첨탑 — 부유 마력석 닻과 바람에 나부끼는 신호 깃발
#    Static cells: rows 2..3 [y=32..63]. Animated cells: rows 0..1 [y=0..31].
# ==============================================================================


def build_skyship_mooring_mast() -> list[Canvas]:
    w, h, n_frames = 48, 64, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 23.5, 58.5, 18.5, 4.2)

    # Heavy octagonal stone mooring bastion in rows 2..3 (y=36..59)
    fill_ashlar(base, 9, 43, 38, 58, ramp="stone", base=3, course_h=5, block_w=8, seed=31)
    fill_stone_top(base, 8, 38, 39, 43, ramp="stone", base=5, slab_w=7, slab_h=3, seed=32)
    # Buttress piers left & right
    fill_ashlar(base, 6, 46, 10, 58, ramp="stone", base=4, course_h=4, block_w=4, seed=33)
    fill_ashlar(base, 37, 46, 41, 58, ramp="stone", base=2, course_h=4, block_w=4, seed=34)
    # Iron mooring capstan & coiled hawser rope on deck (y=34..41, static in row 2!)
    base.rect(12, 35, 16, 39, rc("steel", 3))
    base.hline(12, 16, 35, rc("steel", 5))
    base.rect(31, 36, 36, 40, rc("straw", 3))
    base.hline(32, 35, 36, rc("straw", 5))
    # Arched maintenance iron door on bastion front (x=20..27, y=47..58)
    base.rect(20, 48, 27, 58, rc("darkwood", 2))
    base.frame(20, 48, 27, 58, rc("steel", 1))
    base.hline(21, 26, 47, rc("steel", 4))
    base.px(25, 53, rc("yellow", 4))

    # Central steel-and-timber lattice spire rising from y=37 up to y=3
    fill_ashlar(base, 19, 32, 28, 38, ramp="kawara", base=3, course_h=3, block_w=5, seed=35)
    # Upper mast shaft in y=5..31
    for y in range(5, 32):
        t = (31 - y) / 26.0
        half = int(round(3.5 - t * 1.8))
        xa, xb = 23 - half, 24 + half
        for x in range(xa, xb + 1):
            if x == xa:
                base.px(x, y, rc("steel", 5))
            elif x == xb:
                base.px(x, y, rc("steel", 1))
            elif (y % 5 == 0):
                base.px(x, y, rc("yellow", 4))
            else:
                base.px(x, y, rc("steel", 3))
    # Brass docking ring & yardarm crossbar at y=10..12
    base.hline(11, 36, 11, rc("yellow", 4))
    base.hline(11, 36, 12, rc("cha", 2))
    base.ring_ellipse(23.5, 5.5, 3.2, 3.2, 1.2, rc("yellow", 5))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)
        bob = int(round(math.sin(ph) * 1.2))

        # Left side: Levitating azure mana-stone skyship anchor suspended from yardarm (x=7..16, y=13..29)
        ay = 20 + bob
        # Glowing tether chain from (12, 12) down to anchor top
        for cy_t in range(13, ay - 3):
            cv.px(12, cy_t, rc("glass", 6) if (cy_t + f) % 2 == 0 else rc("blue", 4))
        # Faceted mana crystal + iron anchor flukes (strictly y<=30)
        cv.poly([(12, ay - 4), (15, ay), (12, ay + 5), (9, ay)], rc("blue", 4))
        cv.vline(12, ay - 3, ay + 4, rc("glass", 6))
        cv.px(11, ay - 2, rc("white", 6))
        # Curved brass/iron anchor arms at ay+3..ay+6
        cv.hline(8, 16, min(30, ay + 4), rc("steel", 4))
        cv.px(7, min(30, ay + 2), rc("yellow", 4))
        cv.px(8, min(30, ay + 3), rc("steel", 5))
        cv.px(17, min(30, ay + 2), rc("yellow", 3))
        cv.px(16, min(30, ay + 3), rc("steel", 2))
        if f % 2 == 0:
            draw_sparkle(cv, 12, max(13, ay - 1), 1, core=rc("white", 6), arm=rc("glass", 5))

        # Right side: Twin swallowtail signal pennants billowing East (x=26..45, y=7..25)
        # Upper royal-blue & gold pennant from mast (x=26..45, y=6..11)
        for dx in range(18):
            x = 26 + dx
            wave = int(round(math.sin(ph - dx * 0.42) * (0.5 + dx * 0.09)))
            h_band = max(1, 4 - dx // 6)
            y_top = max(2, 6 + wave)
            for dy in range(h_band):
                py = min(30, y_top + dy)
                if dy == 0:
                    cv.px(x, py, rc("yellow", 5 if dx < 10 else 4))
                elif dy == h_band - 1:
                    cv.px(x, py, rc("navy", 1))
                else:
                    cv.px(x, py, rc("blue", 4 if (dx + f) % 5 != 0 else 5))

        # Lower crimson-and-cream wind streamer from yardarm (x=34..46, y=13..20)
        for dx in range(12):
            x = 34 + dx
            wave2 = int(round(math.cos(ph - dx * 0.5) * (0.6 + dx * 0.1)))
            py = max(13, min(30, 14 + wave2 + dx // 5))
            cv.px(x, py, rc("red", 4 if dx % 3 != 0 else 5))
            cv.px(x, min(30, py + 1), rc("cream", 5) if dx < 7 else rc("maple", 2))

        # Beacon glint at mast peak (y=2..4)
        if f in (0, 1, 4, 5):
            draw_sparkle(cv, 24, 3, 2 if f in (0, 4) else 1, core=rc("white", 6), arm=rc("glass", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-skyship-mooring-mast",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1)},
    )
    return frames


# ==============================================================================
# 4. bd-v7-kit-floating-lantern-tree (3x4 = 48x64, 12f)
#    등불 열매 고목나무 — 푸른·호박빛 마법 등불이 가지마다 흔들리는 학원 정원 거목
#    Static cells: row 3 [y=48..63]. Animated cells: rows 0..2 [y=0..47].
# ==============================================================================


def build_floating_lantern_tree() -> list[Canvas]:
    w, h, n_frames = 48, 64, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 24.0, 58.0, 19.0, 4.5)

    # Low academy stone tree-ring curb & gnarled roots in row 3 (y=48..60)
    fill_stone_top(base, 8, 53, 39, 59, ramp="stone", base=4, slab_w=7, slab_h=3, seed=41)
    scatter_moss(base, 9, 54, 38, 59, density=4, seed=42)
    # Trunk & roots rising from y=57 up into canopy y=24
    for y in range(26, 58):
        spread = max(0, (y - 46) // 2)
        xa = 19 - spread
        xb = 28 + spread
        for x in range(xa, xb + 1):
            rel = (x - xa) / max(1, xb - xa)
            gh = hash2d(x, y, 43)
            if x == xa or x == xb:
                base.px(x, y, rc("wood", 0))
            elif rel < 0.32:
                base.px(x, y, rc("wood", 5 if (gh & 3) == 0 else 4))
            elif rel < 0.68:
                base.px(x, y, rc("wood", 3 if (gh & 3) else 2))
            else:
                base.px(x, y, rc("wood", 1))
    # Spreading boughs in y=24..34
    base.line(21, 32, 10, 25, rc("wood", 3))
    base.line(21, 33, 10, 26, rc("wood", 1))
    base.line(26, 32, 37, 25, rc("wood", 2))
    base.line(26, 33, 37, 26, rc("wood", 0))

    # Lush multi-lobed 3/4 ancient canopy in y=3..35 (strictly above y=48!)
    draw_foliage_cluster(base, 13, 22, 9, ramp="foliage", seed=44)
    draw_foliage_cluster(base, 35, 23, 9, ramp="foliage", seed=45)
    draw_foliage_cluster(base, 24, 13, 11, ramp="foliage", seed=46)
    draw_foliage_cluster(base, 16, 15, 8, ramp="midori", seed=47)
    draw_foliage_cluster(base, 31, 16, 8, ramp="midori", seed=48)
    draw_foliage_cluster(base, 24, 21, 9, ramp="foliage", seed=49)

    # Fallen petals on static stone ring in row 3
    for px_x, px_y, col in ((12, 56, rc("yellow", 4)), (33, 57, rc("glass", 5)), (20, 58, rc("cream", 5))):
        base.px(px_x, px_y, col)

    # 6 magic fruit lanterns: (anchor_x, anchor_y, is_amber, phase_offset) — all stay within y=14..45!
    lanterns = [
        (9, 28, True, 0.0),
        (16, 31, False, 1.1),
        (24, 27, True, 2.2),
        (32, 31, False, 3.3),
        (39, 28, True, 4.4),
        (19, 17, False, 5.2),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)

        for lx0, ly0, is_amber, p_off in lanterns:
            sway = int(round(math.sin(ph + p_off) * 1.1))
            lx = lx0 + sway
            # Brass hanging chain from canopy
            cv.vline(lx0, ly0 - 2, ly0, rc("cha", 2))
            cv.px(lx, ly0 + 1, rc("yellow", 4))
            # Fruit-shaped glass lantern body (3x4 px, strictly y<=45)
            if is_amber:
                c_rim, c_mid, c_core = rc("orange", 3), rc("yellow", 4), rc("white", 6)
            else:
                c_rim, c_mid, c_core = rc("blue", 4), rc("glass", 5), rc("white", 6)
            cv.rect(lx - 1, ly0 + 2, lx + 1, ly0 + 5, c_mid)
            cv.px(lx - 1, ly0 + 5, c_rim)
            cv.px(lx + 1, ly0 + 5, c_rim)
            cv.px(lx, ly0 + 3, c_core if (f + int(p_off * 2)) % 3 != 0 else c_mid)
            cv.px(lx, ly0 + 6, rc("yellow", 3))

        # Drifting firefly/starlight motes around canopy (strictly y=6..45)
        for m_i in range(4):
            ang = ph + m_i * 1.57
            mx = int(round(24 + 15 * math.cos(ang)))
            my = max(6, min(45, int(round(24 + 11 * math.sin(ang * 2.0)))))
            cv.px(mx, my, rc("yellow", 5) if m_i % 2 == 0 else rc("glass", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-floating-lantern-tree",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1, 2)},
    )
    return frames


# ==============================================================================
# 5. bd-v7-kit-frozen-ancient-behemoth (3x3 = 48x48, 12f)
#    빙결 봉인된 고대 마수 기둥 — 투명한 청빙 결정 속에 봉인된 거대 뿔 마수와 서리 냉기
#    Static cells: row 2 [y=32..47]. Animated cells: rows 0..1 [y=0..31].
# ==============================================================================


def build_frozen_ancient_behemoth() -> list[Canvas]:
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 24.0, 43.0, 18.5, 4.0)

    # Cracked rune-inscribed seal pedestal & basal ice shards in row 2 (y=32..45)
    fill_ashlar(base, 8, 35, 39, 44, ramp="kawara", base=3, course_h=4, block_w=7, seed=51)
    fill_stone_top(base, 7, 32, 40, 35, ramp="coolwhite", base=4, slab_w=7, slab_h=2, seed=52)
    # Basal jagged blue ice outcrops on pedestal (y=32..42)
    base.poly([(9, 42), (12, 33), (16, 42)], rc("glass", 4))
    base.line(12, 33, 11, 41, rc("white", 6))
    base.poly([(32, 42), (36, 33), (39, 42)], rc("blue", 4))
    base.line(36, 33, 35, 41, rc("glass", 6))
    # Carved seal runes on front stone plinth
    for rx in (19, 23, 27):
        base.vline(rx, 37, 41, rc("glass", 5))

    # Towering 3/4 hexagonal glacier crystal column in y=2..31
    for y in range(3, 32):
        # Tapered crystal crown above y=9
        inset = max(0, (10 - y) * 1.4) if y < 10 else 0
        xa = int(round(10 + inset))
        xb = int(round(37 - inset))
        for x in range(xa, xb + 1):
            if x == xa or x == xb:
                base.px(x, y, rc("navy", 2) if x == xb else rc("glass", 2))
            elif y <= 7:
                # 3/4 sunlit top crystal facet plane!
                base.px(x, y, rc("white", 6) if x < 24 else rc("glass", 6))
            elif x < 18:
                base.px(x, y, rc("glass", 6 if (x + y) % 7 == 0 else 5))
            elif x < 29:
                base.px(x, y, rc("glass", 4))
            else:
                base.px(x, y, rc("blue", 4 if (x - y) % 6 == 0 else 3))

    # Sealed horned ancient behemoth silhouette frozen deep inside crystal (x=15..32, y=10..29)
    # Massive hunched shoulders & head
    base.ellipse(23.5, 21.5, 6.8, 7.5, rc("navy", 1))
    base.ellipse(23.5, 16.5, 5.0, 4.2, rc("navy", 0))
    # Sweeping curved ancient horns piercing left & right inside the ice!
    for step in range(7):
        base.px(18 - step, 16 - step // 2, rc("coolwhite", 3 if step < 4 else 5))
        base.px(18 - step, 17 - step // 2, rc("kawara", 2))
        base.px(29 + step, 16 - step // 2, rc("coolwhite", 2 if step < 4 else 4))
        base.px(29 + step, 17 - step // 2, rc("kawara", 1))
    # Fanged maw & frost-refraction diagonal sheen over the beast so it looks encased in glass
    base.hline(21, 26, 20, rc("kawara", 4))
    base.line(14, 27, 27, 11, rc("glass", 6))
    base.line(15, 27, 28, 11, rc("white", 6))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)

        # Slumbering sealed amber-crimson eyes faintly pulsing behind glacier wall (y=16..17)
        eye_glow = 5 if f in (2, 3, 4) else (4 if f in (1, 5) else 2)
        cv.px(21, 16, rc("red", eye_glow))
        cv.px(22, 16, rc("yellow", 4) if eye_glow == 5 else rc("red", eye_glow))
        cv.px(25, 16, rc("red", eye_glow))
        cv.px(26, 16, rc("yellow", 4) if eye_glow == 5 else rc("red", eye_glow))

        # Cold frost vapor wisps curling off left & right crystal flanks (strictly y=6..30)
        for v_i, (vx0, vy0, dir_x) in enumerate(((9, 24, -1), (38, 22, 1), (11, 14, -1), (37, 13, 1))):
            prog = ((f / n_frames) + v_i * 0.25) % 1.0
            vx = vx0 + int(round(dir_x * prog * 4.5))
            vy = max(4, min(30, int(round(vy0 - prog * 5.0 + math.sin(ph + v_i) * 1.0))))
            if prog < 0.82:
                cv.px(vx, vy, rc("white", 6) if prog < 0.35 else rc("coolwhite", 4))
                if 4 <= vy + 1 <= 30:
                    cv.px(vx - dir_x, vy + 1, rc("glass", 5))

        # Ice facet glints
        glints = [(14, 9), (33, 12), (23, 5), (16, 25)]
        gx, gy = glints[f % 4]
        draw_sparkle(cv, gx, gy, 2 if f % 3 == 0 else 1, core=rc("white", 6), arm=rc("glass", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-frozen-ancient-behemoth",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1)},
    )
    return frames


# ==============================================================================
# 6. bd-v7-kit-folk-spell-stall (3x2 = 48x32, 8f)
#    민간 마법 잡동사니 노점 — 꽃 피우는 마법 화분·구리 주전자·색색 두루마리 좌판
#    Static cells: row 1 [y=16..31]. Animated cells: row 0 [y=0..15].
# ==============================================================================


def build_folk_spell_stall() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 23.5, 28.0, 20.5, 3.2)

    # Cedar market stall counter & patterned folk cloth front in row 1 (y=16..28)
    fill_wood_planks(base, 4, 16, 43, 27, ramp="cedar", base=4, plank_size=4, seed=61)
    # Teal & gold embroidered folk apron across front center (x=10..37, y=18..26)
    base.rect(10, 18, 37, 26, rc("teal", 3))
    base.frame(10, 18, 37, 26, rc("teal", 1))
    base.hline(11, 36, 18, rc("teal", 5))
    for tx in range(12, 36, 4):
        base.px(tx, 24, rc("yellow", 4))
        base.px(tx + 1, 25, rc("yellow", 5))
    # Side crate of colorful folk spell scrolls at right (x=36..44, y=20..28)
    fill_wood_planks(base, 36, 21, 44, 28, ramp="wood", base=3, plank_size=3, seed=62)
    for sx, col in ((37, rc("red", 4)), (39, rc("yellow", 5)), (41, rc("blue", 4)), (43, rc("pink", 4))):
        base.vline(sx, 19, 22, col)
        base.px(sx, 18, rc("cream", 6))

    # Stall tabletop plane & side posts spanning y=3..17
    fill_wood_planks(base, 4, 14, 43, 17, ramp="cedar", base=5, plank_size=5, seed=63)
    base.hline(5, 42, 16, rc("cedar", 6))  # static lip at y=16
    base.vline(5, 5, 16, rc("wood", 3))
    base.vline(42, 5, 16, rc("wood", 2))

    # Striped 3/4 cloth awning at top of row 0 (y=1..7, x=3..44)
    for y in range(1, 8):
        xa, xb = 5 - (y // 3), 42 + (y // 3)
        for x in range(xa, xb + 1):
            stripe = ((x - 3) // 4) % 2 == 0
            if y == 7:
                # Scalloped valance
                if (x % 3) != 0:
                    base.px(x, y, rc("red", 3) if stripe else rc("cream", 4))
            else:
                c_r = "red" if stripe else "cream"
                idx = 5 if y <= 3 else (4 if y <= 5 else 2)
                base.px(x, y, rc(c_r, idx))
    base.frame(4, 1, 43, 2, rc("wood", 1))

    # Props on upper table (y=10..15):
    # 1) Terracotta flowerpots at x=9..13 and x=16..20
    for px0 in (9, 16):
        base.rect(px0, 13, px0 + 3, 15, rc("brick", 4))
        base.hline(px0 - 1, px0 + 4, 13, rc("brick", 5))
    # 2) Polished copper kettle at x=24..29, y=11..15
    base.ellipse(26.5, 13.5, 2.8, 2.2, rc("orange", 4))
    base.px(25, 12, rc("yellow", 5))
    base.px(29, 12, rc("orange", 5))  # spout
    base.hline(25, 28, 10, rc("cha", 2))  # handle
    # 3) Stacked ribboned spell scrolls on table right (x=33..40, y=12..15)
    base.rect(33, 13, 40, 15, rc("cream", 5))
    base.rect(34, 11, 39, 12, rc("kinari", 4))
    base.px(36, 13, rc("blue", 4))
    base.px(36, 11, rc("red", 4))

    frames: list[Canvas] = []
    # Bloom stages across 8 frames: 0=bud, 1=half, 2=full, 3=sparkle full, 4=full, 5=half, 6=bud, 7=sprout
    bloom_seq = [0, 1, 2, 3, 2, 1, 0, 1]
    for f in range(n_frames):
        cv = base.clone()
        st = bloom_seq[f]

        # Pot 1 (x=10..11, y=9..12): Sky-blue starflower blooming!
        cv.vline(11, 11, 12, rc("foliage", 4))
        if st == 0:
            cv.rect(10, 10, 11, 11, rc("blue", 4))
        elif st == 1:
            cv.rect(10, 9, 12, 11, rc("blue", 5))
            cv.px(11, 10, rc("yellow", 5))
        else:
            cv.disc(11, 10, 2.1, rc("glass", 6) if st == 3 else rc("blue", 5))
            cv.px(11, 10, rc("yellow", 5))
            if st == 3:
                cv.px(9, 8, rc("white", 6))

        # Pot 2 (x=17..18, y=9..12): Rose-gold folk blossom (phase shifted)
        st2 = bloom_seq[(f + 4) % n_frames]
        cv.vline(18, 11, 12, rc("foliage", 4))
        if st2 == 0:
            cv.rect(17, 10, 18, 11, rc("pink", 4))
        elif st2 == 1:
            cv.rect(17, 9, 19, 11, rc("pink", 5))
            cv.px(18, 10, rc("yellow", 5))
        else:
            cv.disc(18, 10, 2.1, rc("pink", 5))
            cv.px(18, 10, rc("white", 6) if st2 == 3 else rc("yellow", 5))

        # Cozy mana-steam puffs rising from copper kettle spout (x=29..32, y=7..11, strictly y<=15)
        for p_i in range(2):
            prog = ((f + p_i * 4) % n_frames) / n_frames
            sy = int(round(11 - prog * 4.0))
            sx = 30 + int(round(math.sin(prog * 6.28) * 1.0))
            if 7 <= sy <= 11:
                cv.px(sx, sy, rc("white", 6) if prog < 0.5 else rc("coolwhite", 4))

        # Swaying paper charm talismans under awning eaves (x=7, 40 at y=8..10)
        sway = 1 if f in (2, 3, 4) else (0 if f in (1, 5) else -1)
        cv.px(7 + sway, 8, rc("yellow", 5))
        cv.px(7 + sway, 9, rc("yellow", 4))
        cv.px(40 + sway, 8, rc("glass", 6))
        cv.px(40 + sway, 9, rc("blue", 4))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-folk-spell-stall", frames, {(0, 0), (1, 0), (2, 0)})
    return frames


# ==============================================================================
# 7. bd-v7-kit-starlight-book-fountain (3x3 = 48x48, 12f)
#    펼쳐진 마도서 별빛 분수 — 석조 거대 책 조형물에서 은빛 마력수가 솟구치는 광장 분수
#    Static cells: row 2 [y=32..47]. Animated cells: rows 0..1 [y=0..31].
# ==============================================================================


def build_starlight_book_fountain() -> list[Canvas]:
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 23.5, 43.0, 20.0, 4.0)

    # Octagonal plaza fountain front parapet & step in row 2 (y=32..45, 100% static!)
    fill_stone_top(base, 5, 40, 42, 45, ramp="stone", base=4, slab_w=8, slab_h=3, seed=71)
    fill_ashlar(base, 7, 33, 40, 41, ramp="white", base=4, course_h=4, block_w=7, seed=72)
    fill_stone_top(base, 6, 32, 41, 34, ramp="white", base=5, slab_w=7, slab_h=2, seed=73)
    # Gold star-crest medallion on front parapet
    base.rect(20, 35, 27, 40, rc("navy", 2))
    base.frame(20, 35, 27, 40, rc("yellow", 4))
    base.px(23, 37, rc("white", 6))
    base.px(24, 38, rc("yellow", 5))

    # Upper/side fountain rim & deep lapis starlight water pool in y=16..31
    fill_stone_top(base, 6, 16, 41, 31, ramp="white", base=5, slab_w=7, slab_h=4, seed=74)
    # Recessed water basin inside x=9..38, y=19..30
    base.rect(9, 19, 38, 30, rc("navy", 2))
    base.hline(9, 38, 19, rc("navy", 0))
    base.rect(10, 21, 37, 30, rc("blue", 3))

    # Central sculpted giant open grimoire stone monument (x=13..34, y=7..23)
    # Stone pedestal riser in water
    fill_ashlar(base, 18, 20, 29, 25, ramp="coolwhite", base=3, course_h=3, block_w=5, seed=75)
    # Angled stone book covers (navy/kawara trim) & sculpted open limestone pages
    base.rect(12, 10, 35, 21, rc("kawara", 2))
    # Left sculpted stone page (x=13..23, y=9..20) & right page (x=24..34, y=9..20)
    for y in range(9, 21):
        arch = 1 if y == 9 else 0
        for x in range(13 + arch, 24):
            base.px(x, y, rc("white", 6 if y < 14 else 5))
        for x in range(24, 35 - arch):
            base.px(x, y, rc("coolwhite", 5 if y < 14 else 3))
    # Center book spine crease & engraved gold rune lines on stone pages
    base.vline(23, 10, 20, rc("coolwhite", 2))
    base.vline(24, 10, 20, rc("coolwhite", 1))
    for ry in (12, 15, 18):
        base.hline(15, 21, ry, rc("yellow", 4))
        base.hline(26, 32, ry, rc("yellow", 3))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)

        # Twin parabolic starlight-mana water arcs spouting from the open book spine (23.5, 10)
        # Landing into basin at x=12, y=26 and x=35, y=26 (strictly y=3..30!)
        for side in (-1, 1):
            for step in range(18):
                t = step / 17.0
                jx = int(round(23.5 + side * (1.0 + t * 11.5)))
                jy = int(round(10.0 - 6.2 * math.sin(math.pi * t) + t * 16.0))
                if 3 <= jy <= 30:
                    shimmer = ((step - f) % 4 == 0)
                    cv.px(jx, jy, rc("white", 6) if shimmer else rc("glass", 6))
                    if 4 <= jy + 1 <= 30 and step % 2 == 0:
                        cv.px(jx, jy + 1, rc("glass", 4))

        # Central cresting silver-white fountain plume above spine (x=22..25, y=3..10)
        crest_h = 5 + int(round(math.sin(ph * 2) * 1.0))
        for dy in range(crest_h):
            py = 10 - dy
            cv.px(23, py, rc("white", 6) if (dy + f) % 2 == 0 else rc("glass", 6))
            cv.px(24, py, rc("glass", 6) if (dy + f) % 2 == 0 else rc("blue", 5))

        # Expanding concentric ripples around left & right splash zones in basin (y=23..30)
        for side_cx, phase_off in ((13.0, 0.0), (34.0, 0.5)):
            prog = ((f / n_frames) + phase_off) % 1.0
            rx = 1.5 + prog * 4.2
            ry = 0.8 + prog * 1.8
            c_rip = rc("white", 6) if prog < 0.35 else (rc("glass", 5) if prog < 0.7 else rc("blue", 4))
            for ang_i in range(12):
                ang = 2.0 * math.pi * (ang_i / 12.0)
                px_x = int(round(side_cx + rx * math.cos(ang)))
                px_y = int(round(26.5 + ry * math.sin(ang)))
                if 10 <= px_x <= 37 and 22 <= px_y <= 30:
                    cv.px(px_x, px_y, c_rip)

        # Starlight sparkle glints over water & open grimoire (y=4..29)
        sp_pts = [(16, 6), (31, 5), (20, 27), (27, 28)]
        sx, sy = sp_pts[f % 4]
        draw_sparkle(cv, sx, sy, 2 if f % 3 == 0 else 1, core=rc("white", 6), arm=rc("yellow", 4))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-starlight-book-fountain",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1)},
    )
    return frames


# ==============================================================================
# 8. bd-v7-kit-silver-winged-griffon-perch (2x3 = 32x48, 8f)
#    마도 서신 그리폰 횃대 — 깃털 손질하며 날개를 접었다 펴는 전령 영조 석조 횃대
#    Static cells: row 2 [y=32..47]. Animated cells: rows 0..1 [y=0..31].
# ==============================================================================


def build_silver_winged_griffon_perch() -> list[Canvas]:
    w, h, n_frames = 32, 48, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 43.0, 12.0, 3.5)

    # Carved limestone courier column & dispatch box in row 2 (y=32..45)
    fill_stone_top(base, 5, 40, 26, 44, ramp="stone", base=4, slab_w=6, slab_h=3, seed=81)
    fill_ashlar(base, 8, 32, 23, 41, ramp="white", base=4, course_h=4, block_w=6, seed=82)
    # Leather & brass courier dispatch tube box mounted on pillar (x=11..20, y=34..39)
    base.rect(11, 34, 20, 39, rc("cha", 4))
    base.frame(11, 34, 20, 39, rc("wood", 1))
    base.hline(12, 19, 35, rc("yellow", 4))
    base.px(15, 36, rc("red", 4))  # wax seal

    # Upper pillar capital & cushioned brass T-perch in y=24..31
    fill_ashlar(base, 10, 27, 21, 31, ramp="white", base=4, course_h=3, block_w=5, seed=83)
    base.rect(5, 25, 26, 27, rc("wood", 4))
    base.hline(5, 26, 25, rc("cedar", 6))
    base.rect(4, 24, 5, 27, rc("yellow", 4))
    base.rect(26, 24, 27, 27, rc("yellow", 3))

    # Wing states across 8 frames:
    # 0,1 = folded regal; 2 = half-spread; 3,4 = full majestic silver wing spread; 5 = half-spread; 6,7 = preening tilt
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        # Golden talons gripping perch at y=24..25
        cv.rect(12, 24, 13, 25, rc("yellow", 4))
        cv.rect(18, 24, 19, 25, rc("yellow", 4))

        # Sweeping tufted lion-griffon tail behind perch (x=19..24, y=26..30, strictly y<=30)
        cv.line(19, 25, 23, 29, rc("cream", 4))
        cv.rect(23, 28, 24, 30, rc("coolwhite", 5))

        if f in (3, 4):
            # Full majestic feathered silver wing spread (x=2..29, y=5..22)
            for side in (-1, 1):
                for dx in range(4, 14):
                    wx = 15 + side * dx if side == -1 else 16 + side * dx
                    arch = int(round((dx - 4) * 0.85 - ((dx - 9) ** 2) * 0.12))
                    wy_top = max(3, 14 - arch + (1 if f == 4 and dx > 9 else 0))
                    wy_bot = min(22, 22 - (dx - 3) // 2 + (dx % 2))
                    for wy in range(wy_top, wy_bot + 1):
                        if wy == wy_top:
                            cv.px(wx, wy, rc("white", 6))
                        elif wy == wy_bot:
                            cv.px(wx, wy, rc("navy", 2) if dx % 2 == 0 else rc("coolwhite", 1))
                        elif (wy - wy_top) <= 2:
                            cv.px(wx, wy, rc("coolwhite", 5 if side == -1 else 4))
                        else:
                            cv.px(wx, wy, rc("glass", 5) if (dx % 2 == 0) else rc("blue", 4))
        elif f in (2, 5):
            # Half-spread arched silver wings (x=5..26, y=8..22)
            for side in (-1, 1):
                for dx in range(4, 11):
                    wx = 15 + side * dx if side == -1 else 16 + side * dx
                    wy_top = 12 - (dx - 4) // 2 + (1 if dx >= 9 else 0)
                    wy_bot = 21 - (dx - 4) // 3
                    for wy in range(wy_top, wy_bot + 1):
                        if wy == wy_top:
                            cv.px(wx, wy, rc("white", 6))
                        elif wy == wy_bot:
                            cv.px(wx, wy, rc("coolwhite", 1))
                        else:
                            cv.px(wx, wy, rc("coolwhite", 5 if side == -1 else 3))
        else:
            # Folded layered silver-azure wings hugging flanks (x=9..22, y=13..23)
            for wy in range(13, 23):
                cv.px(10, wy, rc("white", 6) if wy < 18 else rc("coolwhite", 4))
                cv.px(11, wy, rc("coolwhite", 4) if wy % 2 == 0 else rc("blue", 4))
                cv.px(20, wy, rc("coolwhite", 3) if wy % 2 == 0 else rc("blue", 3))
                cv.px(21, wy, rc("coolwhite", 1))

        # Sculpted oval silver-and-cream griffon chest & body (x=11..20, y=13..24)
        cv.ellipse(15.5, 18.8, 4.3, 5.0, rc("coolwhite", 3))
        cv.ellipse(15.2, 18.4, 3.4, 4.2, rc("white", 6))
        cv.vline(11, 16, 21, rc("coolwhite", 1))
        cv.vline(20, 16, 21, rc("coolwhite", 1))
        # Courier leather harness & brass scroll cylinder across chest
        cv.line(12, 15, 19, 21, rc("cha", 3))
        cv.rect(14, 18, 17, 20, rc("yellow", 4))
        cv.px(15, 19, rc("blue", 4))

        # Sculpted eagle head & silver ear-plumes (preening turn on frames 6, 7)
        preen = f in (6, 7)
        hx = 12 if preen else 13
        cv.ellipse(hx + 2.5, 11.5, 2.8, 2.6, rc("coolwhite", 5))
        cv.rect(hx + 1, 10, hx + 4, 13, rc("white", 6))
        # Swept silver ear-tuft plumes
        cv.line(hx + 1, 9, hx - 1, 7, rc("white", 6))
        cv.line(hx + 4, 9, hx + 6, 7, rc("coolwhite", 4))
        # Fierce azure/ink eyes & hooked golden beak
        if preen:
            cv.px(hx + 1, 11, rc("ink", 0))
            cv.rect(hx - 2, 11, hx - 1, 12, rc("yellow", 5))
            cv.px(hx - 2, 13, rc("orange", 4))
        else:
            cv.px(hx + 1, 11, rc("ink", 0))
            cv.px(hx + 4, 11, rc("ink", 0))
            cv.rect(hx + 2, 11, hx + 3, 13, rc("yellow", 5))
            cv.px(hx + 2, 13, rc("orange", 4))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-silver-winged-griffon-perch",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1)},
    )
    return frames


# ==============================================================================
# 9. bd-v7-kit-floating-stepping-stones (3x2 = 48x32, 12f, bridge: "ew")
#    부유 마법 징검돌 다리 — 수면 위로 은은히 떠 있는 룬 각인 백석 디딤돌 (윗줄 동서 보행 가능)
# ==============================================================================


def build_floating_stepping_stones() -> list[Canvas]:
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # Three sculpted 3/4 white-marble stepping slabs across x=(2..14), (17..30), (33..45)
    slabs = [(2, 14), (17, 30), (33, 45)]
    for idx_s, (xa, xb) in enumerate(slabs):
        # Walkable top horizontal plane in row 0 (y=3..13)
        fill_stone_top(base, xa, 3, xb, 13, ramp="white", base=5, slab_w=6, slab_h=4, seed=91 + idx_s)
        # Beveled 3/4 front stone thickness at top of row 1 (y=14..18)
        fill_ashlar(base, xa, 14, xb, 18, ramp="coolwhite", base=3, course_h=3, block_w=6, seed=95 + idx_s)
        # Dark undercut beneath hovering stone (y=19)
        base.hline(xa + 1, xb - 1, 19, rc("navy", 0))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)

        for idx_s, (xa, xb) in enumerate(slabs):
            cx = (xa + xb) // 2
            wave = math.sin(ph - idx_s * 1.2)
            glow_hi = wave > 0.25
            c_rune = rc("white", 6) if wave > 0.65 else (rc("glass", 6) if glow_hi else rc("blue", 4))
            c_sub = rc("glass", 5) if glow_hi else rc("blue", 3)

            # Carved diamond levitation rune in center of walkable slab top (y=6..10)
            cv.hline(cx - 2, cx + 2, 8, c_rune)
            cv.vline(cx, 6, 10, c_rune)
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                cv.px(cx + dx, 8 + dy, c_sub)

            # Golden-cyan mana bridge filaments linking adjacent stones across gaps (x=15..16, 31..32)
            if idx_s < 2:
                gx0 = xb + 1
                for gx in (gx0, gx0 + 1):
                    cv.px(gx, 8, rc("glass", 6) if (gx + f) % 2 == 0 else rc("blue", 4))
                    cv.px(gx, 9, rc("yellow", 4) if glow_hi else rc("blue", 3))

            # Hovering anti-gravity water ripple ellipse beneath stone in row 1 (y=22..29)
            prog = ((f / n_frames) + idx_s * 0.33) % 1.0
            rx = 3.0 + prog * 2.8
            ry = 1.2 + prog * 1.2
            c_ring = rc("glass", 6) if prog < 0.4 else (rc("teal", 4) if prog < 0.75 else rc("blue", 3))
            cv.ring_ellipse(cx, 25.5, rx, ry, 1.0, c_ring)
            # Central levitation beam mote between stone underside (y=20) & water (y=24)
            my = 24 - int(round(prog * 3.0))
            cv.px(cx, my, rc("white", 6) if prog < 0.5 else rc("glass", 5))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-floating-stepping-stones",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1)},
    )
    return frames


# ==============================================================================
# 10. bd-v7-kit-mana-prism-beacon (1x3 = 16x48, 12f)
#     칠색 분광 마력 프리즘 탑 — 빛줄기를 굴절시키는 팔각 수정 기둥
#     Static cell: (0,2) [y=32..47]. Animated cells: (0,0),(0,1) [y=0..31].
# ==============================================================================


def build_mana_prism_beacon() -> list[Canvas]:
    w, h, n_frames = 16, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 7.5, 44.0, 6.5, 2.5)

    # Octagonal stone & brass pedestal base in cell (0,2) (y=32..44)
    fill_stone_top(base, 2, 40, 13, 44, ramp="stone", base=4, slab_w=5, slab_h=2, seed=101)
    fill_ashlar(base, 3, 34, 12, 40, ramp="white", base=4, course_h=3, block_w=5, seed=102)
    base.rect(2, 32, 13, 34, rc("yellow", 4))
    base.hline(3, 12, 32, rc("yellow", 5))
    base.hline(3, 12, 34, rc("cha", 2))

    # Octagonal crystal obelisk body in y=4..31
    for y in range(4, 32):
        inset = max(0, (10 - y) // 2) if y < 10 else 0
        xa, xb = 4 + inset, 11 - inset
        for x in range(xa, xb + 1):
            if x == xa:
                base.px(x, y, rc("glass", 2))
            elif x == xb:
                base.px(x, y, rc("navy", 1))
            elif y < 9:
                base.px(x, y, rc("white", 6) if x <= 7 else rc("glass", 6))
            elif x <= 6:
                base.px(x, y, rc("white", 5))
            elif x <= 8:
                base.px(x, y, rc("glass", 5))
            else:
                base.px(x, y, rc("blue", 4))

    spectrum: list[Color] = [
        rc("red", 5),
        rc("orange", 5),
        rc("yellow", 5),
        rc("green", 5),
        rc("glass", 6),
        rc("blue", 5),
        rc("pink", 5),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        # Cycling 7-color spectral refraction bands inside crystal facets (x=5..10, y=9..30)
        for y in range(9, 31):
            for x in range(5, 11):
                band = (x + y - f * 2) % 14
                if band < 7:
                    cv.px(x, y, spectrum[band])
                elif x == 6 and (y + f) % 4 == 0:
                    cv.px(x, y, rc("white", 6))

        # Refracted rainbow rays fanning slightly left & right at y=12..22 (within x=1..14, y=2..30)
        ray_c1 = spectrum[f % 7]
        ray_c2 = spectrum[(f + 3) % 7]
        for step in range(1, 4):
            cv.px(4 - step, 14 + step, ray_c1)
            cv.px(11 + step, 17 + step, ray_c2)

        # Apex starlight glint at y=2..4
        draw_sparkle(cv, 7, 3, 2 if f % 3 == 0 else 1, core=rc("white", 6), arm=spectrum[(f + 2) % 7])

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-mana-prism-beacon", frames, {(0, 0), (0, 1)})
    return frames


# ==============================================================================
# 11. bd-v7-kit-rune-bell-carillon (3x3 = 48x48, 8f)
#     성좌 편종 카리용 아치 — 크기 다른 청동 종 5개가 마력 파동으로 울리는 시계종탑 구조물
#     Static cells: row 2 [y=32..47]. Animated cells: rows 0..1 [y=0..31].
# ==============================================================================


def build_rune_bell_carillon() -> list[Canvas]:
    w, h, n_frames = 48, 48, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 23.5, 43.5, 20.5, 3.6)

    # Stepped stone carillon dais & twin arch piers in row 2 (y=32..45, 100% static!)
    fill_stone_top(base, 4, 40, 43, 45, ramp="stone", base=4, slab_w=8, slab_h=3, seed=111)
    fill_ashlar(base, 5, 32, 12, 41, ramp="white", base=4, course_h=4, block_w=4, seed=112)
    fill_ashlar(base, 35, 32, 42, 41, ramp="white", base=3, course_h=4, block_w=4, seed=113)
    # Carved golden star emblem on center step
    base.rect(20, 41, 27, 43, rc("navy", 2))
    base.hline(21, 26, 42, rc("yellow", 4))

    # Upper arch piers & sculpted constellation arch lintel in y=3..31
    fill_ashlar(base, 6, 10, 11, 31, ramp="white", base=4, course_h=4, block_w=4, seed=114)
    fill_ashlar(base, 36, 10, 41, 31, ramp="white", base=3, course_h=4, block_w=4, seed=115)
    # 3/4 arched stone cornice + dark-navy constellation frieze (y=3..11)
    fill_stone_top(base, 5, 3, 42, 7, ramp="white", base=5, slab_w=7, slab_h=2, seed=116)
    base.rect(7, 7, 40, 11, rc("navy", 1))
    base.hline(7, 40, 11, rc("yellow", 4))
    # Golden star studs along constellation frieze
    for sx, sy in ((11, 9), (17, 8), (24, 9), (30, 8), (36, 9)):
        base.px(sx, sy, rc("yellow", 5))
    # Iron suspension beam at y=12
    base.hline(11, 36, 12, rc("kuro", 2))

    # 5 graduated bronze bells: (cx, bell_w, bell_h)
    bells = [
        (13, 3, 4),
        (18, 3, 5),
        (24, 5, 7),
        (30, 3, 5),
        (35, 3, 4),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        active_bell = f % 5

        for b_i, (bcx, bw, bh) in enumerate(bells):
            swing = 0
            if b_i == active_bell:
                swing = 1 if (f % 2 == 0) else -1
            elif (b_i + 1) % 5 == active_bell:
                swing = -1 if (f % 2 == 0) else 1

            cx_b = bcx + swing
            cv.vline(bcx, 13, 14, rc("steel", 3))
            half = bw // 2
            for dy in range(bh):
                y = 15 + dy
                flare = 1 if dy == bh - 1 else 0
                for x in range(cx_b - half - flare, cx_b + half + flare + 1):
                    if x == cx_b - half - flare:
                        cv.px(x, y, rc("yellow", 5))
                    elif x == cx_b + half + flare:
                        cv.px(x, y, rc("cha", 2))
                    else:
                        cv.px(x, y, rc("yellow", 4) if dy < bh - 1 else rc("orange", 4))
            # Bronze clapper bead
            cv.px(cx_b + swing, 15 + bh, rc("yellow", 5))

            # Glowing golden-cyan sonic chime ring around active bell (strictly y<=30!)
            if b_i == active_bell:
                ry_wave = min(29, 16 + bh + 2)
                cv.ring_ellipse(cx_b, ry_wave, bw + 1.5, 2.0, 1.0, rc("glass", 6))
                draw_sparkle(cv, cx_b, max(14, 15 + bh // 2), 1, core=rc("white", 6), arm=rc("yellow", 5))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-rune-bell-carillon",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1)},
    )
    return frames


# ==============================================================================
# 12. bd-v7-kit-apprentice-target-dummy (2x2 = 32x32, 8f)
#     마법 수련 방어막 표적 인형 — 육각 소형 방어 결계가 번쩍이는 짚·석재 표적 한 쌍
#     Static cells: (0,1),(1,1) [y=16..31]. Animated cells: (0,0),(1,0) [y=0..15].
# ==============================================================================


def build_apprentice_target_dummy() -> list[Canvas]:
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 28.0, 13.5, 3.2)

    # Practice flagstone slab & lower dummy bases in row 1 (y=16..29, 100% static!)
    fill_stone_top(base, 3, 23, 28, 29, ramp="flagstone", base=4, slab_w=6, slab_h=3, seed=121)

    # Left dummy: Straw-stuffed apprentice training dummy (x=5..14, y=5..25)
    fill_wood_planks(base, 8, 16, 10, 25, ramp="wood", base=3, vertical=True, seed=122)
    # Straw skirt overlap at y=16..18
    base.rect(6, 16, 12, 18, rc("straw", 4))
    base.hline(6, 12, 18, rc("straw", 1))
    # Upper straw torso, wooden cross-arms & pointed cloth mage hat in y=3..15
    base.rect(4, 10, 14, 12, rc("wood", 4))
    base.rect(6, 9, 12, 15, rc("straw", 4))
    base.vline(6, 9, 15, rc("straw", 5))
    base.vline(12, 9, 15, rc("straw", 2))
    # Painted crimson bullseye on chest (x=8..10, y=11..13)
    base.rect(8, 11, 10, 13, rc("red", 4))
    base.px(9, 12, rc("white", 6))
    # Burlap head & crooked navy apprentice hat (y=3..8)
    base.rect(7, 6, 11, 8, rc("straw", 5))
    base.poly([(5, 6), (9, 2), (13, 6)], rc("navy", 3))
    base.hline(5, 13, 6, rc("yellow", 4))

    # Right dummy: Carved rune-stone golem target post (x=18..27, y=5..25)
    fill_ashlar(base, 19, 16, 26, 25, ramp="stone", base=3, course_h=3, block_w=4, seed=123)
    fill_ashlar(base, 18, 8, 27, 15, ramp="stone", base=4, course_h=4, block_w=5, seed=124)
    fill_stone_top(base, 19, 5, 26, 8, ramp="stone", base=5, slab_w=4, slab_h=2, seed=125)
    # Carved azure target ring on stone chest
    base.ring_ellipse(22.5, 11.5, 2.5, 2.5, 1.0, rc("blue", 4))

    frames: list[Canvas] = []
    # Hexagonal ward shield vertices centered at (9, 10) and (22, 10) inside y=2..15!
    def _draw_hex_ward(cv: Canvas, cx: int, cy: int, strength: int, gold: bool) -> None:
        c_edge = rc("white", 6) if strength == 2 else (rc("yellow", 5) if gold else rc("glass", 6))
        c_fill = rc("yellow", 3) if gold else rc("blue", 4)
        pts = [
            (cx - 3, cy - 5),
            (cx + 3, cy - 5),
            (cx + 5, cy),
            (cx + 3, cy + 5),
            (cx - 3, cy + 5),
            (cx - 5, cy),
        ]
        for i in range(6):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % 6]
            cv.line(x1, max(1, min(15, y1)), x2, max(1, min(15, y2)), c_edge)
        if strength == 2:
            for hx in range(cx - 3, cx + 4, 2):
                for hy in range(max(2, cy - 3), min(15, cy + 4), 2):
                    cv.px(hx, hy, c_fill)
            draw_sparkle(cv, cx, cy, 2, core=rc("white", 6), arm=c_edge)

    for f in range(n_frames):
        cv = base.clone()
        # Alternating practice spell impacts on left straw dummy (frames 0..3) & right stone dummy (frames 4..7)
        if f in (1, 2):
            _draw_hex_ward(cv, 9, 10, strength=2 if f == 1 else 1, gold=False)
        elif f == 3:
            draw_sparkle(cv, 6, 7, 1, core=rc("white", 6), arm=rc("glass", 5))
        elif f in (5, 6):
            _draw_hex_ward(cv, 22, 10, strength=2 if f == 5 else 1, gold=True)
        elif f == 7:
            draw_sparkle(cv, 25, 7, 1, core=rc("white", 6), arm=rc("yellow", 4))
        else:
            # Subtle standby rune pulse on chest cores
            cv.px(9, 12, rc("glass", 6))
            cv.px(22, 11, rc("yellow", 5))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-apprentice-target-dummy", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 13. bd-v7-kit-herbarium-glass-cloche (2x2 = 32x32, 12f)
#     거대 유리종 희귀 화초관 — 유리 돔 안에서 빛꽃잎을 여닫는 달빛 영초
#     Static cells: (0,1),(1,1) [y=16..31]. Animated cells: (0,0),(1,0) [y=0..15].
# ==============================================================================


def build_herbarium_glass_cloche() -> list[Canvas]:
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 28.5, 11.5, 3.0)

    # Ornate carved walnut & brass botanical stand in row 1 (y=16..29, 100% static!)
    fill_wood_planks(base, 7, 21, 24, 28, ramp="wood", base=3, plank_size=4, seed=131)
    base.rect(6, 19, 25, 21, rc("yellow", 4))  # brass cloche collar
    base.hline(7, 24, 19, rc("yellow", 5))
    base.rect(10, 23, 21, 26, rc("darkwood", 2))
    base.frame(10, 23, 21, 26, rc("yellow", 3))
    # Rich dark soil & moss bed at y=16..18 + static lower glass rim
    base.rect(8, 16, 23, 18, rc("soil", 2))
    scatter_moss(base, 9, 16, 22, 18, density=2, seed=132, ramp="foliage")
    base.vline(7, 16, 18, rc("glass", 5))
    base.vline(24, 16, 18, rc("glass", 3))
    base.vline(15, 16, 17, rc("teal", 4))  # lower stem anchored in soil

    # Giant curved glass bell dome in row 0 (x=7..24, y=2..15)
    # Brass finial knob at apex (15..16, y=1..2)
    base.rect(15, 1, 16, 2, rc("yellow", 5))
    for y in range(3, 16):
        inset = 4 if y == 3 else (2 if y == 4 else (1 if y <= 6 else 0))
        xa, xb = 7 + inset, 24 - inset
        for x in range(xa, xb + 1):
            if x == xa:
                base.px(x, y, rc("glass", 6))
            elif x == xb:
                base.px(x, y, rc("glass", 2))
            elif y == 3:
                base.px(x, y, rc("white", 6))
            else:
                # Deep midnight glass interior so luminous flower pops vividly!
                base.px(x, y, rc("glass", 1) if x < 18 else rc("glass", 0))
    # Curved white specular glass reflection on left shoulder of dome
    base.line(10, 5, 9, 12, rc("white", 6))
    # Static silver-green leaves inside dome at y=12..15
    base.line(15, 15, 11, 13, rc("teal", 4))
    base.line(16, 15, 20, 13, rc("teal", 3))
    base.vline(15, 10, 15, rc("teal", 5))

    frames: list[Canvas] = []
    # Smooth 12-frame petal opening/closing cycle (0.0 closed bud -> 1.0 full radiant bloom)
    for f in range(n_frames):
        cv = base.clone()
        openness = 0.5 - 0.5 * math.cos(2.0 * math.pi * (f / n_frames))
        spread = int(round(1 + openness * 3.2))

        # Left & right moonlight petals unfurling at y=6..11
        cv.poly([(15, 11), (15 - spread - 1, 8), (15 - max(1, spread // 2), 6)], rc("glass", 6))
        cv.poly([(16, 11), (16 + spread + 1, 8), (16 + max(1, spread // 2), 6)], rc("coolwhite", 5))
        # Center crown petal & golden-white stamen core
        cv.rect(15, 7 - (1 if openness > 0.6 else 0), 16, 10, rc("white", 6))
        if openness > 0.35:
            cv.px(15, 8, rc("yellow", 5))
            cv.px(16, 8, rc("pink", 5))
        if openness > 0.78:
            draw_sparkle(cv, 15, 6, 1, core=rc("white", 6), arm=rc("yellow", 5))

        # Floating bioluminescent spores inside bell dome (strictly x=10..21, y=5..14)
        for s_i in range(3):
            prog = ((f / n_frames) + s_i * 0.33) % 1.0
            sx = 12 + s_i * 4 + int(round(math.sin(prog * 6.28 + s_i) * 1.0))
            sy = max(5, min(14, int(round(13 - prog * 7.0))))
            cv.px(sx, sy, rc("yellow", 5) if s_i == 1 else rc("glass", 6))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-herbarium-glass-cloche", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 14. bd-v7-kit-memory-statue-bench (3x2 = 48x32, 8f)
#     녹슨 용사 동상 옆 나무 벤치 — 낙엽과 하얀 들꽃이 흩날리는 고즈넉한 마을 추모 쉼터
#     Static cells: row 1 [y=16..31]. Animated cells: row 0 [y=0..15].
# ==============================================================================


def build_memory_statue_bench() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 11.5, 28.0, 9.0, 3.0)
    draw_ground_shadow(base, 33.0, 28.0, 12.0, 3.0)

    # Left: Mossy stone plinth & weathered verdigris bronze hero statue (x=4..18, y=3..28)
    fill_stone_top(base, 4, 24, 18, 28, ramp="stone", base=4, slab_w=5, slab_h=2, seed=141)
    fill_ashlar(base, 6, 18, 16, 24, ramp="stone", base=3, course_h=3, block_w=5, seed=142)
    scatter_moss(base, 5, 19, 17, 27, density=3, seed=143)

    # Verdigris bronze hero figure (y=2..18): sculpted cloak, pauldrons, hero head & grounded broadsword
    # Flowing cloak flaring toward base (y=8..17)
    base.poly([(8, 8), (14, 8), (15, 17), (7, 17)], rc("midori", 3))
    base.line(8, 8, 7, 17, rc("midori", 5))
    base.line(14, 8, 15, 17, rc("midori", 1))
    base.vline(10, 9, 17, rc("midori", 4))
    # Sunlit shoulder pauldrons & sculpted hero head (y=2..9)
    base.rect(7, 7, 15, 9, rc("midori", 5))
    base.px(7, 7, rc("midori", 6))
    base.px(15, 8, rc("midori", 1))
    base.px(15, 9, rc("midori", 1))
    # Rounded head + swept hair/circlet (x=9..13, y=2..6)
    base.ellipse(11.0, 4.5, 2.3, 2.4, rc("midori", 4))
    base.hline(10, 12, 2, rc("midori", 6))
    base.px(10, 3, rc("midori", 6))
    base.px(10, 4, rc("cha", 5))  # tarnished bronze circlet glint
    base.px(12, 5, rc("midori", 2))
    # Grounded broadsword centered at x=11, y=10..17 with tarnished brass crossguard
    base.hline(9, 13, 11, rc("cha", 5))
    base.px(11, 9, rc("cha", 6))  # pommel
    base.vline(11, 10, 17, rc("ibushi", 6))
    base.vline(12, 12, 17, rc("midori", 1))

    # Right: Cozy slatted cedar park bench (x=22..43, y=14..27) + white wildflowers
    # Backrest top rail at y=14..15 (row 0), seat & wrought-iron legs in y=16..27 (row 1, static!)
    fill_wood_planks(base, 23, 14, 42, 19, ramp="cedar", base=4, plank_size=2, seed=144)
    fill_wood_planks(base, 22, 20, 43, 23, ramp="cedar", base=5, plank_size=2, seed=145)
    base.hline(23, 42, 14, rc("cedar", 6))
    # Wrought-iron armrests & legs (y=18..27)
    for lx in (23, 42):
        base.vline(lx, 18, 27, rc("kuro", 1))
        base.px(lx, 18, rc("kuro", 4))

    # Clusters of white memorial wildflowers around statue & bench base in row 1 (y=24..29)
    for fx, fy in ((3, 26), (18, 27), (20, 26), (44, 26), (45, 28)):
        base.px(fx, fy + 1, rc("foliage", 3))
        base.px(fx, fy, rc("white", 6))
        base.px(fx + 1, fy + 1, rc("yellow", 5))

    # Drifting autumn leaves & white petals strictly within row 0 (y=1..13)!
    drifters = [
        (5, 2, True),
        (19, 4, False),
        (29, 1, True),
        (38, 3, False),
        (24, 6, False),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        for d_i, (dx0, dy0, is_leaf) in enumerate(drifters):
            prog = ((f + d_i * 2) % n_frames) / n_frames
            px_x = dx0 + int(round(prog * 7.0 + math.sin(prog * 6.28 + d_i) * 1.2))
            px_y = dy0 + int(round(prog * 9.0))
            if 1 <= px_y <= 13 and 1 <= px_x <= 46:
                # Avoid overwriting the hero statue silhouette (x=7..15, y=3..13)
                if 7 <= px_x <= 15 and 3 <= px_y <= 13:
                    continue
                if is_leaf:
                    cv.px(px_x, px_y, rc("orange", 5) if (f + d_i) % 2 == 0 else rc("red", 4))
                    if px_x + 1 <= 46 and not (7 <= px_x + 1 <= 15 and 3 <= px_y <= 13):
                        cv.px(px_x + 1, px_y, rc("yellow", 4))
                else:
                    cv.px(px_x, px_y, rc("white", 6))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-memory-statue-bench", frames, {(0, 0), (1, 0), (2, 0)})
    return frames


# ==============================================================================
# 15. bd-v7-kit-inkwell-grinding-mill (2x2 = 32x32, 8f)
#     마석 안료 수동 맷돌 작업대 — 은모래와 청금석을 갈아 마법 잉크를 만드는 공방 기구
#     Static cells: (0,1),(1,1) [y=16..31]. Animated cells: (0,0),(1,0) [y=0..15].
# ==============================================================================


def build_inkwell_grinding_mill() -> list[Canvas]:
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 28.5, 13.0, 3.0)

    # Heavy mortised oak atelier workbench in row 1 (y=16..28, 100% static!)
    fill_wood_planks(base, 3, 16, 28, 20, ramp="cedar", base=5, plank_size=4, seed=151)
    fill_wood_planks(base, 4, 20, 7, 28, ramp="wood", base=4, vertical=True, seed=152)
    fill_wood_planks(base, 24, 20, 27, 28, ramp="wood", base=3, vertical=True, seed=153)
    fill_wood_planks(base, 7, 23, 24, 26, ramp="wood", base=3, plank_size=3, seed=154)
    # Stoppered azure ink jar beneath stone spout at x=13..16, y=20..25
    base.rect(13, 21, 16, 25, rc("blue", 4))
    base.px(14, 22, rc("glass", 6))
    base.hline(14, 15, 20, rc("yellow", 4))
    # Lapis & silver ore dish on lower shelf (x=18..22, y=21..23)
    base.rect(18, 22, 22, 23, rc("stone", 3))
    base.px(19, 21, rc("blue", 5))
    base.px(21, 21, rc("white", 6))

    # Cylindrical twin stone hand-quern resting on tabletop in row 0 (x=6..21, y=6..15)
    # Lower bedstone catch-tray + spout lip at y=12..15
    base.ellipse(13.5, 13.5, 7.5, 2.2, rc("stone", 2))
    base.rect(6, 11, 21, 14, rc("stone", 3))
    base.vline(6, 11, 14, rc("stone", 5))
    base.vline(21, 11, 14, rc("stone", 1))
    # Azure pigment trickle on spout at (14, 14..15)
    base.vline(14, 14, 15, rc("blue", 5))

    # Upper runner millstone (x=7..20, y=6..11)
    base.rect(7, 8, 20, 11, rc("coolwhite", 3))
    base.ellipse(13.5, 7.5, 6.5, 2.5, rc("coolwhite", 5))
    # Central hopper eye filled with crushed lapis & silver grit
    base.rect(12, 7, 15, 8, rc("blue", 4))
    base.px(13, 7, rc("white", 6))

    # Raw lapis & silver sand bowl on right side of bench top (x=23..28, y=11..15)
    base.rect(23, 12, 28, 15, rc("wood", 2))
    base.hline(24, 27, 11, rc("blue", 5))
    base.px(26, 11, rc("white", 6))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ang = 2.0 * math.pi * (f / n_frames)

        # Revolving runner-stone seam notch & vertical cedar crank handle on 3/4 ellipse!
        hx = int(round(13.5 + 4.8 * math.cos(ang)))
        hy = int(round(7.5 + 1.6 * math.sin(ang)))
        hy = max(5, min(10, hy))
        # Iron socket + upright turned wooden handle (height 5px, strictly y>=1)
        cv.px(hx, hy, rc("steel", 2))
        cv.vline(hx, max(1, hy - 4), hy - 1, rc("cedar", 5))
        cv.px(hx + 1, max(1, hy - 4), rc("wood", 2))
        cv.px(hx, max(1, hy - 4), rc("yellow", 5))  # brass cap

        # Shimmering lapis-and-silver pigment sparkles rising from millstone seam (y=3..11)
        sp_x = 9 + ((f * 3) % 9)
        sp_y = 4 + (f % 3)
        cv.px(sp_x, sp_y, rc("white", 6) if f % 2 == 0 else rc("glass", 6))
        cv.px(14, 14 + (f % 2), rc("glass", 6))  # gleaming ink flow at spout

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-inkwell-grinding-mill", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 16. bd-v7-kit-levitating-crate-cart (3x2 = 48x32, 8f)
#     부유 마법 화물 운반 수레 — 바퀴 대신 푸른 반중력 마법진으로 살짝 떠서 흔들리는 짐수레
# ==============================================================================


def build_levitating_crate_cart() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    # Ground contact shadow stays anchored underneath the hovering rune rings
    draw_ground_shadow(base, 24.0, 27.5, 19.5, 3.2)

    # Pre-build the crisp wheel-less 3/4 cargo cart + strapped crates on its own sprite canvas
    cart = Canvas(w, h)
    # Cedar flatbed chassis & brass corner bumpers (x=6..41, y=15..20)
    fill_wood_planks(cart, 6, 15, 41, 20, ramp="cedar", base=4, plank_size=3, seed=161)
    cart.hline(7, 40, 15, rc("cedar", 6))
    cart.rect(6, 16, 8, 20, rc("yellow", 4))
    cart.rect(39, 16, 41, 20, rc("yellow", 3))
    # Front towing yoke & hanging azure guide lantern on left (x=2..6, y=14..19)
    cart.hline(2, 6, 16, rc("wood", 3))
    cart.rect(2, 17, 4, 19, rc("glass", 6))
    cart.px(3, 18, rc("white", 6))

    # Left large strapped wooden crate (x=9..23, y=5..15)
    fill_wood_planks(cart, 9, 8, 23, 15, ramp="wood", base=4, plank_size=3, seed=162)
    fill_wood_planks(cart, 9, 5, 23, 8, ramp="cedar", base=5, plank_size=4, seed=163)
    cart.line(10, 9, 22, 14, rc("cedar", 5))
    # Blue wax guild seal on crate front
    cart.rect(15, 11, 17, 13, rc("blue", 4))

    # Right smaller crate + bundled parchment scroll tubes (x=25..39, y=7..15)
    fill_wood_planks(cart, 25, 9, 38, 15, ramp="cedar", base=4, plank_size=3, seed=164)
    # Rolled scroll tubes & brass band on top (y=6..9)
    cart.rect(26, 6, 37, 9, rc("cream", 5))
    cart.hline(26, 37, 9, rc("cream", 2))
    cart.vline(31, 6, 9, rc("red", 4))
    # Side wooden stake rails
    for rx in (8, 16, 24, 32, 40):
        cart.vline(rx, 11, 16, rc("wood", 2))

    bob_seq = [0, 0, -1, -1, -1, 0, 1, 0]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        dy = bob_seq[f]
        ph = 2.0 * math.pi * (f / n_frames)

        # Twin anti-gravity azure magic circles hovering at y=24..27 under left (cx=14) & right (cx=34) axles!
        for idx_r, rcx in enumerate((14.5, 33.5)):
            pulse = (f + idx_r * 2) % 4 == 0
            c_outer = rc("white", 6) if pulse else rc("glass", 6)
            c_inner = rc("glass", 5) if pulse else rc("blue", 4)
            cv.ring_ellipse(rcx, 25.0, 6.2, 2.2, 1.1, c_outer)
            cv.ring_ellipse(rcx, 25.0, 3.2, 1.2, 1.0, c_inner)
            # Orbiting rune node on ellipse
            nx = int(round(rcx + 5.5 * math.cos(ph + idx_r * 1.8)))
            ny = int(round(25.0 + 1.8 * math.sin(ph + idx_r * 1.8)))
            cv.px(nx, ny, rc("white", 6))
            # Vertical levitation flux threads up to chassis
            cv.px(int(rcx) - 2, 22, rc("glass", 5) if f % 2 == 0 else rc("blue", 4))
            cv.px(int(rcx) + 2, 23, rc("blue", 4) if f % 2 == 0 else rc("glass", 5))

        # Blit bobbing cargo cart above the anti-gravity rings
        cv.blit(cart, 0, dy)
        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-levitating-crate-cart",
        frames,
        {(cx, cy) for cx in range(3) for cy in (0, 1)},
    )
    return frames


# ==============================================================================
# 17. bd-v7-kit-crystal-telescope-platform (2x3 = 32x48, 8f)
#     백옥 경통 천문 망원경 연단 — 별자리를 조준하는 황동·백옥 대구경 망원경
#     Static cells: row 2 [y=32..47]. Animated cells: rows 0..1 [y=0..31].
# ==============================================================================


def build_crystal_telescope_platform() -> list[Canvas]:
    w, h, n_frames = 32, 48, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 43.5, 13.5, 3.5)

    # Circular stepped white-marble & brass astrological dais in row 2 (y=32..45, 100% static!)
    fill_stone_top(base, 3, 39, 28, 45, ramp="stone", base=4, slab_w=6, slab_h=3, seed=171)
    fill_stone_top(base, 5, 33, 26, 40, ramp="white", base=5, slab_w=6, slab_h=3, seed=172)
    base.hline(6, 25, 33, rc("yellow", 4))
    # Small observer's cedar step-stool at bottom-left (x=5..10, y=35..41)
    fill_wood_planks(base, 5, 35, 10, 41, ramp="cedar", base=4, plank_size=3, seed=173)

    # Heavy brass equatorial pedestal & Y-fork mount in y=19..31
    _brass_post(base, 14, 23, 31, w=4)
    base.rect(12, 29, 19, 31, rc("yellow", 3))
    # Fork arms holding trunnion at (15.5, 18)
    base.line(14, 23, 11, 18, rc("yellow", 4))
    base.line(17, 23, 20, 18, rc("cha", 3))

    # Subtle azimuth tracking tilt across 8 frames: shift_x in {-1, 0, 1}
    tilt_seq = [0, 1, 1, 0, -1, -1, 0, 0]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        sx = tilt_seq[f]

        # Large-aperture white-jade & gold refractor tube slanting from eyepiece (9, 23) up-right to objective (24+sx, 6)!
        ex, ey = 9, 23
        ox, oy = 24 + sx, 6
        # Draw thick 5px-diameter sculpted white-jade cylinder along tube axis
        steps = 20
        for s in range(steps + 1):
            t = s / steps
            cx_t = ex + (ox - ex) * t
            cy_t = ey + (oy - ey) * t
            rad = 1.6 + t * 1.4  # flares toward large aperture objective!
            is_brass_ring = s in (0, 1, 8, 9, 18, 19, 20)
            for dy_o in range(-3, 4):
                for dx_o in range(-3, 4):
                    if dx_o * dx_o + dy_o * dy_o <= rad * rad:
                        px_x = int(round(cx_t + dx_o))
                        px_y = int(round(cy_t + dy_o))
                        if 2 <= px_y <= 30 and 2 <= px_x <= 29:
                            top_lit = (dx_o - dy_o) < 0
                            if is_brass_ring:
                                cv.px(px_x, px_y, rc("yellow", 5 if top_lit else 3))
                            else:
                                cv.px(px_x, px_y, rc("white", 6 if top_lit else 4))

        # Luminous azure crystal objective lens face at (ox, oy)
        cv.disc(ox, oy, 2.3, rc("blue", 4))
        cv.disc(ox - 0.5, oy - 0.5, 1.4, rc("glass", 6))
        cv.px(ox - 1, oy - 1, rc("white", 6))

        # Brass setting-circle gear wheel at trunnion (15, 18) with rotating spoke glint
        cv.ring_ellipse(15.5, 18.0, 2.6, 2.6, 1.0, rc("yellow", 4))
        ang = 2.0 * math.pi * (f / n_frames)
        cv.px(int(round(15.5 + 2 * math.cos(ang))), int(round(18.0 + 2 * math.sin(ang))), rc("white", 6))

        # Starlight glint at objective aperture (strictly y=2..10)
        if f % 2 == 0:
            draw_sparkle(cv, min(29, ox + 2), max(2, oy - 2), 2 if f % 4 == 0 else 1, core=rc("white", 6), arm=rc("glass", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-crystal-telescope-platform",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1)},
    )
    return frames


# ==============================================================================
# 18. bd-v7-kit-warding-boundary-totem (1x2 = 16x32, 12f)
#     마을 외곽 결계 표지석 — 푸른 수호 룬이 맥동하는 각주형 경계 비석
#     Static cell: (0,1) [y=16..31]. Animated cell: (0,0) [y=0..15].
# ==============================================================================


def build_warding_boundary_totem() -> list[Canvas]:
    w, h, n_frames = 16, 32, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 7.5, 29.0, 6.2, 2.2)

    # Mossy granite plinth & lower carved shaft in cell (0,1) (y=16..29, 100% static!)
    fill_stone_top(base, 2, 24, 13, 29, ramp="stone", base=4, slab_w=5, slab_h=2, seed=181)
    fill_ashlar(base, 4, 16, 11, 24, ramp="stone", base=3, course_h=4, block_w=4, seed=182)
    scatter_moss(base, 3, 22, 12, 28, density=3, seed=183)
    base.px(2, 27, rc("foliage", 4))
    base.px(13, 27, rc("foliage", 3))

    # Upper square-prism stele & peaked 3/4 cap in cell (0,0) (y=2..15)
    fill_ashlar(base, 4, 6, 11, 15, ramp="stone", base=4, course_h=4, block_w=4, seed=184)
    # Pyramid stone cap with sunlit top-left slope (y=2..6)
    base.poly([(3, 6), (7, 2), (12, 6)], rc("stone", 5))
    base.line(3, 6, 7, 2, rc("stone", 6))
    base.line(8, 2, 12, 6, rc("stone", 2))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(ph)

        c_core = rc("white", 6) if pulse > 0.72 else (rc("glass", 6) if pulse > 0.35 else rc("blue", 4))
        c_ring = rc("glass", 5) if pulse > 0.5 else rc("blue", 3)

        # Pulsing azure guardian rune carved into upper stele face (x=6..9, y=8..14)
        cv.vline(7, 8, 14, c_core)
        cv.vline(8, 8, 14, c_ring)
        cv.hline(6, 9, 10, c_core)
        cv.hline(6, 9, 13, c_ring)

        # Orbiting protective ward motes around stele head (strictly y=2..14, x=1..14)
        for m_i in range(2):
            ang = ph + m_i * math.pi
            mx = int(round(7.5 + 5.2 * math.cos(ang)))
            my = max(2, min(14, int(round(10.5 + 2.5 * math.sin(ang)))))
            if not (4 <= mx <= 11 and 6 <= my <= 15) or math.sin(ang) > 0:
                cv.px(mx, my, rc("glass", 6) if m_i == 0 else rc("blue", 5))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-warding-boundary-totem", frames, {(0, 0)})
    return frames


# ==============================================================================
# 19. bd-v7-kit-tea-picnic-parasol (3x2 = 48x32, 8f)
#     레이스 양산 야외 다과 세트 — 케이크 3단 트레이와 찻주전자가 놓인 정원 원탁
#     Static cells: row 1 [y=16..31]. Animated cells: row 0 [y=0..15].
# ==============================================================================


def build_tea_picnic_parasol() -> list[Canvas]:
    w, h, n_frames = 48, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 23.5, 28.0, 19.5, 3.2)

    # Tucked wrought-iron & cream-cushion garden chairs left (x=5..12) & right (x=35..42) in row 1 (y=16..28)
    for cx0, facing in ((5, 1), (36, -1)):
        back_x = cx0 if facing == 1 else cx0 + 5
        base.vline(back_x, 16, 27, rc("kuro", 2))
        base.vline(cx0 + (4 if facing == 1 else 1), 21, 27, rc("kuro", 1))
        base.rect(cx0, 20, cx0 + 5, 22, rc("cream", 5))
        base.hline(cx0, cx0 + 5, 22, rc("kuro", 2))

    # Round white-linen draped garden table in row 1 (x=13..34, y=16..28, 100% static!)
    base.vline(23, 22, 28, rc("wood", 2))
    base.vline(24, 22, 28, rc("wood", 1))
    base.hline(19, 28, 28, rc("wood", 2))
    # Draped ivory tablecloth skirt (y=18..24) + tabletop at y=16..19
    base.rect(14, 18, 33, 23, rc("cream", 5))
    for sx in range(14, 34):
        base.px(sx, 23 + (sx % 2), rc("white", 6))
    base.ellipse(23.5, 18.0, 10.5, 2.8, rc("white", 6))
    # 3-tier silver cake stand at x=17..21, y=16..18 & porcelain teapot/cups at x=26..31, y=16..18
    base.hline(17, 21, 18, rc("steel", 5))
    base.px(18, 17, rc("pink", 5))  # berry petit-four
    base.px(20, 17, rc("yellow", 5))  # lemon tart
    base.vline(19, 16, 18, rc("yellow", 4))
    # Teapot & cups
    base.rect(26, 16, 29, 18, rc("white", 6))
    base.px(27, 16, rc("blue", 4))
    base.px(31, 18, rc("white", 6))

    # Central parasol pole in y=11..15 + 3/4 cake-stand top tier at y=14..15
    base.vline(23, 10, 15, rc("cedar", 5))
    base.vline(24, 10, 15, rc("wood", 2))
    base.hline(18, 20, 15, rc("steel", 6))
    base.px(19, 14, rc("red", 4))  # top strawberry!

    # Wide octagonal cream-and-rose lace garden parasol canopy in row 0 (x=6..41, y=1..10)
    base.rect(23, 0, 24, 1, rc("yellow", 5))  # brass finial
    for y in range(2, 10):
        half = 4 + int(round((y - 2) * 2.0))
        xa, xb = 23 - half, 24 + half
        for x in range(xa, xb + 1):
            rib = (x - 23) % 5 == 0
            sunlit = x < 24 and y < 7
            if rib:
                base.px(x, y, rc("pink", 4 if x < 26 else 3))
            else:
                base.px(x, y, rc("white", 6) if sunlit else rc("cream", 5 if x < 28 else 4))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)

        # Delicate fluttering white lace valance & rose tassels along parasol rim (x=7..40, y=10..12)
        for x in range(7, 41):
            flutter = 1 if math.sin(ph + x * 0.6) > 0.25 else 0
            if x % 2 == 0:
                cv.px(x, 10, rc("white", 6))
                cv.px(x, 10 + flutter, rc("white", 6) if x % 4 == 0 else rc("pink", 5))
            else:
                cv.px(x, 10, rc("cream", 5))

        # Ribbon bow fluttering on parasol pole at (25..27, 11..12)
        bow_dy = 0 if f % 4 in (0, 1) else 1
        cv.px(25, 11, rc("pink", 5))
        cv.px(26, 11 + bow_dy, rc("pink", 4))
        cv.px(27, 12 + bow_dy, rc("pink", 5))

        # Tiny fragrant tea steam curl above porcelain teapot at x=27..28, y=13..15
        st_y = 15 - (f % 3)
        cv.px(27 + (f % 2), st_y, rc("white", 6))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-tea-picnic-parasol", frames, {(0, 0), (1, 0), (2, 0)})
    return frames


# ==============================================================================
# 20. bd-v7-kit-ancient-teleport-plinth (3x3 = 48x48, 12f, passable: true)
#     신화 시대 전이 원판 유적 — 밟고 설 수 있는 동심원 금빛 고대 전이 마법진 석단
# ==============================================================================


def build_ancient_teleport_plinth() -> list[Canvas]:
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    # Low flush-stepped circular limestone & dark-slate ruin disk (cx=23.5, cy=24.0, rx=21, ry=19.5)
    # Walkable from every side (`passable: true`), with recessed dark slate rune tracks so golden rings pop!
    for y in range(3, 45):
        for x in range(2, 46):
            d = ((x - 23.5) / 21.0) ** 2 + ((y - 24.0) / 19.5) ** 2
            if d > 1.0:
                continue
            if d > 0.88:
                sun = (x - 23.5) + (y - 24.0) < 0
                base.px(x, y, rc("stone", 5 if sun else (1 if y > 34 else 2)))
            elif 0.52 <= d <= 0.68 or 0.17 <= d <= 0.26:
                base.px(x, y, rc("kawara", 2 if (x + y) % 2 == 0 else 1))
            else:
                h_val = hash2d(x // 5, y // 4, 201)
                joint = (x % 8 == 0) or (y % 7 == 0)
                if joint:
                    base.px(x, y, rc("stone", 2))
                else:
                    base.px(x, y, rc("stone", 4 if (h_val % 3) else 5))

    # 4 low cardinal corner gold-and-lapis anchor studs (flush with floor)
    for sx, sy in ((8, 12), (39, 12), (8, 36), (39, 36)):
        base.rect(sx - 1, sy - 1, sx + 1, sy + 1, rc("navy", 1))
        base.px(sx, sy, rc("yellow", 4))

    # Subtle creeping moss on ancient outer curb stones
    scatter_moss(base, 4, 6, 13, 14, density=5, seed=202)
    scatter_moss(base, 34, 34, 43, 41, density=5, seed=203)

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(ph)

        c_outer = rc("white", 6) if pulse > 0.72 else (rc("yellow", 5) if pulse > 0.35 else rc("yellow", 4))
        c_inner = rc("white", 6) if pulse > 0.55 else rc("yellow", 5)

        # Outer concentric golden rune ring (rx=16.0, ry=14.8) & inner ring (rx=9.2, ry=8.5)
        cv.ring_ellipse(23.5, 24.0, 16.0, 14.8, 1.2, c_outer)
        cv.ring_ellipse(23.5, 24.0, 9.2, 8.5, 1.2, c_inner)

        # Rotating 6-point mythic hexagram vertices between inner & outer rings!
        rot = ph / 6.0  # seamless 6-fold symmetry over 12 frames!
        pts_a: list[tuple[int, int]] = []
        pts_b: list[tuple[int, int]] = []
        for k in range(3):
            a1 = rot + k * (2.0 * math.pi / 3.0)
            a2 = a1 + math.pi / 3.0
            pts_a.append((int(round(23.5 + 15.0 * math.cos(a1))), int(round(24.0 + 13.8 * math.sin(a1)))))
            pts_b.append((int(round(23.5 + 15.0 * math.cos(a2))), int(round(24.0 + 13.8 * math.sin(a2)))))

        for i in range(3):
            cv.line(pts_a[i][0], pts_a[i][1], pts_a[(i + 1) % 3][0], pts_a[(i + 1) % 3][1], rc("yellow", 5))
            cv.line(pts_b[i][0], pts_b[i][1], pts_b[(i + 1) % 3][0], pts_b[(i + 1) % 3][1], rc("orange", 4))
            cv.px(pts_a[i][0], pts_a[i][1], rc("white", 6))
            cv.px(pts_b[i][0], pts_b[i][1], rc("glass", 6))

        # Central star-compass core & subtle rising golden motes
        cv.disc(23.5, 24.0, 2.2, rc("navy", 1))
        draw_sparkle(cv, 24, 24, 2 if f % 3 == 0 else 1, core=rc("white", 6), arm=rc("yellow", 5))
        for m_i in range(4):
            ang_m = ph + m_i * 1.57
            mx = int(round(23.5 + 12.2 * math.cos(ang_m)))
            my = int(round(24.0 + 11.0 * math.sin(ang_m)))
            cv.px(mx, my, rc("white", 6) if (m_i + f) % 2 == 0 else rc("glass", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-ancient-teleport-plinth",
        frames,
        {(cx, cy) for cx in range(3) for cy in range(3)},
    )
    return frames


# ==============================================================================
# 21. bd-v7-kit-scroll-drying-frame (2x2 = 32x32, 8f)
#     양피지 주문서 건조 틀 — 바람에 살랑이는 룬 문양 양피지 걸이대
#     Static cells: (0,1),(1,1) [y=16..31]. Animated cells: (0,0),(1,0) [y=0..15].
# ==============================================================================


def build_scroll_drying_frame() -> list[Canvas]:
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 28.0, 13.0, 3.0)

    # Cedar A-frame trestle legs, stretcher shelf & peg basket in row 1 (y=16..28, 100% static!)
    fill_wood_planks(base, 4, 16, 6, 28, ramp="wood", base=4, vertical=True, seed=211)
    fill_wood_planks(base, 25, 16, 27, 28, ramp="wood", base=3, vertical=True, seed=212)
    fill_wood_planks(base, 6, 22, 25, 24, ramp="cedar", base=4, plank_size=3, seed=213)
    # Wicker peg basket & drying blotter stones on stretcher (x=11..20, y=18..22)
    base.rect(11, 19, 16, 22, rc("straw", 4))
    base.hline(11, 16, 19, rc("straw", 5))
    base.rect(18, 20, 21, 22, rc("stone", 4))

    # Upper frame posts & horizontal drying crossbar in row 0 (y=2..15)
    fill_wood_planks(base, 4, 3, 6, 15, ramp="wood", base=4, vertical=True, seed=214)
    fill_wood_planks(base, 25, 3, 27, 15, ramp="wood", base=3, vertical=True, seed=215)
    fill_wood_planks(base, 3, 3, 28, 5, ramp="cedar", base=5, plank_size=3, seed=216)

    # 3 hanging parchment sheets at x=(7..11), (13..18), (20..24), hanging from clips at y=5 down to y=14!
    sheets = [
        (7, 11, rc("blue", 4)),
        (13, 18, rc("red", 4)),
        (20, 24, rc("teal", 4)),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        ph = 2.0 * math.pi * (f / n_frames)

        for idx_s, (xa, xb, rune_c) in enumerate(sheets):
            # Brass clips at y=5
            cv.px(xa + 1, 5, rc("yellow", 5))
            cv.px(xb - 1, 5, rc("yellow", 4))

            wave = math.sin(ph - idx_s * 1.1)
            shift = 1 if wave > 0.35 else (0 if wave > -0.45 else -1)
            curl_up = 1 if abs(wave) > 0.6 else 0
            y_bot = 14 - curl_up

            for y in range(6, y_bot + 1):
                dx = shift if y >= 11 else (shift // 2 if y >= 9 else 0)
                for x in range(xa, xb + 1):
                    px_x = max(7, min(24, x + dx))
                    if y == y_bot:
                        cv.px(px_x, y, rc("white", 6) if shift >= 0 else rc("cream", 3))
                    else:
                        cv.px(px_x, y, rc("cream", 6 if y < 9 else 5))
                # Drawn magic rune diagram in middle of parchment
                if y in (8, 10):
                    mid_x = max(7, min(24, (xa + xb) // 2 + dx))
                    cv.hline(mid_x - 1, mid_x + 1, y, rune_c)
                elif y == 9:
                    mid_x = max(7, min(24, (xa + xb) // 2 + dx))
                    cv.px(mid_x, y, rc("yellow", 5))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-scroll-drying-frame", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# 22. bd-v7-kit-owl-post-pigeonry (2x3 = 32x48, 8f)
#     서신 올빼미 석조 우편함 탑 — 편지통과 날갯짓하는 흰 올빼미 둥지 기둥
#     Static cells: row 2 [y=32..47]. Animated cells: rows 0..1 [y=0..31].
# ==============================================================================


def build_owl_post_pigeonry() -> list[Canvas]:
    w, h, n_frames = 32, 48, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 15.5, 43.5, 12.0, 3.4)

    # Sturdy ashlar mail-pillar & inset crimson/brass postbox in row 2 (y=32..45, 100% static!)
    fill_stone_top(base, 5, 40, 26, 45, ramp="stone", base=4, slab_w=6, slab_h=3, seed=221)
    fill_ashlar(base, 7, 32, 24, 41, ramp="stone", base=4, course_h=4, block_w=6, seed=222)
    # Inset crimson postbox door with brass mail slot (x=11..20, y=33..40)
    base.rect(11, 33, 20, 40, rc("red", 3))
    base.frame(11, 33, 20, 40, rc("yellow", 4))
    base.hline(13, 18, 35, rc("ink", 0))  # letter slot
    base.hline(13, 18, 34, rc("yellow", 5))

    # Upper stone shaft, timber owl-cot house & steeply pitched slate gable roof in y=2..31
    fill_ashlar(base, 8, 24, 23, 31, ramp="stone", base=4, course_h=4, block_w=5, seed=223)
    # Cedar owl-house body (x=6..25, y=11..24)
    fill_wood_planks(base, 6, 11, 25, 24, ramp="cedar", base=4, plank_size=3, seed=224)
    # Steeply pitched 3/4 slate roof (x=4..27, y=2..12) with brass weathervane knob
    for y in range(3, 13):
        half = 2 + (y - 3)
        xa, xb = max(4, 15 - half), min(27, 16 + half)
        for x in range(xa, xb + 1):
            base.px(x, y, rc("kawara", 5 if x < 16 else 3))
    base.rect(15, 1, 16, 2, rc("yellow", 5))
    # Dark arched roost doorway + golden straw nest & wooden landing perch (y=13..24)
    base.rect(11, 14, 20, 22, rc("darkwood", 1))
    base.hline(12, 19, 13, rc("darkwood", 1))
    base.hline(11, 20, 21, rc("straw", 4))
    base.hline(12, 19, 22, rc("straw", 5))
    # Protruding landing perch bar at y=23..24
    base.rect(9, 23, 22, 24, rc("cedar", 6))

    # Snowy courier owl perched at (15..16, y=15..22) flapping wings & holding wax-sealed letter!
    flap_seq = [0, 1, 2, 1, 0, 0, 1, 0]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        fl = flap_seq[f]
        bob = -1 if fl == 2 else 0

        oy = 16 + bob
        # Orange owl talons on perch at y=22
        cv.px(14, 22, rc("orange", 4))
        cv.px(17, 22, rc("orange", 4))

        # Wing posture
        if fl == 2:
            # Wide snowy wings raised high (x=7..24, y=12..19)
            cv.poly([(13, oy + 2), (7, oy - 4), (9, oy + 3)], rc("white", 6))
            cv.poly([(18, oy + 2), (24, oy - 4), (22, oy + 3)], rc("coolwhite", 5))
        elif fl == 1:
            # Mid-flap spread wings (x=9..22, y=15..21)
            cv.rect(9, oy, 12, oy + 4, rc("white", 6))
            cv.rect(19, oy, 22, oy + 4, rc("coolwhite", 4))
        else:
            # Folded speckled snowy wings
            cv.vline(12, oy + 1, oy + 5, rc("coolwhite", 4))
            cv.vline(19, oy + 1, oy + 5, rc("coolwhite", 3))

        # Plump snowy owl body & head (x=13..18, y=oy-2..oy+5)
        cv.rect(13, oy - 2, 18, oy + 5, rc("white", 6))
        cv.px(14, oy + 2, rc("coolwhite", 3))  # feather fleck
        cv.px(17, oy + 3, rc("coolwhite", 3))
        # Amber owl eyes & tiny beak
        cv.px(14, oy - 1, rc("yellow", 5))
        cv.px(17, oy - 1, rc("yellow", 5))
        cv.px(15, oy, rc("orange", 4))

        # Tiny cream envelope with red wax seal held at beak (x=15..17, y=oy+1..oy+2)
        cv.rect(15, oy + 1, 17, oy + 2, rc("cream", 6))
        cv.px(16, oy + 1, rc("red", 4))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-owl-post-pigeonry",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1)},
    )
    return frames


# ==============================================================================
# Manifest Specification & Batch Runner
# ==============================================================================


KITS_SPEC: list[dict] = [
    {
        "kit_id": "bd-v7-kit-quill-circle-easel",
        "name": "깃펜 마법진 야외 제도대",
        "short_label": "깃펜 마법진제도대",
        "description": "잉크병과 금빛 발광 원형 마법진이 스스로 그려지는 석재 야외 제도판과 삼각 나무 이젤.",
        "width": 2,
        "height": 2,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "천년여정", "깃펜아틀리에", "마법진", "제도대", "깃펜", "마도공학"],
        "themes": ["town", "garden", "academy", "마을", "정원", "학원"],
        "builder": build_quill_circle_easel,
    },
    {
        "kit_id": "bd-v7-kit-celestial-armillary",
        "name": "대형 황동 천구의 관측대",
        "short_label": "황동 천구의관측대",
        "description": "백석 팔각 좌대 위에서 세 겹의 황동 궤도 고리가 교차 회전하며 중심 푸른 별수정이 빛나는 천문 관측기.",
        "width": 3,
        "height": 3,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["structure", "천년여정", "별빛대서고", "천구의", "관측대", "황동", "천문학"],
        "themes": ["town", "castle", "ruin", "도시", "성", "유적"],
        "builder": build_celestial_armillary,
    },
    {
        "kit_id": "bd-v7-kit-skyship-mooring-mast",
        "name": "마도 비행정 계류 첨탑",
        "short_label": "비행정 계류첨탑",
        "description": "부유 마력석 닻이 공중에 흔들리고 왕립 신호 깃발이 바람에 힘차게 나부끼는 석조·철골 비행정 계류 첨탑.",
        "width": 3,
        "height": 4,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["structure", "천년여정", "비행정", "계류탑", "첨탑", "마력닻", "신호깃발"],
        "themes": ["town", "port", "mountain", "도시", "항구", "산"],
        "builder": build_skyship_mooring_mast,
    },
    {
        "kit_id": "bd-v7-kit-floating-lantern-tree",
        "name": "등불 열매 고목나무",
        "short_label": "등불열매 고목",
        "description": "푸른 별빛과 따뜻한 호박빛 마법 등불이 열매처럼 가지마다 매달려 산들바람에 흔들리는 마법 학원 정원 거목.",
        "width": 3,
        "height": 4,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "tree", "천년여정", "별빛대서고", "등불나무", "고목", "마법정원"],
        "themes": ["garden", "town", "forest", "정원", "도시", "숲"],
        "builder": build_floating_lantern_tree,
    },
    {
        "kit_id": "bd-v7-kit-frozen-ancient-behemoth",
        "name": "빙결 봉인된 고대 마수 기둥",
        "short_label": "빙결봉인 고대마수",
        "description": "투명하게 굴절되는 거대 청빙 결정 기둥 속에 거대한 뿔 고대 마수가 봉인된 채 서리 냉기를 뿜어내는 유적 기둥.",
        "width": 3,
        "height": 3,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["structure", "천년여정", "빙결봉인", "고대마수", "얼음기둥", "북부설원"],
        "themes": ["snow", "ruin", "mountain", "설원", "유적", "산"],
        "builder": build_frozen_ancient_behemoth,
    },
    {
        "kit_id": "bd-v7-kit-folk-spell-stall",
        "name": "민간 마법 잡동사니 노점",
        "short_label": "민간마법 잡동사니노점",
        "description": "스스로 꽃을 피우는 마법 화분과 김 나는 구리 주전자, 색색의 생활 주문 두루마리를 진열한 정겨운 거리 노점.",
        "width": 3,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "stall", "천년여정", "민간마법", "노점", "마법화분", "두루마리"],
        "themes": ["town", "village", "도시", "마을"],
        "builder": build_folk_spell_stall,
    },
    {
        "kit_id": "bd-v7-kit-starlight-book-fountain",
        "name": "펼쳐진 마도서 별빛 분수",
        "short_label": "마도서 별빛분수",
        "description": "팔각 백석 수조 한가운데 펼쳐진 거대 석조 마도서 책갈피에서 은빛·청색 별빛 마력수가 솟구치는 대서고 광장 분수.",
        "width": 3,
        "height": 3,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["structure", "fountain", "별빛대서고", "깃펜아틀리에", "마도서분수", "별빛분수", "광장분수"],
        "themes": ["town", "garden", "castle", "도시", "정원", "성"],
        "builder": build_starlight_book_fountain,
    },
    {
        "kit_id": "bd-v7-kit-silver-winged-griffon-perch",
        "name": "마도 서신 그리폰 횃대",
        "short_label": "서신그리폰 횃대",
        "description": "우편 배낭이 걸린 석조 기둥 위에서 전령 은빛 날개 그리폰이 깃털을 고르고 날개를 웅장하게 접었다 펴는 횃대.",
        "width": 2,
        "height": 3,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "천년여정", "깃펜아틀리에", "그리폰", "전령조", "횃대", "서신"],
        "themes": ["town", "castle", "mountain", "도시", "성", "산"],
        "builder": build_silver_winged_griffon_perch,
    },
    {
        "kit_id": "bd-v7-kit-floating-stepping-stones",
        "name": "부유 마법 징검돌 다리",
        "short_label": "부유마법 징검돌",
        "description": "수면 위로 은은히 떠 있는 룬 각인 백석 디딤돌 다리. 반중력 물결 파동 위로 동서 보행 도하가 가능하다.",
        "width": 3,
        "height": 2,
        "frames": 12,
        "fps": 8,
        "bridge": "ew",
        "passable_rows": [0],
        "tags": ["bridge", "다리", "부유 징검돌", "부유석", "천년여정", "깃펜아틀리에"],
        "themes": ["garden", "ruin", "forest", "정원", "유적", "숲"],
        "builder": build_floating_stepping_stones,
    },
    {
        "kit_id": "bd-v7-kit-mana-prism-beacon",
        "name": "칠색 분광 마력 프리즘 탑",
        "short_label": "칠색분광 프리즘탑",
        "description": "팔각 수정 오벨리스크 내부에서 일곱 빛깔 분광 마력 줄기가 굴절·순환하며 별빛을 흩뿌리는 마력 등대 기둥.",
        "width": 1,
        "height": 3,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "깃펜아틀리에", "별빛대서고", "프리즘", "분광탑", "수정기둥", "마력등대"],
        "themes": ["town", "ruin", "garden", "도시", "유적", "정원"],
        "builder": build_mana_prism_beacon,
    },
    {
        "kit_id": "bd-v7-kit-rune-bell-carillon",
        "name": "성좌 편종 카리용 아치",
        "short_label": "성좌편종 카리용",
        "description": "별자리 부조 석조 아치 아래 매달린 크기 다른 청동 종 5개가 차례로 흔들리며 마력 음파 고리를 울리는 종탑 구조물.",
        "width": 3,
        "height": 3,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["structure", "별빛대서고", "천년여정", "카리용", "편종", "시계종탑", "성좌아치"],
        "themes": ["town", "castle", "garden", "도시", "성", "정원"],
        "builder": build_rune_bell_carillon,
    },
    {
        "kit_id": "bd-v7-kit-apprentice-target-dummy",
        "name": "마법 수련 방어막 표적 인형",
        "short_label": "방어막 수련표적",
        "description": "짚 수련 인형과 룬 석재 표적 기둥 앞에서 육각 소형 방어 결계가 번쩍이며 연습 마법탄을 튕겨 내는 수련장 기물.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "천년여정", "깃펜아틀리에", "수련표적", "허수아비", "방어결계", "마법연습"],
        "themes": ["town", "castle", "village", "도시", "성", "마을"],
        "builder": build_apprentice_target_dummy,
    },
    {
        "kit_id": "bd-v7-kit-herbarium-glass-cloche",
        "name": "거대 유리종 희귀 화초관",
        "short_label": "유리종 희귀화초관",
        "description": "황동 테두리 거대 유리 돔 안에서 신비한 달빛 영초가 빛꽃잎을 여닫으며 발광 포자를 띄우는 식물 표본관.",
        "width": 2,
        "height": 2,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "별빛대서고", "깃펜아틀리에", "유리종", "화초관", "달빛영초", "온실"],
        "themes": ["garden", "town", "정원", "도시"],
        "builder": build_herbarium_glass_cloche,
    },
    {
        "kit_id": "bd-v7-kit-memory-statue-bench",
        "name": "녹슨 용사 동상 옆 나무 벤치",
        "short_label": "용사동상 추모벤치",
        "description": "청록빛 세월이 내려앉은 옛 용사 동상과 삼나무 벤치 위로 단풍잎과 하얀 들꽃 꽃잎이 흩날리는 마을 추모 쉼터.",
        "width": 3,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "bench", "statue", "천년여정", "용사동상", "나무벤치", "추모쉼터", "들꽃"],
        "themes": ["village", "town", "garden", "마을", "도시", "정원"],
        "builder": build_memory_statue_bench,
    },
    {
        "kit_id": "bd-v7-kit-inkwell-grinding-mill",
        "name": "마석 안료 수동 맷돌 작업대",
        "short_label": "마석안료 맷돌작업대",
        "description": "청금석 원석과 은모래를 수동 석조 맷돌로 곱게 갈아 푸른 발광 마법 잉크를 추출하는 깃펜 공방 작업대.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "깃펜아틀리에", "안료 맷돌", "마석안료", "마법잉크", "청금석", "공방작업대"],
        "themes": ["town", "village", "도시", "마을"],
        "builder": build_inkwell_grinding_mill,
    },
    {
        "kit_id": "bd-v7-kit-levitating-crate-cart",
        "name": "부유 마법 화물 운반 수레",
        "short_label": "부유마법 화물수레",
        "description": "바퀴 대신 차체 아래 두 개의 푸른 반중력 마법진이 회전하며 나무 화물 상자와 주문서 통을 가볍게 띄워 나르는 수레.",
        "width": 3,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "cart", "깃펜아틀리에", "천년여정", "부유수레", "반중력", "화물수레"],
        "themes": ["town", "port", "village", "도시", "항구", "마을"],
        "builder": build_levitating_crate_cart,
    },
    {
        "kit_id": "bd-v7-kit-crystal-telescope-platform",
        "name": "백옥 경통 천문 망원경 연단",
        "short_label": "백옥경통 망원경연단",
        "description": "원형 백대리석 연단 위 황동 적도의 가대에 거치되어 밤하늘 별자리를 추적하는 백옥·수정 대구경 천체망원경.",
        "width": 2,
        "height": 3,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "별빛대서고", "천년여정", "천체망원경", "백옥경통", "천문연단", "별자리"],
        "themes": ["town", "mountain", "castle", "도시", "산", "성"],
        "builder": build_crystal_telescope_platform,
    },
    {
        "kit_id": "bd-v7-kit-warding-boundary-totem",
        "name": "마을 외곽 결계 표지석",
        "short_label": "외곽 결계표지석",
        "description": "이끼 낀 화강암 각주 비석 전면에 새겨진 푸른 수호 룬이 맥동하며 수호 광구를 맴돌리는 변경 마을 경계 표지석.",
        "width": 1,
        "height": 2,
        "frames": 12,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "천년여정", "결계석", "표지석", "수호룬", "마을경계"],
        "themes": ["village", "field", "forest", "마을", "필드", "숲"],
        "builder": build_warding_boundary_totem,
    },
    {
        "kit_id": "bd-v7-kit-tea-picnic-parasol",
        "name": "레이스 양산 야외 다과 세트",
        "short_label": "레이스양산 다과세트",
        "description": "살랑이는 크림·장미빛 레이스 정원 양산 아래 3단 케이크 트레이와 도자기 찻주전자가 차려진 야외 다과 원탁.",
        "width": 3,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "천년여정", "다과세트", "양산테이블", "케이크트레이", "정원티타임"],
        "themes": ["garden", "town", "village", "정원", "도시", "마을"],
        "builder": build_tea_picnic_parasol,
    },
    {
        "kit_id": "bd-v7-kit-ancient-teleport-plinth",
        "name": "신화 시대 전이 원판 유적",
        "short_label": "신화시대 전이원판",
        "description": "캐릭터가 자유롭게 밟고 설 수 있는 낮고 넓은 백대리석 원판 위에서 동심원 금빛 전이 마법진이 회전·맥동하는 유적 석단.",
        "width": 3,
        "height": 3,
        "frames": 12,
        "fps": 8,
        "passable": True,
        "passable_rows": [0, 1, 2],
        "tags": ["prop", "portal", "천년여정", "별빛대서고", "전이마법진", "워프석단", "신화유적"],
        "themes": ["ruin", "dungeon", "castle", "유적", "던전", "성"],
        "builder": build_ancient_teleport_plinth,
    },
    {
        "kit_id": "bd-v7-kit-scroll-drying-frame",
        "name": "양피지 주문서 건조 틀",
        "short_label": "양피지 주문서건조틀",
        "description": "삼나무 걸이대에 황동 집게로 매단 룬 문양 양피지 주문서 세 장이 바람에 나긋하게 말리며 살랑이는 공방 건조 틀.",
        "width": 2,
        "height": 2,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "깃펜아틀리에", "별빛대서고", "양피지", "주문서", "건조틀", "마법서기"],
        "themes": ["town", "village", "garden", "도시", "마을", "정원"],
        "builder": build_scroll_drying_frame,
    },
    {
        "kit_id": "bd-v7-kit-owl-post-pigeonry",
        "name": "서신 올빼미 석조 우편함 탑",
        "short_label": "서신올빼미 우편함탑",
        "description": "붉은 우편함이 매립된 석조 기둥 위 박공 둥지에서 봉인 편지를 문 흰 서신 올빼미가 힘차게 날갯짓하는 우편함 탑.",
        "width": 2,
        "height": 3,
        "frames": 8,
        "fps": 8,
        "passable_rows": [],
        "tags": ["prop", "깃펜아틀리에", "별빛대서고", "올빼미우편", "우편함탑", "전령올빼미"],
        "themes": ["town", "village", "도시", "마을"],
        "builder": build_owl_post_pigeonry,
    },
]


def _build_manifest_entry(spec: dict) -> dict:
    w = int(spec["width"])
    h = int(spec["height"])
    pass_rows: list[int] = list(spec.get("passable_rows", []))
    is_bridge = "bridge" in spec
    is_all_pass = bool(spec.get("passable", False))

    passable_cells = [[cx, ry] for ry in pass_rows for cx in range(w)]
    lower_cells = list(passable_cells) if (is_bridge or is_all_pass) else []
    if is_bridge or is_all_pass or h < 2:
        star_cells: list[list[int]] = []
    else:
        star_cells = [[cx, 0] for cx in range(w)]

    entry: dict = {
        "kit_id": spec["kit_id"],
        "name": spec["name"],
        "ko_name": f"버들항 v7 · {spec['name']} {w}×{h}",
        "short_label": spec["short_label"],
        "description": spec["description"],
        "width": w,
        "height": h,
        "frames": int(spec["frames"]),
        "fps": int(spec["fps"]),
        "passable_rows": pass_rows,
        "passable_cells": passable_cells,
        "star_cells": star_cells,
        "lower_cells": lower_cells,
        "surface": "bridge" if is_bridge else "land",
        "entrances": [],
        "tags": list(spec["tags"]),
        "themes": list(spec["themes"]),
        "worker": "w05_journey_atelier_kits.py",
    }
    if is_bridge:
        entry["bridge"] = spec["bridge"]
    if is_all_pass:
        entry["passable"] = True
    return entry


def _write_qa_sheet(rendered: list[tuple[str, list[Canvas]]], out_path: Path) -> None:
    """Compose a 4x nearest-neighbor visual QA grid (2 columns of kit cards)."""
    scale = 4
    pad = 12
    cards: list[Image.Image] = []
    for _, frames in rendered:
        f_rep = frames[min(2, len(frames) - 1)].to_image()
        f_alt = frames[(min(2, len(frames) - 1) + max(1, len(frames) // 2)) % len(frames)].to_image()
        cw = (f_rep.width * 2 + 6) * scale
        ch = f_rep.height * scale
        card = Image.new("RGBA", (cw, ch), (34, 32, 46, 255))
        for ty in range(0, f_rep.height, 16):
            for x in range(cw):
                card.putpixel((x, ty * scale), (52, 50, 68, 255))
        for tx in range(0, f_rep.width, 16):
            for y in range(ch):
                card.putpixel((tx * scale, y), (52, 50, 68, 255))
                card.putpixel(((f_rep.width + 6 + tx) * scale, y), (52, 50, 68, 255))
        r4 = f_rep.resize((f_rep.width * scale, f_rep.height * scale), Image.Resampling.NEAREST)
        a4 = f_alt.resize((f_alt.width * scale, f_alt.height * scale), Image.Resampling.NEAREST)
        card.alpha_composite(r4, (0, 0))
        card.alpha_composite(a4, ((f_rep.width + 6) * scale, 0))
        cards.append(card)

    col_count = 2
    col_w = max(c.width for c in cards)
    rows: list[tuple[Image.Image, Image.Image | None]] = []
    for i in range(0, len(cards), col_count):
        c0 = cards[i]
        c1 = cards[i + 1] if i + 1 < len(cards) else None
        rows.append((c0, c1))

    sheet_w = col_w * 2 + pad * 3
    sheet_h = sum(max(c0.height, c1.height if c1 else 0) for c0, c1 in rows) + pad * (len(rows) + 1)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 34, 255))
    cur_y = pad
    for c0, c1 in rows:
        sheet.alpha_composite(c0, (pad, cur_y))
        if c1 is not None:
            sheet.alpha_composite(c1, (pad * 2 + col_w, cur_y))
        cur_y += max(c0.height, c1.height if c1 else 0) + pad
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def build_all(qa_path: Path | None = None) -> None:
    manifest_entries: list[dict] = []
    rendered: list[tuple[str, list[Canvas]]] = []

    for spec in KITS_SPEC:
        kit_id = spec["kit_id"]
        w = int(spec["width"])
        h = int(spec["height"])
        exp_f = int(spec["frames"])
        frames = spec["builder"]()
        if len(frames) != exp_f:
            raise AssertionError(f"{kit_id}: expected {exp_f} frames, got {len(frames)}")
        save_v7_piece(kit_id, frames, w, h, bucket="kits")
        manifest_entries.append(_build_manifest_entry(spec))
        rendered.append((kit_id, frames))

    manifest_path = BATCH_DIR / "kits" / "w05_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_payload = {
        "count": len(manifest_entries),
        "worker": "w05_journey_atelier_kits.py",
        "kits": manifest_entries,
    }
    manifest_path.write_text(json.dumps(manifest_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[v7-manifest] wrote {len(manifest_entries)}/22 kits -> {manifest_path}")

    if qa_path is not None:
        _write_qa_sheet(rendered, qa_path)
        print(f"[v7-qa] wrote 4x visual QA sheet -> {qa_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa", type=Path, default=None, help="Optional 4x QA sheet path")
    args = parser.parse_args()
    build_all(qa_path=args.qa)
